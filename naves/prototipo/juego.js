/* ALAS DE RONIN - prototipo de navegador para afinar la jugabilidad antes del port a Sinclair QL.
   Reglas que se imponen aqui para que el port sea posible:
   - pantalla de 256x256 con 8 colores (MODE 8) y 25 fotogramas por segundo fijos
   - posiciones enteras (x16 donde hace falta fraccion), senos por tabla, sin divisiones en el bucle
   - tablas fijas: 8 enemigos, 5 disparos, 8 balas, 40 particulas, 34 estrellas
   - cada dibujo suma su coste aproximado en ciclos de 68008 (ver CIC) para vigilar la carga */
"use strict";
{
// ---------- pantalla ----------
const NEGRO = 0, AZUL = 1, ROJO = 2, MAGENTA = 3, VERDE = 4, CIAN = 5, AMARILLO = 6, BLANCO = 7;
const PAL = [0x000000, 0x0000ff, 0xff0000, 0xff00ff, 0x00ff00, 0x00ffff, 0xffff00, 0xffffff]
  .map(c => 0xff000000 | (c & 255) << 16 | c & 0xff00 | c >> 16);
const X0 = 20, X1 = 236, Y0 = 28, Y1 = 236;          // zona de vuelo, entre los dos muros
const fb = new Uint8Array(65536);
const lienzo = document.getElementById("pantalla"), ctx = lienzo.getContext("2d");
const peq = document.createElement("canvas"); peq.width = peq.height = 256;
const pctx = peq.getContext("2d"), img = pctx.createImageData(256, 256), px32 = new Uint32Array(img.data.buffer);
ctx.imageSmoothingEnabled = false;

// Coste orientativo en ciclos: long con mascara, long copiado o borrado, pixel suelto (borrar + dibujar)
const CIC = { masc: 160, copia: 60, pixel: 180, fijo: 45000 }, PRESU = 7500000 / 25;
let coste = 0;
let cx0 = X0, cx1 = X1, cy0 = Y0, cy1 = Y1;          // recorte
function recorte(todo) { if (todo) { cx0 = 2; cx1 = 254; cy0 = 2; cy1 = 254; } else { cx0 = X0; cx1 = X1; cy0 = Y0; cy1 = Y1; } }
function punto(x, y, c) { if (x >= cx0 && x < cx1 && y >= cy0 && y < cy1) fb[y << 8 | x] = c; }
function caja(x, y, w, h, c) { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) punto(x + i, y + j, c); }
function marco(c) { for (let i = 0; i < 256; i++) for (const k of [0, 1, 254, 255]) fb[k << 8 | i] = fb[i << 8 | k] = c; }

// ---------- sprites ----------
const LETRA = "KBRMGCYW", SP = {};
for (const n in SPRITES) {
  const f = SPRITES[n].map(r => r.replace(/(\d+)(\D)/g, (m, a, b) => b.repeat(a)));
  const w = f[0].length, d = new Int8Array(w * f.length);
  f.forEach((r, y) => { for (let x = 0; x < w; x++) d[y * w + x] = LETRA.indexOf(r[x]); });
  SP[n] = { w, h: f.length, d };
}
function sprite(s, x, y, mapa, liso) {                // mapa: cambio de colores; liso: silueta de un color (destello)
  for (let j = 0; j < s.h; j++) {
    const yy = y + j; if (yy < cy0 || yy >= cy1) continue;
    for (let i = 0; i < s.w; i++) {
      const c = s.d[j * s.w + i], xx = x + i;
      if (c >= 0 && xx >= cx0 && xx < cx1) fb[yy << 8 | xx] = liso !== undefined ? liso : mapa ? mapa[c] : c;
    }
  }
  coste += ((s.w + 7 >> 3) + 1) * s.h * (CIC.masc + CIC.copia);
}

// ---------- letras (rutinas del Ronin: putch, bigtext) ----------
function letra(x, y, ch, c, e, brillo) {
  const b = FUENTE[ch]; if (!b) return;
  for (let r = 0; r < 5; r++) for (let k = 0; k < 3; k++) if (b >> (14 - r * 3 - k) & 1) {
    if (brillo) punto(x + k * e, y + r * e, BLANCO); else caja(x + k * e, y + r * e, e, e, c);
  }
}
function texto(x, y, t, c, e = 1) { for (const ch of t) { letra(x, y, ch, c, e); x += e * 4; } }
function grande(y, t, e, c1, c2) {
  const x = 128 - (t.length * 4 * e - e >> 1), s = e + 1 >> 1;
  [...t].forEach((h, i) => letra(x + i * 4 * e + s, y + s, h, c2, e));
  [...t].forEach((h, i) => letra(x + i * 4 * e, y, h, c1, e));
  [...t].forEach((h, i) => letra(x + i * 4 * e, y, h, 0, e, true));
}
const centro = (y, t, c, e = 2) => texto(128 - (t.length * 4 * e - e >> 1), y, t, c, e);
const cifras = (n, d) => String(Math.min(n, 10 ** d - 1)).padStart(d, "0");

// ---------- tablas ----------
const SEN = Array.from({ length: 256 }, (_, i) => Math.round(Math.sin(i * Math.PI / 128) * 127));
const sen = a => SEN[a & 255], cos = a => SEN[a + 64 & 255];
let semilla = 0xACE1;                                  // rnd() del Ronin
function rnd() { let s = semilla; s ^= s << 7 & 0xffff; s ^= s >> 9; s ^= s << 8 & 0xffff; return semilla = s; }
const angulo = (dx, dy) => Math.round(Math.atan2(dy, dx) * 16 / Math.PI) << 3 & 255;   // 32 direcciones

