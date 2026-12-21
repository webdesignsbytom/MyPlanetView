# The Great Mosque of Agadez, Niger, in the high-quality look (hq.py, parts.py), laid out in metres: its
# minaret of mud brick, rebuilt in 1844 on the one of 1515, twenty-seven metres high, the tallest mud-brick
# minaret in the world: square, its faces drawn in as it rises, bristling with thirteen rows of acacia
# beams (toron) that hold it together and carry the masons who replaster it, the little lantern on top
# with its pointed corners. The flat-roofed prayer hall round its foot, its parapet of little points, its
# water spouts and its doorways; the old town's two-storey houses of the Agadez style round the square,
# their parapets and the frames drawn in relief round their doors (only the square's sides, so nothing
# hides the hall); the sand, neem trees and people.
# The square is drawn smaller than it is.
# Run: blender -b --factory-startup -P agadez.py -- agadez-1024.png 1024 agadez.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1844)
PL = Plan(0.056, origin=(0.0, 3.0))
S = PL.S
M['agSand'] = material('agSand', '#d9b07a', 0.95, vary='#cc9f69', vary_scale=4, bump=0.25, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['agSand']   # hq.py paints the rim as the ground meeting it
M['agMud'] = cavity(material('agMud', '#a8653d', 0.96, vary='#985a35', vary_scale=9, bump=0.55, bump_scale=140), 0.03, 0.45)
M['agMudLight'] = cavity(material('agMudLight', '#bf7c4f', 0.95, vary='#b06f45', vary_scale=9, bump=0.5, bump_scale=140), 0.03, 0.5)
M['agHouse'] = cavity(material('agHouse', '#c48a5c', 0.95, vary='#b67c50', vary_scale=8, bump=0.45, bump_scale=140), 0.03, 0.45)
M['agHouseB'] = cavity(material('agHouseB', '#b5784c', 0.95, vary='#a86d43', vary_scale=8, bump=0.45, bump_scale=140), 0.03, 0.45)
M['agToron'] = material('agToron', '#5e4330', 0.85, vary='#433022', vary_scale=40)
M['agDoor'] = material('agDoor', '#3a2a1d', 0.85)
M['agNeem'] = material('agNeem', '#5f8a3c', 0.85, vary='#4f7a32', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
TORON = []


def square(cx, cy, h, rc=0.35, n=2):
    """A square's outline with slightly rounded corners, counter-clockwise."""
    pts = []
    for qx, qy, a0 in ((1, -1, -math.pi / 2), (1, 1, 0.0), (-1, 1, math.pi / 2), (-1, -1, math.pi)):
        for k in range(n + 1):
            a = a0 + math.pi / 2 * k / n
            pts.append((cx + qx * (h - rc) + rc * math.cos(a), cy + qy * (h - rc) + rc * math.sin(a)))
    return pts


def beam(x0, y0, x1, y1, z, w=0.12):
    length = math.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / length * w, (x1 - x0) / length * w
    K.solid('toron', [(x0 - px, y0 - py), (x1 - px, y1 - py), (x1 + px, y1 + py), (x0 + px, y0 + py)], z - w, z + w)


# ------------------------------------------------------------------ the minaret
MX, MY = 0.0, 6.0
Z0, ZT = 5.6, 27.0                      # its foot on the prayer hall's roof, its top


def half(z):
    """The minaret's half-width at height z: drawn in as it rises, its faces a little hollow."""
    t = (z - 0.0) / ZT
    return 5.0 - 3.55 * t + 0.55 * math.sin(math.pi * t) * (1 - t) - 0.35 * t * t


rings = []
for j in range(17):
    z = -0.2 + (ZT + 0.2) * j / 16
    rings.append([PL.p(x, y, z).to_tuple() for x, y in square(MX, MY, half(z), rc=0.5)])
loft('minaret', M['agMud'], rings, cap=True, smooth=True)
for k in range(13):                                                             # the thirteen rows of toron
    z = 3.0 + (ZT - 4.2) * k / 12
    h = half(z) - 0.12
    n = max(2, int(2 * h / 1.25))
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
        for i in range(n):
            u = -h + 2 * h * (i + 0.5) / n + rng.uniform(-0.1, 0.1)
            x, y = MX + nx * h - ny * u, MY + ny * h + nx * u
            out = 1.0 + rng.uniform(-0.15, 0.2)
            TORON.append((x - nx * 0.6, y - ny * 0.6, x + nx * out, y + ny * out, z + rng.uniform(-0.1, 0.1)))
for k in range(3):                                                              # the little windows up its front
    z = 9.0 + 5.5 * k
    K.opening('door', MX, MY - half(z) + 0.1, z, 0.55, 0.9, 0.0, -1.0, 'rect', 0.4)
# the lantern on top: a little room, its parapet and pointed corners, the crown
LH = half(ZT) - 0.15
K.box('mudLight', MX - LH, MY - LH, MX + LH, MY + LH, ZT - 0.1, ZT + 0.35)
K.box('mud', MX - LH + 0.5, MY - LH + 0.5, MX + LH - 0.5, MY + LH - 0.5, ZT + 0.3, ZT + 2.1)
K.opening('door', MX, MY - LH + 0.5, ZT + 0.5, 0.5, 1.0, 0.0, -1.0, 'rect', 0.4)
K.box('mudLight', MX - LH + 0.3, MY - LH + 0.3, MX + LH - 0.3, MY + LH - 0.3, ZT + 2.05, ZT + 2.35)
for sx in (-1, 1):
    for sy in (-1, 1):
        lathe(f'lantern{sx}{sy}', M['agMudLight'], [(0.32 * S, 0.0), (0.26 * S, 0.5 * S), (0.0, 1.5 * S)], PL.p(MX + sx * (LH - 0.15), MY + sy * (LH - 0.15), ZT + 0.3),
              segs=8, smooth=True)
lathe('crown', M['agMudLight'], [(0.5 * S, 0.0), (0.42 * S, 0.6 * S), (0.0, 2.2 * S)], PL.p(MX, MY, ZT + 2.3), segs=10, smooth=True)

# ------------------------------------------------------------------ the prayer hall round its foot
HX0, HX1, HY0, HY1, HH = -13.0, 12.0, -1.5, 14.5, 5.6
K.solid('mud', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], -0.2, HH)
K.box('mudLight', HX0 - 0.15, HY0 - 0.15, HX1 + 0.15, HY1 + 0.15, HH - 0.6, HH - 0.25)          # the band under the parapet
K.merlons([(HX0 + 0.3, HY0 + 0.3), (HX1 - 0.3, HY0 + 0.3), (HX1 - 0.3, HY1 - 0.3), (HX0 + 0.3, HY1 - 0.3)], HH, w=0.6, h=1.0, step=1.5, depth=0.55,
          role='mud', caps='mudLight')
for k in range(9):                                                              # the doorways and buttresses along its front
    x = HX0 + 1.6 + (HX1 - HX0 - 3.2) * k / 8
    if k % 2 == 0:
        K.side_prism('mud', x, HY0, 0.0, -1.0, 1.0, [(0.0, -0.2), (0.8, -0.2), (0.4, HH - 0.2), (0.0, HH + 0.4)])
        lathe(f'buttCone{k}', M['agMudLight'], [(0.35 * S, 0.0), (0.0, 1.2 * S)], PL.p(x, HY0 - 0.2, HH + 0.35), segs=8)
    else:
        K.opening('door', x, HY0, 0.0, 1.3, 2.6, 0.0, -1.0, 'pointed', 0.5)
        K.relief('mudLight', x, HY0, 0.0, -1.0, -0.05, 0.12, [(-1.15, 2.4), (-0.7, 3.4), (0.0, 3.8), (0.7, 3.4), (1.15, 2.4), (0.9, 2.4), (0.0, 3.4), (-0.9, 2.4)])
for nx, ny, x0, y0, x1, y1 in ((0.0, -1.0, HX0, HY0, HX1, HY0), (-1.0, 0.0, HX0, HY0, HX0, HY1), (1.0, 0.0, HX1, HY0, HX1, HY1)):   # the water spouts
    length = math.hypot(x1 - x0, y1 - y0)
    for k in range(int(length / 3.0)):
        t = (k + 0.5) / int(length / 3.0)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        TORON.append((x - nx * 0.3, y - ny * 0.3, x + nx * 1.1, y + ny * 1.1, HH - 0.95))
for z in (1.9, 3.6):                                                            # toron in the hall's walls
    for x in [HX0 + 1.0 + 1.6 * i for i in range(int((HX1 - HX0 - 2.0) / 1.6) + 1)]:
        if any(abs(x - (HX0 + 1.6 + (HX1 - HX0 - 3.2) * k / 8)) < 0.9 for k in range(9)):
            continue
        TORON.append((x, HY0 + 0.4, x, HY0 - 0.6, z))

# ------------------------------------------------------------------ the old town's houses round the square
HOUSES = [(-21.0, -6.0, 6.0, 7.0, 6.6, 0), (-19.5, 5.5, 6.5, 6.0, 7.2, 1), (19.0, -7.5, 6.0, 7.0, 7.0, 1), (20.0, 4.0, 6.0, 6.5, 6.2, 0)]
for k, (cx, cy, w, d, h, kind) in enumerate(HOUSES):
    corners = [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]
    if max(PL.r(x, y) for x, y in corners) > PL.reach - 0.8:
        continue
    role = 'house' if kind == 0 else 'houseB'
    K.solid(role, corners, -0.2, h)
    # its street front (the side houses toward the square, the front ones toward us): the doorway in its
    # relief frame, the upper windows, the parapet's points
    ax, ay = -math.copysign(1.0, cx), 0.0
    fx, fy = cx + ax * w / 2, cy + ay * d / 2
    K.opening('door', fx, fy, 0.0, 1.1, 2.2, ax, ay, 'rect', 0.4)
    K.relief(role, fx, fy, ax, ay, -0.05, 0.14, [(-1.3, -0.2), (1.3, -0.2), (1.3, 3.2), (0.0, 3.9), (-1.3, 3.2)])
    for u in (-1.6, 1.6):
        K.opening('door', fx - ay * u, fy + ax * u, h - 2.4, 0.55, 0.75, ax, ay, 'rect', 0.4)
    K.box('mudLight' if kind else 'house', cx - w / 2 - 0.1, cy - d / 2 - 0.1, cx + w / 2 + 0.1, cy + d / 2 + 0.1, h - 0.1, h + 0.35)
    for x, y in corners:
        ix, iy = x - math.copysign(0.35, x - cx), y - math.copysign(0.35, y - cy)
        lathe(f'houseCone{k}{x:.0f}{y:.0f}', M['agMudLight'], [(0.4 * S, 0.0), (0.3 * S, 0.6 * S), (0.0, 1.4 * S)], PL.p(ix, iy, h + 0.3), segs=8, smooth=True)
    for u in (-w / 4, w / 4) if ay else (-d / 4, d / 4):                      # its water spouts
        x, y = fx - ay * u, fy + ax * u
        TORON.append((x - ax * 0.3, y - ay * 0.3, x + ax * 0.9, y + ay * 0.9, h - 0.6))

# ------------------------------------------------------------------ neem trees and people
LEAVES = []
for k, (x, y) in enumerate(((-14.0, -10.0), (15.0, -11.5), (-17.0, 15.0), (16.5, 15.5))):
    if PL.r(x, y) + 3.5 < PL.reach - 0.8:
        tube(f'neem{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.2, y, 2.6), PL.p(x - 0.3, y + 0.3, 4.0)], 0.32 * S)
        for j in range(18):
            a = rng.uniform(0.0, 6.283)
            dd = rng.uniform(0.0, 2.6)
            LEAVES.append((PL.p(x + dd * math.cos(a), y + dd * math.sin(a), 4.8 + rng.uniform(-0.6, 0.9)).to_tuple(), rng.uniform(1.1, 1.5) * S, 0.7))
blob_cloud('neems', M['agNeem'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-9.0, 9.0), rng.uniform(-12.0, -4.0)) for _ in range(11)], PL.people_scale(), seed=1844)
for x0, y0, x1, y1, z in TORON:
    beam(x0, y0, x1, y1, z)

K.build({'mud': M['agMud'], 'mudLight': M['agMudLight'], 'house': M['agHouse'], 'houseB': M['agHouseB'], 'toron': M['agToron'], 'door': M['agDoor']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('agadez')
