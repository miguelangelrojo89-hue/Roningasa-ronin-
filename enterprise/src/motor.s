; El Roningasa Ronin, Enterprise 128. Motor: arranque, interrupcion, teclado y mando, musica para el Dave, dibujos, fondo y letras.
; Memoria: pagina 0, este codigo, variables y pila; pagina 1, el juego en C o los dibujos compilados;
; pagina 2, la pantalla que se dibuja (segmentos FC y FD, 84 bytes por linea y seguidas); pagina 3, copia limpia del fondo,
; o el segmento FE (tablas de lineas del Nick y musica), o el FF (pantallas y niveles comprimidos).
	.module motor
	.globl _main, s__DATA, l__DATA
	.area _BAJO
inicio:	jp	arranca			; 0100
_segj::	.db	0			; 0103: los pone el cargador: juego, dibujos y fondo
_segs::	.db	0
_segf::	.db	0
arranca:
	di
	ld	sp,#0x4000
	im	1
	ld	a,#0xC3
	ld	(0x38),a
	ld	hl,#isr
	ld	(0x39),hl
	ld	a,(_segj)
	out	(0xB1),a
	ld	a,#0xFC
	out	(0xB2),a
	ld	a,(_segf)
	out	(0xB3),a
	ld	hl,#s__DATA
	ld	de,#s__DATA+1
	ld	bc,#l__DATA-1
	ld	(hl),#0
	ldir
	ld	bc,#0x10A0		; el Dave, callado
	xor	a
1$:	out	(c),a
	inc	c
	djnz	1$
	ld	ix,#ch0
	ld	de,#20
	ld	bc,#0x0300
2$:	ld	8 (ix),c		; numero de voz
	ld	16 (ix),c		; cada voz de la musica, en su sitio del estereo
	inc	c
	add	ix,de
	djnz	2$
	ld	hl,#_masc		; para cada byte, que puntos son transparentes
3$:	ld	c,#0
	ld	a,l
	and	#0xAA
	jr	nz,4$
	ld	c,#0xAA
4$:	ld	a,l
	and	#0x55
	jr	nz,5$
	ld	a,c
	or	#0x55
	ld	c,a
5$:	ld	(hl),c
	inc	l
	jr	nz,3$
	ld	a,#0x30			; solo la interrupcion del video
	out	(0xB4),a
	jp	_main

; ---------------------------------------------------------------- interrupcion: 50 por segundo, al acabar de verse la pantalla
_isr::
isr:	push	af
	push	bc
	push	de
	push	hl
	ld	a,#0x30
	out	(0xB4),a
	in	a,(0xB3)
	push	af
	ld	hl,#_pide		; cambio de pantalla pedido: vale desde el proximo cuadro
	ld	a,(hl)
	or	a
	jr	z,1$
	ld	a,(_tabla)
	out	(0x82),a
	ld	(hl),#0
1$:	ld	hl,(_tics)
	inc	hl
	ld	(_tics),hl
	call	teclado
	ld	a,#0xFE
	out	(0xB3),a
	push	ix
	call	_musica
	pop	ix
	pop	af
	out	(0xB3),a
	pop	hl
	pop	de
	pop	bc
	pop	af
	ei
	ret

teclado:
	ld	hl,#_tec
	ld	bc,#0x0AB5
	ld	e,#0			; E: mandos (bit 0 disparo, 1 arriba, 2 abajo, 3 izquierda, 4 derecha)
	ld	d,#0x20
1$:	out	(c),d
	in	a,(0xB5)
	cpl
	ld	(hl),a
	inc	hl
	in	a,(0xB6)
	rrca				; bit 0 a 0 = pulsado
	ld	a,#0
	jr	c,2$
	inc	a
2$:	push	hl
	ld	hl,#mandos
	add	a,a			; 0 o 2: nada o su bit
	jr	z,3$
	ld	a,d
	and	#15
	add	a,l
	ld	l,a
	ld	a,e
	or	(hl)
	ld	e,a
3$:	pop	hl
	inc	d
	djnz	1$
	ld	a,e
	ld	(_mando),a
	ret
	.bndry	16
mandos:	.db	1,2,4,8,16,1,2,4,8,16

