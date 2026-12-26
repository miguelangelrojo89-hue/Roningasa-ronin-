import subprocess,struct,sys
CC="m68k-linux-gnu-gcc";LD="m68k-linux-gnu-ld";OC="m68k-linux-gnu-objcopy"
# -fno-store-merging: gcc junta escrituras de bytes en un clr.w/clr.l aunque la direccion sea impar, y ahi el 68008 se cuelga
extra=sys.argv[1:]  # p.ej. -DTEST
fl="-m68000 -mshort -Os -ffreestanding -fno-builtin -fno-pic -fno-pie -fomit-frame-pointer -fno-stack-protector -fno-asynchronous-unwind-tables -fno-zero-initialized-in-bss -fno-tree-loop-distribute-patterns -Wall -Wno-misleading-indentation -fno-ivopts -fno-tree-slsr -mstrict-align -fno-store-merging".split()
def run(c): 
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode: print(r.stderr); sys.exit(1)
    if r.stderr.strip(): print(r.stderr)
run([CC]+fl+extra+["-c","game.c","-o","game.o"])
run([CC,"-m68000","-c","start.S","-o","start.o"])
def link(base):
    open("l.ld","w").write("""SECTIONS{ . = %d; .text : { *(.text.start) *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) *(.bss*) *(COMMON) } . = ALIGN(4); __image_end = .; }"""%base)
    run([LD,"-T","l.ld","-nostdlib","-o","t%d.elf"%base,"start.o","game.o"])
    run([OC,"-O","binary","t%d.elf"%base,"t%d.bin"%base])
    return open("t%d.bin"%base,"rb").read()
A=link(0); D=0x11223344; B=link(D)
assert len(A)==len(B)
rel=[];i=0;diffs=set(j for j in range(len(A)) if A[j]!=B[j])
while i<len(A)-3:
    if i in diffs:
        a=struct.unpack(">I",A[i:i+4])[0]; b=struct.unpack(">I",B[i:i+4])[0]
        assert i%2==0 and b-a==D,(i,hex(a),hex(b))
        rel.append(i); i+=4
    else: i+=1
assert len(rel)*4>=1500,"la tabla de reubicaciones hace de pila: demasiado pequena"
import re                 # palabras o palabras largas en direcciones impares: el 68008 se para (el emulador no)
for l in subprocess.run(["m68k-linux-gnu-objdump","-d","t0.elf"],capture_output=True,text=True).stdout.split("\n"):
    t=l.split("\t")
    if len(t)>2 and re.match(r"(move|movea|movem|clr|tst|cmp|cmpi|add|addi|addq|sub|subi|subq|and|andi|or|ori|eor|eori|neg|not)[wl] ",t[2]):
        for a in re.findall(r"(?<![#0-9a-fx])([0-9a-f]+) <",t[2]): assert int(a,16)%2==0,"direccion impar: "+l
        for a in re.findall(r"%(?:sp|fp)@\((-?\d+)\)",t[2]): assert int(a)%2==0,"pila impar: "+l
covered=set(j for r in rel for j in range(r,r+4)); assert diffs<=covered
A=A+b'\0'*((-len(A))%4)   # __image_end esta alineado a 4: la tabla de reubicaciones debe empezar justo ahi
img=A+b"".join(struct.pack(">I",r) for r in rel)+struct.pack(">I",0xFFFFFFFF)
# __image_end debe coincidir con len(A)
assert len(img)<=48000,"no cabe en el RESPR(48000) de ronin_bas"
open("ronin.bin","wb").write(img)
print("codigo+datos:",len(A),"bytes, reubicaciones:",len(rel),"total .bin:",len(img))
