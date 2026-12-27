; El Roningasa Ronin, ZX Spectrum 48K. Motor: arranque, interrupcion, altavoz, dibujos con mascara, fondo y letras.
; Memoria: 5B00 dos listas de rectangulos; 5C00-5CFF pila; 5D00 fondo limpio (32 x 160); 7100 pantalla de trabajo; 8500 y 8780 sus colores (32 x 20);
; 8A00 tabla de IM 2; 8B01 variables; 8B8E en adelante, el programa. En un 128, la pagina 1 lleva la musica del AY (ay.s).
	.module motor
	.globl _main, s__DATA, l__DATA, _SPR, _BALD, _FUENTE, INC, TEMAS, EFE
FONDO	= 0x5D00
TRAB	= 0x7100
ATF	= 0x8500
ATT	= 0x8780
	.area _VARS (ABS)
	.org	0x8B01
_tema::	.ds	1
_baja::	.ds	1
_ay::	.ds	1
_tics::	.ds	2
ia:	.ds	2			; lo que suena por el altavoz: incrementos de las dos voces
ib:	.ds	2
efp:	.ds	2
efpri:	.ds	1
tcont:	.ds	1
tempo:	.ds	1
voz0:	.ds	7			; 0-1 donde va, 2 pasos que quedan, 3-4 incremento, 5-6 siguiente frase
voz1:	.ds	7
_tec::	.ds	9
_px::	.ds	1
_py::	.ds	1
_t1::	.ds	1
_t2::	.ds	1
_uno::	.ds	1
_rc::	.ds	1
_ry::	.ds	1
_rw::	.ds	1
_rh::	.ds	1
_rv::	.ds	1
_ra::	.ds	1
_lx::	.ds	1
_ly::	.ds	1
_lt::	.ds	1
_cs::	.ds	2
_cd::	.ds	2
_lis::	.ds	2
_lis0::	.ds	2
_lis1::	.ds	2
_lisn::	.ds	2
quien:	.ds	1
sinkem:	.ds	1
_ult::	.ds	2
dl_t:	.ds	1
ancho:	.ds	1
alto:	.ds	1
finvars:
	.area _CODE
inicio::
arranca:
	di
	ld	bc,#0x1FFD		; +2A y +3: que la ROM sea la del 48
	ld	a,#4
	out	(c),a
	ld	hl,#0xFFFF
	ld	e,(hl)
	ld	bc,#0x7FFD
	ld	a,#0x11
	out	(c),a
	ld	d,(hl)
	ld	(hl),#0xAA
	ld	a,#0x10
	out	(c),a
	ld	(hl),#0x55
	ld	a,#0x11
	out	(c),a
	ld	a,(hl)
	ld	(hl),d
	push	af
	ld	a,#0x10
	out	(c),a
	ld	(hl),e
	pop	af
	cp	#0xAA
	ld	a,#0
	jr	nz,1$			; 48 K: solo altavoz
	ld	a,#0x11
	out	(c),a
	ld	ix,#0xC000		; 128 K: la musica del AY es el ultimo bloque de la cinta
	ld	de,#LARGOAY
	ld	a,#0xFF
	scf
	call	0x0556
	di
	ld	bc,#0x7FFD
	ld	a,#0x10
	out	(c),a
	ld	a,#0
	jr	nc,1$
	inc	a
1$:	ld	sp,#0x5D00
	push	af
	ld	hl,#_tema
	ld	de,#_tema+1
	ld	bc,#finvars-_tema-1
	ld	(hl),#0
	ldir
	pop	af
	ld	(_ay),a
	ld	hl,#s__DATA
	ld	de,#s__DATA+1
	ld	bc,#l__DATA-1
	ld	(hl),#0
	ldir
	ld	hl,#0x8A00
	ld	de,#0x8A01
	ld	bc,#256
	ld	(hl),#0x8B
	ldir
	ld	a,#0xC3
	ld	(0x8B8B),a
	ld	hl,#isr
	ld	(0x8B8C),hl
	ld	bc,#0x001F		; hay Kempston si en mas de un barrido nunca se ven puestos los tres bits altos
	ld	h,b
	ld	l,b
	ld	e,b