; ---------------------------------------------------------------- musica y efectos (con el segmento FE en la pagina 3)
ceroz:	.db	0
; canal: 0-1 donde va, 2 pasos que quedan, 3 nota, 4-5 fotograma, 6-7 periodo, 8 numero, 10-11 siguiente frase,
;        12 desliza, 13-14 efecto, 15 prioridad, 16 sitio de la musica, 17 sitio del efecto
_musica::xor	a
	ld	(paso),a
	ld	(rnv),a
	ld	(rnv+1),a
	ld	(rnc),a
	ld	a,(_tema)
	or	a
	jr	z,1$
	ld	hl,#tcont
	dec	(hl)
	jr	nz,1$
	ld	a,(tempo)
	ld	(hl),a
	ld	a,#1
	ld	(paso),a
1$:	ld	ix,#ch0
	ld	b,#3
2$:	push	bc
	call	canal
	ld	de,#20
	add	ix,de
	pop	bc
	djnz	2$
	ld	a,(rnc)			; el ruido
	out	(0xA6),a
	and	#0x10			; si una voz hace de ruido grave, la del ruido calla
	ld	hl,(rnv)
	jr	z,3$
	ld	hl,#0
3$:	ld	a,l
	out	(0xAB),a
	ld	a,h
	out	(0xAF),a
	ret

canal:	ld	a,(_tema)
	or	a
	jr	z,mudo
	ld	a,(paso)
	or	a
	jr	z,sigue
	dec	2 (ix)
	jr	nz,sigue
	ld	l,0 (ix)
	ld	h,1 (ix)
1$:	ld	a,(hl)
	or	a
	jr	nz,2$
10$:	ld	l,10 (ix)		; se acabo la frase: a la siguiente de la lista
	ld	h,11 (ix)
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	a,d
	or	a
	jr	nz,11$
	ld	e,(hl)			; se acabo la lista: vuelta a empezar
	inc	hl
	ld	d,(hl)
	ld	10 (ix),e
	ld	11 (ix),d
	jr	10$
11$:	ld	10 (ix),l
	ld	11 (ix),h
	ex	de,hl
	jr	1$
2$:	ld	2 (ix),a
	inc	hl
	ld	c,(hl)			; nota, bit 7 = llega deslizando
	inc	hl
	ld	e,(hl)			; instrumento
	inc	hl
	ld	0 (ix),l
	ld	1 (ix),h
	ld	a,c
	and	#0x7F
	jr	nz,3$
	ld	5 (ix),a		; silencio
	jr	mudo
3$:	ld	3 (ix),a
	ld	d,#0
	ld	hl,#INS
	add	hl,de
	add	hl,de
	ld	a,(hl)
	inc	hl
	ld	h,(hl)
	ld	l,a
	ld	12 (ix),d
	bit	7,c
	jr	z,4$
	ld	e,#32
	add	hl,de
	inc	12 (ix)
4$:	ld	4 (ix),l
	ld	5 (ix),h
sigue:	ld	h,5 (ix)
	ld	a,h
	or	a
	jr	nz,suena
mudo:	ld	bc,#0x0020		; C = banderas y volumen, B = ruido
	ld	de,#1
	jp	efecto
suena:	ld	l,4 (ix)
1$:	ld	a,(hl)
	inc	a
	jr	nz,2$
	inc	hl
	ld	a,(hl)
	inc	hl
	ld	h,(hl)
	ld	l,a
	jr	1$
2$:	ld	c,(hl)
	inc	hl
	ld	b,(hl)
	inc	hl
	ld	a,(hl)
	inc	hl
	ld	e,(hl)
	inc	hl
	ld	4 (ix),l
	ld	5 (ix),h
	add	a,3 (ix)
	ld	l,a
	ld	h,#0
	add	hl,hl
	push	bc
	ld	bc,#PER
	add	hl,bc
	ld	a,(hl)
	inc	hl
	ld	h,(hl)
	ld	l,a
	ld	a,e			; ajuste con signo, en pasos de dos
	rla
	sbc	a,a
	ld	d,a
	add	hl,de
	add	hl,de
	ld	a,12 (ix)
	or	a
	jr	z,5$
	ld	e,6 (ix)		; deslizamiento: un cuarto de lo que falta
	ld	d,7 (ix)
	push	hl
	or	a
	sbc	hl,de
	sra	h
	rr	l
	sra	h
	rr	l
	ld	a,h
	or	l
	jr	nz,4$
	ld	12 (ix),a
	pop	hl
	jr	5$
