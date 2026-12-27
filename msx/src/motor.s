; El Roningasa Ronin, MSX: arranque del cartucho, interrupcion, VDP, mandos y descompresor.
; Pantalla 2 con la tabla de nombres seguida (0-255 en cada tercio): cada cuadro tiene sus puntos (0000) y sus colores (2000).
; Entre byte y byte hacia el VDP pasan siempre 29 ciclos o mas: es lo que pide un MSX1 con la pantalla encendida.
	.module motor
	.globl	_main
_tema	== 0xC000
_baja	== 0xC001
ay_paso	= 0xC002
ay_son	= 0xC005
ay_tema	= 0xC008
ENASLT	= 0x0024
RSLREG	= 0x0138
INIGRP	= 0x0072
H_TIMI	= 0xFD9F
	.area _DATA
_tics::	.ds	2
_tec::	.ds	9
_joy::	.ds	1
_cs::	.ds	2
_cd::	.ds	2
_tope::	.ds	2
_rc::	.ds	1
_ry::	.ds	1
_rh::	.ds	1
_pares::.ds	48			; los dos colores de cada pareja, ya con los del nivel
hz60:	.ds	1			; 0 en 50 Hz; si no, cuenta de 6 a 1
suena:	.ds	1
buf:	.ds	32
lzo:	.ds	2
lzn:	.ds	2
_ly::	.ds	1
_lt::	.ds	1
_bb::	.ds	336
	.area _CODE
	.ascii	"AB"
	.dw	inicio,0,0,0,0,0,0
inicio:	di
	ld	sp,#0xF380
	call	RSLREG			; la pagina 2, a la misma ranura que esta
	rrca
	rrca
	and	#3
	ld	c,a
	ld	b,#0
	ld	hl,#0xFCC1
	add	hl,bc
	ld	a,(hl)
	and	#0x80
	or	c
	ld	c,a
	inc	hl
	inc	hl
	inc	hl
	inc	hl
	ld	a,(hl)
	and	#0x0C
	or	c
	ld	h,#0x80
	call	ENASLT
	di
	ld	hl,#0xC000		; RAM a cero, menos la pila
	ld	de,#0xC001
	ld	bc,#0x32FF
	ld	(hl),l
	ldir
	ld	hl,#0x010F		; tinta 15, fondo 1, borde 1
	ld	(0xF3E9),hl
	ld	a,h
	ld	(0xF3EB),a
	xor	a
	ld	(0xF3DB),a		; sin chasquido de teclas
	call	INIGRP
	call	_apaga
	ld	hl,#_RAMLZ		; la musica, las posturas y las casillas pasan por la memoria del VDP para descomprimirse en la RAM
	ld	(_cs),hl
	ld	h,#0
	ld	l,h
	ld	(_cd),hl
	dec	hl
	ld	(_tope),hl
	call	_deslz
	ld	hl,#0
	ld	de,#0xC002
	ld	bc,#LARGO
	call	lee
	di
	ld	a,(0x002D)		; 50 o 60 Hz: en un MSX1 lo dice la BIOS; en los demas, el registro 9
	or	a
	jr	nz,1$
	ld	a,(0x002B)
	rlca
	jr	2$
1$:	ld	a,(0xFFE8)
	rrca
2$:	and	#1
	jr	nz,3$
	ld	a,#6
	ld	(hz60),a
3$:	ld	a,#1
	ld	(suena),a
	ld	a,#0xC3
	ld	(H_TIMI),a
	ld	hl,#_isr
	ld	(H_TIMI+1),hl
	ei
	jp	_main

; ---------- 50 veces por segundo (la BIOS ya ha guardado los registros y leido el estado del VDP)
_isr::	push	af
	ld	hl,#hz60
	ld	a,(hl)
	or	a
	jr	z,2$
	dec	(hl)
	jr	nz,2$
	ld	(hl),#6			; a 60 Hz, una de cada seis no cuenta
	jr	9$
2$:	ld	hl,(_tics)
	inc	hl
	ld	(_tics),hl
	ld	a,(suena)
	or	a
	call	nz,ay_paso
	ld	c,#0x0F			; los dos joysticks
	call	palanca
	ld	b,a
	ld	c,#0x4F
	call	palanca
	or	b
	ld	(_joy),a
9$:	pop	af
	ret
palanca:ld	a,#15
	out	(0xA0),a
	in	a,(0xA2)
	and	#0x80
	or	c
	out	(0xA1),a
	ld	a,#14
	out	(0xA0),a
	in	a,(0xA2)
	cpl
	and	#0x3F
	ret

_leetec::ld	hl,#_tec		; las nueve filas del teclado
	ld	bc,#0x0900
1$:	di
	in	a,(0xAA)
	and	#0xF0
	or	c
	out	(0xAA),a
	in	a,(0xA9)
	ei
	cpl
	ld	(hl),a
	inc	hl
	inc	c
	djnz	1$
	ret

_sonido::di
	call	ay_son
	ei
	ret
