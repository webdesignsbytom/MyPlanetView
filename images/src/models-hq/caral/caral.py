# Caral, Peru, in the high-quality look (hq.py, parts.py), laid out in metres: the oldest city of the Americas
# on its desert terrace above the Supe valley, its buildings drawn smaller and nearer each other. The Pyramid
# Mayor: four stepped platforms of stone set in clay, their tops plastered, the steep stair up the middle of
# its front between its side walls; on its summit the rooms round the atrium with its round fire altar. Below
# it the sunken circular plaza, its two rings of wall, its bench, its stairs north and south on the pyramid's
# line. Two smaller stepped pyramids with their stairs, a standing stone before one; the visitors' paths
# lined with stones across the bare desert; the green fields of the valley along the back, huarango trees and
# willows, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P caral.py -- caral-1024.png 1024 caral.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(2600)
PL = Plan(0.05, origin=(0.0, 2.0))
S = PL.S
M['crStone'] = cavity(rubble('crStone', '#cfc6b3', '#8f8370', 0.55, 0.32, S, vary='#b3a990'), 0.03, 0.45)
M['crStoneDark'] = cavity(rubble('crStoneDark', '#a99f8c', '#7d7262', 0.8, 0.45, S, vary='#9a907c'), 0.03, 0.45)
M['crPlaster'] = cavity(material('crPlaster', '#e4dac4', 0.9, vary='#d8cdb5', vary_scale=12, bump=0.3, bump_scale=260), 0.02, 0.4)
M['crSand'] = material('crSand', '#cdb184', 0.95, vary='#c0a477', vary_scale=7, bump=0.5, bump_scale=380)
M['crPath'] = material('crPath', '#e6d9bb', 0.95, vary='#dccfb0', vary_scale=12, bump=0.4, bump_scale=500)
M['crField'] = material('crField', '#86a84e', 0.9, vary='#9bb85a', vary_scale=5, bump=0.4, bump_scale=300)
M['crShrub'] = material('crShrub', '#8d8c58', 0.9, vary='#7e7d4c', vary_scale=20, bump=0.4, bump_scale=200)
M['crFloor'] = material('crFloor', '#dccfb2', 0.95, vary='#d0c2a4', vary_scale=10, bump=0.3, bump_scale=300)
Z0 = 0.05
PC, PR, PD = (0.0, -17.5), 8.1, 1.4          # the sunken plaza: its middle, its outer radius, its depth
PX0, PY0, PX1, PY1 = -15.0, -6.0, 15.0, 22.0  # the Pyramid Mayor's foot
STEP_H, STEP_IN = 3.0, 2.2                    # each platform's height and how far it is set in
TOPZ = 4 * STEP_H
PATHS = [((29.0, -13.0), (PR + 0.8, -17.0), 1.1), ((-PR - 0.8, -17.0), (-12.0, -16.0), 1.1), ((PR * 0.7, -10.0), (16.0, -9.6), 1.0),
         ((-12.0, -16.0), (-30.0, -20.0), 1.1)]


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def field(px, py):
    """The valley's fields along the back and the left."""
    return py > 9.0 + 0.6 * math.sin(px * 0.3) and px < -14.0 + 1.0 * math.sin(py * 0.25)


def gh(px, py):
    """The ground's height in metres: the desert terrace with its faint swells, the fields a little lower,
    the circular plaza sunk into it."""
    if math.hypot(px - PC[0], py - PC[1]) < PR:
        return -PD
    g = 0.15 * math.sin(px * 0.19 + 0.4) * math.sin(py * 0.23)
    return g - (0.25 if field(px, py) else 0.0)


def height(x, y):
    return (Z0 + gh(x / S + PL.ox, y / S + PL.oy)) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if math.hypot(mx - PC[0], my - PC[1]) < PR:
        return 3
    if field(mx, my):
        return 2
    if any(seg_dist(mx, my, *a, *b) < w for a, b, w in PATHS):
        return 1
    return 0


