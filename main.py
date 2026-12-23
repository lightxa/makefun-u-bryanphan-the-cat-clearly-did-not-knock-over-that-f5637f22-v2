#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Pure stdlib programmatic illustration. Renders at 2x and downsamples
to a 1024x1024 PNG written to output/entry.png (also /output when run
in the grader sandbox layout, via a relative output dir).
"""
import math
import os
import struct
import zlib

SS = 2
W = 1024
H = 1024
CW = W * SS
CH = H * SS
canvas = bytearray(CW * CH * 3)


def C(hexs):
    return (int(hexs[0:2], 16), int(hexs[2:4], 16), int(hexs[4:6], 16))


# palette
TEAL_D = C("0e5a63")
TEAL = C("177e89")
TEAL_L = C("2a9dab")
CREAM = C("fff3d6")
WOOD = C("c98a4b")
WOOD_D = C("a96f35")
WOOD_L = C("e0aa68")
ORANGE = C("f59b3c")
ORANGE_D = C("d97a24")
ORANGE_DD = C("b95e14")
CAT_CREAM = C("ffe8c2")
PINK = C("f28ba8")
PINK_D = C("d95d84")
RED = C("d93a2b")
RED_D = C("a82418")
RED_L = C("f2604a")
COFFEE = C("4a2410")
COFFEE_L = C("7a4322")
INK = C("2b1a12")
WHITE = C("ffffff")
GOLD = C("ffd23f")
GOLD_D = C("e8a812")


def span(x0, x1, y, color, alpha=255):
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(round(x0)))
    x1 = min(CW - 1, int(round(x1)))
    if x1 < x0:
        return
    base = (y * CW + x0) * 3
    n = x1 - x0 + 1
    if alpha >= 255:
        canvas[base:base + n * 3] = bytes(color) * n
    else:
        a = alpha / 255.0
        ia = 1.0 - a
        r, g, b = color
        for i in range(base, base + n * 3, 3):
            canvas[i] = int(canvas[i] * ia + r * a)
            canvas[i + 1] = int(canvas[i + 1] * ia + g * a)
            canvas[i + 2] = int(canvas[i + 2] * ia + b * a)


def rect(x0, y0, x1, y1, color, alpha=255):
    for y in range(int(y0 * SS), int(y1 * SS)):
        span(x0 * SS, x1 * SS, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0 = int(math.floor(cy - ry))
    y1 = int(math.ceil(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry if ry else 0
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(max(0.0, 1 - t * t))
        span(cx - dx, cx + dx, y, color, alpha)


def polygon(points, color, alpha=255):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0 = int(math.floor(min(ys)))
    y1 = int(math.ceil(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x_a, y_a = pts[i]
            x_b, y_b = pts[(i + 1) % n]
            if (y_a <= y < y_b) or (y_b <= y < y_a):
                t = (y - y_a) / (y_b - y_a)
                xs.append(x_a + t * (x_b - x_a))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(xs[i], xs[i + 1], y, color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def stamp_path(points, r, color, alpha=255):
    """Thick stroke by stamping circles along a polyline."""
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist / max(1.0, r * 0.35)))
        for s in range(steps + 1):
            t = s / steps
            circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color, alpha)


def bezier(p0, p1, p2, p3, n=60):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def ellipse_ring(cx, cy, rx, ry, r, color, alpha=255, a0=0.0, a1=math.tau):
    pts = []
    steps = 90
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    stamp_path(pts, r, color, alpha)


def pawprint(cx, cy, scale, angle, color=COFFEE, alpha=235):
    ca, sa = math.cos(angle), math.sin(angle)
    def rot(dx, dy):
        return (cx + (dx * ca - dy * sa) * scale, cy + (dx * sa + dy * ca) * scale)
    # main pad
    px, py = rot(0, 6)
    ellipse(px, py, 17 * scale, 13 * scale, color, alpha)
    for dx, dy in [(-20, -8), (-7, -15), (7, -15), (20, -8)]:
        px, py = rot(dx, dy)
        ellipse(px, py, 7.5 * scale, 9.5 * scale, color, alpha)


def star(cx, cy, r, color):
    polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
             (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
             (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
             (cx - r * 0.28, cy - r * 0.28)], color)


def draw():
    # ---- wall: vertical teal gradient bands
    for i in range(64):
        t = i / 63
        col = tuple(int(TEAL_L[k] * (1 - t) + TEAL_D[k] * t) for k in range(3))
        rect(0, i * 11, W, i * 11 + 12, col)
    # soft light blob upper left
    ellipse(210, 150, 330, 210, C("57c4cf"), 70)
    ellipse(210, 150, 220, 140, C("8fd8de"), 60)

    # crooked picture frame on wall, right side (something also got bumped)
    polygon([(742, 92), (952, 128), (928, 300), (718, 262)], C("7a4a21"))
    polygon([(760, 116), (930, 146), (912, 278), (740, 246)], CREAM)
    # tiny fish drawing inside frame
    ellipse(828, 198, 52, 26, C("f2a541"))
    polygon([(872, 198), (902, 176), (902, 220)], C("f2a541"))
    circle(806, 190, 6, INK)
    stamp_path(bezier((772, 232), (812, 218), (852, 244), (894, 228)), 4, TEAL)

    # hanging lamp glow dots / bunting left top
    stamp_path(bezier((0, 60), (180, 130), (360, 130), (540, 40)), 3, C("0a454d"))
    for bx, by, col in [(90, 92, RED_L), (190, 112, GOLD), (290, 112, C("7fd1ae")),
                        (390, 96, PINK), (480, 66, C("8fd8de"))]:
        polygon([(bx - 22, by), (bx + 22, by), (bx, by + 40)], col)

    # ---- table
    polygon([(0, 648), (W, 600), (W, H), (0, H)], WOOD)
    polygon([(0, 648), (W, 600), (W, 648), (0, 700)], WOOD_L)
    # plank seams
    for yy in (760, 860, 950):
        stamp_path([(0, yy + 26), (W, yy - 22)], 3, WOOD_D, 160)
    for xx in (180, 470, 760):
        stamp_path([(xx, 680), (xx - 40, H)], 3, WOOD_D, 110)
    # table edge shadow line under wall
    stamp_path([(0, 648), (W, 600)], 5, C("6e451c"), 180)

    # ---- coffee spill (under everything on table, spreading to viewer)
    ellipse(640, 880, 300, 92, COFFEE)
    ellipse(520, 920, 230, 74, COFFEE)
    ellipse(760, 846, 210, 66, COFFEE)
    ellipse(430, 872, 120, 44, COFFEE)
    ellipse(880, 918, 130, 48, COFFEE)
    ellipse(600, 966, 190, 44, COFFEE)
    # glossy highlights on spill
    ellipse(560, 884, 120, 26, COFFEE_L, 200)
    ellipse(740, 850, 90, 18, COFFEE_L, 190)
    ellipse(470, 928, 70, 14, C("9a5c33"), 170)
    ellipse(660, 952, 80, 12, C("9a5c33"), 150)
    # splash droplets flying / landed
    for dx, dy, r in [(452, 800, 13), (500, 764, 9), (410, 846, 10),
                      (928, 800, 12), (962, 862, 9), (872, 760, 8),
                      (356, 918, 9), (300, 962, 7), (982, 946, 8)]:
        circle(dx, dy, r, COFFEE)
    for dx, dy, r in [(560, 700, 8), (600, 664, 6), (522, 728, 6)]:
        circle(dx, dy, r, COFFEE)  # mid air droplets near paw

    # coffee paw prints: trail from spill back to the cat
    pawprint(468, 946, 0.95, -0.5)
    pawprint(392, 982, 0.9, -0.35)
    pawprint(560, 990, 0.8, -0.7)

    # ---- cat shadow
    ellipse(386, 948, 280, 58, C("7a4d1e"), 150)

    # ---- tail curled around front, tip dipped in coffee
    tail = bezier((168, 760), (60, 900), (220, 1006), (470, 972))
    stamp_path(tail, 42, ORANGE_D)
    stamp_path(tail, 34, ORANGE)
    # tail stripes
    for tx, ty in [(118, 862), (196, 946), (300, 982), (404, 978)]:
        stamp_path([(tx - 6, ty - 30), (tx + 10, ty + 30)], 11, ORANGE_DD)
    # coffee soaked tail tip
    ellipse(486, 968, 46, 30, COFFEE)
    ellipse(472, 958, 26, 14, COFFEE_L)

    # ---- body: sitting upright, big
    ellipse(386, 724, 238, 258, ORANGE)
    ellipse(386, 724, 238, 258, ORANGE)  # solid base
    # side shading
    ellipse(196, 760, 70, 190, ORANGE_D, 120)
    ellipse(576, 760, 62, 180, ORANGE_D, 100)
    # haunches
    ellipse(196, 862, 112, 128, ORANGE)
    ellipse(574, 862, 108, 124, ORANGE)
    ellipse(196, 862, 112, 128, ORANGE_D, 60)
    # cream chest / belly
    ellipse(386, 770, 138, 188, CAT_CREAM)
    ellipse(386, 800, 104, 140, C("fff6e3"))
    # body stripes on shoulders
    for sx, sy, ex, ey in [(222, 612, 286, 640), (214, 676, 280, 696),
                           (552, 612, 490, 640), (560, 676, 496, 696)]:
        stamp_path([(sx, sy), (ex, ey)], 12, ORANGE_DD)

    # left front leg straight down, paw planted by a paw print
    stamp_path([(318, 760), (306, 922)], 40, ORANGE)
    stamp_path([(318, 760), (306, 922)], 32, C("f7ac52"))
    ellipse(302, 946, 56, 32, ORANGE)
    for tx in (272, 302, 332):
        stamp_path([(tx, 928), (tx, 958)], 4, ORANGE_DD)
    # coffee smudge on planted paw
    ellipse(330, 958, 30, 16, COFFEE, 220)

    # ---- raised right paw: still in the air, dripping (the evidence)
    stamp_path([(520, 700), (612, 600), (676, 516)], 40, ORANGE_D)
    stamp_path([(520, 700), (612, 600), (676, 516)], 32, ORANGE)
    # paw pad facing viewer
    ellipse(692, 492, 58, 64, ORANGE)
    ellipse(692, 508, 30, 26, PINK)
    for tx, ty in [(652, 452), (682, 438), (714, 440), (738, 460)]:
        ellipse(tx, ty, 14, 18, PINK)
    # coffee drop falling from raised paw, clear of the arm silhouette
    polygon([(648, 548), (668, 600), (628, 600)], COFFEE)
    circle(648, 602, 21, COFFEE)
    circle(640, 594, 7, COFFEE_L)
    circle(648, 648, 10, COFFEE)
    circle(648, 682, 7, COFFEE)

    # ---- head
    # ears
    polygon([(222, 300), (196, 108), (356, 196)], ORANGE)
    polygon([(550, 300), (576, 108), (416, 196)], ORANGE)
    polygon([(240, 272), (228, 150), (322, 204)], PINK)
    polygon([(532, 272), (544, 150), (450, 204)], PINK)
    ellipse(386, 368, 216, 192, ORANGE)
    # cheek fluff
    ellipse(196, 440, 62, 84, ORANGE)
    ellipse(576, 440, 62, 84, ORANGE)
    # muzzle cream
    ellipse(386, 470, 128, 84, CAT_CREAM)
    ellipse(386, 452, 96, 62, C("fff6e3"))
    # forehead stripes
    for sx in (322, 386, 450):
        stamp_path([(sx, 196), (sx, 252)], 13, ORANGE_DD)
    # cheek stripes
    stamp_path([(196, 420), (258, 436)], 10, ORANGE_DD)
    stamp_path([(576, 420), (514, 436)], 10, ORANGE_DD)

    # halo of innocence, tilted, with sparkles
    ellipse_ring(386, 118, 118, 30, 13, GOLD_D)
    ellipse_ring(386, 112, 118, 30, 10, GOLD)
    star(232, 92, 22, GOLD)
    star(548, 76, 18, GOLD)
    star(596, 150, 13, C("ffe89a"))

    # raised innocent eyebrows, two separate arcs high above the eyes
    stamp_path(bezier((246, 292), (290, 264), (340, 264), (366, 290)), 8, ORANGE_DD)
    stamp_path(bezier((408, 290), (434, 264), (484, 264), (528, 292)), 8, ORANGE_DD)

    # big wide eyes looking up and away from the mug (to upper left)
    for ex in (306, 468):
        ellipse(ex, 372, 54, 66, WHITE)
    for ex in (306, 468):
        # iris + pupil shifted up-left, away from evidence
        circle(ex - 20, 340, 32, C("3d8b4f"))
        circle(ex - 20, 340, 19, INK)
        circle(ex - 30, 327, 10, WHITE)
        circle(ex - 8, 354, 5, WHITE)
    # eyelid lines
    ellipse_ring(306, 372, 54, 66, 6, INK, 255, math.pi * 1.02, math.pi * 1.98)
    ellipse_ring(468, 372, 54, 66, 6, INK, 255, math.pi * 1.02, math.pi * 1.98)
    # under eye innocent bags
    stamp_path(bezier((258, 462), (306, 482), (354, 462), (354, 462)), 5, ORANGE_D, 170)
    stamp_path(bezier((420, 462), (468, 482), (516, 462), (516, 462)), 5, ORANGE_D, 170)

    # nose + tiny flat mouth (deadpan)
    polygon([(356, 444), (416, 444), (386, 480)], PINK_D)
    ellipse(386, 450, 30, 15, PINK)
    ellipse(374, 445, 10, 6, C("ffc2d4"))
    stamp_path([(386, 476), (386, 492)], 5, INK)
    stamp_path(bezier((386, 492), (366, 506), (348, 500), (340, 488)), 6, INK)
    stamp_path(bezier((386, 492), (406, 506), (424, 500), (432, 488)), 6, INK)
    # blush
    ellipse(244, 470, 36, 20, PINK, 130)
    ellipse(528, 470, 36, 20, PINK, 130)
    # whiskers
    for wy, ey in [(452, 430), (478, 478), (504, 526)]:
        stamp_path([(292, wy), (150, ey)], 5, WHITE)
        stamp_path([(480, wy), (622, ey)], 5, WHITE)

    # ---- knocked over mug, foreground right, lying on its side
    # shadow
    ellipse(792, 884, 196, 44, C("7a4d1e"), 150)
    # handle on top (arc) behind body, slim so it reads as a mug handle
    ellipse_ring(856, 706, 58, 50, 17, RED_D, 255, math.pi * 0.95, math.pi * 2.05)
    ellipse_ring(856, 706, 58, 50, 11, RED, 255, math.pi * 0.95, math.pi * 2.05)
    # mug body: horizontal, opening facing left toward cat
    polygon([(668, 692), (918, 716), (918, 856), (668, 848)], RED)
    ellipse(918, 786, 34, 72, RED)
    ellipse(918, 786, 34, 72, RED_D, 110)
    # body shading + cream stripe + shine
    polygon([(668, 806), (918, 824), (918, 856), (668, 848)], RED_D, 160)
    polygon([(700, 700), (918, 722), (918, 756), (700, 738)], CREAM)
    polygon([(700, 700), (918, 722), (918, 736), (700, 716)], WHITE, 160)
    stamp_path([(730, 780), (880, 794)], 10, RED_L, 190)
    # paw print logo-ish dots on mug (no text)
    pawprint(812, 792, 0.85, 0.2, CREAM, 255)
    # rim + opening with coffee inside, kept inside the rim silhouette
    ellipse(668, 770, 56, 82, CREAM)
    ellipse(664, 770, 42, 68, COFFEE)
    ellipse(656, 740, 22, 32, COFFEE_L, 200)
    ellipse(650, 722, 11, 15, C("a06a3d"), 200)
    # thin coffee stream from the lower lip of the opening into the spill
    stamp_path(bezier((644, 826), (632, 856), (634, 876), (648, 896)), 11, COFFEE)
    ellipse(652, 900, 44, 18, COFFEE)

    # foreground spill in front of the mug, so the flood reads at a glance
    ellipse(800, 922, 220, 56, COFFEE)
    ellipse(640, 948, 170, 44, COFFEE)
    ellipse(920, 896, 96, 36, COFFEE)
    ellipse(760, 916, 110, 20, COFFEE_L, 190)
    ellipse(620, 944, 72, 13, C("9a5c33"), 160)
    for dx, dy, r in [(560, 900, 11), (516, 934, 8), (962, 952, 9), (884, 966, 7)]:
        circle(dx, dy, r, COFFEE)
    # coffee paw print stamped on the cream belly: damning evidence
    pawprint(448, 848, 1.05, 0.35)
    pawprint(84, 972, 0.9, -0.3)

    # curled tail tip in the foreground, dipped in coffee
    front_tail = bezier((150, 930), (230, 1004), (380, 1012), (492, 978))
    stamp_path(front_tail, 30, ORANGE_D)
    stamp_path(front_tail, 23, ORANGE)
    for tx, ty in [(226, 978), (318, 994), (410, 990)]:
        stamp_path([(tx - 4, ty - 20), (tx + 8, ty + 20)], 9, ORANGE_DD)
    ellipse(500, 976, 38, 24, COFFEE)
    ellipse(488, 968, 20, 11, COFFEE_L)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        sy = y * SS
        for x in range(W):
            sx = x * SS
            r = g = b = 0
            for dy in range(SS):
                base = ((sy + dy) * CW + sx) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += canvas[i]
                    g += canvas[i + 1]
                    b += canvas[i + 2]
            o = (y * W + x) * 3
            n = SS * SS
            out[o] = r // n
            out[o + 1] = g // n
            out[o + 2] = b // n
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    pixels = downsample()
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "output", "entry.png")
    size = write_png(out, pixels)
    print(f"wrote {out} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
