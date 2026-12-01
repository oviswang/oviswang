import sys, os, time, subprocess
from multiprocessing import Pool
VID = "/home/user/oviswang/lighthouse/out/shots"; os.makedirs(VID, exist_ok=True)
FPS = 30
def render(i):
    import shots, engine
    s = shots.SHOTS[i]
    f0, f1 = round(s.t0 * FPS), round(s.t1 * FPS)
    n = f1 - f0
    out = f"{VID}/{s.id}.mp4"
    if os.path.exists(out) and "--force" not in sys.argv: return s.id, 0, "skip"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), out + ".tmp.mp4"], stdin=subprocess.PIPE)
    sp = engine.Speckles(hash(s.id) % 9999)
    t0 = time.time()
    for k in range(n):
        img = engine.final_frame(s, k / FPS, sp)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    os.replace(out + ".tmp.mp4", out)
    return s.id, n, round((time.time() - t0) / n, 2)
if __name__ == "__main__":
    import shots
    ids = [int(a) for a in sys.argv[1:] if not a.startswith("--")] or list(range(len(shots.SHOTS)))
    ids.sort(key=lambda i: -shots.SHOTS[i].dur)   # longest first for load balance
    with Pool(4) as pool:
        for r in pool.imap_unordered(render, ids): print(*r, flush=True)
