# El Roningasa Ronin para el Matra Alice 32 (prueba)

Una prueba jugable para el Alice 32 **sin ampliar**, con sus 8 K: los once primeros niveles, con los guardias, las estrellas, las cuerdas, las rocas, la llave y la puerta, y una música de una voz por el altavoz.

![Capturas](capturas.png)

Las capturas están dibujadas en un PC con lo que el programa manda al chip de vídeo; no son fotos de un Alice. Las letras del Alice de verdad son las de su chip y salen algo distintas.

**No se ha probado todavía en un emulador del Alice ni en uno de verdad.**

## Cargar

Con `ronin_alice32.k7` en un emulador (DCAlice), `ronin_alice32.c10` si pide ese formato (MAME), o con `ronin_alice32.wav` por la entrada de casete:

```
CLOADM
```

y al terminar:

```
EXEC 13312
```

La cinta tarda unos 45 segundos. Para salir del juego hay que apagar o pulsar RESET.

Es solo para el Alice 32. En el Alice de 4 K, y en el [núcleo de MiSTer](https://github.com/MiSTer-devel/AliceMC10_MiSTer), que imita ese modelo, no funciona: llevan otro chip de vídeo (MC6847).

## Controles

| | Letras | Flechas | Palanca |
|---|---|---|---|
| Moverse | O y P | ← → | A los lados |
| Saltar, subir | A | ↑ | Arriba |
| Agacharse, bajar | Q | ↓ | Abajo |
| Lanzar estrella | Espacio | Espacio | Disparo |

El teclado del Alice es AZERTY: la A está arriba y la Q debajo, en el sitio que tienen al revés en el QL. **M** pone o quita la música.

## Cómo está hecho

- Ensamblador del 6803, 6,6 K en total. Las reglas son las del QL, paso a paso; se dibuja 25 veces por segundo.
- Cada casilla es un carácter de 8 × 10 puntos redefinido en el chip de vídeo (EF9345), que tiene su propia memoria.
- No hay sprites: los personajes se componen con el fondo que tienen debajo en caracteres que no se están viendo, y luego se cambian de golpe, para que no parpadeen. Cada carácter lleva una sola tinta, así que lo que roza un guardia toma su color un momento.
- El mapa del nivel ocupa la memoria que usa el BASIC para sus variables.
- La música la lleva la interrupción del reloj, cambiando el altavoz de lado.
- Los 19 niveles están comprimidos en 2160 octetos, pero de una vez solo caben once. Para meter los demás y el Shogun habría que cargar en dos partes y guardar datos en la memoria libre del chip de vídeo.

## Construir y probar

Hace falta `crasm` (está en Debian y Ubuntu) y Pillow:

```
python3 alice/src/build.py
```

`pruebas/prueba.py` ejecuta el código en el simulador de procesador de GDB (`sim/m68hc11`: el 6811 entiende las instrucciones del 6803) y compara cada paso con las reglas del PC en los 19 niveles. `pruebas/ver.py` dibuja la pantalla y repasa el fondo, y `pruebas/cinta.py` relee el `.wav`.
