import sys
from bodies import *; from heads import head; from props import *; from scenes import *; from render import *
from pal import *
OUT = sys.argv[1] if len(sys.argv) > 1 else "../out"
F = 'font-family="WenQuanYi Zen Hei"'
ZH = dict(neutral="中性", blink="眨眼", angry="愤怒", smug="得意", shock="震惊", sad="悲伤", fear="恐惧", joy="喜悦")
def txt(x, y, s, size=34, col=INK, anchor="start", weight="normal"):
    return f'<text x="{x}" y="{y}" {F} font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'
def title(s, sub):
    return txt(70, 110, s, 64, BRICK_D, weight="bold") + txt(70, 165, sub, 30, FINE) + ink([(70, 190), (1730, 194)], 4, INK, 9, taper=.1)
def head_row(cn, exprs, x0, y, S, dx):
    s = ""
    for i, e in enumerate(exprs):
        s += head(cn, e, x0 + i * dx, y, S) + txt(x0 + i * dx, y + S * 1.02, ZH[e], 28, FINE, "middle")
    return s

# ---- page 1: 葛铜
b = title("角色 · 葛铜（主角）", "雾港灯坊创始人，六十多岁。巨型体格，奶油色刺状大胡子，额头上的黄铜护目镜是他的标志。")
fig, _ = figure("ge", 380, 1500, 300, "neutral", armL=(.12, .25), armR=(.1, .35), handL="open", handR="fist")
b += fig
b += txt(380, 1580, "全身 · 中性站姿", 30, FINE, "middle")
b += head_row("ge", ["neutral", "blink", "angry"], 900, 420, 230, 320)
b += head_row("ge", ["smug", "shock", "sad"], 900, 820, 230, 320)
b += head_row("ge", ["joy"], 900, 1220, 230, 320)
b += txt(1300, 1150, "剪影识别点：", 30, BRICK_D) + txt(1300, 1195, "· 护目镜 + 秃顶两侧白发", 26, FINE) + txt(1300, 1235, "· 奶油色刺边大胡子", 26, FINE) + txt(1300, 1275, "· 钴蓝工装 + 有烧痕的皮围裙", 26, FINE) + txt(1300, 1315, "· 卷起的袖子，汗毛前臂", 26, FINE)
for i, p in enumerate(["open", "fist", "point", "hold"]):
    b += hand(170 + i * 420, 1840, 170, -1.57, p, True, seed=i) + hand(330 + i * 420, 1840, 170, -1.57, p, False, seed=i + 7, flip=-1)
b += txt(900, 1990, "手：亮手 / 暗手 · 张开、握拳、指、托", 28, FINE, "middle")
rasterize(svg_doc(b, 1800, 2050, CREAM), f"{OUT}/sheet1_getong.png")

# ---- page 2: three directors
b = title("角色 · 董事会三人", "胖董事（拍桌子）· 瘦董事（数金币）· 矮董事（念解职书，后来反水）。体型：巨大 / 瘦长 / 矮小。")
f1, h1 = figure("pang", 300, 1050, 230, "smug", armL=(.2, .4), armR=(.5, 1.7), handR="fist", ring=True)
f2, h2 = figure("shou", 900, 1050, 210, "neutral", armL=(.1, .3), armR=(.3, 1.6), handR="hold")
f3, h3 = figure("ai", 1460, 1050, 220, "neutral", armL=(.2, 1.9), armR=(.2, 1.9), handL="hold", handR="hold")
b += f1 + f2 + coin(h2["handR"][0] + 30, h2["handR"][1] - 40, 22) + f3 + paper(1460, h3["top"] + 120, 180, 130, 0, kind="dismiss")
for x, n in ((300, "胖董事"), (900, "瘦董事"), (1460, "矮董事")):
    b += txt(x, 1110, n, 34, BRICK_D, "middle", "bold")
b += txt(90, 1300, "胖董事", 30, BRICK_D) + head_row("pang", ["neutral", "blink", "angry", "smug", "shock"], 330, 1380, 170, 300)
b += txt(90, 1640, "瘦董事", 30, BRICK_D) + head_row("shou", ["neutral", "blink", "angry", "smug", "shock"], 330, 1720, 165, 300)
b += txt(90, 1990, "矮董事", 30, BRICK_D) + head_row("ai", ["neutral", "blink", "angry", "smug", "shock"], 330, 2080, 170, 300)
b += head_row("ai", ["sad", "fear"], 330, 2400, 170, 300)
b += txt(960, 2410, "矮董事额外：悲伤（第13句认错）、恐惧", 28, FINE)
rasterize(svg_doc(b, 1800, 2620, CREAM), f"{OUT}/sheet2_board.png")

