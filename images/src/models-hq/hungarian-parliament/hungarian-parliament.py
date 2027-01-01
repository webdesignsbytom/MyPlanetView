# The Hungarian Parliament (Országház) in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen
# across the Danube, drawn big along the river: the long Gothic Revival river front of white limestone, every bay between
# stepped buttresses, every window a real recess with its pointed arch, mullions, tracery, hood mould and sill, the kings on
# corbels under canopies on the buttresses, a pierced parapet with a crocketed pinnacle on every buttress; the central
# block with the open arcade of the river entrance, its niches with statues, three great windows and the crocketed gable
# with its rose, between the twin towers over the entrance with their octagonal belfries and coursed, crocketed spires;
# the two chamber halls on the front, each with its four slender corner towers and their spires; the end pavilions under
# their steep hipped roofs with corner turrets; the wings round the courtyards behind. The great sixteen-sided dome on
# its square base: the drum's tall traceried windows between buttresses with pinnacles, the ribbed, crocketed neo-Gothic
# dome in coursed tiles with two tiers of lucarnes, the open lantern and the coursed spire. Steep roofs of dark red tiles
# laid in courses with bands of grey and ochre, stone dormers, lead cresting on the ridges. Kossuth Square at the back,
# its lawns, paths, trees and the grand stair; on the river side the forecourt's lawns, the line of the yellow tram, the
# promenade with its trees and lamps, the granite quay wall with steps down to the Danube, deep green-grey and matte.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P hungarian-parliament.py -- hungarian-parliament-1024.png 1024 hungarian-parliament.blend [samples]
import itertools, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq
from parts import *
from scenery import *

setup(base=False)
OY = 48.0                                         # the plan's y at the tile's middle: the building drawn centred, the river in front
PL = Plan(0.0097, origin=(0.0, OY))
S = PL.S
UID = itertools.count()
LAND = 3.4                                        # the embankment and the square stand this high over the Danube
YW, YQ = -28.3, -29.0                             # the Danube's edge, the quay wall's face
TRAM0, TRAM1 = -19.6, -12.2                       # the tram line's bed
DR = 0.9                                          # how deep the windows sit behind the wall's face
rng = random.Random(1904)


def nm(prefix):
    return f'{prefix}{next(UID)}'


# ------------------------------------------------------------------ materials
WALL = cavity(ashlar('hpAshlar', '#efe8d8', '#d2c8b3', '#e6dece', 1.5, 0.62, S), 0.02, 0.42)
TRIM = cavity(material('hpTrim', '#f6f1e5', 0.62, vary='#ebe4d4', vary_scale=1.0 / S, bump=0.15, bump_scale=1.0 / (0.12 * S)), 0.02, 0.48)
GLASS = material('hpGlass', '#34414e', 0.35, vary='#3e4c5a', vary_scale=1.0 / (1.5 * S))
DARK = material('hpDark', '#45403a', 0.9)
DOOR = material('hpDoor', '#5b3d26', 0.7, vary='#4b3120', vary_scale=1.0 / (0.3 * S))
TILE = cavity(ashlar('hpTile', '#73301f', '#4c1f15', '#682b1d', 0.8, 0.5, S), 0.02, 0.6)
TILEB = cavity(ashlar('hpTileB', '#55504c', '#3c3835', '#4d4845', 0.8, 0.5, S), 0.02, 0.6)
TILEC = cavity(ashlar('hpTileC', '#9a7c50', '#6e5836', '#8b7047', 0.8, 0.5, S), 0.02, 0.6)
DOMET = cavity(ashlar('hpDomeTile', '#7d3424', '#552318', '#70301f', 0.8, 0.5, S), 0.02, 0.6)
CREST = material('hpCrest', '#4b5056', 0.45, metallic=0.5)
GILT = material('hpGilt', '#caa24c', 0.35, metallic=0.7)
QUAY = cavity(ashlar('hpQuay', '#a39c90', '#7b756c', '#968f83', 2.2, 0.9, S), 0.02, 0.5)
KERB = material('hpKerb', '#bcb6ab', 0.7, vary='#b0a99d', vary_scale=1.0 / S)
RAIL = material('hpRail', '#8d9195', 0.35, metallic=0.8)
IRON = material('hpIron', '#2f3933', 0.5, metallic=0.4)
LAMPG = material('hpLampGlass', '#f4e8c8', 0.4, emission=('#ffe8b0', 0.5))
TRAM = material('hpTram', '#f2c230', 0.4)
TRAMROOF = material('hpTramRoof', '#c8cacb', 0.5)
TRAMDARK = material('hpTramDark', '#34373b', 0.6)
TRAMGLASS = material('hpTramGlass', '#3d4a55', 0.3)
STATUE = cavity(material('hpStatue', '#d9d0bd', 0.7, vary='#cbc1ad', vary_scale=1.0 / (0.3 * S)), 0.02, 0.5)
DANUBE = material('hpDanube', '#465950', 0.66, vary='#4f6259', vary_scale=1.0 / (45.0 * S), bump=0.04, bump_scale=1.0 / (2.5 * S))
FLAGS = ashlar('hpFlags', '#d2cbbc', '#b3aa99', '#c8c0b0', 1.2, 0.9, S)
PROM = ashlar('hpProm', '#c2b9a8', '#a09786', '#b7ae9d', 1.6, 1.0, S)
SETTS = ashlar('hpSetts', '#8f8a84', '#6b6762', '#85807a', 0.5, 0.35, S)
BOATW = cavity(material('hpBoatWhite', '#eeeeea', 0.45), 0.02, 0.4)
HULLD = material('hpHullDark', '#2f3a44', 0.55)
BARGE = material('hpBarge', '#3a434b', 0.6)
HATCH = material('hpHatch', '#5f6e58', 0.6)
DECK = material('hpDeck', '#8a7a64', 0.75)
WAKE = material('hpWake', '#58695f', 0.8)
WAKE2 = material('hpWake2', '#647569', 0.85)
LAWN = material('hpLawn', '#5e993b', 0.85, vary='#558f37', vary_scale=1.0 / (6.0 * S), bump=0.12, bump_scale=420)
ROLES = {'wall': WALL, 'trim': TRIM, 'glass': GLASS, 'dark': DARK, 'door': DOOR, 'tile': TILE, 'tileB': TILEB, 'tileC': TILEC, 'dome': DOMET,
         'crest': CREST, 'gilt': GILT, 'quay': QUAY, 'kerb': KERB, 'rail': RAIL, 'iron': IRON, 'lamp': LAMPG, 'tram': TRAM,
         'tramRoof': TRAMROOF, 'tramDark': TRAMDARK, 'tramGlass': TRAMGLASS, 'boatw': BOATW, 'hulld': HULLD, 'barge': BARGE,
         'hatch': HATCH, 'deck': DECK, 'wake': WAKE, 'wake2': WAKE2}


# ------------------------------------------------------------------ the ground: the Danube, the quay, the tram line, lawns and paving
def mirrored(rects):
    return rects + [(-x1, y0, -x0, y1) for x0, y0, x1, y1 in rects]


LAWNS = mirrored([(25.5, -8.6, 57.5, -2.6), (100.5, -8.6, 115.0, -2.6),                       # the forecourt's lawns on the river side
                  (17.5, 106.0, 79.5, 150.0), (84.5, 106.0, 300.0, 150.0), (17.5, 155.0, 79.5, 300.0), (84.5, 155.0, 300.0, 300.0), (5.5, 134.0, 17.5, 300.0),
                  (139.0, 2.0, 300.0, 102.0)])                                                   # Kossuth Square's, and beside the ends


def in_rect(xm, ym, r, m=0.0):
    x0, y0, x1, y1 = r
    return x0 - m <= xm <= x1 + m and y0 - m <= ym <= y1 + m


def ground_h(x, y):
    return 0.0 if y / S + OY < YW else LAND * S


def ground_pick(z, nzv, x, y):
    xm, ym = x / S, y / S + OY
    if nzv < 0.6:
        return 1
    if ym < YW:
        return 0
    if TRAM0 <= ym <= TRAM1:
        return 4
    if ym < TRAM0:
        return 5
    if any(in_rect(xm, ym, r) for r in LAWNS):
        return 3
    return 2


ground_tile(ground_h, [DANUBE, QUAY, FLAGS, LAWN, SETTS, PROM], ground_pick, rings=420, segs=1200)
CB = set(bpy.data.objects)                         # everything after this stands on the embankment, raised LAND at the end
K = Kit(PL)
FIN = []                                           # gilt knobs
STAT = []                                          # statues: (x, y, z, h, facing)


# ------------------------------------------------------------------ shapes on a wall, as (u along it, z up)
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def rise_of(w, shape):
    if shape == 'rect':
        return 0.0
    return 0.5 * w if shape == 'round' else 0.7071 * w


def arc(w, shape, n=5):
    """An arch's curve as (u, z) from its left springing (-w/2, 0) up and over to its right (w/2, 0): round, or pointed
    (two arcs of 0.75 w)."""
    if shape == 'rect':
        return [(-w / 2, 0.0), (w / 2, 0.0)]
    r = 0.5 * w if shape == 'round' else 0.75 * w
    c = -w / 2 + r
    top = math.acos(max(-1.0, min(1.0, -c / r)))
    left = [(c + r * math.cos(a), r * math.sin(a)) for a in (math.pi + (top - math.pi) * i / n for i in range(n + 1))]
    return left + [(-u, z) for u, z in reversed(left[:-1])]


def outline(w, h, shape):
    """An opening's outline from its left foot up, over and down to its right foot."""
    if shape == 'rect':
        return [(-w / 2, 0.0), (-w / 2, h), (w / 2, h), (w / 2, 0.0)]
    hs = h - rise_of(w, shape)
    return [(-w / 2, 0.0)] + [(u, hs + v) for u, v in arc(w, shape)] + [(w / 2, 0.0)]


def ring_band(wo, ho, wi, hi, shape):
    """The band between two openings' outlines on one foot line: up one side, over and down the other."""
    return outline(wo, ho, shape) + list(reversed(outline(wi, hi, shape)))


def arch_band(wo, wi, shape, leg):
    """An arch's band between two curves springing from one line (z 0), its legs `leg` long below it."""
    return [(-wo / 2, -leg)] + arc(wo, shape) + [(wo / 2, -leg), (wi / 2, -leg)] + list(reversed(arc(wi, shape))) + [(-wi / 2, -leg)]