// Un tema por nivel: color del ladrillo, junta, estrellas, astro y cambio de colores de los enemigos
const N = null;
const NIVELES = [
  { nombre: "MURALLA ROJA", lad: ROJO, junta: NEGRO, astro: "p0", mapa: N, jefe: "KAMAKIRI", vida: 18,
    olas: [[0,0,5,100,1,120],[0,3,5,70,1,110],[1,1,5,120,1,90],[0,7,6,120,1,120],[0,5,5,60,1,90],[1,1,5,90,1,90],[0,2,5,150,1,150],[1,0,6,130,-1,140]] },
  { nombre: "MAR DE HIELO", lad: CIAN, junta: AZUL, astro: "p3", mapa: [0,1,5,1,4,5,7,7], jefe: "KABUTO", vida: 24,
    olas: [[1,0,6,90,1,110],[0,5,6,50,1,80],[2,4,5,120,1,170],[1,7,6,120,1,110],[3,2,6,80,-1,150],[0,1,5,140,1,70],[2,3,5,100,1,130],[1,5,6,80,-1,120]] },
  { nombre: "SELVA NEGRA", lad: VERDE, junta: NEGRO, astro: "p1", mapa: [0,1,3,2,4,5,6,7], jefe: "KUMO", vida: 30,
    olas: [[3,3,6,100,1,110],[2,4,6,120,1,170],[5,6,4,120,1,90],[3,2,6,150,1,140],[4,4,3,120,1,160],[1,7,8,120,1,120],[5,1,5,120,1,80],[2,0,6,120,1,140]] },
  { nombre: "TEMPLO PURPURA", lad: MAGENTA, junta: AZUL, astro: "p2", mapa: [0,2,3,1,5,5,6,7], jefe: "HANNYA", vida: 36,
    olas: [[5,1,5,120,1,70],[4,3,4,110,1,130],[3,7,8,120,1,120],[2,4,7,120,1,180],[1,2,7,80,-1,140],[5,6,5,120,1,90],[4,5,4,60,1,110],[3,0,8,120,1,150]] },
  { nombre: "FORJA SOLAR", lad: AMARILLO, junta: ROJO, astro: "p4", mapa: [0,2,6,2,4,7,6,7], jefe: "RYU", vida: 42,
    olas: [[3,2,7,150,1,130],[5,6,5,120,1,70],[4,4,5,120,1,180],[2,7,8,120,1,120],[1,5,8,50,1,90],[5,1,7,120,1,80],[4,0,5,120,1,120],[3,3,8,100,-1,140]] },
  { nombre: "PUERTA BLANCA", lad: BLANCO, junta: AZUL, astro: "nube", mapa: [0,1,7,1,5,3,6,7], jefe: "TENGU", vida: 50,
    olas: [[5,6,6,120,1,70],[2,2,8,90,1,140],[4,4,6,120,1,170],[3,5,8,70,-1,90],[1,7,8,120,1,100],[4,3,6,120,1,130],[5,1,7,120,1,70],[2,4,8,120,1,190]] },
  { nombre: "NAVE NODRIZA", lad: MAGENTA, junta: ROJO, astro: "nubeM", mapa: N, jefe: "NODRIZA", vida: 90, olas: [] },
];
// ola: [tipo de enemigo, patron, cuantos, x inicial, sentido, ticks hasta la siguiente]
const FINAL = 6;
const TIPOS = [{ v: 1, p: 100 }, { v: 1, p: 120 }, { v: 2, p: 200 }, { v: 1, p: 150 }, { v: 4, p: 400 }, { v: 1, p: 180 }];
// probabilidad de disparo por enemigo y tick, sobre 1024, en cada nivel
const DIFIC = [
  { nombre: "FACIL",   tiro: [1, 1, 3, 9, 10, 18, 12],     bala: 40, jefe: 3, espera: 14, vidas: 5 },
  { nombre: "NORMAL",  tiro: [4, 6, 8, 16, 14, 24, 16],   bala: 48, jefe: 4, espera: 6,  vidas: 3 },
  { nombre: "DIFICIL", tiro: [9, 12, 15, 24, 22, 34, 24], bala: 60, jefe: 5, espera: 0,  vidas: 3 },
];

// ---------- sonidos cortos (como el BEEP del QL) ----------
let audio = null, mudo = false;
function despierta() { try { audio = audio || new AudioContext(); if (audio.state === "suspended") audio.resume(); } catch (e) { audio = null; } }
function son(f0, f1, ms, vol = .05) {
  if (!audio || mudo) return;
  const t = audio.currentTime, o = audio.createOscillator(), g = audio.createGain();
  o.type = "square"; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + ms / 1000);
  g.gain.setValueAtTime(vol, t); g.gain.setValueAtTime(0, t + ms / 1000);
  o.connect(g).connect(audio.destination); o.start(t); o.stop(t + ms / 1000 + .02);
}
const SON = { tiro: () => son(1500, 500, 45, .025), pum: () => son(320, 50, 110), toque: () => son(900, 700, 25), golpe: () => son(180, 40, 350, .08),
  jefe: () => son(140, 30, 700, .09), menu: () => son(700, 700, 30), ok: () => son(500, 1200, 90), warp: () => son(90, 1400, 900, .04),
  alarma: () => son(600, 300, 250), vida: () => son(600, 1800, 250) };

// ---------- estado ----------
let estado = "menu", opc = 0, dif = 0, reloj = 0, nivel = 0, puntos = 0, vidas = 3, record = 0;
let dios = false, iTruco = 0, pausa = false, soloNivel = false, proxVida = 10000;
let ola = 0, espOla = 0, warp = 0, muroY = 0, muroVel = 1, marcoF = 0, astro = null, astroT = 0, temblor = 0;
const nave = { x: 120, y: 200, pose: 0, cad: 0, inv: 0, viva: true, blanco: 0, muerta: 0 };
const ene = Array.from({ length: 8 }, () => ({ on: false }));
const tiros = Array.from({ length: 5 }, () => ({ on: false }));
const balas = Array.from({ length: 8 }, () => ({ on: false }));
const part = Array.from({ length: 40 }, () => ({ v: 0 }));
let ip = 0, jefe = null;
const estrellas = Array.from({ length: 34 }, (_, i) => ({ capa: i < 14 ? 0 : i < 26 ? 1 : 2, x: X0 + rnd() % 216, y: Y0 + rnd() % 208 }));

// ---------- teclado ----------
const tec = { izq: 0, der: 0, sube: 0, baja: 0, tiro: 0 }, TECLAS = { o: "izq", p: "der", q: "sube", a: "baja", " ": "tiro",
  arrowleft: "izq", arrowright: "der", arrowup: "sube", arrowdown: "baja" };
