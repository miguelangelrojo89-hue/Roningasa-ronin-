"""Hace un WAV estereo con los registros del Dave que dejo rutinas.py m. Uso: oir.py CARPETA SALIDA.wav NUMERO..."""
import pickle, sys, wave, numpy as np
F = 44100; CPS = 50; rng = np.random.default_rng(1); R = rng.integers(0, 2, 1 << 17) * 2 - 1; o = []
def toca(L):
    fa = [0.0] * 4; n = F // CPS; s = []
    for q in L:
        q = {int(k): v for k, v in q.items()}; iz = np.zeros(n); de = np.zeros(n); fr = []
        for c in range(3):
            r = q[0xA0 + 2 * c] | q[0xA1 + 2 * c] << 8; f = 125000 / ((r & 4095) + 1); fr.append(f); t = fa[c] + f * np.arange(1, n + 1) / F; fa[c] = t[-1] % 131072
            y = np.where(t % 1 < .5, 1, -1) if not r & 0x3000 else R[(t * 2).astype(int) % len(R)]
            if f > F / 2.2: y = y * 0
            iz += y * q[0xA8 + c]; de += y * q[0xAC + c]
        m = q[0xA6] & 3; f = 31250 if not m else fr[m - 1] * 2; t = fa[3] + f * np.arange(1, n + 1) / F; fa[3] = t[-1] % 131072; y = R[t.astype(int) % len(R)]; iz += y * q[0xAB]; de += y * q[0xAF]; s.append(np.stack([iz, de], 1))
    return np.concatenate(s)
for k in sys.argv[3:]: o += [toca(pickle.load(open("%s/%s.pick" % (sys.argv[1], k), "rb"))[:900 if k[0] == "t" else 150]), np.zeros((F // 4, 2))]
o = np.concatenate(o); k = np.ones(3) / 3; o = np.stack([np.convolve(o[:, i], k, "same") for i in (0, 1)], 1); o = (o / 200 * 32000).clip(-32000, 32000).astype(np.int16)
w = wave.open(sys.argv[2], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(F); w.writeframes(o.tobytes()); w.close(); print("%.1f s" % (len(o) / F))
