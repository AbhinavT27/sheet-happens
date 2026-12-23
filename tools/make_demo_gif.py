#!/usr/bin/env python3
"""Build assets/demo.gif from the real screenshot run (samples/trip-costs-screenshot.png -> tests/runs/screenshot.md). Needs Pillow."""
import re
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H, PAD = 900, 560, 26
BG, INK, HEAD, RED, GREEN, MUTED = (246, 250, 247), (30, 34, 32), (22, 92, 60), (176, 48, 40), (22, 110, 70), (112, 120, 116)
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
f, fb, fh, fs, fm = (ImageFont.truetype(SANS, 17), ImageFont.truetype(BOLD, 17), ImageFont.truetype(BOLD, 24),
                     ImageFont.truetype(SANS, 14), ImageFont.truetype(MONO, 16))
PILL = "Sheet Happens  |  messy table in, clean CSV + what's off out"


def clean(s):
    s = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]", "", s)
    return s.replace("**", "").replace("*", "").replace("`", "").strip()


def base(title):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 46], fill=HEAD)
    d.text((PAD, 12), PILL, font=fb, fill=(255, 255, 255))
    if title:
        d.text((PAD, 60), title, font=fh, fill=HEAD)
    return im, d


def text_frame(title, lines, mono=False, foot="Made-up sample data. Real run of the skill."):
    im, d = base(title)
    y = 102
    for color, bold, text in lines:
        for i, part in enumerate(textwrap.wrap(clean(text), 80 if not mono else 86) or [""]):
            if y > H - 50:
                break
            d.text((PAD, y), part, font=fm if mono else (fb if bold and i == 0 else f), fill=color)
            y += 22
        y += 3
    d.text((PAD, H - 28), foot, font=fs, fill=MUTED)
    return im


def main():
    run = (ROOT / "tests" / "runs" / "screenshot.md").read_text()
    im, d = base(None)
    shot = Image.open(ROOT / "samples" / "trip-costs-screenshot.png").convert("RGB")
    shot.thumbnail((W - 2 * PAD, H - 110))
    im.paste(shot, ((W - shot.width) // 2, 56))
    d.text((PAD, H - 34), "\"can you clean this up and tell us who owes who?\"", font=fb, fill=INK)
    frames, dur = [im], [3800]
    look = re.search(r"🚩 Look at these\n(.*?)\n####", run, re.S).group(1)
    items = [l for l in look.strip().splitlines() if re.match(r"^\d\.", l)]
    frames.append(text_frame("What's off", [(RED if i == 0 else INK, False, l) for i, l in enumerate(items)])); dur.append(8000)
    csvb = re.search(r"```csv\n(.*?)```", run, re.S).group(1).strip().splitlines()
    frames.append(text_frame("Clean CSV (blurry cell left blank, not guessed)", [(GREEN, False, l) for l in csvb], mono=True)); dur.append(5000)
    owe = [l for l in run.splitlines() if re.search(r"owes|is owed|÷|pays Jess", l)]
    frames.append(text_frame("Who owes who (first pass)", [(INK, False, l) for l in owe[:6]]
                             + [(MUTED, False, "It says this changes once the groceries amount and the dinner question are settled.")])); dur.append(6500)
    out = ROOT / "assets" / "demo.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=dur, loop=0, optimize=True)
    frames[1].save(ROOT / "assets" / "demo-findings-frame.png")
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main()