let flancos = [];                                     // pulsaciones sueltas para los menus
const TRUCO = "qwerty";
function pulsa(k) {
  despierta();
  if (estado !== "menu" && k.length === 1 && k !== " ") {              // el mismo truco del Ronin
    if (k === TRUCO[iTruco]) { if (++iTruco === 6) cambiaDios(); } else iTruco = k === "q" ? 1 : 0;
  }
  flancos.push(k);
}
function cambiaDios() { dios = !dios; iTruco = 0; SON.vida(); }
addEventListener("keydown", e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const k = e.key.toLowerCase(), enBoton = document.activeElement && document.activeElement.matches("#taller button, #taller select");
  if (enBoton && (k === " " || k === "enter")) return;
  if (TECLAS[k]) { tec[TECLAS[k]] = 1; pinta(k, true); if (!enBoton || k.length > 1 || k === " ") e.preventDefault(); }
  if (!e.repeat) pulsa(k);
});
addEventListener("keyup", e => { const k = e.key.toLowerCase(); if (TECLAS[k]) { tec[TECLAS[k]] = 0; pinta(k, false); } });
function sueltaTodo() { for (const k in tec) tec[k] = 0; document.querySelectorAll(".tecla.on").forEach(b => b.classList.remove("on")); }
addEventListener("blur", () => { sueltaTodo(); if (estado === "juego") pausa = true; });
const botones = [...document.querySelectorAll(".tecla")];
function pinta(k, on) { const b = botones.find(b => b.dataset.k === k || TECLAS[b.dataset.k] === TECLAS[k]); if (b) b.classList.toggle("on", on); }
for (const b of botones) {
  const k = b.dataset.k, fin = () => { tec[TECLAS[k]] = 0; b.classList.remove("on"); };
  b.addEventListener("pointerdown", e => { e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch (_) {} tec[TECLAS[k]] = 1; b.classList.add("on"); pulsa(k); });
  b.addEventListener("pointerup", fin); b.addEventListener("pointercancel", fin); b.addEventListener("contextmenu", e => e.preventDefault());
}
let toques = 0, tToque = 0;
lienzo.addEventListener("pointerdown", e => {
  despierta(); const r = lienzo.getBoundingClientRect(), y = (e.clientY - r.top) * 256 / r.height;
  if ((estado === "menu" || estado === "dif") && y >= 164 && y < 244) { const n = Math.floor((y - 164) / (estado === "menu" ? 20 : 24)); if (n < (estado === "menu" ? 4 : 3)) flancos.push(String(n + 1)); }
  else if (y < 28 && estado !== "menu") { const t = performance.now(); toques = t - tToque < 600 ? toques + 1 : 1; tToque = t; if (toques === 5) { toques = 0; cambiaDios(); } }
  else if (estado !== "juego" || pausa) flancos.push("enter");
});

// ---------- arranque de partida y de nivel ----------
function vacia() { for (const t of [ene, tiros, balas]) for (const o of t) o.on = false; for (const p of part) p.v = 0; jefe = null; marcoF = 0; }
function partida(n = 0, solo = false) { puntos = 0; vidas = DIFIC[dif].vidas; proxVida = 10000; soloNivel = solo; pausa = false; entra(n); }
function entra(n) {
  nivel = n; vacia(); ola = 0; espOla = 20; estado = "intro"; reloj = 0; warp = 1; astro = null; astroT = 60;
  Object.assign(nave, { x: 120, y: 250, pose: 0, cad: 0, inv: 40, viva: true, blanco: 0, muerta: 0 }); SON.warp();
}
function suma(p) { puntos += p; if (puntos >= proxVida) { proxVida += 10000; if (vidas < 9) vidas++; SON.vida(); } record = Math.max(record, puntos); }

// ---------- explosiones ----------
function explota(x, y, n, f = 1) {
  while (n--) { const p = part[ip = (ip + 1) % 40], a = rnd() & 255, v = 8 + (rnd() & 31) * f; p.x = x << 4; p.y = y << 4; p.vx = cos(a) * v >> 6; p.vy = sen(a) * v >> 6; p.v = 10 + (rnd() & 7); p.g = f > 1 || (rnd() & 1); }
}

// ---------- enemigos ----------
function lanzaOla(o) {
  const [tipo, pat, n, x, d] = o; if (ene.filter(e => !e.on).length < n) return false;
  const sep = [9, 0, 9, 8, 0, 8, 14, 9][pat]; let k = 0;
  for (const e of ene) if (!e.on && k < n) { Object.assign(e, { on: true, tipo, pat, k, x0: x, d, t: -k * sep, x: -40, y: -40, v: TIPOS[tipo].v, blanco: 0, n }); k++; }
  return true;
}
function mueveEnemigo(e) {
  const t = e.t++, { k, d, x0 } = e; if (t < 0) return;
  const S = Y0 - 14;                                   // sale por arriba, detras del marco
  switch (e.pat) {
    case 0: e.x = x0 + (sen(t * 4) * 44 * d >> 7); e.y = S + 2 * t; break;                              // serpentina
    case 1: { const m = k - (e.n >> 1); e.x = x0 + m * 20 + (sen(t * 3) * 14 >> 7); e.y = S + (t * 5 >> 1) - Math.abs(m) * 11; break; }  // cuna
    case 2: if (t < 32) { e.x = x0; e.y = S + 3 * t; } else if (t < 96) { const a = (t - 32) * 4; e.x = x0 - d * 32 + (cos(a) * 32 * d >> 7); e.y = S + 96 + (sen(a) * 40 >> 7); } else { e.x = x0; e.y = S + 96 + 3 * (t - 96); } break;  // rizo
    case 3: { const u = t & 63; e.x = x0 + d * ((u < 32 ? u : 64 - u) * 3 - 40); e.y = S + 2 * t; break; }   // zigzag
    case 4: {                                                                                             // formacion que se mece y cae
      const m = e.n + 1 >> 1, f = k < m ? 0 : 1, cx = 120 + ((f ? k - m : k) * 2 - (f ? e.n - m : m) + 1) * 14, base = Y0 + 12 + f * 20, sale = 90 + k * 12;
      if (t < sale) { e.x = cx + (sen(t * 3) * 26 >> 7); e.y = Math.min(base, S + 2 * t); e.ys = e.y; }
      else { const u = t - sale; e.y = e.ys + (u * u >> 4); e.x += Math.sign(nave.x - e.x) * (u < 24 ? 2 : 0); } break; }
    case 5: e.x = d > 0 ? 4 + 3 * t : 236 - 3 * t; e.y = x0 + (sen(t * 5) * 20 >> 7); break;              // cruce lateral, sale de los muros
    case 6: if (t === 0) { e.x = X0 + 10 + rnd() % 180; e.y = S; } e.y += t < 14 ? 2 : 5; if (t >= 8 && e.y < nave.y - 20) e.x += Math.sign(nave.x - e.x) * 2; break;  // kamikaze
    case 7: e.x = 120 + (cos(t * 3) * (k & 1 ? 84 : -84) >> 7); e.y = S + 2 * t; if (t === 0 && k & 1) e.t += 9; break;   // doble helice
  }
  if (e.y > Y1 || (e.pat === 5 && (e.x > 238 || e.x < 0))) { e.on = false; return; }
  if (e.y > Y0 && e.y < 150 && e.x > X0 && e.x < X1 - 16 && (rnd() & 1023) < DIFIC[dif].tiro[nivel]) apunta(e.x + 8, e.y + 10, nivel < 2 ? 1 : 0);
}
function bala(x, y, a, v, g = 0) { const b = balas.find(b => !b.on); if (b) Object.assign(b, { on: true, x: x << 4, y: y << 4, vx: cos(a) * v >> 7, vy: sen(a) * v >> 7, g }); }
function apunta(x, y, recto, extra = 0) { bala(x, y, recto ? 64 : angulo(nave.x + 8 - x, nave.y + 8 - y), DIFIC[dif].bala + nivel * 2 + extra); }
const abanico = (x, y, n, paso, a = 64) => { for (let i = 0; i < n; i++) bala(x, y, a + (i * 2 - n + 1) * paso / 2, DIFIC[dif].bala + nivel); };

