"""Ayudas para las pruebas: pasa el cartucho por openMSX con la BIOS libre C-BIOS (apt install openmsx cbios xvfb), sin ventana, y hace fotos."""
import os, re, subprocess, tempfile, time
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__))
def simbolos(rom):
    s = {m[2]: int(m[1], 16) for m in re.finditer(r"([0-9A-F]{8})  (\S+)", open(rom + ".map").read())}
    for m in re.finditer(r"^\s+([0-9A-F]{4,8})\s+\d+ (_\w+)::?\s*$", open(rom + ".rst").read(), re.M): s.setdefault(m[2], int(m[1], 16))
    return s
def corre(rom, guion, maquina="C-BIOS_MSX1_EU", fotos=True, vel=800, tope=90, extra=()):
    """guion: lista de (segundo emulado, ordenes Tcl). Devuelve lo que se escribio con 'di'"""
    T = tempfile.mkdtemp(); os.makedirs(T + "/.openMSX/share"); os.symlink("/usr/share/cbios", T + "/.openMSX/share/systemroms"); D = 90 + os.getpid() % 800
    t = "proc di {x} {puts stderr \"@$x\"}\nproc foto {n} {screenshot -raw $n}\nproc baja {f m} {keymatrixdown $f $m}\nproc sube {f m} {keymatrixup $f $m}\nset save_settings_on_exit off\nset maxframeskip 0\n"
    t += "set renderer SDLGL-PP\nset speed %d\n" % vel if fotos else "set renderer none\nset throttle off\n"
    for s, o in guion: t += "after time %s {%s}\n" % (s, o)
    open(T + "/g.tcl", "w").write(t); e = dict(os.environ, HOME=T, SDL_AUDIODRIVER="dummy", DISPLAY=":%d" % D); x = subprocess.Popen(["Xvfb", ":%d" % D, "-screen", "0", "800x600x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try: time.sleep(.7); r = subprocess.run(["openmsx", "-machine", maquina, "-carta", rom, *extra, "-script", T + "/g.tcl"], capture_output=True, text=True, timeout=tope, env=e)
    finally: x.terminate(); x.wait()
    mal = [l for l in r.stderr.split("\n") if re.search(r"rror", l) and "sequencer" not in l]; assert not mal, mal[:5]
    return [l[1:] for l in r.stderr.split("\n") if l.startswith("@")]
def hoja(sal, fotos, w=3, z=2):
    a = [Image.open(f).convert("RGB").crop((28, 20, 292, 220)) for f in fotos]; o = Image.new("RGB", (264 * w, 200 * -(-len(a) // w)))
    for i, x in enumerate(a): o.paste(x, (i % w * 264, i // w * 200))
    o.resize((o.width * z, o.height * z), 0).save(sal)
