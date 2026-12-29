"""Genera el_roningasa_ronin_alice_manual.pdf (A5, 14 paginas) con Chromium. Las fotos de img/ las hace imagenes.py con el propio programa, en un simulador de procesador.
Uso: python3 manual.py [chromium]   (usa las letras de naves/manual/letra)"""
import os, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, "../../naves"))
from gen import fuente
CR = sys.argv[1] if len(sys.argv) > 1 else "/opt/pw-browsers/chromium"

def rotulo(t, cl="", c1="#e0e000", c2="#c00000"):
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

pag('<img class="port" src="img/carga.png" alt="El Roningasa Ronin"><div class="pie">' + rotulo("MANUAL DEL RONIN") + '<p>Para el Alice de la MiSTer y el Matra Alice 4K</p></div>', "negro portada")

pag(cab("LA HISTORIA") + '<div class="mirada">' + img("nivel19") + """</div>
<p class="entra">Un roningasa es un sombrero de paja. A veces es lo único que le queda a un hombre.</p>
<p>El Shogun gobernaba desde lo alto de su fortaleza, y nadie recordaba la última vez que había bajado de ella. Cobraba en monedas, castigaba con guardias y guardaba bajo llave todo lo demás.</p>
<p>Un samurái se atrevió a decirle que aquello no era honor. Esa misma tarde se quedó sin señor, sin casa y sin espada. Lo echaron por la puerta de abajo, con lo puesto: un sombrero de paja y un puñado de estrellas ninja.</p>
<p>Dicen que aquella noche no se marchó. Se sentó frente a la muralla, miró la pagoda iluminada y contó las plantas. Diecinueve.</p>
<p>Al amanecer se caló el sombrero y volvió a entrar.</p>
<p class="grito">Cruza los 19 niveles. Coge cada llave. Haz que el Shogun baje a pelear.</p>""", "texto")

pag(cab("EL RONIN") + '<div class="negro panel hero">' + img("r_anda", "nv") + img("r_pie", "nv g") + img("r_trepa", "nv") + '</div>' + """
<h2>El Roningasa <span>«el del sombrero de paja»</span></h2>
<p>Es rápido, trepa bien y nunca se queda sin estrellas. Puede tener hasta cuatro en el aire a la vez. Un solo golpe le cuesta una vida.</p>
<h2>Lo que ves en pantalla</h2>""" + img("pantalla", "pant", "Pantalla de juego") + """
<dl class="marc"><dt>PTS</dt><dd>Los puntos que llevas en esta partida.</dd>
<dt>MON</dt><dd>Las monedas. Al llegar a 50 ganas una vida y la cuenta vuelve a cero.</dd>
<dt>VID</dt><dd>Empiezas con tres vidas. Si pierdes una, vuelves al principio del nivel.</dd>
<dt>NIV</dt><dd>El nivel, del 1 al 19. El 20 es el Shogun.</dd>
<dt>LLAVE</dt><dd>Sale en rojo, a la derecha, cuando ya la tienes: ve a la puerta.</dd>
<dt>Barra roja</dt><dd>En el combate final, la vida del Shogun: diez golpes.</dd></dl>""")

MOV = [("m_escalera", "Subir y bajar", "Ponte en la escalera: arriba para subir, abajo para bajar."),
 ("m_cuerda", "Colgarse", "Salta debajo de una cuerda y te agarras. Avanza a los lados y suéltate con abajo."),
 ("m_salto", "Saltar", "En el aire, ni los guardias ni sus estrellas te hacen daño."),
 ("m_agacha", "Agacharse", "Con abajo te tumbas y las estrellas enemigas pasan por encima."),
 ("m_disparo", "Lanzar estrellas", "Con el disparo, hacia donde miras. Solo de pie o andando."),
 ("m_rocas", "Trepar por las rocas", "Mira hacia la roca y pulsa arriba: subes de una en una.")]
pag(cab("MOVIMIENTOS", "Seis cosas que un ronin debe saber hacer.") + '<div class="mov">' + "".join('<article>%s<h3>%s</h3><p>%s</p></article>' % (img(a), b, c) for a, b, c in MOV) + "</div>")

