# The Temple of Apollo Epikourios at Bassae, Greece, in the high-quality look (hq.py, parts.py), laid out
# in metres, drawn open as it stands, without the tent over it. Its three steps; the peristyle of six by
# fifteen Doric columns, faceted for their fluting, each with its echinus and abacus; the architrave all
# round, the frieze of triglyphs and plain metopes over it, the cornice, broken off in places; no roof
# and no pediments. Inside, the cella's walls standing to uneven heights, the porches at either end with
# two columns between their antae, the spur walls down the cella's sides ending in half-columns, the
# paving. Column drums and blocks fallen round it. The rocky shelf of the mountain: dry grass, outcrops of
# grey limestone, the ground dropping a little at its front edge and rising gently behind, oaks and low
# scrub, a gravel path, a few visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bassae.py -- bassae-1024.png 1024 bassae.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(930)
PL = Plan(0.062, origin=(0.0, 0.0))
S = PL.S
M['bsStone'] = cavity(ashlar('bsStone', '#c2bcad', '#ece8df', '#b7b1a2', 1.6, 0.7, S), 0.03, 0.45)
M['bsCol'] = cavity(material('bsCol', '#c6c0b1', 0.7, vary='#b8b2a3', vary_scale=24, bump=0.25, bump_scale=160), 0.03, 0.45)
M['bsDark'] = cavity(material('bsDark', '#a59f91', 0.75, vary='#989284', vary_scale=24, bump=0.25, bump_scale=160), 0.02, 0.4)
M['bsGrass'] = material('bsGrass', '#a7a76a', 0.92, vary='#97985c', vary_scale=8, bump=0.5, bump_scale=300)
M['bsRockGround'] = material('bsRockGround', '#a09a8b', 0.9, vary='#8f8979', vary_scale=10, bump=0.7, bump_scale=200)
M['bsGravel'] = material('bsGravel', '#d3c9b2', 0.95, vary='#c5baa1', vary_scale=40, bump=0.5, bump_scale=500)
M['bsPave'] = cavity(ashlar('bsPave', '#b9b2a2', '#e4dfd4', '#aea797', 1.4, 0.9, S), 0.02, 0.4)
M['bsRock'] = material('bsRock', '#8c8679', 0.9, vary='#7a7467', vary_scale=6, bump=0.6, bump_scale=60)
Z0 = 0.05
SX, SY = 17.5, 6.25                              # the outer columns' middles
STEP = 0.35


def gh(x, y):
    """The shelf: flat round the temple, dropping a little at its front edge, rising gently behind."""
    h = 0.0
    if y < -12.0:
        h -= 1.2 * min(1.0, (-12.0 - y) / 8.0) ** 1.5
    if y > 11.0:
        h += 1.6 * min(1.0, (y - 11.0) / 10.0)
    return h + 0.12 * math.sin(x * 0.35) * math.sin(y * 0.31 + 0.6)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if my < -9.0 and abs(mx - (-8.0 + 0.45 * (my + 9.5))) < 1.1:
        return 2
    if nz < 0.93 or (0.5 + 0.5 * math.sin(mx * 0.9 + 1.3) * math.sin(my * 0.8)) > 0.86:
        return 1
    return 0