# ---- page 3: manager, workers, props, palette
b = title("角色 · 新掌柜 / 工匠群众 · 道具 · 锁定配色", "群众用同样的墨线，细节更少（只有中性/眨眼/震惊/喜悦）。")
f4, _ = figure("xin", 220, 900, 200, "fear", armL=(.2, .5), armR=(.4, 1.6), handR="point")
b += f4 + txt(220, 950, "新掌柜", 32, BRICK_D, "middle", "bold")
b += head_row("xin", ["neutral", "blink", "angry", "smug", "shock"], 520, 330, 150, 260)
for i, (hn, coat) in enumerate((("w1", None), ("w2", (BRICK_L, BRICK)), ("w3", (AMBER_D, BRICK_D)))):
    f, _ = figure("worker", 700 + i * 360, 1000, 160, ["neutral", "shock", "joy"][i], armL=(.15, .3), armR=(.15, .3), head_name=hn, coat=coat)
    b += f
b += txt(1060, 1050, "工匠群众（三种头 × 换色）", 28, FINE, "middle")
# props
py = 1260
b += txt(70, py - 40, "道具（脚本里的每个名词）", 34, BRICK_D, weight="bold")
b += key(110, py + 90, .9, -.2) + txt(200, py + 230, "钥匙", 26, FINE, "middle")
b += coin(420, py + 60, 30) + coin(470, py + 90, 30) + coin(440, py + 130, 30, tilt=.5) + txt(450, py + 230, "金币", 26, FINE, "middle")
b += paper(660, py + 90, 200, 240, -.08, kind="dismiss") + txt(660, py + 250, "解职书", 26, FINE, "middle")
b += paper(910, py + 90, 200, 240, .06, kind="petition", sigs=40) + txt(910, py + 250, "联名信", 26, FINE, "middle")
b += matchbox(1060, py + 120) + match(1100, py + 110, -1.0, 150, 1.0, 0) + match(1170, py + 120, -1.3, 120, 0, burnt=True) + txt(1150, py + 250, "火柴", 26, FINE, "middle")
b += lantern(1400, py + 100, 1.2, 1) + lantern(1580, py + 100, 1.2, 0, 561) + txt(1490, py + 250, "灯笼 亮/灭", 26, FINE, "middle")
b += carriage(480, 2010, .75) + txt(480, 2050, "对岸商会的马车", 26, FINE, "middle")
# palette
px, pyy = 1060, 1600
b += txt(px, pyy - 20, "锁定配色（5 基色）", 34, BRICK_D, weight="bold")
rows = [("钴蓝", COB_D, COB, COB_L), ("鲑鱼肤色", SKIN_D, SKIN, SKIN_L), ("奶油", CREAM_D, CREAM, CREAM_L), ("灯火琥珀", AMBER_D, AMBER, AMBER_L), ("砖红", BRICK_D, BRICK, BRICK_L)]
for i, (n, a, m, l) in enumerate(rows):
    y = pyy + 20 + i * 78
    for j, c in enumerate((a, m, l)):
        b += shape(rect(px + j * 95, y, px + j * 95 + 85, y + 62), c, 900 + i * 3 + j, 3)
    b += txt(px + 300, y + 42, f"{n}  {m}", 28, INK)
y = pyy + 20 + 5 * 78
for j, (c, n) in enumerate(((INK, "墨线 #170b08"), (FINE, "细线 #4d140a"), (LAV, "眼白/雾 淡紫"), (NIGHT_PINK, "夜光 粉"))):
    b += shape(rect(px + j * 175, y, px + j * 175 + 60, y + 50), c, 950 + j, 3) + txt(px + j * 175, y + 80, n, 20, INK)
rasterize(svg_doc(b, 1800, 2160, CREAM), f"{OUT}/sheet3_cast_props.png")

# ---- page 4: locations
b = title("场景（四层：天空 / 远 / 中 / 近）", "夜：粉色光 + 钴蓝阴影 + 柔光月。室内：窗口暖光扫过冷色房间。光影都是两色平涂、硬边斜切。")
specs = [("A 灯塔 · 夜（点灯）", lighthouse_night(2, 1, -.3)), ("B 董事会议室", boardroom(2)), ("C 灯坊工坊", workshop(2)), ("D 雾港 · 灯一盏盏熄灭", harbor_fog(2, .5, .4))]
for i, (n, L) in enumerate(specs):
    x = 90 + (i % 2) * 830; y = 240 + (i // 2) * 1300
    b += f'<g transform="translate({x},{y}) scale(0.62)"><svg width="1080" height="1920" viewBox="0 0 1080 1920">{compose(L)}</svg></g>'
    b += ink(densify(rect(x, y, x + 670, y + 1190)), 5, INK, 990 + i, taper=.02, closed=True)
    b += txt(x, y + 1240, n, 32, BRICK_D, weight="bold")
rasterize(svg_doc(b, 1800, 2860, CREAM), f"{OUT}/sheet4_locations.png")
print("ok")
