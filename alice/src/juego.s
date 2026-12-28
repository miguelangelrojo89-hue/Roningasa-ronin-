; El Roningasa Ronin para el Matra Alice 32 sin ampliar (8 K). Ensamblador crasm (6803).
; Las reglas son las del QL (../../src/juego/game.c), con sus mismas casillas y 50 pasos por segundo. La casilla es aqui un caracter de 8 x 10
; que se redefine: los suelos y demas van en el juego G'0 del EF9345 (bloque 3) y los personajes en el G'10 (bloque 4), compuestos con su fondo.
        cpu 6803
; ---------- maquina ----------
PORT1   = $02
PORT2   = $03
TCSR    = $08
TCNT    = $09
OCR     = $0B
R0      = $BF20
R1      = $BF21
R2      = $BF22
R3      = $BF23
R4      = $BF24
R5      = $BF25
R6      = $BF26
XR0     = $BF28
XR1     = $BF29
XR3     = $BF2B
PALANCA = $BF30
ALTAVOZ = $BFFF
G       = $3000                 ; el nivel: 15 filas de 32; bits 0-4 la casilla, 5-7 quien la tapa (0 nadie)
; ---------- casillas ----------
B_CUERDA = 1
B_ESCAL = 2
B_MONEDA = 3
B_LLAVE = 4
B_PUERTA = 5
B_ABIERTA = 6
B_PINCHO = 11
SOLIDO  = 12                    ; de aqui en adelante no se pasa
B_LADRI = 12
B_ROCA  = 13
; ---------- pagina cero ----------
k       = $80
kk      = $81
pk      = $82
p_x     = $83
p_y     = $84
p_sx    = $85
p_sy    = $86
p_air   = $87
p_jl    = $88
p_prone = $89
p_swing = $8A
p_ja    = $8B
p_face  = $8C
p_mx    = $8D
p_my    = $8E
nen     = $8F
state   = $90
coins   = $91
haskey  = $92
hud     = $93
fireq   = $94
lvl     = $95
lives   = $96
score   = $97                   ; 2
rs      = $99                   ; 2
coint   = $9B                   ; 2
doorx   = $9D
doory   = $9E
fc      = $9F
ec      = $A0
wc      = $A1
nuevo   = $A2
ax      = $A3
ay      = $A4
pt      = $A5
i       = $A6
j       = $A7
nx      = $A8
dr      = $A9
hitp    = $AA
t1      = $AB
t2      = $AC
t3      = $AD
t4      = $AE
cc      = $AF                   ; caracter, juego, colores
cb      = $B0
ca      = $B1
fi      = $B2                   ; fila y columna, como las quiere el EF9345
co      = $B3
ptr     = $B4                   ; 2
pt2     = $B6                   ; 2
np      = $B8                   ; dibujo que se pide: figura (bit 7, girada), x, fila, lineas
nxp     = $B9
nr      = $BA
ns      = $BB
sp      = $BC                   ; 2: ficha del dibujo
due     = $BE
cu      = $BF                   ; caracter siguiente
fa      = $C0
pot     = $C1
co0     = $C2
nc      = $C3
tt      = $C4                   ; 10: las lineas de la casilla
per     = $CE                   ; 2: medio periodo del altavoz
niv     = $D0
ruido   = $D1
sem     = $D2
sdur    = $D3
sdel    = $D4                   ; 2
mus     = $D6
mptr    = $D7                   ; 2
mdur    = $D9
ult     = $DA                   ; 2
npas    = $DC
mant    = $DD
viejos  = $DE
nvi     = $E9
star    = $DF                   ; 2
frm     = $E1
lin     = $E2                   ; 2
colbase = $E4
tmp     = $E6                   ; 2
tem     = $E8
; ---------- fichas en RAM ----------
ENEM    = $3220                 ; 6 de 16: x y sx sy cd dead paso face dir mx my
ESTR    = $3280                 ; 8 de 8: on y xf(2) d casilla(2)
SPR     = $32C0                 ; 7 de 20: figura x fila lineas juego cuantas casillas(12)
VIEJA   = $334C                 ; 12
EXPA    = $3358                 ; 3 columnas de 40: mascara y dibujo, 20 lineas cada una
COLOR   = $33D0                 ; tinta de cada casilla
CIFRAS  = $33E8                 ; 6
FINRAM  = G+480

        * = $3400
; ============================================================ arranque
INICIO  sei
        IF SIM
        lds #$AFF0
        ELSE
        lds #$4FFF
        ENDC
        ldaa #1
        staa $301A              ; 40 columnas
        jsr $D42C               ; la ROM prepara el EF9345
        jsr ATIENDE
        ldaa #$23               ; DOR: G'0 en el bloque 3, G'10 en el 4 y G'11 en el 5
        ldab #$84
        jsr INDIR
        ldaa #0                 ; margen negro y sin cursor
        ldab #$82
        jsr INDIR
        ldaa #$7E               ; la interrupcion del reloj: el altavoz
        staa $3206
        ldx #SUENAI
        stx $3207
        clr TCSR
        ldx #$80
IN0     clr 0,x
        inx
        cpx #$F0
        bne IN0
        ldx #$ACE1
        stx rs
        ldaa #1
        staa mus
        ldx #COLORES
        ldab #0
IN1     ldaa 0,x                ; los colores, a RAM: el del suelo cambia con el nivel
        stx ptr
        ldx #COLOR
        abx
        staa 0,x
        ldx ptr
        inx
        incb
        cmpb #20
        bne IN1
        jsr CARGAC              ; los caracteres
        ldx #FIGURAS            ; las giradas
        stx ptr
        ldx #FIGINV
        stx pt2
IN2     ldx ptr
        ldd 0,x
        std t3
        ldd 2,x
        std tmp
        ldab #4
        abx
        stx ptr
        jsr GIRA
        ldx pt2
        ldd t3
        std 0,x
        ldd tmp
        std 2,x
        ldab #4
        abx
        stx pt2
        cpx #FIGINV+280
        bne IN2
        cli
MENU    jsr BORRA
        ldx #T_MENU
        jsr TEXTOS
        clr tem
        jsr MUSINI
        clr k
        ldx #G                  ; sin nivel: un paseo por el menu
        jsr VACIAG
        ldx #ENEM
        jsr VACIAG_
        ldaa #$41
        staa pk
        clr nxp
MN1     jsr TECLAS
        jsr ESPERA
        ldaa nxp
        adda #2
        cmpa #228
        bcs MN2
        clra
MN2     staa nxp
        ldab #0
        bita #4
        beq MN3
        ldab #1
        bita #8
        beq MN3
        ldab #2
MN3     stab np
        ldaa #7
        staa nr
        clr ns
        ldab #0
        jsr FICHA
        jsr DIBUJA
        jsr SONTIC
        ldab #$41
        jsr PULSA
        ldaa k
        staa pk
        tstb
        beq MN1
        ldaa TCNT+1             ; el azar sale de cuando se pulsa
        oraa #1
        staa rs+1
        ldaa #NIVEL0
        staa lvl
        ldaa #1
        jsr CARGA
; ============================================================ el juego
JUEGO   jsr PONNIV
        clr nuevo
BUCLE   jsr TECLAS
        jsr ESPERA              ; npas: pasos que tocan
BU1     jsr PASO
        IF SIM
        jsr S_PASO
        ENDC
        ldaa nuevo
        bne BU2
        dec npas
        bne BU1
        jsr PINTA
        jsr SONTIC
        bra BUCLE
BU2     clr nuevo
        cmpa #2
        beq JUEGO
        cmpa #3
        bne BU3
        jmp MENU
BU3     jsr AVISO
        bra BUCLE

; espera a que pasen al menos dos cincuentavos; lo que sobre cuenta para la siguiente
ESPERA  jsr LEETIC
        subd ult
        subd #40000
        bcs ESPERA
        ldx #40000
        cmpa #20000>>8
        ldab #2
        bcs ES1
        incb
        ldx #60000
ES1     stab npas
        stx tmp
        ldd ult
        addd tmp
        std ult
        rts
        IF SIM
LEETIC  jsr S_TIC
        ELSE
LEETIC  ldd TCNT
        ENDC
        rts

; ============================================================ teclado y palanca
; k: 1 ENTER, 2 izquierda, 4 arriba, 16 derecha, 64 disparo, 128 abajo
        IF SIM
TECLAS  jmp S_TECLA
        ELSE
TECLAS  clr k
        ENDC
        ldx #TABTEC
TE1     ldaa 0,x
        beq TE3
        staa PORT1
        ldab 1,x                ; linea; 0: la de las flechas, que sale por el puerto 2
        beq TE4
        nop
        bitb ALTAVOZ
        bra TE5
TE4     ldab #2
        nop
        bitb PORT2
TE5     bne TE2
        ldaa 2,x
        oraa k
        staa k
TE2     inx
        inx
        inx
        bra TE1
TE3     ldaa PALANCA            ; si no hay nada ahi se lee 0 o todo a uno
        tab
        andb #3
        beq TE6
        tab
        andb #12
        beq TE6
        ldx #TABPAL
        ldab #5
TE7     lsra
        bcs TE8
        psha
        ldaa 0,x
        oraa k
        staa k
        pula
TE8     inx
        decb
        bne TE7
TE6     ldaa k                  ; la M: musica si o no
        anda #8
        cmpa mant
        staa mant
        beq TE9
        tsta
        beq TE9
        ldaa mus
        eora #1
        staa mus
        jsr MUSINI
TE9     rts
TABTEC  db $FD,4,4, $FD,1,128, $7F,2,2, $FE,4,16, $7F,8,64, $BF,8,1, $F7,32,8, $F7,0,2, $EF,0,16, $DF,0,128, $BF,0,4, 0
TABPAL  db 4,128,2,16,64

; ============================================================ sonido
SUENAI  ldaa TCSR
        ldd OCR
        addd per
        std OCR
        ldaa niv
        eora #$80
        staa niv
        staa ALTAVOZ
        ldaa ruido
        beq SI1
        ldaa sem                ; ruido: cada medio periodo sale distinto
        ldab #77
        mul
        addb #41
        stab sem
        clra
        asld
        asld
        addd #150
        std per
SI1     rti
; efecto A
SUENA   psha
        pshb
        pshx
        ldab #5
        mul
        ldx #EFECTOS
        abx
        ldd 0,x
        std per
        ldd 2,x
        std sdel
        ldaa 4,x
        tab
        anda #$7F
        staa sdur
        andb #$80
        stab ruido
        jsr SONON
        pulx
        pulb
        pula
        rts
SONON   ldd TCNT
        addd #200
        std OCR
        ldaa #8
        staa TCSR
        rts
; una vez por cuadro
SONTIC  ldaa sdur
        beq ST1
        deca
        staa sdur
        beq ST0
        ldd per
        addd sdel
        std per
        rts
ST0     clr ruido
        clr mdur
ST1     ldaa mus
        beq CALLA
        ldaa mdur
        beq ST3
        dec mdur
        cmpa #2                 ; un respiro entre nota y nota
        bne ST2
CALLA   clr TCSR
ST2     rts
ST3     ldx mptr
        ldaa 0,x
        bne ST4
        jsr MUSINI
        bra ST3
ST4     inx
        stx mptr
        tab
        anda #$F0               ; arriba la nota, abajo lo que dura
        lsra
        lsra
        lsra
        andb #15
        aslb
        stab mdur
        tab
        beq CALLA               ; nota 0: silencio
        ldx #NOTAS-2
        abx
        ldd 0,x
        std per
        bra SONON
MUSINI  ldx #MUS1
        ldaa tem
        beq MI1
        ldx #MUS2
MI1     stx mptr
        clr mdur
        rts

; ============================================================ EF9345
ATIENDE tst R0
        bmi ATIENDE
        rts
; A al registro indirecto B ($80 + numero)
INDIR   jsr ATIENDE
        staa R1
        stab XR0
        rts
; el caracter cc, cb, ca en la fila fi y columna co
PONE    tst R0
        bmi PONE
        ldd cc
        std R1
        ldaa ca
        staa R3
        ldd fi
        std R6
        clra
        staa XR0                ; KRF: escribe los tres octetos
        IF SIM&1
        jsr S_KRF
        ENDC
        rts
; toda la pantalla en negro
BORRA   ldd #$2000
        std cc
        ldaa #$70
        staa ca
        clr fi