4$:	add	hl,de
	pop	de
5$:	ld	6 (ix),l
	ld	7 (ix),h
	ex	de,hl
	pop	bc
	ld	a,(_baja)		; la musica, mas floja durante el juego
	ld	l,a
	ld	a,c
	and	#15
	sub	l
	jr	nc,6$
	xor	a
6$:	ld	l,a
	ld	a,c
	and	#0xF0
	or	l
	ld	c,a
efecto:	ld	a,16 (ix)
	ld	(sitio),a
	ld	h,14 (ix)
	ld	a,h
	or	a
	jr	z,sale
	ld	l,13 (ix)
	ld	a,(hl)
	cp	#0xFF
	jr	nz,1$
	xor	a
	ld	14 (ix),a
	ld	15 (ix),a
	jr	sale
1$:	ld	c,a
	inc	hl
	ld	b,(hl)
	inc	hl
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	13 (ix),l
	ld	14 (ix),h
	ld	a,17 (ix)
	ld	(sitio),a
sale:	push	bc			; C banderas y volumen, B ruido, DE periodo
	push	de
	ld	a,(sitio)		; volumen de cada lado
	add	a,a
	ld	l,a
	ld	h,#0
	ld	de,#PANS
	add	hl,de
	ld	a,c
	and	#15
	ld	c,a
	call	volu
	ld	b,a
	inc	hl
	call	volu
	ld	c,a			; B izquierda, C derecha
	pop	de
	pop	hl			; L banderas, H ruido
	bit	4,l
	jr	z,tonos
	ld	a,h
	cp	#10
	jr	nc,grave
	ld	a,(rnv)			; ruido fino: la voz del ruido
	cp	b
	jr	nc,1$
	ld	a,c			; (rnv) = izquierda, (rnv+1) = derecha
	ld	(rnv+1),a
	ld	a,b
	ld	(rnv),a
1$:	bit	5,l
	jr	z,tonos
	ld	e,h			; sin tono: su propia voz, callada, le marca el paso
	ld	d,#0
	ld	h,d
	ld	l,e
	add	hl,hl
	add	hl,de
	ex	de,hl
	ld	a,8 (ix)
	inc	a
	ld	(rnc),a
	ld	bc,#0
	jr	tonos
grave:	ld	a,#0x10			; ruido grave: la voz entera, sacada del contador largo
	ld	(rnc),a
	ld	l,h
	ld	h,#0
	add	hl,hl
	add	hl,hl
	ex	de,hl
	ld	h,#0x30
	jr	saca
tonos:	ld	h,#0
saca:	dec	de			; DE periodo, B y C volumenes, H forma
	ld	a,d
	cp	#16
	jr	c,1$
	ld	de,#0x0FFF
1$:	ld	l,c
	ld	a,8 (ix)
	add	a,#0xA8
	ld	c,a
	out	(c),b
	add	a,#4
	ld	c,a
	out	(c),l
	sub	#0x0C
	add	a,8 (ix)
	ld	c,a
	out	(c),e
	inc	c
	ld	a,d
	or	h
	out	(c),a
	ret
volu:	ld	a,c			; volumen C menos (HL), a la escala del Dave
	sub	(hl)
	jr	nc,1$
	xor	a
1$:	push	hl
	ld	hl,#VOLS
	add	a,l
	ld	l,a
	ld	a,(hl)
	pop	hl
	ret
	.bndry	16
VOLS:	.db	0,1,1,1,2,2,3,4,6,8,11,16,22,32,45,63
; sitios: lo que se quita a cada lado. 0-2 voces de la musica, 3-9 efectos de izquierda a derecha
PANS:	.db	0,2, 0,0, 2,0, 0,6, 0,4, 0,2, 0,0, 2,0, 4,0, 6,0

_sonido::				; void sonido(u8 n), desde el sitio _pans
	push	ix
	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	de,#EFE
	add	hl,de
	di
	in	a,(0xB3)
	push	af
	ld	a,#0xFE
	out	(0xB3),a
	ld	a,(hl)
	inc	hl
	ld	h,(hl)
	ld	l,a
