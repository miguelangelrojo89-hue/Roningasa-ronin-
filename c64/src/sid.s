; Reproductor para el SID del Commodore 64: tres voces con tabla de ondas, ancho de pulso, filtro, vibrato y deslizamientos,
; efectos con prioridad por encima de la musica y un cuarto canal de tambores muestreados (4 bits, por el volumen, con la NMI).
; sid_toca se llama 50 veces por segundo. Los datos los escribe sonido.py en siddatos.inc.
	.export _sid_init, _sid_tema, _sid_efecto, sid_toca, _sid_modelo, _tema, sid_nmi
	.exportzp digi
.ifdef PRUEBA
	.export _SIDR
	.bss
_SIDR:	.res 25
SID = _SIDR
.else
SID = $D400
.endif
AVISO = 2			; fotogramas antes de la nota en que se corta la anterior
	.zeropage
pt:	.res 2
t0:	.res 1
t1:	.res 1
digi:	.res 1			; muestra que suena (0 = ninguna)
	.bss
_tema:	.res 1
_sid_modelo: .res 1		; 0 = 8580, 1 = 6581
tempo:	.res 1
cuenta:	.res 1
dur:	.res 3
frl:	.res 3
frh:	.res 3
oll:	.res 3
olh:	.res 3
nota:	.res 3
insn:	.res 3
puerta:	.res 3
corta:	.res 3
ond:	.res 3
desl:	.res 3
fl:	.res 3			; frecuencia de la nota, sin vibrato
fh:	.res 3
vl:	.res 3			; vibrato: lo que se suma
vh:	.res 3
vt:	.res 3			; espera y luego fase
pl:	.res 3
ph:	.res 3
pd:	.res 3			; 0 = sube, 255 = baja
efl:	.res 3
efh:	.res 3			; 0 = sin efecto
efp:	.res 3
efi:	.res 3			; 1 = primer fotograma
efa:	.res 3
efs:	.res 3
edad:	.res 3			; fotogramas desde que empezo la nota
som:	.res 21			; lo que quiere la musica en cada voz: 7 registros
via:	.res 1			; voces que pasan por el filtro
res:	.res 1
modo:	.res 1
fcl:	.res 1			; corte del filtro (8.8) y adonde va
fch:	.res 1
fob:	.res 1
fvl:	.res 1
	.code
x7:	.byte 0,7,14
bitv:	.byte 1,2,4
nbit:	.byte $FE,$FD,$FB
.ifdef PRUEBA
	.export _paso, _lamues
	.bss
_lamues: .res 1
soltada: .res 1
	.code
_paso:	lda #0
	sta soltada
	jsr sid_toca
	lda digi
	ora soltada		; las voces que se han soltado y vuelto a pulsar en el mismo fotograma
	sta _lamues
	lda #0
	sta digi
	rts
.endif
; ---------------------------------------------------------------- arranque
_sid_init:
	ldx #24
	lda #0
:	sta SID,x
	dex
	bpl :-
	sta _tema
	sta digi
	sta via
	sta modo
	ldx #2
:	sta efh,x
	sta efp,x
	dex
	bpl :-
.ifndef PRUEBA
	php			; que chip es (el truco de SounDemoN)
	sei
	lda #$FF
:	cmp $D012
	bne :-
	sta $D412
	sta $D40E
	sta $D40F
	lda #$20
	sta $D412
	lda $D41B
	and #1
	sta _sid_modelo
	lda #0
	sta $D412
	plp
.endif
	lda #15
	sta SID+24
	rts
; ---------------------------------------------------------------- A = tema (0 = silencio)
_sid_tema:
	php
	sei
	sta _tema
	pha
	ldx #20
	lda #0
:	sta som,x
	dex
	bpl :-
	sta via
	sta modo
	ldx #2
:	sta nota,x
	sta puerta,x
	sta corta,x
	sta desl,x
	sta vl,x
	sta vh,x
	lda #1
	sta dur,x
	dex
	bpl :-
	sta cuenta
	pla
	beq @fin
	asl
	asl
	asl
	tay			; 8 bytes por tema, el primero de los cuales no se usa
	lda temas-8,y
	sta tempo
	ldx #0
:	lda temas-7,y
	sta oll,x
	lda temas-6,y
	sta olh,x
	iny
	iny
	lda #<vacia
	sta frl,x
	lda #>vacia
	sta frh,x
	inx
	cpx #3
	bne :-
@fin:	plp
	rts
vacia:	.byte 0
; ---------------------------------------------------------------- A = efecto
_sid_efecto:
	php
	sei
	tay
	lda efel,y
	sta pt
	lda efeh,y
	sta pt+1
	ldy #0
