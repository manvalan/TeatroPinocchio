# Teatro di Pinocchio – marionette stampate in 3D

Marionette snodabili a fili per il teatrino di Pinocchio, pensate per essere manovrate da ragazzi di circa 10 anni: leggere, robuste, con un controllo semplice (bilancino) e fili che non si aggrovigliano.

Stampante di riferimento: **Bambu Lab X1 Carbon con AMS** (piano 256 × 256 mm). Materiali: PLA per i personaggi, PETG per perni e bilancino.

![Galleria dei personaggi](immagini/personaggi/galleria_personaggi.png)

## Personaggi

| Personaggio | Altezza | Colori AMS | File a colori | File bianco da dipingere |
|---|---|---|---|---|
| Pinocchio (3 nasi intercambiabili) | 18 cm | Beige, Brown, Red, Blue | `2b_pinocchio_multicolore_PLA.3mf` | `2_pinocchio_corpo_PLA.3mf` |
| Geppetto | 19,5 cm | Beige, Brown, Black, Jade White | `5_geppetto_multicolore_PLA.3mf` | `5w_geppetto_bianco_da_dipingere_PLA.3mf` |
| Grillo Parlante (stecca a 3 fili) | 7 cm | Bright Green, Black, Jade White | `6_grillo_multicolore_PLA.3mf` + `6b_grillo_stecca_PETG.3mf` | `6w_grillo_bianco_da_dipingere_PLA.3mf` |
| Gatto | 16,5 cm | Black, Blue, Jade White | `7_gatto_multicolore_PLA.3mf` | `7w_gatto_bianco_da_dipingere_PLA.3mf` |
| Volpe | 17,5 cm | Orange, Brown, Black, Jade White | `8_volpe_multicolore_PLA.3mf` | `8w_volpe_bianco_da_dipingere_PLA.3mf` |
| Fata Turchina (5 fili) | 19 cm | Blue, Beige, Jade White, Red | `9_fata_multicolore_PLA.3mf` | `9w_fata_bianco_da_dipingere_PLA.3mf` |
| Mangiafuoco | 20 cm | Red, Black, Brown, Beige | `10_mangiafuoco_multicolore_PLA.3mf` | `10w_mangiafuoco_bianco_da_dipingere_PLA.3mf` |
| Lucignolo | 19 cm | Red, Bright Green, Brown, Beige | `11_lucignolo_multicolore_PLA.3mf` | `11w_lucignolo_bianco_da_dipingere_PLA.3mf` |

