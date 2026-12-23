# Bryggen in Bergen in the high-quality look (hq.py, parts.py), laid out in metres with the harbour front
# along x, then turned to face the camera: the row of wooden Hanseatic wharf houses along Vagen, no two
# alike, their steep gables to the harbour, of different widths and heights, some leaning, clad in upright
# boards of ox-blood red, ochre, yellow, white and cream, their small-paned white windows, the loft doors
# and the hoist beams with their pulleys at the gables' peaks, white bargeboards and corner boards, dark
# slate or red-brown tiled roofs, and behind each gable its long range running back, some left tarred
# brown; the narrow plank passages leading back between the rows; before them the cobbled street with its
# lamps and the timber quay on its piles, crates and barrels stacked on it, people along it; the harbour
# across the front, a two-masted sailing ship moored at the quay, a fishing boat, rowing boats and the
# little harbour ferry crossing; behind the town Floyen rising, white wooden houses with their gardens on
# its lower slopes, a road climbing between them, woods of smooth crowns in groups higher up with grass
# and rock between, and the Floibanen funicular's track running straight up the hill, its blue car on it.
# The ground is one piece with the base (ground_tile): its side the harbour's water, cut flat and matte,
# and soil and rock under the town and the hill.
# Run: blender -b --factory-startup -P bryggen.py -- bryggen-1024.png 1024 bryggen.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
PL = Plan(0.018)
S = PL.S
rng = random.Random(1360)                      # about when the Hanseatic League's office at Bryggen was founded

QY, QZ = -46.0, 2.2                            # the quay's edge on the plan, the quay's height over the water
FRONT = -30.0                                  # the houses' fronts
LEANS = {2: 0.03, 6: -0.025, 9: 0.035, 12: -0.03}   # the houses that lean, and by how much a metre up
TRACK = ((30.0, 16.0), (36.0, 62.0))           # the funicular, from its lower station up the hill
FERRY_AT = (30.0, -64.0, 0.25)                 # the ferry's bow and heading, its wake spreading behind it
ROAD = [(-80.0, 9.0), (-50.0, 14.0), (-22.0, 20.0), (4.0, 23.0), (22.0, 27.0), (14.0, 34.0), (-14.0, 37.0), (-44.0, 40.0)]


