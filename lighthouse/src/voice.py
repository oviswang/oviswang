"""Synthesize narration, lay out pauses to 120 s, and produce per-chunk subtitle timing."""
import sys, subprocess, wave, json, numpy as np, re
sys.path.insert(0, '.')
from script_lines import LINES
V = '/tmp/claude-0/-home-user-oviswang/d728df5a-749e-554e-a8bc-78e02ac43a61/scratchpad/piper/v/vits-piper-zh_CN-huayan-medium'
A = '/home/user/oviswang/lighthouse/audio'
TTS_FIX = {"数金币": "暑金币", "划亮": "华亮"}   # polyphone fixes (TTS input only)
LS = 1.25
# pause AFTER each line (s); beats get longer holds
GAP = [round(g * 1.1, 2) for g in [1.0, .6, .9, 1.3, .8, .6, 1.4, 1.2, 1.1, .6, .7, 1.4, .7, 1.3, .7, 1.4, .8, 1.4, 1.3, 1.6, 1.9, 1.2, 1.6, .9]]
INTRO = .7
TOTAL = 120.0
SR = 22050
segs = []; t = INTRO; audio = [np.zeros(int(INTRO * SR), np.int16)]
for i, l in enumerate(LINES):
    tl = l
    for a, b in TTS_FIX.items(): tl = tl.replace(a, b)
    f = f'{A}/l{i:02d}.wav'
    subprocess.run(['python3', '-m', 'piper', '-m', f'{V}/zh_CN-huayan-medium.onnx', '-c', f'{V}/zh_CN-huayan-medium.onnx.json',
                    '--length-scale', str(LS), '-f', f], input=tl.encode(), check=True, capture_output=True)
    w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    # trim leading/trailing silence
    nz = np.where(np.abs(x) > 300)[0]; x = x[max(0, nz[0] - 200): nz[-1] + 400]
    du = len(x) / SR
    segs.append(dict(i=i, text=l, start=round(t, 3), end=round(t + du, 3)))
    audio.append(x); t += du
    if i < len(GAP):
        audio.append(np.zeros(int(GAP[i] * SR), np.int16)); t += GAP[i]
tail = TOTAL - t
audio.append(np.zeros(int(max(tail, 0) * SR), np.int16))
y = np.concatenate(audio)
with wave.open(f'{A}/narration.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
# ---- subtitle chunks: 1-3 words (jieba), split at punctuation, <= 6 chars; timing proportional to char weight
from script_lines import SUBS
PUN = "，。：；、——！？"
chunks = []
for s_, sub in zip(segs, SUBS):
    groups = sub.split("/")
    assert "".join(groups).replace("——", "") == "".join(ch for ch in s_["text"] if ch not in "，。：；、！？").replace("——", ""), (sub, s_["text"])
    # weight: chars + pause weight where source has punctuation after the chunk
    weights = []; pos = 0; src = s_["text"]
    for g in groups:
        k = src.find(g.replace("——", ""), pos); pos = k + len(g.replace("——", ""))
        p = pos < len(src) and src[pos] in PUN
        weights.append(len(g) + (1.4 if p else 0))
    dur = s_["end"] - s_["start"]; tot = sum(weights); tt = s_["start"]
    for g, wgt in zip(groups, weights):
        d = dur * wgt / tot
        chunks.append(dict(line=s_["i"], text=g, start=round(tt, 3), end=round(tt + d, 3)))
        tt += d
json.dump(dict(lines=segs, chunks=chunks, total=TOTAL, speech_end=round(t, 2)), open(f'{A}/timeline.json', 'w'), ensure_ascii=False, indent=1)
print("speech ends", round(t, 2), "tail", round(tail, 2), "chunks", len(chunks))
for s in segs: print(f'{s["i"]:2d} {s["start"]:6.2f}-{s["end"]:6.2f} {s["text"]}')
