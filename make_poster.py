#!/usr/bin/env python3
"""Render the Doppio poster for the make.fun bounty (1200x675, X-ready).

Creative: "Never take meeting notes again." A clean, bold poster on a warm
cream background. The official Doppio logo from the bounty brief is rendered
unaltered (same shapes and colours as the brief's SVG, Outfit 700), top-left.
Only facts from the brief are used: AI note taker for meetings, classes and
calls; 60+ languages, even mid-sentence; no bot joins; audio never kept;
summary + action items right after the meeting; free 2 hours a month, no card.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 675
OUTFIT = "/tmp/Outfit-Bold.ttf"

PURPLE = (59, 44, 86)      # #3B2C56
CORAL = (240, 102, 74)     # #F0664A
PEACH = (244, 164, 126)    # #F4A47E
CREAM = (251, 246, 238)    # background
INK = (43, 32, 64)
MUTED = (96, 84, 112)
WHITE = (255, 255, 255)


def outfit(size, weight=700):
    """Outfit at the given weight (variable font)."""
    f = ImageFont.truetype(OUTFIT, size)
    f.set_variation_by_axes([weight])
    return f


def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def render_logo(scale=1.0):
    """Render the official Doppio logo exactly as the brief's SVG defines it.

    SVG (viewBox 0 0 330 100): purple circle (42,46,r26); coral circle
    (62,58,r22); peach circle (62,58,r22) clipped to the purple circle;
    text "Dop" + orange "p" + "io", Outfit 700, 50px, baseline y=68.
    Rendered at 4x and downscaled for smooth edges.
    """
    ss = 4  # supersample
    vw, vh = int(330 * scale), int(100 * scale)
    img = Image.new("RGBA", (vw * ss, vh * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = ss * scale

    def c(x):
        return x * s

    # purple disc
    d.ellipse([c(42 - 26), c(46 - 26), c(42 + 26), c(46 + 26)], fill=PURPLE + (255,))
    # coral disc
    d.ellipse([c(62 - 22), c(58 - 22), c(62 + 22), c(58 + 22)], fill=CORAL + (255,))
    # peach disc, clipped to the purple disc
    peach = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(peach)
    pd.ellipse([c(62 - 22), c(58 - 22), c(62 + 22), c(58 + 22)], fill=PEACH + (255,))
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([c(42 - 26), c(46 - 26), c(42 + 26), c(46 + 26)], fill=255)
    img.paste(peach, (0, 0), mask)
    # wordmark: "Dop" purple, "p" coral, "io" purple
    f = outfit(int(50 * s), 700)
    x = c(100)
    y = c(68)
    for text, color in (("Dop", PURPLE), ("p", CORAL), ("io", PURPLE)):
        d.text((x, y), text, font=f, fill=color + (255,), anchor="ls")
        x += d.textlength(text, font=f)
    return img.resize((vw, vh), Image.LANCZOS)


def wrap(draw, text, font, max_w):
    """Greedy word wrap to max width in pixels."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_notepad(base):
    """A tilted notepad card: the notes Doppio wrote for you."""
    card = Image.new("RGBA", (430, 330), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    # soft shadow
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([14, 16, 424, 324], radius=26, fill=(59, 44, 86, 60))
    card = Image.alpha_composite(card, sh)
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([6, 6, 416, 316], radius=26, fill=WHITE + (255,))
    cd.rounded_rectangle([6, 6, 416, 316], radius=26, outline=(233, 224, 210, 255), width=2)
    # header row: red dot + "Meeting notes"
    cd.ellipse([28, 30, 44, 46], fill=CORAL + (255,))
    cd.text((56, 38), "Meeting notes", font=outfit(30, 700), fill=INK + (255,), anchor="lm")
    cd.text((388, 38), "DONE", font=outfit(22, 700), fill=CORAL + (255,), anchor="rm")
    # ruled lines with checkmarks
    rows = [
        ("Decisions", "Ship it Friday"),
        ("Action items", "Ada sends the deck"),
        ("Next meeting", "Tue 10:00, no notes needed"),
    ]
    y = 84
    for label, value in rows:
        cd.ellipse([30, y + 4, 52, y + 26], outline=(106, 190, 120, 255), width=4)
        cd.line([35, y + 15, 40, y + 21, 48, y + 9], fill=(106, 190, 120, 255), width=4)
        cd.text((64, y + 2), label, font=outfit(22, 700), fill=MUTED + (255,))
        cd.text((64, y + 28), value, font=outfit(24, 700), fill=INK + (255,))
        y += 74
    return card.rotate(-4, resample=Image.BICUBIC, expand=True)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # soft decorative blobs
    blob = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blob)
    bd.ellipse([980, -140, 1330, 190], fill=(244, 164, 126, 46))
    bd.ellipse([-120, 560, 180, 800], fill=(59, 44, 86, 26))
    img = Image.alpha_composite(img.convert("RGBA"), blob)
    d = ImageDraw.Draw(img)

    # logo, top-left, unaltered
    logo = render_logo(scale=1.35)
    img.paste(logo, (48, 42), logo)

    # headline
    f_head = outfit(96, 700)
    f_head_small = outfit(96, 700)
    y = 210
    d.text((52, y), "Never take", font=f_head, fill=INK + (255,))
    y += 102
    d.text((52, y), "meeting notes", font=f_head, fill=INK + (255,))
    y += 102
    d.text((52, y), "again", font=f_head, fill=INK + (255,))
    w_again = d.textlength("again", font=f_head)
    d.text((52 + w_again + 6, y), ".", font=f_head, fill=CORAL + (255,))

    # sub copy
    f_sub = outfit(25, 400)
    lines = wrap(
        d,
        "Doppio listens in, transcribes & summarises your meetings, classes "
        "and calls — in 60+ languages, even mid-sentence. No bot joins. "
        "Your audio is never kept.",
        f_sub,
        650,
    )
    y = 524
    for line in lines:
        d.text((54, y), line, font=f_sub, fill=MUTED + (255,))
        y += 33

    # right side: notepad + badges
    note = draw_notepad(img)
    img.paste(note, (700, 150), note)
    d = ImageDraw.Draw(img)
    # "60+ languages" coral badge
    bx0, by0, bx1, by1 = 726, 96, 1010, 158
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=31, fill=CORAL + (255,))
    d.text(((bx0 + bx1) // 2, (by0 + by1) // 2 + 1), "60+ languages",
           font=outfit(34, 700), fill=WHITE + (255,), anchor="mm")
    # "FREE 2 hrs/mo · no card" pill under the notepad
    px0, py0, px1, py1 = 742, 512, 1130, 566
    d.rounded_rectangle([px0, py0, px1, py1], radius=27, fill=PURPLE + (255,))
    d.text(((px0 + px1) // 2, (py0 + py1) // 2 + 1), "FREE 2 hrs a month · no card",
           font=outfit(27, 700), fill=WHITE + (255,), anchor="mm")
    # bottom strip
    d.text((54, 636), "Try free: heydoppio.com",
           font=outfit(26, 700), fill=PURPLE + (255,))
    d.text((1146, 636), "@heydoppio",
           font=outfit(26, 700), fill=CORAL + (255,), anchor="ra")

    img.convert("RGB").save("poster.png", optimize=True)
    print("saved poster.png", img.size)


if __name__ == "__main__":
    main()
