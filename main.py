#!/usr/bin/env python3
"""news-image-20261206: one-day world news poster for Sunday 6 December 2026.

Draws a 1024x1024 newspaper front page from scratch: a masthead, a lead
story (the Bitcoin rout into Sunday), a four-story grid and a footer strip.
Pure standard library, no network, no files read: every pixel is computed
here, including a hand-built 5x7 bitmap font and a small PNG encoder.
Writes entry.png next to this file, or to $MAKEFUN_OUTPUT_DIR/entry.png.

Run twice and the output bytes are identical.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 228)   # warm newsprint
PANEL = (255, 253, 246)   # card background
INK = (25, 23, 19)        # near-black text
NAVY = (27, 42, 74)       # masthead / chart
RED = (179, 39, 30)       # accent, falling prices
GOLD = (185, 138, 29)     # rules, highlights
GREY = (107, 101, 88)     # secondary text
LINE = (216, 207, 184)    # hairlines
ORANGE = (214, 110, 30)   # flames
SKY = (90, 130, 170)      # chart area tint

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty.
FONT = {
'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
}

FONT.update({
'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
'f': ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
'g': (".....", ".....", ".####", "#...#", "#...#", ".###.", "....#"),
'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", "##..."),
'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
'y': (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
'0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
'1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
'2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
'3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
'4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
'5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
'6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
'7': ("#####", "....#", "...#.", "..#..", "..#..", ".#...", ".#..."),
'8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
'9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
'.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
'!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
'?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
'-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
'(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
'/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
'%': ("##..#", "##.#.", "..#..", ".#...", "#..##", "#..##", "....."),
'$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
'&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
'+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
'=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
'*': (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
'#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
'"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
"'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
'@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
'[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
']': ("###..", "..#..", "..#..", "..#..", "..#..", "..#..", "###.."),
'_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
'<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
'>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
'|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
})
# Em dash renders as a full-width dash.
FONT['\u2014'] = (".....", ".....", ".....", "#####", ".....", ".....", ".....")
FONT['\u2022'] = (".....", ".....", ".###.", ".###.", ".###.", ".....", ".....")
FONT['\u2019'] = FONT["'"]
FONT['\u201c'] = FONT['"']
FONT['\u201d'] = FONT['"']
# 'g' and 'y' need an 8th row for the descender tail.
FONT['g'] = (".....", ".....", ".####", "#...#", "#...#", ".###.", "....#", ".##..")
FONT['y'] = (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#", ".##..")
FONT['j'] = ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", "##...")

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(max(y, 0), min(y + h, self.h)):
            base = (yy * self.w + max(x, 0)) * 3
            span = min(x + w, self.w) - max(x, 0)
            if span > 0:
                self.px[base:base + span * 3] = bytes(c) * span

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                elif r * r - 2 * r <= d2 <= r * r:
                    self.set(xx, yy, c)

    def tri(self, pts, c):
        # Filled triangle by scanline.
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for y in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= y < max(ay, by):
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                xa, xb = int(min(xs)), int(max(xs))
                self.rect(xa, y, xb - xa + 1, 1, c)

    def glyph(self, x, y, ch, s, c, bold=False):
        g = FONT.get(ch)
        if g is None:
            g = FONT['?']
        for r, row in enumerate(g):
            for col, cell in enumerate(row):
                if cell == '#':
                    self.rect(x + col * s, y + r * s, s, s, c)
                    if bold:
                        self.rect(x + col * s + 1, y + r * s, s, s, c)

    def text(self, x, y, s, sc, c, bold=False):
        w = 0
        for ch in s:
            self.glyph(x + w, y, ch, s=sc, c=c, bold=bold)
            w += 6 * sc
            if bold:
                w += sc
        return w

    def text_w(self, s, sc, bold=False):
        return len(s) * 6 * sc + (len(s) * sc if bold else 0)

    def wrap(self, s, sc, max_w, bold=False):
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if self.text_w(trial, sc, bold) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, sc, max_w, c, lh=None, bold=False):
        if lh is None:
            lh = 9 * sc
        for ln in self.wrap(s, sc, max_w, bold):
            self.text(x, y, ln, sc, c, bold)
            y += lh
        return y

# ---------------------------------------------------------------- PNG out
def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(cv, path):
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- icons
def flame(cv, x, y, s):
    # A simple flame: orange outer, red inner, gold core.
    cv.tri([(x + s // 2, y), (x + s, y + s), (x, y + s)], ORANGE)
    cv.tri([(x + s // 2, y + s // 3), (x + 4 * s // 5, y + s),
            (x + s // 5, y + s)], RED)
    cv.tri([(x + s // 2, y + 2 * s // 3), (x + 3 * s // 5, y + s),
            (x + 2 * s // 5, y + s)], GOLD)


def icon_tanker(cv, x, y):
    cv.rect(x + 4, y + 34, 56, 14, NAVY)          # hull
    cv.rect(x + 10, y + 22, 18, 12, NAVY)         # bridge
    cv.rect(x + 34, y + 28, 6, 6, NAVY)           # funnel
    cv.rect(x + 4, y + 48, 56, 4, GREY)           # waterline
    flame(cv, x + 16, y + 2, 14)
    flame(cv, x + 40, y + 8, 10)


def icon_jet(cv, x, y):
    cv.tri([(x + 60, y + 26), (x + 4, y + 10), (x + 14, y + 30)], NAVY)
    cv.tri([(x + 60, y + 26), (x + 4, y + 42), (x + 14, y + 26)], NAVY)
    cv.tri([(x + 60, y + 26), (x + 20, y + 52), (x + 30, y + 30)], GREY)
    cv.rect(x + 52, y + 23, 10, 6, RED)


def icon_scales(cv, x, y):
    cv.vline(x + 32, y + 8, 40, NAVY, 3)
    cv.hline(x + 12, y + 10, 40, NAVY, 3)
    cv.line(x + 12, y + 10, x + 4, y + 30, NAVY)
    cv.line(x + 12, y + 10, x + 20, y + 30, NAVY)
    cv.tri([(x + 4, y + 30), (x + 20, y + 30), (x + 12, y + 22)], GOLD)
    cv.line(x + 52, y + 10, x + 44, y + 30, NAVY)
    cv.line(x + 52, y + 10, x + 60, y + 30, NAVY)
    cv.tri([(x + 44, y + 30), (x + 60, y + 30), (x + 52, y + 22)], GOLD)
    cv.hline(x + 18, y + 48, 28, NAVY, 3)


def icon_tunnel(cv, x, y):
    cv.rect(x + 6, y + 18, 52, 30, NAVY)
    cv.circle(x + 32, y + 48, 26, PAPER, fill=True)
    cv.circle(x + 32, y + 48, 26, NAVY)
    cv.rect(x + 6, y + 48, 52, 4, NAVY)
    flame(cv, x + 24, y + 24, 16)


# ---------------------------------------------------------------- page
def draw_page():
    cv = Canvas(W, H, PAPER)
    M = 28                      # outer margin
    # Double outer frame (outlines only).
    for d, t in ((10, 2), (14, 1)):
        cv.hline(d, d, W - 2 * d, INK, t)
        cv.hline(d, H - d - t, W - 2 * d, INK, t)
        cv.vline(d, d, H - 2 * d, INK, t)
        cv.vline(W - d - t, d, H - 2 * d, INK, t)

    # ---- masthead: navy band
    cv.rect(M, M, W - 2 * M, 78, NAVY)
    cv.text(M + 16, M + 16, "THE WORLD IN ONE PAGE", 3, PAPER, bold=True)
    cv.text(M + 16, M + 52, "One day of world news, drawn as a front page",
            2, (200, 205, 220))
    date = "SUNDAY 6 DECEMBER 2026"
    cv.text(W - M - 16 - cv.text_w(date, 3, bold=True), M + 20,
            date, 3, GOLD, bold=True)
    cv.text(W - M - 16 - cv.text_w("6 DEC 2026  •  MAKE.FUN", 2),
            M + 54, "6 DEC 2026  •  MAKE.FUN", 2, (200, 205, 220))
    cv.hline(M, M + 78, W - 2 * M, RED, 4)

    # ---- lead story
    lx, lw = M, 596
    y = M + 96
    cv.text(lx, y, "LEAD  —  MARKETS IN FREEFALL", 2, RED, bold=True)
    y += 30
    y = cv.para(lx, y, "BITCOIN ROUT ROLLS INTO SUNDAY", 4, lw, INK,
                lh=40, bold=True)
    y += 6
    cv.hline(lx, y, lw, GOLD, 3)
    y += 12
    y = cv.para(lx, y,
                "Bitcoin traded near $43,935 at 05:19 UTC, down 24.5% in "
                "five sessions and 49.6% in a year. Saturday's low of "
                "$40,833 was the lowest since Jan 2024.",
                2, lw, INK, lh=19)
    y += 4
    y = cv.para(lx, y,
                "Friday closed at $45,500, down 13.9% — the biggest fall "
                "since February. Holders lost $5B in a day. The trigger: "
                "a Dec 2 warning from the NSA, CISA and the White House "
                "that AI advances could threaten encryption. OpenAI and "
                "Anthropic said on Dec 6 they are speeding up protections.",
                2, lw, INK, lh=19)
    y += 6
    cv.text(lx, y, "Sources: Finnhub/Binance + Glassnode — Dec 6, 2026",
            2, GREY)

    # ---- lead chart panel (right)
    cx, cw = M + 620, W - 2 * M - 620
    cy, chh = M + 96, 352
    cv.rect(cx, cy, cw, chh, PANEL)
    cv.rect(cx, cy, cw, chh, INK)  # border via outline below
    cv.rect(cx + 2, cy + 2, cw - 4, chh - 4, PANEL)
    cv.text(cx + 14, cy + 12, "BITCOIN, US$ — THE SLIDE", 2, NAVY, bold=True)
    cv.text(cx + 14, cy + 36, "$43,935", 5, RED, bold=True)
    cv.text(cx + 14, cy + 82, "at 05:19 UTC Dec 6", 2, GREY)
    cv.text(cx + 14, cy + 100, "down 24.5% in five sessions", 2, GREY)
    # Log-scale line chart of four anchors.
    px0, px1 = cx + 24, cx + cw - 24
    py0, py1 = cy + 138, cy + chh - 72
    import math
    pts = [("Record $126,200", 126200, "Oct 6, 2025"),
           ("Fri close $45,500", 45500, "Dec 5"),
           ("Sat low $40,833", 40833, "Dec 5"),
           ("Sun $43,935", 43935, "Dec 6")]
    lo, hi = math.log10(40000), math.log10(130000)
    def xy(i, v):
        x = px0 + (px1 - px0) * i / 3
        yy = py0 + (py1 - py0) * (hi - math.log10(v)) / (hi - lo)
        return int(x), int(yy)
    for gx in range(4):
        gx0 = px0 + (px1 - px0) * gx / 3
        cv.vline(int(gx0), py0, py1 - py0, LINE)
    cv.hline(px0, py1, px1 - px0, GREY)
    cv.hline(px0, py0, px1 - px0, GREY)
    prev = None
    for i, (lab, v, d) in enumerate(pts):
        x, yy = xy(i, v)
        if prev:
            cv.line(prev[0], prev[1], x, yy, RED)
            cv.line(prev[0], prev[1] + 1, x, yy + 1, RED)
        cv.circle(x, yy, 5, RED, fill=True)
        cv.circle(x, yy, 5, PAPER)
        cv.circle(x, yy, 2, RED, fill=True)
        prev = (x, yy)
    cv.text(px0, py1 + 22, "Oct 6, 2025 to Dec 6, 2026", 2, GREY)
    cv.text(px1 - cv.text_w("log scale", 2), py0 - 20, "log scale", 2, GREY)
    # Short price labels, staggered above / below so they never collide.
    lab_y = [("above", "$126,200"), ("below", "$45,500"),
             ("above", "$40,833"), ("below", "$43,935")]
    for i, (lab, v, d) in enumerate(pts):
        x, yy = xy(i, v)
        side, txt = lab_y[i]
        tx = max(px0, min(x - cv.text_w(txt, 2) // 2,
                          px1 - cv.text_w(txt, 2)))
        ty = yy - 22 if side == "above" else yy + 12
        cv.text(tx, ty, txt, 2, INK, bold=True)

    # ---- grid of four stories
    gy = M + 96 + 364
    cv.hline(M, gy, W - 2 * M, INK, 3)
    gy += 14
    cv.text(M, gy, "ALSO ON DECEMBER 6", 2, RED, bold=True)
    gy += 26
    cell_w = (W - 2 * M - 16) // 2
    cell_h = 166
    stories = [
        ("01", "STRAIT OF HORMUZ", "FIVE TANKERS ABLAZE",
         "Five oil tankers caught fire and exploded east of the Strait of "
         "Hormuz while moving crude between ships.",
         "IRGC Navy via vietnam.vn — Dec 6, 2026", icon_tanker),
        ("02", "STRAIT OF HORMUZ", "F-16 DOWN, FRIENDLY FIRE PROBED",
         "A US F-16 went down over the Strait of Hormuz. The US is "
         "checking whether friendly fire brought it down.",
         "Manila Times; SimpleLife — Dec 6, 2026", icon_jet),
        ("03", "UNITED STATES  •  SAT DEC 5", "FORT HOOD EXECUTION",
         "Maj. Nidal Hasan was executed by firing squad at Fort Hood — "
         "the first US military execution in 65 years.",
         "NBC News, reported Dec 6, 2026", icon_scales),
        ("04", "CHINA", "TUNNEL FIRE KILLS 26",
         "A blaze in an expressway tunnel in eastern China killed 26 "
         "people — the world's deadliest road tunnel fire.",
         "SimpleLife; Manila Times — Dec 6, 2026", icon_tunnel),
    ]
    for idx, (num, kick, head, body, src, icon) in enumerate(stories):
        gx = M + (idx % 2) * (cell_w + 16)
        gyy = gy + (idx // 2) * (cell_h + 12)
        cv.rect(gx, gyy, cell_w, cell_h, PANEL)
        cv.rect(gx, gyy, cell_w, cell_h, INK)
        cv.rect(gx + 2, gyy + 2, cell_w - 4, cell_h - 4, PANEL)
        cv.text(gx + 12, gyy + 10, num, 4, RED, bold=True)
        cv.text(gx + 66, gyy + 12, kick, 2, RED, bold=True)
        yy = cv.para(gx + 12, gyy + 42, head, 2, cell_w - 96, INK,
                     lh=19, bold=True)
        yy = max(yy + 2, gyy + 78)
        yy = cv.para(gx + 12, yy, body, 2, cell_w - 24, GREY, lh=19)
        cv.text(gx + 12, gyy + cell_h - 24, src, 2, GREY)
        icon(cv, gx + cell_w - 76, gyy + 12)

    # ---- footer strip
    fy = gy + 2 * cell_h + 12 + 16
    cv.hline(M, fy, W - 2 * M, INK, 3)
    fy += 12
    cv.text(M, fy, "MORE FROM DECEMBER 6", 2, RED, bold=True)
    fy += 26
    foot = [
        "Trump warns of 300% tariffs. — Dec 6",
        "US stocks go 23 hours a day. — Dec 6",
        "Nvidia delays its 10-Q filing. — Dec 6",
        "Gaza braces for a new storm. — Dec 6",
    ]
    col_w = (W - 2 * M - 16) // 2
    for i, txt in enumerate(foot):
        fx = M + (i % 2) * (col_w + 16)
        fyy = fy + (i // 2) * 26
        cv.rect(fx, fyy + 2, 10, 10, RED)
        cv.text(fx + 20, fyy, txt, 2, INK)
    # Colophon.
    cv.text(M, H - M - 18,
            "Every story above happened or was first reported on "
            "6 December 2026 (UTC).",
            2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(out_dir, "entry.png")
    if not os.path.isdir(out_dir):
        out = os.path.join(here, "entry.png")
    cv = draw_page()
    n = write_png(cv, out)
    print("wrote %s (%d bytes, %dx%d)" % (out, n, cv.w, cv.h))
    if n > 1048576 or cv.w > 1024 or cv.h > 1024:
        print("gate limits exceeded", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
