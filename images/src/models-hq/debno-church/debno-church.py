# The Church of St Michael the Archangel at Dębno Podhalańskie, one of the Wooden Churches of Southern
# Małopolska (Poland), in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres. The
# larch church of the late 15th century: its nave and the narrower chancel with its three-sided east
# end, the walls clad in shingles on a field-stone sill, small framed windows and the south door; the
# low skirt roof (the soboty) round them; one tall, steep roof of shingles over both, its ridge turret
# with an onion cap and cross; at the west the post-built tower with its sloping boarded walls, the
# west door, the overhanging belfry with its arched openings, the tented roof, needle, ball and cross;
# the churchyard's board fence under its own little shingle roof, the roofed gate, the gravel path to
# the door, the village lane in front, the old trees behind, people.
# Run: blender -b --factory-startup -P debno-church.py -- debno-church-1024.png 1024 debno-church.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material
from scenery import wood, grass_drifts

setup()
rng = random.Random(1490)
PL = Plan(0.085, origin=(0.5, -1.5))
S = PL.S
M['dbGrass'] = material('dbGrass', '#7fa54e', 0.9, vary='#6f9645', vary_scale=6, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['dbGrass']   # hq.py paints the rim as the ground meeting it
M['dbShingle'] = cavity(banded(material('dbShingle', '#6d6153', 0.9, vary='#5b5145', vary_scale=40, bump=0.6, bump_scale=420), 'Z', 1.0 / (0.32 * S), 0.8), 0.02, 0.45)
M['dbWall'] = cavity(banded(material('dbWall', '#5e4433', 0.9, vary='#4f392b', vary_scale=40, bump=0.6, bump_scale=420), 'Z', 1.0 / (0.26 * S), 0.75), 0.02, 0.45)
M['dbBoards'] = cavity(boarded(material('dbBoards', '#6a5240', 0.85, vary='#5a4535', vary_scale=30, bump=0.3, bump_scale=200), 0.28 * S, 0.4), 0.02, 0.45)
M['dbStone'] = cavity(masonry('dbStone', '#a59d8f', '#6f685e', scale=40.0, rough=0.9, vary='#968e80'), 0.02, 0.45)
M['dbWood'] = wood_material('dbWood', '#8a6440', '#5c3f26')
M['dbDark'] = material('dbDark', '#211a14', 0.95)
M['dbIron'] = material('dbIron', '#2a2826', 0.45, metallic=0.6)
M['dbPath'] = material('dbPath', '#cbbd9e', 0.9, vary='#b8a989', vary_scale=60, bump=0.3, bump_scale=600)
M['dbLane'] = material('dbLane', '#8a867e', 0.85, vary='#7e7a73', vary_scale=40, bump=0.2, bump_scale=500)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def skirt(role, pts, z, out, drop, th=0.22, closed=True):
    """A skirt roof round walls (the soboty): from the wall line at height z out `out` metres and down
    `drop`, th thick, mitred at its corners; an open run ends square. pts run anticlockwise."""
    n = len(pts)
    norms = []
    for k in range(n if closed else n - 1):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]
        length = math.hypot(bx - ax, by - ay)
        norms.append(((by - ay) / length, -(bx - ax) / length))
    ms = []
    for k in range(n):
        if closed or 0 < k < n - 1:
            a, b = norms[k - 1], norms[k]
        else:
            a = b = norms[0] if k == 0 else norms[-1]
        d = 1.0 + a[0] * b[0] + a[1] * b[1]
        ms.append(((a[0] + b[0]) / d, (a[1] + b[1]) / d))
    bm = K.bm(role)
    inner = [bm.verts.new(PL.p(x, y, z)) for x, y in pts]
    outer = [bm.verts.new(PL.p(x + out * mx, y + out * my, z - drop)) for (x, y), (mx, my) in zip(pts, ms)]
    outer_lo = [bm.verts.new(PL.p(x + out * mx, y + out * my, z - drop - th)) for (x, y), (mx, my) in zip(pts, ms)]
    inner_lo = [bm.verts.new(PL.p(x - 0.05 * mx, y - 0.05 * my, z - th)) for (x, y), (mx, my) in zip(pts, ms)]
    for k in range(n if closed else n - 1):
        j = (k + 1) % n
        bm.faces.new((inner[k], outer[k], outer[j], inner[j]))
        bm.faces.new((outer[k], outer_lo[k], outer_lo[j], outer[j]))
        bm.faces.new((outer_lo[k], inner_lo[k], inner_lo[j], outer_lo[j]))
        bm.faces.new((inner_lo[k], inner[k], inner[j], inner_lo[j]))
    if not closed:
        bm.faces.new((inner[0], inner_lo[0], outer_lo[0], outer[0]))
        bm.faces.new((inner[-1], outer[-1], outer_lo[-1], inner_lo[-1]))


def needle(role, cx, cy, z0, half, h):
    """A square needle spire."""
    bm = K.bm(role)
    sq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    add_prism(bm, [bm.verts.new(PL.p(cx + half * a, cy + half * b, z0)) for a, b in sq], [bm.verts.new(PL.p(cx + 0.03 * a, cy + 0.03 * b, z0 + h)) for a, b in sq])


def cross(x, y, z, h=1.5, name='cross'):
    tube(name + 'Post', M['dbIron'], [PL.p(x, y, z), PL.p(x, y, z + h)], 0.06 * S)
    tube(name + 'Bar', M['dbIron'], [PL.p(x, y - 0.42, z + h * 0.68), PL.p(x, y + 0.42, z + h * 0.68)], 0.055 * S)


def framed(x, y, nx, ny, z, w, h, shape='rect'):
    """A small window or door, dark in its plank frame."""
    K.opening('dark', x, y, z, w, h, nx, ny, shape, 0.32)
    top = z + h + 0.18 + (w * 0.5 if shape == 'round' else 0.0)
    K.relief('wood', x, y, nx, ny, -0.08, 0.12, [(-w / 2 - 0.16, z - 0.15), (w / 2 + 0.16, z - 0.15), (w / 2 + 0.16, z + h), (0.0, top), (-w / 2 - 0.16, z + h)])


# ------------------------------------------------------------------ the nave and the chancel: sill, shingled walls, windows, the south door
NX0, NX1, NY, ZW = -5.0, 4.0, 4.2, 4.8              # the nave's ends, its half-width, its walls' top
CXA, CX1, CY = 9.2, 10.4, 3.2                       # where the chancel's end turns, its east end, its half-width
NAVE = [(NX0, -NY), (NX1, -NY), (NX1, NY), (NX0, NY)]
CHANCEL = [(NX1 - 0.3, -CY), (CXA, -CY), (CX1, -1.7), (CX1, 1.7), (CXA, CY), (NX1 - 0.3, CY)]
K.solid('stone', offset_outline(NAVE, 0.22), -0.2, 0.6)
K.solid('stone', offset_outline(CHANCEL, 0.22), -0.2, 0.58)
K.solid('wall', NAVE, 0.5, ZW)
K.solid('wall', CHANCEL, 0.5, ZW - 0.05)
for x in (-2.6, 1.2):
    framed(x, -NY, 0.0, -1.0, 1.15, 0.6, 0.85)
    framed(x, NY, 0.0, 1.0, 1.15, 0.6, 0.85)
framed(6.6, -CY, 0.0, -1.0, 1.15, 0.6, 0.85)
framed(6.6, CY, 0.0, 1.0, 1.15, 0.6, 0.85)
DX = -3.4                                           # the south door in its carved frame
K.opening('dark', DX, -NY, 0.55, 1.15, 1.75, 0.0, -1.0, 'round', 0.36)
K.relief('wood', DX, -NY, 0.0, -1.0, -0.08, 0.15, [(-0.95, 0.5), (0.95, 0.5), (0.95, 2.3), (0.0, 2.75), (-0.95, 2.3)])
K.box('stone', DX - 1.0, -NY - 0.9, DX + 1.0, -NY - 0.1, -0.2, 0.32)      # its step

# ------------------------------------------------------------------ the soboty: the skirt roof round the walls
skirt('shingle', NAVE, 3.25, 1.45, 0.75)
skirt('shingle', [(NX1 - 0.05, -CY), (CXA, -CY), (CX1, -1.7), (CX1, 1.7), (CXA, CY), (NX1 - 0.05, CY)], 3.25, 1.45, 0.75, closed=False)

# ------------------------------------------------------------------ the tall roof over nave and chancel, its ridge turret
ZE, ZR = 4.25, 14.2                                 # the eaves' underside, the ridge
EAVE = 0.9
K.prism_x('shingle', NX0 - 0.7, NX1 + 0.6, coursed_profile(-NY - EAVE, NY + EAVE, ZE, 0.0, ZR, 18, 0.09))
AXR = CXA + 0.43                                    # where the chancel's ridge ends and its end's hips begin
K.prism_x('shingle', NX1 - 0.3, AXR, coursed_profile(-CY - EAVE, CY + EAVE, ZE, 0.0, ZR - 0.03, 18, 0.09))
bm = K.bm('shingle')                                 # the hipped roof over the three-sided east end
eaves = [(AXR, -CY - EAVE), (CX1 + EAVE, -2.02), (CX1 + EAVE, 2.02), (AXR, CY + EAVE)]
ev = [bm.verts.new(PL.p(x, y, ZE)) for x, y in eaves]
apex = bm.verts.new(PL.p(AXR, 0.0, ZR - 0.03))
for k in range(3):
    bm.faces.new((ev[k], ev[k + 1], apex))
bm.faces.new((ev[3], ev[0], apex))
bm.faces.new(list(reversed(ev)))
K.box('wood', NX0 - 0.7, -0.13, AXR, 0.13, ZR - 0.2, ZR + 0.12)               # the ridge board
TUX = 1.4                                            # the ridge turret
K.box('boards', TUX - 0.6, -0.6, TUX + 0.6, 0.6, 12.6, 15.5)
for nx, ny in ((0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    K.opening('dark', TUX + nx * 0.6, ny * 0.6, 14.25, 0.32, 0.75, nx, ny, 'round', 0.2)
K.band('wood', [(TUX - 0.6, -0.6), (TUX + 0.6, -0.6), (TUX + 0.6, 0.6), (TUX - 0.6, 0.6)], 15.3, 15.5, 0.08)
K.hip('shingle', TUX - 0.6, -0.6, TUX + 0.6, 0.6, 15.45, 0.35, over=0.3)
lathe('dbOnion', M['dbShingle'], [(0.5 * S, 0.0), (0.72 * S, 0.35 * S), (0.64 * S, 0.85 * S), (0.32 * S, 1.3 * S), (0.1 * S, 1.65 * S), (0.07 * S, 2.0 * S), (0.0, 2.1 * S)],
      PL.p(TUX, 0.0, 15.6), segs=24, smooth=True)
cross(TUX, 0.0, 17.6, 1.3, 'turretCross')

# ------------------------------------------------------------------ the tower: sloping boarded walls, the overhanging belfry, the tented roof
TC, TB, TT, ZT = -7.4, 2.6, 1.9, 10.6                # its middle, its half-width at the ground and at the top, its top
bm = K.bm('boards')
sq = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
add_prism(bm, [bm.verts.new(PL.p(TC + TB * a, TB * b, -0.2)) for a, b in sq], [bm.verts.new(PL.p(TC + TT * a, TT * b, ZT)) for a, b in sq])
K.solid('stone', [(TC - TB - 0.2, -TB - 0.2), (TC + TB, -TB - 0.2), (TC + TB, TB + 0.2), (TC - TB - 0.2, TB + 0.2)], -0.2, 0.45)


def tower_half(z):
    return TB + (TT - TB) * z / ZT


h33 = tower_half(3.25)
skirt('shingle', [(-5.05, h33), (TC - h33, h33), (TC - h33, -h33), (-5.05, -h33)], 3.25, 1.4, 0.75, closed=False)
xw = TC - tower_half(1.0)                            # the west door
K.opening('dark', xw - 0.02, 0.0, 0.3, 1.25, 1.85, -1.0, 0.0, 'round', 0.42)
K.relief('wood', xw - 0.02, 0.0, -1.0, 0.0, -0.3, 0.17, [(-1.0, 0.3), (1.0, 0.3), (1.0, 2.15), (0.0, 2.75), (-1.0, 2.15)])
for z in (5.4, 7.8):                                 # slit windows
    hz = tower_half(z + 0.4)
    K.opening('dark', TC, -hz, z, 0.32, 0.85, 0.0, -1.0, 'rect', 0.3)
    K.opening('dark', TC - hz, 0.0, z, 0.32, 0.85, -1.0, 0.0, 'rect', 0.3)
BH, ZB0, ZB1 = 2.55, 10.4, 13.4                      # the belfry: its half-width, floor, top
BSQ = [(TC - BH, -BH), (TC + BH, -BH), (TC + BH, BH), (TC - BH, BH)]
K.box('boards', TC - BH, -BH, TC + BH, BH, ZB0, ZB1)
skirt('shingle', BSQ, ZB0 + 0.35, 0.45, 0.55, th=0.16)                       # its flared apron
K.band('wood', BSQ, ZB0 + 0.85, ZB0 + 1.0, 0.08)                              # the sill and head beams
K.band('wood', BSQ, ZB1 - 0.25, ZB1, 0.1)
for nx, ny in ((0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    for u in (-1.65, -0.55, 0.55, 1.65):
        x, y = TC + nx * BH - ny * u, ny * BH + nx * u
        K.opening('dark', x, y, ZB0 + 1.15, 0.62, 1.25, nx, ny, 'round', 0.26)
K.hip('shingle', TC - BH, -BH, TC + BH, BH, ZB1 - 0.05, 3.6, over=0.6)
needle('shingle', TC, 0.0, ZB1 + 2.9, 0.3, 2.9)
K.blob('iron', TC, 0.0, ZB1 + 5.85, 0.24)
cross(TC, 0.0, ZB1 + 5.95, 1.5, 'towerCross')

# ------------------------------------------------------------------ the churchyard: the roofed board fence and its gate
FX0, FX1, FY0, FY1, FR = -12.6, 13.6, -8.2, 7.6, 3.2
GX = DX                                              # the gate, on the path to the south door


def run(a, b, step=2.4):
    n = max(1, int(round(math.hypot(b[0] - a[0], b[1] - a[1]) / step)))
    return [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]


def arc(cx, cy, a0):
    return [(cx + FR * math.cos(math.radians(a0 + 22.5 * k)), cy + FR * math.sin(math.radians(a0 + 22.5 * k))) for k in range(4)]


LOOP = (run((FX0 + FR, FY0), (GX - 1.5, FY0)) + [(GX - 1.5, FY0)] + run((GX + 1.5, FY0), (FX1 - FR, FY0)) + arc(FX1 - FR, FY0 + FR, -90)
        + run((FX1, FY0 + FR), (FX1, FY1 - FR)) + arc(FX1 - FR, FY1 - FR, 0) + run((FX1 - FR, FY1), (FX0 + FR, FY1)) + arc(FX0 + FR, FY1 - FR, 90)
        + run((FX0, FY1 - FR), (FX0, FY0 + FR)) + arc(FX0 + FR, FY0 + FR, 180))
bmw, bmr = K.bm('boards'), K.bm('shingle')
for k, a in enumerate(LOOP):
    b = LOOP[(k + 1) % len(LOOP)]
    if abs(a[1] - FY0) < 0.01 and abs(b[1] - FY0) < 0.01 and a[0] < GX < b[0]:
        continue                                     # the gateway
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = (b[1] - a[1]) / length, -(b[0] - a[0]) / length
    PL.solid(bmw, [(a[0] - nx * 0.06, a[1] - ny * 0.06), (b[0] - nx * 0.06, b[1] - ny * 0.06), (b[0] + nx * 0.06, b[1] + ny * 0.06), (a[0] + nx * 0.06, a[1] + ny * 0.06)], -0.2, 1.62)
    prof = [(-0.42, 1.55), (0.42, 1.55), (0.0, 1.95)]
    add_prism(bmr, [bmr.verts.new(PL.p(a[0] + nx * u, a[1] + ny * u, z)) for u, z in prof], [bmr.verts.new(PL.p(b[0] + nx * u, b[1] + ny * u, z)) for u, z in prof])
    K.box('wood', a[0] - 0.11, a[1] - 0.11, a[0] + 0.11, a[1] + 0.11, -0.2, 1.56)
for sx in (-1, 1):                                    # the gate's posts, lintel and roof
    K.box('wood', GX + sx * 1.5 - 0.24, FY0 - 0.24, GX + sx * 1.5 + 0.24, FY0 + 0.24, -0.2, 3.0)
K.box('wood', GX - 1.85, FY0 - 0.3, GX + 1.85, FY0 + 0.3, 2.75, 3.1)
for sx in (-1, 1):                                    # its knee braces
    K.relief('wood', GX, FY0, 0.0, -1.0, -0.08, 0.08, [(sx * 1.3, 2.8), (sx * 0.7, 2.8), (sx * 1.3, 2.15)])
K.prism_x('shingle', GX - 2.3, GX + 2.3, [(FY0 - 1.0, 3.0), (FY0 + 1.0, 3.0), (FY0, 4.25)])
K.box('wood', GX - 0.07, FY0 - 0.07, GX + 0.07, FY0 + 0.07, 4.1, 5.1)
K.box('wood', GX - 0.38, FY0 - 0.07, GX + 0.38, FY0 + 0.07, 4.7, 4.82)

# ------------------------------------------------------------------ the path, the lane, the trees, the grass, people
LY, LW = -12.3, 3.6                                  # the village lane
slab('dbLane', M['dbLane'], [PL.xy(x, y) for x, y in ((-30.0, LY - LW / 2), (30.0, LY - LW / 2), (30.0, LY + LW / 2), (-30.0, LY + LW / 2))], G - 0.003, G, margin=0.006, ground=False)
slab('dbPath', M['dbPath'], [PL.xy(x, y) for x, y in ((DX - 1.0, LY + LW / 2 - 0.05), (DX + 1.0, LY + LW / 2 - 0.05), (DX + 1.0, -NY - 0.85), (DX - 1.0, -NY - 0.85))], G - 0.002, G + 0.002, margin=0.006, ground=False)


def tile_to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def keep_clear(x, y, r):
    xm, ym = tile_to_m(x, y)
    m = r / S + 0.5
    return (FX0 - m < xm < FX1 + m and FY0 - m < ym < FY1 + m) or abs(ym - LY) < LW / 2 + m


wood(area=[(-1.5, -0.1), (1.5, -0.1), (1.5, 1.5), (-1.5, 1.5)], kind='broadleaf', size=0.15, cap=90, seed=14, avoid=keep_clear)
grass_drifts(area=[(-1.5, -1.5), (1.5, -1.5), (1.5, PL.xy(0, LY - LW / 2 - 0.6)[1]), (-1.5, PL.xy(0, LY - LW / 2 - 0.6)[1])], cap=110, seed=17)
K.people([(DX - 0.4, -9.6), (DX + 0.5, -10.2), (DX + 0.3, -6.6), (-8.0, -6.4), (4.5, -6.6), (-11.2, 0.9), (6.0, LY + 0.6), (-1.0, -6.9)],
         PL.people_scale(exaggerate=1.5), seed=1490)

K.build({'wall': M['dbWall'], 'shingle': M['dbShingle'], 'boards': M['dbBoards'], 'stone': M['dbStone'], 'wood': M['dbWood'],
         'dark': M['dbDark'], 'iron': M['dbIron']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('debno-church')
