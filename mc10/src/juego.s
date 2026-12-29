; El Roningasa Ronin para el Alice de 4 K y el Tandy MC-10 con 16 K mas, pensado para el nucleo AliceMC10 de MiSTer. Ensamblador crasm (6803).
; Las reglas son las del QL (../../src/juego/game.c) y el codigo que las sigue es el mismo de la version del Alice 32 (../../alice/src/juego.s).
; Sin interrupciones: en el nucleo de MiSTer el aviso del reloj dura un solo ciclo y se pierde casi siempre. El altavoz lo mueve SON, a la que se llama a menudo.
        cpu 6803
; ---------- maquina ----------
PORT1   = $02
        IF SIM
TCNT    = $100E
        ELSE
TCNT    = $09
        ENDC
PALANCA = $BF30
ALTAVOZ = $BFFF                 ; bit 7 el altavoz y bits 2-6 el modo del MC6847
MODO    = $24                   ; 128 x 96 en verde, amarillo, azul y rojo
PANT    = $4000                 ; 96 lineas de 32
G       = $4C00                 ; el nivel: 15 filas de 32 casillas
AZUL    = $AA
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
B_BAMBU = 18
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
ca      = $B1                   ; color de las letras, repetido cuatro veces
ptr     = $B4                   ; 2
pt2     = $B6                   ; 2
np      = $B8
nxp     = $B9
ns      = $BB
sp      = $BC                   ; 2
tt      = $C4                   ; 2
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
star    = $DF                   ; 2
frm     = $E1
tmp     = $E6                   ; 2
tem     = $E8
sona    = $E9
prox    = $EA                   ; 2: cuando toca mover el altavoz
repo    = $EC                   ; lo que se lee del teclado sin pulsar nada
pila    = $ED                   ; 2: la pila, mientras S recorre dibujos
lin     = $EF
suelo   = $F0
dst     = $F1                   ; 2
ori     = $F3                   ; 2
doble   = $F5
; ---------- fichas en RAM ----------
ENEM    = $4E00                 ; 6 de 16: x y sx sy cd dead paso face dir mx my
ESTR    = $4E60                 ; 8 de 8: on y xf(2) d
OBJ     = $4EA0                 ; 17 de 10: lo de antes (y, octeto, lineas), lo de ahora (igual), figura(2), figura de antes(2). Ronin, 6 guardias, 8 estrellas y 2 casillas cambiadas
CIFRAS  = $4F4A                 ; 6
FINRAM  = G+480
BUF     = $6980                 ; 90 lineas de 64, hasta $8000: 32 de fondo y 32 de fondo con personajes. De $8000 en adelante no se escribe durante el juego:
                                ; ahi la ampliacion pisa las direcciones del registro de video ($8000-$BFFF) y podria colarse algun cambio de modo o de color

        * = $5000
; ============================================================ arranque
INICIO  sei
        IF SIM
        ELSE
        lds #FINCOD-1           ; la cinta trae detras del codigo lo que va en $8000
        ldx #SEG
IN9     pula
        staa 0,x
        inx
        cpx #FINSEG
        bne IN9
        ENDC
        lds #$4FFF
        ldx #$80
IN0     clr 0,x
        inx
        cpx #$F8
        bne IN0
        ldaa #MODO
        staa ALTAVOZ
        ldx #$ACE1
        stx rs
        ldaa #1
        staa mus
MENU    jsr LIMPIA
        ldx #T_MENU
        jsr TEXTOS
        clr tem
        jsr MUSINI
        clr k
        ldaa #$41
        staa pk
        clr nxp
MN1     jsr TECLAS
        jsr ESPERA
        ldaa nxp                ; el ronin pasea
        adda #2
        cmpa #116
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
        ldx #OBJ
        stx sp
        ldaa #34
        jsr FICHA
        jsr CUADRO
        jsr SONTIC
        ldab #$41
        jsr PULSA
        ldaa k
        staa pk
        tstb
        beq MN1
        IF SIM
        ldaa #0
        ELSE
        ldaa TCNT+1             ; el azar sale de cuando se pulsa
        ENDC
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
ESPERA  jsr SON
        jsr LEETIC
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
        ldaa #255               ; como contesta sin columna elegida: a unos en el de verdad, a ceros en el nucleo de MiSTer
        staa PORT1
        nop
        nop
        ldaa ALTAVOZ
        staa repo
        ldx #TABTEC
