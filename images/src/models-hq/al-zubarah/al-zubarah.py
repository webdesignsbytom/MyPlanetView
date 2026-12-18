# Al Zubarah Fort in the high-quality look (hq.py, parts.py), laid out in metres: the square fort of 1938 on
# the sand of Qatar's north-west coast, its walls of coral stone and beach rock under lime plaster, three round
# towers and one square tower at its angles, all crowned with stepped pointed merlons; the wooden gate in the
# south wall, slit windows, triangular vents under the parapet and wooden spouts; inside, the rooms along the
# walls behind an arcade round the court. On the sand outside, the low stone walls of the ruined pearling
# town, a camel and people.
# Run: blender -b --factory-startup -P al-zubarah.py -- al-zubarah-1024.png 1024 al-zubarah.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline, wood_material

setup(top='sand')
rng = random.Random(1938)
PL = Plan(0.058, origin=(1.0, 2.0))
S = PL.S
M['azPlaster'] = cavity(material('azPlaster', '#e4d5b6', 0.88, vary='#d6c5a4', vary_scale=14, bump=0.3, bump_scale=220), 0.03, 0.5)
M['azPlaster2'] = cavity(material('azPlaster2', '#d6c4a1', 0.9, vary='#c8b592', vary_scale=14, bump=0.35, bump_scale=220), 0.03, 0.5)
M['azCoral'] = cavity(material('azCoral', '#c5b18c', 0.93, vary='#b39f7b', vary_scale=40, bump=0.7, bump_scale=160), 0.03, 0.45)
M['azWood'] = wood_material('azWood', '#7b5535', '#55381f')
M['azCourt'] = material('azCourt', '#e1cba0', 0.95, vary='#d4bc90', vary_scale=20, bump=0.25, bump_scale=300)
M['azRuin'] = cavity(material('azRuin', '#c9b48e', 0.95, vary='#b6a07a', vary_scale=30, bump=0.7, bump_scale=140), 0.03, 0.45)
M['azPath'] = material('azPath', '#d9c296', 0.95, vary='#ccb489', vary_scale=40, bump=0.2, bump_scale=400)
M['azCamel'] = material('azCamel', '#c4996a', 0.85, vary='#b4895c', vary_scale=30, bump=0.2, bump_scale=200)
M['azShrub'] = material('azShrub', '#8f9a5c', 0.9, vary='#7e894e', vary_scale=30)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def stepped_merlons(a, b, z, step=1.5, role='plaster'):
    """The Gulf's stepped merlons along a parapet's line: a block, a narrower block on it and a pointed cap."""
    (ax, ay), (bx, by) = a, b
    length = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    n = max(1, int(length / step))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.turned_box(role, x, y, 0.95, 0.55, z - 0.1, z + 0.55, ang)
        K.turned_box(role, x, y, 0.55, 0.5, z + 0.5, z + 0.95, ang)
        bmesh.ops.create_cone(K.bm(role), cap_ends=True, segments=4, radius1=0.38 * S, radius2=0.0, depth=0.5 * S,
                              matrix=Matrix.Translation(PL.p(x, y, z + 1.2)) @ Matrix.Rotation(ang + math.pi / 4, 4, 'Z'))


def vents(x, y, nx, ny, z, length, n):
    """The little triangular vents in a row under a parapet."""
    for k in range(n):
        u = -length / 2 + length * (k + 0.5) / n
        K.relief('dark', x - ny * u, y + nx * u, nx, ny, -0.1, 0.06, [(-0.3, z), (0.3, z), (0.0, z + 0.55)])


def round_tower(name, x, y, r, h):
    lathe(name, M['azPlaster'], [((r + 0.35) * S, -0.2 * S), ((r + 0.35) * S, 1.1 * S), (r * S, 1.4 * S), (r * S, h * S), (0.0, h * S)], PL.p(x, y, 0.0), segs=40)
    lathe(name + 'Foot', M['azCoral'], [((r + 0.45) * S, -0.2 * S), ((r + 0.45) * S, 1.0 * S), ((r + 0.2) * S, 1.15 * S)], PL.p(x, y, 0.0), segs=40)
    lathe(name + 'Ring', M['azPlaster2'], [((r + 0.22) * S, 0.0), ((r + 0.22) * S, 0.45 * S), ((r - 0.01) * S, 0.45 * S)], PL.p(x, y, h - 1.5), segs=40)
    pts = [(x + (r - 0.3) * math.cos(k * math.pi / 7), y + (r - 0.3) * math.sin(k * math.pi / 7)) for k in range(14)]
    for k in range(14):
        stepped_merlons(pts[k], pts[(k + 1) % 14], h, step=1.4)
    for k in range(10):
        a = math.pi * 0.6 + k * 2 * math.pi / 10
        c, s_ = math.cos(a), math.sin(a)
        if k % 2:
            K.opening('dark', x + r * c, y + r * s_, h - 3.6, 0.3, 1.2, c, s_, 'rect', 0.3)
        K.relief('dark', x + r * c, y + r * s_, c, s_, -0.1, 0.06, [(-0.3, h - 1.0), (0.3, h - 1.0), (0.0, h - 0.45)])
        K.turned_box('wood', x + (r + 0.4) * c, y + (r + 0.4) * s_, 1.0, 0.22, h - 0.7, h - 0.5, a)