COS = [("llave", "La llave", "Hay una por nivel, y suele estar en el rincón más incómodo. Sin ella la puerta no se abre."),
 ("puerta", "La puerta EXIT", "Siempre está en el piso más alto. Con la cerradura a la vista está cerrada; si ves el hueco vacío, abierta. Cruzarla vale 500 puntos."),
 ("moneda", "Las monedas", "Valen 100 puntos cada una. Hay 218 en todo el juego."),
 ("escalera", "Las escaleras", "El camino seguro. Los guardias pasan por delante, pero no las suben."),
 ("cuerda", "Las cuerdas", "Cruzan huecos y pinchos. Las necesitarás desde el nivel 3."),
 ("roca", "Las rocas", "Hacen de escalones, y también de muro: detienen las estrellas."),
 ("columna", "Las columnas", "No se pueden cruzar. Úsalas para cubrirte."),
 ("pinchos", "Los pinchos", "Aparecen en el nivel 7. Matan al tocarlos, aunque vayas saltando.")]
pag(cab("LO QUE ENCONTRARAS") + '<div class="cos">' + "".join('<article><div class="negro">%s</div><div><h3>%s</h3><p>%s</p></div></article>' % (img(a), b, c) for a, b, c in COS) + "</div><p><b>¿Y los huecos?</b> Caer de un piso a otro no hace daño. Caer por un hueco del suelo más bajo, sí: es un foso.</p>")

GUA = [("aka", "Aka", "rojo", "El veterano. Suele ser el primero que se te cruza abajo."), ("murasaki", "Murasaki", "púrpura", "Fue compañero tuyo. Ahora finge que no te conoce."),
 ("midori", "Midori", "verde", "Paciente y callado. Va y viene toda la noche."), ("ki", "Ki", "amarillo", "El más joven. Tira primero y piensa después.")]
pag(cab("LOS GUARDIAS", "Cuatro nombres y una orden: que no pase nadie. Aquí todos visten de rojo.") + '<div class="gua">' + "".join('<article><div class="negro">%s</div><h2>%s <span>«%s»</span></h2><p>%s</p></article>' % (img(a), b, c, t) for a, b, c, t in GUA) + """</div>
<h2>Cómo pelean</h2>
<ul><li>Patrullan su piso y se dan la vuelta en los bordes.</li><li>Si estás a su altura y no hay nada en medio, te lanzan una estrella.</li><li>Tocarlos también cuesta una vida, salvo que vayas por el aire.</li><li>Caen de un solo impacto y valen 200 puntos.</li><li>Los que derribas no vuelven a aparecer en ese nivel, aunque pierdas una vida.</li></ul>""")

NIV = ["La Puerta de Abajo", "Los Suelos Rotos", "Las Columnas", "El Foso", "La Torre Partida", "El Gran Abismo", "Los Primeros Pinchos", "El Patio de Armas",
 "La Cantera Helada", "El Bosque de Bambú", "El Jardín de Glicinas", "El Lago Profundo", "El Paso Nevado", "Las Arenas de Oro", "El Pantano", "El Palacio de Seda", "La Forja", "Las Cascadas", "La Antesala"]
def niveles(a, b): return "".join('<figure>%s<figcaption><b>%d</b> %s</figcaption></figure>' % (img("nivel%d" % i, "", "Nivel %d" % i), i, NIV[i - 1]) for i in range(a, b + 1))
pag(cab("NIVELES 1 A 8", "La parte baja de la fortaleza: escaleras, columnas y huecos.") + '<div class="niv dosc">' + niveles(1, 8) + "</div>")
pag(cab("NIVELES 9 A 19", "Se acaba lo fácil: rocas, cuerdas y pinchos.") + '<div class="niv tres">' + niveles(9, 19) + "</div><p>Los pinchos no se saltan: agárrate a la cuerda que pasa por encima. En los niveles 17 y 19 vuelven las escaleras.</p>")

FAS = [("fase1", "s1", "1. Las ondas", "Alterna dos disparos. El bajo, pegado al suelo, se salta. El alto pasa sobre tu sombrero: no saltes."),
 ("fase2", "s2", "2. Sin descanso", "Es más rápido, mezcla los disparos y a veces lanza dos seguidos, uno bajo y otro alto."),
 ("fase3", "s3", "3. La embestida", "Parpadea y embiste hacia donde estabas. Apártate: si falla, se marea. Solo entonces puedes herirle.")]
