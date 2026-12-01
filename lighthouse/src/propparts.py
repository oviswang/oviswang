"""Props as cached cut-out parts (pivot = grip point)."""
import math
from rig import part
from ink import *
from pal import *
from scenes import WOOD, WOOD_D
from props import key as _key, coin as _coin, paper as _paper, match as _match, lantern as _lantern, carriage as _carriage, matchbox as _mbox

def KEY(): return part("p_key", lambda: _key(-100, 0, 1.0), (-150, -60, 120, 70))
def COIN(tilt=1.0): return part(f"p_coin{tilt}", lambda: _coin(0, 0, 30, tilt=tilt), (-40, -40, 40, 40))
def DISMISS(s=1.0): return part(f"p_dis{s}", lambda: _paper(0, 0, 260 * s, 340 * s, 0, kind="dismiss"), (-150 * s, -190 * s, 150 * s, 190 * s))
def PETITION(n=40, w=300, h=400): return part(f"p_pet{n}_{w}", lambda: _paper(0, 0, w, h, 0, kind="petition", sigs=n), (-w * .56, -h * .56, w * .56, h * .56))
def MATCH(lit=0.0, ph=0, burnt=False):
    return part(f"p_match{lit}{ph}{burnt}", lambda: _match(0, 0, -math.pi / 2, 170, lit, ph * .37, burnt=burnt), (-90, -290, 90, 20))
def MATCHBOX(): return part("p_mbox", lambda: _mbox(-60, -35, 1.0), (-70, -45, 70, 45))
def LANTERN(lit=1.0, s=1.0): return part(f"p_lan{lit}{s}", lambda: _lantern(0, 90 * s, s, lit), (-130 * s, -30 * s, 130 * s, 210 * s))
def CARRIAGE(ph=0, envoy=0):
    def fn():
        o = _carriage(0, 0, 1.0, t=ph * .2, door=0)
        if envoy:  # dark silhouette envoy in the window, top hat, gesturing hand
            o += fill(ellipse(-10, -310, 40, 44, 14), "#1a1630", 900, 1) + fill([(-40, -345), (20, -345), (16, -420), (-36, -420)], "#1a1630", 901, 1)
            o += fill([(-62, -347), (42, -347), (42, -337), (-62, -337)], "#1a1630", 902, 0)
            a = -.6 + .5 * math.sin(ph * 1.3)
            o += fill(ellipse(70 + 30 * math.cos(a), -300 + 30 * math.sin(a), 20, 14, 10, a), SKIN_D, 903, .5)
            o += ink([(30, -280), (70 + 30 * math.cos(a), -300 + 30 * math.sin(a))], 18, "#1a1630", 904, taper=.05)
        return o
    return part(f"p_car{ph}{envoy}", fn, (-260, -480, 560, 20), 1.6)
def HAMMER(): 
    return part("p_ham", sharp(lambda: shape([(-12, 0), (12, 0), (12, -200), (-12, -200)], WOOD_D, 1, 3) + shape([(-60, -200), (60, -200), (60, -250), (-60, -250)], "#6a6f8c", 2, 3.6)
                + fill([(-55, -246), (50, -246), (50, -236), (-55, -236)], LAV, 3, .2)), (-70, -260, 70, 20))
def FRAME():   # lamp frame being built
    return part("p_frame", sharp(lambda: shape([(-70, 0), (70, 0), (55, -170), (-55, -170)], "none", 1, 0) + "".join(
        ink(seg, 7, AMBER_D, 10 + i, taper=.05) for i, seg in enumerate([[(-70, 0), (-55, -170)], [(70, 0), (55, -170)], [(-70, 0), (70, 0)], [(-55, -170), (55, -170)], [(0, -170), (0, -210)]])) +
        fill(ellipse(0, -60, 30, 45, 12), LAV, 20, .5, op=.6)), (-90, -230, 90, 20))
def KEROSENE(lit=1.0, ph=0):
    def fn():
        o = ""
        if lit: o += f'<circle cx="0" cy="-150" r="{150 + 10 * (ph % 3)}" fill="{AMBER_L}" fill-opacity=".35"/>'
        o += shape(ellipse(0, -40, 80, 50, 18), AMBER_D, 1, 4) + shape([(-30, -80), (30, -80), (50, -230), (0, -280), (-50, -230)], LAV, 2, 4, op=.75)
        if lit: o += fill(catmull([(-14, -120), (0, -190 - 8 * (ph % 3)), (14, -120), (0, -105)], closed=True), AMBER, 3, .3) + fill(catmull([(-7, -125), (0, -165), (7, -125), (0, -115)], closed=True), "#fff4cf", 4, .2)
        o += shape([(-40, -280), (40, -280), (40, -300), (-40, -300)], BRICK_D, 5, 3)
        return o
    return part(f"p_kero{lit}{ph}", fn, (-200, -330, 200, 20))
def BOWLER():
    return part("p_bowler", lambda: shape([(-95, 0), (-80, -12), (0, -16), (80, -12), (95, 0), (70, 10), (0, 6), (-70, 10)], BRICK_D, 1, 3.6)
                + shape([(-65, -8), (-62, -70), (-30, -100), (0, -104), (30, -100), (62, -70), (65, -8)], BRICK_D, 2, 3.8)
                + fill(ellipse(-25, -78, 18, 8, 8, -.4), BRICK, 3, .3), (-110, -120, 110, 25))
def PEN():
    return part("p_pen", lambda: ink([(0, 0), (40, -160)], 7, INK, 1, taper=.1) + fill(catmull([(30, -120), (80, -240), (55, -150), (42, -130)], closed=True), CREAM, 2, .5)
                + ink([(30, -120), (80, -240)], 2.5, INK, 3), (-20, -260, 100, 20))
def SPLINTERS():
    return part("p_burnt", lambda: _match(-60, 0, -.2, 140, burnt=True, seed=700) + _match(-40, 30, .25, 130, burnt=True, seed=710) + _match(-90, 50, -.05, 150, burnt=True, seed=720),
                (-120, -60, 120, 100))
