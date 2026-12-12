import json, sys
sys.path.insert(0, '/home/claude/pers')
import personaggi as P
I = json.load(open('/home/claude/out/info.json'))
A = '/mnt/project-files/modelli/anteprime/'
PAL = P.PALETTE
ORD = ['geppetto', 'grillo', 'gatto', 'volpe', 'fata', 'mangiafuoco', 'lucignolo']
ALLC = ['pinocchio'] + ORD
exec(open('/mnt/project-files/modelli/sorgenti/personaggi/note_guida.py').read())
NOTE['gatto'][0] = "Gatto nero con muso e guanti bianchi, occhiali blu da \"finto cieco\", naso nero. La punta della coda è bianca."
NOTE['geppetto'][0] = "Parrucca e baffi bianchi, giacca e pantaloni marroni, scarpe e occhi neri."
NOTE['fata'][0] = "Capelli e abito blu, colletto e orlo bianchi, bocca rossa."
NOTE['grillo'][0] = "Corpo unico stampato di schiena, tutto verde, con occhi bianchi, pupille e bocca nere."
NOTE['lucignolo'][0] = NOTE['lucignolo'][0].replace('giacca verde', 'giacca verde').replace('gambe nude', 'gambe color pelle')
PINS = dict(lucignolo=6, geppetto=6, grillo=0, gatto=6, volpe=6, fata=2, mangiafuoco=6)
RINGS = dict(lucignolo='1 collo (mandrino 12) + 4 spalle e polsi (mandrino 10)', geppetto='1 collo (mandrino 12) + 4 spalle e polsi (mandrino 10)',
             grillo='4 (mandrino 10): spalle e anche', gatto='1 collo + 4 spalle e polsi + 2 coda', volpe='1 collo + 4 spalle e polsi + 1 coda',
             fata='1 collo + 4 spalle e polsi', mangiafuoco='1 collo + 4 spalle e polsi')
