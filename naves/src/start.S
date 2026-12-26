| Arranque de ALAS DE RONIN: se autorreubica (como el Ronin) y llama a main(dificultad)
	.section .text.start,"ax"
	.globl	_start, estad, record
_start:	bra.w	go
record:	.long	0			| BASIC lo guarda con PEEK_L(cod+4) entre partidas
estad:	.ascii	"ADR1"			| marca + contadores para las pruebas: fotogramas, tarde, peor
	.word	0,0,0,0
go:	movem.l	%d2-%d7/%a2-%a6,-(%sp)
#ifdef Q128
	lea	pila_sp(%pc),%a0
	move.l	%sp,(%a0)		| pila propia: el BASIC solo deja unos 300 bytes y el juego usa mas; si se pasa, estropea el BASIC
	lea	pila_fin(%pc),%sp
#endif
	move.w	%d1,-(%sp)		| CALL cod,dificultad
	lea	_start(%pc),%a0
	move.l	%a0,%d0
	move.l	#__image_end,%d1
	lea	0(%a0,%d1.l),%a1
1:	move.l	(%a1)+,%d1
	addq.l	#1,%d1
	beq	2f
	subq.l	#1,%d1
	add.l	%d0,0(%a0,%d1.l)
	bra	1b
2:	jsr	main
#ifdef Q128
	move.l	pila_sp(%pc),%sp
#else
	addq.l	#2,%sp
#endif
	movem.l	(%sp)+,%d2-%d7/%a2-%a6
	moveq	#0,%d0
	rts
#ifdef Q128
	.balign	2
	.globl	pila, pila_fin
pila_sp:	.long	0
pila:	.space	800
pila_fin:
#endif
