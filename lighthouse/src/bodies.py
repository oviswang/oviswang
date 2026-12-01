"""Cut-out bodies, arms and hands. Units: S = head height in px."""
import numpy as np, math
from ink import *
from pal import *
from heads import head

HAND_DARK = "#8f4036"

def _rot(pts, x, y, a, s):
    P = np.array(pts, float) * s
    c, sn = math.cos(a), math.sin(a)
    return np.stack([x + c * P[:, 0] - sn * P[:, 1], y + sn * P[:, 0] + c * P[:, 1]], 1)

def hand(x, y, size, ang, pose="open", lit=True, ring=False, seed=0, flip=1, lw=1.0):
    """Wrist at (x,y), fingers along angle `ang`. Padded fingers, knuckles, creases, short dark nails."""
    base, shd = (SKIN, SKIN_D) if lit else (SKIN_D, HAND_DARK)
    T = lambda p: _rot([(px, py * flip) for px, py in p], x, y, ang, size)
    out = []
    W = 3.4 * lw; F = 1.6 * lw
    def finger(x0, y0, L, wd, a, bend=0.0, k=0):
        # segmented sausage
        pts = [(x0, y0)]; cx, cy, ca = x0, y0, a
        for j in range(3):
            ca += bend; cx += L / 3 * math.cos(ca); cy += L / 3 * math.sin(ca); pts.append((cx, cy))
        P = T(pts)
        tb = tube(P, [wd * size * 1.05, wd * size, wd * size * .95, wd * size * .85], seed + k)
        s = shape(tb, base, seed + k * 7, W, amp=.4)
        # creases between pads
        for j in (1, 2):
            p = np.array(pts[j]); d = np.array(pts[j + 1]) - np.array(pts[j - 1]); d /= np.linalg.norm(d) + 1e-9
            n = np.array([-d[1], d[0]]) * wd * .38
            s += ink(T([tuple(p + n), tuple(p - n * .2)]), F, FINE, seed + k * 11 + j, taper=.5, op=.8)
        # nail
        tip = np.array(pts[-1]); d = tip - np.array(pts[-2]); d /= np.linalg.norm(d) + 1e-9
        nc = tip - d * wd * .28
        nail = T(ellipse(nc[0], nc[1], wd * .26, wd * .2, 10, math.atan2(d[1], d[0])))
        s += fill(nail, "#4a1f18", seed + k * 13, .2)
        return s
    if pose in ("open", "hold", "point", "spread"):
        spread = {"open": .1, "hold": .06, "point": .06, "spread": .2}[pose]
        bend = {"open": .05, "hold": .45, "point": .5, "spread": 0.0}[pose]
        palm = [(0, -.22), (.44, -.29), (.58, -.14), (.59, .14), (.47, .28), (0, .22)]
        out.append(shape(T(palm), base, seed, W, amp=.5))
        out.append(fill(T([(.1, .05), (.5, .1), (.46, .24), (.05, .19)]), shd, seed + 1, .3, op=.7))
        lens = [.3, .34, .32, .25]
        for i, (fy, L) in enumerate(zip([-.19, -.065, .065, .18], lens)):
            a = (i - 1.5) * spread
            b = bend if not (pose == "point" and i == 0) else 0.0
            out.append(finger(.5, fy, L, .155, a, b, i + 1))
            out.append(ink(T([(.46, fy - .05), (.52, fy), (.46, fy + .05)]), F, FINE, seed + 40 + i, taper=.5))  # knuckle bump
        out.append(finger(.2, -.22, .3, .17, -.9 - spread, .3, 9))   # thumb
        out.append(ink(T([(.12, -.05), (.28, .02), (.4, .0)]), F, FINE, seed + 50, taper=.5))  # palm crease
    elif pose == "fist":
        fist = [(0, -.22), (.38, -.3), (.6, -.24), (.66, 0), (.6, .24), (.38, .3), (0, .22)]
        out.append(shape(T(fist), base, seed, W, amp=.5))
        out.append(fill(T([(.1, .08), (.6, .1), (.58, .26), (.1, .2)]), shd, seed + 1, .3, op=.7))
        for i, fy in enumerate([-.21, -.07, .07, .21]):
            bump = T(ellipse(.6, fy, .1, .075, 10))
            out.append(shape(bump, base, seed + 60 + i, W * .8, amp=.3))
            out.append(fill(T(ellipse(.64, fy + .01, .035, .03, 8)), "#4a1f18", seed + 70 + i, .1))
        out.append(ink(T([(.3, -.3), (.42, -.12), (.62, -.08)]), W, INK, seed + 80, taper=.3))  # thumb over
        out.append(ink(T([(.3, -.22), (.46, -.1)]), F, FINE, seed + 81, taper=.5))
    if ring:
        p = {"fist": (.4, .07), "open": (.62, .065), "hold": (.6, .07), "point": (.62, .065), "spread": (.6, .07)}[pose]
        out.append(shape(T(ellipse(p[0], p[1], .05, .09, 10)), AMBER, seed + 90, 2.2 * lw))
        out.append(fill(T(ellipse(p[0] - .01, p[1] - .04, .015, .012, 6)), "#ffffff", seed + 91, 0))
    return "".join(out)

