"""Genera alas_de_ronin_manual.pdf (A5, 12 paginas) con Chromium. Las fotos de img/ son capturas y dibujos reales del juego.
Uso: python3 manual.py [chromium]"""
import os, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, ".."))
from gen import fuente
CR = sys.argv[1] if len(sys.argv) > 1 else "/opt/pw-browsers/chromium"

def rotulo(t, cl="", c1="#ffff00", c2="#ff0000"):
    """Titulo con las letras del juego: sombra, relleno y brillo"""
    r = {1: [], 2: [], 3: []}
    for i, ch in enumerate(t):
        b = fuente.get(ch, 0)
        for y in range(5):
            for x in range(3):
                if b >> (14 - y * 3 - x) & 1: r[1].append((i * 4 + x, y))
    p = lambda d, h: "".join("M%g %gh1.02v%gh-1.02z" % (x + d, y + d, h) for x, y in r[1])
    n = len(t) * 4 - 1
    return '<svg class="rot %s" viewBox="0 0 %g 5.5" role="img" aria-label="%s"><path fill="%s" d="%s"/><path fill="%s" d="%s"/></svg>' % (cl, n + .5, t, c2, p(.5, 1.02), c1, p(0, 1.02))
def img(n, cl="", alt=""): return '<img class="%s" src="img/%s.png" alt="%s">' % (cl, n, alt)
paginas = []
def pag(html, cl=""):
    n = len(paginas) + 1
    paginas.append('<section class="%s">%s%s</section>' % (cl, html, "" if n == 1 else '<footer>%d</footer>' % n))
def cab(t, sub=""): return '<header>%s%s</header>' % (rotulo(t), '<p class="sub">%s</p>' % sub if sub else "")

pag('<img class="port" src="../docs/naves_pre_scr.png" alt="Alas de Ronin"><div class="pie">' + rotulo("MANUAL DE VUELO") + '<p>Para Sinclair QL de 128 K con microdrive</p></div>', "negro portada")

pag(cab("LA HISTORIA") + '<div class="mirada">' + img("mirada") + '</div>' + """
<p class="entra">Un samurái sin señor es un ronin. Un piloto sin planeta, también.</p>
<p>Hubo un tiempo en que las Alas protegían las rutas entre las estrellas. Eran pilotos de honor al servicio de un solo hombre: el Shogun. Hasta que el Shogun decidió que ya no quería proteger las estrellas, sino poseerlas.</p>
<p>En una sola noche mandó derribar a los suyos. Cayeron todos menos uno, que estaba reparando su nave en una luna sin nombre. Cuando volvió a encender la radio, nadie contestó.</p>
<p>Desde entonces no tiene escuadrón, ni bandera, ni casa. Solo le quedan la <b>Tsubame</b>, una nave pequeña y rápida, y su láser triple.</p>
<p>El Shogun se esconde en la <b>Oni-Jima</b>, la gran nave nodriza, detrás de seis murallas espaciales. Cada muralla tiene su flota y su guardián, y ninguna se ha cruzado jamás.</p>
<p>El último ronin baja la visera, enciende los motores y pone rumbo a la primera.</p>
<p class="grito">Cruza las seis murallas. Encuentra la nave nodriza. Acaba con el Shogun.</p>""", "texto")

pag(cab("TU NAVE") + '<div class="negro panel hero">' + img("nave_i", "nv") + img("nave", "nv g") + img("nave_d", "nv") + '</div>' + """
<h2>Tsubame <span>«golondrina»</span></h2>
<p>La última nave de las Alas. Inclina las alas al girar y lleva un láser que no se cansa: deja pulsado ESPACIO y no parará de disparar.</p>
<h2>Lo que ves en pantalla</h2>""" + img("jefe5", "pant", "Pantalla de juego") + """
<dl class="marc"><dt>Puntos</dt><dd>Lo que llevas ganado en esta partida.</dd>
<dt>Vidas</dt><dd>Cada 10 000 puntos ganas una más, hasta nueve.</dd>
<dt>Nivel</dt><dd>La muralla que estás cruzando. Su nombre aparece debajo.</dd>
<dt>Récord</dt><dd>La mejor puntuación desde que cargaste el juego.</dd>
<dt>Barra de vida</dt><dd>Sale abajo al llegar un jefe y se vacía con tus disparos.</dd></dl>""")

