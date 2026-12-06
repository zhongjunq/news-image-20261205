"""Compose entry.png: a one-page newspaper front page summing up the world
news of Saturday 5 December 2026.

Build tool only (run once, here, to produce entry.png). The entry program
itself is main.py, which only copies the finished image.

Layout (1024 x 1024):
  masthead with the date, a hero panel for the day's biggest science story
  (artwork generated for this entry), then six cards for the other stories.
All lettering is drawn with DejaVu fonts, so nothing can come out garbled.
"""

import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
CARD = (255, 253, 247)
INK = (26, 26, 26)
MUTED = (90, 84, 72)
RULE = (200, 192, 172)
RED = (163, 22, 33)
NAVY = (31, 58, 95)
GOLD = (146, 104, 12)
GREEN = (34, 110, 72)
TEAL = (14, 110, 120)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning lines that fit max_w pixels."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for word in words:
            trial = f"{cur} {word}".strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def fit_font(draw, text, path, size, max_w):
    """Largest font size at or below `size` for which `text` fits max_w."""
    while size > 10:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 1
    return font(path, 10)


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, leading):
    lines = wrap(draw, text, fnt, max_w)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- icons
def icon_jet(d, x, y, s, color):
    # Simple jet in side profile, nose pointing right.
    d.polygon([(x, y + s * 0.48), (x + s * 0.82, y + s * 0.48),
               (x + s * 0.98, y + s * 0.55), (x + s * 0.82, y + s * 0.62),
               (x, y + s * 0.62)], fill=color)
    d.polygon([(x + s * 0.38, y + s * 0.55), (x + s * 0.58, y + s * 0.55),
               (x + s * 0.48, y + s * 0.88), (x + s * 0.32, y + s * 0.88)],
              fill=color)
    d.polygon([(x + s * 0.06, y + s * 0.50), (x + s * 0.20, y + s * 0.50),
               (x + s * 0.14, y + s * 0.18), (x + s * 0.04, y + s * 0.18)],
              fill=color)


def icon_marble(d, x, y, s, color):
    # A ballot drum with a marble dropping in.
    d.rounded_rectangle([x + s * 0.15, y + s * 0.3, x + s * 0.85, y + s * 0.95],
                        radius=4, outline=color, width=3)
    d.line([x + s * 0.15, y + s * 0.48, x + s * 0.85, y + s * 0.48],
           fill=color, width=3)
    d.ellipse([x + s * 0.38, y, x + s * 0.62, y + s * 0.24], fill=color)


def icon_wave(d, x, y, s, color):
    # Three wave crests.
    for i, yy in enumerate((0.30, 0.52, 0.74)):
        d.arc([x, y + s * yy, x + s, y + s * (yy + 0.42)], start=180, end=360,
              fill=color, width=4)


def icon_coin(d, x, y, s, color):
    d.ellipse([x, y, x + s, y + s], fill=(247, 183, 49), outline=color, width=3)
    d.text((x + s * 0.5, y + s * 0.5), "\u20bf", font=font(SANS_B, int(s * 0.58)),
           fill=color, anchor="mm")


def icon_star(d, x, y, s, color):
    # Five-point star.
    import math
    cx, cy, r = x + s / 2, y + s / 2, s / 2
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


def icon_globe(d, x, y, s, color):
    d.ellipse([x, y, x + s, y + s], outline=color, width=3)
    d.ellipse([x + s * 0.28, y, x + s * 0.72, y + s], outline=color, width=2)
    d.line([x, y + s * 0.5, x + s, y + s * 0.5], fill=color, width=2)


ICONS = {"jet": icon_jet, "marble": icon_marble, "wave": icon_wave,
         "coin": icon_coin, "star": icon_star, "globe": icon_globe}

