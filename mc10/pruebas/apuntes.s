; Solo para las pruebas: teclas al azar, reloj de mentira y, al acabar, la pantalla, el nivel y la memoria de dibujo
        * = $9400
S_TIC   nop
        IF SIM&4
        ldd TCNT
        rts
        ENDC
        pshx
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
S_TECLA nop
        IF SIM&16
        ldaa S_YA
        beq S_TE
        jmp S_FIN
        ENDC
S_TE    ldx S_NT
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
S_YA    db 0
S_PASO  nop
        IF SIM&16               ; una escena para el manual: la lista de sitios y valores, y a pintar
        ldx #S_ESC
S_ES1   stx S_T
        ldab 2,x
        ldx 0,x
        beq S_ES2
        stab 0,x
        ldx S_T
        inx
        inx
        inx
        bra S_ES1
S_ES2   inc S_YA
        rts
        ENDC
        ldx #$80
        IF SIM&1
        ldd #48
        db $CD,1
        ldx #ENEM
        ldd #160
        db $CD,1
        ldx #bhp
        ldd #16
        db $CD,1
        ldx #bdir
        ldd #2
        db $CD,1
        ldx #rs
        ldd #2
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
        ldaa boss
        bne S_P3
        ldd doorx
        std p_x
        jsr CASI
        ldaa #1
        staa haskey
        ldaa #B_ABIERTA
        staa 0,x
        ldab #160
        jsr CAMBIA
        ENDC
S_P3    rts
S_FIN   ldx #PANT
        ldd #$0C00
        db $CD,1
        ldx #G
        ldd #480
        db $CD,1
        ldx #BUF
        ldd #2880
        db $CD,1
        ldd #0
        wai
; cada vez que se mueve el altavoz: el reloj, y cada cuadro el tiempo sigue solo
S_SON   pshx
        ldd TCNT
        std S_R
        ldx #S_R
        ldd #2
        db $CD,1
        pulx
        rts
