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
2$:	ld	c,a
	ex	af,af'
	ld	a,c
	and	#63
	ld	c,a
	ld	b,#0
	cp	#63
	jr	nz,3$
	ld	a,(hl)			; largo de mas
	inc	hl
	add	a,c
	ld	c,a
	jr	nc,3$
	inc	b
3$:	inc	bc
	inc	bc
	push	bc
	ld	c,(hl)			; distancia
	inc	hl
	ld	b,#0
	ex	af,af'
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
