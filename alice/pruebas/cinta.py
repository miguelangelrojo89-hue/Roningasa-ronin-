"""Lee el .wav midiendo ondas, como haria el Alice, y mira que salga lo mismo que en el .k7"""
import os
AQ = os.path.dirname(os.path.abspath(__file__)); w = open(AQ + "/../ronin_alice32.wav", "rb").read()[44:]; k = open(AQ + "/../ronin_alice32.k7", "rb").read()
bits = []; ant = None
for i in range(1, len(w)):
    if w[i - 1] <= 128 < w[i]:
        if ant is not None and i - ant < 60: bits.append(1 if i - ant < 30 else 0)
        else: bits.append(None)
        ant = i
blo = []; i = 0
def octeto(i): b = bits[i:i + 8]; return None if None in b or len(b) < 8 else sum(v << j for j, v in enumerate(b))
while i < len(bits) - 8:
    if octeto(i) == 0x3C and octeto(i - 8) == 0x55:
        t, l = octeto(i + 8), octeto(i + 16); d = [octeto(i + 24 + 8 * j) for j in range(l + 1)]; assert (t + l + sum(d[:-1])) & 255 == d[-1]; blo.append(bytes([t, l] + d)); i += 8 * (l + 4)
    else: i += 1
j = 0; q = []
while j < len(k): l = k[j + 3]; q.append(k[j + 2:j + 5 + l]); j += l + 6
assert blo == q, (len(blo), len(q)); print("cinta bien: %d bloques, %d octetos; carga y arranque en %d" % (len(q), sum(b[1] for b in q[1:-1]), q[0][2 + 11] << 8 | q[0][2 + 12]))
