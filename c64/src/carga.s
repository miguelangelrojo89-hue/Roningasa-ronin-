; Cabecera del programa: SYS, sube los datos comprimidos al final de la memoria, los descomprime en su sitio y arranca.
	.include "carga.inc"		; DATOS (bytes comprimidos), DONDE (primera direccion de destino), ARRANQUE
	.zeropage
_cs:	.res 2
_cd:	.res 2
u0:	.res 1
u1:	.res 1
u2:	.res 1
	.segment "CAB"
	.word $0801
	.word fin
	.word 2026
	.byte $9E,"2061",0
fin:	.word 0
	sei
	lda #0
	sta $D011			; a oscuras mientras tanto
	sta $D020
	sta $D418
	ldx #0
:	lda alto,x
	sta $0340,x
	lda alto+128,x
	sta $03C0,x
	inx
	bpl :-
	lda #$34
	sta $01
	ldx #>DATOS			; de arriba abajo, pagina a pagina
	lda #<(paquete+256*(>DATOS))
	sta _cs
	lda #>(paquete+256*(>DATOS))
	sta _cs+1
	lda #<($FFFA-DATOS+256*(>DATOS))
	sta _cd
	lda #>($FFFA-DATOS+256*(>DATOS))
	sta _cd+1
	ldy #<DATOS
	beq @pag
@l:	dey
	lda (_cs),y
	sta (_cd),y
	tya
	bne @l
@pag:	dec _cs+1
	dec _cd+1
	dex
	cpx #$FF
	beq @ya
@m:	dey
	lda (_cs),y
	sta (_cd),y
	tya
	bne @m
	beq @pag
@ya:	jmp abre
alto:
	.org $0340
abre:	lda #<rti_
	sta $FFFA
	lda #>rti_
	sta $FFFB
	lda #<($FFFA-DATOS)
	sta _cs
	lda #>($FFFA-DATOS)
	sta _cs+1
	lda #<DONDE
	sta _cd
	lda #>DONDE
	sta _cd+1
	jsr _deslz
	lda #$35
	sta $01
	jmp ARRANQUE
rti_:	rti
	.include "deslz.inc"
	.assert * <= $0440, error, "la cabecera no cabe"
	.reloc
paquete:
