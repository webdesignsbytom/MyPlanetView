# Philippi in the high-quality look (hq.py, parts.py), laid out in metres: the ruins of Basilica B, the
# great domed church of the 540s that was never finished, standing for the ancient city, with the Roman
# forum before it across a paved street. The basilica's walls of rubble stone banded with brick standing
# to ragged heights round the narthex, the aisles and the apse with its windows; the four great piers of
# the domed bay with their impost mouldings, the arch still standing across the nave to the apse and the
# springers of the fallen arches along the sides; the nave's colonnades on their stylobates, a few
# shafts standing and capitals lying in the grass, the marble paving of the floor, the bema, the
# narthex doors. Before it the street, and the forum's marble paving with the row of Corinthian
# columns standing on its north side under their architrave, the podia of its temples at the ends, the
# steps down into it. Dry grass rising to the acropolis's foot, olive trees and cypresses, a path, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P philippi.py -- philippi-1024.png 1024 philippi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(540)
PL = Plan(0.042, origin=(-4.5, -8.0))
S = PL.S
XN, XW, XD, XA = -30.0, -24.0, -3.0, 13.0           # the narthex's front, the nave's west wall, the domed bay's west and east piers (the apse's chord)
NW, AW = 7.0, 14.0                                    # the nave's and the aisles' half widths
FY0, FY1 = -32.5, -21.0                               # the forum's south and north edges (drawn shallower than it is)
FX0, FX1 = -26.0, 19.5                                # and its west and east ends
RY0, RY1 = -20.0, -16.5                               # the paved street

def tops_plain(mat, colour):
    """Gives a material's upward faces one plain colour (the broken tops of banded walls stay stone, not brick)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo, sep, cmp, mix = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMath'), n.new('ShaderNodeMix')
    cmp.operation = 'GREATER_THAN'
    cmp.inputs[1].default_value = 0.6
    mix.data_type = 'RGBA'
    l.new(geo.outputs['Normal'], sep.inputs[0])
    l.new(sep.outputs['Z'], cmp.inputs[0])
    l.new(cmp.outputs[0], mix.inputs['Factor'])
    l.new(src, mix.inputs[6])
    mix.inputs[7].default_value = lin(colour)
    l.new(mix.outputs[2], base)
    return mat


M['phRuin'] = cavity(tops_plain(banded(striped('phRuin', ['#c4b69c', '#bbac91', '#c4b69c', '#b8a98d', '#a4825f'], 'Z', 0.314 / (1.4 * S), rough=0.85), 'Z',
                                       0.314 / (0.35 * S), strength=0.25), '#c1b398'), 0.04, 0.4)      # rubble banded with muted brown brick
M['phStone'] = cavity(ashlar('phStone', '#d2c6ae', '#ab9f88', '#c7bba2', 1.0, 0.5, S), 0.02, 0.5)
M['phMarble'] = cavity(material('phMarble', '#eee8dc', 0.45, vary='#e2dacb', vary_scale=18, bump=0.08, bump_scale=120), 0.02, 0.5)
M['phFloor'] = ashlar('phFloor', '#e2dccf', '#bdb5a5', '#d8d1c2', 1.2, 0.9, S)
M['phRoad'] = ashlar('phRoad', '#a9a196', '#857e74', '#9e968a', 1.1, 0.8, S)
M['phGrass'] = material('phGrass', '#b8ad6a', 0.95, vary='#a69c5c', vary_scale=12, bump=0.35, bump_scale=200)
M['phGreen'] = material('phGreen', '#8f9e55', 0.95, vary='#7f8f4b', vary_scale=12, bump=0.35, bump_scale=200)
M['phPath'] = material('phPath', '#d6c9a8', 0.95, vary='#cbbd99', vary_scale=60, bump=0.3, bump_scale=300)
M['phShade'] = material('phShade', '#3a3129', 0.85)
M['phOlive'] = material('phOlive', '#76845a', 0.8, vary='#8a966c', vary_scale=30, bump=0.4, bump_scale=200)
M['phCypress'] = material('phCypress', '#3d5233', 0.85, vary='#33462b', vary_scale=40, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the ground: dry grass, the basilica's and the forum's paving, the street, the path
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def height_m(X, Y):
    """Flat, rising gently at the back towards the acropolis's foot."""
    t = min(1.0, max(0.0, (Y - 17.0) / 18.0))
    return 2.4 * t * t


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if XN - 0.7 < X < XA and -AW - 0.6 < Y < AW + 0.6 or math.hypot(X - XA, Y) < NW + 1.0 and X > XA:
        return 1
    if RY0 < Y < RY1:
        return 2
    if FX0 - 0.5 < X < FX1 + 0.5 and FY0 < Y < FY1 + 0.5:
        return 1
    if abs(Y) < 1.3 and X < XN or abs(X - (XN + 1.0)) < 1.2 and Y < RY0 and not FY0 < Y < FY1 + 0.5:
        return 3
    return 4 if math.sin(X * 0.23) + math.sin(Y * 0.19 + X * 0.07) > 1.2 else 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['phGrass'], M['phFloor'], M['phRoad'], M['phPath'], M['phGreen']], pick, rings=320, segs=960,
                   side=lambda z, x, y: 3 if pick(z, 1.0, x, y) in (1, 2) else pick(z, 1.0, x, y))   # the paving's edge shows the earth under it, not a wall
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ruin(ax, ay, bx, by, thick, low, high, gaps=()):
    """A ruined wall from a to b in one piece, its top broken to a ragged line between low and high,
    rising and falling as the masonry has fallen away; open where a gap (from, to metres along it) is."""
    length = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    n = max(2, round(length / 0.7))
    phase = rng.uniform(0.0, 6.0)
    tops = []
    for k in range(n + 1):
        wave = 0.5 + 0.35 * math.sin(phase + k * 0.45) + 0.15 * math.sin(phase * 2.0 + k * 1.3)
        tops.append((length * k / n, low + (high - low) * wave + rng.uniform(-0.25, 0.25)))

    def top_at(u):
        k = min(n - 1, int(u / length * n))
        (u0, h0), (u1, h1) = tops[k], tops[k + 1]
        return h0 + (h1 - h0) * (u - u0) / (u1 - u0)

    cuts = [0.0] + [g for gap in gaps for g in gap] + [length]
    for u0, u1 in zip(cuts[::2], cuts[1::2]):
        top = [(u0, top_at(u0))]
        for u, h in tops:
            if u0 < u < u1:
                top += [(max(u0, u - 0.22), top[-1][1]), (u, h)]           # a short ledge, then the broken slope up or down
        top.append((u1, top_at(u1)))
        K.relief('ruin', ax, ay, dy, -dx, -thick / 2, thick / 2, [(u0, -0.3), (u1, -0.3)] + top[::-1])


