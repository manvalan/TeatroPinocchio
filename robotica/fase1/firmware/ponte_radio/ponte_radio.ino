// Firmware del PONTE RADIO (ESP32-C6 collegato via USB al Raspberry Pi), fase 1.
// Riceve righe di testo dalla USB e trasmette 50 volte al secondo un unico pacchetto
// ESP-NOW "per tutti" con le posizioni di ogni carrello. Inoltra al Pi lo stato ricevuto.
//
// Righe dalla regia (terminate da \n):
//   P <id> <us0> ... <us7>        posizioni del carrello <id> (0 = lascia com'e')
//   C <id> <ch> <min> <max> <rip> limiti di un servo
//   W <id>                        salva la configurazione sul carrello
//   R <id>                        porta il carrello a riposo
//   ?                             stato del ponte radio
// Righe verso la regia:
//   T <id> <pile_mV> <rssi> <ultimo_seq> <flag>
//   I <testo>                     informazioni
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include "protocollo.h"

const uint8_t BROADCAST[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
const int MAX_CARRELLI = 12;
const uint32_t SCADENZA_MS = 2000;   // una voce non aggiornata da 2 s non viene piu' trasmessa

struct Voce { uint8_t id; uint16_t us[PN_N_SERVO]; uint32_t t; };
Voce voci[MAX_CARRELLI];
uint16_t seq = 0;
uint32_t tTx = 0, nTx = 0, nErr = 0;

// coda stati ricevuti (dalla callback al loop)
volatile int qTesta = 0, qCoda = 0;
PnStato coda[16];

void suRicezione(const esp_now_recv_info_t *info, const uint8_t *d, int len) {
  if (len < (int)sizeof(PnStato)) return;
  const PnStato *s = (const PnStato *)d;
  if (s->h.magia[0] != 'P' || s->h.magia[1] != 'N' || s->h.tipo != PN_STATO) return;
  int n = (qTesta + 1) % 16;
  if (n != qCoda) { coda[qTesta] = *s; qTesta = n; }
}

Voce *trovaVoce(uint8_t id, bool crea) {
  for (auto &v : voci) if (v.id == id) return &v;
  if (!crea) return nullptr;
  for (auto &v : voci) if (v.id == 0 || millis() - v.t > 10 * SCADENZA_MS) { v.id = id; for (auto &u : v.us) u = 0; return &v; }
  return nullptr;
}

void inviaConfig(uint8_t id, uint8_t cmd, uint8_t ch = 0, uint16_t mn = 0, uint16_t mx = 0, uint16_t rp = 0) {
  PnConfig c = {};
  c.h.magia[0] = 'P'; c.h.magia[1] = 'N'; c.h.versione = PN_VERSIONE; c.h.tipo = PN_CONFIG; c.h.seq = seq; c.h.t_ms = millis();
  c.id = id; c.cmd = cmd; c.canale = ch; c.minimo = mn; c.massimo = mx; c.riposo = rp;
  for (int i = 0; i < 3; i++) { esp_now_send(BROADCAST, (const uint8_t *)&c, sizeof c); delay(3); }
}

void trasmetti() {
  uint8_t buf[250];
  PnIntestazione *h = (PnIntestazione *)buf;
  h->magia[0] = 'P'; h->magia[1] = 'N'; h->versione = PN_VERSIONE; h->tipo = PN_POSIZIONI;
  h->seq = ++seq; h->t_ms = millis(); h->n_voci = 0;
  int off = sizeof(PnIntestazione);
  for (auto &v : voci) {
    if (!v.id || millis() - v.t > SCADENZA_MS) continue;
    if (off + 2 + 2 * PN_N_SERVO > (int)sizeof buf) break;
    buf[off] = v.id; buf[off + 1] = 2 * PN_N_SERVO;
    memcpy(buf + off + 2, v.us, 2 * PN_N_SERVO);
    off += 2 + 2 * PN_N_SERVO; h->n_voci++;
  }
  if (h->n_voci == 0) return;
  if (esp_now_send(BROADCAST, buf, off) == ESP_OK) nTx++; else nErr++;
}

String riga;
void comando(String s) {
  s.trim(); if (!s.length()) return;
  char t = s[0];
  int v[10]; int n = 0;
  const char *p = s.c_str() + 1;
  while (n < 10) { char *e; long x = strtol(p, &e, 10); if (e == p) break; v[n++] = (int)x; p = e; }
  if (t == 'P' && n >= 2) {
    Voce *vo = trovaVoce(v[0], true); if (!vo) { Serial.println("I troppi carrelli"); return; }
    for (int i = 0; i < PN_N_SERVO; i++) vo->us[i] = (i + 1 < n) ? v[i + 1] : 0;
    vo->t = millis();
  } else if (t == 'C' && n == 5) inviaConfig(v[0], PN_CFG_LIMITI, v[1], v[2], v[3], v[4]);
  else if (t == 'W' && n == 1) inviaConfig(v[0], PN_CFG_SALVA);
  else if (t == 'R' && n == 1) inviaConfig(v[0], PN_CFG_RIPOSO);
  else if (t == '?') Serial.printf("I ponte radio MAC=%s canale=%d inviati=%lu errori=%lu\n", WiFi.macAddress().c_str(), PN_CANALE, nTx, nErr);
  else Serial.println("I comando non capito");
}

void setup() {
  Serial.begin(921600);
  for (auto &v : voci) v.id = 0;
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  esp_wifi_set_channel(PN_CANALE, WIFI_SECOND_CHAN_NONE);
  if (esp_now_init() != ESP_OK) Serial.println("I ESP-NOW non partito");
  esp_now_peer_info_t peer = {}; memcpy(peer.peer_addr, BROADCAST, 6); peer.channel = PN_CANALE; peer.encrypt = false;
  esp_now_add_peer(&peer);
  esp_now_register_recv_cb(suRicezione);
  Serial.printf("I ponte radio pronto MAC=%s\n", WiFi.macAddress().c_str());
}

void loop() {
  uint32_t ora = millis();
  if (ora - tTx >= 20) { tTx = ora; trasmetti(); }       // 50 Hz
  while (qCoda != qTesta) {
    PnStato s = coda[qCoda]; qCoda = (qCoda + 1) % 16;
    Serial.printf("T %u %u %d %u %u\n", s.id, s.batteria_mv, s.rssi, s.ultimo_seq, s.flag);
  }
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { comando(riga); riga = ""; } else if (riga.length() < 120) riga += ch;
  }
}
