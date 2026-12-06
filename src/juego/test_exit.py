import sys,subprocess
from unicorn import *
from unicorn.m68k_const import *
from PIL import Image
LOAD=0x30000;SP=0x70000;RET=0x500
nm={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(["m68k-linux-gnu-nm","t0.elf"],capture_output=True,text=True).stdout.split("\n") if len(l.split())==3}
PAL=[(0,0,0),(0,0,255),(255,0,0),(255,0,255),(0,255,0),(0,255,255),(255,255,0),(255,255,255)]
def run(gold0,name):
    img=open("ronin.bin","rb").read()
    uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
    uc.mem_map(0,0x100000);uc.mem_write(LOAD,img)
    uc.reg_write(UC_M68K_REG_A7,SP-4);uc.mem_write(SP-4,RET.to_bytes(4,'big'))
    st={'f':0}
    def onw(uc,acc,addr,size,val,ud):
        if addr==0x1F004:
            st['f']+=1; f=st['f']
            if f==10:
                uc.mem_write(LOAD+nm['p'],(26).to_bytes(2,'big')+(1).to_bytes(2,'big'))   # jugador a (26,1)
                uc.mem_write(LOAD+nm['haskey'],bytes([1 if gold0==0 else 0]))
                if gold0==0: uc.mem_write(LOAD+nm['g']+1*32+27,b'D')
            uc.mem_write(0x1F000,bytes([16 if 10<=f<60 else (8 if f>=70 else 0)]))   # derecha, luego ESC
            if f==65:
                st['state']=uc.mem_read(LOAD+nm['state'],1)[0]; st['score']=int.from_bytes(uc.mem_read(LOAD+nm['score'],2),'big')
                m=uc.mem_read(0x20000,32768); im=Image.new("RGB",(256,256))
                for y in range(256):
                    for xw in range(64):
                        e=m[y*128+xw*2];o=m[y*128+xw*2+1]
                        for k in range(4):
                            sh=7-2*k; im.putpixel((xw*4+k,y),PAL[(((e>>sh)&1)<<2)|(((o>>sh)&1)<<1)|((o>>(sh-1))&1)])
                im.resize((768,768),Image.NEAREST).save(name)
    uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
    uc.emu_start(LOAD,RET,timeout=60*1000000)
    return st
a=run(5,'exit_closed.png'); print("con oro pendiente: state=%d (0=jugando) score=%d"%(a['state'],a['score']))
b=run(0,'exit_open.png');   print("todo el oro y puerta: state=%d (1=nivel superado) score=%d"%(b['state'],b['score']))
