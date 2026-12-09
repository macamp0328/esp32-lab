"""p006 bench: breadboard layouts as SVG, one per stage, from a list of parts and holes.

Run: python3 projects/p006-crystal-ball/bench/breadboard.py   (no dependencies; writes the
SVGs beside this file). A hole is "<column><row>", e.g. "b7"; a rail hole is "-12" or "+12"
(the bottom rails, beside row 12) or "T-12" / "T+12" (the top rails).

Board: a full 830-hole breadboard, row 1 on the left, column a at the bottom; only the rows a
stage uses are drawn. The s3mini sits in rows 1-9, USB-C off the row-1 end, its 5V/GND/3V3 side
in column d and its TX/RX side in column h (Waveshare's pinout; check the silkscreen).
"""

from __future__ import annotations

import html
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).parent

P = 30  # hole pitch in px (0.1 in)
X0, Y0 = 80, 330  # centre of row 1; y of the top rail (off-board parts sit above)
ROWS = 36  # rows drawn; set per stage
# y of each column, in pitches below Y0 (e to f is 0.3 in, as on a real board)
COL_Y = {"T+": 0, "T-": 1, "j": 2.5, "i": 3.5, "h": 4.5, "g": 5.5, "f": 6.5}
COL_Y |= {"e": 9.5, "d": 10.5, "c": 11.5, "b": 12.5, "a": 13.5, "+": 15, "-": 16}
BOARD_BOTTOM = 16.9  # pitches below Y0

WIRE = {
    "red": "#d32f2f",
    "black": "#212121",
    "green": "#2e7d32",
    "yellow": "#e0a800",
    "blue": "#1565c0",
    "white": "#bdbdbd",
    "orange": "#ef6c00",
    "purple": "#7b1fa2",
    "brown": "#6d4c41",
    "grey": "#78909c",
}


def xy(h: str) -> tuple[float, float]:
    """Pixel centre of a hole name: 'b7', '-12', '+12', 'T-12', 'T+12'."""
    for prefix in ("T+", "T-", "+", "-"):
        if h.startswith(prefix):
            row = int(h[len(prefix) :])
            return X0 + (row - 1) * P, Y0 + COL_Y[prefix] * P
    return X0 + (int(h[1:]) - 1) * P, Y0 + COL_Y[h[0]] * P


def hole_name(h: str) -> str:
    names = {"T+": "top + rail", "T-": "top − rail", "+": "bottom + rail", "-": "bottom − rail"}
    for prefix in ("T+", "T-", "+", "-"):
        if h.startswith(prefix):
            return f"{names[prefix]} (row {h[len(prefix) :]})"
    return h


@dataclass
class Part:
    step: int
    kind: str  # jumper, lead, resistor, fuse, ptc, fet, to92, diode, cap, button, upright
    name: str
    holes: list[str]
    color: str = "black"
    label: str = ""
    note: str = ""
    pins: list[str] = field(default_factory=list)  # fet/button pin names, in hole order
    lift: float = 1.0  # jumper arc height, in pitches
    origin: tuple[float, float] | None = None  # off-board end of a lead, in (row, pitch-y)
    tag: str = "up"  # where each hole's name sits: up, down, left, right (comma list per hole)
    lean: str = "left"  # ptc: which way the disc is drawn off its legs
    callout: tuple[float, float] | None = None  # label + badge here (row, pitch-y), leader to part
    anchor: str = "middle"  # callout text anchor; the badge sits on the text's free side
    leader: bool = True  # draw the dashed leader from the callout to the part
    badge_at: tuple[float, float] | None = None  # override the badge position (row, pitch-y)


class Svg:
    def __init__(self, w: int):
        self.w, self.h, self.out = w, 0, []

    def add(self, s: str) -> None:
        self.out.append(s)

    def text(self, x, y, s, size=12, anchor="start", weight="normal", color="#222", bg=None):
        s = html.escape(s)
        if bg:
            tw = len(s) * size * 0.58 + 6
            x0 = {"start": x - 3, "middle": x - tw / 2, "end": x - tw + 3}[anchor]
            self.add(
                f'<rect x="{x0:.1f}" y="{y - size:.1f}" width="{tw:.1f}" height="{size + 4:.1f}" '
                f'rx="3" fill="{bg}" stroke="#9e9e9e" stroke-width="0.7"/>'
            )
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" fill="{color}">{s}</text>'
        )

    def render(self) -> str:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" font-family="Helvetica, Arial, sans-serif">\n'
            f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>\n'
            + "\n".join(self.out)
            + "\n</svg>\n"
        )


