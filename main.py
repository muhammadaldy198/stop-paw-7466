import math, os, random, struct, zlib

# Editorial cartoon, drawn at 2x and box-downscaled for clean edges.
# Design space is 1024x1024; primitives scale into the 2048 buffer.
SS = 2
S = 1024 * SS
buf = bytearray(S * S * 3)


def rgb(h):
    return bytes(int(h[i:i + 2], 16) for i in (0, 2, 4))


INK = rgb('2a1a0e')
WALL = rgb('14424e'); WALL_D = rgb('0f333d'); HALO = rgb('f2d492')
SOFA = rgb('c03a30'); SOFA_D = rgb('93271f'); SOFA_L = rgb('da5a4a')
SOFA_X = rgb('6e1b15')
GOLD = rgb('f0aa3c'); GOLD_D = rgb('c97f1e'); GOLD_L = rgb('f9d075')
GOLD_X = rgb('a86414'); CREAM = rgb('fff0c4')
FLUFF = rgb('fffaf0'); FLUFF_S = rgb('e8dcc0'); WHITE = rgb('ffffff')
PINK = rgb('f2a0a0'); PAD = rgb('b84a52')


def span(x0, x1, y, col):
    x0 = max(0, x0); x1 = min(S, x1)
    if 0 <= y < S and x1 > x0:
        i = (y * S + x0) * 3
        buf[i:i + (x1 - x0) * 3] = col * (x1 - x0)


def rect(x0, y0, x1, y1, col):
    for y in range(max(0, int(y0 * SS)), min(S, int(y1 * SS))):
        span(int(x0 * SS), int(x1 * SS), y, col)


def ell(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(int(cx - dx), int(cx + dx) + 1, y, col)


def circ(cx, cy, r, col):
    ell(cx, cy, r, r, col)


def poly(pts, col):
    pts = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(S, int(max(ys)) + 1)):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(int(xs[i]), int(xs[i + 1]) + 1, y, col)


def stroke(x1, y1, x2, y2, w, col):
    n = int(max(abs(x2 - x1), abs(y2 - y1)) * SS) + 1
    for i in range(n + 1):
        circ(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, w / 2, col)


def arc(cx, cy, rx, ry, a0, a1, w, col):
    n = 90
    px = py = None
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        x = cx + rx * math.cos(a); y = cy + ry * math.sin(a)
        if px is not None:
            stroke(px, py, x, y, w, col)
        px, py = x, y


def rrect(x0, y0, x1, y1, r, col):
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circ(cx, cy, r, col)


def fluff(cx, cy, r, seed):
    rnd = random.Random(seed)
    ell(cx, cy + r * 0.38, r * 0.78, r * 0.30, FLUFF_S)
    for _ in range(10):
        a = rnd.uniform(0, 6.283); d = rnd.uniform(0, r * 0.55)
        circ(cx + d * math.cos(a), cy + d * math.sin(a) * 0.62,
             r * rnd.uniform(0.34, 0.58), FLUFF)
    circ(cx, cy, r * 0.46, FLUFF)
    circ(cx - r * 0.26, cy - r * 0.22, r * 0.30, WHITE)


def spring(x, y, h, col):
    pts = []
    for i in range(9):
        pts.append((x + (26 if i % 2 else -26), y - h * i / 8))
    for i in range(len(pts) - 1):
        stroke(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 13, col)


