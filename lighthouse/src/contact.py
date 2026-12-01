import sys, os, time
from multiprocessing import Pool
OUT = "/home/user/oviswang/lighthouse/out/stills"; os.makedirs(OUT, exist_ok=True)
KEYT = {"S04": .45, "S13": .45, "S06": .3, "S20": .8, "S46": .7, "S47": .7, "S54": .4, "S31": .5}  # optional per-shot still time override (fraction)
def still(i):
    import shots, engine
    s = shots.SHOTS[i]
    f = KEYT.get(s.id, .62)
    t = s.dur * f
    t0 = time.time()
    img = engine.final_frame(s, t)
    img.save(f"{OUT}/{s.id}.png")
    return s.id, round(time.time() - t0, 1)
if __name__ == "__main__":
    import shots
    ids = [int(a) for a in sys.argv[1:]] or range(len(shots.SHOTS))
    with Pool(4) as p:
        for r in p.imap_unordered(still, ids): print(*r, flush=True)
