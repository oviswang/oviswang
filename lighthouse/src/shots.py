"""Shot list: one entry per short phrase. Times are absolute seconds on the narration timeline."""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import Shot, Prop, OW, OH
from rig import Actor, Rig
from scenes import lighthouse_night, boardroom, workshop, harbor_fog
from scenes2 import gallery, tower_base, street_day, door_night, tabletop
import propparts as pp
from pal import *

PI = math.pi
def A(*a, **k): return Actor(*a, **k)
def P(p, layer="mid", **k): return Prop(p, layer, **k)
def cam(*keys): return list(keys)
HOLD = (.15, -1.5)       # forearms bent inward: holding something in front

def flash(t0, dur=.5, col=(255, 240, 200), amp=.8):
    def fx(img, t):
        if t0 <= t < t0 + dur:
            k = amp * (1 - (t - t0) / dur) ** 2
            return Image.blend(img, Image.new("RGB", img.size, col), k)
        return img
    return fx
def fade_out(t0, dur):
    def fx(img, t):
        if t >= t0:
            return Image.blend(img, Image.new("RGB", img.size, (12, 6, 4)), min(1, (t - t0) / dur))
        return img
    return fx

MATCH_LIT = lambda t: pp.MATCH(1.0, int(t * 15) % 3)
def wheel(t, t_stop=99): return pp.CARRIAGE(int(min(t, t_stop) * 10) % 6, 0)
def envoy(t): return pp.CARRIAGE(0, 1 + int(t * 6) % 3)

SH = []
def add(*a, **k): SH.append(Shot(f"S{len(SH)+1:02d}", *a, **k))

# ---------------- line 0: 老灯匠葛铜，正站在灯塔顶上点火——楼下有人宣布，他被开除了。
add(0.00, 2.40, lighthouse_night, cam((0, (650, 1250, .86)), (2.4, (500, 760, 1.35))),
    actors=[A("ge", 24, 520, 622, seed=1, aR=[(0, .4)], fR=[(0, 1.9)], expr=[(0, "neutral")])],
    props=[P(pp.LANTERN(1, .25), x=[(0, 548)], y=[(0, 545)])], scene_kw=lambda t: dict(lit=0, town=.4), res=1.35,
    size="WS", desc="夜。灯塔全景，镜头向上推近塔顶；葛铜在回廊上提着火种。云、浪、星在动。", sfx=[(0, "wind")])
add(2.40, 4.10, gallery, cam((0, (640, 1240, 1.25)), (1.7, (630, 1180, 1.4))),
    actors=[A("ge", 300, 600, 1840, seed=2, aR=[(0, .35), (.5, .45)], fR=[(0, 1.6), (.5, 2.3)], hR=[(0, "hold")],
              propR=[(0, (MATCH_LIT, (0, 40), PI))], expr=[(0, "neutral"), (.9, "smug")], look=[(0, .3)])],
    scene_kw=lambda t: dict(lit=0), res=1.4, size="MS", desc="葛铜在灯室玻璃前划火柴，满意地抬下巴；胡子被风吹动。", sfx=[(.5, "strike")])
add(4.10, 5.50, tower_base, cam((0, (860, 1350, 1.05)), (1.4, (860, 1250, 1.12))),
    actors=[A("pang", 190, 1010, 1810, seed=3, expr=[(0, "smug")], aR=[(0, .2)], fR=[(0, .4)]),
            A("shou", 170, 1180, 1810, seed=4, expr=[(0, "smug")], tilt=[(0, -.05)]),
            A("ai", 200, 760, 1820, seed=5, expr=[(0, "talking:neutral")], tilt=[(0, -.12)], aL=HOLD and [(0, .15)], fL=[(0, -1.5)], aR=[(0, .15)], fR=[(0, -1.5)],
              hL=[(0, "hold")], hR=[(0, "hold")], propR=[(0, (pp.DISMISS(.8), (-90, 60), 0))])],
    scene_kw=lambda t: dict(lit=0), res=1.2, size="MS 低角度", react=True, desc="塔底。矮董事仰头念解职书，胖、瘦董事在旁得意。")
add(5.50, 7.00, gallery, cam((0, (620, 1180, 1.5)), (.25, (615, 1130, 2.05)), (1.5, (612, 1120, 2.15))),
    actors=[A("ge", 300, 600, 1840, seed=2, expr=[(0, "neutral"), (.12, "shock")], lean=[(0, 0), (.12, -.12)], tilt=[(0, 0), (.12, -.1)],
              aR=[(0, .45), (.12, 1.1)], fR=[(0, 2.3), (.12, .4)], hR=[(0, "hold"), (.12, "spread")], aL=[(0, .12), (.12, .9)], fL=[(0, .25), (.12, .6)], hL=[(0, "open"), (.12, "spread")])],
    props=[P(lambda t: pp.MATCH(1.0, int(t * 15) % 3) if t < 1.0 else pp.MATCH(0, 0, True), x=[(0, 760), (1.5, 820)], y=[(0, 1250), (1.5, 1950)], rot=[(0, 0), (1.5, 4.2)])],
    scene_kw=lambda t: dict(lit=0), res=1.6, blur=3, size="CU", desc="特写：葛铜震惊，下巴和胡子一起掉下，双手甩开，火柴脱手往下掉。", sfx=[(.1, "sting"), (.12, "whoosh")])
# ---------------- line 1: 这座灯坊，是他三十年前亲手建的。
add(7.00, 8.70, workshop, cam((0, (520, 1150, 1.0)), (1.7, (780, 1100, 1.06))), scene_kw=lambda t: dict(),
    size="WS", desc="白天的灯坊：一排排灯笼、架子上的灯、锻炉冒烟，镜头横移。")
