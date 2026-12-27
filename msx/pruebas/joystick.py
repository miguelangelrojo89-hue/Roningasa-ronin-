"""Joystick en los dos puertos, con pulsaciones de verdad en la ventana de openMSX (xdotool). Uso: joystick.py CARTUCHO"""
from omsx import *
import sys, threading
rom = sys.argv[1]; S = simbolos(rom)
for puerto in "ab":
    g = [(.1, "plug joyport%s keyjoystick1; set keyjoystick1.up I; set keyjoystick1.down K; set keyjoystick1.left J; set keyjoystick1.right L; set keyjoystick1.triga U; set keyjoystick1.trigb Y; set ant 0; proc mira {} {set j [peek %d]; if {$j!=$::ant} {di $j; set ::ant $j}; after time 0.02 mira}; mira" % (puerto, S["_joy"])), (16, "exit")]
    def teclea():
        time.sleep(7); e = dict(os.environ, DISPLAY=":%d" % (90 + os.getpid() % 800))
        for k in "ikjluy": subprocess.run(["xdotool", "keydown", k], env=e); time.sleep(.3); subprocess.run(["xdotool", "keyup", k], env=e); time.sleep(.2)
    h = threading.Thread(target=teclea); h.start(); r = corre(rom, g, vel=100); h.join(); print("puerto", puerto, [int(x) for x in r], "esperado", [1, 0, 2, 0, 4, 0, 8, 0, 16, 0, 32, 0])