// ---------- jefes ----------
function sacaJefe() {
  const v = NIVELES[nivel].vida * [3, 4, 5][dif] >> 2, fin = nivel === FINAL;
  jefe = { w: fin ? 112 : 40, h: fin ? 48 : 28, x: fin ? 72 : 108, y: Y0 - 50, t: 0, v, max: v, cad: 40, blanco: 0, inv: 0, fase: 1, fin, iz: v / 6 | 0, de: v / 6 | 0, rayo: 0, muere: 0 };
  if (fin) jefe.v = jefe.max = (jefe.iz + jefe.de) * 3;
}
function mueveJefe() {
  const j = jefe, t = j.t++; if (j.blanco) j.blanco--; if (j.inv) j.inv--;
  if (j.muere) {
    if (j.muere % 4 === 0) { explota(j.x + rnd() % j.w, j.y + rnd() % j.h, 8, 2); SON.pum(); }
    if (--j.muere === 0) { explota(j.x + (j.w >> 1), j.y + (j.h >> 1), 40, 3); SON.jefe(); marcoF = 8; jefe = null; reloj = 0; estado = "limpio"; }
    return;
  }
  if (j.fin) return mueveNodriza(j, t);
  if (t < 40) { j.y = Y0 - 30 + t; return; }
  const u = t - 40, ancho = X1 - X0 - 44;
  const meta = [                                       // un recorrido distinto por nivel
    () => [108 + (sen(u * 2) * 82 >> 7), Y0 + 10 + (sen(u * 5) * 6 >> 7)],
    () => [108 + (sen(u * 2) * 80 >> 7), Y0 + 34 + (sen(u * 4) * 26 >> 7)],
    () => { const c = u % 150; return [108 + (sen(u * 3) * 84 >> 7), Y0 + 8 + (c > 90 ? (sen((c - 90) * 2.13 | 0) * 110 >> 7) : 0)]; },
    () => { const c = u / 45 | 0; return [[24, 190, 108, 190, 24, 108][c % 6], Y0 + [8, 8, 60, 50, 50, 14][c % 6]]; },
    () => [108 + (cos(u * 3) * 78 >> 7), Y0 + 50 + (sen(u * 3) * 42 >> 7)],
    () => { const c = u % 130; return [c < 80 ? nave.x - 12 : j.x, Y0 + 10 + (c > 90 ? (sen((c - 90) * 3.2 | 0) * 130 >> 7) : 0)]; },
  ][nivel]();
  const paso = nivel === 3 ? 7 : 5;                    // nunca salta: se acerca a su meta
  j.x += Math.max(-paso, Math.min(paso, meta[0] - j.x)); j.y += Math.max(-6, Math.min(6, meta[1] - j.y));
  j.x = Math.max(X0 + 2, Math.min(X0 + 2 + ancho + 30 - 28, j.x));
  if (--j.cad > 0) return;
  const cx = j.x + 20, cy = j.y + 24, e = DIFIC[dif].espera, ira = j.v * 2 < j.max;
  switch (nivel) {
    case 0: ira ? abanico(cx, cy, 3, 12) : bala(cx, cy, 64, 44); j.cad = 26 + e; break;
    case 1: bala(j.x + 6, cy, 64, 56); bala(j.x + 34, cy, 64, 56); if (ira) apunta(cx, cy); j.cad = 24 + e; break;
    case 2: abanico(cx, cy, ira ? 5 : 3, 14); j.cad = 30 + e; break;
    case 3: apunta(cx, cy, 0, 14); j.n = (j.n || 0) + 1; j.cad = j.n % 3 ? 5 : 26 + e; break;
    case 4: for (let i = 0; i < (ira ? 8 : 6); i++) bala(cx, cy - 10, i * 32 + t * 4, 40); j.cad = 34 + e; break;
    case 5: ira ? abanico(cx, cy, 4, 10, angulo(nave.x + 8 - cx, nave.y - cy)) : apunta(cx, cy, 0, 10); j.cad = (ira ? 26 : 14) + e; break;
  }
}
function mueveNodriza(j, t) {
  if (t < 60) { j.y = Y0 - 50 + (t * 56 / 60 | 0); return; }
  const u = t - 60, cx = j.x + 56, cy = j.y + 44, e = DIFIC[dif].espera;
  if (j.fase < 3) { j.x = 72 + (sen(u * (j.fase === 1 ? 1 : 2)) * 48 >> 7); }
  else { if (!j.rayo && !(t & 1)) j.x += Math.sign(nave.x - 48 - j.x); j.x = Math.max(X0 + 2, Math.min(122, j.x)); j.y = Y0 + 12 + (sen(u * 2) * 8 >> 7); }
  if (j.inv) return;
  if (j.rayo) {                                        // fase 3: aviso fino y despues rayo ancho
    if (j.rayo === 26) SON.golpe();
    if (--j.rayo < 26 && Math.abs(nave.x + 8 - cx) < 11 && nave.y + 10 > cy) golpe();
    return;
  }
  if (--j.cad > 0) return;
  j.n = (j.n || 0) + 1;
  if (j.fase === 1) { const l = j.n & 1; if (l ? j.iz > 0 : j.de > 0) apunta(j.x + (l ? 18 : 94), j.y + 42, 0, 4); j.cad = 11 + (e >> 1); }
  else if (j.fase === 2) {
    if (j.n % 3 === 0 && ene.filter(o => o.on).length < 4) { let k = 0; for (const o of ene) if (!o.on && k < 2) { Object.assign(o, { on: true, tipo: 5, pat: 6, k, x0: 0, d: 1, n: 2, v: 1, blanco: 0, x: j.x + (k ? 82 : 14), y: j.y + 34, t: 1 }); k++; } }
    else abanico(cx, cy, 5, 13); j.cad = 30 + e;
  } else if (j.n % 4 === 0) { j.rayo = 50; j.cad = 30 + e; SON.alarma(); }
  else { abanico(cx, cy, 6, 11, 64 + (rnd() % 24) - 12); j.cad = 22 + e; }
}
function danaJefe(tx, ty) {                            // devuelve si el disparo se gasta
  const j = jefe; if (j.muere || tx < j.x || tx > j.x + j.w || ty > j.y + j.h - 6 || ty < j.y - 8) return false;
  if (!j.fin) { j.v--; j.blanco = 2; suma(20); SON.toque(); if (j.v <= 0) { j.muere = 40; suma(2000 + nivel * 500); for (const b of balas) b.on = false; } return true; }
  const lx = tx - j.x;
  if (ty > j.y + 36) return false;
  let da = false;
  if (!j.inv && j.t > 60) {
    if (j.fase === 1) { if (lx > 6 && lx < 30 && j.iz > 0) { j.iz--; da = true; if (!j.iz) { explota(j.x + 18, j.y + 36, 20, 2); SON.jefe(); } } else if (lx > 82 && lx < 106 && j.de > 0) { j.de--; da = true; if (!j.de) { explota(j.x + 94, j.y + 36, 20, 2); SON.jefe(); } } }
    else if (lx > 42 && lx < 70) da = true;
  }
  if (!da) { explota(tx, ty + 4, 1); return true; }
  j.v--; j.blanco = 2; suma(30); SON.toque();
  const f = j.v <= 0 ? 4 : j.v <= j.max / 3 ? 3 : j.v <= j.max * 2 / 3 ? 2 : 1;
  if (f > j.fase) {
    for (const b of balas) b.on = false;
    if (f === 4) { j.muere = 80; suma(10000); for (const o of ene) if (o.on) { explota(o.x + 8, o.y + 6, 6); o.on = false; } }
    else { j.fase = f; j.inv = 45; j.cad = 50; j.n = 0; j.rayo = 0; explota(j.x + 56, j.y + 30, 30, 3); SON.jefe(); }
  }
  return true;
}

