# At-Turaif in Diriyah, Saudi Arabia, in the high-quality look (hq.py, parts.py), laid out in metres: the
# first Saudi capital, its Salwa Palace of the 18th century built of mud brick in the Najdi style on the
# ridge above Wadi Hanifa. The palace's blocks round their courtyards, two and three storeys of plastered
# mud, their parapets of pointed crenellations, the rows of little triangular openings that let the air
# through, the small windows with their wooden shutters, the wooden water spouts; its tapering round
# towers with their own crowns of points; the great wooden gate; the stone footing along the ridge's edge;
# the date palms of the wadi below and people. The palace is drawn with fewer blocks than it has.
# Run: blender -b --factory-startup -P diriyah.py -- diriyah-1024.png 1024 diriyah.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup()
rng = random.Random(1744)
PL = Plan(0.058, origin=(0.0, 2.0))
S = PL.S
M['drSand'] = material('drSand', '#d7b88c', 0.95, vary='#ccab7d', vary_scale=4, bump=0.25, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['drSand']   # hq.py paints the rim as the ground meeting it
M['drMud'] = cavity(material('drMud', '#c7a174', 0.96, vary='#bb9468', vary_scale=9, bump=0.6, bump_scale=140), 0.03, 0.45)
M['drMudB'] = cavity(material('drMudB', '#bd956a', 0.96, vary='#b0895f', vary_scale=9, bump=0.6, bump_scale=140), 0.03, 0.45)
M['drLight'] = cavity(material('drLight', '#d7b68a', 0.95, vary='#cbaa7d', vary_scale=9, bump=0.5, bump_scale=140), 0.03, 0.5)
M['drStone'] = cavity(masonry('drStone', '#b19c80', '#7c6c58', scale=34.0, rough=0.9, vary='#a28d72'), 0.03, 0.42)
M['drWood'] = wood_material('drWood', '#6e4a2c', '#4b311c')
M['drDark'] = material('drDark', '#2a1f16', 0.95)
M['drPalm'] = material('drPalm', '#5f8a3a', 0.8, vary='#4f7a30', vary_scale=14)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def teeth(outline, z, size=0.75, step=1.15, closed=True, role='light'):
    """A Najdi parapet's crown of pointed crenellations along an outline: each a little stepped point,
    its face flush with the wall's."""
    segs = list(zip(outline, outline[1:])) + ([(outline[-1], outline[0])] if closed else [])
    for (ax, ay), (bx, by) in segs:
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        nx, ny = uy, -ux
        n = max(1, int(length / step))
        for k in range(n):
            u = (k + 0.5) * length / n
            x, y = ax + ux * u, ay + uy * u
            K.relief(role, x, y, nx, ny, -0.45, 0.0, [(-size * 0.5, z), (size * 0.5, z), (size * 0.3, z + size * 0.6), (size * 0.12, z + size * 0.6),
                                                     (0.0, z + size * 1.1), (-size * 0.12, z + size * 0.6), (-size * 0.3, z + size * 0.6)])


def vents(x0, y0, x1, y1, z, n, size=0.55):
    """A row of the little triangular openings along a wall, from (x0, y0) to (x1, y1), its normal to the right."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    for k in range(n):
        u = (k + 0.5) * length / n
        K.relief('dark', x0 + ux * u, y0 + uy * u, nx, ny, -0.1, 0.03, [(-size / 2, z), (size / 2, z), (0.0, z + size * 0.9)])


def block(x0, y0, x1, y1, h, role='mud', crown=True, vent_rows=(), windows=(), spouts=True):
    """A block of the palace: its walls, the band and parapet with its points, vents and windows on the
    faces turned to the front (-y) and the left (-x), its water spouts."""
    K.box(role, x0, y0, x1, y1, -0.2, h)
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('light', out, h - 1.4, h - 1.15, 0.06)
    if crown:
        teeth(out, h)
    for z in vent_rows:
        vents(x0, y0, x1, y0, z, max(2, int((x1 - x0) / 1.3)))
        vents(x0, y1, x0, y0, z, max(2, int((y1 - y0) / 1.3)))
    for z in windows:
        for k in range(max(1, int((x1 - x0) / 4.0))):
            x = x0 + (x1 - x0) * (k + 0.5) / max(1, int((x1 - x0) / 4.0))
            K.opening('dark', x, y0, z, 0.7, 1.0, 0.0, -1.0, 'rect', 0.3)
            K.relief('wood', x, y0, 0.0, -1.0, -0.05, 0.08, [(-0.5, z - 0.1), (-0.38, z - 0.1), (-0.38, z + 1.1), (-0.5, z + 1.1)])
            K.relief('wood', x, y0, 0.0, -1.0, -0.05, 0.08, [(0.38, z - 0.1), (0.5, z - 0.1), (0.5, z + 1.1), (0.38, z + 1.1)])
    if spouts:
        for k in range(max(1, int((x1 - x0) / 5.0))):
            x = x0 + (x1 - x0) * (k + 0.5) / max(1, int((x1 - x0) / 5.0))
            K.box('wood', x - 0.12, y0 - 0.9, x + 0.12, y0 + 0.2, h - 0.6, h - 0.38)


def tower(x, y, r0, r1, h, name):
    """A tapering round tower of mud: its crown of points, its band, its vents up its side."""
    lathe(name, M['drMud'], [(r0 * S, -0.2 * S), (r1 * S, h * S), (0.0, h * S)], PL.p(x, y, 0.0), segs=40, smooth=True)
    lathe(name + 'Band', M['drLight'], [((r1 + 0.32) * S, 0.0), ((r1 + 0.32) * S, 0.28 * S), (0.0, 0.28 * S)], PL.p(x, y, h - 1.2), segs=40)
    for k in range(int(2 * math.pi * r1 / 1.05)):
        a = 2 * math.pi * k / int(2 * math.pi * r1 / 1.05)
        c, s_ = math.cos(a), math.sin(a)
        K.relief('light', x + r1 * c, y + r1 * s_, c, s_, -0.45, 0.0, [(-0.36, h), (0.36, h), (0.2, h + 0.45), (0.0, h + 0.85), (-0.2, h + 0.45)])
    for j, z in enumerate((h * 0.55, h * 0.75)):
        for k in range(6):
            a = math.pi * (1.0 + (k + 0.5 * j) / 6)
            rr = r0 + (r1 - r0) * z / h
            c, s_ = math.cos(a), math.sin(a)
            K.relief('dark', x + rr * c, y + rr * s_, c, s_, -0.1, 0.03, [(-0.25, z), (0.25, z), (0.0, z + 0.48)])


# ------------------------------------------------------------------ the stone footing along the ridge's edge
K.solid('stone', [(-22.0, -9.0), (19.5, -9.0), (20.8, -7.0), (20.8, 13.0), (-22.0, 13.0)], -0.2, 1.4)
K.band('light', [(-22.0, -9.0), (19.5, -9.0), (20.8, -7.0), (20.8, 13.0), (-22.0, 13.0)], 1.2, 1.4, 0.08)

# ------------------------------------------------------------------ the palace's blocks
Z0 = 1.4
BLOCKS = [
    # x0, y0, x1, y1, height, role, vent rows, window rows
    (-20.0, -7.5, -9.0, 4.0, 9.5, 'mud', (6.0, 7.6), (Z0 + 1.6,)),
    (-9.0, -6.0, 3.0, 6.0, 12.5, 'mudB', (8.6, 10.6), (Z0 + 1.6, Z0 + 5.4)),
    (3.0, -7.5, 13.0, 3.0, 8.5, 'mud', (6.2,), (Z0 + 1.6,)),
    (13.0, -5.0, 19.0, 4.0, 10.5, 'mudB', (7.4, 9.0), (Z0 + 4.6,)),
    (-14.0, 4.0, 0.0, 12.0, 7.5, 'mudB', (5.6,), ()),
    (3.0, 6.0, 16.0, 12.5, 11.0, 'mud', (8.2,), ()),
]
for x0, y0, x1, y1, h, role, vr, wr in BLOCKS:
    block(x0, y0, x1, y1, Z0 + h, role, vent_rows=[Z0 + v for v in vr], windows=wr)
# the great gate in the middle block's front, its painted frame
GX = -3.0
K.opening('door', GX, -6.0, Z0, 2.4, 3.6, 0.0, -1.0, 'rect', 0.4)
K.relief('light', GX, -6.0, 0.0, -1.0, -0.05, 0.16, [(-1.7, Z0 - 0.1), (1.7, Z0 - 0.1), (1.7, Z0 + 4.4), (0.0, Z0 + 5.3), (-1.7, Z0 + 4.4)])
K.opening('door', GX, -6.16, Z0, 2.4, 3.6, 0.0, -1.0, 'rect', 0.2)
for j in range(5):
    K.relief('dark', GX, -6.0, 0.0, -1.0, 0.1, 0.2, [(-1.0 + 0.5 * j - 0.12, Z0 + 4.0), (-1.0 + 0.5 * j + 0.12, Z0 + 4.0), (-1.0 + 0.5 * j, Z0 + 4.4)])

# ------------------------------------------------------------------ the towers
tower(-20.5, -8.0, 2.8, 2.0, Z0 + 14.0, 'towerW')
tower(19.0, -5.5, 2.5, 1.8, Z0 + 13.0, 'towerE')
tower(-1.0, 6.5, 2.4, 1.7, Z0 + 16.5, 'towerC')

# ------------------------------------------------------------------ the date palms of the wadi below, people
for k, (x, y, h) in enumerate(((-17.0, -15.0, 9.0), (-12.0, -17.5, 10.0), (-19.5, -12.0, 7.5), (8.5, -16.0, 8.5), (14.5, -14.5, 9.0), (17.5, -11.5, 8.0))):
    if PL.r(x, y) < PL.reach - 3.0:
        K.palm(x, y, h, name=f'palm{k}')
K.people([(rng.uniform(-14.0, 10.0), rng.uniform(-14.0, -10.5)) for _ in range(8)], PL.people_scale(), seed=1744)

K.build({'mud': M['drMud'], 'mudB': M['drMudB'], 'light': M['drLight'], 'stone': M['drStone'], 'wood': M['drWood'], 'door': M['drWood'], 'dark': M['drDark'],
         'palm': M['drPalm']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('diriyah')