def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex colour) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    m.inputs[7].default_value = lin(colour)
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    """The socket `src` mapped from lo..hi onto 0..amount."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def noise(mat, size, stretch=1.0, detail=3.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def grass(name, base, light, dry, lush):
    """Grass: paler and drier in patches, lusher in the hollows, in tufts close to."""
    mat = material(name, base, 0.95, vary=light, vary_scale=14, bump=0.9, bump_scale=900)
    mix_in(mat, ranged(mat, noise(mat, 9.0), 0.55, 0.68, 0.5), dry)
    mix_in(mat, ranged(mat, noise(mat, 5.0), 0.58, 0.7, 0.45), lush)
    return mat


def cladding(name, colour, shade):
    """Upright boards, painted, the paint weathered paler and darker in patches."""
    mat = material(name, colour, 0.8, vary=shade, vary_scale=40, bump=0.15, bump_scale=300)
    mix_in(mat, ranged(mat, noise(mat, 1.5, 3.0), 0.55, 0.7, 0.35), shade)
    return boarded(mat, 0.22 * S, strength=0.3, gap=0.25)


CLAD = {'red': ('#8f3527', '#7f2f23'), 'ochre': ('#c8902f', '#b5822b'), 'white': ('#ebe6da', '#ddd6c6'), 'cream': ('#e0cc98', '#d0bb86'),
        'yellow': ('#d9ae45', '#c79e3d'), 'brown': ('#7a4a2e', '#6c4128'), 'tar': ('#4e3b2c', '#443326')}
for key, (c, sh) in CLAD.items():
    M['cl' + key] = cladding('bgClad' + key, c, sh)
M['roofSlate'] = banded(material('bgRoofSlate', '#4c4f55', 0.7, vary='#575a60', vary_scale=14, bump=0.2, bump_scale=200), 'Z', 300.0, strength=0.25)
M['roofTile'] = banded(material('bgRoofTile', '#6b3d2f', 0.7, vary='#77473a', vary_scale=14, bump=0.2, bump_scale=200), 'Z', 300.0, strength=0.25)
M['bgTrim'] = material('bgTrim', '#f0ede6', 0.6)
M['bgDoor'] = material('bgDoor', '#33473c', 0.6, vary='#2c4035', vary_scale=40)
M['bgBeam'] = material('bgBeam', '#3b2f25', 0.85)
M['bgIron'] = material('bgIron', '#2f3134', 0.5, metallic=0.5)
M['bgRope'] = material('bgRope', '#b8a88a', 0.9)
M['bgCrate'] = material('bgCrate', '#9c7a52', 0.85, vary='#8b6b46', vary_scale=40, bump=0.3, bump_scale=300)
M['bgBarrel'] = material('bgBarrel', '#7a5536', 0.8, vary='#6b4a2f', vary_scale=40)
M['bgPile'] = material('bgPile', '#4a3a2b', 0.9)
M['bgWater'] = material('bgWater', '#2f5866', 0.15, vary='#376574', vary_scale=6, bump=0.08, bump_scale=60, coat=0.25)
M['bgWharf'] = banded(material('bgWharf', '#7a5d40', 0.85, vary='#6b5137', vary_scale=40, bump=0.3, bump_scale=300), 'Y', 900.0, strength=0.35)
M['bgPassage'] = banded(material('bgPassage', '#6f5640', 0.85, vary='#624b37', vary_scale=40, bump=0.3, bump_scale=300), 'Y', 900.0, strength=0.35)
M['bgCobbles'] = masonry('bgCobbles', '#8a857c', '#5f5b55', scale=900, rough=0.85, vary='#7d786f')
M['bgGrass'] = grass('bgGrass', '#5d8a3c', '#679343', '#85994f', '#4c7631')
M['bgLawn'] = grass('bgLawn', '#6c9a44', '#76a34b', '#8aa454', '#5a8838')
M['bgRoad'] = material('bgRoad', '#6f6f72', 0.85, vary='#79797b', vary_scale=40, bump=0.3, bump_scale=600)
M['bgRock'] = cavity(material('bgRock', '#6b6a66', 0.85, vary='#77756f', vary_scale=10, bump=0.7, bump_scale=300), 0.03, 0.5)
M['bgBallast'] = material('bgBallast', '#8d8981', 0.9, vary='#7c7871', vary_scale=300, bump=0.8, bump_scale=1200)
M['bgSoil'] = material('bgSoil', '#5a4a3a', 0.95, vary='#4f4133', vary_scale=30, bump=0.8, bump_scale=400)
M['bgRockCut'] = cavity(material('bgRockCut', '#5e5b56', 0.85, vary='#68655f', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['bgWaterCut'] = material('bgWaterCut', '#244a58', 0.6)
M['bgFloor'] = material('bgFloor', '#3e5230', 0.95, vary='#465a35', vary_scale=30)
M['bgFacing'] = material('bgFacing', '#4f3d2c', 0.9, vary='#45352a', vary_scale=40, bump=0.4, bump_scale=300)
M['bgRockCut2'] = cavity(material('bgRockCut2', '#6a6762', 0.85, vary='#73706a', vary_scale=8, bump=0.8, bump_scale=250), 0.02, 0.5)
M['bgLeaf'] = material('bgLeaf', '#4d7a34', 0.85, vary='#57843b', vary_scale=40, bump=0.6, bump_scale=300)
M['bgLeafLight'] = material('bgLeafLight', '#6a9142', 0.85, vary='#749b49', vary_scale=40, bump=0.6, bump_scale=300)
M['bgPine'] = material('bgPine', '#2f5530', 0.85, vary='#365d36', vary_scale=40, bump=0.6, bump_scale=300)
M['bgHullBlack'] = material('bgHullBlack', '#26292c', 0.45, coat=0.3)
M['bgHullBlue'] = material('bgHullBlue', '#2a5a8c', 0.45, coat=0.3)
M['bgHullWhite'] = material('bgHullWhite', '#ecebe6', 0.45, coat=0.3)
M['bgDeck'] = material('bgDeck', '#a58a62', 0.8, vary='#97805b', vary_scale=40)
M['bgSail'] = material('bgSail', '#ece6d6', 0.85)
M['bgSpar'] = material('bgSpar', '#6b5038', 0.7)
M['bgRig'] = material('bgRig', '#2b2b2b', 0.7)
M['bgCar'] = material('bgCar', '#2b5d9c', 0.4, coat=0.3)
M['bgFoam'] = material('bgFoam', '#eef2f1', 0.5)
M['bgWake'] = material('bgWake', '#8fb4bd', 0.3, vary='#a9c8cf', vary_scale=30, coat=0.2)
M['bgStone'] = cavity(material('bgStone', '#8a8780', 0.85, vary='#7a776f', vary_scale=40, bump=0.6, bump_scale=400), 0.03, 0.5)


def nz2(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


def seg_d(x, y, pts):
    """How far a point is from a polyline."""
    best = 1e9
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return best


def along(pts, step):
    """Points every `step` metres or so along a polyline."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out + [pts[-1]]


# ------------------------------------------------------------------ the houses' places: gables side by side, a passage after every second one
HOUSES = []                                    # x0, x1, front, the back of the range behind, eave, rise, lean, cladding, the range's cladding, roof
COLOURS = ['red', 'ochre', 'white', 'yellow', 'cream', 'red', 'brown', 'ochre', 'white', 'red', 'cream', 'yellow', 'red', 'white', 'ochre', 'red', 'cream']
x = -66.0
for i, col in enumerate(COLOURS):
    w = rng.uniform(7.2, 10.0)
    if x + w > 67.0:
        break
    e = rng.uniform(8.5, 12.5)
    lean = LEANS.get(i, 0.0)
    y0 = FRONT + rng.uniform(-0.8, 0.8)
    HOUSES.append((x, x + w, y0, y0 + 13.0 + 16.0, e, w * rng.uniform(0.78, 0.95), lean, col, col if rng.random() < 0.5 else 'tar',
                   'roofTile' if rng.random() < 0.3 else 'roofSlate'))
    x += w + (2.4 if i % 2 else 0.12)
