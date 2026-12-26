	.section .text.start,"ax"
	.globl	_start
_start:
	movem.l	%d2-%d7/%a2-%a6,-(%sp)
	lea	_start(%pc),%a0
	move.l	%a0,%d0
	move.l	#__image_end,%d1		| desplazamiento de la tabla (enlazado en la direccion 0)
	lea	0(%a0,%d1.l),%a1
1:	move.l	(%a1)+,%d1
	addq.l	#1,%d1
	beq	2f
	subq.l	#1,%d1
	add.l	%d0,0(%a0,%d1.l)
	bra	1b
2:	move.l	%sp,%d0			| pila propia sobre la tabla de reubicaciones, que ya no hace falta:
	move.l	%a1,%sp			| el BASIC solo deja unos 300 bytes y el juego usa mas de 500
	move.l	%d0,-(%sp)
	jsr	main			| ya reubicado: direccion absoluta, sin limite de 32 KB
	move.l	(%sp),%sp
	movem.l	(%sp)+,%d2-%d7/%a2-%a6
	moveq	#0,%d0
	rts