# ------------------------------------------------------------------ the fort's walls
FX0, FY0, FX1, FY1 = -10.0, -9.0, 12.0, 13.0
WH = 7.2
OUT = rect(FX0, FY0, FX1, FY1)
T = 1.3
for (ax, ay, bx, by) in ((FX0, FY0, FX1, FY0 + T), (FX1 - T, FY0, FX1, FY1), (FX0, FY1 - T, FX1, FY1), (FX0, FY0, FX0 + T, FY1)):
    K.box('plaster', ax, ay, bx, by, -0.2, WH)
K.band('coral', OUT, -0.2, 0.9, 0.12)
K.band('plaster2', OUT, WH - 1.4, WH - 1.05, 0.15)
K.box('court', FX0 + T, FY0 + T, FX1 - T, FY1 - T, -0.1, 0.06)
for (ax, ay, bx, by), (nx, ny) in (((FX0, FY0, FX1, FY0), (0.0, -1.0)), ((FX1, FY0, FX1, FY1), (1.0, 0.0)), ((FX1, FY1, FX0, FY1), (0.0, 1.0)),
                                   ((FX0, FY1, FX0, FY0), (-1.0, 0.0))):
    stepped_merlons((ax - nx * 0.35, ay - ny * 0.35), (bx - nx * 0.35, by - ny * 0.35), WH)
    length = math.hypot(bx - ax, by - ay)
    mx, my = (ax + bx) / 2, (ay + by) / 2
    vents(mx, my, nx, ny, WH - 0.9, length - 6.0, int((length - 6.0) / 1.3))
    for j in range(5):                                                                            # slit windows high in the wall
        u = -length / 2 + 4.0 + (length - 8.0) * j / 4
        if (nx, ny) == (0.0, -1.0) and abs(u - 1.0) < 2.5:
            continue
        K.opening('dark', mx - ny * u, my + nx * u, WH - 3.8, 0.28, 1.3, nx, ny, 'rect', 0.3)
        K.opening('plaster2', mx - ny * u, my + nx * u, WH - 4.05, 0.9, 1.8, nx, ny, 'round', 0.12)
    for j in range(6):                                                                            # the wooden spouts
        u = -length / 2 + 3.5 + (length - 7.0) * j / 5
        K.turned_box('wood', mx - ny * u + nx * 0.45, my + nx * u + ny * 0.45, 1.1, 0.24, WH - 0.65, WH - 0.42, math.atan2(ny, nx))
round_tower('towerSW', FX0, FY0, 3.6, 10.2)
round_tower('towerSE', FX1, FY0, 3.6, 10.2)
round_tower('towerNW', FX0, FY1, 3.6, 10.2)
QX, QY = FX1, FY1                                                                                # the square tower at the north-east angle
K.box('plaster', QX - 3.4, QY - 3.4, QX + 3.4, QY + 3.4, -0.2, 11.5)
K.band('coral', rect(QX - 3.4, QY - 3.4, QX + 3.4, QY + 3.4), -0.2, 0.9, 0.12)
K.band('plaster2', rect(QX - 3.4, QY - 3.4, QX + 3.4, QY + 3.4), 9.6, 10.0, 0.15)
for (ax, ay, bx, by), (nx, ny) in (((QX - 3.4, QY - 3.4, QX + 3.4, QY - 3.4), (0.0, -1.0)), ((QX + 3.4, QY - 3.4, QX + 3.4, QY + 3.4), (1.0, 0.0)),
                                   ((QX + 3.4, QY + 3.4, QX - 3.4, QY + 3.4), (0.0, 1.0)), ((QX - 3.4, QY + 3.4, QX - 3.4, QY - 3.4), (-1.0, 0.0))):
    stepped_merlons((ax - nx * 0.3, ay - ny * 0.3), (bx - nx * 0.3, by - ny * 0.3), 11.5, step=1.35)
    vents((ax + bx) / 2, (ay + by) / 2, nx, ny, 10.6, 5.0, 4)
    for z in (4.0, 7.4):
        K.opening('dark', (ax + bx) / 2, (ay + by) / 2, z, 0.35, 1.3, nx, ny, 'rect', 0.3)
        K.opening('plaster2', (ax + bx) / 2, (ay + by) / 2, z - 0.25, 1.0, 1.8, nx, ny, 'round', 0.12)