def half_ring(ro, ri, up, n=8):
    s = 1.0 if up else -1.0
    return ([(ro * math.cos(math.pi * k / n), s * ro * math.sin(math.pi * k / n)) for k in range(n + 1)]
            + [(ri * math.cos(math.pi * k / n), s * ri * math.sin(math.pi * k / n)) for k in range(n, -1, -1)])


def shift(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


class Wall:
    """A wall's line from (x0, y0) to (x1, y1), its outward normal to the right of that line; u runs along it from (x0, y0),
    d out from it."""

    def __init__(self, x0, y0, x1, y1):
        self.L = math.hypot(x1 - x0, y1 - y0)
        self.x0, self.y0 = x0, y0
        self.ux, self.uy = (x1 - x0) / self.L, (y1 - y0) / self.L
        self.nx, self.ny = self.uy, -self.ux

    def pt(self, u, d=0.0):
        return (self.x0 + self.ux * u + self.nx * d, self.y0 + self.uy * u + self.ny * d)

    def rel(self, role, d0, d1, pts):
        K.relief(role, self.x0, self.y0, self.nx, self.ny, d0, d1, pts)

    def side(self, role, u, w, prof):
        x, y = self.pt(u)
        K.side_prism(role, x, y, self.nx, self.ny, w, prof)


def ring(x, y, r, n, rot):
    return [(x + r * math.cos(rot + 2 * math.pi * k / n), y + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def poly_walls(x, y, a, n, rot):
    """The walls of an n-sided figure of apothem a about (x, y), normals out."""
    pts = ring(x, y, a / math.cos(math.pi / n), n, rot)
    return [Wall(*pts[k], *pts[(k + 1) % n]) for k in range(n)]


# ------------------------------------------------------------------ walls with real openings
def face(W, ua, ub, za, zb, holes=(), d0=-0.1, d1=DR, role='wall'):
    """The wall's face from u=ua to ub, za to zb, standing d0 to d1 out from W's line, with openings cut through it
    (u, z foot, w, h, shape): piers between them, a sill piece under each, a head piece round each arch."""
    prev = ua
    for u, zs, w, h, shape in sorted(holes):
        l, r = u - w / 2, u + w / 2
        if l - prev > 1e-4:
            W.rel(role, d0, d1, quad(prev, za, l, zb))
        if zs - za > 1e-4:
            W.rel(role, d0, d1, quad(l, za, r, zs))
        if shape == 'rect':
            if zb - (zs + h) > 1e-4:
                W.rel(role, d0, d1, quad(l, zs + h, r, zb))
        else:
            hs = zs + h - rise_of(w, shape)
            W.rel(role, d0, d1, shift(arc(w, shape), u, hs) + [(r, zb), (l, zb)])
        prev = r
    if ub - prev > 1e-4:
        W.rel(role, d0, d1, quad(prev, za, ub, zb))


def window(W, u, zs, w, h, shape='pointed', lights=2, back=0.0, front=DR, rich=True, transom=None, glass='glass', hood=True, sill=True):
    """A window in real depth in a hole of `face`: the glass at the back of the recess, a chamfered frame round it, its
    mullions, the lights' arched heads and an oculus of tracery standing in the recess, a hood mould and a sill on the face."""
    if glass:
        W.rel(glass, back - 0.06, back + 0.06, shift(outline(w + 0.12, h + 0.08, shape), u, zs - 0.04))
    W.rel('trim', back - 0.1, back + 0.3, shift(ring_band(w + 0.08, h + 0.04, w - 0.4, h - 0.2, shape), u, zs))
    W.rel('trim', back - 0.1, back + 0.26, quad(u - w / 2 - 0.04, zs - 0.05, u + w / 2 + 0.04, zs + 0.18))
    wi = w - 0.4
    hs = zs + h - rise_of(w, shape)
    if rich and lights > 1:
        lw = wi / lights
        for k in range(1, lights):
            uk = u - wi / 2 + lw * k
            W.rel('trim', back - 0.1, back + 0.44, quad(uk - 0.11, zs + 0.1, uk + 0.11, hs + 0.05))
        for k in range(lights):
            uk = u - wi / 2 + lw * (k + 0.5)
            W.rel('trim', back - 0.1, back + 0.38, shift(arch_band(lw + 0.02, lw - 0.26, shape, 0.2), uk, hs))
        if shape == 'pointed':
            rr = 0.14 * wi
            zc = hs + rise_of(lw, shape) + rr + 0.05
            for up in (True, False):
                W.rel('trim', back - 0.1, back + 0.34, shift(half_ring(rr, rr - 0.1, up), u, zc))
        if transom:
            W.rel('trim', back - 0.1, back + 0.4, quad(u - wi / 2, transom - 0.1, u + wi / 2, transom + 0.1))
    if hood and shape != 'rect':
        W.rel('trim', front - 0.1, front + 0.22, shift(arch_band(w + 0.7, w + 0.22, shape, 0.7), u, hs))
        for s in (-1, 1):
            uc = u + s * (w / 2 + 0.23)
            W.rel('trim', front - 0.1, front + 0.3, quad(uc - 0.26, hs - 0.95, uc + 0.26, hs - 0.62))
    elif hood:
        W.rel('trim', front - 0.1, front + 0.3, quad(u - w / 2 - 0.35, zs + h + 0.05, u + w / 2 + 0.35, zs + h + 0.35))
    if sill:
        W.rel('trim', front - 0.1, front + 0.26, quad(u - w / 2 - 0.3, zs - 0.32, u + w / 2 + 0.3, zs - 0.03))


# ------------------------------------------------------------------ the skyline: frustums, coursed spires, pinnacles
def frustum(role, x, y, r0, r1, z0, z1, n=8, rot=0.0):
    """A frustum of an n-gon (circumradii r0 at z0, r1 at z1; a pyramid when r1 is 0)."""
    bm = K.bm(role)
    a = [bm.verts.new(PL.p(px, py, z0)) for px, py in ring(x, y, r0, n, rot)]
    if r1 <= 1e-3:
        tip = bm.verts.new(PL.p(x, y, z1))
        bm.faces.new(list(reversed(a)))
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], tip))
    else:
        add_prism(bm, a, [bm.verts.new(PL.p(px, py, z1)) for px, py in ring(x, y, r1, n, rot)])


def rect_frustum(role, cx, cy, ha, hb, z0, z1):
    """A box frustum about (cx, cy): half sizes ha = (hx, hy) at z0, hb at z1."""
    bm = K.bm(role)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    add_prism(bm, [bm.verts.new(PL.p(cx + sx * ha[0], cy + sy * ha[1], z0)) for sx, sy in corners],
              [bm.verts.new(PL.p(cx + sx * hb[0], cy + sy * hb[1], z1)) for sx, sy in corners])


def spire(x, y, z0, r, h, n=8, rot=math.pi / 8, courses=8, lip=0.12, role='trim', crockets='trim', bands=(), band_role=None, finial='trim',
          knob=0.0):
    """A spire laid in courses, each course's foot standing proud of the one below: crockets up its arrises at the joints,
    bands of another role, a finial knob and (knob, a radius) a gilt ball on top."""
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        rl = band_role if (band_role and i in bands) else role
        frustum(rl, x, y, r * (1 - t0) + (lip if i else 0.02), r * (1 - t1), z0 + h * t0 - (0.05 if i else 0.0), z0 + h * t1, n, rot)
        if crockets and 0 < i < courses - 1:
            for px, py in ring(x, y, r * (1 - t1) + lip * 0.7, n, rot):
                K.blob(crockets, px, py, z0 + h * t1 - 0.03, max(0.13, r * 0.085))
    if finial:
        K.blob(finial, x, y, z0 + h + max(0.12, r * 0.08), max(0.14, r * 0.13), 1.7)
    if knob:
        FIN.append((PL.p(x, y, z0 + h + max(0.12, r * 0.08) + knob * 1.6), knob * S, 1.0))


def pinnacle(x, y, z0, h, w, role='trim', shaft='trim', crockets=True):
    """A pinnacle: its square shaft with a gablet on each face, then a coursed, crocketed spirelet and a finial."""
    sz = z0 + 0.38 * h
    K.box(shaft, x - w / 2, y - w / 2, x + w / 2, y + w / 2, z0, sz)
    for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
        K.relief(role, x + nx * w / 2, y + ny * w / 2, nx, ny, -0.05, 0.1, [(-w / 2, sz - 0.25 * w), (w / 2, sz - 0.25 * w), (0.0, sz + 0.6 * w)])
    spire(x, y, sz - 0.05, w * 0.64, z0 + h - sz + 0.05, n=4, rot=math.pi / 4, courses=max(3, int((z0 + h - sz) / 0.8)), lip=0.06, role=role,
          crockets=role if crockets else None)


def stage(x, y, a, z0, z1, n=8, hole=None, t=0.8, core='wall', glass=True, lights=1, rot=None, hood=True):
    """A stage of an n-sided tower of apothem a: its core, its faces with an opening in real depth on each (hole: z foot,
    w, h), a moulding at its foot and a cap over it."""
    rot = -math.pi / n if rot is None else rot
    K.solid(core, ring(x, y, (a - t + 0.1) / math.cos(math.pi / n), n, rot), z0 - 0.1, z1 - 0.02)
    for W in poly_walls(x, y, a, n, rot):
        holes = [(W.L / 2, hole[0], hole[1], hole[2], 'pointed')] if hole else []
        face(W, 0.0, W.L, z0, z1 - 0.05, holes, -t, 0.0)
        if hole:
            window(W, W.L / 2, hole[0], hole[1], hole[2], 'pointed', lights, -t + 0.1, 0.0, rich=lights > 1, glass='glass' if glass else None,
                   hood=hood)
    K.solid('trim', ring(x, y, (a + 0.28) / math.cos(math.pi / n), n, rot), z0 - 0.35, z0 + 0.05)
    K.solid('trim', ring(x, y, (a + 0.34) / math.cos(math.pi / n), n, rot), z1 - 0.1, z1 + 0.3)


def corner_pinnacles(x, y, a, z, n, h, w, rot=None):
    rot = -math.pi / n if rot is None else rot
    for px, py in ring(x, y, (a + 0.1) / math.cos(math.pi / n), n, rot):
        pinnacle(px, py, z, h, w)


