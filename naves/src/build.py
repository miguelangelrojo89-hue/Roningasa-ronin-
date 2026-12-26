"""Compila naves_bin (codigo + datos + tabla de reubicaciones), igual que el build.py del Ronin.
Uso: python3 build.py [salida] [-DAUTO -DNIVEL0=3 ...]"""
import os, struct, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); P = "m68k-linux-gnu-"
arg = sys.argv[1:]; sal = os.path.abspath(arg.pop(0)) if arg and arg[0][0] != "-" else os.path.join(AQ, "../ql/naves_bin")
FL = ("-m68000 -mstrict-align -fno-store-merging -mshort -Os -ffreestanding -fno-builtin -fno-pic -fno-pie -fomit-frame-pointer -fno-stack-protector -fno-asynchronous-unwind-tables "
      "-fno-zero-initialized-in-bss -fno-tree-loop-distribute-patterns -fno-ivopts -fno-tree-slsr -Wall -Wno-misleading-indentation").split()
def run(*c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.stderr.strip(): print(r.stderr)
    if r.returncode: sys.exit(1)
subprocess.run([sys.executable, os.path.join(AQ, "gen_datos.py"), *(["128"] if "-DQ128" in arg else [])], check=True)
with tempfile.TemporaryDirectory() as T:
    run(P + "gcc", *FL, *arg, "-c", AQ + "/naves.c", "-o", T + "/n.o")
    for f in ("start", "rutinas"): run(P + "gcc", "-m68000", *[a for a in arg if a == "-DQ128"], "-c", "%s/%s.S" % (AQ, f), "-o", "%s/%s.o" % (T, f))
    def link(base):
        open(T + "/l.ld", "w").write("SECTIONS{ . = %d; .text : { *(.text.start) *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) *(.bss*) *(COMMON) } . = ALIGN(4); __image_end = .; }" % base)
        run(P + "ld", "--no-warn-rwx-segments", "-z", "noexecstack", "-T", T + "/l.ld", "-nostdlib", "-o", T + "/n.elf", T + "/start.o", T + "/n.o", T + "/rutinas.o"); run(P + "objcopy", "-O", "binary", T + "/n.elf", T + "/n.bin")
        return open(T + "/n.bin", "rb").read()
    A = link(0)
    if os.environ.get('ELF'): __import__('shutil').copy(T + '/n.elf', os.environ['ELF'])
    D = 0x11223344; B = link(D)
dif = {i for i in range(len(A)) if A[i] != B[i]}; rel = []; i = 0
while i < len(A) - 3:
    if i in dif:
        a, b = struct.unpack(">I", A[i:i+4])[0], struct.unpack(">I", B[i:i+4])[0]; assert i % 2 == 0 and b - a == D, hex(i)
        rel.append(i); i += 4
    else: i += 1
A += b"\0" * (-len(A) % 4)
open(sal, "wb").write(A + b"".join(struct.pack(">I", r) for r in rel) + b"\xff" * 4)
print("codigo+datos %d, reubicaciones %d, total %d" % (len(A), len(rel), len(A) + 4 * len(rel) + 4))
