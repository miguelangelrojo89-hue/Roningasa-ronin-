import subprocess
from unicorn import *
from unicorn.m68k_const import *
LOAD=0x30000;SP=0x70000;RET=0x500
nm={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(["m68k-linux-gnu-nm","t0.elf"],capture_output=True,text=True).stdout.split("\n") if len(l.split())==3}
img=open("ronin.bin","rb").read()
def rd(uc,sym,n=1): return int.from_bytes(uc.mem_read(LOAD+nm[sym],n),'big')
def grid(uc): return [bytes(uc.mem_read(LOAD+nm['g']+y*32,28)) for y in range(15)]
def find(gr,ch): return [(x,y) for y in range(15) for x in range(28) if gr[y][x]==ord(ch)]
def free(gr,x,y): return 0<=x<28 and gr[y][x] in b' $k' and gr[y+1][x] in b'#=r'
def run(frames,actions):
    uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
    uc.mem_map(0,0x100000);uc.mem_write(LOAD,img)
    uc.reg_write(UC_M68K_REG_A7,SP-4);uc.mem_write(SP-4,RET.to_bytes(4,'big'))
    st={'f':0,'o':{}}
    def onw(uc,acc,addr,size,val,ud):
        if addr==0x1F004:
            st['f']+=1; f=st['f']
            keys=0
            if f in actions: keys=actions[f](uc,st) or 0
            if 'k' in st: keys=st['k'](f) if callable(st['k']) else keys
            uc.mem_write(0x1F000,bytes([keys if f<frames else 8,0,0]))
    uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
    st['uc']=uc
    return uc,st
def tele(uc,x,y): uc.mem_write(LOAD+nm['p'],x.to_bytes(2,'big')+y.to_bytes(2,'big'))
R,L=16,2
# ---------- moneda 50 = vida ----------
uc,st=run(80,{})
snap={}
def a10(uc,st):
    gr=grid(uc); cx,cy=find(gr,'$')[0]
    n=[(cx-1,cy,R)] if free(gr,cx-1,cy) else [(cx+1,cy,L)]
    x,y,k=n[0]; tele(uc,x,y); uc.mem_write(LOAD+nm['coins'],bytes([49]))
    for i in range(5): uc.mem_write(LOAD+nm['en']+i*14+12,bytes([1]))   # sin enemigos: aislar la mecanica
    snap.update(lives=rd(uc,'lives'),score=rd(uc,'score',2)); st['dir']=k
def hold(f): return st['dir'] if 12<=f<40 else 0
st['k']=hold
# registrar acciones
import types
actions={10:a10}
uc,st=run(80,actions); st['k']=lambda f: st.get('dir',0) if 12<=f<30 else 0
try: uc.emu_start(LOAD,RET,timeout=60*1000000)
except UcError as e: print("error",e)
print("moneda numero 50: monedas=%d (debe ser 0), vidas %d -> %d (debe subir 1), puntos %d -> %d (+100)"%(rd(uc,'coins'),snap['lives'],rd(uc,'lives'),snap['score'],rd(uc,'score',2)))
# ---------- llave y puerta ----------
res={}
uc,st=run(200,{})
def b10(uc,st):
    gr=grid(uc); kx,ky=find(gr,'k')[0]
    cand=[(kx-1,ky,R),(kx+1,ky,L)]
    for x,y,k in cand:
        if free(gr,x,y): tele(uc,x,y); st['dir']=k; break
    res['haskey_antes']=rd(uc,'haskey')
def c40(uc,st):
    res['haskey_tras_llave']=rd(uc,'haskey')
    tele(uc,26,1); st['dir']=R      # junto a la puerta
def d90(uc,st):
    res['estado_con_llave']=rd(uc,'state'); res['puntos']=rd(uc,'score',2)
actions={10:b10,40:c40,90:d90}
uc,st=run(100,actions)
def keyf(f):
    if 12<=f<30: return st.get('dir',0)
    if 42<=f<70: return st.get('dir',0)
    return 0
st['k']=keyf
uc.emu_start(LOAD,RET,timeout=60*1000000)
print("llave: antes=%d, tras recogerla=%d (debe ser 1); tras cruzar la puerta con llave: estado=%d (1=nivel superado), puntos=%d"%(res['haskey_antes'],res['haskey_tras_llave'],res['estado_con_llave'],res['puntos']))
# ---------- puerta sin llave ----------
res2={}
uc,st=run(100,{})
def e10(uc,st): tele(uc,26,1); st['dir']=R; uc.mem_write(LOAD+nm['coins'],bytes([10]))
def f90(uc,st): res2['estado']=rd(uc,'state')
uc,st=run(100,{10:e10,90:f90}); st['k']=lambda f: R if 12<=f<70 else 0
uc.emu_start(LOAD,RET,timeout=60*1000000)
print("puerta sin llave (aunque se tengan monedas): estado=%d (0=sigue jugando)"%res2['estado'])
