# The Rock-Hewn Churches of Ivanovo, Bulgaria, in the high-quality look (hq.py, parts.py), laid out in
# metres (the gorge drawn smaller, to fit): a stretch of the pale limestone cliff over the Rusenski Lom,
# its face in beds that jut and recede, an overhang along its top, the oak wood on the plateau above. Cut
# into the face, the hermits' churches: the Church of the Holy Virgin high up in its cave mouth, the
# ruined stone front built across it with its arched doorway and windows, the steel stair climbing the
# face in two flights to the landing at its door; lower down the Buried Church behind the stub of its
# front wall, a chapel with an arched door and window, the Gospodev Dol chapel, a hermit's cell, and
# the rows of square sockets where the wooden galleries' beams once ran. Below, the scree slope with its
# boulders and the path along the cliff's foot, the river with a wooden footbridge, the meadow, trees,
# people.
# The ground is one piece with the base (ground_tile), its cut down the edge showing the rock.
# Run: blender -b --factory-startup -P ivanovo.py -- ivanovo-1024.png 1024 ivanovo.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1232)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S

def streaked(mat, colour, size):
    """Dark weathering streaks running down a rock face: a noise stretched upright mixes in `colour`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    mp, noise, ramp, mix = n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeValToRGB'), n.new('ShaderNodeMix')
    mp.inputs['Scale'].default_value = (1.0 / size, 1.0 / size, 0.12 / size)
    noise.inputs['Scale'].default_value = 1.0
    noise.inputs['Detail'].default_value = 4.0
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.52, 0.72
    ramp.color_ramp.elements[1].color = (0.75, 0.75, 0.75, 1.0)
    mix.data_type = 'RGBA'
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], noise.inputs['Vector'])
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], mix.inputs['Factor'])
    l.new(src, mix.inputs[6])
    mix.inputs[7].default_value = lin(colour)
    l.new(mix.outputs[2], base)
    return mat


M['ivRock'] = cavity(streaked(layered('ivRock', ['#d6cdb8', '#bfb59e', '#e0d8c6', '#b0a68e', '#d0c6b0'], scale=0.314 / (2.7 * S), distortion=2.2, rough=0.9,
                                      bump=0.7, bump_scale=70), '#8f8a7c', 2.2 * S), 0.05, 0.45)
M['ivBoulder'] = cavity(material('ivBoulder', '#a99f88', 0.95, vary='#958b75', vary_scale=8, bump=0.6, bump_scale=60), 0.05, 0.5)
M['ivWall'] = cavity(rubble('ivWall', '#d8ccb2', '#ab9e83', 0.6, 0.3, S, vary='#c9bb9e'), 0.03, 0.45)
M['ivIron'] = material('ivIron', '#3b3f44', 0.45, metallic=0.6)
M['ivWood'] = cavity(material('ivWood', '#7a5a3c', 0.8, vary='#6b4f35', vary_scale=20), 0.02, 0.5)
M['ivGrass'] = material('ivGrass', '#7da04c', 0.9, vary='#6d9244', vary_scale=12, bump=0.25, bump_scale=200)
M['ivForest'] = material('ivForest', '#5f7f3f', 0.92, vary='#6b8a45', vary_scale=9, bump=0.3, bump_scale=160)
M['ivScree'] = material('ivScree', '#c2b9a2', 0.95, vary='#ada38a', vary_scale=18, bump=0.5, bump_scale=260)
M['ivGravel'] = material('ivGravel', '#d8cbab', 0.95, vary='#cbbd99', vary_scale=14, bump=0.2, bump_scale=220)
M['ivWater'] = material('ivWater', '#4d7f72', 0.06, vary='#5a8d7c', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['ivBank'] = material('ivBank', '#8b8259', 0.95, vary='#7b744f', vary_scale=10)

ALCOVES = [(-4.0, 12.8, 13.5, 9.4, 2.8),         # the Holy Virgin: middle x, floor z, width, height, depth
           (17.0, 6.2, 7.0, 5.0, 1.6),           # the Buried Church
           (-25.0, 10.0, 6.0, 5.0, 1.6),         # a chapel
           (30.0, 14.0, 5.0, 4.5, 1.4),          # Gospodev Dol
           (8.0, 18.5, 3.4, 2.8, 1.0)]           # a cell
RIVER0, RIVER1, WL = -22.0, -12.0, -1.0          # the river's banks and water
FOOT = 4.2                                       # the scree's top at the cliff's foot
PATH = [(-60.0, -6.0), (-34.0, -6.0), (-25.0, -2.5), (-16.0, -2.5), (0.0, -2.0), (14.0, -1.0), (30.0, 1.5), (60.0, 6.0)]
BRIDGE_X = -22.0


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def yc(X):
    """The cliff face's line (the gorge bends round, the ends further back)."""
    return 3.0 + 0.0035 * X * X