MUR = [("Muralla Roja", "La primera línea. Ladrillo rojo y enjambres pequeños para medir a los curiosos.", "Kamakiri"),
 ("Mar de Hielo", "Un cinturón helado y azul. Aquí aparecen las primeras tropas con armadura.", "Kabuto"),
 ("Selva Negra", "Muros verdes alrededor de un mundo vivo. Entre las sombras, algo teje.", "Kumo"),
 ("Templo Púrpura", "Un santuario junto a un planeta con anillos. Sus guardianes no perdonan.", "Hannya"),
 ("Forja Solar", "Donde se funden las armas del Shogun. Las formaciones ya disparan en serio.", "Ryu"),
 ("Puerta Blanca", "La última puerta, y la más vigilada. Detrás solo queda la nodriza.", "Tengu")]
pag(cab("LAS SEIS MURALLAS", "Al final de cada nivel espera una nave grande. Derríbala para pasar al siguiente.") + '<div class="mur">' + "".join(
 '<article>%s<div><h3><b>%d</b> %s</h3><p>%s</p><p class="jefe">Jefe: %s</p></div></article>' % (img("nivel%d" % (i + 1), "", "Nivel %d" % (i + 1)), i + 1, *m) for i, m in enumerate(MUR)) + "</div>")

FLO = [("Kasa", "sombrero de paja", 1, 100, 1, "Platillo de patrulla. Baja balanceándose y siempre viene acompañado."),
 ("Hachi", "avispa", 1, 120, 1, "Vuela en flecha. Es rápida y molesta, pero cae de un tiro."),
 ("Ashigaru", "soldado de a pie", 2, 200, 2, "Casco con cuernos y armadura. Forma filas y luego se lanza hacia ti."),
 ("Shuriken", "estrella arrojadiza", 1, 150, 2, "Una hoja que gira. Traza curvas y bucles difíciles de seguir."),
 ("Kani", "cangrejo", 4, 400, 3, "El blindado de la flota. Aguanta cuatro impactos, y por eso vale tanto."),
 ("Karasu", "cuervo", 1, 180, 3, "Te busca y se deja caer en picado. No te quedes quieto debajo.")]
pag(cab("LA FLOTA", "Las naves pequeñas llegan en oleadas y cambian de color según la muralla.") + '<div class="flo">' + "".join(
 '<article><div class="negro">%s</div><h3>%s <span>«%s»</span></h3><p>%s</p><p class="dat">%s · %d puntos · desde el nivel %d</p></article>' % (img("e%da" % i), n, s, t, "1 impacto" if v == 1 else "%d impactos" % v, p, l) for i, (n, s, v, p, l, t) in enumerate(FLO)) + "</div>")

JEF = [("Kamakiri", "la Mantis", 2000, "Se balancea en lo alto y dispara recto hacia abajo. Con media vida perdida, abre fuego en abanico de tres."),
 ("Kabuto", "el Yelmo", 2500, "Un casco de guerra con dos cañones, uno a cada lado. Colócate entre los dos. Herido, también te apunta."),
 ("Kumo", "la Araña", 3000, "Lanza abanicos de balas y, de pronto, se descuelga por su hilo hasta donde estás. Apártate cuando baje."),
 ("Hannya", "la Máscara", 3500, "Salta de un sitio a otro y dispara ráfagas de tres hacia tu nave. No pares de moverte."),
 ("Ryu", "el Dragón", 4000, "Vuela en círculos y suelta anillos de balas en todas direcciones. Busca el hueco y pasa por él."),
 ("Tengu", "el Demonio Alado", 4500, "Se pone justo encima de ti y cae en picado. Es el guardián de la última puerta, y el más peligroso.")]
for k in (0, 3):
    pag(cab("LOS JEFES", "Los guardianes de las tres primeras murallas." if not k else "Los guardianes de las tres últimas.") + '<div class="jef">' + "".join(
     '<article><div class="negro panel">%s%s</div><h2>%s <span>%s</span></h2><p>%s</p><p class="dat">Nivel %d · %s puntos al derribarlo</p></article>' % (img("j%d" % i, "sp"), img("jefe%d" % (i + 1), "ft"), JEF[i][0], JEF[i][1], JEF[i][3], i + 1, format(JEF[i][2], ",").replace(",", " ")) for i in range(k, k + 3)) + "</div>")