def ragged_arc(cx, cy, r0, r1, a0, a1, n, height):
    """A curved ruined wall between radii r0 and r1 from angle a0 to a1, standing to height(t) (t 0 to 1 along it)."""
    bm, ring = K.bm('ruin'), []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        h = height(i / n)
        c, s_ = math.cos(a), math.sin(a)
        ring.append([bm.verts.new(PL.p(cx + r * c, cy + r * s_, z)) for r, z in ((r0, -0.3), (r1, -0.3), (r1, h), (r0, h))])
    for i in range(n):
        for j in range(4):
            bm.faces.new((ring[i][j], ring[i][(j + 1) % 4], ring[i + 1][(j + 1) % 4], ring[i + 1][j]))
    bm.faces.new(ring[0])
    bm.faces.new(ring[-1][::-1])


def arch(x, y, nx, ny, half, spring, thick, depth, a0=0.0, a1=180.0, role='ruin'):
    """A round arch, or its part from a0 to a1 degrees (0 at u's plus end), across a wall facing (nx, ny):
    `half` its inner half span, springing at `spring`."""
    angles = [math.radians(a0 + (a1 - a0) * k / 16) for k in range(17)]
    pts = [(math.cos(a) * (half + thick), spring + math.sin(a) * (half + thick)) for a in angles]
    pts += [(math.cos(a) * half, spring + math.sin(a) * half) for a in reversed(angles)]
    K.relief(role, x, y, nx, ny, -depth / 2, depth / 2, pts)


