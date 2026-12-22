# Assisi in the high-quality look (hq.py, parts.py), laid out in metres: the Basilica of San Francesco
# on the end of its hill, in pink-and-white Subasio stone laid in courses. The Upper Church's front on
# its lawn: the gabled facade with its corner pilasters, string course and dentilled cornice, the twin
# Gothic portal in its orders of arches with the oculus in its tympanum, the great rose window in two
# rings of tracery with its beaded frame and the four evangelists' medallions, the oculus and cross in
# the gable. The nave's flank over the lower piazza: tall two-light Gothic windows between the round
# buttresses and their flying arches, the arched corbel table under the eaves, the Lower Church's small
# windows and twin portal below; the transept with its window, gable rose and buttresses; the polygonal
# apse; the Romanesque bell tower with its Lombard bands and paired belfry arches under a low pyramid
# roof; coursed tile roofs. The Sacro Convento beside it: its long range of great arches between stepped
# buttresses on the hillside, the windows over them and the parapet, the friary above with its rows of
# framed windows, string courses, cornice, hipped roof and chimneys. The stairs from the lower piazza up
# to the lawn with its Tau of clipped box; the hillside below in terraces of dry-stone walls with olive
# trees (gnarled trunks, silvery crowns), a path and steps down through them, cypresses, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P assisi.py -- assisi-1024.png 1024 assisi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(2297)
PL = Plan(0.026, origin=(4.0, -2.0))
S = PL.S
TOP = 17.0               # the hilltop: the upper piazza and the Upper Church's floor
LOW = 8.0                # the lower piazza
SPLIT = 19.0             # east of this the hill falls to the terraces under the convent
PX = -6.0                # the path down through the terraces


def subasio(name, w, h, base, pink, mortar, vary):
    """Subasio stone in courses: each block its own shade between white and pink."""
    mat = ashlar(name, base, mortar, vary, w, h, S)
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeTexBrick':
            nd.inputs['Color2'].default_value = lin(pink)
    return mat


M['asStone'] = cavity(subasio('asStone', 1.2, 0.5, '#f6ece4', '#eec1b2', '#c7b2a6', '#f1e1d6'), 0.03, 0.55)
M['asTrim'] = cavity(material('asTrim', '#f8f2e9', 0.7, vary='#efe6da', vary_scale=10, bump=0.15, bump_scale=150), 0.02, 0.6)
M['asPink'] = cavity(material('asPink', '#e6bcac', 0.75, vary='#dbae9e', vary_scale=10, bump=0.15, bump_scale=150), 0.02, 0.6)
M['asRecess'] = material('asRecess', '#c9a191', 0.85)
M['asRoof'] = cavity(banded(material('asRoof', '#b9654a', 0.75, vary='#a7583f', vary_scale=8, bump=0.15, bump_scale=160), 'X', 0.314 / (0.32 * S), strength=0.35), 0.03, 0.5)
M['asRoofY'] = cavity(banded(material('asRoofY', '#b9654a', 0.75, vary='#a7583f', vary_scale=8, bump=0.15, bump_scale=160), 'Y', 0.314 / (0.32 * S), strength=0.35), 0.03, 0.5)
M['asGlass'] = material('asGlass', '#3b4757', 0.3, vary='#46566a', vary_scale=4)
M['asDoor'] = material('asDoor', '#5b3a24', 0.7)
M['asShade'] = material('asShade', '#302823', 0.85)
M['asIron'] = material('asIron', '#2e3134', 0.5, metallic=0.6)
M['asLawn'] = material('asLawn', '#73a24a', 0.9, vary='#669344', vary_scale=12, bump=0.25, bump_scale=200)
M['asGrove'] = material('asGrove', '#97a65c', 0.92, vary='#a9ae6a', vary_scale=14, bump=0.35, bump_scale=220)
M['asPaving'] = ashlar('asPaving', '#dccbbd', '#b3a194', '#d3c1b2', 1.0, 0.7, S)
M['asGravel'] = material('asGravel', '#d2c4aa', 0.95, vary='#c3b499', vary_scale=60, bump=0.35, bump_scale=300)
M['asDry'] = cavity(rubble('asDry', '#bba891', '#7a6c5d', 0.6, 0.35, S, vary='#a99681'), 0.03, 0.5)
M['asRim'] = layered('asRim', ['#c9ad98', '#b39580', '#d6c0ad', '#a8897a'], scale=9.0, distortion=1.5, rough=0.9, bump=0.5, bump_scale=60)
M['asOlive'] = material('asOlive', '#8b9a74', 0.85, vary='#a9b496', vary_scale=40, bump=0.6, bump_scale=320)
M['asOliveWood'] = material('asOliveWood', '#6e655a', 0.9, vary='#585046', vary_scale=40, bump=0.7, bump_scale=220)
M['asBox'] = material('asBox', '#3c6a35', 0.85, vary='#47773e', vary_scale=20, bump=0.4, bump_scale=200)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def stepf(d, w=0.6):
    return ease(d / w + 0.5)


