"""Deny Everything: a golden retriever, one exploded cushion, zero regrets.

Draws a 1024x1024 editorial cartoon to /output/entry.png using only the
standard library: shapes are scanline-rasterised at 2x and box-downsampled
for anti-aliasing, then encoded as PNG with zlib/struct.

The gag: the dog raises one paw in a firm "stop, I know nothing" gesture
under a speech bubble asking "WHAT CUSHION?", while 47 counted fluff puffs
-- including a full fluff beard, moustache and wig stuck to its own face --
plus a trail of pawprints in the fluff give it away.
"""

import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)
puffs = 0                  # counted fluff puffs, asserted at the end


def _set(x, y, rgb):
    i = (y * W + x) * 3
    buf[i:i + 3] = bytes(rgb)


def poly(pts, rgb):
    """Scanline-fill a polygon given in 1024-space coordinates."""
    p = [(x * S, y * S) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        row = bytes(rgb)
        for a, b in zip(xs[::2], xs[1::2]):
            x0, x1 = max(0, int(a)), min(W, int(b) + 1)
            if x1 > x0:
                i = (y * W + x0) * 3
                buf[i:i + (x1 - x0) * 3] = row * (x1 - x0)


def ellipse(cx, cy, rx, ry, rgb, rot=0.0):
    pts = []
    for k in range(48):
        t = 2 * math.pi * k / 48
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    poly(pts, rgb)


def rrect(x, y, w, h, r, rgb):
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                       (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for k in range(9):
            a = math.radians(a0 + 90 * k / 8)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(pts, rgb)


def line(p1, p2, width, rgb):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    n = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / n * width / 2, dx / n * width / 2
    poly([(p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny),
          (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)], rgb)
    ellipse(p1[0], p1[1], width / 2, width / 2, rgb)
    ellipse(p2[0], p2[1], width / 2, width / 2, rgb)


def outline_ellipse(cx, cy, rx, ry, rgb, rot=0.0, wdt=7):
    ellipse(cx, cy, rx + wdt, ry + wdt, INK, rot)
    ellipse(cx, cy, rx, ry, rgb, rot)


def puff(cx, cy, r, shade=False):
    """One counted ball of cushion fluff with a soft grey underside."""
    global puffs
    puffs += 1
    ellipse(cx, cy + r * 0.18, r, r * 0.82, FLUFF_SH)
    ellipse(cx - r * 0.22, cy - r * 0.12, r * 0.82, r * 0.72, WHITE)
    ellipse(cx + r * 0.38, cy + r * 0.05, r * 0.55, r * 0.5,
            FLUFF_SH if shade else WHITE)


INK = (62, 39, 28)
WALL = (246, 226, 190)
FLOOR = (196, 138, 92)
RUG = (168, 74, 64)
TEAL = (24, 116, 118)
TEAL_D = (15, 82, 88)
TEAL_L = (52, 150, 148)
GOLD = (232, 164, 62)
GOLD_D = (196, 122, 38)
CREAM = (252, 231, 188)
WHITE = (255, 253, 248)
FLUFF_SH = (226, 231, 234)
PINK = (226, 130, 130)


def scene():
    # Room: wall, floor, rug, one crooked picture knocked by the blast.
    poly([(0, 0), (1024, 0), (1024, 1024), (0, 1024)], WALL)
    poly([(0, 800), (1024, 800), (1024, 1024), (0, 1024)], FLOOR)
    ellipse(512, 940, 470, 95, RUG)
    ellipse(512, 940, 380, 68, (188, 96, 82))
    poly([(858, 92), (968, 128), (940, 240), (830, 204)], INK)
    poly([(866, 108), (952, 136), (930, 224), (846, 196)], (150, 196, 210))
    ellipse(898, 158, 26, 26, (250, 214, 110))
    puff(852, 96, 20)

    # Sofa: back, intact side cushions, arms, base, legs.
    rrect(118, 318, 788, 360, 70, INK)
    rrect(128, 328, 768, 340, 62, TEAL)
    rrect(150, 352, 210, 250, 46, TEAL_L)          # left cushion, innocent
    rrect(664, 352, 210, 250, 46, TEAL_L)          # right cushion, innocent
    line((255, 380), (255, 575), 6, TEAL_D)
    line((769, 380), (769, 575), 6, TEAL_D)
    rrect(96, 628, 832, 196, 46, INK)
    rrect(106, 638, 812, 176, 40, TEAL_D)
    rrect(58, 452, 168, 372, 62, INK)
    rrect(68, 462, 148, 352, 54, TEAL)
    rrect(798, 452, 168, 372, 62, INK)
    rrect(808, 462, 148, 352, 54, TEAL)
    for x in (170, 818):
        poly([(x, 820), (x + 38, 820), (x + 30, 884), (x + 8, 884)], INK)

    # The crime scene: burst centre cushion, torn flaps, dark crater.
    ellipse(512, 706, 282, 104, INK)
    ellipse(512, 700, 272, 96, (10, 58, 64))
    for pts in (
        [(252, 700), (330, 612), (372, 706), (300, 742)],
        [(772, 700), (694, 612), (652, 706), (724, 742)],
        [(330, 748), (420, 676), (470, 762), (382, 788)],
        [(694, 748), (604, 676), (554, 762), (642, 788)],
    ):
        poly(pts, TEAL_L)
        poly([(x, y + 10) for x, y in pts[:2]] + pts[2:], TEAL)

    # Fluff explosion halo behind the dog: a starburst of white.
    star = []
    for k in range(36):
        a = 2 * math.pi * k / 36
        r = 348 if k % 2 == 0 else 252
        star.append((512 + r * math.cos(a), 512 + r * 0.92 * math.sin(a)))
    poly(star, FLUFF_SH)
    star2 = [(512 + (x - 512) * 0.94, 512 + (y - 512) * 0.94) for x, y in star]
    poly(star2, WHITE)
    for cx, cy, r in ((210, 300, 46), (820, 286, 52), (168, 520, 54),
                      (862, 512, 58), (300, 168, 40), (724, 150, 44),
                      (512, 118, 48), (120, 700, 50), (906, 706, 52)):
        puff(cx, cy, r)

    dog()
    foreground()


def dog():
    # Tail wagging out of the crater, unbothered.
    line((668, 700), (792, 612), 58, GOLD_D)
    ellipse(800, 604, 52, 34, GOLD, -0.6)
    puff(812, 566, 24)

    # Body planted proudly in the middle of the wreckage.
    outline_ellipse(512, 612, 196, 228, GOLD)
    ellipse(512, 648, 128, 178, CREAM)
    # Hind paws splayed either side, sitting like royalty.
    outline_ellipse(330, 796, 86, 44, GOLD, 0.25)
    outline_ellipse(694, 796, 86, 44, GOLD, -0.25)
    for x in (300, 336, 664, 700):
        line((x, 776), (x - 6, 812), 7, INK)
    # Left front leg straight down, paw resting on the evidence.
    line((438, 610), (430, 792), 90, INK)
    line((438, 610), (430, 792), 76, GOLD)
    outline_ellipse(428, 806, 56, 36, GOLD)
    for x in (404, 430, 456):
        line((x, 788), (x, 820), 7, INK)

    # Head high, ears flopped, conscience clear.
    outline_ellipse(512, 336, 172, 156, GOLD)
    ellipse(356, 392, 62, 148, GOLD_D, 0.28)      # ears over the outline
    ellipse(668, 392, 62, 148, GOLD_D, -0.28)
    ellipse(362, 398, 40, 118, GOLD, 0.28)
    ellipse(662, 398, 40, 118, GOLD, -0.28)
    ellipse(512, 402, 104, 84, CREAM)             # muzzle
    outline_ellipse(512, 366, 44, 32, INK)        # nose
    ellipse(496, 354, 14, 9, (120, 96, 84))
    # Eyes glancing sideways at the accuser; brows innocently raised.
    for cx in (442, 582):
        ellipse(cx, 300, 34, 38, WHITE)
        ellipse(cx - 13, 306, 15, 19, INK)
        ellipse(cx - 18, 298, 5, 6, WHITE)
        poly([(cx - 36, 262), (cx + 36, 262), (cx + 36, 290),
              (cx - 36, 296)], GOLD)              # heavy smug eyelid
        line((cx - 36, 292), (cx + 36, 286), 7, INK)
        line((cx - 38, 248), (cx + 30, 238), 13, GOLD_D)
    # Flat smug mouth: not a confession in sight.
    line((512, 398), (512, 428), 8, INK)
    line((452, 438), (512, 428), 9, INK)
    line((512, 428), (574, 434), 9, INK)
    # Right front leg raised in front of the ear: "stop, I know nothing".
    line((610, 580), (748, 486), 92, INK)
    line((610, 580), (748, 486), 78, GOLD)
    line((748, 486), (782, 372), 86, INK)
    line((748, 486), (782, 372), 72, GOLD)
    outline_ellipse(788, 326, 64, 78, GOLD)
    ellipse(788, 344, 35, 43, PINK)               # paw pad facing accuser
    for dx in (-42, -14, 14, 42):
        ellipse(788 + dx, 272 - abs(dx) // 3, 18, 25, GOLD)
        ellipse(788 + dx, 274 - abs(dx) // 3, 9, 13, PINK)

    # The evidence, stuck to the suspect: fluff wig, beard, moustache.
    for cx, cy, r in ((430, 196, 44), (512, 172, 52), (594, 196, 44),
                      (386, 238, 34), (638, 238, 34)):
        puff(cx, cy, r)
    for cx, cy, r in ((408, 452, 40), (460, 492, 44), (512, 504, 46),
                      (564, 492, 44), (616, 452, 40)):
        puff(cx, cy, r)
    puff(452, 420, 26)                            # moustache, left half
    puff(572, 420, 26)                            # moustache, right half
    puff(580, 340, 20)                            # one puff on the cheek


FONT = {
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "?": ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}


def text(x, y, s, scale, rgb):
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    px, py = x + gx * scale, y + gy * scale
                    poly([(px, py), (px + scale + 1, py),
                          (px + scale + 1, py + scale + 1),
                          (px, py + scale + 1)], rgb)
        x += 6 * scale


def foreground():
    # Drifts of fluff across sofa arms, floor and rug.
    for cx, cy, r in ((140, 470, 42), (884, 466, 44), (232, 660, 48),
                      (796, 656, 50), (180, 842, 56), (330, 884, 62),
                      (512, 908, 66), (700, 884, 60), (852, 844, 54),
                      (96, 928, 48), (936, 930, 48), (420, 846, 44),
                      (612, 848, 46), (262, 770, 40), (764, 772, 42)):
        puff(cx, cy, r, shade=True)
    # Pawprints in spilled fluff dust on the rug, leading to the suspect.
    for cx, cy, rot in ((238, 966, 0.4), (330, 936, -0.3), (252, 896, 0.3)):
        ellipse(cx, cy, 21, 16, (240, 238, 230), rot)
        for dx in (-21, 0, 21):
            ellipse(cx + dx, cy - 25, 9, 12, (240, 238, 230), rot)
    # A few last puffs still falling, frozen mid-air.
    for cx, cy, r in ((238, 120, 22), (660, 84, 18), (96, 300, 20),
                      (940, 360, 22), (452, 66, 16), (140, 612, 34),
                      (888, 606, 36), (512, 852, 38)):
        puff(cx, cy, r)

    # The denial itself, in a speech bubble.
    poly([(300, 178), (392, 262), (238, 206)], INK)
    poly([(298, 172), (378, 246), (244, 198)], WHITE)
    rrect(36, 30, 368, 178, 44, INK)
    rrect(46, 40, 348, 158, 38, WHITE)
    text(118, 58, "WHAT", 9, INK)
    text(82, 134, "CUSHION?", 6.5, INK)


def write_png(path):
    """Box-downsample 2x and encode a 1024x1024 RGB PNG."""
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i0, i1 = r0 + 6 * x, r1 + 6 * x
            for c in range(3):
                raw.append((buf[i0 + c] + buf[i0 + 3 + c] +
                            buf[i1 + c] + buf[i1 + 3 + c]) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    assert len(png) <= 1024 * 1024
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    scene()
    assert puffs == 47, puffs
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
    except OSError:
        path = "entry.png"
    write_png(path)


if __name__ == "__main__":
    main()
