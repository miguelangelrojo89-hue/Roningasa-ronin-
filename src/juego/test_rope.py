import subprocess,sys
from unicorn import *
from unicorn.m68k_const import *
from PIL import Image
LOAD=0x30000;SP=0x70000;RET=0x500
PAL=[(0,0,0),(0,0,255),(255,0,0),(255,0,255),(0,255,0),(0,255,255),(255,255,0),(255,255,255)]
def run(lvl,tx,ty,keyfn,shots,tag,kill=False):
    subprocess.run(["python3","build.py","-DTEST","-DSTARTLVL=%d"%lvl],capture_output=True)
    nm={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(["m68k-linux-gnu-nm","t0.elf"],capture_output=True,text=True).stdout.split("\n") if len(l.split())==3}
    img=open("ronin.bin","rb").read()
    uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
    uc.mem_map(0,0x100000);uc.mem_write(LOAD,img)
    uc.reg_write(UC_M68K_REG_A7,SP-4);uc.mem_write(SP-4,RET.to_bytes(4,'big'))
    st={'f':0,'tr':[]}
    def shot(name):
        m=uc.mem_read(0x20000,32768); im=Image.new("RGB",(256,256))
        for y in range(256):
            for xw in range(64):
                e=m[y*128+xw*2];o=m[y*128+xw*2+1]
                for k in range(4):
                    sh=7-2*k; im.putpixel((xw*4+k,y),PAL[(((e>>sh)&1)<<2)|(((o>>sh)&1)<<1)|((o>>(sh-1))&1)])
        im.resize((768,768),Image.NEAREST).save(name)
    def onw(uc,acc,addr,size,val,ud):
        if addr==0x1F004:
            st['f']+=1; f=st['f']
            if f==10:
                uc.mem_write(LOAD+nm['p'],tx.to_bytes(2,'big')+ty.to_bytes(2,'big'))
                uc.mem_write(LOAD+nm['lives'],bytes([9]))
                if kill:
                    for i in range(5): uc.mem_write(LOAD+nm['en']+i*14+12,bytes([1]))
            uc.mem_write(0x1F000,bytes([keyfn(f)]))
            x=int.from_bytes(uc.mem_read(LOAD+nm['p'],2),'big'); y=int.from_bytes(uc.mem_read(LOAD+nm['p']+2,2),'big')
            if f>=10 and (not st['tr'] or st['tr'][-1][1:]!=(x,y)): st['tr'].append((f,x,y))
            if f in shots: shot(shots[f])
    uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
    uc.emu_start(LOAD,RET,timeout=120*1000000)
    print(tag, " ".join("(%d,%d)"%(x,y) for f,x,y in st['tr']))
L,R,U,ESC=2,16,4,8
# nivel 3: borde derecho del hueco de la planta 3 = (17,7); cuerda en fila 6 de x=17 a x=8
run(2,17,7,lambda f:(U if 14<=f<18 else 0)|(L if f>=18 else 0)|(ESC if f>=130 else 0),{40:'r3_rope.png'},"NIVEL 3 cuerda:")
# nivel 4: borde izquierdo del foso de abajo = (9,13); cuerda en fila 12 de x=9 a x=18
run(3,9,13,lambda f:(U if 14<=f<18 else 0)|(R if f>=18 else 0)|(ESC if f>=130 else 0),{40:'r4_rope.png'},"NIVEL 4 cuerda (sin enemigos):",kill=True)
