#!/usr/bin/env python3
"""Render a newspaper front page summarising world news for 28 November 2026.

Output: entry.png (1024x1024) written next to this script.
Requires: Python 3 and Pillow (PIL).
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 44
CONTENT_W = W - 2 * MARGIN

PAPER = (251, 250, 247)
CARD_BG = (255, 255, 255)
INK = (17, 17, 17)
RED = (193, 39, 45)
GRAY = (92, 92, 92)
BORDER = (216, 210, 196)

SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Split text into lines that fit max_width."""
    lines = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, line_height):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_height
    return y


def centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def fit_font(draw, text, path, size, max_width):
    """Return the largest font at or below size whose text fits max_width."""
    while size > 8:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_width:
            return fnt
        size -= 1
    return font(path, size)


def draw_globe(draw, cx, cy, r):
    """Simple globe: outer circle, meridian ellipses and parallel chords."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)
    for frac in (0.35, 0.7):
        rx = r * frac
        draw.ellipse([cx - rx, cy - r, cx + rx, cy + r], outline=INK, width=2)
    draw.line([cx, cy - r, cx, cy + r], fill=INK, width=2)
    for frac in (-0.55, 0.0, 0.55):
        dy = r * frac
        dx = (r * r - dy * dy) ** 0.5
        draw.line([cx - dx, cy + dy, cx + dx, cy + dy], fill=INK, width=2)
    # Location marker.
    mx, my = cx + 30, cy - 32
    draw.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=RED, outline=PAPER, width=2)


def draw_icon(draw, kind, x, y, s=24):
    """Draw a small 24x24 line icon with its top-left corner at (x, y)."""
    if kind == "drone":
        draw.line([x + 4, y + 4, x + s - 4, y + s - 4], fill=INK, width=2)
        draw.line([x + s - 4, y + 4, x + 4, y + s - 4], fill=INK, width=2)
        for px, py in ((4, 4), (s - 4, 4), (4, s - 4), (s - 4, s - 4)):
            draw.ellipse([x + px - 2, y + py - 2, x + px + 2, y + py + 2], fill=INK)
    elif kind == "plane":
        draw.polygon(
            [(x + 2, y + 12), (x + s - 2, y + 3), (x + 10, y + s - 3), (x + 8, y + 14)],
            outline=INK,
        )
    elif kind == "chart":
        for i, h in enumerate((8, 14, 20)):
            bx = x + 3 + i * 7
            draw.rectangle([bx, y + s - 2 - h, bx + 5, y + s - 2], fill=INK)
    elif kind == "ballot":
        draw.rectangle([x + 3, y + 9, x + s - 3, y + s - 3], outline=INK, width=2)
        draw.line([x + 7, y + 15, x + 11, y + 19], fill=RED, width=2)
        draw.line([x + 11, y + 19, x + 18, y + 11], fill=RED, width=2)
    elif kind == "cross":
        draw.rectangle([x + 9, y + 3, x + 15, y + s - 3], fill=RED)
        draw.rectangle([x + 3, y + 9, x + s - 3, y + 15], fill=RED)
    elif kind == "euro":
        draw.ellipse([x + 2, y + 2, x + s - 2, y + s - 2], outline=INK, width=2)
        centered(draw, x + s / 2, y + 4, "€", font(SANS_BOLD, 15), INK)
    elif kind == "court":
        draw.polygon([(x + 2, y + 8), (x + s / 2, y + 2), (x + s - 2, y + 8)], outline=INK)
        for i in range(3):
            bx = x + 5 + i * 7
            draw.line([bx, y + 11, bx, y + s - 5], fill=INK, width=2)
        draw.line([x + 3, y + s - 3, x + s - 3, y + s - 3], fill=INK, width=2)
    elif kind == "rain":
        draw.arc([x + 3, y + 2, x + s - 3, y + 16], start=180, end=360, fill=INK, width=2)
        draw.line([x + 3, y + 9, x + s - 3, y + 9], fill=INK, width=2)
        for i in range(3):
            bx = x + 6 + i * 6
            draw.line([bx, y + 13, bx - 2, y + s - 3], fill=INK, width=2)
    elif kind == "vial":
        draw.rectangle([x + 8, y + 5, x + 16, y + s - 3], outline=INK, width=2)
        draw.line([x + 6, y + 5, x + 18, y + 5], fill=INK, width=2)
        draw.rectangle([x + 9, y + 14, x + 15, y + s - 4], fill=RED)


STORIES = [
    ("KYIV", "Russia Claims 1,246 Drones Downed",
     "Kyiv offers Black Sea ceasefire for food exports.", "drone"),
    ("TAIPEI", "Taiwan Votes; China Sends 33 Jets",
     "8 warships also near island; nuclear power on ballot.", "plane"),
    ("MELBOURNE", "Victoria Ends 12 Years of Labor Rule",
     "Conservatives win landslide; Jess Wilson to become premier.", "chart"),
    ("MADRID", "Spain Heads to Snap Election Sunday",
     "Polls put People's Party ahead of PM Pedro Sánchez.", "ballot"),
    ("GAZA CITY", "Israeli Strike Kills Two MSF Staff",
     "Two Médecins Sans Frontières staff killed outside a clinic.", "cross"),
    ("BERLIN", "Bundestag Passes Record €556B Budget",
     "2027 budget includes €210 billion in new borrowing.", "euro"),
    ("MOMBASA", "Cult Leader Guilty Over 123 Deaths",
     "Kenya court convicts Paul Mackenzie over followers' deaths.", "court"),
    ("LIMA", "Peru Helicopter Crash Kills 8",
     "Crash during rescue mission; El Niño rains flood Peru and Ecuador.", "rain"),
    ("KAMPALA", "First mRNA Ebola Trial Begins",
     "Uganda starts Africa's first trial against Bundibugyo Ebola.", "vial"),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # --- Masthead -------------------------------------------------------
    draw.rectangle([MARGIN, 34, W - MARGIN, 38], fill=INK)
    draw.rectangle([MARGIN, 42, W - MARGIN, 43], fill=INK)
    masthead = fit_font(draw, "THE WORLD TODAY", SERIF_BOLD, 66, CONTENT_W)
    centered(draw, W / 2, 52, "THE WORLD TODAY", masthead, INK)
    dateline = "Saturday, 28 November 2026"
    centered(draw, W / 2, 128, dateline, font(SANS, 18), GRAY)
    draw.rectangle([MARGIN, 156, W - MARGIN, 159], fill=RED)
    draw.rectangle([MARGIN, 162, W - MARGIN, 163], fill=INK)

    # --- Lead story -----------------------------------------------------
    lead_x, lead_w = MARGIN, 600
    y = 182
    draw.rectangle([lead_x, y + 2, lead_x + 10, y + 12], fill=RED)
    draw.text((lead_x + 18, y), "KUNAR, AFGHANISTAN", font=font(SANS_BOLD, 16), fill=RED)
    y += 30
    headline_font = font(SERIF_BOLD, 46)
    lines = wrap(draw, "Blast Beside School Kills 7 Students", headline_font, lead_w)
    y = draw_lines(draw, lead_x, y, lines, headline_font, INK, 52)
    y += 8
    summary_font = font(SANS, 21)
    lines = wrap(
        draw,
        "An explosives depot explosion in Asadabad injures nearly 100 people.",
        summary_font,
        lead_w,
    )
    draw_lines(draw, lead_x, y, lines, summary_font, GRAY, 28)

    draw.line([672, 182, 672, 356], fill=BORDER, width=1)
    draw_globe(draw, 826, 262, 92)
    centered(draw, 826, 366, "ASADABAD, KUNAR", font(SANS_BOLD, 12), GRAY)

    draw.rectangle([MARGIN, 392, W - MARGIN, 393], fill=BORDER)

    # --- Story grid (3 x 3) ---------------------------------------------
    grid_top = 408
    col_gap, row_gap = 24, 18
    col_w = (CONTENT_W - 2 * col_gap) // 3
    row_h = 158
    kicker_font = font(SANS_BOLD, 14)
    card_headline_font = font(SERIF_BOLD, 21)
    card_summary_font = font(SANS, 15)

    for i, (kicker, headline, summary, icon) in enumerate(STORIES):
        col, row = i % 3, i // 3
        x = MARGIN + col * (col_w + col_gap)
        y = grid_top + row * (row_h + row_gap)
        draw.rectangle([x, y, x + col_w, y + row_h], fill=CARD_BG, outline=BORDER, width=1)
        draw.rectangle([x, y, x + col_w, y + 3], fill=RED)
        draw.text((x + 12, y + 12), kicker, font=kicker_font, fill=RED)
        draw_icon(draw, icon, x + col_w - 36, y + 10)
        cy = y + 38
        lines = wrap(draw, headline, card_headline_font, col_w - 24)
        cy = draw_lines(draw, x + 12, cy, lines, card_headline_font, INK, 26)
        cy += 4
        lines = wrap(draw, summary, card_summary_font, col_w - 24)
        draw_lines(draw, x + 12, cy, lines, card_summary_font, GRAY, 20)

    # --- Markets footer ---------------------------------------------------
    footer_y = 952
    draw.rectangle([MARGIN, footer_y, W - MARGIN, footer_y + 40], fill=INK)
    markets = (
        "MARKETS   S&P 500 +1.6%  ·  Nasdaq +2.3%  ·  Gold $3,669 +3.8%  ·  "
        "Brent $90.84 -4.0%  ·  EUR/USD 1.09"
    )
    markets_font = fit_font(draw, markets, SANS_BOLD, 16, CONTENT_W - 24)
    centered(draw, W / 2, footer_y + 11, markets, markets_font, (255, 255, 255))

    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes, {img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
