#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Draws one 1024x1024 picture: a cat sitting on a keyboard, caught mid-crime,
wearing an innocent denying face, one paw still planted on the keys while
the monitor glows with the gibberish it just typed.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersampling factor for smooth edges
W = H = 1024

INK = (38, 32, 48)


def font(size):
    try:
        return ImageFont.load_default(size=size * SS)
    except TypeError:
        return ImageFont.load_default()


def sc(box):
    return [v * SS for v in box]


def rr(d, box, radius, **kw):
    d.rounded_rectangle(sc(box), radius=radius * SS, **kw)


def ell(d, box, **kw):
    d.ellipse(sc(box), **kw)


def poly(d, pts, **kw):
    d.polygon([(x * SS, y * SS) for x, y in pts], **kw)


def line(d, pts, fill, width):
    d.line([(x * SS, y * SS) for x, y in pts], fill=fill,
           width=width * SS, joint="curve")


def arc(d, box, start, end, fill, width):
    d.arc(sc(box), start, end, fill=fill, width=width * SS)


def text(d, xy, s, size, fill, anchor="la", stroke=0):
    d.text((xy[0] * SS, xy[1] * SS), s, font=font(size), fill=fill,
           anchor=anchor, stroke_width=stroke * SS, stroke_fill=fill)


def gradient(img, top, bottom, y0=0, y1=H):
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y * SS), (W * SS, y * SS)], fill=c, width=SS)


def draw_monitor(d, v):
    # glow halo behind the monitor
    for i, a in enumerate((26, 18, 12)):
        glow = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        pad = 26 + i * 22
        gd.rounded_rectangle(sc([70 - pad, 44 - pad, 954 + pad, 478 + pad]),
                             radius=44 * SS, fill=(140, 220, 255, a))
        yield glow
    # bezel + screen
    rr(d, [70, 44, 954, 478], 30, fill=(24, 26, 40), outline=INK, width=6 * SS)
    rr(d, [98, 72, 926, 450], 16, fill=(214, 240, 255))
    # title bar
    rr(d, [98, 72, 926, 126], 16, fill=(58, 92, 140))
    d.rectangle(sc([98, 104, 926, 126]), fill=(58, 92, 140))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        ell(d, [120 + i * 40, 88, 146 + i * 40, 114], fill=c)
    text(d, (512, 99), v["doc"], 30, (235, 245, 255), anchor="mm", stroke=1)
    # gibberish the cat typed, big and glowing
    y = 142
    for i, s in enumerate(v["screen"]):
        col = (30, 70, 120) if i % 2 == 0 else (90, 60, 160)
        x = 392 if (v.get("speech") and i < 2) else 128
        text(d, (x, y), s, 44, col, stroke=1)
        y += 56
    # blinking cursor block after last line
    d.rectangle(sc([128, y + 2, 156, y + 44]), fill=(30, 70, 120))
    # warning banner the cat caused
    if v.get("banner"):
        rr(d, [636, 386, 906, 438], 12, fill=(214, 48, 49), outline=INK,
           width=4 * SS)
        text(d, (771, 412), v["banner"], 26, (255, 255, 255), anchor="mm",
             stroke=1)
    # monitor stand (mostly hidden behind the cat)
    poly(d, [(462, 478), (562, 478), (596, 540), (428, 540)], fill=(24, 26, 40))


def draw_keyboard(d, v):
    # desk
    d.rectangle(sc([0, 742, W, H]), fill=v["desk"])
    # keyboard slab in slight perspective
    poly(d, [(52, 768), (972, 768), (1006, 1006), (18, 1006)],
         fill=(44, 46, 66), outline=INK, width=6 * SS)
    rows = [(786, 40), (836, 46), (890, 52)]
    letters = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,./"]
    for r, (y, kh) in enumerate(rows):
        n = 10
        kw = 84
        x0 = 512 - (n * kw + (n - 1) * 8) / 2 + (r * 22)
        for i in range(n):
            x = x0 + i * (kw + 8)
            pressed = (r == 2 and i == 8) or (r == 1 and i == 1)
            fill = (255, 209, 60) if pressed else (232, 236, 248)
            rr(d, [x, y, x + kw, y + kh], 9, fill=fill, outline=INK,
               width=3 * SS)
            text(d, (x + kw / 2, y + kh / 2), letters[r][i], 26, (60, 64, 92),
                 anchor="mm", stroke=1)
    # spacebar
    rr(d, [330, 952, 694, 996], 10, fill=(232, 236, 248), outline=INK,
       width=3 * SS)
    text(d, (512, 974), "SPACE", 22, (120, 126, 150), anchor="mm", stroke=1)
    # spark bursts where paws mash keys
    for cx, cy in [(838, 916), (196, 862)]:
        for ang in range(0, 360, 45):
            x1 = cx + 34 * math.cos(math.radians(ang))
            y1 = cy + 34 * math.sin(math.radians(ang))
            x2 = cx + 52 * math.cos(math.radians(ang))
            y2 = cy + 52 * math.sin(math.radians(ang))
            line(d, [(x1, y1), (x2, y2)], (255, 170, 40), 7)