ACR = {
 'pinocchio': 'pelle rosa chiaro; giacca e cappello rosso; calzoncini blu; scarpe marroni; colletto bianco',
 'geppetto': 'parrucca gialla; baffi bianchi; giacca marrone; pantaloni grigi; scarpe nere',
 'grillo': 'corpo verde chiaro; dorso verde scuro; occhi bianchi con pupilla nera',
 'gatto': 'pelo grigio (o nero); muso bianco; occhiali e naso neri; giacca grigio scuro; baffi neri a pennarello',
 'volpe': 'arancio; giacca marrone; guance e punta della coda bianche; naso, occhi, piedi e punte delle orecchie neri',
 'fata': 'capelli turchini; abito azzurro; colletto e orlo bianchi; bocca rossa',
 'mangiafuoco': 'pelle rosata; barba, capelli, sopracciglia e stivali neri; giacca rosso scuro; pantaloni marroni',
 'lucignolo': 'berretto e sciarpa rossi; capelli castani; giacca verde; calzoni e scarpe marroni',
}
def sw(n): return f'<span class="sw" style="background:{PAL[n][1]}"></span>'
def nm(k): return 'Pinocchio' if k == 'pinocchio' else I[k]['nome']
def cm(h): return f"{h/10:.1f}".replace('.0', '').replace('.', ',') + ' cm'
h = []
h.append("""<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>I personaggi - guida di stampa e montaggio</title>
<style>
@page{size:A4;margin:15mm 14mm}
body{font-family:'DejaVu Sans',Arial,sans-serif;font-size:9.6pt;color:#1d1a17;line-height:1.38}
h1{color:#b3261e;font-size:21pt;margin:0 0 4pt}
h2{color:#b3261e;font-size:13pt;border-bottom:1.5pt solid #b3261e;padding-bottom:2pt;margin:12pt 0 6pt;page-break-after:avoid}
.sub{color:#6b625a;margin-bottom:8pt}
table{border-collapse:collapse;width:100%;margin:4pt 0 8pt;page-break-inside:avoid}
th,td{border:0.6pt solid #cfc6bc;padding:2.5pt 5pt;text-align:left;vertical-align:top}
th{background:#f4ece4}
.row{display:flex;gap:8pt;page-break-inside:avoid}
.row figure{margin:0}
img{border:0.6pt solid #ddd}
figcaption{font-size:8pt;color:#6b625a}
.box{background:#fdf6ee;border-left:3pt solid #d9a066;padding:5pt 8pt;margin:6pt 0;page-break-inside:avoid}
.pb{page-break-before:always}
.sw{display:inline-block;width:11pt;height:11pt;border:0.6pt solid #888;vertical-align:middle;margin-right:4pt}
ul,ol{margin:2pt 0 6pt 15pt;padding:0}
</style></head><body>
<h1>Gli altri personaggi</h1>
<div class="sub">Geppetto, Grillo Parlante, Gatto, Volpe, Fata Turchina, Mangiafuoco, Lucignolo (e Pinocchio a colori) · Bambu Lab X1 Carbon · 12 dicembre 2026</div>""")
h.append(f'<figure style="margin:0"><img src="{A}galleria_personaggi.png" style="width:100%"><figcaption>Versione a colori, stampata con l\'AMS e 8 filamenti. Da sinistra: Grillo, Gatto, Volpe, Pinocchio, Fata, Lucignolo, Geppetto, Mangiafuoco.</figcaption></figure>')
h.append(f'<figure style="margin:4pt 0 0 0"><img src="{A}galleria_bianchi_da_dipingere.png" style="width:100%"><figcaption>Versione bianca, da dipingere a mano con i colori acrilici.</figcaption></figure>')
h.append("""<div class="box"><b>Due versioni, stessi pezzi.</b> <b>A colori</b>: si stampa con l'AMS usando 8 filamenti in tutto, e la marionetta esce già colorata. <b>Bianca</b>: si stampa in un solo filamento bianco e poi i ragazzi la dipingono con gli acrilici (sezione 6). Lo snodo è lo stesso di Pinocchio: perni con gioco 0,3 mm a gomiti, anche e ginocchia, anellini di filo saldato a collo, spalle e polsi. Il bilancino è quello del file 3, la stecca solo per il Grillo. Nessun pezzo ha bisogno di supporti.</div>
<h2>1. I file</h2><table><tr><th>Personaggio</th><th>A colori (AMS)</th><th>Bianco da dipingere</th><th>Filamenti</th><th>Peso circa</th></tr>""")
for k in ALLC:
    v = I[k]
    g = sum(p['volume_cm3'] * p['quantita'] for p in v['pezzi']) * 1.24 * 0.5
    white = v.get('3mf_bianco', '2_pinocchio_corpo_PLA.3mf (già esistente)')
    h.append(f"<tr><td>{nm(k)} ({cm(v['H'])})</td><td>{v['3mf']}</td><td>{white}</td><td>{''.join(sw(n) for n, _ in v['slots'])}</td><td>{g:.0f} g</td></tr>")
h.append("""<tr><td>Stecca del Grillo</td><td colspan="2">6b_grillo_stecca_PETG.3mf</td><td>PETG</td><td>10 g</td></tr></table>
<p>Ogni 3MF contiene un personaggio intero su un piatto solo. Il file 3 (bilancino e 14 perni in PETG) si stampa una volta per ogni personaggio. In <b>stl/&lt;personaggio&gt;</b> ci sono i pezzi interi; in <b>stl_colori</b> ogni pezzo è già diviso nelle sue zone di colore, e nel nome del file c'è il codice del filamento.</p>
<h2>2. Gli 8 filamenti (Bambu Lab PLA Basic)</h2>
<table><tr><th>Codice</th><th>Colore</th><th>Personaggi</th></tr>""")
for n, (code, hx, it) in PAL.items():
    who = [nm(k) for k in ALLC if n in [s for s, _ in I[k]['slots']]]
    h.append(f"<tr><td>{code}</td><td>{sw(n)}{n} ({it})</td><td>{', '.join(who)}</td></tr>")
