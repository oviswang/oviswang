"""Original character heads with expression system. Geometry in head units (height≈1), ink widths in px."""
import numpy as np, math
from ink import *
from pal import *

CHARS = {
    # 葛铜 — huge old lamp-maker: bloated head, cream spiky beard, brass goggles on bald pate
    "ge":   dict(tw=.40, cw=.52, hh=1.0, beard="big_light", brow="bushy_light", hat="goggles", hair="tufts_light",
                 nose=.09, chins=0, bags=3, fwr=3, es=1.0, ear=1.0, seed=11),
    # 胖董事 — enormous, triple chin, dark handlebar moustache, top hat
    "pang": dict(tw=.36, cw=.60, hh=1.0, beard="mustache_dark", brow="dark", hat="top", hair="none",
                 nose=.07, chins=3, bags=2, fwr=1, es=.85, ear=.8, seed=23),
    # 瘦董事 — gaunt long head, monocle, pointed goatee, slick hair
    "shou": dict(tw=.30, cw=.29, hh=1.18, beard="goatee_dark", brow="dark", hat="none", hair="slick_dark", monocle=True,
                 nose=.075, chins=0, bags=2, fwr=2, es=.9, ear=1.1, seed=37, stubble=True, hollow=True),
    # 矮董事 — short, wide bowler-hatted, mutton-chop sideburns, big ears
    "ai":   dict(tw=.42, cw=.47, hh=.95, beard="sideburns_dark", brow="dark", hat="bowler", hair="none",
                 nose=.08, chins=1, bags=2, fwr=2, es=1.0, ear=1.35, seed=41),
    # 工匠 (crowd) — fewer details
    "w1":   dict(tw=.38, cw=.42, hh=1.0, beard="mustache_dark", brow="dark", hat="cap", hair="none", nose=.075, chins=0, bags=1, fwr=1, es=1.0, ear=1.0, seed=61, cap=COB),
    "w2":   dict(tw=.33, cw=.36, hh=1.05, beard="none", brow="dark", hat="cap", hair="none", nose=.07, chins=0, bags=1, fwr=0, es=1.0, ear=1.1, seed=67, cap=BRICK, stubble=True),
    "w3":   dict(tw=.41, cw=.5, hh=.95, beard="sideburns_dark", brow="dark", hat="cap", hair="none", nose=.085, chins=1, bags=1, fwr=1, es=.95, ear=.9, seed=71, cap=AMBER_D),
    # 新掌柜 — young nervous manager, center-parted hair, stubble
    "xin":  dict(tw=.34, cw=.36, hh=1.05, beard="none", brow="dark", hat="none", hair="part_dark",
                 nose=.065, chins=0, bags=1, fwr=0, es=1.05, ear=1.0, seed=53, stubble=True),
}

EXPR = {
    "neutral": dict(open=.72, pupil=.55, brow=(0, 0), mouth="closed", cd=.006, drop=0, look=0),
    "blink":   dict(open=0.0, pupil=.55, brow=(.008, .008), mouth="closed", cd=.006, drop=0, look=0),
    "angry":   dict(open=.62, pupil=.30, brow=(.05, -.02), mouth="grit", cd=.02, drop=.025, flare=1.4, look=0),
    "smug":    dict(open=.40, pupil=.55, brow=(0, 0), smug=True, mouth="grin", cd=-.045, drop=.0, look=.55),
    "shock":   dict(disc=True, brow=(-.07, -.06), mouth="open", drop=.12, look=0),
    "sad":     dict(open=.45, pupil=.5, brow=(-.04, .035), mouth="frown", cd=.035, drop=0, look=-.3, gaze_down=True),
    "fear":    dict(disc=True, disc_r=.34, brow=(-.06, .01), mouth="grimace", drop=.03, look=0),
    "talk":    dict(open=.7, pupil=.5, brow=(-.015, -.01), mouth="open", drop=.03, look=0),
    "joy":     dict(open=.22, happy=True, pupil=.6, brow=(-.03, -.03), mouth="grin", cd=-.06, drop=.02, look=0),
}

def _smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