# ------------------------------------------------------------------ the basilica's walls: the narthex, the aisles, the apse
ruin(XN, -AW - 0.6, XN, AW + 0.6, 1.3, 3.5, 7.5, gaps=((AW + 0.6 - 1.7, AW + 0.6 + 1.7),))       # the narthex's west front and its door
for s in (-1, 1):
    ruin(XN, s * AW, XA + 0.6, s * AW, 1.2, 1.2, 5.5)                    # the aisles' outer walls
    ruin(XA, s * AW, XA, s * NW, 1.2, 2.5, 6.0)                           # the east walls either side of the apse
    K.box('marble', XN - 0.8, s * 1.7 - 0.25, XN + 0.8, s * 1.7 + 0.25, -0.3, 3.6)      # the door's jambs
    K.box('marble', XW - 0.7, s * 1.6 - 0.25, XW + 0.7, s * 1.6 + 0.25, -0.3, 3.4)
ruin(XW, -AW + 0.6, XW, -1.8, 1.1, 2.0, 5.0)                             # the narthex's inner wall, its middle door
ruin(XW, 1.8, XW, AW - 0.6, 1.1, 2.0, 5.0)
K.box('marble', XW - 0.8, -2.1, XW + 0.8, 2.1, 3.4, 3.9)                  # the inner door's lintel, still in place
APSE = [rng.uniform(-0.35, 0.35) for _ in range(41)]                      # the apse, standing higher at its middle
ragged_arc(XA, 0.0, NW, NW + 1.2, -math.pi / 2, math.pi / 2, 40, lambda t: 3.0 + 3.5 * math.sin(math.pi * t) + APSE[round(t * 40)])
for a in (-38.0, 0.0, 38.0):                                              # its windows
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    K.opening('shade', XA + (NW + 0.6) * c, (NW + 0.6) * s_, 2.2, 1.2, 2.2, c, s_, 'round', 1.4)
K.solid('marble', [(XA - 0.3, -NW + 0.1)] + [(XA + (NW - 0.1) * math.cos(a), (NW - 0.1) * math.sin(a)) for a in [-math.pi / 2 + math.pi * k / 16 for k in range(17)]]
        + [(XA - 0.3, NW - 0.1)], -0.3, 0.55)                             # the bema's floor, a step up
for k in range(5):                                                        # the synthronon's benches round the apse
    r = NW - 0.1 - 0.55 * (k + 1)
    K.solid('stone', [(XA + 2.0 + r * math.cos(a), r * math.sin(a)) for a in [-math.pi / 2.6 + math.pi / 1.3 * j / 12 for j in range(13)]]
            + [(XA + 2.0 + (r + 0.55) * math.cos(a), (r + 0.55) * math.sin(a)) for a in [math.pi / 2.6 - math.pi / 1.3 * j / 12 for j in range(13)]], 0.4, 1.15 - 0.12 * k)

# ------------------------------------------------------------------ the domed bay's four great piers, the standing arch, the fallen arches' springers
PH = 12.5
for x in (XD, XA):
    for s in (-1, 1):
        y0, y1 = sorted((s * (NW - 1.5), s * (NW + 1.5)))
        top = PH if x == XA else PH - 1.5 + s * 0.8
        K.box('ruin', x - 1.6, y0, x + 1.6, y1, -0.3, top)
        ring = [(x - 1.6, y0), (x + 1.6, y0), (x + 1.6, y1), (x - 1.6, y1)]
        K.band('stone', ring, 8.6, 9.2, 0.3)                              # the impost moulding
        K.band('stone', ring, -0.3, 0.9, 0.25)                            # the base
        K.band('stone', ring, 0.85, 1.1, 0.12)
arch(XA, 0.0, 1.0, 0.0, NW - 1.5, 9.2, 1.6, 3.0)                          # the arch across the nave to the apse
arch(XA, 0.0, 1.0, 0.0, NW - 1.5 + 1.6, 9.2, 0.35, 3.2, role='stone')     # its moulded extrados
arch((XD + XA) / 2, -NW, 0.0, -1.0, (XA - XD) / 2 - 1.6, 9.2, 1.5, 2.6, a0=0.0, a1=42.0)      # the fallen side arches' east springers
arch((XD + XA) / 2, NW, 0.0, 1.0, (XA - XD) / 2 - 1.6, 9.2, 1.5, 2.6, a0=145.0, a1=180.0)