h.append("""</table><p>Ogni personaggio ne usa al massimo 4, quindi basta un AMS. I codici vanno ricontrollati sul negozio Bambu al momento dell'ordine. Una bobina da 1 kg per colore è più che abbondante.</p>
<h2>3. Stampare la versione a colori</h2>
<ol>
<li>Aprire il 3MF in Bambu Studio. Ogni pezzo è un oggetto fatto di più "parti", una per colore. Ogni parte ha già il numero del suo filamento e nel nome il colore e il codice (per esempio <i>testa - Beige 10201</i>).</li>
<li>Nella colonna dei filamenti, impostare i filamenti 1-4 come nella tabella del personaggio e associarli agli slot dell'AMS dove sono caricati.</li>
<li>Controllare l'anteprima, affettare e stampare. La zona in alto a destra del piatto è libera per la torre di spurgo.</li>
</ol>
<p><b>Se i colori non comparissero</b>: selezionare insieme tutti i file di un pezzo in <b>stl_colori/&lt;personaggio&gt;/&lt;pezzo&gt;</b>, trascinarli in Bambu Studio e rispondere <b>Sì</b> a "caricare come un unico oggetto con più parti". Il nome del file dice lo slot: <i>AMS2_Brown_10800</i> = filamento 2.</p>
<h2>4. Stampare la versione bianca</h2>
<p>I file <b>…w_…_bianco_da_dipingere_PLA.3mf</b> hanno gli stessi pezzi nella stessa posizione, ma tutti in un solo filamento: Jade White 10100. Senza cambi colore la stampa è molto più veloce e non spreca filamento nella torre. Per Pinocchio c'è già il file 2.</p>
<h2>5. Impostazioni di stampa</h2>
<table><tr><th>Parametro</th><th>Personaggi (PLA)</th><th>Stecca del Grillo e perni (PETG)</th></tr>
<tr><td>Altezza layer</td><td>0,16 mm</td><td>0,20 mm</td></tr>
<tr><td>Pareti</td><td>3</td><td>4</td></tr>
<tr><td>Riempimento</td><td>15 % gyroid</td><td>stecca 30 %, perni 100 %</td></tr>
<tr><td>Supporti</td><td colspan="2">nessuno</td></tr>
<tr><td>Brim</td><td>sotto le teste (8 mm), sotto busto e gonna della Fata (5 mm), sotto gli spinotti (3 mm)</td><td>sotto i perni (3 mm)</td></tr>
<tr><td>Piatto</td><td colspan="2">Textured PEI (con colla stick per il PETG)</td></tr></table>
<p>Dopo la stampa si ripassano i fori: punta da 4,3 mm per gli snodi, da 1,5-1,8 mm per i fili.</p>
<h2 class="pb">6. Colorare la versione bianca (per i ragazzi)</h2>
<ol>
<li><b>Prima del montaggio.</b> Si dipingono i pezzi staccati, prima di mettere perni e anellini.</li>
<li><b>Carteggiatura leggera.</b> Passare una spugnetta abrasiva fine (grana 400) sulle superfici da dipingere, poi lavare con acqua e una goccia di sapone e lasciare asciugare. Il colore così si attacca meglio.</li>
<li><b>Fondo (facoltativo, lo fa un adulto).</b> Una mano leggera di primer spray bianco o grigio, all'aperto.</li>
<li><b>Colori.</b> Acrilici atossici da scuola o da modellismo, a due mani sottili piuttosto che una spessa. Pennelli piccoli (n. 0-2) per occhi e dettagli, oppure pennarelli acrilici a punta fine per occhi, bocca e baffi.</li>
<li><b>Vernice finale.</b> Quando il colore è asciutto (qualche ora), una mano di vernice trasparente all'acqua, opaca o satinata: protegge il colore dalle mani e dai fili.</li>
<li><b>Aspettare 24 ore</b> prima di montare.</li>
</ol>
<div class="box"><b>Da NON dipingere</b>, altrimenti gli snodi si bloccano: le linguette e l'interno delle forcelle di gomiti, anche e ginocchia; i fori dei perni; gli occhielli degli anellini (collo, spalle, polsi) con i loro fori; i fori dei fili e le sedi dei nodi; il codolo del naso di Pinocchio e del muso della Volpe; i fori degli spinotti. Un trucco: infilare uno stuzzicadenti nei fori e coprire linguette e occhielli con un pezzetto di nastro di carta mentre si dipinge.</div>
<table><tr><th>Personaggio</th><th>Colori consigliati</th></tr>""")
for k in ALLC:
    h.append(f"<tr><td>{nm(k)}</td><td>{ACR[k]}</td></tr>")
h.append("""</table>
<h2>7. Tutti i personaggi in breve</h2>
<table><tr><th>Personaggio</th><th>Perni</th><th>Anellini di filo</th><th>Fili</th><th>Comando</th></tr>""")
for k in ORD:
    v = I[k]
    h.append(f"<tr><td>{v['nome']}</td><td>{PINS[k]}</td><td>{RINGS[k]}</td><td>{v['fili']}</td><td>{'stecca a 3 fili' if k=='grillo' else 'bilancino (file 3)'}</td></tr>")
