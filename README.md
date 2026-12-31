# El Roningasa Ronin

Juego de plataformas para el **Sinclair QL**, al estilo de los ports de 8 bits de *Lode Runner* y *Donkey Kong*.

Eres un ronin errante que cruza 19 niveles llenos de enemigos hasta llegar al combate final contra el Shogun. En cada nivel coges la llave para abrir la puerta EXIT. Las monedas dan puntos y con 50 ganas una vida. Para moverte usas escaleras, cuerdas y rocas, y te defiendes lanzando estrellas ninja.

![Presentación](docs/presentacion_B.png)
![Menú](docs/menu_con_opciones.png)

También hay versión para **Amstrad CPC 6128**, con música durante la partida: está en [`cpc/`](cpc/README.md).

Y otra para **ZX Spectrum** de 48 K, con música del chip AY en los 128: está en [`zx/`](zx/README.md).

Y otra para **MSX**, en un cartucho de 32 K: está en [`msx/`](msx/README.md).

Y otra para **Commodore 64**, con música y efectos hechos a medida para el SID: está en [`c64/`](c64/README.md).

Y otra para **Oric-1** de 48 K y **Oric Atmos**, con música durante la partida: está en [`oric/`](oric/README.md).

Y otra para **Enterprise 128**, con seis paisajes de fondo y sonido estéreo: está en [`enterprise/`](enterprise/README.md).

Hay además una prueba jugable, con once niveles, para el **Matra Alice 32** sin ampliar: está en [`alice/`](alice/README.md).

Y otra para el **Alice de la MiSTer** (Alice de 4 K y Tandy MC-10 con 16 K más), con los 19 niveles y el Shogun: está en [`mc10/`](mc10/README.md).

## Contenido

```
ql/                     Archivos para copiar al disco del QL (listos para jugar)
  boot                  Arranque desde disquete: LRUN flp1_ronin_bas
  boot_ronin            Arranque desde disco duro: LRUN win1_ronin_bas
  ronin_bas             Presentación + menú (SuperBASIC)
  presenta_scr          Imagen de presentación (MODE 8)
  ronin_scr             Imagen de fondo del menú (MODE 8)
  ronin_bin             El juego (código máquina 68000 reubicable), versión 3
  musica_bin            Música de la presentación para la tarjeta QSound

src/juego/              Fuentes del juego
  game.c                Código del juego en C
  start.S               Arranque y autorreubicación (ensamblador 68000)
  levels.py             Definición de los 19 niveles y la arena del jefe
  boss_art.py           Gráficos del Shogun
  gen.py                Genera data.h (sprites, niveles, letras chinas)
  data.h                Datos generados (incluido para poder compilar directamente)
  build.py              Compila y crea ronin.bin con la tabla de reubicaciones
  test*.py, perf.py     Pruebas y medidas de rendimiento

src/graficos/           Herramientas de imagen (Python + Pillow)
  qlscr.py              Formato de pantalla del QL (codificar / decodificar)
  crear_portada_ronin.py  Genera ronin_scr (fondo del menú)
  portada_ronin.py      Genera las presentaciones A y B a partir de la imagen original
  foto_a_scr.py         Conversor general de fotos a SCR (MODE 8 o MODE 4)
  png_a_scr.py          Conversor sencillo PNG -> SCR
  original/             Imagen original de la presentación
  alternativas/         presentaA_scr (versión sin título)

docs/                   Vistas previas
```

## Cómo jugar en un QL

1. Copia todo lo que hay en `ql/` a un disquete (o a un microdrive o un disco duro).
2. `ronin_bas` carga los archivos de `win1_` (línea 130, `dev$="win1_"`). Si usas otra unidad, cámbiala ahí y en el arranque (`boot` para `flp1_`, `boot_ronin` para `win1_`).
3. Arranca el QL con el disco puesto, o escribe `LRUN flp1_ronin_bas`.

Se ve primero la presentación. Si hay una tarjeta QSound suena música hasta que pulses una tecla; si no, dura 10 segundos o hasta que pulses una tecla. Después aparece el menú con Jugar, Instrucciones, Controles y Salir. Si mantienes pulsado ESC durante la partida (unos 0,3 segundos) vuelves al menú.

### Controles

| Tecla   | Acción                         |
|---------|--------------------------------|
| Q       | Saltar                         |
| A       | Agacharse                      |
| O / P   | Izquierda / Derecha            |
| ESPACIO | Lanzar estrella                |
| ESC     | Volver al menú (mantener)      |
| ENTER   | Empezar de nuevo tras perder   |

En el menú se usan las flechas o Q/A, y se elige con ENTER, ESPACIO o las teclas del 1 al 4.

## Compilar el juego

Hace falta el compilador cruzado de 68000 de GNU (en Debian o Ubuntu: `apt install gcc-m68k-linux-gnu`) y Python 3 con Pillow.

```sh
cd src/juego
python3 gen.py        # solo si cambias niveles o gráficos: regenera data.h
python3 build.py      # crea ronin.bin
cp ronin.bin ../../ql/ronin_bin
```

`ronin.bin` lleva al final una tabla de reubicaciones. El código se coloca a sí mismo en la dirección donde se cargó, así que en el QL se arranca así:

```basic
a=RESPR(48000):LBYTES flp1_ronin_bin,a:CALL a
```

El código se modifica al reubicarse. Por eso hay que volver a cargarlo con `LBYTES` antes de cada `CALL`, que es lo que hace `ronin_bas`.

## Regenerar las imágenes

```sh
cd src/graficos
python3 crear_portada_ronin.py                              # -> ronin_scr
python3 portada_ronin.py original/presentacion_original.jpg # -> presentaA_scr y presentaB_scr
python3 foto_a_scr.py foto.jpg salida_scr 8 fs              # conversor general
```

Los scripts usan las fuentes DejaVu y Noto CJK, que vienen en la mayoría de los Linux. En otros sistemas cambia las rutas que hay al principio de cada script.

Las pantallas `_scr` son un volcado tal cual de los 32768 bytes de la memoria de vídeo del QL, en MODE 8 (256×256, 8 colores). Se cargan con `LBYTES fichero,131072`.

## Manual

[`manual/el_roningasa_ronin_manual.pdf`](manual/el_roningasa_ronin_manual.pdf) (A5, 12 páginas). Se genera con `python3 manual/manual.py`, que usa Chromium.

## Alas de Ronin

En [`naves/`](naves/LEEME.md) hay otro juego para el QL: un shooter de naves que reutiliza las letras, los ladrillos y la música del Ronin.
