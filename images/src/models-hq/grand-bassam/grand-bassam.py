# Grand-Bassam in the high-quality look (hq.py, parts.py), laid out in metres: the old colonial
# capital of Côte d'Ivoire by the Ébrié lagoon, and its Governor's Palace of 1893 (now the National
# Costume Museum): two storeys on a raised base, wrapped all round in deep verandas, round arches on
# piers below and slender columns with balustrades above, six bays on its front and four on its
# ends, French doors with green shutters behind, the straight stair to the upper veranda set in the
# veranda itself, a broad flight of steps up to the front, and its tiled hipped roof; its garden
# behind railings on the laterite street. Beside it colonial houses of the old town with their
# verandas, faded ochre and peach, one under rusty tin, one a roofless shell with a tree growing in
# it; behind, the sand and the lagoon with coconut palms and pirogues.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P grand-bassam.py -- grand-bassam-1024.png 1024 grand-bassam.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.062, origin=(0.0, 4.0))
S = PL.S
FL1, FL2, EV = 1.0, 5.6, 10.0                          # the palace's ground floor, upper floor and eaves
XO, YF, YB = 13.0, -5.5, 7.5                           # its veranda's outer line
XC, YCF, YCB = 10.3, -2.8, 4.8                         # its rooms' walls
FENCE = -12.0                                          # the garden's railings; the street before them
EVH = 7.2                                              # the houses' eaves

M['gbWall'] = cavity(material('gbWall', '#efe3c6', 0.85, vary='#e6d8b8', vary_scale=10, bump=0.1, bump_scale=200), 0.03, 0.55)
M['gbTrim'] = cavity(material('gbTrim', '#f7f3ea', 0.7, vary='#efeadf', vary_scale=14), 0.02, 0.6)
M['gbPlinth'] = cavity(material('gbPlinth', '#c4ab7f', 0.85, vary='#b89e72', vary_scale=16, bump=0.2, bump_scale=200), 0.02, 0.5)
M['gbRoof'] = cavity(material('gbRoof', '#b8683f', 0.75, vary='#a95d38', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.6)
M['gbTin'] = cavity(material('gbTin', '#8c5b3b', 0.6, vary='#7a4c31', vary_scale=8, bump=0.3, bump_scale=120, metallic=0.3), 0.02, 0.6)
M['gbShutter'] = material('gbShutter', '#4a7356', 0.6, vary='#557f61', vary_scale=10)
M['gbGlass'] = material('gbGlass', '#34434c', 0.2, vary='#40505a', vary_scale=4)
M['gbShade'] = material('gbShade', '#2e2924', 0.9)
M['gbIron'] = material('gbIron', '#2e3134', 0.45, metallic=0.6)
M['gbOchre'] = cavity(material('gbOchre', '#d6a24e', 0.9, vary='#c9944a', vary_scale=8, bump=0.15, bump_scale=200), 0.03, 0.55)
M['gbPeach'] = cavity(material('gbPeach', '#ecc39a', 0.9, vary='#e2b78d', vary_scale=8, bump=0.15, bump_scale=200), 0.03, 0.55)
M['gbRuin'] = cavity(material('gbRuin', '#c2b294', 0.95, vary='#a99878', vary_scale=6, bump=0.4, bump_scale=160), 0.03, 0.5)
M['gbHedge'] = material('gbHedge', '#4f7d36', 0.85, vary='#5d8c40', vary_scale=40, bump=0.5, bump_scale=300)
M['gbPalm'] = material('gbPalm', '#4f7f35', 0.7, vary='#5f8f3e', vary_scale=30)
M['gbHull'] = cavity(material('gbHull', '#6b4a32', 0.7, vary='#7a5638', vary_scale=20), 0.02, 0.6)
M['gbHold'] = material('gbHold', '#3a2a1e', 0.9)
M['gbLamp'] = material('gbLamp', '#f2e6c4', 0.3)
M['gbLawn'] = material('gbLawn', '#6f9e45', 0.85, vary='#7aa94f', vary_scale=12, bump=0.25, bump_scale=200)
M['gbLaterite'] = material('gbLaterite', '#c49d66', 0.95, vary='#b8925b', vary_scale=40, bump=0.3, bump_scale=400)   # dusty laterite, yellow-brown
M['gbWalk'] = material('gbWalk', '#ddd3bd', 0.9, vary='#d3c8b0', vary_scale=40, bump=0.2, bump_scale=300)
M['gbSand'] = material('gbSand', '#e3d3a6', 0.95, vary='#d8c796', vary_scale=30, bump=0.2, bump_scale=300)
M['gbWet'] = material('gbWet', '#c9b88b', 0.6)
M['gbDeep'] = material('gbDeep', '#2a5f86', 0.3)


# ------------------------------------------------------------------ the ground: the garden, the street, the yards, the sand, the lagoon
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def shore(X):
    return 16.0 + 0.6 * math.sin(X / 5.0 + 0.7)


def height_m(X, Y):
    if Y > shore(X):
        return -0.4 * min(1.0, (Y - shore(X)) / 1.5)
    return 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > shore(X) + 0.6:
        return 4
    if Y > shore(X) - 0.5:
        return 5                                                           # the wet sand at the water's edge
    if Y > 13.0:
        return 3
    if FENCE - 4.5 < Y < FENCE - 0.4:                                       # the street
        return 1
    if abs(X) < 15.0 and FENCE < Y:
        if abs(X) < 4.0 and Y < YF - 0.3:                                   # the pale path from the gate to the steps
            return 7
        return 0
    return 3


def rim_side(k):
    return 6 if k in (4, 5) else k


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S,
                   [M['gbLawn'], M['gbLaterite'], M['gbSand'], M['gbSand'], M['water'], M['gbWet'], M['gbDeep'], M['gbWalk']], pick,
                   rings=320, segs=960, side=lambda z, x, y: rim_side(pick(z, 1.0, x, y)))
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
    """Joins outline rings into one solid; `closed` joins the last ring back to the first, else the
    first and last rings are capped."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(*p)) for p in ring] for ring in rings]
    n = len(rings[0])
    pairs = list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if closed else [])
    for a, b in pairs:
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if not closed:
        bm.faces.new(vs[0][::-1])
        bm.faces.new(vs[-1])


def stepped_hip(x0, y0, x1, y1, z, rise, over, role='roof'):
    """A hipped roof of tiles stepped in courses, its eaves `over` beyond the walls."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy, r = (xa + xb) / 2, (ya + yb) / 2, abs((xb - xa) - (yb - ya)) / 2
    if xb - xa >= yb - ya:
        top = [(cx - r, cy - 0.02), (cx + r, cy - 0.02), (cx + r, cy + 0.02), (cx - r, cy + 0.02)]
    else:
        top = [(cx - 0.02, cy - r), (cx + 0.02, cy - r), (cx + 0.02, cy + r), (cx - 0.02, cy + r)]
    skin(role, course_rings([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], top, z, rise), False)


