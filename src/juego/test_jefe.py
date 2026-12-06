import subprocess
from unicorn import *
from unicorn.m68k_const import *
from PIL import Image
LOAD=0x30000;SP=0x70000;RET=0x500
PAL=[(0,0,0),(0,0,255),(255,0,0),(255,0,255),(0,255,0),(0,255,255),(255,255,0),(255,255,255)]
R,L,U,D,SPC,ENT=16,2,4,128,64,1
def build(startlvl):
    subprocess.run(["python3","build.py","-DTEST","-DSTARTLVL=%d"%startlvl],capture_output=True)
    global nm,img
    nm={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(["m68k-linux-gnu-nm","t0.elf"],capture_output=True,text=True).stdout.split("\n") if len(l.split())==3}
    img=open("ronin.bin","rb").read()
def u8(uc,s,o=0): return uc.mem_read(LOAD+nm[s]+o,1)[0]
def s8(uc,s,o=0): v=u8(uc,s,o); return v-256 if v>127 else v
def s16(uc,s,o=0): v=int.from_bytes(uc.mem_read(LOAD+nm[s]+o,2),'big'); return v-65536 if v>=32768 else v
def w8(uc,s,v,o=0): uc.mem_write(LOAD+nm[s]+o,bytes([v&255]))
def w16(uc,s,v,o=0): uc.mem_write(LOAD+nm[s]+o,(v&65535).to_bytes(2,'big'))
def shot(uc,name):
    m=uc.mem_read(0x20000,32768); im=Image.new("RGB",(256,256))
    for y in range(256):
        for xw in range(64):
            e=m[y*128+xw*2];o=m[y*128+xw*2+1]
            for k in range(4):
                sh=7-2*k; im.putpixel((xw*4+k,y),PAL[(((e>>sh)&1)<<2)|(((o>>sh)&1)<<1)|((o>>(sh-1))&1)])
    im.resize((768,768),Image.NEAREST).save(name)
def run(frames,script,keys=lambda f:0):
    uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
    uc.mem_map(0,0x100000);uc.mem_write(LOAD,img)
    uc.reg_write(UC_M68K_REG_A7,SP-4);uc.mem_write(SP-4,RET.to_bytes(4,'big'))
    st={'f':0}
    def onw(uc,acc,addr,size,val,ud):
        if addr==0x1F004:
            st['f']+=1; f=st['f']; script(uc,f,st)
            uc.mem_write(0x1F000,bytes([keys(f) if f<frames else 8,0,0]))
    uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
    uc.emu_start(LOAD,RET,timeout=240*1000000)
    return uc,st
def star(uc,slot=0):
    x=s16(uc,'bx0')*8+10
    w16(uc,'pb',x<<2,slot*6); w16(uc,'pb',161,slot*6+2); w8(uc,'pb',1,slot*6+4); w8(uc,'pb',1,slot*6+5)
if __name__=="__main__":
    build(19)
    print("== 1) aviso FINAL y arena ==")
    log=[]
    def sc(uc,f,st):
        if f==30: shot(uc,'b_intro.png')
        if f in (30,140,160): log.append("f%d estado=%d"%(f,u8(uc,'state')))
        if f==230: shot(uc,'b_fight.png')
    run(240,sc); print("  estados (3=aviso, 0=combate):"," | ".join(log))
    print("== 2) esquiva de proyectiles (el jefe no dispara por su cuenta) ==")
    def case(name,kind,air,off,keyf=lambda f:0):
        res={}
        def sc(uc,f,st):
            if f==10: w8(uc,'bphase',1); w8(uc,'batk',250)
            if f==169: res['l0']=s8(uc,'lives')
            if f==170:
                px=s16(uc,'p',0)*8
                w16(uc,'bp',(px+off)<<2,0); w8(uc,'bp',255,2); w8(uc,'bp',1,3); w8(uc,'bp',kind,4)
                if air: w8(uc,'p',air,9)
            if f==190: res['l1']=s8(uc,'lives')
        run(200,sc,keyf)
        print("  %-60s -> %s"%(name,"ALCANZA" if res['l1']<res['l0'] else "esquivado"))
    case("bajo, de pie",0,0,8); case("bajo, saltando justo al llegar",0,4,8)
    case("alto, de pie",1,0,8); case("alto, saltando justo al llegar",1,4,8)
    case("bajo, tumbado",0,0,8,lambda f:D if f>=160 else 0); case("alto, tumbado",1,0,8,lambda f:D if f>=160 else 0)
    print("== 3) dano, fases y victoria ==")
    out=[]
    def sc(uc,f,st):
        if f==10: w8(uc,'batk',250)
        if f==170: st['a']=(s8(uc,'bhp'),s16(uc,'score')); star(uc)
        if f==175: out.append("golpe en fase 1: vida %d -> %d, parpadea=%s, +%d puntos"%(st['a'][0],s8(uc,'bhp'),u8(uc,'bflash')>0,s16(uc,'score')-st['a'][1]))
        if f==176: w8(uc,'bhp',6); w8(uc,'bflash',0)
        if f==180: star(uc)
        if f==186: out.append("vida 6 -> golpe -> vida %d, fase %d (esperado 2)"%(s8(uc,'bhp'),u8(uc,'bphase')))
        if f==190: shot(uc,'b_phase2.png'); w8(uc,'bflash',0); w8(uc,'bhp',3)
        if f==195: star(uc)
        if f==201: out.append("vida 3 -> golpe -> vida %d, fase %d (esperado 3)"%(s8(uc,'bhp'),u8(uc,'bphase')))
        if f==202: w8(uc,'bflash',0); w8(uc,'bst',0); w8(uc,'batk',250)
        if f==204: star(uc); st['b']=s8(uc,'bhp')
        if f==210: out.append("fase 3 sin aturdir: vida %d -> %d (no debe bajar)"%(st['b'],s8(uc,'bhp'))); w8(uc,'bst',3); w8(uc,'bt1',200)
        if f==212: star(uc); st['c']=s8(uc,'bhp')
        if f==218: out.append("fase 3 aturdido: vida %d -> %d (debe bajar)"%(st['c'],s8(uc,'bhp'))); shot(uc,'b_phase3.png')
        if f==219: w8(uc,'bflash',0); w8(uc,'bhp',1); w8(uc,'bst',3); w8(uc,'bt1',200); w16(uc,'score',1200); uc.mem_write(LOAD+nm['coinstot'],(37).to_bytes(2,'big'))
        if f==222: star(uc)
        if f==240: out.append("ultimo golpe: vida %d, estado=%d (4=victoria), puntos=%d (esperado 6500)"%(s8(uc,'bhp'),u8(uc,'state'),s16(uc,'score'))); shot(uc,'b_victory.png')
    run(250,sc); print("  "+"\n  ".join(out))
    print("== 4) ataques en una partida normal (15 s) ==")
    for ph,hp in ((1,10),(2,5)):
        seq=[];jumps=[0];prev=[0,0,0,0]
        def sc(uc,f,st,ph=ph,hp=hp):
            if f==10: w8(uc,'bphase',ph); w8(uc,'bhp',hp); w16(uc,'p',14)
            if f>150:
                for i in range(4):
                    on=u8(uc,'bp',i*6+3)
                    if on and not prev[i]: seq.append("B" if u8(uc,'bp',i*6+4)==0 else "A")
                    prev[i]=on
                if u8(uc,'bjt')==1 and not st.get('j'): jumps[0]+=1
                st['j']=u8(uc,'bjt')==1; w8(uc,'lives',9)
        run(900,sc); print("  fase %d: %s | saltos del jefe: %d   (B=bajo, A=alto)"%(ph,"".join(seq),jumps[0]))
    print("== 5) embestida de la fase 3 ==")
    S={'phase':0,'stun0':None,'prev':0}
    def keys(f):
        if S['phase']==1 and S.get('t',0)<24: return L
        if S['phase']==3 and S['stun0'] is not None:
            d=f-S['stun0']
            if d<10: return R
            if (f%8)<2: return SPC
        return 0
    tl=[]
    def sc(uc,f,st):
        if f==10: w8(uc,'bphase',3); w8(uc,'bhp',2); w8(uc,'batk',20); w16(uc,'p',12)
        if f>=160:
            b=u8(uc,'bst')
            if b!=S['prev']:
                tl.append((f,b,s16(uc,'bx0'),s16(uc,'p',0),s8(uc,'lives'),s8(uc,'bhp'))); S['prev']=b
                if b==1: S['t']=0
                if b==3: S['stun0']=f
            S['phase']=b
            if b==1: S['t']=S.get('t',0)+1
    run(330,sc,keys)
    nmx={0:"patrulla",1:"AVISO",2:"EMBISTE",3:"ATURDIDO"}
    for f,b,bx,px,l,h in tl: print("  f%3d %-9s jefe col %2d | jugador col %2d | vidas %d | vida del jefe %d"%(f,nmx[b],bx,px,l,h))
    print("== 6) victoria -> Enter ==")
    log=[]
    def sc(uc,f,st):
        if f==170:
            w8(uc,'bphase',3); w8(uc,'bhp',1); w8(uc,'bst',3); w8(uc,'bt1',250); star(uc)
        if f in (200,300): log.append("f%d: nivel=%d estado=%d jefe=%d puntos=%d"%(f,u8(uc,'lvl'),u8(uc,'state'),u8(uc,'boss'),s16(uc,'score')))
    run(310,sc,lambda f:ENT if 210<=f<214 else 0); print("  "+"\n  ".join(log))
    build(18)
    print("== 7) ultimo nivel normal -> cruzar la puerta -> jefe ==")
    log=[]
    def sc(uc,f,st):
        if f==10: w16(uc,'p',26); w16(uc,'p',1,2); w8(uc,'haskey',1); uc.mem_write(LOAD+nm['g']+1*32+27,b'D')
        if f in (30,100,200,300): log.append("f%d: nivel=%d estado=%d jefe=%d"%(f,u8(uc,'lvl'),u8(uc,'state'),u8(uc,'boss')))
    run(310,sc,lambda f:R if 10<=f<40 else 0); print("  "+"\n  ".join(log))