# ------------------------------------------------------------------ the ground: the hilltop, the lower piazza, the terraces
def edge_y(X):
    """The hilltop's south edge: in front of the lawn, under the nave's flank, out under the convent."""
    return -11.0 + 2.0 * stepf(X + 31.0, 0.5) - 5.0 * stepf(X - SPLIT, 0.5)


def terrace_w(X, Y):
    return Y + 1.4 * math.sin(X / 11.0 + 0.6)


def H(X, Y):
    w = terrace_w(X, Y)
    z = 2.0 * (stepf(w + 50.0) + stepf(w + 41.5) + stepf(w + 33.0))
    z += (LOW - 6.0) * stepf(Y + 25.0) * (1.0 - stepf(X - SPLIT, 0.5))
    hill = stepf(Y - edge_y(X)) * stepf(X + 50.0, 0.5)
    return z + (TOP - z) * hill


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    zz = z / S
    if nz < 0.55:
        return 5 if zz > LOW + 0.3 else 4
    if zz > TOP - 0.3:
        return 2 if -41.0 < X < -32.0 and abs(Y) < 11.0 else 0
    if X < -50.0:
        return 0
    if X < SPLIT and Y > -25.2 and zz > LOW - 0.3:
        return 2
    if abs(X - PX) < 1.4 and Y < -24.0:
        return 3
    return 1


def rim_side(z, x, y):
    return 6 if H(*plan_of(x, y)) > 2.5 else 1


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['asLawn'], M['asGrove'], M['asPaving'], M['asGravel'], M['asDry'], M['asStone'], M['asRim']],
                   pick, rings=420, segs=1200, side=rim_side)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ shared pieces
def loft(role, rings):
    """Rings of (outline, z), bottom to top, joined into one solid."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y in pts] for pts, z in rings]
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def rect(x0, y0, x1, y1, i=0.0):
    return [(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i)]


def slope(a, za, ridge, zr, courses, lip=0.16):
    pts = [(a, za)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        pts.append((a + (ridge - a) * t0, za + (zr - za) * t0 + lip))
        pts.append((a + (ridge - a) * t1, za + (zr - za) * t1))
    return pts


def shell(a0, a1, z, rise, over=0.8, thick=0.4):
    """A gable roof's end profile (across, z) as a tiled shell `thick` deep in courses: walls at a0 and
    a1 (z their top), eaves `over` beyond them on the roof's slope."""
    mid = (a0 + a1) / 2
    k = rise / (mid - a0)
    lo, hi, ze, zr = a0 - over, a1 + over, z - over * k, z + rise
    n = max(5, round((mid - lo) / 0.6))
    return slope(lo, ze, mid, zr, n) + list(reversed(slope(hi, ze, mid, zr, n)))[1:] + [(hi - 0.05, ze - thick), (mid, zr - thick * 2.2), (lo + 0.05, ze - thick)]


def coursed_hip(role, x0, y0, x1, y1, z, rise, over=0.8, lip=0.16):
    """A hipped roof (a pyramid when square) in courses, each course's foot standing proud of the one below."""
    half = min(x1 - x0, y1 - y0) / 2
    k = rise / half
    xa, ya, xb, yb = x0 - over, y0 - over, x1 + over, y1 + over
    D = half + over - 0.04
    ze = z - over * k
    n = max(5, round(D / 0.6))
    rings = []
    for c in range(n):
        i = D * c / n
        rings += [(rect(xa, ya, xb, yb, i), ze + i * k), (rect(xa, ya, xb, yb, i), ze + i * k + lip)]
    rings.append((rect(xa, ya, xb, yb, D), ze + D * k))
    loft(role, rings)
    return ze + D * k