PASSAGES = [(a[1], b[0]) for a, b in zip(HOUSES, HOUSES[1:]) if b[0] - a[1] > 1.0]


# ------------------------------------------------------------------ the ground: the harbour, the quay, the street, the passages, and Floyen behind
def hill(x, y):
    """Floyen: rising behind the town, its top falling away again inside the base."""
    r = math.hypot(x, y)
    return ((34.0 * sst(4.0, 72.0, y) ** 1.15 + (2.0 * nz2(x, y, 0.04, 1.0) + 0.8 * nz2(x, y, 0.1, 2.0)) * sst(8.0, 24.0, y))
            * (1 - sst(PL.reach - 20.0, PL.reach - 2.0, r)))


def height(x, y):
    if y < QY:
        return 0.0
    return QZ + hill(x, y)


def world_h(x, y):
    return height(x / S, y / S) * S


WOODS = []
for _ in range(3000):                                                   # the woods' places on the hill, kept off the funicular
    if len(WOODS) == 16:
        break
    cx, cy = rng.uniform(-75.0, 75.0), rng.uniform(36.0, 80.0)
    if math.hypot(cx, cy) < PL.reach - 6.0 and seg_d(cx, cy, TRACK) > 10.0 and all(math.hypot(cx - a, cy - b) > ra + 9.0 for a, b, ra in WOODS):
        WOODS.append((cx, cy, rng.uniform(7.0, 13.0)))
VILLAS = []
for _ in range(2000):                                                   # the white houses on the lower slopes
    if len(VILLAS) == 16:
        break
    vx, vy = rng.uniform(-72.0, 72.0), rng.uniform(10.0, 42.0)
    if (math.hypot(vx, vy) < PL.reach - 10.0 and seg_d(vx, vy, TRACK) > 8.0 and seg_d(vx, vy, ROAD) > 6.0
            and all(math.hypot(vx - a, vy - b) > 11.0 for a, b, *_ in VILLAS) and all(math.hypot(vx - a, vy - b) > ra + 4.0 for a, b, ra in WOODS)):
        VILLAS.append((vx, vy, rng.uniform(6.0, 9.0), rng.uniform(6.5, 9.0), rng.choice(('white', 'white', 'cream', 'yellow'))))


def in_wood(x, y):
    return any(math.hypot(x - a, y - b) < ra + 1.5 * nz2(x, y, 0.2, a) for a, b, ra in WOODS)


def pick(z, nz, x, y):
    x, y = x / S, y / S
    if y < QY - 0.05:
        fx, fy, fh = FERRY_AT
        sb = -((x - fx) * math.cos(fh) + (y - fy) * math.sin(fh)) - 14.0   # how far behind the ferry's stern, and how far to the side
        a = abs(-(x - fx) * math.sin(fh) + (y - fy) * math.cos(fh))
        if 0.0 < sb < 30.0 and (abs(a - 1.6 - 0.32 * sb) < (0.45 + 0.03 * sb) * (1 - sst(18.0, 30.0, sb + 6.0 * nz2(x, y, 0.3, 7.0)))
                                or a < (1.6 + 0.3 * nz2(x, y, 0.8, 8.0)) * (1 - sst(4.0, 12.0, sb))):
            return 15
        return 0
    if nz < 0.35 and y < QY + 1.0:
        return 13                                                       # the quay's timber face
    if y < QY + 6.0:
        return 1
    if y < FRONT - 1.0:
        return 2
    if y < 0.0 and abs(x) < 67.0:
        if any(a < x < b for a, b in PASSAGES):
            return 3
        return 2
    if 0.0 < y < 4.0 or seg_d(x, y, ROAD) < 2.6:
        return 6
    if seg_d(x, y, [TRACK[0], TRACK[1]]) < 1.8:
        return 8
    if in_wood(x, y):
        return 12
    if any(abs(x - vx - vw / 2) < vw / 2 + 4.0 and -3.0 < y - vy < vd + 4.0 for vx, vy, vw, vd, _ in VILLAS):
        return 5                                                        # the houses' gardens
    if nz < 0.7 or nz2(x, y, 0.09, 4.0) > 0.55:
        return 7
    return 4


