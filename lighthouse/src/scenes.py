"""Four-layer locations (sky / far / mid / near). World canvas W x H; t = seconds for ambient motion."""
import numpy as np, math
from ink import *
from pal import *
import ink as _ink

class sharp_mode:
    def __enter__(self): _ink.SHARP[0] = True
    def __exit__(self, *a): _ink.SHARP[0] = False

W, H = 1300, 2300
SKY_N1, SKY_N2 = "#16234f", "#22397a"     # night sky bands (cobalt family)
SEA_N = "#1b2c66"
WOOD, WOOD_D = "#8a3b25", "#5c2216"       # derived from brick
WALL_C, WALL_D = "#5d77b8", "#3d5598"      # cold interior (cobalt light)

def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def two_tone(poly, lit, shade, cut, seed, w=3.6, line=True):
    """Hard diagonal light/shadow split. cut = polygon covering the shadow side."""
    s = clip(poly, fill(poly, lit, seed, 0) + fill(cut, shade, seed + 1, 1.2), seed)
    if line:
        s += ink(wob(poly, seed + 2, .7)[::3], w, INK, seed + 3, taper=.03, closed=True)
    return s

def halo(cx, cy, r, col, op=.5):
    gid = uid("g")
    return (f'<radialGradient id="{gid}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})"/>')

def stars(n, y1, seed):
    r = R(seed); s = ""
    for i in range(n):
        x, y = r.uniform(0, W), r.uniform(0, y1); rr = r.uniform(1.2, 3)
        s += fill(ellipse(x, y, rr, rr, 6), CREAM_L, seed + i, .3, op=r.uniform(.5, .9))
    return s

def clouds(y, t, seed, col, op=.8, n=4, speed=6):
    r = R(seed); s = ""
    for i in range(n):
        x = (r.uniform(-200, W) + t * speed * r.uniform(.6, 1.3)) % (W + 500) - 250
        yy = y + r.uniform(-120, 120); w_ = r.uniform(220, 380)
        pts = [(x, yy)]
        for k in range(7):
            pts.append((x + w_ * k / 6, yy - r.uniform(25, 60) * math.sin(math.pi * k / 6)))
        pts.append((x + w_, yy + 12)); pts.append((x, yy + 14))
        s += fill(catmull(pts, closed=True), col, seed + i, 1.5, op=op) + ink(pts[1:-2], 2.2, FINE, seed + i + 50, taper=.3, op=.6)
    return s

def waves(y0, y1, t, seed, base=SEA_N, glint=NIGHT_PINK, speed=18):
    s = fill(rect(-50, y0, W + 50, y1), base, seed, 0)
    r = R(seed)
    for i in range(int((y1 - y0) / 14)):
        y = y0 + 10 + i * 14 + r.uniform(-3, 3)
        k = (y - y0) / (y1 - y0)
        x = (r.uniform(0, W) + t * speed * (.4 + k)) % (W + 200) - 100
        ln = 20 + 60 * k
        s += ink([(x, y), (x + ln * .5, y - 2 - 3 * k), (x + ln, y)], 1.5 + 2.5 * k, glint if i % 3 == 0 else COB_L, seed + i, taper=.45, op=.75)
    return s

def birds(t, seed, n=3, y=500):
    r = R(seed); s = ""
    for i in range(n):
        x = (r.uniform(0, W) + t * r.uniform(35, 60)) % (W + 200) - 100
        yy = y + r.uniform(-120, 120) + 10 * math.sin(t * 2 + i)
        f = math.sin(t * 9 + i * 2) * 8
        s += ink([(x - 16, yy - f), (x - 6, yy - 3), (x, yy + 2), (x + 6, yy - 3), (x + 16, yy - f)], 3, INK, seed + i, taper=.35)
    return s

def smoke(x, y, t, seed, col=LAV, n=6, op=.5):
    s = ""; r = R(seed)
    for i in range(n):
        ph = (t * .25 + i / n) % 1
        cx = x + math.sin(ph * 6 + i) * 30 * ph; cy = y - ph * 380
        rr = 18 + ph * 60
        s += fill(ellipse(cx, cy, rr, rr * .8, 12), col, seed + i, 2.5, op=op * (1 - ph))
    return s

