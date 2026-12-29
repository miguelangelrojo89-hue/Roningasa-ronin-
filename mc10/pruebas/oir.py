"""De los momentos en que se mueve el altavoz (prueba.py ... sonido) saca un .wav y cuanto se desvian. oir.py APUNTES SALIDA.wav"""
import struct, sys
z = open(sys.argv[1], "rb").read(); z = z[(len(z) - 9312) % 2:-9312]; q = [z[i] << 8 | z[i + 1] for i in range(0, len(z) - 1, 2)]; t = 0; T = [0]
for a, b in zip(q, q[1:]): t += (b - a) & 65535; T.append(t)
o = bytearray(); n = 0; v = 60; hz = 22050
for x in T:
    f = x * hz // 1000000
    while n < f: o.append(128 + v); n += 1
    v = -v
open(sys.argv[2], "wb").write(b"RIFF" + struct.pack("<I", 36 + len(o)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, hz, hz, 1, 8) + b"data" + struct.pack("<I", len(o)) + o)
d = [b - a for a, b in zip(T, T[1:])]; print(len(T), "cambios en", round(t / 1e6, 1), "s"); print("primeros:", d[:60]); print("a media partida:", d[len(d) // 2:len(d) // 2 + 60])
