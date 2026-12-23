#!/usr/bin/env python3
"""Wordless gag: an orange tabby sits bolt-upright beside a toppled mug.

Coffee pawprints lead from the spill straight to the cat, whose huge
dilated eyes stare past the viewer in total, unbothered innocence.
Rendered deterministically with PIL at 2x and downscaled to 1024x1024.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersampling factor


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def gradient(w, h, top, bottom):
    img = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)],
               fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img


def pawprint(d, cx, cy, r, angle, color):
    """One coffee pawprint: main pad plus four toe beans, rotated."""
    ca, sa = math.cos(angle), math.sin(angle)
    def pt(dx, dy):
        return (sc(cx + dx * ca - dy * sa), sc(cy + dx * sa + dy * ca))
    pad = [pt(r * math.cos(t), r * 0.75 * math.sin(t))
           for t in [i * math.pi / 12 for i in range(24)]]
    d.polygon(pad, fill=color)
    for dx, dy, tr in [(-1.05, -0.95, 0.42), (-0.38, -1.25, 0.46),
                       (0.38, -1.25, 0.46), (1.05, -0.95, 0.42)]:
        x, y = pt(dx * r, dy * r)
        d.ellipse([x - sc(tr * r), y - sc(tr * r * 0.8),
                   x + sc(tr * r), y + sc(tr * r * 0.8)], fill=color)


def draw_cat(d, cx, base, fur, dark, cream):
    """Sitting tabby, front paws neatly together, innocent wide eyes."""
    # tail curling around the right side, striped
    pts = []
    for i in range(41):
        t = i / 40
        ang = math.radians(200 - 215 * t)
        pts.append((sc(cx + 205 * math.cos(ang) + 55 * t),
                    sc(base - 38 + 62 * math.sin(ang) * -1 - 8 * t)))
    d.line(pts, fill=fur, width=sc(46), joint="curve")
    for i in range(4, 40, 7):
        x, y = pts[i]
        d.ellipse([x - sc(17), y - sc(17), x + sc(17), y + sc(17)], fill=dark)
    d.line(pts, fill=fur, width=sc(30), joint="curve")
    for i in range(7, 40, 7):
        x, y = pts[i]
        d.ellipse([x - sc(13), y - sc(13), x + sc(13), y + sc(13)], fill=dark)

    # haunches and pear-shaped body
    d.ellipse(box(cx - 215, base - 235, cx - 35, base + 8), fill=fur)
    d.ellipse(box(cx + 35, base - 235, cx + 215, base + 8), fill=fur)
    d.ellipse(box(cx - 172, base - 470, cx + 172, base + 12), fill=fur)
    d.ellipse(box(cx - 105, base - 395, cx + 105, base + 6), fill=cream)
    # body stripes on the flanks
    for side in (-1, 1):
        for i, yy in enumerate(range(-360, -120, 58)):
            x0 = cx + side * (150 - i * 7)
            d.arc(box(x0 - 55, base + yy, x0 + 55, base + yy + 95),
                  start=300 if side < 0 else 120,
                  end=60 if side < 0 else 240, fill=dark, width=sc(15))
    # front legs and neat paws
    for side in (-1, 1):
        d.rounded_rectangle(box(cx + side * 78 - 40, base - 265,
                                cx + side * 78 + 40, base - 8),
                            radius=sc(38), fill=fur)
        d.ellipse(box(cx + side * 78 - 52, base - 52, cx + side * 78 + 52,
                      base + 10), fill=cream)
        for toe in (-20, 0, 20):
            d.line([(sc(cx + side * 78 + toe), sc(base - 34)),
                    (sc(cx + side * 78 + toe), sc(base - 6))],
                   fill=dark, width=sc(5))

    # ears
    for side in (-1, 1):
        ex = cx + side * 128
        d.polygon([(sc(ex - 82), sc(base - 600)), (sc(ex + side * 18), sc(base - 782)),
                   (sc(ex + 88), sc(base - 615))], fill=fur)
        d.polygon([(sc(ex - 42), sc(base - 622)), (sc(ex + side * 10), sc(base - 725)),
                   (sc(ex + 50), sc(base - 630))], fill=(244, 164, 150))
    # head with cheek fluff
    d.ellipse(box(cx - 196, base - 700, cx + 196, base - 360), fill=fur)
    for side in (-1, 1):
        for i in range(3):
            y = base - 505 + i * 42
            d.polygon([(sc(cx + side * 165), sc(y)),
                       (sc(cx + side * 232), sc(y + 26)),
                       (sc(cx + side * 158), sc(y + 52))], fill=fur)
    # forehead stripes
    for dx, ln in [(-72, 58), (-36, 78), (0, 88), (36, 78), (72, 58)]:
        d.line([(sc(cx + dx), sc(base - 688)), (sc(cx + dx * 0.82), sc(base - 688 + ln))],
               fill=dark, width=sc(14))
    # muzzle
    d.ellipse(box(cx - 108, base - 512, cx + 4, base - 392), fill=cream)
    d.ellipse(box(cx - 4, base - 512, cx + 108, base - 392), fill=cream)
    # huge innocent eyes, pupils glancing away from the mug (to the left)
    for side in (-1, 1):
        ex = cx + side * 88
        d.ellipse(box(ex - 56, base - 632, ex + 56, base - 500), fill=(255, 252, 245))
        d.ellipse(box(ex - 47, base - 624, ex + 47, base - 508), fill=(240, 165, 45))
        d.ellipse(box(ex - 40, base - 618, ex + 22, base - 514), fill=(32, 24, 20))
        d.ellipse(box(ex - 34, base - 612, ex - 8, base - 578), fill=(255, 255, 255))
        d.ellipse(box(ex + 2, base - 548, ex + 16, base - 532), fill=(255, 255, 255))
        # raised worried-innocent brow
        d.arc(box(ex - 58, base - 668, ex + 58, base - 596),
              start=195, end=345, fill=dark, width=sc(10))
    # nose and tiny flat mouth
    d.polygon([(sc(cx - 26), sc(base - 492)), (sc(cx + 26), sc(base - 492)),
               (sc(cx), sc(base - 462))], fill=(224, 110, 110))
    d.line([(sc(cx), sc(base - 462)), (sc(cx), sc(base - 446))], fill=dark, width=sc(6))
    d.arc(box(cx - 42, base - 470, cx, base - 428), 15, 150, fill=dark, width=sc(6))
    d.arc(box(cx, base - 470, cx + 42, base - 428), 30, 165, fill=dark, width=sc(6))
    # whiskers
    for side in (-1, 1):
        for i, dy in enumerate((-14, 6, 26)):
            d.line([(sc(cx + side * 72), sc(base - 472 + dy)),
                    (sc(cx + side * (215 + i * 8)), sc(base - 492 + dy * 2))],
                   fill=(255, 250, 240), width=sc(5))


def draw_mug():
    """A mug on its side, drawn upright on a layer then rotated."""
    layer = Image.new("RGBA", (sc(420), sc(420)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # handle: a full loop whose left half hides behind the body
    d.ellipse(box(248, 128, 408, 292), outline=(38, 110, 128), width=sc(34))
    # body
    d.rounded_rectangle(box(70, 70, 300, 360), radius=sc(34), fill=(47, 143, 166))
    d.rounded_rectangle(box(70, 70, 300, 360), radius=sc(34),
                        outline=(30, 96, 114), width=sc(8))
    # cream band with a heart-free stripe pattern (no lettering)
    d.rectangle(box(78, 215, 292, 268), fill=(250, 240, 218))
    for x in range(100, 290, 38):
        d.ellipse(box(x, 228, x + 20, 255), fill=(224, 122, 95))
    # opening with coffee
    d.ellipse(box(70, 38, 300, 112), fill=(250, 240, 218))
    d.ellipse(box(88, 50, 282, 100), fill=(74, 42, 26))
    d.ellipse(box(120, 60, 205, 84), fill=(112, 70, 42))
    return layer.rotate(96, resample=Image.BICUBIC, expand=True)


def render():
    W = H = 1024
    img = gradient(sc(W), sc(H), (252, 226, 196), (238, 196, 158))
    d = ImageDraw.Draw(img, "RGBA")
    # arched window with morning light, upper left
    d.rounded_rectangle(box(72, 64, 372, 470), radius=sc(140), fill=(255, 246, 224))
    d.rounded_rectangle(box(96, 88, 348, 446), radius=sc(118), fill=(176, 216, 228))
    d.ellipse(box(130, 130, 250, 250), fill=(255, 222, 120))
    d.line([(sc(222), sc(92)), (sc(222), sc(446))], fill=(255, 246, 224), width=sc(14))
    d.line([(sc(100), sc(300)), (sc(344), sc(300))], fill=(255, 246, 224), width=sc(14))
    # picture frame, upper right (abstract sun, no lettering)
    d.rounded_rectangle(box(742, 92, 952, 302), radius=sc(16), fill=(146, 96, 62))
    d.rounded_rectangle(box(762, 112, 932, 282), radius=sc(10), fill=(250, 238, 214))
    d.ellipse(box(812, 140, 882, 210), fill=(240, 165, 45))
    d.polygon([(sc(762), sc(282)), (sc(838), sc(205)), (sc(900), sc(282))], fill=(120, 168, 120))
    d.polygon([(sc(845), sc(282)), (sc(905), sc(222)), (sc(932), sc(282))], fill=(92, 140, 102))
    # floor and rug
    d.rectangle(box(0, 742, W, H), fill=(196, 138, 96))
    for x in range(-80, W + 80, 128):
        d.line([(sc(x), sc(742)), (sc(x - 60), sc(H))], fill=(178, 120, 80), width=sc(6))
    d.ellipse(box(88, 742, 946, 1006), fill=(188, 84, 74))
    d.ellipse(box(128, 766, 906, 984), fill=(214, 112, 96))
    d.ellipse(box(172, 788, 862, 962), fill=(238, 196, 150))

    # soft shadows
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse(box(150, 828, 640, 952), fill=(90, 50, 30, 90))
    sd.ellipse(box(620, 812, 970, 940), fill=(90, 50, 30, 80))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    shadow.filter(ImageFilter.GaussianBlur(sc(14)))),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # coffee spill: glossy puddle, splashes, steam curls
    coffee, coffee_hi = (88, 52, 30), (140, 92, 54)
    d.ellipse(box(528, 842, 918, 962), fill=coffee)
    d.ellipse(box(586, 860, 852, 938), fill=coffee_hi)
    d.ellipse(box(626, 868, 762, 902), fill=(176, 124, 78))
    for x, y, r in [(580, 872, 17), (952, 826, 14), (905, 958, 12),
                    (626, 940, 11), (978, 892, 10), (560, 916, 9)]:
        d.ellipse(box(x - r, y - r * 0.62, x + r, y + r * 0.62), fill=coffee)
    # (steam omitted: at this scale it read as motion lines, not vapour)

    # the cat, sitting tall and innocent
    draw_cat(d, 392, 902, (242, 156, 74), (198, 104, 44), (255, 240, 220))

    # toppled mug in the right foreground
    mug = draw_mug()
    mug = mug.resize((sc(330), sc(330)), Image.LANCZOS)
    img.paste(mug, (sc(652), sc(664)), mug)
    d = ImageDraw.Draw(img, "RGBA")

    # coffee pawprints: from the spill, straight to the suspect
    for x, y, r, a in [(600, 936, 25, -0.55), (528, 962, 24, -0.8),
                       (462, 934, 23, -0.5)]:
        pawprint(d, x, y, r, a, (74, 42, 24, 240))

    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", format="PNG", optimize=True)
    print("wrote /output/entry.png", img.size)


if __name__ == "__main__":
    render()
