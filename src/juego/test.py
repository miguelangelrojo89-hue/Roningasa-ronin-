import sys
from unicorn import *
from unicorn.m68k_const import *
from PIL import Image
LOAD=0x30000; SP=0x70000; RET=0x500
img=open(sys.argv[1] if len(sys.argv)>1 else "ronin.bin","rb").read()
uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
uc.mem_map(0,0x100000)
uc.mem_write(LOAD,img)
uc.reg_write(UC_M68K_REG_A7,SP-4); uc.mem_write(SP-4,RET.to_bytes(4,'big'))
# registros "del BASIC" para comprobar que se restauran
for i,r in enumerate([UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_A2,UC_M68K_REG_A6]): uc.reg_write(r,0x1111*(i+1))
PAL=[(0,0,0),(0,0,255),(255,0,0),(255,0,255),(0,255,0),(0,255,255),(255,255,0),(255,255,255)]
def shot(name):
    m=uc.mem_read(0x20000,32768); im=Image.new("RGB",(256,256))
    for y in range(256):
        for xw in range(64):
            e=m[y*128+xw*2]; o=m[y*128+xw*2+1]
            for k in range(4):
                sh=7-2*k; g=(e>>sh)&1; r=(o>>sh)&1; b=(o>>(sh-1))&1
                im.putpixel((xw*4+k,y),PAL[(g<<2)|(r<<1)|b])
    im.resize((768,768),Image.NEAREST).save(name)
R,L,U,D,SPC,ESC,ENT=16,2,4,128,64,8,1
def keys(f):
    k=0
    if 40<=f<165: k|=R            # andar a la derecha por la planta 1
    if f in range(100,106): k|=SPC  # disparar
    if 165<=f<200: k|=U           # subir por la escalera derecha
    if 205<=f<215: k|=U           # saltar (pulsacion nueva)
    if 230<=f<250: k|=D           # tumbarse
    if f>=400: k|=ESC
    return k
st={'f':0}
shots={3:'s_start.png',90:'s_walk.png',112:'s_shoot.png',175:'s_climb.png',208:'s_jump.png',240:'s_prone.png'}
def onw(uc,acc,addr,size,val,ud):
    if addr==0x1F004:
        st['f']+=1; f=st['f']
        if f in shots: shot(shots[f])
        uc.mem_write(0x1F000,bytes([keys(f)]))
uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
try:
    uc.emu_start(LOAD,RET,timeout=120*1000000)
except UcError as e:
    print("ERROR emulacion:",e,"pc=%x"%uc.reg_read(UC_M68K_REG_PC)); shot('s_err.png'); raise
print("frames:",st['f'],"retorno ok, pc=%x"%uc.reg_read(UC_M68K_REG_PC))
v=[uc.reg_read(r) for r in [UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_A2,UC_M68K_REG_A6,UC_M68K_REG_A7]]
print("d2=%x d3=%x a2=%x a6=%x sp=%x (esperado sp=%x)"%(*v,SP))
