; Motor de El Roningasa Ronin para el Commodore 64: arranque, interrupciones, multiplexor de sprites, dibujo del fondo, teclado y descompresor.
; La pantalla va en el banco 3: matriz C000, sprites C400-DFFF, puntos E000. Se trabaja con $01 = $35: ni BASIC ni KERNAL, solo RAM y los chips.
	.include "zeropage.inc"
	.include "datos.inc"
	.import _main, _sid_init, sid_toca, sid_nmi, __BSS_RUN__, __BSS_SIZE__
	.importzp digi
	.export _cell, _solid, _supp, _pieza, _letra, _llena, _deslz, _leetec, _espera, _monta, _apaga, _enciende, _ponfilas, _ocioso
.ifndef PRUEBA
	.export __STARTUP__ : absolute = 1
.endif
	.export _tics, _tec, _joy, _g, _paleta, _paletah, _vx, _vy, _vp, _vc, _vn, _zl, _zv, _nz, _modo0
	.exportzp _ax, _ay, _cs, _cd, _px, _pl, _ph, _pt, _lx, _ly, _la, _lw, _lh, _lv
PANT = $C000
COLO = $D800
PUNT = $E000
FINAL = 250			; linea del trabajo de cada fotograma
	.zeropage
_ax:	.res 1
_ay:	.res 1
_cs:	.res 2
_cd:	.res 2
_px:	.res 1			; casilla: columna, linea, alto y numero
_pl:	.res 1
_ph:	.res 1
_pt:	.res 1
_lx:	.res 1			; letra o caja: columna, fila, color, ancho, alto, puntos
_ly:	.res 1
_la:	.res 1
_lw:	.res 1
_lh:	.res 1
_lv:	.res 1
u0:	.res 1
u1:	.res 1
u2:	.res 1
ev:	.res 1			; suceso que toca (en la lista que se ve)
iq:	.res 1
ir:	.res 1
	.bss
_tics:	.res 2
_tec:	.res 8
_joy:	.res 1
_paleta: .res 32
_paletah: .res 32
_vx:	.res 40			; sprites que se quieren ver: x (sin los 64 del margen), y, bloque, color (128 = multicolor)
_vy:	.res 40
_vp:	.res 40
_vc:	.res 40
_vn:	.res 1
_zl:	.res 4			; cambios de modo: linea y valor de D016
_zv:	.res 4
_nz:	.res 1
_modo0:	.res 1			; modo de arriba
listo:	.res 1
base:	.res 1			; lista que se ve: 0 o 64
seis:	.res 1
ntsc:	.res 1
	.segment "BAJO"			; 0200-06FF: no hace falta que empiece a cero
usan:	.res 128		; por lista: que sprites se encienden (solo el primero de cada mitad)
modos:	.res 128
e_li:	.res 128		; sucesos: linea, sprite (128 = modo, 255 = fin), x, x alta, y, bloque, color, multicolor
e_hw:	.res 128
e_x:	.res 128
e_xh:	.res 128
e_y:	.res 128
e_p:	.res 128
e_c:	.res 128
	.bss
ord:	.res 40
hasta:	.res 8
	.align 32
_g:	.res 480		; el nivel: 15 filas de 32
	.segment "STARTUP"
.ifndef PRUEBA
	sei
	cld
	ldx #$FF
	txs
	lda #$35
	sta $01
	lda #$7F
	sta $DC0D
	sta $DD0D
	lda $DC0D
	lda $DD0D
	lda #0			; colores de la portada
	sta $D020
	sta $D021
	ldx #0
@c:	lda COLP,x
	sta COLO,x
	lda COLP+$100,x
	sta COLO+$100,x
	lda COLP+$200,x
	sta COLO+$200,x
	lda COLP+$2E8,x
	sta COLO+$2E8,x
	inx
	bne @c
	lda #<__BSS_RUN__	; variables a cero
	sta _cd
	lda #>__BSS_RUN__
	sta _cd+1
	ldx #>(__BSS_SIZE__+255)
	lda #0
	tay
@z:	sta (_cd),y
	iny
	bne @z
	inc _cd+1
	dex
	bne @z
	lda #<$0800		; pila del C: 0700-07FF
	sta sp
	lda #>$0800
	sta sp+1
	lda $DD00
	and #$FC
	sta $DD00
	lda #$08
	sta $D018
	lda #$18
	sta $D016
	sta _modo0
	lda #0
	sta $D015
	sta $D017
	sta $D01B
	sta $D01D
	lda #SPIEL
	sta $D025
	lda #SSOMBRA
	sta $D026
	lda #$FF
	sta $DC02
	lda #0
	sta $DC03
@n:	lda $D012		; NTSC: no pasa de la linea 262
@m:	cmp $D012
	beq @m
	bmi @n1
@n1:	lda $D011
	bpl @n1
