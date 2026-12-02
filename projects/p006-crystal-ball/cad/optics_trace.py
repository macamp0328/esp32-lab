"""p006 optics: a Monte Carlo ray trace of the ring, the pot and the orb (stdlib only).

How much of the ring's light reaches the visible orb, and how evenly, for the options in
../optics.md. Run: python3 optics_trace.py [rays]   (100 000 rays: ~15 s)

Model (z = 0 on the pot floor, sizes from p006_parts.scad and the idea note):
- Pot: cylinder r 41 up to the rim at z 83, grey (diffuse reflectance 0.3, assumed).
- Orb: 170 mm sphere resting on the rim (sinks ~10 mm). Glass reflections and chips ignored:
  where a ray's chord ends inside the orb is where it lights the glass first.
- Ring: 20 LEDs at r 12 on the post's seat, 0.9 mm above the board; Lambertian
  (APA102-2020: 120 degrees between half-intensity points). Board black (0.08).
- Post and plug flange: reflectance 0.5 (colour not chosen yet).
- Options: a white liner on the pot wall, a collar around the ring (white or foil), a lens
  (each LED's light squeezed into a cone), a frosted cap (T forward, B back, rest lost).
Output: share of LED light landing on the visible orb (above the rim), and the irradiance in
bands of angle from the top, relative to the visible orb's average (1.00 everywhere = even).
"""

import math
import random
import sys

R_POT, Z_RIM, GREY, WHITE = 41.0, 83.0, 0.3, 0.8
EPS = 1e-6
BANDS = [(0, 30), (30, 60), (60, 90), (90, 120), (120, None)]  # None: down to the rim


def lambert(n):
    """Cosine-weighted direction about the unit normal n."""
    u1, u2 = random.random(), random.random()
    r, ph = math.sqrt(u1), 2 * math.pi * u2
    lx, ly, lz = r * math.cos(ph), r * math.sin(ph), math.sqrt(max(0.0, 1 - u1))
    nx, ny, nz = n
    ax = (0.0, 0.0, 1.0) if abs(nz) < 0.9 else (1.0, 0.0, 0.0)
    t1 = (ax[1] * nz - ax[2] * ny, ax[2] * nx - ax[0] * nz, ax[0] * ny - ax[1] * nx)
    m = math.sqrt(sum(c * c for c in t1))
    t1 = tuple(c / m for c in t1)
    t2 = (ny * t1[2] - nz * t1[1], nz * t1[0] - nx * t1[2], nx * t1[1] - ny * t1[0])
    return tuple(lx * t1[i] + ly * t2[i] + lz * n[i] for i in range(3))


def roots(a, b, c):
    if abs(a) < 1e-12:
        return [] if abs(b) < 1e-12 else [-c / b]
    d = b * b - 4 * a * c
    if d < 0:
        return []
    s = math.sqrt(d)
    return [(-b - s) / (2 * a), (-b + s) / (2 * a)]


