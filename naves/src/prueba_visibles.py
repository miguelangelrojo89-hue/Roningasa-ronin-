"""Comprueba que todo enemigo vivo esta dibujado en pantalla, encadenando el nivel n con los siguientes.
Uso: python3 prueba_visibles.py nivel(0-5) dificultad(0-2) [fotogramas] [valor]. En cada llamada al sistema se machacan con
"valor" los registros que QDOS no promete conservar. Unos pocos invisibles del patron 7 son su primer fotograma."""
import re,struct,subprocess,sys,collections,os,tempfile
from unicorn import *; from unicorn.m68k_const import *
T,DIF=sys.argv[1],int(sys.argv[2]); MAXF=int(sys.argv[3]) if len(sys.argv)>3 else 2600; D=tempfile.mkdtemp()
subprocess.run([sys.executable,os.path.dirname(os.path.abspath(__file__))+"/build.py",f"{D}/x{T}.bin","-DAUTO","-DDIOS","-DSIGUE","-DNIVEL0="+T],env={**os.environ,"ELF":f"{D}/e{T}.elf"},check=True,stdout=subprocess.DEVNULL)
E=f'{D}/e{T}.elf'; L=0x50000; img=open(f'{D}/x{T}.bin','rb').read()
nm={s:int(a,16)+L for a,s in re.findall(r"^(\w+) \w (\S+)$",subprocess.run(["m68k-linux-gnu-nm",E],capture_output=True,text=True).stdout,re.M)}
dis=subprocess.run(["m68k-linux-gnu-objdump","-d","-m","68000",E],capture_output=True,text=True).stdout
tr=[int(a,16)+L for a in re.findall(r"^\s*([0-9a-f]+):\s+4e41",dis,re.M)]
uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN); uc.ctl_set_cpu_model(UC_CPU_M68K_M68000); uc.mem_map(0,0x100000); uc.mem_write(L,img)
uc.mem_write(0x9FFF8,struct.pack(">L",0x500)); uc.reg_write(UC_M68K_REG_A7,0x9FFF8); uc.reg_write(UC_M68K_REG_D1,DIF)
b=lambda a:uc.mem_read(a,1)[0]; w=lambda a:struct.unpack(">H",uc.mem_read(a,2))[0]
BAS=int(sys.argv[4],0) if len(sys.argv)>4 else 0
st=[0]; vis=collections.Counter(); inv=collections.Counter(); ej={}
def sus(u,a,s,d):
    if u.reg_read(UC_M68K_REG_D0)&255==8: u.mem_write(nm['tics'],struct.pack(">H",(w(nm['tics'])+1)&65535))
    else:
        u.reg_write(UC_M68K_REG_D1,0)
        if BAS is not None and u.reg_read(UC_M68K_REG_D0)&255==0x11: [u.reg_write(q,BAS) for q in (UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)]
def fr(u,a,s,d):
    st[0]+=1; niv=b(nm['nivel'])
    if st[0]>MAXF: u.emu_stop(); return
    e=bytes(u.mem_read(nm['ene'],18*8)); scr=None
    for i in range(8):
        r=e[i*18:i*18+18]; t,x,y,_=struct.unpack(">4h",r[10:18])
        if r[0] and t>1 and 24<=x<=216 and 34<=y<=214:
            if scr is None: scr=u.mem_read(0x20000,32768)
            n=0
            for yy in range(y,y+11):
                for c in range(x>>2,(x+15>>2)+1): n+=bin(scr[yy*128+c*2]&0xAA).count('1')+bin(scr[yy*128+c*2+1]).count('1')
            k=(niv+1,r[1],r[2]); (vis if n>=12 else inv)[k]+=1
            if n<12: ej.setdefault(k,(st[0],i,t,x,y,n))
for a in tr: uc.mem_write(a,b"\x4e\x71"); uc.hook_add(UC_HOOK_CODE,sus,None,a,a)
f=nm.get('teclas') or nm['keyrow']
cnt=[0]
uc.hook_add(UC_HOOK_CODE,fr,None,nm['sincro'],nm['sincro'])
try: uc.emu_start(L,0x500)
except UcError as x: print('ERR',x,hex(uc.reg_read(UC_M68K_REG_PC)-L))
print(T,'dif',DIF,'nivel final',b(nm['nivel'])+1,'fot',st[0],'visibles',sum(vis.values()),'INVISIBLES',dict(inv),ej)