@voz:	lda (pt),y		; voz, prioridad, direccion; 255 = fin. Voz 3 = muestra; 4 = la que menos se note
	bmi @fin
	cmp #3
	beq @mues
	tax
	cpx #4
	bne :+
	jsr elige
:	iny
	lda (pt),y
	cmp efp,x
	bcc @no
	sta efp,x
	iny
	lda (pt),y
	sta efl,x
	iny
	lda (pt),y
	sta efh,x
	lda #1
	sta efi,x
	iny
	bne @voz
@no:	iny
	iny
	iny
	bne @voz
@mues:	iny
	lda (pt),y
	sty t1
	jsr suena
	ldy t1
	iny
	bne @voz
@fin:	plp
	rts
; la voz que ya este tomada, para no quitar dos; si no, una que ahora calle; si no, la del acompanamiento
elige:	ldx #2
:	lda efh,x
	bne @r
	dex
	bpl :-
	ldx #1
	jsr calla
	bcs @r
	dex
	jsr calla
	bcs @r
	ldx #2
	jsr calla
	bcs @r
	dex
@r:	rts
calla:	lda nota,x		; acarreo = en silencio, y para rato
	beq @si
	lda puerta,x
	cmp #$FF
	beq @no
	lda dur,x
	cmp #3
	rts
@si:	sec
	rts
@no:	clc
	rts
; ---------------------------------------------------------------- un fotograma
sid_toca:
	lda _tema
	bne :+
	jmp salida
:	dec cuenta
	bne :+
	lda tempo
	sta cuenta
:	ldx #2
voz:	lda cuenta
	cmp tempo
	bne @noes
	dec dur,x
	bne @sigue
	jsr nueva
	jmp @sigue
@noes:	cmp #AVISO
	bne @sigue
	lda dur,x
	cmp #1
	bne @sigue
	jsr asoma
@sigue:	lda nota,x
	bne :+
	jmp otra
:	jsr anda
otra:	dex
	bpl voz
	jsr filtro
; ---------------------------------------------------------------- al chip
salida:	ldx #2
@v:	ldy x7,x
	lda efh,x
	bne @efe
	lda _tema
	beq @calla
	lda som+2,y
	sta SID+2,y
	lda som+3,y
	sta SID+3,y
	lda som+5,y
	sta SID+5,y
	lda som+6,y
	sta SID+6,y
	lda som,y
	sta SID,y
	lda som+1,y
	sta SID+1,y
	lda som+4,y
@calla:	sta SID+4,y
	jmp @s
@efe:	sta pt+1
	lda efl,x
	sta pt
	sty t0
	lda efi,x
	beq @corre
	dec efi,x		; corta en seco lo que sonaba, para que el ataque salga siempre igual
	ldy #0
	lda (pt),y
	sta efa,x
	iny
	lda (pt),y
	sta efs,x
	lda #2
	jsr avanza
	ldy t0
	lda #0
	sta SID+4,y
	sta SID+5,y
	sta SID+6,y
	jmp @s
@corre:	lda efa,x
	sta SID+5,y
	lda efs,x
	sta SID+6,y
	ldy #0			; onda, ancho de pulso y frecuencia
	lda (pt),y
	cmp #$FF
	beq @acaba
	pha
	iny
	lda (pt),y
	ldy t0
	sta SID+3,y
	ldy #2
	lda (pt),y
	ldy t0
	sta SID,y
	ldy #3
	lda (pt),y
	ldy t0
	sta SID+1,y
	pla
	sta SID+4,y
	lda #4
	jsr avanza
	jmp @s
@acaba:	jsr vuelve
	jmp @v			; y la musica sigue en este mismo fotograma
@s:	dex
	bmi :+
	jmp @v
:	lda via			; el filtro solo para las voces de la musica
	ldx #2
:	ldy efh,x
	beq :+
	and nbit,x
:	dex
	bpl :--
	ora res
	sta SID+23
	lda modo
	ora #15
	ldx digi
	bne :+
	sta SID+24
:	rts
; La nota que habia debajo sigue: ataque inmediato y se queda al volumen que tendria ya, para que no vuelva a empezar
vuelve:	ldy x7,x
	lda #0
	sta efh,x
	sta efp,x
	sta SID+4,y		; suelta: sin esto el chip no volveria a subir la envolvente
.ifdef PRUEBA
	lda bitv,x
	asl
	asl
	asl
	asl
	ora soltada
	sta soltada
.endif
	lda nota,x
	beq @sin
	lda puerta,x
	cmp #$FF
	bne @sin
	ldy insn,x		; los de la nota, no los que dejara otro efecto
	lda i_ad,y
	and #15
	tay
	lda mitad,y		; fotogramas en que cae a la mitad
	sta t0
	lda #15
	sta t1
	lda edad,x