add(8.70, 10.60, workshop, cam((0, (640, 1300, 1.35)), (1.9, (660, 1260, 1.45))),
    actors=[A("ge", 260, 640, 1780, seed=6, expr=[(0, "neutral"), (.5, "angry"), (1.1, "smug")], hR=[(0, "fist")],
              aR=[(0, .3), (.3, .3), (.6, .3), (.9, .3), (1.2, .3), (1.5, .3)], fR=[(0, 2.1), (.3, .9), (.6, 2.1), (.9, .9), (1.2, 2.1), (1.5, .9)],
              propR=[(0, (pp.HAMMER(), (0, 50), PI / 2 + .3))], aL=[(0, .2)], fL=[(0, -1.2)], hL=[(0, "hold")])],
    props=[P(pp.FRAME(), "near", x=[(0, 520)], y=[(0, 1600)], s=[(0, 1.2)])],
    scene_kw=lambda t: dict(table_near=True), res=1.45, blur=2.5, size="MS", desc="葛铜在工作台前一下下敲打灯架，锤子落下时镜头一震。",
    shake=[(.3, 6), (.9, 6), (1.5, 6)], sfx=[(.3, "hit"), (.9, "hit"), (1.5, "hit")])
# ---------------- line 2: 从一盏煤油灯，做到能照亮整个港口的大灯。
add(10.60, 12.60, tabletop, cam((0, (650, 1350, 1.2)), (2.0, (650, 1300, 1.6))), scene_kw=lambda t: dict(kind="work", glow=1),
    props=[P(lambda t: pp.KEROSENE(1, int(t * 15) % 3), x=[(0, 650)], y=[(0, 1600)], s=[(0, 1.6)])], blur=7, size="INS",
    desc="插入：一盏小小的煤油灯在桌上亮着，镜头缓推。", sfx=[(0, "chime")])
add(12.60, 15.30, lighthouse_night, cam((0, (520, 700, 1.3)), (2.7, (700, 1200, .9))),
    scene_kw=lambda t: dict(lit=1, beam=-.9 + t * .55, town=1), res=1.35, size="WS 拉远",
    desc="灯塔大灯亮起，光束扫过港口；镜头从塔顶拉远到全景。")
# ---------------- line 3: 他只想要一件事：让灯塔永远别灭。
add(15.30, 17.50, gallery, cam((0, (640, 1230, 1.3)), (2.2, (630, 1160, 1.5))),
    actors=[A("ge", 300, 560, 1840, seed=7, expr=[(0, "joy"), (1.0, "neutral"), (1.5, "joy")], look=[(0, .5)], turn=[(0, .25)],
              aL=[(0, .12)], fL=[(0, .3)], aR=[(0, .2)], fR=[(0, -.9)], hR=[(0, "open")])],
    scene_kw=lambda t: dict(lit=1, glow=1, beam=-.4 + t * .4), res=1.5, size="MS", desc="葛铜在亮着的灯室前眯眼笑，光束从他身后扫过。")
add(17.50, 19.90, harbor_fog, cam((0, (600, 1300, 1.0)), (2.4, (700, 1260, 1.06))), scene_kw=lambda t: dict(lamps_on=1.0, boat=0),
    size="WS", desc="港口：码头灯一排亮着，渔船在雾里安稳漂着。")
# ---------------- line 4: 可董事会的三个人，嫌他点灯太快、花钱太狠。
def trio(S=150, exprs=("smug", "neutral", "neutral"), seeds=(11, 12, 13), feet=1450, **k):
    return [A("pang", S * 1.05, 330, feet, seed=seeds[0], expr=[(0, exprs[0])]),
            A("shou", S * .95, 650, feet, seed=seeds[1], expr=[(0, exprs[1])]),
            A("ai", S * 1.05, 970, feet + 10, seed=seeds[2], expr=[(0, exprs[2])])]
add(19.90, 22.10, boardroom, cam((0, (650, 1200, .92)), (2.2, (650, 1130, 1.04))),
    actors=[A("pang", 158, 330, 1450, seed=11, expr=[(0, "angry"), (1.2, "smug")]), A("shou", 143, 650, 1450, seed=12, expr=[(0, "neutral"), (.9, "smug")], aR=[(0, .3)], fR=[(0, -1.2)]),
            A("ai", 158, 970, 1460, seed=13, expr=[(0, "neutral"), (1.5, "blink"), (1.6, "neutral")])],
    scene_kw=lambda t: dict(table_near=True, chairs=3), res=1.1, size="WS", desc="会议室全景：三位董事在长桌后，墙上挂着葛铜的肖像。镜头推进。")
add(22.10, 24.30, tabletop, cam((0, (650, 1450, 1.35)), (2.2, (650, 1430, 1.5))), scene_kw=lambda t: dict(kind="board"),
    props=[P(pp.COIN(), x=[(0, 560)], y=[(0, 1560)]), P(pp.COIN(.5), x=[(0, 640)], y=[(0, 1600)]), P(pp.COIN(.4), x=[(0, 600)], y=[(0, 1620)]),
           P(pp.COIN(), x=[(0, 700)], y=[(0, 900), (.6, 1560)]), P(pp.COIN(.6), x=[(0, 760)], y=[(0, 700), (1.2, 1590)]),
           P(pp.COIN(), x=[(0, 520)], y=[(0, 600), (1.7, 1600)]), P(pp.DISMISS(.7), x=[(0, 800)], y=[(0, 1640)], rot=[(0, .3)])],
    blur=7, size="INS", desc="插入：一枚枚金币砸在账单旁边（花钱太狠）。", sfx=[(.6, "coin"), (1.2, "coin"), (1.7, "coin")])
