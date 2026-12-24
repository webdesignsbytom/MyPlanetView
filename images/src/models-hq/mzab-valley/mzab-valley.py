# The M'zab valley in the high-quality look (hq.py, parts.py), laid out in metres: Ghardaïa's ksar,
# its houses of lime-washed stone in sand, ochre, white and pale blue piled ring above ring up the
# hill as a pyramid of cubes, flat-roofed behind low parapets with raised corners, palm-trunk
# waterspouts under them, small dark doors and windows, arcaded loggias on their roof terraces,
# the lanes climbing between them; at the top the mosque and its minaret, a tall square tower
# tapering as it rises, pierced with small openings, its corners drawn up into four horns; the
# palms and gardens of the oasis round the foot of the hill, and the stony ground.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P mzab-valley.py -- mzab-valley-1024.png 1024 mzab-valley.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.07, origin=(0.0, 2.0))
S = PL.S
CX, CY = 0.0, 2.0                                      # the hill's top
FOOT = 15.8                                            # where the hill meets the plain
MX0, MX1, MY0, MY1 = -3.4, 3.2, -0.4, 5.0              # the mosque on the top
MNX, MNY = 1.4, 3.6                                    # its minaret

M['mzSand'] = cavity(material('mzSand', '#e2c79a', 0.92, vary='#d8bc8e', vary_scale=8, bump=0.2, bump_scale=200), 0.03, 0.5)
M['mzOchre'] = cavity(material('mzOchre', '#d9b07a', 0.92, vary='#cfa56f', vary_scale=8, bump=0.2, bump_scale=200), 0.03, 0.5)
M['mzWhite'] = cavity(material('mzWhite', '#eee8da', 0.9, vary='#e4ddcc', vary_scale=8, bump=0.15, bump_scale=200), 0.03, 0.5)
M['mzBlue'] = cavity(material('mzBlue', '#b9d0d8', 0.9, vary='#adc5ce', vary_scale=8, bump=0.15, bump_scale=200), 0.03, 0.5)
M['mzPeach'] = cavity(material('mzPeach', '#ebcbaa', 0.9, vary='#e1bf9c', vary_scale=8, bump=0.15, bump_scale=200), 0.03, 0.5)
M['mzMinaret'] = cavity(material('mzMinaret', '#d4ad76', 0.92, vary='#c9a16b', vary_scale=6, bump=0.35, bump_scale=160), 0.03, 0.5)
M['mzSpout'] = material('mzSpout', '#6b4e33', 0.8)
M['mzShade'] = material('mzShade', '#2f2a25', 0.9)
M['mzDoor'] = material('mzDoor', '#5b4029', 0.7)
M['mzBlueDoor'] = material('mzBlueDoor', '#3f6f8a', 0.6)
M['mzLane'] = material('mzLane', '#c3a77f', 0.95, vary='#b89c74', vary_scale=40, bump=0.3, bump_scale=400)
M['mzStony'] = material('mzStony', '#a48e6c', 0.95, vary='#958061', vary_scale=30, bump=0.6, bump_scale=500)
M['mzGarden'] = material('mzGarden', '#7d9a4a', 0.9, vary='#8aa653', vary_scale=20, bump=0.4, bump_scale=300)
M['mzPalm'] = material('mzPalm', '#4f7f35', 0.7, vary='#5f8f3e', vary_scale=30)


# ------------------------------------------------------------------ the ground: the hill under the ksar, its lanes, the oasis gardens, the stony plain
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def hill(r):
    return 9.0 * smooth((FOOT - r) / 13.0)


