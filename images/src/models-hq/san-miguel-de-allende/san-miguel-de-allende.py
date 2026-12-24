# San Miguel de Allende in the high-quality look (hq.py, parts.py), laid out in metres, drawn smaller and
# closer together than it is. The Parroquia de San Miguel Arcángel in its warm sandy-rose stone: the
# neo-Gothic front, its pointed portal in three orders under a gable with crockets, the rose window,
# the buttresses and parapet bristling with pinnacles; the two corner towers with their belfry
# lancets, gablets, pinnacles and pointed spirelets; the tall central tower rising in stages, each
# with its pointed belfry openings under gablets and pinnacles at the corners, the octagonal lantern
# and the spire with its crockets and finial. Behind, the nave and transepts with their buttresses
# and lancets, and the tiled dome on its drum with its ribs and lantern. In front the Jardín: its
# paving and planted beds, the clipped laurels, the iron kiosk on its stone base, benches and lamps;
# the atrium before the church with its iron railing and steps; two jacarandas;
# round it colonial houses in ochre and yellow with stone trims, arcades, iron balconies and flat
# roofs behind parapets; the cobbled streets; people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P san-miguel-de-allende.py -- san-miguel-de-allende-1024.png 1024 san-miguel-de-allende.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(0.0, 2.5))
S = PL.S
M['smStone'] = cavity(ashlar('smStone', '#d9b690', '#efe8dc', '#d4b08a', 3.2, 1.3, S), 0.03, 0.5)
M['smTrim'] = cavity(material('smTrim', '#ead3b6', 0.7, vary='#e1c8a9', vary_scale=14, bump=0.1, bump_scale=200), 0.03, 0.5)
M['smDome'] = chequer('smDome', '#efe1bf', '#e0bf62', scale=1.0 / (0.7 * S), rough=0.3)
M['smCantera'] = cavity(material('smCantera', '#e4d3b4', 0.75, vary='#d9c7a6', vary_scale=14, bump=0.1, bump_scale=200), 0.02, 0.4)
M['smYellow'] = cavity(material('smYellow', '#e8c457', 0.8, vary='#dfba4f', vary_scale=12, bump=0.05, bump_scale=200), 0.02, 0.4)
M['smOchre'] = cavity(material('smOchre', '#d4993f', 0.8, vary='#cb913a', vary_scale=12, bump=0.05, bump_scale=200), 0.02, 0.4)
M['smSaffron'] = cavity(material('smSaffron', '#dfae4f', 0.8, vary='#d6a548', vary_scale=12, bump=0.05, bump_scale=200), 0.02, 0.4)
M['smCream'] = cavity(material('smCream', '#ecdcb8', 0.8, vary='#e3d2ad', vary_scale=12, bump=0.05, bump_scale=200), 0.02, 0.4)
M['smLamp'] = material('smLamp', '#f3e3b0', 0.4)
M['smFlat'] = material('smFlat', '#b9ad9a', 0.9)
M['smCobble'] = material('smCobble', '#a39888', 0.9, vary='#8f8576', vary_scale=60, bump=0.6, bump_scale=500)
M['smPave'] = material('smPave', '#dbcdb5', 0.85, vary='#d1c2a8', vary_scale=30, bump=0.2, bump_scale=300)
M['smLawn'] = material('smLawn', '#6f9a47', 0.9, vary='#7fa652', vary_scale=8, bump=0.4, bump_scale=300)
M['smLaurel'] = material('smLaurel', '#3d6a34', 0.85, vary='#4b7b3f', vary_scale=14, bump=0.4, bump_scale=150)
Z0 = 0.05
FY = 2.0                                             # the Parroquia's front
J = (-12.0, -24.0, 12.0, -3.5)                         # the Jardín
KC = (0.0, -13.75)                                    # its kiosk


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if J[0] < mx < J[2] and J[1] < my < J[3]:
        inner = J[0] + 2.0 < mx < J[2] - 2.0 and J[1] + 2.0 < my < J[3] - 2.0
        if inner and abs(mx - KC[0]) > 1.8 and abs(my - KC[1]) > 1.8 and math.hypot(mx - KC[0], my - KC[1]) > 4.6:
            return 2
        return 1
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['smCobble'], M['smPave'], M['smLawn']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def spire(role, cx, cy, z0, z1, r, n, phase):
    """A pointed roof of n faces over a polygon of radius r (a spire, a spirelet, a pinnacle's cap)."""
    bm = K.bm(role)
    base = [bm.verts.new(PL.p(cx + r * math.cos(phase + 2 * math.pi * k / n), cy + r * math.sin(phase + 2 * math.pi * k / n), z0)) for k in range(n)]
    apex = bm.verts.new(PL.p(cx, cy, z1))
    bm.faces.new(list(reversed(base)))
    for k in range(n):
        bm.faces.new((base[k], base[(k + 1) % n], apex))


