# El Roningasa Ronin para ZX Spectrum

El juego del QL, rehecho para el Spectrum de 48 K: los 19 niveles y el Shogun con sus tres fases. En un 128, además, suena por el chip AY.

![Capturas](capturas.png)

El [manual en PDF](manual/el_roningasa_ronin_zx_manual.pdf) cuenta la historia, los movimientos, los niveles, el Shogun y la música.

## Cargar

En un 48 K, escribe `LOAD ""` y pon la cinta `roningasa_ronin_zx.tap`. En un 128, +2 o +3, elige **Tape Loader** (o **Loader**). Si entras en «48 BASIC» también funciona, pero solo con el altavoz.

Tarda unos cuatro minutos a velocidad de cinta. El último bloque es la música del AY: solo lo lee el 128. En un 48 K, para la cinta cuando salga el menú.

## Controles

| | |
|---|---|
| Moverse | O y P |
| Saltar, subir | Q |
| Agacharse, bajar | A |
| Lanzar estrella | Espacio |
| Música sí o no | M |
| Volver al menú | BREAK (Caps Shift + Espacio), mantenido |
| Otra partida | Enter o disparo |

En el menú se elige el joystick: Kempston, Sinclair (6 7 8 9 0) o cursores (5 6 7 8 0). El teclado funciona siempre.

## Sonido

- **48 K:** el altavoz toca dos voces, la melodía y el bajo de cada tema, y los efectos. Durante la partida suena en el tiempo que deja libre el dibujo, así que se oye más entrecortado que en el menú.
- **128 K:** los ocho temas y los 18 efectos de la versión de Amstrad, a tres canales.

## Cómo está hecho

- La lógica es la del QL, paso a paso. Se dibuja 25 veces por segundo.
- Cada tres filas de casillas ocupan 32 líneas (12 + 12 + 8). Así los suelos casan con los cuadros de color y casi no se mezclan los colores.
- Todo se compone en una pantalla de trabajo y se copia solo lo que cambia, para que no parpadee.
- El programa ocupa 48 K casi justos: quedan unos 200 bytes.

## Estado

La cinta completa **todavía no se ha cargado** ni en un Spectrum real ni en un emulador. Lo que sí está probado, con un simulador de Z80 y una copia en PC:

- La lógica contra la del QL, con teclas al azar: idénticas en los 19 niveles y en el jefe, con varias victorias. Para recorrerlo todo, la prueba da vidas y lleva al ronin hasta la puerta; no es una partida normal.
- La misma partida en Z80 y en PC en los niveles 1, 3, 5, 9, 12, 16 y el final: las pantallas salen iguales, punto por punto.
- El arranque en un 48 K, el sonido del altavoz, los registros del AY y el formato de la cinta.

Sin probar: la detección del 128 y la carga de su bloque de música, el teclado y los joysticks, y cómo suena de verdad el altavoz.

Según el simulador, casi todos los fotogramas caben en su tiempo. En los niveles más llenos alguno se pasa, y el juego lo compensa para no ir más lento.

## Construirlo

Hacen falta Python 3 con Pillow y numpy, y SDCC 4.2 (`apt install sdcc`).

```bash
cd zx/src && python3 -B build.py ../roningasa_ronin_zx.tap
```

Las pruebas están en `zx/pruebas` y usan además `sdcc-ucsim` y `gcc`.