def side(z, x, y):
    """The harbour's water, cut flat and matte; soil and beds of rock under the land."""
    top = world_h(x, y)
    x, y = x / S, y / S
    if top < 0.05 * S and z > -2.5 * S:
        return 11
    if top > 0.05 * S and z > top - 1.0 * S:
        return 9
    return 14 if int((z / S + 1.5 * nz2(x, y, 0.05, 6.0)) // 2.5) % 2 else 10


land = ground_tile(world_h, [M['bgWater'], M['bgWharf'], M['bgCobbles'], M['bgPassage'], M['bgGrass'], M['bgLawn'], M['bgRoad'], M['bgRock'],
                             M['bgBallast'], M['bgSoil'], M['bgRockCut'], M['bgWaterCut'], M['bgFloor'], M['bgFacing'], M['bgRockCut2'], M['bgWake']],
                   pick, rings=340, segs=1000, side=side, side_rows=60)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
LIMBS = {}


def pipe(bm, pts, r0, r1, sides=8):
    """A tapering round pipe along points in the model into a shared mesh, its radii in metres."""
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
        b = t.cross(a)
        r = (r0 + (r1 - r0) * i / (len(pts) - 1)) * S
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def limb(key, pts, r0, r1, sides=8):
    pipe(LIMBS.setdefault(key, bmesh.new()), pts, r0, r1, sides)


def P(x, y, z):
    return PL.p(x, y, z)


# ------------------------------------------------------------------ the wharf houses
def gabled(x0, x1, y0, y1, zb, e, rise, lean, wall, roof):
    """A gabled range from y0 back to y1, its walls from zb, eaves at e and ridge at e + rise, leaning
    sideways by `lean` metres a metre up; its two roof slopes overhanging."""
    xc = (x0 + x1) / 2
    K.prism_y(wall, y0, y1, [(x0, zb), (x1, zb), (x1 + lean * e, e), (xc + lean * (e + rise), e + rise), (x0 + lean * e, e)])
    ax, az = xc + lean * (e + rise), e + rise
    for ex in (x0 + lean * e, x1 + lean * e):
        dx, dz = ex - ax, e - az
        n = math.hypot(dx, dz)
        ox, oz = ex + dx / n * 0.7, e + dz / n * 0.7
        K.prism_y(roof, y0 - 0.45, y1 + 0.3, [(ax, az + 0.02), (ox, oz), (ox, oz + 0.3), (ax, az + 0.36)])


def front(x0, x1, y0, zg, e, rise, lean, k):
    """The gable end's face: small-paned windows storey by storey, the door and the shop window below,
    the loft door and its little window in the gable, the hoist beam with its pulley and rope, and the
    white bargeboards and corner boards."""
    w, xc = x1 - x0, (x0 + x1) / 2
    floors = max(2, int((e - zg - 3.2) / 2.7))
    n = max(2, int(w / 2.3))
    for f in range(floors):
        zw = zg + 3.6 + f * 2.7
        for j in range(n):
            xw = x0 + (j + 0.5) * w / n + lean * (zw + 0.7)
            K.window(xw, y0, zw, 0.95, 1.35, 0.0, -1.0, frame='trim', glass='glass', depth=0.25)
            for t in (-0.24, 0.24):                                     # the extra glazing bars: six small panes
                K.opening('trim', xw + t, y0, zw, 0.06, 1.35, 0.0, -1.0, 'rect', 0.37)
            K.opening('trim', xw, y0, zw + 0.42, 0.95, 0.06, 0.0, -1.0, 'rect', 0.37)
    dx = x0 + (0.28 if k % 2 else 0.72) * w
    K.opening('door', dx, y0, zg, 1.2, 2.3, 0.0, -1.0, 'rect', 0.3)
    K.opening('trim', dx, y0, zg, 1.5, 2.55, 0.0, -1.0, 'rect', 0.24)
    sx = x0 + (0.68 if k % 2 else 0.3) * w
    K.window(sx, y0, zg + 0.8, 2.0, 1.6, 0.0, -1.0, frame='trim', glass='glass', depth=0.25, sill=False)
    zl = e + 0.3                                                        # the loft door and the window over it
    K.opening('door', xc + lean * (zl + 1.0), y0, zl, 1.1, 1.8, 0.0, -1.0, 'rect', 0.3)
    K.opening('trim', xc + lean * (zl + 1.0), y0, zl - 0.1, 1.35, 2.0, 0.0, -1.0, 'rect', 0.24)
    if rise > 6.5:
        K.window(xc + lean * (e + rise * 0.55), y0, e + rise * 0.48, 0.6, 0.8, 0.0, -1.0, frame='trim', glass='glass', depth=0.25, sill=False)
    zb = e + rise - 1.2                                                 # the hoist beam, its pulley and its rope
    bx = xc + lean * zb
    limb('bgBeam', [P(bx, y0 + 0.6, zb), P(bx, y0 - 1.7, zb)], 0.17, 0.17, 6)
    limb('bgIron', [P(bx - 0.12, y0 - 1.45, zb - 0.2), P(bx + 0.12, y0 - 1.45, zb - 0.2)], 0.22, 0.22, 10)
    limb('bgRope', [P(bx, y0 - 1.45, zb - 0.4), P(bx, y0 - 1.45, zb - 2.6)], 0.03, 0.03, 4)
    yb = y0 - 0.16
    limb('bgTrim', [P(x0 - 0.45 + lean * (e - 0.5), yb, e - 0.5), P(xc + lean * (e + rise), yb, e + rise + 0.1),
                    P(x1 + 0.45 + lean * (e - 0.5), yb, e - 0.5)], 0.13, 0.13, 5)
    for cx in (x0 + 0.1, x1 - 0.1):
        limb('bgTrim', [P(cx, yb, zg - 0.1), P(cx + lean * e, yb, e)], 0.11, 0.11, 5)


def side_windows(x, y0, y1, nx, zg, floors, lean):
    """A row of windows on a side wall facing a passage."""
    n = max(2, int((y1 - y0) / 3.5))
    for f in range(floors):
        zw = zg + 3.6 + f * 2.7
        for j in range(n):
            K.window(x + lean * (zw + 0.7), y0 + (j + 0.5) * (y1 - y0) / n, zw, 0.85, 1.2, nx, 0.0, frame='trim', glass='glass', depth=0.25)


for k, (x0, x1, y0, yb, e, rise, lean, col, back_col, roof) in enumerate(HOUSES):
    ym = y0 + 13.0
    gabled(x0, x1, y0, ym, QZ - 0.3, QZ + e, rise, lean, 'cl' + col, roof)
    e2 = e - rng.uniform(2.5, 3.5)
    gabled(x0 + 0.2, x1 - 0.2, ym, yb, QZ - 0.3, QZ + e2, (x1 - x0) * 0.6, 0.0, 'cl' + back_col, roof)
    front(x0, x1, y0, QZ, QZ + e, rise, lean, k)
    for a, b in PASSAGES:
        if abs(a - x1) < 0.01:
            side_windows(x1, y0 + 1.0, yb - 1.0, 1.0, QZ, 2, lean)
        if abs(b - x0) < 0.01:
            side_windows(x0, y0 + 1.0, yb - 1.0, -1.0, QZ, 2, lean)


# ------------------------------------------------------------------ the street's lamps, the quay's piles, its edge beam, bollards, crates and barrels
for lx in (-55.0, -33.0, -11.0, 11.0, 33.0, 55.0):
    K.lamp(lx, FRONT - 3.5, 4.2 + QZ, 'iron')
for px in [i * 2.5 for i in range(-27, 28)]:
    if abs(px) < math.sqrt((PL.reach - 1.5) ** 2 - QY ** 2):
        limb('bgPile', [P(px, QY - 0.25, -0.6), P(px, QY - 0.25, QZ + 0.25)], 0.2, 0.2, 7)
EDGE = math.sqrt((PL.reach - 1.5) ** 2 - QY ** 2) - 0.5
limb('bgPile', [P(-EDGE, QY - 0.05, QZ + 0.1), P(EDGE, QY - 0.05, QZ + 0.1)], 0.22, 0.22, 7)
for bx in (-52.0, -30.0, -8.0, 14.0, 36.0, 56.0):
    limb('bgIron', [P(bx, QY + 0.8, QZ), P(bx, QY + 0.8, QZ + 0.75)], 0.22, 0.26, 10)
STACKS = ((-52.0, -43.0), (-24.0, -42.5), (-2.0, -43.5), (24.0, -42.5), (50.0, -43.0))
for sx, sy in STACKS:                                                   # crates stacked, barrels beside them
    for _ in range(rng.randint(4, 7)):
        cx, cy = sx + rng.uniform(-2.2, 2.2), sy + rng.uniform(-1.2, 1.2)
        a, cs = rng.uniform(-0.3, 0.3), rng.uniform(0.9, 1.3)
        lvl = rng.choice((0, 0, 1))
        K.turned_box('crate', cx, cy, cs, cs * 0.8, QZ + lvl * 0.95, QZ + lvl * 0.95 + cs * 0.75, a)
    for _ in range(rng.randint(3, 5)):
        bx, by = sx + rng.uniform(2.5, 4.5) * rng.choice((-1, 1)), sy + rng.uniform(-1.0, 1.0)
        limb('bgBarrel', [P(bx, by, QZ), P(bx, by, QZ + 0.55), P(bx, by, QZ + 1.1)], 0.36, 0.36, 12)
        for hz in (0.2, 0.9):
            limb('bgIron', [P(bx, by, QZ + hz - 0.03), P(bx, by, QZ + hz + 0.03)], 0.38, 0.38, 12)


# ------------------------------------------------------------------ the white houses on Floyen's lower slopes
def villa(vx, vy, w, d, col):
    """A white wooden house on the slope: its stone footing showing at the front, two storeys of windows
    and a door, a gabled roof of dark slate."""
    zs = [height(vx + a, vy + b) for a in (0.0, w) for b in (0.0, d)]
    zb, zt = min(zs), (min(zs) + max(zs)) / 2                          # its back set into the slope
    K.box('stone', vx - 0.2, vy - 0.2, vx + w + 0.2, vy + d + 0.2, zb - 0.6, zt + 0.4)
    gabled(vx, vx + w, vy, vy + d, zt + 0.3, zt + 5.6, w * 0.45, 0.0, 'cl' + col, 'roofSlate')
    n = max(2, int(w / 2.4))
    for f in range(2):
        for j in range(n):
            xw = vx + (j + 0.5) * w / n
            if f == 0 and j == n // 2:
                K.opening('door', xw, vy, zt + 0.4, 1.0, 2.1, 0.0, -1.0, 'rect', 0.3)
                continue
            K.window(xw, vy, zt + 1.2 + f * 2.6, 0.9, 1.2, 0.0, -1.0, frame='trim', glass='glass', depth=0.25)


for vx, vy, vw, vd, col in VILLAS:
    villa(vx, vy, vw, vd, col)


# ------------------------------------------------------------------ the woods: smooth crowns in groups, birch and oak and a few pines
CROWNS = {'bgLeaf': [], 'bgLeafLight': [], 'bgPine': []}
for cx, cy, ra in WOODS:
    pts = []
    for _ in range(int(ra * ra * 5)):
        a, dd = rng.uniform(0.0, 2 * math.pi), ra * math.sqrt(rng.random())
        tx, ty = cx + dd * math.cos(a), cy + dd * math.sin(a)
        cr = rng.uniform(2.2, 4.2)
        if math.hypot(tx, ty) > PL.reach - cr - 1.5 or seg_d(tx, ty, TRACK) < 3.5 + cr or any(math.hypot(tx - px, ty - py) < 0.62 * (cr + pr) for px, py, pr in pts):
            continue
        pts.append((tx, ty, cr))
        z = height(tx, ty)
        key = rng.choice(('bgLeaf', 'bgLeaf', 'bgLeafLight', 'bgPine'))
        if key == 'bgPine':
            CROWNS[key].append((P(tx, ty, z + 4.0 + 1.5 * cr), 0.8 * cr * S, 2.0))
        else:
            h = rng.uniform(1.6, 2.4) * cr
            CROWNS[key].append((P(tx, ty, z + h), cr * S, 0.85))
            CROWNS[key].append((P(tx + 0.4 * cr, ty + 0.3 * cr, z + h + 0.35 * cr), 0.7 * cr * S, 0.85))
for vx, vy, vw, vd, _ in VILLAS:                                        # a garden tree or two by each house
    for _ in range(rng.randint(1, 2)):
        tx, ty, cr = vx + rng.choice((-3.5, vw + 3.5)), vy + rng.uniform(1.0, vd), rng.uniform(1.8, 2.8)
        if math.hypot(tx, ty) < PL.reach - cr - 1.5 and seg_d(tx, ty, TRACK) > 3.0 + cr:
            z = height(tx, ty)
            limb('bgBeam', [P(tx, ty, z - 0.2), P(tx, ty, z + 2.5)], 0.18, 0.12, 6)
            CROWNS['bgLeafLight'].append((P(tx, ty, z + 2.4 + cr * 0.8), cr * S, 0.9))
for key, blobs in CROWNS.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)