def pin(x, y, z, w, h):
    """A pinnacle: a square shaft and its pointed cap, with a knob on top."""
    K.box('trim', x - w / 2, y - w / 2, x + w / 2, y + w / 2, z, z + h * 0.4)
    spire('trim', x, y, z + h * 0.4, z + h, w * 0.78, 4, math.pi / 4)
    K.blob('trim', x, y, z + h + 0.1, w * 0.28)


def gablet(x, y, nx, ny, w, z0, h, d=0.45):
    """A little gable (wimperg) over an opening, standing out d metres, a knob at its peak."""
    K.relief('trim', x, y, nx, ny, -0.1, d, [(-w / 2, z0), (w / 2, z0), (0.0, z0 + h)])
    K.blob('trim', x + nx * d * 0.5, y + ny * d * 0.5, z0 + h + 0.2, 0.28)


def faces_of(x0, y0, x1, y1):
    """The visible faces of a block: the front (-y) and the left side (-x), as (x, y, nx, ny, length)."""
    return (((x0 + x1) / 2, y0, 0.0, -1.0, x1 - x0), (x0, (y0 + y1) / 2, -1.0, 0.0, y1 - y0))


def along(x, y, nx, ny, u):
    return x - ny * u, y + nx * u


# ------------------------------------------------------------------ the Parroquia: its front and corner towers
K.box('stone', -10.0, FY, 10.0, 9.0, -0.3, 16.0)
K.plinth('stone', rect(-10.0, FY, 10.0, 9.0), h=0.8, out=0.25)
K.portal(0.0, FY, 0.4, 3.4, 6.3, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='stone', door='door', gable=2.3, crockets='trim')
K.rose(0.0, FY - 0.15, 12.6, 1.8, 0.0, -1.0, M['smTrim'], M['glass'], spokes=12, name='rose')
for s in (-1, 1):
    K.box('stone', s * 4.6 - 0.5, FY - 0.9, s * 4.6 + 0.5, FY, -0.3, 16.6)                 # the buttresses either side of the portal
    K.relief('trim', s * 4.6, FY - 0.9, 0.0, -1.0, -0.1, 0.12, [(-0.55, 8.0), (0.55, 8.0), (0.55, 8.35), (-0.55, 8.35)])
    pin(s * 4.6, FY - 0.45, 16.6, 0.9, 3.6)
    K.window(s * 5.6, FY, 3.0, 0.7, 2.6, 0.0, -1.0, 'pointed', frame='trim', glass='shade', sill=False, depth=0.25)
K.band('trim', [(-6.4, FY - 0.3), (6.4, FY - 0.3), (6.4, FY + 0.6), (-6.4, FY + 0.6)], 15.6, 16.2, 0.1)
for k in range(7):
    pin(-3.6 + 1.2 * k, FY - 0.1, 16.2, 0.32, 1.6)
