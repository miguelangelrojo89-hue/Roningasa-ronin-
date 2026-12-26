"""Los 20 niveles con teclas al azar: accesos a direcciones impares (el 68008 se cuelga, los emuladores no), escrituras fuera de sitio,
uso de la pila y pantalla igual a la de un repintado completo. Uso: python3 test_direcciones.py 0 5 19   (19 = Shogun)"""
import test_jefe as T,random,hashlib,sys
from unicorn import *; from unicorn.m68k_const import *
from collections import Counter
def go(l,flags,frames,ks,ini):
    import subprocess
    r=subprocess.run(["python3","-B","build.py","-DTEST","-DSTARTLVL=%d"%l]+flags,capture_output=True,text=True); assert r.returncode==0,r.stderr
    T.nm={x.split()[2]:int(x.split()[0],16) for x in subprocess.run(["m68k-linux-gnu-nm","t0.elf"],capture_output=True,text=True).stdout.split("\n") if len(x.split())==3}
    T.img=open("ronin.bin","rb").read()
    uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN); uc.ctl_set_cpu_model(UC_CPU_M68K_M68000); uc.mem_map(0,0x100000); uc.mem_write(T.LOAD,T.img); uc.reg_write(UC_M68K_REG_A7,T.SP-4); uc.mem_write(T.SP-4,T.RET.to_bytes(4,'big'))
    end=T.LOAD+len(T.img); tab=T.LOAD+T.nm['__image_end']; st={'f':0,'pmin':end,'usr':T.SP}; bad=Counter(); H=[]
    def mem(uc,acc,a,size,val,ud):
        if size>1 and a&1: bad['IMPAR %x pc %x t%d'%(a,uc.reg_read(UC_M68K_REG_PC)-T.LOAD,size)]+=1
        if tab<=a<end and st['f']>0: st['pmin']=min(st['pmin'],a)
        if 0x60000<a<T.SP: st['usr']=min(st['usr'],a)
        elif not(T.LOAD<=a<end or 0x20000<=a<0x28000 or 0x1F000<=a<0x1F010 or a>=T.SP-4): bad['FUERA %x'%a]+=1
        if a==0x1F004 and acc==UC_MEM_WRITE:
            st['f']+=1; f=st['f']; H.append(bytes(uc.mem_read(0x20000,32768))+bytes([T.u8(uc,'state'),T.u8(uc,'bphase'),T.u8(uc,'bst'),T.u8(uc,'lvl')])) 
            if ini: ini(uc,f)
            uc.mem_write(0x1F000,bytes([ks(f) if f<frames else 8,0,0]))
    uc.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,mem); uc.emu_start(T.LOAD,T.RET,timeout=280*1000000)
    return H,st,end,tab,bad,uc.reg_read(UC_M68K_REG_PC)==T.RET and uc.reg_read(UC_M68K_REG_A7)==T.SP
def ini(uc,f):
    if f>150 and f<1900: T.w8(uc,'lives',9)
    for a,h,s in ((400,6,0),(700,3,0),(1300,2,3),(1700,1,3)):
        if f==a: T.w8(uc,'bhp',h); T.w8(uc,'bflash',0); T.w8(uc,'bst',s); T.w8(uc,'bt1',60); T.star(uc)
A=sys.argv[1:]
for l in map(int,A):
    random.seed(l); seq=[random.choice([0,2,16,16,4,128,64,20,6]) for _ in range(300)]
    ks=lambda f:seq[(f//9)%300]; n=1800 if l==19 else 500
    i=ini if l==19 else (lambda uc,f:T.w8(uc,'lives',9))
    a=go(l,[],n,ks,i); b=go(l,["-DREPINTA"],n,ks,i)
    
    def lim(h):
        if l!=19: return h
        return b''.join(h[y*128+(0 if not 28<=y<208 else 14):y*128+128] for y in range(256))+h[-4:]
    d=[k for k in range(min(len(a[0]),len(b[0]))) if a[0][k][-4]!=4 and lim(a[0][k])!=lim(b[0][k])]
    print('nivel',l+1,'fot',len(a[0]),'distintos',len(d),d[:5],'pila propia',a[2]-a[1]['pmin'],'de',a[2]-a[3],'pila BASIC',T.SP-a[1]['usr'],'mal',dict(a[4]),'sale bien' if a[5] else 'NO SALE','estados',sorted(set(h[-4:-1] for h in a[0])) if l==19 else '')
