# Castel Nuovo in Naples in the high-quality look (hq.py, parts.py), laid out in metres (the castle drawn
# smaller than it is, its moat narrower): the Maschio Angioino as Alfonso of Aragon rebuilt it, the five
# great round towers of grey piperno ashlar, each on its battered base with the rounded torus moulding where
# the batter meets the shaft, a string course, slits and windows, and the Catalan crown of stepped corbels
# carrying the parapet over the machicolations, with its merlons; the curtain walls of grey tuff between
# them on their own battered feet, with the torus, corbel tables, merlons and cross windows. Squeezed
# between the Torre di Mezzo and the Torre di Guardia, the white marble triumphal arch: the entrance arch
# between paired Corinthian columns on their pedestals, the frieze of Alfonso's triumph, the upper arch
# between its own paired columns, the four niches with the Virtues, the lunette with its reclining river
# gods and St Michael on top. The bridge over the moat to the arch, the moat's lawn and its retaining wall;
# inside, the Palatine Chapel's rose window and lancets and the roofs of the Sala dei Baroni and the east
# range over the walls; the paved Piazza Municipio with palms, lamps and people, holm oaks on the lawns
# round the moat. Turned a little towards the camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P castel-nuovo.py -- castel-nuovo-1024.png 1024 castel-nuovo.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(base=False)
rng = random.Random(1279)
PL = Plan(0.029, origin=(0.0, -1.0))
S = PL.S

