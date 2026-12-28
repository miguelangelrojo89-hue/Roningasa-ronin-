; Motor de El Roningasa Ronin para el Oric-1 de 48 K y el Atmos: arranque, interrupcion, dibujo, teclado, joystick, musica y descompresor.
; La ROM solo se usa para cargar: despues manda el juego. Pantalla HIRES (A000), tres lineas de texto (BF68) y letras en 9800.
	.include "zeropage.inc"
	.import __BSS_RUN__, __BSS_SIZE__, __ALTO_RUN__, __ALTO_SIZE__, _main, _BALD, _DURA, _CARS, SPRL, SPRH, SPRW, SPRA
	.export _cell, _solid, _supp, _pieza, _letra, _llena, _deslz, _leetec, _espera, _cambia, _dibuja, _vaciad, _sonido, _pontema
	.export _tics, _tec, _joy, _joyt, _tema, _baja, _g, _vn, _vx, _vy, _buf, _nd
	.exportzp _ax, _ay, _cs, _cd, _px, _pl, _pt, _lx, _ly, _lw, _lh, _lv
.ifndef PRUEBA
	.export __STARTUP__ : absolute = 1
.endif
	.include "datos.inc"
PANT = $A000
TEXTO = $BB80
LETRA = $9800
Y0 = 10				; linea de la primera fila de casillas
VIA = $0300
NS = 25				; sprites
MAXD = 84			; casillas que se pueden rehacer de una vez
	.zeropage
_ax:	.res 1
_ay:	.res 1
_cs:	.res 2
_cd:	.res 2
_px:	.res 1			; casilla: columna de pantalla, linea y numero
_pl:	.res 1
_pt:	.res 1
_lx:	.res 1			; letra o caja: columna, linea, ancho, alto, valor
_ly:	.res 1
_lw:	.res 1
_lh:	.res 1
_lv:	.res 1
u0:	.res 1
u1:	.res 1
u2:	.res 1
p0:	.res 2
p1:	.res 2
p2:	.res 2
dp:	.res 2
nd:	.res 1			; casillas marcadas
_nd = nd
	.exportzp nd
	.exportzp _p_x, _p_y, _p_sx, _p_sy, _p_air, _p_jl, _p_prone, _p_swing, _p_ja, _p_face
	.exportzp _p_mx, _p_my, _nen, _state, _coins, _haskey, _hud, _msg, _fireq, _lvl
	.exportzp _cheat, _lives, _score, _rs, _coinstot, _boss, _bphase, _bst, _bt1, _bjt
	.exportzp _bjf, _batk, _bq, _bqt, _bmvc, _bwalk, _bflash, _bkind, _bshow, _bx0
	.exportzp _btx, _bhp, _bdir, _doorx, _doory, _fc, _ec, _wc, _escc, _pk
	.exportzp _nuevo, _enMenu, _musica, _cambioM, _k, _fin, _cuadros
si:	.res 1			; sprite, columna, fila, anchos y altos que quedan
sc:	.res 1
sr:	.res 1
sw:	.res 1
sh:	.res 1
sa:	.res 1
sy:	.res 1
sf:	.res 1
_p_x:	.res 1
_p_y:	.res 1
_p_sx:	.res 1
_p_sy:	.res 1
_p_air:	.res 1
_p_jl:	.res 1
_p_prone:	.res 1
_p_swing:	.res 1
_p_ja:	.res 1
_p_face:	.res 1
_p_mx:	.res 1
_p_my:	.res 1
_nen:	.res 1
_state:	.res 1
_coins:	.res 1
_haskey:	.res 1
_hud:	.res 1
_msg:	.res 1
_fireq:	.res 1
_lvl:	.res 1
_cheat:	.res 1
_lives:	.res 1
_score:	.res 2
_rs:	.res 2
_coinstot:	.res 2
_boss:	.res 1
_bphase:	.res 1
_bst:	.res 1
_bt1:	.res 1
_bjt:	.res 1
_bjf:	.res 1
_batk:	.res 1
_bq:	.res 1
_bqt:	.res 1
_bmvc:	.res 1
_bwalk:	.res 1
_bflash:	.res 1
_bkind:	.res 1
_bshow:	.res 1
_bx0:	.res 1
_btx:	.res 1
_bhp:	.res 1
_bdir:	.res 1
_doorx:	.res 1
_doory:	.res 1
_fc:	.res 1
_ec:	.res 1
_wc:	.res 1
_escc:	.res 1
_pk:	.res 1
_nuevo:	.res 1
_enMenu:	.res 1
_musica:	.res 1
_cambioM:	.res 1
_k:	.res 1
_fin:	.res 1
_cuadros:	.res 1
q0:	.res 2			; de la interrupcion
fc:	.res 1
fb:	.res 1
de:	.res 2
t0:	.res 1
t1:	.res 1
	.bss
