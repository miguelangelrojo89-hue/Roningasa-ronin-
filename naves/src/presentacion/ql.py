import os, sys; AQ=os.path.dirname(os.path.abspath(__file__)); os.chdir(AQ); sys.path.insert(0,AQ+'/../../../src/graficos')
from PIL import Image; import numpy as np
from qlscr import PALETA,a_scr,vista_previa
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
for n in '1234':
    im=Image.open(f'p{n}.png').convert('RGB')
    a=np.asarray(im.resize((256,256),Image.LANCZOS)).astype(float)/255
    a=np.clip(a,0,1); m=a.mean(2,keepdims=True); a=np.clip(m+(a-m)*1.25,0,1)      # mas saturacion
    a=np.clip((a-.5)*1.5+.5,0,1)                                                 # tintas mas planas: menos trama
    t=np.tile(B,(64,64))[...,None]*.8
    q=(a+t>.5).astype(int); idx=q[...,1]*4+q[...,0]*2+q[...,2]
    d=a_scr(idx.tolist()); open(f'p{n}.scr','wb').write(d); vista_previa(d,3).resize((1536,1152),0).save(f'q{n}.png')
o=Image.new('RGB',(1536,1152))
for i in range(4): o.paste(Image.open(f'q{i+1}.png').convert('RGB').resize((768,576),0),(i%2*768,i//2*576))
o.save('hq.png')
D=AQ+'/../../docs/presentacion'; os.makedirs(D,exist_ok=True)
for i,t in enumerate(['ascenso','sol_rojo','persecucion','mirada_del_ronin']):
    Image.open(f'p{i+1}.png').convert('RGB').save(f'{D}/{i+1}_{t}.jpg',quality=92,subsampling=0)
o.convert('RGB').save(f'{D}/como_se_verian_en_ql.jpg',quality=93,subsampling=0)
