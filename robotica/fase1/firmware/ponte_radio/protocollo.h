// Protocollo radio ESP-NOW delle marionette robotiche (v1).
// Tutti i numeri sono little-endian. Un pacchetto ESP-NOW v1 porta al massimo 250 byte.
#pragma once
#include <stdint.h>

#define PN_CANALE        1      // canale Wi-Fi fisso per tutti (1, 6 o 11)
#define PN_VERSIONE      1
#define PN_N_SERVO       8
#define PN_TIMEOUT_MS    500    // senza pacchetti per questo tempo: si tiene la posizione

enum : uint8_t {
  PN_POSIZIONI = 1,   // regia -> tutti (broadcast, 50 volte al secondo)
  PN_CONFIG    = 2,   // regia -> un dispositivo (taratura)
  PN_STATO     = 16,  // dispositivo -> regia (ogni 500 ms)
};

// Comandi di configurazione
enum : uint8_t {
  PN_CFG_LIMITI = 1,  // canale, minimo, massimo, riposo (microsecondi)
  PN_CFG_SALVA  = 2,  // salva in memoria permanente
  PN_CFG_RIPOSO = 3,  // porta tutti i servo in posizione di riposo
};

#pragma pack(push, 1)
struct PnIntestazione {
  char     magia[2];   // 'P','N'
  uint8_t  versione;
  uint8_t  tipo;
  uint16_t seq;
  uint32_t t_ms;       // tempo di regia
  uint8_t  n_voci;     // solo per PN_POSIZIONI
};
// Ogni voce: id dispositivo, lunghezza dati, dati.
// Carrello (id 1..31): 8 x uint16 microsecondi (0 = lascia com'e').
// Ponte corsia (id 65..68): riservato alla fase 2.
struct PnVoceCarrello {
  uint8_t  id;
  uint8_t  len;        // = 16
  uint16_t us[PN_N_SERVO];
};
struct PnConfig {
  PnIntestazione h;    // n_voci = 0
  uint8_t  id;
  uint8_t  cmd;
  uint8_t  canale;
  uint16_t minimo, massimo, riposo;
};
struct PnStato {
  PnIntestazione h;    // n_voci = 0
  uint8_t  id;
  uint8_t  tipo_disp;  // 1 = carrello
  uint16_t batteria_mv;
  int8_t   rssi;
  uint16_t ultimo_seq;
  uint8_t  flag;       // bit0: senza radio, bit1: pile scariche
};
#pragma pack(pop)