:	sec
	sbc t0
	bcc :+
	lsr t1
	bne :-
:	ldy insn,x
	lda i_sr,y
	lsr
	lsr
	lsr
	lsr
	cmp t1
	bcs :+
	lda t1
:	cmp #0
	beq @nada
	asl
	asl
	asl
	asl
	sta t1
	lda i_sr,y
	and #15
	ora t1
	ldy x7,x
	sta som+6,y
	lda efa,x		; el chip tarda si el ataque es mas rapido que la caida que habia: la misma, si es corta
	and #15
	cmp #5
	bcc :+
	lda #0
:	asl
	asl
	asl
	asl
	sta som+5,y
	rts
@nada:	lda #$FE		; ya se habia apagado
	sta puerta,x
@sin:	ldy x7,x		; sin nota: que no quede el rabo del efecto
	lda #0
	sta som+5,y
	sta som+6,y
	rts
mitad:	.byte 1,1,1,1,1,2,2,3,3,9,17,28,35,104,172,255
avanza:	clc
	adc efl,x
	sta efl,x
	bcc :+
	inc efh,x
:	rts
; ---------------------------------------------------------------- lee la nota siguiente de la voz X
lee:	lda frl,x		; deja pt en la nota, y A = duracion
	sta pt
	lda frh,x
	sta pt+1
	ldy #0
	lda (pt),y
	bne @ya
@fra:	lda oll,x
	sta pt
	lda olh,x
	sta pt+1
	ldy #1
	lda (pt),y
	bne @hay
	iny			; fin: vuelta a empezar
	lda (pt),y
	sta oll,x
	iny
	lda (pt),y
	sta olh,x
	jmp @fra
@hay:	sta frh,x
	dey
	lda (pt),y
	sta frl,x
	lda oll,x
	clc
	adc #2
	sta oll,x
	bcc lee
	inc olh,x
	jmp lee
@ya:	rts
asoma:	jsr lee			; un poco antes: si viene una nota nueva, apaga la envolvente
	ldy #1
	lda (pt),y
	bmi @no
	lda nota,x
	beq @no
	lda #$FE
	sta puerta,x
	ldy x7,x
	lda #0
	sta som+5,y
	sta som+6,y
@no:	rts
nueva:	jsr lee
	sta dur,x
	lda frl,x
	clc
	adc #3
	sta frl,x
	bcc :+
	inc frh,x
:	ldy #1
	lda (pt),y
	bne :+
	lda #$FE		; silencio: suelta la nota
	sta puerta,x
	rts
:	bpl @nota
	and #127		; llega deslizando: misma envolvente
	sta nota,x
	lda #1
	sta desl,x
	rts
@nota:	sta nota,x
	iny
	lda (pt),y
	sta insn,x
	tay
	lda #0
	sta edad,x
	lda #$FF
	sta puerta,x
	lda i_ond,y
	sta ond,x
	lda i_cor,y
	sta corta,x
	lda #0
	sta desl,x
	sta vl,x
	sta vh,x
	lda i_vre,y
	sta vt,x
	lda i_pul,y
	beq :+			; 0 = el pulso sigue por donde iba
	sta ph,x
	lda #0
	sta pl,x
	sta pd,x
:	lda i_dig,y
	beq :+
	sty t1
	jsr suena
	ldy t1
:	lda i_fil,y
	bne @fil
	lda via
	and nbit,x
	sta via
	jmp @adsr
@fil:	sty t1
	tay
	lda f_res-1,y
	sta res
	lda f_mod-1,y
	sta modo
	lda f_ini-1,y
	beq :+			; 0 = sigue donde estaba
	sta fch
	lda #0
	sta fcl
:	lda f_fin-1,y
	sta fob
	lda f_vel-1,y
	sta fvl
	lda via
	ora bitv,x
	sta via
	ldy t1
@adsr:	lda i_ad,y
	pha
	lda i_sr,y
	ldy x7,x
	sta som+6,y
	pla
	sta som+5,y
	rts
; ---------------------------------------------------------------- mueve la voz X: onda, tono, vibrato y pulso
anda:	inc edad,x
	bne :+
	dec edad,x
:	lda corta,x
	beq :+
	dec corta,x
	bne :+
	lda #$FE
	sta puerta,x
:	ldy ond,x
	lda w_ct,y
	cmp #$FF
	bne :+
	lda w_no,y
	tay
	lda w_ct,y
:	and puerta,x
	sta t0
	tya
	clc
	adc #1
	sta ond,x
	lda w_no,y
	ldy x7,x
	pha
	lda t0
	sta som+4,y
	pla
	bpl @rel
	and #127		; nota fija (tambores)
	tay
	lda notl,y
	sta fl,x
	lda noth,y
	sta fh,x
	jmp @suma