class H:
    def __init__(s, c, e, cx, cy, S, tilt=0.0, turn=0.0):
        s.c, s.e, s.cx, s.cy, s.S = c, e, cx, cy, S
        s.drop = e.get("drop", 0); s.turn = turn
        s.ca, s.sa = math.cos(tilt), math.sin(tilt)
        s.k = float(np.clip(S / 300, .55, 1.8) ** .55)
        s.sd = c["seed"] * 1000
    def T(s, pts, feat=False):
        P = np.array(pts, float).reshape(-1, 2).copy()
        if feat:
            P[:, 0] += s.turn * .07
        y = P[:, 1]
        P[:, 1] = y + s.drop * _smooth((y - .17) / .16)
        x = P[:, 0] * s.S; y = P[:, 1] * s.S
        return np.stack([s.cx + s.ca * x - s.sa * y, s.cy + s.sa * x + s.ca * y], 1)
    def w(s, px):
        return px * s.k
    def seed(s, n):
        s.sd += 1; return s.sd + n

def _mirror(pts):
    return [(-x, y) for x, y in pts]

def outline(c):
    tw, cw, hh = c["tw"], c["cw"], c["hh"]
    top = -.5 * hh
    rt = [(0, top), (tw * .62, top + .03 * hh), (tw * .93, top + .17 * hh), (tw, -.12), (cw * .93, .08),
          (cw, .24), (cw * .86, .38), (cw * .55, .48), (0, .52)]
    return rt + _mirror(rt[-2:0:-1])

