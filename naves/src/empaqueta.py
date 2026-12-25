"""Prepara la carpeta ../ql completa: juego, BASIC para disquete y disco duro, pantallas y musica."""
import os, re, shutil, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); QL = os.path.join(AQ, "../ql")
MEM = 108000                                    # codigo + bufer de 26 KB + sprites (naves.c)
for p in ("build.py", "portada_naves.py"): subprocess.run([sys.executable, os.path.join(AQ, p)], check=True)
t = open(os.path.join(AQ, "naves_bas.txt")).read().replace("@MEM@", str(MEM))
for n, dev in (("naves_bas", "flp1_"), ("naves_win_bas", "win1_")): open(os.path.join(QL, n), "w", newline="\n").write(t.replace("@DEV@", dev))
open(os.path.join(QL, "boot"), "w").write("10 LRUN flp1_naves_bas\n"); open(os.path.join(QL, "boot_naves"), "w").write("10 LRUN win1_naves_win_bas\n")
subprocess.run([sys.executable, os.path.join(AQ, "../musica/haz.py"), os.path.join(QL, "musica_bin"), "1"], check=True)      # 1 = Orbita