# ---------------- line 5: 胖董事拍桌子。瘦董事数金币。
add(24.30, 26.10, boardroom, cam((0, (560, 1250, 1.28)), (1.8, (560, 1220, 1.36))),
    actors=[A("ai", 150, 1000, 1480, seed=13, expr=[(0, "neutral"), (.72, "fear")], lean=[(0, 0), (.72, .1)]),
            A("pang", 250, 560, 1720, seed=11, expr=[(0, "angry")], aR=[(0, .5), (.7, .35)], fR=[(0, 1.9), (.7, .2)], hR=[(0, "fist")], lean=[(0, 0), (.7, .08)], squash=[(0, 0), (.7, .05), (.9, 0)])],
    props=[P(pp.COIN(), "near", x=[(0, 760)], y=[(0, 1300), (.7, 1300), (.85, 1240), (1.0, 1300)])],
    scene_kw=lambda t: dict(table_near=False, chairs=0), res=1.4, blur=2, size="MCU", react=True,
    desc="胖董事怒拍桌子，桌上金币跳起；背景里矮董事吓得一缩。", shake=[(.7, 14)], sfx=[(.7, "hit")])
add(26.10, 28.10, boardroom, cam((0, (720, 1180, 1.35)), (2.0, (700, 1150, 1.45))),
    actors=[A("pang", 150, 380, 1460, seed=11, expr=[(0, "smug")]),
            A("shou", 230, 720, 1760, seed=12, expr=[(0, "smug"), (1.2, "neutral"), (1.4, "smug")], aR=[(0, .25), (.4, .25), (.8, .25), (1.2, .25)], fR=[(0, -1.4), (.4, -1.0), (.8, -1.4), (1.2, -1.0)],
              hR=[(0, "hold")], propR=[(0, (pp.COIN(), (0, 60)))])],
    scene_kw=lambda t: dict(table_near=False), res=1.45, blur=2, size="MCU", react=True, desc="瘦董事得意地一枚枚数金币，单片眼镜反光；胖董事在后面偷笑。",
    sfx=[(.4, "coin"), (.8, "coin"), (1.2, "coin")])
# ---------------- line 6: 矮董事展开一张纸，念道：即刻解职。
add(28.10, 29.90, boardroom, cam((0, (900, 1300, 1.35)), (1.8, (900, 1260, 1.45))),
    actors=[A("pang", 140, 400, 1450, seed=11, expr=[(0, "smug")]), A("shou", 130, 600, 1450, seed=12, expr=[(0, "neutral"), (.8, "smug")]),
            A("ai", 250, 900, 1760, seed=13, expr=[(0, "neutral"), (.6, "talking:neutral")], aL=[(0, .1), (.3, .15)], fL=[(0, -.8), (.3, -1.5)],
              aR=[(0, .1), (.3, .15)], fR=[(0, -.8), (.3, -1.5)], hL=[(0, "hold")], hR=[(0, "hold")],
              propR=[(0, (lambda t: pp.DISMISS(.55 if t < .3 else .9), (-110, 70), 0))])],
    scene_kw=lambda t: dict(table_near=False), res=1.45, blur=2, size="MCU", react=True, desc="矮董事唰地展开解职书开念；胖、瘦董事在后面点头。", sfx=[(.3, "paper")])
add(29.90, 32.20, tabletop, cam((0, (650, 1350, 1.2)), (2.3, (720, 1440, 1.9))), scene_kw=lambda t: dict(kind="board"),
    props=[P(pp.DISMISS(1.6), x=[(0, 650)], y=[(0, 1450)], rot=[(0, -.05)])], blur=6, size="INS", desc="插入：解职书全文，镜头推到红色火漆印上。", sfx=[(1.4, "sting")])
# ---------------- line 7: 第一天，葛铜交出钥匙，一句话也没说。
add(32.20, 34.60, boardroom, cam((0, (650, 1250, 1.1)), (2.4, (640, 1240, 1.2))),
    actors=[A("pang", 150, 900, 1470, seed=11, expr=[(0, "smug")]), A("shou", 135, 1100, 1470, seed=12, expr=[(0, "smug")]),
            A("ge", 230, 420, 1830, seed=8, expr=[(0, "sad")], tilt=[(0, .1)], aR=[(0, .2), (.6, .6)], fR=[(0, .3), (.6, -1.0)], hR=[(0, "hold"), (1.4, "open")],
              propR=[(0, (pp.KEY(), (0, 60), .4)), (1.4, None)])],
    props=[P(lambda t: pp.KEY() if t >= 1.4 else None, "near", x=[(0, 700)], y=[(0, 1330)], s=[(0, .7)])],
    scene_kw=lambda t: dict(table_near=False), res=1.25, size="MS", react=True, desc="葛铜低着头走到桌前，把钥匙放到桌上；胖、瘦董事在对面得意。", sfx=[(1.4, "key")])
add(34.60, 36.50, tabletop, cam((0, (600, 1450, 1.5)), (1.9, (650, 1450, 1.6))), scene_kw=lambda t: dict(kind="board"),
    props=[P(pp.KEY(), x=[(0, 480), (.8, 700)], y=[(0, 1500), (.8, 1520)], rot=[(0, .3), (.8, .1)], s=[(0, 1.3)]),
           P(Rig("ge", 400).farm(1, "open"), x=[(0, -200), (.8, 30), (1.9, -400)], y=[(0, 1560)], rot=[(0, -PI / 2)])],
    blur=7, size="INS", desc="插入：葛铜的大手把钥匙推过桌面，然后缩回去。", sfx=[(0, "slide")])
