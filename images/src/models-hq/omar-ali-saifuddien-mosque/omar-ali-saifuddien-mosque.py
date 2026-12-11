# The Omar Ali Saifuddien Mosque in Bandar Seri Begawan, Brunei, in the high-quality look (hq.py), laid
# out in metres (the terrace and the hall smaller than they are, the river brought round the back and the
# water village brought close): the white marble terrace rising out of the lagoon with its balustrade,
# the prayer hall's arcaded loggia and its tall round-arched windows, the domed kiosks on its corners,
# the square clerestory and the drum under the great golden onion dome and its crescent; the minaret
# storey by storey to its balcony, its arcaded top stage, its lantern and golden cupola; the stone royal
# barge moored in the lagoon with its tiered pavilion and gilded prow, the gangway out to it; the
# walkway across the water to Kampong Ayer, its painted houses on stilts under tin roofs along their
# boardwalk; water taxis, a fountain on the terrace and one in the gardens, palms, people.
# Run: blender -b --factory-startup -P omar-ali-saifuddien-mosque.py -- omar-ali-saifuddien-mosque-1024.png 1024 omar-ali-saifuddien-mosque.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup(top='grass')
rng = random.Random(1958)
S = 0.024
TURN = math.radians(0.0)
L0 = 1.2                                              # the ground's height over the turf: the water sinks below it
WATER = 0.55                                          # the water's surface over the turf
ZW = WATER - L0                                       # the water's surface in the model's heights
ZBED = -L0 - 0.1                                      # just under the river bed: piers, posts and walls start here

M['marble'] = cavity(ashlar('oasMarble', '#f2f0ea', '#d4d0c7', '#e8e5de', 1.6, 0.8, S, rough=0.45), 0.02, 0.6)
M['trim'] = material('oasTrim', '#faf8f3', 0.4, vary='#efece5', vary_scale=40)
M['domeGold'] = material('oasDomeGold', '#e8b440', 0.3, vary='#d49b2c', vary_scale=700, metallic=1.0, bump=0.08, bump_scale=1200)
M['glass'] = material('oasGlass', '#2c5a78', 0.15, vary='#3f7a9a', vary_scale=10, coat=0.6)
M['recess'] = material('oasRecess', '#3b3a3a', 0.8)
M['paving'] = chequer('oasPaving', '#efede7', '#cdc8be', scale=1 / (1.2 * S), rough=0.4)
M['path'] = material('oasPath', '#d9d2c2', 0.85, vary='#cbc3b1', vary_scale=60, bump=0.15, bump_scale=400)
M['bank'] = material('lagoonBank', '#56783a', 0.9, vary='#648743', vary_scale=40, bump=0.3, bump_scale=200)
M['hull'] = material('bargeHull', '#f5f3ee', 0.45, vary='#ebe8e0', vary_scale=40)
M['royal'] = banded(material('bargeRoof', '#e0aa2e', 0.45, vary='#cf9622', vary_scale=40, bump=0.1, bump_scale=300), 'Z', 1 / (0.3 * S), 0.25)
M['timber'] = material('stiltTimber', '#5a4330', 0.85, vary='#4a3626', vary_scale=40, bump=0.3, bump_scale=300)
M['planks'] = banded(material('boardwalk', '#8a6a48', 0.8, vary='#7a5c3c', vary_scale=50, bump=0.2, bump_scale=300), 'X', 1 / (0.25 * S), 0.3)
M['iron'] = material('oasIron', '#2e2e30', 0.5, metallic=0.6)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
PAINTS = ['#7fb3d1', '#9cc99a', '#ead68a', '#eaa9a4', '#f2eee4', '#a6d1cb', '#d8b98a', '#c7b2d9']
TINS = [('#a8402a', '#8f3422'), ('#2f6a47', '#255a3b'), ('#2f5d8c', '#264f78'), ('#7b8085', '#6a6f74'), ('#b85a2e', '#9e4b25')]
for k, c in enumerate(PAINTS):
    M[f'paint{k}'] = banded(material(f'housePaint{k}', c, 0.75, bump=0.1, bump_scale=300), 'Z', 1 / (0.28 * S), 0.25)
for k, (c, v) in enumerate(TINS):
    M[f'tin{k}'] = banded(material(f'tinRoof{k}', c, 0.5, vary=v, vary_scale=40, metallic=0.2), 'Z', 1 / (0.5 * S), 0.2)
M['hedge'] = material('hedge', '#3f7a32', 0.8, vary='#4d8a3a', vary_scale=60, bump=0.4, bump_scale=300)
M['flowers'] = material('flowers', '#d9466e', 0.6, vary='#f08a3c', vary_scale=90)
M['soil'] = material('bedSoil', '#5b4632', 0.95)
for k, c in enumerate(('#2f6db0', '#c23b2e', '#2f8a5c')):
    M[f'taxi{k}'] = material(f'waterTaxi{k}', c, 0.45)


def P(x, y, z):
    return Vector((x * S, y * S, G + (z + L0) * S))


def Z(z):
    return G + (z + L0) * S


def xy(x, y):
    return (x * S, y * S)


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def seg_box(bm, a, b, z0, z1, w):
    """A beam from (x, y) point a to b, w across, from z0 to z1."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    m = Matrix.Translation(P((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (z0 + z1) / 2)) @ Matrix.Rotation(ang, 4, 'Z')
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((length * S, w * S, (z1 - z0) * S, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Face:
    """A wall's face: (cx, cy) on its surface and its outward normal (nx, ny); u runs along it, d out of it."""

    def __init__(self, cx, cy, nx, ny):
        self.cx, self.cy, self.nx, self.ny = cx, cy, nx, ny
        self.tx, self.ty = -ny, nx

    def at(self, u, d=0.0):
        return (self.cx + self.tx * u + self.nx * d, self.cy + self.ty * u + self.ny * d)

    def v(self, bm, u, z, d):
        return bm.verts.new(P(*self.at(u, d), z))


def fprism(bm, F, outline, d0, d1):
    """An outline in the face's (u, z), standing out of it from d0 to d1."""
    add_prism(bm, [F.v(bm, u, z, d1) for u, z in outline], [F.v(bm, u, z, d0) for u, z in outline])


def fbox(bm, F, u0, u1, z0, z1, d0, d1):
    fprism(bm, F, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], d0, d1)


BEFORE = set(bpy.data.objects)
WIN, OPEN, DOOR = [], [], []
TRIM, BAL, GOLD = bmesh.new(), bmesh.new(), bmesh.new()   # white mouldings, balustrades, gilding


def spec(kind, F, u, z, w, h, shape, d=0.08):
    x, y = F.at(u, d)
    kind.append((*xy(x, y), Z(z), w * S, h * S, (F.nx, F.ny), shape))


POSTS = set()                                         # posts already standing: a corner gets one, not two


def balustrade(a, b, z, h=1.0, step=0.5):
    """A marble balustrade from (x, y) point a to b standing at z: a post at each end and every few
    balusters, the plinth and the handrail running between the end posts."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    a2, b2 = (a[0] + ux * 0.2, a[1] + uy * 0.2), (b[0] - ux * 0.2, b[1] - uy * 0.2)
    seg_box(BAL, a2, b2, z, z + 0.18, 0.36)
    seg_box(BAL, a2, b2, z + h - 0.14, z + h, 0.34)
    n = max(1, int(length / step))
    for k in range(n + 1):
        x, y = a[0] + ux * length * k / n, a[1] + uy * length * k / n
        if k in (0, n) or (k % 6 == 0 and n - k > 2):
            key = (round(x, 1), round(y, 1), round(z, 1))
            if key not in POSTS:
                POSTS.add(key)
                cube(BAL, x, y, z + h / 2 + 0.04, 0.44, 0.44, h + 0.08)
        else:
            cube(BAL, x, y, z + h / 2, 0.13, 0.13, h - 0.3)


def onion(name, x, y, z, r, h, mat=None, finial=True):
    """A bulbous dome on its round foot (r its foot's radius over 0.86), with a gilded finial."""
    prof = [(r * 0.86, 0), (r, h * 0.12), (r * 1.06, h * 0.3), (r * 0.95, h * 0.5), (r * 0.7, h * 0.68), (r * 0.38, h * 0.84), (r * 0.12, h * 0.95), (0.0, h)]
    lathe(name, mat or M['domeGold'], [(a * S, b * S) for a, b in prof], (x * S, y * S, Z(z)), segs=48, smooth=True)
    if finial:
        fin = [(r * 0.08, 0), (r * 0.1, h * 0.06), (r * 0.04, h * 0.12), (r * 0.07, h * 0.18), (r * 0.02, h * 0.28), (0.0, h * 0.34)]
        lathe(name + 'Finial', M['gold'], [(a * S, b * S) for a, b in fin], (x * S, y * S, Z(z + h - 0.1)), segs=16, smooth=True)


VX = 0.53 * math.cos(-TURN) - 0.85 * math.sin(-TURN)     # the way the camera looks, in the layout
VY = 0.53 * math.sin(-TURN) + 0.85 * math.cos(-TURN)


def crescent(x, y, z, size):
    """A gilded crescent, horns up, turned to face the camera; z its circle's middle."""
    F = Face(x, y, -VX, -VY)
    outer = [(math.cos(a), math.sin(a)) for a in (math.radians(154.05 + 231.9 * k / 16) for k in range(17))]
    inner = [(0.9 * math.cos(b), 0.4 + 0.9 * math.sin(b)) for b in (math.radians(2.39 - 184.78 * k / 16) for k in range(1, 16))]
    fprism(GOLD, F, [(u * size, z + v * size) for u, v in outer + inner], -0.07 * size, 0.07 * size)


def kiosk(name, x, y, z, r, h):
    """An open eight-columned kiosk under a golden onion dome."""
    cylinder(name + 'Base', M['trim'], r * 1.1 * S, 0.5 * S, (x * S, y * S, Z(z)), segs=16)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        cylinder(f'{name}Col{k}', M['trim'], 0.14 * S, h * 0.45 * S, ((x + r * 0.82 * math.cos(a)) * S, (y + r * 0.82 * math.sin(a)) * S, Z(z + 0.5)), segs=8)
    lathe(name + 'Eave', M['trim'], [(r * 1.15 * S, 0), (r * 1.15 * S, 0.25 * S), (r * 0.9 * S, 0.45 * S)], (x * S, y * S, Z(z + 0.5 + h * 0.45)), segs=24)
    onion(name + 'Dome', x, y, z + 0.95 + h * 0.45, r * 0.85, h * 0.55)


def lamp(x, y, z, h=3.4):
    cylinder(f'lampPost{x:.1f}_{y:.1f}', M['iron'], 0.09 * S, h * S, (x * S, y * S, Z(z)), segs=8)
    lathe(f'lampHead{x:.1f}_{y:.1f}', M['white'], [(0.0, 0.0), (0.28 * S, 0.1 * S), (0.32 * S, 0.35 * S), (0.2 * S, 0.6 * S), (0.0, 0.7 * S)],
          (x * S, y * S, Z(z + h)), segs=12, smooth=True)


# ------------------------------------------------------------------ the ground: the lagoon in front, the river round the back and the left
LX, LY, LRX, LRY = -6.0, -27.0, 32.0, 18.0             # the lagoon: a rounded rectangle
RC, RHW, RA0, RA1 = 45.0, 8.5, math.radians(40.0), math.radians(215.0)   # the river: a band round the back


def lagoon_e(x, y):
    return (abs(x - LX) / LRX) ** 4 + (abs(y - LY) / LRY) ** 4


def river_e(x, y):
    r = math.hypot(x, y)
    a = math.atan2(y, x) % (2 * math.pi)
    e = ((r - RC) / RHW) ** 4
    if a < RA0 or a > RA1:                            # past an end: rounded off along the bend
        arc = min((RA0 - a) % (2 * math.pi), (a - RA1) % (2 * math.pi)) * RC
        e += (arc / RHW) ** 2
    return e


def corner_e(x, y):
    """The water between them, up to the terrace's west corner."""
    return ((x + 31.0) / 7.0) ** 4 + ((y + 14.0) / 5.0) ** 4


def wet(x, y):
    """The waters joined by a soft minimum, so no tongue of grass is left where they meet."""
    k = 0.12
    es = (lagoon_e(x, y), river_e(x, y), corner_e(x, y))
    lo = min(es)
    return lo - k * math.log(sum(math.exp((lo - e) / k) for e in es))


def ground(x, y):
    g = L0 * (1.0 - smooth((1.05 - wet(x, y)) / 0.5))
    return g * smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.1)


FX, FY, FR = 44.0, 6.0, 4.0                            # the garden fountain
PROM = -47.5                                          # the promenade along the lagoon's front
JX = -26.0                                            # its west end, a round landing and a jetty


def on_path(x, y):
    return ((x > 27.0 and abs(y - 6.0) < 3.0) or (abs(x - 33.0) < 2.4 and y < 6.0) or math.hypot(x - FX, y - FY) < FR + 2.2
            or (abs(y - PROM) < 2.0 and JX < x < 33.0) or math.hypot(x - JX, y - PROM) < 3.2)


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if wet(xm, ym) < 1.0:
        return 2
    if on_path(xm, ym):
        return 1
    return 0


