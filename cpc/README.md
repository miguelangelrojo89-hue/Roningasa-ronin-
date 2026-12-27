# El Roningasa Ronin para Amstrad CPC 6128

El juego del QL, rehecho en Z80 para el CPC 6128: modo 0 con 16 colores, los 19 niveles, el Shogun con sus tres fases y música durante toda la partida.

![Capturas](capturas.png)

El [manual en PDF](manual/el_roningasa_ronin_cpc_manual.pdf) cuenta la historia, los movimientos, los niveles, el Shogun y la música.

## Cargar

Mete el disco `roningasa_ronin_cpc.dsk` y escribe:

```
RUN"DISC
```

Necesita los 128 K del 6128. Para salir del juego, reinicia el ordenador.

## Controles

| | |
|---|---|
| Moverse | Joystick, cursores u O P |
| Saltar, subir | Arriba o Q |
| Agacharse, bajar | Abajo o A |
| Lanzar estrella | Botón del joystick o espacio |
| M | Música sí o no |
| ESC (mantenido) | Volver al menú |
| ENTER | Otra partida |

## Sonido

El chip AY usa sus tres canales. Hay ocho temas propios en escalas japonesas, distintos de los de Alas de Ronin: menú, cuatro para los niveles, el Shogun, la victoria y el fin de partida. Por encima suenan 18 efectos, según su importancia.

## Diferencias con el QL

Las reglas son las mismas, paso a paso. Cambia el dibujo: las casillas son de 6 × 11 puntos, y los personajes se deslizan entre ellas en vez de ir a saltos.

## Estado

El disco completo **todavía no se ha arrancado** ni en un CPC real ni en un emulador. Lo que sí está probado, con un simulador de Z80 y una copia en PC:

- La lógica del CPC contra la del QL, con teclas al azar: idénticas en los 19 niveles y en el jefe, con varias victorias sobre el Shogun. Para recorrerlo todo, la prueba da vidas y lleva al ronin hasta la puerta; no es una partida normal de principio a fin.
- La misma partida en Z80 y en PC, sin diferencias, empezando en los niveles 1, 7, 13 y el final.
- Todas las rutinas de dibujo, las pantallas, la música, los efectos, la interrupción y el arranque que coloca el programa en memoria.

Según el simulador, dibuja 25 imágenes por segundo casi siempre. Alguna suelta tarda un poco más cuando hay muchos ninjas y balas, y el juego lo compensa para no ir más lento.

## Construirlo

Hacen falta Python 3 con Pillow y numpy, y SDCC 4.2 (`apt install sdcc`).

```bash
cd cpc/src && python3 -B build.py ../roningasa_ronin_cpc.dsk
```

Las pruebas están en `cpc/pruebas` y usan además `sdcc-ucsim` y `gcc`.