add(36.50, 37.90, boardroom, cam((0, (520, 1250, 2.0)), (1.4, (500, 1240, 2.1))),
    actors=[A("shou", 140, 1000, 1470, seed=12, expr=[(0, "smug")]),
            A("ge", 300, 520, 1950, seed=8, expr=[(0, "sad"), (.7, "blink"), (.8, "sad")], tilt=[(0, .05), (.5, .16)], turn=[(0, 0), (.4, -.5)],
              lean=[(0, 0), (.6, .05)], aL=[(0, .1)], aR=[(0, .1)])],
    scene_kw=lambda t: dict(table_near=False), res=1.7, blur=3, size="CU", react=True, desc="特写：葛铜沉默转身，头低下去，肩膀慢慢沉；瘦董事在后面看着。")
# ---------------- line 8: 第二天，对岸的大商会派来马车：来我们这儿。你的工匠，全带上。
add(37.90, 40.10, street_day, cam((0, (700, 1350, .95)), (2.2, (640, 1300, 1.0))),
    actors=[A("ge", 150, 280, 1805, seed=9, expr=[(0, "neutral"), (1.4, "blink"), (1.5, "neutral")], look=[(0, .5)], turn=[(0, .25)])],
    props=[P(lambda t: wheel(t, 1.6), x=[(0, 1900), (1.6, 860)], y=[(0, 1830)], s=[(0, .9)])],
    size="WS", desc="白天街道：对岸商会的马车驶来，停在葛铜家门口；旗子、鸟、云在动。", sfx=[(0, "hooves"), (1.6, "whoosh")])
add(40.10, 42.20, street_day, cam((0, (850, 1450, 1.25)), (2.1, (860, 1440, 1.45))),
    props=[P(envoy, x=[(0, 860)], y=[(0, 1830)], s=[(0, .9)])], actors=[A("ge", 150, 280, 1805, seed=9, expr=[(0, "neutral")], look=[(0, .5)])],
    res=1.45, size="MCU", desc="马车窗里，商会使者的黑色剪影边说边比画：来我们这儿。")
add(42.20, 43.90, street_day, cam((0, (320, 1330, 1.75)), (1.7, (330, 1310, 1.9))),
    actors=[A("ge", 360, 320, 2200, seed=9, expr=[(0, "neutral"), (.5, "blink"), (.6, "sad"), (1.2, "neutral")], tilt=[(0, 0), (.5, .08), (.9, -.08), (1.3, 0)], look=[(0, .5), (.6, -.5)])],
    scene_kw=lambda t: dict(door=1), res=1.6, blur=4, size="CU", react=True, desc="特写：葛铜眨眨眼，轻轻摇头，看向别处，没有回答。")
# ---------------- line 9: 第三天，灯坊里没人干活。
def worker(x, y, S, hn, coat, seed, expr="neutral", **k):
    return A("worker", S, x, y, head_name=hn, coat=coat, seed=seed, expr=[(0, expr)], **k)
COATS = [None, (BRICK_L, BRICK), (AMBER_D, BRICK_D), (COB, COB_D), (CREAM_D, COB_D)]
HN = ["w1", "w2", "w3"]
add(43.90, 46.30, workshop, cam((0, (650, 1300, 1.05)), (2.4, (600, 1260, 1.12))),
    actors=[worker(260, 1650, 140, "w1", None, 21, "sad", aL=[(0, -.2)], fL=[(0, -1.6)], aR=[(0, -.2)], fR=[(0, -1.6)], tilt=[(0, .1)]),
            worker(520, 1660, 130, "w2", COATS[1], 22, "neutral", look=[(0, .6)], tilt=[(0, 0), (1.0, -.1)]),
            worker(780, 1655, 145, "w3", COATS[2], 23, "neutral", look=[(0, -.6)], aR=[(0, .1)], fR=[(0, -1.3)]),
            worker(1040, 1660, 128, "w1", COATS[3], 24, "sad", tilt=[(0, .12)])],
    props=[P(pp.HAMMER(), "near", x=[(0, 400)], y=[(0, 1620)], rot=[(0, 1.5)]), P(pp.FRAME(), "near", x=[(0, 900)], y=[(0, 1610)])],
    scene_kw=lambda t: dict(table_near=True, lamps=0), res=1.15, size="WS", react=True, desc="灯坊里工匠们抱着胳膊站着，锤子撂在桌上，没人干活；彼此交换眼神。")
# ---------------- line 10: 七百个工匠围着一张长桌，排队签名。
def queue(n=9, seed=30):
    r = np.random.default_rng(seed); out = []
    for i in range(n):
        S = 95 + 50 * (i / n)
        out.append(worker(140 + i * 125, 1580 + i * 10, S, HN[i % 3], COATS[i % 5], seed + i, ["neutral", "angry", "neutral", "smug"][i % 4],
                          look=[(0, .5)], turn=[(0, .25)]))
    return out
add(46.30, 48.60, workshop, cam((0, (420, 1300, 1.1)), (2.3, (880, 1300, 1.1))), actors=queue(),
    props=[P(pp.PETITION(20, 240, 320), "near", x=[(0, 1100)], y=[(0, 1600)], rot=[(0, .1)], s=[(0, .7)])],
    scene_kw=lambda t: dict(table_near=True, lamps=0), res=1.15, size="WS 横移", react=True, desc="工匠们沿长桌排成长队，一个接一个走向联名信；镜头沿队伍横移。")
add(48.60, 50.80, tabletop, cam((0, (650, 1400, 1.3)), (2.2, (660, 1450, 1.45))), scene_kw=lambda t: dict(kind="work"),
    props=[P(lambda t: pp.PETITION(min(40, 22 + int(t * 9)), 300, 400), x=[(0, 650)], y=[(0, 1450)], s=[(0, 1.4)]),
           P(pp.PEN(), x=[(0, 600), (.4, 680), (.8, 620), (1.2, 700), (1.6, 640), (2.2, 720)], y=[(0, 1620), (.4, 1625), (.8, 1660), (1.2, 1662), (1.6, 1700), (2.2, 1700)])],
    blur=6, size="INS", desc="插入：羽毛笔沙沙签名，联名信上的签名一个个多出来。", sfx=[(0, "scribble")])
# ---------------- line 11: 信上只有一句话：他不回来，我们就走。
add(50.80, 53.10, tabletop, cam((0, (650, 1250, 1.3)), (2.3, (640, 1170, 1.8))), scene_kw=lambda t: dict(kind="work"),
    props=[P(pp.PETITION(40, 300, 400), x=[(0, 650)], y=[(0, 1450)], s=[(0, 1.4)])], blur=6, size="INS", desc="插入：镜头推到联名信顶上那一句话。")
add(53.10, 55.70, boardroom, cam((0, (650, 1200, 1.0)), (.3, (650, 1170, 1.12)), (2.6, (650, 1150, 1.16))),
    actors=[A("pang", 158, 330, 1450, seed=11, expr=[(0, "neutral"), (.3, "shock")], lean=[(0, 0), (.3, -.1)]),
            A("shou", 143, 650, 1450, seed=12, expr=[(0, "neutral"), (.4, "shock")], lean=[(0, 0), (.4, -.08)], aR=[(0, .1), (.4, .8)], fR=[(0, .2), (.4, .6)], hR=[(0, "open"), (.4, "spread")]),
            A("ai", 158, 970, 1460, seed=13, expr=[(0, "neutral"), (.5, "fear")], aL=[(0, .15)], fL=[(0, -1.5)], aR=[(0, .15)], fR=[(0, -1.5)], hL=[(0, "hold")], hR=[(0, "hold")],
              propR=[(0, (pp.PETITION(40, 300, 400), (-120, 80), 0))])],
    scene_kw=lambda t: dict(table_near=True, chairs=3), res=1.2, size="WS", react=True, desc="三位董事读到联名信，同时震惊后仰；矮董事手里的信在抖。", sfx=[(.3, "sting")])
# ---------------- line 12: 第五天，港口的灯一盏接一盏熄灭。
add(55.70, 58.10, harbor_fog, cam((0, (650, 1300, 1.0)), (2.4, (600, 1250, 1.06))), scene_kw=lambda t: dict(lamps_on=max(0, 1 - t / 2.0), boat=.1),
    size="WS", desc="港口码头的灯从近到远一盏接一盏熄灭，冒出一缕青烟。", sfx=[(.5, "puff"), (1.0, "puff"), (1.5, "puff"), (2.0, "puff")])
add(58.10, 60.40, lighthouse_night, cam((0, (700, 1150, .95)), (2.3, (800, 1250, 1.0))), scene_kw=lambda t: dict(lit=0, town=max(0, .7 - t * .35)),
    size="WS", desc="灯塔黑着，对岸小镇的窗户一扇扇暗下去。")
# ---------------- line 13: 一艘渔船在雾里撞上了礁石。
add(60.40, 62.20, harbor_fog, cam((0, (700, 1220, 1.25)), (1.8, (760, 1200, 1.4))), scene_kw=lambda t: dict(lamps_on=0, boat=min(.85, .3 + t * .3)),
    res=1.4, size="MS", desc="浓雾里，一艘没有灯指引的渔船朝礁石漂过去。")
add(62.20, 64.30, harbor_fog, cam((0, (820, 1200, 1.6)), (2.1, (820, 1210, 1.75))),
    scene_kw=lambda t: dict(lamps_on=0, boat=min(1, .85 + t * .4), splash=min(1, max(0, (t - .35) * 1.6))), res=1.75, size="CU",
    desc="特写：渔船撞上礁石，桅杆一歪，浪花炸开；镜头一震。", shake=[(.35, 16)], sfx=[(.35, "crash")])
# ---------------- line 14: 第六天，董事会请来新掌柜。
add(64.30, 66.70, boardroom, cam((0, (640, 1250, 1.1)), (2.4, (650, 1220, 1.2))),
    actors=[A("pang", 230, 380, 1720, seed=11, expr=[(0, "smug")], aR=[(0, .9)], fR=[(0, -.3)], hR=[(0, "open")]),
            A("xin", 210, 720, 1760, seed=14, expr=[(0, "fear"), (.8, "smug"), (1.4, "fear")], aL=[(0, .1)], fL=[(0, -1.3)], aR=[(0, .1)], fR=[(0, -1.3)], hL=[(0, "hold")], hR=[(0, "hold")], bob=[(0, 0)])],
    scene_kw=lambda t: dict(table_near=False), res=1.2, size="MS", react=True, desc="胖董事得意地介绍新掌柜；新掌柜搓着手，挤出笑又慌了。")
add(66.70, 68.20, boardroom, cam((0, (720, 1270, 1.8)), (1.5, (720, 1260, 1.95))),
    actors=[A("xin", 300, 720, 2020, seed=14, expr=[(0, "fear"), (.5, "blink"), (.6, "fear"), (1.0, "smug")], tilt=[(0, 0), (.6, .1)])],
    props=[P(pp.COIN(.3), "near", x=[(0, 880), (1.5, 890)], y=[(0, 1150), (1.5, 1300)], s=[(0, .35)])],
    scene_kw=lambda t: dict(table_near=False), res=1.6, blur=4, size="CU", desc="特写：新掌柜额头冒汗（一滴汗往下流），眨眼，勉强笑。")