# ------------------------------------------------------------------ the funicular: its track up the hill, its stations and its car
(ax, ay), (bx, by) = TRACK
TL = math.hypot(bx - ax, by - ay)
tdx, tdy = (bx - ax) / TL, (by - ay) / TL
TA = math.atan2(tdy, tdx)


def on_track(t, a):
    return ax + tdx * t - tdy * a, ay + tdy * t + tdx * a


for a in (-0.7, 0.7):                                                   # its rails
    limb('bgIron', [P(*on_track(t, a), height(*on_track(t, 0.0)) + 0.35) for t in [i * 2.0 for i in range(int(TL / 2.0) + 1)]], 0.07, 0.07, 5)
for i in range(int(TL / 1.4)):                                          # its sleepers
    t = i * 1.4
    zt = height(*on_track(t, 0.0)) + 0.2
    limb('bgBeam', [P(*on_track(t, -1.1), zt), P(*on_track(t, 1.1), zt)], 0.12, 0.12, 4)
for c in range(3):                                                      # the car: three compartments stepped up the slope
    t = 0.5 * TL + (c - 1) * 3.6
    cx, cy = on_track(t, 0.0)
    zb = max(height(*on_track(t - 1.8, 0.0)), height(*on_track(t + 1.8, 0.0))) + 0.6
    K.turned_box('car', cx, cy, 3.5, 2.7, zb, zb + 2.8, TA)
    K.turned_box('glass', cx, cy, 3.3, 2.75, zb + 1.3, zb + 2.3, TA)
    K.turned_box('roofSlate', cx, cy, 3.6, 2.9, zb + 2.8, zb + 3.0, TA)
