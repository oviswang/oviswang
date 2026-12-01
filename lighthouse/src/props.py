"""Story props: every noun in the script gets a drawn object."""
import numpy as np, math
from ink import *
from pal import *

@sharp
def key(x, y, s=1.0, ang=0.0, seed=500):
    T = lambda pts: [(x + (px * math.cos(ang) - py * math.sin(ang)) * s, y + (px * math.sin(ang) + py * math.cos(ang)) * s) for px, py in pts]
    out = shape(T(ellipse(0, 0, 38, 38, 18)), AMBER, seed, 3.6 * s ** .5) + shape(T(ellipse(0, 0, 16, 16, 12)), CREAM, seed + 1, 2.6 * s ** .5)
    out += shape(T([(34, -9), (190, -9), (190, 9), (34, 9)]), AMBER, seed + 2, 3.4 * s ** .5)
    out += shape(T([(150, 9), (150, 44), (166, 44), (166, 30), (178, 30), (178, 44), (190, 44), (190, 9)]), AMBER, seed + 3, 3 * s ** .5)
    out += fill(T(ellipse(-14, -18, 9, 5, 8, -.6)), "#ffffff", seed + 4, 0)
    out += fill(T([(40, 2), (186, 2), (186, 9), (40, 9)]), AMBER_D, seed + 5, .3)
    return out

def coin(x, y, r=26, seed=510, tilt=1.0):
    out = shape(ellipse(x, y, r, r * tilt, 18), AMBER, seed, 3.2)
    out += ink(ellipse(x, y, r * .7, r * .7 * tilt, 14), 1.8, AMBER_D, seed + 1, closed=True)
    out += fill(ellipse(x + r * .25, y + r * .2 * tilt, r * .55, r * .5 * tilt, 12), AMBER_D, seed + 2, .3, op=.6)
    out += fill(ellipse(x - r * .35, y - r * .4 * tilt, r * .16, r * .09, 8, -.6), "#ffffff", seed + 3, 0)
    return out

@sharp
def paper(x, y, w=260, h=340, ang=0.0, seed=520, kind="dismiss", sigs=0):
    """kind: dismiss (解职书, red wax seal) / petition (联名信, signature scribbles)."""
    c, s = math.cos(ang), math.sin(ang)
    T = lambda pts: [(x + px * c - py * s, y + px * s + py * c) for px, py in pts]
    r = R(seed)
    sheet = [(-w / 2, -h / 2), (w / 2, -h / 2 + 6), (w / 2 - 4, h / 2), (-w / 2 + 3, h / 2 - 5)]
    out = shape(T(sheet), CREAM_L, seed, 3.4)
    out += fill(T([(w * .1, -h / 2), (w / 2, -h / 2 + 6), (w / 2 - 4, h / 2), (w * .2, h / 2)]), CREAM, seed + 1, .3)
    # title line (big strokes) + body text dashes
    for k in range(3):
        out += ink(T([(-w * .3 + k * w * .22, -h * .38), (-w * .2 + k * w * .22, -h * .36)]), 7, INK, seed + 2 + k, taper=.3)
    yy = -h * .25
    nlines = 5 if kind == "dismiss" else 2
    for k in range(nlines):
        xx = -w * .4
        while xx < w * .38:
            l = r.uniform(10, 30)
            out += ink(T([(xx, yy), (xx + l, yy + r.uniform(-1, 1))]), 2.2, FINE, seed + 10 + int(xx) + k * 50, taper=.3)
            xx += l + 6
        yy += h * .07
    if kind == "dismiss":
        out += shape(T(ellipse(w * .25, h * .32, 30, 28, 14)), BRICK, seed + 80, 3)
        out += ink(T([(w * .2, h * .3), (w * .25, h * .35), (w * .3, h * .29)]), 2.4, BRICK_D, seed + 81)
    else:
        n = sigs or 40
        for k in range(n):
            col, row = k % 4, k // 4
            sx = -w * .4 + col * w * .21 + r.uniform(-4, 4); sy = -h * .05 + row * h * .055
            if sy > h * .45: break
            pts = [(sx + j * 6, sy + r.uniform(-6, 6)) for j in range(6)]
            out += ink(T(pts), 2, INK, seed + 100 + k, taper=.3, jit=.4)
    return out

@sharp
def matchbox(x, y, s=1.0, seed=540, lit=0.0, t=0.0):
    out = shape([(x, y), (x + 120 * s, y), (x + 120 * s, y + 70 * s), (x, y + 70 * s)], BRICK, seed, 3.4)
    out += shape([(x + 14 * s, y + 14 * s), (x + 106 * s, y + 14 * s), (x + 106 * s, y + 56 * s), (x + 14 * s, y + 56 * s)], CREAM, seed + 1, 2.4)
    out += fill(ellipse(x + 60 * s, y + 35 * s, 16 * s, 12 * s, 10), AMBER, seed + 2, .3)
    return out

def match(x, y, ang=-1.2, L=160, lit=0.0, t=0.0, seed=550, burnt=False):
    tx, ty = x + L * math.cos(ang), y + L * math.sin(ang)
    out = ink([(x, y), (tx, ty)], 9, CREAM_D if not burnt else INK, seed, taper=.02, press=.05)
    out += fill(ellipse(tx, ty, 9, 11, 10, ang), BRICK if not burnt else INK, seed + 1, .3)
    if lit > 0:
        f = 1 + .2 * math.sin(t * 20)
        fx, fy = tx + 4 * math.cos(ang), ty + 4 * math.sin(ang)
        out += f'<circle cx="{fx:.0f}" cy="{fy:.0f}" r="{70*lit*f:.0f}" fill="{AMBER_L}" fill-opacity=".35"/>'
        flame = [(fx - 12 * lit, fy), (fx, fy - 46 * lit * f), (fx + 12 * lit, fy), (fx, fy + 10)]
        out += fill(catmull(flame, closed=True), AMBER, seed + 2, .5) + fill(catmull([(fx - 6 * lit, fy), (fx, fy - 26 * lit * f), (fx + 6 * lit, fy), (fx, fy + 6)], closed=True), "#fff4cf", seed + 3, .3)
    elif burnt:
        out += fill(ellipse(tx, ty - 10, 6, 10, 8), LAV, seed + 4, 1, op=.4)
    return out