_tics:	.res 2
_tec:	.res 8
_joy:	.res 1
_joyt:	.res 1			; 0 sin joystick, 1 PASE, 2 IJK
_buf:	.res MAXD*12		; donde se componen (y donde se abren los niveles)
	.segment "BAJO"
_vn:	.res NS			; lo que se quiere ver: dibujo (255 = nada), x con 6 de margen, y
_vx:	.res NS
_vy:	.res NS
	.segment "ALTO"
_g:	.res 512		; el nivel: 15 filas de 32
du:	.res 512		; a cada casilla marcada, su sitio en buf mas uno
on:	.res NS			; lo que se ve: dibujo, columna, y
oc:	.res NS
oy:	.res NS
dc:	.res MAXD+1		; casillas marcadas: columna y fila
dr:	.res MAXD+1
	.segment "STARTUP"
.ifndef PRUEBA
	sei
	cld
	ldx #$FF
	txs
	ldx #2			; variables a cero
	lda #0
:	sta 0,x
	inx
	bne :-
	lda #<__BSS_RUN__
	ldy #>__BSS_RUN__
	ldx #>(__BSS_SIZE__+255)
	jsr cero
	ldx #0			; el fondo de la pagina de la pila
	txa
:	sta $0100,x
	inx
	cpx #$C0
	bne :-
	lda #<__ALTO_RUN__
	ldy #>__ALTO_RUN__
	ldx #>(__ALTO_SIZE__+255)
	jsr cero
	lda #$00		; pila del C: hasta 02FF (la pagina 2 ya no la usa la ROM)
	sta sp
	lda #$03
	sta sp+1
	lda #$40		; pantalla negra
	ldx #0
@p:	sta PANT,x
	inx
	bne @p
	inc @p+2
	ldy @p+2
	cpy #$BF
	bne @p
@p2:	sta $BF00,x
	inx
	cpx #$40
	bne @p2
	lda #' '
	ldx #119
@t:	sta $BF68,x
	dex
	bpl @t
	lda #30			; y a alta resolucion: el ultimo caracter lo recuerda en cada cuadro
	sta $BFDF
	lda $FFFE		; la interrupcion salta a la pagina 2, a un sitio distinto en el Oric-1 y en el Atmos: lo dice la propia ROM
	sta p0
	lda $FFFF
	sta p0+1
	ldy #0
	lda #$4C
	sta (p0),y
	iny
	lda #<irq
	sta (p0),y
	iny
	lda #>irq
	sta (p0),y
	lda #$7F
	sta VIA+14
	lda #$F7
	sta VIA+2
	lda #$FF
	sta VIA+3
	lda #$B0
	sta VIA
	lda #$DD
	sta VIA+12
	lda #$40		; reloj 1, seguido, 50 veces por segundo
	sta VIA+11
	lda #<19998
	sta VIA+4
	lda #>19998
	sta VIA+5
	lda #$C0
	sta VIA+14
	cli
	jsr _main
:	jmp :-
cero:	sta p0
	sty p0+1
	lda #0
	tay
:	sta (p0),y
	iny
	bne :-
	inc p0+1
	dex
	bne :-
	rts
.endif
	.code
; ---------------------------------------------------------------- interrupcion
irq:	pha
	txa
	pha
	tya
	pha
	cld
	lda VIA+4
	inc _tics
	bne :+
	inc _tics+1
:	jsr toca
	pla
	tay
	pla
	tax
	pla
	rti
