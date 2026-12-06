import subprocess
from unicorn import *
from unicorn.m68k_const import *
LOAD=0x30000;SP=0x70000;RET=0x500
nm={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(["m68k-linux-gnu-nm","t0.elf"],capture_output=True,text=True).stdout.split("\n") if len(l.split())==3}
img=open("ronin.bin","rb").read()
R,L,U,D,SPC=16,2,4,128,64
def s16(b): v=int.from_bytes(b,'big'); return v-65536 if v>=32768 else v
def stars(uc):
    out=[]
    for i in range(4):
        b=bytes(uc.mem_read(LOAD+nm['pb']+i*6,6))
        if b[5]: out.append(dict(x=s16(b[0:2])>>2,y=s16(b[2:4]),d=b[4]-256 if b[4]>127 else b[4]))
    return out
def scenario(name,px,py,face,keys,frames,observe):
    uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
    uc.mem_map(0,0x100000);uc.mem_write(LOAD,img)
    uc.reg_write(UC_M68K_REG_A7,SP-4);uc.mem_write(SP-4,RET.to_bytes(4,'big'))
    st={'f':0,'seen':[],'pmax':0}
    def onw(uc,acc,addr,size,val,ud):
        if addr==0x1F004:
            st['f']+=1; f=st['f']
            if f==10:
                uc.mem_write(LOAD+nm['p'],px.to_bytes(2,'big')+py.to_bytes(2,'big'))
                uc.mem_write(LOAD+nm['p']+8,bytes([face&255]))
                for i in range(5): uc.mem_write(LOAD+nm['en']+i*14+12,bytes([1]))     # sin enemigos
            k=keys(f)
            uc.mem_write(0x1F000,bytes([k if f<frames else 8,0,0]))
            sn=stars(uc); st['seen'].append((f,sn,uc.mem_read(LOAD+nm['p']+9,1)[0]))
            st['pmax']=max(st['pmax'],len(sn))
    uc.hook_add(UC_HOOK_MEM_WRITE,onw,begin=0x1F004,end=0x1F004)
    uc.emu_start(LOAD,RET,timeout=60*1000000)
    print("%-62s -> %s"%(name,observe(st)))
def first(st):
    for f,sn,air in st['seen']:
        if sn: return f,sn[0],air
    return None
# A) mirando a la derecha, pulsar IZQUIERDA + ABAJO + ESPACIO a la vez: debe salir hacia la IZQUIERDA y a ras de suelo
scenario("A  abajo+izquierda+espacio a la vez (mirando a la derecha)",12,13,1,lambda f:(L|D|SPC) if 14<=f<18 else 0,40,
  lambda st:("NO SALE" if not first(st) else "sale hacia %s, y=%d (a ras de suelo=9 dentro de su fila)"%("la IZQUIERDA" if first(st)[1]['d']<0 else "la derecha",first(st)[1]['y']%12)))
# B) lo mismo hacia la derecha
scenario("B  abajo+derecha+espacio a la vez (mirando a la izquierda)",12,13,-1,lambda f:(R|D|SPC) if 14<=f<18 else 0,40,
  lambda st:("NO SALE" if not first(st) else "sale hacia %s, y=%d"%("la IZQUIERDA" if first(st)[1]['d']<0 else "la DERECHA",first(st)[1]['y']%12)))
# C) pulsar espacio 6 veces seguidas muy rapido: antes max 2 estrellas
def spam(f): return SPC if 14<=f<50 and (f-14)%6<2 else 0
scenario("C  espacio 6 veces seguidas muy rapido",5,13,1,spam,60,lambda st:"maximo de estrellas a la vez: %d (antes 2)"%st['pmax'])
# D) arriba + derecha a la vez: salta y lanza la estrella en el aire
scenario("D  arriba+derecha a la vez (salto con estrella)",5,13,1,lambda f:(U|R) if 14<=f<18 else 0,40,
  lambda st:("NO SALE" if not first(st) else "estrella hacia %s, y=%d (3 = en el aire), el personaje esta saltando: %s"%("la derecha" if first(st)[1]['d']>0 else "la IZQUIERDA",first(st)[1]['y']%12,"si" if first(st)[2]>0 else "no")))
scenario("E  arriba+izquierda a la vez",12,13,1,lambda f:(U|L) if 14<=f<18 else 0,40,
  lambda st:("NO SALE" if not first(st) else "estrella hacia %s, y=%d"%("la izquierda" if first(st)[1]['d']<0 else "la DERECHA",first(st)[1]['y']%12)))
# F) arriba solo: salta pero NO lanza
scenario("F  solo arriba (salto normal)",5,13,1,lambda f:U if 14<=f<18 else 0,40,lambda st:"estrellas lanzadas: %s (debe ser ninguna)"%("ninguna" if not first(st) else "SI"))
# G) pegado a una pared (roca) mirando a ella: no sale
scenario("G  espacio pegado a la roca (nivel 1: sin pared, referencia)",5,13,1,lambda f:SPC if 14<=f<18 else 0,40,
  lambda st:("NO SALE" if not first(st) else "sale hacia %s"%("la derecha" if first(st)[1]['d']>0 else "la izquierda")))
# F) espacio solo (sin direccion): no dispara
scenario("F  solo espacio de pie, sin direccion (debe salir)",5,13,1,lambda f:SPC if 14<=f<18 else 0,40,lambda st:"NO SALE (mal)" if not first(st) else "sale (ok)")
# G) saltando + espacio + direccion: no debe salir
scenario("G  arriba+derecha y espacio mientras salta (no debe salir)",5,13,1,lambda f:(U|R|SPC) if 14<=f<30 else 0,40,lambda st:"NO SALE (ok)" if not first(st) else "SALE (mal)")
# H) derecha+espacio de pie: sale
scenario("H  derecha+espacio de pie (debe salir)",5,13,1,lambda f:(R|SPC) if 14<=f<18 else 0,40,lambda st:"NO SALE (mal)" if not first(st) else "sale (ok)")
scenario("I  tumbado parado + espacio (debe salir)",5,13,1,lambda f:(D|SPC) if 14<=f<20 else 0,40,lambda st:"NO SALE (mal)" if not first(st) else "sale y=%d (ok)"%(first(st)[1]['y']%12))
scenario("J  andando a la izquierda + espacio (debe salir)",12,13,1,lambda f:(L|SPC) if 14<=f<20 else 0,40,lambda st:"NO SALE (mal)" if not first(st) else "sale hacia %s"%("izq" if first(st)[1]['d']<0 else "der"))
scenario("K  tumbado + izquierda + espacio (debe salir a la izq.)",12,13,1,lambda f:(D|L|SPC) if 14<=f<20 else 0,40,lambda st:"NO SALE (mal)" if not first(st) else "sale hacia %s"%("izq" if first(st)[1]['d']<0 else "der"))