def ztop(X):
    return 26.0 + 1.5 * math.sin(X / 13.0)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def talus(X, Y):
    """The scree from the cliff's foot down to the river bank, with its humps."""
    t = ease((yc(X) + 2.8 - Y) / 15.0)
    return FOOT - (FOOT - 0.6) * t + 0.5 * math.sin(X * 0.21 + Y * 0.3) * math.sin(X * 0.13 - 0.7) * (1.0 - t)


def gh(X, Y):
    c = yc(X)
    if Y > c + 3.6:
        return ztop(X) + 0.3 * math.sin(X * 0.17) * math.sin(Y * 0.21)
    if Y > c + 2.8:
        return FOOT + (ztop(X) - FOOT) * (Y - c - 2.8) / 0.8
    if Y > RIVER1 + 2.0:
        return talus(X, Y)
    if Y > RIVER1:
        return WL + (talus(X, RIVER1 + 2.0) - WL) * ease((Y - RIVER1) / 2.0)
    if Y > RIVER0:
        return WL
    return WL + (0.3 - WL) * ease((RIVER0 - Y) / 2.5) + 0.25 * math.sin(X * 0.15) * ease((RIVER0 - 3.0 - Y) / 5.0)


def seg_dist(X, Y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - ax - t * dx, Y - ay - t * dy)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if RIVER0 - 0.2 < Y < RIVER1 + 0.2 and z / S < WL + 0.05:
        return 2
    if RIVER0 - 2.0 < Y < RIVER1 + 1.2:
        return 5
    if any(seg_dist(X, Y, *a, *b) < 1.3 for a, b in zip(PATH, PATH[1:])) or (abs(X - BRIDGE_X) < 1.2 and RIVER0 - 6.0 < Y < RIVER1 + 4.0):
        return 1
    c = yc(X)
    if Y > c + 3.6:
        return 6 if math.sin(X * 0.23 + Y * 0.11) + math.sin(Y * 0.31 - X * 0.07) > 0.3 else 0
    if Y > RIVER1 + 1.2:
        if nz < 0.7:
            return 3
        return 3 if math.sin(X * 0.5 + 1.3 * math.sin(Y * 0.4)) + math.sin(Y * 0.7 + X * 0.2) > 1.2 - 0.12 * (Y - RIVER1) else 0
    return 0


def side(z, x, y):
    X, Y = plan_of(x, y)
    return 4 if z / S > (talus(X, min(Y, yc(X) + 2.8)) if Y < yc(X) + 3.6 else FOOT) + 0.8 else 5


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S,
                   [M['ivGrass'], M['ivGravel'], M['ivWater'], M['ivScree'], M['ivRock'], M['ivBank'], M['ivForest']], pick, rings=320, segs=1000,
                   side=side, side_rows=30)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the cliff face: beds jutting and receding, the overhang, the cave mouths
def arch_inside(u, v):
    """How far inside an arched cave mouth a point is (u across, -1..1; v up, 0..1): above 0 inside."""
    if v < 0.0 or v > 1.0:
        return -1.0
    hw = 1.0 if v < 0.55 else math.sqrt(max(0.0, 1.0 - ((v - 0.55) / 0.45) ** 2))
    return min(hw - abs(u), v * 4.0, (1.0 - v) * 4.0 if v > 0.55 else 1.0)


