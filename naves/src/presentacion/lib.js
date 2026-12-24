import * as T from 'three';
import {mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {LineSegments2} from 'three/examples/jsm/lines/LineSegments2.js';
import {LineSegmentsGeometry} from 'three/examples/jsm/lines/LineSegmentsGeometry.js';
import {LineMaterial} from 'three/examples/jsm/lines/LineMaterial.js';
export const W=1536,H=1152,Q=2; export {T};
export const V=(x,y,z)=>new T.Vector3(x,y,z);
// modo QL: contornos gruesos, sin lineas finas ni nebulosas, para que aguante 256x256 y 8 colores
export let QL=false; export const modoQL=v=>QL=v;
let sem=1; export const seed=n=>sem=n; export const R=(a=1,b)=>{sem=(sem*16807)%2147483647;const r=sem/2147483647;return b===undefined?r*a:a+r*(b-a)};
// ---------- sombreado anime: luz / medio / sombra (con tinte) + brillo
const luzDir=V(-.5,.75,.6).normalize(); export const luz=v=>luzDir.copy(v).normalize();
export let borde={v:new T.Color('#ff5fa8')};
function toon(c,o={}){const k=new T.Color(c),h={};k.getHSL(h);
  const s=new T.Color().setHSL((h.s<.12?.68:h.h+(h.h<.17||h.h>.9?-.03:.03)+1)%1,h.s<.12?.45:Math.min(1,h.s*1.05),h.l*(h.s<.12?.5:.5)),b=new T.Color(c).lerp(new T.Color('#fff'),.6);
  return new T.ShaderMaterial({side:o.dos?2:0,uniforms:{a:{value:k},s:{value:s},b:{value:b},L:{value:luzDir},g:{value:o.brillo??.93},e:{value:o.luz?1:0},r:{value:borde.v},rk:{value:o.r??1}},
  vertexShader:`varying vec3 n,v;void main(){n=mat3(modelMatrix)*normal;vec4 w=modelMatrix*vec4(position,1.);v=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`uniform vec3 a,s,b,L,r;uniform float g,e,rk;varying vec3 n,v;void main(){vec3 N=normalize(n)*(gl_FrontFacing?1.:-1.),E=normalize(v);float d=dot(N,L);vec3 c=d>.12?a:(d>-.25?mix(a,s,.62):s);
  if(dot(N,normalize(L+E))>g)c=b; if(d<-.05&&1.-dot(N,E)>.72)c=mix(c,r,.75*rk); if(e>.5)c=a; gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
  }`})}
const TINTA='#0b0720';
export function pieza(g0,c,o={}){const G=new T.Group();let g=g0.index&&!o.suave?g0.toNonIndexed():g0;g.computeVertexNormals();G.add(new T.Mesh(g,toon(c,o)));
  if(o.sin)return G;
  const h=g0.clone();h.deleteAttribute('normal');h.deleteAttribute('uv');const m=mergeVertices(h,1e-3);m.computeVertexNormals();
  G.add(new T.Mesh(m,new T.ShaderMaterial({side:1,uniforms:{w:{value:(QL?Math.max(4.6,(o.t??3.2)*1.5):(o.t??3.2))*Q}},vertexShader:`uniform float w;void main(){vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);vec4 q=projectionMatrix*modelViewMatrix*vec4(position+normal*.01,1.);vec2 d=(q.xy/q.w-p.xy/p.w)*vec2(${W}.,${H}.);d=length(d)>1e-6?normalize(d):vec2(0.);p.xy+=d*w*p.w/vec2(${W*Q}.,${H*Q}.)*2.;p.z+=.0004*p.w;gl_Position=p;}`,fragmentShader:`void main(){gl_FragColor=vec4(.012,.006,.035,1.);}`})));
  if(!o.sinl){const e=new T.EdgesGeometry(m,o.ang??28);const l=new LineSegmentsGeometry().setPositions(e.attributes.position.array);const mt=new LineMaterial({color:TINTA,linewidth:(QL?(o.l??1.7)*1.9:(o.l??1.7))*Q});mt.resolution.set(W*Q,H*Q);mt.polygonOffset=true;mt.polygonOffsetFactor=-2;G.add(new LineSegments2(l,mt))}
  return G}
export const at=(g,x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1)=>{g.position.set(x,y,z);g.rotation.set(rx,ry,rz);Array.isArray(s)?g.scale.set(...s):g.scale.setScalar(s);return g};
// casco por secciones [z, semiancho, arriba, abajo, chaflan, yc]
export function casco(sec,n=8){const p=[],ix=[];sec.forEach(([z,w,u,d,k=.5,y=0])=>{const q=[[w,0],[w*k,u],[0,u*1.06],[-w*k,u],[-w,0],[-w*k,-d],[0,-d],[w*k,-d]];q.forEach(([a,b])=>p.push(a,b+y,z))});
  for(let i=0;i<sec.length-1;i++)for(let j=0;j<8;j++){const a=i*8+j,b=i*8+(j+1)%8;ix.push(a,b,b+8,a,b+8,a+8)}
  const L=(sec.length-1)*8;for(let j=1;j<7;j++){ix.push(0,j+1,j);ix.push(L,L+j,L+j+1)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);return arregla(g)}
function arregla(g){ // orienta hacia fuera respecto al centro (piezas casi convexas)
  const p=g.attributes.position,ix=g.index.array;let v=0;const a=V(),b=V(),c=V();for(let i=0;i<ix.length;i+=3){a.fromBufferAttribute(p,ix[i]);b.fromBufferAttribute(p,ix[i+1]);c.fromBufferAttribute(p,ix[i+2]);v+=a.dot(b.cross(c))}
  if(v<0)for(let i=0;i<ix.length;i+=3){const t=ix[i];ix[i]=ix[i+1];ix[i+1]=t}return g}
// placa: poligono 3D (convexo) con grosor t en direccion d y bisel hacia el borde
export function placa(pts,t=.1,d=[0,1,0]){const n=pts.length,p=[],ix=[];const c=pts.reduce((s,q)=>s.map((v,i)=>v+q[i]/n),[0,0,0]);
  for(const s of[1,-1])for(const q of pts)p.push(...q.map((v,i)=>v+(c[i]-v)*.07+d[i]*t*s));for(const q of pts)p.push(...q);
  for(let i=1;i<n-1;i++){ix.push(0,i,i+1);ix.push(n,n+i+1,n+i)}
  for(let i=0;i<n;i++){const j=(i+1)%n;ix.push(i,2*n+i,2*n+j,i,2*n+j,j);ix.push(n+i,n+j,2*n+j,n+i,2*n+j,2*n+i)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);return arregla(g)}
const esp=p=>p.map(([x,y,z])=>[-x,y,z]);
const par=(G,pts,t,d,c,o)=>{G.add(pieza(placa(pts,t,d),c,o));G.add(pieza(placa(esp(pts),t,[-d[0],d[1],d[2]]),c,o))};
// ---------- protagonista (morro hacia -z)
export function heroe(){const G=new T.Group(),B='#f4f6ff',C='#19c8f5',J='#f0203c',A='#ffd21f',N='#39406b';
  G.add(pieza(casco([[-5.2,.05,.05,.05,.5,-.12],[-3.9,.3,.2,.2,.55,-.08],[-2.2,.55,.42,.36,.55],[-.4,.78,.62,.5,.55,.05],[1.6,.82,.6,.5,.6,.05],[2.8,.6,.42,.36,.6,.05]]),B));
  G.add(pieza(casco([[-5.3,.02,.02,.02,.5,-.12],[-4.35,.23,.16,.16,.55,-.1]]).scale(1.12,1.15,1),J));
  G.add(pieza(casco([[-2.7,.08,.06,.1,.6,.36],[-1.8,.34,.4,.2,.55,.42],[-.7,.4,.55,.2,.55,.5],[.5,.26,.3,.2,.6,.58]]),C,{brillo:.8}));
  G.add(pieza(casco([[.3,.2,.3,.2,.6,.62],[1.4,.24,.36,.2,.6,.62],[2.7,.1,.16,.2,.6,.5]]),J));
  // alas hacia delante y plumas rojas, como hojas de katana
  par(G,[[.7,.05,-1.3],[2.2,-.05,.25],[4.3,-.18,1.5],[4.45,-.18,2.45],[2.3,-.05,2.0],[.7,.05,2.1]],.13,[0,1,0],B);
  par(G,[[1.0,.2,-.75],[2.2,.1,.5],[4.0,-.02,1.62],[4.1,-.02,1.95],[2.2,.1,1.05],[1.0,.2,.35]],.05,[0,1,0],C,{t:1.5});
  par(G,[[1.1,.2,.9],[2.2,.1,1.3],[2.25,.1,1.75],[1.1,.2,1.75]],.05,[0,1,0],N,{t:1.5});
  par(G,[[4.25,-.25,.3],[4.42,.1,1.3],[4.62,.95,2.6],[4.62,.95,3.0],[4.42,-.2,2.7],[4.25,-.5,2.45]],.09,[1,-.2,0],J);
  par(G,[[.55,.4,1.0],[1.35,1.7,2.6],[1.45,1.7,3.3],[.6,.4,2.7]],.07,[1,-.4,0],J);
  par(G,[[.5,-.02,-3.1],[1.5,-.05,-2.15],[1.55,-.05,-1.85],[.55,-.02,-2.2]],.06,[0,1,0],J);
  for(const s of[1,-1]){
    G.add(at(pieza(casco([[-.9,.2,.2,.2,.55],[-.3,.44,.42,.42,.55],[2.0,.48,.46,.46,.55],[2.7,.36,.36,.36,.55]]),B),1.25*s,-.12,.4));
    G.add(at(pieza(new T.CylinderGeometry(.4,.32,.5,16,1,true),N,{dos:1}),1.25*s,-.12,3.3,Math.PI/2));
    G.add(at(pieza(new T.CylinderGeometry(.42,.42,.14,16),A),1.25*s,-.12,3.08,Math.PI/2));
    G.add(at(pieza(new T.CylinderGeometry(.09,.09,2.4,10),N,{l:1}),2.75*s,-.2,-.1,Math.PI/2));
    G.add(at(pieza(new T.CylinderGeometry(.14,.14,.5,10),A,{l:1}),2.75*s,-.2,-1.0,Math.PI/2));}
  G.userData.tob=[V(1.25,-.12,3.4),V(-1.25,-.12,3.4)];G.userData.can=[V(2.75,-.2,-1.4),V(-2.75,-.2,-1.4)];return G}
// ---------- nodriza: casco de samurai + platillo; frente hacia +z
export function nodriza(){const G=new T.Group(),A='#3b57e8',M='#d62fb5',O='#ffc91c',J='#ee2238',N='#2a2550',C='#25d3f2';
  const disco=(r1,h1,r2,h2,c,y,o)=>{const g=new T.LatheGeometry([[0,h1],[r1*.62,h1*.86],[r1,h1*.3],[r2,0],[r2*.97,-h2*.3],[r1*.8,-h2*.8],[0,-h2]].map(p=>new T.Vector2(...p)).reverse(),o?.n??40);const p=pieza(g,c,{ang:22,...o});return at(p,0,y,0,0,0,0,[1,1,.62])};
  G.add(disco(8.2,1.7,10.4,.5,A,.2,{n:28,ang:9,l:1.2}));G.add(disco(7.6,.3,9.6,1.8,M,-.45,{n:28,ang:9,l:1.2}));G.add(disco(8.6,.2,9.9,.35,N,-.22));
  G.add(disco(4.6,1.6,5.4,.3,C,1.55,{n:16,ang:9,l:1.2}));G.add(disco(2.6,1.9,3.2,.3,A,2.7));
  for(let i=0;i<34;i++){const a=(i+.5)/34*Math.PI*2;G.add(at(pieza(new T.BoxGeometry(.62,.2,.16),i%5==2?J:'#fff3a0',{luz:1,l:.6,t:1}),Math.sin(a)*9.86,-.22,Math.cos(a)*9.86*.62,0,Math.atan2(Math.sin(a),Math.cos(a)/.62)))}
  // puente
  G.add(at(pieza(casco([[-1.4,.9,.5,.3,.6],[.9,1.3,.8,.4,.6],[1.6,.9,.4,.3,.6]]),J),0,4.6,.2));G.add(at(pieza(new T.BoxGeometry(1.5,.22,.3),'#fff3a0',{luz:1}),0,4.72,1.72));
  // cuernos (maedate)
  const cu=[[.5,4.6,1.2],[1.9,5.4,1.1],[3.6,7.0,.9],[4.4,9.3,.6],[3.0,7.6,.9],[1.4,6.1,1.1]];
  const tri=(a,b,c,d)=>par(G,[cu[a],cu[b],cu[c],cu[d]],.14,[0,0,1],O,{ang:80});tri(0,1,4,5);G.children;par(G,[cu[1],cu[2],cu[4]],.14,[0,0,1],O,{ang:80});par(G,[cu[2],cu[3],cu[4]],.14,[0,0,1],O,{ang:80});
  G.add(at(pieza(new T.CylinderGeometry(.62,.62,.3,24),J,{luz:0}),0,5.65,1.35,Math.PI/2));
  // boca y nucleo
  G.add(at(pieza(casco([[-2,2.6,1.6,1.9,.62],[1.2,2.3,1.5,1.7,.62],[1.9,1.9,1.2,1.4,.62]]),O),0,-1.7,4.4));
  G.add(at(pieza(new T.TorusGeometry(1.12,.2,10,32),J,{suave:1,sinl:1}),0,-1.75,6.35));
  G.add(at(pieza(new T.SphereGeometry(.98,24,16),'#fffbe0',{luz:1,sinl:1}),0,-1.75,6.0));
  for(const s of[1,-1]){G.add(at(pieza(casco([[-1.3,.9,.6,.7,.6],[1.1,1.05,.75,.8,.6],[1.6,.7,.5,.5,.6]]),'#e9ecff'),5.4*s,-1.9,3.2));G.add(at(pieza(new T.BoxGeometry(1,.3,.2),J,{luz:1}),5.4*s,-1.75,4.78));
    for(const q of[-.4,.4])G.add(at(pieza(new T.CylinderGeometry(.17,.17,1.9,10),N),5.4*s+q,-2.45,4.6,Math.PI/2));
    par(G,[[8.6,.1,-1],[12.6,-1.1,1.4],[13.2,-1.5,3.4],[9.2,-.2,2.4]].map(p=>[p[0],p[1],p[2]]),.22,[0,1,0],s>0?J:J);
    G.add(at(pieza(casco([[-2,.4,.5,.4,.6],[.5,.7,.9,.5,.6],[2.4,.25,.3,.2,.6]]),J),3.7*s,1.9,2.4,.25,.35*s))}
  for(let i=0;i<14;i++){const a=(i-6.5)/14*Math.PI*1.15;if(Math.abs(a)<.1)continue;G.add(at(pieza(new T.BoxGeometry(i%3?.55:.9,.16,.75),i%3?N:J,{l:.9,t:1.6}),Math.sin(a)*7.0,1.32,Math.cos(a)*7.0*.62,.16*Math.cos(a),a*.9,-.16*Math.sin(a)));}
  G.userData.nuc=V(0,-1.75,7);G.userData.tor=[V(5.4,-2.45,5.6),V(-5.4,-2.45,5.6)];return G}
// ---------- enemigos; frente hacia +z
export function enemigo(k){const G=new T.Group();const P=[['#e8203a','#ffcf1f','#fff'],['#8b35e8','#ff4fb0','#ffe04a'],['#1fbf5a','#d8ff4a','#ff3a5a']][k];
  if(k==0){G.add(pieza(casco([[-1.6,.5,.4,.3,.6],[0,1.2,.75,.5,.6],[1.3,.8,.45,.4,.6]]),P[0]));G.add(at(pieza(casco([[0,.8,.3,.25,.6],[.7,.6,.2,.2,.6]]),P[2]),0,-.05,1));for(const s of[.35,-.35])G.add(at(pieza(new T.BoxGeometry(.42,.14,.1),'#10082a',{t:1}),s,.03,1.72,0,0,s*.7));
    par(G,[[.4,.7,.6],[1.0,1.2,.5],[1.9,2.5,.3],[.9,1.0,.3]],.1,[0,0,1],P[1]);par(G,[[1.0,0,-.8],[2.7,-.3,0],[2.9,-.7,1.8],[1.1,-.1,.7]],.13,[0,1,0],P[0]);par(G,[[2.5,-.2,.2],[3.1,-.5,.2],[3.0,-.9,2.6],[2.7,-.7,2.2]],.1,[0,1,0],P[1])}
  if(k==1){G.add(pieza(casco([[-2.2,.1,.1,.1,.6],[-.4,.7,.6,.45,.6],[1.6,.15,.12,.12,.6]]),P[1]));G.add(at(pieza(new T.SphereGeometry(.42,12,8),P[2],{sinl:1,suave:1}),0,.4,.3));
    par(G,[[.4,.1,-.6],[2.4,1.2,-1.4],[3.6,1.3,.6],[.6,.1,.6]],.09,[0,1,0],P[0]);par(G,[[.4,-.1,-.6],[1.9,-1.1,-1.2],[2.7,-1.4,.7],[.5,-.1,.5]],.09,[0,1,0],P[0])}
  if(k==2){const g=new T.LatheGeometry([[0,-.6],[1,-.5],[2.2,0],[1.1,.35],[0,.4]].map(p=>new T.Vector2(...p)),20);G.add(pieza(g,P[0],{ang:25}));G.add(at(pieza(new T.SphereGeometry(.85,16,10,0,7,0,1.6),P[1],{sinl:1,suave:1,brillo:.85}),0,.25,0));for(let i=0;i<8;i++){const a=i/8*6.283;G.add(at(pieza(new T.SphereGeometry(.17,8,6),P[2],{luz:1,sinl:1,t:1.5}),Math.sin(a)*1.75,.12,Math.cos(a)*1.75))}}
  return G}
// ---------- 2D
export const lienzo=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c.getContext('2d')};
const hs=(x,y,s)=>{let n=Math.sin(x*127.1+y*311.7+s*74.7)*43758.5453;return n-Math.floor(n)};
const vn=(x,y,s)=>{const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return(hs(i,j,s)*(1-u)+hs(i+1,j,s)*u)*(1-v)+(hs(i,j+1,s)*(1-u)+hs(i+1,j+1,s)*u)*v};
export const fbm=(x,y,s=0,o=5)=>{let a=.5,r=0;for(let k=0;k<o;k++){r+=a*vn(x,y,s+k);x*=2.03;y*=2.03;a*=.5}return r/(1-Math.pow(.5,o))};
const hex=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
// cielo: nebulosa en tintas planas; cols de oscuro a claro, u umbrales, f(x,y) sesgo
export function cielo(c,cols,u,sesgo,s=1,esc=3){if(QL){c.fillStyle='#000';c.fillRect(0,0,W,H);return}const im=c.createImageData(W,H),K=cols.map(hex);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const X=x/H*esc,Y=y/H*esc,q=fbm(X,Y,s,4);let v=fbm(X+q*1.6,Y+q*1.2,s+9,5)+sesgo(x/W,y/H);let k=0;while(k<u.length&&v>u[k])k++;const p=(y*W+x)*4;im.data.set(K[k],p);im.data[p+3]=255}c.putImageData(im,0,0)}
export function estrellas(c,n,mx=1){if(QL){for(let i=0;i<70;i++){c.fillStyle=['#fff','#00f','#00f','#0ff'][R(4)|0];c.fillRect((R(256)|0)*6,(R(256)|0)*4.5,6,4.5)}return}for(let i=0;i<n;i++){const x=R(W),y=R(H),r=R(.7,2.1);c.fillStyle=['#fff','#fff','#bfe9ff','#ffd9f2'][R(4)|0];c.beginPath();c.arc(x,y,r,0,7);c.fill()}
  for(let i=0;i<n*.05*mx;i++)destello(c,R(W),R(H),R(9,24),'#fff')}
export function destello(c,x,y,r,col){c.fillStyle=col;c.beginPath();for(let i=0;i<8;i++){const a=i*Math.PI/4,q=i%2?r*.1:r;c.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}c.fill()}
export function planeta(c,cx,cy,r,P,L,o={}){const l=V(...L).normalize();const g=c.createRadialGradient(cx,cy,r*.96,cx,cy,r*1.16);g.addColorStop(0,P.aire+'cc');g.addColorStop(.35,P.aire+'55');g.addColorStop(1,P.aire+'00');c.fillStyle=g;c.fillRect(0,0,W,H);
  const x0=Math.max(0,cx-r|0),x1=Math.min(W,cx+r+1|0),y0=Math.max(0,cy-r|0),y1=Math.min(H,cy+r+1|0);if(x1<=x0||y1<=y0)return;const t=document.createElement('canvas');t.width=x1-x0;t.height=y1-y0;const tc=t.getContext('2d'),im=tc.createImageData(t.width,t.height),K={};for(const k in P)K[k]=hex(P[k]);
  const s=o.s??3,co=Math.cos(o.g??.4),si=Math.sin(o.g??.4);
  for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){const u=(x-cx)/r,v=(y-cy)/r,q=u*u+v*v;if(q>1)continue;const z=Math.sqrt(1-q),d=u*l.x-v*l.y+z*l.z;const a=u*co+v*si,b=-u*si+v*co,lo=Math.atan2(a,z+.25)*2,la=Math.asin(b)*2.2;let col;
    if(o.gas){const f=fbm(lo*1.2,la*5,s,4),w=Math.sin(la*7+f*4+lo*.25);col=w>.72?K.nube:w>.1?K.a:w>-.55?K.b:K.c;const e=((lo-.5)/.42)**2+((la-.55)/.2)**2;if(e<1)col=e<.45?K.nube:K.c}
    else{const f=fbm(lo*1.7+3,la*1.7,s,6);col=f>.6?K.d:f>.53?K.c:f>.5?K.b:K.a;const n=fbm(lo*1.5+f*1.2,la*3.6,s+20,5);if(n>.6)col=K.nube;else if(n>.572)col=K.nube.map((v,i)=>(v+col[i])>>1)}
    let m=d>.34?1:d>.1?.72:d>-.12?.4:.17;const at=Math.pow(1-z,2.2)*(d>-.05?.95:.2);const p=((y-y0)*t.width+x-x0)*4;for(let i=0;i<3;i++){const h=col[i]*m+(1-m)*K.noche[i];im.data[p+i]=h+(K.aire[i]-h)*(at>.5?.9:at>.28?.5:at>.14?.2:0)}im.data[p+3]=Math.min(1,(1-Math.sqrt(q))*r)*255}
  tc.putImageData(im,0,0);c.drawImage(t,x0,y0)}
export function anillo(c,cx,cy,r,ang,k,cols,delante){c.save();c.translate(cx,cy);c.rotate(ang);cols.forEach(([a,b,col])=>{c.beginPath();c.lineWidth=r*(b-a);c.strokeStyle=col;c.ellipse(0,0,r*(a+b)/2,r*(a+b)/2*k,0,delante?0:Math.PI,delante?Math.PI:2*Math.PI);c.stroke()});c.restore()}
export function llama(c,p,q,w,cols=['#ff3d7a','#ff9a1f','#ffe95a','#ffffff']){const dx=q.x-p.x,dy=q.y-p.y,L=Math.hypot(dx,dy);c.save();c.translate(p.x,p.y);c.rotate(Math.atan2(dy,dx));c.globalCompositeOperation='lighter';const g=c.createRadialGradient(L*.12,0,0,L*.12,0,w*4);g.addColorStop(0,cols[1]+'aa');g.addColorStop(1,cols[0]+'00');c.fillStyle=g;c.fillRect(-w*4,-w*4,w*9,w*8);c.globalCompositeOperation='source-over';
  cols.forEach((k,i)=>{const e=1-i*.2,l=L*(1-i*.21),a=w*e;c.fillStyle=k;c.beginPath();c.moveTo(0,-a*.8);c.bezierCurveTo(l*.12,-a*1.35,l*.4,-a*.75,l,0);c.bezierCurveTo(l*.4,a*.75,l*.12,a*1.35,0,a*.8);c.closePath();c.fill()});c.restore()}
export function rayo(c,p,q,w,w2,col='#ff2f6e',nu='#fff'){const a=Math.atan2(q.y-p.y,q.x-p.x)+Math.PI/2,X=Math.cos(a),Y=Math.sin(a);const t=(k,f)=>{c.fillStyle=f;c.beginPath();c.moveTo(p.x+X*w*k,p.y+Y*w*k);c.lineTo(q.x+X*w2*k,q.y+Y*w2*k);c.arc(q.x,q.y,w2*k,a,a+Math.PI,(true));c.lineTo(p.x-X*w*k,p.y-Y*w*k);c.arc(p.x,p.y,w*k,a+Math.PI,a,true);c.fill()};c.save();c.shadowColor=col;c.shadowBlur=26;t(1,col);c.restore();t(.5,nu)}
export function boom(c,x,y,r,s=1){const o=sem;sem=s*7919+13;const bola=[];for(let i=0;i<13;i++){const a=i/13*6.283+R(.3),d=r*R(.45,.75);bola.push([x+Math.cos(a)*d,y+Math.sin(a)*d,r*R(.28,.46)])}bola.push([x,y,r*.72]);
  c.save();c.globalCompositeOperation='lighter';const g=c.createRadialGradient(x,y,r*.4,x,y,r*2.1);g.addColorStop(0,'#ff8a2a99');g.addColorStop(1,'#ff2a5a00');c.fillStyle=g;c.fillRect(x-r*3,y-r*3,r*6,r*6);c.restore();
  c.fillStyle='#ffe98a';for(let i=0;i<16;i++){const a=R(6.283),l=r*R(1.3,2.2),w=.035;c.beginPath();c.moveTo(x+Math.cos(a-w*2)*r*.6,y+Math.sin(a-w*2)*r*.6);c.lineTo(x+Math.cos(a)*l,y+Math.sin(a)*l);c.lineTo(x+Math.cos(a+w*2)*r*.6,y+Math.sin(a+w*2)*r*.6);c.fill()}
  [['#0b0720',4,0,0],['#8f1238',0,0,0],['#f0402a',-r*.05,-.05,-.06],['#ff9d1c',-r*.12,-.09,-.11],['#ffe34d',-r*.2,-.12,-.15],['#ffffff',-r*.29,-.14,-.18]].forEach(([k,e,ox,oy])=>{c.fillStyle=k;for(const[a,b,q]of bola){if(q+e<=0)continue;c.beginPath();c.arc(a+(x-a)*(e<0?-e/r*.9:0)+ox*r,b+(y-b)*(e<0?-e/r*.9:0)+oy*r,q+e,0,7);c.fill()}});
  for(let i=0;i<14;i++){const a=R(6.283),d=r*R(1.05,1.8),q=r*R(.03,.09);c.fillStyle='#0b0720';c.beginPath();for(let j=0;j<4;j++){const b=a+j*1.57+R(.5);c.lineTo(x+Math.cos(a)*d+Math.cos(b)*q,y+Math.sin(a)*d+Math.sin(b)*q)}c.fill()}sem=o}
export function velocidad(c,x,y,n,r0,r1,col,w=.006){c.fillStyle=col;for(let i=0;i<n;i++){const a=R(6.283),d=R(r0,r1),k=R(.2,1)*w;c.beginPath();c.moveTo(x+Math.cos(a)*d,y+Math.sin(a)*d);c.lineTo(x+Math.cos(a-k)*2200,y+Math.sin(a-k)*2200);c.lineTo(x+Math.cos(a+k)*2200,y+Math.sin(a+k)*2200);c.fill()}}
let rend;
export function escena(fov,pos,mira,giro=0){const s=new T.Scene(),k=new T.PerspectiveCamera(fov,W/H,.5,2000);k.position.set(...pos);k.up.set(Math.sin(giro),Math.cos(giro),0);k.lookAt(...mira);k.updateMatrixWorld();
  return{s,k,p:(o,v)=>{o.updateWorldMatrix(true,true);const q=o.localToWorld(v.clone()).project(k);return{x:(q.x+1)/2*W,y:(1-q.y)/2*H}},pinta(c){rend??=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});rend.setSize(W*Q,H*Q,false);rend.setClearColor(0,0);rend.render(s,k);c.imageSmoothingQuality='high';c.drawImage(rend.domElement,0,0,W,H)}}}
// ---------- titulo: capas de contorno y corte cromado en dos tonos
export function titulo(c,o){const{x,y,a=118,b=300,esp=.86,inc=0,rot=0,al='center',f="'Cinzel Decorative'",cols=['#ffffff','#fff27a','#ffc300','#ff7a00'],bor='#e01030'}=o;c.save();c.translate(x,y);c.rotate(rot);c.transform(1,0,inc,1,0,0);c.textAlign=al;c.lineJoin='round';
  const l=[['alas de',a*1.22,0],['RONIN',b,b*esp]];const capa=(w,k,dx=0,dy=0)=>{for(const[t,z,yy]of l){c.font=`900 ${z}px ${f}`;c.lineWidth=w*z/300+w*.35;c.strokeStyle=k;c.strokeText(t,dx,yy+dy)}};
  capa(46,'#0b0720',8,10);capa(38,'#fff');capa(28,bor);capa(9,'#4a0420',5,7);
  for(const[t,z,yy]of l){c.font=`900 ${z}px ${f}`;const g=c.createLinearGradient(0,yy-z*.72,0,yy);[0,.46,.46,.74,.74,1].forEach((p,i)=>g.addColorStop(p,cols[[0,0,1,1,2,2][i]]));c.fillStyle=g;c.fillText(t,0,yy)}c.restore()}
