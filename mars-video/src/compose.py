"""python compose.py <frames dir> <mix.wav> <out.mp4> [--sheet sheet.jpg]  Upscale, burn in captions, encode."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
here = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(f"{here}/timeline.json")); FPS = TL["fps"]; W, H = 1080, 1920
FONT = f"{here}/../assets/Rubik-Bold-kk.ttf"; YEL, WHT = (255, 222, 46, 255), (255, 255, 255, 255); cache = {}

def caption(c):
    """White bold words, *key words* in yellow, thick black outline and drop shadow; returns a tight RGBA."""
    if c in cache: return cache[c]
    runs, hot = [], False
    for part in c.split("*"):
        if part: runs.append((part, hot))
        hot = not hot
    size = 92
    while True:
        f = ImageFont.truetype(FONT, size); w = sum(f.getlength(t) for t, _ in runs)
        if w <= W - 150: break
        size -= 2
    st = round(size * .105); p = 40; im = Image.new("RGBA", (int(w) + 2 * p, size + 2 * p + 20)); base = p + int(size * .82)
    sh = Image.new("RGBA", im.size); d = ImageDraw.Draw(sh); x = p
    for t, _ in runs: d.text((x + 3, base + 9), t, font=f, fill=(0, 0, 0, 230), stroke_width=st, stroke_fill=(0, 0, 0, 230), anchor="ls"); x += f.getlength(t)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2))); d = ImageDraw.Draw(im); x = p
    for t, _ in runs: d.text((x, base), t, font=f, fill=(0, 0, 0, 255), stroke_width=st, stroke_fill=(0, 0, 0, 255), anchor="ls"); x += f.getlength(t)
    x = p
    for t, h in runs: d.text((x, base), t, font=f, fill=YEL if h else WHT, anchor="ls"); x += f.getlength(t)
    cache[c] = im; return im

def frame(shot, i, frames):
    im = Image.open(f"{frames}/{shot['scene']}/{i:04d}.jpg").convert("RGB")
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 2))
    t = shot["start"] + i / FPS
    for c, a, b in shot["caps"]:
        if a - .04 <= t < b - .04:
            k = min(1, (t - a + .06) / .11); s = .86 + .14 * k + .05 * (1 - abs(2 * k - 1)); cp = caption(c)
            if k < 1: cp = cp.resize((int(cp.width * s), int(cp.height * s)), Image.BICUBIC)
            im.paste(cp, ((W - cp.width) // 2, 1400 - cp.height // 2), cp)
    return im

if __name__ == "__main__":
    fr, wav, out = sys.argv[1:4]; ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    for s in TL["shots"]:
        for i in range(s["frames"]): ff.stdin.write(frame(s, i, fr).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