def head(cname, ename, cx, cy, S, tilt=0.0, turn=0.0, look=None):
    nohat = ename.endswith("|nohat"); ename = ename.split("|")[0]
    c = dict(CHARS[cname]); e = dict(EXPR[ename])
    if nohat: c["hat"] = "none"; c["hair"] = "part_dark" if cname == "ai" else c["hair"]
    if look is not None: e["look"] = look
    h = H(c, e, cx, cy, S, tilt, turn)
    out = []
    O = outline(c)
    # ---- back hair / ears
    for side in (-1, 1):
        ex = side * c["tw"] * 1.0; er = .07 * c["ear"]
        ear = [(ex, -.07), (ex + side * er * 1.3, -.1), (ex + side * er * 1.5, .0), (ex + side * er * .9, .1), (ex, .08)]
        out.append(shape(h.T(ear), SKIN, h.seed(1), h.w(3.6)))
        out.append(ink(h.T([(ex + side * er * .3, -.05), (ex + side * er * .95, -.04), (ex + side * er * .8, .05)]), h.w(2.2), FINE, h.seed(2)))
    # ---- chins (behind face)
    for k in range(c["chins"], 0, -1):
        ch = [(-c["cw"] * (.8 - .04 * k), .36), (-c["cw"] * (.72 - .05 * k), .5 + .045 * k), (0, .56 + .05 * k),
              (c["cw"] * (.72 - .05 * k), .5 + .045 * k), (c["cw"] * (.8 - .04 * k), .36)]
        out.append(shape(h.T(ch), SKIN_D if k == c["chins"] else SKIN, h.seed(3), h.w(3.6)))
    # ---- face base with hard-edged two-tone shading
    Ot = h.T(O)
    lit = h.T([(x - .11, y - .09) for x, y in O])
    hl = h.T(ellipse(-c["tw"] * .45, -.26 * c["hh"], .07, .045, 10, -.5))
    hl2 = h.T(ellipse(-c["cw"] * .62, .12, .05, .035, 10, .3))
    face = (fill(Ot, SKIN_D, h.seed(4), .1) + fill(lit, SKIN, h.seed(5), 1.0) + fill(hl, SKIN_L, h.seed(6), .6)
            + fill(hl2, SKIN_L, h.seed(7), .5))
    # pores + age wrinkles
    face += dots(*h.T([(-c["cw"] * .8, .02)])[0], *h.T([(c["cw"] * .8, .3)])[0], int(40 * h.k ** 2), .5 * h.k, 1.4 * h.k, FINE, h.seed(8), .35)
    for i in range(c["fwr"]):
        yy = -.3 * c["hh"] + .055 * i
        rx = c["tw"] * (.55 - .06 * i)
        for a0, a1 in ((-2.45, -1.75), (-1.62, -0.95)):
            pts = [(rx * math.cos(a), yy + .7 + .7 * math.sin(a) * .1 - .7) for a in np.linspace(a0, a1, 5)]
            pts = [(x, yy + (abs(x) / max(rx, 1e-3)) ** 2 * .03) for x, _ in pts]
            face += ink(h.T(pts), h.w(2.1), FINE, h.seed(9), taper=.5, op=.85)
    if c.get("hollow"):
        for side in (-1, 1):
            face += ink(h.T([(side * c["cw"] * .7, .05), (side * c["cw"] * .62, .2), (side * c["cw"] * .66, .32)]), h.w(2), FINE, h.seed(10), taper=.5)
    if c.get("stubble"):
        jaw = [(-c["cw"] * .85, .22), (-c["cw"] * .6, .44), (0, .5), (c["cw"] * .6, .44), (c["cw"] * .85, .22), (0, .3)]
        face += clip(h.T(jaw), dots(*h.T([(-c["cw"], .15)])[0], *h.T([(c["cw"], .55)])[0], int(140 * h.k ** 2), .6 * h.k, 1.2 * h.k, INK, h.seed(11), .45))
    out.append(clip(Ot, face))
    out.append(ink(Ot[::2], h.w(4.4), INK, h.seed(12), taper=.02, closed=True))
    # ---- hair
    if c["hair"] == "tufts_light":
        for side in (-1, 1):
            t = [(side * c["tw"] * .85, -.32), (side * c["tw"] * 1.12, -.36), (side * c["tw"] * 1.08, -.26), (side * c["tw"] * 1.22, -.22),
                 (side * c["tw"] * 1.06, -.15), (side * c["tw"] * 1.16, -.08), (side * c["tw"] * .98, -.06)]
            out.append(shape(h.T(t), CREAM, h.seed(13), h.w(3.4), amp=.5))
            out.append(hairs(h.T([(side * c["tw"] * .95, -.3), (side * c["tw"] * 1.0, -.1)]), 9, 10 * h.k, side, h.w(1.4), FINE, h.seed(14), .7))
    elif c["hair"] == "slick_dark":
        cap = [(-c["tw"] * 1.02, -.08), (-c["tw"] * .95, -.4 * c["hh"]), (-c["tw"] * .4, -.55 * c["hh"]), (c["tw"] * .5, -.54 * c["hh"]),
               (c["tw"] * 1.0, -.38 * c["hh"]), (c["tw"] * 1.03, -.1), (c["tw"] * .85, -.3), (c["tw"] * .1, -.36 * c["hh"]), (-c["tw"] * .8, -.28)]
        out.append(shape(h.T(cap), INK, h.seed(15), h.w(3)))
        for i in range(6):
            yy = -.5 * c["hh"] + i * .035
            out.append(ink(h.T([(-c["tw"] * .8, yy + .1), (0, yy), (c["tw"] * .8, yy + .08)]), h.w(1.6), COB_L, h.seed(16), taper=.5, op=.55))
    elif c["hair"] == "part_dark" and cname == "ai":   # bald pate with comb-over strands
        for i in range(5):
            out.append(ink(h.T([(-c["tw"] * .8, -.3 - i * .03), (0, -.45 - i * .012), (c["tw"] * .7, -.33 - i * .03)]), h.w(2.2), INK, h.seed(19), taper=.4))
    elif c["hair"] == "part_dark":
        L = [(-.02, -.53 * c["hh"]), (-c["tw"] * .7, -.5 * c["hh"]), (-c["tw"] * 1.08, -.3), (-c["tw"] * 1.04, -.05), (-c["tw"] * .9, -.22), (-c["tw"] * .5, -.34), (-.03, -.38)]
        R_ = [(.03, -.38), (c["tw"] * .5, -.36), (c["tw"] * .92, -.22), (c["tw"] * 1.05, -.05), (c["tw"] * 1.1, -.3), (c["tw"] * .7, -.52 * c["hh"]), (.02, -.53 * c["hh"])]
        for i, part in enumerate((L, R_)):
            out.append(shape(h.T(part), BRICK_D, h.seed(17), h.w(3.2), amp=.6))
            out.append(hairs(h.T(part[1:4]), 8, 9 * h.k, -1 if i == 0 else 1, h.w(1.3), INK, h.seed(18), .6))
    # ---- features
    out.append(features(h, c, e))
    # ---- hats
    out.append(hat(h, c))
    return "".join(out)

