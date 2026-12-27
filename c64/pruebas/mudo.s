; En la prueba sin sonido, lo que motor.s espera de sid.s
	.export sid_toca, sid_nmi, _sid_init
	.exportzp digi
	.zeropage
digi:	.res 1
	.code
sid_toca:
sid_nmi:
_sid_init: rts