// ---------- jugador ----------
function golpe() {
  if (nave.inv || !nave.viva || estado !== "juego") return;
  marcoF = 8; SON.golpe(); nave.blanco = 6;
  if (dios) { nave.inv = 20; return; }
  explota(nave.x + 8, nave.y + 8, 24, 2); nave.viva = false; nave.muerta = 35; vidas--;
}
function mueveNave() {
  if (!nave.viva) {
    if (--nave.muerta > 0) return;
    if (vidas <= 0) { estado = "fin"; reloj = 0; return; }
    Object.assign(nave, { x: 120, y: 206, viva: true, inv: 60, pose: 0 }); for (const b of balas) b.on = false; return;
  }
  const dx = tec.der - tec.izq, dy = tec.baja - tec.sube;
  nave.x = Math.max(X0 + 1, Math.min(X1 - 17, nave.x + dx * 4)); nave.y = Math.max(Y0 + 30, Math.min(Y1 - 22, nave.y + dy * 4));
  nave.pose = Math.max(-3, Math.min(3, nave.pose + (dy || -Math.sign(nave.pose)))); nave.emp = dy;
  if (nave.inv) nave.inv--; if (nave.cad) nave.cad--;
  if (tec.tiro && !nave.cad) { const s = tiros.find(s => !s.on); if (s) { s.on = true; s.x = nave.x; s.y = nave.y - 6; nave.cad = 5; SON.tiro(); } }
}

// ---------- un tick de partida ----------
function tickJuego() {
  mueveNave();
  for (const s of tiros) if (s.on) {
    s.y -= 9; if (s.y < Y0 - 6) { s.on = false; continue; }
    if (jefe && danaJefe(s.x + 8, s.y)) { s.on = false; continue; }
    for (const e of ene) if (e.on && e.t > 0 && s.x + 12 > e.x && s.x + 4 < e.x + 16 && s.y < e.y + 11 && s.y + 10 > e.y) {
      s.on = false; if (--e.v <= 0) { e.on = false; suma(TIPOS[e.tipo].p); explota(e.x + 8, e.y + 6, 9); SON.pum(); } else { e.blanco = 2; SON.toque(); } break;
    }
  }
  const hx = nave.x + 5, hy = nave.y + 4;              // zona sensible de 6x9: menor que el dibujo
  for (const e of ene) if (e.on) {
    if (e.blanco) e.blanco--; mueveEnemigo(e);
    if (e.on && e.t > 0 && nave.viva && !nave.inv && hx + 6 > e.x + 2 && hx < e.x + 14 && hy + 9 > e.y + 1 && hy < e.y + 10) { e.on = false; explota(e.x + 8, e.y + 6, 9); golpe(); }
  }
  for (const b of balas) if (b.on) {
    b.x += b.vx; b.y += b.vy; const x = b.x >> 4, y = b.y >> 4;
    if (x < X0 || x > X1 - 3 || y < Y0 || y > Y1 - 2) b.on = false;
    else if (nave.viva && !nave.inv && x + 2 > hx && x < hx + 6 && y + 3 > hy && y < hy + 9) { b.on = false; golpe(); }
  }
  if (jefe) {
    mueveJefe();
    if (jefe && !jefe.muere && nave.viva && hx + 6 > jefe.x + 5 && hx < jefe.x + jefe.w - 5 && hy < jefe.y + jefe.h - 5 && hy + 9 > jefe.y + 3) golpe();
  } else if (estado === "juego") {
    if (espOla) espOla--;
    const olas = NIVELES[nivel].olas;
    if (ola < olas.length) { if (!espOla && lanzaOla(olas[ola])) { espOla = olas[ola][5] - (dif * 8); ola++; } }
    else if (!espOla && !ene.some(e => e.on)) { if (reloj >= 0) { reloj = -50; SON.alarma(); } else if (++reloj === -1) sacaJefe(); else if (reloj === -25) SON.alarma(); }
  }
}

