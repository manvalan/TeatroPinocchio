// Firmware del CARRELLO-BILANCINO (ESP32-C6-MINI-1), fase 1.
// Arduino IDE: scheda "ESP32C6 Dev Module", "USB CDC On Boot: Enabled", core esp32 3.x.
// 8 servo: 6 con LEDC + 2 con MCPWM. Riceve le posizioni via ESP-NOW dal ponte radio.
// Console USB (115200): "aiuto" per i comandi (id, limiti, prova, mostra, salva).
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <Preferences.h>
#include "driver/mcpwm_prelude.h"
#include "protocollo.h"

// ---------- pin (vedi Specifiche PCB) ----------
const int PIN_SERVO[PN_N_SERVO] = {18, 19, 20, 21, 22, 23, 14, 1};
const char *NOME_SERVO[PN_N_SERVO] = {"testa_sx", "testa_dx", "mano_sx", "mano_dx",
                                      "schiena", "ginocchio_sx", "ginocchio_dx", "riserva"};
const int PIN_BATT = 0;      // partitore 100k / 68k
const int PIN_LED  = 3;
const float K_BATT = (100.0f + 68.0f) / 68.0f;
const uint16_t BATT_BASSA_MV = 4500;   // 4 NiMH: ~1,12 V per elemento

// ---------- stato ----------
Preferences pref;
uint8_t mioId = 0;                         // 0 = non configurato
uint16_t limMin[PN_N_SERVO], limMax[PN_N_SERVO], riposo[PN_N_SERVO];
float posAtt[PN_N_SERVO], posDa[PN_N_SERVO], posA[PN_N_SERVO];
volatile bool nuovoBersaglio = false;
volatile uint16_t bersaglio[PN_N_SERVO];
uint32_t tInterp = 0, tUltimoPacchetto = 0, tStato = 0;
volatile uint16_t ultimoSeq = 0;
volatile int8_t ultimoRssi = 0;
uint8_t macRegia[6] = {0};
volatile bool regiaNota = false;
volatile bool cfgPendente = false;
PnConfig cfgRicevuta;
uint16_t battMv = 0;

// ---------- MCPWM per i servo 7 e 8 ----------
mcpwm_timer_handle_t tmr = nullptr;
mcpwm_oper_handle_t oper = nullptr;
mcpwm_cmpr_handle_t cmp[2];
mcpwm_gen_handle_t gen[2];

void mcpwmInit(int pinA, int pinB) {
  mcpwm_timer_config_t tc = {};
  tc.group_id = 0; tc.clk_src = MCPWM_TIMER_CLK_SRC_DEFAULT;
  tc.resolution_hz = 1000000; tc.period_ticks = 20000; tc.count_mode = MCPWM_TIMER_COUNT_MODE_UP;
  ESP_ERROR_CHECK(mcpwm_new_timer(&tc, &tmr));
  mcpwm_operator_config_t oc = {}; oc.group_id = 0;
  ESP_ERROR_CHECK(mcpwm_new_operator(&oc, &oper));
  ESP_ERROR_CHECK(mcpwm_operator_connect_timer(oper, tmr));
  int pins[2] = {pinA, pinB};
  for (int i = 0; i < 2; i++) {
    mcpwm_comparator_config_t cc = {}; cc.flags.update_cmp_on_tez = true;
    ESP_ERROR_CHECK(mcpwm_new_comparator(oper, &cc, &cmp[i]));
    mcpwm_generator_config_t gc = {}; gc.gen_gpio_num = pins[i];
    ESP_ERROR_CHECK(mcpwm_new_generator(oper, &gc, &gen[i]));
    ESP_ERROR_CHECK(mcpwm_comparator_set_compare_value(cmp[i], 1500));
    ESP_ERROR_CHECK(mcpwm_generator_set_action_on_timer_event(gen[i],
      MCPWM_GEN_TIMER_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, MCPWM_TIMER_EVENT_EMPTY, MCPWM_GEN_ACTION_HIGH)));
    ESP_ERROR_CHECK(mcpwm_generator_set_action_on_compare_event(gen[i],
      MCPWM_GEN_COMPARE_EVENT_ACTION(MCPWM_TIMER_DIRECTION_UP, cmp[i], MCPWM_GEN_ACTION_LOW)));
  }
  ESP_ERROR_CHECK(mcpwm_timer_enable(tmr));
  ESP_ERROR_CHECK(mcpwm_timer_start_stop(tmr, MCPWM_TIMER_START_NO_STOP));
}

// ---------- uscita servo ----------
const int LEDC_BIT = 14;
void scriviServo(int ch, float us) {
  if (us < limMin[ch]) us = limMin[ch];
  if (us > limMax[ch]) us = limMax[ch];
  if (ch < 6) {
    uint32_t duty = (uint32_t)(us * ((1 << LEDC_BIT) - 1) / 20000.0f);
    ledcWrite(PIN_SERVO[ch], duty);
  } else {
    mcpwm_comparator_set_compare_value(cmp[ch - 6], (uint32_t)us);
  }
}