terrain('ground', lambda x, y: ground(x / S, y / S) * S + 0.0006, [M['grass'], M['path'], M['bank']], pick, rings=220, segs=640)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['grass'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['path'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    mx, my = sum(q.x for q in rim) / len(rim), sum(q.y for q in rim) / len(rim)
    poly.material_index = 1 if on_path(mx / S, my / S) else 0

# one sheet of water under everything: it shows only where the ground sinks below it
bm = bmesh.new()
circle = [(1.36 * math.cos(2 * math.pi * k / 160), 1.36 * math.sin(2 * math.pi * k / 160)) for k in range(160)]
add_prism(bm, [bm.verts.new((x, y, G + WATER * S)) for x, y in circle], [bm.verts.new((x, y, G + (WATER - 0.4) * S)) for x, y in circle])
finish('water', bm, M['water'], smooth_sides=False)

# ------------------------------------------------------------------ the terrace rising out of the water
TX0, TX1, TY0, TY1 = -37.5, 28.0, -10.5, 27.0
TCX, TCY = -28.0, 18.0                                # its back west corner cut off, clear of the boardwalk
ZT = 1.27                                             # its floor
TERRACE = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TCX, TY1), (TX0, TCY)]


def offset(poly, d):
    """A convex polygon (anticlockwise) grown by d, or shrunk by -d."""
    out, n = [], len(poly)
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        l1, l2 = math.hypot(p1[0] - p0[0], p1[1] - p0[1]), math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        n1 = ((p1[1] - p0[1]) / l1, -(p1[0] - p0[0]) / l1)
        n2 = ((p2[1] - p1[1]) / l2, -(p2[0] - p1[0]) / l2)
        k = d / (1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((p1[0] + (n1[0] + n2[0]) * k, p1[1] + (n1[1] + n2[1]) * k))
    return out


def prism(name, mat, poly, z0, z1):
    bm_ = bmesh.new()
    add_prism(bm_, [bm_.verts.new(P(x, y, z1)) for x, y in poly], [bm_.verts.new(P(x, y, z0)) for x, y in poly])
    return finish(name, bm_, mat, smooth_sides=False)


prism('terrace', M['marble'], TERRACE, ZBED, 1.2)
prism('terraceCoping', M['trim'], offset(TERRACE, 0.15), 0.85, 1.24)
prism('terracePaving', M['paving'], offset(TERRACE, -0.6), 1.2, ZT)
GW0, GW1 = 4.5, 7.5                                   # the gangway to the barge
WW0, WW1 = -3.3, -0.7                                 # the walkway to the village
ST0, ST1 = -1.0, 13.0                                 # the steps down to the gardens
GAPS = {0: (0, GW0 - 0.2, GW1 + 0.2), 1: (1, ST0 - 0.2, ST1 + 0.2), 4: (1, WW1 + 0.2, WW0 - 0.2)}   # edge: axis, gap's ends
RAIL = offset(TERRACE, -0.3)
for i, a in enumerate(RAIL):
    b = RAIL[(i + 1) % len(RAIL)]
    if i in GAPS:
        axis, g0, g1 = GAPS[i]
        t0, t1 = ((g - a[axis]) / (b[axis] - a[axis]) for g in (g0, g1))
        balustrade(a, (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), 1.24)
        balustrade((a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1), b, 1.24)
    else:
        balustrade(a, b, 1.24)
STEPS = bmesh.new()
for i in range(6):
    x1 = TX1 + 0.5 * (i + 1)
    top = ZT - 0.18 * (i + 1)
    cube(STEPS, (TX1 + x1) / 2, (ST0 + ST1) / 2, (top - 0.4) / 2, x1 - TX1, ST1 - ST0, top + 0.4)
finish('steps', STEPS, M['marble'], smooth_sides=False)
for y in (ST0 - 0.3, ST1 + 0.3):                      # the cheek walls either side of the steps
    fprism(TRIM, Face(TX1, y, 0, -1), [(0.0, -0.3), (3.3, -0.3), (3.3, 0.35), (0.0, 1.6)], -0.3, 0.3)
    lamp(TX1 + 3.0, y, 0.35)

# lamps along the terrace's front, flower beds on its west end
for x in (-31.0, -21.0, -11.0, -1.0, 13.0, 22.0):
    lamp(x, TY0 + 0.9, ZT)
for x0, x1 in ((-35.0, -30.0), (-25.0, -20.0)):
    block(f'bedCurb{x0}', M['marble'], x0, x1, -8.6, -4.6, ZT, ZT + 0.45)
    block(f'bedSoil{x0}', M['soil'], x0 + 0.25, x1 - 0.25, -8.35, -4.85, ZT, ZT + 0.5)
    blob_cloud(f'bedHedge{x0}', M['hedge'], [(P(x0 + 0.6 + (x1 - x0 - 1.2) * k / 6, yy, ZT + 0.75), 0.55 * S, 0.7) for k in range(7) for yy in (-8.0, -5.2)])
    blob_cloud(f'bedFlowers{x0}', M['flowers'], [(P(x0 + 1.2 + (x1 - x0 - 2.4) * k / 3, -6.6, ZT + 0.8), 0.6 * S, 0.6) for k in range(4)])

# the fountain on the terrace beside the minaret
annulus('terraceFountain', M['marble'], 3.0 * S, 2.6 * S, Z(ZT), Z(ZT + 0.7), segs=40, center=xy(-27.5, 2.5))
cylinder('terraceFountainWater', M['water'], 2.62 * S, 0.05 * S, (-27.5 * S, 2.5 * S, Z(ZT + 0.45)), segs=40)
lathe('terraceFountainBowl', M['trim'], [(a * S, b * S) for a, b in ((0.5, 0.0), (0.35, 0.4), (0.3, 1.6), (1.2, 1.9), (1.3, 2.1), (0.3, 2.2), (0.2, 2.8), (0.45, 3.0), (0.0, 3.2))],
      (-27.5 * S, 2.5 * S, Z(ZT)), segs=24, smooth=True)

# ------------------------------------------------------------------ the prayer hall: the loggia, the walls and windows, the kiosks
HX0, HX1, HY0, HY1 = -17.0, 17.0, -1.0, 21.0          # the loggia's outer line
CX0, CX1, CY0, CY1 = -14.0, 14.0, 2.0, 18.0           # the hall's walls
HCX, HCY = 0.0, 10.0
ZS, ZL, ZC = 5.8, 8.6, 15.8                           # the loggia's arches spring, its roof, the hall's cornice


def ring_points(x0, x1, y0, y1, nx, ny):
    pts = [(x0 + (x1 - x0) * i / nx, y0) for i in range(nx)] + [(x1, y0 + (y1 - y0) * j / ny) for j in range(ny)]
    pts += [(x1 - (x1 - x0) * i / nx, y1) for i in range(nx)] + [(x0, y1 - (y1 - y0) * j / ny) for j in range(ny)]
    return pts


def arcade(name, x0, x1, y0, y1, nx, ny, zc, z0, z1, a, thick, col_r):
    """Columns from zc at the bays' ends under a band of round arches springing at z0, round a rectangle."""
    pts = ring_points(x0, x1, y0, y1, nx, ny)
    arcade_path(name, M['trim'], [xy(x, y) for x, y in pts + [pts[0]]], thick * S, Z(z0), (z1 - z0) * S, a * S,
                inward=True, closed_center=xy((x0 + x1) / 2, (y0 + y1) / 2))
    inner = ring_points(x0 + thick / 2, x1 - thick / 2, y0 + thick / 2, y1 - thick / 2, nx, ny)
    for k, (x, y) in enumerate(inner):
        column(f'{name}Col{k}', M['trim'], *xy(x, y), Z(zc), (z0 - zc) * S, col_r * S, segs=12)


arcade('loggia', HX0, HX1, HY0, HY1, 11, 7, ZT, ZS, ZL, 1.25, 0.6, 0.3)
block('loggiaRoof', M['trim'], HX0 - 0.4, HX1 + 0.4, HY0 - 0.4, HY1 + 0.4, ZL, ZL + 0.55)
for a, b in (((HX0 - 0.15, HY0 - 0.15), (HX1 + 0.15, HY0 - 0.15)), ((HX0 - 0.15, HY0 - 0.15), (HX0 - 0.15, HY1 + 0.15)),
             ((HX1 + 0.15, HY0 - 0.15), (HX1 + 0.15, HY1 + 0.15)), ((HX0 - 0.15, HY1 + 0.15), (HX1 + 0.15, HY1 + 0.15))):
    balustrade(a, b, ZL + 0.55, h=0.9)
block('hall', M['marble'], CX0, CX1, CY0, CY1, ZT, ZC)
FH = Face(0.0, CY0, 0, -1)                            # the hall's front, u = x
FL = Face(CX0, HCY, -1, 0)                            # its west end, u = 10 - y
for u in (-6.0, 0.0, 6.0):
    spec(DOOR, FH, u, ZT, 2.2, 4.2, 'round')
for u in (-12.0, -9.0, -3.0, 3.0, 9.0, 12.0):
    spec(WIN, FH, u, ZT + 1.2, 1.3, 2.8, 'round')
spec(DOOR, FL, 0.0, ZT, 2.2, 4.2, 'round')
for u in (-6.0, -3.0, 3.0, 6.0):
    spec(WIN, FL, u, ZT + 1.2, 1.3, 2.8, 'round')
ZU = ZL + 0.55                                        # the upper walls start over the loggia's roof
for u in (-12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0):
    spec(WIN, FH, u, ZU + 0.9, 1.6, 4.4, 'round')
for u in (-13.7, -10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 13.7):
    fbox(TRIM, FH, u - 0.3, u + 0.3, ZU, ZC, 0.0, 0.2)
for u in (-6.0, -2.0, 2.0, 6.0):
    spec(WIN, FL, u, ZU + 0.9, 1.6, 4.4, 'round')
for u in (-7.7, -4.0, 0.0, 4.0, 7.7):
    fbox(TRIM, FL, u - 0.3, u + 0.3, ZU, ZC, 0.0, 0.2)
for F, u0, u1 in ((FH, -14.0, 14.0), (FL, -8.0, 8.0)):
    fbox(TRIM, F, u0, u1, ZU + 5.95, ZU + 6.25, 0.0, 0.12)                       # a string course over the windows
block('hallCornice', M['trim'], CX0 - 0.5, CX1 + 0.5, CY0 - 0.5, CY1 + 0.5, ZC, ZC + 0.5)
for a, b in (((CX0 - 0.25, CY0 - 0.25), (CX1 + 0.25, CY0 - 0.25)), ((CX0 - 0.25, CY0 - 0.25), (CX0 - 0.25, CY1 + 0.25)),
             ((CX1 + 0.25, CY0 - 0.25), (CX1 + 0.25, CY1 + 0.25)), ((CX0 - 0.25, CY1 + 0.25), (CX1 + 0.25, CY1 + 0.25))):
    balustrade(a, b, ZC + 0.5, h=0.9)
for x in (CX0, CX1):
    for y in (CY0, CY1):
        kiosk(f'kiosk{x}{y}', x, y, ZC + 0.5, 1.5, 5.2)

# ------------------------------------------------------------------ the clerestory, the drum, the golden dome
QX, QY, ZQ0, ZQ1 = 6.5, 6.5, ZC + 0.5, 22.8          # the clerestory's half widths, foot and cornice
block('clerestory', M['marble'], HCX - QX, HCX + QX, HCY - QY, HCY + QY, ZQ0, ZQ1)
for x in (HCX - QX, HCX + QX):
    for y in (HCY - QY, HCY + QY):
        cube(TRIM, x, y, (ZQ0 + ZQ1 + 0.6) / 2, 1.2, 1.2, ZQ1 + 0.6 - ZQ0)
        cylinder(f'pinnacle{x}{y}', M['trim'], 0.38 * S, 2.0 * S, (x * S, y * S, Z(ZQ1 + 0.6)), segs=12)
        onion(f'pinnacleDome{x}{y}', x, y, ZQ1 + 2.6, 0.5, 1.3)
for F in (Face(HCX, HCY - QY, 0, -1), Face(HCX - QX, HCY, -1, 0)):
    for u in (-3.6, 0.0, 3.6):
        spec(WIN, F, u, ZQ0 + 1.3, 1.5, 3.8, 'round')
    fbox(TRIM, F, -QX, QX, ZQ0 + 5.4, ZQ0 + 5.7, 0.0, 0.12)
block('clerestoryCornice', M['trim'], HCX - QX - 0.5, HCX + QX + 0.5, HCY - QY - 0.5, HCY + QY + 0.5, ZQ1, ZQ1 + 0.5)
qx0, qx1, qy0, qy1 = HCX - QX - 0.2, HCX + QX + 0.2, HCY - QY - 0.2, HCY + QY + 0.2
for a, b in (((qx0, qy0), (qx1, qy0)), ((qx0, qy0), (qx0, qy1)), ((qx1, qy0), (qx1, qy1)), ((qx0, qy1), (qx1, qy1))):
    balustrade(a, b, ZQ1 + 0.5, h=0.7, step=0.45)
DR, ZD0, ZD1 = 5.3, ZQ1 + 0.5, 26.8                    # the drum
cylinder('drum', M['trim'], DR * S, (ZD1 - ZD0) * S, (HCX * S, HCY * S, Z(ZD0)), segs=16)
ap = DR * math.cos(math.pi / 16)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    F = Face(HCX + ap * math.cos(a), HCY + ap * math.sin(a), math.cos(a), math.sin(a))
    spec(WIN, F, 0.0, ZD0 + 0.8, 0.7, 1.9, 'round')
cylinder('drumCornice', M['trim'], 5.8 * S, 0.5 * S, (HCX * S, HCY * S, Z(ZD1)), segs=16)
onion('dome', HCX, HCY, ZD1 + 0.5, 6.4, 12.5, finial=False)
ZTOP = ZD1 + 0.5 + 12.5
lathe('domeFinial', M['gold'], [(a * S, b * S) for a, b in ((0.45, 0.0), (0.3, 0.5), (0.55, 0.9), (0.2, 1.4), (0.5, 1.9), (0.0, 2.6))],
      (HCX * S, HCY * S, Z(ZTOP - 0.2)), segs=16, smooth=True)
crescent(HCX, HCY, ZTOP + 3.3, 0.9)

# ------------------------------------------------------------------ the minaret on the terrace, joined to the loggia
MX, MY = -27.5, 14.0
block('minaretBase', M['marble'], MX - 3.3, MX + 3.3, MY - 3.3, MY + 3.3, ZT, 9.3)
cube(TRIM, MX, MY, 9.25, 7.2, 7.2, 0.5)
MFRONT, MWEST = Face(MX, MY - 3.3, 0, -1), Face(MX - 3.3, MY, -1, 0)
spec(DOOR, MFRONT, 0.0, ZT, 1.8, 3.4, 'round')
spec(WIN, MWEST, 0.0, 4.2, 0.9, 2.0, 'round')
for F in (MFRONT, MWEST):
    for u in (-2.1, 2.1):
        spec(WIN, F, u, 4.2, 0.7, 1.8, 'round')
block('minaretLink', M['marble'], MX + 3.3, HX0, 12.0, 16.0, ZT, 7.2)
block('minaretLinkRoof', M['trim'], MX + 3.3, HX0, 11.7, 16.3, 7.2, 7.6)
spec(OPEN, Face(-20.6, 12.0, 0, -1), 0.0, ZT, 2.4, 4.6, 'round', 0.05)
block('minaretShaft', M['marble'], MX - 2.6, MX + 2.6, MY - 2.6, MY + 2.6, 9.5, 36.6)
for x in (MX - 2.6, MX + 2.6):
    for y in (MY - 2.6, MY + 2.6):
        cube(TRIM, x, y, 23.05, 0.7, 0.7, 27.1)
for z in (16.4, 23.3, 30.2):
    cube(TRIM, MX, MY, z, 6.0, 6.0, 0.45)
for F in (Face(MX, MY - 2.6, 0, -1), Face(MX - 2.6, MY, -1, 0)):
    for zc in (13.0, 19.85, 26.75, 33.4):
        spec(WIN, F, 0.0, zc - 1.2, 0.9, 2.4, 'round')
        fbox(TRIM, F, -0.8, 0.8, zc - 1.45, zc - 1.25, 0.0, 0.14)
cylinder('minaretCorbel', M['trim'], 2.6 * math.sqrt(2) * S, 1.4 * S, (0, 0, 0), segs=4, r2=3.8 * math.sqrt(2) * S,
         matrix=Matrix.Translation(P(MX, MY, 36.6)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
block('minaretBalcony', M['trim'], MX - 3.9, MX + 3.9, MY - 3.9, MY + 3.9, 38.0, 38.5)
for a, b in (((MX - 3.7, MY - 3.7), (MX + 3.7, MY - 3.7)), ((MX - 3.7, MY - 3.7), (MX - 3.7, MY + 3.7)),
             ((MX + 3.7, MY - 3.7), (MX + 3.7, MY + 3.7)), ((MX - 3.7, MY + 3.7), (MX + 3.7, MY + 3.7))):
    balustrade(a, b, 38.5, h=0.9, step=0.42)
block('minaretTop', M['marble'], MX - 2.1, MX + 2.1, MY - 2.1, MY + 2.1, 38.5, 44.2)
for x in (MX - 2.1, MX + 2.1):
    for y in (MY - 2.1, MY + 2.1):
        cube(TRIM, x, y, 41.35, 0.55, 0.55, 5.7)
for F in (Face(MX, MY - 2.1, 0, -1), Face(MX - 2.1, MY, -1, 0)):
    for u in (-0.9, 0.9):
        spec(OPEN, F, u, 39.6, 0.9, 3.0, 'round', 0.05)
cube(TRIM, MX, MY, 44.45, 5.2, 5.2, 0.5)
cylinder('lanternBase', M['trim'], 1.9 * S, 0.5 * S, (MX * S, MY * S, Z(44.7)), segs=16)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    cylinder(f'lanternCol{k}', M['trim'], 0.15 * S, 2.6 * S, ((MX + 1.5 * math.cos(a)) * S, (MY + 1.5 * math.sin(a)) * S, Z(45.2)), segs=8)
lathe('lanternEave', M['trim'], [(2.05 * S, 0), (2.05 * S, 0.25 * S), (1.7 * S, 0.45 * S)], (MX * S, MY * S, Z(47.8)), segs=24)
onion('minaretDome', MX, MY, 48.25, 1.85, 4.6)
crescent(MX, MY, 54.85, 0.55)

# ------------------------------------------------------------------ the royal barge in the lagoon and the gangway out to it
BX0, BX1, BY, BW = -9.0, 21.0, -27.0, 3.8


def hull_at(t):
    """The hull's half width, sheer and keel at t along it (0 the bow, 1 the stern)."""
    c = abs(2 * t - 1)
    w = max(0.15, BW * (1 - c ** 2.5) ** 0.55)
    zs = 1.0 + 2.6 * c ** 3.5 + 1.2 * max(0.0, 1 - 2 * t) ** 4
    zk = -1.15 + 1.8 * c ** 3
    return w, zs, zk


rings, decks, rails = [], [], ([], [], [], [])
for i in range(41):
    t = i / 40
    x = BX0 + (BX1 - BX0) * t
    w, zs, zk = hull_at(t)
    side = []
    for j in range(7):
        ph = math.pi / 2 * j / 6
        side.append((w * math.cos(ph) ** (2 / 3), zs - (zs - zk) * math.sin(ph) ** (2 / 3)))
    ring = [P(x, BY - y, z) for y, z in side] + [P(x, BY + y, z) for y, z in reversed(side[:-1])]
    rings.append(ring)
    wi = max(0.05, w - 0.35)
    decks.append([P(x, BY - wi, zs + 0.02), P(x, BY + wi, zs + 0.02), P(x, BY + wi, zs - 0.25), P(x, BY - wi, zs - 0.25)])
    lo = side[2]
    rails[0].append(P(x, BY - w, zs + 0.05))
    rails[1].append(P(x, BY + w, zs + 0.05))
    rails[2].append(P(x, BY - lo[0] - 0.02, lo[1]))
    rails[3].append(P(x, BY + lo[0] + 0.02, lo[1]))
loft('bargeHull', M['hull'], rings, smooth=True)
loft('bargeDeck', M['planks'], decks, smooth=False)
for k, pts in enumerate(rails):
    tube(f'bargeGilding{k}', M['gold'], pts, (0.18 if k < 2 else 0.12) * S)
_, zb, _ = hull_at(0.0)
tube('bargeProw', M['gold'], [P(BX0 + 0.4, BY, zb - 0.4), P(BX0 - 0.6, BY, zb + 0.8), P(BX0 - 1.3, BY, zb + 2.0), P(BX0 - 1.2, BY, zb + 3.0),
                              P(BX0 - 0.5, BY, zb + 3.5), P(BX0 + 0.1, BY, zb + 3.1), P(BX0 - 0.1, BY, zb + 2.6)], 0.32 * S)
_, zt_, _ = hull_at(1.0)
tube('bargeStern', M['gold'], [P(BX1 - 0.4, BY, zt_ - 0.4), P(BX1 + 0.6, BY, zt_ + 0.6), P(BX1 + 1.1, BY, zt_ + 1.7), P(BX1 + 0.7, BY, zt_ + 2.3), P(BX1 + 0.2, BY, zt_ + 2.0)], 0.26 * S)
# the pavilion on the deck: a columned lower storey, a walled upper storey, a little top tier, three yellow roofs
PX0, PX1 = -1.5, 13.5
PCX = (PX0 + PX1) / 2
block('bargePlatform', M['trim'], PX0, PX1, BY - 3.2, BY + 3.2, 1.1, 1.7)
arcade_path('bargeArcade', M['trim'], [xy(x, y) for x, y in ring_points(-1.2, 13.2, BY - 3.0, BY + 3.0, 7, 3) + [(-1.2, BY - 3.0)]], 0.3 * S,
            Z(4.4), 1.2 * S, 0.85 * S, inward=True, closed_center=xy(PCX, BY))
for k, (x, y) in enumerate(ring_points(-1.05, 13.05, BY - 2.85, BY + 2.85, 7, 3)):
    column(f'bargeCol{k}', M['trim'], *xy(x, y), Z(1.7), 2.7 * S, 0.17 * S, segs=10)
hip_roof('bargeRoof1', M['royal'], *xy(PCX, BY), Z(5.6), 15.4 * S, 7.2 * S, 1.6 * S, over=0.6 * S)
block('bargeUpper', M['hull'], 1.5, 10.5, BY - 2.0, BY + 2.0, 5.6, 8.6)
for u in (-3.0, -1.0, 1.0, 3.0):
    spec(WIN, Face(PCX, BY - 2.0, 0, -1), u, 6.8, 0.8, 1.4, 'round', 0.05)
for u in (-0.8, 0.8):
    spec(WIN, Face(1.5, BY, -1, 0), u, 6.8, 0.8, 1.4, 'round', 0.05)
hip_roof('bargeRoof2', M['royal'], *xy(PCX, BY), Z(8.6), 9.0 * S, 4.0 * S, 1.6 * S, over=0.5 * S)
block('bargeTier', M['hull'], PCX - 1.2, PCX + 1.2, BY - 1.2, BY + 1.2, 9.4, 11.0)
hip_roof('bargeRoof3', M['royal'], *xy(PCX, BY), Z(11.0), 2.4 * S, 2.4 * S, 2.2 * S, over=0.4 * S)
lathe('bargeSpire', M['gold'], [(a * S, b * S) for a, b in ((0.35, 0.0), (0.12, 0.5), (0.3, 0.9), (0.08, 1.4), (0.0, 2.6))], (PCX * S, BY * S, Z(13.1)), segs=12, smooth=True)
for z0, hw, hd in ((5.6, 8.3, 4.2), (8.6, 5.0, 2.5)):
    for sx in (-1, 1):
        for sy in (-1, 1):
            tilt = Vector((-sy * hd, sx * hw, 0)).normalized()          # turning about it leans the horn outwards
            cylinder(f'bargeHorn{z0}{sx}{sy}', M['gold'], 0.16 * S, 1.1 * S, (0, 0, 0), segs=8, r2=0.0,
                     matrix=Matrix.Translation(P(PCX + sx * hw, BY + sy * hd, z0 - 0.1)) @ Matrix.Rotation(0.7, 4, tilt))
# the gangway from the terrace
block('gangway', M['trim'], GW0, GW1, BY + BW - 0.4, TY0, 0.95, ZT)
for y in (-14.5, -19.0):
    block(f'gangwayPier{y}', M['marble'], GW0 + 0.2, GW1 - 0.2, y - 0.35, y + 0.35, ZBED, 0.95)
for x in (GW0 + 0.15, GW1 - 0.15):
    balustrade((x, BY + BW), (x, TY0), ZT, h=0.9)
    lamp(x, TY0 - 0.6, ZT)

# ------------------------------------------------------------------ Kampong Ayer: the boardwalk, the houses on stilts, the walkway across
TIMB, DECK, FRAMES, PANES, DOORS = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WALLB = [bmesh.new() for _ in PAINTS]
TINB = [bmesh.new() for _ in TINS]
ZF = 1.18                                             # the houses' floors


def strip(bm, pts, width, tops, bottoms):
    """A band along a line of (x, y) points, `width` across, each point with its own top and bottom."""
    rows, n = [], len(pts)
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, ty)
        nx, ny = -ty / ln * width / 2, tx / ln * width / 2
        rows.append([bm.verts.new(P(x + nx, y + ny, tops[i])), bm.verts.new(P(x - nx, y - ny, tops[i])),
                     bm.verts.new(P(x - nx, y - ny, bottoms[i])), bm.verts.new(P(x + nx, y + ny, bottoms[i]))])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])