// ---------- fondo ----------
const VEL = [1, 2, 4];
function mueveFondo() {
  for (const s of estrellas) {
    let v = VEL[s.capa]; if (warp) v *= 4; else if (!s.capa && reloj2 & 1) v = 0;
    s.y += v; if (s.y >= Y1) { s.y -= 208; s.x = X0 + rnd() % 216; }
  }
  muroY = (muroY + (warp ? 5 : 2)) % 12;
  if (astro) { if (reloj2 & 1 || warp) astro.y += warp ? 5 : 1; if (astro.y > Y1) { astro = null; astroT = 150 + (rnd() & 127); } }
  else if (!--astroT) { const n = rnd() & 3 && nivel !== FINAL ? NIVELES[nivel].astro : nivel & 1 ? "nube" : "nubeM"; astro = { s: SP[n], y: Y0 - SP[n].h, x: X0 + rnd() % (216 - SP[n].w) }; }
  else if (astroT < 0) astroT = 50;
  if (warp && ++warp > 46) warp = 0;
}
let reloj2 = 0;
const COLE = [[AZUL, AZUL], [CIAN, MAGENTA], [BLANCO, AMARILLO]];
function pintaFondo() {
  for (let y = Y0; y < Y1; y++) fb.fill(0, (y << 8) + X0, (y << 8) + X1);
  if (astro) { sprite(astro.s, astro.x, astro.y); coste -= ((astro.s.w + 7 >> 3) + 1) * astro.s.h * (CIC.masc + CIC.copia) >> 1; }
  const l = warp ? Math.min(warp, 47 - warp, 14) : 0;
  for (const s of estrellas) {
    const c = COLE[s.capa][nivel === 1 || nivel === 3 ? 1 : 0], largo = 1 + l * (s.capa + 1);
    for (let k = 0; k < largo; k++) punto(s.x, s.y - k, c);
    coste += CIC.pixel + (largo - 1) * 70;
  }
}
function pintaMuros() {                                // ladrillos del suelo del Ronin; dos baldosas por lado
  const t = NIVELES[nivel], L = SP.ladrillo.d;
  for (let y = Y0; y < Y1; y++) { const f = (y - muroY + 1200) % 12 * 8; for (let x = 0; x < 16; x++) { const c = L[f + (x & 7)] ? t.lad : t.junta; fb[y << 8 | 4 + x] = c; fb[y << 8 | 236 + x] = c; } }
  coste += 208 * 4 * CIC.copia;
}
function pintaMarco() {
  const c = marcoF ? (marcoF & 2 ? AMARILLO : ROJO) : BLANCO; marco(c); recorte(true);
  for (let x = 4; x < 252; x++) { fb[26 << 8 | x] = c; fb[237 << 8 | x] = c; }
  for (let y = 2; y < 28; y++) if (y !== 26) fb.fill(0, (y << 8) + 2, (y << 8) + 254);
  for (let y = 236; y < 254; y++) if (y !== 237) fb.fill(0, (y << 8) + 2, (y << 8) + 254);
  for (let y = 26; y < 238; y++) for (const x of [2, 3, 252, 253]) fb[y << 8 | x] = 0;
  grande(6, "ALAS DE RONIN", 3, AMARILLO, ROJO);
  texto(8, 240, "PUNTOS", BLANCO); texto(36, 240, cifras(puntos, 6), AMARILLO);
  texto(72, 240, "VIDAS", BLANCO); texto(96, 240, dios ? "DIOS" : cifras(Math.max(0, vidas), 2), AMARILLO);
  texto(124, 240, "NIVEL", BLANCO); texto(148, 240, nivel === FINAL ? "FINAL" : String(nivel + 1), AMARILLO);
  texto(184, 240, "RECORD", BLANCO); texto(212, 240, cifras(record, 6), AMARILLO);
  if (jefe) {
    const n = NIVELES[nivel].jefe, x = 8 + n.length * 4 + 4, w = 248 - x, v = Math.ceil(jefe.v * w / jefe.max);
    texto(8, 247, n, CIAN); caja(x, 247, w, 5, AZUL); if (v > 0) caja(x, 247, v, 5, jefe.fin ? [0, VERDE, AMARILLO, ROJO][jefe.fase] : ROJO);
    if (jefe.fin) for (const k of [1, 2]) caja(x + (w * k / 3 | 0), 247, 1, 5, BLANCO);
  } else texto(8, 247, NIVELES[nivel].nombre, CIAN);
  recorte(false);
}
function pintaNave() {
  if (!nave.viva || (nave.inv && !nave.blanco && nave.inv & 2 && estado === "juego")) return;
  const s = SP["nave" + (nave.pose < -1 ? 0 : nave.pose > 1 ? 2 : 1)];
  const f = warp || nave.emp < 0 ? 2 : nave.emp > 0 ? 0 : 1;
  sprite(SP["fuego" + (reloj2 & 1 && f ? f - 1 : f)], nave.x, nave.y + 16); sprite(s, nave.x, nave.y, N, nave.blanco ? BLANCO : undefined);
  if (nave.blanco) nave.blanco--;
}
function pintaJefe() {
  const j = jefe, bl = j.blanco ? BLANCO : undefined;
  if (!j.fin) return sprite(SP["j" + nivel], j.x, j.y, N, j.muere && j.muere & 2 ? BLANCO : bl);
  const m = [N, [0,2,1,3,4,6,6,7], [0,3,2,2,4,6,6,7]][j.fase - 1];
  const antesC = coste; sprite(SP.nodriza, j.x, j.y, m, j.muere && j.muere & 2 || j.inv & 4 ? BLANCO : undefined);
  coste = antesC + 48 * (13 * CIC.copia + 2 * (CIC.masc + CIC.copia));   // interior opaco: copia directa; mascara solo en los bordes
  for (const [v, x] of [[j.iz, 10], [j.de, 86]]) if (v > 0) sprite(SP.torreta, j.x + x, j.y + 28, N, j.fase === 1 ? bl : undefined);
    else if (j.fase === 1 || reloj2 & 2) caja(j.x + x + 5, j.y + 28, 6, 4, reloj2 & 2 ? ROJO : AMARILLO);
  sprite(SP[j.fase === 1 ? "nucleo0" : reloj2 & 4 ? "nucleo1" : "nucleo2"], j.x + 48, j.y + 26, N, j.fase > 1 ? bl : undefined);
  if (j.rayo) {
    const cx = j.x + 56, y = j.y + 46;
    if (j.rayo >= 26) { if (reloj2 & 1) for (let k = y; k < Y1; k += 4) caja(cx, k, 1, 2, ROJO); }
    else { caja(cx - 8, y, 16, Y1 - y, ROJO); caja(cx - 6, y, 12, Y1 - y, AMARILLO); caja(cx - 3, y, 6, Y1 - y, BLANCO); coste += (Y1 - y) * 3 * CIC.copia; }
  }
}
function pintaObjetos() {
  recorte(false);
  for (const s of tiros) if (s.on) { for (const k of [3, 11]) { caja(s.x + k, s.y, 2, 5, AMARILLO); caja(s.x + k, s.y + 5, 2, 3, ROJO); punto(s.x + k, s.y, BLANCO); } coste += 3 * 8 * (CIC.masc + CIC.copia); }
  if (jefe) pintaJefe();
  const m = NIVELES[nivel].mapa;
  for (const e of ene) if (e.on && e.t > 0) sprite(SP["e" + e.tipo + (reloj2 & 4 ? "a" : "b")], e.x, e.y, m, e.blanco ? BLANCO : undefined);
  pintaNave();
  for (const b of balas) if (b.on) { const x = b.x >> 4, y = b.y >> 4; const c = reloj2 & 2 ? AMARILLO : ROJO; caja(x - 1, y, 5, 3, c); caja(x, y - 1, 3, 5, c); caja(x, y + 1, 3, 1, BLANCO); caja(x + 1, y, 1, 3, BLANCO); coste += 2 * 5 * (CIC.masc + CIC.copia); }
  for (const p of part) if (p.v) { p.v--; p.x += p.vx; p.y += p.vy; const c = p.v > 12 ? BLANCO : p.v > 8 ? AMARILLO : p.v > 4 ? ROJO : MAGENTA, x = p.x >> 4, y = p.y >> 4; if (p.g) caja(x, y, 2, 2, c); else punto(x, y, c); coste += CIC.pixel * (p.g ? 2 : 1); }
}

