# Quedlinburg in the high-quality look (hq.py, parts.py), laid out in metres: the collegiate church of
# St Servatius alone on the castle hill's sandstone rock, standing for the town. The Romanesque
# basilica of pale sandstone ashlar: the westwork between its two square towers, their storeys parted
# by string courses with Lombard bands, paired round-arched windows on their colonnettes, the gable
# between them and their steep slate spires with balls and crosses; the high nave with its clerestory of
# round-arched windows under the arched eaves frieze, the lower aisles with their lean-to roofs, the
# south portal in its orders of round arches, the transept's arms with their round windows; the
# choir and its Gothic polygonal apse with tall traceried windows, buttresses and its half-pyramid roof,
# the crypt's little windows. The plateau's lawn, gravel and paving with its parapet wall along the
# cliff, lime trees; the red-gold sandstone rock with its ledges and bushes dropping to the street below,
# and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P quedlinburg.py -- quedlinburg-1024.png 1024 quedlinburg.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1129)
PL = Plan(0.034, origin=(-2.0, 2.0))
S = PL.S
P = 7.0                                  # the plateau's height over the street
XW, XT0, XT1, XE = -36.0, 8.0, 17.0, 29.0   # the west front, the transept's west and east walls, the choir's east end
NW, AW, TW = 5.0, 10.0, 16.0             # the nave's, the aisles' and the transept's half widths
NH, AH = 17.0, 8.5                       # the nave's and the aisles' wall heights
TOWER = 8.0                              # each tower's side; they stand at y +-(NW + 0..8)

