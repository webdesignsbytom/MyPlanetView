# The Tomb of Askia at Gao, Mali, in the high-quality look (hq.py, parts.py), laid out in metres: the
# pyramid of mud brick Askia Mohammed raised in 1495, seventeen metres of plastered earth rising in battered
# tiers, each tier's foot a little ledge, its faces bristling with rows of acacia beams (toron) for the
# masons who replaster it, its top with a low parapet and cones at the corners and the little door at its
# foot; the two flat-roofed mosques of the court, their arcades of thick mud piers and their parapets of
# cones, the toron in their walls; the court's wall round it with
# its buttresses ending in cones; the sand, a few acacias and people in their robes. The court is
# drawn smaller than it is.
# Run: blender -b --factory-startup -P tomb-of-askia.py -- tomb-of-askia-1024.png 1024 tomb-of-askia.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1495)
PL = Plan(0.061, origin=(0.0, 4.0))
S = PL.S
M['taSand'] = material('taSand', '#ddb985', 0.95, vary='#cfa874', vary_scale=4, bump=0.25, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['taSand']   # hq.py paints the rim as the ground meeting it
M['taMud'] = cavity(material('taMud', '#b07b4f', 0.96, vary='#a06d44', vary_scale=9, bump=0.55, bump_scale=140), 0.03, 0.45)
M['taMudLight'] = cavity(material('taMudLight', '#c4925f', 0.95, vary='#b5844f', vary_scale=9, bump=0.5, bump_scale=140), 0.03, 0.5)
M['taLedge'] = material('taLedge', '#d0a170', 0.95, vary='#c29262', vary_scale=9, bump=0.4, bump_scale=140)
M['taToron'] = material('taToron', '#6e5034', 0.85, vary='#4a3320', vary_scale=40)
M['taWhite'] = material('taWhite', '#efe8da', 0.8, vary='#e2d9c7', vary_scale=10, bump=0.2, bump_scale=160)
M['taDoor'] = material('taDoor', '#3e2b1c', 0.85)
M['taAcacia'] = material('taAcacia', '#7a9a45', 0.85, vary='#6a8a3b', vary_scale=14, bump=0.4, bump_scale=90)
M['taStone'] = material('taStone', '#8a7c6c', 0.9, vary='#77695b', vary_scale=20, bump=0.4, bump_scale=200)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
TORON = []


def rounded_square(cx, cy, hx, hy, rc, n=4):
    """A square's outline with its corners rounded (radius rc), counter-clockwise."""
    pts = []
    for qx, qy, a0 in ((1, -1, -math.pi / 2), (1, 1, 0.0), (-1, 1, math.pi / 2), (-1, -1, math.pi)):
        for k in range(n + 1):
            a = a0 + math.pi / 2 * k / n
            pts.append((cx + qx * (hx - rc) + rc * math.cos(a), cy + qy * (hy - rc) + rc * math.sin(a)))
    return pts


def tier(name, cx, cy, h0, h1, z0, z1, mat):
    """A battered tier of the pyramid: its outline shrinking from half-width h0 at z0 to h1 at z1, the
    plaster bulging a little between, as earth smoothed by hand does."""
    rings = []
    for j in range(7):
        t = j / 6
        h = h0 + (h1 - h0) * t + 0.25 * math.sin(math.pi * t)
        pts = rounded_square(cx, cy, h, h, min(1.4, h * 0.25))
        z = z0 + (z1 - z0) * t
        rings.append([(PL.p(x, y, z) + Vector((0.0, 0.0, 0.0))).to_tuple() for x, y in pts])
    loft(name, mat, rings, cap=True, smooth=True)


def torons(cx, cy, hx, hy, z, faces, step=1.5, out=1.0, length=1.6):
    """A row of beams through each face given (normals) of a block hx by hy about (cx, cy), sticking out `out` metres."""
    for nx, ny in faces:
        depth, half = (hx, hy) if nx else (hy, hx)
        n = int(2 * half / step)
        for k in range(n):
            u = -half + step * (k + 0.5) + rng.uniform(-0.15, 0.15)
            x, y = cx + nx * depth - ny * u, cy + ny * depth + nx * u
            TORON.append((x - nx * (length - out), y - ny * (length - out), x + nx * out, y + ny * out, z + rng.uniform(-0.12, 0.12)))


def beam(x0, y0, x1, y1, z, w=0.11):
    """A square beam from (x0, y0) to (x1, y1) at height z."""
    length = math.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / length * w, (x1 - x0) / length * w
    K.solid('toron', [(x0 - px, y0 - py), (x1 - px, y1 - py), (x1 + px, y1 + py), (x0 + px, y0 + py)], z - w, z + w)


# ------------------------------------------------------------------ the pyramid
CX, CY = 0.0, 8.0
TIERS = [(8.4, 7.6, 0.0, 4.0), (7.35, 6.3, 4.0, 7.6), (6.05, 4.95, 7.6, 11.0), (4.7, 3.65, 11.0, 14.2), (3.4, 2.5, 14.2, 17.0)]
for k, (h0, h1, z0, z1) in enumerate(TIERS):
    tier(f'tier{k}', CX, CY, h0, h1, z0 - (0.2 if k == 0 else 0.05), z1, M['taMud'])
    if k:                                                                       # the ledge at each tier's foot
        K.solid('ledge', rounded_square(CX, CY, TIERS[k - 1][1] + 0.05, TIERS[k - 1][1] + 0.05, 1.2), z0 - 0.12, z0 + 0.08)
    for z in [z0 + (z1 - z0) * f for f in ((0.35, 0.8) if z1 - z0 > 3.0 else (0.5,))]:
        t = (z - z0) / (z1 - z0)
        half = h0 + (h1 - h0) * t + 0.25 * math.sin(math.pi * t) - 0.1
        torons(CX, CY, half, half, z, ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)), step=1.4 if k < 3 else 1.2)