def scene():
    # wall with a big warm halo behind the culprit
    rect(0, 0, 1024, 1024, WALL)
    for x in range(0, 1024, 170):
        rect(x, 0, x + 85, 1024, WALL_D)
    circ(512, 430, 430, HALO)
    circ(512, 430, 382, rgb('f7e2ac'))

    # sofa: one huge wrecked back filling the frame
    rrect(28, 470, 996, 1024, 90, SOFA_D)
    rrect(56, 496, 968, 1024, 76, SOFA)
    # button tufts on the back, either side of the dog
    for bx in (150, 262, 762, 874):
        for by in (580, 690):
            circ(bx, by, 15, SOFA_D)
            circ(bx - 4, by - 4, 6, SOFA_L)
    # arms
    rrect(-30, 640, 196, 1024, 70, SOFA_D)
    rrect(828, 640, 1054, 1024, 70, SOFA_D)
    rrect(-6, 666, 172, 1024, 56, SOFA_L)
    rrect(852, 666, 1030, 1024, 56, SOFA_L)

    # exploded cushion: two torn halves with a dark crater between
    poly([(196, 800), (452, 742), (408, 800), (462, 838), (396, 892),
          (430, 950), (210, 990)], SOFA_L)
    poly([(828, 800), (572, 742), (616, 800), (562, 838), (628, 892),
          (594, 950), (814, 990)], SOFA_L)
    poly([(430, 760), (594, 760), (640, 1024), (384, 1024)], SOFA_X)
    # burst seams, zigzag stitching ripped open
    for side in (-1, 1):
        pts = [(512 + side * (62 + 26 * (i % 2)), 752 + i * 34)
               for i in range(8)]
        for i in range(len(pts) - 1):
            stroke(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                   10, INK)
    # fluff mountain the dog is enthroned on, spilling to the floor
    mound = [(512, 862, 190), (330, 884, 150), (694, 884, 150),
             (180, 922, 132), (844, 922, 132), (512, 944, 190),
             (300, 972, 142), (724, 972, 142), (120, 986, 104),
             (904, 986, 104)]
    for i, (x, y, r) in enumerate(mound):
        fluff(x, y, r, 700 + i)
    # springs popping out of the crater, in front of the fluff
    spring(214, 900, 190, rgb('8d99a6'))
    spring(884, 900, 170, rgb('8d99a6'))
    # burst ring: stuffing still exploding outward around the dog
    for i, (x, y, r) in enumerate([(238, 600, 84), (786, 600, 84),
                                   (286, 486, 66), (738, 486, 66),
                                   (196, 736, 78), (828, 736, 78)]):
        fluff(x, y, r, 1400 + i)
    # jagged torn-fabric flaps peeling back from the crater
    poly([(300, 640), (170, 560), (238, 700), (150, 716), (286, 790)],
         SOFA_L)
    poly([(724, 640), (854, 560), (786, 700), (874, 716), (738, 790)],
         SOFA_L)
    # torn cushion chunks flung onto the arms
    poly([(96, 690), (226, 646), (198, 712), (248, 736), (150, 792),
          (92, 756)], SOFA_L)
    poly([(928, 690), (798, 646), (826, 712), (776, 736), (874, 792),
          (932, 756)], SOFA_L)
    fluff(168, 712, 56, 21)
    fluff(856, 712, 56, 22)

    # tail wagging out of the fluff, motion arcs
    stroke(690, 800, 828, 742, 52, GOLD_D)
    ell(846, 736, 58, 34, GOLD_L)
    arc(838, 736, 96, 96, -0.9, 0.5, 12, GOLD_D)
    arc(838, 736, 132, 132, -0.8, 0.4, 10, GOLD_D)

    # body: big, upright, chest out
    ell(512, 660, 232, 230, GOLD)
    ell(512, 716, 158, 168, CREAM)
    ell(512, 640, 190, 150, GOLD_L)
    ell(512, 716, 140, 150, CREAM)
    # haunches planted in the fluff
    ell(336, 836, 128, 82, GOLD)
    ell(688, 836, 128, 82, GOLD)
    ell(318, 884, 84, 42, GOLD_L)
    ell(706, 884, 84, 42, GOLD_L)
    for fx in (318, 706):
        for dx in (-38, 0, 38):
            stroke(fx + dx, 856, fx + dx, 892, 9, GOLD_D)

    # left front leg straight down, paw resting on the fluff pile
    stroke(416, 716, 404, 838, 78, GOLD)
    ell(404, 862, 62, 38, GOLD_L)
    for dx in (-34, 0, 34):
        stroke(404 + dx, 838, 404 + dx, 868, 9, GOLD_D)

    # head: huge, chin high
    ell(512, 372, 218, 196, GOLD)
    # long floppy ears framing the face
    ell(316, 420, 82, 168, GOLD_D)
    ell(708, 420, 82, 168, GOLD_D)
    ell(330, 452, 52, 128, GOLD_X)
    ell(694, 452, 52, 128, GOLD_X)
    ell(512, 292, 182, 128, GOLD_L)
    # cheek ruff + forehead fur spikes so the dome reads as a retriever
    poly([(356, 470), (300, 540), (372, 548), (330, 610), (430, 560)],
         GOLD)
    poly([(668, 470), (724, 540), (652, 548), (694, 610), (594, 560)],
         GOLD)
    poly([(430, 196), (470, 128), (512, 186), (556, 124), (596, 196),
          (512, 226)], GOLD_L)
    # muzzle
    ell(512, 478, 138, 96, CREAM)
    ell(512, 438, 56, 40, INK)
    circ(494, 426, 15, WHITE)
    stroke(512, 476, 512, 512, 10, INK)
    # smirk: one side lifted, utterly unbothered
    arc(512, 492, 74, 44, 0.15 * math.pi, 0.92 * math.pi, 11, INK)
    stroke(584, 512, 606, 492, 11, INK)
    # eyes closed in smug serenity: two calm downward curves, lashes
    arc(420, 362, 54, 36, 0.10 * math.pi, 0.90 * math.pi, 16, INK)
    arc(604, 362, 54, 36, 0.10 * math.pi, 0.90 * math.pi, 16, INK)
    stroke(368, 388, 348, 402, 11, INK)
    stroke(656, 388, 676, 402, 11, INK)
    ell(372, 462, 44, 26, PINK)
    ell(652, 462, 44, 26, PINK)

    # right leg raised clear of the ear, palm out to the viewer: STOP.
    # Drawn after the head so nothing covers the denial gesture.
    stroke(604, 690, 796, 566, 90, GOLD)
    ell(836, 500, 100, 114, GOLD_L)
    for tx, ty in ((768, 420), (828, 398), (886, 422), (916, 476)):
        ell(tx, ty, 28, 36, PAD)
    ell(836, 528, 54, 46, PAD)
    arc(836, 500, 100, 114, 0, 6.283, 10, GOLD_D)

    # evidence: fluff crown on head, tuft on nose, stuck to ear and chest
    fluff(512, 176, 84, 11)
    fluff(574, 430, 40, 12)
    fluff(322, 560, 52, 13)
    fluff(452, 640, 56, 14)
    fluff(636, 700, 48, 15)

    # fluff still airborne everywhere
    rnd = random.Random(99)
    for i in range(52):
        x = rnd.uniform(40, 984); y = rnd.uniform(60, 940)
        if abs(x - 512) < 250 and 150 < y < 640:
            continue
        fluff(x, y, rnd.uniform(18, 48), 900 + i)
    # foreground drift at the viewer's feet
    for i, (x, y, r) in enumerate([(150, 990, 84), (420, 1006, 92),
                                   (640, 1006, 92), (890, 990, 84)]):
        fluff(x, y, r, 1200 + i)


def downscale():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * S * 3
        r1 = r0 + S * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + x * 6; i1 = r1 + x * 6; j = o + x * 3
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] +
                          buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] +
                          buf[i1 + 2] + buf[i1 + 5]) >> 2
    return bytes(out)


def png(path, px):
    raw = b''.join(b'\x00' + px[y * 3072:(y + 1) * 3072]
                   for y in range(1024))

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    data = (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', 1024, 1024, 8, 2,
                                         0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9))
            + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(data)
    os.chmod(path, 0o644)
    return len(data)


def main():
    scene()
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    png(os.path.join(out, 'entry.png'), downscale())


if __name__ == '__main__':
    main()