for xc in (-8.4, 8.4):
    x0, y0, x1, y1 = xc - 2.0, FY - 0.6, xc + 2.0, FY + 3.4
    out = rect(x0, y0, x1, y1)
    K.box('stone', x0, y0, x1, y1, -0.3, 24.0)
    K.plinth('stone', out, h=0.8, out=0.25)
    for z in (8.0, 16.0):
        K.string_course('trim', out, z, out=0.2, h=0.35)
    K.cornice('trim', out, 24.0, out=0.35, h=0.5)
    sides = (((x0 + x1) / 2, y0, 0.0, -1.0), (x0 if xc < 0 else x1, (y0 + y1) / 2, -1.0 if xc < 0 else 1.0, 0.0))
    for x, y, nx, ny in sides:
        K.window(x, y, 3.2, 1.0, 3.0, nx, ny, 'pointed', frame='trim', glass='shade', sill=False, depth=0.25)
        K.window(x, y, 9.6, 1.1, 4.4, nx, ny, 'pointed', frame='trim', glass='glass', sill=False, depth=0.25)
        K.window(x, y, 17.4, 1.6, 4.6, nx, ny, 'pointed', frame='trim', glass='shade', sill=False, depth=0.25)
        gablet(x, y, nx, ny, 2.6, 22.0, 3.0)
    for x, y in out:
        pin(x, y, 24.5, 0.75, 3.4)
    spire('stone', xc, (y0 + y1) / 2, 24.5, 31.0, 2.0 * math.sqrt(2.0), 4, math.pi / 4)
    K.blob('trim', xc, (y0 + y1) / 2, 31.2, 0.35)

K.box('cantera', -10.4, -1.4, 10.4, FY, -0.3, 0.45)                                   # the atrium, its railing and steps
for x0, x1 in ((-10.4, -2.2), (2.2, 10.4)):
    K.box('cantera', x0, -1.4, x1, -1.0, 0.45, 0.85)
    K.box('iron', x0 + 0.1, -1.25, x1 - 0.1, -1.15, 1.9, 2.0)
    for k in range(int((x1 - x0) / 1.0) + 1):
        x = x0 + 0.1 + (x1 - x0 - 0.2) * k / int((x1 - x0) / 1.0)
        K.box('iron', x - 0.04, -1.24, x + 0.04, -1.16, 0.85, 1.9)
    for x in (x0, x1):
        K.box('cantera', x - 0.3, -1.5, x + 0.3, -0.9, 0.45, 2.3)
for j in range(2):
    K.box('cantera', -2.2, -2.2 + 0.4 * j, 2.2, -1.4, -0.3, 0.15 + 0.15 * j)

# ------------------------------------------------------------------ the central tower in its stages, the lantern and the spire
TC = (0.0, FY + 4.8)
for (half, z0, z1, n_open, w_open, h_open, pin_h) in ((4.2, 16.0, 25.0, 2, 1.6, 5.0, 3.6), (3.1, 25.0, 31.0, 1, 2.0, 4.0, 2.8)):
    x0, y0, x1, y1 = TC[0] - half, TC[1] - half, TC[0] + half, TC[1] + half
    out = rect(x0, y0, x1, y1)
    K.box('stone', x0, y0, x1, y1, z0 - 0.5, z1)
    K.cornice('trim', out, z1, out=0.35, h=0.5)
    K.string_course('trim', out, z0 + 0.6, out=0.2, h=0.3)
    for x, y, nx, ny, length in faces_of(x0, y0, x1, y1):
        for j in range(n_open):
            u = (j - (n_open - 1) / 2) * length / n_open
            px, py = along(x, y, nx, ny, u)
            K.window(px, py, z0 + 1.3, w_open, h_open, nx, ny, 'pointed', frame='trim', glass='shade', sill=False, depth=0.25)
            gablet(px, py, nx, ny, w_open + 1.0, z0 + 1.3 + h_open + 0.3, 2.4)
    for x, y in out:
        K.box('stone', x - 0.45, y - 0.45, x + 0.45, y + 0.45, z0, z1)
        pin(x, y, z1 + 0.5, 0.8, pin_h)
cylinder('lantern', M['smStone'], 2.4 * S, 2.6 * S, PL.p(*TC, 31.0), segs=8)
for k in range(8):
    a = 2 * math.pi * k / 8 + math.pi / 8
    pin(TC[0] + 2.55 * math.cos(a), TC[1] + 2.55 * math.sin(a), 33.6, 0.35, 1.8)
    if math.sin(a) < 0.3:
        K.opening('shade', TC[0] + 2.4 * math.cos(math.pi / 8) * math.cos(a), TC[1] + 2.4 * math.cos(math.pi / 8) * math.sin(a), 31.6, 0.6, 1.4,
                  math.cos(a), math.sin(a), 'pointed', 0.2)