3$:	in	a,(c)
	or	e
	ld	e,a
	dec	hl
	ld	a,h
	or	l
	jr	nz,3$
	ld	a,e
	and	#0xE0
	ld	(sinkem),a
	ld	a,#0x8A
	ld	i,a
	im	2
	xor	a
	out	(0xFE),a
	ei
	jp	_main

; ---------------------------------------------------------------- interrupcion: 50 veces por segundo
_isr::
isr:	push	af
	push	bc
	push	de
	push	hl
	push	ix
	ld	hl,(_tics)
	inc	hl
	ld	(_tics),hl
	ld	a,(_ay)
	or	a
	jr	z,1$
	ld	bc,#0x7FFD
	ld	a,#0x11
	out	(c),a
	call	0xC000
	ld	bc,#0x7FFD
	ld	a,#0x10
	out	(c),a
	jr	2$
1$:	call	altavoz
2$:	pop	ix
	pop	hl
	pop	de
	pop	bc
	pop	af
	ei
	reti
; void sonido(u8 n), void pontema(u8 n): con AY lo hace la pagina 1
_sonido::
	ld	c,a
	ld	a,(_ay)
	or	a
	ld	a,c
	ld	hl,#0xC003
	jr	nz,pag1
	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	de,#EFE
	add	hl,de
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	ld	a,(de)			; prioridad
	inc	de
	ld	c,a
	di
	ld	hl,(efp)
	ld	a,h
	or	a
	jr	z,1$
	ld	a,(efpri)
	cp	c
	jr	z,1$
	jr	nc,2$
1$:	ld	a,c
	ld	(efpri),a
	ld	(efp),de
2$:	ei
	ret
pag1:	push	ix
	di
	ld	e,a
	ld	bc,#0x7FFD
	ld	a,#0x11
	out	(c),a
	ld	a,e
	ld	de,#3$
	push	de
	jp	(hl)
3$:	ld	bc,#0x7FFD
	ld	a,#0x10
	out	(c),a
	pop	ix
	ei
	ret
_pontema::
	ld	c,a
	ld	a,(_ay)
	or	a
	ld	a,c
	ld	hl,#0xC006
	jr	nz,pag1
	di
	ld	(_tema),a
	ld	hl,#0
	ld	(ia),hl
	ld	(ib),hl
	or	a
	jr	z,1$
	dec	a
	ld	l,a			; 5 bytes por tema
	add	a,a
	add	a,a
	add	a,l
	ld	l,a
	ld	h,#0
	ld	de,#TEMAS
	add	hl,de
	ld	a,(hl)
	ld	(tempo),a
	inc	hl
	ld	de,#voz0
	call	2$
	ld	de,#voz1
	call	2$
	ld	a,#1
	ld	(tcont),a
1$:	ei
	ret
2$:	ld	a,#<cero
	ld	(de),a
	inc	de
	ld	a,#>cero
	ld	(de),a
	inc	de
	ld	a,#1
	ld	(de),a
	inc	de
	inc	de
	inc	de
	ldi
	ldi
	ret
cero:	.db	0
; un paso del altavoz: que notas tocan ahora
_altavoz::
altavoz:
	ld	a,(_tema)
	or	a
	jr	z,3$
	ld	hl,#tcont
	dec	(hl)
	jr	nz,1$
	ld	a,(tempo)
	ld	(hl),a
	ld	ix,#voz0
	call	avanza
	ld	ix,#voz1
	call	avanza
1$:	ld	ix,#voz0
	call	nota
	ld	(ia),hl
	ld	ix,#voz1
	call	nota
	ld	(ib),hl
3$:	ld	hl,(efp)
	ld	a,h
	or	a
	ret	z
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	a,d
	cp	#0xFF
	jr	nz,4$
	ld	hl,#0
	ld	(efp),hl
	ld	a,(_tema)
	or	a
	ret	nz
	ld	d,h
	ld	e,h
	jr	5$
4$:	ld	(efp),hl
5$:	ld	(ia),de
	ld	(ib),de
	ret
nota:	ld	l,3 (ix)
	ld	h,4 (ix)
	ld	a,2 (ix)		; un silencio al final de cada nota la separa de la siguiente
	dec	a
	ret	nz
	ld	a,(tcont)
	dec	a
	ret	nz
	ld	h,a
	ld	l,a
	ret
avanza:	dec	2 (ix)
	ret	nz
	ld	l,0 (ix)
	ld	h,1 (ix)
