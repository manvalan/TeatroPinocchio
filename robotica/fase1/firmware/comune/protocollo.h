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
  // ponte corsia
  PN_CFG_AZZERA  = 10, // le lunghezze attuali dei cavi e la posizione del ponte valgono v[0..3]
  PN_CFG_HOMING  = 11, // il ponte cerca il finecorsa davanti
  PN_CFG_ABILITA = 12, // v[0] = 1 accende i motori, 0 li spegne
};

#define PN_ID_PONTE_MIN 65    // ponti corsia: id 65..68
// flag dello stato del ponte
#define PN_F_SENZA_RADIO 1
#define PN_F_PILE_BASSE  2
#define PN_F_EMERGENZA   4
#define PN_F_AZZERATO    8
#define PN_F_HOMING_OK   16
#define PN_F_INCEPPATO   32
#define PN_F_ABILITATO   64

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
// Ponte corsia (id 65..68): 4 x int32 in centesimi di millimetro:
//   lunghezza cavo sx, cavo dx, cavo centrale, posizione del ponte (0 = finecorsa davanti).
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
struct PnVocePonte {
  uint8_t  id;
  uint8_t  len;        // = 16
  int32_t  v[4];
};
struct PnConfigPonte {
  PnIntestazione h;    // tipo = PN_CONFIG
  uint8_t  id;
  uint8_t  cmd;        // PN_CFG_AZZERA / HOMING / ABILITA
  int32_t  v[4];
};
struct PnStato {
  PnIntestazione h;    // n_voci = 0
  uint8_t  id;
  uint8_t  tipo_disp;  // 1 = carrello, 2 = ponte corsia
  uint16_t batteria_mv;  // carrello: pile; ponte: 0
  int8_t   rssi;
  uint16_t ultimo_seq;
  uint8_t  flag;       // bit0: senza radio, bit1: pile scariche
};
#pragma pack(pop)