def slab(role, cx, cy, nx, ny, u0, u1, d0, d1, z0, z1):
    """A box on a wall facing (nx, ny), along x or y: u0..u1 along the wall, d0..d1 out from it."""
    xs = [cx - ny * u + nx * d for u in (u0, u1) for d in (d0, d1)]
    ys = [cy + nx * u + ny * d for u in (u0, u1) for d in (d0, d1)]
    K.box(role, min(xs), min(ys), max(xs), max(ys), z0, z1)


def french_door(x, y, nx, ny, z, h=2.6, w=1.2):
    """A tall glazed door in its frame, a green shutter folded back either side."""
    K.window(x, y, z, w, h, nx, ny, sill=False)
    for s in (-1, 1):
        K.opening('shutter', x - ny * s * (w / 2 + 0.52), y + nx * s * (w / 2 + 0.52), z, 0.62, h, nx, ny, 'rect', 0.14)


# ------------------------------------------------------------------ the palace: base, rooms, the arcade below, the floor over it
SIDES = [((-XO, YF), (XO, YF), 6), ((XO, YF), (XO, YB), 4), ((XO, YB), (-XO, YB), 6), ((-XO, YB), (-XO, YF), 4)]
OUTER = [(-XO, YF), (XO, YF), (XO, YB), (-XO, YB)]
K.box('plinth', -XO - 0.3, YF - 0.3, XO + 0.3, YB + 0.3, -0.3, FL1)
K.band('trim', [(-XO - 0.3, YF - 0.3), (XO + 0.3, YF - 0.3), (XO + 0.3, YB + 0.3), (-XO - 0.3, YB + 0.3)], FL1 - 0.18, FL1 + 0.04, 0.1)
K.box('wall', -XC, YCF, XC, YCB, FL1 - 0.1, EV)
K.box('trim', -XO, YF, XO, YB, FL2 - 0.3, FL2 + 0.2)
for (x0, y0), (x1, y1), n in SIDES:                                       # the round arches on their piers
    length = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / length, (y1 - y0) / length
    bay = length / n
    a = (bay - 0.6) / 2
    curve = [(-a * math.cos(math.pi * k / 16), FL1 + 2.3 + a * math.sin(math.pi * k / 16)) for k in range(17)]
    for k in range(n):
        x, y = x0 + tx * bay * k, y0 + ty * bay * k
        K.box('wall', x - 0.3, y - 0.3, x + 0.3, y + 0.3, FL1 - 0.1, FL1 + 2.55)
        K.box('trim', x - 0.36, y - 0.36, x + 0.36, y + 0.36, FL1 + 2.2, FL1 + 2.36)          # the imposts
        xm, ym = x0 + tx * bay * (k + 0.5), y0 + ty * bay * (k + 0.5)
        K.relief('wall', xm, ym, ty, -tx, -0.25, 0.25, [(-bay / 2, FL1 + 2.3)] + curve + [(bay / 2, FL1 + 2.3), (bay / 2, FL2 + 0.25), (-bay / 2, FL2 + 0.25)])
