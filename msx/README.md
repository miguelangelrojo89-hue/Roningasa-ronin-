# El Roningasa Ronin para MSX

El juego del QL, rehecho para MSX: los 19 niveles y el Shogun con sus tres fases, con música durante la partida. Es un cartucho de 32 K y vale cualquier MSX con 16 K de RAM: MSX, MSX2 y MSX2+.

![Capturas](capturas.png)

El [manual en PDF](manual/el_roningasa_ronin_msx_manual.pdf) cuenta la historia, los movimientos, los niveles, el Shogun y la música.

## Cargar

Es un cartucho normal, sin mapper: pon `roningasa_ronin_msx.rom` en la ranura 1 del emulador o en un cartucho flash, y enciende. No hay que escribir nada.

## Controles

| | Cursores | Letras | Joystick |
|---|---|---|---|
| Moverse | ← → | O y P | A los lados |
| Saltar, subir | ↑ | Q | Arriba o botón 2 |
| Agacharse, bajar | ↓ | A | Abajo |
| Lanzar estrella | Espacio | Espacio | Botón 1 |

**M** pone o quita la música, **ESC** (mantenido) vuelve al menú y **RETURN** o el disparo empiezan otra partida. Todo funciona a la vez, sin elegir nada, y el joystick vale en cualquiera de los dos puertos.

## Cómo está hecho

- La lógica es la del QL, paso a paso: 50 por segundo también en los MSX de 60 Hz, para que el juego y la música vayan igual de rápido.
- Los personajes son sprites: el ronin lleva cuatro, uno por color, y los guardias dos. Si coinciden más de cuatro en una línea se turnan, así que alguno puede parpadear.
- El fondo usa la pantalla 2, con dos colores por cada línea de ocho puntos. El Shogun se dibuja en el fondo, no con sprites.
- Suenan los ocho temas y los 18 efectos de la versión de Amstrad, a tres canales.
- La música y parte de los dibujos van comprimidos y se descomprimen en la RAM al encender. Queda libre 1 K del cartucho.

## Estado

Probado en el emulador openMSX con la BIOS libre C-BIOS, como MSX a 50 y 60 Hz, MSX2 a 50 Hz y MSX2+ a 60 Hz: arranque, menú, los 19 niveles, el Shogun, la victoria, teclado, joystick y música. Las pruebas saltan de nivel en nivel; no es una partida jugada de principio a fin.

**Todavía no se ha probado en un MSX real** ni con las BIOS originales de los fabricantes.

La lógica se ha comparado además con la del QL, con teclas al azar: idénticas en los 19 niveles y en el jefe, con varias victorias.

## Construirlo

Hacen falta Python 3 con Pillow y numpy, y SDCC 4.2 (`apt install sdcc`).

```bash
cd msx/src && python3 -B build.py ../roningasa_ronin_msx.rom
```

Las pruebas están en `msx/pruebas` y usan además `gcc`, `openmsx`, `cbios`, `xvfb` y `xdotool`.
