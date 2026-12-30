"""Hoja de capturas de enterprise/capturas.png. Uso: capturas.py PREFIJO (el de "pc fotos" y "pc menu") SALIDA"""
import sys; from PIL import Image
f = [Image.open("%s_%s.ppm" % (sys.argv[1], n)).resize((864, 507), 1) for n in ("menu1", "01", "02", "05", "12", "04", "final", "f2", "victoria")]; im = Image.new("RGB", (3 * 876 + 12, 3 * 519 + 12), (18, 18, 26))
for i, x in enumerate(f): im.paste(x, (12 + i % 3 * 876, 12 + i // 3 * 519))
im.save(sys.argv[2])
