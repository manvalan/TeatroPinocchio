"""Collegamento col ponte radio (ESP32-C6 sulla USB del Raspberry Pi).
Senza ponte radio collegato si puo' usare simula=True: i comandi vengono solo stampati."""
import threading, time

class PonteRadio:
    def __init__(self, porta='/dev/ttyACM0', simula=False, su_stato=None):
        self.simula = simula
        self.su_stato = su_stato
        self.stato = {}          # id -> dict(pile_mv, rssi, seq, flag, t)
        self._lock = threading.Lock()
        if not simula:
            import serial        # pip install pyserial
            self.ser = serial.Serial(porta, 921600, timeout=0.1)
            threading.Thread(target=self._leggi, daemon=True).start()

    def _scrivi(self, riga):
        if self.simula:
            print('>>', riga); return
        with self._lock:
            self.ser.write((riga + '\n').encode())

    def _leggi(self):
        while True:
            r = self.ser.readline().decode(errors='ignore').strip()
            if r.startswith('T '):
                p = r.split()
                if len(p) == 6:
                    st = dict(pile_mv=int(p[2]), rssi=int(p[3]), seq=int(p[4]), flag=int(p[5]), t=time.time())
                    self.stato[int(p[1])] = st
                    if self.su_stato: self.su_stato(int(p[1]), st)
            elif r:
                print('ponte radio:', r)

    def posizioni(self, id_carrello, us):
        """us: 8 valori in microsecondi (0 = lascia com'e')."""
        us = [int(round(x)) for x in us] + [0] * (8 - len(us))
        self._scrivi('P %d %s' % (id_carrello, ' '.join(str(x) for x in us[:8])))

    def limiti(self, id_carrello, canale, minimo, massimo, riposo):
        self._scrivi('C %d %d %d %d %d' % (id_carrello, canale, minimo, massimo, riposo))

    def salva(self, id_carrello):
        self._scrivi('W %d' % id_carrello)

    def riposo(self, id_carrello):
        self._scrivi('R %d' % id_carrello)

    # ---------- ponte corsia (fase 2): valori in millimetri ----------
    def ponte(self, id_ponte, l_sx, l_dx, l_c, y_ponte):
        self._scrivi('L %d %d %d %d %d' % (id_ponte, round(l_sx * 100), round(l_dx * 100), round(l_c * 100), round(y_ponte * 100)))

    def azzera_ponte(self, id_ponte, l_sx, l_dx, l_c, y_ponte):
        self._scrivi('Z %d %d %d %d %d' % (id_ponte, round(l_sx * 100), round(l_dx * 100), round(l_c * 100), round(y_ponte * 100)))

    def homing_ponte(self, id_ponte):
        self._scrivi('H %d' % id_ponte)

    def abilita_ponte(self, id_ponte, acceso=True):
        self._scrivi('E %d %d' % (id_ponte, 1 if acceso else 0))