BO1     clr co
BO2     bsr PONE
        inc co
        ldaa co
        cmpa #40
        bne BO2
        ldaa fi
        bne BO3
        ldaa #7
BO3     inca
        staa fi
        cmpa #32
        bne BO1
        rts
; lista de textos en X: fila, columna, colores (bit 3: tamano doble), letras y 0; acaba en 255
TEXTOS  ldaa 0,x
        cmpa #255
        beq TXF
        bsr TEXTO
        bra TEXTOS
TEXTO   ldd 0,x
        std fi
        ldaa 2,x
        inx
        inx
        inx
        staa ca
        clr cb
        bita #8
        bne TXG
TX1     ldaa 0,x
        inx
        tsta
        beq TXF
        staa cc
        bsr PONE
        inc co
        bra TX1
TXF     rts
TXG     anda #$F7
        staa ca
        ldaa #$0A               ; doble ancho y alto: el caracter, repetido en las cuatro casillas
        staa cb
TG1     ldaa 0,x
        inx
        tsta
        beq TXF
        staa cc
        jsr PONE
        inc co
        jsr PONE
        inc fi
        jsr PONE
        dec co
        jsr PONE
        dec fi
        inc co
        inc co
        bra TG1
; manda al bloque del jugo G'0 los caracteres
CARGAC  ldx #FORMAS
        ldaa #32
        staa cu
CG1     bsr DEFINE
        inc cu
        cpx #FORMAS+NFORMAS*10
        bne CG1
        clr t4                  ; las estrellas: dos figuras en cuatro posiciones
CG2     ldaa t4
        lsra
        bcc CG3
        ldx #ESTRB
        bra CG4
CG3     ldx #ESTRA
CG4     staa t3                 ; puntos que se corre
        ldab #0
CG5     ldaa 0,x
        inx
        pshb
        ldab t3
        beq CG7
CG6     asla
        decb
        bne CG6
CG7     pulb
        stx ptr
        ldx #EXPA
        abx
        staa 0,x
        ldx ptr
        incb
        cmpb #10
        bne CG5
        ldx #EXPA
        bsr DEFINE
        inc cu
        inc t4
        ldaa t4
        cmpa #8
        bne CG2
        rts
; el caracter cu de G'0 con las 10 lineas de X, que avanza
DEFINE  ldaa cu
        tab
        lsra
        lsra
        andb #3
        orab #$C0
DE0     tst R0
        bmi DE0
        staa R4
        ldaa #$34               ; OCT con el puntero auxiliar
        staa R0
        ldaa #10
        staa t1
DE1     ldaa 0,x
        inx
DE2     tst R0
        bmi DE2
        stab R5
        staa XR1
        IF SIM&1
        jsr S_OCT
        ENDC
        addb #4
        dec t1
        bne DE1
        rts

; ============================================================ el nivel
VACIAG  clr 0,x
        inx
        cpx #FINRAM
        bne VACIAG
        rts
; que hay en la casilla (A, B): A = casilla, y de SOLIDO en adelante no se pasa. Guarda en X su sitio
CASI    cmpa #28
        bcc CA1
        cmpb #15
        bcc CA1
        staa ax
        tba
        ldab #32
        mul
        orab ax
        adda #G>>8
        std ptr
        ldx ptr
        ldaa 0,x
        anda #31
        cmpa #SOLIDO
        rts
CA1     ldaa #B_LADRI
        cmpa #SOLIDO
        rts
; se sostiene algo en (A, B)? carry a cero si se sostiene
SOSTEN  psha
        pshb
        bsr CASI
        cmpa #B_CUERDA
        beq SO1
        cmpa #B_ESCAL
        beq SO1
        pulb
        pula
        incb
        bsr CASI
        bcc SO2
        cmpa #B_ESCAL
        beq SO2
        sec
        rts
SO1     pulb
        pula
SO2     clc
        rts
; carga el nivel lvl; A = 1, partida nueva
CARGA   tsta
        beq CR0
        clra
        clrb
        std score
        std coint
        clr coins
        ldaa #3
        staa lives
CR0     ldx #ENEM
        jsr VACIAG_
        clr nen
        clr haskey
        ldx #NIVELES
        ldab lvl
        beq CR2
CR1     ldaa 0,x                ; busca el nivel: cada uno acaba en $E0
        inx
        cmpa #$C0
        bcs CR1
        cmpa #$E0
        beq CR1B
        inx
        bra CR1
CR1B    decb
        bne CR1
CR2     stx ptr
        ldx #G
        stx pt2
CR3     ldx ptr                 ; abre: ver niveles.py
        ldaa 0,x
        inx
        cmpa #$E0
        beq CR9
        bcc CR6
        tab
        andb #31
        stab t1
        cmpa #$C0
        bcc CR4
        lsra
        lsra
        lsra
        lsra
        lsra
        inca
        bra CR5
CR4     ldaa 0,x
        inx
        adda #7
CR5     stx ptr
        ldab t1
        ldx pt2
CR5B    stab 0,x
        inx
        deca
        bne CR5B
        stx pt2
        bra CR3
CR6     anda #31                ; copia de t1 filas mas arriba
        staa t1
        ldaa 0,x
        inx
        adda #2
        staa t2
        stx ptr
        ldaa t1
        ldab #32
        mul
        std tmp
        ldd pt2
        subd tmp
        std tmp
CR7     ldx tmp
        ldaa 0,x
        inx
        stx tmp
        ldx pt2
        staa 0,x
        inx
        stx pt2
        dec t2
        bne CR7
        bra CR3
CR9     clr ay                  ; busca al ronin, a los guardias y la puerta
        ldx #ENEM
        stx pt2
        ldx #G
CS1     clr ax
CS2     ldaa 0,x
        cmpa #B_PUERTA
        bne CS3
        ldd ax
        std doorx
        bra CS9
CS3     cmpa #19
        bcs CS9
        clr 0,x
        cmpa #19
        bne CS5
        ldd ax
        std p_x
        std p_sx
        bra CS9
CS5     pshx
        psha
        ldx pt2
        ldd ax
        std 0,x
        std 2,x
        pula
        ldab #1
        cmpa #20
        beq CS6
        ldab #255
