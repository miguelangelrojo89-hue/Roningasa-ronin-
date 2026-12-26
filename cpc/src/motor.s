; El Roningasa Ronin, Amstrad CPC 6128. Motor: arranque, interrupcion, teclado, musica, dibujos, fondo y letras.
; Memoria: 0000-3FFF este codigo, variables y pila; 4000-7FFF juego en C (banco C0), dibujos (C4), pantallas (C5),
; copia limpia del fondo (C6) o musica y niveles (C7); 8000 y C000 las dos pantallas, de 84 x 192 bytes.
	.module motor
	.globl _main, s__DATA, l__DATA
	.area _BAJO
inicio:	jp	arranca			; 0100
finspr:	ld	sp,#0			; 0103: aqui saltan los dibujos compilados al acabar
svsp = finspr+1
	ld	bc,#0x7FC0
	out	(c),c
	ei
	ret
arranca:
	di
	ld	sp,#0x4000
	im	1
	ld	a,#0xC3
	ld	(0x38),a
	ld	hl,#isr
	ld	(0x39),hl
	ld	bc,#0xFA7E		; motor de la disquetera, parado
	xor	a
	out	(c),a
	ld	bc,#0x7F8C		; modo 0, sin ROM
	out	(c),c
	ld	c,#0xC0
	out	(c),c
	ld	hl,#s__DATA
	ld	de,#s__DATA+1
	ld	bc,#l__DATA-1
	ld	(hl),#0
	ldir
	ld	bc,#0xBC0D		; principio de pantalla sin desplazar
	out	(c),c
	ld	bc,#0xBD00
	out	(c),c
	ld	a,#0xC0
	ld	(banco),a
	ld	hl,#ch0
	ld	b,#3
1$:	ld	de,#8			; mascaras del mezclador de cada canal
	push	hl
	add	hl,de
	ld	a,b			; 3,2,1 -> tono 1,2,4 y ruido 8,16,32
	cp	#3
	ld	de,#0x0801
	jr	z,2$
	cp	#2
	ld	de,#0x1002
	jr	z,2$
	ld	de,#0x2004
2$:	ld	(hl),e
	inc	hl
	ld	(hl),d
	pop	hl
	ld	de,#16
	add	hl,de
	djnz	1$
	jp	_main

; ---------------------------------------------------------------- interrupcion: 300 veces por segundo, trabajo cada 6
_isr::
isr:	push	af
	push	bc
	ld	b,#0xF5
	in	a,(c)
	rra
	ld	a,(n6)
	jr	c,1$
	inc	a
	ld	(n6),a
	cp	#6
	jr	c,9$
	jr	2$
1$:	cp	#3			; barrido vertical: pone en hora el contador
	jr	nc,2$
	xor	a			; se conto ya: solo se ajusta
	ld	(n6),a
	jr	9$
2$:	xor	a
	ld	(n6),a
	push	hl
	push	de
	push	ix
	ld	hl,(_tics)
	inc	hl
	ld	(_tics),hl
	call	teclado
	ld	bc,#0x7FC7
	out	(c),c
	call	_musica
	ld	a,(banco)
	ld	c,a
	ld	b,#0x7F
	out	(c),c
	pop	ix
	pop	de
	pop	hl
9$:	pop	bc
	pop	af
	ei
	ret

teclado:
	ld	bc,#0xF40E
	out	(c),c
	ld	bc,#0xF6C0
	out	(c),c
	ld	c,#0
	out	(c),c
	ld	bc,#0xF792
	out	(c),c
	ld	hl,#_tec
	ld	a,#0x40
1$:	ld	b,#0xF6
	out	(c),a
	ld	b,#0xF4
	in	e,(c)
	push	af
	ld	a,e
	cpl
	ld	(hl),a
	pop	af
	inc	hl
	inc	a
	cp	#0x4A
	jr	c,1$
	ld	bc,#0xF782
	out	(c),c
	ld	bc,#0xF600
	out	(c),c
	ret