def eye(h, c, e, side):
    out = []
    X = side * .125 * c["es"]; Y = .0; W = .095 * c["es"]; Hh = .055
    dr = .3  # droop of outer corner
    look = e.get("look", 0)
    if e.get("disc"):
        r = W * e.get("disc_r", .44)
        P = h.T(ellipse(X, Y - .01, r, r * 1.05, 16), True)
        out.append(fill(P, LAV, h.seed(20), .4))
        out.append(ink(P, h.w(3.6), INK, h.seed(21), taper=.05, closed=True))
        out.append(fill(h.T(ellipse(X, Y - .01, .007, .007, 8), True), INK, h.seed(22), 0))
    else:
        op = e.get("open", .7)
        inner = (X - side * W / 2, Y); outer = (X + side * W / 2, Y + dr * Hh)
        if op < .1:
            out.append(ink(h.T([inner, (X, Y + Hh * .35), outer], True), h.w(5.4), INK, h.seed(23), taper=.35))
            out.append(ink(h.T([outer, (X + side * W * .62, Y + Hh * .55)], True), h.w(2.2), INK, h.seed(24), taper=.5))
        elif e.get("happy"):
            out.append(ink(h.T([inner, (X, Y - Hh * .45), outer], True), h.w(5.4), INK, h.seed(25), taper=.35))
        else:
            top = Y - Hh * op
            up = [inner, (X - side * W * .22, top + Hh * .15), (X + side * W * .08, top), (X + side * W * .32, top + Hh * .18), outer]
            lo = [(X + side * W * .22, Y + Hh * .45), (X, Y + Hh * .5), (X - side * W * .28, Y + Hh * .32)]
            P = h.T(up + lo, True)
            pr = Hh * .55 * e.get("pupil", .5) + .006
            py = Y + Hh * (.12 if e.get("gaze_down") else 0)
            pup = h.T(ellipse(X + look * W * .28, py, pr, pr, 10), True)
            out.append(fill(P, LAV, h.seed(26), .2) + clip(P, fill(pup, INK, h.seed(27), .3)))
            out.append(ink(h.T(up + [(X + side * W * .62, Y + dr * Hh * 1.3)], True), h.w(5.6), INK, h.seed(28), taper=.22))
            out.append(ink(h.T(lo, True), h.w(1.8), FINE, h.seed(29), taper=.4))
            out.append(ink(h.T([(X - side * W * .4, top - Hh * .35), (X, top - Hh * .55), (X + side * W * .55, top - Hh * .2)], True), h.w(1.8), FINE, h.seed(30), taper=.5, op=.8))
    # bags (stacked) + crow's feet
    for k in range(c["bags"]):
        yy = Y + Hh * (.85 + .45 * k)
        out.append(ink(h.T([(X - side * W * .4, yy), (X + side * W * .05, yy + Hh * .35), (X + side * W * .55, yy + Hh * .05)], True),
                       h.w(1.9 - .3 * k), FINE, h.seed(31), taper=.5, op=.85))
    for k in range(2 if c["bags"] > 1 else 0):
        a = .35 * (k - .5)
        o = (X + side * W * .7, Y + Hh * .4)
        out.append(ink(h.T([o, (o[0] + side * .045 * math.cos(a), o[1] + .045 * math.sin(a))], True), h.w(1.6), FINE, h.seed(32), taper=.5))
    # brow
    bi, bo = e.get("brow", (0, 0))
    if e.get("smug") and side == 1: bi, bo = -.035, -.05
    by = Y - Hh * 1.45
    bp = [(X - side * W * .62, by + bi), (X + side * W * .05, by - .02 + (bi + bo) / 2), (X + side * W * .7, by + .01 + bo)]
    if c["brow"] == "bushy_light":
        P = np.array(bp); top = P + [0, -.035]; bot = P + [0, .012]
        blk = list(map(tuple, bot)) + list(map(tuple, top[::-1]))
        out.append(shape(h.T(blk, True), CREAM, h.seed(33), h.w(3), amp=.4))
        out.append(hairs(h.T(list(map(tuple, P + [0, -.02])), True), 10, 9 * h.k, -1, h.w(1.4), FINE, h.seed(34), .75, .6))
    else:
        out.append(ink(h.T(bp, True), h.w(8.5), INK, h.seed(35), taper=.45, press=.25))
    return "".join(out)

def _curve_y(curve, x):
    C = np.array(curve); i = np.argsort(C[:, 0])
    return np.interp(x, C[i, 0], C[i, 1])