top = TIERS[-1][1]
K.band('mudLight', rounded_square(CX, CY, top - 0.4, top - 0.4, 0.6), 16.95, 17.8, 0.4)
for sx in (-1, 1):
    for sy in (-1, 1):
        lathe(f'topCone{sx}{sy}', M['taMudLight'], [(0.45 * S, 0.0), (0.4 * S, 0.8 * S), (0.0, 1.9 * S)], PL.p(CX + sx * (top - 0.3), CY + sy * (top - 0.3), 17.6),
              segs=10, smooth=True)
K.opening('door', CX, CY - TIERS[0][0] + 0.15, 0.0, 1.0, 1.9, 0.0, -1.0, 'rect', 0.5)
K.relief('mudLight', CX, CY - TIERS[0][0] + 0.15, 0.0, -1.0, -0.2, 0.45, [(-1.0, 1.9), (1.0, 1.9), (1.0, 2.3), (-1.0, 2.3)])

# ------------------------------------------------------------------ the two mosques of the court
def mosque(x0, x1, y0, y1, h, front_y, nyf):
    """A flat-roofed mosque: its back wall, its arcade of thick piers along the front, the flat roof
    on them, the parapet of little cones, toron in its walls, its mihrab tower on the east."""
    K.box('mud', x0, y1 - 1.2, x1, y1, -0.2, h)                                                           # the back wall
    K.box('mud', x0, y0, x0 + 1.0, y1, -0.2, h)
    K.box('mud', x1 - 1.0, y0, x1, y1, -0.2, h)
    K.box('mudLight', x0 - 0.2, y0 - 0.2, x1 + 0.2, y1 + 0.2, h, h + 0.5)                                 # the roof
    n = max(3, int((x1 - x0) / 3.2))
    for k in range(n + 1):
        x = x0 + 0.5 + (x1 - x0 - 1.0) * k / n
        K.box('mud', x - 0.55, front_y - 0.55, x + 0.55, front_y + 0.55, -0.2, h)
        if 0 < k:
            xm = x - (x1 - x0 - 1.0) / n / 2
            K.relief('mudLight', xm, front_y, 0.0, nyf, -0.5, 0.55, [(-1.1, h - 0.9), (1.1, h - 0.9), (1.1, h), (-1.1, h)])
    rows = int((y1 - y0) / 3.2)
    for j in range(1, rows):
        yy = front_y - nyf * 3.2 * j
        for k in range(1, n):
            x = x0 + 0.5 + (x1 - x0 - 1.0) * k / n
            K.box('mud', x - 0.45, yy - 0.45, x + 0.45, yy + 0.45, -0.2, h)
    for (ax, ay), (bx, by) in (((x0, front_y), (x1, front_y)), ((x0, y0), (x0, y1))):
        length = math.hypot(bx - ax, by - ay)
        for k in range(int(length / 1.5)):
            t = (k + 0.5) / int(length / 1.5)
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            lathe(f'cone{x:.1f}{y:.1f}', M['taMudLight'], [(0.32 * S, 0.0), (0.0, 1.1 * S)], PL.p(x, y, h + 0.45), segs=8)
    for z in (h * 0.45, h * 0.8):
        torons((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - 0.2, (y1 - y0) / 2, z, ((-1.0, 0.0),), step=1.6, out=0.8)


mosque(-18.0, -8.5, -12.0, -3.5, 4.4, -12.0, -1.0)
mosque(9.0, 18.5, -8.0, 0.5, 4.4, -8.0, -1.0)
for (mx, my) in ((-18.4, -7.0), (18.9, -3.0)):                                   # each mosque's mihrab buttress
    tier(f'mihrab{mx:.0f}', mx, my, 1.6, 1.1, -0.2, 6.6, M['taMud'])

# ------------------------------------------------------------------ the court's wall, its buttresses and cones, the gate
WR = 21.5
for k in range(48):
    a0, a1 = math.radians(20 + 140 * k / 48), math.radians(20 + 140 * (k + 1) / 48)
    x0, y0, x1, y1 = WR * math.cos(a0), CY - 5.0 + WR * math.sin(a0), WR * math.cos(a1), CY - 5.0 + WR * math.sin(a1)
    if PL.r((x0 + x1) / 2, (y0 + y1) / 2) > PL.reach - 1.2:
        continue
    nx, ny = math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)
    K.solid('mud', [(x0, y0), (x1, y1), (x1 + nx * 0.8, y1 + ny * 0.8), (x0 + nx * 0.8, y0 + ny * 0.8)], -0.2, 3.0)
    if k % 3 == 0:
        K.side_prism('mud', x0 + nx * 0.8, y0 + ny * 0.8, nx, ny, 0.9, [(-0.3, -0.2), (0.6, -0.2), (0.4, 2.6), (-0.3, 3.2)])
        lathe(f'wallCone{k}', M['taMudLight'], [(0.35 * S, 0.0), (0.0, 1.2 * S)], PL.p(x0 + nx * 0.4, y0 + ny * 0.4, 3.0), segs=8)

