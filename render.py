#!/usr/bin/env python3
"""Render the news-image-20261127 front page (1024x1024 PNG).

Original artwork drawn with Pillow only: flat vector-style panels, no
photos, no external assets. Run: python3 render.py  (writes entry.png).

Six stories, all happened or first reported on Friday 27 November 2026:
  1. Strait of Hormuz tanker mine strike (lead) - IRNA / Fars
  2. New Zealand final count, hung parliament - AP
  3. Nvidia Blackwell chips surface in Shanghai - Bloomberg
  4. Zelenskyy warns on Black Sea food exports - ANI
  5. Fashion brands shift $254m of orders out of Bangladesh - Reuters
  6. China stocks jump on state-support vow - Reuters / Xinhua
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 28                       # outer margin
GUT = 14                     # gutter
CW = W - 2 * M               # 968 content width

PAPER = (247, 243, 234)      # newsprint cream
INK = (26, 26, 26)
RED = (179, 32, 42)
BLUE = (31, 58, 95)
TEAL = (18, 92, 86)
GOLD = (198, 142, 32)
GREY = (90, 86, 78)
NAVY = (16, 28, 52)
SEA = (24, 68, 110)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


F_TITLE = font("DejaVuSans-Bold.ttf", 56)
F_DATE = font("DejaVuSans-Bold.ttf", 27)
F_KICK = font("DejaVuSans-Bold.ttf", 17)
F_HEAD = font("DejaVuSans-Bold.ttf", 30)
F_HEAD_SM = font("DejaVuSans-Bold.ttf", 25)
F_DECK = font("DejaVuSans.ttf", 19)
F_DECK_SM = font("DejaVuSans.ttf", 17)
F_SRC = font("DejaVuSans.ttf", 14)
F_FOOT = font("DejaVuSans.ttf", 14)
F_BIG = font("DejaVuSans-Bold.ttf", 34)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, label, color=RED):
    draw.text((x, y), label, font=F_KICK, fill=color)
    return y + 24


# ---------------------------------------------------------------- artwork
def art_hormuz(d, x, y, w, h):
    """Night strait: tanker, mine with spikes, orange blast."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    # moon
    d.ellipse([x + w - 64, y + 16, x + w - 24, y + 56], fill=(240, 230, 190))
    # sea
    d.rectangle([x, y + h - 74, x + w, y + h], fill=SEA)
    for i in range(5):
        wx = x + 16 + i * 78
        d.line([(wx, y + h - 52), (wx + 44, y + h - 52)], fill=(120, 170, 210), width=2)
    # tanker hull + containers
    hx, hy = x + 24, y + h - 118
    d.rectangle([hx, hy + 26, hx + 250, hy + 62], fill=(30, 30, 34))
    d.rectangle([hx + 250, hy + 34, hx + 292, hy + 62], fill=(120, 30, 30))
    for i, c in enumerate([(200, 120, 40), (60, 120, 90), (200, 120, 40)]):
        d.rectangle([hx + 14 + i * 62, hy - 6, hx + 66 + i * 62, hy + 26], fill=c)
    d.rectangle([hx + 296, hy - 2, hx + 318, hy + 62], fill=(200, 200, 200))
    # spiked mine in the water, right of the tanker
    mx, my, mr = x + w - 92, y + h - 46, 16
    for k in range(8):
        ang = k * math.pi / 4
        d.line([(mx + (mr - 2) * math.cos(ang), my + (mr - 2) * math.sin(ang)),
                (mx + (mr + 10) * math.cos(ang), my + (mr + 10) * math.sin(ang))],
               fill=(220, 220, 220), width=3)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(60, 60, 60),
              outline=(220, 220, 220), width=2)
    # explosion burst above the bow
    ex, ey = hx + 300, hy - 34
    for pts, c in [([(ex - 34, ey + 22), (ex - 6, ey - 34), (ex + 10, ey - 8),
                    (ex + 34, ey - 26), (ex + 26, ey + 22)], (255, 122, 26)),
                   ([(ex - 18, ey + 22), (ex - 2, ey - 14), (ex + 8, ey - 2),
                    (ex + 18, ey - 12), (ex + 14, ey + 22)], (255, 176, 32))]:
        d.polygon(pts, fill=c)
    # smoke
    for sx, sy, sr in [(ex - 8, ey - 44, 12), (ex + 10, ey - 58, 15), (ex + 26, ey - 40, 10)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(110, 105, 95))