// ---------- memoria permanente ----------
void caricaCfg() {
  pref.begin("carrello", true);
  mioId = pref.getUChar("id", 0);
  for (int i = 0; i < PN_N_SERVO; i++) {
    char k[8];
    snprintf(k, sizeof k, "mn%d", i); limMin[i] = pref.getUShort(k, 1000);
    snprintf(k, sizeof k, "mx%d", i); limMax[i] = pref.getUShort(k, 2000);
    snprintf(k, sizeof k, "rp%d", i); riposo[i] = pref.getUShort(k, 1500);
  }
  pref.end();
}
void salvaCfg() {
  pref.begin("carrello", false);
  pref.putUChar("id", mioId);
  for (int i = 0; i < PN_N_SERVO; i++) {
    char k[8];
    snprintf(k, sizeof k, "mn%d", i); pref.putUShort(k, limMin[i]);
    snprintf(k, sizeof k, "mx%d", i); pref.putUShort(k, limMax[i]);
    snprintf(k, sizeof k, "rp%d", i); pref.putUShort(k, riposo[i]);
  }
  pref.end();
}
void applicaLimiti(int ch, uint16_t mn, uint16_t mx, uint16_t rp) {
  if (ch < 0 || ch >= PN_N_SERVO) return;
  if (mn < 500) mn = 500; if (mx > 2500) mx = 2500; if (mn > mx) { uint16_t t = mn; mn = mx; mx = t; }
  if (rp < mn) rp = mn; if (rp > mx) rp = mx;
  limMin[ch] = mn; limMax[ch] = mx; riposo[ch] = rp;
}
void vaiARiposo() {
  for (int i = 0; i < PN_N_SERVO; i++) bersaglio[i] = riposo[i];
  nuovoBersaglio = true;
}

// ---------- radio ----------
void suRicezione(const esp_now_recv_info_t *info, const uint8_t *d, int len) {
  if (len < (int)sizeof(PnIntestazione)) return;
  const PnIntestazione *h = (const PnIntestazione *)d;
  if (h->magia[0] != 'P' || h->magia[1] != 'N' || h->versione != PN_VERSIONE) return;
  if (!regiaNota) { memcpy(macRegia, info->src_addr, 6); regiaNota = true; }
  if (info->rx_ctrl) ultimoRssi = info->rx_ctrl->rssi;
  if (h->tipo == PN_POSIZIONI) {
    int off = sizeof(PnIntestazione);
    for (int v = 0; v < h->n_voci && off + 2 <= len; v++) {
      uint8_t id = d[off], l = d[off + 1];
      if (off + 2 + l > len) break;
      if (id == mioId && mioId != 0 && l == 2 * PN_N_SERVO) {
        uint16_t us[PN_N_SERVO];
        memcpy(us, d + off + 2, sizeof us);          // copia: i dati possono non essere allineati
        for (int i = 0; i < PN_N_SERVO; i++) bersaglio[i] = us[i] ? us[i] : (uint16_t)posA[i];
        nuovoBersaglio = true;
        ultimoSeq = h->seq;
        tUltimoPacchetto = millis();
      }
      off += 2 + l;
    }
  } else if (h->tipo == PN_CONFIG && len >= (int)sizeof(PnConfig)) {
    const PnConfig *c = (const PnConfig *)d;
    if (c->id == mioId && mioId != 0 && !cfgPendente) { cfgRicevuta = *c; cfgPendente = true; }
  }
}

void inviaStato() {
  if (!regiaNota || mioId == 0) return;
  if (!esp_now_is_peer_exist(macRegia)) {
    esp_now_peer_info_t p = {}; memcpy(p.peer_addr, macRegia, 6); p.channel = PN_CANALE; p.encrypt = false;
    esp_now_add_peer(&p);
  }
  PnStato s = {};
  s.h.magia[0] = 'P'; s.h.magia[1] = 'N'; s.h.versione = PN_VERSIONE; s.h.tipo = PN_STATO; s.h.t_ms = millis();
  s.id = mioId; s.tipo_disp = 1; s.batteria_mv = battMv; s.rssi = ultimoRssi; s.ultimo_seq = ultimoSeq;
  s.flag = ((millis() - tUltimoPacchetto > PN_TIMEOUT_MS) ? 1 : 0) | ((battMv && battMv < BATT_BASSA_MV) ? 2 : 0);
  esp_now_send(macRegia, (const uint8_t *)&s, sizeof s);
}