TE1     ldaa 0,x
        beq TE3
        staa PORT1
        nop
        nop
        ldab ALTAVOZ
        eorb repo
        andb 1,x
        beq TE2
        ldaa 2,x
        oraa k
        staa k
TE2     inx
        inx
        inx
        bra TE1
TE3     ldaa #255
        staa PORT1
        nop
        nop
        ldaa PALANCA            ; un cero, pulsado; si no hay palanca se lee todo igual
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
TABTEC  db $FD,4,4, $FD,1,128, $7F,2,2, $FE,4,16, $7F,8,64, $BF,8,1, $DF,2,8, 0
TABPAL  db 4,128,2,16,64

; ============================================================ sonido
; mueve el altavoz si ya toca. Gasta D; X no
SON     ldaa sona
        beq SOF
        ldd TCNT
        subd prox
        bmi SOF
        ldaa niv
        eora #$80
        staa niv
        oraa #MODO
        staa ALTAVOZ
        IF SIM&4
        jsr S_SON
        ENDC
        ldaa ruido
        beq SOR
        ldaa sem                ; ruido: cada medio periodo sale distinto
        ldab #77
        mul
        addb #41
        stab sem
        clra
        asld
        asld
        asld
        addd #200
        std per
SOR     ldd prox                ; el siguiente se cuenta desde cuando tocaba, no desde ahora: asi no desafina
        addd per
        std prox
        ldd TCNT
        subd prox
        bmi SOF
        ldd TCNT                ; se ha quedado muy atras
        addd per
        std prox
SOF     rts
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
        addd per
        std prox
        ldaa #1
        staa sona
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
CALLA   clr sona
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

; ============================================================ el nivel
VACIAG  clr 0,x
        inx
        cpx #FINRAM
        bne VACIAG
        rts
; que hay en la casilla (A, B): A = casilla, y de SOLIDO en adelante no se pasa. Deja en X su sitio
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
        cpx #OBJ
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
        jsr SON
        inc fc
        ldaa fc
        cmpa #4
        bcs PA2
        clr fc
        jsr RONIN
        jsr SON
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
        ldaa #B_ABIERTA
        staa 0,x
        ldab #160
        jsr CAMBIA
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
COGE    clr 0,x                 ; quita lo que hay
        ldab #150
        jmp CAMBIA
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
GU30    jsr SON
        ldx sp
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
BA20    jsr SON
        ldx star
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

; ============================================================ pantalla
; todo en azul
LIMPIA  ldx #PANT
        ldd #AZUL*257
LI1     std 0,x
        inx
        inx
        cpx #PANT+3072
        bne LI1
        ldx #BUF
LI2     std 0,x
        inx
        inx
        cpx #BUF+5760
        bne LI2
        ldx #OBJ
LI3     clr 0,x
        inx
        cpx #OBJ+170
        bne LI3
        rts
; lista de textos en X: linea (bit 7: tamano doble), columna, color, letras y 0; acaba en 255
TEXTOS  ldaa 0,x
        cmpa #255
        beq TXF
        clrb
        asla
        rolb
        stab doble
        lsra
        ldab #32
        mul
        addb 1,x
        adca #PANT>>8
        std dst
        ldaa 2,x
        staa ca
        inx
        inx
        inx
        bsr TEXTO
        bra TEXTOS
; las letras de X, hasta un 0, en dst
TEXTO   ldaa 0,x
        inx
        tsta
        beq TXF
        pshx
        tst doble
        bne TX1
        bsr LETRA
        ldd dst
        addd #1
        bra TX2
TX1     bsr LETRAD
        ldd dst
        addd #2
TX2     std dst
        pulx
        bra TEXTO
TXF     rts
; una letra: cinco lineas de tres puntos en dos octetos
LETRA   bsr BUSCA
LE1     bsr TRES
        ldx #EXP3
        abx
        ldaa 0,x
        bsr TINTA
        ldx ptr
        staa 0,x
        ldab #32
        abx
        stx ptr
        dec lin
        bne LE1
        rts
LETRAD  bsr BUSCA
LD1     bsr TRES
        aslb
        ldx #EXP6
        abx
        ldd 0,x
        std pt2
        bsr TINTA
        staa pt2
        ldaa pt2+1
        bsr TINTA
        tab
        ldaa pt2
        ldx ptr
        std 0,x
        std 32,x
        ldab #64
        abx
        stx ptr
        dec lin
        bne LD1
        rts
