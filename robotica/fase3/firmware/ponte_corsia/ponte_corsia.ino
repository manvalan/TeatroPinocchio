// Firmware del PONTE CORSIA (ESP32-C6-WROOM-1), fase 2.
// Arduino IDE: scheda "ESP32C6 Dev Module", "USB CDC On Boot: Enabled", core esp32 3.x.
// Librerie: FastAccelStepper (gin66), TMCStepper (teemuatlut).
// 4 motori: 0 = cavo sx, 1 = cavo dx, 2 = cavo centrale, 3 = scorrimento del ponte.
// Riceve via ESP-NOW le lunghezze dei cavi e la posizione del ponte (centesimi di mm) 50 volte
// al secondo e le insegue. Console USB (115200): "aiuto".
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <Preferences.h>
#include <FastAccelStepper.h>
#include <TMCStepper.h>
#include "protocollo.h"

// ---------- pin (vedi Specifiche PCB, scheda ponte) ----------
const int PIN_STEP[4] = {18, 19, 20, 21};
const int PIN_DIR[4]  = {22, 23, 14, 3};
const int PIN_EN = 2;           // attivo basso, pull-up esterno: motori spenti all'accensione
const int PIN_TX = 6, PIN_RX = 7;
const int PIN_FINECORSA = 0;    // finecorsa davanti e dietro in serie, NC: alto = premuto
const int PIN_EMERG = 1;        // fotoaccoppiatore: basso = 24 V presenti, alto = emergenza

// ---------- meccanica ----------
const float MICROPASSI = 16;
const float PASSI_GIRO = 200 * MICROPASSI;
const float MM_GIRO_TAMBURO = 3.14159265f * 30.0f;   // tamburo D30
const float MM_GIRO_PIGNONE = 3.14159265f * 24.0f;   // pignone z16 m1,5
float passiMm[4] = {PASSI_GIRO / MM_GIRO_TAMBURO, PASSI_GIRO / MM_GIRO_TAMBURO, PASSI_GIRO / MM_GIRO_TAMBURO, PASSI_GIRO / MM_GIRO_PIGNONE};
int8_t verso[4] = {1, 1, 1, 1};            // da invertire se un motore gira al contrario (comando "verso")
const float VMAX_MM_S[4] = {400, 400, 400, 200};
const float ACC_MM_S2[4] = {3000, 3000, 3000, 1500};
const uint16_t CORRENTE_MA[4] = {800, 800, 800, 700};
const float R_SENSE = 0.11f;               // BigTreeTech TMC2209 V1.3
const float CORSA_PONTE_MM = 420;          // corsa massima dal finecorsa davanti

// ---------- stato ----------
FastAccelStepperEngine engine;
FastAccelStepper *mot[4] = {nullptr};
HardwareSerial &UART_TMC = Serial1;
TMC2209Stepper *drv[4];
Preferences pref;
uint8_t mioId = 0;
uint8_t sogliaStall = 0;                   // 0 = rilevamento inceppamenti spento
volatile bool nuovo = false;
volatile int32_t bersaglio[4];             // centesimi di mm
volatile bool cfgPendente = false;
PnConfigPonte cfg;
uint32_t tUltimo = 0, tStato = 0;
volatile uint16_t ultimoSeq = 0; volatile int8_t ultimoRssi = 0;
uint8_t macRegia[6]; volatile bool regiaNota = false;
bool abilitato = false, azzerato = false, homingOk = false, inceppato = false;
enum { NORMALE, HOMING_CERCA, HOMING_STACCA } fase = NORMALE;

int32_t mmCentToPassi(int m, int32_t v) { return (int32_t)lroundf(v / 100.0f * passiMm[m]) * verso[m]; }
float passiToMm(int m, int32_t p) { return p / passiMm[m] * verso[m]; }

void abilita(bool on) {
  abilitato = on && digitalRead(PIN_EMERG) == LOW;
  digitalWrite(PIN_EN, abilitato ? LOW : HIGH);
  if (!abilitato) for (auto m : mot) if (m) m->forceStop();
}

