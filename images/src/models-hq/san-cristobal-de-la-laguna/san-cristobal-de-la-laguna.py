# San Cristóbal de La Laguna in the high-quality look (hq.py, parts.py), laid out in metres: the
# church of the Concepción on its square, with a few of the old town's Canarian houses round it.
# The church: its three naves under their own stepped tiled roofs, the white front rising in three
# gables edged in dark volcanic stone, the main portal between its columns under a pediment, the
# side portals, the oculus, the round-arched windows down the side and the clerestory over the
# aisle's roof; at its front corner the tall tower of dark volcanic stone in its stages, small
# windows, the bell stage with its arches, the cornice, the balustrade with pinnacles at its corners
# and the little dome in the middle. The houses: two storeys of white, ochre, cream, pale green and
# blue plaster with dark stone corners, green-shuttered windows, the famous wooden balconies on
# corbels under their own little roofs, stepped tiled hip roofs. The square's basalt setts, a band
# of pale paving round the church, laurels, lamps, gardens at the back, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P san-cristobal-de-la-laguna.py -- san-cristobal-de-la-laguna-1024.png 1024 san-cristobal-de-la-laguna.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1697)
PL = Plan(0.038, origin=(0.0, 0.0))
S = PL.S
CX, NX, Y0, Y1 = 4.0, 10.0, -12.0, 22.0              # the nave's half width, the aisles' outer walls, the front, the back
HC, HS = 12.0, 8.5                                    # the nave's and the aisles' walls
TX0, TX1, TY0, TY1 = -16.5, -9.7, -14.0, -7.5         # the tower
HH = 7.8                                              # the houses' eaves

M['lgWhite'] = cavity(material('lgWhite', '#f3efe6', 0.8, vary='#ebe6db', vary_scale=10, bump=0.06, bump_scale=200), 0.03, 0.5)
M['lgCant'] = cavity(ashlar('lgCant', '#6a645d', '#d6d3ce', '#655f58', 2.0, 0.8, S), 0.03, 0.5)   # big blocks, the joints barely darker
M['lgCantTrim'] = cavity(material('lgCantTrim', '#6e6861', 0.75, vary='#645e58', vary_scale=20, bump=0.1, bump_scale=200), 0.02, 0.5)
M['lgPale'] = cavity(material('lgPale', '#aaa398', 0.75, vary='#a0998e', vary_scale=20, bump=0.08, bump_scale=200), 0.02, 0.5)
M['lgRoof'] = cavity(material('lgRoof', '#b5683f', 0.7, vary='#a9603c', vary_scale=9, bump=0.15, bump_scale=160), 0.02, 0.6)
M['lgWood'] = cavity(material('lgWood', '#5a3a24', 0.7, vary='#4e321f', vary_scale=40), 0.02, 0.5)
M['lgShutter'] = cavity(material('lgShutter', '#4d6a4a', 0.6, vary='#466344', vary_scale=30), 0.02, 0.5)
M['lgDoor'] = cavity(material('lgDoor', '#5b3d27', 0.65, vary='#4e3421', vary_scale=30), 0.02, 0.5)
M['lgGlass'] = material('lgGlass', '#3d4b56', 0.25, vary='#4a5966', vary_scale=4)
M['lgShade'] = material('lgShade', '#3a3530', 0.85)
M['lgIron'] = material('lgIron', '#2f3337', 0.45, metallic=0.6)
M['lgLamp'] = material('lgLamp', '#f1e7c9', 0.4)
for name, colour, vary in (('lgOchre', '#e2b86c', '#d9ae63'), ('lgCream', '#efe2c4', '#e7d9b9'), ('lgGreen', '#c4d2a8', '#bac99e'), ('lgBlue', '#bccbd1', '#b2c1c8'),
                           ('lgHouse', '#f2ede2', '#e9e3d7')):
    M[name] = cavity(material(name, colour, 0.8, vary=vary, vary_scale=10, bump=0.06, bump_scale=200), 0.02, 0.55)