# ------------------------------------------------------------------ the nave's colonnades: stylobates, bases, a few shafts standing; capitals and shafts lying
STANDING = {(-1, 1): 5.4, (-1, 2): 2.6, (-1, 4): 4.2, (1, 0): 3.4, (1, 3): 5.8, (1, 5): 2.2}
for s in (-1, 1):
    K.box('marble', XW + 0.5, s * NW - 0.9, XD - 1.6, s * NW + 0.9, -0.3, 0.25)
    for k in range(6):
        x, y = XW + 2.5 + 2.9 * k, s * NW
        K.box('marble', x - 0.65, y - 0.65, x + 0.65, y + 0.65, 0.2, 0.75)
        if (s, k) in STANDING:
            h = STANDING[(s, k)]
            bmesh.ops.create_cone(K.bm('marble'), cap_ends=True, segments=16, radius1=0.36 * S, radius2=0.33 * S, depth=h * S, matrix=Matrix.Translation(PL.p(x, y, 0.75 + h / 2)))
for x, y, a in ((-17.0, 3.5, 0.4), (-9.0, -4.0, 1.2), (-27.0, -9.0, 0.9), (3.0, -10.5, 0.2), (-5.0, 17.5, 0.7), (-12.0, -18.0, 0.5)):
    K.turned_box('marble', x, y, 1.1, 1.1, 0.0, 0.8, a)                   # capitals lying in the grass
    K.turned_box('marble', x, y, 1.45, 1.45, 0.75, 1.0, a)