def limb(pts, widths, col, seed, w=3.6, shade=None, cuff=None):
    tb = tube(pts, widths, seed)
    s = shape(tb, col, seed, w, amp=.6)
    if shade:
        P = np.array(pts, float)
        sh = tube([tuple(p + np.array([widths[0] * .22, widths[0] * .1])) for p in P], [w_ * .5 for w_ in widths], seed + 1)
        s = shape(tb, col, seed, 0, amp=.6) + clip(tb, fill(sh, shade, seed + 2, .4)) + ink(tb[::2], w, INK, seed + 3, taper=.03, closed=True)
    return s

# body specs in head units (S). origin: feet centre (x, y_ground)
BODY = {
    "ge":   dict(sh=1.30, bel=1.62, hip=1.4, th=1.45, leg=.55, coat=COB, coat_d=COB_D, arm=1.05, aw=.36, extra="apron", shoe=INK, pants=BRICK_D),
    "pang": dict(sh=1.15, bel=1.95, hip=1.5, th=1.35, leg=.42, coat=COB, coat_d=COB_D, arm=.9, aw=.34, extra="plaid", shoe=INK, pants=COB_D),
    "shou": dict(sh=.82, bel=.72, hip=.76, th=1.85, leg=1.2, coat=COB_D, coat_d="#122251", arm=1.3, aw=.2, extra="pinstripe", shoe=INK, pants="#241a2e"),
    "ai":   dict(sh=1.05, bel=1.25, hip=1.15, th=.95, leg=.34, coat=BRICK, coat_d=BRICK_D, arm=.75, aw=.3, extra="floral", shoe=INK, pants=COB_D),
    "xin":  dict(sh=.9, bel=.85, hip=.85, th=1.25, leg=.95, coat=CREAM, coat_d=CREAM_D, arm=1.1, aw=.22, extra="vest", shoe=INK, pants=COB_D),
    "worker": dict(sh=1.0, bel=1.05, hip=1.0, th=1.2, leg=.7, coat=COB_L, coat_d=COB, arm=1.0, aw=.26, extra="apron", shoe=INK, pants=BRICK_D),
}

