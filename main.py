"""Milo's First Hello -- Draw the Cutest Puppy (r4 rebuild).

A cream-white puppy close-up drawn entirely with code (stdlib only):
big glossy eyes, floppy caramel ears, pink tongue, tiny paws, no text.
Renders one 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png.
Deterministic: the same bytes on every run (no randomness, no time,
no network, no input files).
"""

import binascii
import math
import os
import struct
import zlib

W = H = 1024

# --- palette -------------------------------------------------------------
CREAM = (255, 246, 232)
CREAM_SHADE = (243, 226, 200)
MUZZLE = (255, 253, 246)
CARAMEL = (217, 154, 85)
CARAMEL_DARK = (198, 132, 66)
INNER_EAR = (242, 193, 132)
NOSE = (58, 42, 34)
IRIS = (74, 46, 27)
PUPIL = (26, 16, 10)
TONGUE = (245, 138, 168)
TONGUE_LINE = (217, 106, 138)
BLUSH = (247, 168, 184)
BALL = (228, 87, 74)
HEART = (244, 143, 158)
TOE = (200, 170, 130)
SHADOW = (190, 130, 80)
WHITE = (255, 255, 255)

buf = bytearray(W * H * 3)


def _blend(i, r, g, b, a):
    if a >= 1.0:
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    elif a > 0.0:
        ia = 1.0 - a
        buf[i] = int(buf[i] * ia + r * a + 0.5)
        buf[i + 1] = int(buf[i + 1] * ia + g * a + 0.5)
        buf[i + 2] = int(buf[i + 2] * ia + b * a + 0.5)


def _ellipse(cx, cy, rx, ry, col, rot=0.0, alpha=1.0):
    """Filled ellipse (rotated) with 1px analytic edge anti-aliasing."""
    r, g, b = col
    cosr = math.cos(rot)
    sinr = math.sin(rot)
    ex = abs(rx * cosr) + abs(ry * sinr)
    ey = abs(rx * sinr) + abs(ry * cosr)
    x0 = max(0, int(cx - ex - 2))
    x1 = min(W - 1, int(cx + ex + 2))
    y0 = max(0, int(cy - ey - 2))
    y1 = min(H - 1, int(cy + ey + 2))
    irx = 1.0 / rx
    iry = 1.0 / ry
    m = rx if rx < ry else ry
    for y in range(y0, y1 + 1):
        dy = y + 0.5 - cy
        row = y * W * 3
        for x in range(x0, x1 + 1):
            dx = x + 0.5 - cx
            px = dx * cosr + dy * sinr
            py = -dx * sinr + dy * cosr
            q = (px * irx) ** 2 + (py * iry) ** 2
            if q > 1.21:
                continue
            if q < 0.81:
                a = alpha
            else:
                d = (math.sqrt(q) - 1.0) * m
                if d > 1.0:
                    continue
                a = alpha if d < -1.0 else alpha * (0.5 - d * 0.5)
            _blend(row + x * 3, r, g, b, a)


def _circle(cx, cy, rad, col, alpha=1.0):
    _ellipse(cx, cy, rad, rad, col, 0.0, alpha)


def _rrect(cx, cy, hw, hh, rad, col, alpha=1.0):
    """Filled rounded rectangle via its signed distance function."""
    r, g, b = col
    x0 = max(0, int(cx - hw - 2))
    x1 = min(W - 1, int(cx + hw + 2))
    y0 = max(0, int(cy - hh - 2))
    y1 = min(H - 1, int(cy + hh + 2))
    qx0 = hw - rad
    qy0 = hh - rad
    for y in range(y0, y1 + 1):
        dy = y + 0.5 - cy
        row = y * W * 3
        for x in range(x0, x1 + 1):
            dx = x + 0.5 - cx
            qx = abs(dx) - qx0
            qy = abs(dy) - qy0
            ax = qx if qx > 0.0 else 0.0
            ay = qy if qy > 0.0 else 0.0
            d = math.hypot(ax, ay) + min(max(qx, qy), 0.0) - rad
            if d > 1.0:
                continue
            a = alpha if d < -1.0 else alpha * (0.5 - d * 0.5)
            _blend(row + x * 3, r, g, b, a)


