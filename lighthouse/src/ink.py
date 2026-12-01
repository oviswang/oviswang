"""Hand-drawn ink toolkit: every line is a filled variable-width polygon (no SVG stroke)."""
import numpy as np, zlib, math

INK = "#170b08"     # warm brown-black main ink
FINE = "#4d140a"    # translucent deep red for finest lines
_uid = [0]

def uid(p="c"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"

def R(seed):
    if isinstance(seed, str):
        seed = zlib.crc32(seed.encode())
    return np.random.default_rng(int(seed) & 0xffffffff)

def catmull(pts, closed=False, step=3.0):
    P = np.asarray(pts, float)
    if len(P) == 2:
        n = max(2, int(np.linalg.norm(P[1] - P[0]) / step))
        t = np.linspace(0, 1, n)[:, None]
        return P[0] * (1 - t) + P[1] * t
    if closed:
        E = np.vstack([P[-1], P, P[0], P[1]])
    else:
        E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(E) - 2):
        p0, p1, p2, p3 = E[i - 1], E[i], E[i + 1], E[i + 2]
        n = int(np.clip(np.linalg.norm(p2 - p1) / step, 2, 60))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        t2 = t * t; t3 = t2 * t
        out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out = np.vstack(out)
    if not closed:
        out = np.vstack([out, E[-2]])
    return out

def _noise(s, r, lam=40.0, oct=3):
    v = np.zeros_like(s)
    a = 1.0; tot = 0
    for k in range(oct):
        ph = r.uniform(0, 2 * np.pi)
        v += a * np.sin(2 * np.pi * s / lam + ph)
        tot += a; a *= 0.5; lam *= 0.47
    return v / tot

def _normals(P):
    T = np.gradient(P, axis=0)
    n = np.linalg.norm(T, axis=1, keepdims=True); n[n == 0] = 1
    T = T / n
    return np.stack([-T[:, 1], T[:, 0]], 1)

def _d(poly):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in poly) + "Z"

def ink(pts, w=4.0, col=INK, seed=0, taper=0.3, press=0.35, jit=0.5, closed=False, op=None,
        taper_px=None, start=1.0, end=1.0):
    """Variable-width dip-pen stroke as a filled polygon."""
    P = densify(pts, True, 3.0) if (closed and SHARP[0]) else catmull(pts, closed=closed)
    if closed:
        P = np.vstack([P, P[:4]])
    if len(P) < 2:
        return ""
    r = R(seed)
    d = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(d)]); L = max(s[-1], 1e-3)
    N = _normals(P)
    tl = taper_px if taper_px is not None else min(taper * L, 45)
    tl = max(tl, 1e-3)
    prof = (np.clip(s / tl, 0, 1) ** 0.65 * start + (1 - start) * 1) if start < 1 else np.clip(s / tl, 0, 1) ** 0.65
    prof = prof * (np.clip((L - s) / tl, 0, 1) ** 0.65 if end >= 1 else 1)
    prof = np.maximum(prof, 0.06)
    hw = 0.5 * w * prof * (1 + press * _noise(s, r, 70))
    off = jit * _noise(s, r, 30)
    e1 = 0.10 * w * _noise(s, r, 9, 2); e2 = 0.10 * w * _noise(s, r, 9, 2)
    Lf = P + N * (off + hw + e1)[:, None]
    Rt = P + N * (off - hw - e2)[:, None]
    poly = np.vstack([Lf, Rt[::-1]])
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<path d="{_d(poly)}" fill="{col}"{o}/>'

def densify(pts, closed=True, step=4.0):
    P = np.asarray(pts, float)
    if closed: P = np.vstack([P, P[:1]])
    out = []
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(a * (1 - t) + b * t)
    if not closed: out.append(P[-1:])
    return np.vstack(out)

SHARP = [False]

def wob(pts, seed=0, amp=0.8, closed=True, lam=26, sharp=None):
    """Smooth (or keep hard corners) + hand-cut edge wobble; returns point array."""
    sharp = SHARP[0] if sharp is None else sharp
    P = densify(pts, closed) if sharp else catmull(pts, closed=closed)
    r = R(seed)
    d = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(d)])
    N = _normals(P)
    return P + N * (amp * _noise(s, r, lam))[:, None]

def fill(pts, col, seed=0, amp=0.8, closed=True, op=None, extra=""):
    P = wob(pts, seed, amp, closed)
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<path d="{_d(P)}" fill="{col}"{o}{extra}/>'

def shape(pts, col, seed=0, w=4.0, amp=0.8, lcol=INK, line=True, op=None):
    P = wob(pts, seed, amp, True)
    s = f'<path d="{_d(P)}" fill="{col}"' + (f' fill-opacity="{op}"' if op else "") + "/>"
    if line and w > 0:
        s += ink(P[::3] if len(P) > 12 else P, w, lcol, seed + 1, taper=0.05, closed=True)
    return s