1$:	ld	a,(hl)
	or	a
	jr	nz,4$
2$:	ld	l,5 (ix)
	ld	h,6 (ix)
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	a,d
	or	a
	jr	nz,3$
	ld	a,(hl)			; se acabo la lista: vuelta a empezar
	inc	hl
	ld	h,(hl)
	ld	5 (ix),a
	ld	6 (ix),h
	jr	2$
3$:	ld	5 (ix),l
	ld	6 (ix),h
	ex	de,hl
	jr	1$
4$:	ld	2 (ix),a
	inc	hl
	ld	e,(hl)
	inc	hl
	ld	0 (ix),l
	ld	1 (ix),h
	ld	d,#0
	ld	hl,#INC
	add	hl,de
	add	hl,de
	ld	a,(hl)
	ld	3 (ix),a
	inc	hl
	ld	a,(hl)
	ld	4 (ix),a
	ret
; void espera(u8 n): hasta que pasen n cincuentavos desde _ult; mientras, suena el altavoz
_espera::
	ld	c,a
1$:	ld	hl,#_ult
	ld	a,(_tics)
	ld	b,a
	sub	(hl)
	cp	c
	ret	nc
	push	bc
	call	suena
	pop	bc
	jr	1$
suena:	ld	a,(_ay)
	or	a
	jr	nz,8$
	ld	de,(ia)
	ld	a,d
	or	e
	ld	hl,(ib)
	or	h
	or	l
	jr	z,8$
	bit	7,d
	jr	nz,3$
	exx
	ld	de,(ib)
	exx
2$:	add	hl,de			; 119 ciclos por vuelta: 29412 por segundo
	ld	a,h
	rla
	sbc	a,a
	and	#0x10
	out	(0xFE),a
	exx
	add	hl,de
	ld	a,h
	rla
	sbc	a,a
	and	#0x10
	out	(0xFE),a
	exx
	ld	a,(_tics)
	cp	b
	jr	z,2$
	ret
3$:	ld	hl,(_tics)		; ruido: los bits de la ROM
	add	hl,hl
	add	hl,hl
	add	hl,hl
	add	hl,hl
4$:	ld	a,(hl)
	inc	hl
	res	6,h
	res	7,h
	and	#0x10
	out	(0xFE),a
	ld	c,e
5$:	dec	c
	jr	nz,5$
	ld	a,(_tics)
	cp	b
	jr	z,4$
	ret
8$:	halt
	ret
; void leetec(void): las ocho medias filas (1 = pulsada) y el joystick Kempston
_leetec::
	ld	hl,#_tec
	ld	bc,#0xFEFE
1$:	in	a,(c)
	cpl
	and	#31
	ld	(hl),a
	inc	hl
	rlc	b
	jr	c,1$
	ld	bc,#0x001F
	in	c,(c)
	ld	a,(sinkem)
	or	a
	jr	z,2$
	ld	c,#0
2$:	ld	(hl),c
	ret

; ---------------------------------------------------------------- dibujos
; void pon(u8 n): dibuja el numero n en el punto _px, _py de la pantalla de trabajo, lo apunta en la lista y lo colorea con _t1 y _t2
_pon::	add	a,a			; en la lista va el dibujo con su desplazamiento, para saber si ha cambiado
	add	a,a
	ld	l,a
	ld	a,(_px)
	rrca
	and	#3
	or	l
	ld	(quien),a
	ld	a,l
	rrca
	rrca
	ld	l,a
	ld	h,#0
	add	hl,hl
	add	hl,hl
	add	hl,hl
	add	hl,hl
	ld	de,#_SPR
	add	hl,de
	ld	a,(_px)
	and	#6
	add	a,a
	ld	e,a
	ld	d,#0
	add	hl,de
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	b,(hl)
	inc	hl
	ld	c,(hl)
	ld	a,c
	ld	(alto),a
	push	de
	ld	a,(_px)
	rrca
	rrca
	rrca
	and	#31
	ld	e,a
	ld	hl,(_lis)
	ld	(hl),e
	inc	hl
	ld	a,(_py)
	ld	(hl),a
	inc	hl
	ld	(hl),b
	inc	hl
	ld	(hl),c
	inc	hl
	ld	a,(quien)
	ld	(hl),a
	inc	hl
	ld	(_lis),hl
	ld	a,(_py)
	rrca
	rrca
	rrca
	ld	d,a
	and	#31
	add	a,#>TRAB
	ld	h,a
	ld	a,d
	and	#0xE0
	or	e
	ld	l,a
	pop	de
	ld	a,b
	ld	b,c
	dec	a
	jp	z,1$
	dec	a
	jp	z,2$
