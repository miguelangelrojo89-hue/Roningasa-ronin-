import {QL,T,W,H,V,R,seed,luz,borde,at,heroe,nodriza,enemigo,lienzo,modoQL,cielo,estrellas,destello,planeta,anillo,llama,rayo,boom,velocidad,escena,titulo} from './lib.js';
const TIERRA={a:'#1c6fe8',b:'#35c9e8',c:'#2fc46a',d:'#e8c552',nube:'#ffffff',aire:'#7fe3ff',noche:'#120a3a'};
const fuego=(c,E,h,l=5,w=26,cols)=>h.userData.tob.forEach(t=>{const p=E.p(h,t),q=E.p(h,t.clone().add(V(0,0,l)));llama(c,p,q,w,cols)});
const AZUL=['#1a4dff','#1fb4ff','#a5f3ff','#ffffff'];
export const E={
 // 1. Ascenso: por detras de la nave hacia la nodriza
 1(c){seed(11);luz(V(-.6,.75,.35));cielo(c,['#0a0a30','#1a1458','#3a1f86','#7a2ea6','#d24bb0'],[.55,.68,.79,.88],(x,y)=>.12-Math.abs(y-.5+(x-.5)*.35)*.55,4,2.6);estrellas(c,320);
  planeta(c,1290,1130,560,TIERRA,[-.6,.7,.35],{s:5});
  velocidad(c,800,560,60,620,900,'#ffffff30',.004);
  let e=escena(38,[0,3,34],[0,1.5,0]);const n=at(nodriza(),2.6,.9,-16,.12,-.28,.05,.92);e.s.add(n);const pos=[[-12.6,1.2,-4,0,.95],[-12.4,-3.4,0,0,.8],[12.6,1.6,-2,1,.75],[11.4,-3.4,2,1,.85],[-8.6,2.6,-8,2,.7]];for(const[x,y,z,k,s]of pos)e.s.add(at(enemigo(k),x,y,z,.25,-x*.03,x*.025,s));e.pinta(c);
  const nu=e.p(n,n.userData.nuc);destello(c,nu.x,nu.y,110,'#fff6c0');
  const f=escena(38,[0,3.6,13],[0,.4,0]);const h=at(heroe(),-1.2,-1.95,-1.6,.5,-.2,.3,.72);f.s.add(h);
  h.userData.can.forEach((p,i)=>{for(const[a,b]of[[4,9],[16,24]])rayo(c,f.p(h,p.clone().add(V(0,0,-a))),f.p(h,p.clone().add(V(0,0,-b))),11-a*.4,7-a*.25)});
  boom(c,1150,800,58,3);fuego(c,f,h,4.6,40,AZUL);f.pinta(c);h.userData.tob.forEach(t=>{const p=f.p(h,t);c.fillStyle='#fff';c.beginPath();c.arc(p.x,p.y,14,0,7);c.fill()});
  titulo(c,{x:W/2,y:112,a:84,b:206,esp:.86})},
 // 2. Sol rojo: la nave de cara, en picado, con el planeta detras como sol naciente
 2(c){seed(5);luz(V(.55,.7,.6));cielo(c,['#1a0630','#3d0a4a','#7d1250','#c92a48','#ff6a3a'],[.5,.62,.74,.86],(x,y)=>.32-Math.hypot((x-.5)*1.3,y-.52)*.75,8,2.4);estrellas(c,220);
  planeta(c,768,560,430,{a:'#ff3b3b',b:'#ff6a2e',c:'#c4123f',d:'#ff9c3a',nube:'#ffd24a',aire:'#ffb45a',noche:'#3a0530'},[.1,.55,.9],{gas:1,s:4,g:.18});
  let e=escena(36,[0,2,36],[0,1,0]);const n=at(nodriza(),0,.75,-12,.1,0,0,.98);e.s.add(n);e.pinta(c);const nu=e.p(n,n.userData.nuc);
  velocidad(c,768,600,90,560,900,'#fff2c040',.006);
  const g=escena(40,[0,0,20],[0,0,0]);for(const[x,y,z,k,s,r]of[[-7.5,.4,-1,0,.66,.35],[7.6,.6,-1,0,.66,-.35],[-6.6,-4.2,2,1,.62,.4],[6.8,-4.0,2,1,.62,-.4]])g.s.add(at(enemigo(k),x,y,z,.35,-x*.03,r,s));g.pinta(c);
  const f=escena(46,[0,1.1,10.5],[0,-.6,0]);const h=at(heroe(),-.1,-2.35,-1.6,.42,Math.PI-.38,-.3,.74);f.s.add(h);fuego(c,f,h,5,26,AZUL);
  f.pinta(c);h.userData.can.forEach(p=>{const a=f.p(h,p);destello(c,a.x,a.y,64,'#fff6c0')});
  titulo(c,{x:W/2,y:112,a:84,b:206,esp:.86,cols:['#fff','#ffe94a','#ffb800'],bor:'#a3082c'})},
 // 3. Persecucion: vista lateral, diagonal, planeta con anillos
 3(c){seed(23);luz(V(-.4,.8,.55));cielo(c,['#04142e','#06305a','#0a5a86','#14a0a8','#7ff0d0'],[.55,.68,.8,.9],(x,y)=>.1-Math.abs(y-.75+(x-.5)*.5)*.5,14,2.4);estrellas(c,300);
  const A=[[1.3,1.52,'#ffd98a'],[1.55,1.72,'#e89a5a'],[1.76,1.98,'#c86a7a'],[2.02,2.1,'#ffe9b0']],px=330,py=800,pr=270;anillo(c,px,py,pr,-.35,.24,A,false);
  planeta(c,px,py,pr,{a:'#ffb04a',b:'#ff8436',c:'#d9483a',d:'#ffd98a',nube:'#ffeab0',aire:'#ffd48a',noche:'#2a0a3a'},[-.5,.7,.5],{gas:1,s:9,g:-.35});anillo(c,px,py,pr,-.35,.24,A,true);
  c.save();c.translate(768,576);c.rotate(-.42);c.fillStyle='#ffffff2c';for(let i=0;i<70;i++)c.fillRect(R(-1100,900),R(-900,900),R(140,520),R(1.5,4.5));c.restore();
  let e=escena(34,[0,-3,34],[0,0,0]);const n=at(nodriza(),4.6,1.0,-13,.06,-.62,-.1,.86);e.s.add(n);e.pinta(c);const nu=e.p(n,n.userData.nuc);
  const f=escena(42,[0,.8,14],[0,0,0]);const h=at(heroe(),-1.9,-2.0,-.6,0,0,0,.8);h.rotation.order='YXZ';h.rotation.set(.3,-.95,-.12);f.s.add(h);
  const q=f.p(h,V(0,0,-14));h.userData.can.forEach(p=>{for(const[a,b]of[[1,5],[8,12]])rayo(c,f.p(h,p.clone().add(V(0,0,-a))),f.p(h,p.clone().add(V(0,0,-b))),9,6,'#19c8ff')});
  rayo(c,nu,{x:1090,y:1120},10,24,'#ff2f6e');destello(c,nu.x,nu.y,120,'#ffe0f0');
  const g=escena(42,[0,0,16],[0,0,0]);for(const[x,y,z,k,s,a,b]of[[6.2,-3.2,1,0,.7,.2,-.7],[-6.6,1.4,-2,2,.6,.45,.4],[3.0,-4.3,2,1,.6,.4,-.6],[-6.0,-1.0,-4,1,.6,.4,.6]])g.s.add(at(enemigo(k),x,y,z,a,b,.2,s));g.pinta(c);boom(c,1010,900,50,8);
  fuego(c,f,h,5.6,32,AZUL);f.pinta(c);titulo(c,{x:W/2-6,y:112,a:84,b:206,esp:.86,inc:-.12,cols:['#fff','#ffec5a','#ff9c1a'],bor:'#d3123a'})},
 // 4. Mirada del ronin
 4(c){seed(31);luz(V(-.5,.8,.5));cielo(c,['#0b0a2c','#17195c','#2a3aa0','#3f7fe0','#a0e8ff'],[.56,.7,.82,.92],(x,y)=>.1-Math.hypot(x-.75,y-.75)*.4,19,2.6);estrellas(c,280);
  planeta(c,220,1010,360,QL?{a:'#0000ff',b:'#0000ff',c:'#ff00ff',d:'#ff00ff',nube:'#8000ff',aire:'#ff00ff',noche:'#000000'}:{a:'#7a3be8',b:'#a85cf5',c:'#ff6fc0',d:'#ffc0e8',nube:'#ffe8ff',aire:'#ff9cf0',noche:'#0c0830'},[.65,.6,.4],{s:12});
  let e=escena(34,[0,1,34],[0,0,0]);const n=at(nodriza(),5.4,-6.4,-12,.12,-.35,.04,.74);e.s.add(n);for(const[x,y,z,k,s]of[[-11.4,-3.6,-2,0,.7],[12.2,-3.6,-1,1,.6],[11.6,-8.6,0,1,.7],[5.4,-8.6,1,2,.65]])e.s.add(at(enemigo(k),x,y,z,.2,-x*.04,-x*.02,s));e.pinta(c);const nu=e.p(n,n.userData.nuc);destello(c,nu.x,nu.y,90,'#fff6c0');
  mirada(c);
  const f=escena(40,[0,3.4,13],[0,.2,0]);const h=at(heroe(),-1.5,-2.35,-1.2,.42,-.5,.36,.66);f.s.add(h);h.userData.can.forEach(p=>rayo(c,f.p(h,p.clone().add(V(0,0,-1.5))),f.p(h,p.clone().add(V(0,0,-4))),10,7));fuego(c,f,h,4.6,36,AZUL);f.pinta(c);h.userData.tob.forEach(t=>{const p=f.p(h,t);c.fillStyle='#fff';c.beginPath();c.arc(p.x,p.y,13,0,7);c.fill()});
  titulo(c,{x:W/2,y:112,a:84,b:206,esp:.86})}};