K.band('trim', OUTER, FL2 + 0.02, FL2 + 0.4, 0.4)                          # the floor's band over the arches

# ------------------------------------------------------------------ the upper veranda: columns, balustrades, the frieze under the eaves
for (x0, y0), (x1, y1), n in SIDES:
    length = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / length, (y1 - y0) / length
    bay = length / n
    for k in range(n):
        x, y = x0 + tx * bay * k, y0 + ty * bay * k
        K.box('trim', x - 0.15, y - 0.15, x + 0.15, y + 0.15, FL2 + 0.1, EV - 0.45)
        xm, ym = x0 + tx * bay * (k + 0.5), y0 + ty * bay * (k + 0.5)
        half = bay / 2 - 0.15
        slab('trim', xm, ym, ty, -tx, -half, half, -0.07, 0.07, FL2 + 1.0, FL2 + 1.12)
        slab('trim', xm, ym, ty, -tx, -half, half, -0.06, 0.06, FL2 + 0.38, FL2 + 0.48)
        m = int(2 * half / 0.24)
        for j in range(m):
            u = -half + 2 * half * (j + 0.5) / m
            slab('trim', xm, ym, ty, -tx, u - 0.035, u + 0.035, -0.035, 0.035, FL2 + 0.45, FL2 + 1.02)
K.box('trim', -XO - 0.15, YF - 0.15, XO + 0.15, YF + 0.15, EV - 0.55, EV)
K.box('trim', -XO - 0.15, YB - 0.15, XO + 0.15, YB + 0.15, EV - 0.55, EV)
for x in (-XO, XO):
    K.box('trim', x - 0.15, YF + 0.15, x + 0.15, YB - 0.15, EV - 0.55, EV)
stepped_hip(-XO, YF, XO, YB, EV + 0.02, 4.0, 0.7)

# ------------------------------------------------------------------ the doors behind the verandas, the stair in the front veranda, the front steps
for z in (FL1 + 0.05, FL2 + 0.25):
    for x in (-6.5, -2.17, 2.17, 6.5):
        french_door(x, YCF, 0.0, -1.0, z)
    for y in (-0.6, 2.6):
        french_door(-XC, y, -1.0, 0.0, z)
steps = [(7.0, FL1 - 0.1)]
for i in range(23):
    rise = FL1 + (FL2 + 0.1 - FL1) * (i + 1) / 23
    steps += [(7.0 + 0.2 * i, rise), (7.0 + 0.2 * (i + 1), rise)]
K.prism_y('plinth', YF + 0.45, YF + 2.05, steps + [(11.8, FL2 + 0.1), (11.8, FL1 - 0.1)])
front = [(YF - 0.3 - 0.4 * 5, -0.3)]
for i in range(5):
    front += [(YF - 0.3 - 0.4 * (5 - i), 0.2 * (i + 1)), (YF - 0.3 - 0.4 * (4 - i), 0.2 * (i + 1))]
