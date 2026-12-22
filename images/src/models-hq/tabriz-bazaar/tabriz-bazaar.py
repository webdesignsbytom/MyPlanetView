# The Tabriz Bazaar, Iran, in the high-quality look (hq.py, parts.py), laid out in metres: a stretch of
# the great covered bazaar in its yellow brick. The pishtaq of its entrance on the square, its tall
# frame banded in turquoise tile round the pointed iwan with its orders and muqarnas niches, the
# cobalt tile in its spandrels, the inscription band across its top and the slender guldasta turrets
# with their little domes; behind it the main aisle and the cross aisle meeting under the chaharsu's
# tall dome on its drum, their roofs lines of brick domes, each with its skylight collar, over the
# rows of shops either side under their own smaller domes; the shops' pointed arches and wooden doors
# along the outer walls, the parapets; the timcheh, the domed trading hall, rising beside it in two
# storeys of tall blind arches to its squinch-cut corners, its windowed octagonal drum and great brick
# dome with its lantern. The square's paving, plane trees, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P tabriz-bazaar.py -- tabriz-bazaar-1024.png 1024 tabriz-bazaar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1250)
PL = Plan(0.054, origin=(0.0, 2.0))
S = PL.S

M['tbBrick'] = cavity(ashlar('tbBrick', '#dcc196', '#b09772', '#d2b588', 0.62, 0.21, S), 0.03, 0.5)
M['tbDome'] = cavity(banded(material('tbDome', '#d6b585', 0.85, vary='#c09c6b', vary_scale=40, bump=0.35, bump_scale=300), 'Z', 0.314 / (0.42 * S), strength=0.6), 0.03, 0.45)
M['tbRoof'] = cavity(material('tbRoof', '#cbb390', 0.95, vary='#bda482', vary_scale=10, bump=0.3, bump_scale=200), 0.03, 0.5)
M['tbTile'] = cavity(material('tbTile', '#2f8aa3', 0.35, vary='#3c9db5', vary_scale=30), 0.02, 0.5)
M['tbCobalt'] = cavity(material('tbCobalt', '#24507f', 0.35, vary='#2e5f92', vary_scale=30), 0.02, 0.5)
M['tbWhite'] = material('tbWhite', '#f1ede2', 0.5)
M['tbShade'] = material('tbShade', '#33281e', 0.9)
M['tbWood'] = cavity(material('tbWood', '#6a4a2e', 0.75, vary='#5b3f27', vary_scale=30, bump=0.1, bump_scale=200), 0.02, 0.5)
M['tbGlass'] = material('tbGlass', '#3e4c58', 0.3, vary='#4a5a68', vary_scale=4)
M['tbPave'] = ashlar('tbPave', '#b9b3a6', '#8f897d', '#aea89b', 0.9, 0.6, S)
M['tbBed'] = material('tbBed', '#8a7457', 0.95, vary='#7a654b', vary_scale=40, bump=0.4, bump_scale=300)

AW, AH = 9.0, 8.6                          # block A (the main aisle with its shops): half-width, the aisle walls' height
SH = 6.4                                   # the shops' roofs
AY0, AY1 = -9.0, 22.0                      # block A's front and back
XY0, XY1 = 4.0, 12.0                       # the cross aisle's sides
TX0, TX1, TY0, TY1 = 9.0, 22.0, -12.0, 1.0  # the timcheh
TREES = [(-20.0, -12.0), (-22.0, -2.5)]


# ------------------------------------------------------------------ the ground: the square's paving, tree beds
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if any(math.hypot(X - tx, Y - ty) < 1.5 for tx, ty in TREES):
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['tbPave'], M['tbBed']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
NAMES = iter(range(1000))


