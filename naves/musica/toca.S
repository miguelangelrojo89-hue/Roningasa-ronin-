| Musica de la presentacion para la QSound (AY-3-8910 tras una PIA). Codigo independiente de la posicion.
| CALL mus = empieza; CALL mus+4 = calla; PEEK_L(mus+8) = direccion de la tarjeta, 0 si no hay.
| La busqueda de la tarjeta y el protocolo de la PIA son los del reproductor del Ronin.
	.text
	bra.w	ini
	bra.w	fin
base:	.long	0
gancho:	.long	0,0
en:	.word	0			| 1 = enlazado a la interrupcion
paso:	.word	0			| fotogramas que faltan para el siguiente paso
| por canal: siguiente nota.l, envolvente.l, pasos que faltan.w, principio (desde canal).w
canal:	.rept	3
	.long	0,0,0
	.endr

ini:	movem.l	%d1-%d7/%a0-%a6,-(%sp)
	lea	base(%pc),%a4
	tst.w	en-base(%a4)
	bne	9f
	bsr	busca
	move.l	%d0,(%a4)
	beq	9f
	movea.l	%d0,%a5
	clr.b	1(%a5)			| PIA: los dos puertos de salida
	move.b	#-1,(%a5)
	move.b	#4,1(%a5)
	clr.b	3(%a5)
	move.b	#15,2(%a5)
	move.b	#4,3(%a5)
	move.b	#10,2(%a5)
	moveq	#7,%d6
	moveq	#-8,%d1			| mezclador: tres tonos, sin ruido
	bsr	pon
	lea	canal(%pc),%a3
	lea	indice(%pc),%a0
	moveq	#2,%d7
1:	moveq	#0,%d0
	move.w	(%a0)+,%d0
	move.w	%d0,10(%a3)
	lea	indice(%pc),%a1
	adda.l	%d0,%a1
	move.l	%a1,(%a3)
	lea	mudo(%pc),%a1
	move.l	%a1,4(%a3)
	clr.w	8(%a3)
	lea	12(%a3),%a3
	dbra	%d7,1b
	clr.w	paso-base(%a4)
	lea	gancho(%pc),%a0
	lea	sondeo(%pc),%a1
	move.l	%a1,4(%a0)
	moveq	#0x1c,%d0		| MT.LPOLL
	trap	#1
	lea	base(%pc),%a4
	move.w	#1,en-base(%a4)
9:	movem.l	(%sp)+,%d1-%d7/%a0-%a6
	moveq	#0,%d0
	rts

fin:	movem.l	%d1-%d7/%a0-%a6,-(%sp)
	lea	base(%pc),%a4
	tst.w	en-base(%a4)
	beq	9f
	lea	gancho(%pc),%a0
	moveq	#0x1d,%d0		| MT.RPOLL
	trap	#1
	lea	base(%pc),%a4
	clr.w	en-base(%a4)
	movea.l	(%a4),%a5
	moveq	#8,%d6
1:	moveq	#0,%d1
	bsr	pon
	addq.w	#1,%d6
	cmpi.w	#11,%d6
	bne.s	1b
	moveq	#7,%d6
	moveq	#-1,%d1
	bsr	pon
9:	movem.l	(%sp)+,%d1-%d7/%a0-%a6
	moveq	#0,%d0
	rts

| pon: registro d6 = d1
pon:	move.b	%d6,(%a5)
	move.b	#15,2(%a5)
	move.b	#10,2(%a5)
	move.b	%d1,(%a5)
	move.b	#14,2(%a5)
	move.b	#10,2(%a5)
	rts

| 50 veces por segundo
sondeo:	movem.l	%d0-%d7/%a0-%a5,-(%sp)
	lea	base(%pc),%a4
	movea.l	(%a4),%a5
	lea	canal(%pc),%a3
	moveq	#0,%d7
	subq.w	#1,paso-base(%a4)
	bpl.s	1f
	move.w	#TEMPO-1,paso-base(%a4)
	moveq	#1,%d5			| d5 = toca avanzar un paso
	bra.s	2f
1:	moveq	#0,%d5
2:	tst.w	%d5
	beq.s	6f
	subq.w	#1,8(%a3)
	bpl.s	6f
3:	movea.l	(%a3),%a0
	moveq	#0,%d0
	move.b	(%a0)+,%d0		| duracion; 0 = vuelta a empezar
	bne.s	4f
	move.w	10(%a3),%d0
	lea	indice(%pc),%a0
	adda.l	%d0,%a0
	move.l	%a0,(%a3)
	bra.s	3b
4:	subq.w	#1,%d0
	move.w	%d0,8(%a3)
	moveq	#0,%d2
	move.b	(%a0)+,%d2		| nota (indice doble en la tabla de periodos)
	moveq	#0,%d3
	move.b	(%a0)+,%d3		| envolvente
	move.l	%a0,(%a3)
	lea	mudo(%pc),%a1
	adda.l	%d3,%a1
	move.l	%a1,4(%a3)
	tst.b	(%a1)
	beq.s	6f			| silencio: el tono da igual
	lea	tonos(%pc),%a1
	move.w	%d7,%d6
	add.w	%d6,%d6
	move.b	1(%a1,%d2.w),%d1
	bsr	pon
	addq.w	#1,%d6
	move.b	0(%a1,%d2.w),%d1
	bsr	pon
6:	movea.l	4(%a3),%a1		| volumen de este fotograma
	move.b	(%a1)+,%d1
	cmpi.b	#-1,(%a1)
	beq.s	7f			| el ultimo se mantiene
	move.l	%a1,4(%a3)
7:	moveq	#8,%d6
	add.w	%d7,%d6
	bsr	pon
	lea	12(%a3),%a3
	addq.w	#1,%d7
	cmpi.w	#3,%d7
	bne.s	2b
	movem.l	(%sp)+,%d0-%d7/%a0-%a5
	rts

| busca: d0 = PIA de la tarjeta, o 0
busca:	move.l	0x28164,%d0
	beq.s	1f
	movea.l	%d0,%a0
	cmpi.w	#0x4EF9,(%a0)
	bne.s	2f
	move.l	2(%a0),%d0
2:	andi.l	#-16384,%d0
	bsr	mira
	beq.s	4f
1:	lea	sitios(%pc),%a1
3:	move.l	(%a1)+,%d0
	beq.s	5f
	bsr	mira
	bne.s	3b
4:	addi.l	#8192,%d0
5:	rts
mira:	movem.l	%d1-%d2/%a0,-(%sp)	| Z = hay una ROM que se llama QSound en d0
	movea.l	%d0,%a0
	moveq	#-1,%d1
	cmpi.l	#0x4AFB0001,(%a0)
	bne.s	3f
	addq.l	#8,%a0
	moveq	#38,%d2
1:	cmpi.b	#'Q',(%a0)
	bne.s	2f
	cmpi.b	#'S',1(%a0)
	bne.s	2f
	cmpi.b	#'o',2(%a0)
	bne.s	2f
	cmpi.b	#'u',3(%a0)
	bne.s	2f
	cmpi.b	#'n',4(%a0)
	bne.s	2f
	cmpi.b	#'d',5(%a0)
	bne.s	2f
	moveq	#0,%d1
	bra.s	3f
2:	addq.l	#1,%a0
	dbra	%d2,1b
3:	tst.l	%d1
	movem.l	(%sp)+,%d1-%d2/%a0
	rts
	.include "tema.inc"
