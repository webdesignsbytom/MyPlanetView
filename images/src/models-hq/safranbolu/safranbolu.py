# Safranbolu in the high-quality look (hq.py, parts.py), laid out in metres: the Cinci Han, the great
# caravanserai of the 1640s in the heart of the old market, and beside it across a cobbled lane a few
# of the town's famous Ottoman houses. The han: its square block of honey-coloured stone in two
# storeys, small barred windows in rows on its outer walls, its tall gateway standing out from the
# front with a pointed portal in three orders and the panel over it under its own roof; within, the
# courtyard ringed by two storeys of pointed arcades on stone piers, the upper gallery behind its
# parapet, the rooms' doors along both galleries, the şadırvan fountain in the middle; over it all
# the tiled roof running round the courtyard, stepped in courses, the rooms' chimneys along its
# ridges under their little tiled caps. The houses: stone ground floors, their white, cream and ochre
# plastered storeys over timber frames jutting out on wooden brackets, rows of small wood-framed
# windows, a projecting bay on the bigger ones, hipped tiled roofs with wide eaves. The cobbled
# market square and lanes between them, gardens at the back, a tree, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P safranbolu.py -- safranbolu-1024.png 1024 safranbolu.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1645)
PL = Plan(0.040, origin=(11.0, 1.0))
S = PL.S
XO, YF, YB = 18.0, -15.0, 15.0                         # the han's outer walls
XI, YIF, YIB = 12.0, -9.0, 9.0                         # its rooms' inner walls, onto the galleries
XG, YGF, YGB = 9.0, -6.0, 6.0                          # the arcades round its courtyard
G1, EAVE, RISE = 5.5, 11.0, 3.0                        # its upper floor, its eaves, its roof's rise
GX = 5.0                                               # its gateway's half width

M['sfStone'] = cavity(ashlar('sfStone', '#d3bf98', '#c6b28b', '#cbb791', 1.5, 0.55, S), 0.03, 0.5)
M['sfTrim'] = cavity(material('sfTrim', '#e4d7bb', 0.7, vary='#d9cbad', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.5)
M['sfRoof'] = cavity(material('sfRoof', '#b36a45', 0.7, vary='#a8623f', vary_scale=9, bump=0.15, bump_scale=160), 0.02, 0.6)
M['sfDoor'] = cavity(material('sfDoor', '#5b3d27', 0.65, vary='#4e3421', vary_scale=30), 0.02, 0.5)
M['sfTimber'] = cavity(material('sfTimber', '#6e4f37', 0.7, vary='#634631', vary_scale=40), 0.02, 0.5)
M['sfShade'] = material('sfShade', '#4a4036', 0.85)
M['sfGlass'] = material('sfGlass', '#3d4b56', 0.25, vary='#4a5966', vary_scale=4)
M['sfRubble'] = cavity(rubble('sfRubble', '#cdbfa5', '#b5a88f', 0.8, 0.4, S, vary='#c1b399'), 0.02, 0.5)
M['sfWhite'] = cavity(material('sfWhite', '#f3eee4', 0.8, vary='#ebe5d9', vary_scale=10, bump=0.06, bump_scale=200), 0.02, 0.55)
M['sfCream'] = cavity(material('sfCream', '#efe2c4', 0.8, vary='#e7d9b9', vary_scale=10, bump=0.06, bump_scale=200), 0.02, 0.55)
M['sfOchre'] = cavity(material('sfOchre', '#e6c891', 0.8, vary='#dec089', vary_scale=10, bump=0.06, bump_scale=200), 0.02, 0.55)
M['sfFlag'] = ashlar('sfFlag', '#bdb4a2', '#a89f8e', '#b4ab99', 1.1, 1.1, S)
M['sfCobble'] = ashlar('sfCobble', '#8f8a80', '#77736b', '#878279', 0.5, 0.45, S)
M['sfEdge'] = material('sfEdge', '#89847b', 0.9, vary='#807b72', vary_scale=40, bump=0.2, bump_scale=300)
M['sfGrass'] = material('sfGrass', '#6d9a47', 0.9, vary='#7aa852', vary_scale=12, bump=0.3, bump_scale=200)
M['sfLeaf'] = material('sfLeaf', '#5c8a3a', 0.8, vary='#6b9844', vary_scale=30, bump=0.4, bump_scale=200)

# the houses: (x0, y0, x1, y1) of the stone ground floor, upper storeys, plaster, a projecting bay
HOUSES = [((24.0, -24.0, 33.0, -16.0), 2, 'white', True), ((25.0, -11.0, 34.0, -3.0), 1, 'ochre', False), ((25.0, 2.0, 34.0, 10.0), 2, 'cream', True),
          ((24.0, 14.0, 33.0, 21.0), 1, 'white', False), ((38.0, -10.0, 44.0, -4.5), 1, 'cream', False), ((38.0, -0.5, 44.0, 6.0), 1, 'white', False)]


# ------------------------------------------------------------------ the ground: the courtyard's flags, the cobbled square and lanes, gardens at the back
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X) < XO and YF < Y < YB:
        return 0
    if Y > 23.0 or X > 37.0 and Y > 8.0 or X < -19.5:
        return 2
    return 1