3$:
	ld	a,(de)
	inc	de
	and	(hl)
	ld	c,a
	ld	a,(de)
	inc	de
	or	c
	ld	(hl),a
	inc	l
	ld	a,(de)
	inc	de
	and	(hl)
	ld	c,a
	ld	a,(de)
	inc	de
	or	c
	ld	(hl),a
	inc	l
	ld	a,(de)
	inc	de
	and	(hl)
	ld	c,a
	ld	a,(de)
	inc	de
	or	c
	ld	(hl),a
	ld	a,l
	add	a,#30
	ld	l,a
	jr	nc,4$
	inc	h
4$:	djnz	3$
	jp	color
2$:	ld	a,(de)
	inc	de
	and	(hl)
	ld	c,a
	ld	a,(de)
	inc	de
	or	c
	ld	(hl),a
	inc	l
	ld	a,(de)
	inc	de
	and	(hl)
	ld	c,a
	ld	a,(de)
	inc	de
	or	c
	ld	(hl),a
	ld	a,l
	add	a,#31
	ld	l,a
	jr	nc,5$
	inc	h
5$:	djnz	2$
	jp	color
1$:	ld	a,(de)
	inc	de
	and	(hl)
	ld	c,a
	ld	a,(de)
	inc	de
	or	c
	ld	(hl),a
	ld	a,l
	add	a,#32
	ld	l,a
	jr	nc,6$
	inc	h
6$:	djnz	1$
color:	ld	a,(_t1)
	or	a
	ret	z
	ld	a,(_uno)
	or	a
	ld	a,(_px)
	jr	z,1$
	add	a,#3			; proyectil: un solo cuadro
	rrca
	rrca
	rrca
	and	#31
	ld	c,a
	ld	b,#1
	jr	2$
1$:	add	a,#4			; personaje: los cuadros que tocan los 8 puntos del centro
	ld	b,#1
	ld	c,a
	and	#7
	jr	z,3$
	inc	b
3$:	ld	a,c
	rrca
	rrca
	rrca
	and	#31
	ld	c,a
2$:	ld	a,(_py)			; primera fila: _t1 si solo entra la cabeza
	ld	d,a
	and	#7
	cp	#3
	ld	a,(_t1)
	jr	nc,4$
	ld	a,(_t2)
4$:	ld	e,a
	ld	a,(alto)
	add	a,d
	dec	a
	and	#0xF8
	ld	h,a			; ultima fila x 8
	ld	a,d
	and	#0xF8
	ld	d,a
	ld	a,h
	sub	d
	rrca
	rrca
	rrca
	inc	a
	ld	(ancho),a		; cuantas filas
	ld	l,d
	ld	h,#0
	add	hl,hl
	add	hl,hl
	ld	a,l
	or	c
	ld	l,a
	push	de
	ld	de,#ATT
	add	hl,de
	pop	de
5$:	push	hl
	ld	d,b
6$:	ld	a,(hl)			; donde hay papel de color (muros) no se toca
	and	#0x38
	jr	nz,7$
	ld	(hl),e
7$:	inc	hl
	djnz	6$
	ld	b,d
	pop	hl
	ld	de,#32
	add	hl,de
	ld	a,(_t2)
	ld	e,a
	ld	a,(ancho)
	dec	a
	ld	(ancho),a
	jr	nz,5$
	ret
; lee un rectangulo de la lista: E columna, D linea, B ancho, C alto
saca:	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	b,(hl)
	inc	hl
	ld	c,(hl)
	inc	hl
	inc	hl
	ret
; HL = columna E, linea D de la pantalla de trabajo
sitio:	ld	a,d
	rrca
	rrca
	rrca
	ld	h,a
	and	#0xE0
	or	e
	ld	l,a
	ld	a,h
	and	#31
	add	a,#>TRAB
	ld	h,a
	ret