for k, (x, y, a) in enumerate(((-13.0, 10.5, 0.3), (7.0, 17.5, 1.4), (-20.0, -4.5, 0.1))):          # fallen shafts
    bmesh.ops.create_cone(K.bm('marble'), cap_ends=True, segments=14, radius1=0.35 * S, radius2=0.32 * S, depth=4.4 * S,
                          matrix=Matrix.Translation(PL.p(x, y, 0.33)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
for _ in range(26):                                                       # blocks fallen from the walls
    side = rng.choice((-1, 1))
    x, y = rng.uniform(XN, XA), side * (AW + rng.uniform(1.6, 4.5))
    if PL.r(x, y) < PL.reach - 2.0 and not RY0 - 0.5 < y < RY1 + 0.5:
        K.turned_box('ruin', x, y, rng.uniform(0.8, 1.6), rng.uniform(0.6, 1.0), -0.1, rng.uniform(0.4, 0.8), rng.uniform(0.0, math.pi))

# ------------------------------------------------------------------ the forum: the row of Corinthian columns and its architrave, the temples' podia and their steps
K.box('stone', FX0 - 0.5, FY1 - 0.2, FX1 + 0.5, FY1 + 0.6, -0.3, 0.6)      # the stylobate along its north side
K.box('stone', FX0 - 0.5, FY1 - 1.2, FX1 + 0.5, FY1 + 0.1, -0.3, 0.3)
CX = [FX0 + 3.0 + 3.0 * k for k in range(5)]
for x in CX:
    K.box('marble', x - 0.55, FY1 - 0.35, x + 0.55, FY1 + 0.75, 0.6, 1.1)
    bmesh.ops.create_cone(K.bm('marble'), cap_ends=True, segments=16, radius1=0.42 * S, radius2=0.37 * S, depth=6.4 * S, matrix=Matrix.Translation(PL.p(x, FY1 + 0.2, 4.3)))
    lathe(f'capital{x:+.0f}', M['phMarble'], [(0.37 * S, 0.0), (0.5 * S, 0.5 * S), (0.72 * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(x, FY1 + 0.2, 7.5), segs=12)
    K.box('marble', x - 0.75, FY1 - 0.55, x + 0.75, FY1 + 0.95, 8.5, 8.75)
K.box('marble', CX[0] - 0.9, FY1 - 0.5, CX[2] + 0.9, FY1 + 0.9, 8.75, 9.6)          # the architrave still on three of them
K.box('marble', CX[0] - 1.1, FY1 - 0.75, CX[2] + 1.1, FY1 + 1.15, 9.6, 10.0)
for k in range(13):                                                       # the bases of the rest of the row, fallen
    x = CX[-1] + 3.0 * (k + 1)
    if x < FX1 - 1.0:
        K.box('marble', x - 0.55, FY1 - 0.35, x + 0.55, FY1 + 0.75, 0.6, 1.1 + 0.9 * (k % 4 == 1))
PY0, PY1 = FY0 + 1.5, FY1 - 2.5
for x0, x1, step in ((FX0, FX0 + 6.5, 1.0), (FX1 - 6.5, FX1, -1.0)):            # the temples' podia at its ends
    K.box('stone', x0, PY0, x1, PY1, -0.3, 2.2)
    ring = [(x0, PY0), (x1, PY0), (x1, PY1), (x0, PY1)]
    K.band('marble', ring, 1.95, 2.35, 0.3)
    K.band('marble', ring, -0.3, 0.45, 0.3)
    xf = x1 if step > 0 else x0                                           # its steps down into the forum
    ym = (PY0 + PY1) / 2
    prof = [(xf - step * 0.2, -0.3), (xf + step * 2.0, -0.3)]
    for j in range(4):
        prof += [(xf + step * (2.0 - 0.5 * j), 0.44 * (j + 1)), (xf + step * (1.5 - 0.5 * j), 0.44 * (j + 1))]
    prof += [(xf - step * 0.2, 1.76)]
    K.prism_y('stone', ym - 2.4, ym + 2.4, prof)
    for j in range(3):                                                    # column drums left on the podium
        K.box('marble', x0 + 1.5 + 2.0 * j - 0.45, PY0 + 1.2 - 0.45, x0 + 1.5 + 2.0 * j + 0.45, PY0 + 1.2 + 0.45, 2.3, 2.9 + 0.7 * j)

SX0, SX1 = FX0 + 7.5, FX1 - 7.5                                          # the footings of its south stoa: its bases and its back wall
K.box('stone', SX0, FY0 + 0.4, SX1, FY0 + 2.0, -0.3, 0.35)
for k in range(13):
    x = SX0 + 1.0 + 3.1 * k
    if x < SX1 - 0.8:
        K.box('marble', x - 0.5, FY0 + 0.7, x + 0.5, FY0 + 1.7, 0.3, 0.8 + 1.4 * (k % 5 == 2))
ruin(SX0, FY0 - 1.6, SX1, FY0 - 1.6, 0.9, 0.4, 1.3, gaps=((14.0, 16.0),))
for x in (SX0 + 0.45, SX1 - 0.45):
    ruin(x, FY0 - 1.15, x, FY0 + 0.4, 0.9, 0.4, 1.0)

# ------------------------------------------------------------------ olive trees and cypresses; visitors
for k, (x, y) in enumerate(((-35.5, -8.0), (24.0, -10.0), (-12.0, 20.5), (8.0, 20.5))):
    if PL.r(x, y) < PL.reach - 3.5:
        c = PL.p(x, y, height_m(x, y))
        tree(f'olive{k}', c.x, c.y, h=6.0 * S, r=3.3 * S, mat='phOlive', z=c.z)
for k, (x, y) in enumerate(((-32.0, -17.5), (-30.0, -22.0), (23.0, 6.0), (-1.5, 21.0))):
    if PL.r(x, y) < PL.reach - 2.5:
        lathe(f'cypress{k}', M['phCypress'], [(0.0, 0.0), (1.0 * S, 1.2 * S), (1.15 * S, 3.5 * S), (0.85 * S, 7.5 * S), (0.0, 11.5 * S)],
              PL.p(x, y, height_m(x, y)), segs=12, smooth=True)
for k, (x, y) in enumerate(((-33.5, -26.0), (21.5, -29.0), (24.0, -18.5), (-35.0, 4.5), (17.0, 17.0))):   # dry shrubs
    if PL.r(x, y) < PL.reach - 2.0:
        c = PL.p(x, y, height_m(x, y))
        tree(f'shrub{k}', c.x, c.y, h=1.5 * S, r=1.1 * S, mat='phOlive', z=c.z)
spots = [(rng.uniform(-20.0, 8.0), rng.uniform(-4.5, 4.5)) for _ in range(6)] + [(rng.uniform(-18.0, 12.0), rng.uniform(FY0 + 1.0, FY1 - 3.0)) for _ in range(6)]
spots += [(rng.uniform(-25.0, 18.0), rng.uniform(RY0 + 0.6, RY1 - 0.6)) for _ in range(5)] + [(-34.0, 0.5), (-32.5, -0.6)]
K.people(spots, PL.people_scale(), seed=541)
K.build({'ruin': M['phRuin'], 'stone': M['phStone'], 'marble': M['phMarble'], 'shade': M['phShade']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('philippi')