land = ground_tile(lambda x, y: 0.0, [M['sfFlag'], M['sfCobble'], M['sfGrass'], M['sfEdge']], pick, rings=320, segs=960,
                   side=lambda z, x, y: 3 if pick(z, 1.0, x, y) < 2 else 2)   # the cobbles' edge in their colour, not a wall of setts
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


def arcade(sides, z0, spring, top, pier, depth, rho, parapet=0.0):
    """Arcades round the courtyard, a side at a time ((x0, y0), (x1, y1), bays): a pier at each bay's
    start (so each corner has one), pointed arches of two centres between them, and the wall over
    the arches up to `top`; with `parapet` a low wall of that height between the piers."""
    for (x0, y0), (x1, y1), n in sides:
        length = math.hypot(x1 - x0, y1 - y0)
        tx, ty = (x1 - x0) / length, (y1 - y0) / length
        bay = length / n
        a = (bay - pier) / 2
        c = (rho - 1.0) * a                               # each arc's centre, this far past the opening's middle
        top_angle = math.acos(c / (rho * a))
        left = [(c - rho * a * math.cos(t), spring + rho * a * math.sin(t)) for t in [top_angle * k / 8 for k in range(9)]]
        curve = left + [(-u, z) for u, z in reversed(left[:-1])]
        for k in range(n):
            x, y = x0 + tx * bay * k, y0 + ty * bay * k
            K.box('stone', x - pier / 2, y - pier / 2, x + pier / 2, y + pier / 2, z0, spring + 0.25)
            xm, ym = x0 + tx * bay * (k + 0.5), y0 + ty * bay * (k + 0.5)
            K.relief('stone', xm, ym, ty, -tx, -depth / 2, depth / 2, [(-bay / 2, spring)] + curve + [(bay / 2, spring), (bay / 2, top), (-bay / 2, top)])
            if parapet:
                K.relief('trim', xm, ym, ty, -tx, -0.18, 0.18, [(-a - 0.05, z0), (a + 0.05, z0), (a + 0.05, z0 + parapet), (-a - 0.05, z0 + parapet)])


def chimney(x, y, z):
    """A room's chimney standing on the ridge, under its little tiled cap."""
    K.box('stone', x - 0.5, y - 0.5, x + 0.5, y + 0.5, z - 1.0, z + 1.7)
    K.hip('roof', x - 0.5, y - 0.5, x + 0.5, y + 0.5, z + 1.68, 0.6, over=0.22)