def clip(clip_pts, content, seed=0, amp=0.0):
    cid = uid("k")
    P = wob(clip_pts, seed, amp) if amp else (densify(clip_pts) if SHARP[0] else catmull(clip_pts, closed=True))
    return (f'<clipPath id="{cid}"><path d="{_d(P)}"/></clipPath>'
            f'<g clip-path="url(#{cid})">{content}</g>')

def ellipse(cx, cy, rx, ry, n=16, rot=0.0, a0=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + a0
    x = rx * np.cos(a); y = ry * np.sin(a)
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([cx + c * x - s * y, cy + s * x + c * y], 1)

def arc(cx, cy, rx, ry, a0, a1, n=10):
    a = np.linspace(a0, a1, n)
    return np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1)

def tube(path_pts, widths, seed=0):
    """Outline polygon around a centreline with per-point widths (for limbs, fingers)."""
    P = catmull(path_pts, step=2.0)
    W = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(widths)), widths)
    N = _normals(P)
    L = P + N * (W / 2)[:, None]; Rr = P - N * (W / 2)[:, None]
    # round caps
    a = math.atan2(*(P[-1] - P[-2])[::-1]); b = math.atan2(*(P[0] - P[1])[::-1])
    cap1 = [P[-1] + W[-1] / 2 * np.array([math.cos(a + t), math.sin(a + t)]) for t in np.linspace(math.pi / 2, -math.pi / 2, 7)]
    cap0 = [P[0] + W[0] / 2 * np.array([math.cos(b + t), math.sin(b + t)]) for t in np.linspace(math.pi / 2, -math.pi / 2, 7)]
    return np.vstack([L, cap1, Rr[::-1], cap0])

# ---------------------------------------------------------------- textures
def dots(x0, y0, x1, y1, n, rmin, rmax, col=FINE, seed=0, op=0.55):
    r = R(seed); out = []
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); rr = r.uniform(rmin, rmax)
        out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rr:.2f}" ry="{rr*r.uniform(.7,1):.2f}"/>')
    return f'<g fill="{col}" fill-opacity="{op}">' + "".join(out) + "</g>"

def dashes(x0, y0, x1, y1, n, ln, ang, w=1.6, col=FINE, seed=0, op=0.7, angj=0.25):
    r = R(seed); out = []
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        a = ang + r.uniform(-angj, angj); l = ln * r.uniform(.6, 1.3)
        out.append(ink([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], w * r.uniform(.7, 1.2), col, seed * 31 + i, taper=0.5, jit=0.1, op=op))
    return "".join(out)

def dash_rows(x0, y0, x1, y1, gap, ln, ang=0.0, w=1.5, col=FINE, seed=0, op=0.6):
    """Rows of short dashes (no long hatching)."""
    r = R(seed); out = []; y = y0; i = 0
    while y < y1:
        x = x0 + r.uniform(0, ln)
        while x < x1:
            l = ln * r.uniform(.5, 1.1)
            out.append(ink([(x, y), (x + l * math.cos(ang), y + l * math.sin(ang))], w, col, seed * 97 + i, taper=.5, jit=.15, op=op))
            x += l + r.uniform(ln * .6, ln * 1.6); i += 1
        y += gap * r.uniform(.8, 1.2)
    return "".join(out)

def hairs(curve, n, ln, normal_sign=1, w=1.8, col=INK, seed=0, op=0.85, spread=0.35):
    """Short directional hair strokes growing from a curve."""
    P = catmull(curve); N = _normals(P) * normal_sign; r = R(seed); out = []
    for i in range(n):
        k = r.integers(0, len(P)); p = P[k]; nv = N[k]
        a = math.atan2(nv[1], nv[0]) + r.uniform(-spread, spread); l = ln * r.uniform(.5, 1.2)
        q = p + l * np.array([math.cos(a), math.sin(a)])
        mid = (p + q) / 2 + r.uniform(-1, 1, 2) * l * .12
        out.append(ink([p, mid, q], w * r.uniform(.6, 1.1), col, seed * 13 + i, taper=.45, jit=.1, op=op))
    return "".join(out)

def crack(x, y, ang, ln, depth=3, w=2.2, col=INK, seed=0):
    r = R(seed); out = []
    def rec(x, y, a, l, d, k):
        pts = [(x, y)]; cx, cy = x, y
        for _ in range(4):
            a += r.uniform(-.5, .5); cx += l / 4 * math.cos(a); cy += l / 4 * math.sin(a); pts.append((cx, cy))
        out.append(ink(pts, w * (d / depth + .3), col, seed * 7 + k, taper=.6, jit=.2))
        if d > 1:
            for j in range(r.integers(1, 3)):
                i = r.integers(1, len(pts))
                rec(pts[i][0], pts[i][1], a + r.choice([-1, 1]) * r.uniform(.4, 1.0), l * .55, d - 1, k * 3 + j + 1)
    rec(x, y, ang, ln, depth, 1)
    return "".join(out)

