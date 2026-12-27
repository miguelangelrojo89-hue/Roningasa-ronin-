; El Roningasa Ronin, MSX: musica y efectos del AY-3-8910. Se guarda comprimido y corre en la RAM, en C002, con sus datos detras.
; Es el reproductor del CPC (../../cpc/src/motor.s) con los puertos del MSX.
	.module ay
_tema	= 0xC000			; las comparte con motor.s
_baja	= 0xC001
	.area _CODE
	jp	_musica			; C002: un paso, en cada interrupcion
	jp	_sonido			; C005: efecto A
	jp	_pontema		; C008: tema A, 0 = callar
; canales: las mascaras del mezclador ya van puestas (tono, ruido)
ch0:	.db	0,0,0,0,0,0,0,0,1,8,0,0,0,0,0,0
	.db	0,0,0,0,0,0,0,0,2,16,0,0,0,0,0,0
	.db	0,0,0,0,0,0,0,0,4,32,0,0,0,0,0,0
regs:	.ds	11
paso:	.ds	1
tcont:	.ds	1
tempo:	.ds	1
rper:	.ds	2
rvol:	.ds	2
ceroz:	.db	0
; canal: 0-1 donde va, 2 pasos que quedan, 3 nota, 4-5 fotograma, 6-7 periodo, 8 bit tono, 9 bit ruido, 10-11 siguiente frase,
;        12 desliza, 13-14 efecto, 15 prioridad
_musica::ld	a,#0xBF		; los dos bits de arriba mandan en los puertos del joystick: siempre 10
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
3$:	ld	a,d
	out	(0xA0),a
	ld	a,(hl)
	out	(0xA1),a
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
9$:	pop	ix
	ret

_pontema::				; void pontema(u8 n): 0 = callar, 1-8 = tema
	push	ix
	ld	hl,#_tema
	ld	(hl),a
	or	a
	jr	z,9$
	dec	a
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
9$:	pop	ix
	ret

findatos::
	.include "aydatos.inc"
