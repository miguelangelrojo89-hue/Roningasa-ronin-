"""Prueba ../ql128 en sQLux con 128 K. Uso: SQLUX=... SQLUX_BIN=... python3 prueba128.py CARPETA [menu|partida NIVEL SEG]"""
import importlib.util, os, shutil, struct, subprocess, sys, tempfile, time
AQ = os.path.dirname(os.path.abspath(__file__)); SQ = os.environ["SQLUX"]
sp = importlib.util.spec_from_file_location("mcp", SQ + "/tools/sqlux-mcp.py"); mcp = importlib.util.module_from_spec(sp); sp.loader.exec_module(mcp)
sys.path.insert(0, os.path.join(AQ, "../../src/graficos")); from qlscr import vista_previa
cap, modo = sys.argv[1:3]; os.makedirs(cap, exist_ok=True); T = tempfile.mkdtemp(); shutil.copytree(AQ + "/../ql128", T + "/m")
if modo == "partida": subprocess.run([sys.executable, AQ + "/build.py", T + "/m/naves_bin", "-DQ128", "-DAUTO", "-DDIOS", "-DNIVEL0=" + sys.argv[3]], check=True, stdout=subprocess.DEVNULL)
open(T + "/i.ini", "w").write("ROMDIR = %s/roms\nSYSROM = Minerva_1.98a1.bin\nRAMTOP = 256\nFAST_STARTUP = 1\nDEVICE = MDV1,%s/m/,qdos-like\nBOOT_DEVICE = MDV1\nSPEED = 1\nSOUND = 1\n" % (SQ, T))
os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy"); E = mcp.Emulator([os.environ["SQLUX_BIN"], "-f", T + "/i.ini"], T)
def foto(n): vista_previa(bytes(E.request(mcp.SCREEN_MEMORY))[-32768:], 1).resize((512, 384), 0).save("%s/%s.png" % (cap, n))
def tecla(k, ms=100): E.request(mcp.KEY, ms, 0, k.encode()); time.sleep(ms / 1000 + .15)
def mem(a, n): return bytes(E.request(mcp.MEMORY, a, n))
def cod():                                       # el juego ya en marcha
    for a in range(0x28000, 0x40000, 0x8000):
        i = mem(a, 0x8000 + 4 if a < 0x38000 else 0x8000).find(b"ADR1")
        if i >= 0: return a + i
try:
    t0 = time.time(); p = None
    while not p and time.time() - t0 < 25: time.sleep(.7); p = cod()
    time.sleep(1.5); foto("a_presenta"); libre = struct.unpack(">5L", mem(0x2800C, 20)); print("juego en", hex(p - 8), "libre hasta BASIC", libre[1] - libre[0])
    tecla("Space"); time.sleep(5)
    if modo == "partida":
        a = struct.unpack(">4H", mem(p + 4, 8)); t0 = time.time(); i = 0
        while time.time() - t0 < float(sys.argv[4]): time.sleep(8); foto("p%s_%d" % (sys.argv[3], i)); i += 1
        b = struct.unpack(">4H", mem(p + 4, 8)); print("nivel", sys.argv[3], "%.1f fotogramas/s, fuera de paso %.1f %%, peor %d/50 s, bufer+sprites %d" % ((b[0] - a[0]) / (time.time() - t0), 100 * b[1] / b[0], b[2], b[3] * 16))
    else:
        foto("b_menu"); tecla("A"); tecla("Space"); time.sleep(1.5); foto("c_controles"); tecla("Space"); time.sleep(1); tecla("A"); tecla("Space"); time.sleep(1.5); foto("d_ayuda")
        tecla("Space"); time.sleep(1); tecla("Q"); tecla("Q"); tecla("Space"); time.sleep(.7); foto("e_dificultad"); tecla("A"); tecla("Space"); time.sleep(4); foto("f_nivel")
        for k in "QWERTY": tecla(k)
        tecla("Space", 900); tecla("Space", 900); foto("g_juego"); tecla("Escape", 700); time.sleep(3.5); foto("h_vuelta")
        tecla("Space"); time.sleep(.7); tecla("Space"); time.sleep(4); foto("i_segunda"); tecla("Escape", 700); time.sleep(3.5); tecla("Q"); time.sleep(.3); foto("j_antes"); tecla("Space"); time.sleep(3); foto("k_salir")
finally: E.close(); shutil.rmtree(T, ignore_errors=True)