M['cnPiperno'] = cavity(ashlar('cnPiperno', '#77726a', '#837e76', '#7e7971', 2.4, 0.95, S, rough=0.85), 0.03, 0.5)
M['cnTuff'] = cavity(ashlar('cnTuff', '#a09580', '#aca18c', '#a69b86', 2.2, 0.9, S, rough=0.88), 0.03, 0.5)
M['cnTrim'] = cavity(material('cnTrim', '#aaa59b', 0.8, vary='#9e998f', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.5)
M['cnMarble'] = cavity(material('cnMarble', '#eeebe3', 0.45, vary='#e4e0d6', vary_scale=12, bump=0.06, bump_scale=200), 0.02, 0.55)
M['cnRelief'] = cavity(material('cnRelief', '#e4e0d5', 0.55, vary='#d6d1c5', vary_scale=40, bump=0.8, bump_scale=60), 0.02, 0.45)
M['cnShade'] = material('cnShade', '#3a342e', 0.9)
M['cnNiche'] = material('cnNiche', '#b3ada1', 0.8)
M['cnGlass'] = material('cnGlass', '#3d4954', 0.3)
M['cnTile'] = material('cnTile', '#b0673f', 0.7, vary='#a05a36', vary_scale=30, bump=0.2, bump_scale=300)
M['cnPave'] = cavity(rubble('cnPave', '#87837c', '#66625c', 0.9, 0.9, S, vary='#79756e', joint=0.05), 0.02, 0.6)
M['cnCourt'] = rubble('cnCourt', '#a59c8b', '#857d6f', 0.9, 0.9, S, vary='#988f7f', joint=0.05)
M['cnLawn'] = material('cnLawn', '#6a9a44', 0.9, vary='#5d8c3b', vary_scale=10, bump=0.35, bump_scale=300)
M['cnMoat'] = material('cnMoat', '#5f8f3e', 0.9, vary='#557f37', vary_scale=10, bump=0.35, bump_scale=300)
M['cnGravel'] = material('cnGravel', '#c8bea8', 0.95, vary='#bab09a', vary_scale=30, bump=0.4, bump_scale=400)
M['cnSoil'] = material('cnSoil', '#6b5640', 0.95, vary='#77614a', vary_scale=12, bump=0.4, bump_scale=120)
M['cnTufoA'] = cavity(banded(material('cnTufoA', '#c2a467', 0.9, vary='#b4965c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['cnTufoB'] = banded(material('cnTufoB', '#a98e5c', 0.92, vary='#9b8153', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)
M['cnIron'] = material('cnIron', '#2b2d2f', 0.5, metallic=0.6)
M['cnLampGlass'] = material('cnLampGlass', '#f4e7c4', 0.3)
M['cnFrond'] = material('cnFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)

TOWERS = [(-30.0, -18.0, 7.4), (-5.0, -20.0, 7.4), (18.5, -20.0, 7.4), (22.0, 22.0, 7.0), (-27.0, 20.0, 7.0)]   # San Giorgio, Mezzo, Guardia, Oro, Beverello
POLY = [(x, y) for x, y, _ in TOWERS]
CENTRE = (-4.0, 1.0)
MOAT = -2.4                 # the moat's floor
WALL = 21.0                 # the curtain walls' walk
AX, AY = (TOWERS[1][0] + TOWERS[2][0]) / 2, -22.0        # the arch's middle, on the curtain's outer face


def make_edges():
    """The polygon's edges with their outward normals (it runs anticlockwise)."""
    out = []
    for k in range(len(POLY)):
        (ax, ay), (bx, by) = POLY[k], POLY[(k + 1) % len(POLY)]
        length = math.hypot(bx - ax, by - ay)
        out.append(((ax, ay), (bx, by), length, (by - ay) / length, -(bx - ax) / length))
    return out


EDGES = make_edges()


def out_of(X, Y):
    """How far outside the castle's polygon a point is (metres, negative inside), the corners rounded."""
    inside = max((X - ax) * nx + (Y - ay) * ny for (ax, ay), _, _, nx, ny in EDGES)
    if inside <= 0.0:
        return inside
    best = 1e9
    for (ax, ay), (bx, by), length, _, _ in EDGES:
        t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / (length * length)))
        best = min(best, math.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)))
    return best


def wall_point(k, t, d):
    """A point t along edge k, d metres out from the polygon's edge, and the edge's normal."""
    (ax, ay), (bx, by), _, nx, ny = EDGES[k]
    return ax + (bx - ax) * t + nx * d, ay + (by - ay) * t + ny * d, nx, ny


# ------------------------------------------------------------------ the ground: the courtyard, the moat round the walls, the piazza and its lawns
def gh(X, Y):
    d = out_of(X, Y)
    if d < 0.3:
        return 0.0
    if d < 14.0:
        return MOAT
    return MOAT * (1.0 - min(1.0, (d - 14.0) / 0.8))


NAMES = ['cnPave', 'cnLawn', 'cnMoat', 'cnCourt', 'cnGravel', 'cnSoil', 'cnTufoA', 'cnTufoB']
PAVE, LAWN, MOATG, COURT, GRAVEL, SOIL, TUFO_A, TUFO_B = range(len(NAMES))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = out_of(X, Y)
    if d < 0.3:
        return COURT
    if d < 15.0:
        return GRAVEL if abs(d - 12.2) < 0.6 else MOATG                # a gravel walk round the moat's floor
    if Y < -33.0 or d < 17.5:
        return PAVE
    return LAWN


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then beds of yellow Neapolitan tuff."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.01:
        return pick(z, 1.0, x, y)
    if z > top - 0.025:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 1.1)
    return TUFO_B if math.sin(u * 90.0) + 0.5 * math.sin(u * 210.0 + 0.7) > 0.7 else TUFO_A


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=360, segs=1000, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the towers
def tower(k, x, y, r):
    lathe(f'tower{k}', M['cnPiperno'], [((r + 1.6) * S, 0.0), ((r + 0.2) * S, 9.6 * S), (r * S, 9.6 * S), (r * S, 28.9 * S)], PL.p(x, y, MOAT - 0.2), segs=72)
    lathe(f'towerTorus{k}', M['cnTrim'], [((r + 0.1) * S, 0.0), ((r + 0.45) * S, 0.12 * S), ((r + 0.6) * S, 0.5 * S), ((r + 0.45) * S, 0.88 * S),
                                          ((r + 0.1) * S, 1.0 * S)], PL.p(x, y, 6.6), segs=72, smooth=True)
    annulus(f'towerCourse{k}', M['cnTrim'], (r + 0.22) * S, (r - 0.5) * S, PL.p(0, 0, 16.6).z, PL.p(0, 0, 17.05).z, segs=72, center=PL.xy(x, y))
    annulus(f'towerParapet{k}', M['cnPiperno'], (r + 0.95) * S, (r - 0.6) * S, PL.p(0, 0, 26.2).z, PL.p(0, 0, 28.7).z, segs=72, center=PL.xy(x, y))
    annulus(f'towerCoping{k}', M['cnTrim'], (r + 1.05) * S, (r - 0.65) * S, PL.p(0, 0, 28.6).z, PL.p(0, 0, 28.8).z, segs=72, center=PL.xy(x, y))
    cylinder(f'towerFloor{k}', M['cnCourt'], (r - 0.62) * S, 0.1 * S, PL.p(x, y, 26.3), segs=48)
    n = 36
    for j in range(n):                                                      # the crown of stepped corbels
        a = 2 * math.pi * (j + 0.5) / n
        c, s_ = math.cos(a), math.sin(a)
        for out, w, z0, z1 in ((0.35, 0.42, 25.0, 25.42), (0.65, 0.46, 25.4, 25.82), (0.9, 0.5, 25.8, 26.25)):
            mid = r - 0.3 + (out + 0.3) / 2
            K.turned_box('piperno', x + mid * c, y + mid * s_, out + 0.3, w, z0, z1, a)
    for j in range(18):                                                     # the merlons
        a = 2 * math.pi * j / 18
        K.turned_box('piperno', x + (r + 0.45) * math.cos(a), y + (r + 0.45) * math.sin(a), 0.9, 1.55, 28.75, 30.1, a)
    face = math.atan2(y - CENTRE[1], x - CENTRE[0])                         # the openings on the tower's outer side
    for j, da in enumerate((-1.2, -0.6, 0.0, 0.6, 1.2)):
        a = face + da
        c, s_ = math.cos(a), math.sin(a)
        K.opening('shade', x + r * c, y + r * s_, 10.5 + (j % 2) * 1.8, 0.35, 2.0, c, s_, 'rect', 0.3)
        if j % 2 == 0:
            K.window(x + r * c, y + r * s_, 19.5, 1.1, 1.8, c, s_, shape='rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.3)


for k, (x, y, r) in enumerate(TOWERS):
    tower(k, x, y, r)


# ------------------------------------------------------------------ the curtain walls: battered feet, the torus, corbel tables, merlons, windows
def curtain(k, skip=()):
    """The curtain along edge k, 4 m thick about the polygon's edge; `skip`, (u0, u1) along it from its
    middle, leaves it open there for the arch, foot and crown."""
    (ax, ay), (bx, by), length, nx, ny = EDGES[k]
    tx, ty = (bx - ax) / length, (by - ay) / length
    K.solid('tuff', [(ax + nx * 2.0, ay + ny * 2.0), (bx + nx * 2.0, by + ny * 2.0), (bx - nx * 2.0, by - ny * 2.0), (ax - nx * 2.0, ay - ny * 2.0)], MOAT - 0.2, WALL)
    mx, my = (ax + bx) / 2 + nx * 2.0, (ay + by) / 2 + ny * 2.0
    spans = [(-length / 2, length / 2)] if not skip else [(-length / 2, skip[0]), (skip[1], length / 2)]
    for u0, u1 in spans:
        cx, cy = mx + tx * (u0 + u1) / 2, my + ty * (u0 + u1) / 2
        K.side_prism('tuff', cx, cy, nx, ny, u1 - u0, [(-0.2, MOAT - 0.2), (1.5, MOAT - 0.2), (0.15, 7.0), (-0.2, 7.0)])
        K.side_prism('trim', cx, cy, nx, ny, u1 - u0, [(-0.1, 6.6), (0.35, 6.72), (0.5, 7.1), (0.35, 7.48), (-0.1, 7.6)])
        lo, hi = max(u0, -length / 2 + 6.0), min(u1, length / 2 - 6.0)
        if hi - lo > 1.0:
            K.side_prism('tuff', mx + tx * (lo + hi) / 2, my + ty * (lo + hi) / 2, nx, ny, hi - lo, [(-0.9, 20.6), (0.85, 20.6), (0.85, 22.6), (-0.9, 22.6)])
            m = int((hi - lo) / 1.3)
            for j in range(m):                                              # the corbels under the parapet, the machicolations between
                u = lo + (j + 0.5) * (hi - lo) / m
                K.side_prism('tuff', mx + tx * u, my + ty * u, nx, ny, 0.46,
                             [(-0.2, 19.3), (0.3, 19.3), (0.3, 19.72), (0.6, 19.72), (0.6, 20.12), (0.82, 20.12), (0.82, 20.65), (-0.2, 20.65)])
            ml, mh = max(lo, -length / 2 + 7.6), min(hi, length / 2 - 7.6)
            K.merlons([(mx + tx * ml + nx * 0.48, my + ty * ml + ny * 0.48), (mx + tx * mh + nx * 0.48, my + ty * mh + ny * 0.48)], 22.6, closed=False,
                      w=1.4, h=1.35, step=2.5, depth=0.8, role='tuff')


GAPS = {1: (-4.6, 4.6)}                                                       # the front curtain opens for the arch
for k in range(len(EDGES)):
    curtain(k, GAPS.get(k, ()))
for k, ts in ((0, (0.36, 0.64)), (4, (0.4, 0.62))):                         # cross windows on the curtains the camera sees
    for t in ts:
        x, y, nx, ny = wall_point(k, t, 2.0)
        for z in (10.0, 15.5):
            K.window(x, y, z, 1.6, 2.4, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True, depth=0.3)


# ------------------------------------------------------------------ the triumphal arch
def arch_relief(role, u0, u1, z0, z1, d1, d0=-0.1):
    K.relief(role, AX, AY, 0.0, -1.0, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def figure(u, z, d, h=1.9):
    """A marble figure: its body and head, standing at the foot z, d out from the arch's face."""
    K.blob('relief', AX + u, AY - d, z + h * 0.36, 0.3 * h / 1.9, 2.3)
    K.blob('relief', AX + u, AY - d, z + h * 0.86, 0.17 * h / 1.9, 1.1)


arch_relief('piperno', -4.4, 4.4, MOAT - 0.2, 0.05, 1.7)                    # the plinth under the arch, down into the moat
arch_relief('marble', -4.3, 4.3, 0.0, 26.0, 0.6)                             # the arch's body against the curtain
K.box('tuff', AX - 4.2, AY + 0.15, AX + 4.2, AY + 3.6, 20.0, 25.9)          # the wall behind it, over the curtain
K.relief('shade', AX, AY, 0.0, -1.0, -0.1, 0.63, window_outline(3.8, 7.8, 'round', steps=16))
K.relief('marble', AX, AY, 0.0, -1.0, -0.1, 1.0, Kit.arch_band(4.9, 8.35, 3.8, 7.8, 'round'))
for s in (-1.0, 1.0):
    arch_relief('marble', s * 2.35, s * 4.15, 0.0, 2.4, 1.65)              # the pedestals
    arch_relief('marble', s * 2.3, s * 4.2, 2.3, 2.55, 1.8)
    for u in (2.82, 3.68):                                                  # the paired Corinthian columns
        column(f'archCol{s:+.0f}{u}', M['cnMarble'], *PL.xy(AX + s * u, AY - 1.2), PL.p(0, 0, 2.55).z, 5.85 * S, 0.3 * S, cap_mat=M['cnRelief'], segs=16)
    figure(s * 2.15, 6.9, 0.95, 1.2)                                        # the victories in the spandrels
arch_relief('marble', -4.3, 4.3, 8.4, 9.4, 1.75)                              # the entablature and its cornice
arch_relief('marble', -4.4, 4.4, 9.4, 9.9, 1.95)
arch_relief('relief', -4.1, 4.1, 9.9, 12.5, 0.95)                             # the frieze of the triumph
for j in range(13):
    u = -3.6 + 0.6 * j
    if abs(u) > 0.5:
        figure(u, 10.3, 1.05, 1.7)
K.box('marble', AX - 0.6, AY - 1.35, AX + 0.6, AY - 0.9, 10.3, 11.6)         # the triumphal car
arch_relief('marble', -4.4, 4.4, 12.5, 13.1, 1.4)
K.relief('shade', AX, AY, 0.0, -1.0, -0.1, 0.63, [(u, 13.4 + z) for u, z in window_outline(3.0, 5.2, 'round', steps=16)])
K.relief('marble', AX, AY, 0.0, -1.0, -0.1, 0.9, [(u, 13.4 + z) for u, z in Kit.arch_band(3.8, 5.6, 3.0, 5.2, 'round')])
figure(0.0, 13.5, 0.7, 2.6)                                                   # Alfonso enthroned in the upper arch
for s in (-1.0, 1.0):
    arch_relief('marble', s * 1.95, s * 3.5, 13.1, 13.6, 1.25)
    for u in (2.25, 3.05):
        column(f'archColUp{s:+.0f}{u}', M['cnMarble'], *PL.xy(AX + s * u, AY - 0.95), PL.p(0, 0, 13.6).z, 4.3 * S, 0.24 * S, cap_mat=M['cnRelief'], segs=14)
arch_relief('marble', -4.0, 4.0, 17.9, 18.9, 1.35)
arch_relief('marble', -4.1, 4.1, 18.9, 19.3, 1.5)
for u in (-2.85, -0.95, 0.95, 2.85):                                          # the niches with the Virtues
    K.relief('niche', AX, AY, 0.0, -1.0, -0.1, 0.64, [(u + p, 19.6 + q) for p, q in window_outline(1.1, 2.7, 'round', steps=12)])
    figure(u, 19.65, 0.85, 2.2)
arch_relief('marble', -4.2, 4.2, 22.5, 23.2, 1.2)
LUNETTE = [(3.6 * math.cos(math.pi * k / 24), 23.2 + 3.6 * math.sin(math.pi * k / 24)) for k in range(25)]
K.relief('marble', AX, AY, 0.0, -1.0, -0.1, 0.8, LUNETTE)
K.relief('marble', AX, AY, 0.0, -1.0, -0.1, 1.1, [(4.0 * math.cos(math.pi * k / 24), 23.2 + 4.0 * math.sin(math.pi * k / 24)) for k in range(25)]
         + list(reversed(LUNETTE)))
for s in (-1.0, 1.0):                                                         # the river gods reclining in the lunette
    for j in range(5):
        K.blob('relief', AX + s * (0.9 + 0.42 * j), AY - 0.95, 23.55 + 0.12 * (4 - j), 0.27, 0.8)
    K.blob('relief', AX + s * 0.75, AY - 0.95, 24.25, 0.2, 1.0)
K.box('marble', AX - 0.5, AY - 0.7, AX + 0.5, AY - 0.1, 27.0, 27.5)
figure(0.0, 27.5, 0.4, 2.4)                                                   # St Michael and his wings
for s in (-1.0, 1.0):
    K.turned_box('relief', AX + s * 0.45, AY - 0.25, 0.7, 0.12, 28.4, 29.9, s * 0.35)


# ------------------------------------------------------------------ the bridge over the moat, the moat's retaining wall
def at_x(p, q, x):
    return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0])


BX0, BX1 = AX - 3.0, AX + 3.0
K.box('trim', BX0, -37.0, BX1, -22.3, MOAT - 0.2, 0.15)
for x in (BX0 + 0.02, BX1 - 0.52):
    K.box('tuff', x, -37.0, x + 0.5, -23.4, 0.12, 1.2)
for x, nx in ((BX0, -1.0), (BX1, 1.0)):
    for y in (-32.4, -28.6, -24.8):
        K.opening('shade', x, y, MOAT, 3.0, 2.0, nx, 0.0, 'round', 0.3)
COUNTER_IN, COUNTER_OUT = offset_outline(POLY, 13.8), offset_outline(POLY, 15.2)
for k in range(len(POLY)):
    j = (k + 1) % len(POLY)
    if k == 1:                                                                # the front: open where the bridge crosses
        a, b, c, d = COUNTER_IN[k], COUNTER_IN[j], COUNTER_OUT[j], COUNTER_OUT[k]
        xa, xb = BX0 - 0.05, BX1 + 0.05
        pieces = [[a, (xa, at_x(a, b, xa)), (xa, at_x(d, c, xa)), d], [(xb, at_x(a, b, xb)), b, c, (xb, at_x(d, c, xb))]]
    else:
        pieces = [[COUNTER_IN[k], COUNTER_IN[j], COUNTER_OUT[j], COUNTER_OUT[k]]]
    for quad in pieces:
        K.clipped('tuff', quad, MOAT - 0.2, 0.5, margin=0.008)


