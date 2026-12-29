"""python voice.py <model.onnx> <speaker id> <outdir> [length_scale] [scene,scene...]
Synthesises script.json line by line; writes <scene>.wav and words.json (exact word times from the model's own alignment)."""
import json, os, sys, wave
import numpy as np
from piper_tts import PiperVoice, SynthesisConfig
here = os.path.dirname(os.path.abspath(__file__))
model, spk, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; ls = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
only = sys.argv[5].split(",") if len(sys.argv) > 5 else None
os.makedirs(out, exist_ok=True); v = PiperVoice.load(model, include_alignments=True); sr = v.config.sample_rate; res = json.load(open(f"{out}/words.json")) if only else {}
for line in json.load(open(f"{here}/script.json")):
    if only and line["scene"] not in only: continue
    pcm, words, t = [], [], 0.0
    for c in v.synthesize(line["text"], SynthesisConfig(speaker_id=spk, length_scale=ls, noise_scale=.6, noise_w_scale=.7), include_alignments=True):
        a = c.audio_float_array; tt = t; cur = None
        for p in c.phoneme_alignments:
            d = p.num_samples / sr
            if p.phoneme == " ":
                if cur: words.append(cur); cur = None
            elif p.phoneme not in "^$_" and (p.phoneme.isalpha() or cur):
                if cur is None: cur = [tt, tt + d]
                elif p.phoneme not in ".,!?:;—-–": cur[1] = tt + d
            tt += d
        if cur: words.append(cur)
        pcm.append(a); t += len(a) / sr; gap = np.zeros(int(sr * .16), np.float32); pcm.append(gap); t += .16
    x = np.concatenate(pcm); w = wave.open(f"{out}/{line['scene']}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(x, -1, 1) * 32000).astype(np.int16).tobytes()); w.close()
    tok = [z for z in line["text"].split() if any(ch.isalnum() for ch in z)]
    res[line["scene"]] = dict(dur=len(x) / sr, words=[[a, b] for a, b in words], tokens=tok); print(line["scene"], round(len(x) / sr, 2), len(words), len(tok))
json.dump(res, open(f"{out}/words.json", "w"), ensure_ascii=False, indent=1); print("TOTAL", round(sum(r["dur"] for r in res.values()), 1))
