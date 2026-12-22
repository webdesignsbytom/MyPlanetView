# St Barbara's Church, Kutná Hora, in the high-quality look (hq.py), laid out in metres (the Jesuit College
# drawn shorter): the late Gothic church of the silver miners on its terrace above the Vrchlice valley: the
# five-aisled nave under its three tall slate tent roofs, the west front with its great window and
# portal; the choir's high clerestory under a steep roof, the ambulatory and the ring of chapels with their
# little pointed roofs, the double flying buttresses on their piers and the forest of pinnacles round it;
# the Jesuit College along the street to the west, with the balustrade above the valley (its statues are
# sculpture and are left out); the terrace walls, the vineyard on the slope below, trees.
# Run: blender -b --factory-startup -P kutna-hora.py -- kutna-hora-1024.png 1024 kutna-hora.blend [samples]
import os, sys, random
from mathutils import noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1388)
M['khStone'] = material('khStone', '#ddd1b5', 0.75, vary='#cfc2a3', vary_scale=22, bump=0.25, bump_scale=260)
M['khShade'] = material('khShade', '#c9bb98', 0.8, vary='#b9aa87', vary_scale=22, bump=0.25, bump_scale=260)
M['khDark'] = material('khDark', '#27282f', 0.6)
M['khSlate'] = banded(material('khSlate', '#4d545e', 0.6, vary='#444a53', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 130.0, 0.3)
M['khWall'] = masonry('khWall', '#cbbf9f', '#a99c7d', scale=80.0, vary='#c0b393')
M['khGrass'] = material('khGrass', '#7cad4a', 0.85, vary='#6c9d40', vary_scale=8, bump=0.15, bump_scale=300)
M['khSoil'] = material('khSoil', '#a39462', 0.9, vary='#94865a', vary_scale=20, bump=0.3, bump_scale=300)
M['khPave'] = material('khPave', '#cfc6b2', 0.8, vary='#c1b7a1', vary_scale=40, bump=0.15, bump_scale=300)
M['khVine'] = material('khVine', '#5f8f35', 0.85, vary='#52802d', vary_scale=20, bump=0.4, bump_scale=120)
M['khCollege'] = material('khCollege', '#efe2c4', 0.8, vary='#e4d6b6', vary_scale=20, bump=0.1, bump_scale=200)
M['khTrim'] = material('khTrim', '#faf5ea', 0.7)
M['khTiles'] = banded(material('khTiles', '#b5553a', 0.75, vary='#a44a31', vary_scale=12, bump=0.12, bump_scale=200), 'Z', 260.0, 0.25)

S = 0.021               # metres to the tile's units
CX0, CY0 = -4.0, 4.0
RC = (PLINTH_R - 0.006) / S
TOP = 16.0                                                         # the terrace's height over the valley


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def Q(x, y, z):
    """A point z metres above the terrace."""
    return P(x, y, TOP + z)


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


# ------------------------------------------------------------------ the terrace: the street's balustrade line, the south and east walls
B0 = (-58.0, 6.0)                                                  # a point on the balustrade's line
U = (-0.70711, 0.70711)                                            # along the street, to the north-west
V = (0.70711, 0.70711)                                             # across it, towards the college
SOUTH, EAST = -26.6, 54.0


def d_line(x, y):
    """How far (m) a point is beyond the balustrade, on the valley side."""
    return -((x - B0[0]) * V[0] + (y - B0[1]) * V[1])


def d_box(x, y):
    qx, qy = abs(x - (EAST - 72.0)) - 69.0, abs(y - (SOUTH + 60.0)) - 57.0
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - 3.0


def H0(x, y):
    d = max(d_line(x, y), d_box(x, y))
    if d <= 0.0:
        return TOP
    if d < 1.5:
        return TOP - 6.0 * d / 1.5
    return 2.0 + (TOP - 8.0) * smoothstep(26.0, 1.5, d) + 0.9 * smoothstep(1.5, 6.0, d) * noise.noise(Vector((x * 0.06, y * 0.06, 0.7)))


def H(x, y):
    return H0(x, y) * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


def in_square(x, y):
    """The square before the west front and the street along the college."""
    return d_line(x, y) < 0.0 and (-9.0 < d_line(x, y) or (-44.0 < x < -22.0 and -24.0 < y < 22.0))


GRASS, SOIL, PAVE = 0, 1, 2


def pick(z, nz, xs, ys):
    x, y, zm = xs / S + CX0, ys / S + CY0, z / S
    if zm > TOP - 0.3 and nz > 0.9:
        return PAVE if in_square(x, y) else GRASS
    if y < SOUTH - 3.0 and -32.0 < x < 52.0 and zm < TOP - 6.5:
        return SOIL
    return GRASS


land = ground_tile(lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['khGrass'], M['khSoil'], M['khPave']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
stone, shade, spires, slate, WALL, college, trim, tiles = (bmesh.new() for _ in range(8))
WIN, GLAZE, FIN, CROCK = [], [], [], []


def prism(bm, pts, z0, z1, top=True):
    f = Q if top else P
    add_prism(bm, [bm.verts.new(f(x, y, z0)) for x, y in pts], [bm.verts.new(f(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1, top=True):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1, top)


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def window(x, y, z, w, h, n, shape='pointed'):
    q = Q(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def spire(cx, cy, z0, w, h, bm=None, crockets=True):
    bm = bm or spires
    hw = w / 2
    b = [bm.verts.new(Q(cx + dx, cy + dy, z0)) for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
    top = bm.verts.new(Q(cx, cy, z0 + h))
    for k in range(4):
        bm.faces.new((b[k], b[(k + 1) % 4], top))
    bm.faces.new(list(reversed(b)))
    if crockets:
        for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)):
            for f in (0.35, 0.65):
                q = Q(cx + dx * (1 - f), cy + dy * (1 - f), z0 + h * f)
                CROCK.append(((q.x, q.y, q.z), w * 0.17 * S, 1.0))
        q = Q(cx, cy, z0 + h + w * 0.15)
        FIN.append(((q.x, q.y, q.z), w * 0.2 * S, 1.2))


def pinnacle(cx, cy, z0, h, w):
    box(shade, cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, z0, z0 + 0.45 * h)
    box(stone, cx - w * 0.6, cy - w * 0.6, cx + w * 0.6, cy + w * 0.6, z0 + 0.45 * h, z0 + 0.45 * h + 0.3)
    spire(cx, cy, z0 + 0.45 * h + 0.3, w * 1.05, 0.55 * h - 0.3)


def parapet(pts, z):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L * 0.25, (bx - ax) / L * 0.25
        prism(stone, [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)], z + 0.9, z + 1.2)
        n = int(L / 1.2) + 1
        for k in range(n):
            f = k / max(1, n - 1)
            x, y = ax + (bx - ax) * f, ay + (by - ay) * f
            box(stone, x - 0.16, y - 0.16, x + 0.16, y + 0.16, z, z + 0.9)


def tent(bm, x0, x1, y0, y1, z0, h, over=0.6):
    """A tall tent roof: a steep pyramid, flaring a little at its foot."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2 + over, (y1 - y0) / 2 + over
    r0 = [bm.verts.new(Q(cx + sx * hx, cy + sy * hy, z0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    r1 = [bm.verts.new(Q(cx + sx * hx * 0.52, cy + sy * hy * 0.52, z0 + 0.24 * h)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    apex = bm.verts.new(Q(cx, cy, z0 + h))
    bm.faces.new(list(reversed(r0)))
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((r0[k], r0[j], r1[j], r1[k]))
        bm.faces.new((r1[k], r1[j], apex))
    cylinder(f'tentNeedle{x0:.0f}{y0:.0f}', M['khSlate'], 0.35 * S, 5.0 * S, Q(cx, cy, z0 + h - 0.5), segs=8, r2=0.0)
    lathe(f'tentBall{x0:.0f}{y0:.0f}', M['gold'], [(0.0, 0.0), (0.45 * S, 0.3 * S), (0.45 * S, 0.7 * S), (0.0, 1.0 * S)], Q(cx, cy, z0 + h + 1.2), segs=12, smooth=True)
    return (cx, cy, hx, hy)


# ------------------------------------------------------------------ the nave: five aisles under the three tents
NX0, NX1 = -20.0, 2.0
NW_, NH = 19.0, 24.0
box(stone, NX0, -NW_, NX1, NW_, -1.0, NH - 0.1)
TENTS = [tent(slate, NX0, NX1, -6.5, 6.5, NH, 30.0), tent(slate, NX0, NX1, -NW_, -6.5, NH, 25.0), tent(slate, NX0, NX1, 6.5, NW_, NH, 25.0)]
for cx, cy, hx, hy in TENTS[:2]:                                   # little dormers on the tents' south faces
    for f in (-0.45, 0.0, 0.45):
        x = cx + f * hx * 0.9
        y = cy - hy * 0.74
        box(slate, x - 0.8, y - 0.2, x + 0.8, y + 1.2, NH + 3.4, NH + 5.2)
        window(x, y - 0.2, NH + 3.6, 0.9, 1.3, (0, -1), 'rect')
for cx, cy, hx, hy in TENTS:                                       # and on their west faces
    for f in (-0.35, 0.35):
        y = cy + f * hy * 0.9
        x = cx - hx * 0.74
        box(slate, x - 0.2, y - 0.8, x + 1.2, y + 0.8, NH + 3.4, NH + 5.2)
        window(x - 0.2, y, NH + 3.6, 0.9, 1.3, (-1, 0), 'rect')
# the west front: its great window, the portal, the buttresses
for y in (-NW_, -6.5, 6.5, NW_):
    box(shade, NX0 - 3.5, y - 1.1, NX0 + 0.2, y + 1.1, -1.0, 19.0)
    box(shade, NX0 - 2.0, y - 0.9, NX0 + 0.2, y + 0.9, 19.0, NH)
    pinnacle(NX0 - 2.6, y, 19.0, 8.0, 1.6)
    pinnacle(NX0 - 1.0, y, NH, 7.0, 1.4)
window(NX0, 0.0, 9.0, 6.4, 13.0, (-1, 0))
window(NX0 - 1.2, 0.0, 0.0, 3.4, 6.6, (-1, 0))
box(shade, NX0 - 1.2, -2.6, NX0, 2.6, 0.0, 7.8)
for y in (-12.7, 12.7):
    window(NX0, y, 8.0, 3.6, 11.0, (-1, 0))
    window(NX0, y, 0.0, 2.2, 4.6, (-1, 0))
# the nave's sides: tall windows between buttresses
for x in (NX0, -13.3, -6.7, NX1 - 0.5):
    for sy in (-1, 1):
        box(shade, x - 1.0, sy * NW_, x + 1.0, sy * (NW_ + 3.4), -1.0, 20.0)
        pinnacle(x, sy * (NW_ + 2.2), 20.0, 8.0, 1.5)
for x in (-16.65, -10.0, -3.35):
    for sy in (-1, 1):
        window(x, sy * NW_, 5.0, 3.2, 14.0, (0, sy))

# ------------------------------------------------------------------ the choir: clerestory, ambulatory, chapels and the apse
CX1, CA = 30.0, 30.0                                               # the straight bays' end, the apse's centre
CH, CR, AH, KH = 32.0, 44.0, 18.0, 13.0
box(stone, NX1 - 0.5, -7.0, CX1, 7.0, -1.0, CH)
APSE = [(CA + 7.0 * math.cos(math.radians(a)), 7.0 * math.sin(math.radians(a))) for a in range(-90, 91, 20)]
prism(stone, APSE, -1.0, CH)
for sy in (-1, 1):
    box(stone, NX1 - 0.5, sy * 7.0, CX1, sy * 13.0, -1.0, AH)
    box(stone, NX1 - 0.5, sy * 13.0, CX1, sy * 19.0, -1.0, KH)
AMB = [(CA + 13.0 * math.cos(math.radians(a)), 13.0 * math.sin(math.radians(a))) for a in range(-90, 91, 15)]
prism(stone, AMB, -1.0, AH)
for k, a in enumerate((-60.0, -20.0, 20.0, 60.0)):                 # the radiating chapels
    ar = math.radians(a)
    cx, cy = CA + 16.0 * math.cos(ar), 16.0 * math.sin(ar)
    prism(stone, ngon(cx, cy, 4.2, 8, math.radians(22.5)), -1.0, KH)
    lathe(f'chapelRoof{k}', M['khSlate'], [(4.7 * S, 0.0), (2.0 * S, 3.0 * S), (0.0, 7.0 * S)], Q(cx, cy, KH), segs=8)
    for b in (-0.5, 0.5):
        wa = ar + b * 0.55
        window(cx + 4.0 * math.cos(wa), cy + 4.0 * math.sin(wa), 2.5, 1.8, 7.0, (math.cos(wa), math.sin(wa)))


def lean(bm, x0, x1, y_out, y_in, z_out, z_in):
    v = [bm.verts.new(Q(x, y, z)) for x, y, z in ((x0, y_out, z_out), (x1, y_out, z_out), (x1, y_in, z_in), (x0, y_in, z_in))]
    bm.faces.new(v)


for sy in (-1, 1):
    lean(slate, NX1 - 0.5, CX1, sy * 13.4, sy * 7.0, AH, AH + 4.0)
    lean(slate, NX1 - 0.5, CX1, sy * 19.4, sy * 13.0, KH, KH + 3.5)
lathe('ambulatoryRoof', M['khSlate'], [(13.4 * S, 0.0), (7.0 * S, 4.0 * S)], Q(CA, 0.0, AH), segs=24)
v = [slate.verts.new(Q(x, y, CH)) for x, y in ((NX1 - 0.5, -7.3), (CX1, -7.3), (CX1, 7.3), (NX1 - 0.5, 7.3))] + \
    [slate.verts.new(Q(x, 0.0, CR)) for x in (NX1 - 0.5, CX1)]
slate.faces.new((v[0], v[1], v[5], v[4]))
slate.faces.new((v[3], v[2], v[5], v[4]))
add_prism(stone, [stone.verts.new(Q(NX1 - 0.5, y, z)) for y, z in ((-7.3, CH), (7.3, CH), (0.0, CR))],
          [stone.verts.new(Q(NX1 - 0.2, y, z)) for y, z in ((-7.3, CH), (7.3, CH), (0.0, CR))])
lathe('apseRoof', M['khSlate'], [(7.4 * S, 0.0), (0.0, (CR - CH) * S)], Q(CA, 0.0, CH), segs=20)
parapet([(NX1, -7.3), (CX1, -7.3)], CH)
parapet([(NX1, 7.3), (CX1, 7.3)], CH)
for x in (5.0, 9.5, 14.0, 18.5, 23.0, 27.5):                        # clerestory and chapel windows
    for sy in (-1, 1):
        window(x, sy * 7.0, AH + 4.5, 2.4, 8.5, (0, sy))
        window(x, sy * 19.0, 2.5, 2.6, 8.5, (0, sy))
for a in (-60.0, -30.0, 0.0, 30.0, 60.0):
    ar = math.radians(a)
    window(CA + 7.0 * math.cos(ar), 7.0 * math.sin(ar), AH + 4.5, 2.0, 8.5, (math.cos(ar), math.sin(ar)))
# the double flying buttresses on their piers: along the choir and round the apse
PIERS = [((x, sy * 22.0), (x, sy * 13.6), (x, sy * 7.3)) for x in (7.25, 11.75, 16.25, 20.75, 25.25) for sy in (-1, 1)]
for a in (-75.0, -45.0, -15.0, 15.0, 45.0, 75.0):
    ar = math.radians(a)
    PIERS.append(tuple((CA + r * math.cos(ar), r * math.sin(ar)) for r in (21.5, 13.6, 7.3)))
for k, ((ox, oy), (mx, my), (ix, iy)) in enumerate(PIERS):
    box(shade, ox - 1.0, oy - 1.0, ox + 1.0, oy + 1.0, -1.0, 24.0)
    pinnacle(ox, oy, 24.0, 9.0, 1.5)
    box(shade, mx - 0.7, my - 0.7, mx + 0.7, my + 0.7, -1.0, 26.0)
    pinnacle(mx, my, 26.0, 6.5, 1.1)
    bar(f'flyerLow{k}', M['khShade'], Q(ox, oy, 20.0), Q(mx, my, 23.0), 0.75 * S)
    bar(f'flyerHigh{k}', M['khShade'], Q(ox, oy, 22.5), Q(mx, my, 25.5), 0.75 * S)
    bar(f'flyerInner{k}', M['khShade'], Q(mx, my, 24.0), Q(ix, iy, 29.5), 0.7 * S)
    pinnacle(ix, iy, CH, 5.0, 0.9)

# ------------------------------------------------------------------ the Jesuit College along the street
CC = (B0[0] + 15.5 * V[0], B0[1] + 15.5 * V[1])                     # its middle
HA, HB, CHT = 14.0, 6.5, 15.0                                       # its half length and width, its height


def W(a, b):
    """College coordinates (along the street, across it) to the plan."""
    return CC[0] + a * U[0] + b * V[0], CC[1] + a * U[1] + b * V[1]


def cbox(bm, a0, b0, a1, b1, z0, z1):
    prism(bm, [W(a0, b0), W(a1, b0), W(a1, b1), W(a0, b1)], z0, z1)


cbox(college, -HA, -HB, HA, HB, -1.0, CHT)
cbox(college, -4.0, -HB - 0.8, 4.0, -HB + 0.5, -1.0, CHT + 1.6)     # the middle bay
for z0, z1 in ((4.8, 5.2), (9.8, 10.2)):
    cbox(trim, -HA - 0.15, -HB - 0.15, HA + 0.15, HB + 0.15, z0, z1)
cbox(trim, -HA - 0.35, -HB - 0.35, HA + 0.35, HB + 0.35, CHT - 0.5, CHT)
cbox(trim, -4.2, -HB - 1.0, 4.2, -HB + 0.4, CHT + 1.1, CHT + 1.6)
tri = [W(-4.2, -HB - 1.0), W(4.2, -HB - 1.0)]
pa, pb = [trim.verts.new(Q(x, y, CHT + 1.6)) for x, y in tri], None
apex0 = trim.verts.new(Q(*W(0.0, -HB - 1.0), CHT + 4.0))
apex1 = trim.verts.new(Q(*W(0.0, -HB + 0.4), CHT + 4.0))
back = [trim.verts.new(Q(x, y, CHT + 1.6)) for x, y in (W(-4.2, -HB + 0.4), W(4.2, -HB + 0.4))]
add_prism(trim, [pa[0], pa[1], apex0], [back[0], back[1], apex1])


def mansard(bm):
    lo = [bm.verts.new(Q(*W(a, b), CHT)) for a, b in ((-HA - 0.3, -HB - 0.3), (HA + 0.3, -HB - 0.3), (HA + 0.3, HB + 0.3), (-HA - 0.3, HB + 0.3))]
    mid = [bm.verts.new(Q(*W(a, b), CHT + 4.2)) for a, b in ((-HA + 1.2, -HB + 1.2), (HA - 1.2, -HB + 1.2), (HA - 1.2, HB - 1.2), (-HA + 1.2, HB - 1.2))]
    top = [bm.verts.new(Q(*W(a, 0.0), CHT + 7.0)) for a in (-HA + 1.2 + HB - 1.2, HA - 1.2 - (HB - 1.2))]
    bm.faces.new(list(reversed(lo)))
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((lo[k], lo[j], mid[j], mid[k]))
    bm.faces.new((mid[0], mid[1], top[1], top[0]))
    bm.faces.new((mid[2], mid[3], top[0], top[1]))
    bm.faces.new((mid[1], mid[2], top[1]))
    bm.faces.new((mid[3], mid[0], top[0]))


mansard(tiles)
NSW = (-V[0], -V[1])
for k in range(11):                                                 # its windows: the street side, the end towards the church
    a = -HA + 1.6 + (2 * HA - 3.2) * k / 10
    if abs(a) < 4.2:
        continue
    for z, h in ((1.2, 2.4), (6.0, 2.7), (11.0, 2.6)):
        x, y = W(a, -HB)
        q = Q(x, y, z)
        GLAZE.append((q.x, q.y, q.z, 1.3 * S, h * S, NSW, 'rect'))
for a in (-2.4, 0.0, 2.4):
    for z, h in ((6.0, 3.0), (11.0, 3.0)):
        x, y = W(a, -HB - 0.8)
        q = Q(x, y, z)
        GLAZE.append((q.x, q.y, q.z, 1.4 * S, h * S, NSW, 'round'))
x, y = W(0.0, -HB - 0.8)
q = Q(x, y, 0.0)
WIN.append((q.x, q.y, q.z, 2.2 * S, 3.8 * S, NSW, 'round'))
for b in (-3.9, -1.3, 1.3, 3.9):
    for z, h in ((1.2, 2.4), (6.0, 2.7), (11.0, 2.6)):
        x, y = W(-HA, b)
        q = Q(x, y, z)
        GLAZE.append((q.x, q.y, q.z, 1.3 * S, h * S, (-U[0], -U[1]), 'rect'))
for k in range(5):                                                  # dormers in the mansard
    a = -HA + 3.0 + (2 * HA - 6.0) * k / 4
    cbox(tiles, a - 0.8, -HB + 0.1, a + 0.8, -HB + 1.6, CHT + 0.9, CHT + 2.9)
    x, y = W(a, -HB + 0.1)
    q = Q(x, y, CHT + 1.2)
    GLAZE.append((q.x, q.y, q.z, 1.0 * S, 1.4 * S, NSW, 'round'))
# the balustrade above the valley, its piers
t0, t1 = -30.0, 46.1
L = t1 - t0
for k in range(int(L / 0.9)):
    t = t0 + L * (k + 0.5) / int(L / 0.9)
    x, y = B0[0] - U[0] * t - V[0] * 0.3, B0[1] - U[1] * t - V[1] * 0.3
    if rad(x, y) < RC - 5.0:
        box(trim, x - 0.15, y - 0.15, x + 0.15, y + 0.15, 0.0, 0.9)
for k in range(int(L / 6.0) + 1):
    t = t0 + L * k / int(L / 6.0)
    x, y = B0[0] - U[0] * t - V[0] * 0.3, B0[1] - U[1] * t - V[1] * 0.3
    if rad(x, y) < RC - 5.0:
        box(trim, x - 0.5, y - 0.5, x + 0.5, y + 0.5, 0.0, 1.3)
        box(trim, x - 0.6, y - 0.6, x + 0.6, y + 0.6, 1.3, 1.5)
for k in range(int(L / 3.0)):
    ta, tb = t0 + 3.0 * k, t0 + 3.0 * (k + 1)
    pa, pb = (B0[0] - U[0] * ta, B0[1] - U[1] * ta), (B0[0] - U[0] * tb, B0[1] - U[1] * tb)
    if rad(*pa) < RC - 5.0 and rad(*pb) < RC - 5.0:
        rail = [(pa[0] - V[0] * 0.55, pa[1] - V[1] * 0.55), (pb[0] - V[0] * 0.55, pb[1] - V[1] * 0.55), (pb[0] + V[0] * 0.05, pb[1] + V[1] * 0.05), (pa[0] + V[0] * 0.05, pa[1] + V[1] * 0.05)]
        prism(trim, rail, 0.9, 1.1)
        foot = [(pa[0] - V[0] * 2.0, pa[1] - V[1] * 2.0), (pb[0] - V[0] * 2.0, pb[1] - V[1] * 2.0), (pb[0] + V[0] * 0.4, pb[1] + V[1] * 0.4), (pa[0] + V[0] * 0.4, pa[1] + V[1] * 0.4)]
        prism(WALL, foot, -9.0, 0.0)

# ------------------------------------------------------------------ the terrace walls on the south and east
x = -26.0
while x < EAST:
    if rad(x, SOUTH) < RC - 4.0 and rad(x + 3.0, SOUTH) < RC - 4.0:
        box(WALL, x, SOUTH - 1.9, min(x + 3.0, EAST + 2.0), SOUTH + 0.4, -9.0, 0.6)
    x += 3.0
y = SOUTH - 1.9
while y < RC:
    if rad(EAST, y + 3.0) < RC - 4.0:
        box(WALL, EAST - 0.4, y, EAST + 1.9, y + 3.0, -9.0, 0.6)
    y += 3.0

# ------------------------------------------------------------------ the vineyard on the slope, trees, visitors
VINES = []
for j in range(11):
    y = SOUTH - 5.0 - 2.2 * j
    for k in range(80):
        x = -30.0 + 1.0 * k + (0.5 if j % 2 else 0.0)
        if rad(x, y) > RC - 5.0 or x > EAST - 3.0 or d_line(x, y) > -1.0 + 0.0 and x < -26.0:
            continue
        g = H(x, y)
        if g > TOP - 7.0:
            continue
        q = P(x + rng.uniform(-0.15, 0.15), y, g + 0.75)
        VINES.append((q.to_tuple(), rng.uniform(0.5, 0.65) * S, 1.15))
blob_cloud('vines', M['khVine'], VINES, subdivisions=1)
LEAF, LEAF2, TRUNKS, SPOTS = [], [], bmesh.new(), []


def church_or_college(x, y):
    if -26.0 < x < 52.0 and -25.0 < y < 25.0:
        return True
    a = (x - CC[0]) * U[0] + (y - CC[1]) * U[1]
    b = (x - CC[0]) * V[0] + (y - CC[1]) * V[1]
    return abs(a) < HA + 3.0 and -HB - 10.0 < b < HB + 3.0


for _ in range(4000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 5.0 or church_or_college(x, y) or in_square(x, y) or any(math.hypot(x - a, y - b) < 5.0 for a, b in SPOTS):
        continue
    if y < SOUTH - 3.0 and -32.0 < x < EAST - 2.0:                   # the vineyard
        continue
    SPOTS.append((x, y))
    g = H(x, y)
    h = rng.uniform(7.0, 11.0)
    q0, q1 = P(x, y, g - 0.5), P(x, y, g + h * 0.6)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=6, radius1=0.45 * S, radius2=0.32 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    target = LEAF if rng.random() < 0.6 else LEAF2
    for j in range(4):
        q = P(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), g + h * rng.uniform(0.7, 1.0))
        target.append((q.to_tuple(), rng.uniform(1.9, 2.7) * S, 0.85))
    if len(SPOTS) >= 60:
        break
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], LEAF2, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
WHERE = [(rng.uniform(-40.0, -25.0), rng.uniform(-18.0, 16.0)) for _ in range(9)]
for _ in range(8):
    t = rng.uniform(-14.0, 30.0)
    WHERE.append((B0[0] - U[0] * t + V[0] * rng.uniform(1.5, 7.5), B0[1] - U[1] * t + V[1] * rng.uniform(1.5, 7.5)))
WHERE += [(rng.uniform(-18.0, 48.0), rng.uniform(-25.5, -23.5)) for _ in range(5)]
for k, (x, y) in enumerate(WHERE):
    q = Q(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

finish('stone', stone, M['khStone'], smooth_sides=False)
finish('stoneShade', shade, M['khShade'], smooth_sides=False)
finish('spires', spires, M['khStone'], smooth_sides=False)
finish('slate', slate, M['khSlate'], smooth_sides=False)
finish('walls', WALL, M['khWall'], smooth_sides=False)
finish('college', college, M['khCollege'], smooth_sides=False)
finish('collegeTrim', trim, M['khTrim'], smooth_sides=False)
finish('collegeRoof', tiles, M['khTiles'], smooth_sides=False)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)
windows('windows', M['khDark'], WIN, depth=0.5 * S)
glazed('collegeWindows', GLAZE, M['khTrim'], depth=0.3 * S)
blob_cloud('crockets', M['khStone'], CROCK, subdivisions=1)
blob_cloud('finials', M['khStone'], FIN, subdivisions=2)

R = Matrix.Rotation(math.radians(28.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('kutna-hora')