@n2:	lda $D012
	sta u0
@n3:	lda $D011
	bpl @n4
	lda $D012
	cmp u0
	bcc @n3
	sta u0
	jmp @n3
@n4:	lda u0
	cmp #$20
	bcs :+
	inc ntsc
:	jsr _sid_init
	ldx #0			; las dos listas, vacias
	stx ev
	jsr vacia
	ldx #64
	jsr vacia
	lda #<irq
	sta $FFFE
	lda #>irq
	sta $FFFF
	lda #<sid_nmi
	sta $FFFA
	lda #>sid_nmi
	sta $FFFB
	lda #$3B
	sta $D011
	lda #FINAL
	sta $D012
	lda #1
	sta $D01A
	sta $D019
	cli
	jsr _main
:	jmp :-
.endif
vacia:	lda #FINAL
	sta e_li,x
	lda #255
	sta e_hw,x
	lda #0
	sta usan,x
	lda #$18
	sta modos,x
	rts
	.code
; ---------------------------------------------------------------- interrupcion de linea
bitv:	.byte 1,2,4,8,16,32,64,128
nbit:	.byte 254,253,251,247,239,223,191,127
irq:	pha
	txa
	pha
	tya
	pha
	lda #1
	sta $D019
uno:	ldx ev
	ldy e_hw,x
	bpl @spr
	iny
	beq marco
	lda e_p,x		; cambio de modo
	sta $D016
	jmp @sig
@spr:	jsr pon
@sig:	inc ev
.ifndef PRUEBA
	bit $D011		; pasada la linea 255 todo es ya tarde: si se dejara para la siguiente vuelta, la musica perderia un compas
	bmi uno
.endif
	lda e_li+1,x
	sec
	sbc $D012
	bcc uno			; ya ha pasado o esta encima: seguido
	cmp #3
	bcc uno
	lda e_li+1,x
	sta $D012
sale:	pla
	tay
	pla
	tax
	pla
	rti
pon:	lda e_c,x		; sprite Y con los datos del suceso X
	sta $D027,y
	asl
	lda $D01C
	and nbit,y
	bcc :+
	ora bitv,y
:	sta $D01C
	lda $D010
	and nbit,y
	sta iq
	lda e_xh,x
	beq :+
	lda bitv,y
:	ora iq
	sta $D010
	lda e_p,x
	sta PANT+$3F8,y
	tya
	asl
	tay
	lda e_x,x
	sta $D000,y
	lda e_y,x
	sta $D001,y
	rts
; una vez por fotograma, al salir de la zona visible
marco:	lda listo
	beq :+
	lda base
	eor #64
	sta base
	lda #0
	sta listo
:	ldx base
	lda usan,x
	sta $D015
	lda modos,x
	sta $D016
@l:	lda e_li,x
	bne @ya
	ldy e_hw,x
	jsr pon
	inx
	bne @l
@ya:	stx ev
	sta $D012
	lda ntsc		; 60 Hz: uno de cada seis no cuenta
	beq @si
	inc seis
	lda seis
	cmp #6
	bcc @si
	lda #0
	sta seis
	jmp sale
@si:	inc _tics
	bne :+
	inc _tics+1
:	cld
	jsr sid_toca
	jmp sale
; ---------------------------------------------------------------- prepara la lista de sucesos: los 3 primeros sprites son fijos; los demas se reparten los otros 5
.ifdef PRUEBA
	.export _e_li = e_li, _ultima, _mototab
_mototab: ldx #0
	jsr vacia
	ldx #64
	jmp vacia
	.export _unairq, _ponev
_ponev:	sta ev
	lda #0			; _monta de prueba ya ha cambiado de lista: que marco no la cambie otra vez
	sta listo
	rts
_unairq: lda #>vuelve		; como si llegara la interrupcion
	pha
	lda #<vuelve
	pha
	php
	jmp irq
vuelve:	rts
_ultima: ldx #0
	lda base
	rts
_monta:	lda base			; sin interrupcion: se ensena la lista en cuanto esta
	eor #64
	sta base
	eor #64
	jmp mon1
.else
_monta:	lda listo
	bne _monta
.endif
	lda base
mon1:	eor #64
	sta u2			; donde se escribe
	tax
	lda _modo0
	sta modos,x
	lda #0
	sta u0			; sprites encendidos
	ldy #0
@fij:	cpy _vn
	bcs @cero
	cpy #3
	bcs @ord
	lda _vy,y
	beq :+
	lda #0
	sta e_li,x
	tya
	sta e_hw,x
	jsr copia
	lda bitv,y
	ora u0
	sta u0
	inx
:	iny
	bne @fij
@cero:	stx u1
	lda #0
	sta iord
	jmp @mete0
@ord:	stx u1
	ldx #0			; ordena por altura, metiendo cada uno en su sitio
	ldy #3
