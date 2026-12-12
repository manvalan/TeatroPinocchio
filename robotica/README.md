# Marionette robotiche

Sistema per animare le marionette di Pinocchio: ogni filo è tirato da un microservo su un
**carrello-bilancino** (uno per personaggio, stampato in 3D), il carrello è sospeso a **3 cavi**
su un **ponte corsia mobile** (4 corsie, fino a 4 personaggi in scena), tutti gli ESP32-C6 sono
collegati via **ESP-NOW** e un **Raspberry Pi** fa da regia.

## Documenti (`guide/`)
- `Proposta_marionette_robotiche.pdf` – architettura, scelte, costi, piano in 4 fasi
- `Specifiche_PCB_marionette_robotiche.pdf` – scheda carrello (ESP32-C6-MINI-1) e scheda ponte (ESP32-C6-WROOM-1)
- `Disegno_massima_carrello_ponte.pdf` – vista d'insieme, ponte, carrello
- `Guida_fase1_carrello_Pinocchio.pdf` – stampa, montaggio, firmware e taratura della fase 1
- `Guida_fase3_regia.pdf` – copione delle scene, prova a secco, anteprima, regia dal tablet
- `Guida_fase2_ponte_corsia.pdf` – telaio di legno quotato (viste e distinta di taglio), ponte corsia, firmware e messa in servizio

## Fase 1 – carrello di Pinocchio (`fase1/`)
| Cartella | Contenuto |
|---|---|
| `3mf/` | piatto di stampa PETG per Bambu Studio |
| `stl/` | pezzi singoli orientati per la stampa |
| `sorgenti/` | modello parametrico (`carrello.py`, quote di servo e corno in testa), `export.py`, `assieme.py` (controllo interferenze) |
| `firmware/carrello` | ESP32-C6: 8 servo (6 LEDC + 2 MCPWM), ESP-NOW, pile, console USB |
| `firmware/ponte_radio` | ESP32-C6 sulla USB del Pi: righe di testo ↔ pacchetto broadcast a 50 Hz |
| `regia/` | `prova_carrello.py`: cursori, gesti e taratura (Python + tkinter + pyserial) |

## Fase 2 – ponte corsia e telaio (`fase2/`)
| Cartella | Contenuto |
|---|---|
| `3mf/` | A2 testate (con supporti), A3 argani e supporti, A4 cremagliere e supporto scheda |
| `stl/` | pezzi singoli; `_xN` = quantità per un ponte |
| `sorgenti/` | `ponte.py` parametrico, `assieme_ponte.py`, `export_ponte.py`, `guida/` (disegni del telaio e PDF) |
| `firmware/ponte_corsia` | ESP32-C6-WROOM-1: 4 TMC2209 (UART), FastAccelStepper, homing, emergenza |
| `regia/` | `cinematica.py` (3 cavi + modo quinta), `teatro.json` (misure), `prova_ponte.py` |

## Fase 3 – regia (`fase3/`)
| File | Contenuto |
|---|---|
| `regia/regia.py` | programma di regia sul Pi: scene a 50 Hz, audio, pausa, stop e ritorno in culla, pagina web per il tablet (porta 8080) |
| `regia/copione.py`, `regia/motore.py` | lettura del copione (cm visti dal pubblico) e prova a secco (limiti, velocità, distanza fra ponti) |
| `regia/anteprima.py` | GIF animata di una scena senza hardware |
| `regia/scene/` | scena di esempio; gli audio vanno in `scene/audio/` |
| `regia/tarature/` | una taratura per ognuno degli 8 personaggi |

`firmware/` e `regia/` in `fase3` sono la versione più recente.

Rigenerare i modelli: `pip install manifold3d trimesh matplotlib` poi, da `fase1/sorgenti`, `python3 export.py` (scrive in `out/`).

Nota: il firmware non è stato compilato nell'ambiente in cui è stato scritto (toolchain non scaricabile): compilarlo con Arduino IDE 2, core esp32 3.x, scheda "ESP32C6 Dev Module".
