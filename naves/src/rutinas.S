| Rutinas criticas de dibujo (68000). Pantalla y bufer comparten geometria: 128 bytes por linea, 4 pixeles por palabra.
| Cada fila salta dentro de una cadena desenrollada segun su ancho, asi no hay contador por palabra.
	.text
	.globl	estborra, estpinta, estcopia
	.globl	rect, relleno, mascara, blanco, vborra, vpinta, vcopia, murofila, rayo, gancho, tics

| void rect(dst, src, palabras, filas, salto_src): copia opaca (bufer->pantalla, planeta->bufer, nodriza)
rect:	movem.l	%d2-%d3/%a2,-(%sp)
	movem.l	16(%sp),%a0-%a1
	movem.w	24(%sp),%d0-%d2		| palabras, filas, salto
	moveq	#64,%d3
	sub.w	%d0,%d3
	add.w	%d3,%d3
	lsr.w	#1,%d0
	bcs.s	rimpar
	add.w	%d0,%d0
	lea	rpf(%pc),%a2
	suba.w	%d0,%a2
	bra.s	rps
rpar:	jmp	(%a2)
	.rept	32
	move.l	(%a1)+,(%a0)+
	.endr
rpf:	adda.w	%d3,%a0
	adda.w	%d2,%a1
rps:	dbra	%d1,rpar
	movem.l	(%sp)+,%d2-%d3/%a2
	rts
rimpar:	add.w	%d0,%d0
	lea	rif(%pc),%a2
	suba.w	%d0,%a2
	bra.s	ris
rib:	jmp	(%a2)
	.rept	32
	move.l	(%a1)+,(%a0)+
	.endr
rif:	move.w	(%a1)+,(%a0)+
	adda.w	%d3,%a0
	adda.w	%d2,%a1
ris:	dbra	%d1,rib
	movem.l	(%sp)+,%d2-%d3/%a2
	rts

| void relleno(dst, palabras, filas, color.l)
relleno:
	movem.l	%d2-%d4/%a2,-(%sp)
	movea.l	20(%sp),%a0
	movem.w	24(%sp),%d0-%d1
	move.l	28(%sp),%d2
	moveq	#64,%d3
	sub.w	%d0,%d3
	add.w	%d3,%d3
	lsr.w	#1,%d0
	scs	%d4
	add.w	%d0,%d0
	tst.b	%d4
	bne.s	fimpar
	lea	fpf(%pc),%a2
	suba.w	%d0,%a2
	bra.s	fps
fpar:	jmp	(%a2)
	.rept	32
	move.l	%d2,(%a0)+
	.endr
fpf:	adda.w	%d3,%a0
fps:	dbra	%d1,fpar
	bra.s	ffin
fimpar:	lea	fif(%pc),%a2
	suba.w	%d0,%a2
	bra.s	fis
fib:	jmp	(%a2)
	.rept	32
	move.l	%d2,(%a0)+
	.endr
fif:	move.w	%d2,(%a0)+
	adda.w	%d3,%a0
fis:	dbra	%d1,fib
ffin:	movem.l	(%sp)+,%d2-%d4/%a2
	rts

| void mascara(dst, src, palabras, filas): src = por cada long: mascara.l, dibujo.l; si sobra palabra: mascara.w, dibujo.w
mascara:
	movem.l	%d2-%d3/%a2,-(%sp)
	movem.l	16(%sp),%a0-%a1
	movem.w	24(%sp),%d0-%d1
	moveq	#64,%d3
	sub.w	%d0,%d3
	add.w	%d3,%d3
	lsr.w	#1,%d0
	bcs.s	mimpar
	lsl.w	#3,%d0
	lea	mpf(%pc),%a2
	suba.w	%d0,%a2
	bra.s	mps
mpar:	jmp	(%a2)
	.rept	8
	move.l	(%a0),%d2
	and.l	(%a1)+,%d2
	or.l	(%a1)+,%d2
	move.l	%d2,(%a0)+
	.endr
mpf:	adda.w	%d3,%a0
mps:	dbra	%d1,mpar
	movem.l	(%sp)+,%d2-%d3/%a2
	rts
mimpar:	lsl.w	#3,%d0
	lea	mif(%pc),%a2
	suba.w	%d0,%a2
	bra.s	mis
mib:	jmp	(%a2)
	.rept	8
	move.l	(%a0),%d2
	and.l	(%a1)+,%d2
	or.l	(%a1)+,%d2
	move.l	%d2,(%a0)+
	.endr
mif:	move.w	(%a0),%d2
	and.w	(%a1)+,%d2
	or.w	(%a1)+,%d2
	move.w	%d2,(%a0)+
	adda.w	%d3,%a0
mis:	dbra	%d1,mib
	movem.l	(%sp)+,%d2-%d3/%a2
	rts

| void blanco(dst, src, palabras, filas): silueta blanca, para el destello
blanco:	movem.l	%d2-%d7,-(%sp)
	movem.l	28(%sp),%a0-%a1
	movem.w	36(%sp),%d0-%d1
	moveq	#64,%d3
	sub.w	%d0,%d3
	add.w	%d3,%d3
	move.l	#0xAAFFAAFF,%d5
	subq.w	#1,%d1
bf:	move.w	%d0,%d4
bl:	subq.w	#2,%d4
	bmi.s	bw
	move.l	(%a1)+,%d2
	addq.l	#4,%a1
	move.l	%d2,%d6
	not.l	%d6
	and.l	%d5,%d6
	and.l	(%a0),%d2
	or.l	%d6,%d2
	move.l	%d2,(%a0)+
	bra.s	bl