// ---------- radio ----------
void suRicezione(const esp_now_recv_info_t *info, const uint8_t *d, int len) {
  if (len < (int)sizeof(PnIntestazione)) return;
  PnIntestazione h; memcpy(&h, d, sizeof h);
  if (h.magia[0] != 'P' || h.magia[1] != 'N' || h.versione != PN_VERSIONE) return;
  if (!regiaNota) { memcpy(macRegia, info->src_addr, 6); regiaNota = true; }
  if (info->rx_ctrl) ultimoRssi = info->rx_ctrl->rssi;
  if (h.tipo == PN_POSIZIONI) {
    int off = sizeof(PnIntestazione);
    for (int k = 0; k < h.n_voci && off + 2 <= len; k++) {
      uint8_t id = d[off], l = d[off + 1];
      if (off + 2 + l > len) break;
      if (id == mioId && mioId && l == 16) {
        int32_t v[4]; memcpy(v, d + off + 2, 16);
        for (int i = 0; i < 4; i++) bersaglio[i] = v[i];
        nuovo = true; ultimoSeq = h.seq; tUltimo = millis();
      }
      off += 2 + l;
    }
  } else if (h.tipo == PN_CONFIG && len >= (int)sizeof(PnConfigPonte)) {
    PnConfigPonte c; memcpy(&c, d, sizeof c);
    if (c.id == mioId && mioId && !cfgPendente) { cfg = c; cfgPendente = true; }
  }
}

void inviaStato() {
  if (!regiaNota || !mioId) return;
  if (!esp_now_is_peer_exist(macRegia)) {
    esp_now_peer_info_t p = {}; memcpy(p.peer_addr, macRegia, 6); p.channel = PN_CANALE; esp_now_add_peer(&p);
  }
  PnStato s = {};
  s.h.magia[0] = 'P'; s.h.magia[1] = 'N'; s.h.versione = PN_VERSIONE; s.h.tipo = PN_STATO; s.h.t_ms = millis();
  s.id = mioId; s.tipo_disp = 2; s.rssi = ultimoRssi; s.ultimo_seq = ultimoSeq;
  s.flag = ((millis() - tUltimo > PN_TIMEOUT_MS) ? PN_F_SENZA_RADIO : 0) | (digitalRead(PIN_EMERG) ? PN_F_EMERGENZA : 0) |
           (azzerato ? PN_F_AZZERATO : 0) | (homingOk ? PN_F_HOMING_OK : 0) | (inceppato ? PN_F_INCEPPATO : 0) | (abilitato ? PN_F_ABILITATO : 0);
  esp_now_send(macRegia, (const uint8_t *)&s, sizeof s);
}

// ---------- inseguimento dei bersagli ----------
void insegui() {
  for (int i = 0; i < 4; i++) {
    if (i < 3 && !azzerato) continue;
    if (i == 3 && !homingOk) continue;
    int32_t b = bersaglio[i];
    if (i == 3) { int32_t lim = (int32_t)(CORSA_PONTE_MM * 100); if (b < 0) b = 0; if (b > lim) b = lim; }
    int32_t t = mmCentToPassi(i, b);
    int32_t delta = labs(t - mot[i]->getCurrentPosition());
    // velocita' tale da arrivare in circa un periodo (20 ms), con un margine, entro i limiti
    float v = delta / 0.02f * 1.3f, vmax = VMAX_MM_S[i] * passiMm[i];
    if (v < 50) v = 50; if (v > vmax) v = vmax;
    mot[i]->setSpeedInHz((uint32_t)v);
    mot[i]->setAcceleration((int32_t)(ACC_MM_S2[i] * passiMm[i]));
    mot[i]->moveTo(t);
  }
}