for (sx, sy), tt in (((ax, ay), -5.0), ((bx, by), 5.0)):                # the stations, at either end
    cx, cy = on_track(tt if tt < 0 else TL + tt, 0.0)
    zs = height(cx, cy)
    K.turned_box('stone', cx, cy, 9.0, 8.0, zs - 0.6, zs + 0.5, TA)
    K.turned_box('clwhite', cx, cy, 8.0, 7.0, zs + 0.5, zs + 5.0, TA)
    K.turned_box('glass', cx, cy, 8.05, 5.0, zs + 1.5, zs + 4.0, TA)
    K.turned_box('roofSlate', cx, cy, 9.0, 8.0, zs + 5.0, zs + 5.4, TA)


# ------------------------------------------------------------------ the boats
class Frame:
    """A boat's own frame: (back from its bow, across to its left, up) in metres, to points in the model,
    its bow at (x, y) on the plan, heading the plan angle `heading`, its keel's line at z0."""

    def __init__(self, x, y, heading, z0):
        self.x, self.y, self.z0, self.heading = x, y, z0, heading
        self.fx, self.fy = math.cos(heading), math.sin(heading)

    def xy(self, s, a):
        return self.x - self.fx * s - self.fy * a, self.y - self.fy * s + self.fx * a

    def p(self, s, a, z):
        return P(*self.xy(s, a), self.z0 + z)

    def box(self, role, s0, s1, a0, a1, z0, z1):
        K.turned_box(role, *self.xy((s0 + s1) / 2, (a0 + a1) / 2), s1 - s0, a1 - a0, self.z0 + z0, self.z0 + z1, self.heading)

    def limb(self, key, pts, r0, r1, sides=8):
        limb(key, [self.p(*q) for q in pts], r0, r1, sides)


