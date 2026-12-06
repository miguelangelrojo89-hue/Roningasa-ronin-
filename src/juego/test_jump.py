import subprocess
from unicorn import *
from unicorn.m68k_const import *
LOAD=0x30000;SP=0x70000;RET=0x500
nm={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(["m68k-linux-gnu-nm","l2.elf"],capture_output=True,text=True).stdout.split("\n") if len(l.split())==3}
img=open("l2_test.bin","rb").read()
R,U,ESC=16,4,8
def run(t):
    uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
    uc.mem_map(0,0x100000);uc.mem_write(LOAD,img)
    uc.reg_write(UC_M68K_REG_A7,SP-4);uc.mem_write(SP-4,RET.to_bytes(4,'big'))
    st={'f':0,'res':None,'minx':99}
    def onw(uc,acc,addr,size,val,ud):
        if addr==0x1F004:
            st['f']+=1; f=st['f']
            k=0
            if 5<=f<160: k|=R
            if t<=f<t+8: k|=U
            if f>=170: k|=ESC
            uc.mem_write(0x1F000,bytes([k]))
            if f==140:
                x=int.from_bytes(uc.mem_read(LOAD+nm['p'],2),'big'); y=int.from_bytes(uc.mem_read(LOAD+nm['p']+2,2),'big')
                lives=uc.mem_read(LOAD+nm['lives'],1)[0]
                st['res']=(x,y,lives)
    uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
    uc.emu_start(LOAD,RET,timeout=60*1000000)
    return st['res']
ok=[]
for t in range(30,62,1):
    x,y,l=run(t); good=(x>=15 and y==13 and l==3)
    print("salto en fotograma %2d -> x=%2d y=%2d vidas=%d %s"%(t,x,y,l,"CRUZA" if good else ("foso/muere" if l<3 else "no cruza")))