@sharp
def lantern(x, y, s=1.0, lit=1.0, seed=560, t=0.0):
    out = ""
    if lit:
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{110*s:.0f}" fill="{AMBER_L}" fill-opacity="{.3*lit:.2f}"/>'
    out += ink([(x - 22 * s, y - 50 * s), (x, y - 80 * s), (x + 22 * s, y - 50 * s)], 3 * s ** .5, INK, seed + 9)
    body = [(x - 30 * s, y - 50 * s), (x + 30 * s, y - 50 * s), (x + 36 * s, y + 30 * s), (x - 36 * s, y + 30 * s)]
    out += shape(body, AMBER if lit else COB_L, seed, 3 * s ** .5)
    out += fill(ellipse(x, y - 8 * s, 12 * s, 20 * s, 10), "#fff4cf" if lit else LAV, seed + 1, .3)
    out += shape([(x - 40 * s, y - 60 * s), (x + 40 * s, y - 60 * s), (x + 40 * s, y - 48 * s), (x - 40 * s, y - 48 * s)], BRICK_D, seed + 2, 2.6 * s ** .5)
    out += shape([(x - 42 * s, y + 28 * s), (x + 42 * s, y + 28 * s), (x + 42 * s, y + 40 * s), (x - 42 * s, y + 40 * s)], BRICK_D, seed + 3, 2.6 * s ** .5)
    return out

@sharp
def carriage(x, y, s=1.0, seed=580, t=0.0, door=0.0):
    """Rival merchant's carriage (side view) with horse."""
    out = ""
    # horse
    hx = x + 360 * s
    hb = [(hx - 90 * s, y - 230 * s), (hx + 60 * s, y - 240 * s), (hx + 110 * s, y - 330 * s), (hx + 160 * s, y - 320 * s), (hx + 150 * s, y - 280 * s),
          (hx + 95 * s, y - 230 * s), (hx + 80 * s, y - 150 * s), (hx - 90 * s, y - 150 * s)]
    for k, lx in enumerate((-70, -40, 50, 70)):
        ph = math.sin(t * 4 + k) * 6 * s
        out += shape(tube([(hx + lx * s, y - 170 * s), (hx + lx * s + ph, y - 80 * s), (hx + lx * s + ph * 1.4, y - 12 * s)], [26 * s, 16 * s, 14 * s]), "#4a2a2e", seed + k, 3)
    out += shape(hb, "#5a3238", seed + 5, 3.6) + hairs([(hx + 60 * s, y - 260 * s), (hx + 110 * s, y - 330 * s)], 10, 20 * s, -1, 2.2, INK, seed + 6)
    out += fill(ellipse(hx + 135 * s, y - 305 * s, 5 * s, 5 * s, 6), INK, seed + 7, 0)
    # cab
    cab = [(x - 200 * s, y - 420 * s), (x + 180 * s, y - 420 * s), (x + 210 * s, y - 160 * s), (x - 230 * s, y - 160 * s)]
    out += shape(cab, COB_D, seed + 10, 4)
    out += fill([(x - 30 * s, y - 420 * s), (x + 180 * s, y - 420 * s), (x + 210 * s, y - 160 * s), (x + 20 * s, y - 160 * s)], "#122251", seed + 11, .3)
    out += shape([(x - 210 * s, y - 440 * s), (x + 190 * s, y - 440 * s), (x + 190 * s, y - 418 * s), (x - 210 * s, y - 418 * s)], AMBER_D, seed + 12, 3)
    dw = 1 - door * .8
    out += shape([(x - 80 * s, y - 380 * s), (x - 80 * s + 140 * s * dw, y - 380 * s), (x - 80 * s + 140 * s * dw, y - 180 * s), (x - 80 * s, y - 180 * s)], COB, seed + 13, 3)
    out += shape([(x - 60 * s, y - 360 * s), (x - 60 * s + 100 * s * dw, y - 360 * s), (x - 60 * s + 100 * s * dw, y - 280 * s), (x - 60 * s, y - 280 * s)], AMBER_L, seed + 14, 2.4)
    out += fill(ellipse(x - 10 * s, y - 230 * s, 20 * s, 20 * s, 10), AMBER, seed + 15, .5)
    for wx in (-150, 140):
        out += shape(ellipse(x + wx * s, y - 90 * s, 90 * s, 90 * s, 22), BRICK, seed + 20 + wx, 4)
        out += shape(ellipse(x + wx * s, y - 90 * s, 70 * s, 70 * s, 20), "#2a2856", seed + 21 + wx, 2.6)
        for k in range(8):
            a = k * math.pi / 4 + t * 3
            out += ink([(x + wx * s, y - 90 * s), (x + wx * s + 70 * s * math.cos(a), y - 90 * s + 70 * s * math.sin(a))], 4 * s, BRICK, seed + 30 + k)
        out += shape(ellipse(x + wx * s, y - 90 * s, 16 * s, 16 * s, 10), AMBER, seed + 40 + wx, 2.4)
    out += lantern(x + 205 * s, y - 380 * s, .6 * s, 1, seed + 50)
    return out
