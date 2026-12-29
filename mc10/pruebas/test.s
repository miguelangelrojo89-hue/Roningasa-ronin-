; Cinta de diagnostico: cabe en el Alice de 4 K pelado. Alterna una pantalla de texto (memoria y teclado) y otra de franjas en el modo del juego
        cpu 6803
PORT1   = $02
TCNT    = $09
VDG     = $BFFF
PANT    = $4000
c1      = $80
c2      = $81
p1      = $82
p2      = $84
t       = $86
        * = $4C00
INICIO  sei
        lds #$4FFF
        ldaa #255
        staa 0
OTRA    clr VDG                 ; texto
        ldx #PANT
        ldaa #$60
BO      staa 0,x
        inx
        cpx #PANT+512
        bne BO
        ldx #TEXTOS
TX0     ldd 0,x
        beq TX9
        std p1
        inx
        inx
TX1     ldaa 0,x
        inx
        tsta
        beq TX0
        anda #$3F
        oraa #$40
        pshx
        ldx p1
        staa 0,x
        inx
        stx p1
        pulx
        bra TX1
TX9     ldx #$5000              ; los cuatro trozos de 4 K de la ampliacion
        ldd #PANT+139
        std p1
RA1     ldaa #$5A
        staa 0,x
        ldab 0,x
        staa PANT+511           ; que no quede el valor en el bus
        cba
        bne RA2
        ldaa #$A5
        staa 0,x
        ldab 0,x
        staa PANT+511
        cba
        bne RA2
        ldd #$5349              ; SI
        bra RA3
RA2     ldd #$4E4F              ; NO
RA3     anda #$3F
        oraa #$40
        andb #$3F
        orab #$40
        pshx
        ldx p1
        std 0,x
        ldab #5
        abx
        stx p1
        pulx
        pshx                    ; mil hexadecimal mas
        pula
        adda #$10
        psha
        pulx
        cpx #$9000
        bne RA1
        ldaa #$60
        staa PANT+511
        ldaa #100               ; unos cinco segundos de teclado
        staa c1
TE1     ldx #COLS
        ldd #PANT+264
        std p1
TE2     ldaa 0,x
        staa PORT1
        nop
        nop
        ldaa VDG
        inx
        pshx
        bsr HEX
        pulx
        cpx #COLS+5
        bne TE2
        jsr PAUSA
        dec c1
        bne TE1
        ldaa #$24               ; el modo del juego: franjas
        staa VDG
        ldx #PANT
        ldd #$1B1B
FR1     std 0,x
        inx
        inx
        cpx #PANT+1536
        bne FR1
        ldd #$AAAA
FR2     std 0,x
        inx
        inx
        cpx #PANT+3072
        bne FR2
        ldaa #80                ; y un pitido
        staa c1
FR3     ldab #20
FR4     ldaa #$A4
        staa VDG
        ldx #100
FR5     dex
        bne FR5
        ldaa #$24
        staa VDG
        ldx #100
FR6     dex
        bne FR6
        decb
        bne FR4
        ldaa #0
        dec c1
        bne FR3
        jmp OTRA
HEX     psha
        lsra
        lsra
        lsra
        lsra
        bsr HE1
        pula
        anda #15
        bsr HE1
        inc p1+1
        rts
HE1     adda #$70               ; cifras
        cmpa #$7A
        bcs HE2
        suba #$39               ; letras
HE2     ldx p1
        staa 0,x
        inx
        stx p1
        rts
PAUSA   ldx #8000
PA1     dex
        bne PA1
        rts
COLS    db $FF,$FD,$FE,$7F,$DF
TEXTOS  dw PANT+5
        asc "PRUEBA ALICE MISTER 1"
        db 0
        dw PANT+64
        asc "LA CINTA HA CARGADO BIEN"
        db 0
        dw PANT+128
        asc "MEMORIA"
        db 0
        dw PANT+160
        asc "(HACEN FALTA LOS CUATRO SI)"
        db 0
        dw PANT+256
        asc "TECLAS"
        db 0
        dw PANT+288
        asc "(CAMBIA AL PULSAR Q A O P ESP)"
        db 0
        dw PANT+384
        asc "LUEGO: MEDIA PANTALLA DE"
        db 0
        dw PANT+416
        asc "FRANJAS Y MEDIA AZUL"
        db 0
        dw 0