def bar_u(u0, u1, z0, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def disc_u(u, z, r, n=10):
    return [(u + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ------------------------------------------------------------------ the Upper Church's facade
FX = -33.0                                                                          # its face, looking west over the lawn


def front(role, d0, d1, prof):
    K.relief(role, FX, 0.0, -1.0, 0.0, d0, d1, prof)


K.box('stone', FX, -10.8, -30.6, 10.8, LOW - 0.5, TOP + 21.5)
K.prism_x('stone', FX, -30.6, [(-10.8, TOP + 21.4), (10.8, TOP + 21.4), (0.0, TOP + 31.4)])
for u in (-10.1, 10.1):
    front('stone', -0.2, 0.45, bar_u(u - 0.85, u + 0.85, TOP, TOP + 20.9))           # the corner pilasters
front('trim', -0.2, 0.6, bar_u(-10.95, 10.95, TOP - 0.3, TOP + 0.9))                  # the plinth
front('trim', -0.2, 0.75, bar_u(-10.95, 10.95, TOP + 10.9, TOP + 11.5))               # the string course
front('trim', -0.2, 0.9, bar_u(-11.1, 11.1, TOP + 20.9, TOP + 21.6))                  # the cornice and its dentils
for k in range(29):
    u = -10.5 + 0.75 * k
    front('trim', -0.2, 0.7, bar_u(u - 0.18, u + 0.18, TOP + 20.45, TOP + 20.95))
for s in (-1.0, 1.0):                                                                # the raking cornices up the gable
    front('trim', -0.2, 0.75, [(s * 11.1, TOP + 21.5), (0.0, TOP + 31.9), (0.0, TOP + 32.5), (s * 11.1, TOP + 22.1)])
front('trim', -0.2, 0.35, [(-0.15, TOP + 32.3), (0.15, TOP + 32.3), (0.15, TOP + 33.6), (0.6, TOP + 33.6), (0.6, TOP + 33.9), (0.15, TOP + 33.9),
                           (0.15, TOP + 34.5), (-0.15, TOP + 34.5), (-0.15, TOP + 33.9), (-0.6, TOP + 33.9), (-0.6, TOP + 33.6), (-0.15, TOP + 33.6)])
for k, (dx, h) in enumerate(((2.4, 0.15), (1.6, 0.3), (0.8, 0.45))):                # the steps up to the portal
    K.box('trim', FX - dx, -4.4 + 0.02 * k, FX + 0.1, 4.4 - 0.02 * k, TOP - 0.3, TOP + h)
PZ = TOP + 0.45
K.portal(FX, 0.0, PZ, 6.4, 9.0, -1.0, 0.0, orders=3, shape='pointed', frame='trim', inner='pink', door='tymp', step=0.55)
for y in (-1.7, 1.7):
    K.portal(FX - 0.15, y, PZ, 2.3, 5.6, -1.0, 0.0, orders=1, shape='pointed', frame='trim', inner='pink', door='door', step=0.3)
K.relief('trim', FX - 0.15, 0.0, -1.0, 0.0, -0.1, 0.45, bar_u(-0.3, 0.3, PZ, PZ + 5.3))                # the trumeau
K.rose(FX - 0.3, 0.0, PZ + 7.0, 0.75, -1.0, 0.0, M['asTrim'], M['asGlass'], spokes=8, name='tympanumRose')
RZ = TOP + 16.2                                                                    # the great rose: two rings of tracery
K.rose(FX - 0.1, 0.0, RZ, 3.0, -1.0, 0.0, M['asTrim'], M['asGlass'], spokes=24, name='rose')
K.rose(FX - 0.3, 0.0, RZ, 1.6, -1.0, 0.0, M['asTrim'], M['asGlass'], spokes=12, name='roseInner')
ROT = Matrix.Rotation(math.atan2(0.0, -1.0) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
annulus('roseBand', M['asPink'], 4.5 * S, 3.85 * S, 0.0, 0.5 * S, segs=56, matrix=Matrix.Translation(PL.p(FX - 0.05, 0.0, RZ)) @ ROT)
for k in range(28):
    a = 2 * math.pi * k / 28
    K.blob('trim', FX - 0.55, -4.18 * math.cos(a), RZ + 4.18 * math.sin(a), 0.2)
for u0, u1, z0, z1 in ((-4.9, 4.9, RZ + 4.6, RZ + 5.0), (-4.9, 4.9, RZ - 5.0, RZ - 4.6), (-4.9, -4.5, RZ - 4.6, RZ + 4.6), (4.5, 4.9, RZ - 4.6, RZ + 4.6)):
    front('pink', -0.2, 0.3, bar_u(u0, u1, z0, z1))                                  # the rose's square frame
for su in (-1.0, 1.0):
    for sz in (-1.0, 1.0):                                                           # the evangelists' medallions
        front('pink', -0.2, 0.35, disc_u(su * 3.8, RZ + sz * 3.8, 0.7))
        K.blob('trim', FX - 0.45, -su * 3.8, RZ + sz * 3.8, 0.42, 0.8)
K.rose(FX - 0.1, 0.0, TOP + 25.6, 1.05, -1.0, 0.0, M['asTrim'], M['asGlass'], spokes=10, name='gableRose')

# ------------------------------------------------------------------ the nave's flank over the lower piazza
NX0, NX1, NW = -31.0, 18.0, 9.5
K.box('stone', NX0, -NW, NX1, NW, LOW - 0.5, TOP + 21.0)


def flank(role, d0, d1, prof):
    K.relief(role, 0.0, -NW, 0.0, -1.0, d0, d1, prof)


flank('trim', -0.2, 0.45, bar_u(-30.6, NX1, LOW - 0.3, LOW + 0.9))
flank('trim', -0.2, 0.4, bar_u(-30.6, NX1, TOP - 0.25, TOP + 0.25))
flank('trim', -0.2, 0.35, bar_u(-30.6, NX1, TOP + 7.3, TOP + 7.7))
K.arch_frieze(-30.6, -NW, NX1, -NW, TOP + 19.5, 40, h=0.75, role='trim', recess='recess')
flank('trim', -0.2, 0.5, bar_u(-30.6, NX1, TOP + 19.5, TOP + 20.1))
BAYS = [-30.6 + 12.15 * k for k in range(5)]
for k in range(4):
    xm = (BAYS[k] + BAYS[k + 1]) / 2
    K.gothic_window(xm, -NW, TOP + 8.2, 3.0, 9.5, 0.0, -1.0, lights=2, frame='trim', glass='glass')
    if k < 3:
        K.window(xm, -NW, LOW + 3.2, 1.0, 2.2, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
LP = 11.9                                                                           # the Lower Church's twin portal
K.portal(LP, -NW, LOW, 4.2, 6.2, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='pink', door='tymp', step=0.45)
for x in (LP - 0.95, LP + 0.95):
    K.portal(x, -NW - 0.15, LOW, 1.5, 3.9, 0.0, -1.0, orders=1, shape='pointed', frame='trim', inner='pink', door='door', step=0.25)
K.relief('trim', LP, -NW - 0.15, 0.0, -1.0, -0.1, 0.4, bar_u(-0.25, 0.25, LOW, LOW + 3.6))
for k, xd in enumerate(BAYS[1:4]):                                                    # the round buttresses and their flying arches
    c = PL.p(xd, -14.0, LOW - 0.5)
    r = 2.0
    lathe(f'buttress{k}', M['asStone'], [((r + 0.45) * S, 0.0), ((r + 0.45) * S, 1.5 * S), (r * S, 2.1 * S), (r * S, (TOP + 12.0 - LOW + 0.5) * S),
                                         (0.0, (TOP + 12.0 - LOW + 0.5) * S)], c, segs=40)
    lathe(f'buttressRing{k}', M['asTrim'], [((r + 0.22) * S, 0.0), ((r + 0.22) * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(xd, -14.0, TOP - 0.25), segs=40)
    lathe(f'buttressCap{k}', M['asTrim'], [((r + 0.3) * S, 0.0), ((r + 0.3) * S, 0.4 * S), (0.3 * S, 2.9 * S), (0.0, 3.1 * S)], PL.p(xd, -14.0, TOP + 11.95), segs=40)
    K.flying_buttress(xd, -12.3, TOP + 10.6, xd, -9.3, TOP + 17.2, w=1.1, thick=1.0, drop=2.4, role='stone')

# ------------------------------------------------------------------ the transept, its south front; the apse
TX0, TX1, TY = 18.0, 30.0, 16.0
K.box('stone', TX0, -TY, TX1, TY, 5.0, TOP + 21.0)
K.prism_y('roofY', -TY - 0.45, TY + 0.45, shell(TX0, TX1, TOP + 21.0, 4.8))
K.prism_y('roofY', -TY - 0.45, TY + 0.45, [(23.6, TOP + 25.65), (24.4, TOP + 25.65), (24.22, TOP + 26.1), (23.78, TOP + 26.1)])
K.prism_y('stone', -TY, -TY + 0.3, [(TX0, TOP + 20.9), (TX1, TOP + 20.9), (24.0, TOP + 24.8)])


def south(role, d0, d1, prof):
    K.relief(role, 24.0, -TY, 0.0, -1.0, d0, d1, prof)


south('trim', -0.2, 0.4, bar_u(-6.0, 6.0, TOP - 0.25, TOP + 0.25))
south('trim', -0.2, 0.35, bar_u(-6.0, 6.0, TOP + 7.3, TOP + 7.7))
south('trim', -0.2, 0.45, bar_u(-6.0, 6.0, 5.6, 6.6))
for s in (-1.0, 1.0):
    south('trim', -0.2, 0.6, [(s * 6.3, TOP + 20.8), (0.0, TOP + 25.4), (0.0, TOP + 25.95), (s * 6.3, TOP + 21.35)])
K.arch_frieze(TX0, -TY, TX1, -TY, TOP + 20.4, 10, h=0.75, role='trim', recess='recess')
K.gothic_window(24.0, -TY, TOP + 8.0, 3.2, 9.2, 0.0, -1.0, lights=2, frame='trim', glass='glass')
K.rose(24.0, -TY - 0.1, TOP + 22.6, 0.75, 0.0, -1.0, M['asTrim'], M['asGlass'], spokes=8, name='transeptRose')
K.window(24.0, -TY, 9.0, 1.3, 2.8, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for x in (TX0 + 0.75, TX1 - 0.75):
    K.buttress(x, -TY, 0.0, -1.0, 1.5, 1.9, TOP + 18.5, steps=3, role='stone', z0=5.0)
K.gothic_window(TX0, -12.75, TOP + 8.5, 2.0, 8.0, -1.0, 0.0, lights=2, frame='trim', glass='glass')
K.arch_frieze(TX0, -NW, TX0, -TY, TOP + 19.5, 5, h=0.75, role='trim', recess='recess')
K.prism_x('roof', NX0, TX1, shell(-NW, NW, TOP + 21.0, 7.5))
K.prism_x('roof', NX0, TX1, [(-0.4, TOP + 28.35), (0.4, TOP + 28.35), (0.22, TOP + 28.8), (-0.22, TOP + 28.8)])
K.apse(TX1, 0.0, 6.5, TOP + 19.0, 5.0, 0.0, wall='stone', roof='roofY', trim='trim', recess='recess', sides=5, frieze=3)
for k in range(5):
    a = math.radians(-72.0 + 36.0 * k)
    K.gothic_window(TX1 + 6.5 * math.cos(a), 6.5 * math.sin(a), TOP + 8.5, 1.8, 7.5, math.cos(a), math.sin(a), lights=2, frame='trim', glass='glass')

# ------------------------------------------------------------------ the bell tower
CX0, CY0, CX1, CY1, CT = 30.0, -23.0, 37.0, -16.0, TOP + 28.0
CO = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.box('stone', CX0, CY0, CX1, CY1, 5.0, CT)
K.band('trim', CO, 5.0, 6.8, 0.3)
for (x, y, nx, ny) in ((CX0, CY0, 0.0, -1.0), (CX1, CY0, 0.0, -1.0), (CX0, CY0, -1.0, 0.0), (CX0, CY1, -1.0, 0.0)):
    u = 0.45 if (x == CX0 and ny) or (y == CY1 and nx) else -0.45
    K.relief('trim', x, y, nx, ny, -0.2, 0.25, bar_u(u - 0.45, u + 0.45, 6.8, CT - 0.6))
for z in (TOP + 3.0, TOP + 12.0, TOP + 20.5):
    K.lombard(CO, z, size=1.15, h=0.75, role='trim', recess='recess')
for (x, y, nx, ny) in ((33.5, CY0, 0.0, -1.0), (CX0, -19.5, -1.0, 0.0), (CX1, -19.5, 1.0, 0.0), (33.5, CY1, 0.0, 1.0)):
    tx, ty = -ny, nx
    for z in (TOP - 4.0, TOP + 6.5, TOP + 15.0):
        K.opening('shade', x, y, z, 0.38, 1.7, nx, ny, 'round', 0.3)
    for s in (-1.0, 1.0):                                                            # the belfry's paired arches
        K.opening('shade', x + tx * s * 1.2, y + ty * s * 1.2, TOP + 22.2, 1.5, 3.7, nx, ny, 'round', 0.4)
        K.relief('trim', x + tx * s * 1.2, y + ty * s * 1.2, nx, ny, -0.1, 0.2,
                 [(u, TOP + 22.2 + z) for u, z in K.arch_band(1.9, 3.95, 1.5, 3.7, 'round')])
    K.relief('trim', x, y, nx, ny, -0.1, 0.3, bar_u(-0.17, 0.17, TOP + 22.2, TOP + 24.9))
    K.relief('trim', x, y, nx, ny, -0.1, 0.36, bar_u(-0.32, 0.32, TOP + 24.8, TOP + 25.15))
    K.relief('trim', x, y, nx, ny, -0.1, 0.12, [(u, TOP + 21.8 + z) for u, z in K.arch_band(5.0, 5.1, 4.6, 4.9, 'round')])
K.cornice('trim', CO, CT + 0.6, out=0.6, h=0.9)
top = coursed_hip('roof', CX0, CY0, CX1, CY1, CT + 1.2, 3.0, over=0.8)
cylinder('towerCross', M['asIron'], 0.1 * S, 2.6 * S, PL.p(33.5, -19.5, top - 0.3), segs=6)
K.box('iron', 33.5 - 0.6, -19.55, 33.5 + 0.6, -19.45, top + 1.4, top + 1.6)

# ------------------------------------------------------------------ the Sacro Convento: its great arches on the hillside, the friary over them
SY, SF = -14.0, -15.3                                                                # the arches' back wall, their face
PIERS = [35.0 + 5.2 * k for k in range(5)]
ZA, HW = 6.0, 1.7                                                                    # the arches' foot and half span
ZS = TOP - 5.6                                                                       # where they spring
K.box('stone', 34.0, SY, 56.7, -11.0, 5.0, TOP - 0.3)
for x in PIERS:
    K.buttress(x, SY, 0.0, -1.0, 1.8, 2.6, TOP - 0.6, steps=2, role='stone', z0=5.0)
for xa, xb in zip(PIERS, PIERS[1:]):
    xm = (xa + xb) / 2
    hw = (xb - xa) / 2 - 0.88
    arch = [(hw * math.cos(math.pi * j / 16), ZS + hw * math.sin(math.pi * j / 16)) for j in range(1, 16)]
    K.relief('stone', xm, SY, 0.0, -1.0, 0.0, SY - SF, [(-hw, ZS), (-hw, TOP - 0.05), (hw, TOP - 0.05), (hw, ZS)] + arch)
    K.relief('trim', xm, SF, 0.0, -1.0, -0.1, 0.18, [(u, ZA + z) for u, z in K.arch_band(2 * hw + 0.9, ZS + hw - ZA + 0.45, 2 * hw, ZS + hw - ZA, 'round')])
    K.opening('shade', xm, SY, ZA, 2 * hw, ZS + hw - ZA, 0.0, -1.0, 'round', 0.1)
    K.window(xm, SF, TOP - 2.3, 0.9, 1.3, 0.0, -1.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
K.relief('trim', 45.0, SF, 0.0, -1.0, -0.1, 0.25, bar_u(-11.0, 11.7, TOP - 3.0, TOP - 2.65))
K.box('stone', 34.0, SF - 0.05, 56.7, SF + 0.35, TOP - 0.1, TOP + 1.0)
K.box('trim', 34.0, SF - 0.2, 56.7, SF + 0.5, TOP + 0.98, TOP + 1.2)
VX0, VY0, VX1, VY1, VH = 36.5, -12.0, 55.5, 13.0, 14.0
VO = rect(VX0, VY0, VX1, VY1)
K.box('stone', VX0, VY0, VX1, VY1, TOP - 0.5, TOP + VH)
K.band('trim', VO, TOP - 0.5, TOP + 0.6, 0.2)
for z in (TOP + 3.6, TOP + 7.1, TOP + 10.6):
    K.string_course('trim', VO, z, out=0.2, h=0.3)
K.cornice('trim', VO, TOP + VH, out=0.6, h=0.9)
coursed_hip('roof', VX0, VY0, VX1, VY1, TOP + VH + 0.4, 5.5, over=0.9)
for k in range(6):
    K.window(38.0 + 3.0 * k, VY0, TOP + 1.2, 1.0, 1.7, 0.0, -1.0, frame='trim', glass='glass', sill=True, hood='cornice', bars=True)
    for z in (TOP + 4.6, TOP + 8.1, TOP + 11.5):
        K.window(38.0 + 3.0 * k, VY0, z, 1.0, 1.7, 0.0, -1.0, frame='trim', glass='glass', sill=True, bars=True)
for x, y in ((41.0, 2.0), (47.5, 6.0), (52.0, -1.0)):
    K.chimney(x, y, TOP + VH + 1.0, 4.2, w=1.0, role='stone', cap='trim')

# ------------------------------------------------------------------ the stairs from the lower piazza to the lawn; parapets; the Tau
NS, TREAD = 18, 0.85
for k in range(NS):
    x1 = -35.0 - TREAD * k
    K.box('trim' if k % 2 else 'step', x1 - TREAD - 0.01, -13.6 + 0.01 * (k % 2), x1, -11.1, LOW - 0.3, TOP - 0.5 * (k + 1) + 0.08)
K.box('step', -35.0, -13.6, -31.6, -11.1, LOW - 0.3, TOP + 0.08)
bm = K.bm('stone')
xb = -35.0 - TREAD * NS
wall = [[bm.verts.new(PL.p(x, y, z)) for x, z in ((-35.0, LOW - 0.3), (xb, LOW - 0.3), (xb, LOW + 1.0), (-35.0, TOP + 1.0))] for y in (-13.6, -14.0)]
add_prism(bm, wall[0], wall[1])
K.box('stone', -35.0, -14.0, -31.6, -13.6, LOW - 0.3, TOP + 1.0)
K.box('trim', -35.1, -14.15, -31.6, -13.45, TOP + 0.98, TOP + 1.2)
K.box('stone', -50.0, -11.25, -35.0, -10.9, TOP - 0.3, TOP + 1.0)
K.box('trim', -50.1, -11.4, -35.0, -10.75, TOP + 0.98, TOP + 1.2)
K.clipped('stone', [(-50.35, -11.25), (-50.0, -11.25), (-50.0, 40.0), (-50.35, 40.0)], TOP - 0.3, TOP + 1.0)
K.clipped('trim', [(-50.5, -11.4), (-49.85, -11.4), (-49.85, 40.0), (-50.5, 40.0)], TOP + 0.98, TOP + 1.2)
for x0, x1 in ((-70.0, PX - 1.6), (PX + 1.6, SPLIT - 0.4)):                           # the lower piazza's parapet
    K.clipped('stone', [(x0, -25.35), (x1, -25.35), (x1, -24.95), (x0, -24.95)], LOW - 0.3, LOW + 1.0)
    K.clipped('trim', [(x0, -25.5), (x1, -25.5), (x1, -24.8), (x0, -24.8)], LOW + 0.98, LOW + 1.2)
K.box('stone', SPLIT - 0.8, -24.95, SPLIT - 0.4, -16.0, LOW - 0.3, LOW + 1.0)
K.box('trim', SPLIT - 0.95, -24.95, SPLIT - 0.25, -16.0, LOW + 0.98, LOW + 1.2)
for y0, z0 in ((-25.0, 6.0), (-33.0 - 1.4 * math.sin(PX / 11.0 + 0.6), 4.0), (-41.5 - 1.4 * math.sin(PX / 11.0 + 0.6), 2.0),
               (-50.0 - 1.4 * math.sin(PX / 11.0 + 0.6), 0.0)):                      # the path's steps down the terrace walls
    for j in range(4):
        K.box('step', PX - 1.2, y0 - 1.2 + 0.6 * j, PX + 1.2, y0 - 0.6 + 0.6 * j, z0 - 0.3, z0 + 0.06 + 0.5 * (j + 1))
for x0, y0, x1, y1 in ((-44.5, -5.5, -43.4, 5.5), (-50.0, -0.6, -44.5, 0.6)):          # the Tau in clipped box on the lawn
    K.box('hedge', x0, y0, x1, y1, TOP - 0.1, TOP + 0.75)

# ------------------------------------------------------------------ olive trees on the terraces, cypresses
wood, knobs, leaves = bmesh.new(), [], []


def limb(a, b, r0, r1):
    d = b - a
    m = Matrix.Translation(PL.p(*((a + b) / 2))) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(wood, cap_ends=True, cap_tris=False, segments=7, radius1=r0 * S, radius2=r1 * S, depth=d.length * S, matrix=m)


def olive(X, Y, z, seed):
    """An olive: a short gnarled trunk from a swollen foot, splitting into twisting limbs, and an open
    crown of silvery clumps round their ends."""
    r_ = random.Random(seed)
    base = Vector((X, Y, z - 0.2))
    knee = base + Vector((r_.uniform(-0.4, 0.4), r_.uniform(-0.4, 0.4), 1.0))
    limb(base, knee, 0.5, 0.36)
    knobs.append((PL.p(X, Y, z + 0.1), 0.62 * S, 0.55))
    knobs.append((PL.p(*knee), 0.4 * S, 0.9))
    a0 = r_.uniform(0.0, 2 * math.pi)
    stems = r_.choice((2, 3, 3))
    tips = []
    for j in range(stems):
        a = a0 + 2 * math.pi * j / stems + r_.uniform(-0.4, 0.4)
        spread = r_.uniform(0.9, 1.4)
        mid = knee + Vector((math.cos(a) * spread * 0.6, math.sin(a) * spread * 0.6, r_.uniform(0.9, 1.3)))
        b = a + r_.uniform(-0.7, 0.7)
        tip = mid + Vector((math.cos(b) * spread, math.sin(b) * spread, r_.uniform(0.8, 1.3)))
        limb(knee, mid, 0.28, 0.2)
        limb(mid, tip, 0.19, 0.09)
        knobs.append((PL.p(*mid), 0.23 * S, 0.9))
        tips.append(tip)
    for tip in tips:
        for _ in range(4):
            c = tip + Vector((r_.uniform(-1.0, 1.0), r_.uniform(-1.0, 1.0), r_.uniform(-0.2, 0.7)))
            leaves.append((PL.p(*c), r_.uniform(0.7, 1.1) * S, r_.uniform(0.6, 0.8)))
    for _ in range(3):
        c = knee + Vector((r_.uniform(-0.8, 0.8), r_.uniform(-0.8, 0.8), r_.uniform(2.6, 3.4)))
        leaves.append((PL.p(*c), r_.uniform(0.8, 1.1) * S, 0.7))


k = 0
for w, z in ((-29.0, 6.0), (-37.3, 4.0), (-45.8, 2.0), (-54.6, 0.0)):
    for x in range(-60, 64, 10):
        X = x + rng.uniform(-1.8, 1.8) + (5.0 if z in (4.0, 0.0) else 0.0)
        Y = w + rng.uniform(-0.8, 0.8) - 1.4 * math.sin(X / 11.0 + 0.6)
        if PL.r(X, Y) > PL.reach - 3.8 or abs(X - PX) < 3.6 or rng.random() < 0.2:
            continue
        olive(X, Y, z, 2297 + k)
        k += 1
finish('oliveWood', wood, M['asOliveWood'], smooth_all=True)
blob_cloud('oliveKnobs', M['asOliveWood'], knobs, subdivisions=1)
blob_cloud('oliveCrowns', M['asOlive'], leaves, subdivisions=2)
for k, (X, Y, h) in enumerate(((-47.0, -20.0, 12.0), (-52.0, -14.5, 10.5), (-45.5, 9.0, 13.0), (-48.0, 15.0, 11.5), (-27.0, -39.5, 11.0), (33.0, -37.0, 12.0),
                               (-38.0, -47.5, 10.0))):
    if PL.r(X, Y) < PL.reach - 2.5:
        c = PL.p(X, Y, H(X, Y))
        cypress(f'cypress{k}', c.x, c.y, h=h * S, r=1.25 * S, z=c.z)

# ------------------------------------------------------------------ people: the lawn, the stairs, the lower piazza, the terraces
spots = [(-36.5, -4.0, TOP), (-38.0, 2.5, TOP), (-40.5, -7.0, TOP), (-45.5, 3.0, TOP), (-34.5, 6.0, TOP)]
spots += [(-38.0 - TREAD * 2, -12.3, TOP - 1.0), (-38.0 - TREAD * 9, -12.4, TOP - 5.0)]
spots += [(-14.0, -18.0, LOW), (-4.0, -21.0, LOW), (6.0, -15.5, LOW), (11.0, -13.0, LOW), (-24.0, -20.5, LOW), (0.0, -13.0, LOW)]
spots += [(PX + 0.3, -29.0, 6.0), (PX - 0.4, -46.0, 2.0), (24.0, -20.0, 6.0), (42.0, -19.0, 6.0)]
K.people(spots, PL.people_scale(), seed=2297)
K.build({'stone': M['asStone'], 'trim': M['asTrim'], 'pink': M['asPink'], 'tymp': M['asPink'], 'recess': M['asRecess'], 'roof': M['asRoof'],
         'roofY': M['asRoofY'], 'glass': M['asGlass'], 'door': M['asDoor'], 'shade': M['asShade'], 'dark': M['asShade'], 'iron': M['asIron'],
         'step': M['asPaving'], 'hedge': M['asBox']})

R = Matrix.Rotation(math.radians(15.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('assisi')
