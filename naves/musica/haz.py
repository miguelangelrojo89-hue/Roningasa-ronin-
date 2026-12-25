"""Ensambla el reproductor de la QSound (toca.S) con un tema de gen.py. Uso: python3 haz.py SALIDA [numero=1]"""
import os, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from gen import TEMAS, I, periodo
def haz(sal, num=1):
    nom, _, tempo, voces = TEMAS[num - 1](); L = voces[0][1]
    usa = sorted({i for s, _ in voces for _, n, i, _ in s if n is not None}); notas = sorted({n for s, _ in voces for _, n, _, _ in s if n is not None})
    for i in usa: q = I[i]; assert q["arp"] == (0,) and not q["vib"][0] and not q["ruido"] and not q["cae"] and q["tono"], "toca.S solo sabe envolventes: " + i
    env, pos = [0, 255], {}                          # envolventes; la primera es el silencio
    for i in usa: pos[i] = len(env); env += I[i]["vol"] + [255]
    assert len(env) < 256 and len(notas) < 128
    dat, ini = [], []
    for s, l in voces:
        assert l == L and not any(d for *_, d in s); s = sorted(s, key=lambda e: e[0])
        if s[0][0]: s = [(0, None, None, 0)] + s
        ini.append(6 + len(dat))
        for k, (t, n, i, _) in enumerate(s):
            d = (s[k + 1][0] if k + 1 < len(s) else L) - t; assert d < 256
            if d: dat += [d, 0 if n is None else 2 * notas.index(n), 0 if n is None else pos[i]]
        dat.append(0)
    b = lambda v: "\t.byte\t" + ",".join(map(str, v)) + "\n"
    with tempfile.TemporaryDirectory() as T:
        open(T + "/tema.inc", "w").write("| %s\n\t.set\tTEMPO,%d\nsitios:\t.long\t0xC0000,0x10000,0x14000,0xC000,0\n\t.balign 2\ntonos:\t.word\t%s\nindice:\t.word\t%s\n%smudo:\n%s\t.balign 2\n" % (nom, tempo, ",".join(str(periodo(n)) for n in notas), ",".join(map(str, ini)), b(dat), b(env)))
        P = "m68k-linux-gnu-"; subprocess.run([P + "gcc", "-m68000", "-I", T, "-c", AQ + "/toca.S", "-Wa,-I," + T, "-o", T + "/m.o"], check=True)
        subprocess.run([P + "ld", "-Ttext=0", "-e", "0", "-o", T + "/m.elf", T + "/m.o"], check=True); subprocess.run([P + "objcopy", "-O", "binary", T + "/m.elf", sal], check=True)
    print("musica_bin: %s, %d bytes" % (nom, os.path.getsize(sal))); assert os.path.getsize(sal) <= 2048
if __name__ == "__main__": haz(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