def tower(x, y, a, z0, eave, top, spire_h, lower=(), belfry=None, n=8):
    """A slender octagonal tower: its stages up the building's front (lower: (z foot, w, h) of a window on each face), the
    free stage above the eaves with its tall lancets, the open belfry, a ring of little pinnacles and the coursed spire."""
    zz = z0
    for zf, w, h in lower:
        zt = zf + h + 1.6
        stage(x, y, a, zz, zt, n, (zf, w, h), t=0.7)
        zz = zt + 0.3
    stage(x, y, a, zz, eave, n, None, t=0.7)
    zb = eave + 0.3
    mid = zb + (top - zb) * 0.55
    stage(x, y, a, zb, mid, n, (zb + 1.2, a * 0.5, mid - zb - 2.6), t=0.7, lights=1)
    stage(x, y, a - 0.25, mid + 0.3, top, n, (mid + 1.0, a * 0.48, top - mid - 2.3), t=1.1, core='dark', glass=False)
    corner_pinnacles(x, y, a, top + 0.3, n, 3.2, 0.5)
    spire(x, y, top + 0.3, (a + 0.1) / math.cos(math.pi / n), spire_h, n=n, rot=-math.pi / n, courses=max(8, int(spire_h / 1.7)), lip=0.14,
          role='trim', crockets='trim', knob=0.4)


# ------------------------------------------------------------------ the tiled roofs: courses of dark red with bands, cresting, dormers
def tile_role(i, n):
    a, b = round(0.3 * n), round(0.62 * n)
    if i in (a, b):
        return 'tileB'
    if i in (a + 1, b + 1):
        return 'tileC'
    return 'tile'


def cresting(ax, ay, bx, by, z, role='crest'):
    """Lead cresting along a ridge: its strip and a row of fleurons, a spike with a gilt knob at each end."""
    length = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    K.turned_box(role, (ax + bx) / 2, (ay + by) / 2, length, 0.2, z - 0.15, z + 0.45, a)
    n = max(1, int(length / 1.1))
    for k in range(n + 1):
        t = k / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.turned_box(role, x, y, 0.11, 0.11, z + 0.4, z + 1.05, a)
        K.blob(role, x, y, z + 1.1, 0.14, 1.3)
    for x, y in ((ax, ay), (bx, by)):
        K.turned_box(role, x, y, 0.22, 0.22, z + 0.4, z + 2.6, a)
        FIN.append((PL.p(x, y, z + 2.8), 0.26 * S, 1.2))


def course_roof(x0, x1, y0, y1, z0, rise, kind, over=0.3, course=0.95, lip=0.13, crest=True, pattern=tile_role):
    """A steep roof over the rectangle, stacked in courses of tiles, each course's foot standing proud of the one below:
    kind 'x' a gable roof with its ridge along x, 'y' along y, 'hip' hipped. Its courses take their roles from `pattern`."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy, hx, hy = (xa + xb) / 2, (ya + yb) / 2, (xb - xa) / 2, (yb - ya) / 2
    n = max(3, round(rise / course))
    d = min(hx, hy) - 0.06

    def half(t):
        if kind == 'x':
            return hx, max(hy * (1 - t), 0.06)
        if kind == 'y':
            return max(hx * (1 - t), 0.06), hy
        return hx - d * t, hy - d * t

    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        (ax, ay), (bx, by) = half(t0), half(t1)
        e = 0.03 * (i % 2)                       # a gable end's courses staggered a hair, so no two end faces share a plane
        lx, ly = (e, lip) if kind == 'x' else ((lip, e) if kind == 'y' else (lip, lip))
        ex, ey = (e, 0.0) if kind == 'x' else ((0.0, e) if kind == 'y' else (0.0, 0.0))
        rect_frustum(pattern(i, n), cx, cy, (ax + lx, ay + ly), (bx + ex, by + ey), z0 + rise * t0 - (0.07 if i else 0.0), z0 + rise * t1)
    if crest:
        hx1, hy1 = half(1.0)
        if hx1 >= hy1:
            cresting(cx - hx1, cy, cx + hx1, cy, z0 + rise)
        else:
            cresting(cx, cy - hy1, cx, cy + hy1, z0 + rise)


def slope_z(y, ya, z0, rise, hy):
    """The height of a gable roof's slope at `y`, its eave at ya (over included) and half span hy."""
    return z0 + rise * abs(y - ya) / hy


def dormer(x, y, zb, nx, ny, w=2.4, h=3.0, back=5.0):
    """A stone dormer standing out of a roof, facing (nx, ny) from (x, y) where the roof is at zb: its front with a pointed
    window in real depth, a crocketed gablet and finial over it, its own coursed roof running back into the roof."""
    W = Wall(x + ny * w / 2, y - nx * w / 2, x - ny * w / 2, y + nx * w / 2)
    K.solid('wall', [W.pt(0.0), W.pt(w), W.pt(w, -back), W.pt(0.0, -back)], zb - 2.5, zb + h)
    ww, wh = w * 0.48, h * 0.7
    face(W, 0.0, w, zb - 0.6, zb + h - 0.05, [(w / 2, zb + 0.4, ww, wh, 'pointed')], -0.1, 0.45)
    window(W, w / 2, zb + 0.4, ww, wh, 'pointed', 1, 0.0, 0.45, rich=False, sill=False)
    apex = zb + h + w * 0.72
    W.rel('trim', -0.1, 0.6, [(-0.35, zb + h - 0.08), (w + 0.35, zb + h - 0.08), (w / 2, apex)])
    for t in (0.3, 0.6):
        for s in (0.0, 1.0):
            u = s * w + (w / 2 - s * w) * t + (-0.35 if s == 0 else 0.35) * (1 - t)
            px, py = W.pt(u, 0.45)
            K.blob('trim', px, py, zb + h + (apex - zb - h) * t + 0.25, 0.2)
    px, py = W.pt(w / 2, 0.25)
    pinnacle(px, py, apex - 0.3, 2.2, 0.38)
    a, b = W.pt(-0.15, 0.2), W.pt(w + 0.15, -back)
    if abs(ny) > 0.5:
        course_roof(min(a[0], b[0]) + 0.15, max(a[0], b[0]) - 0.15, min(a[1], b[1]), max(a[1], b[1]), zb + h - 0.15, w * 0.62, 'y', over=0.15,
                    course=0.55, lip=0.08, crest=False, pattern=lambda i, n: 'tile')
    else:
        course_roof(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]) + 0.15, max(a[1], b[1]) - 0.15, zb + h - 0.15, w * 0.62, 'x', over=0.15,
                    course=0.55, lip=0.08, crest=False, pattern=lambda i, n: 'tile')


# ------------------------------------------------------------------ a front of bays between buttresses
def facade(W, ua, ub, n, storeys, eave, butt=True, ends=False, pins=True, statues=False, rich=True, parapet=True, front=DR, bw=1.1):
    """A front from u=ua to ub in n bays: storeys (z foot, z top, window w, h, its foot, lights) with a window in real depth
    in every bay, string courses between them, a plinth, a cornice on its corbel table and a pierced parapet; stepped
    buttresses between the bays with a crocketed pinnacle on each, and (statues) a king on a corbel under a canopy on each."""
    bay = (ub - ua) / n
    cs = [ua + bay * (k + 0.5) for k in range(n)]
    for i, (za, zb, w, h, zs, lights) in enumerate(storeys):
        top = min(zb, eave - 0.05)
        face(W, ua, ub, za, top, [(c, zs, w, h, 'pointed') for c in cs] if w else [], -0.1, front)
        if w:
            for c in cs:
                window(W, c, zs, w, h, 'pointed', lights, 0.0, front, rich=rich, transom=(zs + h * 0.42) if h > 8.0 else None)
        if i < len(storeys) - 1:
            W.rel('trim', front - 0.1, front + 0.28, quad(ua, zb - 0.2, ub, zb + 0.2))
    W.rel('trim', front - 0.1, front + 0.42, quad(ua, -0.5, ub, 0.85))
    W.rel('trim', front - 0.1, front + 0.26, quad(ua, 0.84, ub, 1.15))
    W.rel('trim', front - 0.1, front + 0.62, quad(ua, eave - 0.55, ub, eave + 0.05))
    W.rel('trim', front - 0.1, front + 0.36, quad(ua, eave - 0.9, ub, eave - 0.54))
    for k in range(int((ub - ua) / 1.1)):
        u = ua + 0.55 + 1.1 * k
        W.rel('trim', front - 0.1, front + 0.3, quad(u - 0.16, eave - 1.45, u + 0.16, eave - 0.85))
    if parapet:
        K.parapet([W.pt(ua, front + 0.25), W.pt(ub, front + 0.25)], eave - 0.02, h=1.3, spacing=0.75, role='trim')
    if not butt:
        return
    z2 = storeys[0][1]
    for k in (range(n + 1) if ends else range(1, n)):
        u = ua + bay * k
        W.side('wall', u, bw, [(-0.3, -0.5), (front + 1.2, -0.5), (front + 1.2, z2 - 0.1), (front + 0.85, z2 + 0.8), (front + 0.85, eave - 2.4),
                               (front + 0.55, eave - 1.8), (front + 0.55, eave + 0.4), (-0.3, eave + 0.4)])
        if pins:
            px, py = W.pt(u, front + 0.3)
            pinnacle(px, py, eave + 0.4, 7.6, 0.95)
        if statues:
            zst = z2 + 1.45
            W.side('trim', u, 0.8, [(front + 0.8, zst - 0.75), (front + 1.6, zst - 0.05), (front + 1.6, zst + 0.15), (front + 0.8, zst + 0.15)])
            W.side('trim', u, 1.05, [(front + 0.8, zst + 2.75), (front + 1.75, zst + 2.75), (front + 1.75, zst + 3.05), (front + 0.8, zst + 3.75)])
            px, py = W.pt(u, front + 1.2)
            STAT.append((px, py, zst + 0.15, 2.45, math.atan2(W.ny, W.nx)))
            px, py = W.pt(u, front + 1.35)
            pinnacle(px, py, zst + 3.0, 2.3, 0.42)


