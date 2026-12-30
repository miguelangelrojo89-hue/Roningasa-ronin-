; Cargador: el .com entra entero en 0100 (paginas 0, 1 y 2). Aqui se busca un cuarto trozo de memoria, se para el sistema,
; se descomprime todo en su sitio y se salta al juego, que ya no vuelve al sistema (para salir, el boton de reinicio).
	.module carga
	.area _CARGA (ABS)
	.org	0x0100
	di
	ld	sp,#0x0100
	in	a,(0xB0)
	ld	(sa),a
	in	a,(0xB1)
	ld	(sb),a
	in	a,(0xB2)
	ld	(sc),a
	ld	a,(sa)			; el sistema puede haber cargado esto en los trozos de video: entonces se muda
	cp	#0xFC
	jr	c,1$
	call	busca
	ld	(sa),a
	ld	hl,#0
	call	muda
	ld	a,(sa)
	out	(0xB0),a
1$:	ld	a,(sb)
	cp	#0xFC
	jr	c,2$
	call	busca
	ld	(sb),a
	ld	hl,#0x4000
	call	muda
	ld	a,(sb)
	out	(0xB1),a
2$:	ld	a,(sc)
	cp	#0xFC
	jr	c,3$
	call	busca
	ld	(sc),a
	ld	hl,#0x8000
	call	muda
	ld	a,(sc)
	out	(0xB2),a
3$:	call	busca			; y un cuarto trozo para el juego
	ld	(sd),a
	jp	hay
muda:	ld	de,#0xC000
	ld	bc,#0x4000
	ldir
	ret
busca:	ld	hl,#prox		; siguiente trozo libre por debajo de los de video que sea memoria de verdad; queda en la pagina 3
1$:	dec	(hl)
	ld	a,(hl)
	cp	#0x20
	jr	c,falta
	ld	b,a
	ld	a,(sa)
	cp	b
	jr	z,1$
	ld	a,(sb)
	cp	b
	jr	z,1$
	ld	a,(sc)
	cp	b
	jr	z,1$
	ld	a,b
	out	(0xB3),a
	ld	de,#0xC000
	ld	a,#0x55
	ld	(de),a
	inc	de
	cpl
	ld	(de),a
	dec	de
	ld	a,(de)
	cp	#0x55
	jr	nz,1$
	cpl
	ld	(de),a
	ld	a,(de)
	cp	#0xAA
	jr	nz,1$
	ld	a,b
	ret
prox:	.db	0xFC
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
	dec	a			; 1 = el trozo encontrado (el 255 es de los de video)
	jr	z,5$
	inc	a
	jr	7$
5$:	ld	a,(sd)
7$:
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