bw:	addq.w	#1,%d4
	bne.s	bn			| -1+1=0: queda una palabra
	move.w	(%a1)+,%d2
	addq.l	#2,%a1
	move.w	%d2,%d6
	not.w	%d6
	and.w	%d5,%d6
	and.w	(%a0),%d2
	or.w	%d6,%d2
	move.w	%d2,(%a0)+
bn:	adda.w	%d3,%a0
	dbra	%d1,bf
	movem.l	(%sp)+,%d2-%d7
	rts

| columnas de una palabra para las estrellas estiradas
vborra:	movea.l	4(%sp),%a0		| (dst, filas)
	move.w	8(%sp),%d0
	moveq	#0,%d1
	bra.s	2f
1:	move.w	%d1,(%a0)
	lea	128(%a0),%a0
2:	dbra	%d0,1b
	rts
vpinta:	movea.l	4(%sp),%a0		| (dst, filas, color)
	movem.w	8(%sp),%d0-%d1
	bra.s	2f
1:	or.w	%d1,(%a0)
	lea	128(%a0),%a0
2:	dbra	%d0,1b
	rts
vcopia:	movem.l	4(%sp),%a0-%a1		| (dst, src, filas)
	move.w	12(%sp),%d0
	bra.s	2f
1:	move.w	(%a1),(%a0)
	lea	128(%a0),%a0
	lea	128(%a1),%a1
2:	dbra	%d0,1b
	rts

| void murofila(dst, dibujo.l, veces): la misma fila de ladrillo cada 12 lineas, en los dos muros
murofila:
	movea.l	4(%sp),%a0
	move.l	8(%sp),%d0
	move.w	12(%sp),%d1
	bra.s	2f
1:	move.l	%d0,(%a0)
	move.l	%d0,4(%a0)
	move.l	%d0,116(%a0)
	move.l	%d0,120(%a0)
	lea	1536(%a0),%a0
2:	dbra	%d1,1b
	rts

| void rayo(dst, filas): 16 pixeles rojo-amarillo-blanco-amarillo-rojo
rayo:	movea.l	4(%sp),%a0
	move.w	8(%sp),%d0
	movem.l	%d2-%d3,-(%sp)
	move.l	#0x0AAAAABF,%d2
	move.l	#0xAAFEA0AA,%d3
	bra.s	2f
1:	move.l	%d2,(%a0)
	move.l	%d3,4(%a0)
	lea	128(%a0),%a0
2:	dbra	%d0,1b
	movem.l	(%sp)+,%d2-%d3
	rts

| Estrellas. Est: b(0) posicion, o(2) dibujada, po(4) anterior, col(6), vel(8) en bytes, n(10), pn(11), capa(12); 14 bytes
| void estborra(est, buf, cuantas)
estborra:
	movem.l	4(%sp),%a0-%a1
	move.w	12(%sp),%d1
	move.l	%d2,-(%sp)
	moveq	#0,%d2
	bra.s	2f
1:	move.w	2(%a0),%d0
	move.w	%d0,4(%a0)
	move.b	10(%a0),11(%a0)
	beq.s	3f
	move.w	%d2,0(%a1,%d0.w)
3:	lea	14(%a0),%a0
2:	dbra	%d1,1b
	move.l	(%sp)+,%d2
	rts
| void estpinta(est, buf, cuantas): baja y dibuja; solo sobre negro, para quedar detras de todo
estpinta:
	movem.l	4(%sp),%a0-%a1
	move.w	12(%sp),%d1
	bra.s	2f
1:	move.w	(%a0),%d0
	add.w	8(%a0),%d0
	cmpi.w	#26624,%d0
	bcs.s	4f
	subi.w	#26624-46,%d0		| arriba otra vez, 23 palabras a la derecha
	bra.s	6f
5:	subi.w	#108,%d0
6:	move.w	%d0,-(%sp)
	andi.w	#127,(%sp)
	cmpi.w	#10,(%sp)
	bcc.s	7f
	addi.w	#10,%d0			| habia caido bajo el muro izquierdo
7:	cmpi.w	#118,(%sp)+
	bcc.s	5b
4:	move.w	%d0,(%a0)
	move.w	%d0,2(%a0)
	tst.w	0(%a1,%d0.w)
	bne.s	3f
	move.w	6(%a0),0(%a1,%d0.w)
	st	10(%a0)
	lea	14(%a0),%a0
	dbra	%d1,1b
	rts
3:	sf	10(%a0)
	lea	14(%a0),%a0
2:	dbra	%d1,1b
	rts
| void estcopia(est, buf, pantalla, cuantas): solo las que se han movido
estcopia:
	movem.l	%d2/%a2,-(%sp)
	movem.l	12(%sp),%a0-%a2
	move.w	24(%sp),%d1
	bra.s	2f
1:	move.w	2(%a0),%d0
	move.w	4(%a0),%d2
	cmp.w	%d0,%d2
	beq.s	3f
	tst.b	11(%a0)
	beq.s	4f
	move.w	0(%a1,%d2.w),0(%a2,%d2.w)
4:	tst.b	10(%a0)
	beq.s	3f
	move.w	0(%a1,%d0.w),0(%a2,%d0.w)
3:	lea	14(%a0),%a0
2:	dbra	%d1,1b
	movem.l	(%sp)+,%d2/%a2
	rts

| tarea de sondeo a 50 Hz: solo cuenta. gancho = enlace para MT.LPOLL / MT.RPOLL
	.data
	.balign	2
gancho:	.long	0
	.long	sondeo
tics:	.word	0
	.text
sondeo:	move.l	%a0,-(%sp)
	lea	tics,%a0
	addq.w	#1,(%a0)
	movea.l	(%sp)+,%a0
	rts
