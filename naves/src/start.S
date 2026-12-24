| Arranque de ALAS DE RONIN: se autorreubica (como el Ronin) y llama a main(dificultad)
	.section .text.start,"ax"
	.globl	_start, estad, record
_start:	bra.w	go
record:	.long	0			| BASIC lo guarda con PEEK_L(cod+4) entre partidas
estad:	.ascii	"ADR1"			| marca + contadores para las pruebas: fotogramas, tarde, peor
	.word	0,0,0,0
go:	movem.l	%d2-%d7/%a2-%a6,-(%sp)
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
	addq.l	#2,%sp
	movem.l	(%sp)+,%d2-%d7/%a2-%a6
	moveq	#0,%d0
	rts