def front_dormers(x0, x1, n, y_eave, z0, rise, hy, d_in=2.4, nx=0.0, ny=-1.0, skip=()):
    """n dormers spread along a roof's slope facing -y (or -x with nx=-1), d_in metres up the slope from its eave."""
    for k in range(n):
        if k in skip:
            continue
        c = x0 + (x1 - x0) * (k + 0.5) / n
        if ny:
            y = y_eave + d_in
            dormer(c, y, slope_z(y, y_eave, z0, rise, hy), nx, ny)
        else:
            x = y_eave + d_in
            dormer(x, c, slope_z(x, y_eave, z0, rise, hy), nx, ny)


WING = [(-0.5, 6.2, 1.9, 3.5, 1.7, 2), (6.2, 14.8, 2.3, 6.3, 7.7, 2), (14.8, 22.0, 2.1, 4.0, 15.9, 2)]
CHAMBER = [(-0.5, 6.2, 1.9, 3.5, 1.7, 2), (6.2, 18.0, 2.3, 9.2, 7.7, 2), (18.0, 26.0, 2.1, 4.5, 19.3, 2)]
ENDP = [(-0.5, 6.2, 2.0, 3.5, 1.7, 2), (6.2, 15.8, 2.2, 7.4, 7.6, 2), (15.8, 25.0, 2.1, 5.4, 17.0, 2)]
RETURN = [(-0.5, 6.2, 1.2, 3.0, 2.0, 1), (6.2, 15.8, 1.4, 6.0, 8.0, 1), (15.8, 25.0, 1.3, 4.6, 17.4, 1)]
YARD = [(-0.5, 6.2, 1.7, 3.3, 1.7, 1), (6.2, 14.8, 1.9, 5.6, 7.8, 1), (14.8, 22.0, 1.8, 3.9, 15.9, 1)]
YARD26 = [(-0.5, 6.2, 1.7, 3.3, 1.7, 1), (6.2, 18.0, 1.9, 8.4, 7.8, 1), (18.0, 26.0, 1.8, 4.2, 19.4, 1)]


# ------------------------------------------------------------------ the masses (cores; fronts stand DR out from them)
def block(x0, y0, x1, y1, eave, z0=-0.5):
    K.box('wall', x0, y0, x1, y1, z0, eave)


for s in (-1.0, 1.0):
    def X(a, b):
        return (min(s * a, s * b), max(s * a, s * b))

    def W_(xa, ya, xb, yb):
        """A wall given for the right half, mirrored for the left (reversed, so its normal stays outward)."""
        if s > 0:
            return Wall(xa, ya, xb, yb)
        return Wall(-xb, yb, -xa, ya)

    def R(W, a, b):
        """A stretch a..b along a wall given for the right half, mirrored with the wall for the left."""
        return (a, b) if s > 0 else (W.L - b, W.L - a)

    # the river wings either side of the centre, the chamber halls, the outer wings, the end pavilions, the wings behind
    for (xa, xb), (ya, yb), eave in ((X(23.0, 61.2), (0.0, 16.0), 22.0), (X(61.2, 96.4), (-3.0, 58.0), 26.0), (X(96.4, 118.4), (0.0, 16.0), 22.0),
                                     (X(118.4, 134.4), (-5.0, 28.0), 25.0), (X(23.0, 35.0), (16.0, 86.0), 22.0), (X(61.2, 96.4), (58.0, 70.0), 22.0),
                                     (X(96.4, 108.4), (16.0, 86.0), 22.0), (X(108.4, 118.4), (16.0, 28.0), 22.0), (X(120.4, 134.4), (28.0, 100.0), 22.0),
                                     (X(23.0, 120.4), (86.0, 100.0), 22.0)):
        block(xa, ya, xb, yb, eave)

    # ---------------- the river front, bay by bay (plain pieces where the towers and turrets stand)
    WA = W_(23.0, 0.0, 61.2, 0.0)
    facade(WA, *R(WA, 0.0, 36.2), 9, WING, 22.0, statues=True, bw=0.95)
    face(WA, *R(WA, 36.2, 38.2), -0.5, 21.95)
    WC = W_(61.2, -3.0, 96.4, -3.0)
    facade(WC, *R(WC, 2.8, 32.4), 7, CHAMBER, 26.0, statues=True)
    for a, b in ((0.0, 2.8), (32.4, 35.2)):
        face(WC, *R(WC, a, b), -0.5, 25.95)
    WB = W_(96.4, 0.0, 118.4, 0.0)
    facade(WB, *R(WB, 1.6, 22.0), 5, WING, 22.0, statues=True, bw=0.95)
    face(WB, *R(WB, 0.0, 1.6), -0.5, 21.95)
    WE = W_(118.4, -5.0, 134.4, -5.0)
    facade(WE, *R(WE, 1.8, 14.2), 3, ENDP, 25.0, statues=True)
    for a, b in ((0.0, 1.8), (14.2, 16.0)):
        face(WE, *R(WE, a, b), -0.5, 24.95)
    WR = W_(118.4, 0.0, 118.4, -5.0)                                         # the pavilion's return to the wing
    facade(WR, *R(WR, 0.0, 3.0), 1, RETURN, 25.0, butt=False, pins=False)
    face(WR, *R(WR, 3.0, 5.0), -0.5, 24.95)
    # the end fronts (the left one faces the camera)
    WS = W_(134.4, -5.0, 134.4, 28.0)
    facade(WS, *R(WS, 2.0, 31.0), 6, ENDP, 25.0)
    for a, b in ((0.0, 2.0), (31.0, 33.0)):
        face(WS, *R(WS, a, b), -0.5, 24.95)
    WW = W_(134.4, 28.0, 134.4, 100.0)
    facade(WW, *R(WW, 2.0, 72.0), 16, WING, 22.0, bw=0.95)
    face(WW, *R(WW, 0.0, 2.0), -0.5, 21.95)
    # the centre's side between its tower and the wing
    WX = W_(23.0, -4.0, 23.0, 0.0)
    face(WX, 0.0, 4.0, -0.5, 26.95)
    # ---------------- the courtyards' walls, plainer, each facing into its yard
    for wall_, n, st, ev in ((W_(35.0, 16.0, 35.0, 86.0), 15, YARD, 22.0), (W_(61.2, 58.0, 61.2, 16.0), 9, YARD26, 26.0),
                             (W_(61.2, 70.0, 61.2, 58.0), 3, YARD, 22.0), (W_(96.4, 86.0, 96.4, 70.0), 3, YARD, 22.0),
                             (W_(35.0, 86.0, 96.4, 86.0), 14, YARD, 22.0), (W_(108.4, 28.0, 108.4, 86.0), 13, YARD, 22.0),
                             (W_(120.4, 86.0, 120.4, 28.0), 13, YARD, 22.0), (W_(108.4, 86.0, 120.4, 86.0), 2, YARD, 22.0)):
        facade(wall_, 0.0, wall_.L, n, st, ev, butt=False, pins=False, rich=False, parapet=False)

    # ---------------- the roofs and their dormers
    course_roof(*X(22.5, 61.7), -0.2, 16.0, 21.9, 11.0, 'x')
    front_dormers(*X(23.0, 59.2), 9, -0.5, 21.9, 11.0, 8.4, skip=(0, 2, 4, 6, 8))
    course_roof(*X(61.2, 96.4), -3.0, 58.0, 25.9, 20.0, 'hip')
    for k in (1, 3, 5):
        dormer(s * (64.0 + 4.229 * (k + 0.5)), -0.9, 25.9 + 20.0 * 2.4 / 17.84, 0.0, -1.0, w=2.6, h=3.4)
    course_roof(*X(95.9, 118.9), -0.2, 16.0, 21.9, 11.0, 'x')
    front_dormers(*X(98.0, 118.4), 5, -0.5, 21.9, 11.0, 8.4, skip=(0, 2, 4))
    course_roof(*X(118.4, 134.4), -5.0, 28.0, 24.9, 17.0, 'hip')
    dormer(s * 126.4, -3.3, 24.9 + 17.0 * 2.0 / 8.24, 0.0, -1.0, w=2.6, h=3.4)
    course_roof(*X(23.0, 35.0), 15.5, 86.5, 21.9, 8.5, 'y')
    course_roof(*X(61.0, 96.6), 57.5, 70.0, 21.9, 8.5, 'x')
    course_roof(*X(96.4, 108.4), 15.5, 86.5, 21.9, 8.5, 'y')
    course_roof(*X(108.4, 118.6), 15.5, 28.2, 21.9, 8.5, 'x')
    course_roof(*X(120.4, 134.4), 27.5, 100.0, 21.9, 10.0, 'y')
    course_roof(*X(22.5, 120.6), 86.0, 100.0, 21.9, 10.0, 'x')
    if s < 0:                                                                # the end's slopes, turned to the camera
        for k in range(1, 16, 2):
            dormer(-132.3, 100.0 - (2.0 + 70.0 / 16 * (k + 0.5)), 21.9 + 10.0 * 2.4 / 7.3, -1.0, 0.0)
        dormer(-132.7, 11.5, 24.9 + 17.0 * 2.0 / 8.24, -1.0, 0.0, w=2.6, h=3.4)

    # ---------------- the chamber halls' corner towers, the end pavilions' turrets
    for tx, ty in ((61.2, -3.0), (96.4, -3.0), (61.2, 58.0), (96.4, 58.0)):
        tower(s * tx, ty, 2.5, -0.5, 26.0, 44.0, 19.0, lower=((1.8, 0.9, 3.2), (9.4, 1.0, 5.6), (19.6, 0.9, 3.6)))
    for tx, ty in ((118.4, -5.0), (134.4, -5.0), (134.4, 28.0), (118.4, 28.0)):
        tx = s * tx
        stage(tx, ty, 1.8, -0.5, 12.0, 8, (2.0, 0.7, 3.0), t=0.6)
        stage(tx, ty, 1.8, 12.3, 25.0, 8, (14.0, 0.7, 4.2), t=0.6)
        stage(tx, ty, 1.8, 25.3, 30.5, 8, (26.4, 0.75, 2.9), t=0.8, core='dark', glass=False)
        corner_pinnacles(tx, ty, 1.8, 30.8, 8, 2.0, 0.35)
        spire(tx, ty, 30.8, 1.95, 9.0, n=8, rot=-math.pi / 8, courses=7, lip=0.1, knob=0.3)

    # ---------------- the twin towers over the river entrance
    tx0, tx1 = X(17.0, 23.0)
    block(tx0, -10.0, tx1, -4.0, 33.0)
    K.box('dark', tx0 - 0.03, -10.03, tx1 + 0.03, -3.97, 26.3, 32.6)        # the belfry's dark inside, behind its openings
    for W in (W_(17.0, -10.0, 23.0, -10.0), W_(23.0, -10.0, 23.0, -4.0)):
        for za, zb, w, h, zs in ((-0.5, 8.4, 1.5, 3.6, 2.6), (8.4, 17.0, 1.7, 5.4, 10.0), (17.0, 26.0, 1.7, 5.6, 18.6), (26.0, 32.9, 2.2, 4.6, 27.2)):
            face(W, 0.0, 6.0, za, zb, [(3.0, zs, w, h, 'pointed')], -0.1, 0.6)
            window(W, 3.0, zs, w, h, 'pointed', 2 if w > 2.0 else 1, 0.0, 0.6, rich=w > 2.0, glass='glass' if zs < 26.0 else None)
            W.rel('trim', 0.5, 0.85, quad(0.0, zb - 0.2, 6.0, zb + 0.2))
        W.rel('trim', 0.5, 0.95, quad(0.0, -0.5, 6.0, 1.0))
    for cx, cy in ((s * 17.0, -10.0), (s * 23.0, -10.0), (s * 23.0, -4.0)):
        K.box('wall', cx - 0.85, cy - 0.85, cx + 0.85, cy + 0.85, -0.5, 33.2)
        for zz in (8.4, 17.0, 26.0):
            K.box('trim', cx - 1.05, cy - 1.05, cx + 1.05, cy + 1.05, zz - 0.25, zz + 0.25)
        pinnacle(cx, cy, 34.2, 7.5, 1.2)
    K.box('trim', tx0 - 0.9, -10.9, tx1 + 0.9, -3.4, 32.9, 34.2)
    K.parapet([(tx0 - 0.6, -10.6), (tx1 + 0.6, -10.6), (tx1 + 0.6, -3.7), (tx0 - 0.6, -3.7)], 34.1, closed=True, h=1.1, spacing=0.7, role='trim')
    stage(s * 20.0, -7.0, 2.65, 34.2, 43.0, 8, (35.4, 1.25, 6.0), t=1.0, core='dark', glass=False)
    corner_pinnacles(s * 20.0, -7.0, 2.65, 43.3, 8, 2.6, 0.45)
    spire(s * 20.0, -7.0, 43.3, 2.9, 23.0, n=8, rot=-math.pi / 8, courses=13, lip=0.15, knob=0.45)


