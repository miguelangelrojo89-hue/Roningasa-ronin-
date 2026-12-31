; Cargador: RONIN.COM ocupa solo la pagina 0 y trae el mismo el resto, RONIN.DAT, a las paginas 1 y 2, en memoria que pide
; al sistema. (Un .com de tres paginas acaba en el trozo FF, el del sistema, que le escribe encima al arrancar.)
; Luego se comprueba lo leido, se busca un cuarto trozo de memoria, se para el sistema,
; se descomprime todo en su sitio y se salta al juego, que ya no vuelve al sistema (para salir, el boton de reinicio).
	.module carga
	.area _CARGA (ABS)
	.org	0x0100
	.include "cte.inc"
	ld	sp,#0x0100
	call	pide			; dos trozos para las paginas 1 y 2
	out	(0xB1),a
	call	pide
	out	(0xB2),a
	ei
	ld	a,#77
	ld	de,#nombre
	rst	0x30			; abrir
	.db	1
	.if	CINTA
	or	a
	jr	z,8$
	ld	b,#0			; la cinta solo admite un fichero abierto y pide 4 K: se cierra todo lo demas y se prueba otra vez
7$:	push	bc
	ld	a,b
	rst	0x30
	.db	3
	pop	bc
	djnz	7$
	ld	a,#77
	ld	de,#nombre
	rst	0x30
	.db	1
8$:
	.endif
	ld	(err),a
	or	a
	jr	nz,0$
	ld	a,#77
	ld	de,#0x4000
	ld	bc,#DATOS1
	rst	0x30			; leer
	.db	6
	ld	(err+1),a
	ld	a,#77
	ld	de,#0x8000
	ld	bc,#DATOS2
	rst	0x30
	.db	6
	ld	(err+2),a
	ld	a,#77
	rst	0x30			; cerrar
	.db	3
0$:	di
	ld	hl,#CARGA0		; lo que ha llegado, tiene que sumar lo que toca
	ld	de,#CARGAN
	call	suma
	ld	(res),bc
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
pide:	rst	0x30
	.db	24
	or	a
	ld	a,c
	ret	z
	ld	a,(repu)		; si no hay libres, los de video de mas abajo, que ahora no usa nadie
	ld	c,a
	inc	a
	ld	(repu),a
	ld	a,c
	ret
repu:	.db	0xFC
	.if	CINTA			; con disquetera, sin decir TAPE: lo buscaria en el disco
nombre:	.db	14
	.ascii	"TAPE:RONIN.DAT"
	.else
nombre:	.db	9
	.ascii	"RONIN.DAT"
	.endif
err:	.db	0,0,0
res:	.dw	0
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
	ld	bc,(res)
	ld	hl,#CARGAS
	or	a
	sbc	hl,bc
	jp	nz,informe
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
suma:	push	hl			; BC = suma de DE bytes desde HL
	ld	bc,#0
1$:	ld	a,(hl)
	inc	hl
	add	a,c
	ld	c,a
	ld	a,b
	adc	a,#0
	rlca
	ld	b,a
	dec	de
	ld	a,d
	or	e
	jr	nz,1$
	pop	hl
	ret
informe:				; no ha llegado bien: se cuenta en pantalla y ahi se queda
	ld	a,#0xFD
	out	(0xB3),a
	ld	hl,#0xC000
	ld	de,#0xC001
	ld	(hl),#0
	ld	bc,#8399
	ldir
	ld	hl,#texto		; texto con 1 = salto de linea, 2 + direccion = numero en hexadecimal
	ld	de,#0xC000
	ld	(ren),de
1$:	ld	a,(hl)
	inc	hl
	or	a
	jr	z,4$
	dec	a
	jr	z,2$
	dec	a
	jr	z,3$
	add	a,#2
	call	letra
	jr	1$
2$:	push	hl
	ld	hl,(ren)
	ld	de,#420
	add	hl,de
	ld	(ren),hl
	ex	de,hl
	pop	hl
	jr	1$
3$:	ld	c,(hl)
	inc	hl
	ld	b,(hl)
	inc	hl
	ld	a,(bc)
	call	hexa
	jr	1$
4$:	ld	a,#0xFE
	out	(0xB3),a
	ld	hl,#lineas
	ld	de,#0xC100
	ld	bc,#112
	ldir
	ld	a,#0x10
	out	(0x82),a
5$:	jr	5$
hexa:	push	af
	rrca
	rrca
	rrca
	rrca
	call	1$
	pop	af
1$:	and	#15
	add	a,#48
	cp	#58
	jr	c,letra
	add	a,#7
letra:	push	hl			; A en DE (pagina 3 = FD), 42 bytes por linea
	push	bc
	push	de
	sub	#32
	ld	l,a
	ld	h,#0
	add	hl,hl
	add	hl,hl
	add	hl,hl
	ld	bc,#fuente
	add	hl,bc
	ld	b,#8
1$:	ld	a,(hl)
	ld	(de),a
	inc	hl
	push	hl
	ld	hl,#42
	add	hl,de
	ex	de,hl
	pop	hl
	djnz	1$
	pop	de
	inc	de
	pop	bc
	pop	hl
	ret
ren:	.dw	0
fuente:	.include "fuente.inc"
texto:	.include "texto.inc"
lineas:	.include "lineas.inc"
deslz:
	.include "deslz.inc"
sb:	.db	0
sc:	.db	0
sa:	.db	0
sd:	.db	0
negro:	.include "negro.inc"
lista:	.include "lista.inc"
fin:
