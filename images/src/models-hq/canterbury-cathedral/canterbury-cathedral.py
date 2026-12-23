# Canterbury Cathedral in the high-quality look (hq.py, parts.py), laid out in metres (x east along the axis,
# y north), its length drawn a little short to fit the tile. Bell Harry Tower over the crossing: two stages of
# tall paired windows in Perpendicular panelling between octagonal corner turrets with their pinnacles. The two
# west towers with their corner pinnacles, belfry windows and battlements, the great west window and the south
# porch. The nave between its flying buttresses, traceried aisle and clerestory windows of dark glass between
# stone mullions, battlements along the parapets, lead roofs. The western transepts with their great windows;
# the long quire with its eastern transepts and their turrets; the Trinity Chapel's round east end and the
# Corona beyond it. Caen stone in courses, its honey tone drifting with the weather. North of the nave the
# Great Cloister round its garth, the Chapter House, and the Green Court; at the south-west Christ Church Gate
# onto the Buttermarket. Grouped trees in the precinct, a ring of the city's medieval houses and roofs round
# the edge, and visitors on the walks.
# Run: blender -b --factory-startup -P canterbury-cathedral.py -- canterbury-cathedral-1024.png 1024 canterbury-cathedral.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import grass_drifts

setup(base=False)
rng = random.Random(597)
PL = Plan(0.0205, origin=(0.0, 0.0))
S = PL.S
K = Kit(PL)


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


TH = math.radians(25.0)                                               # east runs back to the right, the south side faces the camera
CT, SN = math.cos(TH), math.sin(TH)
X0 = 68.0


def P2(x, y):
    return xy((x - X0) * CT - y * SN, (x - X0) * SN + y * CT)


def N2(nx, ny):
    return xy(nx * CT - ny * SN, nx * SN + ny * CT)


def plan(px, py):
    s, d = px * 0.848 - py * 0.53, px * 0.53 + py * 0.848
    return X0 + s * CT + d * SN, -s * SN + d * CT


# ------------------------------------------------------------------ materials
def stone(name, base, vary):
    """Caen stone: honey ashlar in courses, its tone drifting with the weather from patch to patch."""
    return cavity(banded(material(name, base, 0.82, vary=vary, vary_scale=1.0 / (3.0 * S)), 'Z', 0.628 / (0.62 * S), strength=0.1), 0.02, 0.5)


M['cbStone'] = stone('cbStone', '#d6c69e', '#bba981')
M['cbStone2'] = stone('cbStone2', '#c7b892', '#a99a76')
M['cbStone3'] = stone('cbStone3', '#dfd0a9', '#c8b890')
M['cbLead'] = material('cbLead', '#8f9394', 0.6, vary='#7c8182', vary_scale=1.0 / (3.0 * S), metallic=0.2)
M['cbGlass'] = material('cbGlass', '#2b3035', 0.3)
M['cbDark'] = material('cbDark', '#2a2724', 0.9)
M['cbDoor'] = material('cbDoor', '#4e3524', 0.7, vary='#3f2a1c', vary_scale=1.0 / (0.3 * S))
M['cbTile'] = material('cbTile', '#a4573a', 0.85, vary='#8e4a31', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['cbTile2'] = material('cbTile2', '#8b4c37', 0.85, vary='#a35b3f', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['cbRender'] = material('cbRender', '#ece3cf', 0.85, vary='#e0d6bf', vary_scale=1.0 / (2.0 * S))
M['cbRender2'] = material('cbRender2', '#e6d29c', 0.85, vary='#dcc68f', vary_scale=1.0 / (2.0 * S))
M['cbRender3'] = material('cbRender3', '#f1ece0', 0.85, vary='#e6dfcf', vary_scale=1.0 / (2.0 * S))
M['cbBrick'] = banded(material('cbBrick', '#9a5944', 0.85, vary='#844a39', vary_scale=1.0 / (1.5 * S)), 'Z', 0.628 / (0.3 * S), strength=0.15)
M['cbTimber'] = material('cbTimber', '#3b2e25', 0.8)
M['cbTrim'] = material('cbTrim', '#f2efe6', 0.7)
M['cbGold'] = material('cbGold', '#c9a23a', 0.35, metallic=0.7)
M['cbBlue'] = material('cbBlue', '#2f4f86', 0.5)
M['cbGrass'] = material('cbGrass', '#6d9a42', 0.9, vary='#5d8a38', vary_scale=1.0 / (2.5 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))
M['cbGravel'] = material('cbGravel', '#cdbf9f', 0.95, vary='#beb090', vary_scale=1.0 / (1.2 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
M['cbPave'] = rubble('cbPave', '#c4b9a5', '#a2978a', 1.2, 0.8, S, vary='#b6ab97')
M['cbCobble'] = rubble('cbCobble', '#8f877a', '#6c665c', 0.4, 0.3, S, vary='#807869')
M['cbCobbleSide'] = material('cbCobbleSide', '#857d71', 0.9)    # the cobbles' and the flags' colours, plain and matte, where they wrap over the edge
M['cbPaveSide'] = material('cbPaveSide', '#bab09d', 0.9)
M['cbCrown'] = material('cbCrown', '#4b7a36', 0.85, vary='#3f6a2f', vary_scale=1.0 / (2.5 * S), bump=0.5, bump_scale=1.0 / (0.3 * S))
M['cbTrunk'] = material('cbTrunk', '#5b4636', 0.85)
M['cbIron'] = material('cbIron', '#2c2c2a', 0.5, metallic=0.6)
M['cbLampGlass'] = material('cbLampGlass', '#f1e8c8', 0.4)

# ------------------------------------------------------------------ the plan
CATH = [(0.0, 10.5, -16.0, 16.0), (2.5, 9.0, -20.5, -16.0), (10.5, 56.0, -12.5, 12.5), (56.0, 68.0, -24.0, 24.0), (68.0, 112.0, -11.0, 11.0),
        (90.0, 99.0, -21.0, 21.0), (112.0, 122.0, -10.0, 10.0)]
CIRCLES = [(122.0, 0.0, 10.0), (133.5, 0.0, 5.4)]
CLOISTER = (26.0, 54.0, 12.5, 40.0)
GARTH = (31.0, 49.0, 17.5, 35.0)
CHAPTER = (54.0, 72.0, 26.0, 37.0)
GREEN = (50.0, 92.0, 46.0, 58.0)
GATE = (23.0, 37.0, -49.0, -43.0)
MARKET = (21.0, 39.0, -60.0, -49.0)
PATHS = [[(30.0, -43.0), (18.0, -30.0), (6.0, -21.5)],
         [(9.5, -18.0), (40.0, -18.0), (54.0, -28.5), (75.0, -28.5), (100.0, -25.5), (124.0, -15.5), (141.0, -6.0)],
         [(30.0, -43.0), (62.0, -40.0), (100.0, -40.0)],
         [(50.0, 44.0), (94.0, 44.0)]]


def in_box(x, y, b, g=0.0):
    return b[0] - g < x < b[1] + g and b[2] - g < y < b[3] + g


def near_cath(x, y, g):
    return any(in_box(x, y, b, g) for b in CATH) or any(math.hypot(x - cx, y - cy) < r + g for cx, cy, r in CIRCLES)


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def on_path(x, y, w=1.8):
    return any(seg_dist((x, y), a, b) < w for line in PATHS for a, b in zip(line, line[1:]))


def kind(x, y):
    if math.hypot(*P2(x, y)) > 57.0 and not in_box(x, y, MARKET):
        return 'cobble'
    if near_cath(x, y, 4.0) or in_box(x, y, MARKET) or in_box(x, y, CLOISTER) and not in_box(x, y, GARTH) or in_box(x, y, CHAPTER, 2.0):
        return 'pave'
    if in_box(x, y, GARTH):
        return 'gravel' if abs(x - 40.0) < 0.9 or abs(y - 26.25) < 0.9 else 'grass'
    if on_path(x, y):
        return 'gravel'
    return 'grass'


KINDS = ['grass', 'gravel', 'pave', 'cobble']
MATS = [M['cbGrass'], M['cbGravel'], M['cbPave'], M['cbCobble'], M['cbPaveSide'], M['cbCobbleSide']]
ground_tile(lambda x, y: 0.0, MATS, lambda z, nzv, x, y: KINDS.index(kind(*plan(x / S, y / S))),
            rings=200, segs=720, side_as={2: 4, 3: 5})     # the stones' pattern stays on top; the edge and side one plain band


# ------------------------------------------------------------------ helpers in the plan
def rect(x0, x1, y0, y1):
    return [P2(x0, y0), P2(x1, y0), P2(x1, y1), P2(x0, y1)]


def lb(role, x0, x1, y0, y1, z0, z1):
    K.solid(role, rect(x0, x1, y0, y1), z0, z1)


def battlements(x0, x1, y0, y1, z, role='stone'):
    K.merlons(rect(x0, x1, y0, y1), z, closed=True, w=0.8, h=1.1, step=1.5, depth=0.45, role=role)


def gable(role, x0, x1, y0, y1, z0, rise, along_x, courses, over=0.3, lip=0.06):
    """A roof over a box, its ridge along x or y, in courses (lead sheets or tiles)."""
    bm = K.bm(role)
    if along_x:
        prof = coursed_profile(y0 - over, y1 + over, z0 - 0.1, 0.5 * (y0 + y1), z0 + rise, courses, lip=lip)
        add_prism(bm, [bm.verts.new(PL.p(*P2(x0 - over, b), z)) for b, z in prof], [bm.verts.new(PL.p(*P2(x1 + over, b), z)) for b, z in prof])
    else:
        prof = coursed_profile(x0 - over, x1 + over, z0 - 0.1, 0.5 * (x0 + x1), z0 + rise, courses, lip=lip)
        add_prism(bm, [bm.verts.new(PL.p(*P2(a, y0 - over), z)) for a, z in prof], [bm.verts.new(PL.p(*P2(a, y1 + over), z)) for a, z in prof])


def prism_x(role, x0, x1, prof):
    """A solid along x from a profile of (y, z) points."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*P2(x0, b), z)) for b, z in prof], [bm.verts.new(PL.p(*P2(x1, b), z)) for b, z in prof])


def tracery(x, y, nx, ny, z, w, h, lights, transoms=1, frame='stone2'):
    """A traceried window: dark glass behind stone mullions and transoms under a pointed head."""
    K.window(x, y, z, w, h, nx, ny, shape='pointed', frame=frame, glass='glass', sill=True, bars=False, depth=0.5)
    for i in range(1, lights):
        u = -w / 2 + i * w / lights
        K.relief('stone', x, y, nx, ny, -0.1, 0.12, [(u - 0.08, z), (u + 0.08, z), (u + 0.08, z + h * 0.8), (u - 0.08, z + h * 0.8)])
    for j in range(1, transoms + 1):
        zt = z + h * 0.72 * j / (transoms + 1)
        K.relief('stone', x, y, nx, ny, -0.1, 0.12, [(-w / 2, zt), (w / 2, zt), (w / 2, zt + 0.16), (-w / 2, zt + 0.16)])


def strip(role, x, y, nx, ny, w, z0, z1, d=0.22):
    K.relief(role, x, y, nx, ny, -0.1, d, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)])


TURRETS = []


def turret(x, y, r, z0, z1, spire_h, mat_role='stone3'):
    """An octagonal turret with its crocketed pinnacle."""
    TURRETS.append((x, y, r, z0, z1, spire_h, mat_role))


def face_points(x0, x1, y0, y1, face):
    """The two ends of a box's face and its outward normal in the plan: face is '-y', '+y', '-x' or '+x'."""
    if face == '-y':
        return (x0, y0), (x1, y0), (0.0, -1.0)
    if face == '+y':
        return (x1, y1), (x0, y1), (0.0, 1.0)
    if face == '-x':
        return (x0, y1), (x0, y0), (-1.0, 0.0)
    return (x1, y0), (x1, y1), (1.0, 0.0)


def along(face_ends, t):
    (ax, ay), (bx, by) = face_ends
    return ax + (bx - ax) * t, ay + (by - ay) * t


# ------------------------------------------------------------------ the west towers, the west front and the south porch
for ya, yb in ((-16.0, -5.5), (5.5, 16.0)):
    lb('stone2', 0.0, 10.5, ya, yb, -0.3, 44.0)
    for z in (14.0, 27.5, 39.0):
        K.band('stone', rect(0.0, 10.5, ya, yb), z, z + 0.45, 0.22)
    battlements(0.0, 10.5, ya, yb, 44.0)
    for face in ('-x', '-y' if ya < 0 else '+y'):
        a, b, (nu, nv) = face_points(0.0, 10.5, ya, yb, face)
        if face == '+y':
            a, b, (nu, nv) = (0.0, ya), (10.5, ya), (0.0, -1.0)       # the north tower shows the camera its south side
        n = N2(nu, nv)
        for t in (0.09, 0.91):                                        # angle buttresses, stepping in
            K.buttress(*P2(*along((a, b), t)), *n, 1.6, 1.9, 38.0, steps=3, role='stone2', z0=-0.3)
        for k in range(1, 8):                                         # Perpendicular panelling on the middle stage
            strip('stone', *P2(*along((a, b), 0.12 + 0.76 * k / 8)), *n, 0.26, 14.4, 27.5)
        K.relief('stone', *P2(*along((a, b), 0.5)), *n, -0.1, 0.22, [(-4.0, 20.6), (4.0, 20.6), (4.0, 20.9), (-4.0, 20.9)])
        tracery(*P2(*along((a, b), 0.5)), *n, 16.0, 2.4, 3.8, 2)
        for t in (0.36, 0.64):                                        # the belfry's tall paired openings
            K.window(*P2(*along((a, b), t)), 28.6, 1.6, 9.0, *n, shape='pointed', frame='stone', glass='dark', sill=True, bars=False, depth=0.6)
    for cx, cy in ((0.0, ya), (10.5, ya), (10.5, yb), (0.0, yb)):
        turret(cx, cy, 1.25, 36.0, 47.5, 5.5)
lb('stone', 0.0, 10.5, -5.5, 5.5, -0.3, 27.0)
battlements(0.0, 10.5, -5.5, 5.5, 27.0)
wx, wy = N2(-1.0, 0.0)
tracery(*P2(0.0, 0.0), wx, wy, 8.6, 7.0, 13.5, 5, 2)
K.portal(*P2(0.0, 0.0), 0.0, 3.2, 6.0, wx, wy, orders=3, shape='pointed', frame='stone2', inner='shade', door='door', step=0.35)
lb('stone2', 2.5, 9.0, -20.5, -16.0, -0.3, 10.0)                       # the south-west porch, the way in
battlements(2.5, 9.0, -20.5, -16.0, 10.0)
px_, py_ = N2(0.0, -1.0)
K.portal(*P2(5.75, -20.5), 0.0, 3.0, 5.4, px_, py_, orders=3, shape='pointed', frame='stone3', inner='shade', door='door', step=0.3)
for cx in (2.5, 9.0):
    turret(cx, -20.5, 0.6, 8.0, 11.0, 2.4)

# ------------------------------------------------------------------ the nave: clerestory, aisles, flying buttresses
NAVE0, NAVE1 = 10.5, 56.0
BAYS = 7
DIV = [NAVE0 + (NAVE1 - NAVE0) * k / BAYS for k in range(BAYS + 1)]
lb('stone', NAVE0, NAVE1, -6.0, 6.0, -0.3, 24.0)
K.merlons([P2(NAVE0, -6.0), P2(NAVE1, -6.0)], 24.0, closed=False, w=0.8, h=1.1, step=1.5, depth=0.45, role='stone')
K.merlons([P2(NAVE1, 6.0), P2(NAVE0, 6.0)], 24.0, closed=False, w=0.8, h=1.1, step=1.5, depth=0.45, role='stone')
gable('lead', NAVE0, NAVE1, -6.0, 6.0, 24.0, 2.6, True, 3, over=-0.2, lip=0.04)
for sgn in (-1.0, 1.0):
    lb('stone', NAVE0, NAVE1, *sorted((sgn * 6.0, sgn * 12.5)), -0.3, 13.0)
    prism_x('lead', NAVE0, NAVE1, [(sgn * 12.2, 12.6), (sgn * 6.0, 12.6), (sgn * 6.0, 15.6), (sgn * 12.2, 13.1)])
K.merlons([P2(NAVE0, -12.5), P2(NAVE1, -12.5)], 13.0, closed=False, w=0.8, h=1.0, step=1.5, depth=0.45, role='stone')
sx_, sy_ = N2(0.0, -1.0)
for k in range(BAYS):
    xc = 0.5 * (DIV[k] + DIV[k + 1])
    tracery(*P2(xc, -12.5), sx_, sy_, 3.0, 3.8, 7.8, 3, 1)
    tracery(*P2(xc, -6.0), sx_, sy_, 16.2, 3.4, 6.2, 3, 1)
for x in DIV[1:-1]:
    K.buttress(*P2(x, -12.5), sx_, sy_, 1.3, 1.8, 13.8, steps=2, role='stone2', z0=-0.3)
    turret(x, -13.4, 0.5, 13.8, 14.4, 3.0, 'stone2')
    flyer = [(-13.4, 14.4), (-13.4, 16.2), (-6.0, 21.8), (-6.0, 19.9)]
    flyer += [(-6.0 - 7.4 * t, 19.9 - 5.5 * t - 1.5 * math.sin(math.pi * t)) for t in (0.2, 0.4, 0.6, 0.8)]
    prism_x('stone2', x - 0.4, x + 0.4, flyer)
    strip('stone', *P2(x, -6.0), sx_, sy_, 0.7, 15.6, 24.0, 0.3)

# ------------------------------------------------------------------ Bell Harry Tower over the crossing
lb('stone3', 56.0, 68.0, -6.0, 6.0, 20.0, 61.0)
for z in (27.0, 43.6, 60.2):
    K.band('stone', rect(56.0, 68.0, -6.0, 6.0), z, z + 0.5, 0.25)
battlements(56.0, 68.0, -6.0, 6.0, 61.0, 'stone3')
for face in ('-y', '-x'):
    a, b, (nu, nv) = face_points(56.0, 68.0, -6.0, 6.0, face)
    n = N2(nu, nv)
    for z0, z1 in ((27.5, 43.6), (44.1, 60.2)):
        for t in (0.3, 0.7):
            tracery(*P2(*along((a, b), t)), *n, z0 + 1.6, 1.9, z1 - z0 - 3.2, 2, 2, frame='stone3')
        for t in (0.13, 0.5, 0.87):                                   # the panelling between and beside them
            strip('stone3', *P2(*along((a, b), t)), *n, 0.4, z0, z1, 0.3)
        K.relief('stone3', *P2(*along((a, b), 0.5)), *n, -0.1, 0.25, [(-5.4, z0 + 0.6), (5.4, z0 + 0.6), (5.4, z0 + 1.0), (-5.4, z0 + 1.0)])
for cx, cy in ((56.0, -6.0), (68.0, -6.0), (68.0, 6.0), (56.0, 6.0)):
    turret(cx, cy, 1.55, 24.0, 62.4, 6.8)
gable('lead', 56.0, 68.0, -6.0, 6.0, 61.0, 0.6, True, 1, over=-0.3, lip=0.02)

# ------------------------------------------------------------------ the western transepts
for sgn in (-1.0, 1.0):
    y0, y1 = sorted((sgn * 6.0, sgn * 24.0))
    lb('stone', 56.0, 68.0, y0, y1, -0.3, 24.0)
    K.band('stone', rect(56.0, 68.0, y0, y1), 12.5, 12.9, 0.18)
    battlements(56.0, 68.0, y0, y1, 24.0)
    gable('lead', 56.0, 68.0, y0, y1, 24.0, 2.3, False, 2, over=-0.2, lip=0.04)
    yo = y0 if sgn < 0 else y1
    for cx in (56.0, 68.0):
        turret(cx, yo, 1.15, 20.0, 28.5, 4.2)
tracery(*P2(62.0, -24.0), sx_, sy_, 5.2, 8.2, 15.5, 5, 2)
for cx in (56.0, 68.0):
    K.buttress(*P2(cx + (1.0 if cx < 60 else -1.0), -24.0), sx_, sy_, 1.4, 1.8, 22.0, steps=3, role='stone2', z0=-0.3)
tracery(*P2(56.0, -15.0), wx, wy, 9.0, 3.4, 8.5, 3, 1)

# ------------------------------------------------------------------ the quire, its aisles and eastern transepts
lb('stone', 68.0, 112.0, -6.0, 6.0, -0.3, 21.0)
gable('lead', 68.0, 112.0, -6.0, 6.0, 21.0, 6.5, True, 5, over=0.3, lip=0.05)
K.band('stone', rect(68.0, 112.0, -6.0, 6.0), 20.4, 21.0, 0.3)
for sgn in (-1.0, 1.0):
    lb('stone', 68.0, 112.0, *sorted((sgn * 6.0, sgn * 11.0)), -0.3, 12.0)
    prism_x('lead', 68.0, 112.0, [(sgn * 11.3, 11.7), (sgn * 6.0, 11.7), (sgn * 6.0, 14.6), (sgn * 11.3, 12.2)])
for k in range(8):
    x = 70.5 + k * 5.4
    if 88.0 < x < 101.0:
        continue
    for off in (-0.85, 0.85):
        K.window(*P2(x + off, -6.0), 14.0, 1.1, 4.4, sx_, sy_, shape='pointed', frame='stone2', glass='glass', sill=True, bars=False)
    K.window(*P2(x, -11.0), 3.6, 1.7, 5.2, sx_, sy_, shape='round', frame='stone2', glass='glass', sill=True, bars=False)
    K.buttress(*P2(x + 2.7, -11.0), sx_, sy_, 1.1, 1.3, 12.2, steps=2, role='stone2', z0=-0.3)
for sgn in (-1.0, 1.0):
    y0, y1 = sorted((sgn * 11.0, sgn * 21.0))
    lb('stone', 90.0, 99.0, y0, y1, -0.3, 19.0)
    gable('tile2', 90.0, 99.0, y0, y1, 19.0, 5.6, False, 6, over=0.3, lip=0.07)
    yo = y0 if sgn < 0 else y1
    for cx in (90.0, 99.0):
        turret(cx, yo, 1.2, 14.0, 24.5, 4.0)
for x in (92.2, 94.5, 96.8):
    for z in (4.2, 11.6):
        K.window(*P2(x, -21.0), z, 1.2, 5.2, sx_, sy_, shape='round', frame='stone2', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the Trinity Chapel, its round east end, and the Corona
lb('stone', 112.0, 122.0, -10.0, 10.0, -0.3, 20.0)
APSE = [(122.0 + 10.0 * math.cos(a), 10.0 * math.sin(a)) for a in [math.pi * (k / 12 - 0.5) for k in range(13)]]
K.solid('stone', [P2(x, y) for x, y in APSE], -0.3, 20.0)
K.band('stone', [P2(x, y) for x, y in APSE] + [P2(112.0, 10.0), P2(112.0, -10.0)], 19.4, 20.0, 0.3)
gable('lead', 112.0, 122.0, -10.0, 10.0, 20.0, 6.5, True, 5, over=0.3, lip=0.05)
bm = K.bm('lead')
rim = [bm.verts.new(PL.p(*P2(122.0 + 10.4 * math.cos(math.atan2(y, x - 122.0)), 10.4 * math.sin(math.atan2(y, x - 122.0))), 19.9)) for x, y in APSE]
apex = bm.verts.new(PL.p(*P2(122.0, 0.0), 26.5))
for a, b in zip(rim, rim[1:]):
    bm.faces.new((a, b, apex))
for x in (114.5, 119.5):
    tracery(*P2(x, -10.0), sx_, sy_, 5.0, 2.4, 9.0, 2, 1)
for k in range(1, 12):
    a = math.pi * (k / 12 - 0.5)
    nu, nv = math.cos(a), math.sin(a)
    x, y = 122.0 + 10.0 * nu, 10.0 * nv
    n = N2(nu, nv)
    if k < 7:
        K.buttress(*P2(x, y), *n, 1.1, 1.6, 19.6, steps=2, role='stone2', z0=-0.3)
    if k < 6:
        ta = math.pi * ((k + 0.5) / 12 - 0.5)
        tracery(*P2(122.0 + 10.0 * math.cos(ta), 10.0 * math.sin(ta)), *N2(math.cos(ta), math.sin(ta)), 5.0, 2.2, 9.0, 2, 1)
cx_, cy_ = 133.5, 0.0
lathe('corona', M['cbStone'], [(5.4 * S, -0.3 * S), (5.4 * S, 19.0 * S)], PL.p(*P2(cx_, cy_), 0.0), segs=32)
lathe('coronaBand', M['cbStone2'], [(5.62 * S, 18.2 * S), (5.62 * S, 18.8 * S)], PL.p(*P2(cx_, cy_), 0.0), segs=32)
CIRC = [P2(cx_ + 5.4 * math.cos(2 * math.pi * k / 16), cy_ + 5.4 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
K.merlons(CIRC, 19.0, closed=True, w=0.8, h=1.0, step=1.5, depth=0.4, role='stone')
for k in range(5):
    a = math.radians(-100.0 + 30.0 * k)
    K.window(*P2(cx_ + 5.4 * math.cos(a), 5.4 * math.sin(a)), 6.0, 1.3, 6.5, *N2(math.cos(a), math.sin(a)), shape='pointed', frame='stone2', glass='glass',
             sill=True, bars=False)

# ------------------------------------------------------------------ the Great Cloister, the Chapter House
x0, x1, y0, y1 = CLOISTER
g0, g1, h0, h1 = GARTH
for bx0, bx1, by0, by1, face in ((x0, x1, y0, h0, '+y'), (x0, x1, h1, y1, '-y'), (x0, g0, h0, h1, '+x'), (g1, x1, h0, h1, '-x')):
    lb('stone2', bx0, bx1, by0, by1, -0.3, 8.6)
    gable('lead', bx0, bx1, by0, by1, 8.6, 1.8, face in ('+y', '-y'), 2, over=0.25, lip=0.04)
    a, b, (nu, nv) = face_points(bx0, bx1, by0, by1, face)
    if face == '+y':
        a, b = (g0, by1), (g1, by1)
    elif face == '-y':
        a, b = (g1, by0), (g0, by0)
    n = N2(nu, nv)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    for k in range(int(L / 3.6)):
        t = (k + 0.5) / int(L / 3.6)
        K.opening('shade', *P2(*along((a, b), t)), 0.8, 2.6, 4.4, *n, 'pointed', 0.7)
lb('stone', *CHAPTER, -0.3, 18.0)
gable('lead', *CHAPTER, 18.0, 4.6, True, 4, over=0.3, lip=0.05)
tracery(*P2(CHAPTER[0], 31.5), wx, wy, 5.5, 6.0, 10.0, 5, 2)
for x in (58.0, 63.0, 68.0):
    tracery(*P2(x, CHAPTER[2]), sx_, sy_, 6.0, 2.2, 8.0, 2, 1)

# ------------------------------------------------------------------ Christ Church Gate onto the Buttermarket
lb('stone2', *GATE, -0.3, 12.5)
K.merlons([P2(GATE[0], GATE[2]), P2(GATE[1], GATE[2])], 12.5, closed=False, w=0.7, h=1.0, step=1.3, depth=0.4, role='stone3')
K.portal(*P2(30.0, GATE[2]), 0.0, 4.8, 7.2, sx_, sy_, orders=3, shape='pointed', frame='stone3', inner='shade', door='door', step=0.3)
for x in (26.8, 33.2):
    K.portal(*P2(x, GATE[2]), 0.0, 1.5, 3.4, sx_, sy_, orders=1, shape='pointed', frame='stone3', inner='shade', door='door', step=0.25)
    K.window(*P2(x, GATE[2]), 8.4, 1.4, 2.6, sx_, sy_, shape='pointed', frame='stone3', glass='glass', sill=True, bars=False)
K.opening('dark', *P2(30.0, GATE[2]), 8.3, 1.5, 3.2, sx_, sy_, 'pointed', 0.5)
for k in range(10):                                                   # the frieze of painted shields
    x = 24.6 + k * 1.2
    K.relief('gold' if k % 2 else 'blue', *P2(x, GATE[2]), sx_, sy_, -0.1, 0.18, [(-0.3, 7.7), (0.0, 7.35), (0.3, 7.7), (0.3, 8.1), (-0.3, 8.1)])
for k in range(1, 12):
    strip('stone3', *P2(GATE[0] + (GATE[1] - GATE[0]) * k / 12, GATE[2]), sx_, sy_, 0.2, 9.0, 12.4, 0.18)
for x in (23.6, 36.4):
    turret(x, GATE[2] - 0.6, 1.9, -0.3, 16.5, 3.2)

# ------------------------------------------------------------------ the turrets and pinnacles
ROLE_MAT = {'stone2': M['cbStone2'], 'stone3': M['cbStone3']}
for k, (x, y, r, z0, z1, sh, role) in enumerate(TURRETS):
    px, py = P2(x, y)
    lathe(f'turret{k}', ROLE_MAT[role], [(r * S, z0 * S), (r * S, z1 * S)], PL.p(px, py, 0.0), segs=8)
    lathe(f'turretBand{k}', ROLE_MAT[role], [((r + 0.15) * S, (z1 - 0.5) * S), ((r + 0.15) * S, z1 * S)], PL.p(px, py, 0.0), segs=8)
    K.spire(px, py, z1, r, sh, ROLE_MAT[role], sides=8, crockets=role, finial='ball', finial_mat=ROLE_MAT[role], name=f'pinnacle{k}')


# ------------------------------------------------------------------ the city's houses in a ring round the edge
HOUSES = []
FREED = []                      # where the inner ring stood (left out, 24 Dec 2026): lawn with tussocks


def town_ok(s, d, ang, w, dep):
    ta, tb = (-math.sin(ang), math.cos(ang)), (math.cos(ang), math.sin(ang))
    for a, b in ((-w / 2 - 0.5, -dep / 2 - 0.5), (w / 2 + 0.5, -dep / 2 - 0.5), (w / 2 + 0.5, dep / 2 + 0.5), (-w / 2 - 0.5, dep / 2 + 0.5), (0.0, 0.0)):
        ps, pd = s + a * ta[0] + b * tb[0], d + a * ta[1] + b * tb[1]
        if math.hypot(ps, pd) > PL.reach - 1.2:
            return False
        x, y = plan(*xy(ps, pd))
        if near_cath(x, y, 3.5) or any(in_box(x, y, bx, 1.0) for bx in (CLOISTER, CHAPTER, GREEN, GATE, MARKET)) or on_path(x, y, 2.0):
            return False
    return True


def town_house(s, d, ang, w, dep, h, build=True):
    """One of the city's houses: timber-framed on a white render, or brick, or colour-washed; small windows
    on the sides the camera sees, a steep roof of tiles in courses, a chimney. With build=False only its
    footprint is kept (clear of trees and people) and its looks drawn, so everything after stays as it was."""
    ta, tb = (-math.sin(ang), math.cos(ang)), (math.cos(ang), math.sin(ang))

    def at(a, b):
        return xy(s + a * ta[0] + b * tb[0], d + a * ta[1] + b * tb[1])

    HOUSES.append((s, d, 0.5 * max(w, dep) + 0.6))
    style = rng.choice(('timber', 'timber', 'brick', 'render2', 'render3'))
    rise = 0.5 * dep * rng.uniform(0.85, 1.1)
    roof = 'tile' if rng.random() < 0.55 else 'tile2'
    if not build:
        FREED.append((s, d, 0.5 * max(w, dep) + 0.6))
        return
    K.solid('render' if style == 'timber' else style, [at(-w / 2, -dep / 2), at(w / 2, -dep / 2), at(w / 2, dep / 2), at(-w / 2, dep / 2)], -0.3, h)
    faces = [((-w / 2, -dep / 2), (w / 2, -dep / 2), (-tb[0], -tb[1])), ((w / 2, dep / 2), (-w / 2, dep / 2), tb),
             ((w / 2, -dep / 2), (w / 2, dep / 2), ta), ((-w / 2, dep / 2), (-w / 2, -dep / 2), (-ta[0], -ta[1]))]
    storeys = int((h - 0.6) / 3.2)
    for (a0, b0), (a1, b1), n in faces:
        if n[1] > -0.05:
            continue                                                  # a side the camera never sees
        nx, ny = xy(*n)
        L = math.hypot(a1 - a0, b1 - b0)
        cols = max(1, int(L / 2.3))
        for k in range(cols):
            t = (k + 0.5) / cols
            x, y = at(a0 + (a1 - a0) * t, b0 + (b1 - b0) * t)
            for st in range(storeys):
                K.window(x, y, 1.0 + 3.2 * st, 0.9, 1.3, nx, ny, shape='rect', frame='trim', glass='glass', sill=False, bars=False, depth=0.2)
        if style == 'timber':
            posts = int(L / 1.5)
            for k in range(posts + 1):
                x, y = at(a0 + (a1 - a0) * k / posts, b0 + (b1 - b0) * k / posts)
                strip('timber', x, y, nx, ny, 0.2, 3.0, h, 0.06)
            x, y = at(0.5 * (a0 + a1), 0.5 * (b0 + b1))
            for z in (3.0, h - 0.3):
                K.relief('timber', x, y, nx, ny, -0.1, 0.06, [(-L / 2, z), (L / 2, z), (L / 2, z + 0.25), (-L / 2, z + 0.25)])
    bm = K.bm(roof)
    prof = coursed_profile(-dep / 2 - 0.35, dep / 2 + 0.35, h - 0.1, 0.0, h + rise, 6, lip=0.08)
    add_prism(bm, [bm.verts.new(PL.p(*at(-w / 2 - 0.25, b), z)) for b, z in prof], [bm.verts.new(PL.p(*at(w / 2 + 0.25, b), z)) for b, z in prof])
    ca = w / 2 - 1.0
    K.solid('brick', [at(ca - 0.4, 0.3), at(ca + 0.4, 0.3), at(ca + 0.4, 1.1), at(ca - 0.4, 1.1)], h, h + rise + 0.6)


for rc0, dmin, dmax, build in ((64.0, 9.0, 11.0, True), (51.5, 8.0, 10.0, False)):     # the inner ring left out (the user's wish, 24 Dec 2026)
    phi = rng.uniform(0.0, 0.2)
    while phi < 2 * math.pi:
        w, dep = rng.uniform(7.0, 10.5), rng.uniform(dmin, dmax)
        rc = min(rc0, math.sqrt((PL.reach - 1.4) ** 2 - (w / 2 + 0.6) ** 2) - dep / 2 - 0.6)
        s, d = rc * math.cos(phi), rc * math.sin(phi)
        if town_ok(s, d, phi, w, dep):
            town_house(s, d, phi, w, dep, rng.uniform(7.0, 10.5), build)
            phi += (w + 0.5) / rc
        else:
            phi += 1.2 / rc


def clear_of_houses(x, y, g):
    s, d = (x - X0) * CT - y * SN, (x - X0) * SN + y * CT
    return all(math.hypot(s - hs, d - hd) > hr + g for hs, hd, hr in HOUSES)


def freed(x, y):
    """Above 0 on the lawn where the inner ring stood (x, y in the tile's units), growing inwards."""
    px, py = x / S, y / S
    if kind(*plan(px, py)) != 'grass':
        return -1.0
    s, d = px * 0.848 - py * 0.53, px * 0.53 + py * 0.848
    return max((1.0 - math.hypot(s - hs, d - hd) / hr for hs, hd, hr in FREED), default=-1.0)


grass_drifts(area=freed, size=0.016, density=4.0, cap=220, seed=24, colours=('#6a9440', '#7da24a', '#5b8636'))


# ------------------------------------------------------------------ trees in groups about the precinct
TREES = [(44.0, -38.0), (82.0, -47.0), (112.0, -36.0), (128.0, -25.0), (40.0, 26.0), (58.0, 52.0), (86.0, 52.0), (84.0, 31.0), (106.0, 25.0),
         (122.0, 17.0), (16.0, -40.0)]
CROWNS = []
for k, (x, y) in enumerate(TREES):
    for j in range(rng.choice((2, 3, 4))):
        tx, ty = x + rng.uniform(-4.5, 4.5), y + rng.uniform(-4.5, 4.5)
        r = rng.uniform(3.2, 4.4)
        if math.hypot(*P2(tx, ty)) + r > PL.reach - 1.5 or near_cath(tx, ty, r + 0.8) or on_path(tx, ty, 1.2) or not clear_of_houses(tx, ty, r):
            continue
        if in_box(tx, ty, CLOISTER) and not in_box(tx, ty, GARTH, -r) or in_box(tx, ty, CHAPTER, r) or in_box(tx, ty, GATE, r):
            continue
        h = rng.uniform(10.0, 13.0)
        cylinder(f'trunk{k}_{j}', M['cbTrunk'], 0.35 * S, h * 0.6 * S, PL.p(*P2(tx, ty), 0.0), segs=8, r2=0.24 * S)
        for i in range(5):
            a = 2 * math.pi * i / 5 + rng.uniform(-0.3, 0.3)
            rr = r * 0.35 if i else 0.0
            CROWNS.append((PL.p(*P2(tx + rr * math.cos(a), ty + rr * math.sin(a)), h * 0.72 + rng.uniform(-0.4, 0.6)), r * rng.uniform(0.62, 0.75) * S, 0.85))
blob_cloud('treeCrowns', M['cbCrown'], CROWNS, subdivisions=2)

# ------------------------------------------------------------------ lamps along the walks, visitors
for line in PATHS:
    for a, b in zip(line, line[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        tu, tv = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for dist in range(7, int(L) - 3, 14):
            x, y = a[0] + tu * dist + 2.4 * tv, a[1] + tv * dist - 2.4 * tu
            if math.hypot(*P2(x, y)) < PL.reach - 3.0 and not near_cath(x, y, 1.0) and clear_of_houses(x, y, 0.5):
                K.lamp(*P2(x, y), h=3.8, role='iron')
SPOTS = []
for _ in range(2500):
    if len(SPOTS) >= 62:
        break
    x, y = rng.uniform(-2.0, 140.0), rng.uniform(-66.0, 58.0)
    if math.hypot(*P2(x, y)) > PL.reach - 3.0 or near_cath(x, y, 0.9) or not clear_of_houses(x, y, 0.4) or in_box(x, y, GATE, 0.8):
        continue
    if not (on_path(x, y, 1.3) or near_cath(x, y, 4.0) or in_box(x, y, MARKET)) or any(math.hypot(x - p, y - q) < 1.8 for p, q in SPOTS):
        continue
    SPOTS.append((x, y))
K.people([(*P2(x, y), 0.0) for x, y in SPOTS], PL.people_scale(1.5), seed=597)

K.build({'stone': M['cbStone'], 'stone2': M['cbStone2'], 'stone3': M['cbStone3'], 'lead': M['cbLead'], 'tile': M['cbTile'], 'tile2': M['cbTile2'],
         'glass': M['cbGlass'], 'dark': M['cbDark'], 'shade': M['cbDark'], 'door': M['cbDoor'], 'render': M['cbRender'], 'render2': M['cbRender2'],
         'render3': M['cbRender3'], 'brick': M['cbBrick'], 'timber': M['cbTimber'], 'trim': M['cbTrim'], 'gold': M['cbGold'], 'blue': M['cbBlue'],
         'iron': M['cbIron'], 'lampGlass': M['cbLampGlass']})
render('canterbury-cathedral')