function mirada(c){const PIEL=QL?'#ffff99':'#ffd9bd',SOM=QL?'#ff8000':'#e59a8c';c.save();const P=[[-10,366],[W+10,330],[W+10,612],[-10,652]];const cam=()=>{c.beginPath();P.forEach(p=>c.lineTo(...p));c.closePath()};cam();c.fillStyle='#b80f34';c.fill();c.save();cam();c.clip();
  velocidad(c,768,490,QL?46:90,300,560,QL?'#ffff00':'#ff5a6a',QL?.03:.02);velocidad(c,768,490,QL?46:40,420,700,QL?'#000':'#5a0626',QL?.03:.014);
  const pol=(k,...p)=>{c.fillStyle=k;c.beginPath();p.forEach(q=>q.length==2?c.lineTo(...q):q.length==4?c.quadraticCurveTo(...q):c.bezierCurveTo(...q));c.closePath();c.fill()};const ink='#0b0720';
  // casco y cara
  pol(ink,[250,300],[1290,280],[1250,480],[1180,700],[360,700],[290,480]);pol('#24306e',[264,300],[1276,290],[1236,480],[1168,700],[372,700],[304,480]);pol('#4a62c8',[264,300],[430,300],[400,480],[430,700],[372,700],[304,480]);
  pol(PIEL,[410,410],[1130,404],[1108,560],[1040,700],[500,700],[432,560]);pol(SOM,[410,410],[1130,404],[1124,448],[960,432],[768,470],[580,434],[416,452]);pol(SOM,[1130,404],[1108,560],[1040,700],[960,700],[1050,560],[1076,430]);
  // nariz
  if(QL)pol(SOM,[774,470],[812,596],[768,612],[738,600]);else pol(SOM,[768,520],[800,600],[768,612],[752,602]);if(QL){pol(SOM,[1130,404],[1108,560],[1040,700],[1010,700],[1062,560],[1062,430]);pol(SOM,[410,420],[1130,414],[1130,452],[960,440],[768,494],[580,440],[410,462])}
  // frontal del casco con pico
  pol(ink,[300,300],[1240,290],[1190,420],[960,410],[768,462],[576,414],[352,430]);pol('#f0b81c',[316,300],[1226,292],[1178,404],[958,394],[768,444],[578,398],[366,412]);pol('#fff2a0',[316,300],[1226,292],[1220,312],[768,340],[322,322]);pol('#b8640a',[578,398],[768,444],[958,394],[1178,404],[1182,390],[956,378],[768,426],[580,382],[362,398],[366,412]);
  // mascara inferior
  pol(ink,[414,640],[640,612],[768,634],[896,610],[1122,630],[1060,720],[470,720]);pol('#d6203a',[430,652],[640,626],[768,650],[896,624],[1106,642],[1050,720],[480,720]);
  // mechones
  for(const s of[-1,1])for(const[a,b,w,l]of[[300,30,46,190],[250,60,40,150],[338,0,36,240]]){const x=768+s*a;pol(ink,[x-w/2-4,400],[x+w/2+4,400],[x+s*b*.4,400+l+12]);pol('#7a1fd0',[x-w/2+3,400],[x+w/2-3,400],[x+s*b*.4,400+l-6]);pol('#b45cff',[x-w/2+6,400],[x-w/2+16,400],[x+s*b*.4-2,400+l-60])}
  for(const s of[1,-1]){c.save();c.translate(768,0);c.scale(s,1);
    const ojo=()=>{c.beginPath();c.moveTo(92,556);c.quadraticCurveTo(150,500,262,498);c.quadraticCurveTo(286,520,268,558);c.quadraticCurveTo(190,592,120,578);c.closePath()};
    ojo();c.fillStyle='#fff';c.fill();c.save();ojo();c.clip();c.fillStyle='#c4cdf0';c.fillRect(80,490,220,34);
    const el=(k,x,y,a,b)=>{c.fillStyle=k;c.beginPath();c.ellipse(x,y,a,b,0,0,7);c.fill()};el(ink,188,540,42,50);el('#0b7fb8',188,541,36,44);el('#23d0f5',188,556,30,28);el('#b8fbff',188,570,18,13);el(ink,188,538,15,21);c.restore();
    el('#fff',188-s*16,522,11,12);el('#fff',188+s*16,560,6,6);
    pol(ink,[78,560],[140,488,264,484],[312,474],[290,506],[282,526],[262,508],[160,510,104,556]);c.strokeStyle=ink;c.lineWidth=5;c.beginPath();c.moveTo(122,582);c.quadraticCurveTo(190,598,266,562);c.stroke();
    pol(ink,[60,508],[150,456,322,430],[300,458],[170,478,66,524]);c.restore()}
  c.restore();c.lineJoin='miter';cam();c.strokeStyle=ink;c.lineWidth=20;c.stroke();cam();c.strokeStyle='#fff';c.lineWidth=9;c.stroke();c.restore()}
export async function haz(k,ql){modoQL(!!ql);await document.fonts.load("900 200px 'Cinzel Decorative'");const c=lienzo();E[k](c);
  // marco blanco del juego
  c.strokeStyle='#fff';c.lineWidth=ql?24:12;c.strokeRect(ql?0:6,ql?0:6,ql?W:W-12,ql?H:H-12);return c.canvas.toDataURL('image/png')}
