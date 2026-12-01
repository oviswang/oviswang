from PIL import Image, ImageDraw, ImageFont
import shots
F = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 26)
F2 = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 19)
cols, tw, th = 9, 240, 427
rows = (len(shots.SHOTS) + cols - 1) // cols
pad, lab = 14, 64
W = cols * (tw + pad) + pad; H = rows * (th + lab + pad) + pad + 90
c = Image.new("RGB", (W, H), (242, 228, 196)); d = ImageDraw.Draw(c)
d.text((pad, 24), "联系表 · 54 个镜头（每镜一张代表静帧）· 1080×1920 · 120 秒", font=F, fill=(100, 23, 15))
for i, s in enumerate(shots.SHOTS):
    x = pad + (i % cols) * (tw + pad); y = 90 + (i // cols) * (th + lab + pad)
    im = Image.open(f"../out/stills/{s.id}.png").resize((tw, th), Image.LANCZOS)
    c.paste(im, (x, y))
    d.rectangle([x - 2, y - 2, x + tw + 1, y + th + 1], outline=(23, 11, 8), width=3)
    d.rectangle([x, y, x + 62, y + 34], fill=(23, 11, 8)); d.text((x + 6, y + 3), f"{i+1:02d}", font=F, fill=(255, 226, 26))
    d.text((x, y + th + 6), f"{s.t0:.1f}–{s.t1:.1f}s  {s.size}{'  ★反应' if s.react else ''}", font=F2, fill=(77, 20, 10))
    d.text((x, y + th + 32), s.desc[:12] + ("…" if len(s.desc) > 12 else ""), font=F2, fill=(23, 11, 8))
c.save("../out/contact_sheet.png")
# shot list (markdown)
L = ["# 分镜列表 · 灯塔（120 秒，54 镜）", "", "| # | 时间 | 景别 | 旁白/字幕 | 画面（主体·表情·动作·镜头） | 音效 |", "|---|---|---|---|---|---|"]
import json
TL = json.load(open("../audio/timeline.json"))
for i, s in enumerate(shots.SHOTS):
    subs = "/".join(c_["text"] for c_ in TL["chunks"] if s.t0 <= c_["start"] < s.t1)
    sfx = "、".join(n for _, n in s.sfx)
    L.append(f"| {i+1:02d} | {s.t0:.2f}–{s.t1:.2f} | {s.size}{' ★' if s.react else ''} | {subs} | {s.desc} | {sfx} |")
open("../out/shot_list.md", "w").write("\n".join(L) + "\n")
print(W, H)