# ------------------------------------------------------------------ inside: the Palatine Chapel, the Sala dei Baroni, the east range
CX0, CX1, CY0, CY1 = -21.0, -10.0, -6.0, 9.0
K.box('tuff', CX0, CY0, CX1, CY1, -0.2, 24.0)
K.cornice('trim', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], 24.0, out=0.3, h=0.6)
(TX0, TY0), (TX1, TY1) = PL.xy(CX0, CY0), PL.xy(CX1, CY1)
gable_roof('chapelRoof', M['cnTile'], TX0, TX1, TY0, TY1, PL.p(0, 0, 23.95).z, 5.5 * S, over=0.4 * S, along='y')
K.prism_y('tuff', CY0 - 0.7, CY0 + 0.1, [(CX0 - 0.5, 23.4), (CX1 + 0.5, 23.4), ((CX0 + CX1) / 2, 30.2)])        # the stone gable over the front
K.rose((CX0 + CX1) / 2, CY0, 20.6, 1.6, 0.0, -1.0, M['cnTrim'], M['cnGlass'], spokes=12, name='chapelRose')
for y in (-2.0, 2.5, 7.0):                                                    # the lancets down its side
    K.window(CX0, y, 13.0, 1.4, 7.0, -1.0, 0.0, shape='pointed', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
SALA = [(-8.0, 8.0), (14.0, 8.0), (14.0, 19.2), (-8.0, 19.2)]
K.solid('tuff', SALA, -0.2, 20.0)                                             # the Sala dei Baroni, its terrace and parapet
K.cornice('trim', SALA, 20.0, out=0.4, h=0.7)
K.band('tuff', offset_outline(SALA, 0.05), 19.9, 21.1, -0.65)
for x in (-3.5, 1.5, 6.5, 11.0):
    K.window(x, 8.0, 12.0, 1.8, 3.2, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
EAST = [(10.0, -13.0), (17.6, -13.0), (17.6, 6.0), (10.0, 6.0)]
K.solid('tuff', EAST, -0.2, 15.0)                                             # the east range, its terrace and parapet
K.cornice('trim', EAST, 15.0, out=0.4, h=0.7)
K.band('tuff', offset_outline(EAST, 0.05), 14.9, 16.0, -0.65)
for y in (-9.0, -3.5, 2.0):
    K.window(10.0, y, 8.5, 1.3, 2.2, -1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True, depth=0.3)


# ------------------------------------------------------------------ the piazza and the lawns: palms, holm oaks, lamps, people
for k, (x, y) in enumerate(((-22.0, -40.0), (-12.0, -42.0), (-2.0, -44.0), (18.0, -41.0), (27.0, -39.0))):
    if PL.r(x, y) < PL.reach - 4.0:
        K.palm(x, y, 11.0, name=f'palm{k}')
oaks = []
for _ in range(900):
    x, y = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    rr = rng.uniform(2.6, 3.4)
    if (PL.r(x, y) < PL.reach - rr - 0.6 and out_of(x, y) > 17.5 + rr * 0.4 and y > -33.0
            and all(math.hypot(x - ox, y - oy) > rr + orr + 0.8 for ox, oy, orr in oaks)):
        oaks.append((x, y, rr))
for k, (x, y, rr) in enumerate(oaks):
    tree(f'oak{k}', *PL.xy(x, y), h=rr * 2.6 * S, r=rr * S, mat='leafDark', z=PL.p(0, 0, 0).z)
for x, y in ((BX0 - 1.2, -38.0), (BX1 + 1.2, -38.0), (-9.0, -39.0), (-27.0, -36.5), (24.0, -37.5)):
    K.lamp(x, y, 4.6, 'iron')
K.people([(AX + rng.uniform(-2.0, 2.0), rng.uniform(-36.0, -24.5), 0.15) for _ in range(5)]
         + [(rng.uniform(-28.0, 28.0), rng.uniform(-48.0, -38.0)) for _ in range(14)]
         + [(rng.uniform(-18.0, -8.0), -31.4, MOAT) for _ in range(3)]
         + [(rng.uniform(-6.0, 8.0), rng.uniform(-12.0, 4.0)) for _ in range(5)], PL.people_scale(), seed=1279)

K.build({'piperno': M['cnPiperno'], 'tuff': M['cnTuff'], 'trim': M['cnTrim'], 'marble': M['cnMarble'], 'relief': M['cnRelief'], 'shade': M['cnShade'],
         'niche': M['cnNiche'], 'glass': M['cnGlass'], 'roof': M['cnTile'], 'iron': M['cnIron'], 'lampGlass': M['cnLampGlass'], 'palm': M['cnFrond']})
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('castel-nuovo')
