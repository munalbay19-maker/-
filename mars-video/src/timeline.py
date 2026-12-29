"""Turn words.json into shot lengths, animation cues (cues.json) and caption times (timeline.json)."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); FPS = 24
sc = json.load(open(f"{here}/script.json")); W = json.load(open(sys.argv[1] + "/words.json"))
LEAD, TAIL, END = .12, .10, 1.5
CUE = {"tea": dict(sign=(5, 0), pour=(8, 0), boil=(11, 0), freeze=(13, 0)), "xray": dict(flash=(1, .05)), "food": dict(lift=(2, .1)), "pipe": dict(burst=(2, 0), call=(4, 0))}
t, shots, cues = 0, [], {}
for l in sc:
    n = l["scene"]; w = W[n]; last = l is sc[-1]
    d = LEAD + w["dur"] - .16 + TAIL + (END if last else 0); fr = round(d * FPS); d = fr / FPS
    caps, i = [], 0
    for c in l["caps"]:
        k = sum(any(ch.isalnum() for ch in x) for x in c.replace("*", "").split())
        caps.append([c, i, i + k]); i += k
    assert i == len(w["words"]) == len(w["tokens"]), (n, i, len(w["words"]))
    ct = [[c, round(LEAD + w["words"][a][0], 3), 0] for c, a, b in caps]
    for x, y in zip(ct, ct[1:]): x[2] = y[1]
    ct[-1][2] = d if last else min(d, LEAD + w["words"][-1][1] + .25)
    cues[n] = {k: round(LEAD + w["words"][i][0] + o, 3) for k, (i, o) in CUE.get(n, {}).items()}
    shots.append(dict(scene=n, start=round(t, 4), dur=d, frames=fr, voice=round(t + LEAD, 4), caps=[[c, round(t + a, 3), round(t + b, 3)] for c, a, b in ct])); t += d
json.dump(cues, open(f"{here}/cues.json", "w"), indent=1); json.dump(dict(fps=FPS, total=t, shots=shots), open(f"{here}/timeline.json", "w"), ensure_ascii=False, indent=1)
for s in shots: print(s["scene"], s["frames"], round(s["dur"], 2), cues[s["scene"]])
print("total", round(t, 2), "s", sum(s["frames"] for s in shots), "frames")
