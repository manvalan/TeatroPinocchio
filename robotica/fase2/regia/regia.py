#!/usr/bin/env python3
"""REGIA del teatrino: legge le scene, le controlla, le recita a 50 Hz e si comanda da una pagina web
(tablet o telefono sulla stessa rete: http://<indirizzo del Pi>:8080).

Uso: python3 regia.py [--porta /dev/ttyACM0] [--simula] [--web 8080]

Sicurezza: una scena parte solo se la prova a secco non trova problemi e (senza --simula) se i ponti
usati hanno fatto homing e azzeramento. Se un ponte segnala emergenza o inceppamento, o non risponde
per 1 s, la scena va in pausa. "Stop" ferma la scena e riporta piano i personaggi nelle culle."""
import argparse, glob, json, os, shutil, signal, subprocess, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from copione import Copione, ErroreCopione
from motore import Spettacolo, PASSO
from protocollo import PonteRadio

QUI = os.path.dirname(os.path.abspath(__file__))
F_EMERG, F_AZZ, F_HOM, F_INC, F_ABIL = 4, 8, 16, 32, 64

class Audio:
    def __init__(self):
        self.lettore = next((p for p in ('mpg123', 'ffplay', 'aplay') if shutil.which(p)), None); self.proc = []
    def suona(self, file):
        if not os.path.exists(file):
            print('audio mancante:', file); return
        if not self.lettore:
            print('audio (nessun lettore installato):', file); return
        cmd = {'mpg123': ['mpg123', '-q', file], 'ffplay': ['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet', file],
               'aplay': ['aplay', '-q', file]}[self.lettore]
        self.proc.append(subprocess.Popen(cmd))
    def _tutti(self, sig):
        self.proc = [p for p in self.proc if p.poll() is None]
        for p in self.proc:
            try: p.send_signal(sig)
            except ProcessLookupError: pass
    def pausa(self): self._tutti(signal.SIGSTOP)
    def riprendi(self): self._tutti(signal.SIGCONT)
    def stop(self): self._tutti(signal.SIGCONT); self._tutti(signal.SIGTERM)