Ogni personaggio esiste in due versioni: **a colori** (stampata con l'AMS, massimo 4 colori a personaggio) e **bianca**, da dipingere con colori acrilici insieme ai ragazzi.

## Colori AMS

Tutti i personaggi usano gli stessi 8 filamenti **Bambu Lab PLA Basic**:

| Colore | Codice |
|---|---|
| Beige | 10201 |
| Brown | 10800 |
| Red | 10200 |
| Jade White | 10100 |
| Black | 10101 |
| Orange | 10300 |
| Bright Green | 10503 |
| Blue | 10601 |

I file `.3mf` a colori sono progetti Bambu Studio con il filamento già assegnato a ogni parte. Se qualche colore non comparisse, in `stl_colori/` ci sono gli STL già divisi per colore da assegnare a mano.

## Ordine di stampa

1. **`1_provino_snodo.3mf`** – piccolo provino con tre giochi (0,2 / 0,3 / 0,4 mm) per controllare che gli snodi girino bene con la propria stampante.
2. **Pinocchio** – `2b_…` a colori oppure `2_…` bianco da dipingere.
3. **`3_bilancino_e_perni_PETG.3mf`** – bilancino di controllo e 14 perni a scatto (6 per la marionetta, 3 per il bilancino, 5 di scorta). Va ristampato per ogni personaggio.
4. **`4_dima_anellini_filo.3mf`** – dima per misurare, tagliare e piegare gli anellini di filo.
5. Gli altri personaggi, file da **5** a **11** (più `6b` per la stecca del Grillo).

Impostazioni consigliate: PLA layer 0,16 mm (teste e nasi anche 0,12), riempimento 15 % gyroid; PETG layer 0,20 mm, perni 100 %, bilancino 30 %. Nessun pezzo richiede supporti. I dettagli sono nelle guide PDF.

## Snodi

- **Gioco 0,3 mm** su tutti gli snodi (linguetta 4,0 mm, foro 4,3 mm).
- **Perni a scatto in PETG** (Ø 4 mm) a **gomiti, anche e ginocchia**, con fermo che limita la piega (le ginocchia vanno da 0 a 110°).
- **Anellini di fil di ferro Ø 1 mm saldati a stagno** a **collo, spalle e polsi**, al posto dei cordini: si preparano con la dima (file 4) e passano negli occhielli da 4 mm.

![Collo e spalle](immagini/schemi/graffette_collo_spalle.png)

## Controllo a bilancino

Ogni marionetta si manovra con un bilancino stampato (asta, barra della testa, bilanciere delle ginocchia, gancio per appenderla, pettine fermafili). I fili sono 6:

- 2 alla testa (all'altezza delle orecchie),
- 1 unico filo ad anello per le due mani,
- 1 alla schiena,
- 2 alle ginocchia, sul bilanciere che si fa dondolare per camminare.

Eccezioni: la **Fata** ha un 5° filo all'orlo della gonna, il **Grillo** si muove con una stecca a 3 fili.

![Schema dei fili](immagini/schemi/schema_fili.png)

## Contenuto della repository

| Cartella | Contenuto |
|---|---|
| `stampa/` | File `.3mf` pronti per Bambu Studio, numerati nell'ordine di stampa |
| `stl/<personaggio>/` | STL singoli di ogni pezzo (anche `bilancino/`, `comuni/` perno, `dima/`, `provino/`) |
| `stl_colori/<personaggio>/<pezzo>/` | STL divisi per colore AMS, di riserva |
| `guide/` | Piano delle marionette e guide di stampa e montaggio in PDF |
| `immagini/personaggi/` | Anteprime a colori, retro, versione dipinta, gallerie |
| `immagini/piatti/` | Disposizione dei pezzi sui piatti di stampa |
| `immagini/schemi/` | Schemi di fili, bilancino, snodi, dima, nasi |
| `sorgenti/` | Script Python che generano i modelli (Pinocchio e bilancino) |
| `sorgenti/personaggi/` | Script degli altri personaggi e dei 3MF multicolore |
| `sorgenti/piano/` | Generatore del PDF del piano |

## Guide

- [Piano delle marionette](guide/Piano_marionette_Pinocchio.pdf) – il progetto spiegato in modo semplice (per maestra e genitori).
- [Guida stampa e montaggio di Pinocchio](guide/Guida_stampa_montaggio_Pinocchio.pdf)
- [Guida stampa e montaggio degli altri personaggi](guide/Guida_stampa_montaggio_altri_personaggi.pdf) – con la sezione per colorarli.

## Rigenerare i modelli

I modelli sono generati con Python (manifold3d, trimesh):

```
pip install manifold3d trimesh networkx lxml matplotlib scipy
```

Le quote principali (gioco, fori, perni) sono in testa a `sorgenti/parts.py` e `sorgenti/personaggi/snodi.py`. Vedi i file `LEGGIMI.txt` nelle cartelle dei sorgenti. Nota: gli script contengono ancora i percorsi di uscita assoluti dell'ambiente in cui sono stati creati (`/mnt/project-files/…`, `/home/claude/…`); vanno adattati prima di lanciarli altrove.

## Marionette robotiche
Il progetto per animare le marionette con servo, cavi ed ESP32 è nella cartella [`robotica/`](robotica/README.md).