land = ground_tile(height, [M['crSand'], M['crPath'], M['crField'], M['crFloor']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sector(cx, cy, ro, ri, a0, a1, n=4):
    outer = [(cx + ro * math.cos(a0 + (a1 - a0) * k / n), cy + ro * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(cx + ri * math.cos(a0 + (a1 - a0) * k / n), cy + ri * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n, -1, -1)]
    return outer + inner


def ring(cx, cy, ro, ri, z0, z1, gap):
    """A ring of wall round a circle, open north and south for the stairs (gap: half the opening's width)."""
    ga = math.asin(gap / ro)
    for a0, a1 in ((-0.5 * math.pi + ga, 0.5 * math.pi - ga), (0.5 * math.pi + ga, 1.5 * math.pi - ga)):
        for k in range(8):
            K.solid('stone', sector(cx, cy, ro, ri, a0 + (a1 - a0) * k / 8, a0 + (a1 - a0) * (k + 1) / 8 + 0.002), z0, z1)


def stair(x0, x1, ya, yb, za, zb, n, cheeks=0.0):
    """A straight flight of n steps between (ya, za) and (yb, zb), between x0 and x1, its side walls rising
    cheeks above the steps. Each step's block runs on to the flight's top end."""
    if za > zb:
        ya, yb, za, zb = yb, ya, zb, za
    for k in range(n):
        y = ya + (yb - ya) * k / n
        K.box('stone', x0, min(y, yb), x1, max(y, yb), min(za, zb) - 0.3, za + (zb - za) * (k + 1) / n)
        K.box('plaster', x0 + 0.02, y + (yb - ya) / n * 0.55, x1 - 0.02, y + (yb - ya) / n, za + (zb - za) * (k + 1) / n - 0.06,
              za + (zb - za) * (k + 1) / n + 0.02)
    if cheeks:
        for c0, c1 in ((x0 - 0.6, x0), (x1, x1 + 0.6)):
            K.prism_x('stone', c0, c1, [(ya, min(za, zb) - 0.3), (yb, min(za, zb) - 0.3), (yb, zb + cheeks), (ya, za + cheeks)])


def rrect(x0, y0, x1, y1, rc, n=5):
    """A rectangle with rounded corners, anticlockwise from its front right corner (the corners no rounder
    than the rectangle allows)."""
    rc = min(rc, (x1 - x0) / 2 - 0.05, (y1 - y0) / 2 - 0.05)
    pts = []
    for cx, cy, a in ((x1 - rc, y0 + rc, -0.5 * math.pi), (x1 - rc, y1 - rc, 0.0), (x0 + rc, y1 - rc, 0.5 * math.pi), (x0 + rc, y0 + rc, math.pi)):
        pts += [(cx + rc * math.cos(a + 0.5 * math.pi * k / n), cy + rc * math.sin(a + 0.5 * math.pi * k / n)) for k in range(n + 1)]
    return pts


def platforms(x0, y0, x1, y1, n, h, inset, z0=0.0, bat=0.45, rc=1.8):
    """A stepped pyramid: n platforms of stone with rounded corners, their faces battered, a course of
    bigger darker stones at each one's foot, each set in and its top plastered inside a stone rim."""
    for k in range(n):
        i, zb = inset * k, z0 + h * k
        bm = K.bm('stone')

        def loop(j, z):
            return [bm.verts.new(PL.p(x, y, z)) for x, y in rrect(x0 + j, y0 + j, x1 - j, y1 - j, rc)]
        add_prism(bm, loop(i + bat, zb + h), loop(i - bat * 0.6 / h, zb - 0.6))
        K.band('dark', rrect(x0 + i, y0 + i, x1 - i, y1 - i, rc), zb - 0.1, zb + 0.5, 0.06)
        K.solid('plaster', rrect(x0 + i + bat + 0.35, y0 + i + bat + 0.35, x1 - i - bat - 0.35, y1 - i - bat - 0.35, rc - 0.35), zb + h - 0.04, zb + h + 0.03)


def low_walls(segments, z, h, thick=0.7):
    for (ax, ay), (bx, by) in segments:
        K.turned_box('stone', (ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay) + thick, thick, z - 0.2, z + h, math.atan2(by - ay, bx - ax))


# ------------------------------------------------------------------ the Pyramid Mayor: its platforms, its stair, the rooms on its summit
platforms(PX0, PY0, PX1, PY1, 4, STEP_H, STEP_IN)
SX0, SX1 = -2.6, 2.6
stair(SX0, SX1, PY0 - 3.0, PY0 + 3 * STEP_IN + 0.75, 0.0, TOPZ - 0.05, 30, cheeks=0.7)
tx0, ty0, tx1, ty1 = PX0 + 4 * STEP_IN, PY0 + 4 * STEP_IN, PX1 - 4 * STEP_IN, PY1 - 4 * STEP_IN
low_walls([((tx0 + 0.5, ty0 + 0.5), (SX0 - 0.5, ty0 + 0.5)), ((SX1 + 0.5, ty0 + 0.5), (tx1 - 0.5, ty0 + 0.5)),        # the front gallery's wall
           ((tx0 + 0.5, ty0 + 0.5), (tx0 + 0.5, ty1 - 0.5)), ((tx1 - 0.5, ty0 + 0.5), (tx1 - 0.5, ty1 - 0.5)), ((tx0 + 0.5, ty1 - 0.5), (tx1 - 0.5, ty1 - 0.5))],
          TOPZ, 1.3)
AX0, AY0, AX1, AY1 = -3.6, ty0 + 3.0, 3.6, ty1 - 1.6                    # the atrium, its door on the stair's line
low_walls([((AX0, AY0), (-1.0, AY0)), ((1.0, AY0), (AX1, AY0)), ((AX1, AY0), (AX1, AY1)), ((AX1, AY1), (AX0, AY1)), ((AX0, AY1), (AX0, AY0)),
           ((AX0, AY0 + 2.6), (tx0 + 0.5, AY0 + 2.6)), ((AX1, AY0 + 2.6), (tx1 - 0.5, AY0 + 2.6))], TOPZ, 1.5)
K.box('stone', AX0 + 0.4, AY0 + 0.4, AX1 - 0.4, AY1 - 0.4, TOPZ - 0.2, TOPZ + 0.25)
for x, y, nx, ny in ((tx0 + 0.15, (ty0 + AY0) / 2 + 3.0, -1.0, 0.0), (tx1 - 0.15, (ty0 + AY0) / 2 + 3.0, 1.0, 0.0), ((tx0 + AX0) / 2, AY0 + 2.6, 0.0, -1.0),
                   ((tx1 + AX1) / 2, AY0 + 2.6, 0.0, -1.0)):
    K.opening('shadow', x, y, TOPZ, 0.9, 1.25, nx, ny, 'rect', 0.75)
K.box('plaster', AX0 + 0.7, AY0 + 0.7, AX1 - 0.7, AY1 - 0.7, TOPZ + 0.2, TOPZ + 0.28)
hx, hy = 0.0, (AY0 + AY1) / 2
annulus('altarRing', M['crStone'], 1.0 * S, 0.6 * S, PL.p(0, 0, TOPZ + 0.25).z, PL.p(0, 0, TOPZ + 0.75).z, segs=32, center=PL.xy(hx, hy))
cylinder('altarFire', M['shadow'], 0.62 * S, 0.47 * S, PL.p(hx, hy, TOPZ + 0.25), segs=32)
K.box('shadow', hx - 0.15, hy + 0.9, hx + 0.15, AY1 - 0.4, TOPZ + 0.27, TOPZ + 0.3)

# ------------------------------------------------------------------ the sunken circular plaza
ring(PC[0], PC[1], PR, PR - 0.6, -PD - 0.2, 0.4, 1.6)
ring(PC[0], PC[1], PR - 0.6, PR - 1.6, -PD - 0.2, -PD + 0.6, 1.6)
for s in (1.0, -1.0):
    stair(-1.5, 1.5, PC[1] + s * (PR + 0.2), PC[1] + s * (PR - 2.4), 0.05, -PD, 4)

# ------------------------------------------------------------------ the two smaller pyramids, the standing stone
platforms(-23.0, -14.0, -14.0, -5.0, 3, 1.8, 1.2, rc=1.1)
stair(-19.6, -17.4, -16.0, -14.0 + 2 * 1.2 + 0.75, 0.0, 5.35, 12, cheeks=0.5)
platforms(16.0, -8.0, 25.0, 1.0, 3, 1.8, 1.2, rc=1.1)
stair(18.9, 21.1, -10.0, -8.0 + 2 * 1.2 + 0.75, 0.0, 5.35, 12, cheeks=0.5)
K.solid('stone', [(-13.0, -18.2), (-12.2, -18.4), (-12.1, -17.8), (-12.9, -17.6)], -0.3, 2.6)
K.solid('stone', [(-13.0, -18.2), (-12.2, -18.4), (-12.4, -18.0)], 2.6, 3.1)

# ------------------------------------------------------------------ the paths' edging stones
for a, b, w in PATHS:
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    for i in range(int(L / 1.4) + 1):
        t = i / max(1, int(L / 1.4))
        for s in (-1.0, 1.0):
            x, y = a[0] + (b[0] - a[0]) * t + nx * s * (w + 0.15), a[1] + (b[1] - a[1]) * t + ny * s * (w + 0.15)
            if PL.r(x, y) < PL.reach - 1.0 and math.hypot(x - PC[0], y - PC[1]) > PR + 0.5:
                K.blob('pebble', x, y, Z0 + gh(x, y) + 0.05, rng.uniform(0.18, 0.26), 0.6)


placed = 0                                                              # dry shrubs on the desert
while placed < 26:
    x, y = rng.uniform(-28.0, 28.0), rng.uniform(-26.0, 30.0)
    clear = not (PX0 - 2 < x < PX1 + 2 and PY0 - 4 < y < PY1 + 2) and not (-25 < x < -12 and -17 < y < -3) and not (14 < x < 27 and -11 < y < 3)
    if (clear and PL.r(x, y) < PL.reach - 2.0 and math.hypot(x - PC[0], y - PC[1]) > PR + 1.5 and not field(x, y)
            and all(seg_dist(x, y, *a, *b) > w + 0.8 for a, b, w in PATHS)):
        K.blob('shrub', x, y, Z0 + gh(x, y) + 0.15, rng.uniform(0.35, 0.7), 0.7)
        placed += 1


# ------------------------------------------------------------------ huarango trees and willows in the valley, people
def huarango(name, x, y, h, spread, seed):
    """A huarango: a short crooked trunk and a wide, flat, layered crown."""
    r = random.Random(seed)
    g = gh(x, y)
    fork = PL.p(x + r.uniform(-0.4, 0.4), y + r.uniform(-0.4, 0.4), Z0 + g + h * 0.45)
    tube(name + 'Trunk', M['trunk'], [PL.p(x, y, Z0 + g - 0.3).to_tuple(), fork.to_tuple()], 0.25 * S)
    crowns = [bmesh.new(), bmesh.new()]
    for j in range(6):
        a = 2 * math.pi * j / 6 + r.uniform(-0.3, 0.3)
        q = PL.p(x + math.cos(a) * spread * 0.55, y + math.sin(a) * spread * 0.55, Z0 + g + h * r.uniform(0.7, 0.85))
        tube(f'{name}Branch{j}', M['trunk'], [fork.to_tuple(), q.to_tuple()], 0.09 * S)
        bm = crowns[j % 2]
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=spread * 0.36 * S, matrix=Matrix.Translation(q) @ Matrix.Diagonal((1.0, 1.0, 0.5, 1.0)))
    q = PL.p(x, y, Z0 + g + h * 0.92)
    bmesh.ops.create_icosphere(crowns[0], subdivisions=2, radius=spread * 0.5 * S, matrix=Matrix.Translation(q) @ Matrix.Diagonal((1.0, 1.0, 0.45, 1.0)))
    finish(name + 'Leaf', crowns[0], M['leaf'], smooth_all=True)
    finish(name + 'LeafDark', crowns[1], M['leafDark'], smooth_all=True)


for k, (x, y, h, sp) in enumerate(((18.0, -17.5, 3.6, 2.4), (-25.0, -2.0, 4.0, 3.0), (25.0, 9.0, 4.2, 3.2))):
    huarango(f'huarango{k}', x, y, h, sp, 2600 + k)
for k, (x, y, h) in enumerate(((-18.0, 13.0, 8.0), (-22.0, 10.5, 7.5), (-16.0, 18.0, 8.5), (-24.0, 15.5, 7.0), (-12.0, 22.5, 8.0))):
    p = PL.p(x, y, Z0 + gh(x, y) - 0.2)
    cypress(f'willow{k}', p.x, p.y, h * S, 1.1 * S, z=p.z)
SPOTS = [(0.8, -12.0, Z0 + 0.05), (-1.0, -6.5, Z0 + TOPZ * 2.5 / 11.0), (1.2, -1.0, Z0 + TOPZ * 8.0 / 11.0), (-3.0, -18.0, Z0 - PD), (2.5, -16.0, Z0 - PD),
          (-5.5, ty0 + 1.6, Z0 + TOPZ), (14.0, -13.6, Z0), (24.0, -12.5, Z0), (-9.0, -16.3, Z0), (5.0, 4.0 + STEP_IN, Z0 + STEP_H)]
K.people(SPOTS, PL.people_scale() * 0.95, seed=2600)
K.build({'stone': M['crStone'], 'dark': M['crStoneDark'], 'plaster': M['crPlaster'], 'shadow': M['shadow'], 'pebble': M['crStone'], 'shrub': M['crShrub']})

# turned so the pyramid's stair and the plaza face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('caral')
