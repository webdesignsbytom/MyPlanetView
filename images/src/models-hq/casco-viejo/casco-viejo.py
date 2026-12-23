# Casco Viejo, Panama City, in the high-quality look (hq.py, parts.py), laid out in metres, drawn smaller
# and closer than it is. The cathedral on the Plaza de la Independencia: its white front with grey
# pilasters, cornices and niches, the arched portal, the window over it, the curving gable with its
# clock and cross; the two white towers either side, their storeys, windows and arched belfries, and
# their spires and corner pinnacles faced in mother-of-pearl; the nave and aisles behind under their
# tiled roofs. The plaza: its walks and lawns, the white kiosk with its dome in the middle, palms and
# shade trees, benches and lamps. Round it the colonial houses in pastel colours, their tall shuttered
# doors and windows, iron balconies, cornices, parapets or tiled roofs; the cobbled streets. To the
# left the promenade on the sea wall with its railing and palms, and a glimpse of the bay. People.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P casco-viejo.py -- casco-viejo-1024.png 1024 casco-viejo.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.045, origin=(-4.0, 3.0))
S = PL.S
M['cvWhite'] = cavity(material('cvWhite', '#f1efe8', 0.7, vary='#e8e5dc', vary_scale=12, bump=0.06, bump_scale=200), 0.02, 0.35)
M['cvGrey'] = cavity(material('cvGrey', '#b9b7ae', 0.7, vary='#aeaca3', vary_scale=16, bump=0.1, bump_scale=200), 0.02, 0.4)
M['cvPearl'] = chequer('cvPearl', '#f3f4f1', '#c8d0dc', scale=110.0, rough=0.12)
M['cvTile'] = cavity(banded(material('cvTile', '#b56a45', 0.7, vary='#c07752', vary_scale=24, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.15), 0.02, 0.4)
M['cvFlat'] = material('cvFlat', '#cfcac0', 0.85, vary='#c4bfb4', vary_scale=20)
M['cvPaving'] = cavity(rubble('cvPaving', '#ddd5c4', '#bfb7a6', 1.0, 0.8, S, vary='#d3cbb9'), 0.02, 0.4)
M['cvCobble'] = cavity(rubble('cvCobble', '#9e9789', '#7f796d', 0.35, 0.3, S, vary='#938c7e'), 0.02, 0.4)
M['cvSeabed'] = material('cvSeabed', '#6f7a6c', 0.9)
M['cvSea'] = material('cvSea', '#3f8fa0', 0.08, vary='#4a9aa8', vary_scale=6, bump=0.2, bump_scale=40)
M['cvDome'] = material('cvDome', '#7fa89f', 0.45, vary='#739c93', vary_scale=20)
M['cvFrond'] = material('cvFrond', '#4f8f3c', 0.8, vary='#3f7d31', vary_scale=14, bump=0.4, bump_scale=90)
M['cvLamp'] = material('cvLamp', '#f6eed2', 0.4)
for k, c in (('cvYellow', '#f2d98a'), ('cvBlue', '#a9cbe0'), ('cvMint', '#b5dcc2'), ('cvPeach', '#f2c9a4'), ('cvLilac', '#d6c8e4'), ('cvCream', '#f5e7b8')):
    M[k] = cavity(material(k, c, 0.8, bump=0.05, bump_scale=200), 0.02, 0.35)
for k, c in (('shutGreen', '#3f6b4f'), ('shutBrown', '#6b4a33'), ('shutBlue', '#3e5f78')):
    M[k] = cavity(material(k, c, 0.6), 0.02, 0.5)
Z0 = 0.05
SEA = -28.3                                          # the sea wall's face
PLAZA = (-14.0, -22.0, 14.0, 0.5)
KC = (0.0, -10.5)                                     # the kiosk


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if mx < SEA:
        return 3
    if PLAZA[0] < mx < PLAZA[2] and PLAZA[1] < my < PLAZA[3]:
        walk = abs(mx) > 12.5 or my < PLAZA[1] + 1.5 or my > -1.0 or abs(mx) < 1.2 or abs(my - KC[1]) < 1.2 or math.hypot(mx - KC[0], my - KC[1]) < 4.6
        return 0 if walk else 1
    if mx < -24.0 or 0.5 <= my < 2.2 and abs(mx) < 13.0:
        return 0
    return 2


land = ground_tile(lambda x, y: (Z0 + (-1.35 if x / S + PL.ox < SEA else 0.0)) * S, [M['cvPaving'], M['lawn'], M['cvCobble'], M['cvSeabed']], pick,
                   rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def strip(x, y, nx, ny, w, z0, z1, out=0.2):
    K.relief('grey', x, y, nx, ny, -0.2, out, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)])


def cross(name, x, y, z, h=1.8):
    bar(name, M['iron'], PL.p(x, y, z), PL.p(x, y, z + h), 0.14 * S)
    bar(name + 'Arm', M['iron'], PL.p(x - 0.5, y, z + h * 0.7), PL.p(x + 0.5, y, z + h * 0.7), 0.12 * S)


# ------------------------------------------------------------------ the cathedral's front between the towers
F = 2.0                                                                # the front's face
K.box('white', -6.5, F, 6.5, 4.0, -0.5, 14.0)
K.box('grey', -11.8, F - 1.6, 11.8, F, -0.3, 0.2)                     # the steps up from the plaza
K.box('grey', -11.6, F - 0.9, 11.6, F, -0.3, 0.42)
K.relief('white', 0.0, F, 0.0, -1.0, -1.8, 0.0, [(-6.5, 13.9), (6.5, 13.9), (6.1, 14.8), (4.6, 15.3), (3.4, 16.6), (2.4, 17.5), (1.2, 17.9),
                                                   (0.9, 18.7), (-0.9, 18.7), (-1.2, 17.9), (-2.4, 17.5), (-3.4, 16.6), (-4.6, 15.3), (-6.1, 14.8)])
K.relief('grey', 0.0, F, 0.0, -1.0, -1.9, 0.12, [(-6.7, 13.75), (6.7, 13.75), (6.7, 14.15), (-6.7, 14.15)])
K.relief('grey', 0.0, F, 0.0, -1.0, -1.9, 0.1, [(-1.05, 18.6), (1.05, 18.6), (1.05, 18.9), (-1.05, 18.9)])
K.relief('grey', 0.0, F, 0.0, -1.0, -0.2, 0.25, [(-6.6, 6.9), (6.6, 6.9), (6.6, 7.4), (-6.6, 7.4)])
for x in (-5.6, -3.4, 3.4, 5.6):
    strip(x, F, 0.0, -1.0, 0.7, 0.4, 6.9)
    strip(x, F, 0.0, -1.0, 0.6, 7.4, 13.75)
K.portal(0.0, F, 0.4, 2.6, 4.8, 0.0, -1.0, orders=2, shape='round', frame='grey', inner='white', door='door')
K.window(0.0, F, 8.4, 1.6, 3.0, 0.0, -1.0, 'round', frame='grey', glass='glass', bars=False)
for x in (-4.5, 4.5):
    K.opening('shade', x, F, 1.6, 1.1, 3.0, 0.0, -1.0, 'round', 0.3)
    K.opening('shade', x, F, 8.8, 1.0, 2.6, 0.0, -1.0, 'round', 0.3)
K.rose(0.0, F - 0.1, 15.9, 0.75, 0.0, -1.0, M['cvGrey'], M['cvWhite'], spokes=12, name='clock')
cross('frontCross', 0.0, F + 0.2, 18.9)

# ------------------------------------------------------------------ the two towers and their mother-of-pearl spires
for s in (-1, 1):
    x0, x1 = sorted((s * 6.5, s * 11.5))
    cx = (x0 + x1) / 2
    out = rect(x0, F, x1, F + 5.0)
    K.box('white', x0, F, x1, F + 5.0, -0.5, 22.5)
    K.plinth('grey', out, h=0.6, out=0.15)
    for z in (9.8, 16.8):
        K.string_course('grey', out, z, out=0.25, h=0.4)
    K.cornice('grey', out, 22.5, out=0.45, h=0.7)
    faces = [((x0, F), (x1, F), 0.0, -1.0)] + ([((x0, F + 5.0), (x0, F), -1.0, 0.0)] if s < 0 else [((x1, F), (x1, F + 5.0), 1.0, 0.0)])
    for (ax, ay), (bx, by), nx, ny in faces:
        mx, my = (ax + bx) / 2, (ay + by) / 2
        for u in (-2.05, 2.05):                                         # corner pilasters
            px, py = mx - ny * u, my + nx * u
            strip(px, py, nx, ny, 0.7, 0.6, 22.0)
        K.window(mx, my, 4.2, 1.0, 2.2, nx, ny, 'round', frame='grey', glass='glass', bars=False)
        K.window(mx, my, 11.8, 1.2, 2.8, nx, ny, 'round', frame='grey', glass='glass', bars=False)
        K.opening('grey', mx, my, 17.5, 2.6, 3.9, nx, ny, 'round', 0.3)
        K.opening('shade', mx, my, 17.7, 2.0, 3.5, nx, ny, 'round', 0.45)
    K.box('white', x0 + 0.35, F + 0.35, x1 - 0.35, F + 4.65, 22.5, 23.4)
    lathe(f'spire{s}', M['cvPearl'], [(r * S, h * S) for r, h in ((0.0, 0.0), (2.15, 0.0), (2.15, 0.6), (1.95, 1.2), (1.55, 2.4), (1.05, 3.8), (0.6, 5.2),
                                                                  (0.32, 6.2), (0.16, 6.8), (0.0, 7.2))], PL.p(cx, F + 2.5, 23.4), segs=8, smooth=False)
    for dx in (-2.05, 2.05):
        for dy in (-2.05, 2.05):
            lathe(f'pinnacle{s}{dx:+.0f}{dy:+.0f}', M['cvPearl'], [(r * S, h * S) for r, h in ((0.0, 0.0), (0.35, 0.0), (0.35, 0.5), (0.2, 1.1), (0.0, 1.9))],
                  PL.p(cx + dx, F + 2.5 + dy, 22.5), segs=8)
    cross(f'towerCross{s}', cx, F + 2.5, 30.5, 1.6)
    K.portal(cx, F, 0.4, 1.4, 2.8, 0.0, -1.0, orders=1, shape='round', frame='grey', inner='white', door='door')

# ------------------------------------------------------------------ the nave and aisles behind, their tiled roofs and windows
K.box('white', -6.5, 4.0, 6.5, 22.0, -0.5, 14.0)
K.prism_y('tile', 3.6, 22.4, [(-7.0, 13.9), (7.0, 13.9), (0.0, 17.6)])
for s in (-1, 1):
    x0, x1 = sorted((s * 6.5, s * 10.3))
    K.box('white', x0, F + 5.0, x1, 22.0, -0.5, 9.0)
    xa, xb = (x1 + 0.4, x0) if s > 0 else (x0 - 0.4, x1)
    K.prism_y('tile', F + 5.0, 22.4, [(xa, 8.9), (xb, 8.9), (xb, 11.3)])
for y in (10.0, 13.5, 17.0, 20.5):
    K.window(-10.3, y, 2.6, 1.0, 3.4, -1.0, 0.0, 'round', frame='grey', glass='glass', bars=False)
    K.window(-6.5, y, 11.6, 0.9, 1.6, -1.0, 0.0, 'round', frame='grey', glass='glass', bars=False)


