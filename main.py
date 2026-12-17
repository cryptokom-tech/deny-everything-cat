#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Writes one funny picture to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).

The picture: an orange tabby sits on a laptop keyboard, caught in the
act, wearing a wide-eyed innocent denying face with one paw still
planted on the keys, while the screen glows with the gibberish it just
typed -- and a pop-up asks "DELETE EVERYTHING?" with two YES buttons
and no NO button. The gag reads at thumbnail size: cat, keyboard,
gibberish, red pop-up.

The image is drawn at run time by this program alone: a small
pure-stdlib software rasterizer (rects, ellipses, polygons, arcs, thick
lines, a 5x7 pixel font) renders the scene at 2x, then downsamples to
1024x1024 and encodes the PNG with zlib. No network, no files read,
no third-party libraries.
"""
import math
import os
import struct
import zlib

SS = 2            # supersample factor
W = H = 1024 * SS
OUT = 1024

# 5x7 pixel font: each glyph is 7 rows of 5 bits.
FONT = {
 'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
 'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
 'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
 'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
 'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
 'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
 'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
 'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
 'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
 'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
 'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
 'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
 'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
 'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
 'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
 'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
 'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
 'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
 'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
 'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
 'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
 'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
 'W': ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
 'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
 'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
 'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
 'a': ["00000", "00000", "01110", "00001", "01111", "10001", "01111"],
 'b': ["10000", "10000", "11110", "10001", "10001", "10001", "11110"],
 'c': ["00000", "00000", "01110", "10001", "10000", "10001", "01110"],
 'd': ["00001", "00001", "01111", "10001", "10001", "10001", "01111"],
 'e': ["00000", "00000", "01110", "10001", "11111", "10000", "01110"],
 'f': ["00110", "01001", "01000", "11110", "01000", "01000", "01000"],
 'g': ["00000", "01111", "10001", "10001", "01111", "00001", "01110"],
 'h': ["10000", "10000", "11110", "10001", "10001", "10001", "10001"],
 'i': ["00100", "00000", "01100", "00100", "00100", "00100", "01110"],
 'j': ["00010", "00000", "00110", "00010", "00010", "10010", "01100"],
 'k': ["10000", "10000", "10010", "10100", "11000", "10100", "10010"],
 'l': ["01100", "00100", "00100", "00100", "00100", "00100", "01110"],
 'm': ["00000", "00000", "11010", "10101", "10101", "10101", "10101"],
 'n': ["00000", "00000", "11110", "10001", "10001", "10001", "10001"],
 'o': ["00000", "00000", "01110", "10001", "10001", "10001", "01110"],
 'p': ["00000", "00000", "11110", "10001", "10001", "11110", "10000"],
 'q': ["00000", "00000", "01111", "10001", "10001", "01111", "00001"],
 'r': ["00000", "00000", "10110", "11001", "10000", "10000", "10000"],
 's': ["00000", "00000", "01111", "10000", "01110", "00001", "11110"],
 't': ["01000", "01000", "11100", "01000", "01000", "01000", "00110"],
 'u': ["00000", "00000", "10001", "10001", "10001", "10011", "01101"],
 'v': ["00000", "00000", "10001", "10001", "10001", "01010", "00100"],
 'w': ["00000", "00000", "10001", "10101", "10101", "10101", "01010"],
 'x': ["00000", "00000", "10001", "01010", "00100", "01010", "10001"],
 'y': ["00000", "00000", "10001", "10001", "01111", "00001", "01110"],
 'z': ["00000", "00000", "11111", "00010", "00100", "01000", "11111"],
 '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
 '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
 '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
 '3': ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
 '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
 '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
 '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
 '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
 '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
 '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
 '?': ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
 '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
 '%': ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
 "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
 ';': ["00000", "00100", "00000", "00100", "00100", "01000", "01000"],
 ':': ["00000", "00100", "00000", "00100", "00000", "00100", "00000"],
 '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
 ',': ["00000", "00000", "00000", "00000", "00000", "01100", "01000"],
 '-': ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
 ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


class Canvas:
    """RGB buffer in device pixels; all drawing calls take 1024-space coords."""

    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def hline(self, x0, x1, y, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        n = x1 - x0 + 1
        i = (y * W + x0) * 3
        self.buf[i:i + n * 3] = bytes(color) * n

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0 * SS), min(H, (y1 + 1) * SS)):
            self.hline(x0 * SS, (x1 + 1) * SS - 1, y, color)

    def ellipse(self, x0, y0, x1, y1, color):
        """Filled ellipse inside the 1024-space box (x0, y0, x1, y1)."""
        cx = (x0 + x1) / 2 * SS
        cy = (y0 + y1) / 2 * SS
        rx = (x1 - x0) / 2 * SS
        ry = (y1 - y0) / 2 * SS
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, int(cy - ry)), min(H - 1, int(cy + ry) + 1) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.hline(int(cx - dx), int(cx + dx), y, color)

    def poly(self, pts, color):
        """Filled polygon; pts are (x, y) in 1024-space."""
        p = [(x * SS, y * SS) for x, y in pts]
        ys = [q[1] for q in p]
        for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys)) + 1) + 1):
            xs = []
            n = len(p)
            for i in range(n):
                x0, y0 = p[i]
                x1, y1 = p[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, color)

    def rrect(self, x0, y0, x1, y1, r, color):
        """Filled rounded rect, 1024-space box, corner radius r."""
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        self.ellipse(x0, y0, x0 + 2 * r, y0 + 2 * r, color)
        self.ellipse(x1 - 2 * r, y0, x1, y0 + 2 * r, color)
        self.ellipse(x0, y1 - 2 * r, x0 + 2 * r, y1, color)
        self.ellipse(x1 - 2 * r, y1 - 2 * r, x1, y1, color)

    def disc(self, cx, cy, r, color):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        """A thick line as a chain of discs (1024-space coords)."""
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        steps = max(1, int(dist / 3) + 1)
        r = width / 2
        for i in range(steps + 1):
            t = i / steps
            self.disc(x0 + dx * t, y0 + dy * t, r, color)

    def arc(self, x0, y0, x1, y1, start_deg, end_deg, width, color):
        """Arc of the ellipse in the 1024-space box, angles in degrees
        (0 = 3 o'clock, clockwise, PIL-style)."""
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        a0 = math.radians(start_deg)
        a1 = math.radians(end_deg)
        if a1 < a0:
            a1 += 2 * math.pi
        steps = max(2, int((a1 - a0) / math.radians(6)) + 1)
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev is not None:
                self.thick_line(prev[0], prev[1], pt[0], pt[1], width, color)
            prev = pt

    def text(self, x, y, s, scale, color):
        """Draw pixel-font text, top-left at (x, y), 1024-space."""
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r in range(7):
                row = g[r]
                for c in range(5):
                    if row[c] == '1':
                        self.rect(cx + c * scale, y + r * scale,
                                  cx + (c + 1) * scale - 1,
                                  y + (r + 1) * scale - 1, color)
            cx += 6 * scale

    def downsample_png(self):
        """Box-downsample 2x to 1024x1024 and encode a PNG (filter 0)."""
        raw = bytearray()
        for oy in range(OUT):
            raw.append(0)
            for ox in range(OUT):
                r = g = b = 0
                for dy in range(SS):
                    base = ((oy * SS + dy) * W + ox * SS) * 3
                    for dx in range(SS):
                        j = base + dx * 3
                        r += self.buf[j]
                        g += self.buf[j + 1]
                        b += self.buf[j + 2]
                raw.append(r // 4)
                raw.append(g // 4)
                raw.append(b // 4)
        comp = zlib.compress(bytes(raw), 6)

        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

        ihdr = struct.pack('>IIBBBBB', OUT, OUT, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                + chunk(b'IDAT', comp) + chunk(b'IEND', b''))


# Palette
FUR = (232, 138, 58)
FUR_D = (196, 104, 38)
FUR_L = (247, 178, 105)
CREAM = (252, 238, 214)
SCREEN_BG = (13, 24, 40)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw(c):
    # --- background wall: warm vertical gradient ---
    top, bot = (250, 232, 196), (238, 205, 150)
    for y in range(1024):
        c.rect(0, y, 1023, y, lerp(top, bot, y / 1023))

    # --- desk ---
    c.rect(0, 884, 1023, 1023, (122, 82, 52))
    c.rect(0, 884, 1023, 892, (146, 100, 64))

    # --- laptop screen: bezel + glowing screen ---
    c.rrect(72, 48, 952, 478, 24, (32, 34, 42))
    c.rrect(92, 68, 932, 458, 14, SCREEN_BG)
    for y in range(68, 459):
        c.rect(92, y, 932, y, lerp((24, 52, 84), (10, 18, 32), (y - 68) / 390))

    # --- screen gibberish (short lines, clear of the cat's ears) ---
    gy = 100
    for s, col in [("asdfghjkl;", (157, 255, 196)),
                   ("qwertyuiop", (120, 220, 170)),
                   ("meow meow", (255, 230, 130)),
                   ("jjjjjjjjjj", (157, 255, 196)),
                   ("zzzzzzzzz", (120, 220, 170))]:
        c.text(112, gy, s, 4, col)
        gy += 7 * 4 + 18
    # cursor block after the last line, kept clear of the cat's head
    cx = 112 + text_w("zzzzzzzzz", 4) + 10
    c.rect(cx, gy - 46, cx + 26, gy - 18, (157, 255, 196))

    # --- pop-up: DELETE EVERYTHING? with two YES buttons, no NO ---
    px0, py0, px1, py1 = 688, 92, 920, 332
    c.rrect(px0, py0, px1, py1, 14, (248, 248, 244))
    c.rrect(px0, py0, px1, py0 + 96, 14, (214, 48, 48))
    c.rect(px0, py0 + 74, px1, py0 + 96, (214, 48, 48))
    t = "DELETE"
    c.text(px0 + (px1 - px0 - text_w(t, 4)) // 2, py0 + 12, t, 4, (255, 255, 255))
    t = "EVERYTHING?"
    c.text(px0 + (px1 - px0 - text_w(t, 3)) // 2, py0 + 52, t, 3, (255, 255, 255))
    t2 = "Are you sure?"
    c.text(px0 + (px1 - px0 - text_w(t2, 2)) // 2, py0 + 112, t2, 2, (60, 60, 60))
    by = py0 + 152
    for bx in (px0 + 12, px1 - 12 - 100):
        c.rrect(bx, by, bx + 100, by + 46, 10, (214, 48, 48))
        c.text(bx + (100 - text_w("YES", 3)) // 2, by + 12, "YES", 3,
               (255, 255, 255))
    c.rect(px0 + 12, py1 - 16, px1 - 12, py1 - 8, (220, 220, 210))
    c.rect(px0 + 12, py1 - 16,
           px0 + 12 + int((px1 - px0 - 24) * 0.99), py1 - 8, (214, 48, 48))

    # --- keyboard base (perspective trapezoid) ---
    c.poly([(112, 492), (912, 492), (992, 884), (32, 884)], (58, 60, 70))
    # keys, 5 rows x 14
    pressed = {(10, 3), (11, 3), (10, 4), (11, 4)}
    for r in range(5):
        t0 = r / 5
        t1 = (r + 1) / 5
        y0 = 508 + (884 - 508) * t0
        y1 = 508 + (884 - 508) * t1 - 8
        x0 = 112 + (32 - 112) * t0 + 10
        x1 = 912 + (992 - 912) * t0 - 10
        n = 14
        for col in range(n):
            kx0 = x0 + (x1 - x0) * col / n + 3
            kx1 = x0 + (x1 - x0) * (col + 1) / n - 3
            is_p = (col, r) in pressed
            shade = (28, 29, 36) if is_p else (196, 198, 208)
            yy = 6 if is_p else 0
            c.rrect(int(kx0), int(y0 + yy), int(kx1), int(y1 + yy), 6, shade)
    c.rrect(330, 836, 694, 872, 8, (176, 178, 190))

    # --- cat body ---
    bx0, by0, bx1, by1 = 272, 470, 700, 880
    c.ellipse(bx0, by0, bx1, by1, FUR)
    c.ellipse(bx0 + 62, by0 + 150, bx1 - 62, by1 + 10, FUR_L)

    # --- front legs + paws ---
    # left leg, paw tucked on the keys
    c.rrect(388, 690, 458, 830, 22, FUR)
    c.ellipse(382, 800, 466, 852, FUR)
    for tx in (404, 424, 444):
        c.thick_line(tx, 834, tx, 850, 3, FUR_D)
    # right leg reaches out: one clean diagonal, paw planted on the keys
    c.thick_line(612, 712, 748, 818, 62, FUR)
    c.ellipse(700, 796, 826, 866, FUR)
    c.ellipse(712, 838, 742, 864, FUR_L)
    c.ellipse(744, 842, 774, 868, FUR_L)
    c.ellipse(776, 838, 806, 864, FUR_L)
    for tx in (730, 762, 794):
        c.thick_line(tx, 844, tx, 860, 3, FUR_D)

    # --- head ---
    hx, hy, hr = 512, 330, 152
    # ears
    c.poly([(hx - hr + 18, hy - hr + 62), (hx - hr - 6, hy - hr - 78),
            (hx - hr + 96, hy - hr + 8)], FUR)
    c.poly([(hx + hr - 18, hy - hr + 62), (hx + hr + 6, hy - hr - 78),
            (hx + hr - 96, hy - hr + 8)], FUR)
    c.poly([(hx - hr + 32, hy - hr + 52), (hx - hr + 2, hy - hr - 44),
            (hx - hr + 76, hy - hr + 6)], (255, 170, 180))
    c.poly([(hx + hr - 32, hy - hr + 52), (hx + hr - 2, hy - hr - 44),
            (hx + hr - 76, hy - hr + 6)], (255, 170, 180))
    # head
    c.ellipse(hx - hr, hy - hr, hx + hr, hy + hr, FUR)
    # forehead stripes
    for dx in (-46, 0, 46):
        c.thick_line(hx + dx - 10, hy - hr + 26, hx + dx + 6, hy - hr + 78,
                     10, FUR_D)
    # muzzle
    c.ellipse(hx - 66, hy + 52, hx + 66, hy + 132, CREAM)
    # eyes: wide, innocent, pupils up-left (caught)
    for ex in (-62, 62):
        c.ellipse(hx + ex - 34, hy - 42, hx + ex + 34, hy + 26, (255, 255, 255))
        c.ellipse(hx + ex - 22, hy - 30, hx + ex + 16, hy + 8, (26, 22, 20))
        c.ellipse(hx + ex - 16, hy - 26, hx + ex - 2, hy - 12, (255, 255, 255))
    # raised nervous eyebrows (one higher)
    c.arc(hx - 96, hy - 84, hx - 28, hy - 20, 200, 340, 7, FUR_D)
    c.arc(hx + 28, hy - 100, hx + 96, hy - 36, 200, 340, 7, FUR_D)
    # nose + open "o" mouth (mid-denial)
    c.poly([(hx - 20, hy + 62), (hx + 20, hy + 62), (hx, hy + 82)],
           (232, 110, 130))
    c.ellipse(hx - 14, hy + 88, hx + 14, hy + 118, (90, 30, 34))
    c.ellipse(hx - 6, hy + 94, hx + 6, hy + 106, (160, 70, 76))
    # whiskers
    for s in (-1, 1):
        for wy in (78, 96, 114):
            c.thick_line(hx + s * 60, hy + wy, hx + s * 128, hy + wy - 14,
                         3, (240, 235, 225))
            c.thick_line(hx + s * 60, hy + wy + 6, hx + s * 126, hy + wy + 16,
                         3, (240, 235, 225))
    # cheek blush (sheepish, subtle)
    c.ellipse(hx - hr + 16, hy + 48, hx - hr + 44, hy + 76, (240, 160, 150))
    c.ellipse(hx + hr - 44, hy + 48, hx + hr - 16, hy + 76, (240, 160, 150))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    c = Canvas()
    draw(c)
    png = c.downsample_png()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()