def mouth(h, c, e):
    out = []
    my = .245; t = e.get("mouth", "closed"); cd = e.get("cd", 0)
    mw = {"closed": .1, "frown": .095, "grin": .15, "open": .12, "grit": .12, "grimace": .16}[t]
    if t in ("closed", "frown"):
        ln = [(-mw, my + cd), (-mw * .45, my + .004), (0, my), (mw * .45, my + .004), (mw, my + cd)]
        out.append(ink(h.T(ln, True), h.w(3.6), INK, h.seed(40), taper=.3))
        out.append(ink(h.T([(-mw * .35, my + .038), (0, my + .048), (mw * .35, my + .038)], True), h.w(1.8), FINE, h.seed(41), taper=.5, op=.8))
        for s in (-1, 1):
            out.append(ink(h.T([(s * mw * 1.05, my + cd - .012), (s * mw * 1.12, my + cd + .008)], True), h.w(1.8), FINE, h.seed(42), taper=.5))
        return "".join(out)
    if t == "grin":
        up = [(-mw, my + cd), (-mw * .55, my - .008), (0, my - .004), (mw * .55, my - .008), (mw, my + cd)]
        lo = [(mw * .6, my + .055), (0, my + .075), (-mw * .6, my + .055)]
    elif t == "open":
        up = [(-mw, my + .01), (-mw * .55, my - .012), (0, my - .008), (mw * .55, my - .012), (mw, my + .01)]
        lo = [(mw * .7, my + .1), (0, my + .13), (-mw * .7, my + .1)]
    elif t == "grit":
        up = [(-mw, my + .02), (-mw * .5, my - .01), (0, my - .012), (mw * .5, my - .01), (mw, my + .02)]
        lo = [(mw * .6, my + .07), (0, my + .066), (-mw * .6, my + .07)]
    else:  # grimace
        up = [(-mw, my + .03), (-mw * .5, my - .005), (0, my - .008), (mw * .5, my - .005), (mw, my + .03)]
        lo = [(mw * .6, my + .06), (0, my + .055), (-mw * .6, my + .06)]
    Pin = h.T(up + lo, True)
    inside = fill(Pin, MOUTH, h.seed(43), .2)
    upc = catmull(up); loc = catmull([up[-1]] + lo + [up[0]])
    xs = np.linspace(-mw, mw, 40)
    yu = _curve_y(upc, xs)
    gum = .018 if t == "grin" else (.0 if t != "grit" else .006)
    th = .028
    # gums
    if gum:
        g = list(zip(xs, yu - .01)) + list(zip(xs[::-1], yu[::-1] + gum))
        inside += fill(h.T(g, True), GUM, h.seed(44), .2)
    # upper teeth row
    ut = list(zip(xs, yu + gum - .002)) + list(zip(xs[::-1], yu[::-1] + gum + th))
    inside += fill(h.T(ut, True), CREAM, h.seed(45), .2)
    for i in range(-3, 4):
        x = i * mw * .27
        y0 = _curve_y(upc, x) + gum
        inside += ink(h.T([(x, y0), (x, y0 + th * .9)], True), h.w(1.5), FINE, h.seed(46), taper=.3)
    # lower teeth row + tongue
    loP = np.array([up[-1]] + lo + [up[0]])
    yl = _curve_y(catmull(loP), xs)
    if t in ("open", "grin"):
        tg = h.T(ellipse(0, my + (.11 if t == "open" else .06), mw * .55, .035, 14), True)
        inside += fill(tg, TONGUE, h.seed(47), .4) + ink(h.T([(-mw * .1, my + (.1 if t == 'open' else .05)), (0, my + (.115 if t == 'open' else .062))], True), h.w(1.5), FINE, h.seed(48))
    lt_h = (.014 if t == "open" else .02) if t not in ("grit", "grimace") else th
    if t == "grit" or t == "grimace":
        yl_top = yu + gum + th + .006
        lt = list(zip(xs, yl_top)) + list(zip(xs[::-1], yl_top[::-1] + lt_h))
    else:
        lt = list(zip(xs * .8, yl - lt_h - .004 + (abs(xs) / mw) ** 2 * .01)) + list(zip(xs[::-1] * .8, yl[::-1] + .01))
    inside += fill(h.T(lt, True), CREAM_D if t == "open" else CREAM, h.seed(49), .2)
    for i in range(-2, 3):
        x = i * mw * .25
        yy = (_curve_y(catmull(loP), x) - lt_h) if t not in ("grit", "grimace") else (_curve_y(upc, x) + gum + th + .006)
        inside += ink(h.T([(x, yy), (x, yy + lt_h)], True), h.w(1.4), FINE, h.seed(50), taper=.3)
    out.append(clip(Pin, inside))
    out.append(ink(h.T(up, True), h.w(3.8), INK, h.seed(51), taper=.25))
    out.append(ink(h.T([up[-1]] + lo + [up[0]], True), h.w(3.2), INK, h.seed(52), taper=.25))
    lb = [(mw * .4, lo[1][1] + .035), (0, lo[1][1] + .045), (-mw * .4, lo[1][1] + .035)]
    out.append(ink(h.T(lb, True), h.w(1.8), FINE, h.seed(53), taper=.5, op=.8))
    for s in (-1, 1):  # corner tucks
        cx_ = s * mw; cy_ = up[0][1]
        out.append(ink(h.T([(cx_ + s * .005, cy_ - .02), (cx_ + s * .022, cy_ + .002), (cx_ + s * .01, cy_ + .022)], True), h.w(1.8), FINE, h.seed(54), taper=.5))
    return "".join(out)

