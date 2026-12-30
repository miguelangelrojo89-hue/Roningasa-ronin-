"""Disquete de 720 K para el Enterprise (FAT12, el mismo formato que en un PC)."""
import struct
def fat12(fich):
    d = bytearray(1440 * 512); d[0:62] = b"\xeb\x3c\x90EXDOS1.4" + struct.pack("<HBHBHHBHHHII", 512, 2, 1, 2, 112, 1440, 0xF9, 3, 9, 2, 0, 0) + bytes(26); d[510:512] = b"\x55\xaa"
    fat = [0xFF9, 0xFFF] + [0] * 713; cl = 2; raiz = 7 * 512
    for i, (n, x) in enumerate(fich):
        k = (len(x) + 1023) // 1024; a, e = n.split("."); assert cl + k <= 715
        for j in range(k): fat[cl + j] = cl + j + 1 if j < k - 1 else 0xFFF
        o = (14 + (cl - 2) * 2) * 512; d[o:o + len(x)] = x; d[raiz + 32 * i:raiz + 32 * i + 32] = (a.ljust(8) + e.ljust(3)).encode() + b"\x20" + bytes(10) + struct.pack("<HHHI", 0x6000, 0x5D9F, cl, len(x)); cl += k
    b = bytearray()
    for i in range(0, 714, 2): v = fat[i] | fat[i + 1] << 12; b += bytes([v & 255, v >> 8 & 255, v >> 16])
    for s in (1, 4): d[s * 512:s * 512 + len(b)] = b
    return bytes(d)
def lee(d):
    f = {}; t = d[512:4 * 512]; sig = lambda c: (t[c * 3 // 2] | t[c * 3 // 2 + 1] << 8) >> (4 if c & 1 else 0) & 0xFFF
    for i in range(112):
        e = d[7 * 512 + 32 * i:7 * 512 + 32 * i + 32]
        if not e[0]: break
        c, n = struct.unpack("<HI", e[26:32]); x = b""
        while c < 0xFF0: x += d[(14 + (c - 2) * 2) * 512:(16 + (c - 2) * 2) * 512]; c = sig(c)
        f[e[:8].decode().strip() + "." + e[8:11].decode().strip()] = x[:n]
    return f
