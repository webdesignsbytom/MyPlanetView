# Potosí in the high-quality look (hq.py, parts.py), laid out in metres: the Casa Nacional de Moneda,
# the royal mint of the silver city built in the 1750s to 1770s, with a few of the town's colonial
# houses along the side streets. The mint: its long fortress-like front of pinkish-grey ashlar in two
# storeys, stout buttresses at its corners, barred windows below and closed wooden balconies above,
# the baroque stone frontispiece in the middle (the arched gate between paired columns, the
# entablature, the balcony door above between its own columns, the curved crest with its cartouche
# and finials); within, the courtyard ringed by two storeys of round arcades round a fountain, and
# over it all the tiled roof running round the courtyard, stepped in courses. The houses: white,
# ochre, blue and green plaster, dark stone corners, closed wooden balconies on corbels, stepped
# tiled hip roofs. Before the mint a small square of pale flags with a fountain, benches and trees.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P potosi.py -- potosi-1024.png 1024 potosi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1773)
PL = Plan(0.040, origin=(0.0, 2.0))
S = PL.S
XO, YF, YB = 22.0, -14.0, 18.0                         # the mint's outer walls
XI, YIF, YIB = 15.0, -7.0, 11.0                        # its rooms' inner walls, onto the galleries
XG, YGF, YGB = 11.5, -3.5, 7.5                         # the arcades round its courtyard
G1, EAVE, RISE = 6.0, 11.5, 3.0                        # its upper floor, its eaves, its roof's rise
HH = 7.8                                               # the houses' eaves