# the gate: its frame standing out of the south wall, the arched surround and the studded wooden doors
GX = 2.0
K.relief('plaster2', GX, FY0, 0.0, -1.0, -0.2, 0.5, [(-2.6, -0.2), (2.6, -0.2), (2.6, 5.6), (-2.6, 5.6)])
K.relief('plaster', GX, FY0 - 0.5, 0.0, -1.0, -0.1, 0.25, [(u, v) for u, v in Kit.arch_band(3.6, 4.6, 2.6, 4.0, 'pointed')])
K.opening('door', GX, FY0 - 0.5, 0.0, 2.6, 4.0, 0.0, -1.0, 'pointed', 0.25)
K.opening('wood', GX, FY0 - 0.5, 0.0, 0.12, 3.4, 0.0, -1.0, 'rect', 0.4)
for j in range(5):
    for i in range(6):
        if i in (2, 3):
            continue
        K.blob('iron', GX - 1.05 + i * 0.42, FY0 - 0.72, 0.5 + j * 0.65, 0.06)
vents(GX, FY0 - 0.5, 0.0, -1.0, 4.8, 3.6, 3)

# ------------------------------------------------------------------ inside: the rooms round the court behind their arcade
IN = (FX0 + T, FY0 + T, FX1 - T, FY1 - T)
RD, RH = 3.6, 4.2
for (x0, y0, x1, y1, ax, ay, bx, by, h) in ((IN[0], IN[3] - RD, IN[2], IN[3], IN[2] - 1.0, IN[3] - RD, IN[0] + 1.0, IN[3] - RD, RH),
                                            (IN[0], IN[1], IN[0] + RD, IN[3] - RD, IN[0] + RD, IN[3] - RD - 0.5, IN[0] + RD, IN[1] + 3.0, RH - 0.05),
                                            (IN[2] - RD, IN[1], IN[2], IN[3] - RD, IN[2] - RD, IN[1] + 0.5, IN[2] - RD, IN[3] - RD - 0.5, RH - 0.05)):
    K.box('plaster', x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, -0.1, h)
    length = math.hypot(bx - ax, by - ay)
    cnx, cny = -(by - ay) / length, (bx - ax) / length                                          # the court's side of the rooms
    fx, fy = (ax + bx) / 2 + cnx * 0.3, (ay + by) / 2 + cny * 0.3
    K.relief('plaster2', fx, fy, cnx, cny, -0.4, 0.15, [(-length / 2 - 0.9, RH - 0.35), (length / 2 + 0.9, RH - 0.35), (length / 2 + 0.9, RH + 0.6),
                                                       (-length / 2 - 0.9, RH + 0.6)])
    K.row('dark', bx + cnx * 0.3, by + cny * 0.3, ax + cnx * 0.3, ay + cny * 0.3, max(2, int(length / 2.6)), 0.0, 1.6, 3.0, 'pointed', 0.3)
K.box('plaster', IN[2] - 6.5, IN[1], IN[2] - RD, IN[1] + 3.0, -0.1, 3.2)                                     # the stair up to the walls
bm = K.bm('plaster2')
add_prism(bm, [bm.verts.new(PL.p(x, y, z)) for x, y, z in ((IN[0] + RD + 0.2, IN[1] + 0.2, 0.0), (IN[0] + RD + 1.6, IN[1] + 0.2, 0.0),
                                                          (IN[0] + RD + 1.6, IN[1] + 6.0, WH - 1.0), (IN[0] + RD + 0.2, IN[1] + 6.0, WH - 1.0))],
          [bm.verts.new(PL.p(x, y, -0.1)) for x, y in ((IN[0] + RD + 0.2, IN[1] + 0.2), (IN[0] + RD + 1.6, IN[1] + 0.2), (IN[0] + RD + 1.6, IN[1] + 6.0),
                                                       (IN[0] + RD + 0.2, IN[1] + 6.0))])

# ------------------------------------------------------------------ outside: the ruined town's low walls, the path, a camel, people
ROOMS = []
slab('path', M['azPath'], [PL.xy(x, y) for x, y in ((GX - 2.2, FY0 - 0.6), (GX + 2.2, FY0 - 0.6), (GX + 4.0, -40.0), (GX - 4.0, -40.0))], G - 0.003, G + 0.0004,
     margin=0.006)