pag(cab("EL SHOGUN", "Detrás de la puerta 19 no hay más puertas. Solo él.") + '<div class="sho">' + "".join('<article><div class="negro panel">%s%s</div><h2>%s</h2><p>%s</p></article>' % (img(b, "sp"), img(a, "ft"), c, d) for a, b, c, d in FAS) + '</div><p class="dat">Aguanta 10 golpes · 300 puntos cada uno · 5 000 más al derrotarlo</p>', "shop")

T = lambda *k: "".join("<kbd>%s</kbd>" % x for x in k)
pag(cab("CONTROLES", "En el Alice de verdad la A y la Q están cambiadas de sitio.") + '<table class="ctl cua"><tr><th>Acción</th><th>MiSTer</th><th>Alice 4K</th><th>Mando</th></tr>' + "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % x for x in [
 ("Izquierda y derecha", T("O") + T("P"), T("O") + T("P"), "A los lados"), ("Saltar, trepar y subir", T("Q"), T("A"), "Arriba"), ("Agacharse, bajar y soltarse", T("A"), T("Q"), "Abajo"),
 ("Lanzar una estrella", T("ESPACIO"), T("ESPACIO"), "Botón"), ("Música sí o no", T("M"), T("M"), ""), ("Empezar y volver al menú", T("ESPACIO"), T("ESPACIO"), "Botón")]) + """</table>
<p>El mando es para la MiSTer. En el Alice con la placa MCX128 se juega con el teclado. Las flechas no sirven. Para dejar la partida a medias, pulsa Reset.</p>
<h2>El menú</h2>""" + img("menu1", "men", "Menú del juego") + """
<p>No hay nada que elegir: están las teclas, por si pierdes este manual. ESPACIO, y a la fortaleza.</p>""", "texto apre")

pag(cab("COMO EMPEZAR") + """
<h2>En la MiSTer, con el núcleo AliceMC10</h2>
<ol><li>Copia <code>ronin_mister_v4.c10</code> a la carpeta de juegos del núcleo.</li><li>En el menú del núcleo, pon <b>16k expansion</b> en <b>On</b> y elige <b>Reset and close OSD</b>.</li><li>Elige <b>Tape Load</b> y el archivo.</li>
<li>Escribe <code>CLOADM</code> y pulsa Intro. Con la M: <code>CLOAD</code> a secas no vale.</li><li>En el menú, <b>Tape Play/Pause</b>. Tarda alrededor de un minuto.</li><li>Cuando salga OK, escribe <code>EXEC</code> y pulsa Intro.</li></ol>
<p>Para repetir la carga, elige antes <b>Tape Rewind</b>.</p>
<h2>En un Alice 4K de verdad</h2>
<p>Hace falta una ampliación de memoria. Sirve la placa <b>MCX128</b>.</p>
<ol><li>Une la salida de auriculares del ordenador o del móvil con el cable de casete del Alice. Volumen alto y sin ecualizador.</li><li>Enciende el Alice. Si sale un menú, elige 0, MicroColor BASIC.</li>
<li>Escribe <code>CLOADM</code>, pulsa ENTER y reproduce <code>ronin_alice4k.wav</code>.</li><li>Cuando salga OK, escribe <code>EXEC</code> y pulsa ENTER.</li></ol>
<p>Si da IO ERROR, cambia el volumen y repite. En el Alice 32 y el Alice 90 no funciona, porque llevan otro chip de vídeo.</p>
<p><b>¿EXEC no arranca el juego?</b> Prueba con <code>EXEC 20480</code>.</p>""", "texto apre")