def _capsule(x1, y1, x2, y2, w, col, alpha=1.0):
    """Thick line segment with round caps and edge anti-aliasing."""
    r, g, b = col
    hw = w * 0.5
    vx = x2 - x1
    vy = y2 - y1
    seg = vx * vx + vy * vy
    pad = int(hw + 2)
    x0 = max(0, int(min(x1, x2) - pad))
    x1b = min(W - 1, int(max(x1, x2) + pad))
    y0 = max(0, int(min(y1, y2) - pad))
    y1b = min(H - 1, int(max(y1, y2) + pad))
    for y in range(y0, y1b + 1):
        row = y * W * 3
        for x in range(x0, x1b + 1):
            px = x + 0.5 - x1
            py = y + 0.5 - y1
            t = (px * vx + py * vy) / seg if seg > 0.0 else 0.0
            t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
            dx = px - vx * t
            dy = py - vy * t
            d = math.hypot(dx, dy) - hw
            if d > 1.0:
                continue
            a = alpha if d < -1.0 else alpha * (0.5 - d * 0.5)
            _blend(row + x * 3, r, g, b, a)


def _poly(pts, col, alpha=1.0):
    """Filled polygon (even-odd rule) with edge anti-aliasing."""
    r, g, b = col
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0 = max(0, int(min(xs) - 2))
    x1 = min(W - 1, int(max(xs) + 2))
    y0 = max(0, int(min(ys) - 2))
    y1 = min(H - 1, int(max(ys) + 2))
    n = len(pts)
    edges = [(pts[i], pts[(i + 1) % n]) for i in range(n)]
    for y in range(y0, y1 + 1):
        py = y + 0.5
        row = y * W * 3
        for x in range(x0, x1 + 1):
            px = x + 0.5
            inside = False
            mind = 1e9
            for (ax, ay), (bx, by) in edges:
                if (ay > py) != (by > py):
                    xin = ax + (py - ay) * (bx - ax) / (by - ay)
                    if px < xin:
                        inside = not inside
                ex = bx - ax
                ey = by - ay
                dd = ex * ex + ey * ey
                t = ((px - ax) * ex + (py - ay) * ey) / dd if dd > 0 else 0.0
                t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
                dx = px - (ax + ex * t)
                dy = py - (ay + ey * t)
                dist = math.hypot(dx, dy)
                if dist < mind:
                    mind = dist
            if not inside and mind > 1.0:
                continue
            if inside and mind > 1.0:
                a = alpha
            else:
                a = alpha * (0.5 + (mind if inside else -mind) * 0.5)
                if a <= 0.0:
                    continue
            _blend(row + x * 3, r, g, b, a)


def _heart(cx, cy, s, col, alpha=1.0):
    _circle(cx - s * 0.5, cy - s * 0.15, s * 0.52, col, alpha)
    _circle(cx + s * 0.5, cy - s * 0.15, s * 0.52, col, alpha)
    _poly([(cx - s * 1.02, cy + s * 0.05), (cx + s * 1.02, cy + s * 0.05),
           (cx, cy + s * 1.15)], col, alpha)


def _paw(cx, cy, s, col, alpha=1.0):
    _ellipse(cx, cy + s * 0.35, s * 0.62, s * 0.45, col, 0.0, alpha)
    _circle(cx - s * 0.55, cy - s * 0.25, s * 0.22, col, alpha)
    _circle(cx, cy - s * 0.42, s * 0.22, col, alpha)
    _circle(cx + s * 0.55, cy - s * 0.25, s * 0.22, col, alpha)


def _curve(x1, y1, cx, cy, x2, y2, w, col, alpha=1.0):
    """Quadratic bezier stamped with small circles (for the smile)."""
    steps = 28
    for k in range(steps + 1):
        t = k / steps
        u = 1.0 - t
        px = u * u * x1 + 2 * u * t * cx + t * t * x2
        py = u * u * y1 + 2 * u * t * cy + t * t * y2
        _circle(px, py, w * 0.5, col, alpha)


