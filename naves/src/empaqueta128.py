"""Prepara ../ql128: version para un QL original de 128 K con microdrive. Todo se carga una vez; jugando no se lee nada."""
import os, shutil, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); QL = os.path.join(AQ, "../ql128"); os.makedirs(QL, exist_ok=True)
MEM = 75600                                     # el maximo lo comprueba memoria128.py; un QL de 128 K admite unos 86 000
subprocess.run([sys.executable, AQ + "/build.py", QL + "/naves_bin", "-DQ128"], check=True)
for f in ("naves_pre_scr", "musica_bin"): shutil.copy(os.path.join(AQ, "../ql", f), QL)
B = """10 REMark ALAS DE RONIN - QL 128 K
20 MODE 8:WINDOW#0,512,20,0,236:PAPER#0,0:INK#0,6:CLS#0
30 LBYTES mdv1_naves_pre_scr,131072
40 m=%d:cod=PEEK_L(163868):IF PEEK(cod+8)=65 AND PEEK(cod+11)=49:GO TO 45
42 f=PEEK_L(163856)-PEEK_L(163852):IF f<m+1024:PRINT#0,"Memoria libre ";f;", necesaria ";m+1024:STOP
44 cod=RESPR(m)
45 mus=cod+70000
50 LBYTES mdv1_naves_bin,cod
60 LBYTES mdv1_musica_bin,mus
70 CALL mus
80 IF PEEK_L(mus+8)=0:PAUSE 500:ELSE PAUSE -1
90 CALL mus+4
100 CALL cod
110 REPeat v:IF INKEY$(#0)="":EXIT v
120 MODE 4:PAPER#1,0:INK#1,7:BORDER#1,0:CLS#1:PAPER#2,0:INK#2,7:BORDER#2,0:CLS#2:INK#0,7:CLS#0
130 PRINT#0,"RUN para volver a jugar"
""" % MEM
open(QL + "/boot", "w", newline="\n").write(B)
print({f: os.path.getsize(os.path.join(QL, f)) for f in sorted(os.listdir(QL))}, "total", sum(os.path.getsize(os.path.join(QL, f)) for f in os.listdir(QL)))
subprocess.run([sys.executable, os.path.join(AQ, "memoria128.py"), str(MEM)], check=True)