// ---------- pantallas de menu ----------
const MENU = ["JUGAR", "CONTROLES", "AYUDA", "SALIR"];
function cielo() { for (let y = 2; y < 254; y++) fb.fill(0, (y << 8) + 2, (y << 8) + 254); recorte(true); for (const s of estrellas) punto((s.x - 20) * 1.16 + 4 | 0, (s.y - 28) * 1.2 + 3 | 0, COLE[s.capa][0]); }
function filas(l, y, paso) {
  caja(66, y - 7, 124, l.length * paso + 6, ROJO); caja(68, y - 5, 120, l.length * paso + 2, NEGRO);
  l.forEach((t, i) => { if (i === opc) caja(70, y + i * paso - 3, 116, 16, ROJO); texto(78, y + i * paso, i + 1 + "  " + t, i === opc ? AMARILLO : CIAN, 2); });
}
function portada() {
  cielo(); sprite(SP.p0, 196, 100); sprite(SP.p2, 10, 128); sprite(SP.titulo, 0, 8);
  const y = 196 + (sen(reloj2 * 3) * 10 >> 7), s = cos(reloj2 * 3);
  sprite(SP["fuego" + (reloj2 & 1 ? 2 : 1)], 30, y + 16); sprite(SP["nave" + (s < -50 ? 0 : s > 50 ? 2 : 1)], 30, y);
  const e = "e" + (reloj2 / 75 % 6 | 0) + (reloj2 & 4 ? "a" : "b"); sprite(SP[e], 212, 200 + (sen(reloj2 * 4) * 8 >> 7));
}
function hoja(t) { cielo(); caja(10, 10, 236, 236, ROJO); caja(12, 12, 232, 232, NEGRO); grande(20, t, 4, AMARILLO, ROJO); if (reloj2 & 16) centro(228, "PULSA UNA TECLA", VERDE); }
function pintaMenu() {
  if (estado === "menu") { portada(); filas(MENU, 168, 20); }
  else if (estado === "dif") { portada(); filas(DIFIC.map(d => d.nombre), 172, 24); }
  else if (estado === "controles") {
    hoja("CONTROLES");
    [["O", "IZQUIERDA"], ["P", "DERECHA"], ["Q", "ARRIBA"], ["A", "ABAJO"], ["ESPACIO", "DISPARA"], ["ESC", "VOLVER AL MENU"]].forEach(([k, t], i) => { texto(28, 62 + i * 20, k, AMARILLO, 2); texto(100, 62 + i * 20, t, BLANCO, 2); });
    centro(190, "DEJA PULSADO ESPACIO", CIAN); centro(204, "PARA NO PARAR DE DISPARAR", CIAN);
  } else if (estado === "ayuda") {
    hoja("AYUDA");
    ["CRUZA SEIS MURALLAS DE", "LADRILLO VOLANDO HACIA LA", "NAVE NODRIZA."].forEach((t, i) => texto(24, 56 + i * 14, t, BLANCO, 2));
    ["CADA NIVEL LO CIERRA UNA", "NAVE GRANDE: SU VIDA SE", "VE ABAJO.", "CADA 10000 PUNTOS, UNA", "VIDA MAS.", "NODRIZA: PRIMERO LAS DOS", "TORRETAS, LUEGO EL NUCLEO", "Y CUIDADO CON EL RAYO."].forEach((t, i) => texto(24, 106 + i * 14, t, CIAN, 2));
  } else if (estado === "salir") { cielo(); grande(100, "HASTA PRONTO", 4, AMARILLO, ROJO); centro(140, "EN EL QL: VUELTA AL BASIC", CIAN); if (reloj2 & 16) centro(180, "PULSA UNA TECLA", VERDE); }
  marco(BLANCO);
}
function teclasMenu() {
  for (const k of flancos.splice(0)) {
    const va = k === "enter" || k === " ", n = estado === "menu" ? 4 : 3;
    if (estado === "menu" || estado === "dif") {
      let ok = va;
      if (k === "q" || k === "arrowup") { opc = (opc + n - 1) % n; SON.menu(); }
      if (k === "a" || k === "arrowdown") { opc = (opc + 1) % n; SON.menu(); }
      if (k >= "1" && k <= String(n)) { opc = +k - 1; ok = true; }
      if (k === "escape" && estado === "dif") { estado = "menu"; opc = 0; break; }
      if (ok) { SON.ok(); if (estado === "dif") { dif = opc; partida(); } else { estado = ["dif", "controles", "ayuda", "salir"][opc]; if (estado === "dif") opc = dif; } break; }
    } else { SON.menu(); estado = "menu"; opc = 0; break; }
  }
}
const enMenu = () => ["menu", "dif", "controles", "ayuda", "salir"].includes(estado);