class Regia:
    def __init__(self, radio, simula, teatro):
        self.radio, self.simula, self.teatro = radio, simula, teatro
        self.T = json.load(open(teatro)); self.audio = Audio()
        self.stato = 'fermo'; self.messaggio = 'pronto'; self.problemi = []
        self.sp = None; self.t = 0.0; self.audio_fatti = set(); self.scena = None; self.dopo = None
        self.pos = {}                  # corsia -> (x cm, y cm, quota del carrello mm, nome)
        self.agganciato = {}           # corsia -> personaggio appeso ai cavi (si dichiara con "azzera")
        self.lock = threading.RLock()
        threading.Thread(target=self._ciclo, daemon=True).start()

    # ---------- scene ----------
    def scene(self):
        return sorted(os.path.basename(p) for p in glob.glob(os.path.join(QUI, 'scene', '*.txt')))

    def carica(self, nome):
        c = Copione.da_file(os.path.join(QUI, 'scene', nome))
        return c, Spettacolo(c, self.teatro)

    def verifica(self, nome):
        try:
            c, sp = self.carica(nome); self.problemi = sp.verifica()
            self.messaggio = '%s: %s' % (nome, 'nessun problema' if not self.problemi else '%d problemi' % len(self.problemi))
        except (ErroreCopione, OSError, KeyError) as e:
            self.problemi = [str(e)]; self.messaggio = 'errore nel copione'
        return self.problemi

    def _ponti_pronti(self, sp):
        if self.simula: return []
        mancano = []
        for a in sp.attori.values():
            st = self.radio.stato.get(a.id_ponte); f = st['flag'] if st and time.time() - st['t'] < 2 else None
            if f is None: mancano.append('ponte %d non risponde' % a.p.corsia)
            elif not (f & F_HOM and f & F_AZZ and f & F_ABIL): mancano.append('ponte %d: manca homing, azzeramento o motori accesi' % a.p.corsia)
        return mancano

    def _transizione(self, verso_scena):
        """Copione costruito al volo: porta i personaggi dalla posizione attuale all'inizio della scena
        (verso_scena) oppure nelle culle (verso_scena=None)."""
        righe, mosse, durata = [], [], 2.0
        attori = verso_scena.attori.values() if verso_scena else []
        bersagli = {}
        for a in attori:
            bersagli[a.p.corsia] = (a.p.nome, a.p.taratura_file, a.inizio())
        if not verso_scena:
            for corsia, (x, y, zm, nome, tar) in self.pos.items():
                bersagli[corsia] = (nome, tar, None)
        for corsia, (nome, tar, dest) in bersagli.items():
            if corsia in self.pos:
                x, y, zm, _, _ = self.pos[corsia]; righe.append('personaggio %s corsia=%d taratura=%s x=%.1f y=%.1f z=%.1f' % (nome, corsia, tar, x, y, 0))
                righe.append('#quota %s %.1f' % (nome, zm))
            else:
                righe.append('personaggio %s corsia=%d taratura=%s' % (nome, corsia, tar))
        c = Copione('\n'.join(r for r in righe if not r.startswith('#quota')), 'transizione')
        sp = Spettacolo(c, self.teatro)
        for corsia, (nome, tar, dest) in bersagli.items():
            a = sp.attori[nome]
            if corsia in self.pos:                 # z attuale ricavata dalla quota vera del carrello
                x, y, zm, _, _ = self.pos[corsia]; a.p.inizio = (x, y, (zm - a.z_piedi) / 10.0)
            x0, y0, z0 = a.inizio()
            if dest is None:
                dest = (a.culla_cm[0], a.y_minima(), a.culla_cm[2])
            d = max(abs(dest[0] - x0), 2 * abs(dest[1] - y0), 2 * abs(dest[2] - z0))
            du = max(2.0, d / 20.0)
            a.p.mosse = [(0.0, du, None, {'x': dest[0], 'y': dest[1], 'z': dest[2]}, 'scivolando', 0)]
            durata = max(durata, du)
        c.fine = durata + 0.5
        return sp

    def avvia(self, nome):
        if self.stato != 'fermo':
            self.messaggio = 'prima ferma la scena in corso'; return
        if self.verifica(nome):
            self.messaggio = 'la scena ha problemi: non parte'; return
        c, sp = self.carica(nome)
        with self.lock:
            if self.stato != 'fermo':
                self.messaggio = 'prima ferma la scena in corso'; return
            manca = self._ponti_pronti(sp)
            for a in sp.attori.values():
                ag = self.agganciato.get(a.p.corsia)
                if not self.simula and ag != a.p.nome:
                    manca.append('ponte %d: aggancia %s%s, mettilo nella culla e premi "azzera %s"' % (a.p.corsia, a.p.nome, ' (ora c\'è %s)' % ag if ag else '', a.p.nome))
                if a.p.corsia in self.pos and self.pos[a.p.corsia][3] != a.p.nome:
                    manca.append('corsia %d: %s è ancora fuori dalla culla (premi Stop e cambia carrello)' % (a.p.corsia, self.pos[a.p.corsia][3]))
            if manca:
                self.problemi = manca; self.messaggio = 'ponti non pronti'; return
            self.scena = nome; self._parti(self._transizione(sp), 'preparazione', dopo=sp)

    def _parti(self, sp, stato, dopo=None):
        self.sp, self.t, self.stato, self.dopo = sp, 0.0, stato, dopo
        self.audio_fatti = set(); self.messaggio = stato

    def pausa(self):
        with self.lock:
            if self.stato == 'in scena': self.stato = 'pausa'; self.audio.pausa(); self.messaggio = 'pausa'
            elif self.stato == 'pausa': self.stato = 'in scena'; self.audio.riprendi(); self.messaggio = 'in scena'

    def stop(self):
        with self.lock:
            self.audio.stop()
            if self.pos: self._parti(self._transizione(None), 'ritorno')
            else: self.stato = 'fermo'

    # ---------- preparazione dei ponti ----------
    def ponte_cmd(self, corsia, cmd, nome=None):
        idp = self.T['ponti'][str(corsia)]['id']
        if cmd == 'accendi': self.radio.abilita_ponte(idp, True)
        elif cmd == 'spegni': self.radio.abilita_ponte(idp, False)
        elif cmd == 'homing': self.radio.homing_ponte(idp)
        elif cmd == 'azzera':
            from cinematica import Corsia
            cor = Corsia(self.teatro); x, dy, z = cor.culla(nome); L, modo, dy = cor.comando(x, z)
            L[2] -= 20.0                   # in culla il cavo centrale è stato teso a mano
            self.radio.azzera_ponte(idp, L[0], L[1], L[2], 5.0)
            self.pos.pop(int(corsia), None); self.agganciato[int(corsia)] = nome
        self.messaggio = 'ponte %s: %s %s' % (corsia, cmd, nome or '')

    def spegni_tutto(self):
        with self.lock:
            self.audio.stop(); self.stato = 'fermo'
            for c in self.T['ponti']: self.radio.abilita_ponte(self.T['ponti'][c]['id'], False)
            self.messaggio = 'MOTORI SPENTI: rifare homing e azzeramento'; self.pos.clear(); self.agganciato.clear()

    # ---------- ciclo a 50 Hz ----------
    def _ciclo(self):
        prossimo = time.monotonic()
        while True:
            prossimo += PASSO; ora = time.monotonic()
            if ora - prossimo > 0.1: prossimo = ora          # rimasti indietro (es. prova a secco): niente recuperi a scatti
            time.sleep(max(0.0, prossimo - ora))
            with self.lock:
                if self.stato not in ('in scena', 'preparazione', 'ritorno', 'pausa') or not self.sp: continue
                allarme = self._allarme()
                if allarme and self.stato != 'pausa':
                    self.stato = 'pausa'; self.audio.pausa(); self.messaggio = 'PAUSA AUTOMATICA: ' + allarme
                ist = self.sp.istante(min(self.t, self.sp.c.fine))
                for nome, s in ist.items():
                    a = self.sp.attori[nome]
                    self.radio.ponte(a.id_ponte, s['L'][0], s['L'][1], s['L'][2], s['y_ponte'])
                    self.radio.posizioni(a.tar['id_carrello'], s['us'])
                    self.pos[a.p.corsia] = (s['x'], s['y'], s['zm'], nome, a.p.taratura_file)
                if self.stato == 'pausa': continue
                if self.stato == 'in scena':
                    for (ta, file, r) in self.sp.c.audio:
                        if ta <= self.t and (ta, file) not in self.audio_fatti:
                            self.audio_fatti.add((ta, file)); self.audio.suona(os.path.join(self.sp.c.cartella, 'audio', file))
                self.t += PASSO
                if self.t > self.sp.c.fine:
                    if self.stato == 'preparazione' and self.dopo:
                        self._parti(self.dopo, 'in scena')
                    elif self.stato == 'in scena':
                        self.stato = 'fermo'; self.messaggio = 'scena finita (i personaggi restano dove sono; "Stop" li riporta nelle culle)'
                    else:
                        self.stato = 'fermo'; self.messaggio = 'personaggi nelle culle'; self.pos.clear()

    def _allarme(self):
        if self.simula: return None
        for a in self.sp.attori.values():
            st = self.radio.stato.get(a.id_ponte)
            if not st or time.time() - st['t'] > 1.0: return 'il ponte %d non risponde' % a.p.corsia
            if st['flag'] & F_EMERG: return 'emergenza sul ponte %d' % a.p.corsia
            if st['flag'] & F_INC: return 'ponte %d inceppato' % a.p.corsia
        return None

    def riassunto(self):
        r = dict(stato=self.stato, messaggio=self.messaggio, scena=self.scena, t=round(self.t, 1),
                 fine=round(self.sp.c.fine, 1) if self.sp else 0, problemi=self.problemi, scene=self.scene(), ponti=[], carrelli=[])
        for c, v in sorted(self.T['ponti'].items()):
            st = self.radio.stato.get(v['id']); f = st['flag'] if st and time.time() - st['t'] < 2 else None
            r['ponti'].append(dict(corsia=c, flag=f, personaggi=self.T.get('personaggi_per_ponte', {}).get(c, []), agganciato=self.agganciato.get(int(c)), testo='non risponde' if f is None else
                                   ' '.join(n for b, n in ((F_ABIL, 'motori'), (F_HOM, 'homing'), (F_AZZ, 'azzerato'), (F_EMERG, 'EMERGENZA'), (F_INC, 'INCEPPATO')) if f & b) or '-'))
        for i, st in sorted(self.radio.stato.items()):
            if i < 65 and time.time() - st['t'] < 3: r['carrelli'].append(dict(id=i, pile=st['pile_mv'], rssi=st['rssi']))
        return r