# ---------------- line 15: 新掌柜划了三根火柴，一根也没点着。
def strike_match(t):
    k = t % .6
    return pp.MATCH(.4 if .18 < k < .3 else 0, 0, k > .3)
add(68.20, 70.10, tabletop, cam((0, (650, 1450, 1.4)), (1.9, (650, 1450, 1.55))), scene_kw=lambda t: dict(kind="board"),
    props=[P(pp.SPLINTERS(), x=[(0, 760)], y=[(0, 1700)], s=[(0, 1.2)]), P(pp.MATCHBOX(), x=[(0, 560)], y=[(0, 1520)], s=[(0, 1.6)]),
           P(strike_match, x=[(0, 470), (.25, 680), (.6, 470), (.85, 680), (1.2, 470), (1.45, 680), (1.9, 700)], y=[(0, 1500), (.25, 1480), (.6, 1500), (.85, 1480), (1.2, 1500), (1.45, 1480), (1.9, 1480)], rot=[(0, 1.2)])],
    blur=6, size="INS", desc="插入：火柴在火柴盒上一划、两划、三划，只冒一下火星就灭，桌上留下一堆烧焦的火柴。", sfx=[(.2, "strike"), (.8, "strike"), (1.4, "strike")])
add(70.10, 72.50, gallery, cam((0, (650, 1250, 1.3)), (2.4, (650, 1200, 1.42))),
    actors=[A("shou", 230, 900, 1840, seed=12, expr=[(0, "angry")], lean=[(0, .05)], aR=[(0, .3), (.8, .9)], fR=[(0, .5), (.8, 1.8)], hR=[(0, "fist"), (.8, "point")]),
            A("xin", 280, 520, 1840, seed=14, expr=[(0, "shock"), (1.2, "fear")], aR=[(0, .3)], fR=[(0, 1.6)], hR=[(0, "hold")],
              propR=[(0, (pp.MATCH(0, 0, True), (0, 40), PI))], lean=[(0, -.06)])],
    scene_kw=lambda t: dict(lit=0), res=1.42, size="MS", react=True, desc="漆黑的灯室：新掌柜捏着烧焦的火柴发呆；瘦董事在身后气得直指。")
# ---------------- line 16: 第八天，那个念解职书的矮董事，在信的最后，偷偷签上了自己的名字。
add(72.50, 74.70, workshop, cam((0, (500, 1350, 1.15)), (2.2, (700, 1330, 1.2))),
    actors=[A("ai", 190, 0, 1700, seed=15, x_lin=[(0, 380), (1.6, 760)], bob=[(0, 0)], expr=[(0, "fear"), (.7, "fear"), (1.6, "neutral")],
              look=[(0, -.8), (.6, .8), (1.2, -.6)], lean=[(0, .12)], aR=[(0, .35)], fR=[(0, .2)], hR=[(0, "hold")], propR=[(0, (pp.LANTERN(1, .8), (0, 20), 0))])],
    props=[P(pp.PETITION(40, 240, 320), "near", x=[(0, 980)], y=[(0, 1610)], s=[(0, .7)])],
    scene_kw=lambda t: dict(table_near=False, lamps=0, night=1), res=1.2, size="WS", desc="夜里空荡荡的灯坊：矮董事提着灯笼，东张西望地溜到长桌边。", sfx=[(0, "tiptoe")])
add(74.70, 76.70, tabletop, cam((0, (650, 1600, 1.4)), (2.0, (660, 1650, 1.6))), scene_kw=lambda t: dict(kind="work"),
    props=[P(lambda t: pp.PETITION(40 + (1 if t > 1.2 else 0), 300, 400), x=[(0, 650)], y=[(0, 1450)], s=[(0, 1.4)]),
           P(pp.PEN(), x=[(0, 560), (.4, 640), (.8, 600), (1.2, 700)], y=[(0, 1730), (.4, 1735), (.8, 1745), (1.2, 1740)]),
           P(pp.LANTERN(1, .8), x=[(0, 980)], y=[(0, 1250)])],
    fx=lambda img, t: Image.blend(img, Image.new("RGB", img.size, (20, 28, 80)), .28), blur=6, size="INS",
    desc="插入：灯笼光下，联名信最底下多了一个歪歪扭扭的签名。", sfx=[(0, "scribble")])
add(76.70, 78.70, workshop, cam((0, (700, 1250, 1.75)), (2.0, (700, 1240, 1.9))),
    actors=[A("ai", 280, 700, 1960, seed=15, expr=[(0, "neutral"), (.6, "blink"), (.7, "sad")], tilt=[(0, 0), (.7, .14)], lean=[(0, 0), (.7, .04)])],
    scene_kw=lambda t: dict(table_near=False, lamps=0, night=1), res=1.6, blur=4, size="CU", desc="特写：矮董事签完，闭了闭眼，慢慢低下头。")
# ---------------- line 17: 当晚他跑到葛铜门口，摘下帽子：是我错了。
add(78.70, 80.70, door_night, cam((0, (800, 1400, 1.0)), (2.0, (650, 1380, 1.05))),
    actors=[A("ai", 170, 0, 1830, seed=15, x_lin=[(0, 1300), (1.1, 800)], bob=[(0, 0), (.15, -10), (.3, 0), (.45, -10), (.6, 0), (.75, -10), (.9, 0), (1.1, 0)],
              lean=[(0, .15), (1.1, -.05)], expr=[(0, "fear"), (1.1, "sad")], aL=[(0, .5), (1.1, .1)], fL=[(0, 1.0), (1.1, .2)], aR=[(0, .5), (1.1, .1)], fR=[(0, 1.0), (1.1, .2)])],
    scene_kw=lambda t: dict(door=1 if t > 1.4 else 0), size="WS", desc="夜。矮董事一路小跑到葛铜家门口停下；门开了，暖光照出来。", sfx=[(0, "steps"), (1.4, "door")])