class Scene:
    def __init__(
        self,
        ring_z=30.0,
        orb_d=170.0,
        wall=GREY,
        floor=GREY,
        post=0.5,
        liner_top=Z_RIM,
        collar=None,
        cap=None,
    ):
        self.ring_z, self.R = ring_z, orb_d / 2
        self.zc = Z_RIM + math.sqrt(self.R**2 - R_POT**2)
        self.wall, self.floor, self.post, self.liner_top = wall, floor, post, liner_top
        self.collar = collar  # (r0, z0, r1, z1, "white" | "foil", reflectance)
        self.cap = cap  # (z, r, T, B)
        self.theta_rim = math.degrees(math.acos((Z_RIM - self.zc) / self.R))

    def nearest(self, o, d):
        ox, oy, oz = o
        dx, dy, dz = d
        rz = self.ring_z
        best = [math.inf, None]

        def take(t, name):
            if EPS < t < best[0]:
                best[:] = [t, name]

        a, b2, rr = dx * dx + dy * dy, 2 * (ox * dx + oy * dy), ox * ox + oy * oy

        def cyl(r, z0, z1, name):
            for t in roots(a, b2, rr - r * r):
                if z0 <= oz + t * dz <= z1:
                    take(t, name)

        cyl(R_POT, 0, Z_RIM, "wall")
        if dz < 0:  # flat faces, seen from above
            for zp, r0, r1, name in (
                (0.0, 25.0, R_POT, "floor"),
                (2.5, 8.0, 25.0, "post_flat"),  # plug flange
                (rz, 9.65, 14.35, "board"),
                (rz - 0.4, 14.6, 16.2, "post_flat"),  # seat ledge
                (rz - 1.0, 0.0, 9.65, "post_flat"),  # core inside the ring's hole
            ):
                t = (zp - oz) / dz
                if r0 <= math.hypot(ox + t * dx, oy + t * dy) <= r1:
                    take(t, name)
        cyl(8.0, 2.5, rz - 14.2, "post_cyl")  # shaft
        cyl(16.2, rz - 6, rz - 0.4, "post_cyl")  # seat band
        za = rz - 22.2  # 45-degree cone under the seat: r = z - za
        for t in roots(a - dz * dz, b2 - 2 * (oz - za) * dz, rr - (oz - za) ** 2):
            if rz - 14.2 <= oz + t * dz <= rz - 6:
                take(t, "post_cone")
        if self.collar:
            r0, z0, r1, z1, _, _ = self.collar
            k = (r1 - r0) / (z1 - z0)
            e = r0 + k * (oz - z0)
            for t in roots(a - (k * dz) ** 2, b2 - 2 * e * k * dz, rr - e * e):
                if z0 <= oz + t * dz <= z1:
                    take(t, "collar")
        if self.cap and abs(dz) > 1e-12:
            t = (self.cap[0] - oz) / dz
            if math.hypot(ox + t * dx, oy + t * dy) <= self.cap[1]:
                take(t, "cap")
        cz = oz - self.zc  # the orb, from outside
        c = rr + cz * cz - self.R**2
        rts = roots(1.0, 2 * (ox * dx + oy * dy + cz * dz), c)
        if rts and c > 0:
            take(rts[0], "orb")
        return best

    def normal(self, p, name, d):
        x, y, z = p
        r = math.hypot(x, y)
        if name == "wall":
            n = (-x / r, -y / r, 0.0)
        elif name in ("floor", "board", "post_flat", "cap"):
            n = (0.0, 0.0, 1.0)
        elif name == "post_cyl":
            n = (x / r, y / r, 0.0)
        elif name == "post_cone":
            n = (x / (r * math.sqrt(2)), y / (r * math.sqrt(2)), -1 / math.sqrt(2))
        else:  # collar
            r0, z0, r1, z1, _, _ = self.collar
            k = (r1 - r0) / (z1 - z0)
            n = (x, y, -(r0 + k * (z - z0)) * k)
            m = math.sqrt(sum(c * c for c in n))
            n = tuple(c / m for c in n)
        if sum(n[i] * d[i] for i in range(3)) > 0:  # face the incoming ray
            n = tuple(-c for c in n)
        return n

    def trace(self, o, d):
        """Follow one ray; return (point, direction) where it enters the orb, or None."""
        for _ in range(80):
            t, name = self.nearest(o, d)
            if name is None:
                return None
            p = tuple(o[i] + t * d[i] for i in range(3))
            if name == "orb":
                return p, d
            n = self.normal(p, name, d)
            if name == "cap":
                _, _, tf, tb = self.cap
                u = random.random()
                if u >= tf + tb:
                    return None
                o, d = p, lambert(tuple(-c for c in n) if u < tf else n)
                continue
            if name == "collar" and self.collar[4] == "foil":
                if random.random() > self.collar[5]:
                    return None
                k = 2 * sum(d[i] * n[i] for i in range(3))
                o, d = p, tuple(d[i] - k * n[i] for i in range(3))
                continue
            rho = {
                "wall": self.wall if p[2] <= self.liner_top else GREY,
                "floor": self.floor,
                "board": 0.08,
                "collar": self.collar[5] if self.collar else 0.0,
            }.get(name, self.post)
            if random.random() > rho:
                return None
            o, d = p, lambert(n)
        return None

    def landing(self, p, d):
        """Angle from the orb's top where the chord from p along d meets the glass."""
        t = -2 * (p[0] * d[0] + p[1] * d[1] + (p[2] - self.zc) * d[2])
        z = p[2] + t * d[2] - self.zc
        return math.degrees(math.acos(max(-1.0, min(1.0, z / self.R))))


def ring(sc, n):
    for i in range(n):
        a = 2 * math.pi * (i % 20) / 20
        yield (12 * math.cos(a), 12 * math.sin(a), sc.ring_z + 0.9), lambert((0.0, 0.0, 1.0))


