; Solo para las pruebas: teclas al azar, reloj de mentira y copia de lo que se manda al EF9345 (en $5400, con las direcciones de su memoria)
S_MEM   = $5400
        * = $9400
S_TIC   pshx
        IF SIM&2                ; ciclos gastados en este cuadro, del reloj del 6811
        ldd $100E
        subd S_R
        std S_R
        ldx #S_R
        ldd #2
        db $CD,1
        ENDC
        ldx S_T
        ldab #200
S_T1    abx                     ; 40000 mas
        abx
        abx
        abx
        abx
        abx
        abx
        abx
        inc S_C
        ldaa S_C
        cmpa #25
        bne S_T1
        clr S_C
        stx S_T
        IF SIM&2
        ldd $100E
        std S_R
        ENDC
        ldd S_T
        pulx
        rts
S_T     dw 0
S_R     dw 0
S_C     db 0
S_NT    dw 0
S_DUR   db 0
S_DIR   db 0
S_AZ    dw $1234
S_NP    dw 0
S_TAB   db 16,16,20,20,16,20,144,16,2,2,6,6,130,4,0,128
S_AZAR  ldx rs                  ; el azar del juego, prestado
        pshx
        ldx S_AZ
        stx rs
        jsr AZAR
        ldx rs
        stx S_AZ
        pulx
        stx rs
        ldd S_AZ
        rts
S_TECLA ldx S_NT
        cpx #30
        bcc S_TE1
        inx
        stx S_NT
        clr k
        IF NPASOS-1             ; con un solo paso, foto del menu
        ELSE
        cpx #29
        bne S_TE0
        jmp S_FIN
        ENDC
S_TE0   rts
S_TE1   bne S_TE2
        inx
        stx S_NT
        ldaa #64
        staa k
        rts
S_TE2   ldaa S_DUR
        bne S_TE3
        bsr S_AZAR
        anda #15
        adda #2
        staa S_DUR
        andb #15
        ldx #S_TAB
        abx
        ldaa 0,x
        staa S_DIR
S_TE3   dec S_DUR
        bsr S_AZAR
        ldaa S_DIR
        andb #3
        bne S_TE4
        oraa #64
S_TE4   staa k
        rts
; tras cada paso: apunta como queda todo
S_PASO  ldx #$80
        IF SIM&1
        ldd #48
        db $CD,1
        ldx #ENEM
        ldd #160
        db $CD,1
        ENDC
        ldx S_NP
        inx
        stx S_NP
        cpx #NPASOS
        beq S_FIN
        ldaa state
        cmpa #4
        beq S_FIN
        ldaa lives
        cmpa #3
        bcc S_P1
        ldaa #3
        staa lives
S_P1    ldd S_NP                ; cada 512 pasos, a la puerta
        bne S_P2
S_P2    tstb
        bne S_P3
        lsra
        bcs S_P3
        ldaa state
        bne S_P3
        IF SALTA
        ldd doorx
        std p_x
        jsr CASI
        ldaa #1
        staa haskey
        ldaa 0,x
        anda #$E0
        oraa #B_ABIERTA
        staa 0,x
        ENDC
S_P3    rts
S_FIN   ldx #S_MEM
        ldd #$4000
        db $CD,1
        ldx #G
        ldd #480
        db $CD,1
        ldd #0
        wai
; KRF: tres octetos en tres bloques
S_KRF   pshx
        ldd R6
        bsr S_DIRE
        ldaa R1
        staa 0,x
        ldd S_D
        addd #$800
        std S_D
        ldx S_D
        ldaa R2
        staa 0,x
        ldd S_D
        addd #$800
        std S_D
        ldx S_D
        ldaa XR3-8
        staa 0,x
        pulx
        rts
S_D     dw 0
; OCT con el puntero auxiliar
S_OCT   pshx
        pshb
        ldd R4
        bsr S_DIRE
        ldaa XR1
        staa 0,x
        pulb
        pulx
        rts
; punteros (Y, X) en D a direccion de la memoria del chip
S_DIRE  staa S_Y
        stab S_X
        anda #31
        ldab #64
        mul
        std S_D
        ldab S_X
        andb #63
        orab S_D+1
        stab S_D+1
        ldaa S_D
        ldab S_X
        bitb #64
        beq S_D1
        adda #16
S_D1    bitb #128
        beq S_D2
        adda #8
S_D2    ldab S_Y
        bitb #32
        beq S_D3
        adda #32
S_D3    adda #S_MEM>>8
        staa S_D
        ldx S_D
        rts
S_X     db 0
S_Y     db 0
        * = $D42C
        rts