; con E, D, B, C: DE = desplazamiento del primer cuadro de color; C = filas; A = 32 - ancho
colores:
	ld	a,c
	add	a,d
	dec	a
	and	#0xF8
	ld	c,a
	ld	a,d
	and	#0xF8
	ld	l,a
	ld	a,c
	sub	l
	rrca
	rrca
	rrca
	inc	a
	ld	c,a
	ld	h,#0
	add	hl,hl
	add	hl,hl
	ld	a,l
	add	a,e
	ld	e,a
	ld	d,h
	ld	a,#32
	sub	b
	ret
; copia B x C cuadros de color de HL a DE, saltando A al final de cada fila
pasa:	ld	(12$+1),a
	ld	(13$+1),a
	ld	a,#5			; entra en la tira de LDI segun el ancho
	sub	b
	add	a,a
	ld	(10$+1),a
	ld	a,c
9$:	ld	bc,#0x700
10$:	jr	11$
11$:	ldi
	ldi
	ldi
	ldi
	ldi
	dec	a
	ret	z
12$:	ld	c,#0
	ld	b,#0
	add	hl,bc
	ex	de,hl
13$:	ld	c,#0
	add	hl,bc
	ex	de,hl
	jr	9$
; void repon(void): devuelve el fondo limpio a los rectangulos de _lis0 a _lis1
_repon::
	ld	hl,(_lis0)
1$:	ld	de,(_lis1)
	ld	a,l
	cp	e
	ret	z			; las listas no pasan de 128 bytes
	call	saca
	push	hl
	push	de
	push	bc
	ld	a,#5
	sub	b
	add	a,a
	ld	(4$+1),a
	ld	a,#32
	sub	b
	ld	(6$+1),a
	call	sitio
	ld	e,l
	ld	d,h
	ld	a,h
	sub	#>TRAB-#>FONDO
	ld	h,a
	ld	a,c
3$:	ld	c,#255
4$:	jr	5$
5$:	ldi
	ldi
	ldi
	ldi
	ldi
	ld	b,a
	ld	a,l
6$:	add	a,#0
	ld	l,a
	ld	e,a
	jr	nc,7$
	inc	h
	inc	d
7$:	ld	a,b
	dec	a
	jr	nz,3$
	pop	bc
	pop	de
	call	colores
	ld	hl,#ATT
	add	hl,de
	push	hl
	ld	hl,#ATF
	add	hl,de
	pop	de
	call	pasa
	pop	hl
	jr	1$
; void copia(void): lleva a la pantalla lo de antes (_lis0 a _lis1) y lo de ahora (_lisn a _lis). Lo que sigue igual se salta,
; y si un dibujo se ha movido poco se copia de una vez el rectangulo que abarca los dos sitios
_copia::
	push	ix
	ld	hl,(_lisn)
	ld	ix,(_lis0)
1$:	ld	a,(_lis1)
	ld	b,a
	push	ix
	pop	de
	ld	a,e
	cp	b
	jr	nz,3$
	ld	a,(_lis)		; ya no quedan viejos
	cp	l
	jr	z,9$
2$:	call	saca
	push	hl
	call	bloque
	pop	hl
	jr	1$
9$:	pop	ix
	ret
3$:	ld	a,(_lis)
	cp	l
	jr	nz,4$
	push	hl			; ya no quedan nuevos
	call	viejo
	pop	hl
	jr	1$
4$:	call	saca
	push	hl
	dec	hl
	ld	a,(hl)
	cp	#0xFC			; de FC en adelante, el Shogun: siempre se copia
	jr	nc,5$
	cp	4 (ix)
	jr	nz,5$
	ld	a,e
	cp	0 (ix)
	jr	nz,5$
	ld	a,d
	cp	1 (ix)
	jr	nz,5$
	call	sigue
	pop	hl
	jr	1$
5$:	push	de
	push	bc
	ld	a,e			; H, L = columna de la izquierda y de la derecha
	add	a,b
	ld	l,a
	ld	a,0 (ix)
	add	a,2 (ix)
	cp	l
	jr	c,6$
	ld	l,a
6$:	ld	a,0 (ix)
	cp	e
	jr	nc,7$
	ld	e,a
7$:	ld	a,l
	sub	e
	cp	#6
	jr	nc,20$
	ld	b,a
	ld	a,d			; y lo mismo con las lineas
	add	a,c
	ld	l,a
	ld	a,1 (ix)
	add	a,3 (ix)
	cp	l
	jr	c,8$
	ld	l,a