1$:	ld	a,(hl)
	cp	#0xFF
	jr	z,9$
	inc	hl
	add	a,a
	add	a,a
	ld	e,a
	add	a,a
	add	a,a
	add	a,e			; x 20
	ld	e,a
	ld	d,#0
	ld	ix,#ch0
	add	ix,de
	ld	a,(hl)
	inc	hl
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	cp	15 (ix)
	jr	c,1$
	ld	15 (ix),a
	ld	13 (ix),e
	ld	14 (ix),d
	ld	a,(_pans)
	ld	17 (ix),a
	jr	1$
9$:	pop	af
	out	(0xB3),a
	ei
	pop	ix
	ret

_pontema::				; void pontema(u8 n): 0 = callar, 1-8 = tema
	push	ix
	di
	ld	hl,#_tema
	ld	(hl),a
	or	a
	jr	z,9$
	dec	a
	ld	l,a
	in	a,(0xB3)
	push	af
	ld	a,#0xFE
	out	(0xB3),a
	ld	h,#0
	add	hl,hl
	add	hl,hl
	add	hl,hl
	ld	de,#TEMAS
	add	hl,de
	ld	a,(hl)
	ld	(tempo),a
	inc	hl
	ld	a,#1
	ld	(tcont),a
	ld	ix,#ch0
	ld	b,#3
1$:	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	10 (ix),e
	ld	11 (ix),d
	ld	de,#ceroz
	ld	0 (ix),e
	ld	1 (ix),d
	ld	2 (ix),#1
	ld	5 (ix),#0
	ld	de,#20
	add	ix,de
	djnz	1$
	pop	af
	out	(0xB3),a
9$:	ei
	pop	ix
	ret

; ---------------------------------------------------------------- puertos sueltos
_bias::	out	(0x80),a
	ret
_borde::out	(0x81),a
	ret
_pag1::	out	(0xB1),a
	ret
_pag2::	out	(0xB2),a
	ret
_pag3::	out	(0xB3),a
	ret

; ---------------------------------------------------------------- dibujos compilados
; void pon(u8 n): dibuja el numero n en el punto _px y la linea _py, y lo apunta para borrarlo
_pon::	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	a,(_px)
	srl	a
	ld	c,a			; columna; los puntos impares llevan otro dibujo, corrido uno
	jr	nc,1$
	inc	hl
1$:	add	hl,hl
	add	hl,hl
	ld	de,#_TSP
	add	hl,de
	push	hl
	ld	a,(_py)
	ld	l,a
	ld	h,#0
	ld	b,h
	add	hl,hl
	ld	de,#_tr0
	add	hl,de
	ld	a,(hl)
	inc	hl
	ld	h,(hl)
	ld	l,a
	add	hl,bc
	ex	de,hl			; DE donde va
	ld	hl,(_lis)
	ld	(hl),e
	inc	hl
	ld	(hl),d
	inc	hl
	ld	b,h
	ld	c,l
	pop	hl
	push	de
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	a,(hl)			; ancho y alto
	ld	(bc),a
	inc	hl
	inc	bc
	ld	a,(hl)
	ld	(bc),a
	inc	bc
	ld	(_lis),bc
	ld	a,(_segs)
	out	(0xB1),a
	pop	hl
	ld	bc,#vuelve
	push	bc			; el dibujo entra con B = 0 y vuelve a "vuelve"
	push	de
	ld	b,#0
	ret
vuelve:	ld	a,(_segj)
	out	(0xB1),a
	ret
; void borra(void): repone el fondo (pagina 3) en lo apuntado desde _lis0 hasta _lis1
_borra::ld	hl,(_lis0)
bo_1:	ld	de,(_lis1)
	ld	a,l
	cp	e
	jr	nz,bo_2
	ld	a,h
	cp	d
	ret	z
bo_2:	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	b,(hl)
	ld	a,#12			; ancho (hasta 12): cuantos LDI se saltan
	sub	b
	inc	hl
	add	a,a
	add	a,#<bo_l
	ld	(bo_j+1),a
	ld	a,#>bo_l
	adc	a,#0
	ld	(bo_j+2),a
	ld	a,#84
	sub	b
	ld	(bo_s+1),a
	ld	a,(hl)			; alto
	inc	hl
	push	hl
	ld	h,d
	ld	l,e
	set	6,h
bo_j:	jp	bo_l
bo_l:	.rept	12
	ldi
	.endm
	dec	a
	jr	z,bo_9
bo_s:	ld	bc,#0
	add	hl,bc
	ex	de,hl
	add	hl,bc
	ex	de,hl
	jp	bo_j
