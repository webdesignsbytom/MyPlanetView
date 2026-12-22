# The Naveta d'Es Tudons, Menorca, in the high-quality look (hq.py, parts.py), laid out in metres: the
# Bronze Age tomb shaped like an upturned boat, standing for Talayotic Menorca. Its courses of great
# dry-laid limestone blocks stepping in as they rise, the flat front to the west with the little square
# door at its foot, the rounded back, the flat top; round it the dry-stone walls of the fields, the
# gravel path to it, wild olives and scrub, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P talayotic-menorca.py -- talayotic-menorca-1024.png 1024 talayotic-menorca.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5401)
PL = Plan(0.082, origin=(0.5, 0.5))
S = PL.S
M['ntBlock'] = masonry('ntBlock', '#cdbb98', '#9c8b6c', scale=17, rough=0.9, vary='#c0ad88')
M['ntWall'] = masonry('ntWall', '#b8ab94', '#8a7e6a', scale=26, rough=0.9, vary='#a99c84')
M['ntField'] = material('ntField', '#a7a565', 0.92, vary='#99974f', vary_scale=8, bump=0.35, bump_scale=220)
M['ntPath'] = material('ntPath', '#d2c3a0', 0.92, vary='#c6b692', vary_scale=24, bump=0.4, bump_scale=360)
M['ntOlive'] = material('ntOlive', '#7d8f5a', 0.85, vary='#70824f', vary_scale=10, bump=0.3, bump_scale=90)
M['ntScrub'] = material('ntScrub', '#5f7a3e', 0.88, vary='#546d36', vary_scale=8, bump=0.3, bump_scale=90)
M['ntBark'] = material('ntBark', '#6f6253', 0.9, vary='#62564a', vary_scale=12, bump=0.5, bump_scale=150)
Z0 = 0.05


def on_path(mx, my):
    return abs(my - 0.3 * math.sin(mx * 0.3)) < 1.1 and mx < -7.6


land = ground_tile(lambda x, y: Z0 * S, [M['ntField'], M['ntPath']],
                   lambda z, nz, x, y: 1 if on_path(x / S + PL.ox, y / S + PL.oy) or math.hypot((x / S + PL.ox) / 9.8, (y / S + PL.oy) / 5.2) < 1.0 else 0,
                   rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the naveta: courses of great blocks stepping in, the rounded back, the flat front
X0, X1, W = -7.0, 6.9, 3.2                 # its front, its back's tip, its half width at the foot
COURSES = 8
CH = 0.56                                  # a course's height


def course_outline(k):
    """The kth course's plan: the flat front, the straight sides, the back rounded; each course a little in."""
    inset = 0.24 * k
    w = W - inset
    x0 = X0 + 0.05 * k
    xb = X1 - inset - w                    # where the rounding of the back begins
    pts = [(x0, -w), (xb, -w)]
    for j in range(1, 12):
        a = -math.pi / 2 + math.pi * j / 12
        pts.append((xb + w * math.cos(a), w * math.sin(a)))
    pts += [(xb, w), (x0, w)]
    return pts


for k in range(COURSES):
    z0 = Z0 - 0.3 if k == 0 else Z0 + k * CH
    K.solid('block', course_outline(k), z0, Z0 + (k + 1) * CH)
    K.band('joint', course_outline(k), Z0 + (k + 1) * CH - 0.07, Z0 + (k + 1) * CH + 0.01, 0.025)   # the shadowed joint along each course's top
top = course_outline(COURSES - 1)
K.solid('block', offset_outline(top, 0.12), Z0 + COURSES * CH, Z0 + COURSES * CH + 0.35)   # the capstones, just proud
K.opening('shade', X0, 0.0, Z0, 0.85, 0.95, -1.0, 0.0, 'rect', 1.4)
K.box('block', X0 - 0.12, -0.75, X0 + 0.1, 0.75, Z0 + 0.95, Z0 + 1.3)                     # the door's lintel

# ------------------------------------------------------------------ the fields' dry-stone walls, olives, scrub


def dry_wall(pts, h=1.2, thick=0.7):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        length = math.hypot(bx - ax, by - ay)
        n = max(1, int(length / 1.1))
        a = math.atan2(by - ay, bx - ax)
        for k in range(n):
            t = (k + 0.5) / n
            K.turned_box('wall', ax + (bx - ax) * t, ay + (by - ay) * t, length / n + 0.02, thick, Z0 - 0.2, Z0 + h + rng.uniform(-0.15, 0.12), a)


dry_wall([(-17.0, -2.2), (-11.5, -2.0), (-11.0, -9.0), (2.0, -11.5), (9.0, -10.0)])
dry_wall([(-17.0, 2.2), (-11.5, 2.0), (-11.0, 9.5), (-3.0, 12.5), (6.0, 13.0)])
dry_wall([(12.0, -8.0), (14.0, 3.0), (11.0, 10.0)])
for k, (x, y, h, r) in enumerate(((-14.0, 7.0, 0.32, 0.17), (-6.0, 11.5, 0.3, 0.16), (9.5, 9.5, 0.34, 0.18), (12.5, -4.0, 0.3, 0.16), (-12.8, -6.2, 0.28, 0.15), (4.0, -13.0, 0.26, 0.14))):
    p = PL.p(x, y, Z0)
    tree(f'olive{k}', p.x, p.y, h=h, r=r, z=p.z, mat='ntOlive')
for k in range(28):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(8.5, 16.0)
    x, y = r * math.cos(a), r * math.sin(a)
    if not on_path(x, y) and math.hypot(x - 0.5, y - 0.5) < 16.5:
        K.blob('scrub', x, y, Z0 + 0.2, rng.uniform(0.35, 0.7), 0.7)
K.people([(-10.5, -0.6, Z0), (-12.5, 0.5, Z0), (-4.0, -4.4, Z0)], PL.people_scale() * 0.6, seed=5401)
K.build({'block': M['ntBlock'], 'joint': M['ntWall'], 'wall': M['ntWall'], 'shade': M['shadow'], 'scrub': M['ntScrub'], 'trim': M['ntBlock']})

# turned so the door and the long side look to the camera
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('talayotic-menorca')