@rel:	clc
	adc nota,x
	tay
	lda desl,x
	bne @des
	lda notl,y
	sta fl,x
	lda noth,y
	sta fh,x
	jmp @vib
@des:	lda notl,y		; se acerca un cuarto de lo que falta
	sec
	sbc fl,x
	sta pt
	lda noth,y
	sbc fh,x
	sta pt+1
	asl
	php
	ror pt+1
	ror pt
	plp
	ror pt+1
	ror pt
	lda pt
	ora pt+1
	beq @llega
	lda pt
	and pt+1
	cmp #$FF
	beq @llega
	lda fl,x
	clc
	adc pt
	sta fl,x
	lda fh,x
	adc pt+1
	sta fh,x
	jmp @vib
@llega:	lda notl,y
	sta fl,x
	lda noth,y
	sta fh,x
	lda #0
	sta desl,x
@vib:	sty t0
	ldy insn,x
	lda i_vho,y
	beq @suma
	sta t1
	lda vt,x
	bpl @esp
	and #7			; fases: 0-1 sube, 2-5 baja, 6-7 sube
	pha
	inc vt,x
	lda vt,x
	ora #$80
	sta vt,x
	ldy t0
	lda notl+1,y
	sec
	sbc notl,y
	sta pt
	lda noth+1,y
	sbc noth,y
	sta pt+1
	ldy t1
:	lsr pt+1
	ror pt
	dey
	bne :-
	pla
	cmp #2
	bcc @sube
	cmp #6
	bcs @sube
	lda vl,x
	sec
	sbc pt
	sta vl,x
	lda vh,x
	sbc pt+1
	sta vh,x
	jmp @suma
@sube:	lda vl,x
	clc
	adc pt
	sta vl,x
	lda vh,x
	adc pt+1
	sta vh,x
	jmp @suma
@esp:	dec vt,x		; al pasar de 0 queda en 255: fase 7
	bpl @suma
	lda #$80
	sta vt,x
@suma:	ldy x7,x
	lda fl,x
	clc
	adc vl,x
	sta som,y
	lda fh,x
	adc vh,x
	sta som+1,y
; pulso: va y viene entre dos anchos
	ldy insn,x
	lda i_pve,y
	beq @quie
	sta t0
	lda pd,x
	bne @baja
	lda pl,x
	clc
	adc t0
	sta pl,x
	bcc @quie
	inc ph,x
	lda ph,x
	cmp i_pma,y
	bcc @quie
	dec pd,x
	bne @quie
@baja:	lda pl,x
	sec
	sbc t0
	sta pl,x
	bcs @quie
	dec ph,x
	lda ph,x
	cmp i_pmi,y
	bne :+
	inc pd,x
:
@quie:	ldy x7,x
	lda pl,x
	sta som+2,y
	lda ph,x
	sta som+3,y
	rts
; ---------------------------------------------------------------- el corte se guarda en escala musical; cada chip lo entiende a su manera
filtro:	lda via
	beq @r
	lda fch
	cmp fob
	beq @pon
	bcs @baja
	lda fcl
	adc fvl
	sta fcl
	bcc @pon
	inc fch
	bne @pon
@baja:	lda fcl
	sbc fvl
	sta fcl
	bcs @pon
	dec fch
@pon:	ldy fch
	lda _sid_modelo
	beq :+
	lda c6581,y
	sta SID+22
	rts
:	lda c8580,y
	sta SID+22
@r:	rts
; ---------------------------------------------------------------- muestras: A = numero (1...). En el 8580 casi no se oirian y se dejan
suena:
	ldy _sid_modelo
	beq @r
	tay
.ifndef PRUEBA
	lda #$7F
	sta $DD0D
	lda $DD0D
	lda m_ini-1,y
	sta nlee+2
	lda #0
	sta nlee+1
	lda m_fin-1,y
	sta nfin+1
	lda modo
	sta nmodo+1
	lda #<245		; 4 kHz
	sta $DD04
	lda #>245
	sta $DD05
	lda #$81
	sta $DD0D
	lda #$11
	sta $DD0E
.endif
	sty digi
@r:	rts
sid_nmi:
	pha
nlee:	lda $FF00
nmodo:	ora #0
	sta SID+24
	inc nlee+1
	bne nsal
	inc nlee+2
	lda nlee+2
nfin:	cmp #0
	bne nsal
	lda #$7F
	sta $DD0D
	lda #0
	sta digi
nsal:	lda $DD0D
	pla
	rti
	.rodata
	.include "siddatos.inc"