# ---------------------------------------------------------------- A. lighthouse at night
def _lighthouse_night(t=0.0, lit=0.0, beam=0.0, town=None):
    town_on = town
    L = {}
    sky = fill(rect(0, 0, W, H), SKY_N1, 1, 0) + fill(rect(0, 900, W, H), SKY_N2, 2, 0)
    sky += stars(70, 1300, 3)
    mx, my = 300, 380
    sky += halo(mx, my, 260, CREAM_L, .35) + halo(mx, my, 140, LAV, .35)
    sky += fill(ellipse(mx, my, 72, 72, 24), CREAM_L, 4, .5) + fill(ellipse(mx + 18, my + 10, 22, 16, 10), LAV, 5, .5, op=.6)
    sky += clouds(700, t, 6, "#2e4688", .9) + clouds(1050, t, 7, "#3a5398", .7, 3, 4)
    L["sky"] = sky
    # far: horizon sea + distant harbor town on right
    far = fill([(-50, 1500), (300, 1460), (700, 1480), (1350, 1450), (1350, H), (-50, H)], "#2a3f86", 10, 2)
    town = ""
    r = R(11)
    x = 760
    while x < 1350:
        w_ = r.uniform(40, 80); h_ = r.uniform(60, 150)
        roof = [(x, 1470), (x, 1470 - h_), (x + w_ / 2, 1470 - h_ - r.uniform(15, 40)), (x + w_, 1470 - h_), (x + w_, 1470)]
        town += fill(roof, "#1a2759", int(x), 1) + ink(roof, 2, INK, int(x) + 1, taper=.1, op=.7)
        for k in range(2):
            rv = r.random(); on = (rv < (town_on if town_on is not None else (1.0 if lit > .5 else .4)))
            wy = 1470 - h_ * r.uniform(.3, .7)
            town += fill(rect(x + w_ * .3, wy, x + w_ * .3 + 9, wy + 13), AMBER if on else "#24336c", int(x) + 7 + k, .5)
        x += w_ + r.uniform(4, 16)
    far += town + waves(1480, H, t, 12, "#22357a")
    L["far"] = far
    # mid: headland + lighthouse
    head = [(-60, 1650), (150, 1560), (380, 1520), (560, 1580), (820, 1640), (1000, 1760), (1360, 1850), (1360, H), (-60, H)]
    cut = [(500, 1400), (1400, 1400), (1400, H), (200, H)]
    mid = two_tone(head, "#4a3b6e", "#2a2856", cut, 20)
    mid += crack(250, 1600, 1.2, 160, 3, 2, INK, 21) + crack(700, 1660, 1.6, 140, 3, 2, INK, 22)
    mid += dots(0, 1600, 1300, 2300, 120, 1.2, 3, FINE, 23, .5) + dash_rows(0, 1640, 1300, 2300, 34, 12, .3, 1.5, INK, 24, .45)
    # tower
    tx, base_y, top_y = 470, 1560, 620
    tw0, tw1 = 175, 120
    tower = [(tx - tw0, base_y), (tx - tw1, top_y), (tx + tw1, top_y), (tx + tw0, base_y)]
    tcut = [(tx + 10, top_y - 50), (tx + 400, top_y), (tx + 400, base_y + 60), (tx + 70, base_y + 60)]
    tlit = NIGHT_PINK if lit < .5 else AMBER_L
    body = fill(tower, CREAM, 30, 0) + fill([(tx - 300, 900), (tx + 300, 900), (tx + 300, 1100), (tx - 300, 1100)], BRICK, 31, 1)
    body += fill([(tx - 300, 1300), (tx + 300, 1300), (tx + 300, 1420), (tx - 300, 1420)], BRICK, 32, 1)
    body += fill(tcut, "#4b5aa0", 33, 1.5, op=.85)
    body += bricks(tx - 200, top_y, tx + 200, base_y, 26, 52, 34, INK, .5, 1.8)
    body += fill([(tx - tw0, base_y), (tx - tw1, top_y), (tx - tw1 + 30, top_y), (tx - tw0 + 40, base_y)], tlit, 35, 1, op=.5)
    for wy in (800, 1180):
        win = rect(tx - 22, wy, tx + 22, wy + 70)
        body += shape(win, AMBER if lit > .5 else "#1c2a5e", 36 + wy, 3)
    door = [(tx - 40, base_y), (tx - 40, base_y - 110), (tx, base_y - 140), (tx + 40, base_y - 110), (tx + 40, base_y)]
    body += shape(door, WOOD_D, 38, 3.4) + woodgrain(tx - 38, base_y - 130, tx + 38, base_y, 19, 39, True, .5)
    mid += clip(tower, body) + ink(tower, 4.2, INK, 40, taper=.03, closed=True)
    # gallery + lantern room
    gal = [(tx - 175, top_y), (tx + 175, top_y), (tx + 150, top_y + 34), (tx - 150, top_y + 34)]
    mid += shape(gal, "#2a2856", 41, 4)
    for k in range(-7, 8):
        mid += ink([(tx + k * 22, top_y - 60), (tx + k * 22, top_y)], 3, INK, 42 + k, taper=.05)
    mid += ink([(tx - 165, top_y - 60), (tx + 165, top_y - 60)], 4, INK, 60, taper=.05)
    lroom = rect(tx - 85, top_y - 190, tx + 85, top_y)
    glass = AMBER_L if lit > .5 else "#2b3f7d"
    mid += shape(lroom, glass, 61, 4)
    if lit > .5:
        mid += halo(tx, top_y - 110, 300 + 40 * math.sin(t * 3), AMBER_L, .55)
        mid += fill(ellipse(tx, top_y - 105, 40, 48, 14), "#fff7dc", 62, 1)
    else:
        mid += fill(ellipse(tx, top_y - 100, 30, 38, 14), "#3c4f90", 62, 1) + ink(ellipse(tx, top_y - 100, 30, 38, 14), 2.5, INK, 63, closed=True)
    for k in (-1, 0, 1):
        mid += ink([(tx + k * 56, top_y - 190), (tx + k * 56, top_y)], 3.2, INK, 64 + k, taper=.05)
    cap = [(tx - 110, top_y - 190), (tx, top_y - 300), (tx + 110, top_y - 190)]
    mid += two_tone(cap, BRICK, BRICK_D, [(tx, top_y - 320), (tx + 200, top_y - 320), (tx + 200, top_y - 180), (tx, top_y - 180)], 66)
    mid += shape(ellipse(tx, top_y - 306, 14, 14, 10), AMBER_D, 67, 3)
    if lit > .5 and beam:
        a = beam
        bx = tx + 2200 * math.cos(a); by = top_y - 105 + 500 * math.sin(a)
        mid += fill([(tx, top_y - 120), (bx, by - 260), (bx, by + 260), (tx, top_y - 90)], AMBER_L, 68, 0, op=.28)
    L["mid"] = mid
    # near: foreground rocks + grass + spray
    near = ""
    rk = [(-60, 2050), (120, 1960), (300, 2000), (420, 2100), (440, H + 50), (-60, H + 50)]
    near += two_tone(rk, "#3a2f60", "#221f48", [(150, 1900), (600, 1900), (600, H + 60), (250, H + 60)], 70)
    near += crack(120, 2020, 1.3, 130, 3, 2.4, INK, 71)
    rk2 = [(1000, 2150), (1120, 2060), (1300, 2040), (1380, H + 50), (980, H + 50)]
    near += two_tone(rk2, "#3a2f60", "#221f48", [(1180, 1950), (1500, 1950), (1500, H + 60), (1250, H + 60)], 72)
    for i in range(26):
        gx = 20 + i * 15 + 8 * math.sin(i); sway = 10 * math.sin(t * 2.2 + i * .5)
        near += ink([(gx, 1990 + (i % 4) * 8), (gx + sway * .5, 1930), (gx + sway, 1880 - (i % 3) * 20)], 3.2, "#1a1a3a", 73 + i, taper=.6)
    L["near"] = near
    return L