def draw():
    # --- background: warm vertical gradient ------------------------------
    top = (255, 226, 183)
    bottom = (255, 205, 150)
    for y in range(H):
        t = y / (H - 1)
        r = int(top[0] * (1 - t) + bottom[0] * t + 0.5)
        g = int(top[1] * (1 - t) + bottom[1] * t + 0.5)
        b = int(top[2] * (1 - t) + bottom[2] * t + 0.5)
        row = bytes((r, g, b)) * W
        buf[y * W * 3:(y + 1) * W * 3] = row

    # --- soft glow behind the head ---------------------------------------
    gx, gy, gr = 512.0, 430.0, 560.0
    x0 = max(0, int(gx - gr))
    x1 = min(W - 1, int(gx + gr))
    y0 = max(0, int(gy - gr))
    y1 = min(H - 1, int(gy + gr))
    for y in range(y0, y1 + 1):
        dy = (y + 0.5 - gy) / gr
        row = y * W * 3
        for x in range(x0, x1 + 1):
            dx = (x + 0.5 - gx) / gr
            q = dx * dx + dy * dy
            if q >= 1.0:
                continue
            _blend(row + x * 3, 255, 248, 232, (1.0 - q) * 0.55)

    # --- corner decorations ----------------------------------------------
    _heart(110, 112, 46, HEART, 0.5)
    _heart(914, 112, 46, HEART, 0.5)
    _heart(512, 118, 34, HEART, 0.75)
    _paw(105, 890, 52, (190, 140, 95), 0.35)
    _paw(920, 890, 52, (190, 140, 95), 0.35)

    # --- ground shadow + red ball -----------------------------------------
    _ellipse(512, 940, 330, 46, SHADOW, 0.0, 0.18)
    _circle(872, 862, 66, BALL)
    _circle(850, 838, 18, WHITE, 0.8)

    # --- floppy ears (behind the head) ------------------------------------
    _ellipse(296, 336, 118, 208, CARAMEL, 0.5)
    _ellipse(728, 336, 118, 208, CARAMEL, -0.5)
    _ellipse(225, 300, 58, 125, INNER_EAR, 0.5)
    _ellipse(799, 300, 58, 125, INNER_EAR, -0.5)

    # --- head --------------------------------------------------------------
    _ellipse(512, 500, 332, 312, CREAM)

    # --- forehead tuft ------------------------------------------------------
    _poly([(462, 212), (488, 160), (508, 208)], CREAM_SHADE)
    _poly([(500, 204), (522, 152), (542, 206)], CREAM_SHADE)
    _poly([(536, 210), (560, 164), (576, 214)], CREAM_SHADE)

    # --- muzzle, blush, nose, mouth, tongue --------------------------------
    _ellipse(512, 648, 208, 148, MUZZLE)
    _ellipse(332, 606, 56, 30, BLUSH, 0.0, 0.5)
    _ellipse(692, 606, 56, 30, BLUSH, 0.0, 0.5)
    _circle(478, 566, 40, NOSE)
    _circle(546, 566, 40, NOSE)
    _poly([(448, 570), (576, 570), (512, 640)], NOSE)
    _ellipse(488, 556, 20, 12, WHITE, -0.4, 0.35)
    _capsule(512, 640, 512, 672, 7, NOSE)
    _curve(512, 672, 478, 706, 448, 696, 7, NOSE)
    _curve(512, 672, 546, 706, 576, 696, 7, NOSE)
    _rrect(512, 746, 64, 52, 44, TONGUE)
    _capsule(512, 712, 512, 768, 5, TONGUE_LINE, 0.8)

    # --- big glossy eyes + lashes -------------------------------------------
    for ex in (388, 636):
        _ellipse(ex, 468, 74, 86, WHITE)
        _circle(ex, 476, 48, IRIS)
        _circle(ex, 476, 23, PUPIL)
        _circle(ex - 18, 446, 15, WHITE, 0.95)
        _circle(ex + 16, 494, 6, WHITE, 0.9)
    _capsule(344, 396, 326, 372, 5, NOSE)
    _capsule(388, 384, 388, 358, 5, NOSE)
    _capsule(432, 396, 450, 372, 5, NOSE)
    _capsule(680, 396, 698, 372, 5, NOSE)
    _capsule(636, 384, 636, 358, 5, NOSE)
    _capsule(592, 396, 574, 372, 5, NOSE)

    # --- tiny paws at the bottom ---------------------------------------------
    _ellipse(378, 872, 112, 66, CREAM)
    _ellipse(646, 872, 112, 66, CREAM)
    for px in (350, 378, 406):
        _capsule(px, 850, px, 886, 5, TOE, 0.6)
    for px in (618, 646, 674):
        _capsule(px, 850, px, 886, 5, TOE, 0.6)


def _write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF)

    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    data += chunk(b"IDAT", comp)
    data += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw()
    _write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
