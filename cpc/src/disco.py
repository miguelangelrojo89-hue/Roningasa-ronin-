"""Imagen de disco .dsk para el CPC (formato DATA de AMSDOS, 178 K)."""
import struct
def cabecera(nom, dat, dirc, ent):
    n, e = nom.split("."); c = bytearray(128); c[1:12] = (n.ljust(8) + e.ljust(3)).encode(); c[18] = 2
    c[21:23] = struct.pack("<H", dirc); c[24:26] = struct.pack("<H", len(dat)); c[26:28] = struct.pack("<H", ent); c[64:67] = struct.pack("<I", len(dat))[:3]
    c[67:69] = struct.pack("<H", sum(c[:67])); return bytes(c) + dat
def dsk(fich):                                       # [(nombre, bytes ya con cabecera si la llevan)]
    B = 1024; datos = bytearray(b"\xe5" * (180 * 1024)); dire = []; blo = 2
    for nom, d in fich:
        n, e = nom.split("."); reg = (len(d) + 127) // 128; nb = (len(d) + B - 1) // B; bl = list(range(blo, blo + nb)); blo += nb
        datos[bl[0] * B:bl[0] * B + len(d)] = d
        if len(d) % 128: datos[bl[0] * B + len(d):bl[0] * B + reg * 128] = b"\x1a" * (reg * 128 - len(d))
        for x in range(0, (nb + 15) // 16):
            q = bl[x * 16:x * 16 + 16]; r = min(128, reg - x * 128)
            dire.append(bytes([0]) + (n.ljust(8) + e.ljust(3)).encode() + bytes([x, 0, 0, r]) + bytes(q).ljust(16, b"\0"))
    assert blo <= 180 and len(dire) <= 64, "no cabe en el disco"
    di = b"".join(dire); datos[:len(di)] = di
    o = bytearray(b"MV - CPCEMU Disk-File\r\nDisk-Info\r\n".ljust(48, b"\0") + bytes([40, 1]) + struct.pack("<H", 256 + 9 * 512)); o = o.ljust(256, b"\0")
    orden = [0xC1, 0xC6, 0xC2, 0xC7, 0xC3, 0xC8, 0xC4, 0xC9, 0xC5]
    for t in range(40):
        o += (b"Track-Info\r\n".ljust(16, b"\0") + bytes([t, 0, 0, 0, 2, 9, 0x4E, 0xE5]) + b"".join(bytes([t, 0, s, 2, 0, 0, 0, 0]) for s in orden)).ljust(256, b"\0")
        for s in orden: k = (t * 9 + s - 0xC1) * 512; o += datos[k:k + 512]
    return bytes(o)
def lee(d):                                          # vuelve a leer los ficheros, para comprobar
    sec = {}
    for t in range(40):
        p = 256 + t * (256 + 9 * 512)
        for i in range(9): sec[t, d[p + 24 + i * 8 + 2] - 0xC1] = d[p + 256 + i * 512:p + 768 + i * 512]
    dat = b"".join(sec[t, s] for t in range(40) for s in range(9)); f = {}
    for i in range(64):
        e = dat[i * 32:i * 32 + 32]
        if e[0] == 0xE5: continue
        n = e[1:9].decode().strip() + "." + e[9:12].decode().strip(); f[n] = f.get(n, b"") + b"".join(dat[b * 1024:b * 1024 + 1024] for b in e[16:] if b)[:e[15] * 128]
    return f
