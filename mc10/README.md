# El Roningasa Ronin para el Alice de la MiSTer (Alice de 4 K y Tandy MC-10)

El juego del QL, rehecho para el núcleo [AliceMC10](https://github.com/MiSTer-devel/AliceMC10_MiSTer) de la MiSTer **con la ampliación de 16 K**: los 19 niveles y el combate final con el Shogun, con música de una voz y efectos por el altavoz.

![Capturas](capturas.png)

El [manual en PDF](manual/el_roningasa_ronin_alice_manual.pdf) cuenta la historia, los controles, cómo cargarlo y todos los niveles.

Las capturas están dibujadas en un PC con la memoria de pantalla que deja el programa y los colores del núcleo; no son fotos.

En una MiSTer carga y arranca. Las dos primeras versiones se veían mal allí, siempre en lo que estaba guardado de $8000 en adelante; desde la tercera no se usa esa zona, y allí se ve bien. La cuarta (pone V4 en el menú) añade el Shogun y falta probarla en la máquina. No se ha probado en una máquina de verdad.

## Cargar en la MiSTer

1. Copia `ronin_mister.c10` a la carpeta de juegos del núcleo AliceMC10.
2. En el menú del núcleo, pon **16k expansion: On** y elige **Reset and close OSD**.
3. En el menú, **Tape Load** y elige el archivo.
4. Escribe `CLOADM` (con la M; `CLOAD` no vale) y pulsa Intro.
5. En el menú, **Tape Play/Pause**. Tarda alrededor de un minuto.
6. Cuando vuelva a salir `OK`, escribe `EXEC` y pulsa Intro.

Si hay que repetir la carga, elige antes **Tape Rewind**. Si `EXEC` solo no arranca, prueba `EXEC 20480`.

Si no funciona, carga del mismo modo `prueba_mister.c10`, que tarda unos segundos y cabe en 4 K: dice si la cinta entra, si está la ampliación, cómo responde el teclado y si se ve el modo gráfico del juego.

## En un Alice de 4 K de verdad

`descargas/roningasa_ronin_alice4k_mcx128.zip` trae las cintas en sonido, con los controles puestos para su teclado AZERTY. Hace falta memoria de $5000 a $7FFF; la ampliación [MCX128](https://github.com/Danjovic/MCX128_25) la da. Sus registros ($BF00-$BF7F) caen donde se lee el mando: el juego lo detecta y no hace caso al mando. Sin probar todavía en la máquina. El Alice 32 y el 90 llevan otro chip de vídeo y no sirven. Las instrucciones están en [LEEME_ALICE.txt](LEEME_ALICE.txt).

## Controles

| | Teclado | Mando |
|---|---|---|
| Moverse | O y P | A los lados |
| Saltar, subir | Q | Arriba |
| Agacharse, bajar | A | Abajo |
| Lanzar estrella y empezar | Espacio | Botón |

**M** pone o quita la música. Las flechas no sirven: el núcleo no las conecta. Para salir, Reset.

## Cómo está hecho

- 128 × 96 puntos en verde, amarillo, azul y rojo (modo CG3 del MC6847). El margen verde lo pone el chip.
- Las reglas son las del QL, paso a paso, con el mismo código que la versión del [Alice 32](../alice/README.md). Se dibuja 25 veces por segundo.
- Todo cabe entre $4000 y $7FFF. La copia de la pantalla con los personajes va en la ampliación, el fondo se rehace con las casillas del nivel y a la pantalla solo se lleva lo que cambia.
- Los personajes se guardan sin desplazar y se corren medio octeto al dibujarlos. Así cabe el Shogun.
- No usa interrupciones: en el núcleo, el aviso del reloj del procesador dura un ciclo y casi siempre se pierde. El programa mira el reloj a menudo y mueve el altavoz cuando toca, así que las notas tiemblan un poco.
- El teclado se lee comparándolo con lo que contesta sin pulsar nada, porque el núcleo parece devolverlo al revés que la máquina de verdad.

## Construir y probar

Con `crasm` y Pillow: `python3 mc10/src/build.py`. `pruebas/prueba.py` compara el código, en el simulador de procesador de GDB, con las reglas del PC; `pruebas/ver.py` dibuja la pantalla y la repasa, y `pruebas/oir.py` saca el sonido. El manual se hace con `manual/imagenes.py` y `manual/manual.py`.