M['lgSett'] = ashlar('lgSett', '#6f6c68', '#5c5955', '#686561', 0.45, 0.45, S)
M['lgFlag'] = ashlar('lgFlag', '#cbc3b1', '#e2ded6', '#c3baa8', 1.2, 1.2, S)              # the square's pale flags
M['lgGrass'] = material('lgGrass', '#6d9a47', 0.9, vary='#7aa852', vary_scale=12, bump=0.3, bump_scale=200)
M['lgEdge'] = material('lgEdge', '#696663', 0.9, vary='#605d5a', vary_scale=40, bump=0.2, bump_scale=300)
M['lgEdgeLight'] = material('lgEdgeLight', '#bdb5a4', 0.9, vary='#b3ab9a', vary_scale=40, bump=0.2, bump_scale=300)
M['lgLaurel'] = material('lgLaurel', '#4f7d36', 0.8, vary='#5c8a3f', vary_scale=30, bump=0.4, bump_scale=200)

# the houses: (x0, y0, x1, y1), plaster, a second balcony on the west side
HOUSES = [((17.0, -24.0, 26.0, -16.0), 'ochre', True), ((17.0, -8.0, 27.0, 1.0), 'blue', True), ((15.0, 8.0, 24.0, 17.0), 'cream', True),
          ((-27.0, -24.0, -19.0, -17.0), 'cream', False), ((-28.0, -5.0, -19.0, 4.0), 'green', False), ((-26.0, 9.0, -16.0, 18.0), 'house', False)]


# ------------------------------------------------------------------ the ground: the square's setts, pale paving round the church, gardens at the back
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > 25.0 or X < -30.0 and Y > 1.0 or X > 29.5 and Y > 4.5:
        return 2
    if Y < Y0 - 2.5:
        return 0
    return 1


land = ground_tile(lambda x, y: 0.0, [M['lgFlag'], M['lgSett'], M['lgGrass'], M['lgEdgeLight'], M['lgEdge']], pick, rings=320, segs=960,
                   side=lambda z, x, y: (3, 4, 2)[pick(z, 1.0, x, y)])   # the paving's edge in its own plain colour, not a wall of setts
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