def face_d(X, z):
    """How far the rock stands out from the face's line towards the river (metres; less inside a cave)."""
    band = z / 2.7 + 0.25 * math.sin(X * 0.08)
    f = band - math.floor(band)
    d = 0.6 * (1.0 - f) ** 3 + 0.35 * math.sin(X * 0.31 + z * 0.17) * math.sin(z * 0.9 + X * 0.05) + 0.2 * math.sin(X * 0.9 + 2.0 * z)
    d += (0.9 * max(0.0, math.sin(X * 0.13 + 1.0)) + 0.5 * math.sin(X * 0.05 + 2.0)) * ease((z - 3.0) / 6.0)
    for xf, wf in ((-37.0, 0.8), (-19.0, 0.6), (-12.5, 0.5), (4.5, 0.7), (23.5, 0.6), (35.0, 0.9), (42.0, 0.5)):
        d -= 0.9 * math.exp(-((X - xf - 0.6 * math.sin(z * 0.4)) / wf) ** 2)
    d += 1.1 * ease((z - ztop(X) + 4.5) / 3.0)
    for cx, cz, w, h, dep in ALCOVES:
        m = arch_inside((X - cx) / (w / 2), (z - cz) / h)
        if m > 0.0:
            d -= dep * ease(m / 0.18)
    return d


XMAX = 0.0
while math.hypot(XMAX + 0.35, yc(XMAX + 0.35) + 3.8) < PL.reach - 0.3:
    XMAX += 0.35
rings = []
NX = int(2 * XMAX / 0.35)
for i in range(NX + 1):
    X = -XMAX + 2 * XMAX * i / NX
    c, zt = yc(X), ztop(X)
    zb = FOOT - 2.5
    ring = []
    for j in range(96):
        z = zb + (zt - zb) * j / 95
        ring.append(PL.p(X, c - face_d(X, z), z))
    dt = face_d(X, zt)
    ring += [PL.p(X, c - dt * 0.55 + 0.5, zt + 0.2), PL.p(X, c + 1.4, zt + 0.25), PL.p(X, c + 3.0, zt + 0.15), PL.p(X, c + 3.9, zt + 0.05),
             PL.p(X, c + 3.9, zt - 3.0), PL.p(X, c + 3.9, zb)]
    rings.append(ring)
loft('cliff', M['ivRock'], rings, cap=True, smooth=False)


def face_y(X, z):
    return yc(X) - face_d(X, z)


# ------------------------------------------------------------------ the Holy Virgin: the ruined stone front across its cave mouth, the landing, the stair
HX, HZ = ALCOVES[0][0], ALCOVES[0][1]
HY = yc(HX) + 0.6
for x0, x1, hf in ((HX - 4.6, HX - 1.0, lambda t: HZ + 4.6 + 0.6 * t), (HX + 1.0, HX + 4.6, lambda t: HZ + 5.0 - 1.6 * t)):
    cuts = [x0]
    while cuts[-1] < x1 - 1.4:
        cuts.append(cuts[-1] + rng.uniform(0.6, 1.3))
    cuts.append(x1)
    for a, b in zip(cuts, cuts[1:]):
        K.box('wall', a, HY - 0.35, b, HY + 0.35, HZ - 0.4, round((hf((a + b - 2 * x0) / 2 / (x1 - x0)) + rng.uniform(-0.3, 0.3)) / 0.3) * 0.3)
K.box('wall', HX - 1.0, HY - 0.35, HX + 1.0, HY + 0.35, HZ + 3.0, HZ + 4.2)
K.relief('trim', HX, HY - 0.35, 0.0, -1.0, -0.1, 0.18, Kit.arch_band(2.3, 3.25, 1.7, 2.95, 'round'))
K.opening('shade', HX, HY - 0.35, HZ, 1.7, 2.95, 0.0, -1.0, 'round', 0.3)
for x in (HX - 2.9, HX + 2.9):
    K.window(x, HY - 0.35, HZ + 1.5, 0.7, 1.3, 0.0, -1.0, shape='round', frame='trim', glass='shade', bars=False)
PY0, PY1 = face_y(HX, HZ) - 2.0, HY - 0.36
K.box('iron', HX - 7.0, PY0, HX + 2.5, PY1, HZ - 0.25, HZ - 0.05)
K.parapet([(HX - 7.0, PY0), (HX + 2.5, PY0), (HX + 2.5, PY1)], HZ - 0.05, h=1.05, spacing=1.2, role='iron')
for x in (HX - 6.6, HX + 2.1):
    K.box('iron', x - 0.08, PY0 + 0.1, x + 0.08, PY0 + 0.26, FOOT - 1.0, HZ - 0.25)
