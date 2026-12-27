; Descompresor (el formato de cpc/src/genera.py): de _cs a _cd. Usa u0, u1 y u2
_deslz:	ldy #0
	lda (_cs),y
	inc _cs
	bne :+
	inc _cs+1
:	cmp #127
	beq @r
	bcs @cop
	tax			; tira de sueltos: A + 1
	inx
	stx u0
:	lda (_cs),y
	sta (_cd),y
	iny
	dex
	bne :-
	lda _cs
	clc
	adc u0
	sta _cs
	bcc :+
	inc _cs+1
:	lda _cd
	clc
	adc u0
	sta _cd
	bcc _deslz
	inc _cd+1
	bne _deslz
@r:	rts
@cop:	sta u2			; copia: largo en X (y paginas en u1), distancia de 1 o 2 bytes
	ldx #0
	stx u1
	and #63
	cmp #63
	bne :+
	clc
	adc (_cs),y
	iny
	bcc :+
	inc u1
	clc
:	adc #2			; el acarreo llega siempre a 0: 63 = 63 no pasa por aqui
	bcc :+
	inc u1
:	tax
	lda _cd
	sec
	sbc (_cs),y
	sta u0
	iny
	bit u2
	bvs @dos
	lda _cd+1
	sbc #0
	jmp @hay
@dos:	lda _cd+1
	sbc (_cs),y
	iny
@hay:	pha
	tya
	clc
	adc _cs
	sta _cs
	bcc :+
	inc _cs+1
:	lda u1
	sta u2			; paginas
	pla
	sta u1
	ldy #0
	txa
	beq @pag
@b:	lda (u0),y
	sta (_cd),y
	iny
	dex
	bne @b
	tya
	clc
	adc u0
	sta u0
	bcc :+
	inc u1
:	tya
	clc
	adc _cd
	sta _cd
	bcc @pag
	inc _cd+1
@pag:	lda u2
	beq @vuel
	ldy #0
:	lda (u0),y
	sta (_cd),y
	iny
	bne :-
	inc _cd+1
@vuel:	jmp _deslz
