"""Hoja de capturas de cpc/capturas.png. Uso: capturas.py PREFIJO (el de "pc fotos" y "pc menu") SALIDA"""
import os, sys; from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../src"); import build, graficos as G
import numpy as np
(_, (idx, tin)) = build.datos(); c = Image.fromarray(np.array([G.rgb27(t) for t in tin], np.uint8)[np.array(idx, int)]).resize((800, 480), 0)
f = [c] + [Image.open("%s_%s.ppm" % (sys.argv[1], n)).resize((800, 480), 0) for n in ("menu1", "02", "05", "10", "14", "final", "f2", "victoria")]; W = 3
im = Image.new("RGB", (W * 812 + 12, 3 * 492 + 12), (18, 18, 26))
for i, x in enumerate(f): im.paste(x, (12 + i % W * 812, 12 + i // W * 492))
im.save(sys.argv[2])
