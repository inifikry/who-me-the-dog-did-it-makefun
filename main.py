"""Who, Me? The Dog Did It.

One-frame cartoon: a grey tabby caught sitting on a keyboard, denying
everything while the monitor behind it shows the gibberish it typed
and blames the dog. Drawn at 2x and downscaled for smooth edges.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor; design space is 1024x1024
W = H = 1024

INK = (34, 32, 48)
BG_TOP = (38, 84, 124)
BG_BOT = (24, 52, 88)
DESK = (112, 72, 44)
DESK_EDGE = (84, 52, 32)
SCREEN = (240, 248, 255)
SCREEN_BAR = (52, 110, 190)
GREY = (150, 156, 168)
GREY_DARK = (104, 110, 124)
GREY_LIGHT = (196, 200, 210)
CREAM = (246, 240, 226)
PINK = (244, 140, 160)
RED = (214, 40, 48)
YELLOW = (255, 205, 64)
BLUE_DROP = (96, 196, 255)
WHITE = (255, 255, 255)


def font(size):
    return ImageFont.load_default(size=int(size * S))


class Canvas:
    """Thin wrapper so every coordinate is written in 1024-space."""

    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), BG_BOT)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    @staticmethod
    def box(b):
        return [v * S for v in b]

    @staticmethod
    def pts(p):
        return [(x * S, y * S) for x, y in p]

    def ellipse(self, b, fill=None, outline=None, width=1):
        self.d.ellipse(self.box(b), fill=fill, outline=outline,
                       width=int(width * S))

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def rect(self, b, fill=None, outline=None, width=1):
        self.d.rectangle(self.box(b), fill=fill, outline=outline,
                         width=int(width * S))

    def rrect(self, b, radius, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(self.box(b), radius=radius * S, fill=fill,
                                 outline=outline, width=int(width * S))

    def poly(self, p, fill=None, outline=None, width=1):
        self.d.polygon(self.pts(p), fill=fill)
        if outline:
            self.line(p + [p[0]], fill=outline, width=width, joint="curve")

    def line(self, p, fill=INK, width=4, joint=None):
        self.d.line(self.pts(p), fill=fill, width=int(width * S), joint=joint)

    def arc(self, b, start, end, fill=INK, width=5):
        self.d.arc(self.box(b), start, end, fill=fill, width=int(width * S))

    def text(self, xy, s, size, fill=INK, anchor="la", stroke=0,
             stroke_fill=WHITE):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size), fill=fill,
                    anchor=anchor, stroke_width=int(stroke * S),
                    stroke_fill=stroke_fill)

    def text_width(self, s, size):
        return self.d.textlength(s, font=font(size)) / S


def draw_background(c):
    # Vertical gradient wall.
    for y in range(H):
        t = y / H
        col = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t)
                    for i in range(3))
        c.rect([0, y, W, y + 1], fill=col)
    # Soft spotlight glow behind the cat.
    for r, alpha in [(430, 26), (360, 34), (290, 44)]:
        c.ellipse([360 - r, 430 - r, 360 + r, 430 + r],
                  fill=(255, 236, 170, alpha))
    # A few wall sparkles / alarm marks.
    for cx, cy, r in [(86, 300, 16), (950, 640, 14), (70, 560, 12)]:
        c.line([(cx - r, cy), (cx + r, cy)], fill=YELLOW, width=7)
        c.line([(cx, cy - r), (cx, cy + r)], fill=YELLOW, width=7)
    # Desk surface along the bottom.
    c.poly([(0, 812), (W, 812), (W, H), (0, H)], fill=DESK)
    c.line([(0, 812), (W, 812)], fill=DESK_EDGE, width=8)


def draw_monitor(c):
    # Stand first, then the bezel and glowing screen.
    c.poly([(742, 600), (838, 600), (866, 700), (714, 700)],
           fill=(44, 46, 60), outline=INK, width=6)
    c.rrect([664, 688, 916, 722], 14, fill=(44, 46, 60), outline=INK, width=6)
    c.rrect([512, 58, 992, 622], 26, fill=(36, 38, 54), outline=INK, width=8)
    c.rrect([536, 84, 968, 596], 14, fill=SCREEN)
    # Window title bar with the doomed document name.
    c.rrect([536, 84, 968, 150], 14, fill=SCREEN_BAR)
    c.rect([536, 128, 968, 150], fill=SCREEN_BAR)
    for i, col in enumerate([(255, 96, 88), (255, 196, 64), (88, 214, 120)]):
        c.circle(566 + i * 34, 117, 11, fill=col, outline=INK, width=3)
    c.text((792, 117), "homework_FINAL_v9.docx", 24, fill=WHITE,
           anchor="mm")
    # The gibberish the cat typed, big enough to read as a thumbnail.
    lines = [
        ("asdf asdf asdf", INK, 46),
        ("asdfghjkl asdf", INK, 46),
        ("qwerty asdf asdf", INK, 42),
        ("the dog did it", RED, 52),
        ("woof woof woof", RED, 46),
    ]
    y = 196
    for s, col, size in lines:
        c.text((752, y), s, size, fill=col, anchor="mm")
        y += 66
    # Blinking-style cursor block after the last line.
    c.rect([916, 452, 940, 492], fill=INK)
    # Small paw-print "signature" in the corner of the document.
    c.ellipse([574, 520, 616, 556], fill=GREY_DARK)
    for dx, dy in [(-16, -22), (2, -30), (20, -22)]:
        c.ellipse([595 + dx - 9, 538 + dy - 12, 595 + dx + 9, 538 + dy + 12],
                  fill=GREY_DARK)


def draw_keyboard(c):
    # Slightly trapezoidal keyboard the cat is parked on.
    c.poly([(96, 806), (928, 806), (976, 972), (48, 972)],
           fill=(58, 60, 78), outline=INK, width=9)
    c.poly([(120, 826), (904, 826), (938, 950), (86, 950)],
           fill=(76, 80, 102))
    # Rows of chunky keys; a few are lit up where paws landed.
    lit = {(0, 3), (1, 6), (2, 2), (2, 7), (0, 8)}
    for row in range(3):
        y = 838 + row * 38
        for col in range(11):
            x = 132 + col * 70 + row * 8
            fill = YELLOW if (row, col) in lit else (228, 232, 244)
            c.rrect([x, y, x + 56, y + 28], 7, fill=fill, outline=INK, width=4)
    # Space bar.
    c.rrect([332, 950 - 28, 692, 950], 8, fill=(228, 232, 244),
            outline=INK, width=4)


def stripe(c, x, y, length, angle_deg, width=13):
    a = math.radians(angle_deg)
    c.line([(x, y), (x + length * math.cos(a), y + length * math.sin(a))],
           fill=GREY_DARK, width=width)


def draw_cat(c):
    cx = 372  # head centre x; the face is the thumbnail focus
    # Tail curling out from behind the body, striped tip up.
    c.line([(540, 760), (640, 742), (690, 664), (668, 584)],
           fill=GREY, width=58, joint="curve")
    c.line([(540, 760), (640, 742), (690, 664), (668, 584)],
           fill=INK, width=64, joint="curve")
    c.line([(540, 760), (640, 742), (690, 664), (668, 584)],
           fill=GREY, width=50, joint="curve")
    stripe(c, 668, 612, 34, 18, 12)
    stripe(c, 684, 664, 34, 40, 12)

    # Sitting body on the keyboard.
    c.ellipse([cx - 205, 520, cx + 205, 880], fill=GREY, outline=INK, width=9)
    c.ellipse([cx - 118, 612, cx + 118, 862], fill=CREAM)
    for dx, ang in [(-168, 24), (168, 156), (-178, -8), (178, 188)]:
        stripe(c, cx + dx, 668, 52, ang, 14)

    # Ears, flattened a little in guilt, pink insides.
    c.poly([(cx - 196, 300), (cx - 222, 108), (cx - 58, 196)],
           fill=GREY, outline=INK, width=9)
    c.poly([(cx + 196, 300), (cx + 222, 108), (cx + 58, 196)],
           fill=GREY, outline=INK, width=9)
    c.poly([(cx - 178, 262), (cx - 192, 152), (cx - 92, 206)], fill=PINK)
    c.poly([(cx + 178, 262), (cx + 192, 152), (cx + 92, 206)], fill=PINK)

    # Big round head.
    c.ellipse([cx - 228, 168, cx + 228, 596], fill=GREY, outline=INK, width=10)
    # Forehead tabby stripes.
    for dx in (-84, -28, 28, 84):
        stripe(c, cx + dx, 196, 58, 90, 15)
    # Cheek stripes.
    stripe(c, cx - 216, 392, 56, 14, 13)
    stripe(c, cx - 208, 442, 52, -6, 13)
    stripe(c, cx + 216, 392, 56, 166, 13)
    stripe(c, cx + 208, 442, 52, 186, 13)
    # Cream muzzle.
    c.ellipse([cx - 128, 428, cx + 128, 574], fill=CREAM)

    # Raised innocent eyebrows.
    c.arc([cx - 168, 258, cx - 44, 340], 195, 335, fill=INK, width=11)
    c.arc([cx + 44, 258, cx + 168, 340], 205, 345, fill=INK, width=11)

    # Huge wide eyes glancing sideways, away from the evidence.
    for ex in (cx - 104, cx + 104):
        c.ellipse([ex - 62, 316, ex + 62, 452], fill=WHITE,
                   outline=INK, width=8)
        c.circle(ex + 26, 372, 27, fill=INK)
        c.circle(ex + 35, 361, 9, fill=WHITE)
        c.circle(ex + 16, 386, 5, fill=WHITE)

    # Pink nose and the tiny shocked "o" mouth of denial.
    c.poly([(cx - 26, 462), (cx + 26, 462), (cx, 490)], fill=PINK,
           outline=INK, width=5)
    c.ellipse([cx - 27, 504, cx + 27, 560], fill=(120, 44, 56),
              outline=INK, width=7)
    c.ellipse([cx - 15, 530, cx + 15, 554], fill=PINK)
    # Blush cheeks.
    c.ellipse([cx - 196, 452, cx - 126, 496], fill=(244, 140, 160, 150))
    c.ellipse([cx + 126, 452, cx + 196, 496], fill=(244, 140, 160, 150))
    # Whiskers.
    for side in (-1, 1):
        for dy, tilt in [(-16, -14), (6, 0), (28, 14)]:
            c.line([(cx + side * 92, 486 + dy),
                    (cx + side * 238, 486 + dy + tilt)],
                   fill=INK, width=6)

    # Sweat drops flying off: caught red-pawed.
    for dx, dy, r in [(-262, 238, 30), (-292, 372, 24), (238, 138, 28)]:
        x, y = cx + dx, dy
        c.poly([(x, y - r * 1.5), (x - r * 0.72, y + r * 0.4),
                (x + r * 0.72, y + r * 0.4)], fill=BLUE_DROP,
               outline=INK, width=5)
        c.circle(x, y + r * 0.42, r * 0.72, fill=BLUE_DROP, outline=INK,
                 width=5)
        c.circle(x - r * 0.25, y + r * 0.2, r * 0.2, fill=WHITE)

    # Left arm raised in a shrug, paw pad showing.
    c.line([(cx - 168, 648), (cx - 286, 540)], fill=INK, width=86,
           joint="curve")
    c.line([(cx - 168, 648), (cx - 286, 540)], fill=GREY, width=70,
           joint="curve")
    stripe(c, cx - 238, 576, 40, 128, 12)
    px, py = cx - 302, 512
    c.circle(px, py, 62, fill=GREY_LIGHT, outline=INK, width=9)
    c.ellipse([px - 30, py - 2, px + 30, py + 44], fill=PINK,
              outline=INK, width=5)
    for dx, dy in [(-40, -30), (-14, -44), (14, -44), (40, -30)]:
        c.circle(px + dx, py + dy, 15, fill=PINK, outline=INK, width=4)

    # Right paw still planted squarely on the keys. Busted.
    c.line([(cx + 158, 676), (cx + 252, 822)], fill=INK, width=90,
           joint="curve")
    c.line([(cx + 158, 676), (cx + 252, 822)], fill=GREY, width=74,
           joint="curve")
    stripe(c, cx + 206, 740, 44, 24, 12)
    px, py = cx + 268, 856
    c.ellipse([px - 78, py - 44, px + 78, py + 48], fill=GREY_LIGHT,
              outline=INK, width=9)
    for dx in (-46, -16, 16, 46):
        c.line([(px + dx, py + 44), (px + dx, py + 14)], fill=INK, width=6)
    # Little key-press burst marks around the planted paw.
    for dx, dy in [(-104, -30), (104, -36), (88, 34)]:
        x, y = px + dx, py + dy
        c.line([(x - 18, y), (x + 18, y)], fill=YELLOW, width=9)
        c.line([(x, y - 18), (x, y + 18)], fill=YELLOW, width=9)


def draw_speech_bubble(c):
    # Bubble top-left, tail pointing at the cat's mouth.
    c.poly([(238, 168), (330, 150), (330, 300)], fill=WHITE)
    c.ellipse([18, 26, 392, 196], fill=WHITE, outline=INK, width=9)
    c.poly([(252, 172), (332, 158), (338, 292)], fill=WHITE)
    c.line([(252, 172), (338, 292)], fill=INK, width=8)
    c.line([(332, 158), (338, 292)], fill=INK, width=8)
    c.text((205, 112), "who, me?", 74, fill=INK, anchor="mm")


def draw_blamed_stamp(c):
    # Rotated red stamp slapped across the monitor's lower corner.
    stamp = Image.new("RGBA", (500 * S, 172 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(stamp)
    d.rounded_rectangle([14 * S, 14 * S, 486 * S, 158 * S], radius=24 * S,
                        outline=RED + (255,), width=12 * S)
    d.text((250 * S, 88 * S), "BLAMED!", font=font(92), fill=RED + (255,),
           anchor="mm")
    stamp = stamp.rotate(14, expand=True, resample=Image.BICUBIC)
    c.img.paste(stamp, (int(496 * S), int(512 * S)), stamp)


def main():
    c = Canvas()
    draw_background(c)
    draw_monitor(c)
    draw_keyboard(c)
    draw_cat(c)
    draw_speech_bubble(c)
    draw_blamed_stamp(c)
    out = c.img.resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