def figure(cname, x, yg, S, expr="neutral", armL=(.4, .2), armR=(-.4, -.2), handL="open", handR="open",
           tilt=0.0, turn=0.0, look=None, lean=0.0, breathe=0.0, seed=0, ring=False, head_fn=None, props="", head_name=None, coat=None):
    """armX = (upper angle offset from hanging, forearm offset) in radians; positive swings forward/outward."""
    b = dict(BODY[cname]); sd = seed + sum(map(ord, cname)) * 7
    if coat: b["coat"], b["coat_d"] = coat
    lw = float(np.clip(S / 300, .55, 1.8) ** .55)
    out = []
    legL = b["leg"] * S; th = b["th"] * S * (1 + .015 * breathe)
    hipY = yg - legL; topY = hipY - th
    # legs + shoes
    for s in (-1, 1):
        lx = x + s * b["hip"] * S * .22
        out.append(limb([(lx, hipY - 10), (lx + s * 3, yg - S * .14)], [b["hip"] * S * .34, b["hip"] * S * .3], b["pants"], sd + 10 + s, 3.6 * lw, shade="#3e160e" if b["pants"] == BRICK_D else "#122251"))
        out.append(shape(ellipse(lx + s * S * .06, yg - 8, b["hip"] * S * .23, S * .07, 14), b["shoe"], sd + 12 + s, 3 * lw))
        out.append(fill(ellipse(lx + s * S * .06 - S * .05, yg - 13, S * .05, S * .015, 8), COB_L, sd + 14 + s, .2, op=.6))
    # torso (lean rotates about hips)
    cx = x + lean * th * .3
    shw, bw, hw = b["sh"] * S / 2, b["bel"] * S / 2, b["hip"] * S / 2
    tor = [(cx - shw * .9, topY + S * .05), (cx, topY - S * .02), (cx + shw * .9, topY + S * .05), (cx + shw, topY + S * .2),
           (x + bw, hipY - th * .4), (x + hw * 1.02, hipY - th * .08), (x + hw * .7, hipY + S * .05), (x, hipY + S * .08),
           (x - hw * .7, hipY + S * .05), (x - hw * 1.02, hipY - th * .08), (x - bw, hipY - th * .4), (cx - shw, topY + S * .2)]
    tor_s = shape(tor, b["coat"], sd + 20, 0)
    deco = fill([(px + S * .14, py + S * .06) for px, py in tor], b["coat"], sd + 21, 1)  # placeholder overwritten below
    deco = fill(tor, b["coat_d"], sd + 22, 1) + fill([(px - S * .12, py - S * .04) for px, py in tor], b["coat"], sd + 23, 1)
    ex = b["extra"]
    if ex == "apron":
        ap = [(x - bw * .62, topY + th * .32), (x + bw * .62, topY + th * .32), (x + hw * .8, hipY + S * .12), (x - hw * .8, hipY + S * .12)]
        deco += shape(ap, CREAM, sd + 24, 3 * lw) + dots(x - bw * .6, topY + th * .35, x + bw * .6, hipY, 16, 2 * lw, 4.5 * lw, BRICK_D, sd + 25, .55)
        deco += fill([(x + bw * .2, topY + th * .32), (x + bw * .62, topY + th * .32), (x + hw * .8, hipY + S * .12), (x + hw * .2, hipY + S * .12)], CREAM_D, sd + 26, .3, op=.8)
        deco += dash_rows(x - bw * .58, topY + th * .34, x + bw * .58, topY + th * .37, 6, 7 * lw, 0, 1.4 * lw, FINE, sd + 27, .8)
        pocket = [(x - bw * .3, hipY - th * .3), (x + bw * .05, hipY - th * .3), (x + bw * .05, hipY - th * .12), (x - bw * .3, hipY - th * .12)]
        deco += shape(pocket, CREAM, sd + 28, 2.4 * lw) + ink([(x - bw * .22, hipY - th * .33), (x - bw * .2, hipY - th * .45)], 3 * lw, INK, sd + 29)
    elif ex == "plaid":
        vest = [(x - bw * .55, topY + S * .08), (x + bw * .55, topY + S * .08), (x + bw * .9, hipY - th * .3), (x + hw * .5, hipY), (x - hw * .5, hipY), (x - bw * .9, hipY - th * .3)]
        deco += clip(vest, fill(vest, BRICK, sd + 30, 0) + plaid(x - bw, topY, x + bw, hipY, 26 * lw, BRICK_D, AMBER, sd + 31, .5))
        deco += ink(vest, 3.4 * lw, INK, sd + 32, taper=.03, closed=True)
        for i in range(4):
            deco += shape(ellipse(x, topY + th * (.25 + .17 * i), 6 * lw, 6 * lw, 8), AMBER, sd + 33 + i, 2 * lw)
        deco += ink([(x, topY + th * .45), (x + bw * .35, topY + th * .62), (x + bw * .55, topY + th * .5)], 3 * lw, AMBER, sd + 38, taper=.05)
    elif ex == "pinstripe":
        deco += clip(tor, "".join(dash_rows(x - bw - 20, topY, x + bw + 20, hipY + 20, 9e9, 1, 0, 1, FINE, 0) for _ in []) +
                     "".join(dashes(x + k * S * .1 - 2, topY, x + k * S * .1 + 2, hipY, 14, S * .05, math.pi / 2, 1.3 * lw, COB_L, sd + 40 + k, .6, .05) for k in range(-5, 6)))
        cr = [(x - S * .12, topY + S * .02), (x + S * .12, topY + S * .02), (x + S * .06, topY + S * .3), (x, topY + S * .36), (x - S * .06, topY + S * .3)]
        deco += shape(cr, CREAM, sd + 41, 3 * lw) + floral(x - S * .1, topY + S * .05, x + S * .1, topY + S * .3, S * .07, CREAM_D, BRICK, sd + 42, S * .015)
    elif ex == "floral":
        vest = [(x - bw * .5, topY + S * .1), (x + bw * .5, topY + S * .1), (x + bw * .8, hipY - th * .2), (x, hipY + S * .02), (x - bw * .8, hipY - th * .2)]
        deco += clip(vest, fill(vest, CREAM, sd + 44, 0) + floral(x - bw, topY, x + bw, hipY, 30 * lw, AMBER, BRICK, sd + 45, 6 * lw))
        deco += ink(vest, 3.2 * lw, INK, sd + 46, taper=.03, closed=True)
    elif ex == "vest":
        vest = [(x - bw * .95, topY + S * .25), (x - bw * .3, topY + S * .1), (x, topY + th * .55), (x + bw * .3, topY + S * .1), (x + bw * .95, topY + S * .25), (x + hw, hipY), (x - hw, hipY)]
        deco += shape(vest, COB, sd + 47, 3.2 * lw) + dash_rows(x - bw, topY + S * .3, x + bw, hipY, 12 * lw, 6 * lw, .8, 1.2 * lw, COB_D, sd + 48, .7)
        deco += shape([(x - S * .05, topY + S * .05), (x + S * .05, topY + S * .05), (x + S * .03, topY + th * .5), (x, topY + th * .56), (x - S * .03, topY + th * .5)], BRICK, sd + 49, 2.4 * lw)
    out.append(clip(tor, deco))
    out.append(ink(wob(tor, sd + 50, .6)[::3], 4 * lw, INK, sd + 51, taper=.03, closed=True))
    # collar / neck
    out.append(shape(ellipse(cx, topY + S * .03, shw * .55, S * .09, 14), b["coat_d"], sd + 52, 3.4 * lw))
    # arms
    def arm(s, a_up, a_fore, hp):
        shx, shy = cx + s * shw * .92, topY + S * .16
        Lu = b["arm"] * S * .52; Lf = b["arm"] * S * .48
        a1 = math.pi / 2 - s * a_up            # hanging = pi/2 (down)
        ex_, ey_ = shx + Lu * math.cos(a1), shy + Lu * math.sin(a1)
        a2 = a1 - s * a_fore
        wx, wy = ex_ + Lf * math.cos(a2), ey_ + Lf * math.sin(a2)
        aw = b["aw"] * S
        s_ = limb([(shx, shy), (ex_, ey_), (wx, wy)], [aw, aw * .9, aw * .78], b["coat"], sd + 60 + s, 3.8 * lw, shade=b["coat_d"])
        if cname == "ge":  # rolled sleeve + bare forearm
            s_ = limb([(shx, shy), (ex_, ey_)], [aw, aw * .95], b["coat"], sd + 61 + s, 3.8 * lw, shade=b["coat_d"])
            s_ += limb([(ex_, ey_), (wx, wy)], [aw * .8, aw * .66], SKIN, sd + 62 + s, 3.6 * lw, shade=SKIN_D)
            s_ += hairs([(ex_, ey_), ((ex_ + wx) / 2, (ey_ + wy) / 2)], 8, S * .03, 1, 1.4 * lw, FINE, sd + 63 + s, .7)
            s_ += shape(ellipse(ex_, ey_, aw * .56, aw * .2, 12, a2 + math.pi / 2), COB_L, sd + 64 + s, 3 * lw)
        else:
            s_ += shape(ellipse(wx, wy, aw * .45, aw * .22, 10, a2 + math.pi / 2), CREAM, sd + 65 + s, 2.6 * lw)
        s_ += hand(wx, wy, S * .3 * (1.15 if cname in ("ge", "pang") else .95), a2, hp, lit=(s < 0), ring=ring and s > 0, seed=sd + 70 + s * 5, flip=-s, lw=lw)
        return s_, (wx, wy, a2)
    aL, pL = arm(-1, *armL[:2], handL)
    aR, pR = arm(1, *armR[:2], handR)
    # head
    hy = topY - S * .42
    hd = (head_fn or head)(head_name or (cname if cname != "worker" else "w1"), expr, cx + lean * S * .3, hy, S, tilt=tilt, turn=turn, look=look)
    out = out[:]
    return "".join(out) + aL + props + hd + aR, dict(handL=pL, handR=pR, head=(cx + lean * S * .3, hy), top=topY)