; void espera(u8 t): hasta que el reloj deje de valer t
_espera: cmp _tics
	beq _espera
	rts
; ---------------------------------------------------------------- tablas
fila32l: .repeat 16,I
	.byte <(I*32)
	.endrepeat
fila32h: .repeat 16,I
	.byte >(_g+I*32)
	.endrepeat
fila12:	.repeat 17,I
	.byte I*12
	.endrepeat
panl:	.repeat 15,I
	.byte <(PANT+6+40*(Y0+12*I))
	.endrepeat
panh:	.repeat 15,I
	.byte >(PANT+6+40*(Y0+12*I))
	.endrepeat
bufl:	.repeat MAXD+1,I
	.byte <(_buf-12+I*12)
	.endrepeat
bufh:	.repeat MAXD+1,I
	.byte >(_buf-12+I*12)
	.endrepeat
bal_l:	.repeat NBAL,I
	.byte <(_BALD+I*12)
	.endrepeat
bal_h:	.repeat NBAL,I
	.byte >(_BALD+I*12)
	.endrepeat
colde:	.repeat 192,I		; punto -> columna
	.byte I/6
	.endrepeat
desde:	.repeat 192,I		; punto -> dibujo: 0-1, 2-3 o 4-5
	.byte (I .mod 6)/2
	.endrepeat
	.export _rowof
_rowof:
filade:	.repeat 192,I		; linea -> fila
	.byte I/12
	.endrepeat
; ---------------------------------------------------------------- consultas del nivel (ax, ay)
_cell:	jsr mira
	tay
	lda _CARS,y
	ldx #0
	rts
mira:	ldy _ay
	cpy #15
	bcs @f
	lda _ax
	cmp #28
	bcs @f
	adc fila32l,y
	sta p0
	lda fila32h,y
	sta p0+1
	ldy #0
	lda (p0),y
	rts
@f:	lda #FUERA
	rts
_solid:	jsr mira
	tay
	lda _DURA,y
	and #1
	ldx #0
	rts
_supp:	jsr mira		; 1: dura, 2: agarra (escalera o cuerda), 4: escalera
	tay
	lda _DURA,y
	and #2
	bne @s
	inc _ay
	jsr mira
	tay
	dec _ay
	lda _DURA,y
	and #5
	beq @n
@s:	lda #1
@n:	ldx #0
	rts
; ---------------------------------------------------------------- fondo: p1 = pantalla en la linea A, columna X
dirl:	stx u0
	sta p1
	lda #0
	sta p1+1
	lda p1			; x 40 = (x 4 + x) x 8
	asl
	rol p1+1
	asl
	rol p1+1
	adc p1
	bcc :+
	inc p1+1
:	asl
	rol p1+1
	asl
	rol p1+1
	asl
	rol p1+1
	clc
	adc u0
	sta p1
	lda p1+1
	adc #>PANT
	sta p1+1
	rts
baja40:	clc
	lda p1
	adc #40
	sta p1
	bcc :+
	inc p1+1
:	rts
_pieza:	lda _pl			; casilla pt en la columna px, linea pl
	ldx _px
	jsr dirl
	ldx _pt
	lda bal_l,x
	sta p0
	lda bal_h,x
	sta p0+1
	ldx #0
@b:	txa
	tay
	lda (p0),y
	ldy #0
	sta (p1),y
	jsr baja40
	inx
	cpx #12
	bne @b
	rts
_letra:	sta p0			; letra A en lx, ly; avanza
	lda #0
	asl p0
	rol
	asl p0
	rol
	asl p0
	rol
	adc #>LETRA
	sta p0+1
	lda _ly
	ldx _lx
	jsr dirl
	ldx #0
@b:	txa
	tay
	lda (p0),y
	ora #$40
	ldy #0
	sta (p1),y
	jsr baja40
	inx
	cpx #8
	bne @b
	inc _lx
	rts
_llena:	lda _ly
	ldx _lx
	jsr dirl
	ldx _lh
@f:	ldy _lw
	lda _lv
:	dey
	sta (p1),y
	bne :-
	jsr baja40
	dex
	bne @f
	rts