_pontema::di
	call	ay_tema
	ei
	ret
_espera::ex	de,hl
1$:	ld	hl,(_tics)		; void espera(u16 desde): hasta que pase un cincuentavo
	or	a
	sbc	hl,de
	ret	nz
	halt
	jr	1$

; ---------- VDP
_apaga::ld	a,#0xA2
	.db	0x01			; ld bc,nn: se salta lo siguiente
_enciende::
	ld	a,#0xE2
	di
	out	(0x99),a
	ld	a,#0x81
	ei
	out	(0x99),a
	ret
dir:	ld	a,l			; HL = direccion para escribir
	di
	out	(0x99),a
	ld	a,h
	and	#0x3F
	or	#0x40
	ei
	out	(0x99),a
	ret
_vcopia::ld	b,a			; void vcopia(u8 n): n bytes (0 = 256) de cs a la direccion cd
	ld	hl,(_cd)
	call	dir
	ld	hl,(_cs)
	ld	c,#0x98
1$:	outi
	jp	nz,1$
	ret
_vrell::ld	c,a			; void vrell(u8 v,u8 n): n veces v (0 = 256) desde la direccion cd
	ld	b,l
	ld	hl,(_cd)
	call	dir
1$:	ld	a,c
	out	(0x98),a
	nop
	djnz	1$
	ret
lee:	ld	a,l			; BC bytes de la VRAM HL a la RAM DE
	di
	out	(0x99),a
	ld	a,h
	and	#0x3F
	ei
	out	(0x99),a
	ex	(sp),hl
	ex	(sp),hl
1$:	in	a,(0x98)
	ld	(de),a
	inc	de
	dec	bc
	ld	a,b
	or	c
	jr	nz,1$
	ret
_vlee::	ex	de,hl
	ld	hl,(_cs)		; void vlee(u16 n): de la VRAM cs a la RAM cd
	ld	b,d
	ld	c,e
	ld	de,(_cd)
	jr	lee

_colum::or	a			; void colum(u8 base): rh lineas de una columna de 8 puntos en rc,ry. 0 = puntos, 0x20 = numeros de pareja
	ex	af,af'
	ld	a,(_ry)
	ld	c,a
	rrca
	rrca
	rrca
	and	#0x1F
	ld	h,a
	ld	a,(_rc)
	add	a,a
	add	a,a
	add	a,a
	ld	l,a
	ld	a,c
	and	#7
	or	l
	ld	l,a
	ld	de,(_cs)
	ld	a,(_rh)
	ld	b,a
	ex	af,af'
	jr	nz,5$
1$:	call	dir
2$:	ld	a,(de)
	out	(0x98),a
	inc	de
	inc	l
	dec	b
	ret	z
	ld	a,l
	and	#7
	jp	nz,2$
	ld	a,l			; al cuadro de abajo
	sub	#8
	ld	l,a
	inc	h
	jr	1$
5$:	set	5,h
6$:	call	dir
7$:	ld	a,(de)
	inc	de
	push	hl
	ld	hl,#_pares
	add	a,l
	ld	l,a
	jr	nc,8$
	inc	h
8$:	ld	a,(hl)
	pop	hl
	out	(0x98),a
	inc	l
	dec	b
	ret	z
	ld	a,l
	and	#7
	jp	nz,7$
	ld	a,l
	sub	#8
	ld	l,a
	inc	h
	jr	6$

; ---------- descomprime de cs a la VRAM, desde cd y sin pasar de tope (hace falta la pantalla apagada: luego se vera)
; <127: n+1 bytes sueltos; 127: fin; si no, bits 0-5 largo - 2 (63: sigue otro byte), bit 6 distancia de dos bytes
_deslz::ld	hl,(_cs)
	ld	de,(_cd)
1$:	push	hl
	ld	hl,(_tope)
	or	a
	sbc	hl,de
	pop	hl
	ret	c
	ld	a,(hl)
	inc	hl
	cp	#127
	ret	z
	jr	nc,3$
	inc	a
	ld	b,a
	ex	de,hl
	call	dir
	ex	de,hl
2$:	ld	a,(hl)
	out	(0x98),a
	inc	hl
	inc	de
	djnz	2$
	jr	1$
3$:	push	af
	and	#63
	ld	c,a
	ld	b,#0
	cp	#63
	jr	nz,4$
	add	a,(hl)
	inc	hl
	ld	c,a
	jr	nc,4$
	inc	b
4$:	inc	bc
	inc	bc
	pop	af
	push	bc			; largo
	ld	c,(hl)
	inc	hl
	ld	b,#0
	bit	6,a
	jr	z,5$
	ld	b,(hl)
	inc	hl
5$:	ex	(sp),hl			; HL = largo, en la pila lo comprimido
	push	hl
	ld	l,e
	ld	h,d
	or	a
	sbc	hl,bc			; de donde se copia
	pop	bc
	ld	(lzn),bc		; a trozos: se leen a la RAM y se escriben de una vez
	or	a
	ex	de,hl
	sbc	hl,de
	ex	de,hl			; DE = distancia
	add	hl,de
	ld	(lzo),de
	ex	de,hl			; DE = destino