bo_9:	pop	hl
	jp	bo_1
; void baldosa(void): pinta en el fondo (pagina 3) la baldosa _cs (33 bytes) en _cd; donde es 0 se ve el paisaje
_baldosa::
	ld	de,(_cs)
	ld	hl,(_cd)
	ld	c,#11
1$:	ld	b,#3
2$:	push	bc
	ld	a,(de)
	ld	c,a
	push	hl
	ld	l,a
	ld	h,#>_masc
	ld	a,(hl)
	pop	hl
	and	(hl)
	or	c
	ld	(hl),a
	inc	hl
	inc	de
	pop	bc
	djnz	2$
	ld	a,c
	ld	bc,#81
	add	hl,bc
	ld	c,a
	dec	c
	jr	nz,1$
	ret
; void copia(void): _cl bytes de _cs a _cd, a trozos de 16 (al menos uno)
_copia::ld	hl,(_cl)
	ld	b,#4
1$:	srl	h
	rr	l
	djnz	1$
	ld	(cuent),hl
	ld	hl,(_cs)
	ld	de,(_cd)
2$:	.rept	16
	ldi
	.endm
	ld	bc,(cuent)
	dec	bc
	ld	(cuent),bc
	ld	a,b
	or	c
	jr	nz,2$
	ld	a,(_cl)			; y lo que sobre
	and	#15
	ret	z
	ld	c,a
	ldir
	ret
; void relle(void): _cl bytes de _cd a _rv
_relle::ld	hl,(_cd)
	ld	a,(_rv)
	ld	(hl),a
	ld	d,h
	ld	e,l
	inc	de
	ld	bc,(_cl)
	dec	bc
	ld	a,b
	or	c
	ret	z
	ldir
	ret
; void deslz(void): descomprime _cs en _cd. <127: n+1 sueltos; 127: fin; bit 7: repite (bit 6: distancia de 2 bytes)
_deslz::ld	hl,(_cs)
	ld	de,(_cd)
	.include "deslz.inc"

; ---------------------------------------------------------------- letras finas: 8 puntos de los de 4 colores por letra (2 bytes) y 8 lineas
; void letra(u8 c): en _cd, tinta _lt (mascara: F0 = 1, 0F = 2, FF = 3). Deja _cd listo para la siguiente
_letra::sub	#32
	jr	c,9$
	cp	#64
	jr	nc,9$
	ld	l,a
	ld	h,#0
	add	hl,hl
	add	hl,hl
	add	hl,hl
	ld	de,#_fina
	add	hl,de
	ex	de,hl
	ld	hl,(_cd)
	ld	b,#8
1$:	push	bc
	ld	a,(de)
	inc	de
	ld	c,a
	and	#0xF0
	ld	b,a
	rrca
	rrca
	rrca
	rrca
	or	b
	ld	b,a
	ld	a,(_lt)
	and	b
	ld	(hl),a
	inc	hl
	ld	a,c
	and	#0x0F
	ld	b,a
	rlca
	rlca
	rlca
	rlca
	or	b
	ld	b,a
	ld	a,(_lt)
	and	b
	ld	(hl),a
	ld	bc,#83
	add	hl,bc
	pop	bc
	djnz	1$
9$:	ld	hl,(_cd)
	inc	hl
	inc	hl
	ld	(_cd),hl
	ret
	.include "datos.inc"

	.area _DATA
_masc::	.ds	256			; la primera: empieza en pagina justa
_tics::	.ds	2
_tec::	.ds	10
_mando::.ds	1
_pide::	.ds	1
_tabla::.ds	1
ch0:	.ds	60
sitio:	.ds	1
paso:	.ds	1
tcont:	.ds	1
tempo:	.ds	1
rnv:	.ds	2
rnc:	.ds	1
_tema::	.ds	1
_baja::	.ds	1
_pans::	.ds	1
_px::	.ds	1
_py::	.ds	1
_cs::	.ds	2
_cd::	.ds	2
_cl::	.ds	2
_rv::	.ds	1
_lt::	.ds	1
_sombr::.ds	1			; sombrero del ninja: byte entero, punto izquierdo y punto derecho
_sombi::.ds	1
_sombd::.ds	1
cuent:	.ds	2
_lis::	.ds	2
_lis0::	.ds	2
_lis1::	.ds	2
_tr0::	.ds	330
_TSP::	.ds	320