def art_nz(d, x, y, w, h):
    """Ballot box over a hung-parliament seat chart: 65 / 58 / 7."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 228, 216))
    # ballot box
    bx, by = x + 14, y + 16
    d.rectangle([bx, by + 26, bx + 104, by + 96], fill=BLUE)
    d.polygon([(bx - 6, by + 30), (bx + 110, by + 30), (bx + 98, by + 6),
               (bx + 6, by + 6)], fill=(22, 44, 76))
    d.rectangle([bx + 38, by + 12, bx + 66, by + 20], fill=PAPER)
    d.rectangle([bx + 34, by - 8, bx + 70, by + 14], fill=(255, 255, 255),
                outline=INK, width=2)
    d.text((bx + 40, by + 46), "VOTE", font=font("DejaVuSans-Bold.ttf", 16),
           fill=(255, 255, 255))
    # seat bars
    bx2 = x + 14
    by2 = y + 118
    for label, n, col, bw in [("65", 65, BLUE, 96), ("58", 58, RED, 86),
                              ("7", 7, GOLD, 22)]:
        d.rectangle([bx2, by2, bx2 + bw, by2 + 12], fill=col)
        d.text((bx2 + bw + 6, by2 - 3), label, font=font("DejaVuSans-Bold.ttf", 13),
               fill=INK)
        by2 += 20


def art_nvidia(d, x, y, w, h):
    """Black AI chip with gold pins and circuit traces."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 20, 26))
    cx, cy = x + w // 2, y + h // 2 - 6
    # circuit traces
    for k in range(4):
        ty = y + 18 + k * 18
        d.line([(x + 12, ty), (cx - 34, ty)], fill=(90, 200, 120), width=2)
        d.ellipse([x + 8, ty - 3, x + 16, ty + 3], fill=(90, 200, 120))
    for k in range(3):
        tx = x + w - 20 - k * 20
        d.line([(tx, y + h - 16), (tx, cy + 34)], fill=(90, 200, 120), width=2)
    # chip body
    s = 74
    d.rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2],
                fill=(40, 44, 52), outline=GOLD, width=3)
    for i in range(5):
        px = cx - s // 2 + 6 + i * 15
        d.line([(px, cy - s // 2 - 10), (px, cy - s // 2)], fill=GOLD, width=3)
        d.line([(px, cy + s // 2), (px, cy + s // 2 + 10)], fill=GOLD, width=3)
    d.text((cx - 34, cy - 12), "GB300", font=font("DejaVuSans-Bold.ttf", 20),
           fill=(255, 255, 255))
    d.text((cx - 30, cy + 12), "AI CHIP", font=font("DejaVuSans-Bold.ttf", 13),
           fill=(140, 200, 150))


def art_zelenskyy(d, x, y, w, h):
    """Wheat stalks over blue sky, a grain ship on waves below."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 96, 140))
    # sun
    d.ellipse([x + w - 46, y + 12, x + w - 14, y + 44], fill=(255, 214, 90))
    # wheat stalks
    for sx in (x + 22, x + 52, x + 82):
        d.line([(sx, y + 30), (sx, y + 96)], fill=(240, 200, 90), width=3)
        for k in range(4):
            gy = y + 34 + k * 14
            d.ellipse([sx - 12, gy, sx - 2, gy + 10], fill=(240, 200, 90))
            d.ellipse([sx + 2, gy, sx + 12, gy + 10], fill=(240, 200, 90))
        d.ellipse([sx - 5, y + 22, sx + 5, y + 34], fill=(240, 200, 90))
    # sea + grain ship
    d.rectangle([x, y + 108, x + w, y + h], fill=(24, 68, 110))
    for i in range(4):
        wx = x + 10 + i * 34
        d.line([(wx, y + h - 26), (wx + 22, y + h - 26)], fill=(140, 190, 230), width=2)
    sx, sy = x + 16, y + 128
    d.rectangle([sx, sy + 18, sx + 100, sy + 44], fill=(30, 30, 34))
    d.rectangle([sx + 10, sy - 2, sx + 40, sy + 18], fill=(200, 160, 60))
    d.rectangle([sx + 48, sy - 2, sx + 78, sy + 18], fill=(180, 120, 40))
    d.rectangle([sx + 100, sy + 6, sx + 116, sy + 44], fill=(200, 200, 200))


def art_bangladesh(d, x, y, w, h):
    """Garment factory, a T-shirt, and an arrow carrying orders away."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    # factory
    fx, fy = x + 12, y + h - 66
    d.rectangle([fx, fy, fx + 74, y + h - 8], fill=(150, 60, 50))
    d.rectangle([fx + 52, fy - 22, fx + 62, fy], fill=(120, 45, 40))
    d.rectangle([fx + 64, fy - 22, fx + 74, fy], fill=(120, 45, 40))
    for i in range(3):
        d.rectangle([fx + 8 + i * 22, fy + 12, fx + 22 + i * 22, fy + 28],
                    fill=(255, 214, 120))
    # T-shirt, lower right so it clears the $254m label
    tx, ty = x + w - 56, y + 52
    d.polygon([(tx + 10, ty), (tx + 30, ty), (tx + 46, ty + 10),
               (tx + 56, ty + 26), (tx + 42, ty + 34), (tx + 42, ty + 62),
               (tx + 14, ty + 62), (tx + 14, ty + 34), (tx, ty + 26),
               (tx + 10, ty + 10)], fill=(255, 255, 255), outline=INK)
    # arrow right with the money figure
    ay = y + h - 40
    d.line([(x + 12, ay), (x + w - 18, ay)], fill=RED, width=5)
    d.polygon([(x + w - 18, ay - 10), (x + w - 2, ay), (x + w - 18, ay + 10)],
              fill=RED)
    d.text((x + 12, y + 14), "$254m", font=F_BIG, fill=RED)


def art_china(d, x, y, w, h):
    """Rising market bars and a red arrow, +4.2% (all kept inside the box)."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 196))
    base = y + h - 12
    for i, bh in enumerate([10, 16, 12, 22, 26]):
        bx = x + 12 + i * 24
        d.rectangle([bx, base - bh, bx + 16, base],
                    fill=(200, 40, 40) if i % 2 else (30, 120, 60))
    d.line([(x + 10, base - 30), (x + w - 14, base - 42)], fill=RED, width=4)
    d.polygon([(x + w - 26, base - 52), (x + w - 4, base - 52),
               (x + w - 14, base - 32)], fill=RED)
    # label on a solid patch so it never collides with the bars
    d.rectangle([x + 8, y + 6, x + 108, y + 40], fill=(232, 222, 196))
    d.text((x + 10, y + 8), "+4.2%", font=font("DejaVuSans-Bold.ttf", 28),
           fill=(30, 120, 60))


# ---------------------------------------------------------------- page
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# masthead
y = M
d.text((M, y), "THE WORLD IN ONE DAY", font=F_TITLE, fill=INK)
y += 70
d.rectangle([M, y, M + CW, y + 4], fill=INK)
y += 12
d.text((M, y), "FRIDAY  ·  27 NOVEMBER 2026", font=F_DATE, fill=RED)
d.text((M + 600, y + 4), "SIX STORIES  ·  FIVE REGIONS", font=F_KICK, fill=GREY)
y += 38
d.rectangle([M, y, M + CW, y + 4], fill=INK)
y += 12

# lead story: Hormuz mine strike
lead_h = 264
d.rectangle([M, y, M + CW, y + lead_h], outline=INK, width=3)
art_w = 400
art_hormuz(d, M + 3, y + 3, art_w, lead_h - 6)
tx = M + art_w + 24
ty = y + 16
ty = kicker(d, tx, ty, "MIDDLE EAST  —  LEAD STORY")
lines = wrap(d, "Tanker hits mine in the Strait of Hormuz", F_HEAD,
             M + CW - tx - 20)
ty = text_block(d, tx, ty, lines, F_HEAD, INK, 36)
ty += 8
deck = ("Iran's Revolutionary Guards say a tanker struck a naval mine on "
        "Friday morning north of Oman's Khasab port and caught fire. "
        "A second tanker turned back.")
lines = wrap(d, deck, F_DECK, M + CW - tx - 20)
ty = text_block(d, tx, ty, lines, F_DECK, INK, 26)
d.text((tx, y + lead_h - 30), "Source: IRNA / Fars", font=F_SRC, fill=GREY)
y += lead_h + GUT

# grid: stories 2-5
cell_w = (CW - GUT) // 2
cell_h = 212
stories = [
    ("OCEANIA", "New Zealand election ends in deadlock",
     "Right bloc 65 of 130 seats, one short of a majority. Opportunity's "
     "seven seats decide who governs.", "AP",
     art_nz),
    ("TECH  ·  TRADE", "Blackwell chips surface in Shanghai",
     "Bloomberg finds Nvidia's top GB300 rack in loan filings for a "
     "Shanghai data centre linked to Alice Huang.", "Bloomberg", art_nvidia),
    ("EUROPE  ·  FOOD", "Zelenskyy warns on Black Sea grain",
     "At Kyiv's Food from Ukraine summit, he says the war is choking "
     "exports that feed \u201chundreds of millions\u201d.", "ANI", art_zelenskyy),
    ("ASIA  ·  BUSINESS", "Brands shift $254m of orders out of Bangladesh",
     "Zara, H&M and others move orders to India as garment unrest over a "
     "36% wage rise shuts factories.", "Reuters", art_bangladesh),
]
for i, (kick, head, deck, src, art) in enumerate(stories):
    cx = M + (i % 2) * (cell_w + GUT)
    cy = y + (i // 2) * (cell_h + GUT)
    d.rectangle([cx, cy, cx + cell_w, cy + cell_h], outline=INK, width=2)
    iw = 132
    art(d, cx + 2, cy + 2, iw, cell_h - 4)
    tx = cx + iw + 16
    ty = cy + 12
    ty = kicker(d, tx, ty, kick)
    lines = wrap(d, head, F_HEAD_SM, cx + cell_w - tx - 12)
    ty = text_block(d, tx, ty, lines, F_HEAD_SM, INK, 30)
    ty += 4
    lines = wrap(d, deck, F_DECK_SM, cx + cell_w - tx - 12)
    text_block(d, tx, ty, lines, F_DECK_SM, INK, 22)
    d.text((tx, cy + cell_h - 22), "Source: " + src, font=F_SRC, fill=GREY)
y += 2 * cell_h + GUT

# bottom strip: story 6, China stocks
strip_h = 86
d.rectangle([M, y, M + CW, y + strip_h], outline=INK, width=2)
art_china(d, M + 2, y + 2, 132, strip_h - 4)
tx = M + 132 + 16
ty = y + 10
ty = kicker(d, tx, ty, "CHINA  ·  MARKETS")
d.text((tx, ty), "China stocks jump most in two years",
       font=F_HEAD_SM, fill=INK)
d.text((tx, y + strip_h - 24),
       "Shanghai Composite +4.2% after the cabinet vows a bigger \u201cnational team\u201d role.  Source: Reuters / Xinhua",
       font=F_SRC, fill=GREY)
y += strip_h + 10

# footer
d.rectangle([M, y, M + CW, y + 2], fill=INK)
d.text((M, y + 8),
       "All six stories happened or were first reported on 27 November 2026.  Sources: IRNA, AP, Bloomberg, Reuters, ANI, Xinhua",
       font=F_FOOT, fill=GREY)
y += 30

assert y <= H, f"page overflow: content ends at y={y}"
print(f"page ends at y={y} of {H}")

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)