SY = PY0 + 0.75                                     # the stair's middle line, along the face
FL = [(-25.0, talus(-25.0, SY) + 0.2, -16.5, 8.6), (-15.0, 8.6, HX - 7.0, HZ - 0.05)]
for k, (xa, za, xb, zb) in enumerate(FL):
    n = int((zb - za) / 0.28)
    for i in range(n):
        x = xa + (xb - xa) * (i + 0.5) / n
        z = za + (zb - za) * (i + 1) / n
        K.box('iron', x - (xb - xa) / n / 2 - 0.02, SY - 0.6, x + (xb - xa) / n / 2 + 0.02, SY + 0.6, z - 0.06, z)
    for o in (-0.65, 0.65):
        bar(f'stringer{k}{o}', M['ivIron'], PL.p(xa, SY + o, za - 0.3), PL.p(xb, SY + o, zb - 0.1), 0.12 * S)
        bar(f'rail{k}{o}', M['ivIron'], PL.p(xa, SY + o, za + 1.0), PL.p(xb, SY + o, zb + 1.0), 0.07 * S)
        for t in (0.0, 0.33, 0.66, 1.0):
            x, z = xa + (xb - xa) * t, za + (zb - za) * t
            K.box('iron', x - 0.04, SY + o - 0.04, x + 0.04, SY + o + 0.04, z, z + 1.0)
    for t in (0.2, 0.6, 1.0):
        x, z = xa + (xb - xa) * t, za + (zb - za) * t
        K.box('iron', x - 0.09, SY - 0.09, x + 0.09, SY + 0.09, talus(x, SY) - 0.5, z - 0.2)
K.box('iron', -16.5, SY - 0.7, -15.0, SY + 0.7, 8.4, 8.6)
K.parapet([(-16.5, SY - 0.7), (-15.0, SY - 0.7)], 8.6, h=1.0, spacing=0.7, role='iron')
K.box('iron', -16.0, SY - 0.09, -15.5, SY + 0.09, talus(-15.75, SY) - 0.5, 8.4)

# ------------------------------------------------------------------ the other churches: doorways, windows, the Buried Church's wall, the beam sockets
for (cx, cz, w, h, dep), doors in zip(ALCOVES[1:], (((0.0, 1.5, 2.4, 'round'),), ((-0.8, 1.2, 2.2, 'round'), (1.4, 0.6, 0.9, 'round')),
                                                    ((0.0, 1.3, 2.3, 'round'),), ((-0.6, 0.6, 0.8, 'rect'), (0.6, 0.6, 0.8, 'rect')))):
    for du, dw, dh, shape in doors:
        x = cx + du
        z = cz + (0.0 if dh > 1.5 else 1.2)
        K.opening('shade', x, face_y(x, z + dh / 2) - 0.05, z, dw, dh, 0.0, -1.0, shape, 0.5)
BX_, BZ_ = ALCOVES[1][0], ALCOVES[1][1]
BY_ = yc(BX_) - 0.2
for a, b, top in ((BX_ - 3.2, BX_ - 1.0, 1.5), (BX_ - 1.0, BX_ - 0.2, 0.9), (BX_ + 0.9, BX_ + 2.0, 1.2), (BX_ + 2.0, BX_ + 3.2, 2.1)):
    K.box('wall', a, BY_ - 0.3, b, BY_ + 0.3, BZ_ - 0.6, BZ_ + top)
for z, x0, x1 in ((11.2, -15.0, 9.0), (8.4, 9.5, 24.0), (16.5, 14.0, 26.0)):
    for k in range(int((x1 - x0) / 1.3) + 1):
        x = x0 + 1.3 * k
        if not any(arch_inside((x - cx) / (w / 2 + 0.6), (z - cz + 0.4) / (h + 0.8)) > 0.0 for cx, cz, w, h, dep in ALCOVES):
            K.opening('shade', x, face_y(x, z + 0.2), z, 0.36, 0.36, 0.0, -1.0, 'rect', 0.8)