; ---------------------------------------------------------------- personajes: se marcan las casillas que cambian, se rehacen aparte (fondo y dibujos) y se copian ya hechas
_vaciad: ldx #NS-1		; nada puesto y nada marcado
	lda #255
:	sta _vn,x
	sta on,x
	dex
	bpl :-
	ldx #0
	stx nd
	txa
:	sta du,x
	sta du+256,x
	inx
	bne :-
	rts
_cambia: ldy _ay		; casilla ax, ay: pasa a ser pt
	clc
	lda _ax
	sta sc
	adc fila32l,y
	sta dp
	lda fila32h,y
	sta dp+1
	sty sr
	ldy #0
	lda _pt
	sta (dp),y
	inc dp+1
	inc dp+1
; marca la casilla sc, sr; dp apunta a su sitio en du, Y = 0
marca1:	lda (dp),y
	bne @ya
	ldx nd
	cpx #MAXD
	beq @ya
	inx
	stx nd
	txa
	sta (dp),y
	lda sc
	sta dc,x
	lda sr
	sta dr,x
@ya:	rts
; marca lo que ocupa el dibujo A en la columna sc (con uno de margen) y la linea Y
marca:	tax
	lda SPRW,x
	sta sw
	tya
	clc
	adc SPRA,x
	tax
	dex
	lda filade,x		; ultima fila
	sta sf
	lda filade,y
	sta sr
	dec sc
	lda sc
	sta sa
@f:	lda sa
	sta sc
	ldx sw
	stx sh
@c:	lda sc
	cmp #28
	bcs @n
	ldy sr
	clc
	adc fila32l,y
	sta dp
	lda fila32h,y
	sta dp+1
	ldy #0
	lda (dp),y
	tax
	lda _DURA,x		; lo duro tapa a los personajes: no se toca
	lsr
	bcs @n
	inc dp+1
	inc dp+1
	jsr marca1
@n:	inc sc
	dec sh
	bne @c
	ldx sr
	inc sr
	cpx sf
	bne @f
	rts
_dibuja: ldx #0
@s:	stx si
	lda _vn,x
	cmp #255
	bne @hay
	cmp on,x
	beq @sig
	ldy oc,x
	sty sc
	pha
	ldy oy,x
	lda on,x
	jsr marca
	ldx si
	pla
	sta on,x
	jmp @sig
@hay:	ldy _vx,x
	clc
	adc desde,y
	sta sy			; dibujo definitivo
	lda colde,y
	sta u2
	lda sy
	cmp on,x
	bne @cam
	lda u2
	cmp oc,x
	bne @cam
	lda _vy,x
	cmp oy,x
	beq @sig
@cam:	lda nd			; si ya hay demasiado que rehacer, este espera al cuadro siguiente
	cmp #MAXD-24
	bcs @sig
	lda on,x
	cmp #255
	beq @nue
	ldy oc,x
	sty sc
	ldy oy,x
	jsr marca
	ldx si
@nue:	lda sy
	sta on,x
	lda u2
	sta oc,x
	sta sc
	lda _vy,x
	sta oy,x
	tay
	lda sy
	jsr marca
	ldx si
@sig:	inx
	cpx #NS
	beq :+
	jmp @s
:	lda nd
	bne :+
	rts
:	tax			; ---- fondo de las casillas marcadas
@r:	ldy dr,x
	clc
	lda dc,x
	adc fila32l,y
	sta dp
	lda fila32h,y
	sta dp+1
	lda bufl,x
	sta p1
	lda bufh,x
	sta p1+1
	ldy #0
	lda (dp),y
	bne @bal
	lda #$40		; vacia
	.repeat 11
	sta (p1),y
	iny
	.endrepeat
	sta (p1),y
	dex
	bne @r
	beq @dib
@bal:	tay
	lda bal_l,y
	sta p0
	lda bal_h,y
	sta p0+1
	ldy #11
:	lda (p0),y
	sta (p1),y
	dey
	bpl :-
	dex
	bne @r
@dib:	ldx #NS-1		; ---- dibujos encima, del ultimo al primero
@d:	lda on,x
	cmp #255
	beq @dn
	stx si
	jsr estampa
	ldx si