CS6     stab 7,x
        stab 8,x
        ldab #16
        abx
        stx pt2
        inc nen
        pulx
CS9     inx
        inc ax
        ldaa ax
        cmpa #28
        bne CS2
        inx
        inx
        inx
        inx
        inc ay
        ldaa ay
        cmpa #15
        bne CS1
        ldaa #1
        staa p_face
        clr p_air
        clr p_jl
        clr p_prone
        clr p_swing
        clr fireq
        clr p_mx
        clr p_my
        clr p_ja
        clr state
        ldaa #2
        staa nuevo
        rts
VACIAG_ clr 0,x                 ; las fichas de guardias, estrellas y dibujos
        inx
        cpx #VIEJA
        bne VACIAG_
        rts

; ============================================================ un paso: 1/50 de segundo, en el orden del QL
PASO    ldaa k
        bita #64
        beq PA1
        ldaa pk
        bita #64
        bne PA1
        ldaa #6
        staa fireq
PA1     ldaa state
        bne PA5
        jsr BALAS
        inc fc
        ldaa fc
        cmpa #4
        bcs PA2
        clr fc
        jsr RONIN
PA2     inc ec
        ldaa ec
        cmpa #11
        bcs PA3
        clr ec
        jsr GUARDIAS
PA3     ldaa k
        staa pk
        rts
PA5     cmpa #1
        bne PA7
        inc wc
        ldaa wc
        cmpa #75
        bcc PA6
        bsr PULSA1
        beq PA3
PA6     clr wc
        inc lvl
        ldaa lvl
        cmpa #NNIV
        bcs PA6B
        ldaa #4
        staa state
        ldaa #1
        staa nuevo
        bra PA3
PA6B    clra
        jsr CARGA
        bra PA3
PA7     ldaa wc
        cmpa #100
        bcc PA8
        inc wc
PA8     bsr PULSA1
        bne PA9
        ldaa wc
        cmpa #61
        bcs PA3
        ldab #64
        bsr PULSA
        beq PA3
PA9     ldaa #3                 ; al menu
        staa nuevo
        bra PA3
PULSA1  ldab #1
PULSA   ldaa pk                 ; recien pulsada la tecla B?
        coma
        anda k
        staa t1
        andb t1
        rts

AZAR    ldaa rs                 ; rs ^= rs<<7; rs ^= rs>>9; rs ^= rs<<8
        lsra
        ldab rs+1
        rorb
        ldaa #0
        rora
        eorb rs
        stab rs
        eora rs+1
        staa rs+1
        ldab rs
        lsrb
        eorb rs+1
        stab rs+1
        tba
        eorb rs
        stab rs
        rts

QUIETOS clr p_mx
        clr p_my
        clr p_ja
        ldx #ENEM
QU1     clr 9,x
        clr 10,x
        ldab #16
        abx
        cpx #ENEM+96
        bne QU1
        rts
MUERE   ldaa state
        bne QUF
        ldaa #E_MUERTE
        jsr SUENA
        ldaa hud
        oraa #1
        staa hud
        dec lives
        ldaa lives
        bgt MU1
        ldaa #2
        staa state
        ldaa #1
        staa nuevo
        clr wc
QUF     rts
MU1     ldd p_sx
        std p_x
        clr p_air
        clr p_prone
        ldx #ESTR
MU2     clr 0,x
        ldab #8
        abx
        cpx #ESTR+64
        bne MU2
        ldx #ENEM
MU3     ldd 2,x
        std 0,x
        ldab #16
        abx
        cpx #ENEM+96
        bne MU3
        bra QUIETOS
; ronin y guardia en la misma casilla?
TOCAN   ldaa state
        oraa p_air
        bne QUF
        ldx #ENEM
        ldab nen
TC1     tst 5,x
        bne TC2
        ldaa 0,x
        cmpa p_x
        bne TC2
        ldaa 1,x
        cmpa p_y
        beq MUERE
TC2     pshb
        ldab #16
        abx
        pulb
        decb
        bne TC1
        rts
SUMA    addd score              ; D puntos
        std score
        ldaa hud
        oraa #1
        staa hud
        rts

; ------------------------------------------------------------ el ronin
; hacia donde: izquierda, derecha o donde mire
DIRE    ldaa kk
        ldab #255
        bita #2
        bne DI1
        ldab #1
        bita #16
        bne DI1
        ldab p_face
DI1     stab dr
        addb p_x
        stab nx
        rts
RONIN   ldaa k
        staa kk
        ldd p_x
        std tt                  ; donde estaba
        ldaa p_air
        staa p_ja
        ldaa p_swing
        beq RO1
        dec p_swing
RO1     ldaa p_air
        beq RO2
        deca
        staa p_air
        bne RO3
RO2     ldd p_x
        jsr SOSTEN
        bcc RO3
        inc p_y                 ; cae
        clr p_prone
        clr fireq
        jmp RO50
RO3     ldaa kk
        bita #4
        bne RO4
        clr p_jl
        jmp RO20
RO4     ldaa p_jl
        oraa p_air
        bne RO10
        ldd p_x
        jsr CASI
        cmpa #B_ESCAL
        beq RO10
        ldd p_x
        incb
        jsr CASI
        bcs RO10
        jsr DIRE
        ldd p_x
        decb
        jsr CASI
        cmpa #B_CUERDA
        bne RO5
        dec p_y                 ; se cuelga
        bra RO10
RO5     ldaa nx
        ldab p_y
        jsr CASI
        cmpa #B_ROCA
        bne RO6
        ldd p_x
        decb
        jsr CASI
        bcc RO6
        ldaa nx
        ldab p_y
        decb
        jsr CASI
        bcc RO6
        ldaa nx                 ; sube a la roca
        staa p_x
        dec p_y
        ldaa dr
        staa p_face
        ldaa #2
        staa p_air
        clr kk
        ldaa #E_ROCA
        bra RO7
RO6     ldaa #4
        staa p_air
        ldaa #E_SALTO
RO7     jsr SUENA
RO10    ldaa #1
        staa p_jl
RO20    clr p_prone
        ldaa kk
        bpl RO21                ; abajo es el bit 7
        ldaa p_air
        bne RO21
        ldd p_x
        jsr CASI
        cmpa #B_ESCAL
        beq RO21
        ldd p_x
        incb
        jsr CASI
        bcs RO21
        inc p_prone
