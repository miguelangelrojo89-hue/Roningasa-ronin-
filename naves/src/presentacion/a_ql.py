"""Pasa la imagen n4.png (gen.cjs 4 ql) a naves_pre_scr. Cada tinta plana del dibujo va a un color del QL o a una
trama de dos; en los bordes solo se usan colores puros, para que los contornos salgan limpios."""
import os, sys; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../../../src/graficos")
import numpy as np
from PIL import Image
from qlscr import PALETA, a_scr, vista_previa
im = Image.open(AQ + "/n4.png").convert("RGB")
a = np.asarray(im.resize((256, 256), Image.BOX)).astype(float) / 255; P = np.array(PALETA) / 255
m = a.mean(2, keepdims=True); a = np.clip(m + (a - m) * 1.3, 0, 1); a = np.clip((a - .5) * 1.25 + .5, 0, 1)
W3 = np.array([.8, 1, .6])
puro = (((a[:, :, None] - P) * W3) ** 2).sum(3)
ops = [(i, j, (P[i] + P[j]) / 2, .03 + .05 * (((P[i] - P[j]) * W3) ** 2).sum()) for i in range(8) for j in range(i + 1, 8) if bin(i ^ j).count("1") < 2]
mez = np.stack([(((a - c) * W3) ** 2).sum(2) + k for i, j, c, k in ops], 2)
b1, b2, d1, d2 = puro.argmin(2), mez.argmin(2), puro.min(2), mez.min(2)
g = np.zeros((256, 256))
for ax in (0, 1):
    for s in (1, -1): g = np.maximum(g, np.abs(a - np.roll(a, s, ax)).max(2))
yy, xx = np.mgrid[:256, :256]; ij = np.array([(i, j) for i, j, _, _ in ops]); t = ij[b2, (xx + yy) & 1]
tr = (d2 < d1) & (g < .3); idx = np.where(tr, t, b1)
for _ in range(1):                                      # quita pixeles sueltos fuera de las tramas
    v = np.stack([np.roll(idx, 1, 0), np.roll(idx, -1, 0), np.roll(idx, 1, 1), np.roll(idx, -1, 1)])
    igual = (v == v[0]).all(0) & (v[0] != idx) & (v[0] != 0) & ~tr; idx = np.where(igual, v[0], idx)
for i in (0, 1, 254, 255): idx[i, :] = 7; idx[:, i] = 7
d = a_scr(idx.astype(int).tolist()); sal = sys.argv[1] if len(sys.argv) > 1 else AQ + "/../../ql/naves_pre_scr"
open(sal, "wb").write(d); vista_previa(d, 3).resize((1536, 1152), 0).save(sys.argv[2] if len(sys.argv) > 2 else AQ + "/../../docs/naves_pre_scr.png")
