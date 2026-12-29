#!/usr/bin/env python3
"""Hace prueba_mister.c10, la cinta de diagnostico (../pruebas/test.s)"""
import os, subprocess, sys
import build as B
d = os.path.join(B.AQ, ".."); s = os.path.join(d, "t.srec"); r = subprocess.run([B.A.CRASM, "-o", s, os.path.join(d, "pruebas/test.s")], capture_output=True, text=True, errors="replace")
if not os.path.exists(s): sys.exit(r.stdout + r.stderr)
m = B.A.srec(open(s).read()); os.remove(s); a, f = min(m), max(m) + 1; assert a == 0x4C00 and f < 0x4F60; b = bytes(m[i] for i in range(a, f)); open(os.path.join(d, "prueba_mister.c10"), "wb").write(B.A.c10(B.A.k7(b, "PRUEBA", a))); open(os.path.join(d, "prueba_alice.wav"), "wb").write(B.A.onda(b, "PRUEBA", a)); print(len(b), "octetos")
if len(sys.argv) > 1: open(sys.argv[1], "wb").write(b)