def nose(h, c, e):
    out = []; r = c["nose"]; ny = .11; fl = e.get("flare", 1.0)
    for s in (-1, 1):
        wing = h.T(ellipse(s * r * .95 * fl, ny + r * .25, r * .5 * fl, r * .42, 12), True)
        out.append(shape(wing, SKIN, h.seed(60), h.w(3)))
    bulb = h.T(ellipse(0, ny, r * 1.02, r * .86, 16), True)
    out.append(fill(bulb, SKIN_D, h.seed(61), .5))
    out.append(clip(bulb, fill(h.T(ellipse(-r * .18, ny - r * .14, r * .92, r * .76, 14), True), SKIN, h.seed(62), .5)
                    + fill(h.T(ellipse(-r * .35, ny - r * .4, r * .25, r * .16, 8), True), SKIN_L, h.seed(63), .3)
                    + dots(*h.T([(-r, ny - r)], True)[0], *h.T([(r, ny + r)], True)[0], int(14 * h.k), .6 * h.k, 1.3 * h.k, FINE, h.seed(64), .4)))
    out.append(ink(h.T(arc(0, ny, r * 1.02, r * .86, -.2, math.pi + .25, 12), True), h.w(3.8), INK, h.seed(65), taper=.25))
    for s in (-1, 1):
        out.append(fill(h.T(ellipse(s * r * .5 * fl, ny + r * .72, r * .2 * fl, r * .12 * fl, 8, s * .4), True), INK, h.seed(66), .2))
    out.append(ink(h.T([(-.03, -.06), (-.02, ny - r * .6)], True), h.w(1.8), FINE, h.seed(67), taper=.5, op=.8))
    return "".join(out)

def beard_behind(h, c, e):
    out = []; b = c["beard"]; cw = c["cw"]
    if b == "big_light":
        n = 21; bot = []
        for i in range(n):
            a = math.pi * (i / (n - 1))
            rr = 1.0 if i % 2 == 0 else .86
            bot.append((cw * 1.04 * math.cos(a) * (1 if i % 2 == 0 else .93), .22 + .62 * math.sin(a) * rr))
        top = [(-cw * 1.02, .05), (-cw * .75, .17), (-.22, .2), (-.13, .31), (0, .34), (.13, .31), (.22, .2), (cw * .75, .17), (cw * 1.02, .05)]
        shp = [(cw * 1.05, .14)] + bot[1:-1] + [(-cw * 1.05, .14)] + top
        P = h.T(shp, True)
        out.append(fill(P, CREAM_D, h.seed(70), .5))
        lit = h.T([(x - .09, y - .07) for x, y in shp], True)
        strokes = ""
        rg = R(h.seed(71))
        for k in range(46):
            a = rg.uniform(.15, math.pi - .15); r0 = rg.uniform(.3, .85)
            x0, y0 = cw * r0 * math.cos(a), .22 + .5 * r0 * math.sin(a)
            dx, dy = math.cos(a) * .07, math.sin(a) * .1 + .03
            strokes += ink(h.T([(x0, y0), (x0 + dx * .5, y0 + dy * .55), (x0 + dx, y0 + dy)], True), h.w(1.5), FINE, h.seed(72) + k, taper=.5, op=.55)
        out.append(clip(P, fill(lit, CREAM, h.seed(73), .5) + strokes))
        out.append(ink(P[::2], h.w(3.8), INK, h.seed(74), taper=.03, closed=True, jit=.3))
    elif b == "sideburns_dark":
        for s in (-1, 1):
            sb = [(s * c["tw"] * .98, -.12), (s * cw * 1.02, .1), (s * cw * 1.06, .3), (s * cw * .9, .42), (s * cw * .62, .38),
                  (s * cw * .58, .3), (s * cw * .72, .2), (s * cw * .8, .02), (s * c["tw"] * .86, -.1)]
            out.append(shape(h.T(sb), INK, h.seed(74), h.w(2), amp=1.4))
            out.append(hairs(h.T([(s * cw * 1.0, .1), (s * cw * 1.04, .3), (s * cw * .85, .42)]), 9, 9 * h.k, s, h.w(2.2), INK, h.seed(75), 1, .4))
    return "".join(out)

