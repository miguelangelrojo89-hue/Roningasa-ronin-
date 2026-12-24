"""Pruebas en el emulador sQLux (https://github.com/SinclairQL/sQLux) a la velocidad de un QL real.
Uso: SQLUX=/ruta/sQLux SQLUX_BIN=/ruta/build/sqlux python3 prueba.py partida|menu CARPETA_CAPTURAS [RAMTOP] [opciones -D]"""
import importlib.util, os, shutil, struct, subprocess, sys, tempfile, time
AQ = os.path.dirname(os.path.abspath(__file__)); SQ = os.environ["SQLUX"]
sp = importlib.util.spec_from_file_location("mcp", SQ + "/tools/sqlux-mcp.py"); mcp = importlib.util.module_from_spec(sp); sp.loader.exec_module(mcp)
modo, cap = sys.argv[1:3]; ram = sys.argv[3] if len(sys.argv) > 3 else "640"; ops = sys.argv[4:]
VEL = os.environ.get("VEL", "1"); SEG = float(os.environ.get("SEG", "60")); NOM = os.environ.get("NOM", modo)
T = tempfile.mkdtemp(); shutil.copytree(os.path.join(AQ, "../ql"), T + "/flp"); os.makedirs(cap, exist_ok=True)
if modo == "partida":
    subprocess.run([sys.executable, AQ + "/build.py", T + "/flp/naves_bin", *ops], check=True, stdout=subprocess.DEVNULL)
    mem = open(T + "/flp/naves_bas").read().split("cod=RESPR(")[1].split(")")[0]
    open(T + "/flp/boot", "w").write('10 MODE 8\n20 a=RESPR(%s)\n30 LBYTES flp1_naves_bin,a\n40 CALL a,%s\n50 PRINT "FIN"\n' % (mem, os.environ.get("DIF", "0")))
open(T + "/i.ini", "w").write("ROMDIR = %s/roms\nSYSROM = Minerva_1.98a1.bin\nRAMTOP = %s\nFAST_STARTUP = 1\nDEVICE = FLP1,%s/flp/,qdos-like\nBOOT_DEVICE = FLP1\nSPEED = %s\nSOUND = 1\n%s" % (SQ, ram, T, VEL, os.environ.get("INI", "").replace(";", "\n")))
os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
E = mcp.Emulator([os.environ["SQLUX_BIN"], "-f", T + "/i.ini"], T)
import zlib
def foto(n):
    r = mcp.Emulator.request(E, mcp.SCREEN_MEMORY); d = r[-32768:]
    sys.path.insert(0, os.path.join(AQ, "../../src/graficos")); from qlscr import vista_previa
    vista_previa(d, 1).resize((512, 384), 0).save("%s/%s.png" % (cap, n))
def tecla(k, ms=100): E.request(mcp.KEY, ms, 0, k.encode()); time.sleep(ms / 1000 + .12)
def busca():
    top = int(ram) * 1024
    for a in range(0x28000, top, 65000):
        d = bytes(E.request(mcp.MEMORY, a, min(65536, top - a))); i = d.find(b"ADR1")
        if i >= 0: return a + i
def estad(p): return struct.unpack(">4H", bytes(E.request(mcp.MEMORY, p + 4, 8)))
if __name__ == "__main__":
    try:
        if modo == "partida":
            p = None; t0 = time.time()
            while not p and time.time() - t0 < 25: time.sleep(1); p = busca()
            i = 0; t0 = time.time(); ant = estad(p)
            while time.time() - t0 < SEG:
                time.sleep(float(os.environ.get("CADA", "4"))); foto("%s%02d" % (NOM, i)); i += 1
            e = estad(p); print(NOM, "%.1f fotogramas/s, fuera de paso %.1f %%, peor %d/50 s, bolsa %d bytes" % ((e[0] - ant[0]) / (time.time() - t0), 100 * e[1] / max(1, e[0]), e[2], e[3] * 16))
        else: exec(open(os.path.join(AQ, "prueba_menu.py")).read())
    finally: E.close(); shutil.rmtree(T, ignore_errors=True)