pag(cab("MUSICA Y SONIDO", "Un altavoz, una voz y dos melodías.") + """
<p>El Alice no tiene chip de sonido. Solo tiene un altavoz que el programa empuja y suelta a mano, cientos de veces por segundo, mientras mueve todo lo demás. Por eso las notas tiemblan un poco.</p>
<table class="mus"><tr><th>Tema</th><th>Cuándo suena</th></tr><tr><td>La melodía lenta</td><td>El menú</td></tr><tr><td>La melodía rápida</td><td>Los 19 niveles y el combate final</td></tr></table>
<p>Las dos son de esta versión, en una escala japonesa. ¿Prefieres jugar sin música? Pulsa <b>M</b> en cualquier momento. Los efectos siguen sonando.</p>
<h2>Los efectos</h2>
<p>Hay diez: estrellas, saltos, monedas, la llave, los guardias que caen... Como solo hay una voz, la música se calla un instante para dejarlos sonar.</p>
<p><b>Escucha al Shogun.</b> En su última fase suena un aviso justo antes de embestir.</p>""", "texto")

pag(cab("CONSEJOS") + """
<ul><li>Antes de moverte, busca la llave y piensa el camino de vuelta a la puerta.</li><li>Lanza la estrella desde lejos: las tuyas van el doble de rápido que las suyas.</li><li>¿Viene una estrella? Agáchate o salta. Agachado puedes esperar todo lo que quieras.</li><li>Las monedas cogidas y la llave se conservan aunque pierdas una vida en el nivel.</li><li>Con el Shogun pasa lo mismo: si caes, su barra de vida se queda como estaba.</li><li>En la última fase, aléjate del Shogun en cuanto parpadee: ya ha elegido dónde va a embestir.</li></ul>
<h2>La puntuación</h2>
<table class="pun"><tr><td>Moneda</td><td>100</td></tr><tr><td>Guardia</td><td>200</td></tr><tr><td>Cruzar una puerta</td><td>500</td></tr><tr><td>Golpe al Shogun</td><td>300</td></tr><tr><td>Derrotar al Shogun</td><td>5 000</td></tr><tr><td><b>La partida perfecta</b></td><td><b>57 900</b></td></tr></table>
""" + img("victoria", "pel", "Pantalla de victoria"), "texto")

pag(cab("HECHO CON CLAUDE CODE") + """
<p class="entra">Un juego nuevo para un ordenador de 1983.</p>
<p>El autor puso la idea, tomó las decisiones y lo probó en el QL y en la MiSTer. <b>Claude Code</b>, el asistente de programación de Anthropic, lo convirtió en código, dibujos, música y pruebas conversando en español.</p>
<h2>Cómo está hecho</h2>
<ol class="cam"><li><b>Del QL al Alice.</b> El juego nació en el Sinclair QL. Los 19 niveles, el Shogun y las reglas son los mismos.</li>
<li><b>El juego.</b> Unas 2 700 líneas de ensamblador del 6803. Ocupa 9 KB.</li>
<li><b>Los colores.</b> Hay cuatro, y no se pueden elegir: verde, amarillo, azul y rojo. El margen verde lo pone el chip de vídeo.</li>
<li><b>El movimiento.</b> El Alice no tiene sprites. Cada escena se prepara aparte y a la pantalla solo va lo que cambia, 25 veces por segundo.</li>
<li><b>La memoria.</b> Todo cabe en 16 KB, contando la pantalla. Quedan unos 100 bytes libres.</li>
<li><b>Las pruebas.</b> El programa jugó solo miles de pasos en un simulador, comparados uno a uno con las reglas del QL. Las fotos de este manual son la pantalla que dejó.</li></ol>
<p>Tiene un hermano: <i>Alas de Ronin</i>, el juego de naves, también para Alice.</p>
<p class="cred">El Roningasa Ronin · Alice · 2026</p>""", "texto")