def stepped_hip(x0, y0, x1, y1, z, rise, over):
    """A hipped roof of tiles stepped in courses, its eaves `over` beyond the walls."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy, r = (xa + xb) / 2, (ya + yb) / 2, abs((xb - xa) - (yb - ya)) / 2
    if xb - xa >= yb - ya:
        top = [(cx - r, cy - 0.02), (cx + r, cy - 0.02), (cx + r, cy + 0.02), (cx - r, cy + 0.02)]
    else:
        top = [(cx - 0.02, cy - r), (cx + 0.02, cy - r), (cx + 0.02, cy + r), (cx - 0.02, cy + r)]
    bm = K.bm('roof')
    vs = [[bm.verts.new(PL.p(*p)) for p in ring] for ring in course_rings([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], top, z, rise)]
    for a, b in zip(vs, vs[1:]):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])


def gable(xa, xb, z, rise, over=0.6):
    """A nave's gable roof of stepped tiles, its ridge along the church, from just behind the front's
    gable wall to past the back."""
    courses = round(math.hypot((xb - xa) / 2 + over, rise + over * 0.8) / 0.55)
    K.prism_y('roof', Y0 + 0.2, Y1 + 0.6, coursed_profile(xa - over, xb + over, z - over * 0.8, (xa + xb) / 2, z + rise, courses, lip=0.14))


def front_gable(xa, xb, z, rise):
    """A gable of the white front, standing a little above its roof, edged in dark stone."""
    xm, hw = (xa + xb) / 2, (xb - xa) / 2
    K.prism_y('white', Y0 - 0.05, Y0 + 0.5, [(xa - 0.4, z - 0.4), (xb + 0.4, z - 0.4), (xm, z + rise + 0.5)])
    K.relief('cant_trim', xm, Y0 - 0.05, 0.0, -1.0, -0.05, 0.18, [(-hw - 0.6, z - 0.55), (-hw - 0.6, z - 0.2), (0.0, z + rise + 0.8), (hw + 0.6, z - 0.2),
                                                                (hw + 0.6, z - 0.55), (0.0, z + rise + 0.45)])


def slab(role, cx, cy, nx, ny, u0, u1, d0, d1, z0, z1):
    """A box on a wall facing (nx, ny), along x or y: u0..u1 along the wall, d0..d1 out from it."""
    xs = [cx - ny * u + nx * d for u in (u0, u1) for d in (d0, d1)]
    ys = [cy + nx * u + ny * d for u in (u0, u1) for d in (d0, d1)]
    K.box(role, min(xs), min(ys), max(xs), max(ys), z0, z1)


def balcony(cx, cy, nx, ny, half, z):
    """A Canarian balcony of dark wood on a wall facing (nx, ny): its floor on carved corbels, closed
    panels at its foot, turned balusters, the rail, the posts and its own little tiled roof; the
    shuttered doors behind it."""
    slab('wood', cx, cy, nx, ny, -half, half, -0.2, 1.05, z - 0.15, z + 0.05)
    n = max(2, int(2 * half / 1.2))
    for k in range(n + 1):
        u = -half + 0.25 + (2 * half - 0.5) * k / n
        K.side_prism('wood', cx - ny * u, cy + nx * u, nx, ny, 0.2, [(0.0, z - 0.9), (1.0, z - 0.17), (0.0, z - 0.17)])
    slab('wood', cx, cy, nx, ny, -half, half, 0.92, 1.0, z + 0.03, z + 0.45)
    slab('wood', cx, cy, nx, ny, -half, half, 0.88, 1.06, z + 0.95, z + 1.05)
    for s in (-1, 1):
        slab('wood', cx, cy, nx, ny, min(s * half, s * (half - 0.08)), max(s * half, s * (half - 0.08)), 0.0, 0.92, z + 0.03, z + 0.45)
        slab('wood', cx, cy, nx, ny, min(s * half, s * (half - 0.08)), max(s * half, s * (half - 0.08)), 0.0, 0.88, z + 0.95, z + 1.05)
    nb = int((2 * half - 0.3) / 0.22)
    for k in range(nb + 1):
        u = -half + 0.15 + (2 * half - 0.3) * k / nb
        slab('wood', cx, cy, nx, ny, u - 0.03, u + 0.03, 0.93, 0.98, z + 0.43, z + 0.97)
    for u in (-half + 0.07, 0.0, half - 0.07):
        slab('wood', cx, cy, nx, ny, u - 0.07, u + 0.07, 0.9, 1.04, z, z + 2.7)
    K.side_prism('roof', cx, cy, nx, ny, 2 * half + 0.5, [(-0.1, z + 2.95), (1.3, z + 2.45), (1.3, z + 2.6), (-0.1, z + 3.1)])
    for u in (-half * 0.55, half * 0.55):
        K.opening('shutter', cx - ny * u, cy + nx * u, z + 0.05, 1.1, 2.3, nx, ny, 'rect', 0.2)


def casita(x0, y0, x1, y1, plaster, west):
    """A low house of one storey: its plaster with dark stone corners, plinth and eaves cornice, the
    door and green-shuttered windows on its front and on its show side, its stepped tiled hip roof."""
    h = 4.4
    K.box(plaster, x0, y0, x1, y1, -0.3, h)
    rim = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('cant_trim', rim, -0.3, 0.5, 0.08)
    K.band('white', rim, h - 0.35, h, 0.18)
    for x, y in rim:
        K.box('cant_trim', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 0.0, h - 0.3)
    K.opening('cant_trim', x0 + 1.6, y0, 0.0, 1.8, 2.9, 0.0, -1.0, 'rect', 0.3)
    K.opening('door', x0 + 1.6, y0, 0.0, 1.3, 2.6, 0.0, -1.0, 'rect', 0.38)
    K.window(x1 - 1.5, y0, 1.1, 1.0, 1.6, 0.0, -1.0, shape='rect', frame='cant_trim', glass='shutter', sill=True, bars=True)
    xs = x0 if west else x1
    for y in (y0 + 2.0, y1 - 2.0):
        K.window(xs, y, 1.1, 1.0, 1.6, -1.0 if west else 1.0, 0.0, shape='rect', frame='cant_trim', glass='shutter', sill=True, bars=True)
    stepped_hip(x0, y0, x1, y1, h + 0.02, 1.7, 0.45)


def garden_wall(points, h=2.0):
    """A white garden wall along a line of points, run out to the rim, with its dark stone coping."""
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L * 0.25, -(bx - ax) / L * 0.25
        quad = [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)]
        K.solid('white', clipped(quad), -0.3, h)
        cap = [(ax - nx * 1.4, ay - ny * 1.4), (bx - nx * 1.4, by - ny * 1.4), (bx + nx * 1.4, by + ny * 1.4), (ax + nx * 1.4, ay + ny * 1.4)]
        K.solid('cant_trim', clipped(cap), h, h + 0.18)


def clipped(poly):
    """A plan outline cut to the base's circle, so a wall runs out to the rim and no further."""
    cut = clip_to_plinth([((x - PL.ox) * S, (y - PL.oy) * S) for x, y in poly], margin=0.008)
    return [(x / S + PL.ox, y / S + PL.oy) for x, y in cut]


