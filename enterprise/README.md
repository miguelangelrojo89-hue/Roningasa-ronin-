# El Roningasa Ronin para Enterprise 128

Los 19 niveles y el Shogun, con las mismas reglas que las demás versiones. Necesita 128 K.

- `juego/ronin_enterprise.img`: disquete de 720 K que arranca solo. `juego/RONIN.COM` y `juego/RONIN.DAT`: el programa suelto; van siempre juntos.
- Cada línea de la pantalla lleva sus propios colores: seis paisajes con el cielo degradado y pisos de tonos distintos.
- El marcador y los textos van en alta resolución, y el movimiento es punto a punto, hasta 50 imágenes por segundo.
- Ocho músicas y dieciocho efectos en estéreo: cada efecto suena en el lado de la pantalla donde ocurre.

El [manual en PDF](manual/el_roningasa_ronin_enterprise_manual.pdf) cuenta la historia, los movimientos, los niveles, el Shogun, la música y cómo cargarlo.

![Capturas](capturas.png)

Las capturas están dibujadas en un PC a partir de la memoria de vídeo del juego.

## Compilar y probar

```bash
python3 -B src/build.py CARPETA
```

Para la cinta, en otra carpeta (el cargador es distinto, busca el resto en la cinta y no en el disco). Sale `ronin_enterprise.wav`, de tres minutos y medio:

```bash
python3 -B src/build.py OTRA_CARPETA cinta
```

Hacen falta sdcc, gcc y Python 3 con pillow y numpy. En `pruebas/`: `pc.py` compara las reglas con las del QL y saca las capturas, y `rutinas.py` prueba en un simulador de Z80 los dibujos, el fondo, el sonido y el cargador. `cinta.py` lee el WAV como un casete y comprueba que sale lo mismo.
