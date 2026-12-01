"""Additional locations for the shot list."""
import numpy as np, math
from ink import *
from pal import *
from scenes import (W, H, rect, two_tone, halo, stars, clouds, waves, birds, smoke, SKY_N1, SKY_N2, SEA_N, WOOD, WOOD_D, WALL_C, WALL_D)
from props import lantern

ROCK_L, ROCK_D = "#3a2f60", "#221f48"

@sharp
def gallery(t=0.0, lit=0.0, glow=0.0, beam=None):
    """Lighthouse top: lantern room behind, railing in front, sea far below."""
    L = {}
    sky = fill(rect(0, 0, W, H), SKY_N1, 1, 0) + fill(rect(0, 800, W, H), SKY_N2, 2, 0) + stars(90, 1200, 3)
    sky += halo(1050, 300, 230, CREAM_L, .35) + fill(ellipse(1050, 300, 64, 64, 22), CREAM_L, 4, .5)
    sky += clouds(560, t, 6, "#2e4688", .9) + clouds(900, t, 7, "#3a5398", .7, 3, 5)
    L["sky"] = sky
    far = fill(rect(-50, 1250, W + 50, H), SEA_N, 10, 0) + waves(1260, H, t, 11, SEA_N, NIGHT_PINK, 10)
    r = R(12)
    for i in range(40):   # tiny town windows far below
        x, y = r.uniform(0, W), r.uniform(1300, 1500)
        on = r.random() < (.3 + .7 * glow)
        far += fill(rect(x, y, x + 6, y + 8), AMBER if on else "#24336c", 13 + i, .3)
    L["far"] = far
    mid = ""
    # lantern room glass frame
    gl = AMBER_L if lit > .5 else "#2b3f7d"
    room = rect(170, 250, 1130, 1800)
    if lit > .5: mid += halo(650, 1000, 900, AMBER_L, .6)
    mid += shape(room, gl, 20, 6)
    if lit > .5:
        mid += fill(ellipse(650, 1000, 230, 300, 22), "#fff7dc", 21, 3) + fill(ellipse(650, 1000, 120, 160, 18), "#ffffff", 22, 2)
    else:
        mid += fill(ellipse(650, 1000, 200, 280, 22), "#3c4f90", 21, 3) + ink(ellipse(650, 1000, 200, 280, 22), 4, INK, 22, closed=True)
        mid += dash_rows(470, 760, 830, 1260, 30, 24, 0, 2, COB_L, 23, .6)
        mid += fill([(300, 300), (420, 300), (260, 1700), (170, 1700)], LAV, 24, 1, op=.25)
    for xk in (170, 490, 810, 1130):
        mid += shape(rect(xk - 16, 230, xk + 16, 1820), INK if lit < .5 else BRICK_D, 25 + xk, 3)
    mid += shape(rect(130, 200, 1170, 260), BRICK, 30, 5) + shape(rect(130, 1780, 1170, 1840), BRICK_D, 31, 5)
    # gallery floor
    mid += two_tone([(-50, 1840), (W + 50, 1840), (W + 50, H), (-50, H)], "#4a3b6e", "#2a2856", [(700, 1800), (1400, 1800), (1400, H), (900, H)], 32)
    mid += dash_rows(0, 1880, W, H, 40, 30, 0, 2, INK, 33, .5)
    L["mid"] = mid
    near = ""
    rail_y = 1880
    near += shape([(-50, rail_y - 18), (W + 50, rail_y - 18), (W + 50, rail_y + 10), (-50, rail_y + 10)], INK, 40, 2)
    for xk in range(-20, W + 60, 120):
        near += shape(rect(xk - 9, rail_y, xk + 9, H + 40), "#1a1630", 41 + xk, 2)
    near += ink([(-50, rail_y + 240), (W + 50, rail_y + 240)], 9, INK, 42, taper=.02)
    if beam is not None and lit > .5:
        bx = 650 + 3000 * math.cos(beam); by = 1000 + 600 * math.sin(beam)
        near += fill([(650, 980), (bx, by - 450), (bx, by + 450), (650, 1020)], AMBER_L, 43, 0, op=.22)
    L["near"] = near
    return L