BUSCA   suba #32
        tab
        aslb
        ldx #FUENTE
        abx
        ldx 0,x
        stx tmp
        ldx dst
        stx ptr
        ldaa #5
        staa lin
        jmp SON
; los tres puntos siguientes, en B
TRES    ldab tmp
        lsrb
        lsrb
        lsrb
        lsrb
        lsrb
        pshb
        ldd tmp
        asld
        asld
        asld
        std tmp
        pulb
        rts
; donde A tiene unos, el color ca, y donde no, azul
TINTA   tab
        anda ca
        comb
        andb #AZUL
        aba
        rts
EXP3    db $00,$0C,$30,$3C,$C0,$CC,$F0,$FC
EXP6    db $00,$00,$00,$F0,$0F,$00,$0F,$F0,$F0,$00,$F0,$F0,$FF,$00,$FF,$F0
; la casilla de X, al fondo y a la copia
PINTAC  stx ptr
        ldab 0,x
PINTAB  cmpb #B_LADRI           ; B: que casilla
        bne PC1
        clra
        ldab suelo
        addd #SUELOS
        bra PC2
PC1     ldaa #6
        mul
        addd #CASILLAS
PC2     subd #1
        std pt2
        ldd ptr
        asld
        asld
        asld
        anda #15
        ldab #192
        mul
        asld
        addd #BUF+2
        std tmp
        ldab ptr+1
        andb #31
        ldx tmp
        abx
PC3     sts pila                ; X: donde; pt2: el dibujo menos 1
        lds pt2
        ldab #64
        pula
        staa 0,x
        staa 32,x
        abx
        pula
        staa 0,x
        staa 32,x
        abx
        pula
        staa 0,x
        staa 32,x
        abx
        pula
        staa 0,x
        staa 32,x
        abx
        pula
        staa 0,x
        staa 32,x
        abx
        pula
        staa 0,x
        staa 32,x
        lds pila
        rts
; repinta la casilla de X y la apunta en la ficha B para que llegue a la pantalla
CAMBIA  pshb
        bsr PINTAC
        ldd ptr
        asld
        asld
        asld
        anda #15
        ldab #6
        mul
        stab t4
        ldab ptr+1
        andb #31
        addb #2
        cmpb #28
        bcs CB1
        ldab #28
CB1     stab t3
        ldx #OBJ
        pulb
        abx
        ldaa t4
        ldab t3
        std 0,x
        ldaa #6
        staa 2,x
        rts
; el nivel entero
PONNIV  jsr LIMPIA
        ldaa lvl
PN1     cmpa #3
        bcs PN2
        suba #3
        bra PN1
PN2     ldab #6
        mul
        stab suelo
        ldx #G
PN3     jsr PINTAC
        jsr SON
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
        ldd #CASILLAS+108-1     ; a los lados, bambu, y verde como el margen
        std pt2
        ldx #BUF
PN5     stx ptr
        inx
        jsr PC3
        ldx ptr
        ldab #30
        abx
        jsr PC3
        ldx ptr
        ldaa #6
PN6     clr 32,x
        clr 63,x
        clr 0,x
        clr 31,x
        ldab #64
        abx
        deca
        bne PN6
        cpx #BUF+5760
        bne PN5
        ldx #BUF+32             ; y a la pantalla
        stx ori
        ldx #PANT+192
        sts pila
PN7     ldd ori
        subd #1
        std pt2
        lds pt2
        ldaa #16
        staa lin
PN8     pula
        pulb
        std 0,x
        inx
        inx
        dec lin
        bne PN8
        ldd ori
        addd #64
        std ori
        cpx #PANT+3072
        bne PN7
        lds pila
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
AVISO   ldx #PANT+992           ; una franja azul, de la linea 31 a la 63
        ldd #AZUL*257
AV0     std 0,x
        inx
        inx
        cpx #PANT+2048
        bne AV0
        ldx #T_SUPER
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
NUMERO  adda #32                ; columna A de la linea 1, desde la cifra X
        staa dst+1
        ldaa #PANT>>8
        staa dst
        clr doble
        ldaa #$55
        staa ca
        jmp TEXTO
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
        ldaa #13
        ldx #CIFRAS+3
        bsr NUMERO
        clra
        ldab lives
        bsr DECIMAL
        ldaa #19
        ldx #CIFRAS+3
        bsr NUMERO
        ldab lvl
        cmpb #NNIV
        bcc MC1
        incb