def square(svg: Svg, x, y, s, fill, stroke="none", sw=0.0) -> None:
    svg.add(
        f'<rect x="{x - s / 2:.1f}" y="{y - s / 2:.1f}" width="{s:.1f}" height="{s:.1f}" '
        f'rx="1.2" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def draw_board(svg: Svg, used: set[str]) -> None:
    xl, xr = X0 - 1.7 * P, X0 + (ROWS - 1) * P + 1.0 * P
    svg.add(
        f'<rect x="{xl}" y="{Y0 - 0.8 * P}" width="{xr - xl}" height="{(BOARD_BOTTOM + 0.8) * P}" '
        f'rx="10" fill="#f4f1ea" stroke="#b9b2a2"/>'
    )
    svg.text(xr - 4, Y0 + (BOARD_BOTTOM + 0.55) * P, f"rows {ROWS + 1}-63 not drawn: empty →",
             size=11, anchor="end", color="#8a8478")
    cy = Y0 + 8.0 * P
    svg.add(f'<rect x="{xl}" y="{cy - 0.3 * P}" width="{xr - xl}" height="{0.6 * P}" '
            f'fill="#e2ddd0"/>')
    for key, color, off in (
        ("T+", "#d32f2f", -0.5),
        ("T-", "#1565c0", 0.5),
        ("+", "#d32f2f", -0.5),
        ("-", "#1565c0", 0.5),
    ):
        y = Y0 + COL_Y[key] * P
        svg.add(f'<line x1="{xl + 0.6 * P}" y1="{y + off * P}" x2="{xr - 0.3 * P}" '
                f'y2="{y + off * P}" stroke="{color}" stroke-width="2.5"/>')
        sign = "+" if "+" in key else "−"
        svg.text(xl + 0.55 * P, y + 6, sign, size=17, anchor="middle", weight="bold",
                 color=color)
        for row in range(1, ROWS + 1):
            if row % 6:
                square(svg, X0 + (row - 1) * P, y, 0.3 * P, "#4e4a40")
    for row in range(1, ROWS + 1):
        x = X0 + (row - 1) * P
        for col in "abcdefghij":
            square(svg, x, Y0 + COL_Y[col] * P, 0.3 * P, "#4e4a40")
        hot = any(u[0] in "abcdefghij" and u[1:] == str(row) for u in used)
        for y in (Y0 + 1.75 * P, Y0 + 14.4 * P):
            svg.text(x, y + 4, str(row), size=12 if hot else 10, anchor="middle",
                     weight="bold" if hot else "normal", color="#111" if hot else "#9a9486")
    for col in "abcdefghij":
        y = Y0 + COL_Y[col] * P + 5
        svg.text(xl + 0.55 * P, y, col, size=14, anchor="middle", weight="bold", color="#5d574b")


S3_LEFT = ["5V", "GND", "3V3", "1", "2", "3", "4", "5", "6"]
S3_RIGHT = ["TX", "RX", "13", "12", "11", "10", "9", "8", "7"]


def draw_s3mini(svg: Svg, used: set[str]) -> None:
    """The s3mini in rows 1-9: S3_LEFT along column d, S3_RIGHT along column h."""
    xa, xb = X0 - 0.6 * P, X0 + 8.6 * P
    ya, yb = Y0 + 3.85 * P, Y0 + 11.15 * P
    svg.add(f'<rect x="{xa}" y="{ya}" width="{xb - xa}" height="{yb - ya}" rx="6" '
            f'fill="#1b3a5c" fill-opacity="0.82" stroke="#0d2238" stroke-width="1.5"/>')
    svg.add(f'<rect x="{xa - 0.9 * P}" y="{Y0 + 6.6 * P}" width="{1.3 * P}" height="{2.0 * P}" '
            f'rx="4" fill="#b0b7bf" stroke="#6b7480"/>')
    svg.text(xa - 0.25 * P, Y0 + 6.3 * P, "USB-C", size=11, anchor="middle", weight="bold",
             color="#fff")
    svg.text((xa + xb) / 2, Y0 + 7.6 * P, "s3mini 720c  (parts side up)", size=14,
             anchor="middle", weight="bold", color="#fff")
    svg.text((xa + xb) / 2, Y0 + 8.6 * P, "pins: d1-d9 and h1-h9", size=11, anchor="middle",
             color="#dfe7f0")
    for side, names, dy in (("d", S3_LEFT, -0.55), ("h", S3_RIGHT, 0.85)):
        for i, name in enumerate(names):
            h = f"{side}{i + 1}"
            x, y = xy(h)
            hot = h in used
            square(svg, x, y, 0.36 * P, "#d4af37", "#ff1744" if hot else "#8d6e00",
                   2.2 if hot else 0.8)
            svg.text(x, y + dy * P + 4, name, size=12 if hot else 10.5, anchor="middle",
                     weight="bold", color="#ffeb3b" if hot else "#ffffff")


def badge(svg: Svg, x: float, y: float, n: int) -> None:
    svg.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="#263238" stroke="#fff" '
            f'stroke-width="1.5"/>')
    svg.text(x, y + 5, str(n), size=14, anchor="middle", weight="bold", color="#fff")