# ---------------------------------------------------------------- stories
CARDS = [
    dict(tag="MIDDLE EAST", color=RED, icon="jet",
         head="Jet down near Hormuz; Iran blames friendly fire",
         body="A US F-16 crashed off Oman; its pilot was rescued by a drone "
              "boat. Tehran says a second US jet shot it down."),
    dict(tag="AFRICA", color=GREEN, icon="marble",
         head="Gambia votes \u2014 with marbles",
         body="President Barrow seeks a third term as 1.1 million voters drop "
              "marbles into drums to pick the next president."),
    dict(tag="ASIA", color=TEAL, icon="wave",
         head="Water cannon in the South China Sea",
         body="China says it used water cannon to drive off a Philippine coast "
              "guard ship near a Chinese research vessel."),
    dict(tag="MARKETS", color=GOLD, icon="coin",
         head="Bitcoin plunges 13.8% to $41,399",
         body="The world\u2019s biggest cryptocurrency tumbled sharply on "
              "Saturday in a broad sell-off."),
    dict(tag="EUROPE", color=NAVY, icon="star",
         head="Spy chief: 600,000 Russian troops killed",
         body="Britain\u2019s MI6 head puts Russia\u2019s dead in Ukraine above "
              "600,000, with total casualties past 1.6 million."),
    dict(tag="ALSO TODAY", color=MUTED, icon="globe",
         head="Also today",
         body="OpenAI and Anthropic rush safeguards against AI attacks on "
              "encryption; England and Iceland reach the Women\u2019s World Cup."),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Outer frame.
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=2)
    d.rectangle([14, 14, W - 15, H - 15], outline=RULE, width=1)

    # ---- Masthead ------------------------------------------------------
    d.text((W // 2, 28), "THE WORLD IN ONE DAY",
           font=font(SERIF, 54), fill=INK, anchor="mt")
    d.line([60, 94, W - 60, 94], fill=INK, width=2)
    d.text((W // 2, 104), "SATURDAY 5 DECEMBER 2026",
           font=font(SANS_B, 33), fill=RED, anchor="mt")
    d.text((W // 2, 142), "Six stories from Saturday, around the world",
           font=font(SERIF_REG, 18), fill=MUTED, anchor="mt")

    # ---- Hero panel ----------------------------------------------------
    hx0, hy0, hx1, hy1 = 28, 170, W - 28, 480
    hero = Image.open("assets/media-generation-asteroid-hero-0-40d83a11-22d5-408e-ba30-143aa9ed67f4.webp").convert("RGB")
    # Scale to panel width, crop vertically around the spacecraft (~45% down).
    scale = (hx1 - hx0) / hero.width
    hero = hero.resize((hx1 - hx0, int(hero.height * scale)), Image.LANCZOS)
    top = int(hero.height * 0.45) - (hy1 - hy0) // 2
    top = max(0, min(top, hero.height - (hy1 - hy0)))
    hero = hero.crop((0, top, hx1 - hx0, top + (hy1 - hy0)))
    img.paste(hero, (hx0, hy0))
    d.rectangle([hx0, hy0, hx1, hy1], outline=INK, width=2)

    # Caption band over the hero's lower part.
    band_h = 104
    band = Image.new("RGBA", (hx1 - hx0, band_h), (10, 10, 14, 225))
    img.paste(band, (hx0, hy1 - band_h), band)
    bx = hx0 + 20
    by = hy1 - band_h + 12
    d.text((bx, by), "SPACE  \u00b7  CHINA", font=font(SANS_B, 17), fill=(255, 190, 90))
    head = "Probe grabs rock from a spinning asteroid"
    d.text((bx, by + 26), head,
           font=fit_font(d, head, SERIF, 37, hx1 - hx0 - 40),
           fill=(255, 255, 255))
    sub = ("Tianwen-2 samples Kamo\u02bboalewa, the smallest body ever "
           "sampled; samples due home in 2027.")
    d.text((bx, by + 72), sub,
           font=fit_font(d, sub, SANS, 19, hx1 - hx0 - 40),
           fill=(225, 225, 225))

    # ---- Story cards ---------------------------------------------------
    gx0, gy0 = 28, 494
    cw, ch, gap = 478, 158, 10
    for i, card in enumerate(CARDS):
        cx = gx0 + (i % 2) * (cw + gap)
        cy = gy0 + (i // 2) * (ch + gap)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD, outline=RULE, width=1)
        d.rectangle([cx, cy, cx + 6, cy + ch], fill=card["color"])
        # Icon + kicker.
        ICONS[card["icon"]](d, cx + 20, cy + 10, 26, card["color"])
        d.text((cx + 56, cy + 10), card["tag"], font=font(SANS_B, 16),
               fill=card["color"])
        # Headline (up to 2 lines) and body (up to 3 lines).
        y = draw_wrapped(d, cx + 20, cy + 40, card["head"],
                         font(SERIF, 24), cw - 40, INK, 28)
        draw_wrapped(d, cx + 20, y + 4, card["body"],
                     font(SANS, 16), cw - 40, (60, 56, 48), 20)

    out = "entry.png"
    img.save(out, "PNG", optimize=True)
    print(f"saved {out}: {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    build()
