import subprocess
from unicorn import *
from unicorn.m68k_const import *
LOAD=0x30000;SP=0x70000;RET=0x500
nm={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(["m68k-linux-gnu-nm","t0.elf"],capture_output=True,text=True).stdout.split("\n") if len(l.split())==3}
img=open("ronin.bin","rb").read()
def rd(uc,sym,n=1): return int.from_bytes(uc.mem_read(LOAD+nm[sym],n),'big')
def run(frames,script,setup=None,final=None):
    uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
    uc.mem_map(0,0x100000);uc.mem_write(LOAD,img)
    uc.reg_write(UC_M68K_REG_A7,SP-4);uc.mem_write(SP-4,RET.to_bytes(4,'big'))
    st={'f':0,'out':{}}
    def onw(uc,acc,addr,size,val,ud):
        if addr==0x1F004:
            st['f']+=1; f=st['f']
            if setup and f==10: setup(uc)
            r1,r5,r6=script(f)
            uc.mem_write(0x1F000,bytes([r1,r5,r6]))
            if f==frames: st['out']=final(uc)
            if f>=frames: uc.mem_write(0x1F000,bytes([8,0,0]))      # ESC
    uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
    uc.emu_start(LOAD,RET,timeout=120*1000000)
    return st['out']
# ---- 1) paso automatico de nivel ----
def tele_win(uc):
    uc.mem_write(LOAD+nm['p'],(26).to_bytes(2,'big')+(1).to_bytes(2,'big'))
    uc.mem_write(LOAD+nm['haskey'],bytes([1])); uc.mem_write(LOAD+nm['g']+1*32+27,b'D')
res=run(130,lambda f:(16 if 10<=f<40 else 0,0,0),tele_win,lambda uc:dict(lvl=rd(uc,'lvl'),state=rd(uc,'state'),score=rd(uc,'score',2),monedas=rd(uc,'coins')))
print("tras cruzar la puerta (sin pulsar Enter): nivel=%d (0=primero, debe pasar a 1) estado=%d (0=jugando) puntos=%d monedas=%d"%(res['lvl'],res['state'],res['score'],res['monedas']))
# ---- 2) truco QWERTY ----
Q=(0,0,8);W=(0,2,0);E=(0,0,16);R=(0,16,0);T=(0,0,64);Y=(0,64,0)
def typing(seq):
    def script(f):
        t=f-12
        if t>=0 and t//12<len(seq) and t%12<6: return seq[t//12]
        return (0,0,0)
    return script
def pit(uc):   # fuerza una muerte (foso) con 1 vida
    uc.mem_write(LOAD+nm['lives'],bytes([1]))
def kill_at(uc):
    pit(uc); uc.mem_write(LOAD+nm['p']+2,(14).to_bytes(2,'big'))
def kill_later(f): return f
def make(seq):
    base=typing(seq)
    return base
for name,seq in (("QWERTY",[Q,W,E,R,T,Y]),("QWQWERTY (se corrige solo)",[Q,W,Q,W,E,R,T,Y]),("WQERTY (mal)",[W,Q,E,R,T,Y]),("QWERT (incompleto)",[Q,W,E,R,T])):
    def setup(uc,seq=seq): uc.mem_write(LOAD+nm['lives'],bytes([1]))
    killed={'done':False}
    sc=make(seq)
    def script(f,sc=sc): return sc(f)
    # la muerte se provoca tras teclear (fotograma 120)
    def run2():
        uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
        uc.mem_map(0,0x100000);uc.mem_write(LOAD,img)
        uc.reg_write(UC_M68K_REG_A7,SP-4);uc.mem_write(SP-4,RET.to_bytes(4,'big'))
        st={'f':0,'o':None}
        def onw(uc,acc,addr,size,val,ud):
            if addr==0x1F004:
                st['f']+=1; f=st['f']
                if f==10: uc.mem_write(LOAD+nm['lives'],bytes([1]))
                if f==130: uc.mem_write(LOAD+nm['p']+2,(14).to_bytes(2,'big'))
                a,b,c=sc(f) if f<130 else (0,0,0)
                uc.mem_write(0x1F000,bytes([a if f<160 else 8,b,c]))
                if f==150: st['o']=(rd(uc,'cheat'),uc.mem_read(LOAD+nm['lives'],1)[0],rd(uc,'state'))
        uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
        uc.emu_start(LOAD,RET,timeout=120*1000000)
        return st['o']
    c,l,s=run2()
    print("%-28s -> truco=%d | tras morir con 1 vida: vidas=%d estado=%d (%s)"%(name,c,l,s,"sigue jugando" if s==0 else "FIN DE PARTIDA"))