spire('stone', TC[0], TC[1], 33.6, 41.0, 2.45, 8, 0.0)
for k in range(8):                                                                    # crockets up the spire's edges
    a = 2 * math.pi * k / 8
    for t in (0.2, 0.4, 0.6, 0.8):
        r = 2.45 * (1.0 - t) + 0.12
        K.blob('trim', TC[0] + r * math.cos(a), TC[1] + r * math.sin(a), 33.6 + 7.4 * t, 0.26)
K.blob('trim', TC[0], TC[1], 41.2, 0.4)
K.box('trim', TC[0] - 0.08, TC[1] - 0.08, TC[0] + 0.08, TC[1] + 0.08, 41.2, 43.0)
K.box('trim', TC[0] - 0.45, TC[1] - 0.08, TC[0] + 0.45, TC[1] + 0.08, 42.2, 42.4)

# ------------------------------------------------------------------ the nave, transepts and dome behind
K.box('stone', -7.5, 9.0, 7.5, 24.0, -0.3, 14.5)
K.box('stone', -11.0, 15.0, 11.0, 20.0, -0.3, 14.5)
for out in (rect(-7.5, 9.0, 7.5, 24.0), rect(-11.0, 15.0, 11.0, 20.0)):
    K.plinth('stone', out, h=0.8, out=0.2)
    K.band('trim', out, 14.2, 15.1, 0.15)
for y in (11.0, 14.0, 22.8):
    K.box('stone', -8.6, y - 0.5, -7.5, y + 0.5, -0.3, 13.0)
    pin(-8.05, y, 13.0, 0.7, 2.6)
K.window(-7.5, 12.5, 5.5, 1.2, 4.4, -1.0, 0.0, 'pointed', frame='trim', glass='glass', sill=False, depth=0.25)
K.window(-11.0, 17.5, 5.0, 1.6, 5.2, -1.0, 0.0, 'pointed', frame='trim', glass='glass', sill=False, depth=0.25)
DC = (0.0, 17.5)
cylinder('drum', M['smStone'], 4.3 * S, 4.6 * S, PL.p(*DC, 14.4), segs=32)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.window(DC[0] + 4.3 * math.cos(a), DC[1] + 4.3 * math.sin(a), 15.6, 0.8, 1.8, math.cos(a), math.sin(a), 'round', frame='trim', glass='shade',
             sill=False, depth=0.3)
    K.box('trim', DC[0] + 4.3 * math.cos(a + math.pi / 8) - 0.3, DC[1] + 4.3 * math.sin(a + math.pi / 8) - 0.3,
          DC[0] + 4.3 * math.cos(a + math.pi / 8) + 0.3, DC[1] + 4.3 * math.sin(a + math.pi / 8) + 0.3, 14.4, 19.0)
DOME = ((0.0, 0.0), (4.6, 0.0), (4.6, 0.5), (4.3, 0.7), (4.2, 1.5), (3.9, 3.0), (3.1, 4.6), (1.9, 5.8), (1.1, 6.3), (0.0, 6.45))
lathe('dome', M['smDome'], [(r * S, h * S) for r, h in DOME], PL.p(*DC, 19.0), segs=48)
for k in range(8):
    a = 2 * math.pi * k / 8
    tube(f'rib{k}', M['smTrim'], [PL.p(DC[0] + (r + 0.06) * math.cos(a), DC[1] + (r + 0.06) * math.sin(a), 19.0 + h).to_tuple() for r, h in DOME[3:-1]],
         0.16 * S)
cylinder('domeLantern', M['smTrim'], 1.0 * S, 2.3 * S, PL.p(*DC, 25.2), segs=12)
spire('trim', DC[0], DC[1], 27.5, 28.9, 1.15, 12, 0.0)
K.blob('trim', DC[0], DC[1], 29.0, 0.3)