M['ptStone'] = cavity(ashlar('ptStone', '#ad9a8d', '#e2ddd8', '#a69284', 1.8, 0.7, S), 0.03, 0.5)
M['ptTrim'] = cavity(material('ptTrim', '#bfae9f', 0.75, vary='#b5a394', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.5)
M['ptRoof'] = cavity(material('ptRoof', '#b0623d', 0.7, vary='#a45a39', vary_scale=9, bump=0.15, bump_scale=160), 0.02, 0.6)
M['ptWood'] = cavity(material('ptWood', '#3f5a4a', 0.65, vary='#38513f', vary_scale=30), 0.02, 0.5)
M['ptDoor'] = cavity(material('ptDoor', '#5b3d27', 0.65, vary='#4e3421', vary_scale=30), 0.02, 0.5)
M['ptGlass'] = material('ptGlass', '#3d4b56', 0.25, vary='#4a5966', vary_scale=4)
M['ptShade'] = material('ptShade', '#3a3530', 0.85)
M['ptIron'] = material('ptIron', '#2f3337', 0.45, metallic=0.6)
M['ptCorner'] = cavity(material('ptCorner', '#7d7067', 0.75, vary='#74675e', vary_scale=20, bump=0.1, bump_scale=200), 0.02, 0.5)
for name, colour, vary in (('ptWhite', '#f2ede2', '#e9e3d7'), ('ptOchre', '#e0b56a', '#d7ab61'), ('ptBlue', '#9fb9cc', '#95afc2'), ('ptGreen', '#b9cc9a', '#afc290')):
    M[name] = cavity(material(name, colour, 0.8, vary=vary, vary_scale=10, bump=0.06, bump_scale=200), 0.02, 0.55)
M['ptFlag'] = ashlar('ptFlag', '#c7beac', '#e2ded6', '#bfb6a4', 1.2, 1.2, S)
M['ptCobble'] = ashlar('ptCobble', '#857d72', '#d8d4ce', '#7c746a', 0.5, 0.45, S)
M['ptEdgeLight'] = material('ptEdgeLight', '#b9b09f', 0.9, vary='#afa695', vary_scale=40, bump=0.2, bump_scale=300)
M['ptEdge'] = material('ptEdge', '#7c756b', 0.9, vary='#736c62', vary_scale=40, bump=0.2, bump_scale=300)
M['ptLeaf'] = material('ptLeaf', '#5c8a3a', 0.8, vary='#6b9844', vary_scale=30, bump=0.4, bump_scale=200)

# the houses along the side streets: (x0, y0, x1, y1), plaster, a balcony on the side facing the mint too
HOUSES = [((-31.0, -15.0, -25.0, -6.0), 'ochre', False), ((-31.0, -3.0, -25.0, 7.0), 'white', False), ((-30.0, 10.0, -25.0, 17.0), 'blue', False),
          ((25.0, -15.0, 31.0, -6.0), 'green', True), ((25.0, -3.0, 31.0, 7.0), 'white', True), ((25.0, 10.0, 30.0, 17.0), 'ochre', True)]


# ------------------------------------------------------------------ the ground: the square's flags before the mint, cobbled streets
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    return 0 if Y < YF - 4.0 and abs(X) < 21.0 or abs(X) < XO and YF < Y < YB else 1


land = ground_tile(lambda x, y: 0.0, [M['ptFlag'], M['ptCobble'], M['ptEdgeLight'], M['ptEdge']], pick, rings=320, segs=960,
                   side=lambda z, x, y: 2 + pick(z, 1.0, x, y))   # the paving's edge in its own plain colour, not a wall of setts
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def course_rings(eave, top, z, rise, step=0.55, lip=0.12):
    """A roof slope's outline rings, eaves to top, stepped in courses of tiles: each course's lower
    edge stands `lip` metres proud of the one below, so every course casts its own shadow line."""
    n = max(3, round(math.hypot(math.dist(eave[0], top[0]), rise) / step))
    pts = [(0.0, 0.0)]
    for k in range(n):
        pts += [(k / n, lip), ((k + 1) / n, 0.0)]
    return [[(ex + (tx - ex) * t, ey + (ty - ey) * t, z + rise * t + dz) for (ex, ey), (tx, ty) in zip(eave, top)] for t, dz in pts]


def skin(role, rings, closed):
    """Joins outline rings into one solid; `closed` joins the last ring back to the first (a ring
    roof's underside), else the first and last rings are capped."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(*p)) for p in ring] for ring in rings]
    pairs = list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if closed else [])
    for a, b in pairs:
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if not closed:
        bm.faces.new(vs[0][::-1])
        bm.faces.new(vs[-1])


def stepped_hip(x0, y0, x1, y1, z, rise, over):
    """A hipped roof of tiles stepped in courses, its eaves `over` beyond the walls."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy, r = (xa + xb) / 2, (ya + yb) / 2, abs((xb - xa) - (yb - ya)) / 2
    if xb - xa >= yb - ya:
        top = [(cx - r, cy - 0.02), (cx + r, cy - 0.02), (cx + r, cy + 0.02), (cx - r, cy + 0.02)]
    else:
        top = [(cx - 0.02, cy - r), (cx + 0.02, cy - r), (cx + 0.02, cy + r), (cx - 0.02, cy + r)]
    skin('roof', course_rings([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], top, z, rise), False)


def arcade(sides, z0, spring, top, pier, depth, parapet=0.0):
    """Round arcades round the courtyard, a side at a time ((x0, y0), (x1, y1), bays): a pier at each
    bay's start (so each corner has one), the arches between them and the wall over them up to
    `top`; with `parapet` a low wall of that height between the piers."""
    for (x0, y0), (x1, y1), n in sides:
        length = math.hypot(x1 - x0, y1 - y0)
        tx, ty = (x1 - x0) / length, (y1 - y0) / length
        bay = length / n
        a = (bay - pier) / 2
        curve = [(-a * math.cos(math.pi * k / 16), spring + a * math.sin(math.pi * k / 16)) for k in range(17)]
        for k in range(n):
            x, y = x0 + tx * bay * k, y0 + ty * bay * k
            K.box('stone', x - pier / 2, y - pier / 2, x + pier / 2, y + pier / 2, z0, spring + 0.25)
            xm, ym = x0 + tx * bay * (k + 0.5), y0 + ty * bay * (k + 0.5)
            K.relief('stone', xm, ym, ty, -tx, -depth / 2, depth / 2, [(-bay / 2, spring)] + curve + [(bay / 2, spring), (bay / 2, top), (-bay / 2, top)])
            if parapet:
                K.relief('trim', xm, ym, ty, -tx, -0.18, 0.18, [(-a - 0.05, z0), (a + 0.05, z0), (a + 0.05, z0 + parapet), (-a - 0.05, z0 + parapet)])


def slab(role, cx, cy, nx, ny, u0, u1, d0, d1, z0, z1):
    """A box on a wall facing (nx, ny), along x or y: u0..u1 along the wall, d0..d1 out from it."""
    xs = [cx - ny * u + nx * d for u in (u0, u1) for d in (d0, d1)]
    ys = [cy + nx * u + ny * d for u in (u0, u1) for d in (d0, d1)]
    K.box(role, min(xs), min(ys), max(xs), max(ys), z0, z1)


def closed_balcony(cx, cy, nx, ny, half, z, h=2.6):
    """A closed wooden balcony, Potosí's own, on a wall facing (nx, ny): a box of painted wood on
    carved corbels, panelled below and glazed above, its cornice and its own little tiled roof."""
    slab('wood', cx, cy, nx, ny, -half - 0.1, half + 0.1, -0.2, 1.05, z - 0.2, z + 0.05)
    n = max(2, int(2 * half / 1.1))
    for k in range(n + 1):
        u = -half + 0.2 + (2 * half - 0.4) * k / n
        K.side_prism('wood', cx - ny * u, cy + nx * u, nx, ny, 0.2, [(0.0, z - 1.0), (1.0, z - 0.22), (0.0, z - 0.22)])
    slab('wood', cx, cy, nx, ny, -half, half, -0.1, 0.95, z + 0.03, z + h)
    px, py = cx + nx * 0.95, cy + ny * 0.95
    m = max(1, int(2 * half / 0.85))
    for k in range(m):
        u = -half + 2 * half * (k + 0.5) / m
        K.opening('glass', px - ny * u, py + nx * u, z + 1.05, 2 * half / m - 0.22, h - 1.35, nx, ny, 'rect', 0.1)
        K.opening('trim', px - ny * u, py + nx * u, z + 0.3, 2 * half / m - 0.3, 0.5, nx, ny, 'rect', 0.08)
    slab('wood', cx, cy, nx, ny, -half - 0.12, half + 0.12, -0.1, 1.12, z + h - 0.02, z + h + 0.18)
    K.side_prism('roof', cx, cy, nx, ny, 2 * half + 0.5, [(-0.1, z + h + 0.7), (1.3, z + h + 0.15), (1.3, z + h + 0.3), (-0.1, z + h + 0.85)])


def column(x, y, z0, z1, r):
    """An engaged column with its base and capital, z0 its foot, z1 its capital's top."""
    h = z1 - z0
    lathe(f'col{x:+.1f}_{y:+.1f}_{z0:.1f}', M['ptTrim'], [(r * 1.35 * S, 0.0), (r * 1.35 * S, 0.25 * S), (r * S, 0.4 * S), (r * 0.88 * S, (h - 0.7) * S),
                                                          (r * 1.3 * S, (h - 0.2) * S), (r * 1.45 * S, h * S), (0.0, h * S)], PL.p(x, y, z0), segs=16, smooth=True)


def casa(x0, y0, x1, y1, plaster, east_side):
    """A Potosí house in two storeys: its plaster with dark stone corners, plinth and white eaves
    cornice, the door and barred windows below, a closed balcony on its front (and with `east_side`
    one on its west side, facing the mint), its stepped tiled hip roof."""
    K.box(plaster, x0, y0, x1, y1, -0.3, HH)
    rim = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('corner', rim, -0.3, 0.5, 0.08)
    K.band('white', rim, HH - 0.35, HH, 0.18)
    for x, y in rim:
        K.box('corner', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 0.0, HH - 0.3)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    K.opening('corner', x0 + 1.6, y0, 0.0, 1.8, 2.9, 0.0, -1.0, 'rect', 0.3)
    K.opening('door', x0 + 1.6, y0, 0.0, 1.3, 2.6, 0.0, -1.0, 'rect', 0.38)
    K.window(x1 - 1.6, y0, 1.2, 0.9, 1.5, 0.0, -1.0, shape='rect', frame='corner', glass='glass', sill=True, bars=True)
    closed_balcony(xm, y0, 0.0, -1.0, (x1 - x0) / 2 - 1.2, 4.3)
    if east_side:
        closed_balcony(x0, ym, -1.0, 0.0, (y1 - y0) / 2 - 1.6, 4.3)
        for y in (y0 + 1.3, y1 - 1.3):
            K.window(x0, y, 1.2, 0.9, 1.5, -1.0, 0.0, shape='rect', frame='corner', glass='glass', sill=True, bars=True)
    else:
        for y in (y0 + 2.0, y1 - 2.0):
            K.window(x0, y, 1.2, 0.9, 1.5, -1.0, 0.0, shape='rect', frame='corner', glass='glass', sill=True, bars=True)
            K.window(x0, y, 4.6, 0.9, 1.6, -1.0, 0.0, shape='rect', frame='corner', glass='glass', sill=True, bars=True)
    stepped_hip(x0, y0, x1, y1, HH + 0.02, 1.9, 0.5)


# ------------------------------------------------------------------ the mint's outer block: the ring of rooms, plinth, string course, cornice, corner buttresses
K.box('stone', -XO, YF, XO, YIF, -0.3, EAVE)
K.box('stone', -XO, YIB, XO, YB, -0.3, EAVE)
for s in (-1, 1):
    xa, xb = sorted((s * XO, s * XI))
    K.box('stone', xa, YIF, xb, YIB, -0.3, EAVE)
outer = [(-XO, YF), (XO, YF), (XO, YB), (-XO, YB)]
K.band('trim', outer, -0.3, 0.9, 0.22)
K.band('trim', outer, G1 - 0.2, G1 + 0.2, 0.2)
K.band('trim', outer, EAVE - 0.7, EAVE, 0.45)
for x, y in outer:                                                         # the stout buttresses at its corners
    K.box('stone', x - 1.0, y - 1.0, x + 1.0, y + 1.0, -0.3, EAVE - 0.7)
    K.hip('trim', x - 1.0, y - 1.0, x + 1.0, y + 1.0, EAVE - 0.72, 0.9, over=0.1)
for s in (-1, 1):
    for k in range(5):                                                     # the barred windows below, the windows and balconies above
        x = s * (6.4 + 3.2 * k)
        K.window(x, YF, 2.4, 1.0, 1.5, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
        if k % 2:
            closed_balcony(x, YF, 0.0, -1.0, 1.1, G1 + 0.6)
        else:
            K.window(x, YF, G1 + 1.0, 1.2, 2.3, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True)
    for k in range(9):                                                     # and down its sides
        y = YF + 2.6 + 3.3 * k
        K.window(s * XO, y, 2.4, 1.0, 1.5, s, 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
        K.window(s * XO, y, G1 + 1.0, 1.2, 2.3, s, 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True)

# ------------------------------------------------------------------ the baroque frontispiece: the gate between paired columns, the balcony door, the crest
FY = YF - 0.8
K.box('trim', -5.0, FY, 5.0, YF + 0.3, -0.3, EAVE + 0.4)
K.opening('shade', 0.0, FY, 0.0, 3.8, 6.0, 0.0, -1.0, 'round', 0.3)          # the gate, its doors set back in the arch
K.opening('door', 0.0, FY, 0.0, 3.2, 5.5, 0.0, -1.0, 'round', 0.38)
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.1, 0.4, Kit.arch_band(4.6, 6.4, 3.8, 6.0, 'round'))
for s in (-1, 1):
    K.box('trim', s * 3.3 - 1.0, FY - 0.9, s * 3.3 + 1.0, FY + 0.1, -0.3, 1.4)  # the pedestals
    for u in (-0.5, 0.5):
        column(s * 3.3 + u, FY - 0.45, 1.4, 6.6, 0.32)
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.1, 1.2, [(-4.9, 6.6), (4.9, 6.6), (4.9, 7.0), (-4.9, 7.0)])
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.1, 1.4, [(-5.1, 7.0), (5.1, 7.0), (5.1, 7.4), (-5.1, 7.4)])
K.opening('trim', 0.0, FY, 7.8, 2.5, 3.4, 0.0, -1.0, 'rect', 0.4)            # the balcony door above, its iron balcony
K.opening('door', 0.0, FY, 8.0, 1.8, 3.0, 0.0, -1.0, 'rect', 0.5)
K.relief('iron', 0.0, FY, 0.0, -1.0, 0.25, 0.85, [(-1.5, 7.4), (1.5, 7.4), (1.5, 7.5), (-1.5, 7.5)])
K.relief('iron', 0.0, FY, 0.0, -1.0, 0.75, 0.85, [(-1.5, 7.5), (1.5, 7.5), (1.5, 8.5), (-1.5, 8.5)])
for s in (-1, 1):
    column(s * 2.4, FY - 0.3, 7.4, 11.2, 0.26)
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.1, 0.9, [(-3.2, 11.2), (3.2, 11.2), (3.2, 11.7), (-3.2, 11.7)])
crest = [(-4.0, 11.7), (4.0, 11.7), (4.0, 12.4)] + [(4.0 * math.cos(a), 12.4 + 2.4 * math.sin(a)) for a in [math.pi * k / 14 for k in range(1, 14)]] + [(-4.0, 12.4)]
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.1, 0.5, crest)                       # the curved crest over it all
K.relief('stone', 0.0, FY, 0.0, -1.0, -0.1, 0.7, [(1.1 * math.cos(a), 13.2 + 0.85 * math.sin(a)) for a in [2 * math.pi * k / 20 for k in range(20)]])   # its cartouche
for x, z in ((-4.6, 11.7), (4.6, 11.7), (0.0, 14.8)):                     # its finials
    lathe(f'finial{x:+.1f}', M['ptTrim'], [(0.25 * S, 0.0), (0.25 * S, 0.3 * S), (0.4 * S, 0.55 * S), (0.3 * S, 0.85 * S), (0.0, 1.0 * S)], PL.p(x, FY - 0.25, z), segs=12, smooth=True)

