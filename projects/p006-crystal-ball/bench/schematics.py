# /// script
# requires-python = ">=3.11"
# dependencies = ["schemdraw==0.19"]
# ///
"""p006 bench schematics, drawn with schemdraw: phase 1b now, the whole phase 2 circuit next.

Run: uv run projects/p006-crystal-ball/bench/schematics.py   (writes the SVGs beside this file)
Names (F1-F3, Q1-Q3, R1-R7, D1) follow the README's "Phase 2 plan" wiring checklist.
"""

from pathlib import Path

import schemdraw
import schemdraw.elements as elm

HERE = Path(__file__).parent
RED, BLACK, GREEN, YELLOW, GREY, BLUE = (
    "#c62828",
    "#212121",
    "#2e7d32",
    "#b8860b",
    "#757575",
    "#1565c0",
)
GND_Y = 0.0


def wire(d, a, b, color=BLACK):
    """An L-shaped wire from a to b: horizontal first, then vertical."""
    d += elm.Line().at(a).to((b[0], a[1])).color(color)
    d += elm.Line().at((b[0], a[1])).to(b).color(color)


def ground_drop(d, p, color=BLACK):
    d += elm.Line().at(p).to((p[0], GND_Y)).color(color)
    d += elm.Dot().at((p[0], GND_Y))


def cells_switch_q3(d):
    """Cells, F2/F3, the switch and Q3. Returns the + bus point (Q3 source)."""
    top = 6.0
    for x, name, fuse in ((0.0, "cell A", "F2"), (3.0, "cell B", "F3")):
        d += elm.Dot().at((x, GND_Y))
        d += (
            elm.Battery()
            .at((x, GND_Y))
            .up(2.4)
            .reverse()
            .label(f"{name}\n18650\nprotected", loc="bottom", ofst=0.3)
        )
        d += elm.Label().at((x + 0.35, 2.15)).label("+", fontsize=14, color=RED)
        d += elm.Fuse().up(2.4).label(f"{fuse}\n3 A pico", loc="bottom", ofst=0.3).color(RED)
        d += elm.Line().up(top - 4.8).color(RED)
    d += elm.Line().at((0.0, top)).to((3.0, top)).color(RED)
    d += elm.Dot().at((3.0, top))
    d += (
        sw := elm.Switch()
        .at((3.0, top))
        .right(3.0)
        .label("ON/OFF toggle", loc="top")
        .color(RED)
    )
    d += elm.Line().at(sw.end).right(0.6).color(RED)
    d += (q3 := elm.PFet().down().anchor("drain").at(d.here).color(RED))
    d += elm.Label().at((q3.gate[0] - 1.0, q3.gate[1] - 0.3)).label(
        "Q3 AO3401\nreverse guard", fontsize=10, halign="right"
    )
    d += elm.Label().at((q3.drain[0] - 0.1, q3.drain[1] + 0.35)).label("D", fontsize=9)
    d += elm.Label().at((q3.source[0] - 0.25, q3.source[1] - 0.35)).label("S", fontsize=9)
    d += elm.Label().at((q3.gate[0] + 0.3, q3.gate[1] - 0.3)).label("G", fontsize=9)
    ground_drop(d, q3.gate)
    return q3.source


def ring(d, x, y_top):
    """The LuMini ring as a box with its four pads on the left. Returns pad points."""
    d += (
        r := elm.Ic(
            pins=[
                # schemdraw lists a side's pins bottom to top
                elm.IcPin(name="G", side="left", anchorname="g"),
                elm.IcPin(name="DI", side="left", anchorname="di"),
                elm.IcPin(name="CI", side="left", anchorname="ci"),
                elm.IcPin(name="5V", side="left", anchorname="v5"),
            ],
            size=(4.0, 5.2),
            pinspacing=1.4,
            leadlen=0.6,
        )
        .anchor("v5")
        .at((x, y_top))
        .label("LuMini ring\n20 × APA102\nCO, DO bare", loc="center", fontsize=10, ofst=(0.5, 0))
    )
    return r


def s3mini(d, x, y):
    """The s3mini as a box with the pins used on the bench on its right."""
    d += (
        s := elm.Ic(
            pins=[
                elm.IcPin(name="GND", side="right", anchorname="gnd"),
                elm.IcPin(name="GPIO 4", side="right", anchorname="g4"),
                elm.IcPin(name="GPIO 5", side="right", anchorname="g5"),
            ],
            size=(5.0, 3.8),
            pinspacing=1.4,
            leadlen=0.6,
        )
        .anchor("g5")
        .at((x, y))
        .label("s3mini 720c\non laptop USB\n\nits 3V3 and 5V\npins: nothing", loc="center", fontsize=10, ofst=(-0.9, 0))
    )
    return s