def casa(x0, y0, x1, y1, plaster, west):
    """A La Laguna house in two storeys: its plaster with dark stone corners, plinth and white eaves
    cornice, the door and green-shuttered windows below, a balcony on its front (and with `west` on
    its west side too), windows on its other show side, its stepped tiled hip roof."""
    K.box(plaster, x0, y0, x1, y1, -0.3, HH)
    rim = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('cant_trim', rim, -0.3, 0.5, 0.08)
    K.band('white', rim, HH - 0.35, HH, 0.18)
    for x, y in rim:
        K.box('cant_trim', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 0.0, HH - 0.3)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    K.opening('cant_trim', x0 + 2.0, y0, 0.0, 2.0, 3.0, 0.0, -1.0, 'rect', 0.3)        # the front door in its stone frame
    K.opening('door', x0 + 2.0, y0, 0.0, 1.5, 2.7, 0.0, -1.0, 'rect', 0.38)
    for x in (xm + 0.8, x1 - 1.6):
        K.window(x, y0, 1.2, 1.0, 1.6, 0.0, -1.0, shape='rect', frame='cant_trim', glass='shutter', sill=True, bars=True)
    balcony(xm, y0, 0.0, -1.0, (x1 - x0) / 2 - 1.3, 4.3)
    if west:
        balcony(x0, ym, -1.0, 0.0, (y1 - y0) / 2 - 1.3, 4.3)
        for y in (y0 + 1.6, y1 - 1.6):
            K.window(x0, y, 1.2, 1.0, 1.6, -1.0, 0.0, shape='rect', frame='cant_trim', glass='shutter', sill=True, bars=True)
    else:
        for y in (y0 + 2.0, ym, y1 - 2.0):
            K.window(x0, y, 1.2, 1.0, 1.6, -1.0, 0.0, shape='rect', frame='cant_trim', glass='shutter', sill=True, bars=True)
            K.window(x0, y, 4.6, 1.0, 1.7, -1.0, 0.0, shape='rect', frame='cant_trim', glass='shutter', sill=True, bars=True)
    stepped_hip(x0, y0, x1, y1, HH + 0.02, 2.0, 0.5)


# ------------------------------------------------------------------ the church's naves, their stepped roofs and the white front's three gables
K.box('white', -CX, Y0, CX, Y1, -0.3, HC)
for s in (-1, 1):
    xa, xb = sorted((s * CX, s * NX))
    K.box('white', xa, Y0, xb, Y1, -0.3, HS)
    gable(xa, xb, HS, 2.4)
    front_gable(xa, xb, HS, 2.4)
    K.box('cant_trim', min(s * NX, s * (NX + 0.25)), Y0, max(s * NX, s * (NX + 0.25)), Y1, HS - 0.4, HS)          # the aisles' cornices
    K.box('cant_trim', min(s * CX, s * (CX + 0.25)), Y0 + 0.5, max(s * CX, s * (CX + 0.25)), Y1, HC - 0.4, HC)      # the nave's, over the aisles' roofs