# ------------------------------------------------------------------ the colonial houses round the square
def casa(x0, y0, x1, y1, h, wall, front, arcade):
    K.box(wall, x0, y0, x1, y1, -0.3, h)
    out = rect(x0, y0, x1, y1)
    K.band('cantera', out, -0.3, 0.6, 0.12)
    K.band('cantera', out, h - 0.5, h - 0.15, 0.25)
    K.band(wall, out, h - 0.15, h + 0.7, -0.25)
    K.band('cantera', out, h + 0.6, h + 0.75, 0.05)
    K.box('flat', x0 + 0.25, y0 + 0.25, x1 - 0.25, y1 - 0.25, h, h + 0.08)
    fx, fy = front
    if fy:
        (ax, ay), (bx, by) = (x0, y0), (x1, y0)
    else:
        (ax, ay), (bx, by) = (x0, y0), (x0, y1)
    n = max(2, int(math.hypot(bx - ax, by - ay) / 3.0))
    for k in range(n):
        t = (k + 0.5) / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        if arcade:
            K.opening('cantera', px, py, 0.0, 2.7, 3.6, fx, fy, 'round', 0.5)
            K.opening('shade', px, py, 0.0, 2.1, 3.2, fx, fy, 'round', 0.56)
        else:
            K.opening('cantera', px, py, 0.6, 1.6, 2.8, fx, fy, 'rect', 0.3)
            K.opening('door', px, py, 0.6, 1.1, 2.5, fx, fy, 'rect', 0.36)
        K.opening('cantera', px, py, 4.3, 1.6, 2.7, fx, fy, 'rect', 0.3)
        K.opening('door', px, py, 4.4, 1.1, 2.4, fx, fy, 'rect', 0.36)
        K.balcony(px, py, 4.35, 1.9, fx, fy, depth=0.7, slab='cantera', rail='iron')


HOUSES = [(13.5, -18.0, 19.5, -10.5, 8.6, 'yellow', (-1.0, 0.0), True),            # facing the Jardín
          (13.5, -10.5, 19.5, -3.0, 9.4, 'ochre', (-1.0, 0.0), True),
          (12.0, 4.5, 18.5, 11.5, 9.0, 'cream', (0.0, -1.0), False),               # beside the Parroquia
          (-18.5, 4.5, -12.0, 11.5, 8.6, 'saffron', (0.0, -1.0), True),
          (-19.5, -18.0, -13.5, -11.0, 8.2, 'ochre', (0.0, -1.0), False),            # along the street to the west
          (-19.5, -9.5, -13.5, -3.5, 9.6, 'yellow', (0.0, -1.0), False),
          (-26.0, -8.0, -20.5, 2.0, 8.0, 'cream', (0.0, -1.0), False),               # and further out on either side
          (20.5, -8.0, 26.0, 2.0, 8.4, 'saffron', (0.0, -1.0), False),
          (-25.5, 4.5, -19.5, 11.5, 8.0, 'ochre', (0.0, -1.0), False),
          (19.5, 4.5, 25.5, 11.5, 8.0, 'yellow', (0.0, -1.0), True)]
for hs in HOUSES:
    casa(*hs)

# ------------------------------------------------------------------ the Jardín: its curb, laurels, kiosk, benches and lamps
for x0, y0, x1, y1 in ((J[0], J[1], -1.8, J[1] + 0.3), (1.8, J[1], J[2], J[1] + 0.3), (J[0], J[3] - 0.3, -1.8, J[3]), (1.8, J[3] - 0.3, J[2], J[3]),
                       (J[0], J[1], J[0] + 0.3, KC[1] - 1.8), (J[0], KC[1] + 1.8, J[0] + 0.3, J[3]), (J[2] - 0.3, J[1], J[2], KC[1] - 1.8),
                       (J[2] - 0.3, KC[1] + 1.8, J[2], J[3])):
    K.box('cantera', x0, y0, x1, y1, -0.1, 0.3)