def phase1b():
    out = HERE / "p006-1b-schematic.svg"
    with schemdraw.Drawing(file=str(out), show=False) as d:
        d.config(fontsize=12, unit=2.4)
        d += elm.Label().at((-1.0, 9.0)).label(
            "p006 phase 1b: two cells feed the ring only; the s3mini stays on laptop USB",
            fontsize=15,
            halign="left",
        )
        d += elm.Label().at((-1.0, 8.2)).label(
            "Grounds joined. Switch OFF before you plug, unplug, reset or flash anything.",
            fontsize=12,
            halign="left",
            color=RED,
        )
        bus = cells_switch_q3(d)
        d += elm.Dot().at(bus)
        d += elm.Label().at((bus[0] + 0.35, bus[1] - 0.5)).label(
            "+ bus", color=RED, fontsize=11, halign="left"
        )
        d += (f1 := elm.Fuse().at(bus).right(2.4).label("F1  PTC 0.5 A").color(RED))
        d += elm.Dot().at(f1.end)
        d += (
            mlink := elm.Line()
            .at(f1.end)
            .right(2.6)
            .label("meter link\n(mA in series)", loc="top", fontsize=10)
            .color(RED)
        )
        s = s3mini(d, bus[0] + 6.4, 3.9)
        r = ring(d, s.g5[0] + 4.4, mlink.end[1])
        d += elm.Line().at(mlink.end).to(r.v5).color(RED)
        d += (r6 := elm.Resistor().at(s.g5).right(2.4).label("R6 100 Ω", fontsize=11).color(YELLOW))
        bend6 = r.ci[0] - 0.9
        d += elm.Line().at(r6.end).to((bend6, r6.end[1])).color(YELLOW)
        d += elm.Line().at((bend6, r6.end[1])).to((bend6, r.ci[1])).color(YELLOW)
        d += elm.Line().at((bend6, r.ci[1])).to(r.ci).color(YELLOW)
        d += (
            r7 := elm.Resistor()
            .at(s.g4)
            .right(2.4)
            .label("R7 100 Ω", loc="bottom", fontsize=11)
            .color(GREEN)
        )
        bend7 = r.di[0] - 0.45
        d += elm.Line().at(r7.end).to((bend7, r7.end[1])).color(GREEN)
        d += elm.Line().at((bend7, r7.end[1])).to((bend7, r.di[1])).color(GREEN)
        d += elm.Line().at((bend7, r.di[1])).to(r.di).color(GREEN)
        d += elm.Label().at((r6.end[0] + 0.1, r6.end[1] + 0.35)).label(
            "clock", fontsize=10, color=YELLOW, halign="left"
        )
        d += elm.Label().at((r7.end[0] + 0.1, r7.end[1] - 0.35)).label(
            "data", fontsize=10, color=GREEN, halign="left"
        )
        d += elm.Line().at(s.gnd).right(0.8)
        ground_drop(d, (s.gnd[0] + 0.8, s.gnd[1]))
        d += elm.Line().at(r.g).left(0.3)
        ground_drop(d, (r.g[0] - 0.3, r.g[1]))
        d += elm.Line().at((0.0, GND_Y)).to((r.g[0] - 0.3, GND_Y)).color(BLACK)
        d += elm.Ground().at((1.5, GND_Y))
        d += elm.Label().at((r.g[0] - 0.3, GND_Y - 0.55)).label(
            "ground: cells −, Q3 gate, s3mini GND, ring G", fontsize=10, halign="right"
        )
    print("wrote", out.relative_to(HERE.parents[2]))


def net(d, p, name, side="left", color=BLACK):
    """A short stub from p ending in a net name: points with the same name are connected."""
    dx = -0.6 if side == "left" else 0.6
    d += elm.Line().at(p).to((p[0] + dx, p[1])).color(color)
    d += elm.Label().at((p[0] + dx + (-0.1 if side == "left" else 0.1), p[1])).label(
        name, fontsize=10, halign="right" if side == "left" else "left", color=color
    )