add(80.70, 82.40, door_night, cam((0, (820, 1450, 1.5)), (1.7, (820, 1430, 1.65))),
    actors=[A("ai", 250, 820, 1960, seed=15, expr=[(0, "sad"), (.4, "talking:sad|nohat")], tilt=[(0, .1)],
              aR=[(0, .5), (.35, .3)], fR=[(0, 2.6), (.35, -1.2)], hR=[(0, "hold")], propR=[(0, None), (.35, (pp.BOWLER(), (0, 40), PI / 2))])],
    props=[P(pp.BOWLER(), "mid", x=[(0, 820)], y=[(0, 1295)], op=[(0, 1), (.33, 1), (.34, 0)])],
    scene_kw=lambda t: dict(door=1), res=1.5, blur=3, size="MCU", desc="矮董事摘下圆顶礼帽捏在胸前，低着头说：是我错了。", sfx=[(.35, "cloth")])
add(82.40, 84.30, door_night, cam((0, (450, 1330, 1.75)), (1.9, (450, 1310, 1.9))),
    actors=[A("ge", 340, 450, 2150, seed=10, expr=[(0, "neutral"), (.5, "blink"), (.6, "sad"), (1.2, "joy")], tilt=[(0, .05), (1.2, -.03)])],
    scene_kw=lambda t: dict(door=1), res=1.6, blur=3, size="CU", react=True, desc="特写：葛铜站在门口的暖光里，眨眨眼，沉默片刻，嘴角慢慢上扬。")
# ---------------- line 18: 第十天，三个董事，走了两个。
add(84.30, 86.40, boardroom, cam((0, (650, 1200, .95)), (2.1, (650, 1180, 1.02))),
    actors=[A("pang", 158, 0, 1450, seed=11, x_lin=[(0, 330), (.4, 330), (2.1, -250)], expr=[(0, "angry")], turn=[(0, -.5)], bob=[(0, 0)]),
            A("shou", 143, 0, 1450, seed=12, x_lin=[(0, 650), (.6, 650), (2.1, 1500)], expr=[(0, "angry")], turn=[(0, .5)]),
            A("ai", 158, 970, 1460, seed=13, expr=[(0, "neutral"), (.7, "sad"), (1.3, "blink"), (1.4, "sad")], look=[(0, -.6), (1.0, .6)])],
    scene_kw=lambda t: dict(table_near=True, chairs=3), res=1.1, size="WS", react=True, desc="胖、瘦董事气冲冲地分头走出画面，只剩矮董事站在原地看着。", sfx=[(.5, "whoosh")])
add(86.40, 88.30, boardroom, cam((0, (700, 900, 1.15)), (1.9, (870, 560, 1.6))), scene_kw=lambda t: dict(table_near=True, chairs=3),
    res=1.6, size="WS 推进", desc="空椅子，灰尘在窗光里飘；镜头推向墙上葛铜的肖像。")
# ---------------- line 19: 第十一天夜里，葛铜重新爬上灯塔。
add(88.30, 90.30, tower_base, cam((0, (600, 1450, 1.0)), (2.0, (400, 1100, 1.0))),
    actors=[A("ge", 150, 0, 1810, seed=16, x_lin=[(0, 800), (1.3, 260)], bob=[(0, 0), (.2, -6), (.4, 0), (.6, -6), (.8, 0), (1.0, -6), (1.2, 0)], turn=[(0, -.5)],
              expr=[(0, "neutral")], op=[(0, 1), (1.5, 1), (1.6, 0)])],
    scene_kw=lambda t: dict(lit=0, door=1 if t > .9 else 0), res=1.1, size="WS 上摇", desc="夜。葛铜大步走向塔底，推开门进去；镜头沿塔身往上摇。", sfx=[(.9, "door")])
add(90.30, 92.60, gallery, cam((0, (620, 1280, 1.4)), (2.3, (620, 1180, 1.6))),
    actors=[A("ge", 300, 620, 1840, seed=17, expr=[(0, "angry"), (1.2, "neutral")], tilt=[(0, .04)], aR=[(0, .1), (.8, .4)], fR=[(0, .3), (.8, 1.9)], hR=[(0, "open"), (.8, "hold")],
              propR=[(0, None), (.8, (pp.MATCH(0), (0, 40), PI))])],
    scene_kw=lambda t: dict(lit=0), res=1.6, size="MS", desc="葛铜站回灯室前，咬紧牙，从围裙兜里摸出一根火柴。")
# ---------------- line 20: 他划亮一根火柴。
add(92.60, 95.70, gallery, cam((0, (640, 1180, 1.9)), (3.1, (650, 1150, 2.2))),
    actors=[A("ge", 300, 620, 1840, seed=17, expr=[(0, "neutral"), (1.05, "shock"), (1.4, "joy")], aR=[(0, -.35)], fR=[(0, -2.0), (1.0, -2.0), (1.05, -2.3)], hR=[(0, "hold")],
              propR=[(0, (lambda t: pp.MATCH(0) if t < 1.05 else pp.MATCH(1.0, int(t * 15) % 3), (0, 40), PI))])],
    scene_kw=lambda t: dict(lit=0), fx=flash(1.05, .4, (255, 220, 150), .5), res=1.9, blur=3, size="CU",
    desc="特写：嚓的一声，火柴亮了；火光映在葛铜脸上，他先一愣，然后笑了。", sfx=[(1.05, "strike"), (1.1, "chime")])