RO21    ldaa fireq
        beq RO30
        jsr DIRE
        ldaa p_air
        oraa p_prone
        bne RO22
        ldaa nx
        ldab p_y
        jsr CASI
        bcs RO23
RO22    clr fireq
        bra RO30
RO23    ldx #ESTR
        ldab #4
        jsr HUECO
        beq RO25
        dec fireq
        bra RO30
RO25    ldd p_x
        jsr LANZA
        ldaa dr
        staa p_face
        ldaa #3
        staa p_swing
        clr fireq
        ldaa #E_TIRO
        jsr SUENA
RO30    ldaa kk
        bita #18
        beq RO35
        ldab #1
        bita #16
        bne RO31
        ldab #255
RO31    stab p_face
        ldaa p_prone
        bne RO50
        tba
        adda p_x
        staa nx
        ldab p_y
        jsr CASI
        bcc RO50
        ldaa nx
        staa p_x
        bra RO50
RO35    bita #4
        beq RO37
        ldd p_x
        jsr CASI
        cmpa #B_ESCAL
        bne RO50
        ldd p_x
        decb
        jsr CASI
        cmpa #B_ESCAL
        bne RO50
        dec p_y
        bra RO50
RO37    bita #128
        beq RO50
        ldd p_x
        incb
        jsr CASI
        bcc RO50
        inc p_y
RO50    ldaa p_x
        suba tt
        staa p_mx
        ldaa p_y
        suba tt+1
        staa p_my
        ldaa p_y
        cmpa #14
        bcc RO51
        ldd p_x
        jsr CASI
        cmpa #B_PINCHO
        bne RO52
RO51    jsr MUERE
RO52    ldd p_x
        jsr CASI
        cmpa #B_MONEDA
        bne RO60
        bsr COGE
        inc coins
        ldd coint
        addd #1
        std coint
        ldd #100
        jsr SUMA
        ldaa #E_MONEDA
        ldab coins
        cmpb #50
        bcs RO53
        clr coins
        inc lives
        ldaa #E_VIDA
RO53    jsr SUENA
        jmp TOCAN
RO60    cmpa #B_LLAVE
        bne RO70
        bsr COGE
        ldaa #1
        staa haskey
        ldaa #E_LLAVE
        jsr SUENA
        ldd doorx
        jsr CASI
        ldaa 0,x
        anda #$E0
        oraa #B_ABIERTA
        staa 0,x
        jsr PINTAC
        ldaa hud
        oraa #5
        staa hud
        bra RO80
RO70    cmpa #B_ABIERTA
        bne RO80
        ldaa state
        bne RO80
        inca
        staa state
        staa nuevo
        clr wc
        ldaa #E_NIVEL
        jsr SUENA
        ldd #500
        jsr SUMA
RO80    jmp TOCAN
COGE    ldaa 0,x                ; quita lo que hay y hace que el ronin se pinte otra vez
        anda #$E0
        staa 0,x
        ldaa #$7E
        staa SPR
        rts
; busca sitio para una estrella entre las B que hay desde X; Z = 1 si lo hay
HUECO   tst 0,x
        beq HU1
        pshb
        ldab #8
        abx
        pulb
        decb
        bne HUECO
        incb
HU1     rts
; estrella nueva en la ficha X, desde la casilla (A, B) hacia dr
LANZA   stab 1,x
        asla
        asla
        asla
        ldab dr
        stab 4,x
        bmi LA1
        adda #7
LA1     ldab #4
        mul
        std 2,x
        inc 0,x
        rts

; ------------------------------------------------------------ los guardias
GUARDIAS ldx #ENEM
        stx sp
        ldaa nen
        staa i
GU1     ldx sp
        tst 5,x
        beq GU2
        jmp GU30
GU2     clr 9,x
        clr 10,x
        inc 6,x
        ldd 0,x
        std t1                  ; t1 = x, t2 = y
        ldaa 4,x
        beq GU3
        deca
        staa 4,x
        bra GU15
GU3     cmpb p_y
        bne GU15
        ldaa t1
        ldab #1
        cmpa p_x
        beq GU15
        bcs GU4
        ldab #255
GU4     stab dr
GU5     adda dr                 ; se ven?
        cmpa p_x
        beq GU6
        staa t3
        ldab t2
        jsr CASI
        bcc GU15
        ldaa t3
        bra GU5
GU6     ldx #ESTR+32
        ldab #4
        jsr HUECO
        bne GU15
        ldd t1
        jsr LANZA
        ldx sp
        ldaa dr
        staa 7,x
        jsr AZAR
        anda #7
        adda #12
        ldx sp
        staa 4,x
        ldaa #E_BALA
        jsr SUENA
GU15    ldd t1
        jsr SOSTEN
        bcc GU16
        ldx sp
        inc 1,x
        ldaa #1
        staa 10,x
        bra GU30
GU16    ldx sp
        ldaa 8,x
        bsr PUEDE
        bcc GU20
        ldx sp
        neg 8,x
        ldaa 8,x
        bsr PUEDE
        bcs GU30
GU20    ldx sp
        ldaa nx
        staa 0,x
        ldaa 8,x
        staa 7,x
        staa 9,x
GU30    ldx sp
        ldab #16
        abx
        stx sp
        dec i
        beq GU31
        jmp GU1
GU31    jmp TOCAN
; puede dar un paso A? carry a cero si puede
PUEDE   adda t1
        staa nx
        ldab t2
        jsr CASI
        bcc PU1
        ldaa nx
        ldab t2
        jmp SOSTEN
PU1     sec
        rts

; ------------------------------------------------------------ las estrellas
BALAS   clr hitp
        ldx #ESTR
        stx star
        clr i
BA1     ldx star
        tst 0,x
        bne BA2
        jmp BA20
BA2     ldd #10                 ; las del ronin, el doble de deprisa
        std tmp
        ldaa i
        cmpa #4
        bcs BA3
        ldd #5
        std tmp
BA3     tst 4,x
        bmi BA4
        ldd 2,x
        addd tmp
        bra BA5
BA4     ldd 2,x
        subd tmp
