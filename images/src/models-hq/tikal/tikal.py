# Tikal in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres round the Great Plaza and
# seen from the south-west. Temple I, the Temple of the Great Jaguar, on the plaza's east side: its nine
# terraces each sloping in, their corners set in and an apron moulding standing out round each, the steep
# stair up its west face to the temple on top, the doorway set deep in its orders under a wooden lintel,
# the medial moulding, the upper façade and cornice, and the roof comb in two stepped tiers of stone with
# its framed panels and the seated ruler standing out on its face. Temple II facing it across the plaza in
# three great terraces, its stair on the east face, its temple and comb. Between them at the back the North
# Acropolis: its platform in two stepped stages, the broad stair, and its small temples on top, each on its
# terraces with its stair, doorway and comb. On the plaza the row of stelae, carved in relief, with their
# round altars, two under thatched shelters; a sascab path; visitors. The rainforest only at the back and
# the sides, lower than the temples.
# Run: blender -b --factory-startup -P tikal.py -- tikal-1024.png 1024 tikal.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup(base=False)
S = 0.024
OY = 10.0                                       # the layout moved forward on the tile, so the back has room for the forest
PL = Plan(S, origin=(0.0, OY))
THETA = math.radians(-6.0)                      # the plaza's axis turned so Temple I's stair shows and Temple II clears the acropolis
TURN = Matrix.Rotation(THETA, 4, 'Z')

STONE = cavity(masonry('tkStone', '#b4ac9a', '#8c8474', scale=1.0 / (0.5 * S), rough=0.9, vary='#a39b89'), 0.04, 0.55)
TRIM = cavity(material('tkTrim', '#c6beac', 0.85, vary='#b5ad9a', vary_scale=1.0 / (1.5 * S), bump=0.2, bump_scale=1.0 / (0.2 * S)), 0.03, 0.55)
STAIR = cavity(material('tkStair', '#aea693', 0.9, vary='#9c9482', vary_scale=1.0 / (2.0 * S), bump=0.25, bump_scale=1.0 / (0.25 * S)), 0.03, 0.5)
COMB = cavity(material('tkComb', '#a29a89', 0.9, vary='#8f8777', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)), 0.04, 0.5)
SHADE = material('tkShade', '#29241f', 0.95)
WOOD = material('tkWood', '#5a4030', 0.8)
STELA = cavity(material('tkStela', '#aaa291', 0.9, vary='#968e7d', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 0.03, 0.5)
THATCH = thatch('tkThatch', '#b99c62', '#8b7042')
LAWN = material('tkLawn', '#6c9b45', 0.9, vary='#79a852', vary_scale=4, bump=0.3, bump_scale=200)
FLOOR = material('tkForestFloor', '#557238', 0.95, vary='#4b6631', vary_scale=6, bump=0.35, bump_scale=200)
PATH = material('tkSascab', '#c8bda3', 0.95, vary='#b9ae95', vary_scale=40, bump=0.3, bump_scale=400)
MATS = {'stone': STONE, 'trim': TRIM, 'stair': STAIR, 'comb': COMB, 'shade': SHADE, 'wood': WOOD, 'stela': STELA, 'thatch': THATCH}

T1X, T1Y = 35.0, -1.0                           # Temple I
T2X, T2Y = -35.0, 1.0                           # Temple II
NAX, NAY = 2.0, 33.0                            # the North Acropolis


def local(x, y):
    """A tile point back in the layout's metres."""
    c, s = math.cos(-THETA), math.sin(-THETA)
    X, Y = x / S, y / S
    return X * c - Y * s, X * s + Y * c + OY


# ------------------------------------------------------------------ the ground: the plaza's lawn, the forest floor, the sascab path
def ground_pick(z, nz, x, y):
    X, Y = local(x, y)
    if (abs(X - 1.0) < 2.2 and Y < 0.0) or (abs(Y) < 1.6 and -13.5 < X < 16.0):
        return 2
    if Y > 46.0 or abs(X) > 58.0:
        return 1
    return 0


ground_tile(lambda x, y: 0.0, [LAWN, FLOOR, PATH], ground_pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the parts of a Maya temple
def notched(cx, cy, hx, hy, n):
    """A rectangle's outline with its corners set in by n."""
    return [(cx - hx + n, cy - hy), (cx + hx - n, cy - hy), (cx + hx - n, cy - hy + n), (cx + hx, cy - hy + n), (cx + hx, cy + hy - n),
            (cx + hx - n, cy + hy - n), (cx + hx - n, cy + hy), (cx - hx + n, cy + hy), (cx - hx + n, cy + hy - n), (cx - hx, cy + hy - n),
            (cx - hx, cy - hy + n), (cx - hx + n, cy - hy + n)]


def rect(cx, cy, hx, hy):
    return [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)]


def frustum(role, lo, hi, z0, z1):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in lo], [bm.verts.new(PL.p(x, y, z1)) for x, y in hi])


def terraces(cx, cy, hx, hy, n, height, batter, ledge, notch, z0=0.0, apron=0.4):
    """A pyramid in n terraces, each sloping in by `batter`, its corners set in, an apron moulding standing
    out round its upper part, the next set back by `ledge`. Returns the summit's half sizes."""
    H = height / n
    for k in range(n):
        za, zb = z0 + H * k, z0 + H * (k + 1)
        frustum('stone', notched(cx, cy, hx, hy, notch), notched(cx, cy, hx - batter, hy - batter, notch), za - (0.6 if k == 0 else 0.05), zb)
        a0, a1 = zb - min(1.4, 0.4 * H), zb - min(0.5, 0.15 * H)
        f = (a1 - za) / H
        K.solid('trim', notched(cx, cy, hx - batter * f + apron, hy - batter * f + apron, notch), a0, a1)
        hx, hy = hx - batter - ledge, hy - batter - ledge
    return hx + ledge, hy + ledge


def stair(cx, cy, nx, ny, half_w, d_foot, d_top, z0, z1, step=0.75):
    """A stair up a pyramid's face (outward normal nx, ny along an axis), its foot d_foot out from the
    centre at z0, its head d_top out at z1: every step a riser and a tread."""
    z1 += 0.03                                                # its last tread a hair above the summit, never in its plane
    n = max(4, int(round((z1 - z0) / step)))
    dd = (d_top - d_foot) / n
    prof = [(d_foot, z0 - 0.6)]
    for k in range(n):
        d, zb = d_foot + dd * k, z0 + (z1 - z0) * (k + 1) / n
        prof += [(d, zb), (d + dd, zb)]
    prof += [(d_top - 1.5, z1), (d_top - 1.5, z0 - 0.6)]
    if nx:
        K.prism_y('stair', cy - half_w, cy + half_w, [(cx + nx * d, z) for d, z in prof])
    else:
        K.prism_x('stair', cx - half_w, cx + half_w, [(cy + ny * d, z) for d, z in prof])
    return n


def obox(role, cx, cy, nx, ny, hd, hw, z0, z1):
    """A box hd deep along the normal (nx, ny) and hw wide across it."""
    if nx:
        K.box(role, cx - hd, cy - hw, cx + hd, cy + hw, z0, z1)
    else:
        K.box(role, cx - hw, cy - hd, cx + hw, cy + hd, z0, z1)


def panel(x, y, nx, ny, u0, u1, z0, z1, out, role='trim'):
    K.relief(role, x, y, nx, ny, -0.1, out, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def comb_face(x, y, nx, ny, hw, z0, z1, figure):
    """A roof comb tier's face: its panel framed by a moulding standing out, the seated figure on it."""
    w, h = 2 * hw - 0.9, z1 - z0 - 0.9
    K.relief('comb', x, y, nx, ny, -0.1, 0.3, [(u, z0 + 0.45 + v) for u, v in K.arch_band(w, h, w - 0.7, h - 0.5, 'rect')])
    panel(x, y, nx, ny, -w / 2, w / 2, z0 + 0.35, z0 + 0.62, 0.34, 'comb')
    if figure:                                                # the ruler seated, his headdress spread over him
        hb = min(1.0, hw * 0.3)
        panel(x, y, nx, ny, -hb * 1.5, hb * 1.5, z0 + 0.65, z0 + 0.65 + h * 0.18, 0.55, 'comb')     # the throne
        panel(x, y, nx, ny, -hb, hb, z0 + 0.65 + h * 0.18, z0 + 0.65 + h * 0.58, 0.7, 'comb')       # the body
        for s in (-1.0, 1.0):
            panel(x, y, nx, ny, s * hb, s * hb * 1.7, z0 + 0.65 + h * 0.3, z0 + 0.65 + h * 0.46, 0.6, 'comb')   # the arms
        panel(x, y, nx, ny, -hb * 0.55, hb * 0.55, z0 + 0.65 + h * 0.58, z0 + 0.65 + h * 0.8, 0.8, 'comb')  # the head
        panel(x, y, nx, ny, -hb * 1.4, hb * 1.4, z0 + 0.65 + h * 0.8, z0 + 0.65 + h * 0.95, 0.65, 'comb')  # the headdress


def temple(cx, cy, nx, ny, hd, hw, z, wall, frieze, door, tiers=(), back=0.0):
    """The temple on a summit, its doorway to (nx, ny): the basal platform, the walls up to the medial
    moulding, the upper façade leaning out to the cornice, and the roof comb over the back in stepped tiers."""
    ex, ey = (hd, hw) if nx else (hw, hd)
    K.solid('stone', notched(cx, cy, ex + 0.9, ey + 0.9, 0.5), z - 0.05, z + 1.2)
    K.band('trim', rect(cx, cy, ex + 0.9, ey + 0.9), z + 0.85, z + 1.25, 0.22)
    zw = z + 1.2
    zm = zw + wall
    K.box('stone', cx - ex, cy - ey, cx + ex, cy + ey, zw - 0.05, zm)
    K.band('trim', rect(cx, cy, ex, ey), zm - 0.3, zm + 0.25, 0.38)
    zf = zm + frieze
    frustum('stone', rect(cx, cy, ex + 0.02, ey + 0.02), rect(cx, cy, ex + 0.3, ey + 0.3), zm + 0.2, zf)
    K.band('trim', rect(cx, cy, ex + 0.3, ey + 0.3), zf - 0.5, zf, 0.4)
    K.box('trim', cx - ex - 0.2, cy - ey - 0.2, cx + ex + 0.2, cy + ey + 0.2, zf - 0.1, zf + 0.3)
    dw, dh = door
    px, py = cx + nx * hd, cy + ny * hd
    K.portal(px, py, zw, dw, dh, nx, ny, orders=2, shape='rect', frame='trim', inner='stone', door='shade', step=0.45)
    panel(px, py, nx, ny, -dw / 2 - 0.25, dw / 2 + 0.25, zw + dh, zw + dh + 0.32, 0.46, 'wood')      # the wooden lintel
    z0 = zf + 0.25
    for k, (cw, cd, h) in enumerate(tiers):                   # the comb: tiers stepping back and in, framed on both faces
        ccx, ccy = cx - nx * back, cy - ny * back
        obox('comb', ccx, ccy, nx, ny, cd, cw, z0 - 0.05, z0 + h)
        ex2, ey2 = (cd, cw) if nx else (cw, cd)
        K.band('trim', rect(ccx, ccy, ex2, ey2), z0 + h - 0.35, z0 + h + 0.05, 0.25)
        comb_face(ccx + nx * cd, ccy + ny * cd, nx, ny, cw, z0, z0 + h - 0.4, figure=(k == 0))
        comb_face(ccx - nx * cd, ccy - ny * cd, -nx, -ny, cw, z0, z0 + h - 0.4, figure=False)
        z0 += h


# ------------------------------------------------------------------ Temple I, the Great Jaguar, its stair up the west face
tx, ty = terraces(T1X, T1Y, 15.0, 16.0, 9, 30.0, 0.45, 0.55, 1.4)
stair(T1X, T1Y, -1.0, 0.0, 4.2, 15.0 + 4.5, tx - 0.55, 0.0, 30.0)
temple(T1X + 0.6, T1Y, -1.0, 0.0, 4.2, 5.2, 30.0, 3.8, 2.2, (2.0, 2.9), tiers=((4.5, 1.6, 5.6), (3.5, 1.2, 4.6)), back=1.7)

# Temple II, facing it from the west, its stair up the east face
ux, uy = terraces(T2X, T2Y, 17.0, 16.0, 3, 21.0, 1.4, 1.6, 2.0)
stair(T2X, T2Y, 1.0, 0.0, 4.5, 17.0 + 5.0, ux - 0.5, 0.0, 21.0)
temple(T2X - 0.4, T2Y, 1.0, 0.0, 3.8, 5.0, 21.0, 3.6, 2.0, (2.0, 2.7), tiers=((4.3, 1.5, 5.0), (3.3, 1.1, 3.6)), back=1.3)

# ------------------------------------------------------------------ the North Acropolis: its platform, stair and temples
terraces(NAX, NAY, 27.0, 13.0, 1, 2.6, 0.3, 0.0, 1.0)
terraces(NAX, NAY + 1.0, 24.0, 10.5, 2, 7.0, 0.6, 0.5, 1.2, z0=2.5)
stair(NAX, NAY, 0.0, -1.0, 6.0, 13.0 + 3.5, 9.0, 0.0, 9.5, step=0.7)
for (x, y, hx, hy, n, h, tiers) in ((NAX - 13.0, NAY - 3.5, 5.0, 4.4, 3, 8.0, ((2.4, 0.7, 2.6),)),
                                    (NAX + 13.0, NAY - 3.5, 5.4, 4.6, 3, 9.0, ((2.6, 0.7, 3.0),)),
                                    (NAX, NAY + 4.5, 7.0, 5.4, 4, 12.5, ((3.4, 1.0, 3.8), (2.6, 0.8, 2.8))),
                                    (NAX - 15.5, NAY + 6.0, 4.6, 4.0, 3, 7.0, ()),
                                    (NAX + 16.0, NAY + 6.0, 5.0, 4.2, 3, 7.5, ((2.2, 0.6, 2.4),))):
    sx, sy = terraces(x, y, hx, hy, n, h, 0.4, max(0.1, (min(hx, hy) - 2.9) / n - 0.4), 0.8, z0=9.5, apron=0.3)
    stair(x, y, 0.0, -1.0, 1.4, hy + 1.6, sy - 0.4, 9.5, 9.5 + h, step=0.6)
    temple(x, y + 0.3, 0.0, -1.0, sy - 1.3, sx - 1.1, 9.5 + h, 2.4, 1.3, (1.1, 1.9), tiers=tiers, back=0.6)

# ------------------------------------------------------------------ the stelae and their altars before the acropolis, two under shelters
SY = NAY - 13.0 - 3.2
for x in (-15.5, -11.5, -7.5, 11.0, 14.5, 18.0):
    K.box('stela', x - 0.55, SY - 0.28, x + 0.55, SY + 0.28, -0.3, 3.0)
    K.relief('stela', x, SY - 0.28, 0.0, -1.0, -0.1, 0.12, [(u, 0.4 + v) for u, v in K.arch_band(1.0, 2.5, 0.72, 2.25, 'rect')])
    panel(x, SY - 0.28, 0.0, -1.0, -0.24, 0.24, 0.9, 2.05, 0.16, 'stela')            # the ruler carved on its face
    panel(x, SY - 0.28, 0.0, -1.0, -0.15, 0.15, 2.05, 2.4, 0.2, 'stela')
    panel(x, SY - 0.28, 0.0, -1.0, -0.3, 0.3, 2.4, 2.58, 0.15, 'stela')
    ring = [(x + 0.85 * math.cos(2 * math.pi * k / 20), SY - 1.7 + 0.85 * math.sin(2 * math.pi * k / 20)) for k in range(20)]
    K.solid('stela', ring, -0.2, 0.6)                                                  # the round altar and its rim
    K.solid('trim', [(x + 0.93 * math.cos(2 * math.pi * k / 20), SY - 1.7 + 0.93 * math.sin(2 * math.pi * k / 20)) for k in range(20)], 0.5, 0.68)
    if x in (-11.5, 14.5):                                                             # a thatched shelter over it
        for px in (x - 1.5, x + 1.5):
            for py in (SY - 2.9, SY + 0.9):
                K.box('wood', px - 0.09, py - 0.09, px + 0.09, py + 0.09, -0.2, 2.7)
        K.hip('thatch', x - 1.5, SY - 2.9, x + 1.5, SY + 0.9, 2.65, 1.5, over=0.55)

K.build(MATS, 'tikal')
KP = Kit(PL)
KP.people([(-4.0, 4.0), (6.0, -4.0), (8.5, -3.0), (-8.0, -8.0), (2.0, -20.0), (12.0, 8.0), (-6.0, 12.0), (T1X - 5.6, T1Y + 4.8, 30.0)],
          PL.people_scale(1.4), seed=732)
for ob in set(bpy.data.objects) - BEFORE:
    if ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = TURN @ ob.matrix_world


# ------------------------------------------------------------------ the rainforest at the back and the sides only, lower than the temples
def forest(x, y):
    X, Y = local(x, y)
    return max(Y - 47.0, abs(X) - 53.0) / 9.0


def built(x, y, r):
    X, Y = local(x, y)
    m = r / S + 1.5
    return ((abs(X - T1X) < 15.0 + m and abs(Y - T1Y) < 16.0 + m) or (abs(X - T2X) < 22.0 + m and abs(Y - T2Y) < 16.0 + m)
            or (abs(X - NAX) < 27.0 + m and abs(Y - NAY) < 13.0 + m))


wood(area=forest, kind='broadleaf', size=4.6 * S, density=1.1, cap=300, seed=73, colours=('#2f5a2c', '#3d6b33', '#4d7c3a'),
     edge=0.25, gaps=0.05, avoid=built)
render('tikal')