CSS = """
@font-face{font-family:B;src:url(../../naves/manual/letra/barlow-latin-400-normal.woff2)}@font-face{font-family:B;font-style:italic;src:url(../../naves/manual/letra/barlow-latin-400-italic.woff2)}@font-face{font-family:B;font-weight:600;src:url(../../naves/manual/letra/barlow-latin-600-normal.woff2)}
@font-face{font-family:C;font-weight:600;src:url(../../naves/manual/letra/barlow-condensed-latin-600-normal.woff2)}@font-face{font-family:C;font-weight:700;src:url(../../naves/manual/letra/barlow-condensed-latin-700-normal.woff2)}
@page{size:148mm 210mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font:9.6pt/1.42 B;color:#15151c;font-variant-numeric:tabular-nums}b{font-weight:600}
section{width:148mm;height:210mm;padding:13mm 13mm 14mm;position:relative;overflow:hidden;break-after:page;background:#fff}section:last-child{break-after:auto}
.negro{background:#0000c0;color:#fff}img{display:block;image-rendering:pixelated;width:100%}
header{background:#0000c0;margin:-13mm -13mm 6mm;padding:9mm 13mm 6mm;color:#fff;border-bottom:1.2mm solid #00c000}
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
kbd{font:700 10pt/1 C;display:inline-block;background:#0000c0;color:#fff;border-radius:.8mm;padding:1.3mm 2.2mm;margin-right:1.4mm}ol kbd{padding:.7mm 1.4mm;margin:0;font-size:9pt}
table{width:100%;border-collapse:collapse;margin-bottom:3.5mm}td,th{text-align:left;padding:1.7mm 3mm 1.7mm 0;border-bottom:.25mm solid #bbb;vertical-align:middle}.ctl td:first-child{width:34mm}th{font:700 10pt C}.dif td:first-child{font:700 11pt C;width:22mm}.dif td:nth-child(2){width:18mm}
ol,ul{padding-left:5mm;margin-bottom:3mm}li{margin-bottom:1.5mm}.nota{margin-top:3mm}.cam li{margin-bottom:1.3mm;line-height:1.36}.cred{font:700 11pt C;margin-top:4mm;color:#c00000}
.texto{font-size:10.4pt}.texto li{margin-bottom:2mm}
.mirada{margin:-6mm -13mm 6mm}.pant{width:62mm;margin:2mm auto 4mm}.hero{height:38mm}
.jef{gap:3.2mm}.jef .panel{height:27.5mm;grid-template-columns:1fr 36.6mm}.jef .ft{width:36.6mm}.jef .sp{width:36mm}.jef h2{margin-top:1.4mm}
.fas{grid-template-columns:1fr;gap:3.4mm}.fas article{display:grid;grid-template-columns:44mm 1fr;column-gap:6mm;grid-template-rows:auto 1fr}.fas img{grid-row:1/3}.fas h3{font-size:13pt;margin-top:5mm}.fas p{font-size:10.4pt}.nod{padding:4mm 20mm}
.tx p+p{margin-top:1.6mm}.dos{display:grid;grid-template-columns:1fr 44mm;gap:5mm;align-items:center;margin-bottom:3mm}.dos table{margin:0}.dos td:first-child{width:25mm}.dos td{line-height:1.25}.pel{width:58mm;margin:4mm auto 0}
.mov{display:grid;grid-template-columns:50mm 50mm;justify-content:space-between;gap:3.4mm 0}.mov h3{margin-top:1.8mm;font-size:12.5pt}.mov p{line-height:1.32}
.cos{display:grid;gap:3mm;margin-bottom:4mm}.cos article{display:grid;grid-template-columns:24mm 1fr;gap:5mm;align-items:center}.cos .negro{height:16mm;display:flex;align-items:center;justify-content:center}.cos img{width:auto;max-width:18mm;height:11mm;object-fit:contain}.cos h3{font-size:12.5pt}.cos p{line-height:1.32}
.gua{display:grid;grid-template-columns:1fr 1fr;gap:3mm 6mm}.gua .negro{height:29mm;display:flex;align-items:center;justify-content:center}.gua img{width:20mm}.gua h2{margin:1.8mm 0 .6mm}.gua p{line-height:1.32}
.niv{display:grid}.niv figcaption{font:600 10.5pt/1.2 C;margin-top:1mm}.niv figcaption b{color:#c00000;font-weight:700}.dosc{grid-template-columns:53mm 53mm;justify-content:space-between;gap:3.4mm 0}.tres{grid-template-columns:repeat(3,1fr);gap:4mm;margin-bottom:4mm}.tres figcaption{font-size:9.6pt}
.sho{display:grid;gap:3.4mm}.sho .panel{display:grid;grid-template-columns:1fr 42mm;align-items:center}.sho .sp{width:20.5mm;justify-self:center}.sho .ft{width:42mm}.sho h2{margin:1.6mm 0 .6mm}.sho p{line-height:1.32}.shop>.dat{margin-top:3mm}
code{font:600 10.4pt B}.pun td{padding:1.1mm 0}.pun td:last-child{text-align:right}.ctl td{padding:1.2mm 3mm 1.2mm 0}.pel{width:46mm;margin-top:3mm}.hero .nv{height:auto}.hero .nv.g{margin-top:0;width:25mm}.pant{width:56mm}.mirada{margin-bottom:5mm}
.portada{gap:13mm}.nv{width:26mm}.hero .nv.g{width:36mm}.pant{width:92mm}.pel{width:70mm;margin-top:2mm}.sho{gap:2.4mm!important}.shop>.dat{margin-top:2mm!important}.men{width:104mm;margin:0 auto 4mm}.tri td:first-child{width:46mm}.tri td:nth-child(2){width:26mm}.mus td{padding:1.3mm 0}.mus td:first-child{width:52mm;font-weight:600}
.gua img{width:27mm}.sho .panel{grid-template-columns:1fr 54mm}.sho .ft{width:54mm}.sho .sp{width:25mm}.sho h2{margin:1.4mm 0 .5mm}.cos img{image-rendering:pixelated;max-width:22mm}.pant{width:72mm}.men{width:92mm}.sho .panel{grid-template-columns:1fr 41mm}.sho .ft{width:41mm}.sho .sp{width:18.5mm}.mov{gap:2.6mm 0}.mov img{width:46mm}.pel{width:52mm}.dosc{grid-template-columns:50mm 50mm}.marc{row-gap:1.2mm}
.cua td,.cua th{padding-right:2mm}.cua td:first-child{width:40mm}.cua kbd{padding:1.2mm 1.7mm;margin-right:1mm}code{letter-spacing:.06em}.joy td{padding:1.2mm 0}.joy td:first-child{width:34mm;font-weight:600}
.pant{width:84mm!important;margin-bottom:3mm}.men{width:112mm!important}.dosc{grid-template-columns:58mm 58mm!important}.sho .panel{grid-template-columns:1fr 48mm!important;height:31mm;overflow:hidden}.sho .ft{width:48mm!important;height:31mm}.sho .sp{width:16mm!important}.apre{line-height:1.33}.apre .ctl td{padding-top:1mm;padding-bottom:1mm}.apre li{margin-bottom:1.2mm}.apre h2{margin-top:3.4mm}.apre .mus td{padding:1mm 0}
.pant{width:58mm!important}.men{width:86mm!important}.dosc{gap:2.4mm 0;grid-template-columns:37mm 37mm!important;justify-content:space-evenly}.pel{width:40mm!important}.sho .panel{height:33mm;grid-template-columns:1fr 35.2mm!important}.sho .ft{width:35.2mm!important;height:33mm}.sho .sp{width:15mm!important}.tres{justify-items:center;gap:3mm}.tres img{width:36mm}
.portada .port{width:100%}.pant{width:64mm!important}.men{width:70mm!important}.dosc{gap:2.6mm 0;grid-template-columns:47mm 47mm!important;justify-content:space-evenly}.sho .panel{height:33mm;grid-template-columns:1fr 44mm!important}.sho .ft{width:44mm!important;height:33mm}.sho .sp{width:18mm!important}.tres img{width:auto;height:auto;max-width:100%}.tres{gap:3mm 4mm}
.pel{width:48mm!important}.mov img{width:48mm}.gua img{width:20mm}.nv{width:22mm}.hero .nv.g{width:27mm}.mirada{height:52mm;overflow:hidden}.cos .negro{height:16mm}
"""
h = '<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>El Roningasa Ronin (Alice) - Manual</title><style>%s</style>%s</html>' % (CSS, "".join(paginas))
f = os.path.join(AQ, "_manual.html"); open(f, "w").write(h); sal = os.path.join(AQ, "el_roningasa_ronin_alice_manual.pdf")
subprocess.run([CR, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + sal, "file://" + f], check=True, stderr=subprocess.DEVNULL, timeout=60)
os.remove(f); print(sal, os.path.getsize(sal), "bytes")