@dn:	dex
	bpl @d
	ldx nd			; ---- a la pantalla
@v:	ldy dr,x
	clc
	lda dc,x
	adc fila32l,y
	sta dp
	lda fila32h,y
	adc #2
	sta dp+1
	lda dc,x
	adc panl,y
	sta p1
	lda panh,y
	adc #0
	sta p1+1
	adc #0
	lda p1
	adc #240
	sta p2
	lda p1+1
	adc #0
	sta p2+1
	lda bufl,x
	sta p0
	lda bufh,x
	sta p0+1
	.repeat 6,I
	ldy #I
	lda (p0),y
	ldy #I*40
	sta (p1),y
	.endrepeat
	.repeat 6,I
	ldy #I+6
	lda (p0),y
	ldy #I*40
	sta (p2),y
	.endrepeat
	lda #0
	tay
	sta (dp),y
	dex
	beq :+
	jmp @v
:	stx nd
	rts
; el sprite X, solo sobre las casillas marcadas. p0 mascara, p2 dibujo, p1 casilla
estampa: tay			; numero de dibujo
	lda SPRL,y
	sta p0
	lda SPRH,y
	sta p0+1
	lda SPRA,y
	sta sa
	lda SPRW,y
	sta sw
	lda oc,x
	sta sc
	dec sc
	lda oy,x
	sta sy
@c:	lda sc			; ---- una columna
	cmp #28
	bcs @cn
	clc
	lda p0
	adc sa
	sta p2
	lda p0+1
	adc #0
	sta p2+1
	ldx sy
	ldy filade,x
	sty sr
	lda fila12,y
	sec
	sbc sy			; linea del dibujo que cae en la primera de la casilla (negativa o cero)
	sta sf
	ldy #0
	sty sh			; primera linea del trozo
@t:	ldy sr
	clc
	lda sc
	adc fila32l,y
	sta dp
	lda fila32h,y
	adc #2
	sta dp+1
	ldy #0
	lda (dp),y
	beq @tn
	tax
	sec			; p1 = casilla - linea que cae arriba
	lda bufl,x
	sbc sf
	sta p1
	lda bufh,x
	bit sf
	bpl :+
	sbc #$FF		; sf negativo
	jmp @p
:	sbc #0
@p:	sta p1+1
	lda sf			; hasta donde
	clc
	adc #12
	cmp sa
	bcc :+
	lda sa
:	sta u0
	ldy sh
@l:	lda (p1),y
	and (p0),y
	ora (p2),y
	sta (p1),y
	iny
	cpy u0
	bne @l
@tn:	lda sf
	clc
	adc #12
	sta sf
	sta sh
	inc sr
	cmp sa
	bcc @t
@cn:	inc sc
	lda sa
	asl
	adc p0
	sta p0
	bcc :+
	inc p0+1
:	dec sw
	beq :+
	jmp @c
:	rts
	.include "../../c64/src/deslz.inc"
; ---------------------------------------------------------------- teclado (y el joystick elegido)
; tec[fila] = columnas pulsadas. La columna se elige por el puerto A del AY; la fila, por el B del VIA
.ifndef PRUEBA
_leetec: php
	sei
	ldx #7
	lda #0
:	sta _tec,x
	dex
	bpl :-
	lda #14
	sta VIA+15
	lda #$FF
	sta VIA+12
	lda #$DD
	sta VIA+12
	lda #1
	sta u1
@c:	lda u1
	eor #$FF
	sta VIA+15
	lda #$FD
	sta VIA+12
	lda #$DD
	sta VIA+12
	ldx #7
@f:	txa
	ora #$B0
	sta VIA
	nop
	nop
	nop
	lda VIA
	and #8
	beq @n
	lda _tec,x
	ora u1
	sta _tec,x
@n:	dex
	bpl @f
	asl u1
	bne @c
	lda #$FF		; ninguna
	sta VIA+15
	lda #$FD
	sta VIA+12
	lda #$DD
	sta VIA+12
	lda #0
	sta _joy
	ldx _joyt
	beq @fin
	dex
	bne @ijk
	lda #$C0		; PASE (o Altai)
	sta VIA+3
	lda #$80
	jsr @lee
	sta _joy
	lda #$40
	jsr @lee
	jmp @y