def phase2():
    out = HERE / "p006-2-schematic.svg"
    with schemdraw.Drawing(file=str(out), show=False) as d:
        d.config(fontsize=12, unit=2.4)
        d += elm.Label().at((-1.0, 9.6)).label(
            "p006 phase 2: the whole circuit; the s3mini runs on the cells (USB optional, D1 "
            "keeps it off the cells)",
            fontsize=15,
            halign="left",
        )
        d += elm.Label().at((-1.0, 8.8)).label(
            "Same names (F1-F3, Q1-Q3, R1-R7, D1) as the README wiring checklist. "
            "A ground symbol anywhere is the one ground.",
            fontsize=12,
            halign="left",
            color=RED,
        )
        bus = cells_switch_q3(d)
        d += elm.Ground().at((1.5, GND_Y))
        d += elm.Line().at((0.0, GND_Y)).to((3.0, GND_Y))
        y = bus[1]
        x_d1, x_div, x_r1, x_q1 = bus[0] + 1.2, bus[0] + 3.6, bus[0] + 6.6, bus[0] + 7.6
        d += elm.Line().at(bus).to((x_q1, y)).color(RED)
        for x in (x_d1, x_div, x_r1):
            d += elm.Dot().at((x, y))
        d += elm.Label().at((bus[0] + 0.25, y + 0.45)).label("+ bus", color=RED, fontsize=11,
                                                              halign="left")
        # D1: the + bus feeds the s3mini's 5V pin; USB's 5 V never reaches the cells
        d += elm.Diode().at((x_d1, y)).down(2.4).label("D1\n1N5817", loc="bottom", ofst=0.2).color(RED)
        d += elm.Label().at((x_d1, y - 2.75)).label("s3mini 5V", fontsize=10, color=RED)
        # cell sense: R4 / R5 halve the cell voltage for GPIO 1; C steadies it
        d += (r4 := elm.Resistor().at((x_div, y)).down(2.4).label("R4\n100k", loc="bottom",
                                                                      ofst=0.2))
        d += elm.Dot().at(r4.end)
        d += (r5 := elm.Resistor().at(r4.end).down(2.4).label("R5\n100k", loc="bottom", ofst=0.2))
        d += elm.Ground().at(r5.end)
        d += elm.Line().at(r4.end).right(1.2)
        d += (c1 := elm.Capacitor().down(2.4).label("C\n100 nF", loc="bottom", ofst=0.2))
        d += elm.Line().at(c1.end).to(r5.end)
        net(d, r4.end, "GPIO 1", "left")
        # ring cutoff: GPIO 2 high → Q2 on → Q1's gate low → Q1 on → ring powered
        d += (q1 := elm.PFet().up().reverse().anchor("source").at((x_q1, y)).color(RED))
        d += elm.Label().at((q1.gate[0], y + 0.75)).label("Q1 AO3401\nring cutoff", fontsize=10)
        g1 = (q1.gate[0], y - 2.4)
        d += elm.Line().at(q1.gate).to(g1)
        d += elm.Dot().at(g1)
        d += (r1 := elm.Resistor().at((x_r1, y)).down(2.4).label("R1 100k", loc="bottom",
                                                                   ofst=0.2))
        d += elm.Line().at(r1.end).to(g1)
        d += elm.Line().at(g1).down(0.6)
        d += (q2 := elm.NFet().right().anchor("drain").at((g1[0], g1[1] - 0.6)))
        d += elm.Label().at((q2.source[0] - 0.3, q2.source[1] + 0.75)).label(
            "Q2\n2N7000", fontsize=10, halign="right")
        d += elm.Ground().at(q2.source)
        g2 = (q2.gate[0] + 0.9, q2.gate[1])
        d += elm.Line().at(q2.gate).to(g2)
        d += elm.Dot().at(g2)
        d += (r3 := elm.Resistor().at(g2).down(2.0).label("R3\n100k", loc="bottom", ofst=0.2))
        d += elm.Ground().at(r3.end)
        # the s3mini: GPIO 2 straight to Q2; data through R6 / R7 to the tail
        d += (s := elm.Ic(
            pins=[
                elm.IcPin(name="GPIO 2", side="left", anchorname="g2"),
                elm.IcPin(name="GPIO 1", side="left", anchorname="g1"),
                elm.IcPin(name="5V", side="left", anchorname="v5"),
                elm.IcPin(name="GND", side="bottom", anchorname="gnd"),
                elm.IcPin(name="GPIO 9", side="right", anchorname="g9"),
                elm.IcPin(name="GPIO 4", side="right", anchorname="g4"),
                elm.IcPin(name="GPIO 5", side="right", anchorname="g5"),
            ],
            size=(4.4, 3.6),
            pinspacing=1.1,
            leadlen=0.6,
        ).right().anchor("g2").at((g2[0] + 1.6, g2[1])).label(
            "s3mini 720c", loc="top", fontsize=11))
        d += elm.Line().at(s.g2).to(g2)
        net(d, s.g1, "GPIO 1", "left")
        net(d, s.v5, "s3mini 5V", "left", color=RED)
        d += elm.Ground().at(s.gnd)
        d += elm.Line().at(s.g9).right(0.6)
        d += (sw := elm.Button().down(1.6).label("button", loc="bottom", ofst=0.2))
        d += elm.Ground().at(sw.end)
        # Q1 → F1 → the box tail (J1) → the ring
        d += (f1 := elm.Fuse().at(q1.drain).right(2.4).label("F1  PTC 0.5 A").color(RED))
        x_j1 = s.g5[0] + 3.6
        d += (j1 := elm.Ic(
            pins=[
                elm.IcPin(name="4", side="left", anchorname="l4"),
                elm.IcPin(name="3", side="left", anchorname="l3"),
                elm.IcPin(name="2", side="left", anchorname="l2"),
                elm.IcPin(name="1", side="left", anchorname="l1"),
                elm.IcPin(name="4", side="right", anchorname="r4"),
                elm.IcPin(name="3", side="right", anchorname="r3"),
                elm.IcPin(name="2", side="right", anchorname="r2"),
                elm.IcPin(name="1", side="right", anchorname="r1"),
            ],
            size=(1.4, 5.2),
            pinspacing=1.4,
            leadlen=0.5,
        ).right().anchor("l1").at((x_j1, y)).label("J1  JST SM", loc="top", fontsize=10))
        d += elm.Line().at(f1.end).to(j1.l1).color(RED)
        d += elm.Label().at((f1.end[0] + 0.3, y + 0.4)).label(
            "box tail pin 1", fontsize=9, halign="left", color=RED)
        r = ring(d, j1.r1[0] + 2.2, y)
        d += elm.Line().at(j1.r1).to(r.v5).color(RED)
        d += elm.Line().at(j1.r2).to(r.ci).color(YELLOW)
        d += elm.Line().at(j1.r3).to(r.di).color(GREEN)
        d += elm.Line().at(j1.r4).to(r.g)
        d += elm.Line().at(j1.l4).left(0.5)
        d += elm.Ground().at((j1.l4[0] - 0.5, j1.l4[1]))
        d += elm.Label().at((j1.r1[0] + 1.1, j1.l4[1] - 1.3)).label(
            "box tail | ring lead: plug and\nunplug only with the switch OFF", fontsize=9)
        x6 = j1.l2[0] - 1.0
        x7 = j1.l3[0] - 0.5
        d += (r6 := elm.Resistor().at(s.g5).right(2.2).label("R6 100 Ω", fontsize=10)
              .color(YELLOW))
        d += elm.Line().at(r6.end).to((x6, r6.end[1])).color(YELLOW)
        d += elm.Line().at((x6, r6.end[1])).to((x6, j1.l2[1])).color(YELLOW)
        d += elm.Line().at((x6, j1.l2[1])).to(j1.l2).color(YELLOW)
        d += (r7 := elm.Resistor().at(s.g4).right(2.2).label("R7 100 Ω", loc="bottom",
                                                             fontsize=10).color(GREEN))
        d += elm.Line().at(r7.end).to((x7, r7.end[1])).color(GREEN)
        d += elm.Line().at((x7, r7.end[1])).to((x7, j1.l3[1])).color(GREEN)
        d += elm.Line().at((x7, j1.l3[1])).to(j1.l3).color(GREEN)
        d += elm.Label().at((s.gnd[0] - 1.0, s.gnd[1] - 3.0)).label(
            "GPIO 1, 2, 9: BOARD_CELL_SENSE_PIN, BOARD_LOAD_EN_PIN, BOARD_BUTTON_PIN", fontsize=9, halign="left", color=GREY)
    print("wrote", out.relative_to(HERE.parents[2]))


if __name__ == "__main__":
    phase1b()
    phase2()