def arc_pts(r, a0, a1, step):
    n = max(1, int(abs(a1 - a0) / step))
    return [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


# the boardwalk round the river, its end a ramp down onto the bank
SPINE_A0, SPINE_A1 = 34.0, 210.0
ramp = arc_pts(RC, 26.0, SPINE_A0, 1.0)
RAMP = bmesh.new()
strip(RAMP, ramp, 2.0, [0.05 + (1.2 - 0.05) * k / (len(ramp) - 1) for k in range(len(ramp))], [ZBED] * len(ramp))
finish('boardwalkRamp', RAMP, M['path'], smooth_sides=False)
spine = arc_pts(RC, SPINE_A0, SPINE_A1, 1.0)
strip(DECK, spine, 2.0, [1.2] * len(spine), [0.95] * len(spine))
a = SPINE_A0 + 2.0
while a < SPINE_A1:
    for r in (RC - 0.85, RC + 0.85):
        x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        cube(TIMB, x, y, (ZBED + 0.95) / 2, 0.22, 0.22, 0.95 - ZBED)
    a += 3.8


def lcube(bm, m, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Translation((x * S, y * S, z * S)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def lprism(bm, m, section, x0, x1):
    """A section in the house's own (y, z), run along its x from x0 to x1."""
    add_prism(bm, [bm.verts.new(m @ Vector((x1 * S, yy * S, zz * S))) for yy, zz in section],
              [bm.verts.new(m @ Vector((x0 * S, yy * S, zz * S))) for yy, zz in section])


VERANDAS = []


def house(rr, ang, w, d, outward):
    """A painted wooden house on stilts, its veranda reaching the boardwalk (its front, local +y, outward
    from the river's middle for the inner row, inward for the outer)."""
    a = math.radians(ang)
    nx, ny = (math.cos(a), math.sin(a)) if outward else (-math.cos(a), -math.sin(a))
    cx, cy = rr * math.cos(a), rr * math.sin(a)
    m = Matrix.Translation(P(cx, cy, 0.0)) @ Matrix.Rotation(math.atan2(ny, nx) - math.pi / 2, 4, 'Z')
    vd = (RC - 0.85) - (rr + d / 2) if outward else (rr - d / 2) - (RC + 0.85)
    paint, tin = rng.randrange(len(PAINTS)), rng.randrange(len(TINS))
    lcube(DECK, m, 0.0, (vd - 0.25) / 2, ZF - 0.12, w + 0.5, d + vd + 0.25, 0.24)
    for px in (-w / 2 + 0.2, 0.0, w / 2 - 0.2):
        for py in (-d / 2, d / 2, d / 2 + vd - 0.15):
            lcube(TIMB, m, px, py, (ZBED + ZF - 0.24) / 2, 0.22, 0.22, ZF - 0.24 - ZBED)
    hw = rng.uniform(2.7, 3.2)
    z1 = ZF - 0.05 + hw
    lcube(WALLB[paint], m, 0.0, 0.0, ZF - 0.05 + hw / 2, w, d, hw)
    rise = rng.uniform(1.3, 1.7)
    lprism(WALLB[paint], m, [(-d / 2, z1 - 0.01), (d / 2, z1 - 0.01), (0.0, z1 + rise)], -w / 2, w / 2)
    k, over = rise / (d / 2), 0.55
    for s in (-1, 1):
        ue, ze = s * (d / 2 + over), z1 - over * k + 0.03
        lprism(TINB[tin], m, [(ue, ze), (0.0, z1 + rise + 0.03), (0.0, z1 + rise + 0.19), (ue, ze + 0.16)], -w / 2 - 0.35, w / 2 + 0.35)
    lcube(DOORS, m, -w * 0.22, d / 2 + 0.03, ZF + 1.0, 0.85, 0.08, 2.0)
    for x, y, along in ((w * 0.22, d / 2, True), (-w / 4, -d / 2, True), (w / 4, -d / 2, True), (-w / 2, 0.0, False), (w / 2, 0.0, False)):
        if along:
            lcube(FRAMES, m, x, y, ZF + 1.55, 1.05, 0.06, 1.0)
            lcube(PANES, m, x, y, ZF + 1.55, 0.8, 0.1, 0.75)
        else:
            lcube(FRAMES, m, x, y, ZF + 1.55, 0.06, 1.05, 1.0)
            lcube(PANES, m, x, y, ZF + 1.55, 0.1, 0.8, 0.75)
    VERANDAS.append(m @ Vector((w * 0.3 * S, (d / 2 + vd / 2) * S, 0.0)))


for ang in range(56, 129, 8):                         # the inner row, behind the hall's garden
    house(40.9 + rng.uniform(-0.3, 0.3), ang + rng.uniform(-0.8, 0.8), rng.uniform(4.3, 4.8), rng.uniform(3.8, 4.3), True)
for ang in range(54, 207, 8):                         # the outer row, all the way round
    house(49.1 + rng.uniform(-0.3, 0.3), ang + rng.uniform(-0.8, 0.8), rng.uniform(5.2, 6.0), rng.uniform(3.8, 4.3), False)

# the walkway across the water from the terrace to the boardwalk
xw = -math.sqrt((RC - 0.85) ** 2 - ((WW0 + WW1) / 2) ** 2) - 0.15
block('walkway', M['trim'], xw, TX0, WW0, WW1, 0.95, ZT)
block('walkwayPier', M['marble'], -41.1, -40.5, WW0 + 0.2, WW1 - 0.2, ZBED, 0.95)
for y, out in ((WW0 + 0.12, -0.5), (WW1 - 0.12, 0.5)):
    balustrade((xw + 0.3, y), (TX0, y), ZT, h=0.9)
    lamp(TX0 + 0.6, y + out, ZT)

finish('stilts', TIMB, M['timber'], smooth_sides=False)
finish('decks', DECK, M['planks'], smooth_sides=False)
finish('houseFrames', FRAMES, M['white'], smooth_sides=False)
finish('housePanes', PANES, M['window'], smooth_sides=False)
finish('houseDoors', DOORS, M['door'], smooth_sides=False)
for k, bmw in enumerate(WALLB):
    finish(f'houseWalls{k}', bmw, M[f'paint{k}'], smooth_sides=False)
for k, bmt in enumerate(TINB):
    finish(f'houseRoofs{k}', bmt, M[f'tin{k}'], smooth_sides=False)


# ------------------------------------------------------------------ water taxis
def taxi(name, x, y, rot, colour):
    m = Matrix.Translation(P(x, y, ZW)) @ Matrix.Rotation(rot, 4, 'Z')
    rings_ = []
    for i in range(13):
        t = i / 12
        lx = -3.6 + 7.2 * t
        w = max(0.06, 0.75 * math.sin(math.pi * (0.04 + 0.92 * t)) ** 0.6 * (1.0 - 0.35 * max(0.0, 2 * t - 1) ** 2))
        zs = 0.55 + 0.35 * max(0.0, 2 * t - 1) ** 2
        zk = -0.3 + 0.35 * max(0.0, 2 * t - 1) ** 2
        rings_.append([m @ Vector((lx * S, ly * S, lz * S)) for ly, lz in ((-w, zs), (-w * 0.85, zk + 0.15), (0.0, zk), (w * 0.85, zk + 0.15), (w, zs))])
    loft(name + 'Hull', M[colour], rings_, smooth=True)
    bm_ = bmesh.new()
    for px in (-1.6, 0.9):
        for py in (-0.55, 0.55):
            lcube(bm_, m, px, py, 1.2, 0.08, 0.08, 1.3)
    lcube(bm_, m, -0.35, 0.0, 1.9, 3.2, 1.5, 0.1)
    finish(name + 'Canopy', bm_, M['white'], smooth_sides=False)


taxi('taxi0', -23.4, -38.5, math.radians(92.0), 'taxi0')
taxi('taxi1', -39.3, -14.6, math.radians(290.0), 'taxi1')
taxi('taxi2', 16.0, -36.0, -0.15, 'taxi2')


# ------------------------------------------------------------------ the gardens: a fountain, palms, a few trees
annulus('gardenFountain', M['marble'], FR * S, (FR - 0.4) * S, Z(0.0), Z(0.7), segs=48, center=xy(FX, FY))
cylinder('gardenFountainWater', M['water'], (FR - 0.38) * S, 0.05 * S, (FX * S, FY * S, Z(0.45)), segs=48)
lathe('gardenFountainBowl', M['trim'], [(a * S, b * S) for a, b in ((0.6, 0.0), (0.4, 0.4), (0.35, 1.7), (1.5, 2.0), (1.6, 2.2), (0.35, 2.3), (0.25, 3.0), (0.55, 3.2), (0.0, 3.5))],
      (FX * S, FY * S, Z(0.0)), segs=24, smooth=True)


def palm(name, x, y, h, lean):
    pts = [P(x, y, 0), P(x + lean * 0.3, y, h * 0.35), P(x + lean * 0.75, y + lean * 0.1, h * 0.7), P(x + lean, y + lean * 0.15, h)]
    tube(name + 'Trunk', M['palm'], pts, 0.26 * S)
    top = pts[-1]
    bm_ = bmesh.new()
    for kk in range(9):
        a = 2 * math.pi * kk / 9 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for q in range(5):
            t = q / 4
            r = 3.8 * t
            dz = 0.9 * t - 2.4 * t * t
            w = 0.65 * math.sin(math.pi * min(0.95, t * 0.85 + 0.12))
            c = Vector((top.x + ca * r * S, top.y + sa * r * S, top.z + dz * S))
            side = Vector((-sa * w * S, ca * w * S, 0))
            pair = (bm_.verts.new(c - side), bm_.verts.new(c + side))
            if prev:
                bm_.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    finish(name + 'Fronds', bm_, M['frond'], smooth_all=True)


PALMS = [(35.0, -1.8, 10.5, 0.6), (35.0, 13.8, 11.0, -0.5), (51.0, -1.0, 10.0, 0.5), (51.0, 13.0, 11.5, -0.6),
         (29.0, -30.0, 9.5, 0.7), (38.0, -22.0, 10.5, -0.5), (40.0, -34.0, 9.0, 0.6), (24.0, -44.0, 8.5, -0.4),
         (-6.0, -52.5, 8.0, 0.5), (-18.0, -52.5, 8.5, -0.5), (-12.0, 33.0, 10.0, 0.6), (10.0, 33.0, 10.5, -0.5), (24.0, 24.0, 10.0, 0.5)]
for k, (x, y, h, lean) in enumerate(PALMS):
    palm(f'palm{k}', x, y, h, lean)
JETTY = bmesh.new()                                   # the jetty off the promenade's landing, a water taxi moored at it
cube(JETTY, JX, -42.2, 0.0, 2.6, 6.6, 0.24)
for y in (-44.8, -43.6, -42.2, -39.8):
    for x in (JX - 1.1, JX + 1.1):
        cube(JETTY, x, y, (ZBED - 0.12) / 2, 0.22, 0.22, -0.12 - ZBED)
for y in (-39.2, -41.4):
    cube(JETTY, JX + 1.2, y, 0.45, 0.24, 0.24, 0.9)
finish('jetty', JETTY, M['planks'], smooth_sides=False)
for x in (-12.0, 0.0, 12.0, 24.0):                    # the promenade's lamps and benches, facing the lagoon
    lamp(x, PROM + 1.7, 0.0)
for k, x in enumerate((-18.0, 6.0, 18.0)):
    m = Matrix.Translation(P(x, PROM + 1.2, 0.0))
    for dx in (-0.8, 0.8):
        box_m(f'benchLeg{k}{dx}', M['iron'], m @ Matrix.Translation((dx * S, 0, 0.22 * S)), (0.08 * S, 0.5 * S, 0.44 * S))
    box_m(f'benchSeat{k}', M['door'], m @ Matrix.Translation((0, 0, 0.47 * S)), (2.0 * S, 0.55 * S, 0.07 * S))
    box_m(f'benchBack{k}', M['door'], m @ Matrix.Translation((0, -0.26 * S, 0.8 * S)), (2.0 * S, 0.06 * S, 0.45 * S))
for k, (x, y, h, r) in enumerate(((47.0, -16.0, 8.5, 3.0), (45.0, 22.0, 8.0, 2.8), (54.0, 4.0, 7.5, 2.6))):
    tree(f'tree{k}', *xy(x, y), h * S, r * S, mat=('leaf', 'leafDark')[k % 2], z=Z(0.0))

# ------------------------------------------------------------------ people
SPOTS = [(-10.0, -6.0, ZT), (-4.0, -7.5, ZT), (10.0, -6.5, ZT), (20.0, -4.0, ZT), (23.0, 5.0, ZT), (-27.5, -6.0, ZT), (-22.0, -3.2, ZT),
         (-24.0, 6.5, ZT), (6.0, -15.5, ZT), (6.6, -20.0, ZT), (-40.5, -2.0, ZT), (36.0, 6.0, 0.0), (40.0, 3.5, 0.0), (33.0, -20.0, 0.0),
         (33.5, -35.0, 0.0), (48.0, 8.5, 0.0), (0.0, 31.0, 0.0), (-14.0, 29.5, 0.0), (-10.0, -47.0, 0.0), (14.0, -48.2, 0.0), (-24.0, -47.8, 0.0)]
for k, (x, y, z) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], scale=0.68, z=Z(z) + 0.0006)
for k, a in enumerate((150.0, 176.0, 196.0)):
    person(f'pv{k}', *xy(RC * math.cos(math.radians(a)), RC * math.sin(math.radians(a))), rng.random() * 6, ('white', 'red', 'blue')[k], scale=0.68, z=Z(1.2) + 0.0006)
for k, v in enumerate(VERANDAS[3::5]):
    person(f'ph{k}', v.x, v.y, rng.random() * 6, ('yellow', 'green', 'white', 'red', 'blue')[k % 5], scale=0.68, z=Z(ZF) + 0.0006)

finish('mouldings', TRIM, M['trim'], smooth_sides=False)
finish('balustrades', BAL, M['trim'], smooth_sides=False)
finish('gilding', GOLD, M['gold'], smooth_sides=False)
glazed('windows', WIN, M['trim'], glass=M['glass'], depth=0.08 * S, bars=False)
glazed('doors', DOOR, M['trim'], glass=M['door'], depth=0.1 * S, bars=False)
windows('openings', M['recess'], OPEN, depth=0.06 * S)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('omar-ali-saifuddien-mosque')