# ------------------------------------------------------------------ the colonial houses
def casa(x0, y0, x1, y1, h, wall, front, floors, flat, shutter):
    K.box(wall, x0, y0, x1, y1, -0.2, h)
    out = rect(x0, y0, x1, y1)
    K.band('trimW', out, -0.2, 0.6, 0.12)
    K.band('trimW', out, h - 0.55, h - 0.1, 0.3)
    fx, fy = front
    if fy:
        ya = y0 if fy < 0 else y1
        (ax, ay), (bx, by) = (x0, ya), (x1, ya)
    else:
        xa = x0 if fx < 0 else x1
        (ax, ay), (bx, by) = (xa, y0), (xa, y1)
    n = max(1, int(math.hypot(bx - ax, by - ay) / 2.6))
    st = (h - 0.7) / floors
    for f in range(floors):
        for k in range(n):
            t = (k + 0.5) / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            z = f * st + (0.0 if f == 0 else 0.35)
            hh = st * 0.68 if f else 2.6
            K.opening('trimW', px, py, z, 1.35, hh + 0.2, fx, fy, 'rect', 0.16)
            K.opening(shutter, px, py, z, 1.0, hh, fx, fy, 'rect', 0.24)
            if f:
                K.balcony(px, py, z, 1.7, fx, fy, depth=0.75, slab='trimW', rail='iron')
    if flat:
        K.band('trimW', out, h - 0.1, h + 0.75, -0.25)
        K.box('flat', x0 + 0.25, y0 + 0.25, x1 - 0.25, y1 - 0.25, h, h + 0.08)
    elif fy:
        K.prism_x('tile', x0 - 0.3, x1 + 0.3, [(y0 - 0.45, h - 0.1), (y1 + 0.45, h - 0.1), ((y0 + y1) / 2, h + (y1 - y0) * 0.28)])
    else:
        K.prism_y('tile', y0 - 0.3, y1 + 0.3, [(x0 - 0.45, h - 0.1), (x1 + 0.45, h - 0.1), ((x0 + x1) / 2, h + (x1 - x0) * 0.28)])


HOUSES = [(15.0, -16.0, 22.0, -10.5, 9.8, 'cvYellow', (-1.0, 0.0), 3, True, 'shutGreen'),         # east of the plaza
          (15.0, -10.5, 22.0, -5.0, 7.2, 'cvBlue', (-1.0, 0.0), 2, False, 'shutBrown'),
          (15.0, -5.0, 22.0, 1.0, 10.4, 'cvMint', (-1.0, 0.0), 3, True, 'shutBlue'),
          (13.5, 4.0, 19.0, 14.0, 10.6, 'cvPeach', (0.0, -1.0), 3, True, 'shutGreen'),              # beside the cathedral
          (19.0, 4.0, 25.0, 14.0, 7.6, 'cvCream', (0.0, -1.0), 2, False, 'shutBrown'),
          (-19.0, 4.0, -13.5, 14.0, 9.4, 'cvLilac', (0.0, -1.0), 3, True, 'shutBrown'),
          (-25.0, 4.0, -19.0, 14.0, 10.8, 'cvYellow', (0.0, -1.0), 3, False, 'shutGreen'),
          (-24.0, -18.0, -16.0, -11.0, 10.2, 'cvBlue', (-1.0, 0.0), 3, True, 'shutBrown'),         # facing the bay
          (-24.0, -11.0, -16.0, -4.0, 7.4, 'cvPeach', (-1.0, 0.0), 2, False, 'shutGreen'),
          (-24.0, -4.0, -16.0, 2.0, 9.8, 'cvMint', (-1.0, 0.0), 3, True, 'shutBrown')]
for hs in HOUSES:
    casa(*hs)

