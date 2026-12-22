# The Asante traditional buildings, Ghana, in the high-quality look (hq.py, parts.py), laid out in metres:
# a shrine house of the kind at Besease standing for them. Four rooms round a square courtyard under steep
# thatched roofs, their walls polished red below and white above, worked with raised spirals and bands; the
# shrine room open to the courtyard on its platform; the beaten red earth, the bush round it with oil palms
# and plantains, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P asante-shrine.py -- asante-shrine-1024.png 1024 asante-shrine.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5510)
PL = Plan(0.092, origin=(0.0, 1.0))
S = PL.S
M['asRed'] = material('asRed', '#8e3a26', 0.6, vary='#7f3422', vary_scale=8, bump=0.15, bump_scale=140)
M['asWhite'] = material('asWhite', '#efe8da', 0.85, vary='#e6dfcf', vary_scale=9, bump=0.2, bump_scale=160)
M['asThatch'] = banded(material('asThatch', '#a48a58', 0.95, vary='#957b4c', vary_scale=10, bump=0.6, bump_scale=120), 'Z', 1.0 / (0.2 * S), strength=0.3)
M['asYard'] = material('asYard', '#b26b44', 0.93, vary='#a4623e', vary_scale=16, bump=0.45, bump_scale=320)
M['asBush'] = material('asBush', '#6d9a43', 0.9, vary='#628c3c', vary_scale=8, bump=0.35, bump_scale=240)
M['asLeaf'] = material('asLeaf', '#4d8a35', 0.8, vary='#5b9a40', vary_scale=14)
M['trunk'] = material('asTrunk', '#7a6650', 0.9)
Z0 = 0.05
C = 4.2                          # the courtyard's half width
D = 3.6                          # each room's depth


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    return 1 if (abs(mx) < C + D + 2.5 and abs(my) < C + D + 2.5) else 0


land = ground_tile(lambda x, y: Z0 * S, [M['asBush'], M['asYard']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def room(k):
    """The room on side k (0 front, then round): its walls red below and white above with raised spirals,
    the steep thatched roof over it, its face to the courtyard."""
    a = math.pi / 2 * k
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v):                                  # u along the side, v outwards from the courtyard
        return u * ca - v * sa, u * sa + v * ca
    w = 2 * C + (2 * D if k % 2 == 0 else 0.0)
    x0, y0 = at(-w / 2, -(C + D))
    x1, y1 = at(w / 2, -C)
    bx0, bx1, by0, by1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    K.box('white', bx0, by0, bx1, by1, Z0 + 1.0, Z0 + 2.9)
    K.box('red', bx0 - 0.05, by0 - 0.05, bx1 + 0.05, by1 + 0.05, Z0 - 0.3, Z0 + 1.0)
    # the roof, its ridge along the side, its eaves down low both ways
    ridge = [at(-w / 2 - 0.5, -(C + D / 2)), at(w / 2 + 0.5, -(C + D / 2))]
    if k % 2 == 0:
        K.prism_x('thatch', min(ridge[0][0], ridge[1][0]), max(ridge[0][0], ridge[1][0]),
                  [(by0 - 0.9, Z0 + 2.5), (by1 + 0.9, Z0 + 2.5), ((by0 + by1) / 2, Z0 + 6.2)])
    else:
        K.prism_y('thatch', min(ridge[0][1], ridge[1][1]), max(ridge[0][1], ridge[1][1]),
                  [(bx0 - 0.9, Z0 + 2.5), (bx1 + 0.9, Z0 + 2.5), ((bx0 + bx1) / 2, Z0 + 6.2)])
    # the outer face's raised work: a band, and spirals in panels
    ox, oy = at(0.0, -(C + D) - 0.03)
    nx, ny = at(0.0, -1.0)
    tx, ty = ca, sa
    K.band('red', [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], Z0 + 1.0, Z0 + 1.15, 0.05)
    for j in range(-2, 3):
        cx, cy = ox + tx * j * 1.8, oy + ty * j * 1.8
        centre = PL.p(cx + nx * 0.02, cy + ny * 0.02, Z0 + 1.95)
        pts = []
        for i in range(28):
            t = i / 27
            ang = t * 4.5 * math.pi
            r = 0.1 + 0.45 * t
            pts.append(centre + Vector((tx * r * math.cos(ang), ty * r * math.cos(ang), r * math.sin(ang))) * S)
        for i, (p0, p1) in enumerate(zip(pts, pts[1:])):
            bar(f'spiral{k}_{j}_{i}', M['asRed'], p0, p1, 0.07 * S)
    return at


for k in range(4):
    room(k)
# the shrine room at the back, open to the courtyard on its raised platform
K.box('red', -C + 0.6, C - 0.2, C - 0.6, C + 0.9, Z0 - 0.3, Z0 + 0.6)
K.opening('shade', 0.0, C, Z0 + 0.6, 2 * C - 2.0, 2.2, 0.0, -1.0, 'rect', 2.2)
for x in (-C + 0.4, C - 0.4):
    K.box('white', x - 0.3, C - 0.05, x + 0.3, C + 0.4, Z0 + 0.6, Z0 + 2.9)
K.opening('door', 0.0, -(C + D), Z0, 1.2, 2.1, 0.0, -1.0, 'rect', 0.3)        # the way in, from the front

# ------------------------------------------------------------------ oil palms and plantains in the bush round it, people
for k, (x, y, h) in enumerate(((-12.0, -5.0, 9.0), (11.5, -6.5, 8.0), (-10.5, 8.5, 9.5), (10.0, 9.0, 8.5))):
    K.palm(x, y, h, Z0, name=f'palm{k}')
for k in range(9):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(11.5, 13.0)
    x, y = r * math.cos(a), r * math.sin(a) + 1.0
    if y > -4.0:
        K.blob('palm', x, y, Z0 + 0.8, rng.uniform(0.9, 1.4), 1.6)
K.people([(-1.2, -10.0, Z0), (1.0, -11.0, Z0), (-0.5, 0.5, Z0), (1.8, -1.2, Z0)], PL.people_scale() * 0.75, seed=5510)
K.build({'white': M['asWhite'], 'red': M['asRed'], 'thatch': M['asThatch'], 'palm': M['asLeaf'], 'door': M['door'], 'shade': M['shadow'],
         'glass': M['shadow'], 'trim': M['asRed']})

# turned so the front room with its door and spirals faces the camera, the courtyard seen over it
R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('asante-shrine')