def lens(half_deg, lost=0.0):
    """Every LED's light squeezed into a cone, uniform in solid angle; `lost` never leaves."""
    cmin = math.cos(math.radians(half_deg))

    def src(sc, n):
        for i in range(n):
            if random.random() < lost:
                continue
            a = 2 * math.pi * (i % 20) / 20
            cz = 1 - random.random() * (1 - cmin)
            sz, ph = math.sqrt(1 - cz * cz), 2 * math.pi * random.random()
            d = (sz * math.cos(ph), sz * math.sin(ph), cz)
            yield (12 * math.cos(a), 12 * math.sin(a), sc.ring_z + 0.9), d

    return src


def patch(sc, n):
    """Check: a small Lambertian patch on the orb's bottom, inside the glass."""
    for _ in range(n):
        p = (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), sc.zc - sc.R)
        yield ("inside", p), lambert((0.0, 0.0, 1.0))


def run(sc, n, source=ring):
    counts = [0] * len(BANDS)
    for o, d in source(sc, n):
        hit = (o[1], d) if o[0] == "inside" else sc.trace(o, d)
        if not hit:
            continue
        th = sc.landing(*hit)
        for i, (lo, hi) in enumerate(BANDS):
            if lo <= th < (sc.theta_rim if hi is None else hi):
                counts[i] += 1
    caps = [
        math.cos(math.radians(lo)) - math.cos(math.radians(sc.theta_rim if hi is None else hi))
        for lo, hi in BANDS
    ]
    seen = sum(counts)
    mean = seen / sum(caps) if seen else 1.0
    return seen / n, [c / a / mean if seen else 0.0 for c, a in zip(counts, caps, strict=True)]


def main():
    random.seed(1)
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
    liner = {"wall": WHITE, "post": WHITE, "liner_top": 78}  # 5 mm under the rim
    collar45 = (16.4, 29.6, 36.0, 49.2, "white", WHITE)
    rows = [
        ("check: Lambertian patch on the orb's bottom", Scene(), patch),
        ("bare ring, z 30 (today)", Scene(), ring),
        ("bare ring, z 26", Scene(ring_z=26), ring),
        ("bare ring, z 34", Scene(ring_z=34), ring),
        ("bare ring, darker pot (0.2)", Scene(wall=0.2, floor=0.2), ring),
        ("bare ring, lighter pot (0.4)", Scene(wall=0.4, floor=0.4), ring),
        ("lens, +-30 deg, lossless", Scene(), lens(30)),
        ("lens, +-15 deg, lossless", Scene(), lens(15)),
        ("lens, +-30 deg, 40% lost (printed)", Scene(), lens(30, 0.4)),
        ("white collar 45 deg, r 16 -> 36", Scene(collar=collar45), ring),
        ("foil collar 45 deg, r 16 -> 36", Scene(collar=collar45[:4] + ("foil", 0.85)), ring),
        ("white liner to z 78 (paper)", Scene(**liner), ring),
        ("white liner to z 78, 0.9 (two sheets)", Scene(**liner | {"wall": 0.9}), ring),
        ("white liner to z 78, 0.7 (thin white PLA)", Scene(**liner | {"wall": 0.7}), ring),
        ("white liner to z 50 only", Scene(**liner | {"liner_top": 50}), ring),
        ("white liner + white collar 45", Scene(**liner, collar=collar45), ring),
        ("thin cap (T .85, B .12), grey pot", Scene(cap=(34.5, 17.6, 0.85, 0.12)), ring),
        ("liner + thin cap (T .85, B .12)", Scene(**liner, cap=(34.5, 17.6, 0.85, 0.12)), ring),
        ("liner + thick cap (T .65, B .30)", Scene(**liner, cap=(34.5, 17.6, 0.65, 0.30)), ring),
        ("orb 152 mm (6 in), bare", Scene(orb_d=152), ring),
        ("orb 190 mm (7.5 in), bare", Scene(orb_d=190), ring),
    ]
    head = " ".join(f"{lo}-{hi if hi else 'rim'}" for lo, hi in BANDS)
    print(f"{'option':44s} {'on orb':>6s}   irradiance by band from the top: {head}")
    for name, sc, src in rows:
        share, rel = run(sc, n, src)
        print(f"{name:44s} {share:6.0%}   " + " ".join(f"{x:5.2f}" for x in rel))


if __name__ == "__main__":
    main()
