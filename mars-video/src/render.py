"""python render.py <scene> <duration> <outdir> [--w 720] [--samples 20] [--frames a:b:step] [--times 0.5,2]"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, lib, scenes
p = argparse.ArgumentParser(); p.add_argument("scene"); p.add_argument("dur", type=float); p.add_argument("out")
p.add_argument("--w", type=int, default=720); p.add_argument("--samples", type=int, default=20)
p.add_argument("--frames"); p.add_argument("--times"); p.add_argument("--threads", type=int, default=0)
a = p.parse_args()
s = lib.reset(a.w, a.w * 16 // 9, a.samples)
if a.threads: s.render.threads_mode = "FIXED"; s.render.threads = a.threads
up = scenes.SCENES[a.scene]()
n = round(a.dur * lib.FPS)
fr = range(n)
if a.times: fr = [min(n - 1, round(float(x) * lib.FPS)) for x in a.times.split(",")]
elif a.frames: fr = range(n)[slice(*[int(x) if x else None for x in a.frames.split(":")])]
os.makedirs(a.out, exist_ok=True)
for f in fr:
    path = f"{a.out}/{f:04d}.jpg"
    if os.path.exists(path) and not a.times: continue
    t0 = time.time(); s.frame_set(f); up(f / lib.FPS, a.dur)
    s.cycles.seed = f
    s.render.filepath = path + ".tmp.jpg"; bpy.ops.render.render(write_still=True); os.replace(path + ".tmp.jpg", path)
    print(f"FRAME {a.scene} {f} {time.time() - t0:.1f}s", flush=True)