// ---------- configurazione ----------
void carica() {
  pref.begin("ponte", true);
  mioId = pref.getUChar("id", 0); sogliaStall = pref.getUChar("sg", 0);
  for (int i = 0; i < 4; i++) { char k[4] = {'v', char('0' + i), 0}; verso[i] = pref.getChar(k, 1); }
  pref.end();
}
void salva() {
  pref.begin("ponte", false);
  pref.putUChar("id", mioId); pref.putUChar("sg", sogliaStall);
  for (int i = 0; i < 4; i++) { char k[4] = {'v', char('0' + i), 0}; pref.putChar(k, verso[i]); }
  pref.end();
}

String riga;
void aiuto() {
  Serial.println(F("Comandi:\n  id <65..68>         numero del ponte\n  verso <m> <1|-1>    senso del motore m (0 sx,1 dx,2 centrale,3 ponte)\n"
                   "  stall <0..255>      soglia inceppamenti (0 = spento)\n  abilita <0|1>       motori accesi/spenti\n"
                   "  homing              cerca il finecorsa davanti\n  muovi <m> <mm>      sposta un motore di <mm> (prova)\n"
                   "  mostra              stato\n  salva               memorizza id, versi e soglia"));
}
void mostra() {
  Serial.printf("ponte id=%d MAC=%s abil=%d azzerato=%d homing=%d emergenza=%d finecorsa=%d radio=%s\n", mioId,
                WiFi.macAddress().c_str(), abilitato, azzerato, homingOk, digitalRead(PIN_EMERG), digitalRead(PIN_FINECORSA),
                (millis() - tUltimo < PN_TIMEOUT_MS) ? "ok" : "assente");
  for (int i = 0; i < 4; i++)
    Serial.printf("  motore %d: %.2f mm  verso %d  SG=%u\n", i, passiToMm(i, mot[i]->getCurrentPosition()), verso[i], drv[i]->SG_RESULT());
}
void comando(String s) {
  s.trim(); if (!s.length()) return;
  int a, b; float f;
  if (s.startsWith("id ")) mioId = s.substring(3).toInt();
  else if (sscanf(s.c_str(), "verso %d %d", &a, &b) == 2 && a >= 0 && a < 4) verso[a] = b < 0 ? -1 : 1;
  else if (sscanf(s.c_str(), "stall %d", &a) == 1) { sogliaStall = a; for (auto d : drv) d->SGTHRS(sogliaStall); }
  else if (sscanf(s.c_str(), "abilita %d", &a) == 1) abilita(a);
  else if (s == "homing") { if (abilitato) fase = HOMING_CERCA; }
  else if (sscanf(s.c_str(), "muovi %d %f", &a, &f) == 2 && a >= 0 && a < 4 && abilitato) {
    mot[a]->setSpeedInHz((uint32_t)(30 * passiMm[a])); mot[a]->setAcceleration((int32_t)(500 * passiMm[a]));
    mot[a]->move((int32_t)(f * passiMm[a]) * verso[a]);
  }
  else if (s == "mostra") mostra();
  else if (s == "salva") { salva(); Serial.println("salvato"); }
  else aiuto();
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_EN, OUTPUT); digitalWrite(PIN_EN, HIGH);
  pinMode(PIN_FINECORSA, INPUT_PULLUP);
  pinMode(PIN_EMERG, INPUT_PULLUP);
  carica();
  engine.init();
  for (int i = 0; i < 4; i++) {
    mot[i] = engine.stepperConnectToPin(PIN_STEP[i]);
    if (!mot[i]) { Serial.printf("motore %d: pin STEP non disponibile\n", i); continue; }
    mot[i]->setDirectionPin(PIN_DIR[i]);
    mot[i]->setAutoEnable(false);
  }
  UART_TMC.begin(115200, SERIAL_8N1, PIN_RX, PIN_TX);
  for (int i = 0; i < 4; i++) {
    drv[i] = new TMC2209Stepper(&UART_TMC, R_SENSE, i);     // indirizzi 0..3 da MS1/MS2
    drv[i]->begin(); drv[i]->toff(4); drv[i]->rms_current(CORRENTE_MA[i]); drv[i]->microsteps(MICROPASSI);
    drv[i]->pwm_autoscale(true); drv[i]->en_spreadCycle(false);   // StealthChop: silenzioso
    drv[i]->TCOOLTHRS(0xFFFFF); drv[i]->SGTHRS(sogliaStall);
  }
  WiFi.mode(WIFI_STA); WiFi.setSleep(false);
  esp_wifi_set_channel(PN_CANALE, WIFI_SECOND_CHAN_NONE);
  if (esp_now_init() != ESP_OK) Serial.println("ESP-NOW non partito");
  esp_now_register_recv_cb(suRicezione);
  Serial.printf("Ponte pronto. id=%d MAC=%s (scrivi 'aiuto')\n", mioId, WiFi.macAddress().c_str());
}

void loop() {
  uint32_t ora = millis();
  // emergenza: senza 24 V la posizione dei cavi non e' piu' sicura -> va rifatto l'azzeramento
  if (digitalRead(PIN_EMERG) == HIGH) {
    if (abilitato || azzerato) { abilita(false); azzerato = false; Serial.println("EMERGENZA: motori spenti, rifare l'azzeramento"); }
  }
  // configurazione ricevuta via radio
  if (cfgPendente) {
    if (cfg.cmd == PN_CFG_ABILITA) abilita(cfg.v[0] != 0);
    else if (cfg.cmd == PN_CFG_HOMING && abilitato) fase = HOMING_CERCA;
    else if (cfg.cmd == PN_CFG_AZZERA) {
      for (int i = 0; i < 3; i++) { mot[i]->setCurrentPosition(mmCentToPassi(i, cfg.v[i])); bersaglio[i] = cfg.v[i]; }
      azzerato = true; inceppato = false;
    }
    cfgPendente = false;
  }
  // homing del ponte
  if (fase == HOMING_CERCA) {
    if (!mot[3]->isRunning()) { mot[3]->setSpeedInHz((uint32_t)(20 * passiMm[3])); mot[3]->setAcceleration((int32_t)(300 * passiMm[3])); mot[3]->runBackward(); }
    if (digitalRead(PIN_FINECORSA) == HIGH) {
      mot[3]->forceStop(); mot[3]->setCurrentPosition(0);
      mot[3]->move((int32_t)(5 * passiMm[3]) * verso[3]); fase = HOMING_STACCA;
    }
  } else if (fase == HOMING_STACCA) {
    if (!mot[3]->isRunning()) { mot[3]->setCurrentPosition(mmCentToPassi(3, 500)); bersaglio[3] = 500; homingOk = true; fase = NORMALE; }
  } else {
    // finecorsa toccato fuori dall'homing: fermo tutto
    if (homingOk && digitalRead(PIN_FINECORSA) == HIGH && mot[3]->isRunning()) { mot[3]->forceStop(); homingOk = false; Serial.println("finecorsa: rifare homing"); }
    bool radioOk = ora - tUltimo < PN_TIMEOUT_MS;
    if (abilitato && radioOk && nuovo) { nuovo = false; insegui(); }
    if (!radioOk) for (auto m : mot) if (m && m->isRunning()) m->stopMove();   // senza regia: rallenta e si ferma
  }
  // inceppamenti (StallGuard via UART)
  static uint32_t tSg = 0;
  if (sogliaStall && abilitato && ora - tSg > 100) {
    tSg = ora;
    for (int i = 0; i < 3; i++)
      if (mot[i]->isRunning() && drv[i]->SG_RESULT() < sogliaStall) { inceppato = true; for (auto m : mot) m->forceStop(); Serial.printf("inceppamento motore %d\n", i); }
  }
  if (ora - tStato >= 500) { tStato = ora; inviaStato(); }
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { comando(riga); riga = ""; } else if (riga.length() < 80) riga += ch;
  }
}