# ------------------------------------------------------------------ the plaza: the kiosk, palms and trees, benches, lamps
lathe('kioskBase', M['cvWhite'], [(r * S, h * S) for r, h in ((0.0, 0.0), (3.3, 0.0), (3.3, 0.45), (3.0, 0.6), (0.0, 0.6))], PL.p(*KC, Z0 - 0.1), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    cylinder(f'kioskPost{k}', M['cvWhite'], 0.13 * S, 3.3 * S, PL.p(KC[0] + 2.55 * math.cos(a), KC[1] + 2.55 * math.sin(a), 0.5), segs=8)
lathe('kioskRoof', M['cvWhite'], [(r * S, h * S) for r, h in ((0.0, 0.0), (3.2, 0.0), (3.2, 0.35), (0.0, 0.35))], PL.p(*KC, 3.8), segs=8)
lathe('kioskDome', M['cvDome'], [(r * S, h * S) for r, h in ((0.0, 0.0), (3.0, 0.0), (2.7, 0.6), (2.0, 1.3), (1.0, 1.9), (0.3, 2.2), (0.25, 2.8), (0.0, 3.0))],
      PL.p(*KC, 4.15), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    b = 2 * math.pi * (k + 1.5) / 8
    bar(f'kioskRail{k}', M['cvWhite'], PL.p(KC[0] + 2.55 * math.cos(a), KC[1] + 2.55 * math.sin(a), 1.4), PL.p(KC[0] + 2.55 * math.cos(b), KC[1] + 2.55 * math.sin(b), 1.4), 0.1 * S)
for k, (x, y, h) in enumerate(((-12.6, -20.6, 10.0), (12.6, -20.6, 9.5), (-12.8, -10.5, 10.5), (-26.0, -14.0, 9.0), (-26.0, -3.0, 10.0), (-26.0, 8.0, 9.5))):
    K.palm(x, y, h, z=Z0, name=f'palm{k}')
for k, (x, y, h, r) in enumerate(((-7.0, -19.0, 7.0, 2.4), (7.0, -19.0, 7.0, 2.4))):
    tree(f'tree{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='leafDark' if k else 'leaf', z=PL.p(0, 0, Z0).z)
for x, y, nx, ny in ((-6.5, -6.5, 0.0, 1.0), (6.5, -6.5, 0.0, 1.0), (-6.5, -14.5, 0.0, -1.0), (6.5, -14.5, 0.0, -1.0)):
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.4, 0.5)
    K.box('wood', x - 1.0, y + ny * 0.3 - 0.06, x + 1.0, y + ny * 0.3 + 0.06, 0.4, 0.95)
    for dx in (-0.85, 0.85):
        K.box('iron', x + dx - 0.05, y - 0.25, x + dx + 0.05, y + 0.25, -0.1, 0.4)
for x, y in ((-13.2, -1.6), (13.2, -1.6), (-13.2, -21.3), (13.2, -21.3), (-25.0, -8.5), (-25.0, 3.0)):
    K.lamp(x, y, h=4.2, role='iron')

# ------------------------------------------------------------------ the sea wall, its railing, and the bay
reach = PL.reach - 0.25
lo = math.acos((SEA - PL.ox) / reach)
arc = [(PL.ox + reach * math.cos(a), PL.oy + reach * math.sin(a)) for a in (lo + (2 * math.pi - 2 * lo) * k / 40 for k in range(41))]
K.solid('sea', arc, -1.5, -0.6)
half = math.sqrt(reach ** 2 - (SEA - 0.5 - PL.ox) ** 2) - 0.4
K.box('grey', SEA - 0.5, PL.oy - half, SEA, PL.oy + half, -1.5, 0.3)
K.box('iron', SEA - 0.32, PL.oy - half + 0.3, SEA - 0.18, PL.oy + half - 0.3, 1.15, 1.27)
n = int((2 * half - 0.6) / 1.6)
for k in range(n + 1):
    y = PL.oy - half + 0.3 + (2 * half - 0.6) * k / n
    K.box('iron', SEA - 0.3, y - 0.05, SEA - 0.2, y + 0.05, 0.3, 1.2)

# ------------------------------------------------------------------ people
SPOTS = [(-2.5, -4.0, Z0), (3.0, -16.5, Z0), (-9.0, -10.5, Z0), (8.5, -11.0, Z0), (1.5, 1.0, Z0 + 0.42), (-4.0, -24.5, Z0), (17.0, -22.0, Z0),
         (-26.0, -9.0, Z0), (-25.5, 5.0, Z0), (14.2, -3.0, Z0), (-15.0, -14.0, Z0)]
K.people(SPOTS, PL.people_scale(), seed=1688)
K.build({'white': M['cvWhite'], 'grey': M['cvGrey'], 'tile': M['cvTile'], 'flat': M['cvFlat'], 'trimW': M['cvWhite'], 'glass': M['glass'],
         'door': M['door'], 'shade': M['shadow'], 'iron': M['iron'], 'lampGlass': M['cvLamp'], 'palm': M['cvFrond'], 'wood': M['wood'], 'sea': M['cvSea'],
         'cvYellow': M['cvYellow'], 'cvBlue': M['cvBlue'], 'cvMint': M['cvMint'], 'cvPeach': M['cvPeach'], 'cvLilac': M['cvLilac'], 'cvCream': M['cvCream'],
         'shutGreen': M['shutGreen'], 'shutBrown': M['shutBrown'], 'shutBlue': M['shutBlue']})

# turned so the cathedral faces the camera with the bay to its left
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('casco-viejo')