def tag(svg: Svg, h: str, where: str) -> None:
    x, y = xy(h)
    svg.add(f'<circle cx="{x}" cy="{y}" r="{0.27 * P}" fill="none" stroke="#ff1744" '
            f'stroke-width="2.2"/>')
    if h[0] in "+-T" or where == "none":
        return
    dx, dy, anchor = {
        "up": (0, -0.42 * P, "middle"),
        "down": (0, 0.42 * P + 11, "middle"),
        "left": (-0.4 * P, 5, "end"),
        "right": (0.4 * P, 5, "start"),
    }[where]
    svg.text(x + dx, y + dy, h, size=12, anchor=anchor, weight="bold", color="#b71c1c",
             bg="#fffde7")


def body(svg: Svg, a, b, kind: str, label: str, step: int | None,
         below: bool = False) -> None:
    (xa, ya), (xb, yb) = a, b
    svg.add(f'<line x1="{xa}" y1="{ya}" x2="{xb}" y2="{yb}" stroke="#8d8d8d" stroke-width="2.6"/>')
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    horiz = abs(xb - xa) >= abs(yb - ya)
    length = {"resistor": 2.1, "fuse": 2.3, "diode": 1.7, "cap": 0.8}[kind] * P
    thick = {"resistor": 0.55, "fuse": 0.5, "diode": 0.5, "cap": 0.7}[kind] * P
    bw, bh = (length, thick) if horiz else (thick, length)
    fill = {"resistor": "#e8d3a0", "fuse": "#c8e6c9", "diode": "#37474f", "cap": "#f2b544"}[kind]
    svg.add(f'<rect x="{mx - bw / 2}" y="{my - bh / 2}" width="{bw}" height="{bh}" rx="5" '
            f'fill="{fill}" stroke="#555" stroke-width="1.2"/>')
    if kind == "fuse":
        if horiz:
            svg.add(f'<line x1="{mx - bw / 2 + 4}" y1="{my}" x2="{mx + bw / 2 - 4}" y2="{my}" '
                    f'stroke="#555"/>')
        else:
            svg.add(f'<line x1="{mx}" y1="{my - bh / 2 + 4}" x2="{mx}" y2="{my + bh / 2 - 4}" '
                    f'stroke="#555"/>')
    if kind == "diode":  # silver band at hole b, the cathode
        if horiz:
            bx = mx + (bw / 2 - 6) * (1 if xb > xa else -1)
            svg.add(f'<rect x="{bx - 3}" y="{my - bh / 2}" width="6" height="{bh}" fill="#e0e0e0"/>')
        else:
            by = my + (bh / 2 - 6) * (1 if yb > ya else -1)
            svg.add(f'<rect x="{mx - bw / 2}" y="{by - 3}" width="{bw}" height="6" fill="#e0e0e0"/>')
    if step is None:
        return
    if horiz and below:
        svg.text(mx, my + bh / 2 + 12, label, size=12, anchor="middle", weight="bold",
                 color="#3e2723", bg="#ffffff")
        badge(svg, mx - bw / 2 - 2, my - bh / 2 - 9, step)
    elif horiz:
        svg.text(mx, my - bh / 2 - 6, label, size=12, anchor="middle", weight="bold",
                 color="#3e2723", bg="#ffffff")
        badge(svg, mx - bw / 2 - 2, my + bh / 2 + 9, step)
    else:
        svg.text(mx + bw / 2 + 5, my + 5, label, size=12, anchor="start", weight="bold",
                 color="#3e2723", bg="#ffffff")
        badge(svg, mx - bw / 2 - 11, my, step)


def callout(svg: Svg, p: Part, tx: float, ty: float, fill: str = "#3e2723") -> None:
    """Label and badge at p.callout, with a thin leader to (tx, ty) on the part."""
    lx, ly = X0 + (p.callout[0] - 1) * P, Y0 + p.callout[1] * P
    if p.leader:
        svg.add(f'<line x1="{lx}" y1="{ly - 4}" x2="{tx}" y2="{ty}" stroke="#607d8b" '
                f'stroke-width="1.2" stroke-dasharray="3,2"/>')
    svg.text(lx, ly, p.label, size=12, anchor=p.anchor, weight="bold", color=fill, bg="#ffffff")
    tw = len(p.label) * 12 * 0.58 + 6
    bx = {"middle": lx - tw / 2 - 14, "end": lx - tw - 12, "start": lx + tw + 10}[p.anchor]
    if p.badge_at:
        bx, by = X0 + (p.badge_at[0] - 1) * P, Y0 + p.badge_at[1] * P
    else:
        by = ly - 4
    badge(svg, bx, by, p.step)