def height_m(X, Y):
    return hill(math.hypot(X - CX, Y - CY))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    r = math.hypot(X - CX, Y - CY)
    if r < FOOT:
        return 0
    if Y - CY > -4.0 + 2.0 * math.sin(X / 3.0):                             # the gardens of the oasis behind and beside
        return 1
    return 2


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['mzLane'], M['mzGarden'], M['mzStony']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def skin(role, rings, closed):
    """Joins outline rings into one solid; `closed` joins the last ring back to the first, else the
    first and last rings are capped."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(*p)) for p in ring] for ring in rings]
    n = len(rings[0])
    pairs = list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if closed else [])
    for a, b in pairs:
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if not closed:
        bm.faces.new(vs[0][::-1])
        bm.faces.new(vs[-1])


# ------------------------------------------------------------------ the houses, ring above ring
COLOURS = ['sand', 'sand', 'sand', 'ochre', 'ochre', 'white', 'blue', 'peach']
rng = random.Random(724484)


def house(r, a, depth, width, tall, role):
    """A cube house turned to face down the hill: walls to its parapet, small dark windows and a door
    on its face, and now and then an arcaded loggia on its roof terrace."""
    ux, uy = math.cos(a), math.sin(a)                                      # down the hill, and along it
    tx, ty = -uy, ux
    cx, cy = CX + ux * r, CY + uy * r
    z0, top = hill(r + depth / 2) - 0.6, hill(r) + tall
    K.turned_box(role, cx, cy, depth, width, z0, top, a)
    for s in (-1, 1):                                                      # the parapet: front and back whole, the sides between
        K.turned_box(role, cx + ux * s * (depth / 2 - 0.13), cy + uy * s * (depth / 2 - 0.13), 0.26, width, top, top + 0.6, a)
        K.turned_box(role, cx + tx * s * (width / 2 - 0.13), cy + ty * s * (width / 2 - 0.13), depth - 0.52, 0.26, top, top + 0.6, a)
        ex, ey = cx + ux * (depth / 2 - 0.16) + tx * s * (width / 2 - 0.16), cy + uy * (depth / 2 - 0.16) + ty * s * (width / 2 - 0.16)
        K.turned_box(role, ex, ey, 0.32, 0.32, top + 0.5, top + 0.95, a)             # the raised corner of the parapet
    fx, fy = cx + ux * depth / 2, cy + uy * depth / 2                      # the face down the hill
    face_h = top - hill(r + depth / 2)
    ground = hill(r + depth / 2)
    if rng.random() < 0.6:
        door = rng.choice(('door', 'door', 'blueDoor'))
        u = rng.uniform(-width / 4, width / 4)
        K.opening(door, fx + tx * u, fy + ty * u, ground, 0.9, 1.9, ux, uy, 'rect', 0.24)
    rows = max(1, int((face_h - 2.2) / 2.0))
    for k in range(rows):
        z = ground + 2.6 + 2.0 * k
        for u in rng.sample((-0.3 * width, 0.0, 0.3 * width), 2):
            if z + 0.7 < top - 0.3:
                K.opening('shade', fx + tx * u, fy + ty * u, z, 0.5, 0.7, ux, uy, 'rect', 0.2)
    for u in rng.sample((-0.32 * width, -0.1 * width, 0.12 * width, 0.34 * width), 2):   # the palm-trunk waterspouts under the parapet
        bar('mzSpout', M['mzSpout'], PL.p(fx + tx * u - ux * 0.1, fy + ty * u - uy * 0.1, top + 0.15),
            PL.p(fx + tx * u + ux * 0.65, fy + ty * u + uy * 0.65, top + 0.05), 0.16 * S)
    if rng.random() < 0.4 and depth > 3.4:                                 # a loggia on the roof, its arches looking out
        lx, ly = cx - ux * depth * 0.18, cy - uy * depth * 0.18
        K.turned_box(role, lx, ly, depth * 0.45, width * 0.8, top - 0.1, top + 2.4, a)
        for u in (-width * 0.18, width * 0.18):
            px, py = lx + ux * depth * 0.225 + tx * u, ly + uy * depth * 0.225 + ty * u
            K.opening('shade', px, py, top + 0.6, 0.9, 1.5, ux, uy, 'round', 0.16)


for r, depth, tall, n in ((13.4, 4.6, 4.2, 16), (9.6, 4.2, 4.0, 12), (6.0, 3.8, 3.6, 8)):
    a0 = rng.uniform(0.0, 2 * math.pi)
    for i in range(n):
        a = a0 + 2 * math.pi * (i + rng.uniform(-0.12, 0.12)) / n
        x, y = CX + r * math.cos(a), CY + r * math.sin(a)
        if MX0 - 2.0 < x < MX1 + 2.0 and MY0 - 2.0 < y < MY1 + 2.0:
            continue
        house(r, a, depth * rng.uniform(0.85, 1.05), 2 * math.pi * r / n * rng.uniform(0.7, 0.92), tall * rng.uniform(0.8, 1.25), rng.choice(COLOURS))

# ------------------------------------------------------------------ the mosque on the top and its minaret with the four horns
base = hill(0.0) - 1.0
K.box('white', MX0, MY0, MX1, MY1, base, base + 4.6)
K.band('white', [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)], base + 4.6, base + 5.2, -0.25)
for x in (-2.0, -0.2):
    K.opening('shade', x, MY0, base + 1.2, 1.1, 2.2, 0.0, -1.0, 'round', 0.3)
for y in (1.0, 3.0):
    K.opening('shade', MX0, y, base + 1.2, 1.1, 2.2, -1.0, 0.0, 'round', 0.3)
ZM, HM = base, 18.5                                    # the minaret's foot and its height to the parapet


def square(cx, cy, half, z):
    return [(cx - half, cy - half, z), (cx + half, cy - half, z), (cx + half, cy + half, z), (cx - half, cy + half, z)]


skin('minaret', [square(MNX, MNY, 1.75, ZM), square(MNX, MNY, 1.05, ZM + HM)], False)
skin('minaret', [square(MNX, MNY, 1.2, ZM + HM - 0.4), square(MNX, MNY, 1.2, ZM + HM + 0.15)], False)
for sx in (-1, 1):                                                         # the horns at its corners
    for sy in (-1, 1):
        hx, hy = MNX + sx * 0.92, MNY + sy * 0.92
        skin('minaret', [square(hx, hy, 0.32, ZM + HM + 0.1), square(hx, hy, 0.04, ZM + HM + 1.9)], False)
for k in range(5):                                                         # its small openings, up the faces it shows
    z = ZM + 3.5 + 2.9 * k
    half = 1.75 - 0.7 * (z - ZM) / HM
    K.opening('shade', MNX, MNY - half, z, 0.35, 0.75, 0.0, -1.0, 'rect', 0.36)
    K.opening('shade', MNX - half, MNY, z + 1.2, 0.35, 0.75, -1.0, 0.0, 'rect', 0.36)

# ------------------------------------------------------------------ the oasis palms round the foot, visitors
for k, a in enumerate((136.0, 116.0, 96.0, 76.0, 56.0, 36.0, 16.0, -4.0)):    # behind and beside, none in front
    rr = 16.8 + 0.4 * (k % 2)
    K.palm(CX + rr * math.cos(math.radians(a)), CY + rr * math.sin(math.radians(a)), 8.5 + 1.5 * (k % 3), name=f'datePalm{k}')
K.people([(-4.5, -14.5), (-1.0, -15.2), (3.5, -14.8), (7.5, -13.2)], PL.people_scale(), seed=724484)
K.build({'sand': M['mzSand'], 'ochre': M['mzOchre'], 'white': M['mzWhite'], 'blue': M['mzBlue'], 'peach': M['mzPeach'],
         'minaret': M['mzMinaret'], 'shade': M['mzShade'], 'door': M['mzDoor'], 'blueDoor': M['mzBlueDoor'], 'palm': M['mzPalm']})
render('mzab-valley')