// ---------- console USB ----------
String riga;
void aiuto() {
  Serial.println(F("Comandi:\n  id <n>                 numero del carrello (1..31)\n"
                   "  limiti <ch> <min> <max> <riposo>   in microsecondi, ch 0..7\n"
                   "  prova <ch> <us>        muove un servo (dentro i limiti)\n"
                   "  riposo                 tutti i servo a riposo\n"
                   "  mostra                 configurazione e stato\n"
                   "  salva                  memorizza la configurazione"));
}
void mostra() {
  Serial.printf("carrello id=%d  MAC=%s  pile=%u mV  radio=%s\n", mioId, WiFi.macAddress().c_str(), battMv,
                (millis() - tUltimoPacchetto < PN_TIMEOUT_MS) ? "ok" : "assente");
  for (int i = 0; i < PN_N_SERVO; i++)
    Serial.printf("  %d %-13s pin %2d  min %4u  max %4u  riposo %4u  ora %4.0f\n", i, NOME_SERVO[i], PIN_SERVO[i],
                  limMin[i], limMax[i], riposo[i], posAtt[i]);
}
void comando(String s) {
  s.trim(); if (!s.length()) return;
  int a, b, c, d;
  if (s.startsWith("id ")) { mioId = s.substring(3).toInt(); Serial.printf("id = %d (ricorda: salva)\n", mioId); }
  else if (sscanf(s.c_str(), "limiti %d %d %d %d", &a, &b, &c, &d) == 4) { applicaLimiti(a, b, c, d); Serial.println("ok (ricorda: salva)"); }
  else if (sscanf(s.c_str(), "prova %d %d", &a, &b) == 2 && a >= 0 && a < PN_N_SERVO) { bersaglio[a] = b; nuovoBersaglio = true; tUltimoPacchetto = millis(); }
  else if (s == "riposo") vaiARiposo();
  else if (s == "mostra") mostra();
  else if (s == "salva") { salvaCfg(); Serial.println("salvato"); }
  else aiuto();
}

// ---------- setup / loop ----------
void setup() {
  Serial.begin(115200);
  pinMode(PIN_LED, OUTPUT);
  caricaCfg();
  for (int i = 0; i < PN_N_SERVO; i++) { posAtt[i] = posDa[i] = posA[i] = riposo[i]; bersaglio[i] = riposo[i]; }
  for (int i = 0; i < 6; i++) ledcAttach(PIN_SERVO[i], 50, LEDC_BIT);
  mcpwmInit(PIN_SERVO[6], PIN_SERVO[7]);
  for (int i = 0; i < PN_N_SERVO; i++) scriviServo(i, riposo[i]);
  analogReadResolution(12);

  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  esp_wifi_set_channel(PN_CANALE, WIFI_SECOND_CHAN_NONE);
  if (esp_now_init() != ESP_OK) { Serial.println("ESP-NOW non partito"); }
  esp_now_register_recv_cb(suRicezione);
  Serial.printf("Carrello pronto. id=%d MAC=%s  (scrivi 'aiuto')\n", mioId, WiFi.macAddress().c_str());
}

void loop() {
  uint32_t ora = millis();
  // nuovo bersaglio: interpolazione lineare in 20 ms (un pacchetto a 50 Hz)
  if (nuovoBersaglio) {
    nuovoBersaglio = false;
    for (int i = 0; i < PN_N_SERVO; i++) { posDa[i] = posAtt[i]; posA[i] = bersaglio[i]; }
    tInterp = ora;
  }
  static uint32_t tServo = 0;
  if (ora - tServo >= 5) {            // 200 Hz
    tServo = ora;
    float f = (ora - tInterp) / 20.0f; if (f > 1) f = 1;
    for (int i = 0; i < PN_N_SERVO; i++) { posAtt[i] = posDa[i] + (posA[i] - posDa[i]) * f; scriviServo(i, posAtt[i]); }
  }
  // configurazione ricevuta via radio
  if (cfgPendente) {
    if (cfgRicevuta.cmd == PN_CFG_LIMITI) applicaLimiti(cfgRicevuta.canale, cfgRicevuta.minimo, cfgRicevuta.massimo, cfgRicevuta.riposo);
    else if (cfgRicevuta.cmd == PN_CFG_SALVA) salvaCfg();
    else if (cfgRicevuta.cmd == PN_CFG_RIPOSO) vaiARiposo();
    cfgPendente = false;
  }
  // pile, stato, LED
  if (ora - tStato >= 500) {
    tStato = ora;
    battMv = (uint16_t)(analogReadMilliVolts(PIN_BATT) * K_BATT);
    inviaStato();
  }
  bool radioOk = (ora - tUltimoPacchetto) < PN_TIMEOUT_MS;
  bool pileBasse = battMv && battMv < BATT_BASSA_MV;
  uint32_t periodo = pileBasse ? 200 : (radioOk ? 1000 : 2000);
  digitalWrite(PIN_LED, (ora % periodo) < (radioOk ? periodo / 2 : 100));
  // console
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { comando(riga); riga = ""; } else if (riga.length() < 80) riga += ch;
  }
}