def bricks(x0, y0, x1, y1, bh, bw, seed=0, col=INK, op=0.75, w=2.0):
    """Courses with broken, wobbly mortar joints."""
    r = R(seed); out = []; y = y0; row = 0
    while y < y1:
        if r.random() < .85:
            segs = []; x = x0
            while x < x1:
                l = r.uniform(bw * .6, bw * 1.8)
                if r.random() < .8:
                    segs.append(ink([(x, y + r.uniform(-1, 1)), (min(x + l, x1), y + r.uniform(-1, 1))], w * .8, col, seed + row * 100 + len(segs), taper=.3, jit=.6, op=op))
                x += l + r.uniform(3, 10)
            out += segs
        x = x0 + (bw / 2 if row % 2 else 0) + r.uniform(-4, 4)
        while x < x1:
            if r.random() < .7:
                out.append(ink([(x, y + 2), (x + r.uniform(-1, 1), min(y + bh - 2, y1))], w * .8, col, seed + row * 1000 + int(x), taper=.4, jit=.3, op=op))
            x += bw * r.uniform(.85, 1.15)
        y += bh; row += 1
    return "".join(out)

def woodgrain(x0, y0, x1, y1, plank, seed=0, vertical=False, op=0.55):
    r = R(seed); out = []
    if vertical:
        x = x0
        while x < x1:
            out.append(ink([(x, y0), (x + r.uniform(-2, 2), (y0 + y1) / 2), (x, y1)], 2.4, INK, seed + int(x), taper=.05, jit=.5, op=.8))
            out.append(dashes(x + 4, y0, x + plank - 4, y1, int((y1 - y0) / 18), 14, math.pi / 2, 1.3, FINE, seed + int(x) + 5, op))
            out.append(dots(x + 4, y0, x + plank - 4, y1, int((y1 - y0) / 25), 1, 2.2, FINE, seed + int(x) + 9, op))
            x += plank
    else:
        y = y0
        while y < y1:
            out.append(ink([(x0, y), ((x0 + x1) / 2, y + r.uniform(-2, 2)), (x1, y)], 2.4, INK, seed + int(y), taper=.05, jit=.5, op=.8))
            out.append(dashes(x0, y + 4, x1, y + plank - 4, int((x1 - x0) / 18), 16, 0, 1.3, FINE, seed + int(y) + 5, op))
            out.append(dots(x0, y + 4, x1, y + plank - 4, int((x1 - x0) / 25), 1, 2.2, FINE, seed + int(y) + 9, op))
            y += plank
    return "".join(out)

def plaid(x0, y0, x1, y1, step, c1, c2, seed=0, op=0.45):
    out = []; r = R(seed)
    x = x0
    while x < x1:
        out.append(f'<rect x="{x:.1f}" y="{y0}" width="{step*.32:.1f}" height="{y1-y0}" fill="{c1}" fill-opacity="{op}"/>')
        out.append(ink([(x + step * .7, y0), (x + step * .7, y1)], 1.3, c2, seed + int(x), taper=.02, jit=.4, op=.8))
        x += step
    y = y0
    while y < y1:
        out.append(f'<rect x="{x0}" y="{y:.1f}" width="{x1-x0}" height="{step*.32:.1f}" fill="{c1}" fill-opacity="{op}"/>')
        out.append(ink([(x0, y + step * .7), (x1, y + step * .7)], 1.3, c2, seed + int(y) + 7, taper=.02, jit=.4, op=.8))
        y += step
    return "".join(out)

def floral(x0, y0, x1, y1, step, petal, center, seed=0, sz=5):
    r = R(seed); out = []; y = y0; row = 0
    while y < y1:
        x = x0 + (step / 2 if row % 2 else 0)
        while x < x1:
            cx, cy = x + r.uniform(-2, 2), y + r.uniform(-2, 2); a0 = r.uniform(0, 1.2)
            for k in range(5):
                a = a0 + k * 2 * math.pi / 5
                out.append(fill(ellipse(cx + sz * math.cos(a), cy + sz * math.sin(a), sz * .62, sz * .45, 8, a), petal, seed + k + int(x * 3 + y), .3))
            out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{sz*.38:.1f}" fill="{center}"/>')
            x += step
        y += step * .85; row += 1
    return "".join(out)

def scroll(cx, cy, s, flip=1, w=2.0, col=FINE, seed=0, op=0.8):
    """Brocade scroll-leaf (卷草) curl."""
    t = np.linspace(0, 3.2 * math.pi, 26)
    rr = s * (1 - t / (3.6 * math.pi))
    pts = np.stack([cx + flip * rr * np.cos(t), cy + rr * np.sin(t)], 1)
    leaf = [(cx, cy), (cx + flip * s * 1.6, cy - s * .9), (cx + flip * s * 2.6, cy - s * .2)]
    return ink(pts, w, col, seed, taper=.4, op=op) + ink(leaf, w * .9, col, seed + 1, taper=.5, op=op)

def lerp(a, b, t):
    return a + (b - a) * t

def sharp(f):
    def g(*a, **k):
        old = SHARP[0]; SHARP[0] = True
        try: return f(*a, **k)
        finally: SHARP[0] = old
    g.__name__ = f.__name__
    return g