def konak(x0, y0, x1, y1, uppers, plaster, bay):
    """A Safranbolu house: its stone ground floor, the plastered storeys over it jutting out all round
    on wooden brackets, timber beams at the floors and posts at the corners, rows of small wood-framed
    windows on its show fronts (south and west), with `bay` a projecting bay on its top floor, and a
    hipped roof of stepped tiles with wide eaves."""
    J, H0, HF = 0.7, 3.2, 2.8
    K.box('rubble', x0, y0, x1, y1, -0.3, H0 + 0.05)
    xa, ya, xb, yb = x0 - J, y0 - J, x1 + J, y1 + J
    top = H0 + HF * uppers
    K.box(plaster, xa, ya, xb, yb, H0, top)
    rim = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
    for f in range(uppers + 1):
        K.band('timber', rim, H0 + HF * f - 0.14, H0 + HF * f + 0.08, 0.05)
    for x, y in rim:
        K.box('timber', x - 0.14, y - 0.14, x + 0.14, y + 0.14, H0, top)
    bracket = [(0.0, H0 - 1.1), (J, H0 - 0.03), (0.0, H0 - 0.03)]          # the brackets under the jetties
    nb = int((x1 - x0) / 1.6)
    for k in range(nb + 1):
        K.side_prism('timber', x0 + 0.4 + (x1 - x0 - 0.8) * k / nb, y0, 0.0, -1.0, 0.18, bracket)
    nb = int((y1 - y0) / 1.6)
    for k in range(nb + 1):
        K.side_prism('timber', x0, y0 + 0.4 + (y1 - y0 - 0.8) * k / nb, -1.0, 0.0, 0.18, bracket)
    for f in range(uppers):                                                # the rows of windows on the south and west fronts
        z = H0 + HF * f + 0.65
        cols = int((xb - xa - 1.0) / 1.7)
        for k in range(cols):
            K.window(xa + 0.5 + (xb - xa - 1.0) * (k + 0.5) / cols, ya, z, 0.7, 1.3, 0.0, -1.0, shape='rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.24)
        cols = int((yb - ya - 1.0) / 1.7)
        for k in range(cols):
            K.window(xa, ya + 0.5 + (yb - ya - 1.0) * (k + 0.5) / cols, z, 0.7, 1.3, -1.0, 0.0, shape='rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.24)
    K.opening('door', x0, (y0 + y1) / 2, 0.0, 1.6, 2.3, -1.0, 0.0, 'rect', 0.3)
    K.window((x0 + x1) / 2, y0, 1.2, 0.6, 0.8, 0.0, -1.0, shape='rect', frame='timber', glass='glass', sill=False, bars=True)
    if bay:                                                                # the projecting bay on the top floor, on its own brackets
        xm, zb = (xa + xb) / 2, top - HF
        K.box(plaster, xm - 2.0, ya - 0.8, xm + 2.0, ya + 0.1, zb, top)
        K.band('timber', [(xm - 2.0, ya - 0.8), (xm + 2.0, ya - 0.8), (xm + 2.0, ya + 0.1), (xm - 2.0, ya + 0.1)], zb - 0.16, zb + 0.06, 0.05)
        for u in (-1.6, 0.0, 1.6):
            K.side_prism('timber', xm + u, ya, 0.0, -1.0, 0.18, [(0.0, zb - 0.9), (0.8, zb - 0.03), (0.0, zb - 0.03)])
        for u in (-1.2, 0.0, 1.2):
            K.window(xm + u, ya - 0.8, zb + 0.65, 0.7, 1.3, 0.0, -1.0, shape='rect', frame='timber', glass='glass', sill=False, bars=True, depth=0.24)
    stepped_hip(xa, ya, xb, yb, top + 0.02, 0.27 * min(xb - xa, yb - ya), 0.9)


# ------------------------------------------------------------------ the han's outer block: the ring of rooms, its plinth, string course and cornice
K.box('stone', -XO, YF, XO, YIF, -0.3, EAVE)
K.box('stone', -XO, YIB, XO, YB, -0.3, EAVE)
for s in (-1, 1):
    xa, xb = sorted((s * XO, s * XI))
    K.box('stone', xa, YIF, xb, YIB, -0.3, EAVE)
outer = [(-XO, YF), (XO, YF), (XO, YB), (-XO, YB)]
K.band('trim', outer, -0.3, 0.7, 0.2)
K.band('trim', outer, G1 - 0.15, G1 + 0.15, 0.15)
K.band('trim', outer, EAVE - 0.5, EAVE, 0.35)
for s in (-1, 1):                                                          # the small barred windows in rows on its outer walls
    for k in range(4):
        K.window(s * (7.5 + 3.0 * k), YF, G1 + 1.5, 1.0, 1.6, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    for x in (9.0, 13.5):
        K.window(s * x, YF, 3.2, 0.6, 0.9, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    for k in range(9):
        K.window(s * XO, -13.0 + 3.25 * k, G1 + 1.5, 1.0, 1.6, s, 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    for k in range(5):
        K.window(s * XO, -12.0 + 6.0 * k, 3.2, 0.6, 0.9, s, 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)

# ------------------------------------------------------------------ the gateway: its pointed portal in three orders, the panel over it, its own roof
K.box('stone', -GX, YF - 1.8, GX, YF + 0.6, -0.3, EAVE + 1.6)
gate = [(-GX, YF - 1.8), (GX, YF - 1.8), (GX, YF + 0.6), (-GX, YF + 0.6)]
K.band('trim', gate, -0.3, 0.75, 0.2)
K.band('trim', gate, EAVE + 1.0, EAVE + 1.6, 0.35)
stepped_hip(-GX, YF - 1.8, GX, YF + 0.6, EAVE + 1.62, 1.4, 0.5)
K.portal(0.0, YF - 1.8, 0.0, 3.0, 5.2, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='shade', door='door')
K.opening('trim', 0.0, YF - 1.8, 8.0, 3.8, 1.5, 0.0, -1.0, 'rect', 0.5)          # the panel over the portal
K.opening('shade', 0.0, YF - 1.8, 8.2, 3.2, 1.1, 0.0, -1.0, 'rect', 0.56)
for x in (-4.1, 4.1):
    K.window(x, YF - 1.8, G1 + 1.6, 0.8, 1.2, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)

# ------------------------------------------------------------------ the courtyard: two storeys of arcades, the upper gallery's floor, the rooms' doors
gal = [(-XG, YGF), (XG, YGF), (XG, YGB), (-XG, YGB)]
sides = [(gal[0], gal[1], 5), (gal[1], gal[2], 3), (gal[2], gal[3], 5), (gal[3], gal[0], 3)]
K.band('stone', gal, G1 - 0.25, G1 + 0.05, 3.1)                            # the upper gallery's floor, into the rooms' walls
K.band('trim', gal, G1 - 0.3, G1 + 0.12, -0.45)                            # its ledge along the courtyard
arcade(sides, -0.3, 3.0, G1 - 0.28, 0.95, 0.8, 1.2)
arcade(sides, G1 - 0.1, 8.4, EAVE, 0.7, 0.6, 1.15, parapet=1.05)
for (x0, y0), (x1, y1), n in sides:                                        # a door to each room, on both floors, in the wall behind each arch
    length = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / length, (y1 - y0) / length
    for k in range(n):
        t = length * (k + 0.5) / n
        x, y = x0 + tx * t + ty * 3.0, y0 + ty * t - tx * 3.0              # back across the gallery to the rooms' wall
        K.opening('door', x, y, 0.0, 1.2, 2.5, -ty, tx, 'pointed', 0.3)
        K.opening('door', x, y, G1 + 0.05, 1.0, 2.2, -ty, tx, 'rect', 0.3)

# ------------------------------------------------------------------ the şadırvan in the middle of the courtyard
lathe('sadirvan', M['sfTrim'], [(2.2 * S, 0.0), (2.2 * S, 0.85 * S), (1.9 * S, 0.85 * S), (1.9 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(0.0, 0.0, -0.1), segs=8)
cylinder('sadirvanWater', M['water'], 1.88 * S, 0.2 * S, PL.p(0.0, 0.0, 0.45), segs=8)
lathe('sadirvanSpout', M['sfTrim'], [(0.35 * S, 0.0), (0.35 * S, 1.5 * S), (0.7 * S, 1.65 * S), (0.7 * S, 1.85 * S), (0.2 * S, 2.0 * S), (0.0, 2.3 * S)],
      PL.p(0.0, 0.0, 0.4), segs=8)

# ------------------------------------------------------------------ the han's roof round the courtyard, stepped in courses, and the chimneys along its ridges
RX, RF, RB = (XO + XG) / 2, (YF + YGF) / 2, (YB + YGB) / 2                 # the ridges, midway across the rooms and gallery
ridge = [(-RX, RF), (RX, RF), (RX, RB), (-RX, RB)]
up = course_rings([(-XO - 0.6, YF - 0.6), (XO + 0.6, YF - 0.6), (XO + 0.6, YB + 0.6), (-XO - 0.6, YB + 0.6)], ridge, EAVE + 0.03, RISE)
down = course_rings([(-XG + 0.6, YGF + 0.6), (XG - 0.6, YGF + 0.6), (XG - 0.6, YGB - 0.6), (-XG + 0.6, YGB - 0.6)], ridge, EAVE + 0.03, RISE)
skin('roof', up + down[-2::-1], True)
ZR = EAVE + 0.03 + RISE
for x in (-10.0, -5.0, 0.0, 5.0, 10.0):
    chimney(x, RF, ZR)
    chimney(x, RB, ZR)
for s in (-1, 1):
    for y in (-6.0, 0.0, 6.0):
        chimney(s * RX, y, ZR)

# ------------------------------------------------------------------ the Ottoman houses across the lane
for (x0, y0, x1, y1), uppers, plaster, bay in HOUSES:
    konak(x0, y0, x1, y1, uppers, plaster, bay)

# ------------------------------------------------------------------ trees in the square and the gardens, visitors
for k, (x, y, h) in enumerate(((-9.0, -26.0, 5.5), (41.0, 13.0, 6.0))):
    c = PL.p(x, y, 0.0)
    tree(f'tree{k}', c.x, c.y, h=h * S, r=2.3 * S, mat='sfLeaf', z=c.z)
spots = [(x, y) for x, y in [(rng.uniform(-8.0, 8.0), rng.uniform(-5.0, 5.0)) for _ in range(16)] if math.hypot(x, y) > 2.8][:7]
spots += [(rng.uniform(-14.0, 14.0), rng.uniform(-30.0, -18.0)) for _ in range(8)] + [(rng.uniform(19.5, 22.0), rng.uniform(-24.0, 18.0)) for _ in range(4)]
K.people(spots, PL.people_scale(), seed=1648)
K.build({'stone': M['sfStone'], 'trim': M['sfTrim'], 'roof': M['sfRoof'], 'door': M['sfDoor'], 'shade': M['sfShade'], 'glass': M['sfGlass'],
         'timber': M['sfTimber'], 'rubble': M['sfRubble'], 'white': M['sfWhite'], 'cream': M['sfCream'], 'ochre': M['sfOchre']})

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('safranbolu')
