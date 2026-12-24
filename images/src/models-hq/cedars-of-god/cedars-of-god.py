# The Cedars of God (Arz ar-Rabb) in the high-quality look (hq.py, parts.py), laid out in metres: a piece
# of the old grove of Lebanon cedars high in the Qadisha valley, no mountains: the great trees on their
# massive fluted trunks, each splitting into leaders and thick limbs that hold out its foliage in broad
# flat tiers, one over another, ragged at their edges and flat on top; the rocky ground of the slope, its
# pale limestone breaking through the needle litter and the thin pasture; the low dry-stone wall round
# the grove and the path coming in through its gap, past the small stone chapel with its stone-slabbed
# roof, bell-cote and cross; visitors walking under the trees.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P cedars-of-god.py -- cedars-of-god-1024.png 1024 cedars-of-god.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.042, origin=(0.0, 0.0))
S = PL.S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def lighten_tops(mat, pale, amount):
    """The colour paler where the surface faces the sky: the sunlit tops of the foliage."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    src = base_.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    nor = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], nor.inputs['Vector'])
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(nor.outputs['Z'], r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0.5, 0.95
    r.inputs['To Max'].default_value = amount
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    l.new(src, m.inputs[6])
    m.inputs[7].default_value = lin(pale)
    l.new(m.outputs[2], base_)


FOLIAGE = material('cgFoliage', '#3a5a3b', 0.9, vary='#314e33', vary_scale=7, bump=0.9, bump_scale=170)
lighten_tops(FOLIAGE, '#5b7a52', 0.45)
M['cgFoliage'] = FOLIAGE
M['cgBark'] = cavity(banded(material('cgBark', '#5b4b3e', 0.9, vary='#4a3d32', vary_scale=30, bump=1.2, bump_scale=120), 'X', 0.314 / (0.15 * S),
                            strength=0.8), 0.05, 0.45)
M['cgLimb'] = material('cgLimb', '#56483b', 0.9, vary='#463a2f', vary_scale=30, bump=0.8, bump_scale=120)
M['cgLitter'] = material('cgLitter', '#7d6a50', 0.95, vary='#6c5a43', vary_scale=16, bump=0.7, bump_scale=260)
M['cgPasture'] = material('cgPasture', '#93915f', 0.95, vary='#848252', vary_scale=14, bump=0.6, bump_scale=300)
M['cgPath'] = cavity(material('cgPath', '#c6b99c', 0.9, vary='#b6a98c', vary_scale=60, bump=0.9, bump_scale=240), 0.02, 0.6)
M['cgRock'] = cavity(material('cgRock', '#8c877b', 0.9, vary='#7c776c', vary_scale=12, bump=0.9, bump_scale=120), 0.05, 0.45)
M['cgWall'] = cavity(rubble('cgWall', '#a49d8f', '#c2bbac', 2.2, 1.4, S, vary='#918a7d'), 0.04, 0.45)
M['cgChapel'] = cavity(material('cgChapel', '#d2c7ae', 0.85, vary='#c4b89e', vary_scale=14, bump=0.5, bump_scale=90), 0.03, 0.5)
M['cgQuoin'] = cavity(material('cgQuoin', '#ddd3bb', 0.8, vary='#cfc4ab', vary_scale=14, bump=0.4, bump_scale=90), 0.03, 0.5)
M['cgRoof'] = cavity(banded(material('cgRoof', '#8b867c', 0.85, vary='#7c776d', vary_scale=20, bump=0.6, bump_scale=150), 'Y', 0.314 / (0.3 * S),
                            strength=0.9), 0.03, 0.5)
M['cgDoor'] = material('cgDoor', '#4a3627', 0.75, vary='#3d2c1f', vary_scale=40)
M['cgBell'] = material('cgBell', '#8a6d3b', 0.35, metallic=0.8)

# ------------------------------------------------------------------ the ground
WALL = [(-30.0, -6.0), (-26.0, -15.0), (-18.0, -21.5), (-7.5, -24.5), (-2.4, -25.0)], [(2.4, -25.0), (10.0, -24.0), (20.5, -19.5), (27.5, -11.0), (30.5, -2.0)]
PATH = [(0.6, -36.0), (-0.4, -28.0), (0.2, -20.0), (3.0, -11.0), (2.0, -2.0), (-2.0, 6.0)], [(2.6, -13.0), (8.0, -14.5), (12.2, -14.0)]
CH_X, CH_Y = 15.0, -13.0                           # the chapel's middle


def seg_distance(mx, my, pts):
    best = 99.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((mx - ax) * dx + (my - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(mx - ax - dx * t, my - ay - dy * t))
    return best


def ground(x, y):
    """The slope rising gently to the back, rolling a little."""
    return 0.035 * y + 0.35 * math.sin(0.15 * x + 0.4) * math.sin(0.13 * y - 0.2) + 0.15 * math.sin(0.41 * x) * math.sin(0.37 * y + 1.0)


def inside(x, y):
    """How far inside the grove's wall (x, y) is, roughly: the wall's ring round the trees."""
    return 1.0 - math.hypot(x / 30.0, (y - 4.0) / 29.0)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if min(seg_distance(mx, my, p) for p in PATH) < 1.1 + 0.15 * math.sin(0.9 * mx):
        return 2
    if nz < 0.93:
        return 3
    patch = math.sin(0.33 * mx + 0.5) * math.sin(0.29 * my - 0.4)
    return 0 if inside(mx, my) + 0.06 * patch > 0.0 else 1


NAMES = ['cgLitter', 'cgPasture', 'cgPath', 'cgRock']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=280, segs=840, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the cedars
PLATE = ((0.3, -0.25), (0.7, -0.2), (0.95, -0.25), (1.0, -0.05), (0.97, 0.2), (0.85, 0.42), (0.5, 0.5), (0.15, 0.52))


def plate(name, px, py, pz, pr, th, rr):
    """One flat tier of foliage reaching pr from (px, py), th thick, flat on top, its edge ragged with the
    fans of its shoots."""
    p1, p2, p3 = rr.uniform(0.0, 6.28), rr.uniform(0.0, 6.28), rr.uniform(0.0, 6.28)
    ts = [2 * math.pi * j / 72 for j in range(72)]
    edge = [1.0 + 0.1 * math.sin(3 * t + p1) + 0.07 * math.sin(7 * t + p2) + 0.05 * math.sin(12 * t + p3) for t in ts]
    rings = [[PL.p(px + pr * f * e * math.cos(t), py + pr * f * e * math.sin(t), pz + dz * th) for e, t in zip(edge, ts)] for f, dz in PLATE]
    loft(name, M['cgFoliage'], rings)


def cedar(name, cx, cy, H, R, seed):
    """A Lebanon cedar H metres tall, its tiers reaching about R from its trunk: the massive fluted trunk
    flaring at its foot, the leaders it splits into, the limbs out to each tier, and the tiers themselves,
    broad, flat and ragged-edged, the top one as flat as a table."""
    rr = random.Random(seed)
    z0 = ground(cx, cy)
    rt = 0.11 * R
    zs = z0 + 0.4 * H                                   # where the trunk splits
    pf = rr.uniform(0.0, 6.28)
    rings = []
    for k in range(9):
        f = k / 8
        z = z0 - 0.6 + f * (zs - z0 + 0.6)
        r = rt * (0.85 + 0.75 * (1.0 - smooth(f / 0.35)))
        ts = [2 * math.pi * j / 24 for j in range(24)]
        fl = [r * (1.0 + 0.13 * math.sin(5 * t + pf + 0.7 * f)) for t in ts]       # the trunk's flutes
        rings.append([PL.p(cx + q * math.cos(t), cy + q * math.sin(t), z) for q, t in zip(fl, ts)])
    loft(name + 'Trunk', M['cgBark'], rings)
    tiers = []
    widths = (0.92, 1.0, 0.82, 0.62) if H < 18.0 else (0.92, 1.02, 0.9, 0.74, 0.56)
    for i, wf in enumerate(widths):
        ri = R * wf * rr.uniform(0.9, 1.04)
        a, off = rr.uniform(0.0, 6.28), rr.uniform(0.06, 0.2) * R * (1.0 - 0.15 * i)
        tz = zs + 0.2 + i * (H - zs - 0.6) / (len(widths) - 0.5) + rr.uniform(-0.4, 0.4)
        tiers.append((cx + off * math.cos(a), cy + off * math.sin(a), tz, ri))
    leaders = []
    for k in range(rr.choice((2, 3))):                  # the leaders the trunk splits into, leaning out
        a = rr.uniform(0.0, 6.28)
        top = (cx + 0.18 * R * math.cos(a), cy + 0.18 * R * math.sin(a), tiers[-1][2] - 0.2)
        mid = (cx + 0.1 * R * math.cos(a), cy + 0.1 * R * math.sin(a), 0.5 * (zs + top[2]))
        leaders.append((mid, top))
        tube(f'{name}Leader{k}', M['cgBark'], [PL.p(cx, cy, zs - 1.0), PL.p(*mid), PL.p(*top)], 0.55 * rt * S)
    th = 0.75 + 0.03 * R
    for i, (tx, ty, tz, ri) in enumerate(tiers):        # the limbs held out under each tier, and the tier's sprays
        for k in range(3):
            a = rr.uniform(0.0, 6.28)
            sx, sy = leaders[k % len(leaders)][0][0], leaders[k % len(leaders)][0][1]
            reach = ri * rr.uniform(0.45, 0.6)
            tube(f'{name}Limb{i}{k}', M['cgLimb'], [PL.p(sx, sy, tz - 1.6), PL.p(tx + 0.5 * reach * math.cos(a), ty + 0.5 * reach * math.sin(a), tz - 0.9),
                                                     PL.p(tx + reach * math.cos(a), ty + reach * math.sin(a), tz - 0.5)], (0.32 - 0.03 * i) * rt * S)
        plate(f'{name}Tier{i}', tx, ty, tz, ri, th, rr)
        b1 = rr.uniform(0.0, 6.28)
        for b in (b1, b1 + rr.uniform(1.8, 3.4)):       # sprays reaching out further on two sides, a little higher or lower
            plate(f'{name}Spray{i}{b:.2f}', tx + 0.45 * ri * math.cos(b), ty + 0.45 * ri * math.sin(b), tz + rr.uniform(-0.45, 0.3), 0.58 * ri, 0.8 * th, rr)


TREES = [(-12.0, 9.0, 20.0, 10.0, 1), (9.0, 15.0, 21.0, 10.5, 2), (-21.0, -4.5, 17.0, 8.5, 3), (16.5, -0.5, 17.0, 8.5, 4),
         (-4.0, -7.0, 15.0, 7.5, 5), (-17.0, 18.0, 16.0, 8.0, 6), (22.0, 17.0, 14.0, 6.5, 7)]
for k, (cx, cy, h, r, seed) in enumerate(TREES):
    cedar(f'cedar{k}', cx, cy, h, r, seed)

# ------------------------------------------------------------------ the dry-stone wall round the grove, the rocks
for part in WALL:
    for (ax, ay), (bx, by) in zip(part, part[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 1.5))
        for k in range(n):                              # in short runs, each stepping with the ground
            x0, y0 = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            x1, y1 = ax + (bx - ax) * (k + 1) / n, ay + (by - ay) * (k + 1) / n
            ln = math.hypot(x1 - x0, y1 - y0)
            ox, oy = -(y1 - y0) / ln * 0.35, (x1 - x0) / ln * 0.35
            zw = min(ground(x0, y0), ground(x1, y1))
            K.solid('wall', [(x0 + ox, y0 + oy), (x1 + ox, y1 + oy), (x1 - ox, y1 - oy), (x0 - ox, y0 - oy)], zw - 0.3, zw + 1.0)
rng = random.Random(77)
ROCKS = []
for k in range(34):                                 # limestone breaking through: low outcrops, half buried
    x, y = rng.uniform(-31.0, 31.0), rng.uniform(-31.0, 31.0)
    r, a = rng.uniform(0.7, 1.6), rng.uniform(0.0, 3.14)
    if PL.r(x, y) < PL.reach - 2.5 and min(seg_distance(x, y, p) for p in PATH) > 2.6 and math.hypot(x - CH_X, y - CH_Y) > 7.5:
        for u, f in ((-0.9, 0.7), (0.0, 1.0), (0.8, 0.8), (1.5, 0.55)):
            ROCKS.append((PL.p(x + u * r * math.cos(a), y + u * r * math.sin(a), ground(x, y) - 0.35 * r * f), f * r * S, 0.55))
blob_cloud('rocks', M['cgRock'], ROCKS, subdivisions=2)

# ------------------------------------------------------------------ the chapel
W, D, HW_, RISE = 6.0, 9.0, 4.4, 2.6                # its width, its length, its walls' height, its roof's rise
zc = min(ground(CH_X + sx * W / 2, CH_Y + sy * D / 2) for sx in (-1, 1) for sy in (-1, 1))
x0, x1, y0, y1 = CH_X - W / 2, CH_X + W / 2, CH_Y - D / 2, CH_Y + D / 2
K.box('chapel', x0, y0, x1, y1, zc - 0.5, zc + HW_)
for yy in (y0, y1 - 0.4):                           # the gables
    K.prism_y('chapel', yy, yy + 0.4, [(x0, zc + HW_), (x1, zc + HW_), (CH_X, zc + HW_ + RISE)])
for sx in (-1.0, 1.0):                              # the stone slabs of the roof
    K.prism_y('roof', y0 - 0.35, y1 + 0.35, [(CH_X + sx * (W / 2 + 0.4), zc + HW_ - 0.3), (CH_X + sx * (W / 2 + 0.4), zc + HW_ - 0.1),
                                              (CH_X, zc + HW_ + RISE + 0.25), (CH_X, zc + HW_ + RISE + 0.05)])
for qx in (x0, x1):                                 # the quoins, long and short in turn up each corner
    for qy in (y0, y1):
        for k in range(6):
            zq = zc + 0.05 + k * 0.72
            lx, ly = (0.9, 0.45) if k % 2 else (0.45, 0.9)
            sx, sy = (1.0 if qx > CH_X else -1.0), (1.0 if qy > CH_Y else -1.0)
            K.box('quoin', qx - sx * lx + sx * 0.06, qy - sy * ly + sy * 0.06, qx + sx * 0.06, qy + sy * 0.06, zq, zq + 0.66)
door = [(-0.75, zc), (0.75, zc)] + [(0.75 * math.cos(math.pi * k / 8), zc + 2.3 + 0.75 * math.sin(math.pi * k / 8)) for k in range(9)]
K.relief('door', CH_X, y0, 0.0, -1.0, -0.1, 0.05, door)
surround = [(1.05, zc)] + [(1.05 * math.cos(math.pi * k / 8), zc + 2.3 + 1.05 * math.sin(math.pi * k / 8)) for k in range(9)] + [(-1.05, zc)]
K.relief('quoin', CH_X, y0, 0.0, -1.0, -0.1, 0.03, surround)
for wy in (CH_Y - 2.0, CH_Y + 1.5):                 # narrow arched windows down the side
    for sx in (-1.0, 1.0):
        K.relief('door', CH_X + sx * W / 2, wy, sx, 0.0, -0.1, 0.04, [(-0.3, zc + 2.0), (0.3, zc + 2.0), (0.3, zc + 3.1), (0.0, zc + 3.4), (-0.3, zc + 3.1)])
zb = zc + HW_ + RISE                                # the bell-cote on the front gable, its bell and its cross
for sx in (-1.0, 1.0):
    K.box('quoin', CH_X + sx * 0.75 - 0.2, y0 + 0.02, CH_X + sx * 0.75 + 0.2, y0 + 0.42, zb - 0.6, zb + 1.5)
K.prism_x('quoin', CH_X - 1.05, CH_X + 1.05, [(y0 - 0.02, zb + 1.5), (y0 + 0.46, zb + 1.5), (y0 + 0.46, zb + 1.75), (y0 + 0.22, zb + 2.0),
                                             (y0 - 0.02, zb + 1.75)])
BELL = [(0.0, 0.0), (0.32 * S, 0.0), (0.26 * S, 0.2 * S), (0.18 * S, 0.55 * S), (0.0, 0.62 * S)]
lathe('bell', M['cgBell'], BELL, PL.p(CH_X, y0 + 0.22, zb + 0.55).to_tuple(), segs=16)
K.box('quoin', CH_X - 0.06, y0 + 0.16, CH_X + 0.06, y0 + 0.28, zb + 2.0, zb + 2.9)
K.box('quoin', CH_X - 0.35, y0 + 0.16, CH_X + 0.35, y0 + 0.28, zb + 2.45, zb + 2.57)

# ------------------------------------------------------------------ visitors
SPOTS = []
for x, y in ((0.0, -27.0), (0.6, -21.5), (1.4, -16.0), (2.6, -8.0), (6.4, -14.2), (10.6, -14.6), (2.2, -1.0), (-0.8, 3.6), (-7.5, -0.5), (8.4, 4.0)):
    SPOTS.append((x, y, ground(x, y)))
K.people(SPOTS, PL.people_scale(1.0), seed=1843)
K.build({'wall': M['cgWall'], 'chapel': M['cgChapel'], 'roof': M['cgRoof'], 'quoin': M['cgQuoin'], 'door': M['cgDoor']})

# turned a little, so the chapel's front and the path face the camera
R_TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('cedars-of-god')
