#!/usr/bin/env python3
"""THE WORLD TODAY - Saturday, 5 December 2026.

A one-page newspaper front page drawn entirely in pure-stdlib Python:
own PNG encoder (zlib + struct), own 5x7 bitmap font, own rasteriser.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
Fully deterministic: no time, no randomness, fixed iteration order.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER   = (247, 243, 232)
INK     = (18, 18, 18)
RED     = (178, 34, 34)
NAVY    = (24, 48, 84)
GOLD    = (196, 148, 44)
GREY    = (110, 108, 100)
LIGHT   = (232, 227, 212)
ORANGE  = (214, 110, 30)
GREEN   = (34, 120, 60)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = ink.
FONT = {}
def _g(ch, rows):
    FONT[ch] = rows

_g('A', ["01110","10001","10001","11111","10001","10001","10001"])
_g('B', ["11110","10001","10001","11110","10001","10001","11110"])
_g('C', ["01110","10001","10000","10000","10000","10001","01110"])
_g('D', ["11110","10001","10001","10001","10001","10001","11110"])
_g('E', ["11111","10000","10000","11110","10000","10000","11111"])
_g('F', ["11111","10000","10000","11110","10000","10000","10000"])
_g('G', ["01110","10001","10000","10111","10001","10001","01111"])
_g('H', ["10001","10001","10001","11111","10001","10001","10001"])
_g('I', ["01110","00100","00100","00100","00100","00100","01110"])
_g('J', ["00111","00010","00010","00010","00010","10010","01100"])
_g('K', ["10001","10010","10100","11000","10100","10010","10001"])
_g('L', ["10000","10000","10000","10000","10000","10000","11111"])
_g('M', ["10001","11011","10101","10101","10001","10001","10001"])
_g('N', ["10001","11001","10101","10011","10001","10001","10001"])
_g('O', ["01110","10001","10001","10001","10001","10001","01110"])
_g('P', ["11110","10001","10001","11110","10000","10000","10000"])
_g('Q', ["01110","10001","10001","10001","10101","10010","01101"])
_g('R', ["11110","10001","10001","11110","10100","10010","10001"])
_g('S', ["01111","10000","10000","01110","00001","00001","11110"])
_g('T', ["11111","00100","00100","00100","00100","00100","00100"])
_g('U', ["10001","10001","10001","10001","10001","10001","01110"])
_g('V', ["10001","10001","10001","10001","10001","01010","00100"])
_g('W', ["10001","10001","10001","10101","10101","11011","10001"])
_g('X', ["10001","10001","01010","00100","01010","10001","10001"])
_g('Y', ["10001","10001","01010","00100","00100","00100","00100"])
_g('Z', ["11111","00001","00010","00100","01000","10000","11111"])
_g('0', ["01110","10001","10011","10101","11001","10001","01110"])
_g('1', ["00100","01100","00100","00100","00100","00100","01110"])
_g('2', ["01110","10001","00001","00010","00100","01000","11111"])
_g('3', ["11111","00010","00100","00010","00001","10001","01110"])
_g('4', ["00010","00110","01010","10010","11111","00010","00010"])
_g('5', ["11111","10000","11110","00001","00001","10001","01110"])
_g('6', ["00110","01000","10000","11110","10001","10001","01110"])
_g('7', ["11111","00001","00010","00100","01000","01000","01000"])
_g('8', ["01110","10001","10001","01110","10001","10001","01110"])
_g('9', ["01110","10001","10001","01111","00001","00010","01100"])
_g('a', ["00000","00000","01110","00001","01111","10001","01111"])
_g('b', ["10000","10000","11110","10001","10001","10001","11110"])
_g('c', ["00000","00000","01110","10000","10000","10001","01110"])
_g('d', ["00001","00001","01111","10001","10001","10001","01111"])
_g('e', ["00000","00000","01110","10001","11111","10000","01110"])
_g('f', ["00110","01001","01000","11110","01000","01000","01000"])
_g('g', ["00000","01111","10001","10001","01111","00001","01110"])
_g('h', ["10000","10000","11110","10001","10001","10001","10001"])
_g('i', ["00100","00000","01100","00100","00100","00100","01110"])
_g('j', ["00010","00000","00110","00010","00010","10010","01100"])
_g('k', ["10000","10000","10010","10100","11000","10100","10010"])
_g('l', ["01100","00100","00100","00100","00100","00100","01110"])
_g('m', ["00000","00000","11010","10101","10101","10101","10101"])
_g('n', ["00000","00000","11110","10001","10001","10001","10001"])
_g('o', ["00000","00000","01110","10001","10001","10001","01110"])
_g('p', ["00000","00000","11110","10001","10001","11110","10000"])
_g('q', ["00000","00000","01111","10001","10001","01111","00001"])
_g('r', ["00000","00000","10110","11001","10000","10000","10000"])
_g('s', ["00000","00000","01111","10000","01110","00001","11110"])
_g('t', ["00100","00100","11110","00100","00100","00100","00011"])
_g('u', ["00000","00000","10001","10001","10001","10011","01101"])
_g('v', ["00000","00000","10001","10001","10001","01010","00100"])
_g('w', ["00000","00000","10001","10101","10101","10101","01010"])
_g('x', ["00000","00000","10001","01010","00100","01010","10001"])
_g('y', ["00000","00000","10001","10001","01111","00001","01110"])
_g('z', ["00000","00000","11111","00010","00100","01000","11111"])
_g(' ', ["00000","00000","00000","00000","00000","00000","00000"])
_g('.', ["00000","00000","00000","00000","00000","01100","01100"])
_g(',', ["00000","00000","00000","00000","01100","00100","01000"])
_g("'", ["00100","00100","01000","00000","00000","00000","00000"])
_g('-', ["00000","00000","00000","01110","00000","00000","00000"])
_g('$', ["00100","01111","10101","01110","00101","11110","00100"])
_g('%', ["11001","11010","00010","00100","01000","01011","10011"])
_g('/', ["00001","00010","00010","00100","01000","01000","10000"])
_g('(', ["00010","00100","01000","01000","01000","00100","00010"])
_g(')', ["01000","00100","00010","00010","00010","00100","01000"])
_g(':', ["00000","01100","01100","00000","01100","01100","00000"])
_g(';', ["00000","01100","01100","00000","01100","00100","01000"])
_g('!', ["00100","00100","00100","00100","00100","00000","00100"])
_g('?', ["01110","10001","00001","00010","00100","00000","00100"])
_g('&', ["01100","10010","10100","01000","10101","10010","01101"])
_g('+', ["00000","00100","00100","01110","00100","00100","00000"])
_g('=', ["00000","00000","11111","00000","11111","00000","00000"])
_g('*', ["00000","10101","01110","11111","01110","10101","00000"])
_g('[', ["01110","01000","01000","01000","01000","01000","01110"])
_g(']', ["01110","00010","00010","00010","00010","00010","01110"])

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)
for i in range(0, W * H * 3, 3):
    px[i], px[i + 1], px[i + 2] = PAPER

def setp(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c

def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            setp(xx, yy, c)

def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)

def vline(x, y, h, c, t=1):
    rect(x, y, t, h, c)

def line(x0, y0, x1, y1, c, t=1):
    dx = abs(x1 - x0); dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx - dy; x, y = x0, y0
    while True:
        for a in range(t):
            for b in range(t):
                setp(x + a, y + b, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy; x += sx
        if e2 < dx:
            err += dx; y += sy

def circle(cx, cy, r, c, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if fill:
                if d <= r * r:
                    setp(xx, yy, c)
            else:
                if r * r - 2 * r <= d <= r * r:
                    setp(xx, yy, c)

def triangle(x0, y0, x1, y1, x2, y2, c):
    # scanline fill
    ys = sorted([y0, y1, y2])
    for yy in range(ys[0], ys[2] + 1):
        xs = []
        for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
            if ay == by:
                continue
            if min(ay, by) <= yy < max(ay, by) or (yy == ys[2] and max(ay, by) == yy):
                xs.append(ax + (bx - ax) * (yy - ay) / (by - ay))
        if len(xs) >= 2:
            a, b = int(min(xs)), int(max(xs))
            for xx in range(a, b + 1):
                setp(xx, yy, c)

def starburst(cx, cy, r1, r2, n, c):
    import math
    pts = []
    for k in range(2 * n):
        r = r1 if k % 2 == 0 else r2
        a = math.pi * k / n - math.pi / 2
        pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
    for k in range(len(pts)):
        x0, y0 = pts[k]; x1, y1 = pts[(k + 1) % len(pts)]
        triangle(cx, cy, x0, y0, x1, y1, c)

# ---------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * 6 * scale - scale

def draw_text(x, y, s, scale, c=INK):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT['?'])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx

def draw_text_center(x0, x1, y, s, scale, c=INK):
    w = text_width(s, scale)
    draw_text(x0 + (x1 - x0 - w) // 2, y, s, scale, c)

def wrap(s, max_chars):
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        cand = w if not cur else cur + ' ' + w
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_para(x, y, s, scale, max_chars, c=INK, leading=None):
    lh = leading if leading is not None else 7 * scale + 4
    for ln in wrap(s, max_chars):
        draw_text(x, y, ln, scale, c)
        y += lh
    return y

# ---------------------------------------------------------------- frame
rect(0, 0, W, 10, INK)
rect(0, H - 10, W, 10, INK)
rect(0, 0, 10, H, INK)
rect(W - 10, 0, 10, H, INK)
hline(24, 22, W - 48, INK, 2)

# ---------------------------------------------------------------- masthead
draw_text_center(24, W - 24, 38, "THE WORLD TODAY", 7, INK)
hline(24, 100, W - 48, INK, 3)
hline(24, 106, W - 48, INK, 1)

# date line: the day, named loud and clear
draw_text_center(24, W - 24, 120, "SATURDAY, 5 DECEMBER 2026", 4, RED)
draw_text(28, 158, "VOL. I - No. 339", 2, GREY)
draw_text_center(24, W - 24, 158, "ONE DAY - FOUR STORIES - THE WORLD IN A PAGE", 2, GREY)
w = text_width("PRICE: FREE", 2)
draw_text(W - 28 - w, 158, "PRICE: FREE", 2, GREY)
hline(24, 182, W - 48, INK, 2)

# ================================================================ LEAD: BITCOIN
LX, LY, LW = 28, 200, 560
draw_text(LX, LY, "MARKETS", 2, RED)
draw_text(LX, LY + 26, "BITCOIN SLIDES", 4, INK)
draw_text(LX, LY + 58, "BELOW $50,000", 4, INK)
hline(LX, LY + 96, 300, RED, 3)
draw_para(LX, LY + 112,
          "Bitcoin fell below $50,000 for the first time in months, "
          "as traders worried about new encryption-security risks. "
          "Crypto fear gauges hit record lows.",
          2, 46)
draw_text(LX, LY + 196, "Source: Wall Street Journal, 5 Dec 2026", 2, GREY)

# lead picture: falling chart + coin
PX, PY, PW, PH = 620, 196, 376, 252
rect(PX, PY, PW, PH, NAVY)
# grid
for gy in range(PY + 30, PY + PH - 20, 36):
    hline(PX + 14, gy, PW - 28, (52, 78, 118), 1)
# candlesticks falling
candles = [(0, 60, 26), (1, 86, 30), (2, 116, 28), (3, 146, 32), (4, 178, 30)]
for i, (k, top, hgt) in enumerate(candles):
    cx = PX + 34 + k * 56
    vline(cx + 8, PY + top - 12, hgt + 24, RED, 2)
    rect(cx, PY + top, 18, hgt, RED)
# falling line
pts = [(PX + 30, PY + 52), (PX + 90, PY + 82), (PX + 150, PY + 108),
       (PX + 210, PY + 138), (PX + 270, PY + 168), (PX + 330, PY + 196)]
for a, b in zip(pts, pts[1:]):
    line(a[0], a[1], b[0], b[1], (255, 210, 90), 3)
# dashed white line marking the broken $50,000 level
for dx in range(0, PW - 28, 12):
    hline(PX + 14 + dx, PY + 196, 7, (200, 210, 230), 2)
# big down arrow
line(PX + 330, PY + 176, PX + 330, PY + 216, (255, 210, 90), 4)
triangle(PX + 312, PY + 208, PX + 348, PY + 208, PX + 330, PY + 232, (255, 210, 90))
# gold coin with B
circle(PX + PW - 62, PY + 52, 34, GOLD)
circle(PX + PW - 62, PY + 52, 34, INK, fill=False)
draw_text(PX + PW - 76, PY + 30, "B", 6, INK)
draw_text(PX + 16, PY + PH - 26, "$50,000 LINE BROKEN", 2, (255, 255, 255))

hline(24, 470, W - 48, INK, 2)

# ================================================================ THREE COLUMNS
COLS = [
    dict(x=28,  kicker="ECONOMY - INDIA", color=GREEN, kind="bank",
         head=["RBI LIFTS KEY", "RATE TO 6%"],
         body="The Reserve Bank of India raised its repo rate by half a "
              "point to 6% to tame inflation, and lifted its growth "
              "forecast for the year to 7.5%.",
         src="Source: RBI / JagranJosh, 5 Dec"),
    dict(x=360, kicker="MIDDLE EAST - LEBANON", color=RED, kind="city",
         head=["GRENADE BLAST", "WOUNDS THREE", "IN LEBANON"],
         body="Three soldiers were hurt in a grenade attack in Lebanon "
              "as protests linked to Hezbollah went on, Al Jazeera "
              "reported.",
         src="Source: Al Jazeera, 5 Dec"),
    dict(x=692, kicker="SPORT - CHESS, GENEVA", color=NAVY, kind="chess",
         head=["SINDAROV KEEPS", "LEAD AFTER", "GAME 9 DRAW"],
         body="Challenger Javokhir Sindarov missed a winning chance, but "
              "a 41-move draw with champion Gukesh Dommaraju kept him "
              "ahead 5.5-3.5 in Geneva.",
         src="Source: Chess.com, 5 Dec"),
]
CW = 304
CY = 492

for col in COLS:
    x = col["x"]
    draw_text(x, CY, col["kicker"], 2, col["color"])
    hline(x, CY + 22, CW, col["color"], 2)
    # picture panel
    py = CY + 34
    ph = 150
    rect(x, py, CW, ph, LIGHT)
    if col["kind"] == "bank":
        # bank building: pediment, columns, steps, big 6%
        triangle(x + 40, py + 62, x + CW - 40, py + 62, x + CW // 2, py + 26, NAVY)
        for k in range(4):
            cx0 = x + 52 + k * 56
            rect(cx0, py + 66, 16, 56, NAVY)
        rect(x + 30, py + 122, CW - 60, 6, NAVY)
        rect(x + 20, py + 130, CW - 40, 6, NAVY)
        rect(x + 10, py + 138, CW - 20, 6, NAVY)
        draw_text(x + CW - 78, py + 8, "6%", 3, RED)
    elif col["kind"] == "city":
        # skyline at dusk with a blast burst
        rect(x, py, CW, ph, (46, 52, 66))
        heights = [58, 84, 66, 96, 74, 88, 60]
        bx = x + 12
        for hh in heights:
            rect(bx, py + ph - hh, 34, hh, (20, 24, 36))
            bx += 40
        starburst(x + CW // 2, py + 46, 34, 14, 8, ORANGE)
        circle(x + CW // 2, py + 46, 12, (255, 220, 120))
        draw_text(x + 14, py + ph - 24, "LEBANON - AFTER DARK", 2, (255, 255, 255))
    else:  # chess
        # 8x8 board
        bs = 18
        bx = x + (CW - 8 * bs) // 2
        by = py + 4
        for r in range(8):
            for c in range(8):
                rect(bx + c * bs, by + r * bs, bs, bs,
                     PAPER if (r + c) % 2 == 0 else INK)
        # king on d4, knight on f6: red pieces, centred on their squares
        draw_text(bx + 3 * bs + 4, by + 3 * bs + 2, "K", 2, RED)
        draw_text(bx + 5 * bs + 4, by + 5 * bs + 2, "N", 2, RED)
        draw_text_center(x, x + CW, py + ph - 22, "5.5 - 3.5", 2, INK)
    # headline
    hy = CY + 34 + ph + 16
    for ln in col["head"]:
        draw_text(x, hy, ln, 3, INK)
        hy += 26
    hline(x, hy + 4, 90, col["color"], 3)
    # body
    by = hy + 18
    draw_para(x, by, col["body"], 2, 25)
    # source line at fixed bottom
    draw_text(x, 906, col["src"], 2, GREY)

hline(24, 936, W - 48, INK, 1)
draw_text_center(24, W - 24, 952,
    "WSJ - REUTERS - AL JAZEERA - CHESS.COM - JAGRANJOSH", 2, GREY)
draw_text_center(24, W - 24, 976,
    "ALL STORIES HAPPENED OR WERE FIRST REPORTED ON 5 DECEMBER 2026", 2, GREY)

# ---------------------------------------------------------------- PNG encode
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

raw = bytearray()
for y in range(H):
    raw.append(0)  # filter: none
    raw += px[y * W * 3:(y + 1) * W * 3]
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
print("wrote %s (%d bytes)" % (os.path.join(out_dir, "entry.png"), len(png)))