MC1     clra
        jsr DECIMAL
        ldaa #24
        ldx #CIFRAS+3
        bsr NUMERO
        ldaa hud
        bita #4
        beq MC3
        ldaa haskey
        beq MC3
        ldx #T_VE
        jsr TEXTOS
MC3     clr hud
MCF     rts
; ============================================================ lo que se mueve
PINTA   ldaa state
        beq PI1
        rts
PI1     jsr PINTAR
        jsr SON
        jsr PINTAG
        jsr SON
        jsr PINTAE
        jsr CUADRO
        jmp MARCA
; ficha sp: figura np (bit 7, girada) con la esquina en nxp (puntos) y la linea A, que puede ser negativa
FICHA   ldx sp
        clr 5,x
        staa t1
        ldab nxp
        tba
        lsrb
        lsrb
        stab 4,x
        anda #2
        lsra
        staa t2
        ldab np
        andb #$7F
        aslb
        aslb
        orab t2
        tst np
        bpl FI1
        orab #2
FI1     ldaa #60
        mul
        addd #FIGURAS
        std 6,x
        ldaa t1
        bpl FI2
        nega                    ; por arriba se corta
        cmpa #10
        bcc FI9
        ldab #6
        mul
        addd 6,x
        std 6,x
        clr 3,x
        ldaa #10
        adda t1
        staa 5,x
        rts
FI2     staa 3,x
        ldab #10
        cmpa #81
        bcs FI3
        ldab #90
        subb t1
        bls FI9
FI3     stab 5,x
FI9     rts
; un cuadro: repone el fondo, pone a todos en la copia y la lleva a la pantalla solo donde algo ha cambiado
CUADRO  ldx #OBJ
CU1     stx sp
        ldaa 2,x
        beq CU2
        bsr REPONE
        jsr SON
CU2     ldx sp
        ldab #10
        abx
        cpx #OBJ+170
        bne CU1
        ldx #OBJ+140
CU3     stx sp
        ldaa 5,x
        beq CU4
        bsr PEGA
        jsr SON
CU4     ldd sp
        subd #10
        std sp
        ldx sp
        cpx #OBJ-10
        bne CU3
        ldx #OBJ
CU5     stx sp
        jsr LLEVA
        ldx sp
        ldd 3,x
        std 0,x
        ldaa 5,x
        staa 2,x
        ldd 6,x
        std 8,x
        ldab #10
        abx
        cpx #OBJ+170
        bne CU5
        rts
; X = direccion en la copia de la linea A, octeto B
SITIO   stab t4
        ldab #64
        mul
        addd #BUF
        std ptr
        ldx ptr
        ldab t4
        abx
        rts
REPONE  staa lin
        ldd 0,x
        jsr SITIO
        ldd #64
        std tmp
RP1     ldd 0,x
        std 32,x
        ldd 2,x
        std 34,x
        ldab #64
        abx
        dec lin
        bne RP1
        rts
PEGA    staa lin
        ldd 6,x
        subd #1
        std pt2
        ldd 3,x
        jsr SITIO
        sts pila
        lds pt2
PG1A    pula                    ; mascara y dibujo
        pulb
        anda 32,x
        aba
        staa 32,x
        pula
        pulb
        anda 33,x
        aba
        staa 33,x
        pula
        pulb
        anda 34,x
        aba
        staa 34,x
        ldab #64
        abx
        dec lin
        beq PG1Z
        ldaa lin
        cmpa #5
        bne PG1A
        sts pt2
        lds pila
        jsr SON
        lds pt2
        bra PG1A
PG1Z    lds pila
        rts
; de la copia a la pantalla: lo de antes y lo de ahora, juntos si estan cerca
LLEVA   ldaa 2,x
        bne LL2
        ldaa 5,x
        bne LL1
        rts
LL1     staa lin                ; nuevo
        ldd 3,x
        bra COPIA
LL2     ldaa 5,x
        bne LL4
LL3     ldaa 2,x                ; solo lo de antes
        staa lin
        ldd 0,x
        bra COPIA
LL4     ldd 0,x
        subd 3,x
        bne LL5
        ldd 6,x
        subd 8,x
        bne LL5
        ldaa 2,x
        cmpa 5,x
        bne LL5
        rts                     ; esta igual
LL5     ldab 1,x                ; a lo ancho, un octeto como mucho
        subb 4,x
        incb
        cmpb #3
        bcc LL8
        ldaa 0,x
        cmpa 3,x
        bcs LL6
        ldaa 3,x