def bezier(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0]
             + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0])
        y = ((1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1]
             + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1])
        pts.append((x, y))
    return pts


def draw_tail(d, v):
    pts = bezier((720, 920), (910, 980), (968, 880), (884, 824))
    for i, (x, y) in enumerate(pts):
        r = 34 - i * 0.25
        col = v["dark"] if (i // 6) % 2 else v["fur"]
        ell(d, [x - r, y - r, x + r, y + r], fill=col)
    # tail tip lands right on the keyboard's corner keys
    ell(d, [848, 788, 920, 860], fill=v["cream"], outline=INK, width=5 * SS)


def draw_cat(d, v):
    fur, dark, cream = v["fur"], v["dark"], v["cream"]
    hs = v.get("head_scale", 1.0)
    # body sitting squarely on the middle keys
    ell(d, [262, 672, 762, 1030], fill=fur, outline=INK, width=7 * SS)
    ell(d, [372, 790, 652, 1030], fill=cream)
    if v.get("calico"):
        ell(d, [300, 730, 470, 900], fill=(60, 56, 70))
        ell(d, [580, 700, 740, 850], fill=(245, 150, 60))
    if v.get("stripes"):
        for x in (330, 660):
            arc(d, [x, 730, x + 90, 900], 300, 60, dark, 13)
    # hind feet splayed on the front row
    for cx in (268, 756):
        ell(d, [cx - 78, 936, cx + 78, 1016], fill=fur, outline=INK, width=6 * SS)
        for dx in (-34, 0, 34):
            line(d, [(cx + dx, 952), (cx + dx, 982)], INK, 6)
    # ears (one flattened in the caught-red-pawed variants)
    flat = v.get("flat_ear")
    ear_l = [(306, 452), (322, 252), (478, 362)]
    ear_r = [(718, 452), (702, 252), (546, 362)]
    if flat == "right":
        ear_r = [(718, 452), (800, 330), (560, 348)]
    if flat == "left":
        ear_l = [(306, 452), (224, 330), (464, 348)]
    for ear in (ear_l, ear_r):
        poly(d, ear, fill=fur, outline=INK, width=7 * SS)
        cx = sum(p[0] for p in ear) / 3
        cy = sum(p[1] for p in ear) / 3
        inner = [(cx + (p[0] - cx) * 0.52, cy + (p[1] - cy) * 0.52) for p in ear]
        poly(d, inner, fill=(255, 168, 184))
    # big close-up head
    hw, hh = 258 * hs, 222 * hs
    ell(d, [512 - hw, 548 - hh, 512 + hw, 548 + hh], fill=fur, outline=INK,
        width=7 * SS)
    if v.get("calico"):
        ell(d, [560, 350, 740, 520], fill=(245, 150, 60))
        ell(d, [290, 420, 430, 580], fill=(60, 56, 70))
    if v.get("stripes"):
        for dx in (-70, 0, 70):
            line(d, [(512 + dx, 548 - hh + 16), (512 + dx, 548 - hh + 78)],
                 dark, 15)
        for sgn in (-1, 1):
            line(d, [(512 + sgn * (hw - 14), 520), (512 + sgn * (hw - 84), 540)],
                 dark, 13)
            line(d, [(512 + sgn * (hw - 22), 600), (512 + sgn * (hw - 92), 606)],
                 dark, 13)
    # cream muzzle
    ell(d, [392, 592, 632, 742], fill=cream)
    # huge innocent eyes, pupils slid away from the crime
    look = v.get("look", (-26, -14))
    for cx in (412, 612):
        ell(d, [cx - 58, 478, cx + 58, 606], fill=(255, 255, 255),
            outline=INK, width=6 * SS)
        px, py = cx + look[0], 542 + look[1]
        ell(d, [px - 30, py - 38, px + 30, py + 38], fill=v["eyes"])
        ell(d, [px - 14, py - 24, px + 14, py + 24], fill=(18, 16, 24))
        ell(d, [px - 16, py - 30, px + 2, py - 12], fill=(255, 255, 255))
        ell(d, [px + 6, py + 8, px + 18, py + 20], fill=(255, 255, 255))
    # raised brows: pure innocence
    arc(d, [344, 428, 480, 512], 195, 330, INK, 11)
    arc(d, [544, 428, 680, 512], 210, 345, INK, 11)
    # nose + mouth
    poly(d, [(488, 624), (536, 624), (512, 652)], fill=(244, 110, 140),
         outline=INK, width=4 * SS)
    mouth = v.get("mouth", "o")
    if mouth == "o":
        ell(d, [494, 664, 530, 704], fill=(120, 44, 58), outline=INK, width=5 * SS)
        ell(d, [502, 684, 522, 700], fill=(255, 140, 160))
    elif mouth == "w":
        arc(d, [452, 640, 512, 700], 15, 165, INK, 8)
        arc(d, [512, 640, 572, 700], 15, 165, INK, 8)
    else:  # flat, tight-lipped denial
        line(d, [(466, 684), (558, 684)], INK, 9)
        line(d, [(466, 684), (452, 672)], INK, 8)
        line(d, [(558, 684), (572, 672)], INK, 8)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in ((-16, -26), (8, 0), (32, 26)):
            line(d, [(512 + sgn * 92, 646 + dy),
                     (512 + sgn * 252, 646 + dy + tilt)], (255, 255, 255), 6)
    # blush
    for cx in (330, 694):
        ell(d, [cx - 44, 614, cx + 44, 662], fill=(255, 150, 150))


def draw_paws(d, v):
    fur, cream = v["fur"], v["cream"]
    # one paw raised in a shrug, pads to the viewer: "not me"
    line(d, [(318, 800), (216, 668)], fur, 74)
    line(d, [(318, 800), (216, 668)], INK, 82)
    line(d, [(318, 800), (216, 668)], fur, 66)
    ell(d, [146, 566, 282, 702], fill=fur, outline=INK, width=7 * SS)
    ell(d, [182, 622, 246, 682], fill=(255, 168, 184))
    for cx, cy in [(176, 596), (214, 582), (252, 596)]:
        ell(d, [cx - 17, cy - 21, cx + 17, cy + 21], fill=(255, 168, 184),
            outline=INK, width=3 * SS)
    # the other paw still planted on the keys, mashing them
    line(d, [(706, 812), (828, 896)], INK, 86)
    line(d, [(706, 812), (828, 896)], fur, 70)
    ell(d, [754, 836, 904, 972], fill=fur, outline=INK, width=7 * SS)
    ell(d, [792, 872, 866, 938], fill=cream)
    for dx in (-44, 0, 44):
        line(d, [(829 + dx, 852), (829 + dx, 888)], INK, 7)


def draw_extras(img, d, v):
    if v.get("halo"):
        layer = Image.new("RGBA", (420 * SS, 160 * SS), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse(sc([30, 42, 390, 118]), outline=(255, 205, 60, 255),
                   width=17 * SS)
        layer = layer.rotate(13, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(layer, (int(512 * SS - layer.width / 2),
                                    int(238 * SS - layer.height / 2)))
    if v.get("sweat"):
        for cx, cy, s in [(238, 470, 1.0), (792, 430, 0.8), (820, 540, 0.6)]:
            pts = [(cx, cy - 44 * s), (cx + 26 * s, cy + 18 * s),
                   (cx - 26 * s, cy + 18 * s)]
            poly(d, pts, fill=(110, 200, 255), outline=INK, width=4 * SS)
            ell(d, [cx - 26 * s, cy - 8 * s, cx + 26 * s, cy + 38 * s],
                fill=(110, 200, 255), outline=INK, width=4 * SS)
    if v.get("shake"):
        for sgn in (-1, 1):
            for dy in (-110, 0, 110):
                x = 512 + sgn * 292
                line(d, [(x, 548 + dy - 34), (x + sgn * 34, 548 + dy),
                         (x, 548 + dy + 34)], (255, 255, 255), 10)
    if v.get("speech"):
        poly(d, [(286, 218), (398, 452), (216, 238)], fill=(255, 255, 255),
             outline=INK, width=5 * SS)
        rr(d, [26, 104, 356, 240], 42, fill=(255, 255, 255), outline=INK,
           width=6 * SS)
        text(d, (191, 172), v["speech"], v.get("speech_size", 58), INK,
             anchor="mm", stroke=2)


VARIANTS = {
    1: dict(  # orange tabby, tilted halo, "who, me?", deleting files
        fur=(245, 150, 60), dark=(199, 102, 32), cream=(255, 236, 205),
        eyes=(52, 140, 84), stripes=True, halo=True, sweat=True,
        speech="who, me?", mouth="o", look=(-26, -16),
        bg=((24, 34, 64), (16, 60, 74)), desk=(86, 58, 44),
        doc="important_document.docx",
        screen=["asdfghjkl;;;;", "qwertyuiop[]", "zzzzzzzzzzzz"],
        banner="DELETING 99%!"),
    2: dict(  # black cat, no caption, huge sideways eyes, flat ear
        fur=(56, 56, 72), dark=(34, 34, 46), cream=(214, 214, 230),
        eyes=(120, 220, 110), flat_ear="right", mouth="flat",
        look=(-32, -6), head_scale=1.06,
        bg=((30, 26, 58), (52, 30, 78)), desk=(64, 48, 72),
        doc="untitled - do not touch",
        screen=["lkjhgfdsa!!!", "pppppppppppp", "0987654321;;"],
        banner="SENT TO ALL!"),
    3: dict(  # grey cat, sweat, the screen blames the dog
        fur=(158, 166, 184), dark=(112, 120, 140), cream=(240, 244, 252),
        eyes=(70, 130, 220), stripes=True, sweat=True, mouth="w",
        look=(28, -18),
        bg=((18, 52, 60), (24, 84, 80)), desk=(74, 62, 48),
        doc="homework_FINAL_v9.docx",
        screen=["asdf asdf asdf", "the dog did it", "woof woof woof"],
        banner=None),
    4: dict(  # orange tabby under interrogation spotlight, no speech
        fur=(245, 150, 60), dark=(199, 102, 32), cream=(255, 236, 205),
        eyes=(52, 140, 84), stripes=True, sweat=True, flat_ear="left",
        mouth="o", look=(0, -30), spotlight=True,
        bg=((12, 14, 30), (26, 28, 52)), desk=(52, 40, 36),
        doc="tax_returns_2026.xlsx",
        screen=[";;;;;;;;;;;;", "asdfghjkl;;;", "enter enter enter"],
        banner="FORMULA GONE!"),
    5: dict(  # white cat, halo, tiny speech, sleepy gibberish
        fur=(246, 244, 240), dark=(206, 202, 196), cream=(255, 255, 255),
        eyes=(90, 170, 230), halo=True, mouth="w", look=(-24, 10),
        speech="never touched it", speech_size=40,
        bg=((38, 30, 76), (20, 70, 96)), desk=(92, 66, 50),
        doc="presentation.key",
        screen=["zzzzzzzzzzzz", "mnbvcxzlkjhg", "slide 47 of 47"],
        banner="LIVE NOW!"),
    6: dict(  # calico, head-shake denial, "not me!"
        fur=(250, 246, 238), dark=(200, 190, 178), cream=(255, 255, 255),
        eyes=(220, 150, 40), calico=True, shake=True, sweat=True,
        speech="not me!", mouth="o", look=(26, -14),
        bg=((52, 26, 64), (84, 36, 70)), desk=(70, 50, 58),
        doc="wedding_photos.zip",
        screen=["qazwsxedcrfv", "tgbyhnujmik,", "ol.p;/[']]]]]"],
        banner="UPLOADING 99%"),
    7: dict(  # hybrid: dog-blame twist + "who, me?" + caught face
        fur=(158, 166, 184), dark=(112, 120, 140), cream=(240, 244, 252),
        eyes=(70, 130, 220), stripes=True, sweat=True,
        speech="who, me?", mouth="o", look=(-28, -16),
        bg=((18, 52, 60), (24, 84, 80)), desk=(74, 62, 48),
        doc="homework_FINAL_v9.docx",
        screen=["asdf asdf asdf", "the dog did it", "woof woof woof"],
        banner="BLAMED!"),
}

FINAL = 7


def render(variant):
    v = VARIANTS[variant]
    img = Image.new("RGBA", (W * SS, H * SS), v["bg"][0] + (255,))
    gradient(img, v["bg"][0], v["bg"][1])
    d = ImageDraw.Draw(img)
    if v.get("spotlight"):
        cone = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cone)
        cd.polygon([(x * SS, y * SS) for x, y in
                    [(512, -40), (120, 1024), (904, 1024)]],
                   fill=(255, 240, 190, 70))
        img.alpha_composite(cone)
        d = ImageDraw.Draw(img)
    for glow in draw_monitor(d, v):
        img.alpha_composite(glow)
        d = ImageDraw.Draw(img)
    draw_keyboard(d, v)
    draw_tail(d, v)
    draw_cat(d, v)
    draw_paws(d, v)
    draw_extras(img, d, v)
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    return out


def main(argv):
    variant = FINAL
    path = "/output/entry.png"
    if len(argv) > 1:
        variant = int(argv[1])
    if len(argv) > 2:
        path = argv[2]
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    render(variant).save(path, "PNG", optimize=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