# ------------------------------------------------------------------ the central block: the river entrance, its niches, great windows, gable
block(-23.0, -6.0, 23.0, 22.0, 27.0, z0=8.4)
block(-23.0, -2.0, 23.0, 22.0, 8.5)
block(-23.0, -6.0, -17.0, -2.0, 8.5)
block(17.0, -6.0, 23.0, -2.0, 8.5)
CF = Wall(-17.0, -6.0, 17.0, -6.0)
ARCH = [3.8, 10.4, 17.0, 23.6, 30.2]
face(CF, 0.0, 34.0, -0.5, 8.4, [(u, 0.0, 4.2, 7.4, 'pointed') for u in ARCH], -0.1, 1.6)
for u in ARCH:
    hs = 7.4 - rise_of(4.2, 'pointed')
    CF.rel('trim', 1.5, 1.85, shift(arch_band(5.0, 4.3, 'pointed', 1.2), u, hs))
    CF.rel('trim', 0.4, 1.1, shift(arch_band(4.3, 3.7, 'pointed', 0.3), u, hs))
for u, hw in ((0.85, 0.85), (7.1, 1.2), (13.7, 1.2), (20.3, 1.2), (26.9, 1.2), (33.15, 0.85)):
    for du in (-0.45, 0.45):
        CF.rel('trim', 1.5, 1.9, quad(u + du - 0.22, 0.9, u + du + 0.22, 4.4))
    CF.rel('trim', 1.5, 2.0, quad(u - 0.8, 4.3, u + 0.8, 4.7))
    CF.rel('trim', 1.5, 2.0, quad(u - hw, -0.5, u + hw, 0.9))
for x in (-6.6, 0.0, 6.6):
    K.portal(x, -2.0, 0.0, 2.6, 5.0, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='wall', door='door')
# the niches over the arcade, a statue in each
NICHE = [17.0 + 3.0 * k for k in range(-4, 5)]
face(CF, 0.0, 34.0, 8.4, 12.9, [(u, 8.9, 1.6, 3.6, 'pointed') for u in NICHE], -0.1, DR)
for u in NICHE:
    CF.rel('trim', DR - 0.1, DR + 0.25, shift(arch_band(2.2, 1.72, 'pointed', 0.9), u, 8.9 + 3.6 - rise_of(1.6, 'pointed')))
    CF.rel('trim', -0.1, 0.75, quad(u - 0.5, 8.85, u + 0.5, 9.15))
    px, py = CF.pt(u, 0.45)
    STAT.append((px, py, 9.15, 2.75, -math.pi / 2))
CF.rel('trim', DR - 0.1, DR + 0.3, quad(0.0, 8.2, 34.0, 8.6))
CF.rel('trim', DR - 0.1, DR + 0.3, quad(0.0, 12.7, 34.0, 13.1))
# the three great windows
GREAT = [7.0, 17.0, 27.0]
face(CF, 0.0, 34.0, 12.9, 26.95, [(u, 13.7, 4.6, 11.6, 'pointed') for u in GREAT], -0.1, DR)
for u in GREAT:
    window(CF, u, 13.7, 4.6, 11.6, 'pointed', 3, 0.0, DR, transom=19.2)
for u in (12.0, 22.0):
    CF.side('wall', u, 1.0, [(-0.4, 12.9), (DR + 1.0, 12.9), (DR + 1.0, 24.0), (DR + 0.6, 25.0), (DR + 0.6, 27.4), (-0.4, 27.4)])
    px, py = CF.pt(u, DR + 0.25)
    pinnacle(px, py, 27.4, 7.0, 0.9)
CF.rel('trim', DR - 0.1, DR + 0.62, quad(0.0, 26.45, 34.0, 27.05))
CF.rel('trim', DR - 0.1, DR + 0.36, quad(0.0, 26.1, 34.0, 26.46))
for u0, u1 in ((0.0, 4.6), (29.4, 34.0)):
    K.parapet([CF.pt(u0, DR + 0.25), CF.pt(u1, DR + 0.25)], 27.0, h=1.3, spacing=0.75, role='trim')
# the gable over them, its rose and crockets; its roof running back into the main one
GW = Wall(-12.0, -4.9, 12.0, -4.9)
ZG, ZA, RC = 27.0, 44.0, 3.0
for sgn in (-1.0, 1.0):
    zc = 34.0
    half = [(12.0 + sgn * 12.0, ZG - 0.05), (12.0, ZG - 0.05), (12.0, zc - RC)]
    half += [(12.0 + sgn * RC * math.sin(math.pi * k / 12), zc - RC * math.cos(math.pi * k / 12)) for k in range(1, 12)]
    half += [(12.0, zc + RC), (12.0, ZA)]
    GW.rel('wall', -0.1, 2.0, half)
for up in (True, False):
    GW.rel('trim', 1.85, 2.25, shift(half_ring(RC + 0.55, RC - 0.02, up, 12), 12.0, 34.0))
    GW.rel('trim', 0.4, 1.0, shift(half_ring(RC * 0.38, RC * 0.26, up, 10), 12.0, 34.0))
GW.rel('glass', 0.3, 0.45, shift([(RC * 1.02 * math.cos(2 * math.pi * k / 24), RC * 1.02 * math.sin(2 * math.pi * k / 24)) for k in range(24)], 12.0, 34.0))
for k in range(12):
    a = 2 * math.pi * k / 12
    ca, sa = math.cos(a), math.sin(a)
    r0, r1 = RC * 0.33, RC * 1.0
    pc, ps = math.cos(a + math.pi / 2) * 0.1, math.sin(a + math.pi / 2) * 0.1
    GW.rel('trim', 0.4, 0.95, shift([(r0 * ca - pc, r0 * sa - ps), (r1 * ca - pc, r1 * sa - ps), (r1 * ca + pc, r1 * sa + ps), (r0 * ca + pc, r0 * sa + ps)], 12.0, 34.0))
slope = (ZA - ZG) / 12.0
K.prism_y('trim', -7.25, -4.7, [(-12.5, ZG - 0.1), (0.0, ZA + 0.5 * slope), (12.5, ZG - 0.1), (12.2, ZG - 0.1), (0.0, ZA - 0.3 * slope), (-12.2, ZG - 0.1)])
for i in range(1, 8):
    t = i / 8
    for xx in (-12.5 * (1 - t), 12.5 * (1 - t)):
        K.blob('trim', xx, -7.1, ZG + (ZA - ZG) * t + 0.6 + 0.5 * slope, 0.38)
pinnacle(0.0, -6.0, ZA + 0.2, 7.5, 1.1)
for xx in (-12.4, 12.4):
    pinnacle(xx, -6.0, ZG - 0.3, 7.0, 1.0)
course_roof(-12.0, 12.0, -4.6, 8.0, 26.9, 16.6, 'y', over=0.25, crest=False)
course_roof(-23.0, 23.0, -6.0, 22.0, 26.9, 16.5, 'hip')

# ------------------------------------------------------------------ behind it: the dome block, the back block, the porch and the grand stair
block(-23.0, 22.0, 23.0, 66.0, 27.0)
K.box('trim', -23.4, 21.6, 23.4, 66.4, 26.9, 27.3)
K.parapet([(-22.9, 22.1), (22.9, 22.1), (22.9, 65.9), (-22.9, 65.9)], 27.25, closed=True, h=1.1, spacing=0.8, role='trim')
block(-23.0, 66.0, 23.0, 100.0, 27.0)
course_roof(-23.0, 23.0, 66.5, 100.0, 26.9, 19.0, 'hip')
block(-16.0, 100.0, 16.0, 108.0, 27.0)
course_roof(-16.0, 16.0, 100.0, 108.0, 26.9, 14.0, 'y')
for k in range(16):
    z = 6.4 - 0.4 * (k + 1)
    K.box('trim', -11.2, 108.0 + 0.8 * k, 11.2, 108.8 + 0.8 * k + (0.3 if k == 15 else 0.0), -0.5, z + 0.4)
for xx in (-12.4, 12.4):
    K.prism_x('wall', xx - 1.4, xx + 1.4, [(107.9, -0.5), (121.4, -0.5), (121.4, 1.2), (109.5, 7.6), (107.9, 7.6)])
    K.box('trim', xx - 1.6, 119.8, xx + 1.6, 121.9, -0.5, 3.0)

# ------------------------------------------------------------------ the dome: its square base, the drum, the ribbed dome, lucarnes, lantern, spire
DX, DY = 0.0, 41.0
K.box('wall', -18.0, 23.0, 18.0, 59.0, 26.5, 36.0)
SQ = [(-18.0, 23.0), (18.0, 23.0), (18.0, 59.0), (-18.0, 59.0)]
K.band('trim', SQ, 35.3, 36.3, 0.45)
K.band('trim', SQ, 29.0, 29.4, 0.25)
for k, (cx, cy) in enumerate(SQ):
    pinnacle(cx - math.copysign(0.4, cx), cy - math.copysign(0.4, cy - DY), 36.3, 11.0, 1.7)
DB = Wall(-18.0, 23.0, 18.0, 23.0)
for u in (4.5, 13.5, 22.5, 31.5):
    face(DB, u - 2.0, u + 2.0, 29.4, 35.3, [(u, 30.0, 2.2, 4.6, 'pointed')], -0.1, 0.6)
    window(DB, u, 30.0, 2.2, 4.6, 'pointed', 2, 0.0, 0.6)
A, T, Z0, Z1 = 16.0, 1.1, 36.0, 58.0
ROT = -math.pi / 16
K.solid('wall', ring(DX, DY, (A - T + 0.1) / math.cos(math.pi / 16), 16, ROT), Z0 - 0.3, Z1 - 0.02)
for W in poly_walls(DX, DY, A, 16, ROT):
    c = W.L / 2
    face(W, 0.0, W.L, Z0 + 0.02, Z1 - 0.05, [(c, 38.6, 3.0, 15.2, 'pointed')], -T, 0.0)
    window(W, c, 38.6, 3.0, 15.2, 'pointed', 2, -T + 0.1, 0.0, transom=45.6)
    for k in range(4):
        u = c - 1.95 + 1.3 * k
        W.rel('trim', -0.1, 0.16, shift(arch_band(1.05, 0.75, 'pointed', 0.25), u, 56.0))
for k, (px, py) in enumerate(ring(DX, DY, A / math.cos(math.pi / 16), 16, ROT)):
    a = ROT + 2 * math.pi * k / 16
    nx, ny = math.cos(a), math.sin(a)
    K.side_prism('wall', px, py, nx, ny, 1.3, [(-1.4, Z0 - 0.3), (1.7, Z0 - 0.3), (1.7, 44.0), (1.1, 45.4), (1.1, 53.2), (0.65, 54.4), (0.65, Z1 + 0.6),
                                                (-1.4, Z1 + 0.6)])
    pinnacle(px + nx * 0.5, py + ny * 0.5, Z1 + 0.6, 8.2, 1.15)
OUT16 = ring(DX, DY, A / math.cos(math.pi / 16), 16, ROT)
K.band('trim', OUT16, Z0 - 0.35, Z0 + 0.45, 0.4)
K.solid('trim', ring(DX, DY, (A + 0.6) / math.cos(math.pi / 16), 16, ROT), Z1 - 0.6, Z1 + 0.2)
K.parapet(ring(DX, DY, (A + 0.25) / math.cos(math.pi / 16), 16, ROT), Z1 + 0.15, closed=True, h=1.2, spacing=0.8, role='trim')
# the dome: an ogival curve of 16 faces laid in courses of tiles, stone ribs with crockets up its arrises
RCURV, RCEN, DTOP = 28.2, -13.0, 22.8


def dome_r(z):
    return RCEN + math.sqrt(RCURV * RCURV - z * z)


NC = 16
for i in range(NC):
    za, zb = DTOP * i / NC, DTOP * (i + 1) / NC
    role = 'tileB' if i in (5, 11) else ('tileC' if i in (6, 12) else 'dome')
    frustum(role, DX, DY, (dome_r(za) + (0.16 if i else 0.0)) / math.cos(math.pi / 16), dome_r(zb) / math.cos(math.pi / 16),
            Z1 + 0.1 + za - (0.07 if i else 0.0), Z1 + 0.1 + zb, 16, ROT)
RIB = K.bm('trim')
for k in range(16):
    a = ROT + 2 * math.pi * k / 16
    ca, sa = math.cos(a), math.sin(a)
    rings_ = []
    for j in range(25):
        z = DTOP * j / 24
        rv = dome_r(z) / math.cos(math.pi / 16)
        slope_ = z / math.sqrt(RCURV * RCURV - z * z)
        nl = math.hypot(1.0, slope_)
        on, oz = 1.0 / nl, slope_ / nl                     # the curve's outward normal (across, up)
        pts = []
        for du, dd in ((-0.42, -0.2), (0.42, -0.2), (0.42, 0.62), (-0.42, 0.62)):
            r = rv + on * dd
            pts.append(RIB.verts.new(PL.p(DX + r * ca - sa * du, DY + r * sa + ca * du, Z1 + 0.1 + z + oz * dd)))
        rings_.append(pts)
        if 1 <= j <= 22 and j % 2 == 0:
            r = rv + on * 0.75
            K.blob('trim', DX + r * ca, DY + r * sa, Z1 + 0.1 + z + oz * 0.75 + 0.1, 0.27)
    RIB.faces.new(list(reversed(rings_[0])))
    RIB.faces.new(rings_[-1])
    for p, q in zip(rings_, rings_[1:]):
        for m in range(4):
            RIB.faces.new((p[m], p[(m + 1) % 4], q[(m + 1) % 4], q[m]))
# the lucarnes, two tiers on the dome's faces
for zl, w, h, bk, odd in ((3.4, 2.0, 3.0, 3.4, 0), (11.6, 1.45, 2.2, 3.0, 1)):
    for k in range(odd, 16, 2):
        a = ROT + math.pi / 16 + 2 * math.pi * k / 16
        ca, sa = math.cos(a), math.sin(a)
        rf = dome_r(zl) + 0.9
        zb = Z1 + 0.1 + zl
        x0, y0 = DX + rf * ca, DY + rf * sa
        W = Wall(x0 + sa * w / 2, y0 - ca * w / 2, x0 - sa * w / 2, y0 + ca * w / 2)
        K.solid('wall', [W.pt(0.0), W.pt(w), W.pt(w, -bk), W.pt(0.0, -bk)], zb - 1.2, zb + h)
        face(W, 0.0, w, zb - 0.3, zb + h - 0.05, [(w / 2, zb + 0.3, w * 0.48, h * 0.7, 'pointed')], -0.1, 0.4)
        window(W, w / 2, zb + 0.3, w * 0.48, h * 0.7, 'pointed', 1, 0.0, 0.4, rich=False, sill=False)
        apex = zb + h + w * 0.7
        W.rel('trim', -0.1, 0.55, [(-0.3, zb + h - 0.08), (w + 0.3, zb + h - 0.08), (w / 2, apex)])
        px, py = W.pt(w / 2, 0.2)
        K.blob('trim', px, py, apex + 0.3, 0.3, 1.6)
        for j in range(3):
            zz = zb + h - 0.1 + j * 0.17 * w
            hw = (w / 2 + 0.25) * (1 - j / 3)
            W.rel('dome', -bk, 0.15 - 0.05 * j, [(w / 2 - hw, zz), (w / 2 + hw, zz), (w / 2 + hw * 0.62, zz + 0.21 * w), (w / 2 - hw * 0.62, zz + 0.21 * w)])
# the lantern, its open arches, its ring of pinnacles; the spire
ZL = Z1 + 0.1 + DTOP
stage(DX, DY, 3.7, ZL - 0.2, ZL + 5.2, 16, (ZL + 0.6, 0.8, 3.4), t=1.1, core='dark', glass=False, rot=ROT)
corner_pinnacles(DX, DY, 3.7, ZL + 5.5, 16, 2.0, 0.36, rot=ROT)
spire(DX, DY, ZL + 5.5, 3.3, 10.4, n=8, rot=-math.pi / 8, courses=9, lip=0.16, knob=0.55)


# ------------------------------------------------------------------ the quay: its wall, parapet and steps down to the Danube
K.clipped('quay', [(-200.0, YQ), (200.0, YQ), (200.0, YQ + 1.1), (-200.0, YQ + 1.1)], -LAND - 0.4, 0.06, margin=0.05)
for xa, xb in ((-200.0, -15.2), (15.2, 200.0)):
    K.clipped('quay', [(xa, YQ - 0.05), (xb, YQ - 0.05), (xb, YQ + 0.6), (xa, YQ + 0.6)], 0.05, 0.95, margin=0.055)
    K.clipped('kerb', [(xa, YQ - 0.16), (xb, YQ - 0.16), (xb, YQ + 0.71), (xa, YQ + 0.71)], 0.92, 1.14, margin=0.056)
for k in range(-14, 15):
    x = 11.0 * k + 5.5
    if abs(x) > 16.0 and math.hypot(x * S, (YQ - OY) * S) < 1.43:
        K.box('kerb', x - 0.45, YQ - 0.25, x + 0.45, YQ + 0.8, 0.9, 1.45)
for k in range(8):
    K.box('quay', -14.3, YQ - 0.5 * (k + 1), 14.3, YQ - 0.5 * k + (0.4 if k == 0 else 0.0), -LAND - 0.4, -0.34 * (k + 1))