@o1:	cpy _vn
	bcs @o9
	lda _vy,y
	stx iord
@o2:	cpx #0
	beq @o3
	sty iy
	ldy ord-1,x
	cmp _vy,y
	bcs @o4
	pha
	tya
	sta ord,x
	pla
	ldy iy
	dex
	jmp @o2
@o4:	ldy iy
@o3:	tya
	sta ord,x
	ldx iord
	inx
	iny
	bne @o1
@o9:	stx iord
@mete0:	lda #0
	sta ik			; cuantos van repartidos
	sta ip
	sta iz
	lda #3
	sta ih
@m1:	lda ip
	cmp iord
	bcs @fin
	tax
	inc ip
	ldy ord,x
	ldx ih
	lda ik
	cmp #5
	bcs @m2
	lda #0
	beq @m3
@m2:	lda hasta,x		; tiene que haber acabado el de antes
	clc
	adc #2
	cmp _vy,y
	bcs @m1
	lda hasta,x
@m3:	jsr zonas
	ldx u1
	sta e_li,x
	lda ih
	sta e_hw,x
	jsr copia
	inc u1
	ldx ih
	lda _vy,y
	clc
	adc #21
	sta hasta,x
	lda bitv,x
	ora u0
	sta u0
	inc ik
	inx
	cpx #8
	bcc :+
	ldx #3
:	stx ih
	jmp @m1
@fin:	lda #FINAL-1
	jsr zonas
	ldx u1
	lda #FINAL
	sta e_li,x
	lda #255
	sta e_hw,x
	ldx u2
	lda u0
	sta usan,x
	lda #1
	sta listo
	rts
zonas:	sta ia			; antes de la linea A, los cambios de modo que toquen. Conserva A e Y
	ldx iz
	cpx _nz
	bcs @r
	lda _zl,x
	cmp ia
	bcs @r
	ldx u1
	sta e_li,x
	lda #128
	sta e_hw,x
	ldx iz
	lda _zv,x
	ldx u1
	sta e_p,x
	inc u1
	inc iz
	lda ia
	jmp zonas
@r:	lda ia
	rts
copia:	lda _vx,y		; sprite pedido Y al suceso X
	clc
	adc #64
	sta e_x,x
	lda #0
	rol
	sta e_xh,x
	lda _vy,y
	sta e_y,x
	lda _vp,y
	sta e_p,x
	lda _vc,y
	sta e_c,x
	rts
	.bss
iord:	.res 1
iy:	.res 1
ik:	.res 1
ip:	.res 1
iz:	.res 1
ih:	.res 1
ia:	.res 1
	.code
; ---------------------------------------------------------------- espera a que cambie el reloj (AX = desde)
.ifdef PRUEBA
_espera: inc _tics
	rts
.else
_espera: cmp _tics
	beq _espera
.endif
_ocioso: rts
_apaga:	lda #$2B
	sta $D011
	rts
_enciende: lda #$3B
	sta $D011
	rts
; ---------------------------------------------------------------- teclado y joysticks (1 = pulsado)
_leetec:
.ifdef PRUEBA
	rts
.endif
	lda #$FF
	sta $DC00
	lda $DC00
	eor #$FF
	and #31
	sta _joy
	lda $DC01
	eor #$FF
	and #31
	beq @tec
@jo:	ora _joy		; el del puerto 1 se confunde con las teclas: si se mueve, no se leen
	sta _joy
	ldx #7
	lda #0
:	sta _tec,x
	dex
	bpl :-
	rts
@tec:	ldx #7
@l:	lda nbit,x
	sta $DC00
:	lda $DC01
	cmp $DC01
	bne :-
	eor #$FF
	sta _tec,x
	dex
	bpl @l
	lda #$FF
	sta $DC00
	lda $DC01		; si el joystick del puerto 1 se ha movido mientras se leia, las teclas no valen
	eor #$FF
	and #31
	bne @jo
	rts
; ---------------------------------------------------------------- que hay en la casilla (_ax, _ay). Fuera, pared
filal:	.repeat 15,I
	.byte <(_g+I*32)
	.endrepeat
filah:	.repeat 15,I
	.byte >(_g+I*32)
	.endrepeat
_cell:	ldy _ay
	cpy #15
	bcs @f
	lda filal,y
	sta u0
	lda filah,y
	sta u1
	ldy _ax
	cpy #28
	bcs @f
	lda (u0),y
	ldx #0
	rts
@f:	lda #'='
	ldx #0
	rts
_solid:	jsr _cell
es:	cmp #'#'
	beq @s
	cmp #'='
	beq @s
	cmp #'r'
	beq @s
	cmp #'x'
	beq @s
	lda #0
	rts
@s:	lda #1
	rts