6$:	ld	hl,(lzo)		; C = lo menor de 32, la distancia y lo que queda
	ld	c,#32
	ld	a,h
	or	a
	jr	nz,7$
	ld	a,l
	cp	c
	jr	nc,7$
	ld	c,a
7$:	ld	a,(lzn+1)
	or	a
	jr	nz,8$
	ld	a,(lzn)
	cp	c
	jr	nc,8$
	ld	c,a
8$:	push	de
	ex	de,hl
	or	a
	sbc	hl,de
	ld	a,l
	di
	out	(0x99),a
	ld	a,h
	and	#0x3F
	ei
	out	(0x99),a
	ld	b,c
	push	bc
	ld	c,#0x98
	ld	hl,#buf
9$:	ini
	jp	nz,9$
	pop	bc
	pop	hl
	push	hl
	call	dir
	push	bc
	ld	c,#0x98
	ld	hl,#buf
10$:	outi
	jp	nz,10$
	pop	bc
	ld	b,#0
	pop	hl
	add	hl,bc
	ex	de,hl			; DE = destino
	ld	hl,(lzo)		; si ya se ha repetido entero, la proxima vez se copia el doble
	or	a
	sbc	hl,bc
	jr	nz,11$
	ld	hl,(lzo)
	add	hl,hl
	ld	(lzo),hl
11$:	ld	hl,(lzn)
	or	a
	sbc	hl,bc
	ld	(lzn),hl
	jr	nz,6$
	pop	hl
	jp	1$

_negro::ld	hl,#0			; las dos tablas en negro; solo con la pantalla apagada, que entonces el VDP no necesita tanta espera
	ld	e,l
	call	1$
	ld	h,#0x20
	ld	e,#0xF1
1$:	call	dir
	ld	a,e
	ld	c,#6
	ld	b,#0
2$:	out	(0x98),a
	nop
	out	(0x98),a
	nop
	out	(0x98),a
	nop
	out	(0x98),a
	djnz	2$
	dec	c
	jr	nz,2$
	ret
_cero::	ld	hl,#_bb			; la memoria donde se compone el Shogun
	ld	de,#_bb+1
	ld	bc,#335
	ld	(hl),#0
	ldir
	ret

_letra::ld	e,a			; void letra(u8 c,u8 x): en la fila ly, con el color lt arriba y su sombra abajo
	ld	a,l
	add	a,a
	add	a,a
	add	a,a
	ld	l,a
	ld	a,(_ly)
	ld	h,a
	push	hl
	ld	a,e
	ld	b,#4
	ld	hl,#cuales
1$:	cp	(hl)
	jr	z,5$
	inc	hl
	djnz	1$
	sub	#32
	add	a,a
	ld	c,a
	ld	hl,#_FUENTE
	add	hl,bc
	ld	a,(hl)
	inc	hl
	ld	h,(hl)
	ld	l,a
	add	hl,hl
	ld	de,#buf
	ld	b,#5
2$:	xor	a			; cada punto de los 3 x 5, a dos de ancho; las filas 1 y 3, dobles
	add	hl,hl
	jr	nc,3$
	or	#0x60
3$:	add	hl,hl
	jr	nc,4$
	or	#0x18
4$:	add	hl,hl
	jr	nc,41$
	or	#0x06
41$:	ld	(de),a
	inc	de
	bit	0,b
	jr	nz,42$
	ld	(de),a
	inc	de
42$:	djnz	2$
	jr	6$
5$:	ld	a,#4
	sub	b
	ld	c,a			; x 7
	add	a,a
	add	a,a
	add	a,a
	sub	c
	ld	c,a
	ld	b,#0
	ld	hl,#_FINAS
	add	hl,bc
	ld	de,#buf
	ld	c,#7
	ldir
6$:	xor	a
	ld	(buf+7),a
	pop	hl
	call	dir
	push	hl
	ld	hl,#buf
	ld	bc,#0x0898
7$:	outi
	jp	nz,7$
	pop	hl
	set	5,h
	call	dir
	ld	a,(_lt)
	call	8$
	call	_som
8$:	ld	b,#4
9$:	out	(0x98),a
	nop
	djnz	9$
	ret
_som::	ld	c,a			; u8 som(u8 a): el color, en sombra
	rrca
	rrca
	rrca
	rrca
	and	#15
	ld	e,a
	ld	d,#0
	ld	hl,#sombra
	add	hl,de
	ld	a,c
	and	#15
	or	(hl)
	ret
sombra:	.db	0x00,0x10,0xC0,0x20,0x40,0x40,0x60,0x50,0x60,0x80,0xA0,0xA0,0xC0,0xD0,0xE0,0xE0
cuales:	.ascii	"MNVW"
	.include "datos.inc"
