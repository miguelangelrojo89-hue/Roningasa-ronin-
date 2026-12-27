# El Roningasa Ronin para Commodore 64

El juego del QL, rehecho para el C64: los 19 niveles y el Shogun con sus tres fases, con música durante la partida y el SID trabajando a fondo. Vale cualquier C64 o C128 en modo 64, PAL o NTSC.

![Capturas](capturas.png)

El [manual en PDF](manual/el_roningasa_ronin_c64_manual.pdf) cuenta la historia, los movimientos, los niveles, el Shogun y la música.

Las capturas son las pantallas del juego dibujadas en un PC con sus mismos datos y su misma lógica, no fotos de un C64.

## Cargar

Con el disco `roningasa_ronin_c64.d64`:

```
LOAD"*",8,1
RUN
```

El `.prg` suelto es el mismo programa, para emuladores y cartuchos tipo SD2IEC o Ultimate.

## Controles

| | Cursores | Letras | Joystick |
|---|---|---|---|
| Moverse | ← → | O y P | A los lados |
| Saltar, subir | ↑ | Q | Arriba |
| Agacharse, bajar | ↓ | A | Abajo |
| Lanzar estrella | Espacio | Espacio | Disparo |

**M** pone o quita la música, **RUN/STOP** (mantenido) vuelve al menú y **RETURN** o el disparo empiezan otra partida. Todo funciona a la vez, y el joystick vale en cualquiera de los dos puertos.

## El SID

- Ocho temas a tres voces, más largos que en las otras versiones: cada segunda vuelta cambia de timbres.
- Anchura de pulso en movimiento, filtro con barridos, sincronía y modulación en anillo, vibrato, notas ligadas y acordes hechos con arpegios rápidos.
- Cada instrumento es una tabla de ondas, así que una misma voz hace bajo y percusión a la vez.
- Detecta si el chip es 6581 u 8580 y usa una curva de filtro para cada uno. En el 6581 suena además una batería digitalizada de 4 bits.
- Los efectos toman prestada una voz según su prioridad. Casi todos eligen la que menos se note en ese momento, y al acabar la nota que había debajo sigue por donde iba.

## Cómo está hecho

- La lógica es la del QL, paso a paso. En los C64 NTSC se salta uno de cada seis fotogramas, para que el juego y la música vayan a la misma velocidad.
- Los personajes son sprites: el ronin lleva tres, los guardias dos y el Shogun hasta cinco. Los tres del ronin son fijos y los otros cinco se reutilizan a distintas alturas. Si coinciden demasiados en una franja, alguno deja de verse un instante.
- El fondo es un mapa de bits multicolor, y el marcador usa alta resolución.
- El programa va comprimido y se descomprime solo al arrancar.

## Estado

**Todavía no se ha probado en un emulador de C64 ni en un C64 real.** Lo que sí se ha comprobado:

- La lógica contra la del QL, con teclas al azar: idéntica en los 19 niveles y en el jefe, con varias victorias.
- El programa del 6502 en `sim65`, el simulador de procesador de cc65, contra el mismo juego compilado para PC: mismas pantallas, mismo estado y mismos sprites en los 20 niveles.
- El reproductor del SID, también con los efectos de una partida encima, la descompresión y el contenido del disco.
- El teclado, con las teclas fantasma de su matriz (O, Q y espacio a la vez hacen aparecer una M que apagaba la música), en las 561 combinaciones de hasta cuatro teclas del juego.

`sim65` solo imita el procesador. Quedan por ver en una máquina completa la imagen del VIC, el sonido del SID, el teclado y el joystick, la detección de PAL o NTSC y los tiempos del haz, que solo están estimados.

## Construirlo

Hacen falta Python 3 con Pillow y numpy, `gcc` y cc65 (`apt install cc65`).

```bash
cd c64/src && python3 -B build.py ../salida
```

Las pruebas están en `c64/pruebas`. `python3 -B sonido.py CARPETA` hace WAV aproximados de los temas con un sintetizador propio.