# ---------------- line 21: 灯塔亮了。然后是码头，是街道，是整座港口。
add(95.70, 98.10, lighthouse_night, cam((0, (520, 720, 1.4)), (2.4, (620, 1000, 1.0))),
    scene_kw=lambda t: dict(lit=1 if t > .9 else 0, beam=-.8 + max(0, t - .9) * .7, town=0), fx=flash(.9, .6, (255, 235, 180), .7), res=1.4,
    size="WS", desc="灯塔大灯轰然亮起，白光一闪，光束射出去。", sfx=[(.9, "boom")])
add(98.10, 100.10, harbor_fog, cam((0, (650, 1300, 1.0)), (2.0, (700, 1260, 1.06))), scene_kw=lambda t: dict(lamps_on=min(1, t / 1.6), boat=.1),
    size="WS", desc="码头的灯一盏接一盏重新亮起。", sfx=[(.4, "chime"), (.8, "chime"), (1.2, "chime")])
add(100.10, 103.00, lighthouse_night, cam((0, (800, 1350, 1.2)), (2.9, (650, 1150, .88))), scene_kw=lambda t: dict(lit=1, beam=-.3 + t * .5, town=min(1, t / 2)),
    res=1.25, size="WS 拉远", desc="街道和整座港口的窗户一扇扇亮起；镜头拉到全景。")
# ---------------- line 22: 塔下，七百个工匠举起灯笼，谁也没出声。
def crowd(n=10, seed=60, raise_t=.4, S0=120, y0=1830):
    out = []; r = np.random.default_rng(seed)
    for i in range(n):
        x = 420 + (i % 5) * 190 + r.uniform(-30, 30); row = i // 5
        S = S0 * (1 - .18 * row); y = y0 - row * 70
        rt = raise_t + r.uniform(0, .5)
        out.append(worker(x, y, S, HN[i % 3], COATS[i % 5], seed + i, ["joy", "neutral", "sad", "joy"][i % 4],
                          aR=[(0, .2), (rt, .35)], fR=[(0, .2), (rt, 2.6)], hR=[(0, "hold")], propR=[(0, (pp.LANTERN(1, .7), (0, 30), PI))], tilt=[(0, -.08)]))
    return out[::-1]
add(103.00, 105.10, tower_base, cam((0, (700, 1500, .95)), (2.1, (700, 1350, 1.0))), actors=crowd(),
    scene_kw=lambda t: dict(lit=1, door=0, crowd_glow=min(1, t)), res=1.1, size="WS", react=True,
    desc="塔底挤满工匠，一个接一个把灯笼举过头顶，暖光连成一片。")
add(105.10, 107.70, tower_base, cam((0, (720, 1400, 1.6)), (2.6, (760, 1390, 1.75))),
    actors=[worker(560, 1880, 210, "w2", COATS[1], 71, "joy", aR=[(0, .35)], fR=[(0, 2.6)], hR=[(0, "hold")], propR=[(0, (pp.LANTERN(1, .7), (0, 30), PI))]),
            A("ai", 200, 900, 1890, seed=72, expr=[(0, "sad|nohat"), (1.2, "joy|nohat")], tilt=[(0, -.1)], aL=[(0, .15)], fL=[(0, -1.5)], hL=[(0, "hold")],
              propL=[(0, (pp.BOWLER(), (0, 40), PI / 2))]),
            worker(1080, 1880, 190, "w3", COATS[2], 73, "neutral", aR=[(0, .35)], fR=[(0, 2.6)], hR=[(0, "hold")], propR=[(0, (pp.LANTERN(1, .7), (0, 30), PI))])],
    scene_kw=lambda t: dict(lit=1, crowd_glow=1), res=1.6, blur=3, size="MCU", react=True, desc="人群特写：工匠们仰头笑着，眼里有泪光；矮董事帽子捏在手里，也跟着抬头。")
# ---------------- line 23: 董事会收得走他的钥匙。
add(107.70, 110.60, tabletop, cam((0, (650, 1350, 1.2)), (2.9, (680, 1500, 1.7))), scene_kw=lambda t: dict(kind="board"),
    props=[P(pp.KEY(), x=[(0, 700)], y=[(0, 1520)], rot=[(0, .1)], s=[(0, 1.3)])], blur=7, size="INS", desc="插入：空会议室里，那把钥匙孤零零躺在桌上；灰尘飘过，镜头缓推。")
# ---------------- line 24: 收不走跟着他的光。
add(110.60, 113.40, gallery, cam((0, (620, 1200, 1.7)), (2.8, (620, 1150, 1.95))),
    actors=[A("ge", 300, 600, 1840, seed=18, expr=[(0, "neutral"), (.6, "joy")], look=[(0, .5)], turn=[(0, .25), (1.2, .5)], tilt=[(0, 0), (.6, -.06)])],
    scene_kw=lambda t: dict(lit=1, glow=1, beam=-.6 + t * .5), res=1.9, blur=2.5, size="CU", desc="特写：葛铜在灯光里转过脸，笑得眼睛眯成一条缝。")
add(113.40, 120.00, lighthouse_night, cam((0, (600, 900, 1.15)), (6.6, (650, 1150, .86))), scene_kw=lambda t: dict(lit=1, beam=-1.0 + t * .45, town=1),
    fx=fade_out(5.2, 1.4), res=1.2, size="WS 拉远", desc="尾声：灯塔光束扫过整座雾港，镜头拉远，收黑。", sfx=[(0, "swell")])

SHOTS = SH