K.box('quay', -14.6, YQ - 7.0, 14.6, YQ - 4.0, -LAND - 0.4, -3.06)
for sx in (-1.0, 1.0):
    xa, xb = sorted((sx * 14.0, sx * 15.3))
    K.prism_x('quay', xa, xb, [(YQ + 0.6, -LAND - 0.4), (YQ + 0.6, 1.0), (YQ - 0.3, 1.0), (YQ - 4.0, -1.7), (YQ - 7.0, -1.7), (YQ - 7.0, -LAND - 0.4)])
    K.prism_x('kerb', xa - 0.12, xb + 0.12, [(YQ + 0.75, 0.95), (YQ + 0.75, 1.16), (YQ - 0.3, 1.16), (YQ - 4.0, -1.54), (YQ - 7.12, -1.54),
                                              (YQ - 7.12, -1.75), (YQ - 4.0, -1.75), (YQ - 0.3, 0.95)])
    for xx in (sx * 6.0, sx * 12.0):
        K.box('iron', xx - 0.22, YQ - 6.7, xx + 0.22, YQ - 6.26, -3.1, -2.4)
        K.blob('iron', xx, YQ - 6.48, -2.38, 0.3, 0.6)


# ------------------------------------------------------------------ kerbs round the lawns, the tram line's rails, the yellow tram
def kerb_rect(x0, y0, x1, y1, w=0.36):
    h = w / 2
    for poly in ([(x0 - h, y0 - h), (x1 + h, y0 - h), (x1 + h, y0 + h), (x0 - h, y0 + h)], [(x0 - h, y1 - h), (x1 + h, y1 - h), (x1 + h, y1 + h), (x0 - h, y1 + h)],
                 [(x0 - h, y0 + h), (x0 + h, y0 + h), (x0 + h, y1 - h), (x0 - h, y1 - h)], [(x1 - h, y0 + h), (x1 + h, y0 + h), (x1 + h, y1 - h), (x1 - h, y1 - h)]):
        K.clipped('kerb', poly, -0.05, 0.14, margin=0.05)


for r in LAWNS:
    kerb_rect(*r)
for yy in (TRAM0, TRAM1):
    K.clipped('kerb', [(-200.0, yy - 0.2), (200.0, yy - 0.2), (200.0, yy + 0.2), (-200.0, yy + 0.2)], -0.05, 0.16, margin=0.05)
for yc in (-14.2, -17.4):
    for off in (-0.72, 0.72):
        K.clipped('rail', [(-200.0, yc + off - 0.09), (200.0, yc + off - 0.09), (200.0, yc + off + 0.09), (-200.0, yc + off + 0.09)], -0.05, 0.1,
                  margin=0.05)


def tram(x0, y, length=12.6, cars=2):
    """The yellow tram: its cars with the window band set back between pillars, doors set in, a grey roof, a pantograph."""
    for c in range(cars):
        xa = x0 + c * (length + 0.7)
        xb = xa + length
        K.box('tramDark', xa + 0.5, y - 1.0, xb - 0.5, y + 1.0, -0.05, 0.5)
        doors = (xa + 2.6, xb - 2.6)
        cuts = [xa, doors[0] - 0.65, doors[0] + 0.65, doors[1] - 0.65, doors[1] + 0.65, xb]
        for a, b in zip(cuts[0::2], cuts[1::2]):
            K.box('tram', a, y - 1.2, b, y + 1.2, 0.45, 1.36)
        for dx in doors:
            K.box('tramGlass', dx - 0.62, y - 1.06, dx + 0.62, y + 1.06, 0.45, 2.3)
        K.box('tramGlass', xa + 0.12, y - 1.1, xb - 0.12, y + 1.1, 1.3, 2.47)
        k = 0
        while xa + 0.15 + 1.55 * k < xb:
            px = min(xb - 0.15, xa + 0.15 + 1.55 * k)
            K.box('tram', px - 0.15, y - 1.18, px + 0.15, y + 1.18, 1.34, 2.46)
            k += 1
        K.box('tram', xa, y - 1.2, xb, y + 1.2, 2.44, 2.74)
        K.box('tramRoof', xa + 0.3, y - 1.0, xb - 0.3, y + 1.0, 2.72, 2.98)
        K.box('tramDark', xa + length / 2 - 1.0, y - 0.6, xa + length / 2 + 1.0, y + 0.6, 2.96, 3.2)
    K.box('tramDark', x0 + length - 0.05, y - 1.0, x0 + length + 0.75, y + 1.0, 0.5, 2.4)
    mx = x0 + length / 2
    for sgn in (-1.0, 1.0):
        bar(nm('hpPanto'), TRAMDARK, PL.p(mx, y, 3.2), PL.p(mx + sgn * 0.9, y, 4.1), 0.07 * S)
    bar(nm('hpPanto'), TRAMDARK, PL.p(mx - 0.9, y, 4.1), PL.p(mx + 0.9, y, 4.1), 0.07 * S)


tram(-78.0, -17.4)

# ------------------------------------------------------------------ on the Danube: a sightseeing boat, a barge and a launch, their wakes
ZW = -LAND                                                  # the water's surface


class Boat:
    """Places parts in a boat's own frame: u forward along its heading, v to port, z above the water."""
    def __init__(self, x, y, a):
        self.x, self.y, self.c, self.s = x, y, math.cos(a), math.sin(a)

    def xy(self, u, v):
        return (self.x + self.c * u - self.s * v, self.y + self.s * u + self.c * v)

    def solid(self, role, pts, z0, z1):
        K.solid(role, [self.xy(u, v) for u, v in pts], ZW + z0, ZW + z1)

    def box(self, role, u0, u1, v0, v1, z0, z1):
        self.solid(role, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], z0, z1)


def hull_plan(L, W, bow=0.28, n=7):
    """A hull's plan: a rounded stern, straight sides, a bow drawn in to a point."""
    r = W * 0.3
    ub = L / 2 - bow * L
    pts = [(-L / 2 + r - r * math.cos(math.pi / 2 * k / 4), -W / 2 + r - r * math.sin(math.pi / 2 * k / 4)) for k in range(5)]
    pts += [(ub + bow * L * k / n, -W / 2 * (1 - (k / n) ** 2.2) ** 0.6) for k in range(n)]
    pts += [(L / 2, 0.0)]
    pts += [(ub + bow * L * k / n, W / 2 * (1 - (k / n) ** 2.2) ** 0.6) for k in range(n - 1, -1, -1)]
    pts += [(-L / 2 + r - r * math.sin(math.pi / 2 * k / 4), W / 2 - r + r * math.cos(math.pi / 2 * k / 4)) for k in range(5)]
    return pts


def scaled(pts, f, g):
    return [(u * f, v * g) for u, v in pts]


def bow_plan(L, W, u_from):
    """The part of a hull's plan forward of u_from: a raised forecastle."""
    return [(u_from, -W / 2)] + [(u, v) for u, v in hull_plan(L, W) if u > u_from] + [(u_from, W / 2)]


def hull(B, L, W, low, high, upper, lower='hulld'):
    """The hull in two shells: a narrower dark one through the waterline, the full one above it flaring out to the deck."""
    plan = hull_plan(L, W)
    B.solid(lower, scaled(plan, 0.97, 0.9), -0.6, low + 0.05)
    B.solid(upper, plan, low, high)


def glazed_deck(B, u0, u1, hw, z0, z1, role='boatw', pitch=2.4):
    """A cabin with its window band set back between white posts, a skirt below and an overhanging roof."""
    B.box('glass', u0 + 0.2, u1 - 0.2, -hw + 0.35, hw - 0.35, z0, z1)
    B.box(role, u0, u1, -hw, hw, z0, z0 + (z1 - z0) * 0.3)
    n = max(2, int((u1 - u0) / pitch))
    for k in range(n + 1):
        u = u0 + 0.15 + (u1 - u0 - 0.3) * k / n
        for v in (-hw + 0.2, hw - 0.2):
            B.box(role, u - 0.17, u + 0.17, v - 0.17, v + 0.17, z0, z1)
    for u in (u0 + 0.15, u1 - 0.15):
        for k in range(1, 4):
            v = -hw + 0.2 + (2 * hw - 0.4) * k / 4
            B.box(role, u - 0.17, u + 0.17, v - 0.17, v + 0.17, z0, z1)
    B.box(role, u0 - 0.35, u1 + 0.35, -hw - 0.3, hw + 0.3, z1, z1 + 0.28)


def wake(B, L, W, length, spread=0.3):
    """A faint matte wake: the churned water behind the stern, two arms opening out from it, a few ripples between them."""
    def half(u):
        return W * 0.42 + spread * (-L / 2 - u)
    for k in range(5):
        u = -L / 2 - 0.6 - k * length * 0.07
        a, b = length * 0.045, W * (0.3 + 0.05 * k)
        B.solid('wake2', [(u + a * math.cos(2 * math.pi * j / 12), b * math.sin(2 * math.pi * j / 12)) for j in range(12)], -0.03,
                0.024 - 0.002 * k)
    for sgn in (-1.0, 1.0):
        for k in range(6):
            ua, ub = -L / 2 - length * k / 6, -L / 2 - length * (k + 0.8) / 6
            w = 0.5 * (1.0 - 0.1 * k)
            B.solid('wake', [(ua, sgn * half(ua) - w), (ub, sgn * half(ub) - w), (ub, sgn * half(ub) + w), (ua, sgn * half(ua) + w)],
                    -0.03, 0.015)
    for k in range(1, 5):
        u = -L / 2 - length * k / 5
        h = half(u)
        for j in range(3):
            v = -h * 0.7 + h * 1.4 * (j + 0.5) / 3
            B.solid('wake', [(u - 0.3, v - h * 0.16), (u + 0.3, v - h * 0.16), (u + 0.3, v + h * 0.16), (u - 0.3, v + h * 0.16)],
                    -0.03, 0.012)


# the white sightseeing boat, two glazed decks and a sun deck, heading downriver
B = Boat(52.0, -50.0, 0.0)
hull(B, 40.0, 8.4, 0.5, 1.7, 'boatw')
B.box('deck', -17.5, 12.0, -3.75, 3.75, 1.65, 1.75)
B.solid('boatw', scaled(bow_plan(40.0, 8.4, 12.0), 0.99, 0.95), 1.65, 2.3)
glazed_deck(B, -16.0, 10.0, 3.6, 1.75, 4.0)
glazed_deck(B, -12.0, 2.0, 3.1, 4.28, 6.2)
B.box('boatw', 2.0, 5.2, -1.5, 1.5, 4.28, 6.8)
B.box('glass', 4.9, 5.35, -1.25, 1.25, 5.3, 6.5)
B.box('boatw', 1.8, 5.5, -1.7, 1.7, 6.8, 7.05)
K.parapet([B.xy(-16.2, -3.85), B.xy(10.2, -3.85), B.xy(10.2, 3.85), B.xy(-16.2, 3.85)], ZW + 4.28, closed=True, h=0.9, spacing=1.2, role='trim')
K.parapet([B.xy(10.2, -3.5), B.xy(16.5, -1.6), B.xy(19.0, 0.0), B.xy(16.5, 1.6), B.xy(10.2, 3.5)], ZW + 1.75, h=0.85, spacing=1.0, role='trim')
for u in (-15.0, -9.0, -3.0):
    B.box('dark', u - 0.4, u + 0.4, -0.4, 0.4, 6.48, 6.9)