def quad(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def bazaar_dome(x, y, z, r, rise, collar=True):
    """A brick dome over one bay, its courses in rings, a skylight collar at its crown open to the dark."""
    k = next(NAMES)
    prof = [(r * math.cos(t * math.pi / 2) ** 0.9, rise * math.sin(t * math.pi / 2)) for t in [i / 8 for i in range(9)]]
    if collar:
        cr = max(0.35, r * 0.17)
        prof = [p for p in prof if p[0] > cr] + [(cr, rise * 0.97)]
        lathe(f'bdome{k}', M['tbDome'], [((rr + 0.02) * S, zz * S) for rr, zz in [(r + 0.15, -0.1), (r + 0.15, 0.15)] + prof], PL.p(x, y, z), segs=32)
        annulus(f'bcollar{k}', M['tbBrick'], (cr + 0.18) * S, (cr - 0.05) * S, PL.p(0, 0, z + rise * 0.9).z, PL.p(0, 0, z + rise + 0.35).z, segs=16, center=PL.xy(x, y))
        cylinder(f'bsky{k}', M['tbShade'], (cr - 0.03) * S, 0.2 * S, PL.p(x, y, z + rise + 0.05), segs=16)
    else:
        lathe(f'bdome{k}', M['tbDome'], [((rr + 0.02) * S, zz * S) for rr, zz in [(r + 0.15, -0.1), (r + 0.15, 0.15)] + prof] + [(0.0, rise * S)], PL.p(x, y, z), segs=32)


def shopfront(x, y, nx, ny, n_len, x0, y0, x1, y1):
    """Shops along an outer wall: pointed arches with wooden doors, a moulded band over them."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length / n_len))
    for i in range(n):
        t = (i + 0.5) / n
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        K.relief('brickTrim', px, py, nx, ny, -0.1, 0.18, [(u, z) for u, z in Kit.arch_band(2.6, 3.9, 2.1, 3.5, 'pointed')])
        K.opening('wood', px, py, 0.0, 2.1, 3.5, nx, ny, 'pointed', 0.12)
        K.opening('shade', px, py, 2.4, 1.2, 0.8, nx, ny, 'rect', 0.2)


# ------------------------------------------------------------------ block A: the main aisle, its shop rows, its domes
K.box('brick', -AW, AY0, AW, AY1, -0.2, SH)
K.box('brick', -3.2, AY0, 3.2, AY1, SH - 0.1, AH)
K.band('brickTrim', quad(-AW, AY0, AW, AY1), SH - 0.45, SH, 0.2)
K.band('brickTrim', quad(-3.2, AY0, 3.2, AY1), AH - 0.45, AH, 0.2)
K.box('roof', -AW + 0.15, AY0 + 0.15, AW - 0.15, AY1 - 0.15, SH, SH + 0.05)
for x0, x1 in ((-AW, -3.2), (3.2, AW)):
    K.box('brick', x0, AY0, x1, AY0 + 0.35, SH, SH + 0.8)
    K.box('brick', x0, AY1 - 0.35, x1, AY1, SH, SH + 0.8)
for s in (-1, 1):
    K.box('brick', s * AW - 0.35 * s, AY0, s * AW, AY1, SH, SH + 0.8)
K.box('roof', -3.05, AY0 + 0.15, 3.05, AY1 - 0.15, AH, AH + 0.05)
for k in range(6):
    y = AY0 + 2.5 + 5.2 * k
    if not (XY0 - 1.0 < y < XY1 + 1.0):
        bazaar_dome(0.0, y, AH, 2.6, 1.5)
for s in (-1, 1):                                                           # the clerestory windows of the aisle
    for k in range(10):
        y = AY0 + 1.6 + 3.1 * k
        if not (XY0 - 0.5 < y < XY1 + 0.5):
            K.window(s * 3.2, y, SH + 0.5, 0.8, 1.1, s, 0.0, shape='pointed', frame='brickTrim', glass='shade', sill=False, bars=False)
for sx in (-6.1, 6.1):
    for k in range(8):
        y = AY0 + 2.0 + 3.9 * k
        if not (XY0 - 1.0 < y < XY1 + 1.0):
            bazaar_dome(sx, y, SH, 1.65, 0.95, collar=k % 2 == 0)
shopfront(-AW, 0.0, -1.0, 0.0, 3.4, -AW, AY1 - 1.0, -AW, XY1 + 0.5)
shopfront(-AW, 0.0, -1.0, 0.0, 3.4, -AW, XY0 - 0.5, -AW, AY0 + 0.6)

# ------------------------------------------------------------------ the cross aisle and the chaharsu's dome
CXL = -math.sqrt((PL.reach - 1.5) ** 2 - (XY1 - PL.oy) ** 2)
K.box('brick', CXL, XY0, -AW + 0.1, XY1, -0.2, SH + 0.8)
K.box('brick', AW - 0.1, XY0, TX0 + 2.0, XY1, -0.2, SH + 0.8)
K.band('brickTrim', quad(CXL, XY0, -AW, XY1), SH - 0.45, SH, 0.2)
K.box('roof', CXL + 0.15, XY0 + 0.35, -AW, XY1 - 0.35, SH + 0.3, SH + 0.35)
x = -AW - 2.6
while x - 2.6 > CXL:
    bazaar_dome(x, (XY0 + XY1) / 2, SH + 0.35, 2.5, 1.35)
    x -= 5.2
shopfront(0.0, XY0, 0.0, -1.0, 3.4, CXL + 0.6, XY0, -AW - 0.4, XY0)
K.relief('brickTrim', CXL, (XY0 + XY1) / 2, -1.0, 0.0, -0.1, 0.4, [(u, z) for u, z in Kit.arch_band(4.4, 6.0, 3.4, 5.4, 'pointed')])
K.opening('shade', CXL, (XY0 + XY1) / 2, 0.0, 3.4, 5.4, -1.0, 0.0, 'pointed', 0.3)
CH = (0.0, (XY0 + XY1) / 2)
K.box('brick', -4.6, XY0 - 0.6, 4.6, XY1 + 0.6, AH - 0.2, AH + 2.0)
K.band('brickTrim', quad(-4.6, XY0 - 0.6, 4.6, XY1 + 0.6), AH + 1.5, AH + 2.0, 0.2)
lathe('chaharsuDrum', M['tbBrick'], [(4.2 * S, 0.0), (4.2 * S, 2.6 * S), (0.0, 2.6 * S)], PL.p(*CH, AH + 1.9), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.window(CH[0] + 3.9 * math.cos(a), CH[1] + 3.9 * math.sin(a), AH + 2.3, 0.9, 1.6, math.cos(a), math.sin(a), shape='pointed', frame='brickTrim', glass='shade', sill=False, bars=False)
lathe('chaharsuCornice', M['tbBrick'], [(4.5 * S, 0.0), (4.5 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(*CH, AH + 4.4), segs=8)
bazaar_dome(CH[0], CH[1], AH + 4.75, 4.1, 3.2)

# ------------------------------------------------------------------ the pishtaq on the square
PY = AY0 - 1.6
K.box('brick', -5.8, PY, 5.8, AY0 + 0.5, -0.2, 13.0)
K.band('brickTrim', quad(-5.8, PY, 5.8, AY0 + 0.5), -0.2, 0.9, 0.12)
for s in (-1, 1):                                                           # the turquoise frame, the brick piers, the cobalt spandrels
    K.relief('tile', 0.0, PY, 0.0, -1.0, -0.1, 0.12, [(s * 5.2, 0.9), (s * 5.8, 0.9), (s * 5.8, 13.0), (s * 5.2, 13.0)][::s])
    K.relief('brickTrim', 0.0, PY, 0.0, -1.0, -0.1, 0.16, [(s * 3.3, 0.9), (s * 5.2, 0.9), (s * 5.2, 5.59), (s * 3.3, 5.59)][::s])
    K.relief('cobalt', 0.0, PY, 0.0, -1.0, -0.1, 0.2, [(s * 5.2, 5.59), (s * 3.3, 5.59), (s * 1.98, 8.36), (0.0, 9.68), (0.0, 10.8), (s * 5.2, 10.8)][::s])
    K.relief('tile', 0.0, PY, 0.0, -1.0, -0.1, 0.24, [(s * 4.7, 9.6), (s * 4.0, 9.6), (s * 4.0, 10.3), (s * 4.7, 10.3)][::s])
K.relief('tile', 0.0, PY, 0.0, -1.0, -0.1, 0.12, [(-5.2, 10.8), (5.2, 10.8), (5.2, 13.0), (-5.2, 13.0)])
K.relief('cobalt', 0.0, PY, 0.0, -1.0, -0.1, 0.2, [(-5.6, 11.0), (5.6, 11.0), (5.6, 12.6), (-5.6, 12.6)])
K.relief('white', 0.0, PY, 0.0, -1.0, -0.1, 0.25, [(-5.1, 11.3), (5.1, 11.3), (5.1, 11.42), (-5.1, 11.42)])
x = -5.0
while x < 4.9:                                                              # the inscription in white over the cobalt: its uprights on the line, dots between
    h = rng.choice((0.35, 0.5, 0.75, 0.95))
    K.relief('white', x + 0.04, PY, 0.0, -1.0, -0.1, 0.25, [(-0.04, 11.4), (0.04, 11.4), (0.04, 11.4 + h), (-0.04, 11.4 + h)])
    if rng.random() < 0.4:
        K.relief('white', x + 0.2, PY, 0.0, -1.0, -0.1, 0.25, [(0.0, 11.75), (0.07, 11.82), (0.0, 11.89), (-0.07, 11.82)])
    x += rng.uniform(0.25, 0.45)
K.portal(0.0, PY, 0.0, 5.0, 8.8, 0.0, -1.0, orders=2, shape='pointed', frame='brickTrim', inner='tile', door='shade', step=0.4)
for k, (u, z, w, h) in enumerate(((0.0, 5.9, 1.4, 1.6), (-1.1, 5.0, 0.8, 1.0), (1.1, 5.0, 0.8, 1.0), (-0.55, 4.0, 0.7, 0.8), (0.55, 4.0, 0.7, 0.8))):
    K.opening('brickTrim', u, PY, z, w + 0.2, h + 0.15, 0.0, -1.0, 'pointed', 0.25)
    K.opening('tile', u, PY, z, w, h, 0.0, -1.0, 'pointed', 0.3)
K.opening('brickTrim', 0.0, PY, 0.0, 3.0, 3.7, 0.0, -1.0, 'pointed', 0.3)
K.opening('wood', 0.0, PY, 0.0, 2.6, 3.4, 0.0, -1.0, 'pointed', 0.35)
for s in (-1, 1):
    K.opening('shade', s * 4.0, PY, 2.2, 0.9, 1.6, 0.0, -1.0, 'pointed', 0.3)
    K.opening('shade', s * 4.0, PY, 5.6, 0.9, 1.6, 0.0, -1.0, 'pointed', 0.3)
    gx = s * 5.3
    lathe(f'guldasta{s:+d}', M['tbTile'], [(0.55 * S, 0.0), (0.55 * S, 2.2 * S), (0.75 * S, 2.4 * S), (0.75 * S, 2.6 * S), (0.0, 2.6 * S)], PL.p(gx, PY + 0.6, 12.95), segs=8)
    lathe(f'guldastaDome{s:+d}', M['tbTile'], [(0.7 * S, 0.0), (0.68 * S, 0.4 * S), (0.45 * S, 0.9 * S), (0.12 * S, 1.3 * S), (0.0, 1.6 * S)], PL.p(gx, PY + 0.6, 15.5), segs=12, smooth=True)
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 8
        K.opening('shade', gx + 0.55 * math.cos(a), PY + 0.6 + 0.55 * math.sin(a), 13.6, 0.25, 0.9, math.cos(a), math.sin(a), 'pointed', 0.15)
for x0, x1 in ((-AW, -5.8), (5.8, AW)):
    shopfront(0.0, AY0, 0.0, -1.0, 3.4, x0 + 0.2, AY0, x1 - 0.2, AY0)

# ------------------------------------------------------------------ the timcheh: its walls of tall blind arches, drum and great dome
TC = ((TX0 + TX1) / 2, (TY0 + TY1) / 2)
TW = 11.5
K.box('brick', TX0, TY0, TX1, TY1, -0.2, TW)
K.band('brickTrim', quad(TX0, TY0, TX1, TY1), TW - 0.6, TW, 0.25)
K.band('brickTrim', quad(TX0, TY0, TX1, TY1), -0.2, 0.8, 0.15)
K.string_course('brickTrim', quad(TX0, TY0, TX1, TY1), 5.6, out=0.18, h=0.3)
for (x0, y0), (x1, y1) in (((TX0, TY0), (TX1, TY0)), ((TX1, TY0), (TX1, TY1))):
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    for k in range(4):
        t = (k + 0.5) / 4
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        K.relief('brickTrim', px, py, nx, ny, -0.1, 0.2, [(u, z) for u, z in Kit.arch_band(2.6, 4.6, 2.1, 4.2, 'pointed')])
        K.opening('brick', px, py, 0.6, 2.1, 3.6, nx, ny, 'pointed', -0.2)
        K.opening('shade', px, py, 1.0, 1.1, 2.2, nx, ny, 'pointed', 0.1)
        K.relief('brickTrim', px, py, nx, ny, -0.1, 0.2, [(u, z + 5.9) for u, z in Kit.arch_band(2.6, 4.6, 2.1, 4.2, 'pointed')])
        K.opening('shade', px, py, 6.6, 1.1, 2.6, nx, ny, 'pointed', 0.1)
K.box('roof', TX0 + 0.2, TY0 + 0.2, TX1 - 0.2, TY1 - 0.2, TW, TW + 0.05)
oct_r = 6.2
lathe('timchehBase', M['tbBrick'], [(oct_r * 1.08 * S, 0.0), (oct_r * 1.08 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(*TC, TW - 0.1), segs=8)
lathe('timchehDrum', M['tbBrick'], [(oct_r * S, 0.0), (oct_r * S, 3.4 * S), (0.0, 3.4 * S)], PL.p(*TC, TW + 1.4), segs=16)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.window(TC[0] + (oct_r - 0.1) * math.cos(a), TC[1] + (oct_r - 0.1) * math.sin(a), TW + 1.8, 1.1, 2.2, math.cos(a), math.sin(a), shape='pointed', frame='brickTrim',
             glass='shade', sill=False, bars=False)
lathe('timchehCornice', M['tbBrick'], [((oct_r + 0.35) * S, 0.0), ((oct_r + 0.35) * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(*TC, TW + 4.7), segs=16)
prof = [(oct_r * math.cos(t * math.pi / 2) ** 0.85, 6.4 * math.sin(t * math.pi / 2) ** 1.1) for t in [i / 10 for i in range(11)]]
prof = [p for p in prof if p[0] > 0.9] + [(0.9, 6.3)]
lathe('timchehDome', M['tbDome'], [(rr * S, zz * S) for rr, zz in prof], PL.p(*TC, TW + 5.1), segs=48, smooth=True)
lathe('timchehLantern', M['tbBrick'], [(1.0 * S, 0.0), (1.0 * S, 1.3 * S), (1.15 * S, 1.3 * S), (1.15 * S, 1.5 * S), (0.0, 1.5 * S)], PL.p(*TC, TW + 11.3), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.opening('shade', TC[0] + 0.95 * math.cos(a), TC[1] + 0.95 * math.sin(a), TW + 11.5, 0.35, 0.8, math.cos(a), math.sin(a), 'pointed', 0.15)
lathe('timchehCap', M['tbDome'], [(1.15 * S, 0.0), (0.9 * S, 0.5 * S), (0.35 * S, 1.0 * S), (0.0, 1.3 * S)], PL.p(*TC, TW + 12.8), segs=16, smooth=True)

# ------------------------------------------------------------------ plane trees, people
for k, (x, y) in enumerate(TREES):
    p = PL.p(x, y, 0.0)
    tree(f'plane{k}', p.x, p.y, h=9.0 * S, r=2.8 * S, z=p.z, mat='leaf')
K.people([(-2.0, -13.5), (1.5, -12.5), (3.0, -16.0), (-4.5, -17.0), (-12.0, -6.0), (-13.0, 2.5), (-15.0, -15.0), (6.0, -20.0), (-6.5, -12.0), (0.5, -21.0),
          (-18.0, -6.0), (9.5, -15.5), (-11.5, 8.0)], PL.people_scale(), seed=1250)
K.build({'brick': M['tbBrick'], 'brickTrim': M['tbBrick'], 'roof': M['tbRoof'], 'tile': M['tbTile'], 'cobalt': M['tbCobalt'], 'white': M['tbWhite'],
         'shade': M['tbShade'], 'wood': M['tbWood'], 'glass': M['tbGlass'], 'dark': M['tbShade']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('tabriz-bazaar')
