"""Articulated cut-out rig: parts rendered once at 2x on transparent layers with pivots, posed per frame by affine."""
import numpy as np, math, os, hashlib, io, subprocess
from PIL import Image
from ink import *
from pal import *
import ink as _ink
from heads import head, CHARS
from bodies import BODY, hand, limb

CACHE = "/tmp/claude-0/-home-user-oviswang/d728df5a-749e-554e-a8bc-78e02ac43a61/scratchpad/partcache"
os.makedirs(CACHE, exist_ok=True)
_mem = {}
SS = 2.0   # supersample factor for parts

def svg_to_rgba(svg_body, x0, y0, x1, y1, scale=SS):
    w, h = int((x1 - x0) * scale) + 2, int((y1 - y0) * scale) + 2
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x0} {y0} {x1-x0} {y1-y0}">{svg_body}</svg>')
    p = subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h)], input=svg.encode(), capture_output=True, check=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGBA")

def part(key, fn, box, scale=SS):
    """Return (premultiplied RGBa image, pivot_px, scale). fn() -> svg in local coords where pivot = (0,0)."""
    if key in _mem: return _mem[key]
    hk = hashlib.md5(key.encode()).hexdigest()
    fp = f"{CACHE}/{hk}.png"
    if os.path.exists(fp):
        im = Image.open(fp)
    else:
        _ink._uid[0] = 0
        im = svg_to_rgba(fn(), *box, scale=scale); im.save(fp)
    r = (im.convert("RGBa"), (-box[0] * scale, -box[1] * scale), scale)
    _mem[key] = r
    return r

# ------------------------------------------------------------------ matrices
def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])
def Sc(s, sy=None): return np.array([[s, 0, 0], [0, s if sy is None else sy, 0], [0, 0, 1.]])
def Rot(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])

def paste(dst, src_part, M, op=1.0, resample=Image.BICUBIC):
    """Composite part with matrix M (local units -> dst px). dst is RGBa (premultiplied)."""
    im, (px, py), sc = src_part
    M = M @ Sc(1 / sc) @ T(-px, -py)       # src pixel -> dst px
    w, h = im.size
    C = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1.]])
    x0, y0 = max(0, int(math.floor(C[0].min()))), max(0, int(math.floor(C[1].min())))
    x1, y1 = min(dst.size[0], int(math.ceil(C[0].max())) + 1), min(dst.size[1], int(math.ceil(C[1].max())) + 1)
    if x1 <= x0 or y1 <= y0: return
    A = np.linalg.inv(M) @ T(x0, y0)
    patch = im.transform((x1 - x0, y1 - y0), Image.AFFINE, tuple(A[:2].flatten()), resample=resample)
    if op < 1:
        a = np.asarray(patch).astype(np.float32) * op
        patch = Image.fromarray(a.astype(np.uint8), "RGBa")
    base = dst.crop((x0, y0, x1, y1))
    dst.paste(_over(base, patch), (x0, y0))

def _over(base, top):
    b = np.asarray(base).astype(np.float32); t = np.asarray(top).astype(np.float32)
    a = t[..., 3:4] / 255.0
    o = t + b * (1 - a)
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8), "RGBa")

# ------------------------------------------------------------------ character rig
def bucket(S):
    for b in (110, 170, 260, 400, 600, 900):
        if S <= b * 1.2: return b
    return 900

class Rig:
    """Geometry in reference units where S = head height (px at 1x). Origin = hip centre."""
    def __init__(self, cname, S, head_name=None, coat=None):
        self.c = cname; self.S = S; self.hn = head_name or (cname if cname != "worker" else "w1")
        b = dict(BODY[cname])
        if coat: b["coat"], b["coat_d"] = coat
        self.b = b; self.coat_key = "" if not coat else "_".join(coat)
        self.legL = b["leg"] * S; self.th = b["th"] * S; self.topY = -self.th
        self.shw = b["sh"] * S / 2; self.bw = b["bel"] * S / 2; self.hw = b["hip"] * S / 2
        self.Lu = b["arm"] * S * .52; self.Lf = b["arm"] * S * .48; self.aw = b["aw"] * S
        self.lw = float(np.clip(S / 300, .55, 1.8) ** .55)
        self.k = f"{cname}{self.hn}{self.coat_key}{S}"
    def shoulder(self, s): return (s * self.shw * .92, self.topY + self.S * .16)

    def legs(self):
        S, b, lw = self.S, self.b, self.lw
        def fn():
            o = ""
            for s in (-1, 1):
                lx = s * self.hw * .44
                o += limb([(lx, -10), (lx + s * 3, self.legL - S * .14)], [b["hip"] * S * .34, b["hip"] * S * .3], b["pants"], 10 + s, 3.6 * lw,
                          shade="#3e160e" if b["pants"] == BRICK_D else "#122251")
                o += shape(ellipse(lx + s * S * .06, self.legL - 8, b["hip"] * S * .23, S * .07, 14), b["shoe"], 12 + s, 3 * lw)
                o += fill(ellipse(lx + s * S * .06 - S * .05, self.legL - 13, S * .05, S * .015, 8), COB_L, 14 + s, .2, op=.6)
            return o
        return part(self.k + "legs", fn, (-self.hw * 1.3, -30, self.hw * 1.3, self.legL + S * .12))

    def torso(self):
        S, b, lw = self.S, self.b, self.lw
        x = 0; hipY = 0; topY = self.topY; th = self.th; shw, bw, hw = self.shw, self.bw, self.hw; cx = 0
        def fn():
            sd = 7
            tor = [(cx - shw * .9, topY + S * .05), (cx, topY - S * .02), (cx + shw * .9, topY + S * .05), (cx + shw, topY + S * .2),
                   (x + bw, hipY - th * .4), (x + hw * 1.02, hipY - th * .08), (x + hw * .7, hipY + S * .05), (x, hipY + S * .08),
                   (x - hw * .7, hipY + S * .05), (x - hw * 1.02, hipY - th * .08), (x - bw, hipY - th * .4), (cx - shw, topY + S * .2)]
            deco = fill(tor, b["coat_d"], sd + 22, 1) + fill([(px - S * .12, py - S * .04) for px, py in tor], b["coat"], sd + 23, 1)
            ex = b["extra"]
            if ex == "apron":
                ap = [(x - bw * .62, topY + th * .32), (x + bw * .62, topY + th * .32), (x + hw * .8, hipY + S * .12), (x - hw * .8, hipY + S * .12)]
                deco += shape(ap, CREAM, sd + 24, 3 * lw) + dots(x - bw * .6, topY + th * .35, x + bw * .6, hipY, 16, 2 * lw, 4.5 * lw, BRICK_D, sd + 25, .55)
                deco += fill([(x + bw * .2, topY + th * .32), (x + bw * .62, topY + th * .32), (x + hw * .8, hipY + S * .12), (x + hw * .2, hipY + S * .12)], CREAM_D, sd + 26, .3, op=.8)
                deco += dash_rows(x - bw * .58, topY + th * .34, x + bw * .58, topY + th * .37, 6, 7 * lw, 0, 1.4 * lw, FINE, sd + 27, .8)
                pocket = [(x - bw * .3, hipY - th * .3), (x + bw * .05, hipY - th * .3), (x + bw * .05, hipY - th * .12), (x - bw * .3, hipY - th * .12)]
                deco += shape(pocket, CREAM, sd + 28, 2.4 * lw)
            elif ex == "plaid":
                vest = [(x - bw * .55, topY + S * .08), (x + bw * .55, topY + S * .08), (x + bw * .9, hipY - th * .3), (x + hw * .5, hipY), (x - hw * .5, hipY), (x - bw * .9, hipY - th * .3)]
                deco += clip(vest, fill(vest, BRICK, sd + 30, 0) + plaid(x - bw, topY, x + bw, hipY, 26 * lw, BRICK_D, AMBER, sd + 31, .5))
                deco += ink(vest, 3.4 * lw, INK, sd + 32, taper=.03, closed=True)
                for i in range(4):
                    deco += shape(ellipse(x, topY + th * (.25 + .17 * i), 6 * lw, 6 * lw, 8), AMBER, sd + 33 + i, 2 * lw)
                deco += ink([(x, topY + th * .45), (x + bw * .35, topY + th * .62), (x + bw * .55, topY + th * .5)], 3 * lw, AMBER, sd + 38, taper=.05)
            elif ex == "pinstripe":
                deco += "".join(dashes(x + k * S * .1 - 2, topY, x + k * S * .1 + 2, hipY, 14, S * .05, math.pi / 2, 1.3 * lw, COB_L, sd + 40 + k, .6, .05) for k in range(-5, 6))
                cr = [(x - S * .12, topY + S * .02), (x + S * .12, topY + S * .02), (x + S * .06, topY + S * .3), (x, topY + S * .36), (x - S * .06, topY + S * .3)]
                deco += shape(cr, CREAM, sd + 41, 3 * lw)
            elif ex == "floral":
                vest = [(x - bw * .5, topY + S * .1), (x + bw * .5, topY + S * .1), (x + bw * .8, hipY - th * .2), (x, hipY + S * .02), (x - bw * .8, hipY - th * .2)]
                deco += clip(vest, fill(vest, CREAM, sd + 44, 0) + floral(x - bw, topY, x + bw, hipY, 30 * lw, AMBER, BRICK, sd + 45, 6 * lw))
                deco += ink(vest, 3.2 * lw, INK, sd + 46, taper=.03, closed=True)
            elif ex == "vest":
                vest = [(x - bw * .95, topY + S * .25), (x - bw * .3, topY + S * .1), (x, topY + th * .55), (x + bw * .3, topY + S * .1), (x + bw * .95, topY + S * .25), (x + hw, hipY), (x - hw, hipY)]
                deco += shape(vest, COB, sd + 47, 3.2 * lw) + dash_rows(x - bw, topY + S * .3, x + bw, hipY, 12 * lw, 6 * lw, .8, 1.2 * lw, COB_D, sd + 48, .7)
                deco += shape([(x - S * .05, topY + S * .05), (x + S * .05, topY + S * .05), (x + S * .03, topY + th * .5), (x, topY + th * .56), (x - S * .03, topY + th * .5)], BRICK, sd + 49, 2.4 * lw)
            o = clip(tor, deco) + ink(wob(tor, sd + 50, .6)[::3], 4 * lw, INK, sd + 51, taper=.03, closed=True)
            o += shape(ellipse(cx, topY + S * .03, shw * .55, S * .09, 14), b["coat_d"], sd + 52, 3.4 * lw)
            return o
        return part(self.k + "torso", fn, (-max(bw, shw) * 1.15, topY - S * .2, max(bw, shw) * 1.15, S * .25))

    def uarm(self, s):
        S, b, lw, aw = self.S, self.b, self.lw, self.aw
        def fn():
            o = limb([(0, 0), (0, self.Lu)], [aw, aw * .92], b["coat"], 60 + s, 3.8 * lw, shade=b["coat_d"])
            if self.c == "ge":
                o += shape(ellipse(0, self.Lu, aw * .56, aw * .2, 12), COB_L, 64 + s, 3 * lw)
            return o
        return part(self.k + f"ua{s}", fn, (-aw, -aw, aw, self.Lu + aw))

    def farm(self, s, hp):
        S, b, lw, aw = self.S, self.b, self.lw, self.aw
        hs = S * .3 * (1.15 if self.c in ("ge", "pang") else .95)
        def fn():
            if self.c == "ge":
                o = limb([(0, 0), (0, self.Lf)], [aw * .8, aw * .66], SKIN, 62 + s, 3.6 * lw, shade=SKIN_D)
                o += hairs([(0, 0), (0, self.Lf * .6)], 8, S * .03, s, 1.4 * lw, FINE, 63 + s, .7)
            else:
                o = limb([(0, 0), (0, self.Lf)], [aw * .92, aw * .78], b["coat"], 61 + s, 3.8 * lw, shade=b["coat_d"])
                o += shape(ellipse(0, self.Lf, aw * .45, aw * .22, 10), CREAM, 65 + s, 2.6 * lw)
            o += hand(0, self.Lf, hs, math.pi / 2, hp, lit=(s < 0), ring=(self.c == "pang" and s > 0), seed=70 + s * 5, flip=-s, lw=lw)
            return o
        r = aw + hs * 1.0
        return part(self.k + f"fa{s}{hp}", fn, (-r, -aw, r, self.Lf + hs * 1.05))

    def head(self, expr, look=0.0, turn=0.0):
        S = self.S
        key = self.k + f"h{expr}{look:.2f}{turn:.2f}"
        hn = self.hn
        top = 1.05 if CHARS[hn]["hat"] == "top" else .9
        key = key.replace("|", "_")
        return part(key, lambda: head(hn, expr, 0, 0, S, turn=turn, look=look), (-S * .85, -S * top, S * .85, S * .95))

