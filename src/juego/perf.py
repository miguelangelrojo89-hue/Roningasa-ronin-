import sys
from unicorn import *
from unicorn.m68k_const import *
LOAD=0x30000;SP=0x70000;RET=0x500
img=open(sys.argv[1],"rb").read()
uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
uc.mem_map(0,0x100000);uc.mem_write(LOAD,img)
uc.reg_write(UC_M68K_REG_A7,SP-4);uc.mem_write(SP-4,RET.to_bytes(4,'big'))
R,L,U,D,SPC,ESC=16,2,4,128,64,8
def keys(f):
    k=0
    if 40<=f<165:k|=R
    if f in range(100,106):k|=SPC
    if 165<=f<200:k|=U
    if f>=400:k|=ESC
    return k
st={'f':0,'b':0,'per':[]}
def blk(uc,addr,size,ud): st['b']+=size
def onw(uc,acc,addr,size,val,ud):
    if addr==0x1F004:
        st['per'].append(st['b']); st['b']=0; st['f']+=1
        uc.mem_write(0x1F000,bytes([keys(st['f'])]))
uc.hook_add(UC_HOOK_BLOCK,blk)
uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
uc.emu_start(LOAD,RET,timeout=300*1000000)
per=st['per'][2:]
print("primeros fotogramas:",st["per"][:6]); s2=sorted(per[10:]); print("tras arrancar: p50=%d p95=%d max=%d"%(s2[len(s2)//2],s2[int(len(s2)*.95)],s2[-1]))
print("%s: bytes de codigo ejecutados por fotograma  media=%d  max=%d"%(sys.argv[1],sum(per)//len(per),max(per)))

big=[(i,v) for i,v in enumerate(st["per"]) if v>50000 and i>5]
print("fotogramas >50K:",big[:12],"total",len(big))