8$:	ld	a,1 (ix)
	cp	d
	jr	nc,10$
	ld	d,a
10$:	ld	a,l
	sub	d
	ld	l,a
	sub	c
	cp	#9
	jr	nc,20$
	ld	c,l
	pop	hl
	pop	hl
	call	bloque
	call	sigue
	pop	hl
	jp	1$
20$:	pop	bc
	pop	de
	call	bloque
	call	viejo
	pop	hl
	jp	1$
viejo:	ld	e,0 (ix)
	ld	d,1 (ix)
	ld	b,2 (ix)
	ld	c,3 (ix)
	call	bloque
sigue:	ld	de,#5
	add	ix,de
	ret
; un rectangulo de la pantalla de trabajo a la de verdad
bloque:	push	de
	push	bc
	ld	a,#5
	sub	b
	add	a,a
	ld	(4$+1),a
	ld	a,#32
	sub	b
	ld	(6$+1),a
	ld	a,b
	ld	(8$+1),a
	call	sitio
	ld	a,d
	rlca
	rlca
	and	#0xE0
	or	e
	ld	e,a
	ld	a,d
	and	#7
	ld	b,a
	ld	a,d
	and	#0xC0
	rrca
	rrca
	rrca
	or	b
	or	#0x40
	ld	d,a
	ld	a,c
3$:	ld	c,#255
4$:	jr	5$
5$:	ldi
	ldi
	ldi
	ldi
	ldi
	dec	a
	jr	z,12$
	ld	b,a
	ld	a,l
6$:	add	a,#0
	ld	l,a
	jr	nc,7$
	inc	h
7$:	ld	a,e
8$:	sub	#0
	ld	e,a
	inc	d
	ld	a,d
	and	#7
	jr	z,9$
	ld	a,b
	jp	3$
9$:	ld	a,e
	add	a,#32
	ld	e,a
	jr	c,11$
	ld	a,d
	sub	#8
	ld	d,a
11$:	ld	a,b
	jp	3$
12$:	pop	bc
	pop	de
	call	colores
	ld	hl,#0x5800
	add	hl,de
	push	hl
	ld	hl,#ATT
	add	hl,de
	pop	de
	jp	pasa
; void ensena(void): fondo -> trabajo -> pantalla, todo de una vez (a oscuras)
_ensena::
	call	_apaga
	ld	hl,#FONDO
	ld	de,#TRAB
	ld	bc,#0x1400
	ldir
	ld	hl,#ATF
	ld	de,#ATT
	ld	bc,#0x280
	ldir
	ld	a,#160
	call	_vuelca
	ld	hl,#ATT
	ld	de,#0x5800
	ld	bc,#0x280
	ldir
	ret
; void apaga(void): negro sobre negro en las 20 filas de arriba
_apaga::
	ld	hl,#0x5800
	ld	de,#0x5801
	ld	bc,#0x27F
	ld	(hl),#0
	ldir
	ret
; void vuelca(u8 n): n lineas de la pantalla de trabajo
_vuelca::
	ld	hl,#TRAB
	ld	de,#0x4000
1$:	push	af
	push	de
	ld	bc,#32
	ldir
	pop	de
	inc	d
	ld	a,d
	and	#7
	jr	nz,2$
	ld	a,e
	add	a,#32
	ld	e,a
	jr	c,2$
	ld	a,d
	sub	#8
	ld	d,a
2$:	pop	af
	dec	a
	jr	nz,1$
	ret
; void baldosa(void): _rh lineas de _cs en la columna _rc, linea _ry del fondo
_baldosa::
	ld	a,(_rc)
	ld	e,a
	ld	a,(_ry)
	ld	d,a
	call	sitio
	ld	a,h
	sub	#>TRAB-#>FONDO
	ld	h,a
	ld	de,(_cs)
	ld	a,(_rh)
	ld	b,a
1$:	ld	a,(de)
	inc	de
	ld	(hl),a
	ld	a,l
	add	a,#32
	ld	l,a
	jr	nc,2$
	inc	h
2$:	djnz	1$
	ret