def hull(name, F, L, B, D, paint, open_=False, top='bgDeck'):
    """A boat's hull in the frame F: a transom stern, a full middle and a sharp bow sheering up; open,
    with its gunwales and the boards inside, or decked over."""
    rings = []
    for i in range(15):
        t = i / 14                                                      # 0 at the stern, 1 at the bow
        b = max(0.03, 0.5 * B * (0.8 + 0.2 * sst(0.0, 0.4, t)) * math.sqrt(max(0.0, 1.0 - (max(0.0, t - 0.5) / 0.5) ** 2)))
        sh = D * (1.0 + 0.35 * t ** 3)
        kz = -0.4 * D * (1.0 - 0.6 * t)
        ring = [(-b, sh), (-0.96 * b, 0.45 * sh), (-0.6 * b, 0.25 * kz), (0.0, kz), (0.6 * b, 0.25 * kz), (0.96 * b, 0.45 * sh), (b, sh)]
        if open_:
            ring += [(0.85 * b, sh), (0.55 * b, 0.35 * sh), (-0.55 * b, 0.35 * sh), (-0.85 * b, sh)]
        rings.append([F.p(L * (1 - t), a, z) for a, z in ring])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a_, b_ in zip(vs, vs[1:]):
        for j in range(n):
            f = bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
            f.material_index = 0 if j < 6 else 1
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    multi(name, bm, [M[paint], M[top]], smooth=True)


def sheer_band(F, L, B, D, key, drop):
    """A painted band along both sides under the gunwale."""
    for sd in (-1, 1):
        F.limb(key, [(L * (1 - i / 14), sd * (0.5 * B * (0.8 + 0.2 * sst(0.0, 0.4, i / 14)) * math.sqrt(max(0.0, 1.0 - (max(0.0, i / 14 - 0.5) / 0.5) ** 2)) + 0.04),
                      D * (1.0 + 0.35 * (i / 14) ** 3) - drop) for i in range(15)], 0.12, 0.12, 6)


SHIP = Frame(-14.0, QY - 4.2, math.pi, -1.0)                            # the sailing ship, moored along the quay, her bow to the left
hull('bgShipHull', SHIP, 30.0, 7.0, 3.2, 'bgHullBlack')
sheer_band(SHIP, 30.0, 7.0, 3.2, 'bgTrim', 0.45)
SHIP.box('bgDeckhouse', 16.0, 21.0, -1.6, 1.6, 3.2, 5.0)
SHIP.box('glass', 16.2, 20.8, -1.65, 1.65, 3.9, 4.5)
SHIP.limb('bgSpar', [(0.4, 0.0, 4.0), (-7.0, 0.0, 5.6)], 0.22, 0.12, 8)  # the bowsprit
MASTS = ((8.0, 21.0), (19.0, 23.0))
for s, h in MASTS:
    SHIP.limb('bgSpar', [(s, 0.0, 3.0), (s, 0.0, 3.0 + h)], 0.32, 0.16, 10)
    for sd in (-1, 1):                                                  # its shrouds
        for k in range(3):
            SHIP.limb('bgRig', [(s - 1.2 + 1.2 * k, sd * 3.3, 3.6), (s, sd * 0.2, 3.0 + 0.82 * h)], 0.04, 0.04, 4)
for z, half in ((10.0, 6.5), (14.5, 5.2), (18.5, 4.0)):                 # the foremast's yards, their sails furled along them
    SHIP.limb('bgSpar', [(8.3, -half, z), (8.3, half, z)], 0.14, 0.14, 6)
    SHIP.limb('bgSail', [(8.0, -half + 0.4, z - 0.15), (8.0, half - 0.4, z - 0.15)], 0.36, 0.36, 8)
SHIP.limb('bgSpar', [(19.4, 0.0, 6.0), (29.5, 0.0, 5.0)], 0.16, 0.14, 6)  # the main boom, its sail furled on it, and the gaff
SHIP.limb('bgSail', [(19.8, 0.0, 6.35), (28.8, 0.0, 5.4)], 0.42, 0.34, 8)
SHIP.limb('bgSpar', [(19.4, 0.0, 17.0), (26.0, 0.0, 19.5)], 0.13, 0.11, 6)
SHIP.limb('bgRig', [(8.0, 0.0, 3.0 + 21.0), (-7.0, 0.0, 5.6)], 0.04, 0.04, 4)   # the stays
SHIP.limb('bgRig', [(8.0, 0.0, 3.0 + 21.0), (19.0, 0.0, 3.0 + 23.0)], 0.04, 0.04, 4)
SHIP.limb('bgRig', [(19.0, 0.0, 3.0 + 23.0), (30.0, 0.0, 4.0)], 0.04, 0.04, 4)
for s in (3.0, 27.0):                                                   # her mooring lines to the bollards
    qx = SHIP.xy(s, -3.4)[0]
    limb('bgRope', [SHIP.p(s, -3.3, 3.4), P(qx + (3.0 if s < 10 else -3.0), QY + 0.8, QZ + 0.6)], 0.05, 0.05, 4)