wake(B, 40.0, 8.4, 40.0)

# the long barge, its hold under hatch covers, the wheelhouse aft, heading up against the stream
B = Boat(-14.0, -80.0, math.pi)
hull(B, 74.0, 10.8, 0.6, 2.0, 'barge', lower='hulld')
B.box('trim', -35.0, 16.0, -5.0, 5.0, 1.95, 2.1)
B.solid('barge', scaled(bow_plan(74.0, 10.8, 16.0), 0.99, 0.95), 1.95, 3.0)
B.box('hatch', -22.0, 15.0, -4.35, 4.35, 1.95, 2.85)
for k in range(6):
    u0 = -21.4 + k * 6.0 + 0.18
    B.box('hatch', u0, u0 + 5.64, -4.5, 4.5, 2.84, 3.05)
    B.box('hatch', u0 + 0.1, u0 + 5.54, -2.7, 2.7, 3.0, 3.22)
B.box('boatw', -35.0, -25.0, -4.2, 4.2, 1.95, 4.6)
B.box('glass', -34.2, -24.7, -3.9, 3.9, 3.3, 4.3)
for u in (-34.6, -32.2, -29.8, -27.4, -25.15):
    for v in (-4.0, 4.0):
        B.box('boatw', u - 0.2, u + 0.2, v - 0.25, v + 0.25, 3.3, 4.3)
B.box('boatw', -35.3, -24.7, -4.5, 4.5, 4.6, 4.85)
glazed_deck(B, -33.0, -28.0, 2.6, 4.85, 7.1)
for v in (-1.0, 1.0):
    B.box('iron', -31.6, -31.3, v - 0.15, v + 0.15, 7.38, 8.8)
B.box('iron', -31.8, -31.1, -1.6, 1.6, 8.6, 8.8)
B.box('deck', -24.5, -22.5, -2.2, 2.2, 1.95, 2.2)
wake(B, 74.0, 10.8, 24.0, spread=0.2)

# a small motor launch, its cabin forward and the windscreen set in, cutting across
B = Boat(86.0, -62.0, 0.35)
hull(B, 12.0, 3.6, 0.35, 1.1, 'boatw')
B.box('deck', -5.2, 3.0, -1.4, 1.4, 1.05, 1.15)
B.box('boatw', -0.5, 3.0, -1.35, 1.35, 1.1, 2.0)
B.box('glass', 2.7, 3.2, -1.15, 1.15, 2.0, 2.75)
B.box('glass', -0.3, 2.8, -1.2, 1.2, 2.0, 2.75)
for v in (-1.3, 1.3):
    B.box('boatw', -0.5, 3.1, v - 0.12, v + 0.12, 2.0, 2.75)
B.box('boatw', -0.7, 3.3, -1.45, 1.45, 2.75, 2.92)
B.box('hulld', -5.6, -4.8, -1.0, 1.0, 1.1, 1.7)
wake(B, 12.0, 3.6, 22.0, spread=0.32)


# ------------------------------------------------------------------ lamps, trees, statues and people
def lamp(x, y, h=4.8):
    K.box('iron', x - 0.3, y - 0.3, x + 0.3, y + 0.3, -0.05, 0.9)
    K.box('iron', x - 0.09, y - 0.09, x + 0.09, y + 0.09, 0.85, h)
    K.box('iron', x - 0.8, y - 0.06, x + 0.8, y + 0.06, h - 0.35, h - 0.22)
    for sgn in (-1.0, 1.0):
        K.blob('lamp', x + sgn * 0.75, y, h - 0.02, 0.3, 1.3)
    K.blob('iron', x, y, h + 0.12, 0.15, 1.6)


def inside(x, y, m=1.42):
    return math.hypot(x * S, (y - OY) * S) < m


for k in range(-14, 15):
    x = 11.0 * k + 5.5
    if abs(x) > 16.0 and inside(x, -27.3):
        lamp(x, -27.3)
for x in (-137.0, 137.0):
    for y in (12.0, 46.0, 80.0):
        if inside(x, y):
            lamp(x, y)
for x, y in ((-17.0, 104.0), (17.0, 104.0), (-82.0, 132.0), (82.0, 132.0), (-82.0, 170.0), (82.0, 170.0), (-17.0, 152.0), (17.0, 152.0)):
    if inside(x, y):
        lamp(x, y)

CROWNS = [material(f'hpCrown{k}', c, 0.85, vary=v, vary_scale=40.0, bump=0.35, bump_scale=120.0)
          for k, (c, v) in enumerate((('#4f7a34', '#47702f'), ('#5d8a3c', '#547f36'), ('#46702f', '#3f662a')))]
BLOBS = [[], [], []]
TRUNKS = bmesh.new()


def street_tree(x, y, h=9.0, r=3.1):
    ti = rng.randrange(3)
    cz = h - r * 0.95
    BLOBS[ti].append((PL.p(x, y, cz), r * S, rng.uniform(0.74, 0.86)))
    for _ in range(rng.randint(3, 4)):
        a, o = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.45, 0.7) * r
        BLOBS[ti].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), cz - rng.uniform(0.1, 0.45) * r), r * rng.uniform(0.5, 0.68) * S,
                          rng.uniform(0.7, 0.86)))
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=8, radius1=0.26 * S, radius2=0.17 * S, depth=(cz + 0.3) * S,
                          matrix=Matrix.Translation(PL.p(x, y, (cz - 0.3) / 2)))


for k in range(-14, 15):
    x = 11.0 * k
    if abs(x) > 12.0 and inside(x, -23.4, 1.405):
        street_tree(x + rng.uniform(-0.6, 0.6), -23.4, rng.uniform(8.4, 9.8), rng.uniform(2.8, 3.3))
for sx in (-1.0, 1.0):                                      # a row down each end's lawn, following the rim
    for y in (14.0, 28.0, 42.0, 56.0, 70.0, 84.0):
        x = sx * max(141.0, math.sqrt(143.8 ** 2 - (y - OY) ** 2))
        if inside(x, y, 1.41):
            street_tree(x, y + rng.uniform(-0.8, 0.8), rng.uniform(8.0, 9.4), rng.uniform(2.6, 3.0))
for n_, blobs in enumerate(BLOBS):
    if blobs:
        blob_cloud(f'hpStreetTrees{n_}', CROWNS[n_], blobs, subdivisions=2)
finish('hpTrunks', TRUNKS, M['trunk'], smooth_sides=True)


def back_clear(x, y, r):
    xm, ym, rm = x / S, y / S + OY, r / S
    if math.hypot(x, y) + r > 1.4:
        return False
    if ym < 106.0 + rm and abs(xm) < 139.0 + rm:
        return False
    if xm < -136.0 and ym < 106.0 + rm:
        return False
    if abs(xm) < 17.5 + rm or 79.5 - rm < abs(xm) < 84.5 + rm or 150.0 - rm < ym < 155.0 + rm:
        return False
    return True


for k, (x, y, r, cap) in enumerate(((-112.0, 122.0, 15.0, 9), (-72.0, 126.0, 15.0, 9), (-40.0, 134.0, 13.0, 7), (-62.0, 170.0, 18.0, 12),
                                    (-28.0, 182.0, 13.0, 7), (-100.0, 158.0, 11.0, 6), (112.0, 122.0, 15.0, 9), (72.0, 126.0, 15.0, 9),
                                    (40.0, 134.0, 13.0, 7), (62.0, 170.0, 18.0, 12), (28.0, 182.0, 13.0, 7), (100.0, 158.0, 11.0, 6))):
    wood(None, (x * S, (y - OY) * S, r * S), kind='broadleaf', size=0.036, density=1.4, cap=cap, seed=11 + 5 * k, edge=0.15, gaps=0.1,
         colours=('#4f7a34', '#5d8a3c', '#46702f'), avoid=lambda x, y, r: not back_clear(x, y, r))

K.build(ROLES, 'hp')
blob_cloud('hpFinials', GILT, FIN, subdivisions=2)

# the statues: a scanned saint thinned, in pale limestone
_src = import_model('nepomuk', 'hpFigure')
stand_sourced(_src, cut=0.2, turn=0.0, height=S, z=0.0, mat=STATUE, report=False)
_dec = _src.modifiers.new('fewer', 'DECIMATE')
_dec.ratio = 0.025
bpy.context.view_layer.update()
FIG = bpy.data.meshes.new_from_object(_src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
FIG.materials.clear()
FIG.materials.append(STATUE)
bpy.data.objects.remove(_src, do_unlink=True)
for x, y, z, h, facing in STAT:
    ob = bpy.data.objects.new(nm('hpStatue'), FIG)
    hq.COL.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(h, 4)

SPOTS = [(-95.0, -22.0), (-62.0, -25.6), (-30.0, -21.0), (-8.0, -26.5), (22.0, -23.0), (48.0, -25.5), (80.0, -21.5), (110.0, -24.4), (-120.0, -26.0),
         (-40.0, -10.4), (-5.0, -8.6), (6.0, -9.2), (35.0, -10.6), (70.0, -9.4), (-70.0, -10.0), (-110.0, -9.0), (-137.0, 22.0), (-137.5, 62.0),
         (-6.0, YQ - 5.4, -3.06), (4.0, YQ - 6.1, -3.06), (-2.0, YQ - 2.25, -1.70), (-50.0, 160.0), (-88.0, 156.0), (60.0, 152.0)]
K2 = Kit(PL)
K2.people([s_ for s_ in SPOTS if inside(s_[0], s_[1])], PL.people_scale(1.5), seed=1902)

# everything stands on the embankment and the square, LAND over the river
M_ = Matrix.Translation(Vector((0.0, 0.0, LAND * S)))
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = M_ @ ob.matrix_world

render('hungarian-parliament')
