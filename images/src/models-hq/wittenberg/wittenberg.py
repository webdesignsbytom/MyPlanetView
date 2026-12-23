# The Castle Church (Schlosskirche) of Wittenberg in the high-quality look (hq.py, parts.py), laid out in
# metres, drawn smaller and closer together than it is, its tower lower. The great round tower: its
# shaft with string courses and small windows, the corbelled gallery with its balustrade, the crown
# stage with the blue inscription band between gilt rims, the ring of little gables and pinnacles,
# the copper dome, its lantern and the gilt ball. The Gothic church: its stepped buttresses with their
# pinnacles, the tall pointed windows with their mullions, the cornice and the steep slate roof with
# its dormers, hipped over the east end; on the north side the Theses Door, bronze in its pointed
# portal of three orders under a gable with crockets and the painted tympanum. Beside the tower the
# castle wing with its framed windows, steep roof, dormers and round stair tower. The paved square
# with its lime trees, benches and lamps, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P wittenberg.py -- wittenberg-1024.png 1024 wittenberg.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.055, origin=(-2.75, 1.0))
S = PL.S
M['wtWall'] = cavity(ashlar('wtWall', '#d6cdbb', '#ece6dc', '#cfc5b2', 3.2, 1.3, S), 0.03, 0.45)
M['wtTrim'] = cavity(material('wtTrim', '#c9b48f', 0.7, vary='#bfa985', vary_scale=14, bump=0.1, bump_scale=200), 0.03, 0.5)
M['wtSlate'] = cavity(banded(material('wtSlate', '#4f5761', 0.5, vary='#48505a', vary_scale=20, bump=0.15, bump_scale=250), 'Z', 0.314 / (0.45 * S), strength=0.3), 0.02, 0.5)
M['wtCopper'] = cavity(material('wtCopper', '#5f8f7a', 0.45, vary='#6a9a84', vary_scale=20, bump=0.1, bump_scale=200), 0.02, 0.4)
M['wtBlue'] = material('wtBlue', '#2f4f8a', 0.35, vary='#3a5c98', vary_scale=40)
M['wtPlaster'] = cavity(material('wtPlaster', '#e8dfc9', 0.8, vary='#e0d6bf', vary_scale=14, bump=0.05, bump_scale=200), 0.03, 0.4)
M['wtTympanum'] = material('wtTympanum', '#c9a24a', 0.5, vary='#3f5f8f', vary_scale=6)
M['wtSquare'] = material('wtSquare', '#c9c0ae', 0.85, vary='#bdb4a2', vary_scale=40, bump=0.4, bump_scale=500)
M['wtLawn'] = material('wtLawn', '#6f9a47', 0.9, vary='#7fa652', vary_scale=8, bump=0.4, bump_scale=300)
Z0 = 0.05
NAVE = (-4.0, 0.0, 20.0, 14.0)
TC, TR = (-9.5, 7.0), 5.5                              # the round tower
WING = (-26.0, -1.0, -15.0, 12.0)                      # the castle wing


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if my > 15.0 or mx > 21.5:
        return 1
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['wtSquare'], M['wtLawn']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def cone(role, cx, cy, z0, z1, r, n, phase=0.0):
    bm = K.bm(role)
    base = [bm.verts.new(PL.p(cx + r * math.cos(phase + 2 * math.pi * k / n), cy + r * math.sin(phase + 2 * math.pi * k / n), z0)) for k in range(n)]
    apex = bm.verts.new(PL.p(cx, cy, z1))
    bm.faces.new(list(reversed(base)))
    for k in range(n):
        bm.faces.new((base[k], base[(k + 1) % n], apex))


def pin(x, y, z, w, h):
    K.box('trim', x - w / 2, y - w / 2, x + w / 2, y + w / 2, z, z + h * 0.4)
    cone('trim', x, y, z + h * 0.4, z + h, w * 0.78, 4, math.pi / 4)


# ------------------------------------------------------------------ the church: buttresses, windows, the Theses Door, the roof
x0, y0, x1, y1 = NAVE
K.box('wall', x0, y0, x1, y1, -0.3, 13.0)
K.plinth('trim', rect(*NAVE), h=0.9, out=0.25)
K.cornice('trim', rect(*NAVE), 13.0, out=0.45, h=0.6)
K.hip('slate', x0, y0, x1, y1, 13.4, 8.5, over=0.5)
for x in (x0 + 0.6, 2.0, 8.0, 14.0, x1 - 0.6):
    K.box('wall', x - 0.6, y0 - 1.5, x + 0.6, y0, -0.3, 7.5)
    K.side_prism('trim', x, y0 - 1.5, 0.0, -1.0, 1.3, [(-0.1, 7.3), (0.15, 7.3), (0.15, 7.6), (-0.1, 7.6)])
    K.box('wall', x - 0.5, y0 - 0.9, x + 0.5, y0, 7.5, 12.2)
    pin(x, y0 - 0.45, 12.2, 0.8, 3.2)
for k, xc in enumerate((-1.0, 5.0, 11.0, 17.0)):
    if k == 0:
        K.portal(xc, y0, 0.3, 2.2, 4.4, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='wall', door='bronze', gable=2.6, crockets='trim')
        K.opening('tympanum', xc, y0, 3.2, 1.6, 1.2, 0.0, -1.0, 'pointed', 0.28)
        K.window(xc, y0, 8.8, 2.0, 3.4, 0.0, -1.0, 'pointed', frame='trim', glass='glass', sill=False, depth=0.3)
        continue
    K.window(xc, y0, 2.6, 2.6, 8.6, 0.0, -1.0, 'pointed', frame='trim', glass='glass', sill=False, depth=0.3)
    for dx in (-0.6, 0.6):
        K.opening('trim', xc + dx, y0, 2.6, 0.14, 7.2, 0.0, -1.0, 'rect', 0.42)
    K.opening('trim', xc, y0, 6.6, 2.6, 0.14, 0.0, -1.0, 'rect', 0.42)
for xc in (2.0, 8.0, 14.0):
    K.dormer(xc + 3.0, y0 + 3.0, 16.0, 1.2, 1.4, 0.0, -1.0, wall='trim', roof='slate', glass='glass', out=1.2)

# ------------------------------------------------------------------ the round tower and its crown
cylinder('towerShaft', M['wtWall'], TR * S, 24.3 * S, PL.p(*TC, -0.3), segs=48)
for z in (-0.3, 8.0, 16.0):
    cylinder(f'towerCourse{z:.0f}', M['wtTrim'], (TR + 0.15) * S, (0.9 if z < 0 else 0.4) * S, PL.p(*TC, z), segs=48)
for a_deg in (-160.0, -125.0, -90.0, -55.0, 180.0):
    a = math.radians(a_deg)
    nx, ny = math.cos(a), math.sin(a)
    for z in (4.0, 11.5, 19.0):
        K.window(TC[0] + TR * nx, TC[1] + TR * ny, z, 0.7, 2.0, nx, ny, 'pointed', frame='trim', glass='shade', sill=False, bars=False, depth=0.3)
cylinder('corbels', M['wtTrim'], (TR + 0.4) * S, 1.0 * S, PL.p(*TC, 23.0), segs=48)
cylinder('gallery', M['wtTrim'], (TR + 0.8) * S, 0.4 * S, PL.p(*TC, 24.0), segs=48)
for k in range(30):
    a = 2 * math.pi * k / 30
    K.box('trim', TC[0] + (TR + 0.6) * math.cos(a) - 0.1, TC[1] + (TR + 0.6) * math.sin(a) - 0.1,
          TC[0] + (TR + 0.6) * math.cos(a) + 0.1, TC[1] + (TR + 0.6) * math.sin(a) + 0.1, 24.4, 25.4)
annulus('galleryRail', M['wtTrim'], (TR + 0.72) * S, (TR + 0.48) * S, PL.p(0, 0, 25.4).z, PL.p(0, 0, 25.65).z, segs=48, center=PL.xy(*TC))
cylinder('crown', M['wtWall'], 4.4 * S, 6.0 * S, PL.p(*TC, 24.3), segs=48)
cylinder('bandLow', M['gold'], 4.5 * S, 0.25 * S, PL.p(*TC, 26.9), segs=48)
cylinder('band', M['wtBlue'], 4.48 * S, 1.5 * S, PL.p(*TC, 27.15), segs=48)
cylinder('bandHigh', M['gold'], 4.5 * S, 0.25 * S, PL.p(*TC, 28.65), segs=48)
for k in range(24):
    a = 2 * math.pi * (k + 0.5) / 24
    K.blob('gold', TC[0] + 4.5 * math.cos(a), TC[1] + 4.5 * math.sin(a), 27.9, 0.16)
cylinder('crownCornice', M['wtTrim'], 4.75 * S, 0.45 * S, PL.p(*TC, 30.0), segs=48)
for k in range(12):
    a = 2 * math.pi * k / 12
    nx, ny = math.cos(a), math.sin(a)
    K.relief('trim', TC[0] + 4.4 * nx, TC[1] + 4.4 * ny, nx, ny, -0.5, 0.25, [(-1.0, 30.4), (1.0, 30.4), (0.0, 32.2)])
    b = a + math.pi / 12
    pin(TC[0] + 4.55 * math.cos(b), TC[1] + 4.55 * math.sin(b), 30.4, 0.35, 2.2)
lathe('dome', M['wtCopper'], [(r * S, h * S) for r, h in ((0.0, 0.0), (4.3, 0.0), (4.2, 0.9), (3.7, 2.2), (2.8, 3.4), (1.6, 4.3), (0.8, 4.6), (0.0, 4.7))],
      PL.p(*TC, 30.4), segs=48)
cylinder('lantern', M['wtCopper'], 0.8 * S, 1.6 * S, PL.p(*TC, 34.8), segs=12)
cone('copper', TC[0], TC[1], 36.4, 38.2, 0.95, 12)
K.blob('gold', TC[0], TC[1], 38.4, 0.4)

# ------------------------------------------------------------------ the castle wing and its stair tower
x0, y0, x1, y1 = WING
K.box('plaster', x0, y0, x1, y1, -0.3, 14.0)
K.band('trim', rect(*WING), -0.3, 0.9, 0.15)
K.cornice('trim', rect(*WING), 14.0, out=0.4, h=0.5)
K.hip('slate', x0, y0, x1, y1, 14.3, 7.0, over=0.5)
for x, y in rect(*WING):
    K.box('trim', x - 0.35, y - 0.35, x + 0.35, y + 0.35, 0.9, 14.0)
for z in (1.6, 5.6, 9.6):
    for xc in (-24.4, -21.6, -18.2):
        K.window(xc, y0, z, 1.2, 2.0, 0.0, -1.0, frame='trim', glass='glass', hood='cornice', depth=0.25)
    for yc in (1.5, 4.5, 7.5, 10.5):
        K.window(x0, yc, z, 1.2, 2.0, -1.0, 0.0, frame='trim', glass='glass', hood='cornice', depth=0.25)
for xc in (-23.0, -18.5):
    K.dormer(xc, y0 + 2.4, 16.0, 1.2, 1.4, 0.0, -1.0, wall='plaster', roof='slate', glass='glass', out=1.2)
ST = (-20.0, -1.6)
cylinder('stair', M['wtPlaster'], 2.0 * S, 17.0 * S, PL.p(*ST, -0.3), segs=24)
cylinder('stairCornice', M['wtTrim'], 2.2 * S, 0.4 * S, PL.p(*ST, 16.7), segs=24)
cone('slate', ST[0], ST[1], 17.1, 22.0, 2.3, 24)
K.blob('gold', ST[0], ST[1], 22.2, 0.25)
for k, z in enumerate((2.5, 6.5, 10.5, 14.0)):
    a = math.radians(-120.0 + 20.0 * k)
    K.window(ST[0] + 2.0 * math.cos(a), ST[1] + 2.0 * math.sin(a), z, 0.6, 1.2, math.cos(a), math.sin(a), frame='trim', glass='glass', sill=False,
             bars=False, depth=0.25)
K.opening('trim', ST[0] - 1.0, ST[1] - 1.75, 0.0, 1.4, 2.6, -0.5, -0.87, 'round', 0.3)
K.opening('door', ST[0] - 1.0, ST[1] - 1.75, 0.0, 1.0, 2.3, -0.5, -0.87, 'round', 0.36)

# ------------------------------------------------------------------ the square: lime trees, benches, lamps, people
for k, (x, y) in enumerate(((-20.0, -11.0), (-13.5, -15.5), (12.0, -10.5), (17.5, -5.0))):
    tree(f'lime{k}', *PL.xy(x, y), h=7.5 * S, r=2.6 * S, mat='leaf' if k % 2 else 'leafDark', z=PL.p(0, 0, Z0).z)
for x, y in ((-16.5, -8.0), (9.0, -7.5)):
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.4, 0.5)
    K.box('iron', x - 1.0, y - 0.05, x + 1.0, y + 0.05, -0.1, 0.4)
for x, y in ((-7.0, -4.0), (4.5, -4.0), (-24.0, -5.0), (19.0, -1.5)):
    K.lamp(x, y, h=4.2, role='iron')
SPOTS = [(-1.6, -2.2, Z0), (0.2, -3.0, Z0), (-4.5, -6.5, Z0), (3.0, -9.0, Z0), (-10.0, -3.0, Z0), (8.0, -3.5, Z0), (-18.0, -4.5, Z0), (13.0, -1.6, Z0)]
K.people(SPOTS, PL.people_scale(), seed=1517)
K.build({'wall': M['wtWall'], 'trim': M['wtTrim'], 'slate': M['wtSlate'], 'copper': M['wtCopper'], 'plaster': M['wtPlaster'], 'gold': M['gold'],
         'bronze': M['bronze'], 'tympanum': M['wtTympanum'], 'shade': M['shadow'], 'door': M['door'], 'glass': M['glass'], 'wood': M['wood'],
         'iron': M['iron'], 'lampGlass': M['glass']})

# turned so the north side with the Theses Door faces the camera, the tower and the castle wing to its left
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('wittenberg')