gable(-CX, CX, HC, 3.6)
front_gable(-CX, CX, HC, 3.6)
for x in (-NX, -CX, CX, NX):                                               # dark stone pilasters up the front's corners
    K.box('cant_trim', x - 0.45, Y0 - 0.45, x + 0.45, Y0 + 0.3, -0.3, (HC if abs(x) < NX else HS) - 0.3)
K.band('cant_trim', [(-NX, Y0), (NX, Y0), (NX, Y1), (-NX, Y1)], -0.3, 0.6, 0.12)  # the plinth

# ------------------------------------------------------------------ the front's portals, the oculus; the side's windows and portal, the clerestory
K.opening('cant_trim', 0.0, Y0, 0.0, 4.4, 6.4, 0.0, -1.0, 'round', 0.5)
K.opening('door', 0.0, Y0, 0.0, 3.0, 5.4, 0.0, -1.0, 'round', 0.62)
K.pilasters(-3.0, Y0, 3.0, Y0, 1, 0.0, 6.4, w=0.8, out=0.6, role='cant_trim')
K.relief('cant_trim', 0.0, Y0, 0.0, -1.0, -0.1, 0.7, [(-3.7, 6.4), (3.7, 6.4), (3.7, 7.0), (-3.7, 7.0)])
K.pediment(-3.2, Y0, 3.2, Y0, 7.0, 1.0, out=0.6, role='cant_trim', fill='white')
K.rose(0.0, Y0 - 0.1, 10.6, 1.0, 0.0, -1.0, M['lgCantTrim'], M['lgGlass'], spokes=8, name='oculus')
for s in (-1, 1):
    K.opening('cant_trim', s * 7.0, Y0, 0.0, 2.6, 4.4, 0.0, -1.0, 'round', 0.4)
    K.opening('door', s * 7.0, Y0, 0.0, 1.8, 3.7, 0.0, -1.0, 'round', 0.5)
    K.window(s * 7.0, Y0, 5.4, 0.9, 1.5, 0.0, -1.0, shape='round', frame='cant_trim', glass='glass', sill=True, bars=False)
for y in (-4.0, 1.0, 12.0, 17.0):
    K.window(-NX, y, 3.2, 1.2, 2.8, -1.0, 0.0, shape='round', frame='cant_trim', glass='glass', sill=True, bars=False)
K.opening('cant_trim', -NX, 6.5, 0.0, 2.6, 4.2, -1.0, 0.0, 'round', 0.4)       # the side portal
K.opening('door', -NX, 6.5, 0.0, 1.8, 3.5, -1.0, 0.0, 'round', 0.5)
for y in (-6.0, 0.0, 6.0, 12.0, 18.0):
    K.window(-CX, y, 9.6, 0.8, 1.3, -1.0, 0.0, shape='round', frame='cant_trim', glass='glass', sill=False, bars=False)

# ------------------------------------------------------------------ the tower of dark volcanic stone: its stages, windows, bell stage, balustrade, pinnacles, dome
TXM, TYM = (TX0 + TX1) / 2, (TY0 + TY1) / 2
tower = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('cant', TX0, TY0, TX1, TY1, -0.3, 21.0)
K.band('cant_trim', tower, -0.3, 1.0, 0.25)
for z in (7.0, 14.0):
    K.band('pale', tower, z - 0.2, z + 0.2, 0.25)
K.band('pale', tower, 20.6, 21.3, 0.4)
for z in (3.0, 9.5, 16.0):                                                 # its small windows, on the front and the west
    K.window(TXM, TY0, z, 0.6, 1.4, 0.0, -1.0, shape='round', frame='pale', glass='shade', sill=True, bars=False)
    K.window(TX0, TYM, z, 0.6, 1.4, -1.0, 0.0, shape='round', frame='pale', glass='shade', sill=True, bars=False)