; ---------------------------------------------------------------- musica y efectos (con el banco C7 puesto)
ceroz:	.db	0
; canal: 0-1 donde va, 2 pasos que quedan, 3 nota, 4-5 fotograma, 6-7 periodo, 8 bit tono, 9 bit ruido, 10-11 siguiente frase,
;        12 desliza, 13-14 efecto, 15 prioridad
_musica::ld	a,#0x3F
	ld	(regs+7),a
	xor	a
	ld	(paso),a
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
	ld	hl,#regs
	ld	(rper),hl
	ld	hl,#regs+8
	ld	(rvol),hl
	ld	b,#3
2$:	push	bc
	call	canal
	ld	de,#16
	add	ix,de
	pop	bc
	djnz	2$
	ld	hl,#regs+10		; al chip
	ld	d,#10
3$:	ld	b,#0xF4
	out	(c),d
	ld	bc,#0xF6C0
	out	(c),c
	ld	c,#0
	out	(c),c
	ld	b,#0xF4
	ld	a,(hl)
	out	(c),a
	ld	bc,#0xF680
	out	(c),c
	ld	c,#0
	out	(c),c
	dec	hl
	dec	d
	jp	p,3$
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
	ld	a,e			; ajuste con signo
	rla
	sbc	a,a
	ld	d,a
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
efecto:	ld	h,14 (ix)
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
sale:	ld	hl,(rper)		; C banderas, B ruido, DE periodo
	ld	(hl),e
	inc	hl
	ld	(hl),d
	inc	hl
	ld	(rper),hl
	ld	hl,(rvol)
	ld	a,c
	and	#15
	ld	(hl),a
	inc	hl
	ld	(rvol),hl
	ld	hl,#regs+7
	bit	5,c
	jr	nz,1$
	ld	a,8 (ix)
	xor	(hl)
	ld	(hl),a
1$:	bit	4,c
	ret	z
	ld	a,9 (ix)
	xor	(hl)
	ld	(hl),a
	ld	a,b
	ld	(regs+6),a
	ret

_sonido::				; void sonido(u8 n)
	push	ix
	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	de,#EFE
	add	hl,de
	di
	ld	bc,#0x7FC7
	out	(c),c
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
	add	a,a
	add	a,a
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
	jr	1$
9$:	ld	bc,#0x7FC0
	out	(c),c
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
	ld	bc,#0x7FC7
	out	(c),c
	ld	l,a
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
	ld	de,#16
	add	ix,de
	djnz	1$
9$:	ld	bc,#0x7FC0
	out	(c),c
	ei
	pop	ix
	ret

; ---------------------------------------------------------------- dibujos compilados
; void pon(u8 n): dibuja el numero n en la columna _px (bytes) y la linea _py, y lo apunta para borrarlo
_pon::	ld	l,a
	ld	h,#0
	add	hl,hl
	add	hl,hl
	add	hl,hl
	ld	de,#_SPR
	add	hl,de
	ex	de,hl			; DE = ficha
	ld	a,(_py)
	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	bc,(_ts)
	add	hl,bc
	ld	(ptab),hl
	ld	bc,(_lis)
	ld	a,l
	ld	(bc),a
	inc	bc
	ld	a,h
	ld	(bc),a
	inc	bc
	ld	a,(_px)
	ld	(bc),a
	inc	bc
	ld	(pcol),a
	ex	de,hl
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	a,(hl)			; banco
	inc	hl
	push	af
	ld	a,(hl)			; ancho y alto del borrado
	ld	(bc),a
	inc	bc
	inc	hl
	ld	a,(hl)
	ld	(bc),a
	inc	bc
	ld	(_lis),bc
	ex	de,hl
	pop	af
	ld	b,#0x7F
	ld	c,a
	di
	out	(c),c
	ld	bc,(pcol)		; B = 0
	ld	(svsp),sp		; la tabla de lineas se lee con pop: interrupciones cerradas y nada de push
	ld	sp,(ptab)
	jp	(hl)
; void borra(void): repone el fondo (banco C6) en lo apuntado desde _lis0 hasta _lis1
_borra::ld	a,#0xC6
	ld	(banco),a
	ld	bc,#0x7FC6
	out	(c),c
	ld	hl,(_lis0)
bo_1:	ld	de,(_lis1)
	ld	a,l
	cp	e
	jr	nz,bo_2
	ld	a,h
	cp	d
	jp	z,aC0
bo_2:	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	a,(hl)
	inc	hl
	ld	(pcol),a
	ld	a,#12			; ancho (hasta 12): cuantos LDI se saltan
	sub	(hl)
	inc	hl
	add	a,a
	add	a,#<bo_l
	ld	(bo_j+1),a
	ld	a,#>bo_l
	adc	a,#0
	ld	(bo_j+2),a
	ld	a,(hl)			; alto
	inc	hl
	push	hl
	ex	de,hl
bo_3:	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	push	hl
	ld	hl,(pcol)
	add	hl,de
	ld	d,h
	ld	e,l
	res	7,h
	set	6,h
bo_j:	jp	bo_l
bo_l:	.rept	12
	ldi
	.endm
	pop	hl
	dec	a
	jp	nz,bo_3
	pop	hl
	jp	bo_1
aC0:	ld	a,#0xC0			; vuelve el banco del juego
	ld	(banco),a
	ld	bc,#0x7FC0
	out	(c),c
	ret
pagina:	ld	(banco),a
	ld	b,#0x7F
	ld	c,a
	out	(c),c
	ret
; void baldosa(void): pinta en el fondo la baldosa _cs (33 bytes) en la columna _px, linea _py
_baldosa::
	ld	a,#0xC6
	call	pagina
	ld	a,(_py)
	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	de,#_tr0
	add	hl,de
	ld	(ptab),hl
	ld	hl,(_cs)
	ld	a,#11
1$:	push	hl
	ld	hl,(ptab)
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	(ptab),hl
	ld	hl,(_px)
	ld	h,#0
	add	hl,de
	res	7,h
	set	6,h
	ex	de,hl
	pop	hl
	ldi
	ldi
	ldi
	dec	a
	jr	nz,1$
	jp	aC0
; void aplica(void): fondo -> pantalla _ph (0x80 o 0xC0); void guarda(void): pantalla _ph -> fondo
_aplica::
	ld	a,#0xC6
	call	pagina
	ld	a,(_ph)
	ld	d,a
	ld	e,#0
	ld	hl,#0x4000
	jr	copia
_guarda::
	ld	a,#0xC6
	call	pagina
	ld	a,(_ph)
	ld	h,a
	ld	l,#0
	ld	de,#0x4000
copia:	ld	a,#64			; 64 x 256
1$:	push	af
	ld	b,#16
2$:	push	bc
	.rept	16
	ldi
	.endm
	pop	bc
	djnz	2$
	pop	af
	dec	a
	jr	nz,1$
	jp	aC0
; void deslz(void): descomprime _cs (banco _cb) en _cd. <127: n+1 sueltos; 127: fin; bit 7: repite (bit 6: distancia de 2 bytes)
_deslz::ld	a,(_cb)
	call	pagina
	ld	hl,(_cs)
	ld	de,(_cd)
1$:	ld	a,(hl)
	inc	hl
	cp	#127
	jp	z,aC0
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
	ld	c,(hl)			; largo de mas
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
	ld	c,(hl)			; distancia
	inc	hl
	ld	b,#0
	ld	a,(dl_t)
	bit	6,a
	jr	z,4$
	ld	b,(hl)
	inc	hl
4$:	ex	(sp),hl			; HL = largo, pila = origen
	push	hl
	ld	h,d
	ld	l,e
	or	a
	sbc	hl,bc
	pop	bc
	ldir
	pop	hl
	jr	1$
; void ordena(void): 192 lineas de 84 bytes seguidos en C000 -> pantalla 8000
_ordena::
	ld	hl,#_tr0
	ld	(ptab),hl
	ld	hl,#0xC000
	ld	a,#192