BA5     std 2,x
        subd #896               ; tambien si es negativo
        bcc BA10
        ldd 2,x
        asld
        asld
        asld
        ldab 1,x
        std t1                  ; casilla
        jsr CASI
        bcs BA6
BA10    ldx star
        clr 0,x
        bra BA20
BA6     ldaa i
        cmpa #4
        bcc BA15
        ldx #ENEM
        ldab nen
        stab j
BA7     tst 5,x
        bne BA8
        ldaa 0,x
        cmpa t1
        bne BA8
        ldaa 1,x
        cmpa t2
        beq BA9
BA8     ldab #16
        abx
        dec j
        bne BA7
        bra BA20
BA9     inc 5,x
        ldaa #E_NINJA
        jsr SUENA
        ldd #200
        jsr SUMA
        bra BA10
BA15    ldd t1
        cmpa p_x
        bne BA20
        cmpb p_y
        bne BA20
        ldaa p_air
        oraa p_prone
        bne BA20
        inc hitp
        bra BA10
BA20    ldx star
        ldab #8
        abx
        stx star
        inc i
        ldaa i
        cmpa #8
        beq BA21
        jmp BA1
BA21    ldaa hitp
        beq BA22
        jmp MUERE
BA22    rts

; ============================================================ dibujo
; la casilla de X, tal como es
PINTAC  stx ptr
        ldab 0,x
        cmpb #32
        bcs PC1
        rts                     ; la tapa alguien
PC1     ldx #COLOR
        abx
        ldaa 0,x
        staa ca
        addb #32
        ldaa #$80
        stab cc
        staa cb
; pone cc, cb, ca en la casilla ptr
PC2     ldd ptr
        asld
        asld
        asld
        anda #15
        adda #11                ; la primera fila del nivel es la 5a de la pantalla
        staa fi
        ldaa ptr+1
        anda #31
        adda #6
        staa co
        jmp PONE
; el nivel entero
PONNIV  jsr BORRA
        ldaa lvl
PN1     cmpa #7
        bcs PN2
        suba #7
        bra PN1
PN2     tab
        ldx #SUELOS
        abx
        ldaa 0,x
        staa COLOR+B_LADRI
        ldx #G
PN3     jsr PINTAC
        ldx ptr
        inx
        stx ptr
        ldaa ptr+1
        anda #31
        cmpa #28
        bne PN3
        ldab #4
        abx
        cpx #G+480
        bne PN3
PN5     ldaa #$80               ; el marco: tejas, bambues y piedra
        staa cb
        ldaa #5
        staa co
PN6     ldaa #18+32
        staa cc
        ldab #$10
        stab ca
        ldaa #$80
        staa cb
        ldaa #10
        staa fi
        jsr PONE
        ldaa #19+32
        staa cc
        ldaa #$60
        staa ca
        ldaa #26
        staa fi
        jsr PONE
        inc co
        ldaa co
        cmpa #35
        bne PN6
        ldaa #20+32
        staa cc
        ldaa #$20
        staa ca
        ldaa #11
        staa fi
PN7     ldaa #5
        staa co
        jsr PONE
        ldaa #34
        staa co
        jsr PONE
        inc fi
        ldaa fi
        cmpa #26
        bne PN7
        ldx #T_HUD
        jsr TEXTOS
        ldaa #5
        staa hud
        ldaa lvl
        inca
        staa tem
        jsr MUSINI              ; la musica del menu se cambia por la del juego
        jsr LEETIC
        std ult
        jmp PINTA
; el aviso del estado 1, 2 o 4
AVISO   ldx #T_SUPER
        ldaa state
        deca
        beq AV1
        ldx #T_FIN
        deca
        beq AV1
        ldx #T_TODO
AV1     jsr TEXTOS
        jmp MARCA
; D en CIFRAS, cinco cifras y un 0
DECIMAL std tmp
        clr t3
DC1     ldx #POT10
        ldab t3
        aslb
        abx
        ldaa #'0'
        staa t4
        ldd 0,x
        std pt2
DC2     ldd tmp
        subd pt2
        bcs DC3
        std tmp
        inc t4
        bra DC2
DC3     ldx #CIFRAS
        ldab t3
        abx
        ldaa t4
        staa 0,x
        clr 1,x
        inc t3
        ldaa t3
        cmpa #5
        bne DC1
        rts
POT10   dw 10000,1000,100,10,1
NUMERO  staa co                 ; columna A, desde la cifra X
        ldaa #9
        staa fi
        clr cb
        ldaa #$30
        staa ca
        jmp TX1
MARCA   ldaa hud
        beq MCF
        ldd score
        bsr DECIMAL
        ldaa #4
        ldx #CIFRAS
        bsr NUMERO
        clra
        ldab coins
        bsr DECIMAL
        ldaa #16
        ldx #CIFRAS+3
        bsr NUMERO
        clra
        ldab lives
        bsr DECIMAL
        ldaa #25
        ldx #CIFRAS+3
        bsr NUMERO
        ldab lvl
        cmpb #NNIV
        bcc MC1
        incb
MC1     clra
        jsr DECIMAL
        ldaa #33
        ldx #CIFRAS+3
        bsr NUMERO
        ldaa hud
        bita #4
        beq MC3
        ldx #T_COGE
        ldaa haskey
        beq MC2
        ldx #T_VE
MC2     jsr TEXTOS
MC3     clr hud
MCF     rts
; lo que se mueve
FICHA   ldaa #20                ; sp = ficha del dibujo B; su due es B + 1
        incb
        stab due
        decb
        mul
        ldx #SPR
        abx
        stx sp
        rts
PINTA   ldaa state
        beq PI1
        rts
PI1     bsr PINTAR
        jsr PINTAG
        jsr PINTAE
        jmp MARCA
; elige la figura y el sitio del ronin
PINTAR  ldd p_x
        jsr CASI
        staa t1                 ; lo que tiene detras
        ldab #11
        tst p_prone
        bne PR9
        tst p_my
        bpl PR1
        cmpa #B_ESCAL
        beq PR1
        tst p_ja
        beq PR7
PR1     cmpa #B_CUERDA
        bne PR2
        ldab #10
        ldaa p_x
        eora p_y
        lsra
        bcc PR9
        decb
        bra PR9
