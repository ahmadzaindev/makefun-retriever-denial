"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

One editorial cartoon: a golden retriever sitting proudly in the
exploded fluff of a sofa cushion, denying everything. Drawn with
the standard library only (the grader has no Pillow): a pixel
canvas, big clean shapes that read in three seconds, and a
hand-rolled PNG encoder. Output: /output/entry.png, 1024x1024.
"""

import math
import os
import struct
import zlib

W = H = 1024

WALL = (232, 226, 205)
FLOOR = (176, 132, 92)
FLOOR_D = (150, 108, 72)
SOFA = (84, 122, 128)
SOFA_D = (62, 94, 100)
SOFA_L = (108, 148, 152)
FLUFF = (255, 250, 238)
FLUFF_S = (238, 228, 205)
GOLD = (226, 168, 84)
GOLD_D = (196, 132, 58)
GOLD_L = (244, 200, 128)
CREAM = (252, 238, 208)
INK = (52, 42, 36)
RED = (206, 84, 72)
WHITE = (255, 255, 255)
ROSE = (238, 150, 140)

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    " ": ("00000",) * 7,
}


class Canvas:
    def __init__(self):
        self.px = bytearray(bytes(WALL) * (W * H))

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            row = (y * W) * 3
            for x in range(max(0, x0), min(W, x1)):
                i = row + x * 3
                self.px[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color, angle=0.0):
        ca, sa = math.cos(angle), math.sin(angle)
        reach = int(max(rx, ry)) + 2
        for y in range(cy - reach, cy + reach):
            for x in range(cx - reach, cx + reach):
                dx, dy = x - cx, y - cy
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.circle(x, y, width // 2, color)

    def rounded(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def text(self, msg, cx, y, scale, color):
        width = len(msg) * 6 * scale - scale
        x = cx - width // 2
        for ch in msg:
            glyph = FONT[ch]
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + gx * scale, y + gy * scale,
                                  x + (gx + 1) * scale,
                                  y + (gy + 1) * scale, color)
            x += 6 * scale

    def png(self):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
                chunk(b"IEND", b""))


def fluff_cloud(c, cx, cy, scale=1.0):
    """One puff of exploded cushion stuffing."""
    for dx, dy, r in ((0, 0, 46), (-42, 10, 34), (42, 8, 36),
                      (-18, -22, 32), (22, -20, 30), (0, 20, 38)):
        c.circle(cx + int(dx * scale), cy + int(dy * scale),
                 int(r * scale), FLUFF_S)
    for dx, dy, r in ((0, -6, 42), (-38, 6, 30), (38, 4, 32),
                      (-14, -26, 28), (20, -24, 26)):
        c.circle(cx + int(dx * scale), cy + int(dy * scale),
                 int(r * scale), FLUFF)


def draw():
    c = Canvas()
    # Living room: wall, floorboards, a picture frame now crooked.
    c.rect(0, 760, W, H, FLOOR)
    for x in range(0, W, 170):
        c.rect(x, 760, x + 5, H, FLOOR_D)
    c.rect(0, 760, W, 768, FLOOR_D)
    c.rounded(96, 92, 300, 250, 8, FLOOR_D)
    c.rounded(114, 110, 282, 232, 6, (196, 220, 226))
    c.circle(238, 150, 26, (252, 206, 96))
    c.ellipse(180, 214, 74, 30, (130, 176, 120))

    # The sofa, or what is left of it.
    c.rounded(110, 360, 914, 700, 46, SOFA_D)     # backrest
    c.rounded(110, 360, 914, 560, 46, SOFA)
    c.rounded(86, 500, 230, 760, 40, SOFA_D)      # arms
    c.rounded(794, 500, 938, 760, 40, SOFA_D)
    c.rounded(86, 500, 230, 640, 40, SOFA_L)
    c.rounded(794, 500, 938, 640, 40, SOFA_L)
    c.rect(230, 640, 794, 760, SOFA_D)            # seat base
    # Torn seat cushions with stuffing bursting out.
    c.rounded(240, 590, 500, 680, 30, SOFA_L)
    c.rounded(524, 590, 784, 680, 30, SOFA_L)
    fluff_cloud(c, 300, 590, 0.9)
    fluff_cloud(c, 724, 585, 1.0)
    fluff_cloud(c, 512, 430, 0.8)                 # backrest wound
    # Exposed springs where a cushion used to be.
    for sx in (600, 660, 720):
        pts = [(sx + (18 if i % 2 else -18), 640 + i * 16)
               for i in range(6)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            c.line(x0, y0, x1, y1, 7, (150, 150, 156))

    # Fluff everywhere: floor, arms, mid-air.
    for fx, fy, fs in ((180, 825, 1.05), (850, 838, 1.15),
                       (330, 888, 1.2), (700, 895, 1.15),
                       (512, 912, 1.25), (150, 520, 0.8),
                       (880, 515, 0.85), (250, 300, 0.55),
                       (790, 275, 0.6), (660, 190, 0.45),
                       (370, 215, 0.4)):
        fluff_cloud(c, fx, fy, fs)

    # The accused, sitting proudly in the middle of the evidence.
    c.ellipse(688, 742, 96, 34, GOLD_D, angle=-0.35)   # wagging tail
    c.ellipse(512, 700, 168, 158, GOLD)                # body
    c.ellipse(512, 728, 104, 122, CREAM)               # chest
    c.ellipse(392, 812, 74, 48, GOLD_D)                # haunches
    c.ellipse(632, 812, 74, 48, GOLD_D)
    # Front legs: one planted, one raised in a "who, me?" gesture.
    c.rounded(438, 720, 494, 858, 26, GOLD)
    c.ellipse(466, 862, 40, 22, GOLD_L)
    c.line(586, 716, 668, 612, 52, GOLD)
    c.ellipse(678, 600, 38, 30, GOLD_L, angle=-0.5)
    for tx in (652, 678, 702):                          # toe beans
        c.circle(tx, 584, 9, ROSE)
    c.circle(678, 606, 13, ROSE)
    # Collar with a tag that says he is a good boy, allegedly.
    c.ellipse(512, 576, 96, 34, RED)
    c.circle(512, 606, 17, (252, 206, 96))
    # Head: turned slightly away, eyes sliding sideways.
    c.ellipse(402, 452, 52, 104, GOLD_D, angle=0.25)   # ears
    c.ellipse(622, 452, 52, 104, GOLD_D, angle=-0.25)
    c.circle(512, 452, 128, GOLD)
    c.ellipse(512, 392, 96, 62, GOLD_L)                # forehead shine
    c.ellipse(512, 522, 74, 52, CREAM)                 # muzzle
    c.ellipse(512, 494, 30, 21, INK)                   # nose
    c.line(512, 514, 512, 534, 7, INK)
    c.line(512, 534, 484, 546, 7, INK)                 # flat denial mouth
    c.line(512, 534, 540, 546, 7, INK)
    for ex in (456, 568):                              # side-eye
        c.circle(ex, 442, 27, WHITE)
        c.circle(ex + 14, 446, 14, INK)
        c.circle(ex + 19, 440, 5, WHITE)
    c.line(424, 396, 482, 386, 11, GOLD_D)             # raised brows
    c.line(542, 386, 600, 396, 11, GOLD_D)
    c.circle(420, 508, 20, ROSE)                       # guilty blush
    c.circle(604, 508, 20, ROSE)
    fluff_cloud(c, 512, 330, 0.55)                     # fluff on his head
    fluff_cloud(c, 578, 548, 0.32)                     # fluff in his mouth
    # Torn cushion fabric scraps on the floor: exhibit A and B.
    c.ellipse(262, 788, 62, 20, SOFA, angle=0.4)
    c.ellipse(782, 796, 56, 18, SOFA_L, angle=-0.5)
    c.ellipse(150, 700, 44, 16, SOFA, angle=-0.3)
    fluff_cloud(c, 440, 852, 0.8)                      # fluff at his paws
    fluff_cloud(c, 600, 862, 0.75)

    # Speech bubble: the official statement.
    c.ellipse(762, 148, 228, 104, WHITE)
    for t in range(9):                                  # bubble tail
        c.circle(640 - t * 12, 222 + t * 13, 20 - t * 2, WHITE)
    c.text("WHAT", 762, 84, 10, INK)
    c.text("SOFA?", 762, 162, 10, INK)
    # Caption on a dark strip so no fluff can swallow the denial.
    c.rect(0, 946, W, H, INK)
    c.text("I WAS NEVER HERE.", 512, 960, 7, WHITE)
    return c


def main():
    data = draw().png()
    assert len(data) <= 1024 * 1024, f"gate: {len(data)} bytes"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        with open(path, "wb") as fh:
            fh.write(data)
    except OSError:
        path = "entry.png"
        with open(path, "wb") as fh:
            fh.write(data)
    print(f"entry.png {W}x{H} {len(data)} bytes -> {path}")


if __name__ == "__main__":
    main()