K.opening('pale', TXM, TY0, 0.0, 2.0, 3.2, 0.0, -1.0, 'round', 0.62)       # its door onto the square, standing proud of the plinth
K.opening('door', TXM, TY0, 0.0, 1.4, 2.7, 0.0, -1.0, 'round', 0.72)
B0, B1 = 21.3, 27.0                                                        # the bell stage
bell = [(TX0 + 0.3, TY0 + 0.3), (TX1 - 0.3, TY0 + 0.3), (TX1 - 0.3, TY1 - 0.3), (TX0 + 0.3, TY1 - 0.3)]
K.box('cant', TX0 + 0.3, TY0 + 0.3, TX1 - 0.3, TY1 - 0.3, 20.9, B1)
for x, y in bell:
    K.box('pale', x - 0.35, y - 0.35, x + 0.35, y + 0.35, B0, B1 - 0.3)
for (x, y, nx, ny) in ((TXM, TY0 + 0.3, 0.0, -1.0), (TX0 + 0.3, TYM, -1.0, 0.0), (TX1 - 0.3, TYM, 1.0, 0.0), (TXM, TY1 - 0.3, 0.0, 1.0)):
    for u in (-1.3, 1.3):
        K.opening('pale', x - ny * u, y + nx * u, B0 + 0.6, 1.9, 3.7, nx, ny, 'round', 0.3)
        K.opening('shade', x - ny * u, y + nx * u, B0 + 0.75, 1.4, 3.3, nx, ny, 'round', 0.36)
K.band('pale', bell, B1 - 0.4, B1 + 0.2, 0.5)
ring = offset_outline(bell, 0.3)
for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):                  # the balustrade
    n = max(2, int(math.hypot(bx - ax, by - ay) / 0.4))
    for k in range(1, n):
        x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
        K.box('pale', x - 0.1, y - 0.1, x + 0.1, y + 0.1, B1 + 0.15, B1 + 1.0)
K.band('pale', offset_outline(bell, 0.15), B1 + 1.0, B1 + 1.2, 0.3)                # the balustrade's rail
for x, y in ring:                                                          # the corner pinnacles
    K.box('pale', x - 0.4, y - 0.4, x + 0.4, y + 0.4, B1 + 0.15, B1 + 1.5)
    K.hip('pale', x - 0.3, y - 0.3, x + 0.3, y + 0.3, B1 + 1.48, 1.3, over=0.0)
    lathe(f'pinBall{x:+.1f}{y:+.1f}', M['lgPale'], [(0.0, -0.25 * S), (0.22 * S, -0.12 * S), (0.25 * S, 0.0), (0.22 * S, 0.12 * S), (0.0, 0.25 * S)],
          PL.p(x, y, B1 + 3.0), segs=12, smooth=True)
lathe('towerDome', M['lgCantTrim'], [(1.9 * S, 0.0), (1.9 * S, 0.7 * S)] + [(1.9 * math.cos(a) * S, (0.7 + 1.7 * math.sin(a)) * S) for a in [math.pi / 2 * k / 8 for k in range(1, 9)]],
      PL.p(TXM, TYM, B1 - 0.05), segs=24, smooth=True)
cylinder('towerFinial', M['lgIron'], 0.07 * S, 1.6 * S, PL.p(TXM, TYM, B1 + 2.3), segs=6)
bar('towerCross', M['lgIron'], PL.p(TXM - 0.45, TYM, B1 + 3.4), PL.p(TXM + 0.45, TYM, B1 + 3.4), 0.1 * S)

# ------------------------------------------------------------------ the Canarian houses round the square
for (x0, y0, x1, y1), plaster, west in HOUSES:
    casa(x0, y0, x1, y1, plaster, west)