@ijk:	lda #$B7
	sta VIA+2
	lda #0
	sta VIA
	lda #$C0
	sta VIA+3
	lda #$7F
	jsr @lee
	sta _joy
	lda #$BF
	jsr @lee
@y:	ora _joy
	sta _joy
	lda #$FF
	sta VIA+3
	lda #$F7
	sta VIA+2
	lda #$B0
	sta VIA
@fin:	plp
	rts
@lee:	sta VIA+15
	nop
	nop
	nop
	nop
	lda VIA+15
	eor #$FF
	and #$3F
	rts
.else
_leetec: rts
.endif
; ---------------------------------------------------------------- musica y efectos: el reproductor del CPC (el AY va tambien a 1 MHz)
	.segment "BAJO"
ch:	.res 48			; por canal: 0-1 donde va, 2 pasos que quedan, 3 nota, 4-5 fotograma, 6-7 periodo, 10-11 siguiente frase, 12 desliza, 13-14 efecto, 15 prioridad
regs:	.res 11
paso:	.res 1
tcont:	.res 1
tempo:	.res 1
_tema:	.res 1
_baja:	.res 1			; la musica, mas floja durante el juego
	.export regs
	.code
ceroz:	.byte 0
tono_:	.byte 1,2,4
ruid_:	.byte 8,16,32
toca:	lda #$7F		; el bit 6 deja el puerto A del AY de salida: es el teclado
	sta regs+7
	ldy #0
	sty paso
	lda _tema
	beq :+
	dec tcont
	bne :+
	lda tempo
	sta tcont
	inc paso
:	ldx #0
	jsr canal
	ldx #16
	jsr canal
	ldx #32
	jsr canal
.ifndef PRUEBA
	ldx #10			; al chip
@r:	stx VIA+15
	lda #$FF
	sta VIA+12
	lda #$DD
	sta VIA+12
	lda regs,x
	sta VIA+15
	lda #$FD
	sta VIA+12
	lda #$DD
	sta VIA+12
	dex
	bpl @r
.endif
	rts
mudo:	lda #$20
	sta fc
	lda #0
	sta fb
	jmp efecto
canal:	lda _tema
	beq mudo
	lda paso
	bne :+
@sg:	jmp sigue
:	dec ch+2,x
	bne @sg
	lda ch,x
	sta q0
	lda ch+1,x
	sta q0+1
@1:	ldy #0
	lda (q0),y
	bne @2
@10:	lda ch+10,x		; se acabo la frase: a la siguiente de la lista
	sta q0
	lda ch+11,x
	sta q0+1
	ldy #1
	lda (q0),y
	bne @11
	iny			; se acabo la lista: vuelta a empezar
	lda (q0),y
	sta ch+10,x
	iny
	lda (q0),y
	sta ch+11,x
	jmp @10
@11:	pha
	dey
	lda (q0),y
	sta q0
	pla
	sta q0+1
	lda ch+10,x
	clc
	adc #2
	sta ch+10,x
	bcc @1
	inc ch+11,x
	bcs @1
@2:	sta ch+2,x
	iny
	lda (q0),y
	sta t0			; nota, bit 7 = llega deslizando
	iny
	lda (q0),y
	sta t1			; instrumento
	lda q0
	clc
	adc #3
	sta ch,x
	lda q0+1
	adc #0
	sta ch+1,x
	lda t0
	and #$7F
	bne @3
	sta ch+5,x		; silencio
	bne :+
	jmp mudo
:
@3:	sta ch+3,x
	lda t1
	asl
	tay
	lda #0
	sta ch+12,x
	lda INS,y
	sta ch+4,x
	lda INS+1,y
	sta ch+5,x
	bit t0
	bpl sigue
	lda ch+4,x
	clc
	adc #32
	sta ch+4,x
	bcc :+
	inc ch+5,x
:	inc ch+12,x
sigue:	lda ch+5,x
	bne :+
	jmp mudo
:	sta q0+1
	lda ch+4,x
	sta q0