def draw_upright(svg: Svg, p: Part) -> None:
    """A resistor or diode standing on end: body over the first hole, its top lead bent over to
    the second. A diode's band (silver ring) is at the first hole."""
    (xa, ya), (xb, yb) = (xy(h) for h in p.holes)
    svg.add(f'<path d="M{xa},{ya} Q{(xa + xb) / 2 + 0.35 * P},{(ya + yb) / 2} {xb},{yb}" '
            f'fill="none" stroke="#8d8d8d" stroke-width="2.6"/>')
    diode = p.name.startswith("D")
    fill = "#37474f" if diode else ("#f2b544" if p.name.startswith("C") else "#e8d3a0")
    r = 0.36 * P
    svg.add(f'<circle cx="{xa}" cy="{ya}" r="{r}" fill="{fill}" stroke="#555" stroke-width="1.3"/>')
    if diode:
        svg.add(f'<circle cx="{xa}" cy="{ya}" r="{r - 3}" fill="none" stroke="#e0e0e0" '
                f'stroke-width="3"/>')
    if p.callout:
        callout(svg, p, xa, ya)


def draw_to92(svg: Svg, p: Part) -> None:
    """A TO-92 seen from above: a D over its three legs, flat face toward column a (down)."""
    pts = [xy(h) for h in p.holes]
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    x0, x1, y = min(xs) - 0.45 * P, max(xs) + 0.45 * P, ys[0]
    svg.add(f'<path d="M{x0},{y + 0.42 * P} L{x1},{y + 0.42 * P} '
            f'Q{x1},{y - 0.75 * P} {(x0 + x1) / 2},{y - 0.75 * P} Q{x0},{y - 0.75 * P} '
            f'{x0},{y + 0.42 * P} Z" fill="#263238" fill-opacity="0.9" stroke="#000"/>')
    for (x, yy), name in zip(pts, p.pins):
        svg.add(f'<circle cx="{x}" cy="{yy}" r="4.5" fill="#d4af37" stroke="#ff1744" '
                f'stroke-width="1.5"/>')
        svg.text(x, yy - 0.3 * P, name, size=12, anchor="middle", weight="bold", color="#fff")
    if p.callout:
        callout(svg, p, (x0 + x1) / 2, y + 0.42 * P, fill="#311b92")