@sharp
def tower_base(t=0.0, lit=0.0, door=0.0, crowd_glow=0.0):
    """Foot of the lighthouse at night; ground line ~1800."""
    L = {}
    sky = fill(rect(0, 0, W, H), SKY_N1, 1, 0) + fill(rect(0, 900, W, H), SKY_N2, 2, 0) + stars(60, 1100, 4)
    sky += clouds(500, t, 5, "#2e4688", .9)
    if lit > .5: sky += halo(300, -100, 900, AMBER_L, .45)
    L["sky"] = sky
    far = fill(rect(-50, 1450, W + 50, H), "#2a3f86", 10, 0) + waves(1460, H, t, 11, "#22357a")
    L["far"] = far
    mid = ""
    # tower wall (left half), curved
    wall = [(-100, -50), (560, -50), (600, 1830), (-100, 1830)]
    wcol = CREAM if lit < .5 else AMBER_L
    body = fill(wall, wcol, 20, 0) + fill(rect(-100, 300, 700, 650), BRICK, 21, 1) + fill(rect(-100, 1150, 700, 1400), BRICK, 22, 1)
    body += fill([(330, -60), (700, -60), (700, 1900), (380, 1900)], "#4b5aa0" if lit < .5 else AMBER_D, 23, 1.5, op=.8)
    body += bricks(-100, -50, 600, 1830, 46, 92, 24, INK, .55, 2.4)
    body += crack(120, 900, 1.1, 200, 3, 2.4, INK, 25) + crack(420, 400, 2.2, 160, 3, 2.2, INK, 26)
    door_p = [(120, 1830), (120, 1450), (230, 1370), (340, 1450), (340, 1830)]
    body += shape(door_p, AMBER_L if door > .5 else WOOD_D, 27, 5)
    if door <= .5: body += woodgrain(122, 1380, 338, 1830, 54, 28, True, .5)
    mid += clip(wall, body) + ink(densify(wall), 5, INK, 29, closed=True)
    if door > .5: mid += halo(230, 1600, 420, AMBER_L, .5)
    # ground
    gr = [(-60, 1800), (500, 1790), (900, 1820), (1360, 1800), (1360, H), (-60, H)]
    mid += two_tone(gr, ROCK_L, ROCK_D, [(700, 1700), (1400, 1700), (1400, H), (950, H)], 30)
    mid += dots(0, 1820, W, H, 120, 1.5, 3.5, FINE, 31, .5) + crack(900, 1900, .3, 200, 3, 2.2, INK, 32)
    if crowd_glow > 0: mid += halo(800, 1700, 900, AMBER_L, .45 * crowd_glow)
    L["mid"] = mid
    near = ""
    for i in range(30):
        gx = 600 + i * 26; sway = 10 * math.sin(t * 2 + i * .5)
        near += ink([(gx, 2250), (gx + sway * .5, 2180), (gx + sway, 2120 - (i % 3) * 25)], 4, "#1a1a3a", 40 + i, taper=.6)
    L["near"] = near
    return L

def _house(x, y, w, h, wall, roof, seed, win_col=CREAM_L, n_win=2):
    s = two_tone(rect(x, y, x + w, y + h), wall, CREAM_D, [(x + w * .6, y - 10), (x + w + 10, y - 10), (x + w + 10, y + h + 10), (x + w * .75, y + h + 10)], seed)
    s += shape([(x - 20, y), (x + w / 2, y - h * .45), (x + w + 20, y)], roof, seed + 1, 4)
    s += dash_rows(x, y - h * .4, x + w, y, 18, 14, 0, 2, INK, seed + 2, .4)
    for k in range(n_win):
        wx = x + w * (k + .5) / n_win - 22
        s += shape(rect(wx, y + h * .2, wx + 44, y + h * .2 + 62), win_col, seed + 3 + k, 3) + ink([(wx + 22, y + h * .2), (wx + 22, y + h * .2 + 62)], 2.5, INK, seed + 6 + k)
    return s

@sharp
def street_day(t=0.0, door=1.0):
    L = {}
    sky = fill(rect(0, 0, W, H), "#a9c3ee", 1, 0) + fill(rect(0, 700, W, H), "#c5d6f3", 2, 0)
    sky += clouds(300, t, 3, "#eef3fc", .95, 4, 8) + birds(t, 4, 4, 450)
    L["sky"] = sky
    far = fill(rect(-50, 1480, W + 50, H), "#b5a1a8", 9, 0)
    r = R(10); x = -40
    while x < W:
        w_ = r.uniform(160, 260); h_ = r.uniform(380, 560)
        far += _house(x, 1500 - h_, w_, h_, CREAM if r.random() < .6 else "#e8c9b6", BRICK if r.random() < .5 else COB, int(x) + 11)
        x += w_ + 10
    # bunting flags swaying
    for k in range(14):
        fx = 40 + k * 90; fy = 900 + 40 * math.sin(k / 13 * math.pi) + 6 * math.sin(t * 3 + k)
        far += fill([(fx, fy), (fx + 40, fy + 4), (fx + 18, fy + 50 + 5 * math.sin(t * 4 + k))], [BRICK, AMBER, COB][k % 3], 200 + k, .5)
    far += ink([(0, 880), (650, 950), (W, 880)], 2.4, INK, 199, taper=.02)
    L["far"] = far
    mid = ""
    # Ge's house front (left) with door
    hx = -60
    mid += two_tone(rect(hx, 700, hx + 560, 1800), "#e8c9b6", CREAM_D, [(hx + 380, 650), (hx + 700, 650), (hx + 700, 1850), (hx + 430, 1850)], 20)
    mid += bricks(hx, 700, hx + 560, 1800, 40, 80, 21, INK, .35, 2)
    dp = rect(160, 1300, 400, 1800)
    mid += shape(dp, "#2a1c2a" if door > .5 else WOOD_D, 22, 5)
    if door > .5:
        mid += shape([(400, 1300), (470, 1280), (470, 1820), (400, 1800)], WOOD, 23, 4)
    mid += shape(rect(140, 1270, 420, 1305), BRICK_D, 24, 4)
    mid += lantern(470, 1180, 1.1, 0, 25)
    # street cobbles
    st = [(-50, 1780), (W + 50, 1760), (W + 50, H), (-50, H)]
    mid += fill(st, "#b5a1a8", 30, 0)
    row = 0; y = 1790
    while y < H:
        hgt = 26 + (y - 1790) * .12
        x = (row % 2) * hgt
        while x < W + 60:
            mid += shape(ellipse(x, y + hgt / 2, hgt * .9, hgt * .42, 10), "#c8b6bb" if (row + int(x)) % 3 else "#a8929c", int(x * 7 + y), 1.8)
            x += hgt * 2
        y += hgt; row += 1
    L["mid"] = mid
    near = ""
    near += ink([(1180, 2400), (1180, 900)], 16, INK, 40, taper=.02) + lantern(1180, 860, 1.3, 0, 41)
    L["near"] = near
    return L