# ------------------------------------------------------------------ acacias and people
LEAVES = []
for k, (x, y) in enumerate(((-12.5, 17.5), (13.5, 16.5), (-20.5, 5.0), (21.0, 7.0))):
    if PL.r(x, y) + 4.0 < PL.reach - 0.8:
        tube(f'acacia{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.3, y, 3.0), PL.p(x + 1.4, y + 0.6, 5.0)], 0.3 * S)
        tube(f'acaciaB{k}', M['trunk'], [PL.p(x + 0.3, y, 3.0), PL.p(x - 1.2, y - 0.5, 5.2)], 0.22 * S)
        for j in range(16):
            a = rng.uniform(0.0, 6.283)
            d = rng.uniform(0.0, 3.4)
            LEAVES.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), 5.6 + rng.uniform(-0.3, 0.6)).to_tuple(), rng.uniform(1.2, 1.7) * S, 0.38))
blob_cloud('acacias', M['taAcacia'], LEAVES, subdivisions=2)
K.people([(rng.uniform(-7.0, 7.0), rng.uniform(-18.0, -4.0)) for _ in range(10)], PL.people_scale(), seed=1495)
for x0, y0, x1, y1, z in TORON:
    beam(x0, y0, x1, y1, z)

K.build({'mud': M['taMud'], 'mudLight': M['taMudLight'], 'ledge': M['taLedge'], 'toron': M['taToron'], 'white': M['taWhite'], 'stone': M['taStone'],
         'door': M['taDoor']})

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('tomb-of-askia')