PR2     cmpa #B_ESCAL
        bne PR5
        tst p_mx
        bne PR3
        tst p_my
        bne PR4
PR3     ldd p_x
        incb
        jsr CASI
        bcc PR5
PR4     ldaa p_y                ; trepa: ((y*2 + mitad + x) & 1)
        ldab fc
        cmpb #2
        ldaa #0
        adca p_x
        ldab #8
        lsra
        bcs PR10
        orab #$80
        bra PR10
PR5     tst p_air
        bne PR7
        tst p_mx
        bne PR6
        tst p_my
        bgt PR7
PR6     ldab #7
        tst p_swing
        bne PR9
        ldab #0
        tst p_mx
        beq PR9
        ldaa fc
        cmpa #2
        bcc PR9
        ldab #1
        ldaa p_x
        lsra
        bcs PR9
        incb
        bra PR9
PR7     ldab #3
PR9     tst p_face
        bpl PR10
        orab #$80
PR10    stab np
        ldaa p_x                ; a lo ancho: medio camino en los dos primeros pasos
        asla
        asla
        asla
        adda #4
        ldab fc
        cmpb #2
        bcc PR12
        tst p_mx
        beq PR12
        bmi PR11
        suba #4
        bra PR12
PR11    adda #4
PR12    staa nxp
        clr ns                  ; a lo alto: el salto, repartido entre los cuatro pasos
        ldab p_air
        ldx #SALTOS
        abx
        ldaa 0,x
        ldab fc
        incb
        mul
        stab t2
        ldab p_ja
        ldx #SALTOS
        abx
        ldaa 0,x
        ldab #3
        subb fc
        mul
        addb t2
        lsrb
        lsrb
        negb
        stab ns
        ldab fc
        ldx #CAIDA
        abx
        ldaa 0,x
        tst p_my
        beq PR15
        bmi PR14
        nega
PR14    adda ns
        staa ns
PR15    ldaa p_y
        bsr ALTURA
        ldab #0
        jsr FICHA
        jmp DIBUJA
; fila A y ns puntos, positivos o negativos, a fila y puntos de 0 a 9
ALTURA  ldab ns
AL1     bpl AL2
        deca
        addb #10
        bra AL1
AL2     tsta
        bpl AL3
        clra
        clrb
AL3     staa nr
        stab ns
        rts
SALTOS  db 0,3,6,7,4
CAIDA   db 7,5,2,0
FALTA   db 7,6,6,5,4,4,3,2,2,1,0
; los guardias
PINTAG  inc frm                 ; cada cuadro, la mitad de ellos
        ldaa nen
        staa i
PG1     ldaa i
        eora frm
        lsra
        bcs PG9B
        ldab i
        jsr FICHA
        ldaa i
        deca
        ldab #16
        mul
        ldx #ENEM
        abx
        tst 5,x
        beq PG2
        ldaa #255
        staa np
        bra PG9
PG2     ldab ec
        stx ptr
        ldx #FALTA
        abx
        ldab 0,x
        stab t2
        ldx ptr
        ldaa #4
        tst 9,x
        beq PG5
        ldab ec
        cmpb #4
        bcc PG3
        inca
        bra PG5
PG3     cmpb #8
        bcs PG5
        ldab 6,x
        lsrb
        bcc PG5
        adda #2
PG5     tst 7,x
        bpl PG6
        oraa #$80
PG6     staa np
        ldaa 0,x
        asla
        asla
        asla
        adda #4
        tst 9,x
        beq PG8
        bmi PG7
        suba t2
        bra PG8
PG7     adda t2
PG8     staa nxp
        clrb
        tst 10,x
        beq PG8B
        ldab t2
        lsrb
        lsrb
        addb t2
        negb
PG8B    stab ns
        ldaa 1,x
        jsr ALTURA
PG9     bsr DIBUJA
PG9B    dec i
        bne PG1
        rts
; las estrellas, cada una en su casilla
PINTAE  ldx #ESTR
PE1     stx star
        ldd 5,x                 ; quita la de antes
        beq PE2
        std ptr
        clra
        clrb
        std 5,x
        ldx ptr
        jsr PINTAC
        ldx star
PE2     tst 0,x
        beq PE4
        ldd 2,x                 ; casilla en A, y en B lo que lleva andado de ella
        asld
        asld
        asld
        staa t1
        lsrb
        lsrb
        lsrb
        lsrb
        lsrb
        andb #6
        ldaa t1
        anda #1
        staa t2
        orab t2
        addb #32+NFORMAS
        stab t2
        ldaa t1
        ldab 1,x
        jsr CASI
        ldaa 0,x
        cmpa #32
        bcc PE3
        ldaa t2
        staa cc
        ldaa #$80
        staa cb
        ldaa #$70
        staa ca
        jsr PC2
        ldx star
        ldd ptr
        std 5,x
PE3     ldx star
PE4     ldab #8
        abx
        cpx #ESTR+64
        bne PE1
        rts

; ------------------------------------------------------------ un personaje: figura np, en nxp, nr, ns, con la ficha sp
DIBUJA  ldx sp
        ldd 0,x
        subd np
        bne DB1
        ldd 2,x
        subd nr
        beq DBF
DB1     ldaa np                 ; ya estaba quitado?
        cmpa #255
        bne DB2
        cmpa 0,x
        bne DB2
DBF     rts
DB2     ldd np
        std 0,x
        ldd nr
        std 2,x
        ldaa 4,x                ; se dibuja con los caracteres que no se ven
        eora #1
        staa 4,x
        ldab 5,x
        stab viejos
        stab nvi
        clr 5,x
        ldd 6,x                 ; las casillas que ocupaba
        std VIEJA
        ldd 8,x
        std VIEJA+2
        ldd 10,x
        std VIEJA+4
        ldd 12,x
        std VIEJA+6
        ldd 14,x
        std VIEJA+8
        ldd 16,x
        std VIEJA+10
        ldx #VIEJA
        ldab viejos
        beq DB5
DB3     stx pt2
        ldx 0,x
        ldaa 0,x
        tab
        lsra
        lsra
        lsra
        lsra
        lsra
        cmpa due
        bne DB4
        andb #31
        stab 0,x
DB4     ldx pt2
        inx
        inx
        dec viejos
        bne DB3
