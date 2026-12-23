#!/usr/bin/env python3
"""Draw samples/trip-costs-screenshot.png: a made-up spreadsheet photo with messy cells. Needs Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ROWS = [["Date", "What", "Who paid", "Cost"],
        ["Mar 14", "Airbnb (3 nights)", "Jess", "$642.00"],
        ["Mar 14", "Gas", "Omar", "58.20"],
        ["Mar 15", "Groceries", "Kai", "$87.45"],
        ["Mar 15", "Surf lesson x4", "Jess", "$240"],
        ["Mar 16", "Dinner", "omar", "$112.30"],
        ["Mar 16", "Dinner", "Omar", "$112.30"],
        ["Mar 17", "Gas", "Kai", "$61.75"],
        ["", "TOTAL", "", "$1,201.70"]]


def main():
    cw = [150, 290, 170, 170]
    rh = 54
    W, H = sum(cw) + 80, rh * len(ROWS) + 120
    im = Image.new("RGB", (W, H), (250, 250, 250))
    d = ImageDraw.Draw(im)
    d.text((40, 24), "Spring Break 2026 - who paid what", font=ImageFont.truetype(BOLD, 24), fill=(30, 30, 30))
    y0 = 80
    for i, row in enumerate(ROWS):
        x = 40
        for j, cell in enumerate(row):
            fill = (225, 235, 250) if i == 0 else (255, 255, 255)
            d.rectangle([x, y0 + i * rh, x + cw[j], y0 + (i + 1) * rh], fill=fill, outline=(190, 190, 190))
            f = ImageFont.truetype(BOLD if i == 0 or cell == "TOTAL" else SANS, 21)
            d.text((x + 12, y0 + i * rh + 15), cell, font=f, fill=(25, 25, 25))
            x += cw[j]
    # a smudge over one cost cell, like a thumb on a photo
    sx, sy = 40 + sum(cw[:3]), y0 + 3 * rh
    patch = im.crop((sx + 4, sy + 4, sx + cw[3] - 4, sy + rh - 4)).filter(ImageFilter.GaussianBlur(7))
    im.paste(patch, (sx + 4, sy + 4))
    d.text((W - 210, H - 30), "sample (made-up data)", font=ImageFont.truetype(SANS, 15), fill=(150, 150, 150))
    im.save(ROOT / "samples" / "trip-costs-screenshot.png")
    print("drew samples/trip-costs-screenshot.png")


if __name__ == "__main__":
    main()