K.prism_x('plinth', -4.0, 4.0, front + [(YF - 0.3, FL1 - 0.02), (YF - 0.1, FL1 - 0.02), (YF - 0.1, -0.3)])
for s in (-1, 1):                                                          # its cheek walls
    xa, xb = sorted((s * 3.95, s * 4.45))
    K.prism_x('plinth', xa, xb, [(YF - 2.5, -0.3), (YF - 2.5, 0.45), (YF - 0.1, FL1 + 0.3), (YF - 0.1, -0.3)])

# ------------------------------------------------------------------ the garden: railings on a low wall, the gate's pillars, hedges by the path
for xa, xb in ((-15.2, -2.0), (2.0, 15.2)):
    K.box('trim', xa, FENCE - 0.18, xb, FENCE + 0.18, -0.3, 0.6)
    n = round((xb - xa) / 3.3)
    for k in range(n + 1):
        px = xa + (xb - xa) * k / n
        K.box('trim', px - 0.25, FENCE - 0.25, px + 0.25, FENCE + 0.25, -0.3, 1.6)
        K.box('trim', px - 0.32, FENCE - 0.32, px + 0.32, FENCE + 0.32, 1.55, 1.72)
    for k in range(n):
        p0, p1 = xa + (xb - xa) * k / n + 0.25, xa + (xb - xa) * (k + 1) / n - 0.25
        K.box('iron', p0, FENCE - 0.03, p1, FENCE + 0.03, 1.36, 1.42)
        m = int((p1 - p0) / 0.2)
        for j in range(m):
            bx = p0 + (p1 - p0) * (j + 0.5) / m
            K.box('iron', bx - 0.025, FENCE - 0.025, bx + 0.025, FENCE + 0.025, 0.55, 1.5)
for s in (-1, 1):
    K.box('trim', s * 2.0 - 0.35, FENCE - 0.35, s * 2.0 + 0.35, FENCE + 0.35, -0.3, 2.2)
    K.box('trim', s * 2.0 - 0.42, FENCE - 0.42, s * 2.0 + 0.42, FENCE + 0.42, 2.15, 2.3)
    lathe('gbFinial', M['gbTrim'], [(0.12 * S, 0.0), (0.26 * S, 0.22 * S), (0.2 * S, 0.42 * S), (0.05 * S, 0.5 * S)], PL.p(s * 2.0, FENCE, 2.28), segs=16)
    xa, xb = sorted((s * 4.6, s * 5.4))
    K.box('hedge', xa, FENCE + 1.2, xb, YF - 2.9, -0.1, 0.8)


# ------------------------------------------------------------------ the colonial houses of the old town
def colonial(cx, cy, w, d, plaster, roof):
    """A colonial house of two storeys facing the street: its veranda on posts with the upper floor's
    balustrade, French doors and shutters, a window in each end, and its hipped roof of tiles or tin."""
    fy = cy - d / 2
    K.box(plaster, cx - w / 2, fy, cx + w / 2, cy + d / 2, -0.3, EVH)
    K.box('plinth', cx - w / 2 - 0.05, fy - 2.0, cx + w / 2 + 0.05, fy + 0.1, -0.3, 0.4)
    K.box('trim', cx - w / 2 - 0.05, fy - 2.0, cx + w / 2 + 0.05, fy + 0.1, 3.4, 3.6)
    for u in (-w / 2 + 0.15, -w / 6, w / 6, w / 2 - 0.15):
        K.box('trim', cx + u - 0.12, fy - 1.92, cx + u + 0.12, fy - 1.68, 0.3, EVH - 0.3)
    half = w / 2 - 0.2
    K.box('trim', cx - half, fy - 1.85, cx + half, fy - 1.75, 4.5, 4.6)
    for j in range(int(2 * half / 0.25)):
        u = -half + 0.125 + 0.25 * j
        K.box('trim', cx + u - 0.03, fy - 1.83, cx + u + 0.03, fy - 1.77, 3.55, 4.52)
    K.box('trim', cx - w / 2 - 0.1, fy - 2.05, cx + w / 2 + 0.1, fy - 1.75, EVH - 0.45, EVH)
    for z in (0.45, 3.85):
        for u in (-w / 4, w / 4):
            french_door(cx + u, fy, 0.0, -1.0, z, 2.3, 1.0)
        french_door(cx - w / 2, cy + 0.5, -1.0, 0.0, z, 2.0, 0.9)
    if roof == 'tin':
        K.hip('tin', cx - w / 2, fy - 2.0, cx + w / 2, cy + d / 2, EVH + 0.02, 2.2, over=0.5)
    else:
        stepped_hip(cx - w / 2, fy - 2.0, cx + w / 2, cy + d / 2, EVH + 0.02, 2.2, 0.5)