casita(-35.0, -9.0, -30.0, -1.0, 'blue', True)                             # low houses and walled gardens at the edges of the old town
casita(31.0, -5.0, 36.0, 3.0, 'house', False)
garden_wall([(-45.0, 1.0), (-30.0, 1.0), (-30.0, 13.5)])
garden_wall([(29.5, 17.5), (29.5, 4.5), (45.0, 4.5)])
for k, (x, y) in enumerate(((-33.5, 6.5), (-32.0, 12.5), (33.0, 9.0), (31.8, 14.5))):
    c = PL.p(x, y, 0.0)
    tree(f'orchard{k}', c.x, c.y, h=5.5 * S, r=2.3 * S, mat='lgLaurel', z=c.z)

# ------------------------------------------------------------------ the square: its fountain, two rows of Canary palms, benches, lamps, visitors
FY = -26.0
lathe('fountain', M['lgCantTrim'], [(2.3 * S, 0.0), (2.3 * S, 0.7 * S), (2.0 * S, 0.7 * S), (2.0 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(0.0, FY, -0.1), segs=8)
cylinder('fountainWater', M['water'], 1.98 * S, 0.2 * S, PL.p(0.0, FY, 0.4), segs=8)
lathe('fountainColumn', M['lgCantTrim'], [(0.3 * S, 0.0), (0.3 * S, 1.4 * S), (0.9 * S, 1.5 * S), (0.9 * S, 1.7 * S), (0.25 * S, 1.75 * S), (0.25 * S, 2.3 * S),
                                          (0.4 * S, 2.4 * S), (0.0, 2.6 * S)], PL.p(0.0, FY, 0.35), segs=12)
for k, (x, y) in enumerate(((-13.0, -25.0), (13.0, -25.0), (-13.0, -33.0), (13.0, -33.0))):
    K.palm(x, y, 6.5, name=f'canaryPalm{k}')
K.box('cant_trim', -1.2, -35.2, 1.2, -32.8, -0.3, 0.35)                     # the stone cross on its stepped base at the square's foot
K.box('cant_trim', -0.8, -34.8, 0.8, -33.2, 0.3, 0.7)
K.box('cant_trim', -0.17, -34.17, 0.17, -33.83, 0.65, 3.9)
K.box('cant_trim', -0.75, -34.15, 0.75, -33.85, 2.85, 3.15)
for x, y, ux, uy in ((-8.0, FY, 0.0, 1.0), (8.0, FY, 0.0, 1.0), (-3.5, FY - 5.0, 1.0, 0.0), (3.5, FY - 5.0, 1.0, 0.0)):   # the benches round the fountain
    hx, hy = 0.3 + 0.7 * ux, 0.3 + 0.7 * uy                              # 2 m long along (ux, uy), 0.6 m deep
    K.box('wood', x - hx, y - hy, x + hx, y + hy, 0.42, 0.52)
    for t in (-0.75, 0.75):                                                # on two stone supports
        K.box('cant_trim', x + ux * t - 0.22, y + uy * t - 0.22, x + ux * t + 0.22, y + uy * t + 0.22, 0.0, 0.43)
for x, y in ((-6.0, -22.0), (6.0, -22.0), (-6.0, -32.0), (6.0, -32.0)):
    K.lamp(x, y, 4.0, role='iron')
spots = [(x, y) for x, y in [(rng.uniform(-13.0, 13.0), rng.uniform(-33.0, -16.0)) for _ in range(20)] if math.hypot(x, y - FY) > 3.0][:12]
spots += [(rng.uniform(12.5, 15.0), rng.uniform(-20.0, 14.0)) for _ in range(3)]
K.people(spots, PL.people_scale(), seed=1515)
K.build({'white': M['lgWhite'], 'cant': M['lgCant'], 'cant_trim': M['lgCantTrim'], 'pale': M['lgPale'], 'roof': M['lgRoof'], 'wood': M['lgWood'],
         'shutter': M['lgShutter'], 'door': M['lgDoor'], 'glass': M['lgGlass'], 'shade': M['lgShade'], 'iron': M['lgIron'], 'lampGlass': M['lgLamp'],
         'ochre': M['lgOchre'], 'cream': M['lgCream'], 'green': M['lgGreen'], 'blue': M['lgBlue'], 'house': M['lgHouse'], 'palm': M['lgLaurel']})

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('san-cristobal-de-la-laguna')