LL6     staa t1                 ; arriba del todo
        ldaa 0,x
        adda 2,x
        staa t2
        ldaa 3,x
        adda 5,x
        cmpa t2
        bcc LL7
        ldaa t2
LL7     suba t1
        cmpa #19
        bcc LL8
        staa lin
        ldab 1,x
        cmpb 4,x
        bcs LL9
        ldab 4,x
LL9     ldaa t1
        bra COPIA
LL8     bsr LL3
        ldx sp
        ldaa 5,x
        bra LL1
; cuatro octetos de ancho y lin lineas, desde la linea A y el octeto B
COPIA   std t3
        jsr SITIO
        ldab #32
        abx
        stx ori
        ldaa t3
        ldab #32
        mul
        addd #PANT+192
        std dst
        ldx dst
        ldab t3+1
        abx
        stx dst
CO1     ldx ori
        ldd 0,x
        std tmp
        ldd 2,x
        ldx dst
        std 2,x
        ldd tmp
        std 0,x
        ldab #32
        abx
        stx dst
        ldx ori
        ldab #64
        abx
        stx ori
        dec lin
        beq COF
        ldaa lin
        anda #3
        bne CO1
        jsr SON
        bra CO1
COF     jmp SON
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
        adda #6
        ldab fc
        cmpb #2
        bcc PR12
        tst p_mx
        beq PR12
        bmi PR11
        suba #2
        bra PR12
PR11    adda #2
PR12    staa nxp
        ldab p_air              ; a lo alto: el salto, repartido entre los cuatro pasos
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
PR15    ldaa np                 ; colgado: las manos en la cuerda
        anda #$7F
        cmpa #9
        beq PR16
        cmpa #10
        bne PR17
PR16    ldaa ns
        adda #5
        staa ns
PR17    ldx #OBJ
        stx sp
        ldaa p_y
        jsr ALTURA
        jmp FICHA
; la linea de la fila A: seis por fila, y cuatro mas de sombrero
ALTURA  ldab #6
        mul
        tba
        suba #4
        adda ns
        rts
SALTOS  db 0,2,4,5,3
CAIDA   db 5,3,1,0
FALTA   db 4,4,4,2,2,2,2,2,0,0,0
FALTAV  db 6,5,5,4,4,3,3,2,2,1,1
; los guardias
PINTAG  ldx #OBJ+10
        stx sp
        ldx #ENEM
        stx star
        clr i
PG1     ldx star
        ldaa i
        cmpa nen
        bcc PG2
        tst 5,x
        beq PG3
PG2     ldx sp                  ; no esta
        clr 5,x
        bra PG9
PG3     ldaa #4
        tst 9,x
        beq PG5
        ldab ec
        cmpb #4
        bcc PG4
        inca
        bra PG5
PG4     cmpb #8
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
        adda #6
        staa nxp
        clr ns
        ldaa 1,x
        staa t3
        ldaa 9,x
        staa t1
        ldaa 10,x
        staa t2
        ldx #FALTA
        ldab ec
        abx
        tst t2
        beq PG7
        ldaa 11,x
        nega
        staa ns
PG7     tst t1
        beq PG8
        ldaa 0,x
        tst t1
        bmi PG7B
        nega
PG7B    adda nxp
        staa nxp
PG8     ldaa t3
        jsr ALTURA
        jsr FICHA
PG9     jsr SON
        ldx sp
        ldab #10
        abx
        stx sp
        ldx star
        ldab #16
        abx
        stx star
        inc i
        ldaa i
        cmpa #6
        beq PG10
        jmp PG1
PG10    rts
; las estrellas
PINTAE  inc frm
        ldx #OBJ+70
        stx sp
        ldx #ESTR
PE1     stx star
        ldaa 0,x
        staa t1
        ldaa 1,x
        staa t2
        ldd 2,x                 ; 32 por casilla
        ldx sp
        clr 5,x
        tst t1
        beq PE4
        lsrd
        lsrd
        lsrd
        lsrd                    ; medias casillas
        clra
        lsrb
        rola
        addb #2
        stab 4,x
        ldab frm
        andb #2
        aba
        ldab #18
        mul
        addd #ESTRELLAS
        std 6,x
        ldaa t2
        ldab #6
        mul
        incb
        stab 3,x
        ldaa #3
        staa 5,x
PE4     ldab #10
        abx
        stx sp
        ldx star
        ldab #8
        abx
        cpx #ESTR+64
        bne PE1
        rts
        include "datos.inc"