// ---------- bucle ----------
function tick() {
  coste = CIC.fijo;
  if (enMenu()) { reloj2++; mueveFondo(); teclasMenu(); if (enMenu()) { pintaMenu(); return; } }
  if (pausa) { if (flancos.splice(0).some(k => k === "enter" || k === " " || k === "escape")) pausa = false; else return; sueltaTodo(); }
  reloj2++; if (marcoF) marcoF--;
  const f = flancos.splice(0);
  if (f.includes("escape")) { estado = "menu"; opc = 0; warp = 0; return; }
  const sigue = f.includes("enter") || f.includes(" ");
  mueveFondo();
  if (estado === "intro") { reloj++; nave.y = Math.max(200, 250 - reloj); nave.pose = -2; nave.emp = -1; if (!warp) { estado = "juego"; reloj = 0; nave.emp = 0; } }
  else if (estado === "juego") tickJuego();
  else if (estado === "limpio") {                      // jefe vencido: warp y al siguiente
    reloj++; for (const e of ene) e.on = false; for (const b of balas) b.on = false; for (const s of tiros) if (s.on && (s.y -= 9) < Y0) s.on = false;
    if (!nave.viva) Object.assign(nave, { viva: true, x: 120, y: 206 }); if (vidas <= 0 && !dios) vidas = 1;
    if (reloj === 40) { warp = 1; SON.warp(); }
    if (reloj > 50) { nave.pose = -3; nave.emp = -1; nave.y = Math.max(Y0 - 40, nave.y - (reloj - 50 >> 1)); }
    if (reloj > 88) { if (nivel === FINAL) { estado = "victoria"; reloj = 0; astro = null; } else entra(nivel + 1); }
  } else if (++reloj > 25 && sigue) { if (estado === "fin") { partida(soloNivel ? nivel : 0, soloNivel); } else { estado = "menu"; opc = 0; } return; }

  recorte(false); pintaFondo(); pintaObjetos();
  if (estado === "intro") { grande(80, nivel === FINAL ? "FINAL" : "NIVEL " + (nivel + 1), 6, AMARILLO, ROJO); centro(124, NIVELES[nivel].nombre, CIAN); }
  if (estado === "juego" && reloj < 0 && !jefe && reloj2 & 4) { grande(90, "PELIGRO", 5, ROJO, MAGENTA); centro(126, NIVELES[nivel].jefe, BLANCO); }
  if (estado === "limpio" && reloj > 20) grande(100, nivel === FINAL ? "NODRIZA CAIDA" : "NIVEL SUPERADO", 3, VERDE, AZUL);
  if (estado === "fin") { grande(90, "FIN DE PARTIDA", 3, ROJO, MAGENTA); centro(124, "PUNTOS " + cifras(puntos, 6), BLANCO); if (reloj > 25 && reloj2 & 16) centro(150, "ENTER REINICIA", VERDE); }
  if (estado === "victoria") {
    if (reloj % 14 === 1) { explota(40 + rnd() % 170, 44 + rnd() % 60, 13, 2); SON.pum(); }
    grande(70, "VICTORIA", 6, AMARILLO, ROJO); centro(116, "LA NODRIZA HA CAIDO", CIAN); centro(140, "PUNTOS " + cifras(puntos, 6), BLANCO); if (reloj > 25 && reloj2 & 16) centro(168, "ENTER: MENU", VERDE);
    sprite(SP.nave1, 120, 196); sprite(SP["fuego" + (reloj2 & 1 ? 2 : 1)], 120, 212);
  }
  pintaMuros(); pintaMarco();
}
const barra = document.getElementById("carga"), cifra = document.getElementById("cargaTxt"); let picos = [];
function vuelca() {
  for (let i = 0; i < 65536; i++) px32[i] = PAL[fb[i]];
  pctx.putImageData(img, 0, 0); ctx.drawImage(peq, 0, 0, 1024, 768);
  if (pausa) { ctx.fillStyle = "#000"; ctx.fillRect(320, 330, 384, 110); ctx.fillStyle = "#fff"; ctx.font = "700 40px system-ui,sans-serif"; ctx.textAlign = "center"; ctx.fillText("Pausa", 512, 380); ctx.font = "24px system-ui,sans-serif"; ctx.fillText("Espacio para seguir", 512, 418); }
  if (!enMenu() && !pausa) { picos.push(coste); if (picos.length > 25) picos.shift(); if (!(reloj2 % 5)) { const p = Math.round(Math.max(...picos) * 100 / PRESU); barra.style.width = Math.min(100, p) + "%"; barra.classList.toggle("alta", p > 100); cifra.textContent = p + " %"; } }
}
let antes = 0, resto = 0, manual = false;
function cuadro(t) {
  requestAnimationFrame(cuadro); if (manual) return;
  resto = Math.min(120, resto + t - antes); antes = t; let n = 0;
  while (resto >= 40) { resto -= 40; tick(); n++; } if (n) vuelca();
}

// ---------- taller: solo del prototipo ----------
const sel = document.getElementById("dificultad"); sel.addEventListener("change", () => { dif = +sel.value; });
document.getElementById("niveles").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; despierta(); dif = +sel.value; flancos = []; partida(+b.dataset.n, true); b.blur(); lienzo.scrollIntoView({ block: "nearest" }); });
document.getElementById("sonido").addEventListener("click", e => { mudo = !mudo; e.currentTarget.textContent = mudo ? "Sonido: no" : "Sonido: sí"; e.currentTarget.blur(); });

window.alasDeRonin = { // acceso para las pruebas automaticas
  paso(n = 1) { manual = true; while (n--) tick(); vuelca(); }, tec, pulsa, partida, ver: () => ({ estado, nivel, puntos, vidas, coste, nave, ene, balas, jefe, dif, ola, dios }),
  pon(o) { if ("dif" in o) dif = o.dif; if ("dios" in o) dios = o.dios; if ("ola" in o) ola = o.ola; if ("espOla" in o) espOla = o.espOla; } };
requestAnimationFrame(t => { antes = t; cuadro(t); });
}