h.append("</table>")
sec = 8
for k in ['pinocchio'] + ORD:
    v = I[k]
    title = f'{sec}. {nm(k)} · {cm(v["H"])} · file {v["3mf"]}'
    h.append(f'<h2 class="pb">{title}</h2>')
    h.append(f'<div class="row"><figure style="width:50%"><img src="{A}{k}_colori_AMS.png" style="width:100%"><figcaption>Versione a colori.</figcaption></figure>'
             f'<div style="width:50%"><figure><img src="{A}piatto_{k}.png" style="width:100%"><figcaption>Il piatto del 3MF.</figcaption></figure>'
             f'<figure><img src="{A}{k}_retro.png" style="width:62%"><figcaption>Retro.</figcaption></figure></div></div>')
    h.append('<table><tr><th>Filamento</th><th>Colore Bambu PLA Basic</th><th>Dove</th></tr>')
    zone = {}
    for p in v['pezzi']:
        for c in p['colori']: zone.setdefault(c, []).append(p['pezzo'].replace('_', ' '))
    for j, (n, c) in enumerate(v['slots']):
        h.append(f'<tr><td>{j+1}</td><td>{sw(n)}{n} {PAL[n][0]}</td><td>{", ".join(zone.get(n, []))}</td></tr>')
    h.append('</table>')
    if k == 'pinocchio':
        h.append('<ul><li>Stessi pezzi della guida di Pinocchio, divisi per colore: cappello e giacca rossi, calzoncini e cosce blu, scarpe marroni, pelle beige (anche i tre nasi).</li><li>Montaggio, fili e bilancino come nella guida di Pinocchio.</li></ul>')
    else:
        h.append('<ul>' + ''.join(f'<li>{t}</li>' for t in NOTE[k]) + '</ul>')
        h.append(f"<p><b>Versione bianca:</b> {v['3mf_bianco']}. <b>Pezzi:</b> " + ', '.join(p['pezzo'].replace('_', ' ') + (f" ×{p['quantita']}" if p['quantita'] > 1 else '') for p in v['pezzi']) + '.</p>')
    sec += 1
h.append(f"""<h2 class="pb">{sec}. Montaggio comune</h2>
<ol>
<li><b>Gambe e gomiti</b>: come Pinocchio. Il perno delle gambe si infila dall'esterno; il perno del gomito si monta prima di chiudere l'anellino della spalla.</li>
<li><b>Anellini di filo</b>: filo Ø 1 mm, misurato, tagliato e piegato con la dima (file 4); collo con il mandrino da 12, tutti gli altri con quello da 10. Si aprono come un portachiavi, si infilano nei due occhielli, si richiudono e si saldano con una goccia di stagno tenendo il filo con una pinza a becchi (il PLA si ammorbidisce a 60 °C).</li>
<li><b>Spinotti</b> (coda del Gatto e della Volpe, barba di Mangiafuoco): si infilano nei due fori con una goccia di colla vinilica o cianoacrilica.</li>
<li><b>Zavorre</b>: un dado M4 in ogni suola; Mangiafuoco anche nelle mani.</li>
<li><b>Fili</b>: come Pinocchio (sezione 8 della sua guida). La Fata ha 5 fili, il Grillo 3.</li>
</ol>
<h2>{sec+1}. Scelte fatte</h2>
<ul>
<li>Altezze come nel piano: Grillo 7, Gatto 16,5, Volpe 17,5, Pinocchio 18, Fata 19, Lucignolo 19, Geppetto 19,5, Mangiafuoco 20 cm (Gatto e Volpe vengono 2-3 mm più bassi).</li>
<li>A colori: 8 filamenti in tutto, al massimo 4 per personaggio. I dettagli troppo piccoli da stampare (baffi del Gatto) si fanno a pennarello.</li>
<li>Il collo è un po' più lungo che in Pinocchio, per lasciare spazio all'anellino di filo.</li>
<li>Le code sono fatte a tratti appesi agli anellini, con il primo tratto fissato da uno spinotto, così non si incastrano fra le gambe.</li>
</ul>
</body></html>""")
open('/mnt/project-files/modelli/sorgenti/personaggi/guida_personaggi.html', 'w').write('\n'.join(h))
print('ok')