1$:	push	hl
	ld	hl,(ptab)
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	ld	(ptab),hl
	pop	hl
	ld	bc,#84
	ldir
	dec	a
	jr	nz,1$
	ret
; void rect(void): _rc columna, _ry linea, _rw ancho, _rh alto, _rv valor; en las dos pantallas
_rect::	ld	a,(_ry)
	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	de,#_tr0
	add	hl,de
	ld	a,(_rh)
	ld	b,a
1$:	push	bc
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	push	hl
	ld	hl,(_rc)
	ld	h,#0
	add	hl,de
	ld	d,h
	ld	e,l
	set	6,d
	ld	a,(_rw)
	ld	b,a
	ld	a,(_rv)
2$:	ld	(hl),a
	ld	(de),a
	inc	hl
	inc	de
	djnz	2$
	pop	hl
	pop	bc
	djnz	1$
	ret

; ---------------------------------------------------------------- letras: void letra(u8 c) en _lx (byte), _ly, tinta _lt, _lh alto; en las dos pantallas
_letra::sub	#32
	cp	#59
	ret	nc
	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	de,#fuente
	add	hl,de
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	push	de
	ld	a,(_ly)
	ld	l,a
	ld	h,#0
	add	hl,hl
	ld	de,#_tr0
	add	hl,de
	ld	(ptab),hl
	pop	hl
	add	hl,hl
	ld	b,#5
1$:	push	bc
	xor	a
	add	hl,hl
	rla
	add	hl,hl
	rla
	add	hl,hl
	rla
	push	hl
	add	a,a
	ld	c,a
	ld	b,#0
	ld	hl,#mascl
	add	hl,bc
	ld	a,(_lt)
	ld	c,a
	and	(hl)
	ld	d,a
	inc	hl
	ld	a,c
	and	(hl)
	ld	e,a
	ld	a,(_lh)
	ld	b,a
2$:	ld	hl,(ptab)
	ld	a,(_lx)
	add	a,(hl)
	ld	c,a
	inc	hl
	ld	a,(hl)
	adc	a,#0
	inc	hl
	ld	(ptab),hl
	ld	h,a
	ld	l,c
	ld	(hl),d
	inc	hl
	ld	(hl),e
	set	6,h
	ld	(hl),e
	dec	hl
	ld	(hl),d
	djnz	2$
	pop	hl
	pop	bc
	djnz	1$
	ret

_crtcreg::			; void crtcreg(u8 registro, u8 valor)
	ld	bc,#0xBC00
	out	(c),a
	inc	b
	out	(c),l
	ret
_crtc12::ld	bc,#0xBC0C		; void crtc12(u8 v): que pantalla se ve
	out	(c),c
	inc	b
	out	(c),a
	ret
_borde::ld	bc,#0x7F10		; void borde(u8 color del chip)
	out	(c),c
	or	#0x40
	out	(c),a
	ret
_tinta::ld	b,#0x7F			; void tinta(u8 n, u8 color)
	out	(c),a
	ld	a,l
	or	#0x40
	out	(c),a
	ret
	.include "datos.inc"

	.area _DATA
banco:	.ds	1
n6:	.ds	1
_tics::	.ds	2
_tec::	.ds	10
ch0:	.ds	48
_regs::
regs:	.ds	11
paso:	.ds	1
tcont:	.ds	1
tempo:	.ds	1
rper:	.ds	2
rvol:	.ds	2
_tema::	.ds	1
_baja::	.ds	1
_px::	.ds	1
_py::	.ds	1
pcol:	.ds	2
ptab:	.ds	2
dl_t:	.ds	1
_cs::	.ds	2
_cd::	.ds	2
_cb::	.ds	1
_ph::	.ds	1
_rc::	.ds	1
_ry::	.ds	1
_rw::	.ds	1
_rh::	.ds	1
_rv::	.ds	1
_lx::	.ds	1
_ly::	.ds	1
_lt::	.ds	1
_lh::	.ds	1
_ts::	.ds	2
_lis::	.ds	2
_lis0::	.ds	2
_lis1::	.ds	2
_tr0::	.ds	384
_tr1::	.ds	384