@1:	ldy #0
	lda (q0),y
	cmp #$FF
	bne @2
	iny
	lda (q0),y
	pha
	iny
	lda (q0),y
	sta q0+1
	pla
	sta q0
	jmp @1
@2:	sta fc
	iny
	lda (q0),y
	sta fb
	iny
	lda (q0),y
	sta t0
	iny
	lda (q0),y
	sta t1
	lda q0
	clc
	adc #4
	sta ch+4,x
	lda q0+1
	adc #0
	sta ch+5,x
	lda t0
	clc
	adc ch+3,x
	asl
	tay
	lda t1			; ajuste con signo
	bmi @neg
	clc
	adc PER,y
	sta de
	lda PER+1,y
	adc #0
	jmp @per
@neg:	clc
	adc PER,y
	sta de
	lda PER+1,y
	adc #$FF
@per:	sta de+1
	lda ch+12,x
	beq @5
	sec			; deslizamiento: un cuarto de lo que falta
	lda de
	sbc ch+6,x
	sta t0
	lda de+1
	sbc ch+7,x
	cmp #$80
	ror
	ror t0
	cmp #$80
	ror
	ror t0
	sta t1
	ora t0
	bne @4
	sta ch+12,x
	beq @5
@4:	clc
	lda t0
	adc ch+6,x
	sta de
	lda t1
	adc ch+7,x
	sta de+1
@5:	lda de
	sta ch+6,x
	lda de+1
	sta ch+7,x
	lda fc
	and #$F0
	sta t0
	lda fc
	and #15
	sec
	sbc _baja
	bcs :+
	lda #0
:	ora t0
	sta fc
efecto:	lda ch+14,x
	beq sale
	sta q0+1
	lda ch+13,x
	sta q0
	ldy #0
	lda (q0),y
	cmp #$FF
	bne @1
	tya
	sta ch+14,x
	sta ch+15,x
	beq sale
@1:	sta fc
	iny
	lda (q0),y
	sta fb
	iny
	lda (q0),y
	sta de
	iny
	lda (q0),y
	sta de+1
	lda q0
	clc
	adc #4
	sta ch+13,x
	bcc sale
	inc ch+14,x
sale:	txa			; fc banderas y volumen, fb ruido, de periodo
	lsr
	lsr
	lsr
	tay
	lda de
	sta regs,y
	lda de+1
	sta regs+1,y
	tya
	lsr
	tay
	lda fc
	and #15
	sta regs+8,y
	lda fc
	and #$20
	bne :+
	lda regs+7
	eor tono_,y
	sta regs+7
:	lda fc
	and #$10
	beq :+
	lda regs+7
	eor ruid_,y
	sta regs+7
	lda fb
	sta regs+6
:	rts
_sonido: asl			; void sonido(u8 n)
	tay
	php
	sei
	lda EFE,y
	sta p0
	lda EFE+1,y
	sta p0+1
	ldy #0
@1:	lda (p0),y
	cmp #$FF
	beq @9
	asl
	asl
	asl
	asl
	tax
	iny
	lda (p0),y
	iny
	cmp ch+15,x
	bcc @no
	sta ch+15,x
	lda (p0),y
	sta ch+13,x
	iny
	lda (p0),y
	sta ch+14,x
	iny
	bne @1
@no:	iny
	iny
	bne @1
@9:	plp
	rts
_pontema: php			; void pontema(u8 n): 0 = callar, 1-8 = tema
	sei
	sta _tema
	tax
	beq @9
	dex
	txa
	asl
	asl
	asl
	tay
	lda TEMAS,y
	sta tempo
	iny
	lda #1
	sta tcont
	ldx #0
@1:	lda TEMAS,y
	sta ch+10,x
	iny
	lda TEMAS,y
	sta ch+11,x
	iny
	lda #<ceroz
	sta ch,x
	lda #>ceroz
	sta ch+1,x
	lda #1
	sta ch+2,x
	lda #0
	sta ch+5,x
	txa
	clc
	adc #16
	tax
	cpx #48
	bne @1
@9:	plp
	rts
.ifdef PRUEBA
	.export _toca_ay = toca, _regs = regs
.endif
	.include "sonido.inc"