M['qdStone'] = cavity(ashlar('qdStone', '#dcc9a0', '#b9a57e', '#d1bd92', 0.9, 0.45, S), 0.02, 0.5)
M['qdTrim'] = cavity(material('qdTrim', '#e6d6b2', 0.7, vary='#dbc9a2', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.5)
M['qdSlate'] = cavity(banded(material('qdSlate', '#4a4e55', 0.7, vary='#40444b', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['qdRecess'] = material('qdRecess', '#b29e78', 0.85)
M['qdShade'] = material('qdShade', '#332c25', 0.85)
M['qdGlass'] = material('qdGlass', '#43505a', 0.3, vary='#4f5d68', vary_scale=4)
M['qdDoor'] = material('qdDoor', '#5d3a22', 0.7, vary='#4f311c', vary_scale=30)
M['qdIron'] = material('qdIron', '#2e3134', 0.5, metallic=0.6)
M['qdRock'] = cavity(banded(material('qdRock', '#c99a62', 0.9, vary='#a6743f', vary_scale=5, bump=0.9, bump_scale=30), 'Z', 0.314 / (0.7 * S), strength=0.5), 0.05, 0.35)
M['qdWall'] = cavity(rubble('qdWall', '#bfae8c', '#9a8b6e', 0.7, 0.4, S, vary='#b1a07e'), 0.03, 0.45)
M['qdLawn'] = material('qdLawn', '#73a04c', 0.9, vary='#669142', vary_scale=12, bump=0.3, bump_scale=200)
M['qdGravel'] = material('qdGravel', '#cfc4ad', 0.95, vary='#c2b79f', vary_scale=60, bump=0.3, bump_scale=300)
M['qdCobble'] = ashlar('qdCobble', '#a9a196', '#857e74', '#9e968a', 0.5, 0.35, S)


# ------------------------------------------------------------------ the ground: the castle hill's plateau, its sandstone cliff, the street below
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def hill_t(x, y):
    a = math.atan2(y - 8.0, x + 2.0)
    return math.hypot((x + 2.0) / 50.0, (y - 8.0) / 29.0) + 0.02 * math.sin(6 * a) + 0.012 * math.sin(13 * a + 0.7)


def gh(x, y):
    t = hill_t(x, y)
    if t < 1.0:
        return P
    rough = 0.9 * math.sin(x * 0.9 + y * 0.4) + 0.6 * math.sin(x * 2.3 - y * 1.6) + 0.35 * math.sin(x * 4.7 + y * 3.1)
    k = min(1.0, (t - 1.0) / 0.075)
    ledge = 0.8 * math.sin(math.pi * k) * (0.5 + 0.5 * math.sin(x * 0.5))      # the rock's ledges and overhangs
    return max(0.0, P + rough * k + ledge - (P + rough) * k ** 1.3)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    h = z / S
    if 0.15 < h < P - 0.15 or nz < 0.8:
        return 0
    if h <= 0.15:
        return 3 if Y < -27.0 else 1
    if XW - 9.0 < X < XW + 1.0 and abs(Y) < 14.0 or abs(X + 8.0) < 1.6 and Y < -AW:
        return 3
    return 2 if abs(Y) < TW + 3.0 and XW < X < XE + 6.0 else 1


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['qdRock'], M['qdLawn'], M['qdGravel'], M['qdCobble']], pick, rings=340, segs=1000,
                   side=lambda z, x, y: 0 if gh(*plan_of(x, y)) > 0.3 else pick(0.0, 1.0, x, y))
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def gable_roof_x(x0, x1, y0, y1, z, rise, courses=10, walls=True):
    """A coursed slate roof with its ridge along x, its gables walled in stone."""
    ym = (y0 + y1) / 2
    K.prism_x('slate', x0 - 0.5, x1 + 0.5, coursed_profile(y0 - 0.7, y1 + 0.7, z, ym, z + rise, courses))
    if walls:
        K.prism_x('stone', x0, x1, [(y0 + 0.05, z), (y1 - 0.05, z), (ym, z + rise - 0.4)])


def gable_roof_y(y0, y1, x0, x1, z, rise, courses=10):
    xm = (x0 + x1) / 2
    K.prism_y('slate', y0 - 0.5, y1 + 0.5, coursed_profile(x0 - 0.7, x1 + 0.7, z, xm, z + rise, courses))
    K.prism_y('stone', y0, y1, [(x0 + 0.05, z), (x1 - 0.05, z), (xm, z + rise - 0.4)])


# ------------------------------------------------------------------ the nave and its clerestory, the aisles and their lean-to roofs
NAVE = rect(XW + 8.0, -NW, XT0, NW)
K.box('stone', XW + 8.0, -NW, XT0, NW, P - 0.5, P + NH)
K.lombard(NAVE, P + NH, size=1.3, h=0.8, role='trim', recess='recess')
K.cornice('trim', NAVE, P + NH + 0.3, out=0.5, h=0.5)
gable_roof_x(XW + 8.0, XT0, -NW, NW, P + NH + 0.2, 9.0)
for s in (-1, 1):
    ya, yb = sorted((s * NW, s * AW))
    K.box('stone', XW + 8.0, ya, XT0, yb, P - 0.5, P + AH)
    K.plinth('trim', rect(XW + 8.0, ya, XT0, yb), h=0.9, out=0.25)
    K.band('trim', rect(XW + 8.0, ya, XT0, yb), P + AH - 0.4, P + AH, 0.35)
    K.prism_x('slate', XW + 8.0, XT0, [(s * (AW + 0.7), P + AH - 0.3), (s * (NW - 0.2), P + AH + 4.2), (s * (NW - 0.2), P + AH + 4.5), (s * (AW + 0.7), P + AH)])
    for k in range(8):
        x = XW + 10.5 + (XT0 - XW - 12.5) * k / 7
        K.window(x, s * NW, P + AH + 4.4, 1.1, 2.6, 0.0, float(s), shape='round', frame='trim', glass='glass', sill=True, bars=False)
        if k not in (3, 4) or s > 0:
            K.window(x, s * AW, P + 3.0, 1.0, 2.5, 0.0, float(s), shape='round', frame='trim', glass='glass', sill=True, bars=False)
    xa, xb = (XW + 8.0, XT0) if s < 0 else (XT0, XW + 8.0)
    K.pilasters(xa, s * AW, xb, s * AW, 4, P + 0.9, P + AH - 0.4, w=0.7, out=0.2, role='trim', capitals=False)
PX = (XW + 8.0 + XT0) / 2 + 2.0
K.relief('stone', PX, -AW, 0.0, -1.0, -0.2, 1.4, [(-3.2, P - 0.3), (3.2, P - 0.3), (3.2, P + 7.0), (-3.2, P + 7.0)])
K.portal(PX, -AW - 1.4, P, 2.0, 3.6, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='recess', door='door', step=0.4)
K.side_prism('slate', PX, -AW - 1.4, 0.0, -1.0, 7.2, [(-1.6, P + 7.0), (0.5, P + 6.2), (0.5, P + 6.0), (-1.6, P + 6.8)])

# ------------------------------------------------------------------ the transept and the choir with its Gothic apse
K.box('stone', XT0, -TW, XT1, TW, P - 0.5, P + NH)
TR = rect(XT0, -TW, XT1, TW)
K.plinth('trim', TR, h=0.9, out=0.3)
K.lombard(TR, P + NH, size=1.3, h=0.8, role='trim', recess='recess')
gable_roof_y(-TW, TW, XT0, XT1, P + NH + 0.2, 8.0)
for s in (-1, 1):
    y = s * TW
    K.window((XT0 + XT1) / 2, y, P + 3.5, 1.4, 3.6, 0.0, float(s), shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window((XT0 + XT1) / 2, y, P + 9.5, 1.6, 4.0, 0.0, float(s), shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.rose((XT0 + XT1) / 2, y + s * 0.2, P + NH + 3.4, 1.2, 0.0, float(s), M['qdTrim'], M['qdGlass'], spokes=8, name=f'transeptRose{s:+d}')
    for x in (XT0, XT1):
        K.relief('trim', x + (0.45 if x == XT0 else -0.45), y, 0.0, float(s), -0.2, 0.3, [(-0.45, P + 0.9), (0.45, P + 0.9), (0.45, P + NH - 0.8), (-0.45, P + NH - 0.8)])
K.window(XT0, -TW + 3.0, P + 9.5, 1.4, 3.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.box('stone', XT1, -NW - 1.0, XE, NW + 1.0, P - 0.5, P + NH - 1.0)
CHOIR = rect(XT1, -NW - 1.0, XE, NW + 1.0)
K.plinth('trim', CHOIR, h=0.9, out=0.3)
K.band('trim', CHOIR, P + NH - 1.4, P + NH - 1.0, 0.35)
gable_roof_x(XT1, XE, -NW - 1.0, NW + 1.0, P + NH - 1.1, 7.0, walls=False)
K.apse(XE, 0.0, NW + 1.0, P + NH - 1.0, 7.0, 0.0, wall='stone', roof='slate', trim='trim', recess='recess', sides=5, windows=(-54, -18, 18, 54),
       window_w=1.6, window_h=8.0, plinth=P + 0.9)
for k in range(1, 5):                                                     # the apse's buttresses
    a = -math.pi / 2 + math.pi * k / 5
    rr = (NW + 1.0) / math.cos(math.pi / 10)
    K.buttress(XE + rr * math.cos(a), rr * math.sin(a), math.cos(a), math.sin(a), 1.0, 1.4, P + NH - 2.0, steps=2, role='stone', z0=P - 0.5)
for s in (-1, 1):
    for x in (XT1 + 3.0, XT1 + 7.5):
        K.gothic_window(x, s * (NW + 1.0), P + 5.0, 1.8, 8.0, 0.0, float(s), lights=2, frame='trim', glass='glass')
        K.window(x, s * (NW + 1.0), P + 0.8, 0.9, 0.7, 0.0, float(s), shape='rect', frame='trim', glass='dark', sill=False, bars=False)   # the crypt's windows
    K.buttress(XT1 + 5.2, s * (NW + 1.0), 0.0, float(s), 1.0, 1.3, P + NH - 2.0, steps=2, role='stone', z0=P - 0.5)

# ------------------------------------------------------------------ the westwork between its two towers, their spires
K.box('stone', XW, -NW, XW + 8.0, NW, P - 0.5, P + 22.0)
WW = rect(XW, -NW, XW + 8.0, NW)
K.plinth('trim', WW, h=0.9, out=0.3)
K.lombard(WW, P + 22.0, size=1.2, h=0.7, role='trim', recess='recess')
K.prism_y('slate', -NW - 0.3, NW + 0.3, coursed_profile(XW - 0.7, XW + 8.7, P + 21.9, XW + 4.0, P + 28.0, 8))
K.prism_y('stone', -NW, NW, [(XW + 0.05, P + 21.9), (XW + 7.95, P + 21.9), (XW + 4.0, P + 27.6)])
K.window(XW, 0.0, P + 5.0, 1.8, 5.0, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for u in (-1.6, 1.6):
    K.window(XW, u, P + 14.0, 1.0, 3.0, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for s in (-1, 1):
    y0, y1 = sorted((s * NW, s * (NW + TOWER)))
    TWR = rect(XW, y0, XW + TOWER, y1)
    cx, cy = XW + TOWER / 2, (y0 + y1) / 2
    K.box('stone', XW, y0, XW + TOWER, y1, P - 0.5, P + 33.0)
    K.plinth('trim', TWR, h=0.9, out=0.3)
    for z in (P + 11.0, P + 18.0, P + 25.5, P + 33.0):
        K.lombard(TWR, z, size=1.15, h=0.7, role='trim', recess='recess')
    K.cornice('trim', TWR, P + 33.3, out=0.5, h=0.5)
    for nx, ny in ((-1.0, 0.0), (0.0, float(s)), (1.0, 0.0)):
        fx, fy = cx + nx * TOWER / 2, cy + ny * TOWER / 2
        if nx <= 0:                                                       # the east face stands over the aisle's roof
            K.window(fx, fy, P + 4.0, 0.9, 2.4, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
            K.window(fx, fy, P + 13.0, 0.9, 2.6, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        for z, w, hh in ((P + 19.6, 1.0, 3.6), (P + 27.0, 1.1, 4.2)):         # the paired round-arched windows on their colonnettes
            tx, ty = -ny, nx
            for u in (-0.85, 0.85):
                K.window(fx + tx * u, fy + ty * u, z, w, hh, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False)
            K.relief('trim', fx, fy, nx, ny, -0.1, 0.4, [(-0.14, z), (0.14, z), (0.14, z + hh - 0.6), (-0.14, z + hh - 0.6)])
            K.relief('trim', fx, fy, nx, ny, -0.1, 0.3, [(p, z - 0.2 + q) for p, q in Kit.arch_band(4.0, hh + 1.4, 3.5, hh + 1.1, 'round')])
    K.hip('slate', XW, y0, XW + TOWER, y1, P + 33.2, 15.0, over=0.4)
    lathe(f'towerBall{s:+d}', M['gold'], [(0.0, 0.0), (0.4 * S, 0.2 * S), (0.4 * S, 0.6 * S), (0.0, 0.8 * S)], PL.p(cx, cy, P + 48.0), segs=12, smooth=True)
    cylinder(f'towerCross{s:+d}', M['qdIron'], 0.09 * S, 2.6 * S, PL.p(cx, cy, P + 48.6), segs=6)
    bar(f'towerCrossBar{s:+d}', M['qdIron'], PL.p(cx, cy - 0.7, P + 50.4), PL.p(cx, cy + 0.7, P + 50.4), 0.15 * S)

# ------------------------------------------------------------------ the plateau: its parapet along the cliff, lime trees; people
for k in range(64):
    a0, a1 = -math.pi * (0.12 + 0.76 * k / 64), -math.pi * (0.12 + 0.76 * (k + 1) / 64)
    pts = []
    for a in (a0, a1):
        r = 1.0
        for _ in range(30):
            x, y = -2.0 + 50.0 * r * math.cos(a), 8.0 + 29.0 * r * math.sin(a)
            r *= 1.0 / (hill_t(x, y) / 0.985) ** 0.5
        pts.append((x, y))
    (ax, ay), (bx, by) = pts
    if PL.r(ax, ay) < PL.reach - 1.5 and PL.r(bx, by) < PL.reach - 1.5:
        K.turned_box('wall', (ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay) + 0.3, 0.6, P - 0.6, P + 1.0 + 0.04 * (k % 2),   # every other stretch
                     math.atan2(by - ay, bx - ax))                                                                                 # a hair higher, so no tops lie on each other
for _ in range(110):                                                      # bushes clinging to the rock's face
    a = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
    t = rng.uniform(1.005, 1.07)
    x, y = -2.0 + 50.0 * t * math.cos(a), 8.0 + 29.0 * t * math.sin(a)
    if PL.r(x, y) < PL.reach - 2.5 and 1.0 < hill_t(x, y) < 1.07:
        K.blob('bush', x, y, gh(x, y) + 0.3, rng.uniform(0.7, 1.4), 0.75)
for k, (x, y) in enumerate(((-30.0, -16.0), (24.0, -16.0), (36.0, 8.0), (-44.0, 8.0), (14.0, 26.0))):
    if PL.r(x, y) < PL.reach - 4.0 and hill_t(x, y) < 0.92:
        c = PL.p(x, y, P)
        tree(f'lime{k}', c.x, c.y, h=10.0 * S, r=3.8 * S, mat='leaf', z=c.z)
spots = [(rng.uniform(-42.0, -38.0), rng.uniform(-8.0, 8.0), P) for _ in range(4)] + [(rng.uniform(-24.0, 20.0), rng.uniform(-19.0, -13.0), P) for _ in range(6)]
spots += [(rng.uniform(-30.0, 26.0), rng.uniform(-36.0, -29.0)) for _ in range(8)]
K.people(spots, PL.people_scale(), seed=1129)
K.build({'stone': M['qdStone'], 'trim': M['qdTrim'], 'slate': M['qdSlate'], 'recess': M['qdRecess'], 'shade': M['qdShade'], 'dark': M['qdShade'],
         'glass': M['qdGlass'], 'door': M['qdDoor'], 'iron': M['qdIron'], 'wall': M['qdWall'], 'bush': M['leafDark']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('quedlinburg')