BOAT = Frame(46.0, QY - 3.0, math.pi, -0.6)                             # the fishing boat, moored further along
hull('bgFisherHull', BOAT, 12.0, 4.2, 1.8, 'bgHullWhite')
sheer_band(BOAT, 12.0, 4.2, 1.8, 'bgHullBlue', 0.35)
BOAT.box('clwhite', 2.5, 6.0, -1.3, 1.3, 1.8, 4.2)
BOAT.box('glass', 2.4, 6.1, -1.35, 1.35, 3.2, 3.9)
BOAT.box('roofSlate', 2.3, 6.2, -1.45, 1.45, 4.2, 4.35)
BOAT.limb('bgSpar', [(7.0, 0.0, 1.8), (7.0, 0.0, 8.5)], 0.12, 0.08, 6)
BOAT.limb('bgSpar', [(7.0, 0.0, 3.0), (11.0, 0.0, 4.5)], 0.08, 0.07, 6)

FERRY = Frame(*FERRY_AT[:2], FERRY_AT[2], -0.5)                                  # the little harbour ferry, crossing
hull('bgFerryHull', FERRY, 14.0, 4.8, 1.5, 'bgHullBlue')
sheer_band(FERRY, 14.0, 4.8, 1.5, 'bgTrim', 0.3)
FERRY.box('clwhite', 3.5, 10.5, -1.9, 1.9, 1.5, 3.6)
FERRY.box('glass', 3.7, 10.3, -1.95, 1.95, 2.3, 3.1)
FERRY.box('roofSlate', 3.3, 10.7, -2.1, 2.1, 3.6, 3.8)
FERRY.box('clwhite', 4.0, 6.0, -1.0, 1.0, 3.8, 5.2)
FERRY.box('glass', 3.9, 6.1, -1.05, 1.05, 4.4, 5.0)
FOAM = []
for sd in (-1, 1):                                                      # the water churned at her stern, and her bow wave
    FOAM.append((FERRY.p(0.8, sd * 1.0, 0.55), 0.45 * S, 0.3))
    for i in range(3):
        FOAM.append((FERRY.p(14.3 + 0.8 * i, sd * (0.7 + 0.3 * i), 0.55), 0.6 * S, 0.2))
blob_cloud('bgFoamBlobs', M['bgFoam'], FOAM, subdivisions=2)
for k, (rx, ry, hd) in enumerate(((-38.0, QY - 3.0, 0.2), (22.0, QY - 2.6, -0.15), (28.0, QY - 3.2, 0.1))):   # rowing boats along the quay
    hull(f'bgRowing{k}', Frame(rx, ry, hd, -0.25), 4.2, 1.5, 0.6, 'bgHullWhite' if k % 2 else 'bgHullBlue', open_=True)


# ------------------------------------------------------------------ people: along the quay and the street, in the passages, on the boats, by the funicular
spots = []
for _ in range(300):
    if len(spots) == 26:
        break
    sx, sy = rng.uniform(-62.0, 62.0), rng.uniform(QY + 1.5, FRONT - 1.5)
    if math.hypot(sx, sy) < PL.reach - 3.0 and all(math.hypot(sx - a, sy - b) > 4.5 for a, b in STACKS) and all(math.hypot(sx - a, sy - b) > 1.6 for a, b, _ in spots):
        spots.append((sx, sy, QZ))
for a, b in PASSAGES[::2]:
    spots.append(((a + b) / 2, FRONT + rng.uniform(1.0, 6.0), QZ))
spots += [(*SHIP.xy(12.0, 1.0), SHIP.z0 + 3.2), (*SHIP.xy(24.0, -1.0), SHIP.z0 + 3.2), (*FERRY.xy(11.8, 0.8), FERRY.z0 + 1.5),
          (*FERRY.xy(12.5, -1.0), FERRY.z0 + 1.5), (*BOAT.xy(9.0, 0.5), BOAT.z0 + 1.8)]
for t in (-9.0, -7.5):
    sx, sy = on_track(t, 3.0)
    spots.append((sx, sy, height(sx, sy)))
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1360)
K.build({**{'cl' + k: M['cl' + k] for k in CLAD}, 'roofSlate': M['roofSlate'], 'roofTile': M['roofTile'], 'trim': M['bgTrim'], 'glass': M['glass'],
         'door': M['bgDoor'], 'iron': M['bgIron'], 'lampGlass': M['bgTrim'], 'crate': M['bgCrate'], 'stone': M['bgStone'], 'car': M['bgCar'],
         'bgDeckhouse': M['bgDeck']})
for key, bm in LIMBS.items():
    finish(key + 'Limbs', bm, M[key], smooth_sides=True)

# laid out with the harbour front along x: turned so it runs across the view, the harbour nearest
R = Matrix.Rotation(math.radians(-45.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bryggen')