@sharp
def door_night(t=0.0, door=0.0, lamp=1.0):
    L = {}
    sky = fill(rect(0, 0, W, H), SKY_N1, 1, 0) + stars(50, 700, 2) + halo(1100, 250, 200, CREAM_L, .35) + fill(ellipse(1100, 250, 55, 55, 20), CREAM_L, 3, .4)
    L["sky"] = sky
    far = ""
    wall = rect(-50, 500, W + 50, 1820)
    far += two_tone(wall, "#5a4f86", "#3a3468", [(800, 450), (1400, 450), (1400, 1900), (950, 1900)], 10)
    far += bricks(-50, 500, W + 50, 1820, 44, 88, 11, INK, .5, 2.2) + crack(1000, 700, 1.4, 180, 3, 2.2, INK, 12)
    # window with lamp
    wn = rect(860, 900, 1120, 1200)
    far += shape(wn, AMBER_L if lamp else "#24336c", 13, 4) + ink([(990, 900), (990, 1200)], 5, INK, 14) + ink([(860, 1050), (1120, 1050)], 5, INK, 15)
    if lamp: far += halo(990, 1050, 260, AMBER_L, .45)
    # door
    dp = rect(260, 1080, 640, 1820)
    if door > .5:
        far += halo(450, 1500, 520, AMBER_L, .55) + shape(dp, "#fff0c8", 16, 5)
        far += shape([(260, 1080), (180, 1050), (180, 1850), (260, 1820)], WOOD, 17, 4)
    else:
        far += shape(dp, WOOD_D, 16, 5) + woodgrain(262, 1082, 638, 1818, 62, 18, True, .5)
        far += fill(ellipse(600, 1460, 14, 14, 10), AMBER, 19, .5)
    far += shape(rect(230, 1040, 670, 1085), BRICK_D, 20, 4)
    L["far"] = far
    mid = ""
    st = [(-50, 1810), (W + 50, 1800), (W + 50, H), (-50, H)]
    mid += fill(st, "#2f2b55", 30, 0)
    row = 0; y = 1820
    while y < H:
        hgt = 28 + (y - 1820) * .12; x = (row % 2) * hgt
        while x < W + 60:
            mid += shape(ellipse(x, y + hgt / 2, hgt * .9, hgt * .42, 10), "#3d3768" if (row + int(x)) % 3 else "#463f73", int(x * 7 + y), 1.8)
            x += hgt * 2
        y += hgt; row += 1
    if door > .5:
        mid += fill([(260, 1820), (640, 1820), (900, H), (0, H)], AMBER_L, 31, 0, op=.3)
    L["mid"] = mid
    L["near"] = smoke(1250, 700, t, 40, LAV, 4, .25)
    return L

@sharp
def tabletop(t=0.0, kind="board", glow=0.0):
    """Insert-shot background: table surface with bokeh room behind (blur applied by shot)."""
    L = {}
    base = WALL_D if kind == "board" else "#58598f"
    sky = fill(rect(0, 0, W, H), base, 1, 0)
    r = R(2 if kind == "board" else 5)
    for i in range(14):
        x, y, rr = r.uniform(0, W), r.uniform(100, 1100), r.uniform(40, 120)
        col = AMBER_L if (kind != "board" or i % 3 == 0) else COB_L
        sky += fill(ellipse(x, y + 10 * math.sin(t + i), rr, rr, 20), col, 10 + i, 1, op=.25 + .1 * (i % 3))
    if kind == "board":
        sky += fill([(0, 0), (500, 0), (1300, 900), (1300, 1300)], AMBER_L, 30, 0, op=.18)
    L["sky"] = sky
    mid = ""
    top = [(-50, 1050), (W + 50, 1050), (W + 50, H), (-50, H)]
    mid += two_tone(top, WOOD, WOOD_D, [(800, 1000), (1400, 1000), (1400, H + 50), (1100, H + 50)], 40)
    mid += woodgrain(-50, 1050, W + 50, H, 120, 41, False, .6)
    if glow: mid += halo(650, 1500, 700, AMBER_L, .5 * glow)
    L["mid"] = mid
    return L
