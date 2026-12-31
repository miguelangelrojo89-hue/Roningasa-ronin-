"""Cinta del Enterprise en WAV, a la velocidad rapida (unos 2400 baudios).
Un 1 es una onda de 8/24000 de segundo y un 0 de 12/24000; el tono guia, de 10, y la onda de sincronismo, de 16.
Cada trozo lleva guia, sincronismo, 00, 6A y sus bloques: largo (0 = 256), datos y CRC. El primero, con FF, es el nombre."""
import wave
HZ = 48000
ONDA = {n: b"\xE0" * n + b"\x20" * n for n in (8, 10, 12, 16)}; NADA = b"\x80"
BYTE = [b"".join(ONDA[8 if b >> i & 1 else 12] for i in range(8)) for b in range(256)]
def crc(d):
    c = 0
    for b in d:
        for i in range(8):
            c ^= (b >> i & 1) << 15
            if c & 0x8000: c ^= 0x0810
            c = (c << 1 | c >> 15) & 0xFFFF
    return c
def oct(d): return b"".join(BYTE[b] for b in d)
def bloque(d): c = crc(d); return oct(bytes([len(d) & 255]) + d + bytes([c & 255, c >> 8]))
def trozo(cab, bloques, guia): return NADA * (HZ // 4) + ONDA[10] * int(guia * 2400) + ONDA[16] + oct(bytes([0, 0x6A, cab])) + b"".join(map(bloque, bloques)) + ONDA[10] * 150 + NADA * (HZ // 4)
def fichero(n, d, guia=5):
    t = [d[i:i + 4096] for i in range(0, len(d), 4096)]; o = trozo(0xFF, [bytes([0xFF, len(n)]) + n.encode()], guia)
    for x in t: b = [x[i:i + 256] for i in range(0, len(x), 256)]; o += trozo(len(b), b, 2)
    assert len(d) % 4096, "haria falta un trozo final vacio"; return o
def wav(f, fich):
    """entre fichero y fichero, silencio de sobra por si el casete no lo para el ordenador"""
    o = NADA * HZ + (NADA * (HZ * 2)).join(fichero(*x) for x in fich) + NADA * HZ
    with wave.open(f, "wb") as w: w.setnchannels(1); w.setsampwidth(1); w.setframerate(HZ); w.writeframes(o)
    return len(o) / HZ
