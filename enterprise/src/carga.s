; Cargador: el .com entra entero en 0100 (paginas 0, 1 y 2). Aqui se busca un cuarto trozo de memoria, se para el sistema,
; se descomprime todo en su sitio y se salta al juego, que ya no vuelve al sistema (para salir, el boton de reinicio).
	.module carga
	.area _CARGA (ABS)
	.org	0x0100
	di
	ld	sp,#0x0100
	in	a,(0xB0)
	ld	(sa),a
	ld	d,a
	in	a,(0xB1)
	ld	(sb),a
	ld	e,a
	in	a,(0xB2)
	ld	(sc),a
	ld	c,a
	ld	a,d			; ninguno puede ser de los de video (menos de 128 K)
	cp	#0xFC
	jr	nc,falta
	ld	a,e
	cp	#0xFC
	jr	nc,falta
	ld	a,c
	cp	#0xFC
	jr	nc,falta
	ld	b,#0xFC
1$:	dec	b			; otro trozo que sea memoria de verdad
	ld	a,b
	cp	#0x20
	jr	c,falta
	cp	c
	jr	z,1$
	cp	d
	jr	z,1$
	cp	e
	jr	z,1$
	out	(0xB3),a
	ld	hl,#0xC000
	ld	(hl),#0x55
	inc	hl
	ld	(hl),#0xAA
	dec	hl
	ld	a,(hl)
	cp	#0x55
	jr	nz,1$
	ld	(hl),#0xAA
	ld	a,(hl)
	cp	#0xAA
	jr	nz,1$
	ld	a,b
	ld	(sd),a
	jr	hay
falta:	ld	a,#9			; no hay 128 K: borde rojo y al sistema
	out	(0x81),a
	ld	bc,#0
2$:	ex	(sp),hl
	ex	(sp),hl
	ex	(sp),hl
	ex	(sp),hl
	dec	bc
	ld	a,b
	or	c
	jr	nz,2$
	ld	c,#0x40
	rst	0x30
	.db	0
	jr	falta
hay:	xor	a			; sonido fuera
	ld	bc,#0x10A0
3$:	out	(c),a
	inc	c
	djnz	3$
	out	(0x81),a
	ld	a,#0xFE			; pantalla negra con su sincronismo, en 8000 de la memoria de video
	out	(0xB3),a
	ld	hl,#negro
	ld	de,#0xC000
	ld	bc,#128
	ldir
	xor	a
	out	(0x82),a
	ld	a,#0x08
	out	(0x83),a
	ld	a,#0x48
	out	(0x83),a
	ld	a,#0xC8
	out	(0x83),a
	ld	ix,#lista		; todo a su sitio
4$:	ld	a,4 (ix)
	or	a
	jr	z,6$
	inc	a			; 255 = el trozo encontrado
	jr	nz,5$
	ld	a,(sd)
	inc	a
5$:	dec	a
	out	(0xB3),a
	ld	l,0 (ix)
	ld	h,1 (ix)
	ld	e,2 (ix)
	ld	d,3 (ix)
	call	deslz
	ld	bc,#5
	add	ix,bc
	jr	4$
6$:	ld	a,(sb)			; el juego, a la pagina 1
	out	(0xB1),a
	ld	a,#0xFC
	out	(0xB3),a
	ld	hl,#0xC000
	ld	de,#0x4000
	ld	bc,#0x4000
	ldir
	ld	l,5 (ix)		; y el arranque, a la primera pantalla, donde estaba
	ld	h,6 (ix)
	ld	de,#0xC000
	call	deslz
	ld	a,(sd)
	out	(0xB3),a
	ld	hl,(sb)			; sb y sc: juego y dibujos
	ld	(0xC103),hl
	ld	a,(sa)
	ld	(0xC105),a
	ld	a,#0xFD
	out	(0xB3),a
	ld	hl,#salto
	ld	de,#0xC000
	ld	bc,#5
	ldir
	ld	a,(sd)
	jp	0xC000
salto:	out	(0xB0),a
	jp	0x0100
deslz:
	.include "deslz.inc"
sb:	.db	0
sc:	.db	0
sa:	.db	0
sd:	.db	0
negro:	.include "negro.inc"
lista:	.include "lista.inc"
fin:
