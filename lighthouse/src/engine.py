"""Shot description + per-frame renderer + film post-processing + subtitles."""
import numpy as np, math, io, subprocess, os, json
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from rig import paste, T, Sc, Rot, part, lin, spring, step
import ink as _ink
from ink import R

OW, OH, FPS = 1080, 1920, 30
WW, WH = 1300, 2300
PAR = dict(sky=.25, far=.55, mid=1.0, near=1.3)
TL = json.load(open(os.path.join(os.path.dirname(__file__), "../audio/timeline.json")))

class Prop:
    """Free sprite in world space: part + keyframed x,y,rot,scale,op."""
    def __init__(self, pp, layer="mid", **tracks):
        self.pp = pp; self.layer = layer
        self.tr = dict(x=[(0, 0)], y=[(0, 0)], rot=[(0, 0)], s=[(0, 1)], op=[(0, 1)]); self.tr.update(tracks)
    def g(self, k, t):
        v = self.tr[k]
        return lin(v, t) if len(v) > 1 else v[0][1]
    def draw(self, dst, M, t):
        pp = self.pp(t) if callable(self.pp) else self.pp
        if pp is None: return
        paste(dst, pp, M @ T(self.g("x", t), self.g("y", t)) @ Rot(self.g("rot", t)) @ Sc(self.g("s", t)), self.g("op", t))

class Shot:
    def __init__(self, sid, t0, t1, scene, cam, actors=(), props=(), blur=0, res=1.0, desc="", size="", sub_y=1500,
                 shake=(), scene_kw=None, sfx=(), fx=None, react=False, title=None):
        self.id, self.t0, self.t1 = sid, t0, t1
        self.scene, self.cam, self.actors, self.props = scene, cam, list(actors), list(props)
        self.blur, self.res, self.desc, self.size, self.sub_y = blur, res, desc, size, sub_y
        self.shake, self.scene_kw, self.sfx, self.fx, self.react, self.title = shake, scene_kw or (lambda t: {}), sfx, fx, react, title
        self._bg = {}
    @property
    def dur(self): return self.t1 - self.t0

def cam_at(shot, t):
    cx, cy, z = lin(shot.cam, t)
    # constant slow drift so the camera never sits still
    d = shot.dur
    cx += 6 * math.sin(t * .9 + shot.t0) ; cy += 5 * math.sin(t * .7 + 1.3 + shot.t0)
    z *= 1 + .006 * t
    hx, hy = OW / 2 / z, OH / 2 / z          # keep the camera inside the set
    cx = min(max(cx, hx), WW - hx); cy = min(max(cy, hy), WH - hy)
    for (st, amp) in shot.shake:
        if st <= t < st + .35:
            k = (1 - (t - st) / .35) * amp
            cx += k * math.sin(t * 90); cy += k * math.cos(t * 77)
    return cx, cy, z

def Mcam(cx, cy, z, f):
    cxf = WW / 2 + (cx - WW / 2) * f; cyf = WH / 2 + (cy - WH / 2) * f
    return T(OW / 2, OH / 2) @ Sc(z) @ T(-cxf, -cyf)

def render_layer(svg, r):
    w, h = int(WW * r), int(WH * r)
    doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {WW} {WH}">{svg}</svg>'
    p = subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h)], input=doc.encode(), capture_output=True, check=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGBA").convert("RGBa")

def bg_layers(shot, t):
    tq = math.floor(t * 15) / 15        # backgrounds animate on twos
    if tq in shot._bg: return shot._bg[tq]
    _ink._uid[0] = 0
    L = shot.scene(tq, **shot.scene_kw(tq))
    out = {k: (render_layer(v, shot.res), (0, 0), shot.res) for k, v in L.items() if v}
    shot._bg = {tq: out}
    return out

def raw_frame(shot, t):
    cx, cy, z = cam_at(shot, t)
    dst = Image.new("RGBa", (OW, OH), (0, 0, 0, 255))
    L = bg_layers(shot, t)
    for k in ("sky", "far", "mid"):
        if k in L: paste(dst, L[k], Mcam(cx, cy, z, PAR[k]), resample=Image.BILINEAR)
    if shot.blur: dst = dst.filter(ImageFilter.GaussianBlur(shot.blur))
    M = Mcam(cx, cy, z, 1.0)
    for p in shot.props:
        if p.layer == "midback": p.draw(dst, M, t)
    for a in shot.actors:
        if a.layer == "mid": a.draw(dst, M, t)
    for p in shot.props:
        if p.layer == "mid": p.draw(dst, M, t)
    if "near" in L:
        nl = Image.new("RGBa", (OW, OH), (0, 0, 0, 0))
        paste(nl, L["near"], Mcam(cx, cy, z, PAR["near"]), resample=Image.BILINEAR)
        if shot.blur: nl = nl.filter(ImageFilter.GaussianBlur(shot.blur * 1.5))
        from rig import _over
        dst = _over(dst, nl)
    Mn = Mcam(cx, cy, z, PAR["near"])
    for a in shot.actors:
        if a.layer == "near": a.draw(dst, Mn, t)
    for p in shot.props:
        if p.layer == "near": p.draw(dst, Mn, t)
    img = dst.convert("RGBA").convert("RGB")
    if shot.fx: img = shot.fx(img, t)
    return img

# ---------------------------------------------------------------- film look
class Speckles:
    def __init__(self, seed):
        r = R(seed); n = 26
        self.p = r.uniform(0, 1, (n, 2)) * [OW, OH]; self.v = r.uniform(-8, 8, (n, 2)); self.s = r.uniform(1, 3.2, n); self.c = r.integers(0, 2, n)
    def draw(self, img, t):
        d = ImageDraw.Draw(img, "RGBA")
        for (x, y), (vx, vy), s, c in zip(self.p, self.v, self.s, self.c):
            xx = (x + vx * t) % OW; yy = (y + vy * t) % OH
            col = (40, 20, 12, 70) if c else (255, 240, 210, 60)
            d.ellipse([xx - s, yy - s * .8, xx + s, yy + s * .8], fill=col)
        return img

_vig = None
def postfx(img, t, seed=0):
    global _vig
    img = img.filter(ImageFilter.GaussianBlur(.6)).filter(ImageFilter.UnsharpMask(radius=5, percent=60, threshold=0))
    a = np.asarray(img).astype(np.float32) / 255
    # chroma blur > luma blur
    ycc = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).convert("YCbCr")).astype(np.float32)
    cb = np.asarray(Image.fromarray(ycc[..., 1].astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32)
    cr = np.asarray(Image.fromarray(ycc[..., 2].astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32)
    y = ycc[..., 0]
    r_ = y + 1.402 * (cr - 128); g_ = y - .344136 * (cb - 128) - .714136 * (cr - 128); b_ = y + 1.772 * (cb - 128)
    a = np.clip(np.stack([r_, g_, b_], -1) / 255, 0, 1)
    # channel offset ~2px
    a[..., 0] = np.roll(a[..., 0], 2, axis=1); a[..., 2] = np.roll(a[..., 2], -2, axis=1)
    # bloom
    lum = a.mean(-1, keepdims=True)
    br = np.clip((a - .72) * 2.2, 0, 1) * (lum > .6)
    bl = np.asarray(Image.fromarray((br * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32) / 255
    a = a + bl * .35
    # warm grade + lifted brown blacks
    a = a * np.array([1.03, 1.0, .93])
    brown = np.array([.11, .055, .04])
    a = brown + a * (1 - brown)
    if _vig is None:
        yy, xx = np.mgrid[0:OH, 0:OW]
        d = np.sqrt(((xx - OW / 2) / (OW * .75)) ** 2 + ((yy - OH / 2) / (OH * .72)) ** 2)
        _vig = (1 - .22 * np.clip(d, 0, 1.3) ** 2.2)[..., None].astype(np.float32)
    a = a * _vig
    rng = np.random.default_rng(int(t * 1000) + seed)
    a = a + rng.normal(0, .012, a.shape[:2])[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def transition(img, k, kind="zoom"):
    """k in (0,1]: strength. Radial zoom blur / whip for 3-frame in/out transitions."""
    if k <= 0: return img
    acc = np.zeros((OH, OW, 3), np.float32); n = 6
    for i in range(n):
        s = 1 + k * .06 * i
        if kind == "zoom":
            im = img.resize((int(OW * s), int(OH * s)), Image.BILINEAR)
            x0 = (im.size[0] - OW) // 2; y0 = (im.size[1] - OH) // 2
            im = im.crop((x0, y0, x0 + OW, y0 + OH))
        else:
            im = img.transform(img.size, Image.AFFINE, (1, 0, -k * 30 * i, 0, 1, 0), resample=Image.BILINEAR)
        acc += np.asarray(im).astype(np.float32)
    return Image.fromarray((acc / n).astype(np.uint8))

# ---------------------------------------------------------------- subtitles
FONT = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
_font = ImageFont.truetype(FONT, 92)
def subtitle(img, t_abs, y=1500):
    ch = None
    for c in TL["chunks"]:
        if c["start"] <= t_abs < c["end"] + .05: ch = c
    if ch is None: return img
    fr = int((t_abs - ch["start"]) * FPS)
    dim = fr < 3
    fill = (150, 135, 40) if dim else (255, 226, 26)
    stroke = (23, 11, 8)
    d = ImageDraw.Draw(img)
    text = ch["text"]
    w = d.textlength(text, font=_font)
    x = OW / 2 - w / 2
    # soft drop shadow + thick rounded outline + bold-ish fill (double stroke)
    d.text((x + 4, y + 7), text, font=_font, fill=(23, 11, 8), stroke_width=14, stroke_fill=(23, 11, 8))
    d.text((x, y), text, font=_font, fill=fill, stroke_width=12, stroke_fill=stroke)
    d.text((x, y), text, font=_font, fill=fill, stroke_width=2, stroke_fill=fill)
    return img

def final_frame(shot, t, speck=None):
    img = raw_frame(shot, t)
    img = postfx(img, shot.t0 + t, hash(shot.id) % 1000)
    if speck: img = speck.draw(img, t)
    n = int(round(shot.dur * FPS)); f = int(round(t * FPS))
    if f < 3: img = transition(img, (3 - f) / 3, "zoom")
    elif f >= n - 3: img = transition(img, (f - (n - 4)) / 3, "whip")
    if shot.title: img = shot.title(img, t)
    img = subtitle(img, shot.t0 + t, shot.sub_y)
    return img