def ruin(x0, y0, x1, y1):
    """A colonial house left to fall: its roofless walls broken at the top, its doors and windows
    empty, a tree grown up inside it."""
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        for k, top in enumerate((EVH - 0.3, EVH - 1.6, EVH - 0.8)):
            ux0, uy0 = ax + (bx - ax) * k / 3, ay + (by - ay) * k / 3
            ux1, uy1 = ax + (bx - ax) * (k + 1) / 3, ay + (by - ay) * (k + 1) / 3
            t = 0.18 + 0.02 * k                                             # each stretch a little thicker, so no two faces meet flush
            K.box('ruin', min(ux0, ux1) - t, min(uy0, uy1) - t, max(ux0, ux1) + t, max(uy0, uy1) + t, -0.3, top + 0.03 * k)
    for z, h in ((0.3, 2.4), (3.9, 1.9)):
        for y in (y0 + 1.5, y1 - 1.5):
            K.opening('shade', x0, y, z, 1.0, h, -1.0, 0.0, 'rect', 0.4)
        for x in (x0 + 1.4, x1 - 1.4):
            K.opening('shade', x, y0, z, 1.0, h, 0.0, -1.0, 'rect', 0.4)
    tree('ruinTree', *PL.xy((x0 + x1) / 2, (y0 + y1) / 2), h=9.0 * S, r=3.0 * S, mat='gbPalm')


colonial(-17.3, -2.5, 4.0, 6.5, 'ochre', 'tiles')
colonial(17.3, -2.5, 4.0, 6.5, 'peach', 'tin')
colonial(-17.6, 7.0, 4.0, 5.6, 'peach', 'tiles')
ruin(15.6, 2.4, 20.6, 8.0)

# ------------------------------------------------------------------ palms by the lagoon, pirogues, lamps, visitors
for k, (x, y, h) in enumerate(((-14.2, 11.5, 8.0), (-10.0, 14.2, 9.0), (-3.0, 14.6, 8.5), (4.0, 14.0, 9.5), (10.5, 14.4, 8.0), (14.5, 11.0, 8.5))):
    K.palm(x, y, h, name=f'coconut{k}')
for x, y, z in ((-7.0, 21.0, -0.55), (6.0, 22.0, -0.55), (12.0, 14.6, -0.15)):
    lathe('gbPirogue', M['gbHull'], [(0.12 * S, 0.0), (0.45 * S, 0.35 * S), (0.45 * S, 0.55 * S)], PL.p(x, y, z), segs=24, sx=7.8)
    lathe('gbPirogueHold', M['gbHold'], [(0.38 * S, 0.5 * S), (0.38 * S, 0.58 * S)], PL.p(x, y, z), segs=24, sx=7.8)
for x in (-9.0, 9.0):
    K.lamp(x, FENCE - 4.8, 4.2, 'iron')
K.people([(-8.0, -14.2), (4.5, -13.6), (11.0, -15.2), (-2.6, -9.6), (2.4, -8.6), (-6.0, YF - 0.2, FL1)], PL.people_scale(), seed=17990623)
K.build({'wall': M['gbWall'], 'trim': M['gbTrim'], 'plinth': M['gbPlinth'], 'roof': M['gbRoof'], 'tin': M['gbTin'], 'shutter': M['gbShutter'],
         'glass': M['gbGlass'], 'shade': M['gbShade'], 'iron': M['gbIron'], 'ochre': M['gbOchre'], 'peach': M['gbPeach'], 'ruin': M['gbRuin'],
         'hedge': M['gbHedge'], 'palm': M['gbPalm'], 'lampGlass': M['gbLamp']})

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('grand-bassam')