; HL = pantalla, DE = color del cuadro columna C, fila B
cuadro:	ld	a,b
	and	#0x18
	or	#0x40
	ld	h,a
	ld	a,b
	rrca
	rrca
	rrca
	ld	e,a
	and	#0xE0
	or	c
	ld	l,a
	ld	a,e
	and	#3
	or	#0x58
	ld	d,a
	ld	e,l
	ret
; void rect(void): _rw x _rh cuadros desde _rc, _ry (en cuadros) con el dibujo _rv en sus ocho lineas y el color _ra
_rect::
	ld	a,(_ry)
	ld	b,a
	ld	a,(_rh)
	ld	(alto),a
1$:	ld	a,(_rc)
	ld	c,a
	push	bc
	ld	a,(_rw)
2$:	push	af
	push	bc
	call	cuadro
	ld	a,(_ra)
	ld	(de),a
	ld	a,(_rv)
	ld	b,#8
3$:	ld	(hl),a
	inc	h
	djnz	3$
	pop	bc
	inc	c
	pop	af
	dec	a
	jr	nz,2$
	pop	bc
	inc	b
	ld	hl,#alto
	dec	(hl)
	jr	nz,1$
	ret
; void letra(u8 c): en el cuadro _lx, _ly con el color _lt. Cada punto de la letra son 2 x 1 o 2 x 2
_letra::
	ld	hl,#CUALES		; M, N, V y W llevan dibujo aparte, de siete lineas
	ld	bc,#4
	cpir
	jr	z,5$
	sub	#32
	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	de,#_FUENTE
	add	hl,de
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	push	de
	ld	a,(_lx)
	ld	c,a
	ld	a,(_ly)
	ld	b,a
	call	cuadro
	ld	a,(_lt)
	ld	(de),a
	pop	de
	ex	de,hl
	add	hl,hl			; los 15 bits, pegados a la izquierda
	ex	de,hl
	ld	b,#5
1$:	xor	a
	ld	c,#3
2$:	ex	de,hl
	add	hl,hl
	ex	de,hl
	push	af
	rla
	ld	(ancho),a
	pop	af
	push	hl
	ld	hl,#ancho
	bit	0,(hl)
	pop	hl
	rlca
	rlca
	jr	z,3$
	or	#3
3$:	dec	c
	jr	nz,2$
	add	a,a
	ld	(hl),a
	inc	h
	bit	0,b			; las filas 2 y 4 son dobles
	jr	nz,4$
	ld	(hl),a
	inc	h
4$:	djnz	1$
	ld	(hl),#0
	ret
5$:	ld	a,#3
	sub	c
	ld	l,a
	add	a,a
	add	a,l
	add	a,a
	add	a,l
	ld	l,a
	ld	h,#0
	ld	de,#FINAS
	add	hl,de
	push	hl
	ld	a,(_lx)
	ld	c,a
	ld	a,(_ly)
	ld	b,a
	call	cuadro
	ld	a,(_lt)
	ld	(de),a
	pop	de
	ld	b,#7
6$:	ld	a,(de)
	inc	de
	ld	(hl),a
	inc	h
	djnz	6$
	ld	(hl),b
	ret
; void deslz(void): descomprime _cs en _cd. <127: n+1 sueltos; 127: fin; bit 7: repite (bit 6: distancia de 2 bytes)
_deslz::
	ld	hl,(_cs)
	ld	de,(_cd)
1$:	ld	a,(hl)
	inc	hl
	cp	#127
	ret	z
	jr	nc,2$
	inc	a
	ld	c,a
	ld	b,#0
	ldir
	jr	1$
2$:	ld	(dl_t),a
	and	#63
	ld	c,a
	ld	b,#0
	cp	#63
	jr	nz,3$
	ld	c,(hl)
	inc	hl
	ex	de,hl
	push	hl
	ld	hl,#63
	add	hl,bc
	ld	b,h
	ld	c,l
	pop	hl
	ex	de,hl
3$:	inc	bc
	inc	bc
	push	bc
	ld	c,(hl)
	inc	hl
	ld	b,#0
	ld	a,(dl_t)
	bit	6,a
	jr	z,4$
	ld	b,(hl)
	inc	hl
4$:	ex	(sp),hl
	push	hl
	ld	h,d
	ld	l,e
	or	a
	sbc	hl,bc
	pop	bc
	ldir
	pop	hl
	jr	1$
	.include "datos.inc"