pag(cab("LA NODRIZA") + '<div class="negro panel nod">' + img("nodriza1", "", "Oni-Jima") + '</div>' + """
<h2>Oni-Jima <span>«la isla de los demonios»</span></h2>
<p>La fortaleza del Shogun ocupa casi todo el cielo. Suelta naves de dos en dos y cambia de color en cada una de sus tres fases.</p>
<div class="fas">""" + "".join('<article>%s<h3>%s</h3><p>%s</p></article>' % (img(f), t, x) for f, t, x in [
 ("nod1", "1. Las torretas", "El núcleo está cerrado. Destruye los dos cañones que cuelgan a los lados."),
 ("nod2", "2. El núcleo", "Se abre la compuerta central. Dispara ahí: el resto del casco no sufre daño."),
 ("nod3", "3. El rayo", "Una línea roja avisa de por dónde va a caer. Lo lanzará al menos tres veces.")]) + "</div>", "nodp texto")

pag(cab("EL SHOGUN ESCAPA") + '<p class="entra">Cuando la nave nodriza cae, la batalla no ha terminado.</p><div class="sep">' + "".join('<figure>%s<figcaption>%s</figcaption></figure>' % (img(f), t) for f, t in [
 ("sep1", "La Oni-Jima arde y tiembla."), ("sep2", "La cabina se suelta del casco."), ("sep3", "El casco se deshace en pedazos."), ("sep4", "El Shogun queda libre, frente a ti.")]) +
 '</div><div class="shg"><div class="negro panel">' + img("shogun") + """</div><div class="tx"><h2>Shogun <span>el traidor</span></h2>
<p>La cabina de la nodriza era su nave personal. Es más pequeña y mucho más rápida: vuela en ochos, se lanza en picado y mezcla abanicos con anillos de balas.</p><p>Es el último duelo. Solo uno de los dos volverá a casa.</p><p class="dat">10 000 puntos por la nodriza · 5 000 por el Shogun</p></div></div>""")

T = lambda *k: "".join("<kbd>%s</kbd>" % x for x in k)
pag(cab("CONTROLES") + '<div class="dos"><table class="ctl">' + "".join("<tr><td>%s</td><td>%s</td></tr>" % x for x in [
 (T("O") + T("P"), "Izquierda y derecha"), (T("Q") + T("A"), "Arriba y abajo"), (T("ESPACIO"), "Disparar (se puede dejar pulsado)"),
 (T("ESC"), "Volver al menú: mantenlo medio segundo"), (T("ENTER"), "Seguir al terminar la partida")]) + """</table>""" + img("menu", "", "Menú") + """</div>
<p>También valen los cursores. En el menú, elige con arriba y abajo y acepta con ESPACIO o ENTER.</p>
<h2>Cómo cargar el juego</h2>
<ol><li>Mete el cartucho en <b>mdv1_</b> y enciende o reinicia el QL.</li><li>Pulsa <kbd>F1</kbd> o <kbd>F2</kbd>. El juego se carga solo.</li><li>En la presentación, pulsa una tecla para entrar en el menú. Si tienes una tarjeta QSound, sonará <i>Órbita</i> hasta que la pulses.</li></ol>
<p>Una vez cargado, el juego no vuelve a leer el cartucho mientras juegas. Si sales y quieres otra partida, escribe <b>RUN</b> con el cartucho puesto.</p>
<p class="nota"><b>Si aparece «Memoria libre…»</b>, el QL no tiene sitio suficiente. Reinícialo, y si aun así no cabe, quita las ampliaciones que ocupen memoria.</p>""", "texto")

pag(cab("CONSEJOS DE RONIN") + """
<h2>Elige tu camino</h2>
<table class="dif"><tr><th></th><th>Vidas</th><th>El enemigo</th></tr><tr><td>Fácil</td><td>5</td><td>Dispara poco y sus balas son lentas</td></tr><tr><td>Normal</td><td>3</td><td>Dispara más a menudo y más rápido</td></tr><tr><td>Difícil</td><td>3</td><td>No da tregua, y sus jefes tampoco</td></tr></table>
<h2>Para llegar más lejos</h2>
<ul><li>No dejes de disparar, pero tampoco de moverte.</li><li>Juega en la parte baja de la pantalla: tendrás más tiempo para ver venir las balas.</li><li>Tras perder una vida parpadeas un momento y nada te hace daño. Aprovéchalo para recolocarte.</li><li>Derriba primero a los Kani: tardan en caer y valen 400 puntos.</li><li>Si suena la alarma y lees PELIGRO, llega un jefe. Céntrate y prepárate.</li><li>Con la nodriza, en cuanto veas la línea roja, sal de debajo.</li></ul>""" + img("peligro", "pel", "Aviso de peligro"), "texto")

pag(cab("HECHO CON CLAUDE CODE") + """
<p class="entra">Este juego se ha hecho conversando.</p>
<p>El autor puso la idea, eligió y corrigió cada paso, y probó el resultado en un QL. <b>Claude Code</b>, el asistente de programación de Anthropic, escribió el código, los dibujos y la música a partir de esas indicaciones, en español.</p>
<h2>Así fue el camino</h2>
<ol class="cam"><li><b>Prototipo.</b> Primero, una versión para el navegador, para probar la idea.</li>
<li><b>Paso al QL.</b> El juego se reescribió en C, unas 800 líneas, con 300 más en ensamblador del 68000 para lo que debe ir rápido.</li>
<li><b>Dibujos.</b> Naves y jefes son puntos generados por un programa en Python. La presentación nació como escena 3D y se redujo a los ocho colores del QL.</li>
<li><b>Sonido.</b> Se prepararon varios disparos y seis músicas, y el autor eligió de oído: el láser triple y <i>Órbita</i>.</li>
<li><b>Que quepa en 128 K.</b> Dibujos comprimidos, menos copias en memoria y menos naves a la vez.</li>
<li><b>Pruebas.</b> Un piloto automático jugó una y otra vez en el emulador sQLux. Lo que el emulador no enseñaba lo encontró el autor jugando: teclas fantasma, jefes cortados o falta de memoria.</li></ol>
<p>Alas de Ronin hereda las letras y los ladrillos de <i>El Roningasa Ronin</i>, el juego anterior del mismo autor para el QL.</p>
<p class="cred">Alas de Ronin · Sinclair QL · 2026</p>""", "texto")

CSS = """
@font-face{font-family:B;src:url(letra/barlow-latin-400-normal.woff2)}@font-face{font-family:B;font-style:italic;src:url(letra/barlow-latin-400-italic.woff2)}@font-face{font-family:B;font-weight:600;src:url(letra/barlow-latin-600-normal.woff2)}
@font-face{font-family:C;font-weight:600;src:url(letra/barlow-condensed-latin-600-normal.woff2)}@font-face{font-family:C;font-weight:700;src:url(letra/barlow-condensed-latin-700-normal.woff2)}
@page{size:148mm 210mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font:9.6pt/1.42 B;color:#15151c;font-variant-numeric:tabular-nums}b{font-weight:600}
section{width:148mm;height:210mm;padding:13mm 13mm 14mm;position:relative;overflow:hidden;break-after:page;background:#fff}section:last-child{break-after:auto}
.negro{background:#000;color:#fff}img{display:block;image-rendering:pixelated;width:100%}
header{background:#000;margin:-13mm -13mm 6mm;padding:9mm 13mm 6mm;color:#fff;border-bottom:1.2mm solid #f00}
.rot{height:7.6mm;display:block;shape-rendering:crispEdges}.sub{margin-top:3.4mm;font-size:9.4pt;color:#fff}
footer{position:absolute;bottom:6mm;left:0;right:0;text-align:center;font:600 9pt C}
section>p{margin-bottom:2.6mm}h2{font:700 15pt/1.1 C;margin:4.5mm 0 1.8mm}h3{font:700 11.5pt/1.15 C;margin-bottom:.8mm}h2 span,h3 span{font-weight:600;color:#c00000}h2 span{font-size:12pt}h3 span{font-size:10pt}
.dat,.jefe{font:600 9pt/1.3 C;color:#c00000;margin-top:.8mm}.entra{font:600 13.5pt/1.25 C;margin-bottom:4mm!important}
.portada{padding:0;display:flex;flex-direction:column;justify-content:center;gap:16mm}.portada .pie{text-align:center;padding:0 16mm}.portada .rot{width:100%;height:auto}.portada p{margin-top:6mm;font:600 12pt C}
.grito{font:700 15pt/1.3 C;color:#c00000;margin-top:7mm}
.hero{display:flex;justify-content:center;align-items:center;gap:12mm;height:44mm}.nv{width:18mm}.nv.g{width:27mm;margin-top:7mm}
.marc{display:grid;grid-template-columns:27mm 1fr;row-gap:1.6mm;margin-top:2mm}.marc dt{font:700 11pt/1.3 C}
.mur{display:grid;gap:3.2mm}.mur article{display:grid;grid-template-columns:32mm 1fr;gap:5mm;align-items:center}.mur h3{font-size:13pt}.mur h3 b{color:#c00000;font-weight:700;margin-right:1mm}.mur p{line-height:1.32}
.flo{display:grid;grid-template-columns:1fr 1fr;gap:4mm 7mm}.flo .negro{height:27mm;display:flex;align-items:center;justify-content:center;margin-bottom:1.8mm}.flo img{width:27mm}.flo p{line-height:1.32;font-size:9.2pt}.flo .dat{font-size:8.6pt}
.jef{display:grid;gap:4mm}.jef .panel{display:grid;grid-template-columns:1fr 40mm;align-items:center;height:30mm}.jef .sp{width:39mm;justify-self:center}.jef .ft{width:40mm}.jef h2{margin:1.8mm 0 .6mm}.jef p{line-height:1.32}
.nod{padding:7mm 12mm}.fas{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm;margin-top:4mm}.fas h3{margin-top:2mm}.fas p{line-height:1.32;font-size:9.2pt}
.sep{display:grid;grid-template-columns:1fr 1fr;gap:3mm 5mm}figcaption{font-size:9pt;margin-top:.8mm}
.shg{display:grid;grid-template-columns:44mm 1fr;gap:5mm;margin-top:3mm;align-items:center}.shg .panel{height:36mm;display:flex;align-items:center;justify-content:center}.shg img{width:37mm}.shg h2{margin:0 0 1mm}.shg p{line-height:1.32}
kbd{font:700 10pt/1 C;display:inline-block;background:#000;color:#fff;border-radius:.8mm;padding:1.3mm 2.2mm;margin-right:1.4mm}ol kbd{padding:.7mm 1.4mm;margin:0;font-size:9pt}
table{width:100%;border-collapse:collapse;margin-bottom:3.5mm}td,th{text-align:left;padding:1.7mm 3mm 1.7mm 0;border-bottom:.25mm solid #bbb;vertical-align:middle}.ctl td:first-child{width:34mm}th{font:700 10pt C}.dif td:first-child{font:700 11pt C;width:22mm}.dif td:nth-child(2){width:18mm}
ol,ul{padding-left:5mm;margin-bottom:3mm}li{margin-bottom:1.5mm}.nota{margin-top:3mm}.cam li{margin-bottom:1.3mm;line-height:1.36}.cred{font:700 11pt C;margin-top:4mm;color:#c00000}
.texto{font-size:10.4pt}.texto li{margin-bottom:2mm}
.mirada{margin:-6mm -13mm 6mm}.pant{width:62mm;margin:2mm auto 4mm}.hero{height:38mm}
.jef{gap:3.2mm}.jef .panel{height:27.5mm;grid-template-columns:1fr 36.6mm}.jef .ft{width:36.6mm}.jef .sp{width:36mm}.jef h2{margin-top:1.4mm}
.fas{grid-template-columns:1fr;gap:3.4mm}.fas article{display:grid;grid-template-columns:44mm 1fr;column-gap:6mm;grid-template-rows:auto 1fr}.fas img{grid-row:1/3}.fas h3{font-size:13pt;margin-top:5mm}.fas p{font-size:10.4pt}.nod{padding:4mm 20mm}
.tx p+p{margin-top:1.6mm}.dos{display:grid;grid-template-columns:1fr 44mm;gap:5mm;align-items:center;margin-bottom:3mm}.dos table{margin:0}.dos td:first-child{width:25mm}.dos td{line-height:1.25}.pel{width:58mm;margin:4mm auto 0}
"""
h = '<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>Alas de Ronin - Manual</title><style>%s</style>%s</html>' % (CSS, "".join(paginas))
f = os.path.join(AQ, "_manual.html"); open(f, "w").write(h); sal = os.path.join(AQ, "alas_de_ronin_manual.pdf")
subprocess.run([CR, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + sal, "file://" + f], check=True, stderr=subprocess.DEVNULL, timeout=60)
os.remove(f); print(sal, os.path.getsize(sal), "bytes")