def draw_part(svg: Svg, p: Part) -> None:
    pts = [xy(h) for h in p.holes]
    col = WIRE.get(p.color, p.color)
    if p.kind == "upright":
        draw_upright(svg, p)
        return
    if p.kind == "to92":
        draw_to92(svg, p)
        return
    if p.kind == "jumper":
        (xa, ya), (xb, yb) = pts
        if abs(xb - xa) < abs(yb - ya):  # a vertical jumper bulges to the right
            mx, my = (xa + xb) / 2 + p.lift * P, (ya + yb) / 2
        else:
            mx, my = (xa + xb) / 2, (ya + yb) / 2 - p.lift * P
        for c, w in (("#000000", 8), (col, 5.5)):
            op = ' stroke-opacity="0.3"' if c == "#000000" else ""
            svg.add(f'<path d="M{xa},{ya} Q{mx},{my} {xb},{yb}" fill="none" stroke="{c}"{op} '
                    f'stroke-width="{w}" stroke-linecap="round"/>')
        badge(svg, ((xa + xb) / 2 + mx) / 2, ((ya + yb) / 2 + my) / 2, p.step)
    elif p.kind == "lead":
        (xb, yb) = pts[0]
        xa, ya = X0 + (p.origin[0] - 1) * P, Y0 + p.origin[1] * P
        c1y = ya + (yb - ya) * 0.55
        for c, w in (("#000000", 7), (col, 4.5)):
            op = ' stroke-opacity="0.3"' if c == "#000000" else ""
            svg.add(f'<path d="M{xa},{ya} C{xa},{c1y} {xb},{c1y} {xb},{yb}" fill="none" '
                    f'stroke="{c}"{op} stroke-width="{w}"/>')
        svg.add(f'<circle cx="{xb}" cy="{yb}" r="4" fill="{col}" stroke="#000"/>')
    elif p.kind in ("resistor", "fuse", "diode", "cap"):
        if p.callout:
            body(svg, pts[0], pts[1], p.kind, "", None)
            callout(svg, p, (pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
        else:
            body(svg, pts[0], pts[1], p.kind, p.label, p.step, below=p.lean == "below")
    elif p.kind == "ptc":
        (xa, ya), (xb, yb) = pts
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        ex, ey = {"left": (mx - 1.1 * P, my), "down": (mx, my + 1.0 * P),
                  "up": (mx, my - 1.0 * P), "right": (mx + 1.1 * P, my)}[p.lean]
        for x, y in ((xa, ya), (xb, yb)):
            svg.add(f'<line x1="{x}" y1="{y}" x2="{ex}" y2="{ey}" stroke="#8d8d8d" '
                    f'stroke-width="2.4"/>')
        rx, ry = (0.75 * P, 0.45 * P) if p.lean in ("up", "down") else (0.5 * P, 0.75 * P)
        svg.add(f'<ellipse cx="{ex}" cy="{ey}" rx="{rx}" ry="{ry}" fill="#f9a825" '
                f'stroke="#8d6e00" stroke-width="1.4"/>')
        if len(p.label) <= 3:
            svg.text(ex, ey + 5, p.label, size=13, anchor="middle", weight="bold", color="#3e2723")
        else:
            svg.text(ex - rx - 5, ey + 5, p.label, size=12, anchor="end", weight="bold",
                     color="#3e2723", bg="#ffffff")
        if p.badge_at:
            badge(svg, X0 + (p.badge_at[0] - 1) * P, Y0 + p.badge_at[1] * P, p.step)
        else:
            badge(svg, ex + rx + 13, ey, p.step)
    elif p.kind in ("fet", "button"):
        xs, ys = [x for x, _ in pts], [y for _, y in pts]
        fill = "#5a3d8a" if p.kind == "fet" else "#424242"
        top = min(ys) - (1.05 if p.kind == "fet" else 0.45) * P
        if p.kind == "button" and len(pts) == 4:
            top = min(ys) - 0.4 * P
        svg.add(f'<rect x="{min(xs) - 0.45 * P}" y="{top}" width="{max(xs) - min(xs) + 0.9 * P}" '
                f'height="{max(ys) - top + 0.4 * P}" rx="4" fill="{fill}" fill-opacity="0.92" '
                f'stroke="#1a1a1a"/>')
        for (x, y), name in zip(pts, p.pins):
            svg.add(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#d4af37" stroke="#ff1744" '
                    f'stroke-width="1.5"/>')
            if name:
                svg.text(x, y - 0.42 * P, name, size=13, anchor="middle", weight="bold",
                         color="#fff")
        lx = (min(xs) + max(xs)) / 2
        if p.callout:
            callout(svg, p, lx, (top + max(ys)) / 2, fill="#311b92")
            return
        svg.text(lx, top - 6, p.label, size=12, anchor="middle", weight="bold",
                 color="#311b92", bg="#ffffff")
        badge(svg, max(xs) + 0.95 * P, (top + max(ys)) / 2, p.step)


def off_board(svg: Svg, row: float, ypitch: float, w: float, h: float, title: str,
              sub: str = "", step: int | None = None, fill: str = "#eceff1") -> None:
    x, y = X0 + (row - 1) * P, Y0 + ypitch * P
    svg.add(f'<rect x="{x}" y="{y}" width="{w * P}" height="{h * P}" rx="7" fill="{fill}" '
            f'stroke="#607d8b" stroke-width="1.3"/>')
    if step is not None:
        badge(svg, x + 2, y + 2, step)
    svg.text(x + w * P / 2, y + 18, title, size=13, anchor="middle", weight="bold")
    for i, line in enumerate(sub.split("\n") if sub else []):
        svg.text(x + w * P / 2, y + 34 + 14 * i, line, size=11, anchor="middle", color="#37474f")


def checklist(svg: Svg, y: float, parts: list[Part], notes: list[str]) -> float:
    left = X0 - 1.7 * P
    svg.text(left, y, "Checklist: the badge numbers on the board", size=15, weight="bold")
    cols = [left, left + 36, left + 330, left + 640]
    y += 24
    for cx, hd in zip(cols, ["#", "Part", "Holes", "Wire, note"]):
        svg.text(cx, y, hd, size=12, weight="bold", color="#455a64")
    y += 20
    for p in sorted(parts, key=lambda q: q.step):
        if p.kind in ("fet", "button", "to92"):
            holes = ",  ".join(f"{n} {hole_name(h)}" if n else hole_name(h)
                               for n, h in zip(p.pins, p.holes))
        elif p.kind == "lead":
            holes = hole_name(p.holes[0])
        else:
            holes = "  →  ".join(hole_name(h) for h in p.holes)
        svg.add(f'<line x1="{left}" y1="{y - 14}" x2="{svg.w - 20}" y2="{y - 14}" '
                f'stroke="#e0e0e0"/>')
        svg.text(cols[0], y, str(p.step), size=12.5, weight="bold")
        svg.text(cols[1], y, p.name, size=12.5)
        svg.text(cols[2], y, holes, size=12.5, weight="bold", color="#b71c1c")
        nx = cols[3]
        if p.kind in ("jumper", "lead"):
            svg.add(f'<line x1="{nx}" y1="{y - 4}" x2="{nx + 26}" y2="{y - 4}" '
                    f'stroke="{WIRE.get(p.color, p.color)}" stroke-width="5"/>')
            nx += 32
        svg.text(nx, y, p.note, size=12.5)
        y += 20
    y += 10
    for n in notes:
        warn = n.startswith("!")
        svg.text(left, y, n.lstrip("! "), size=12.5, color="#b71c1c" if warn else "#263238",
                 weight="bold" if warn else "normal")
        y += 19
    return y


def page(title: str, lines: list[tuple[str, str]], parts: list[Part], extra_used: set[str],
         boxes, notes: list[str], out_name: str, below: float) -> None:
    used = {h for p in parts for h in p.holes} | extra_used
    svg = Svg(int(X0 + (ROWS - 1) * P + 1.5 * P + 20))
    svg.text(X0 - 1.7 * P, 38, title, size=19, weight="bold")
    for i, (line, style) in enumerate(lines):
        svg.text(X0 - 1.7 * P, 64 + 20 * i, line, size=13, weight="bold" if style else "normal",
                 color="#b71c1c" if style == "warn" else "#263238")
    draw_board(svg, used)
    draw_s3mini(svg, used)
    for b in boxes:
        off_board(svg, *b)
    for p in parts:
        if p.kind == "lead":
            draw_part(svg, p)
    for p in parts:
        if p.kind != "lead":
            draw_part(svg, p)
    for p in parts:
        dirs = p.tag.split(",")
        for i, h in enumerate(p.holes):
            tag(svg, h, dirs[min(i, len(dirs) - 1)].strip())
    svg.h = int(checklist(svg, Y0 + below * P, parts, notes) + 12)
    out = HERE / out_name
    out.write_text(svg.render())
    print("wrote", out.relative_to(HERE.parents[2]))


def stage_1b() -> None:
    global ROWS
    ROWS = 37
    ly = -2.4  # pitch-y where the off-board leads leave their boxes (above the board)
    parts = [
        Part(2, "jumper", "ground jumper: s3mini GND row → bottom − rail", ["a2", "-3"],
             "black", note="black Dupont", lift=0.3, tag="left"),
        Part(2, "jumper", "rail link: bottom − rail → top − rail", ["-37", "T-37"], "black",
             note="black Dupont, ~10 cm: both − rails are ground", lift=0.9),
        Part(3, "resistor", "R7 100 Ω, data", ["b7", "b12"], label="R7 100 Ω", tag="left,right",
             note="brown-black-black-black-brown (kit label: 100 Ω)"),
        Part(4, "resistor", "R6 100 Ω, clock", ["a8", "a14"], label="R6 100 Ω", tag="left,down",
             note="same value as R7"),
        Part(5, "lead", "ring lead G (black)", ["T-11"], "black", origin=(11.0, ly),
             note="out of the GND row today"),
        Part(5, "lead", "ring lead DI (green)", ["e12"], "green", origin=(12.3, ly),
             note="out of GPIO 4's row (d7) today", tag="right"),
        Part(5, "lead", "ring lead CI (yellow)", ["e14"], "yellow", origin=(13.6, ly),
             note="out of GPIO 5's row (d8) today", tag="right"),
        Part(6, "fuse", "F2, 3 A pico (green body)", ["c28", "c33"], label="F2", tag="down",
             note="either way round"),
        Part(6, "fuse", "F3, 3 A pico (green body)", ["d28", "d32"], label="F3",
             tag="left,right", note="either way round; its far end is NOT in F2's row"),
        Part(7, "fet", "Q3, AO3401 on its adapter", ["c22", "c23", "c24"], label="Q3 A19T",
             pins=["D", "S", "G"], tag="down", note="match the letters you wrote on it"),
        Part(8, "jumper", "Q3 gate row → bottom − rail", ["a24", "-25"], "black",
             note="black Dupont", lift=0.3, tag="down"),
        Part(9, "ptc", "F1, 0.5 A resettable fuse", ["a21", "a23"], label="F1 0.5 A",
             tag="left,up", lean="down", note="legs in rows 21 and 23"),
        Part(10, "jumper", "meter link: F1 row → ring + row", ["b21", "b17"], "red",
             note="red Dupont; the ammeter takes its place", lift=0.8, tag="right,left"),
        Part(11, "lead", "toggle lead 1 (switch OFF)", ["e28"], "grey", origin=(26.0, ly),
             note="either lead", tag="right"),
        Part(11, "lead", "toggle lead 2", ["e22"], "grey", origin=(24.0, ly),
             note="the other lead", tag="right"),
        Part(12, "lead", "holder B red (+)", ["e32"], "red", origin=(30.8, ly),
             note="cell OUT of the holder", tag="left"),
        Part(12, "lead", "holder B black (−)", ["T-31"], "black", origin=(29.8, ly)),
        Part(12, "lead", "holder A red (+)", ["e33"], "red", origin=(34.6, ly),
             note="cell OUT of the holder", tag="right"),
        Part(12, "lead", "holder A black (−)", ["T-35"], "black", origin=(35.6, ly)),
        Part(13, "lead", "ring lead 5V (red), LAST", ["e17"], "red", origin=(14.9, ly),
             note="out of the 3V3 row (d3) at step 1; in here at step 13", tag="right"),
    ]
    boxes = [
        (10.0, ly - 2.3, 6.0, 2.3, "LuMini ring", "4 leads, Dupont pins", 5),
        (22.6, ly - 2.3, 4.8, 2.3, "ON/OFF toggle", "OFF until step 15", 11),
        (29.2, ly - 2.3, 3.0, 2.3, "holder B", "+ / −", 12),
        (33.9, ly - 2.3, 3.0, 2.3, "holder A", "+ / −", 12),
    ]
    lines = [
        ("830-hole board, row 1 on the left, column a at the bottom. Red circles: holes you use. "
         "Badges: checklist steps.", ""),
        ("Rows 1 and 3 (the s3mini's 5V and 3V3 pins) stay EMPTY. Step 1: the ring's red lead "
         "comes OUT of row 3.", "warn"),
        ("Ground = both − rails (blue lines), joined by the rail link. Both + rails stay empty "
         "today. Columns f-j: nothing.", ""),
    ]
    notes = [
        "! Switch OFF before you plug, unplug, reset, flash or `just watch` the s3mini, and "
        "before you move any lead.",
        "! Cells go in last (step 14), after the meter checks, within 0.05 V of each other, "
        "both holders the same way round.",
        "Power up: USB into the laptop first (the s3mini then drives DI and CI), then the switch "
        "ON. Power down: switch OFF, then USB out.",
        "Meter points: cells = row 28 to − rail · Q3 drop = row 22 to row 23 (mV) · ring + = "
        "row 17 to − rail · ring mA = link out, meter row 21 → row 17.",
        "R6 and R7 are new in 1b and stay on clock and data from now on. Nothing else on the "
        "s3mini is wired today.",
    ]
    page(
        "p006 phase 1b: cells → F2, F3 → switch → Q3 → F1 → ring; the s3mini stays on laptop USB",
        lines, parts, {"d2", "d7", "d8"}, boxes, notes, "p006-1b-breadboard.svg", below=18.6,
    )


def stage_2() -> None:
    global ROWS, P
    ROWS, P = 40, 34
    ly = -2.4
    gap = 7.95  # pitch-y of the centre channel: a free band for labels
    under = 18.0  # pitch-y of the label row under the board
    parts = [
        Part(2, "jumper", "ground: s3mini GND row → bottom − rail", ["a2", "-3"], "black",
             note="black", lift=0.3, tag="up"),
        Part(2, "jumper", "rail link: bottom − rail → top − rail", ["-29", "T-29"], "black",
             note="black, ~10 cm: both − rails are ground", lift=0.4),
        Part(3, "upright", "D1 1N5817, standing on end", ["a1", "+1"], label="D1 1N5817",
             callout=(1.6, under), tag="up",
             note="band end into a1 (the 5V row), the other leg into the bottom + rail"),
        Part(4, "cap", "C 100 nF (marked 104)", ["c2", "c4"], label="C 100 nF: c2, c4",
             callout=(3.9, under + 0.9), tag="left,none", note="ceramic, either way round"),
        Part(4, "upright", "R4 100k, standing on end", ["a4", "+4"], label="R4 100k",
             callout=(6.2, under), tag="down", note="the GPIO 1 row to the bottom + rail"),
        Part(4, "upright", "R5 100k, standing on end", ["b4", "b2"], label="R5 100k",
             callout=(8.7, under + 0.9), tag="right,right",
             note="the GPIO 1 row to the GND row (it stands over row 3)"),
        Part(5, "resistor", "R7 100 Ω, data", ["b7", "b14"], label="R7 100 Ω",
             tag="down,up", note="GPIO 4 → data"),
        Part(5, "resistor", "R6 100 Ω, clock", ["a8", "a16"], label="R6 100 Ω",
             tag="down,down", lean="below", note="GPIO 5 → clock"),
        Part(6, "jumper", "GPIO 2 → Q2 gate row", ["c5", "c19"], "orange", lift=0.05,
             tag="right,left", note="orange: the ring-on line"),
        Part(7, "to92", "Q2 2N7000, flat face toward column a", ["d18", "d19", "d20"],
             label="Q2 2N7000", pins=["S", "G", "D"], callout=(17.5, 10.68), anchor="end",
             leader=False, tag="down", note="read with the flat face toward you: S, G, D"),
        Part(7, "upright", "R3 100k, standing on end", ["b19", "b18"], label="R3 100k",
             callout=(17.55, 12.68), anchor="end", leader=False, tag="right,up",
             note="Q2 gate row to Q2 source row"),
        Part(7, "jumper", "Q2 source row → bottom − rail", ["a18", "-19"], "black", lift=0.3,
             tag="down", note="black"),
        Part(8, "jumper", "Q2 drain → Q1 gate, across the channel", ["e20", "f20"], "purple",
             lift=0.45, tag="right,left", note="purple, short"),
        Part(9, "fet", "Q1, AO3401 on its adapter", ["g20", "g21", "g22"], label="Q1 A19T",
             pins=["G", "S", "D"], tag="up", note="G at row 20: the other way round from Q3"),
        Part(9, "upright", "R1 100k, standing on end", ["j20", "j21"], label="R1 100k",
             callout=(19.45, 2.68), anchor="end", leader=False, tag="up",
             note="Q1 gate row to Q1 source row"),
        Part(10, "jumper", "+ bus → Q1 source, across the channel", ["+21", "f21"], "red",
             lift=0.55, tag="right", note="red, ~6 cm: bottom + rail to Q1's source row"),
        Part(11, "ptc", "F1, 0.5 A resettable fuse", ["i22", "i24"], label="F1", tag="left,right",
             lean="up", badge_at=(23.0, 3.62), note="legs in rows 22 and 24"),
        Part(12, "fet", "Q3, AO3401 on its adapter", ["c26", "c27", "c28"], label="Q3 A19T",
             pins=["D", "S", "G"], tag="down", note="as in 1b: D at the left"),
        Part(12, "jumper", "Q3 source (+ bus) → bottom + rail", ["a27", "+27"], "red", lift=-0.3,
             tag="down", note="red"),
        Part(12, "jumper", "Q3 gate → bottom − rail", ["a28", "-28"], "black", lift=0.3,
             tag="down", note="black"),
        Part(13, "fuse", "F2, 3 A pico", ["c32", "c37"], label="F2", tag="down,down",
             note="either way round"),
        Part(13, "fuse", "F3, 3 A pico", ["d32", "d36"], label="F3", tag="left,right",
             note="either way round; its far end is NOT in F2's row"),
        Part(14, "button", "button, 6×6 tactile", ["f11", "i11", "f13", "i13"],
             label="button", pins=["", "", "", ""], callout=(12.0, gap),
             tag="left,left,right,right",
             note="the short (0.2 in) sides along the rows; meter it first (stage2.md)"),
        Part(14, "jumper", "GPIO 9 → button", ["j7", "j11"], "white", lift=0.3, tag="up,up",
             note="white"),
        Part(14, "jumper", "button → top − rail", ["j13", "T-13"], "black", lift=0.3, tag="right",
             note="black"),
        Part(15, "lead", "toggle lead 1 (switch OFF)", ["e32"], "grey", origin=(30.6, ly),
             tag="right", note="either lead"),
        Part(15, "lead", "toggle lead 2", ["e26"], "grey", origin=(27.6, ly), tag="right",
             note="the other lead"),
        Part(16, "lead", "holder B red (+)", ["e36"], "red", origin=(35.4, ly), tag="left",
             note="cell OUT of the holder"),
        Part(16, "lead", "holder B black (−)", ["T-35"], "black", origin=(34.4, ly)),
        Part(16, "lead", "holder A red (+)", ["e37"], "red", origin=(38.8, ly), tag="right",
             note="cell OUT of the holder"),
        Part(16, "lead", "holder A black (−)", ["T-39"], "black", origin=(39.8, ly)),
        Part(17, "lead", "tail pin 3, data", ["e14"], "green", origin=(14.2, ly), tag="right",
             note="JST tail, hidden-contact half; colors: your stage 0 B map"),
        Part(17, "lead", "tail pin 2, clock", ["e16"], "yellow", origin=(15.6, ly), tag="right",
             note="ring NOT plugged in yet"),
        Part(17, "lead", "tail pin 4, ground", ["T-17"], "black", origin=(17.0, ly)),
        Part(17, "lead", "tail pin 1, +", ["j24"], "red", origin=(20.0, ly), tag="right",
             note="F1's output: live only while the ring is on"),
    ]
    boxes = [
        (13.3, ly - 2.3, 7.4, 2.3, "box tail (JST SM 4-pin)", "ring plugs in after\nthe meter checks", 17),
        (26.6, ly - 2.3, 5.0, 2.3, "ON/OFF toggle", "OFF", 15),
        (33.6, ly - 2.3, 3.0, 2.3, "holder B", "+ / −", 16),
        (38.0, ly - 2.3, 3.0, 2.3, "holder A", "+ / −", 16),
    ]
    lines = [
        ("Start from an EMPTY board: only the s3mini stays (d1-d9). Red circles: holes you use. "
         "Badges: steps in stage2.md.", ""),
        ("Bottom + rail = the + bus (after Q3). Both − rails = ground, joined at row 29. Top + rail "
         "and row 3 (3V3): EMPTY.", "warn"),
        ("Standing parts (D1, R1, R3, R4, R5): body over the first hole, the top lead bent over "
         "into the second.", ""),
    ]
    notes = [
        "! Firmware first: the cells go in only once the firmware drives GPIO 2 (the ring cutoff); "
        "today's would feed the ring through DI and CI.",
        "! Switch OFF before you plug, unplug, reset or flash. The ring plugs into the tail only "
        "after the meter checks (stage2.md).",
        "Power: cells → F2, F3 → toggle → Q3 → + bus (bottom + rail) → D1 → s3mini 5V, and → Q1 "
        "(GPIO 2 via Q2) → F1 → tail pin 1 → ring.",
        "Cell sense: + bus → R4 → GPIO 1 (row 4) → R5 → GND (row 2), C across R5. Button: GPIO 9 "
        "(h7) → white → button → ground.",
    ]
    page(
        "p006 phase 2 on the breadboard: the whole circuit, the s3mini on the cells (USB optional)",
        lines, parts, {"d1", "d2", "d4", "d5", "d7", "d8", "h7"}, boxes, notes,
        "p006-2-breadboard.svg", below=20.2,
    )


if __name__ == "__main__":
    stage_1b()
    stage_2()