# ------------------------------------------------------------------ the courtyard: two storeys of round arcades, the gallery's floor, the doors, the fountain
gal = [(-XG, YGF), (XG, YGF), (XG, YGB), (-XG, YGB)]
sides = [(gal[0], gal[1], 6), (gal[1], gal[2], 3), (gal[2], gal[3], 6), (gal[3], gal[0], 3)]
K.band('stone', gal, G1 - 0.25, G1 + 0.05, 3.6)
K.band('trim', gal, G1 - 0.3, G1 + 0.12, -0.45)
arcade(sides, -0.3, 3.2, G1 - 0.28, 0.95, 0.8)
arcade(sides, G1 - 0.1, 8.4, EAVE, 0.7, 0.6, parapet=1.05)
for (x0, y0), (x1, y1), n in sides:
    length = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / length, (y1 - y0) / length
    for k in range(n):
        t = length * (k + 0.5) / n
        x, y = x0 + tx * t + ty * 3.5, y0 + ty * t - tx * 3.5
        K.opening('door', x, y, 0.0, 1.4, 2.8, -ty, tx, 'round', 0.3)
        K.opening('door', x, y, G1 + 0.05, 1.2, 2.4, -ty, tx, 'rect', 0.3)
CY = (YGF + YGB) / 2
lathe('fountain', M['ptTrim'], [(2.0 * S, 0.0), (2.0 * S, 0.7 * S), (1.75 * S, 0.7 * S), (1.75 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(0.0, CY, -0.1), segs=8)
cylinder('fountainWater', M['water'], 1.73 * S, 0.2 * S, PL.p(0.0, CY, 0.4), segs=8)
lathe('fountainColumn', M['ptTrim'], [(0.3 * S, 0.0), (0.3 * S, 1.3 * S), (0.8 * S, 1.4 * S), (0.8 * S, 1.6 * S), (0.2 * S, 1.65 * S), (0.0, 2.2 * S)],
      PL.p(0.0, CY, 0.35), segs=12)

# ------------------------------------------------------------------ the mint's roof round the courtyard, stepped in courses
RX, RF, RB = (XO + XG) / 2, (YF + YGF) / 2, (YB + YGB) / 2
ridge = [(-RX, RF), (RX, RF), (RX, RB), (-RX, RB)]
up = course_rings([(-XO - 0.6, YF - 0.6), (XO + 0.6, YF - 0.6), (XO + 0.6, YB + 0.6), (-XO - 0.6, YB + 0.6)], ridge, EAVE + 0.03, RISE)
down = course_rings([(-XG + 0.6, YGF + 0.6), (XG - 0.6, YGF + 0.6), (XG - 0.6, YGB - 0.6), (-XG + 0.6, YGB - 0.6)], ridge, EAVE + 0.03, RISE)
skin('roof', up + down[-2::-1], True)

# ------------------------------------------------------------------ the colonial houses along the side streets
for (x0, y0, x1, y1), plaster, east_side in HOUSES:
    casa(x0, y0, x1, y1, plaster, east_side)

# ------------------------------------------------------------------ the square before the mint: its fountain, benches, trees in two rows, visitors
SY = -27.0
lathe('squareFountain', M['ptCorner'], [(2.2 * S, 0.0), (2.2 * S, 0.7 * S), (1.9 * S, 0.7 * S), (1.9 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(0.0, SY, -0.1), segs=8)
cylinder('squareWater', M['water'], 1.88 * S, 0.2 * S, PL.p(0.0, SY, 0.4), segs=8)
lathe('squareColumn', M['ptCorner'], [(0.3 * S, 0.0), (0.3 * S, 1.4 * S), (0.9 * S, 1.5 * S), (0.9 * S, 1.7 * S), (0.25 * S, 1.75 * S), (0.0, 2.5 * S)],
      PL.p(0.0, SY, 0.35), segs=12)
for x, y, ux, uy in ((-6.5, SY, 0.0, 1.0), (6.5, SY, 0.0, 1.0), (-3.0, SY - 4.5, 1.0, 0.0), (3.0, SY - 4.5, 1.0, 0.0)):
    hx, hy = 0.3 + 0.7 * ux, 0.3 + 0.7 * uy
    K.box('wood', x - hx, y - hy, x + hx, y + hy, 0.42, 0.52)
    for t in (-0.75, 0.75):
        K.box('corner', x + ux * t - 0.22, y + uy * t - 0.22, x + ux * t + 0.22, y + uy * t + 0.22, 0.0, 0.43)
for k, (x, y) in enumerate(((-12.0, -22.5), (12.0, -22.5), (-12.0, -30.5), (12.0, -30.5))):
    c = PL.p(x, y, 0.0)
    tree(f'tree{k}', c.x, c.y, h=5.5 * S, r=2.3 * S, mat='ptLeaf', z=c.z)
for x, y in ((-5.0, -20.0), (5.0, -20.0)):
    K.lamp(x, y, 4.0, role='iron')
spots = [(x, y) for x, y in [(rng.uniform(-14.0, 14.0), rng.uniform(-33.0, -17.0)) for _ in range(20)] if math.hypot(x, y - SY) > 3.0][:11]
spots += [(rng.uniform(22.8, 24.2), rng.uniform(-16.0, 14.0)) for _ in range(2)] + [(rng.uniform(-24.2, -22.8), rng.uniform(-16.0, 14.0)) for _ in range(2)]
K.people(spots, PL.people_scale(), seed=1575)
K.build({'stone': M['ptStone'], 'trim': M['ptTrim'], 'roof': M['ptRoof'], 'wood': M['ptWood'], 'door': M['ptDoor'], 'glass': M['ptGlass'],
         'shade': M['ptShade'], 'iron': M['ptIron'], 'corner': M['ptCorner'], 'white': M['ptWhite'], 'ochre': M['ptOchre'], 'blue': M['ptBlue'],
         'green': M['ptGreen'], 'lampGlass': M['ptWhite']})

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('potosi')
