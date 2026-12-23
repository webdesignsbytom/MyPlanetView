# The Wooden Hypostyle Mosques of Anatolia in the high-quality look (hq.py, parts.py), laid out in metres: the
# Great Mosque of Afyonkarahisar (Ulu Cami, 1272) standing for the group, from outside. Its long stone hall
# under a low hipped roof of lead on the deep wooden eaves of its timber ceiling, the plinth, the string
# course, the two rows of windows (square and grilled below, pointed above), the stone portal in its
# frame with the door at the heart of its arches; the brick minaret at its corner on a stone base, banded
# with turquoise tiles, its balcony on corbels and its lead cone; the cobbled square in front with its plane
# trees and people, and the old town's houses round it under their hipped tile roofs.
# Run: blender -b --factory-startup -P wooden-hypostyle-mosques.py -- wooden-hypostyle-mosques-1024.png 1024 wooden-hypostyle-mosques.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1272)
PL = Plan(0.042, origin=(0.0, 0.0))
S = PL.S


def joints(mat, strength):
    """Ashlar's joints made shallower (its mortar colour multiplies the stone's)."""
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeBump':
            nd.inputs['Strength'].default_value = strength
    return mat


M['ahStone'] = cavity(joints(ashlar('ahStone', '#c2b193', '#e2e2e2', '#b5a484', 0.8, 0.45, S, rough=0.88), 0.3), 0.025, 0.45)
M['ahStone2'] = cavity(joints(ashlar('ahStone2', '#cdbf9f', '#e6e6e6', '#c1b292', 1.0, 0.5, S, rough=0.85), 0.3), 0.02, 0.45)
M['ahTrim'] = cavity(material('ahTrim', '#ddd1b4', 0.8, vary='#d1c4a5', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.5)
M['ahWood'] = material('ahWood', '#7b5235', 0.75, vary='#6c4629', vary_scale=30, bump=0.3, bump_scale=260)
M['ahLead'] = material('ahLead', '#7f7b76', 0.55, vary='#77736e', vary_scale=8, bump=0.15, bump_scale=120)          # lead, a little warm
M['ahLeadDark'] = material('ahLeadDark', '#6c6863', 0.5)
M['ahBrick'] = cavity(joints(ashlar('ahBrick', '#ad6040', '#e0e0e0', '#a0573a', 0.32, 0.08, S, rough=0.85), 0.25), 0.02, 0.45)
M['ahTile'] = material('ahTile', '#2f9d9b', 0.35, vary='#2a8f8e', vary_scale=40)
M['ahGold'] = material('ahGold', '#c9a24a', 0.35, metallic=0.9)
M['ahGlass'] = material('ahGlass', '#2b3135', 0.3)
M['ahShade'] = material('ahShade', '#2e2924', 0.9)
M['ahDoor'] = material('ahDoor', '#5b3a24', 0.7, vary='#4f321f', vary_scale=40)
M['ahIron'] = material('ahIron', '#2f2f31', 0.5, metallic=0.6)
M['ahRender'] = material('ahRender', '#f0e7d6', 0.9, vary='#e6dcc8', vary_scale=10, bump=0.15, bump_scale=240)
M['ahRender2'] = material('ahRender2', '#ead3ad', 0.9, vary='#dfc79f', vary_scale=10, bump=0.15, bump_scale=240)
M['ahRender3'] = material('ahRender3', '#e9d6cf', 0.9, vary='#ddc9c1', vary_scale=10, bump=0.15, bump_scale=240)
M['ahRoof'] = material('ahRoof', '#b65a3b', 0.8, vary='#a54f33', vary_scale=18, bump=0.3, bump_scale=200)
M['ahRoof2'] = material('ahRoof2', '#a85236', 0.8, vary='#9a4930', vary_scale=18, bump=0.3, bump_scale=200)
M['ahCobble'] = material('ahCobble', '#a99d89', 0.93, vary='#9b8f7b', vary_scale=14, bump=0.4, bump_scale=420)
M['ahPave'] = material('ahPave', '#cfc2a3', 0.9, vary='#c4b697', vary_scale=10, bump=0.2, bump_scale=300)
M['ahLampGlass'] = material('ahLampGlass', '#f3e2b0', 0.4)
M['ahCrown'] = material('ahCrown', '#5b8a3a', 0.85, vary='#4f7c33', vary_scale=14, bump=0.4, bump_scale=90)

X0, X1, Y0, Y1 = -15.0, 15.0, -16.0, 20.0                # the hall: its portal front to the camera, the qibla wall at the back
WH = 8.0                                                # its walls' height
PLAZA = (-15.0, 15.0, -27.0, Y0)                        # the square before the portal
MX, MY = X1 + 2.9, Y0 + 2.9                              # the minaret at the hall's front corner


def in_box(x, y, b, g=0.0):
    return b[0] - g <= x <= b[1] + g and b[2] - g <= y <= b[3] + g


# ------------------------------------------------------------------ the old town's houses: tight clusters beside and behind the hall, lanes between
HOUSES = []


def cluster(edge, axis, sense, lo, hi):
    """Rows of houses packed out from the hall's side (edge, on x or y) towards the rim, lanes between, while they fit inside it."""
    a = lo
    while a < hi - 4.5:
        span = rng.uniform(6.0, 7.5)
        b = edge
        while True:
            depth = rng.uniform(6.0, 8.0)
            b0, b1 = (b, b + sense * depth)
            u0, u1 = min(b0, b1), max(b0, b1)
            v0, v1 = a + rng.uniform(0.0, 0.5), min(a + span, hi)
            box = (u0, u1, v0, v1) if axis == 'x' else (v0, v1, u0, u1)
            if max(PL.r(px, py) for px in box[:2] for py in box[2:]) > PL.reach - 3.0:
                break
            HOUSES.append(box)
            b = b1 + sense * rng.uniform(1.6, 2.2)                                   # a lane
        a += span + rng.uniform(1.6, 2.2)


cluster(X0 - 4.4, 'x', -1.0, -9.0, 20.0)                                           # left of the hall
cluster(X1 + 5.5, 'x', 1.0, -3.0, 20.0)                                            # right of it, behind the minaret
cluster(Y1 + 3.5, 'y', 1.0, -14.0, 14.0)                                           # behind it

# ------------------------------------------------------------------ the ground: cobbled lanes, the paved square fraying into them, the hall's apron


def ground_kind(x, y):
    if in_box(x, y, (X0, X1, Y0, Y1), 2.5) or math.hypot(x - MX, y - MY) < 4.5:
        return 1
    if in_box(x, y, (PLAZA[0] - 3.0, PLAZA[1] + 3.0, PLAZA[2] - 4.0, PLAZA[3])):
        fray = 1.6 * mnoise.noise(Vector((x * 0.9, y * 0.9, 5.0)))
        if y > PLAZA[2] + 2.0 * mnoise.noise(Vector((x * 0.2, 0.5, 2.0))) + fray and PLAZA[0] + fray < x < PLAZA[1] - fray:
            return 1
    return 0


ground_tile(lambda x, y: 0.0, [M['ahCobble'], M['ahPave']], lambda z, nzv, x, y: ground_kind(x / S, y / S), rings=200, segs=720)
K = Kit(PL)

# ------------------------------------------------------------------ the hall
HALL = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
K.box('stone', X0, Y0, X1, Y1, -0.2, WH)
K.plinth('stone2', HALL, h=1.1, out=0.3)
K.string_course('trim', HALL, 4.3, out=0.2, h=0.3)
K.band('trim', HALL, WH - 0.5, WH, 0.25)
K.band('wood', HALL, WH, WH + 0.45, 0.9)                                            # the deep wooden eaves
RX0, RY0, RX1, RY1, RZ, RISE = X0 - 1.2, Y0 - 1.2, X1 + 1.2, Y1 + 1.2, WH + 0.4, 5.2
K.hip('lead', RX0, RY0, RX1, RY1, RZ, RISE, over=0.0)
W2 = (RX1 - RX0) / 2
RC, RR = (RY0 + RY1) / 2, ((RY1 - RY0) - (RX1 - RX0)) / 2                       # the ridge's middle and half-length


def roof_z(x, y):
    return RZ + RISE * min(W2, x - RX0, RX1 - x, y - RY0, RY1 - y) / W2


def roll(role, a, b, half, up):
    """A raised roll lying on the roof from a to b (plan points): a standing seam, a hip, the ridge."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    ex, ey = -dy / L * half, dx / L * half
    bm = K.bm(role)

    def prof(p):
        z = roof_z(*p)
        return [bm.verts.new(PL.p(p[0] + ex, p[1] + ey, z - 0.03)), bm.verts.new(PL.p(p[0] - ex, p[1] - ey, z - 0.03)), bm.verts.new(PL.p(p[0], p[1], z + up))]
    add_prism(bm, prof(b), prof(a))


SEAM = 1.25
for k in range(int((RY1 - RY0 - 2.0) / SEAM)):                                     # the seams on the long sides, up to a hip or the ridge
    y = RY0 + 1.0 + SEAM * (k + 0.5)
    top = min(W2, y - RY0, RY1 - y) - 0.2
    for x0, sx in ((RX0, 1.0), (RX1, -1.0)):
        roll('seam', (x0 + sx * 0.05, y), (x0 + sx * top, y), 0.07, 0.09)
for k in range(int((RX1 - RX0 - 2.0) / SEAM)):                                     # and on the hipped ends
    x = RX0 + 1.0 + SEAM * (k + 0.5)
    top = min(x - RX0, RX1 - x) - 0.2
    for y0, sy in ((RY0, 1.0), (RY1, -1.0)):
        roll('seam', (x, y0 + sy * 0.05), (x, y0 + sy * top), 0.07, 0.09)
for (cx, cy), ey in (((RX0, RY0), RC - RR), ((RX1, RY0), RC - RR), ((RX0, RY1), RC + RR), ((RX1, RY1), RC + RR)):
    roll('leadDark', (cx, cy), (0.0, ey), 0.2, 0.2)                                 # the hips
roll('leadDark', (0.0, RC - RR - 0.2), (0.0, RC + RR + 0.2), 0.24, 0.26)            # the ridge
for (ax, ay), (bx, by), (nx, ny) in (((X0, Y0), (X1, Y0), (0.0, -1.0)), ((X1, Y0), (X1, Y1), (1.0, 0.0)), ((X0, Y1), (X0, Y0), (-1.0, 0.0))):
    L = math.hypot(bx - ax, by - ay)
    n = int(L / 4.6)
    for j in range(n):
        t = (j + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if ny < 0 and abs(x) < 4.6:
            continue                                                                # the portal's place
        if nx > 0 and y < Y0 + 5.0:
            continue                                                                # behind the minaret
        K.window(x, y, 1.5, 1.3, 1.8, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True)
        K.window(x, y, 5.2, 1.0, 1.9, nx, ny, shape='pointed', frame='trim', glass='glass', sill=False, hood=None, bars=False)

# the portal: a stone frame standing out from the front, the door at the heart of its pointed arches
K.box('stone2', -4.2, Y0 - 1.2, 4.2, Y0 + 0.2, -0.2, WH + 0.9)
PF = [(-4.2, Y0 - 1.2), (4.2, Y0 - 1.2), (4.2, Y0 + 0.2), (-4.2, Y0 + 0.2)]
K.band('trim', PF, WH + 0.4, WH + 0.9, 0.2)
K.band('trim', PF, -0.2, 0.9, 0.15)
K.relief('trim', 0.0, Y0 - 1.2, 0.0, -1.0, -0.1, 0.18, [(-3.5, 0.6), (-3.1, 0.6), (-3.1, WH - 0.3), (3.1, WH - 0.3), (3.1, 0.6), (3.5, 0.6), (3.5, WH + 0.1), (-3.5, WH + 0.1)])
K.portal(0.0, Y0 - 1.2, 0.0, 2.6, 4.8, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='shade', door='door')
K.relief('tile', 0.0, Y0 - 1.2, 0.0, -1.0, -0.1, 0.12, [(-1.6, 6.3), (1.6, 6.3), (1.6, 7.1), (-1.6, 7.1)])        # the inscription panel over it

# ------------------------------------------------------------------ the minaret: stone base, brick shaft banded with turquoise tiles, balcony, cone
K.box('stone2', MX - 2.5, MY - 2.5, MX + 2.5, MY + 2.5, -0.2, 7.0)
MB = [(MX - 2.5, MY - 2.5), (MX + 2.5, MY - 2.5), (MX + 2.5, MY + 2.5), (MX - 2.5, MY + 2.5)]
K.band('trim', MB, -0.2, 1.0, 0.2)
K.band('trim', MB, 6.6, 7.0, 0.2)
for nx, ny in ((0.0, -1.0), (1.0, 0.0)):
    K.opening('shade', MX + nx * 2.5, MY + ny * 2.5, 2.4, 0.9, 2.2, nx, ny, 'pointed', 0.3)
lathe('minaretFoot', M['ahBrick'], [(2.45 * S, 0.0), (2.2 * S, 0.8 * S), (1.75 * S, 1.6 * S), (1.75 * S, 1.65 * S)], PL.p(MX, MY, 7.0), segs=8)
lathe('minaretShaft', M['ahBrick'], [(1.75 * S, 0.0), (1.55 * S, 17.0 * S)], PL.p(MX, MY, 8.6), segs=24)
for k, z in enumerate((10.0, 14.5, 19.0, 23.6)):                                   # the glazed tile bands
    r = 1.75 - (z - 8.6) * 0.2 / 17.0 + 0.04
    lathe(f'tileBand{k}', M['ahTile'], [((r - 0.2) * S, 0.0), (r * S, 0.0), (r * S, 0.9 * S), ((r - 0.2) * S, 0.9 * S)], PL.p(MX, MY, z), segs=24)
lathe('balconyCorbel', M['ahTrim'], [(1.6 * S, 0.0), (1.9 * S, 0.4 * S), (2.1 * S, 0.5 * S), (2.35 * S, 0.9 * S), (2.6 * S, 1.0 * S), (2.6 * S, 1.25 * S), (1.0 * S, 1.25 * S)],
      PL.p(MX, MY, 25.0), segs=24)
lathe('balconyRail', M['ahTrim'], [(2.5 * S, 0.0), (2.55 * S, 0.0), (2.55 * S, 1.0 * S), (2.45 * S, 1.0 * S), (2.45 * S, 0.0)], PL.p(MX, MY, 26.2), segs=24)
lathe('minaretTop', M['ahBrick'], [(1.4 * S, 0.0), (1.35 * S, 4.0 * S)], PL.p(MX, MY, 26.1), segs=24)
lathe('minaretTopBand', M['ahTile'], [(1.2 * S, 0.0), (1.42 * S, 0.0), (1.42 * S, 0.6 * S), (1.2 * S, 0.6 * S)], PL.p(MX, MY, 29.2), segs=24)
lathe('minaretCone', M['ahLead'], [(1.6 * S, 0.0), (1.2 * S, 1.6 * S), (0.0, 5.0 * S)], PL.p(MX, MY, 30.0), segs=24)
lathe('minaretAlem', M['ahGold'], [(0.0, 0.0), (0.12 * S, 0.1 * S), (0.3 * S, 0.5 * S), (0.12 * S, 0.9 * S), (0.25 * S, 1.2 * S), (0.0, 1.7 * S)], PL.p(MX, MY, 34.9), segs=12, smooth=True)
for k in range(6):
    a = 2 * math.pi * (k + 0.5) / 6
    K.opening('shade', MX + 1.37 * math.cos(a), MY + 1.37 * math.sin(a), 26.5, 0.5, 1.6, math.cos(a), math.sin(a), 'pointed', 0.25)

# ------------------------------------------------------------------ the houses: render walls, hipped tile roofs
for k, (x0, x1, y0, y1) in enumerate(HOUSES):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    K.house(x0, y0, x1, y1, rng.choice((6.4, 7.0, 7.4)), rng.choice(('render', 'render', 'render2', 'render3')), roof=rng.choice(('roof', 'roof2')),
            trim='trim', front=(0.0, -1.0), roof_kind='hip', shutters='wood', door='door')

# ------------------------------------------------------------------ plane trees on the square, people
CROWNS = []
for k, (x, y) in enumerate(((24.0, -14.0), (-25.5, -14.5))):                       # two clumps of plane trees, beside the facade, clear of it and the minaret
    for j in range(4):
        tx, ty = x + rng.uniform(-3.2, 3.2), y + rng.uniform(-3.2, 3.2)
        if PL.r(tx, ty) + 3.0 > PL.reach - 1.0 or in_box(tx, ty, PLAZA, -1.0):
            continue
        h = rng.uniform(6.5, 8.5)
        tube(f'planeTrunk{k}_{j}', M['trunk'], [PL.p(tx, ty, -0.2), PL.p(tx + 0.3, ty, h - 2.0)], 0.32 * S)
        for i in range(7):
            a, dd = rng.uniform(0.0, 6.283), rng.uniform(0.0, 2.0)
            CROWNS.append((PL.p(tx + dd * math.cos(a), ty + dd * math.sin(a), h + rng.uniform(-0.6, 0.8)).to_tuple(), rng.uniform(1.7, 2.3) * S, 0.85))
blob_cloud('planes', M['ahCrown'], CROWNS, subdivisions=2)
# ------------------------------------------------------------------ the şadırvan at the square's front-left, lamps and benches along its front
FX, FY = -9.0, -23.0
lathe('sadirvanBasin', M['ahStone2'], [(2.0 * S, 0.0), (2.0 * S, 0.8 * S), (1.75 * S, 0.8 * S), (1.75 * S, 0.55 * S), (0.0, 0.55 * S)], PL.p(FX, FY, -0.1), segs=8)
lathe('sadirvanRim', M['ahTrim'], [(1.7 * S, 0.0), (2.1 * S, 0.0), (2.1 * S, 0.15 * S), (1.7 * S, 0.15 * S)], PL.p(FX, FY, 0.7), segs=8)
lathe('sadirvanSpout', M['ahTrim'], [(0.45 * S, 0.0), (0.3 * S, 0.6 * S), (0.5 * S, 0.8 * S), (0.0, 1.1 * S)], PL.p(FX, FY, 0.45), segs=12)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    cylinder(f'sadirvanPost{k}', M['ahWood'], 0.13 * S, 2.6 * S, PL.p(FX + 2.35 * math.cos(a), FY + 2.35 * math.sin(a), 0.0), segs=8)
lathe('sadirvanEave', M['ahWood'], [(2.95 * S, 0.0), (2.95 * S, 0.3 * S), (2.2 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(FX, FY, 2.6), segs=8)
lathe('sadirvanDome', M['ahLead'], [(2.2 * math.cos(t * math.pi / 2) * S, 1.9 * math.sin(t * math.pi / 2) * S) for t in (j / 10 for j in range(11))],
      PL.p(FX, FY, 3.0), segs=24, smooth=True)
lathe('sadirvanAlem', M['ahGold'], [(0.0, 0.0), (0.08 * S, 0.05 * S), (0.2 * S, 0.3 * S), (0.08 * S, 0.55 * S), (0.0, 0.9 * S)], PL.p(FX, FY, 4.85), segs=10, smooth=True)
for k, x in enumerate((-10.5, -3.5, 3.5, 10.5)):
    K.lamp(x, -28.4, h=3.8, role='iron')
    if k in (1, 2, 3):
        bx = x + (2.2 if k < 3 else -2.2)
        K.box('wood', bx - 0.9, -29.0, bx + 0.9, -28.55, 0.42, 0.52)                  # a bench, its seat on two stone feet
        K.box('wood', bx - 0.9, -29.0, bx + 0.9, -28.9, 0.49, 0.95)
        for u in (-0.7, 0.7):
            K.box('trim', bx + u - 0.1, -28.95, bx + u + 0.1, -28.6, -0.1, 0.46)

SPOTS = []
for _ in range(400):
    if len(SPOTS) >= 14:
        break
    x, y = rng.uniform(-12.0, 12.0), rng.uniform(-25.0, -18.5)
    if all(math.hypot(x - a, y - b) > 2.2 for a, b in SPOTS) and abs(x) > 1.6 and math.hypot(x - FX, y - FY) > 3.4:
        SPOTS.append((x, y))
K.people(SPOTS, PL.people_scale(), seed=1272)

K.build({'stone': M['ahStone'], 'stone2': M['ahStone2'], 'trim': M['ahTrim'], 'wood': M['ahWood'], 'lead': M['ahLead'], 'tile': M['ahTile'],
         'glass': M['ahGlass'], 'shade': M['ahShade'], 'door': M['ahDoor'], 'iron': M['ahIron'], 'render': M['ahRender'], 'render2': M['ahRender2'],
         'render3': M['ahRender3'], 'roof': M['ahRoof'], 'roof2': M['ahRoof2'], 'seam': M['ahLead'], 'leadDark': M['ahLeadDark'], 'lampGlass': M['ahLampGlass']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')                                    # the portal and the minaret turned a little to the camera
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('wooden-hypostyle-mosques')