# ------------------------------------------------------------------ props as parts
def prop_part(name, fn, box, scale=SS):
    return part("prop_" + name, fn, box, scale)

# ------------------------------------------------------------------ spring / tracks
def spring(keys, t, A=.2, period=.32, tau=.13):
    """keys: list of (t, value). Value jumps in one frame then springs with overshoot."""
    if not keys: return 0.0
    v = keys[0][1]
    if t < keys[0][0]: return v
    prev = v; kt = keys[0][0]
    for k_t, k_v in keys:
        if k_t <= t: prev, v, kt = v, k_v, k_t
        else: break
    dt = t - kt
    if isinstance(v, (int, float)) and isinstance(prev, (int, float)):
        return v + (v - prev) * A * math.sin(2 * math.pi * dt / period) * math.exp(-dt / tau)
    return v

def lin(keys, t, ease=True):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            if ease: u = u * u * (3 - 2 * u)
            if isinstance(v0, tuple): return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]

def step(keys, t):
    v = keys[0][1]
    for k_t, k_v in keys:
        if k_t <= t: v = k_v
    return v

class Actor:
    """Keyframed character. tracks: x,y (feet, world), S (head px), lean, tilt, aL,fL,aR,fR (arm angles),
    hL,hR (hand pose), expr, look, turn. Spring on numeric pose channels; lin for x/y/S if given as move."""
    def __init__(self, cname, S, x, y, head_name=None, coat=None, layer="mid", seed=0, **tracks):
        self.c = cname; self.S0 = S; self.hn = head_name; self.coat = coat; self.layer = layer; self.seed = seed
        self.tr = dict(x=[(0, x)], y=[(0, y)], lean=[(0, 0)], tilt=[(0, 0)], aL=[(0, .12)], fL=[(0, .25)], aR=[(0, .12)], fR=[(0, .25)],
                       hL=[(0, "open")], hR=[(0, "open")], expr=[(0, "neutral")], look=[(0, 0)], turn=[(0, 0)], bob=[(0, 0)], sc=[(0, 1.0)],
                       propL=[(0, None)], propR=[(0, None)], op=[(0, 1.0)], squash=[(0, 0)])
        self.tr.update(tracks)
        self.moves = {k: v for k, v in tracks.items() if k.endswith("_lin")}
    def get(self, k, t):
        if k + "_lin" in self.tr: return lin(self.tr[k + "_lin"], t)
        v = self.tr[k]
        if k in ("hL", "hR", "expr", "propL", "propR"): return step(v, t)
        return spring(v, t)

    def draw(self, dst, M_world, t, fps=30):
        S = self.S0 * self.get("sc", t)
        x, y = self.get("x", t), self.get("y", t)
        ref = bucket(S * abs(M_world[0, 0]))  # pixel-space head height bucket
        rig = Rig(self.c, ref, self.hn, self.coat)
        k = S / ref                           # world units per rig unit
        lean = self.get("lean", t); tilt = self.get("tilt", t)
        # auto life: breathing, blink, glance
        ph = self.seed * 1.7
        br = math.sin(t * 2 * math.pi / 3.2 + ph)
        expr = self.get("expr", t)
        suf = ""
        if "|" in expr: expr, suf = expr.split("|"); suf = "|" + suf
        if expr.startswith("talking"):   # mouth flaps
            base = expr.split(":")[1] if ":" in expr else "neutral"
            expr = "talk" if int(t * 8.5 + self.seed) % 2 == 0 else base
        r = R(self.seed * 13 + 5)
        blink_t = [r.uniform(.4, 2.2) + i * r.uniform(2.0, 3.4) for i in range(40)]
        if expr in ("neutral", "smug", "angry", "sad", "talk") and any(bt <= t < bt + .1 for bt in blink_t):
            expr = "blink"
        look = self.get("look", t)
        if expr in ("neutral", "angry", "sad", "talk"):
            g = int((t + ph) / .55)
            look = look + [0, .25, -.2, .1, -.3, .2][g % 6] * .6
        look = round(look * 4) / 4
        if expr == "smug":     # silent chuckle + chin up
            bob = 0
            tilt = tilt - .06 + .02 * math.sin(t * 22)
        expr = expr + suf
        turn = round(self.get("turn", t) * 4) / 4
        bob = self.get("bob", t) + (2.5 * math.sin(t * 22) if expr.startswith("smug") else 0)
        sq = self.get("squash", t)
        root = M_world @ T(x, y) @ Sc(k) @ T(0, -rig.legL + bob / k) @ Sc(1 + sq * .5, 1 - sq)
        op = self.get("op", t)
        paste(dst, rig.legs(), root, op)
        TT = root @ Rot(lean) @ Sc(1, 1 + .012 * br)
        def arm(s):
            a = self.get("aL" if s < 0 else "aR", t); f = self.get("fL" if s < 0 else "fR", t)
            hp = self.get("hL" if s < 0 else "hR", t)
            sx, sy = rig.shoulder(s)
            th1 = -s * a; th2 = th1 - s * f
            Mu = TT @ T(sx, sy + .006 * br * rig.S) @ Rot(th1)
            paste(dst, rig.uarm(s), Mu, op)
            Mf = Mu @ T(0, rig.Lu) @ Rot(th2 - th1)
            paste(dst, rig.farm(s, hp), Mf, op)
            pr = self.get("propL" if s < 0 else "propR", t)
            if pr is not None:
                pp, off = pr[0], pr[1]; rot = pr[2] if len(pr) > 2 else 0.0
                pp = pp(t) if callable(pp) else pp
                paste(dst, pp, Mf @ T(0, rig.Lf) @ Sc(rig.S / 300) @ T(*off) @ Rot(rot), op)
        arm(-1)
        paste(dst, rig.torso(), TT, op)
        Mh = TT @ T(0, rig.topY + .01 * br * rig.S) @ Rot(tilt) @ T(0, -.42 * rig.S)
        paste(dst, rig.head(expr, look, turn), Mh, op)
        arm(1)
        return Mh