LAURELS = [(s * x, y) for s in (-1, 1) for x, y in ((5.0, -20.2), (8.6, -20.2), (8.6, -17.0), (4.2, -9.8), (8.0, -9.8), (4.2, -7.0), (8.0, -7.0))]
for k, (x, y) in enumerate(LAURELS):
    cylinder(f'laurelTrunk{k}', M['trunk'], 0.22 * S, 2.4 * S, PL.p(x, y, Z0), segs=8)
    lathe(f'laurel{k}', M['smLaurel'], [(r * S, h * S) for r, h in ((0.0, 0.0), (1.5, 0.0), (1.95, 0.4), (2.05, 1.4), (1.85, 2.3), (1.2, 2.75), (0.0, 2.85))],
          PL.p(x, y, 2.0), segs=20)
lathe('kioskBase', M['smCantera'], [(r * S, h * S) for r, h in ((0.0, 0.0), (3.4, 0.0), (3.4, 0.5), (3.1, 0.6), (3.1, 1.0), (0.0, 1.0))], PL.p(*KC, Z0 - 0.1), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    cylinder(f'kioskPost{k}', M['iron'], 0.12 * S, 3.4 * S, PL.p(KC[0] + 2.6 * math.cos(a), KC[1] + 2.6 * math.sin(a), 0.95), segs=8)
    b = 2 * math.pi * (k + 1.5) / 8
    bar(f'kioskRail{k}', M['iron'], PL.p(KC[0] + 2.6 * math.cos(a), KC[1] + 2.6 * math.sin(a), 1.9), PL.p(KC[0] + 2.6 * math.cos(b), KC[1] + 2.6 * math.sin(b), 1.9), 0.09 * S)
lathe('kioskRoof', M['smCantera'], [(r * S, h * S) for r, h in ((0.0, 0.0), (3.3, 0.0), (3.3, 0.35), (0.0, 0.35))], PL.p(*KC, 4.3), segs=8)
lathe('kioskDome', M['iron'], [(r * S, h * S) for r, h in ((0.0, 0.0), (3.1, 0.0), (2.8, 0.6), (2.1, 1.3), (1.0, 1.9), (0.3, 2.2), (0.25, 2.8), (0.0, 3.0))],
      PL.p(*KC, 4.65), segs=8)
for x, y in ((-10.6, -4.6), (10.6, -4.6), (-10.6, -22.9), (10.6, -22.9), (-2.4, -22.9), (2.4, -22.9), (-2.4, -4.6), (2.4, -4.6)):
    K.lamp(x, y, h=4.0, role='iron')
for x, y in ((-6.0, -12.4), (6.0, -12.4), (-6.0, -15.1), (6.0, -15.1)):
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.4, 0.5)
    K.box('iron', x - 1.0, y - 0.05, x + 1.0, y + 0.05, -0.1, 0.4)
M['smJacaranda'] = material('smJacaranda', '#8f7bbf', 0.8, vary='#a493cf', vary_scale=14, bump=0.3, bump_scale=120)
for k, x in enumerate((-21.5, 21.5)):
    tree(f'jacaranda{k}', *PL.xy(x, -13.5), h=7.5 * S, r=2.4 * S, mat='smJacaranda', z=PL.p(0, 0, Z0).z)
SPOTS = [(-1.2, -5.2, Z0), (1.5, -2.4, Z0), (-2.6, -19.5, Z0), (4.0, -22.0, Z0), (-7.0, -2.6, Z0), (12.8, -14.0, Z0), (-5.0, -13.8, Z0), (6.2, -11.6, Z0),
         (-12.8, -1.5, Z0), (1.2, 0.6, 0.45), (-4.5, 1.0, 0.45)]
K.people(SPOTS, PL.people_scale(), seed=1508)
K.build({'stone': M['smStone'], 'trim': M['smTrim'], 'cantera': M['smCantera'], 'yellow': M['smYellow'], 'ochre': M['smOchre'], 'saffron': M['smSaffron'],
         'cream': M['smCream'], 'flat': M['smFlat'], 'shade': M['shadow'], 'door': M['door'], 'glass': M['glass'], 'iron': M['iron'], 'wood': M['wood'],
         'lampGlass': M['smLamp']})

# turned so the Parroquia's front and its west side face the camera, the Jardín before it
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('san-miguel-de-allende')