def beard_front(h, c, e):
    out = []; b = c["beard"]
    if b == "big_light":
        for s in (-1, 1):
            m = [(0, .17), (s * .1, .165), (s * .2, .2), (s * .27, .27), (s * .24, .25), (s * .25, .3), (s * .18, .24), (s * .1, .225), (0, .21)]
            out.append(shape(h.T(m, True), CREAM, h.seed(76), h.w(3.4), amp=.4))
            out.append(ink(h.T([(s * .05, .19), (s * .15, .205), (s * .21, .24)], True), h.w(1.4), FINE, h.seed(77), taper=.5, op=.7))
    elif b == "mustache_dark":
        for s in (-1, 1):
            m = [(0, .175), (s * .09, .17), (s * .2, .2), (s * .28, .16), (s * .31, .11), (s * .29, .17), (s * .22, .24), (s * .1, .225), (0, .215)]
            out.append(shape(h.T(m, True), INK, h.seed(78), h.w(2), amp=.6))
            out.append(hairs(h.T([(s * .1, .222), (s * .2, .235)], True), 5, 6 * h.k, 1, h.w(1.8), INK, h.seed(79), 1, .3))
    elif b == "goatee_dark":
        g = [(-.07, .34), (0, .33), (.07, .34), (.05, .44), (.01, .6), (-.015, .48), (-.05, .43)]
        out.append(shape(h.T(g, True), INK, h.seed(80), h.w(2), amp=.8))
        for s in (-1, 1):
            out.append(ink(h.T([(s * .02, .195), (s * .09, .2), (s * .15, .23)], True), h.w(4.5), INK, h.seed(81), taper=.5))
    return "".join(out)

def features(h, c, e):
    out = [beard_behind(h, c, e)]
    # nasolabial folds
    r = c["nose"]
    for s in (-1, 1):
        out.append(ink(h.T([(s * r * 1.5, .1), (s * .17, .2), (s * .19, .3)], True), h.w(2.4), FINE, h.seed(90), taper=.55, op=.9))
    out.append(eye(h, c, e, -1)); out.append(eye(h, c, e, 1))
    out.append(mouth(h, c, e))
    out.append(beard_front(h, c, e))
    out.append(nose(h, c, e))
    if c.get("monocle"):
        X = .125 * c["es"]
        ring = h.T(ellipse(X, -.005, .075, .078, 16), True)
        out.append(fill(ring, LAV, h.seed(91), .2, op=.35))
        out.append(ink(ring, h.w(4.2), AMBER_D, h.seed(92), taper=.02, closed=True))
        out.append(ink(h.T(ellipse(X, -.005, .066, .069, 16), True), h.w(1.6), AMBER_L, h.seed(93), taper=.02, closed=True))
        out.append(ink(h.T([(X + .055, .05), (X + .1, .2), (X + .16, .38)], True), h.w(1.6), AMBER_D, h.seed(94), taper=.1))
        out.append(fill(h.T(ellipse(X - .03, -.035, .012, .007, 6, -.6), True), "#ffffff", h.seed(95), 0))
    return "".join(out)