land = ground_tile(lambda x, y: (Z0 + gh(x / S + PL.ox, y / S + PL.oy)) * S, [M['bsGrass'], M['bsRockGround'], M['bsGravel']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the steps and the stylobate
for k in range(3):
    o = 1.0 + 0.4 * (2 - k)
    K.box('stone', -SX - o, -SY - o, SX + o, SY + o, -0.5, Z0 + STEP * (k + 1))
FLOOR = Z0 + 3 * STEP

# ------------------------------------------------------------------ the Doric columns: faceted shafts, echinus, abacus
COL_H = 6.0
PROFILE = [(0.0, 0.0), (0.56, 0.0), (0.55, 1.5), (0.52, 3.5), (0.46, COL_H - 0.6), (0.44, COL_H - 0.5), (0.62, COL_H - 0.3), (0.64, COL_H - 0.25), (0.0, COL_H - 0.25)]
spots = [(SX * (2 * i / 14 - 1), -SY) for i in range(15)] + [(SX * (2 * i / 14 - 1), SY) for i in range(15)]
spots += [(-SX, SY * (2 * j / 5 - 1)) for j in range(1, 5)] + [(SX, SY * (2 * j / 5 - 1)) for j in range(1, 5)]
for x, y in ((-13.2, -1.3), (-13.2, 1.3), (13.2, -1.3), (13.2, 1.3)):     # the porches' columns between the antae
    spots.append((x, y))
for k, (x, y) in enumerate(spots):
    lathe(f'col{k}', M['bsCol'], [(r * S, z * S) for r, z in PROFILE], PL.p(x, y, FLOOR - 0.05), segs=20)
    K.box('stone', x - 0.72, y - 0.72, x + 0.72, y + 0.72, FLOOR + COL_H - 0.27, FLOOR + COL_H)

# ------------------------------------------------------------------ the entablature: architrave, triglyph frieze, cornice broken in places
TOP = FLOOR + COL_H
INNER = rect(-SX + 0.6, -SY + 0.6, SX - 0.6, SY - 0.6)
K.band('stone', INNER, TOP, TOP + 1.05, 1.2)
K.band('dark', INNER, TOP + 1.0, TOP + 1.12, 1.25)
FRONT_SPANS = ((-SX - 0.6, -17.0), (-12.5, 4.0), (9.5, SX + 0.6))      # where the frieze and cornice still stand on the long sides
BACK_SPANS = ((-SX - 0.6, -6.0), (-1.5, SX + 0.6))
for spans, y0 in ((FRONT_SPANS, -SY - 0.6), (BACK_SPANS, SY - 0.6)):
    for a, b in spans:
        K.box('stone', a, y0 + 0.05, b, y0 + 1.15, TOP + 1.1, TOP + 2.05)
        K.box('stone', a - 0.05, y0 - 0.3, b + 0.05, y0 + 1.5, TOP + 2.05, TOP + 2.4)
for a, b in FRONT_SPANS:                                                   # the triglyphs on the front
    n = max(1, int((b - a) / 1.25))
    for i in range(n + 1):
        x = a + 0.35 + (b - a - 0.7) * i / n
        K.box('dark', x - 0.3, -SY - 0.66, x + 0.3, -SY - 0.5, TOP + 1.12, TOP + 2.0)
for x0 in (-SX - 0.6, SX - 0.6):                                           # the short sides, whole
    K.box('stone', x0 + 0.05, -SY - 0.55, x0 + 1.15, SY + 0.55, TOP + 1.1, TOP + 2.05)
    K.box('stone', x0 - 0.3, -SY - 0.85, x0 + 1.5, SY + 0.85, TOP + 2.05, TOP + 2.45)
for j in range(11):
    y = -SY - 0.25 + (2 * SY + 0.5) * j / 10
    K.box('dark', -SX - 0.66, y - 0.3, -SX - 0.5, y + 0.3, TOP + 1.12, TOP + 2.0)

# ------------------------------------------------------------------ the cella: walls to uneven heights, antae, spur walls with half-columns, paving
CX, CY = 14.0, 3.8
K.box('pave', -CX, -CY, CX, CY, FLOOR - 0.3, FLOOR + 0.06)
for x0, x1, h in ((-12.8, -6.0, 4.6), (-6.0, 1.5, 3.4), (1.5, 9.0, 4.2), (9.0, 12.8, 2.6)):
    K.box('stone', x0, -CY, x1, -CY + 0.8, FLOOR, FLOOR + h)
for x0, x1, h in ((-12.8, -4.0, 3.8), (-4.0, 4.5, 4.8), (4.5, 12.8, 3.2)):
    K.box('stone', x0, CY - 0.8, x1, CY, FLOOR, FLOOR + h)
for x, h in ((-10.4, 4.2), (8.6, 3.6), (4.2, 2.4)):                       # the cross walls of the porches and the adyton
    K.box('stone', x - 0.4, -CY + 0.8, x + 0.4, CY - 0.8, FLOOR, FLOOR + h)
K.opening('shadow', -10.8, 0.0, FLOOR, 2.0, 3.0, -1.0, 0.0, 'rect', 0.2)
for x in (-12.8, 12.8):                                                    # the antae
    for y in (-CY + 0.45, CY - 0.45):
        K.box('stone', x - 0.55, y - 0.5, x + 0.55, y + 0.5, FLOOR, FLOOR + 5.0)
for i in range(5):                                                         # the spur walls and their half-columns
    x = -8.4 + 2.4 * i
    h = 3.2 - 0.3 * (i % 2)
    for y0, y1, ye in ((-CY + 0.8, -CY + 1.9, -CY + 2.05), (CY - 1.9, CY - 0.8, CY - 2.05)):
        K.box('stone', x - 0.25, y0, x + 0.25, y1, FLOOR, FLOOR + h)
        cylinder(f'halfCol{i}{ye:+.0f}', M['bsCol'], 0.34 * S, h * S, PL.p(x, ye, FLOOR), segs=14)

# ------------------------------------------------------------------ drums and blocks fallen round the temple
for k, (x, y, a) in enumerate(((-20.0, -10.5, 0.3), (-18.5, -12.4, 1.2), (12.0, -11.8, 2.0), (19.5, 9.0, 0.7), (-21.0, 8.0, 2.6))):
    rot = Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(f'drum{k}', M['bsCol'], 0.52 * S, 1.0 * S, (0, 0, 0), segs=20, matrix=Matrix.Translation(PL.p(x, y, Z0 + gh(x, y) + 0.45)) @ rot)
for x, y, w, d, h, a in ((-16.0, -12.6, 1.4, 0.8, 0.55, 0.2), (15.5, -12.2, 1.2, 0.9, 0.6, 1.1), (-21.5, 2.0, 1.5, 0.7, 0.5, 0.6), (21.5, -3.5, 1.3, 0.8, 0.6, 2.2),
                          (18.5, 11.5, 1.6, 0.9, 0.5, 0.4)):
    z = Z0 + gh(x, y)
    K.turned_box('stone', x, y, w, d, z - 0.2, z + h, a)

# ------------------------------------------------------------------ the rocky shelf: outcrops, oaks, scrub, visitors
rocks = []
for cx, cy, n, spread in ((-17.0, -17.5, 7, 3.5), (10.0, -18.0, 8, 4.0), (19.5, -12.0, 5, 2.5), (-21.5, 13.0, 6, 3.0), (6.0, 17.5, 6, 3.5), (21.0, 4.0, 4, 2.0)):
    for _ in range(n):
        x, y = cx + rng.uniform(-spread, spread), cy + rng.uniform(-spread * 0.6, spread * 0.6)
        if PL.r(x, y) < PL.reach - 1.6:
            rocks.append((PL.p(x, y, Z0 + gh(x, y)), rng.uniform(0.9, 1.9) * S, rng.uniform(0.4, 0.6)))
blob_cloud('outcrops', M['bsRock'], rocks)
for k, (x, y, h, r) in enumerate(((-20.0, -4.5, 7.0, 2.6), (18.5, -9.5, 6.5, 2.2), (-14.0, 15.5, 7.5, 2.8), (15.0, 15.0, 7.0, 2.6), (-7.0, -19.0, 5.5, 2.2))):
    tree(f'oak{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='leafDark', z=PL.p(0, 0, Z0 + gh(x, y)).z)
scrub = []
for _ in range(40):
    x, y = rng.uniform(-23.0, 23.0), rng.uniform(-21.0, 20.0)
    if (abs(x) > SX + 3.0 or abs(y) > SY + 3.5) and PL.r(x, y) < PL.reach - 1.2:
        scrub.append((PL.p(x, y, Z0 + gh(x, y) + 0.1), rng.uniform(0.35, 0.6) * S, 0.6))
blob_cloud('scrub', M['leafDark'], scrub)
SPOTS = [(-8.0, -9.4), (-3.5, -10.6), (5.0, -9.6), (-12.0, -14.5)]
K.people([(x, y, Z0 + gh(x, y)) for x, y in SPOTS] + [(-5.0, 0.0, FLOOR + 0.06)], PL.people_scale(), seed=930)
K.build({'stone': M['bsStone'], 'dark': M['bsDark'], 'pave': M['bsPave'], 'shadow': M['shadow']})

# turned so the temple's long side faces the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bassae')