# ------------------------------------------------------------------ the footbridge, boulders, bushes on the ledges, trees, people
BZ0 = 0.9
K.box('wood', BRIDGE_X - 1.1, RIVER0 - 2.5, BRIDGE_X + 1.1, RIVER1 + 2.5, BZ0 - 0.25, BZ0)
for sx in (-1, 1):
    K.box('wood', BRIDGE_X + sx * 1.05 - 0.07, RIVER0 - 2.5, BRIDGE_X + sx * 1.05 + 0.07, RIVER1 + 2.5, BZ0 + 0.95, BZ0 + 1.08)
    for k in range(9):
        y = RIVER0 - 2.4 + (RIVER1 - RIVER0 + 4.8) * k / 8
        K.box('wood', BRIDGE_X + sx * 1.05 - 0.07, y - 0.07, BRIDGE_X + sx * 1.05 + 0.07, y + 0.07, BZ0 - 0.1, BZ0 + 1.0)
for y in (RIVER0 + 2.5, (RIVER0 + RIVER1) / 2, RIVER1 - 2.5):
    K.box('wood', BRIDGE_X - 0.9, y - 0.2, BRIDGE_X + 0.9, y + 0.2, WL - 0.8, BZ0 - 0.24)
for k in range(22):
    X = rng.uniform(-40.0, 40.0)
    Y = rng.uniform(RIVER1 + 4.0, yc(X) - 1.5)
    if any(seg_dist(X, Y, *a, *b) < 2.2 for a, b in zip(PATH, PATH[1:])) or PL.r(X, Y) > PL.reach - 3.0 or abs(X + 20.0) < 6.0 and Y > -2.0:
        continue
    K.blob('boulder', X, Y, talus(X, Y) + 0.2, rng.uniform(0.6, 1.3), squat=0.7)
for k, (x, z) in enumerate(((-34.0, 8.2), (-30.0, 13.6), (-18.0, 16.2), (-12.0, 5.6), (3.0, 10.9), (11.0, 13.6), (22.0, 10.9), (25.0, 19.0), (36.0, 8.2),
                            (-38.0, 18.9), (14.0, 21.6), (-20.0, 24.0))):
    y = face_y(x, z) - 0.3
    for j in range(3):
        K.blob('bush' if k % 2 else 'bushDark', x + rng.uniform(-0.9, 0.9), y - rng.uniform(0.0, 0.5), z + rng.uniform(0.1, 0.6), rng.uniform(0.6, 1.0), squat=0.8)
OAKS = [(X + rng.uniform(-2.5, 2.5), Y + rng.uniform(-2.0, 2.0)) for X in range(-44, 45, 8) for Y in range(10, 48, 7)]
for k, (X, Y) in enumerate(OAKS):
    if Y < yc(X) + 6.0:
        continue
    h = rng.uniform(9.0, 12.5)
    r = h * 0.36
    if PL.r(X, Y) > PL.reach - 1.25 * r - 0.5:
        continue
    p = PL.p(X, Y, gh(X, Y))
    tree(f'oak{k}', p.x, p.y, h=h * S, r=r * S, z=p.z, mat='leafDark' if k % 3 else 'leaf')
for k, (x, y, h, r) in enumerate(((-38.0, -5.0, 8.0, 3.0), (-42.0, 2.0, 9.0, 3.2), (39.0, 2.0, 8.5, 3.0), (34.0, -6.0, 7.0, 2.6), (-33.0, -27.5, 7.5, 2.8),
                                  (31.0, -29.0, 7.0, 2.6), (8.0, -30.0, 5.5, 2.2))):
    p = PL.p(x, y, gh(x, y))
    tree(f'tree{k}', p.x, p.y, h=h * S, r=r * S, z=p.z, mat='leaf' if k % 2 else 'leafDark')
K.people([(BRIDGE_X, -17.5, BZ0), (-30.0, -5.0, talus(-30.0, -5.0)), (2.0, -2.0, talus(2.0, -2.0)), (-20.75, SY, (FL[0][1] + 8.6) / 2), (-13.0, SY, 10.7),
          (HX - 4.0, PY0 + 1.0, HZ), (20.0, -0.5, talus(20.0, -0.5)), (-6.0, -28.0, 0.3)], PL.people_scale(), seed=1232)
K.build({'wall': M['ivWall'], 'trim': M['ivWall'], 'shade': M['shadow'], 'iron': M['ivIron'], 'wood': M['ivWood'], 'boulder': M['ivBoulder'], 'bush': M['leaf'],
         'bushDark': M['leafDark']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('ivanovo')
