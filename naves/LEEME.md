# Alas de Ronin

Shooter de naves de scroll vertical para el **Sinclair QL**: seis niveles, una nave grande al final de cada uno y una nave nodriza con tres fases que, al caer, suelta una última nave: el Shogun. Usa las letras, los ladrillos, el truco y la música del Ronin.

![Presentación](docs/naves_pre_scr.png)
![Menú](docs/naves_scr.png)

## Jugar en un QL

Hace falta **memoria ampliada**: el juego reserva 108 000 bytes. En las pruebas emuladas no arrancó con 128 KB y sí con 384 KB y 640 KB.

1. Copia todo lo que hay en `ql/` a un disquete o a un disco duro.
2. Desde disquete arranca solo con `boot`. Desde disco duro: `LRUN win1_boot_naves`.

Con otra unidad, cambia `dev$` en la línea 130 de `naves_bas` y el nombre en `boot`. Con una tarjeta QSound suena música en la presentación hasta que pulses una tecla; sin ella dura 10 segundos.

| Tecla | Acción |
|---|---|
| O / P | Izquierda / derecha |
| Q / A | Arriba / abajo |
| ESPACIO | Disparar (se puede dejar pulsado) |
| ESC | Volver al menú (mantener) |
| ENTER | Otra partida tras perder |

## Compilar

Con `gcc-m68k-linux-gnu`, Python 3 y Pillow:

```sh
cd src
python3 empaqueta.py      # genera la carpeta ql/ completa
```

- `gen.py`: dibujos comunes al prototipo y al QL. `prototipo/`: versión de navegador.
- `src/presentacion/`: ilustración de la presentación (Node, three.js y Playwright). `npm install && npm run ql` genera `naves_pre_scr`.
- `src/naves.c`: lógica. `src/rutinas.S`: ensamblador para mover bloques, máscaras, estrellas y muros. `src/start.S`: arranque y reubicación.
- `src/perfil.py`: ciclos por función (necesita `unicorn`); se detiene si hay un acceso a dirección impar, que colgaría un 68008.
- `src/prueba.py` y `prueba_menu.py`: partida automática y recorrido del menú en el emulador [sQLux](https://github.com/SinclairQL/sQLux) a velocidad de QL.

- `src/prueba_visibles.py`: comprueba que ningún enemigo vivo queda sin dibujar (`python3 prueba_visibles.py 0 1`).
- `sonidos/gen.py`: los 20 efectos; sus números son los que usan las macros `S_...` de `naves.c`.

Las ROM originales del QL no conservan D5 y D7 en la llamada IPC (Minerva sí): cualquier `trap` nuevo debe usar `GUARDA` y `REPON`.

No quites `-mstrict-align -fno-store-merging` de `build.py`: sin ellas GCC puede unir dos bytes en una palabra impar.

## Probador de sonidos

`sonidos/sonidos_bas` es un programa aparte, en SuperBASIC: `LRUN flp1_sonidos_bas`. Tiene 10 disparos (impares) y 10 destrucciones (pares). Los valores están en `sonidos/gen.py`, que genera el listado.

## Reparto del canal de sonido

El QL solo tiene un canal. El láser suena siempre, salvo con los avisos (alarma, rayo, vida, fases). Durante una explosión se le aseguran 80 ms y luego la explosión se vuelve a mandar con la duración que le queda. Las balas enemigas y los impactos solo suenan con el canal libre. Todo está en `son()` y `suena()` de `naves.c`.

## Velocidad

Objetivo: 25 fotogramas por segundo. Medido en sQLux (68008 a 7,5 MHz, con contención de pantalla y 640 KB), incluida la carga de niveles: 22,5 a 24 en los niveles 1 a 6 y unos 20 con la nodriza. No está probado en una máquina real.

## Versión para QL de 128 K (microdrive)

`ql128/` lleva la versión para un QL sin ampliar: `boot`, `naves_pre_scr`, `naves_bin` y `musica_bin` (76 KB, caben en un cartucho).
Se genera con `python3 src/empaqueta128.py` desde el mismo `naves.c` (opción `-DQ128`) y se prueba con `src/prueba128.py`.

- Todo se carga una vez al arrancar; el menú va dentro del juego y durante la partida no se lee el microdrive.
- Los dibujos van comprimidos (`datos128.h`) y se preparan al entrar en cada nivel.
- La memoria del QL original es más lenta: el juego mantiene su velocidad y, si hace falta, pinta menos fotogramas.
- Las órdenes al 8049 acaban con el código de respuesta correcto: si BEEP pide respuesta, un QL real lee teclas fantasma.
- `memoria128.py` (lo llama `empaqueta128.py`) recorre los niveles del juego real y falla si no cabe en lo que reserva el `boot`. Lo último que se carga es el jefe: si falta sitio, sale cortado.
- Reserva 75 600 bytes. La nave y la nodriza se guardan en una sola posición (se mueven de 4 en 4 puntos) y los enemigos en dos. Si no hay sitio, el `boot` dice cuánta memoria hay libre y cuánta hace falta. `OCUPA=9000` en `prueba128.py` imita un QL con menos memoria.
- El juego lleva su propia pila (800 bytes, `start.S`): el BASIC solo deja unos 300 y se estropeaban sus datos.
- Al salir, `RUN` vuelve a jugar: el `boot` busca el juego en la memoria ya reservada y no pide otra.
- Desde el nivel 3 solo hay un tipo de astro por nivel, para que quepa el jefe.
- Diferencias: la mitad de estrellas y partículas, oleadas de cuatro naves como mucho, y en la nodriza las naves pequeñas se mueven de 2 en 2 puntos.

## Música de la presentación

`musica/gen.py` compone seis temas y los pasa a WAV simulando el chip AY; suena el 1, **Órbita**.
`musica/haz.py` lo ensambla con el reproductor `toca.S` y `musica/prueba.py` comprueba que el chip recibe lo mismo que el WAV.

## Manual

`manual/alas_de_ronin_manual.pdf` (A5, 12 páginas). Se genera con `python3 manual/manual.py`, que usa Chromium; las fotos de `manual/img/` son capturas del juego.