_supp:	jsr _cell		; se sostiene: escalera, cuerda o algo debajo
	cmp #'H'
	beq @s
	cmp #'-'
	beq @s
	inc _ay
	jsr _cell
	dec _ay
	cmp #'H'
	bne es
@s:	lda #1
	rts
; ---------------------------------------------------------------- casilla _pt en la columna _px, linea _pl, alto _ph
puntl:	.repeat 25,I
	.byte <(PUNT+I*320)
	.endrepeat
punth:	.repeat 25,I
	.byte >(PUNT+I*320)
	.endrepeat
matl:	.repeat 25,I
	.byte <(PANT+I*40)
	.endrepeat
math:	.repeat 25,I
	.byte >(PANT+I*40)
	.endrepeat
donde:	lda #0			; _cd = puntos del cuadro (X = fila, A <- columna)
	sta _cd+1
	tya
	asl
	asl
	rol _cd+1
	asl
	rol _cd+1
	clc
	adc puntl,x
	sta _cd
	lda _cd+1
	adc punth,x
	sta _cd+1
	rts
_pieza:	lda _pl
	lsr
	lsr
	lsr
	tax
	stx u2
	ldy _px
	jsr donde
	lda _pl
	and #7
	sta u0
	ldy _pt
	lda baldl,y
	sec
	sbc u0
	sta _cs
	lda baldh,y
	sbc #0
	sta _cs+1
	lda u0
	tay
	clc
	adc _ph
	sta u1			; hasta donde
@l:	lda (_cs),y
	sta (_cd),y
	iny
	cpy u1
	beq @co
	cpy #8
	bne @l
	lda _cd			; al cuadro de debajo
	clc
	adc #<312
	sta _cd
	lda _cd+1
	adc #>312
	sta _cd+1
	jmp @l
@co:	lda u0			; colores: detras de las 12 lineas
	clc
	adc #12
	tay
	jsr tinta
	inc u2
	lda _ph
	cmp #12
	bcs tinta
	rts
tinta:	lda (_cs),y
	cmp #255
	beq @no
	tax
	lda _paletah,x
	sta _cd
	iny
	lda (_cs),y
	tax
	lda _paleta,x
	ora _cd
	pha
	iny
	lda (_cs),y
	tax
	lda _paleta,x
	pha
	iny
	sty _cd
	ldx u2
	ldy _px
	lda matl,x
	sta u0
	lda math,x
	jmp @p
@no:	iny
	iny
	iny
	rts
@p:	sta u1			; ojo: u0 y u1 se vuelven a usar aqui
	clc
	adc #>(COLO-PANT)
	sta ch
	lda u0
	sta ch-1
	pla
cw:	sta $FFFF,y
ch = cw+2
	pla
	sta (u0),y
	ldy _cd
	rts
; ---------------------------------------------------------------- letra A (32-95) en _lx, _ly con el color _la; pasa a la columna siguiente
_letra:	sec
	sbc #32
	sta u0
	lda #0
	sta _cs+1
	lda u0
	asl
	asl
	rol _cs+1
	asl
	rol _cs+1
	clc
	adc #<_LETRAS
	sta _cs
	lda _cs+1
	adc #>_LETRAS
	sta _cs+1
	ldx _ly
	ldy _lx
	jsr donde
	ldy #7
:	lda (_cs),y
	sta (_cd),y
	dey
	bpl :-
	ldx _ly
	lda matl,x
	sta _cd
	lda math,x
	sta _cd+1
	ldy _lx
	lda _la
	sta (_cd),y
	inc _lx
	rts
; ---------------------------------------------------------------- llena _lw x _lh cuadros desde _lx, _ly con los puntos _lv y el color _la
_llena:	lda _lh
	beq @r
	ldx _ly
	lda matl,x
	sta _cd
	lda math,x
	sta _cd+1
	lda _lx
	clc
	adc _lw
	tay
	ldx _lw
	lda _la
:	dey
	sta (_cd),y
	dex
	bne :-
	ldx _ly
	ldy _lx
	jsr donde
	ldx _lw
@c:	ldy #7
	lda _lv
:	sta (_cd),y
	dey
	bpl :-
	lda _cd
	clc
	adc #8
	sta _cd
	bcc :+
	inc _cd+1
:	dex
	bne @c
	inc _ly
	dec _lh
	jmp _llena
@r:	rts
; ---------------------------------------------------------------- pasa el nivel de 420 letras seguidas (en _cs) a las filas de 32
_ponfilas:
	ldx #0
@f:	lda filal,x
	sta _cd
	lda filah,x
	sta _cd+1
	ldy #27
:	lda (_cs),y
	sta (_cd),y
	dey
	bpl :-
	lda _cs
	clc
	adc #28
	sta _cs
	bcc :+
	inc _cs+1
:	inx
	cpx #15
	bne @f
	rts
	.include "deslz.inc"
	.rodata
	.include "datosb.inc"