PAGINA = open(os.path.join(QUI, 'pagina_regia.html'), encoding='utf-8').read() if os.path.exists(os.path.join(QUI, 'pagina_regia.html')) else '<h1>manca pagina_regia.html</h1>'

def server(regia, porta):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _json(self, obj):
            b = json.dumps(obj, ensure_ascii=False).encode(); self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            u = urlparse(self.path)
            if u.path == '/stato': return self._json(regia.riassunto())
            b = PAGINA.encode(); self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_POST(self):
            q = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}; cmd = q.get('cmd')
            if cmd == 'verifica': regia.verifica(q['scena'])
            elif cmd == 'avvia': regia.avvia(q['scena'])
            elif cmd == 'pausa': regia.pausa()
            elif cmd == 'stop': regia.stop()
            elif cmd == 'spegni': regia.spegni_tutto()
            elif cmd == 'ponte': regia.ponte_cmd(q['corsia'], q['azione'], q.get('nome'))
            self._json(regia.riassunto())
    s = ThreadingHTTPServer(('0.0.0.0', porta), H)
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--porta', default='/dev/ttyACM0'); ap.add_argument('--simula', action='store_true')
    ap.add_argument('--web', type=int, default=8080); ap.add_argument('--teatro', default=os.path.join(QUI, 'teatro.json'))
    a = ap.parse_args()
    radio = PonteRadio(a.porta, simula=a.simula)
    if a.simula: radio._scrivi = lambda riga: None          # in simulazione non stampa 200 righe al secondo
    regia = Regia(radio, a.simula, a.teatro); server(regia, a.web)
    print('Regia pronta: apri http://<indirizzo del Pi>:%d dal tablet (Ctrl+C per uscire)' % a.web)
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt:
        regia.spegni_tutto() if not a.simula else None
