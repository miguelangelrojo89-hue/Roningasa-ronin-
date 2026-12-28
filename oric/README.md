# El Roningasa Ronin para Oric

El juego del QL, rehecho para el Oric-1 de 48 K y el Oric Atmos: los 19 niveles y el Shogun con sus tres fases, con música a tres canales durante la partida.

El [manual en PDF](manual/el_roningasa_ronin_oric_manual.pdf) cuenta la historia, los movimientos, los niveles, el Shogun y la música.

![Capturas](capturas.png)

Las capturas son las pantallas del juego dibujadas en un PC con sus mismos datos y su misma lógica, no fotos de un Oric.

## Cargar

Con la cinta `roningasa_ronin_oric.tap`:

```
CLOAD""
```

Arranca solo. A velocidad de cinta tarda unos tres minutos y medio (es un cálculo por el tamaño). En el Oric-1 de 16 K no cabe.

## Controles

| | Cursores | Letras | Joystick |
|---|---|---|---|
| Moverse | ← → | O y P | A los lados |
| Saltar, subir | ↑ | Q | Arriba |
| Agacharse, bajar | ↓ | A | Abajo |
| Lanzar estrella | Espacio | Espacio | Disparo |

**M** pone o quita la música, **ESC** (mantenido) vuelve al menú y **RETURN** o el disparo empiezan otra partida. El joystick se elige en el menú: PASE (o Altai) o IJK. El teclado funciona siempre.

## Cómo está hecho

- La lógica es la del QL, paso a paso. Se dibuja 25 veces por segundo.
- Una casilla es una columna del Oric: 6 puntos por 12 líneas.
- El Oric solo cambia de color gastando una columna. Aquí cada línea lleva su cambio de tinta a la izquierda del nivel: los sombreros salen amarillos y los cuerpos de otro color sin gastar nada más. Los ladrillos usan los colores invertidos, y por eso son de un tercer color.
- La armadura del Shogun cambia de color en cada fase cambiando solo la tinta de sus líneas.
- El Oric no tiene sprites. Se rehacen aparte las casillas que cambian, con fondo y personajes, y se copian ya terminadas, para que no parpadee.
- El menú se convierte línea a línea, buscando el reparto de colores que más se parece al dibujo.
- La música y los efectos son los del Amstrad CPC: los dos llevan el mismo chip a la misma velocidad.
- Al arrancar deja de usar la ROM. Quedan unos 450 bytes libres.

## Estado

**Todavía no se ha probado en un emulador de Oric ni en un Oric real.** Lo que sí se ha comprobado:

- La lógica contra la del QL, con teclas al azar: idéntica en los 19 niveles y en el jefe, con varias victorias. Para recorrerlo todo, la prueba da vidas y lleva al ronin hasta la puerta.
- El programa del 6502 en `sim65`, el simulador de procesador de cc65, contra el mismo juego compilado para PC: mismas pantallas y mismo estado en los 20 niveles.
- Los ocho temas y los 18 efectos, contra la partitura, registro a registro.
- La cabecera de la cinta, y que el programa que lleva arranca y llega al menú.

`sim65` solo imita el procesador. Quedan por ver la carga desde la ROM, el teclado, los joysticks, la imagen y cómo suena.

## Construirlo

Hacen falta Python 3 con Pillow y numpy, y cc65 (`apt install cc65`).

```bash
cd oric/src && python3 -B build.py ../salida
```

Las pruebas están en `oric/pruebas` y usan además `gcc`.