for k in range(40):                                                                               # the town's rooms, walls worn to their footings
    cx, cy = rng.uniform(-24.0, -14.0), rng.uniform(-18.0, 12.0)
    w, d = rng.uniform(3.5, 5.5), rng.uniform(3.0, 5.0)
    if PL.r(cx, cy) + max(w, d) * 0.7 > PL.reach - 1.5 or any(abs(cx - ox) < (w + ow) / 2 + 0.6 and abs(cy - oy) < (d + od) / 2 + 0.6 for ox, oy, ow, od in ROOMS):
        continue
    ROOMS.append((cx, cy, w, d))
    for (ax, ay, bx, by) in ((cx - w / 2, cy - d / 2, cx + w / 2, cy - d / 2 + 0.6), (cx - w / 2, cy + d / 2 - 0.6, cx + w / 2, cy + d / 2),
                             (cx - w / 2, cy - d / 2 + 0.6, cx - w / 2 + 0.6, cy + d / 2 - 0.6), (cx + w / 2 - 0.6, cy - d / 2 + 0.6, cx + w / 2, cy + d / 2 - 0.6)):
        if rng.random() < 0.15:
            continue
        along_x = bx - ax > by - ay
        for half in (0, 1):                                                                       # each wall worn unevenly, in two stretches
            if along_x:
                K.box('ruin', ax + (bx - ax) * half / 2, ay, ax + (bx - ax) * (half + 1) / 2, by, -0.2, rng.uniform(0.35, 1.0) + 0.013 * half)
            else:
                K.box('ruin', ax, ay + (by - ay) * half / 2, bx, ay + (by - ay) * (half + 1) / 2, -0.2, rng.uniform(0.35, 1.0) + 0.013 * half)
    for j in range(3):                                                                            # fallen stones
        K.blob('ruin', cx + rng.uniform(-w / 2 - 0.8, w / 2 + 0.8), cy + rng.uniform(-d / 2 - 0.8, d / 2 + 0.8), 0.0, rng.uniform(0.2, 0.35), 0.6)


def ellipsoid(role, x, y, z, rx, ry, rz, a):
    bmesh.ops.create_icosphere(K.bm(role), subdivisions=2, radius=1.0,
                               matrix=Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1)))


def camel(x, y, a, role='camel'):
    """A standing dromedary facing the angle a: its long body and hump, thin legs, the neck dipping forward and
    rising to its head, a tail."""
    c, s_ = math.cos(a), math.sin(a)

    def at(u, v=0.0):
        return x + c * u - s_ * v, y + s_ * u + c * v
    ellipsoid(role, *at(0.0), 2.15, 1.25, 0.55, 0.55, a)
    ellipsoid(role, *at(-0.1), 2.6, 0.62, 0.42, 0.55, a)
    for u, v in ((-0.85, -0.25), (-0.85, 0.25), (0.8, -0.25), (0.8, 0.25)):
        px, py = at(u, v)
        bmesh.ops.create_cone(K.bm(role), cap_ends=True, segments=8, radius1=0.09 * S, radius2=0.16 * S, depth=2.0 * S,
                              matrix=Matrix.Translation(PL.p(px, py, 1.0)))
    pts = [PL.p(*at(1.05), 2.25), PL.p(*at(1.6), 2.0), PL.p(*at(2.0), 2.4), PL.p(*at(2.1), 3.0)]
    tube(f'camelNeck{x:.0f}', M['azCamel'], pts, 0.2 * S)
    ellipsoid(role, *at(2.3), 3.1, 0.42, 0.18, 0.2, a)
    ellipsoid(role, *at(-1.3), 1.75, 0.08, 0.08, 0.45, a)


camel(-3.0, -15.5, math.radians(-30.0))
camel(-7.5, -13.5, math.radians(-60.0))
for k in range(26):
    x, y = rng.uniform(-30.0, 30.0), rng.uniform(-30.0, 30.0)
    if PL.r(x, y) > PL.reach - 2.0 or (FX0 - 6.0 < x < FX1 + 6.0 and FY0 - 6.0 < y < FY1 + 6.0) or abs(x - GX) < 5.0:
        continue
    K.blob('shrub', x, y, 0.3, rng.uniform(0.5, 0.8), 0.7)
K.people([(GX + rng.uniform(-1.5, 2.5), rng.uniform(-28.0, -12.0)) for _ in range(4)] + [(rng.uniform(-3.0, 6.0), rng.uniform(-1.0, 5.0)) for _ in range(3)]
         + [(-5.5, -16.0)], PL.people_scale(), seed=1938)

K.build({'plaster': M['azPlaster'], 'plaster2': M['azPlaster2'], 'coral': M['azCoral'], 'wood': M['azWood'], 'door': M['azWood'], 'iron': M['iron'],
         'dark': M['shadow'], 'court': M['azCourt'], 'ruin': M['azRuin'], 'camel': M['azCamel'], 'shrub': M['azShrub']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('al-zubarah')