DB5     ldx sp
        ldaa np
        cmpa #255
        bne DB6
        jmp DB40
DB6     ldaa due                ; primer caracter: 32 + 12 por personaje + 6 del juego
        deca
        ldab #12
        mul
        addb #32
        ldaa 4,x
        beq DB7
        addb #6
DB7     stab cu
        ; --- abre la figura, ya corrida, en tres columnas
        ldaa ns                 ; (si cae justo en su fila se escribe entero: no hace falta limpiar)
        beq DBC
        ldx #EXPA
        ldd #$FFFF
DB8     std 0,x
        std 40,x
        std 80,x
        inx
        inx
        cpx #EXPA+20
        bne DB8
        ldd #0
DB9     std 0,x
        std 40,x
        std 80,x
        inx
        inx
        cpx #EXPA+40
        bne DB9
DBC     ldab nxp
        andb #7
        ldx #POTEN
        abx
        ldaa 0,x
        staa pot
        ldaa np
        staa t2                 ; bit 7: hay que girarla linea a linea
        anda #$7F
        tab
        cmpa #7
        bcc DBA
        ldaa np
        bpl DBA
        ldaa #40
        mul
        addd #FIGINV
        clr t2
        bra DBB
DBA     ldaa #40
        mul
        addd #FIGURAS
DBB     std ptr
        ldab ns
        ldx #EXPA
        abx
        stx pt2
        ldaa #10
        staa t1
DB10    ldx ptr
        ldd 0,x                 ; mascara
        std t3
        ldd 2,x                 ; dibujo
        std tmp
        ldab #4
        abx
        stx ptr
        tst t2
        bpl DB11
        jsr GIRA
DB11    ldx pt2
        ldaa tmp                ; el dibujo
        ldab pot
        mul
        stab 20,x
        staa 60,x
        ldaa tmp+1
        ldab pot
        mul
        orab 60,x
        stab 60,x
        staa 100,x
        ldaa t3                 ; la mascara: se corre lo que tapa y se le da la vuelta
        coma
        ldab pot
        mul
        comb
        stab 0,x
        coma
        staa 40,x
        ldaa t4
        coma
        ldab pot
        mul
        comb
        andb 40,x
        stab 40,x
        coma
        staa 80,x
        inx
        stx pt2
        dec t1
        bne DB10
        ; --- cada casilla que toca
        ldaa nxp
        lsra
        lsra
        lsra
        deca
        staa co0
        clr nc
DB20    ldaa nr
        staa fa
        ldaa nc
        ldab #40
        mul
        ldx #EXPA
        abx
        stx pt2
        bsr CASILLA
        ldaa ns
        beq DB21
        inc fa
        ldd pt2
        addd #10
        std pt2
        bsr CASILLA
DB21    inc co0
        inc nc
        ldaa nc
        cmpa #3
        bne DB20
DB40    ldx #VIEJA              ; y se repone el fondo donde ya no esta
DB41    tst nvi
        beq DBG
        dec nvi
        stx pt2
        ldx 0,x
        jsr PINTAC
        ldx pt2
        inx
        inx
        bra DB41
DBG     rts
; una linea del reves: cada octeto, y cambiados de sitio
GIRA    ldaa t3
        bsr REVES
        psha
        ldaa t4
        bsr REVES
        staa t3
        pula
        staa t4
        ldaa tmp
        bsr REVES
        psha
        ldaa tmp+1
        bsr REVES
        staa tmp
        pula
        staa tmp+1
        rts
; octeto A con los puntos del reves
REVES   tab
        andb #15
        stab lin+1
        lsra
        lsra
        lsra
        lsra
        tab
        ldx #NIBREV
        abx
        ldaa 0,x
        ldab lin+1
        ldx #NIBREV
        abx
        ldab 0,x
        aslb
        aslb
        aslb
        aslb
        aba
        rts
; compone una casilla con su trozo de personaje
CASILLA ldx pt2                 ; hay algo que pintar en ella?
        ldd 20,x
        oraa 22,x
        orab 23,x
        oraa 24,x
        orab 25,x
        oraa 26,x
        orab 27,x
        oraa 28,x
        orab 29,x
        stab t3
        oraa t3
        bne CI1
CIF     rts
CI1     ldaa co0
        ldab fa
        jsr CASI
        bcc CIF
        staa t2
        ldaa 0,x                ; si la tiene uno que va delante, nada
        lsra
        lsra
        lsra
        lsra
        lsra
        beq CI2
        cmpa due
        bcs CIF
CI2     ldaa due
        ldab #32
        mul
        orab t2
        stab 0,x
        ldx sp                  ; a la lista de casillas
        ldab 5,x
        inc 5,x
        aslb
        abx
        ldd ptr
        std 6,x
        ldaa t2                 ; las lineas del fondo
        ldab #10
        mul
        ldx #FORMAS
        abx
        ldd 0,x
        std tt
        ldd 2,x
        std tt+2
        ldd 4,x
        std tt+4
        ldd 6,x
        std tt+6
        ldd 8,x
        std tt+8
        ldaa cu
        tab
        lsra
        lsra
        oraa #$20               ; bloque 4
        andb #3
CI3     tst R0
        bmi CI3
        staa R4
        ldaa #$34
        staa R0
        ldaa #tt
        staa CI4+1
        ldx pt2
CI4     ldaa tt                 ; (se cambia sobre la marcha)
        anda 0,x
        oraa 20,x
CI5     tst R0
        bmi CI5
        stab R5
        staa XR1
        IF SIM&1
        jsr S_OCT
        ENDC
        inx
        inc CI4+1
        addb #4
        cmpb #40
        bcs CI4
        ldaa cu
        staa cc
        inc cu
        ldaa #$A0
        staa cb
        ldaa #$60               ; el ronin
        ldab due
        decb
        beq CI6
        ldaa #$50               ; los guardias
CI6     staa ca
        jmp PC2
NIBREV  db 0,8,4,12,2,10,6,14,1,9,5,13,3,11,7,15
POTEN   db 1,2,4,8,16,32,64,128
        include "datos.inc"
FIGINV  db 0                    ; y aqui, al empezar, las figuras giradas que mas se usan: 7 de 40 octetos
