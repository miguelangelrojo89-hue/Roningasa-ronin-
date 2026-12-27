"""Compara, nota a nota, lo que sid.s manda al SID (corriendo en sim65) con la partitura. Tambien cuenta los ciclos que gasta. Uso: python3 -B musica.py"""
import os, re, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); SR = AQ + "/../src"; sys.path.insert(0, SR)
import musica as M, sonido as S
S.escribe(); t = tempfile.mkdtemp(); sh = lambda *a: subprocess.run(a, check=True, cwd=SR)
sh("ca65", "-DPRUEBA", "-o", t + "/sid.o", "sid.s"); sh("cl65", "-t", "sim6502", "-O", "-C", AQ + "/sim.cfg", "-o", t + "/toca", AQ + "/toca.c", t + "/sid.o")
mal = 0
for k, f in enumerate(M.TEMAS):
    nom, tempo, v = f(); L = v[0][1]; vu = 2; n = L * tempo * vu + 8; r = subprocess.run(["sim65", "-c", t + "/toca", str(k + 1), str(n), "1"], capture_output=True); d = r.stdout; med, z = (subprocess.run(["sim65", "-c", t + "/toca", str(k + 1), str(x), "1", "mide"], capture_output=True) for x in (n, 0))
    assert len(d[:d.rindex(b" cycles")]) >= 26 * n, (nom, len(d), n); cic = lambda x: int(re.search(rb"(\d+) cycles", x.stdout[-24:])[1]); F = [d[26 * i:26 * i + 26] for i in range(n)]; no = 0
    for c, (s, _) in enumerate(v):
        for w in range(vu):
            for j, (a, m, i, des) in enumerate(sorted(s, key=lambda e: e[0])):
                q = (a + w * L) * tempo; x = F[q + 2]; fr = x[7 * c] | x[7 * c + 1] << 8; g = x[7 * c + 4] & 1; no += 1
                if m is None:
                    if g: mal += 1; print(nom, c, a, "deberia callar")
                    continue
                on = [o - 1000 if o >= 900 else m + o for _, o in M.I[i]["onda"]]; cor = M.I[i]["corta"]
                if not des and not any(abs(fr - S.frec(o)) <= max(2, S.frec(o) * .012) for o in on): mal += 1; print(nom, c, a, i, "suena", fr, "y tocaba", [S.frec(o) for o in on])
                if des and tempo * 4 < 40:                # al final del deslizamiento tiene que haber llegado
                    e = sorted(s, key=lambda e: e[0]); fin = e[j + 1][0] if j + 1 < len(e) else L; h = min(q + (fin - a) * tempo - 1, n - 1); x = F[h]; fr = x[7 * c] | x[7 * c + 1] << 8
                    if (fin - a) >= 4 and not any(abs(fr - S.frec(o)) <= S.frec(o) * .04 for o in on): mal += 1; print(nom, c, a, i, "no llega", fr, [S.frec(o) for o in on])
                if not cor and not g: mal += 1; print(nom, c, a, i, "sin pulsar")
                if not des and q > 0 and a and F[q - 1][7 * c + 4] & 1: mal += 1; print(nom, c, a, "sin corte antes")
    print("%-22s %4d notas, %d s; ciclos por fotograma %d" % (nom, no, L * tempo / 50, (cic(med) - cic(z)) / n - 30))
print("mal:", mal); sys.exit(mal > 0)