def hat(h, c):
    out = []; tw = c["tw"]; hh = c["hh"]
    if c["hat"] == "goggles":
        band = [(-tw * 1.0, -.27), (0, -.33), (tw * 1.0, -.27), (tw * 1.0, -.21), (0, -.27), (-tw * 1.0, -.21)]
        out.append(shape(h.T(band), COB, h.seed(100), h.w(3.2)))
        out.append(dash_rows(*h.T([(-tw, -.3)])[0], *h.T([(tw, -.23)])[0], 6 * h.k, 5 * h.k, 0, h.w(1.2), COB_D, h.seed(101), .8))
        for s in (-1, 1):
            X = s * .13
            rim = h.T(ellipse(X, -.31, .1, .088, 18), False)
            out.append(shape(rim, AMBER, h.seed(102), h.w(4)))
            out.append(fill(h.T(ellipse(X + .05, -.28, .07, .06, 12)), AMBER_D, h.seed(103), .3, op=.7))
            gl = h.T(ellipse(X, -.31, .068, .058, 16))
            out.append(shape(gl, LAV, h.seed(104), h.w(3)))
            out.append(fill(h.T(ellipse(X + .02, -.295, .05, .04, 12)), COB_L, h.seed(105), .3, op=.45))
            out.append(fill(h.T(ellipse(X - .028, -.335, .016, .009, 8, -.5)), "#ffffff", h.seed(106), 0))
            for k in range(6):
                a = k * math.pi / 3 + .3
                out.append(f'<circle cx="{h.T([(X + .084 * math.cos(a), -.31 + .074 * math.sin(a))])[0][0]:.1f}" cy="{h.T([(X + .084 * math.cos(a), -.31 + .074 * math.sin(a))])[0][1]:.1f}" r="{1.6*h.k:.1f}" fill="{INK}"/>')
    elif c["hat"] == "top":
        brim = h.T(ellipse(0, -.4, tw * 1.55, .06, 20))
        crown = h.T([(-tw * 1.0, -.42), (-tw * 1.05, -.95), (0, -.97), (tw * 1.05, -.95), (tw * 1.0, -.42), (0, -.4)])
        out.append(shape(brim, INK, h.seed(110), h.w(2.5)))
        out.append(fill(crown, "#241a2e", h.seed(111), .5))
        out.append(clip(crown, fill(h.T([(-tw * .5, -1), (-tw * .25, -1), (-tw * .45, -.4), (-tw * .7, -.4)]), COB_D, h.seed(112), .3)
                        + fill(h.T([(-tw * 1.1, -.55), (tw * 1.1, -.55), (tw * 1.1, -.46), (-tw * 1.1, -.46)]), BRICK, h.seed(113), .3)))
        out.append(ink(densify(crown), h.w(3.8), INK, h.seed(114), taper=.03, closed=True))
    elif c["hat"] == "cap":
        capp = [(-tw * 1.05, -.22), (-tw * 1.0, -.45), (-tw * .3, -.58), (tw * .6, -.55), (tw * 1.05, -.38), (tw * 1.45, -.27), (tw * 1.0, -.2), (0, -.25)]
        out.append(shape(h.T(capp), c.get("cap", COB), h.seed(125), h.w(3.6)))
        out.append(ink(h.T([(-tw * .6, -.5), (0, -.36), (tw * .9, -.3)]), h.w(1.8), FINE, h.seed(126), taper=.5))
        out.append(dash_rows(*h.T([(-tw * .9, -.5)])[0], *h.T([(tw * .8, -.3)])[0], 9 * h.k, 5 * h.k, .2, h.w(1.2), INK, h.seed(127), .5))
    elif c["hat"] == "bowler":
        dome = h.T([(-tw * 1.0, -.33), (-tw * .95, -.6), (-tw * .5, -.78), (0, -.8), (tw * .5, -.78), (tw * .95, -.6), (tw * 1.0, -.33)])
        brim = h.T([(-tw * 1.35, -.3), (-tw * 1.2, -.38), (0, -.4), (tw * 1.2, -.38), (tw * 1.35, -.3), (tw * 1.1, -.27), (0, -.29), (-tw * 1.1, -.27)])
        out.append(fill(dome, BRICK_D, h.seed(120), .5))
        out.append(clip(dome, fill(h.T(ellipse(-tw * .35, -.66, tw * .22, .07, 10, -.4)), BRICK, h.seed(121), .3)
                        + fill(h.T([(-tw * 1.1, -.42), (tw * 1.1, -.42), (tw * 1.1, -.34), (-tw * 1.1, -.34)]), INK, h.seed(122), .2)))
        out.append(ink(dome, h.w(3.8), INK, h.seed(123), taper=.05))
        out.append(shape(brim, BRICK_D, h.seed(124), h.w(3.6)))
    return "".join(out)