# ---------------------------------------------------------------- B. boardroom (cold room, warm window beam)
def _boardroom(t=0.0, beam_op=.55, table_near=False, chairs=0):
    L = {}
    wall = fill(rect(0, 0, W, H), WALL_D, 100, 0)
    pat = ""
    for yy in range(80, 1400, 110):
        for xx in range(40 + (55 if (yy // 110) % 2 else 0), W, 110):
            pat += scroll(xx, yy, 14, 1 if (xx // 110) % 2 else -1, 2.2, COB_D, xx * 7 + yy, .7)
    wall += pat
    wall += fill(rect(0, 1380, W, 1420), WOOD, 101, 1) + ink([(0, 1380), (W, 1380)], 3.6, INK, 102, taper=.02)
    wall += fill(rect(0, 1420, W, H), "#3a4f8e", 103, 0)
    for xx in range(0, W, 180):
        wall += shape(rect(xx + 18, 1450, xx + 162, 1700), "#33478a", 104 + xx, 2.6)
    L["sky"] = wall
    # far: window (left) + founder portrait + clock
    far = ""
    win = rect(70, 260, 430, 1060)
    far += shape(win, "#bcd0f0", 110, 4.5)
    far += fill(rect(70, 700, 430, 1060), "#9fb8e6", 111, 1)
    far += clouds(500, t, 112, "#e4ecfa", .9, 2, 3)
    far = far  # mullions
    far += ink([(250, 260), (250, 1060)], 7, WOOD_D, 113, taper=.02) + ink([(70, 660), (430, 660)], 7, WOOD_D, 114, taper=.02)
    far += shape([(40, 230), (460, 230), (460, 262), (40, 262)], WOOD, 115, 3.4)
    far += shape([(40, 1058), (460, 1058), (480, 1092), (20, 1092)], WOOD, 116, 3.4)
    for s in (0, 1):  # curtains
        cx = 30 if s == 0 else 470
        cur = [(cx - 50, 200), (cx + 50, 200), (cx + 40 + 10 * math.sin(t), 700), (cx + 60, 1180), (cx - 60, 1180), (cx - 40, 700)]
        far += two_tone(cur, BRICK, BRICK_D, [(cx, 180), (cx + 120, 180), (cx + 120, 1200), (cx, 1200)], 117 + s)
        for k in range(3):
            far += ink([(cx - 30 + k * 30, 240), (cx - 28 + k * 30, 700), (cx - 34 + k * 32, 1160)], 2, FINE, 120 + s * 5 + k, taper=.4, op=.8)
    # portrait of the founder (silhouette with goggles)
    pf = rect(700, 300, 1040, 760)
    far += shape(pf, AMBER_D, 130, 4.5) + shape(rect(735, 335, 1005, 725), "#2f3f78", 131, 3)
    far += fill(ellipse(870, 520, 85, 95, 16), SKIN_D, 132, 2) + fill(ellipse(870, 590, 95, 70, 14), CREAM_D, 133, 3)
    far += fill(ellipse(840, 470, 20, 18, 8), AMBER, 134, 1) + fill(ellipse(900, 470, 20, 18, 8), AMBER, 135, 1)
    far += fill(rect(760, 650, 980, 725), COB, 136, 1)
    for k in range(10):
        far += scroll(720 + k * 34, 312, 7, 1 if k % 2 else -1, 1.6, AMBER_L, 137 + k, .8)
    L["far"] = far
    # mid: long table seen from the end, receding up
    mid = ""
    for i in range(chairs):
        cxh = [330, 650, 970][i]
        ch = [(cxh - 80, 1260), (cxh - 70, 980), (cxh, 950), (cxh + 70, 980), (cxh + 80, 1260)]
        mid += two_tone(ch, BRICK, BRICK_D, [(cxh + 10, 900), (cxh + 200, 900), (cxh + 200, 1300), (cxh + 30, 1300)], 145 + i)
        mid += floral(cxh - 50, 1000, cxh + 50, 1230, 34, AMBER, BRICK_D, 147 + i, 6)
    mid += "<!--T-->"
    top = [(260, 1250), (1040, 1250), (1300, 1900), (0, 1900)]
    mid += two_tone(top, WOOD, WOOD_D, [(650, 1200), (1400, 1200), (1400, 1950), (900, 1950)], 140)
    mid += clip(top, woodgrain(0, 1250, 1300, 1900, 54, 141, False, .55), 142)
    mid += shape([(0, 1900), (1300, 1900), (1300, 1980), (0, 1980)], WOOD_D, 143, 4)
    for x0 in (60, 1180):
        mid += shape(rect(x0, 1980, x0 + 70, 2300), WOOD_D, 144 + x0, 3.6)
    # candlestick + papers + coins on table
    mid += shape(rect(600, 1170, 640, 1300), AMBER, 150, 3) + shape(ellipse(620, 1300, 60, 16, 12), AMBER_D, 151, 3)
    mid += shape(rect(608, 1100, 632, 1175), CREAM, 152, 2.6)
    fl = 1 + .15 * math.sin(t * 13)
    mid += halo(620, 1085, 70 * fl, AMBER_L, .5) + fill([(620, 1040 - 8 * fl), (632, 1085), (620, 1098), (608, 1085)], AMBER_L, 153, .5)
    near = ""
    if table_near:
        i0 = mid.index("<!--T-->"); near += mid[i0:]; mid = mid[:i0]
    L["mid"] = mid
    # near: warm beam + dust + chair backs
    near += fill([(250, 260), (440, 260), (1300, 1400), (1300, 2000), (1000, 2100)], AMBER_L, 160, 0, op=beam_op * .32)
    r = R(161)
    for i in range(40):
        x0, y0 = r.uniform(300, 1200), r.uniform(400, 1900)
        y = (y0 - t * 12 * r.uniform(.5, 1.5)) % 1700 + 300; x = x0 + 20 * math.sin(t * .7 + i)
        if (x - 250) * 1240 - (y - 260) * 860 * 0 > 0:
            near += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r.uniform(1.5,3.5):.1f}" fill="{CREAM_L}" fill-opacity="{r.uniform(.3,.8):.2f}"/>'
    L["near"] = near
    return L

# ---------------------------------------------------------------- C. lamp workshop (day)
def _workshop(t=0.0, crowd=0, table_near=False, lamps=1.0, night=0.0):
    L = {}
    sky = fill(rect(0, 0, W, H), "#7a4a5e", 200, 0)
    sky += fill(rect(0, 0, W, H), "#58598f", 201, 0, op=.6)
    sky += bricks(0, 0, W, 1500, 34, 70, 202, INK, .55, 2)
    sky += crack(900, 300, 1.8, 180, 3, 2, INK, 203) + crack(200, 900, 1.2, 150, 3, 2, INK, 204)
    sky += dots(0, 0, W, 1500, 200, 1, 3, FINE, 205, .45)
    L["sky"] = sky
    far = ""
    # tall window right with daylight
    win = [(880, 180), (1180, 180), (1180, 980), (880, 980)]
    far += shape(win, "#cfe0f5", 210, 4.5) + ink([(1030, 180), (1030, 980)], 7, WOOD_D, 211) + ink([(880, 580), (1180, 580)], 7, WOOD_D, 212)
    far += birds(t, 213, 2, 400)
    # shelves with lamps
    for k, yy in enumerate((420, 760)):
        far += shape(rect(60, yy, 760, yy + 26), WOOD, 214 + k, 3.4) + woodgrain(60, yy, 760, yy + 26, 26, 216 + k, False, .4)
        for j in range(5):
            lx = 120 + j * 135
            far += shape([(lx - 30, yy), (lx - 36, yy - 70), (lx, yy - 95), (lx + 36, yy - 70), (lx + 30, yy)], AMBER_D if (j + k) % 2 else COB_L, 220 + j + k * 10, 3)
            far += shape(ellipse(lx, yy - 45, 16, 22, 10), CREAM_L if (j + k) % 2 else LAV, 230 + j + k * 10, 2)
    # forge with smoke
    far += smoke(700, 1100, t, 240, LAV, 6, .55)
    L["far"] = far
    mid = ""
    # hanging lanterns (sway)
    for j, lx in enumerate((200, 520, 1000)):
        sw = 6 * math.sin(t * 1.4 + j)
        mid += ink([(lx, 0), (lx + sw, 1050)], 2.6, INK, 250 + j, taper=.02)
        cx = lx + sw
        lamp = [(cx - 50, 1060), (cx - 62, 1150), (cx - 40, 1210), (cx + 40, 1210), (cx + 62, 1150), (cx + 50, 1060)]
        if lamps > .5: mid += halo(cx, 1140, 220, AMBER_L, .45)
        mid += shape(lamp, AMBER if lamps > .5 else COB_L, 260 + j, 3.6) + fill(ellipse(cx, 1140, 22, 34, 10), "#fff4cf" if lamps > .5 else LAV, 263 + j, 1)
        mid += shape(rect(cx - 56, 1040, cx + 56, 1064), BRICK_D, 266 + j, 3)
    # long work table
    mid += "<!--T-->"
    top = [(-50, 1600), (1350, 1560), (1350, 1700), (-50, 1740)]
    mid += two_tone(top, WOOD, WOOD_D, [(700, 1500), (1400, 1500), (1400, 1800), (850, 1800)], 270)
    mid += clip(top, woodgrain(-50, 1560, 1350, 1740, 45, 271, False, .5))
    mid += shape([(-50, 1740), (1350, 1700), (1350, 1760), (-50, 1800)], WOOD_D, 272, 3.6)
    # tools: hammer, tongs, lamp frame
    mid += shape(rect(140, 1590, 330, 1606), WOOD_D, 273, 2.6) + shape(rect(300, 1570, 350, 1625), "#6a6f8c", 274, 3)
    mid += ink([(600, 1600), (700, 1580), (760, 1600)], 4, INK, 275) + ink([(600, 1606), (700, 1596), (760, 1612)], 4, INK, 276)
    near = ""
    if table_near:
        i0 = mid.index("<!--T-->"); near += mid[i0:]; mid = mid[:i0]
    L["mid"] = mid
    for x0 in (60, 1180):
        near += two_tone(rect(x0, 1800, x0 + 70, 2350), WOOD_D, "#3e160e", rect(x0 + 35, 1780, x0 + 90, 2360), 280 + x0)
    near += dots(0, 1900, W, 2300, 60, 1.5, 4, AMBER_D, 285, .4)
    if night: near += fill(rect(-60, -60, W + 60, H + 60), "#10194a", 286, 0, op=.5 * night)
    L["near"] = near
    return L

# ---------------------------------------------------------------- D. harbor in fog (lamps going out)
def _harbor_fog(t=0.0, lamps_on=1.0, boat=0.0, splash=0.0):
    L = {}
    sky = fill(rect(0, 0, W, H), "#2a3b78", 300, 0) + fill(rect(0, 700, W, H), "#3b4c8a", 301, 0)
    sky += halo(1000, 360, 200, LAV, .3) + fill(ellipse(1000, 360, 55, 55, 20), "#e8e2f2", 302, .4, op=.75)
    L["sky"] = sky
    far = waves(1150, H, t, 303, "#24346f", NIGHT_PINK, 12)
    far += fill([(-50, 1160), (200, 1080), (400, 1120), (520, 1160)], "#2b3366", 304, 2)
    # far rocks (boat crash site)
    rk = [(760, 1230), (840, 1150), (920, 1180), (990, 1240)]
    far += shape(rk, "#2b2856", 305, 3)
    bx = 640 + boat * 160; by = 1210 + boat * 10
    ang = boat * .35
    hull = [(bx - 70, by - 20), (bx + 70, by - 24), (bx + 50, by + 12), (bx - 50, by + 14)]
    c, s = math.cos(ang), math.sin(ang)
    hull = [(bx + c * (x - bx) - s * (y - by), by + s * (x - bx) + c * (y - by)) for x, y in hull]
    far += shape(hull, BRICK, 306, 3.2) + ink([(bx, by - 20), (bx + 30 * s, by - 150)], 3.6, INK, 307, taper=.05)
    far += fill([(bx + 30 * s, by - 150), (bx + 4, by - 30), (bx + 70, by - 40)], CREAM_D, 308, 1.2) if boat < .9 else ""
    if splash > 0:
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * .28
            ln = 120 * splash * (1 + .3 * (k % 3))
            far += ink([(870, 1180), (870 + ln * math.cos(a), 1180 + ln * math.sin(a))], 7 * (1 - splash) + 2, CREAM_L, 309 + k, taper=.5)
    L["far"] = far
    mid = ""
    # pier receding with lamp posts
    pier = [(380, 1250), (560, 1250), (1300, 2000), (1300, 2100), (-100, 2100), (-100, 2000)]
    mid += two_tone(pier, WOOD, WOOD_D, [(500, 1200), (1400, 1200), (1400, 2200), (900, 2200)], 310)
    mid += clip(pier, woodgrain(-100, 1250, 1300, 2100, 40, 311, False, .5))
    posts = [(470, 1250, .35), (600, 1360, .5), (770, 1520, .7), (1010, 1750, 1.0)]
    for i, (px, py, sc) in enumerate(posts):
        on = lamps_on * len(posts) > i
        hgt = 420 * sc
        mid += ink([(px, py), (px, py - hgt)], 7 * sc + 2, INK, 312 + i, taper=.03)
        lamp = [(px - 26 * sc, py - hgt), (px - 32 * sc, py - hgt - 55 * sc), (px, py - hgt - 72 * sc), (px + 32 * sc, py - hgt - 55 * sc), (px + 26 * sc, py - hgt)]
        if on:
            mid += halo(px, py - hgt - 30 * sc, 160 * sc, AMBER_L, .55)
        mid += shape(lamp, AMBER if on else "#3c4f90", 320 + i, 3 * sc + 1)
        if not on:
            mid += smoke(px, py - hgt - 80 * sc, t + i, 330 + i, LAV, 3, .35)
    L["mid"] = mid
    near = ""
    for k in range(3):  # drifting fog bands
        y = 1300 + k * 260
        x = (t * (15 + k * 6) + k * 400) % (W + 900) - 900
        near += fill(catmull([(x, y), (x + 500, y - 50), (x + 900, y - 20), (x + 1400, y + 20), (x + 900, y + 90), (x + 400, y + 60), (x + 100, y + 90)], closed=True), LAV, 340 + k, 3, op=.16)
    near += two_tone([(-60, 2000), (300, 1950), (560, 2080), (600, H + 50), (-60, H + 50)], "#3a2f60", "#221f48", [(260, 1900), (800, 1900), (800, H + 60), (380, H + 60)], 345)
    L["near"] = near
    return L

def compose(L, cam_x=0, cam_y=0, zoom=1.0, par=(0.2, 0.45, 1.0, 1.25), out_w=1080, out_h=1920):
    """Parallax camera: each layer gets its own translation factor."""
    s = ""
    for k, f in zip(("sky", "far", "mid", "near"), par):
        tx = out_w / 2 - (W / 2 + cam_x * f) * zoom; ty = out_h / 2 - (H / 2 + cam_y * f) * zoom
        s += f'<g transform="translate({tx:.2f},{ty:.2f}) scale({zoom:.4f})">{L.get(k, "")}</g>'
    return s

def _wrap(f):
    def g(*a, **k):
        with sharp_mode():
            return f(*a, **k)
    return g
lighthouse_night = _wrap(_lighthouse_night); boardroom = _wrap(_boardroom)
workshop = _wrap(_workshop); harbor_fog = _wrap(_harbor_fog)
