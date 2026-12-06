# Dibujo del Shogun: 24x36 px, 4 poses. Colores: X acento de armadura (cambia por fase), B armadura oscura, W blanco, R detalle,
# Y oro, K negro (fijos)
def pose(n):
    c=[['.']*24 for _ in range(36)]
    def R(x0,y0,x1,y1,ch):
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                if 0<=x<24 and 0<=y<36: c[y][x]=ch
    def P(x,y,ch):
        if 0<=x<24 and 0<=y<36: c[y][x]=ch
    # cuernos del yelmo (maedate) y cresta
    for i in range(7):
        P(7-i,7-i,'Y'); P(8-i,7-i,'Y'); P(16+i,7-i,'Y'); P(15+i,7-i,'Y')
    R(11,0,12,5,'Y'); R(10,4,13,5,'Y')
    # yelmo
    R(7,6,16,9,'X'); R(6,8,17,11,'X'); R(5,12,18,13,'Y')            # cupula y ala dorada
    R(4,14,6,17,'X'); R(17,14,19,17,'X')                             # orejeras (fukigaeshi)
    # cara
    R(7,14,16,18,'W')
    R(8,15,10,15,'K'); R(13,15,15,15,'K')                           # cejas
    R(8,16,10,16,'R'); R(13,16,15,16,'R')                           # ojos
    R(8,18,15,18,'K'); R(10,17,13,17,'K')                           # bigote
    R(9,19,14,19,'B')                                                # barbilla
    # hombreras
    R(0,20,6,25,'X'); R(17,20,23,25,'X'); R(0,23,6,23,'Y'); R(17,23,23,23,'Y')
    # torso
    R(7,20,16,29,'B'); R(10,22,13,26,'R'); P(11,21,'Y'); P(12,21,'Y'); P(11,27,'Y'); P(12,27,'Y')
    R(7,24,9,24,'Y'); R(14,24,16,24,'Y')
    # falda (kusazuri)
    R(5,30,18,32,'X')
    for x in (8,11,14,17): R(x,30,x,32,'K')
    arms_up = n in (2,)
    if arms_up:
        R(0,12,3,21,'B'); R(20,12,23,21,'B'); R(0,10,3,12,'W'); R(20,10,23,12,'W')
    else:
        R(1,26,4,31,'B'); R(19,26,22,31,'B'); R(1,31,4,32,'W'); R(19,31,22,32,'W')
    if n==0:   R(7,33,10,35,'B'); R(13,33,16,35,'B'); R(7,35,10,35,'K'); R(13,35,16,35,'K')
    elif n==1: R(4,33,8,35,'B'); R(15,33,19,35,'B'); R(4,35,8,35,'K'); R(15,35,19,35,'K')
    elif n==2: R(7,33,10,34,'B'); R(13,33,16,34,'B'); R(7,34,10,34,'K'); R(13,34,16,34,'K')
    else:
        R(7,33,10,35,'B'); R(13,33,16,35,'B'); R(7,35,10,35,'K'); R(13,35,16,35,'K')
        R(8,16,10,16,'W'); R(13,16,15,16,'W'); P(8,15,'K'); P(10,15,'K'); P(13,15,'K'); P(15,15,'K'); P(9,16,'K'); P(14,16,'K')  # ojos en X
        for (x,y) in ((2,3),(21,2),(5,0),(18,0)): P(x,y,'Y'); P(x+1,y,'Y'); P(x,y+1,'Y')   # estrellitas de aturdimiento
    return [''.join(r) for r in c]
