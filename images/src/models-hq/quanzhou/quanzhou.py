# Quanzhou in the high-quality look (hq.py, parts.py, scenery.py): the Kaiyuan Temple, the heart of the
# Song-Yuan port city. Its twin granite pagodas, Zhenguo and Renshou, five-storeyed octagons: each storey a
# body with arched doors and carved niches on alternate faces, posts at its corners, a balcony with its
# balustrade, a bracket band and stone eaves sweeping up at the eight corners; an octagonal roof and a bronze
# spire on top; on a moulded pedestal with its own balustrade and stairs. Between and behind them the
# Mahavira Hall on its platform and moon terrace: red-brick walls, a porch of dark posts, a double roof of grey
# tiles with sweeping corners and a swallowtail ridge. The gate hall in the front wall, white walls round the
# paved court, banyans in clumps outside. The pagodas brought closer together than they stand so all fits.
# Run: blender -b --factory-startup -P quanzhou.py -- quanzhou-1024.png 1024 quanzhou.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.019
PQ = Plan(S)
TH = math.radians(-15.0)
CT, ST = math.cos(TH), math.sin(TH)

# the court in its own metres: walls round x +-54, y -40..40; the gate hall in the front wall
CX, CY0, CY1 = 54.0, -40.0, 40.0
PAGODAS = [(-38.0, -8.0), (38.0, -8.0)]
HALL = (0.0, 17.0)
GATE = (0.0, -40.0)
BEDS = [(-31.0, -30.0, 6.5), (31.0, -30.0, 6.5)]               # the court's two old trees, in their beds


def to_tile(u, v):
    return ((u * CT - v * ST) * S, (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = x / S, y / S
    return (u * CT + v * ST, -u * ST + v * CT)


def in_court(u, v, m=0.0):
    return -CX - m < u < CX + m and CY0 - m < v < CY1 + m


def on_walk(u, v, m=0.0):
    return abs(u) < 5.0 + m and v < CY0 + 2.0


class Site:
    """The court's granite paving and the walk to the gate."""
    order = 0

    def __init__(self, land):
        self.pave = land.mat(ashlar('qzPaving', '#bdb8ad', '#a7a296', '#c5c0b5', 1.6, 0.8, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if any(math.hypot(u - bu, v - bv) < br for bu, bv, br in BEDS):
            return 1
        if in_court(u, v, 0.6) or on_walk(u, v):
            return self.pave
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.5
        if any(math.hypot(u - bu, v - bv) < br - 2.0 for bu, bv, br in BEDS):
            return True
        return not (in_court(u, v, m) or on_walk(u, v, m))

    def dress(self):
        pass


land = Land(grass=('#729443', '#8cab56'), earth='#8a7556')
land.add(Site(land))
land.build(rings=320, segs=1000)
ZC = land.z(0.0, 0.0)

# ------------------------------------------------------------------ materials
GRANITE = cavity(material('qzGranite', '#b3a993', 0.88, vary='#a0967f', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)
EAVE = cavity(material('qzEave', '#9c937f', 0.88, vary='#8d846f', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)
RELIEF = cavity(material('qzRelief', '#8b8270', 0.9, vary='#7c7462', vary_scale=1.0 / (0.6 * S), bump=0.5, bump_scale=1.0 / (0.08 * S)), 0.02, 0.45)
SHADE = material('qzShade', '#2c2724', 0.95)
BRONZE = material('qzBronze', '#5e574a', 0.45, vary='#4e483d', vary_scale=1.0 / (0.8 * S), metallic=0.5)
TILE = material('qzTile', '#62635f', 0.6, vary='#565754', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.25 * S))
BRICK = ashlar('qzBrick', '#a35e43', '#8e5a47', '#ad6a4c', 0.24, 0.06, S)
WOOD = material('qzWood', '#5b3a2a', 0.8)
PLASTER = material('qzPlaster', '#e6dfd1', 0.9, vary='#dbd3c4', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.3 * S))
MATS = {'stone': GRANITE, 'eave': EAVE, 'relief': RELIEF, 'shade': SHADE, 'dark': SHADE, 'bronze': BRONZE, 'tile': TILE,
        'brick': BRICK, 'wood': WOOD, 'plaster': PLASTER, 'lattice': WOOD}
ROT8 = Matrix.Rotation(math.radians(22.5), 4, 'Z')
C8 = [(math.cos(math.radians(22.5 + 45 * k)), math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
AP = math.cos(math.radians(22.5))


def oct_roof(name, mat, R0, R1, z0, z1, lift, thick=0.5, n=8, m=8):
    """An octagonal roof or eave round the origin, R0 metres to its corners at the eave (z0) rising to R1
    at z1, its slopes concave and its eight corners reaching out and sweeping up."""
    bm = bmesh.new()
    rings = []
    for j in range(m + 1):
        t = j / m
        R = R0 + (R1 - R0) * t
        zt = z0 + (z1 - z0) * t ** 1.7
        ring = []
        for s in range(8):
            (ax, ay), (bx, by) = C8[s], C8[(s + 1) % 8]
            for i in range(n):
                f = i / n
                g = max(0.0, 1.0 - min(f, 1.0 - f) / 0.32)
                up = lift * (1.0 - t) ** 2 * g * g
                Rc = R * (1.0 + 0.07 * (1.0 - t) * g * g)
                ring.append(bm.verts.new(PQ.p(Rc * (ax + (bx - ax) * f), Rc * (ay + (by - ay) * f), zt + up)))
        rings.append(ring)
    P = 8 * n
    slopes = []
    for j in range(m):
        for i in range(P):
            slopes.append(bm.faces.new((rings[j][i], rings[j][(i + 1) % P], rings[j + 1][(i + 1) % P], rings[j + 1][i])))
    bm.faces.new(rings[m])
    under = [bm.verts.new(v.co - Vector((0.0, 0.0, thick * S))) for v in rings[0]]
    for i in range(P):
        bm.faces.new((rings[0][(i + 1) % P], rings[0][i], under[i], under[(i + 1) % P]))
    bm.faces.new(list(reversed(under)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in slopes:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    bpy.context.collection.objects.link(bpy.data.objects.new(name, me))


def octo(name, mat, prof):
    """An octagonal solid round the origin from (circumradius, height) pairs in metres, flats square to the axes."""
    lathe(name, mat, [(r * S, z * S) for r, z in prof], PQ.p(0.0, 0.0, 0.0), segs=8, matrix=ROT8)


def balustrade(K, R, z, h=1.0):
    """A stone balustrade round an octagon of circumradius R: a rail on each side, a post at each corner."""
    L = 2 * R * math.sin(math.radians(22.5))
    for k in range(8):
        a = math.radians(45 * k)
        K.turned_box('stone', R * AP * math.cos(a), R * AP * math.sin(a), L - 0.5, 0.32, z, z + h, a + math.pi / 2)
        cx, cy = C8[k]
        K.turned_box('stone', R * cx, R * cy, 0.5, 0.5, z, z + h + 0.3, math.radians(22.5 + 45 * k))


def cn_roof(name, mat, cx, cy, z0, A, B, h, lift, n=12, m=9):
    """A hipped roof, A by B metres half-size at the eaves (A along x), its slopes concave and its eaves
    sweeping up at the four corners."""
    bm = bmesh.new()
    rings = []
    for j in range(m + 1):
        t = j / m
        a, b = A - 0.9 * B * t, B - 0.9 * B * t
        zt = z0 + h * t ** 1.7
        ring = []
        for side in range(4):
            for i in range(n):
                f = i / n
                if side == 0:
                    px, py, L = -a + 2 * a * f, -b, 2 * a
                elif side == 1:
                    px, py, L = a, -b + 2 * b * f, 2 * b
                elif side == 2:
                    px, py, L = a - 2 * a * f, b, 2 * a
                else:
                    px, py, L = -a, b - 2 * b * f, 2 * b
                g = max(0.0, 1.0 - min(f, 1.0 - f) * L / (0.5 * B))
                up = lift * (1.0 - t) ** 2 * g * g
                ring.append(bm.verts.new(PQ.p(cx + px, cy + py, zt + up)))
        rings.append(ring)
    Pn = 4 * n
    slopes = []
    for j in range(m):
        for i in range(Pn):
            slopes.append(bm.faces.new((rings[j][i], rings[j][(i + 1) % Pn], rings[j + 1][(i + 1) % Pn], rings[j + 1][i])))
    bm.faces.new(rings[m])
    under = [bm.verts.new(v.co - Vector((0.0, 0.0, 0.45 * S))) for v in rings[0]]
    for i in range(Pn):
        bm.faces.new((rings[0][(i + 1) % Pn], rings[0][i], under[i], under[(i + 1) % Pn]))
    bm.faces.new(list(reversed(under)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in slopes:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    bpy.context.collection.objects.link(bpy.data.objects.new(name, me))
    return A - 0.9 * B, z0 + h


def swallowtail(name, mat, cx, cy, half, z, up, h=1.0, w=0.7, n=24):
    """The Minnan ridge: a beam along x whose two ends sweep up and out like a swallow's tail."""
    bm = bmesh.new()
    sec = []
    for i in range(n + 1):
        u = -half * 1.25 + 2.5 * half * i / n
        e = max(0.0, abs(u) / half - 0.55) / 0.7
        zz = z + up * e ** 2.2
        sec.append([bm.verts.new(PQ.p(cx + u, cy + dy, zz + dz)) for dy, dz in ((-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h))])
    for a, b in zip(sec, sec[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(list(reversed(sec[0])))
    bm.faces.new(sec[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    bpy.context.collection.objects.link(bpy.data.objects.new(name, me))


def group(build, u, v):
    """Builds a group round its own origin, then turns it with the court and sets it at (u, v) in the court."""
    before = set(bpy.data.objects)
    build()
    x, y = to_tile(u, v)
    mw = Matrix.Translation((x, y, ZC)) @ Matrix.Rotation(TH, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ the pagodas
def pagoda(tag, flip):
    def build():
        K = Kit(Plan(S))
        octo(f'qz{tag}Pedestal', GRANITE, [(11.0, -1.2), (11.0, 0.35), (10.5, 0.5), (10.1, 0.62), (10.1, 1.2), (10.5, 1.35),
                                           (10.8, 1.7), (0.0, 1.7)])
        balustrade(K, 10.5, 1.7, 0.9)
        for a in (0.0, 90.0, 180.0, 270.0):                       # the pedestal's four stairs
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            for k in range(3):
                d = 11.0 * AP + 0.9 * (k + 0.5)
                K.turned_box('stone', d * ca, d * sa, 3.4, 0.9, -1.0, 1.7 - 0.55 * (k + 1), math.radians(a) + math.pi / 2)
        z, R, H = 1.7, 6.0, 6.2
        for k in range(5):
            octo(f'qz{tag}Floor{k}', GRANITE, [(R + 1.9, z - 0.45), (R + 1.9, z + 0.1), (0.0, z + 0.1)])
            if k:
                balustrade(K, R + 1.7, z + 0.1, 0.85)
            octo(f'qz{tag}Body{k}', GRANITE, [(R, z - 0.3), (R, z + H), (0.0, z + H)])
            for c in range(8):
                cx, cy = C8[c]
                K.turned_box('stone', R * cx, R * cy, 0.75, 0.75, z + 0.1, z + H, math.radians(22.5 + 45 * c))
            for f in range(8):
                a = math.radians(45 * f)
                nx, ny = math.cos(a), math.sin(a)
                x, y = R * AP * nx, R * AP * ny
                if (f + k + flip) % 2 == 0:
                    K.opening('shade', x, y, z + 0.3, 1.9, 3.3, nx, ny, 'round', 0.5)
                else:
                    K.opening('relief', x, y, z + 0.6, 2.0, 3.6, nx, ny, 'round', 0.3)
            octo(f'qz{tag}Brackets{k}', EAVE, [(R + 0.2, z + H - 0.1), (R + 0.9, z + H + 0.9), (0.0, z + H + 0.9)])
            if k < 4:
                oct_roof(f'qz{tag}Eave{k}', EAVE, R + 3.4, R + 0.5, z + H + 0.6, z + H + 2.1, 1.1, 0.45)
                z, R, H = z + H + 1.9, R * 0.9, H * 0.93
            else:
                oct_roof(f'qz{tag}Roof', EAVE, R + 3.2, 0.9, z + H + 0.6, z + H + 4.6, 1.2, 0.45)
                zt = z + H + 4.4
        lathe(f'qz{tag}SpireBase', BRONZE, [(r * S, q * S) for r, q in ((1.3, 0.0), (1.3, 0.5), (0.9, 0.8), (1.5, 1.5), (1.6, 2.3), (1.1, 2.9), (0.45, 3.1))],
              PQ.p(0.0, 0.0, zt), segs=24, smooth=True)
        for i in range(7):                                        # the spire's rings, smaller upward
            r = 0.95 - 0.09 * i
            lathe(f'qz{tag}Ring{i}', BRONZE, [(0.32 * S, 0.0), (r * S, 0.12 * S), (r * S, 0.32 * S), (0.32 * S, 0.44 * S)],
                  PQ.p(0.0, 0.0, zt + 3.1 + 0.55 * i), segs=20, smooth=True)
        lathe(f'qz{tag}Mast', BRONZE, [(0.3 * S, 0.0), (0.22 * S, 4.6 * S)], PQ.p(0.0, 0.0, zt + 3.0), segs=12)
        lathe(f'qz{tag}Pearl', BRONZE, [(0.05 * S, 0.0), (0.45 * S, 0.3 * S), (0.5 * S, 0.7 * S), (0.3 * S, 1.1 * S), (0.05 * S, 1.6 * S)],
              PQ.p(0.0, 0.0, zt + 7.5), segs=16, smooth=True)
        K.build(MATS, f'qz{tag}')
    return build


# ------------------------------------------------------------------ the Mahavira Hall and the gate hall
def hall():
    K = Kit(Plan(S))
    K.box('stone', -22.0, -15.0, 22.0, 15.0, -2.0, 1.8)                    # the platform
    K.box('stone', -13.0, -25.0, 13.0, -15.0, -2.0, 1.3)                   # the moon terrace before it
    for x0, y0, x1, y1 in ((-13.0, -25.0, -2.5, -24.7), (2.5, -25.0, 13.0, -24.7), (-13.0, -25.0, -12.7, -15.0), (12.7, -25.0, 13.0, -15.0)):
        K.box('stone', x0, y0, x1, y1, 1.3, 2.2)
    for k in range(3):
        K.box('stone', -2.5, -25.0 - 0.8 * (k + 1), 2.5, -25.0 - 0.8 * k, -1.0, 1.3 - 0.43 * (k + 1))
    K.box('brick', -17.0, -9.5, 17.0, 10.5, 1.7, 9.2)
    for i in range(10):                                                    # the porch's posts
        x = -17.0 + 34.0 * i / 9
        K.box('wood', x - 0.45, -12.9, x + 0.45, -12.0, 1.8, 8.8)
    K.box('wood', -17.5, -13.2, 17.5, -9.3, 8.6, 9.2)                      # the porch's beam
    for i in range(7):
        K.opening('lattice', -14.6 + 29.2 * i / 6, -9.5, 1.8, 3.2, 5.6, 0.0, -1.0, 'rect', 0.3)
    cn_roof('qzHallLow', TILE, 0.0, 0.5, 8.9, 21.0, 15.2, 3.0, 1.5)
    K.box('brick', -12.5, -5.5, 12.5, 6.5, 9.0, 14.2)
    K.box('wood', -13.0, -6.0, 13.0, 7.0, 13.6, 14.4)
    ra, zr = cn_roof('qzHallHigh', TILE, 0.0, 0.5, 14.1, 17.5, 11.5, 7.0, 2.2)
    swallowtail('qzHallRidge', TILE, 0.0, 0.5, ra + 0.6, zr - 0.3, 2.6, 1.1, 0.8)
    K.box('dark', -1.0, -21.0, 1.0, -19.0, 1.3, 3.0)                       # the incense burner
    K.build(MATS, 'qzHall')


def gate():
    K = Kit(Plan(S))
    K.box('stone', -12.0, -5.0, 12.0, 5.0, -2.0, 1.0)
    K.box('brick', -10.0, -3.5, 10.0, 3.5, 0.9, 6.4)
    for x in (-5.5, 0.0, 5.5):
        K.opening('lattice', x, -3.5, 1.0, 3.2, 4.4, 0.0, -1.0, 'rect', 0.3)
        K.opening('lattice', x, 3.5, 1.0, 3.2, 4.4, 0.0, 1.0, 'rect', 0.3)
    ra, zr = cn_roof('qzGateRoof', TILE, 0.0, 0.0, 6.1, 12.8, 6.2, 4.6, 1.2)
    swallowtail('qzGateRidge', TILE, 0.0, 0.0, ra + 0.5, zr - 0.3, 1.8, 0.8, 0.6)
    K.build(MATS, 'qzGate')


def walls():
    """The court's white walls under grey tile coping, broken by the gate hall."""
    K = Kit(Plan(S))
    runs = [(-CX, CY0, -10.0, CY0), (10.0, CY0, CX, CY0), (-CX, CY1, CX, CY1), (-CX, CY0, -CX, CY1), (CX, CY0, CX, CY1)]
    for x0, y0, x1, y1 in runs:
        if y0 == y1:
            K.box('plaster', x0, y0 - 0.4, x1, y0 + 0.4, -1.5, 3.0)
            K.prism_x('tile', x0 - 0.3, x1 + 0.3, [(y0 - 0.8, 2.9), (y0 + 0.8, 2.9), (y0, 3.6)])
        else:
            K.box('plaster', x0 - 0.4, y0, x0 + 0.4, y1, -1.5, 3.0)
            K.prism_y('tile', y0 - 0.3, y1 + 0.3, [(x0 - 0.8, 2.9), (x0 + 0.8, 2.9), (x0, 3.6)])
    K.build(MATS, 'qzWalls')


for (u, v), flip in zip(PAGODAS, (0, 1)):
    group(pagoda('W' if u < 0 else 'E', flip), u, v)
group(hall, *HALL)
group(gate, *GATE)
group(walls, 0.0, 0.0)


# ------------------------------------------------------------------ banyans in clumps outside the walls, grass, visitors
def outside(x, y):
    u, v = to_local(x, y)
    if in_court(u, v, 3.0) or on_walk(u, v, 3.0):
        return -1.0
    return (mnoise.noise(Vector((x * 1.4, y * 1.4, 6.1))) + 0.25) * 7.0


def beds(x, y):
    u, v = to_local(x, y)
    return max((br - 2.0 - math.hypot(u - bu, v - bv)) / 2.0 for bu, bv, br in BEDS)


wood(land, beds, kind='broadleaf', size=0.06, density=2.4, cap=10, seed=7, colours=('#3f6b35', '#4a7a3c', '#36602e'), gaps=0.0, edge=0.0)
wood(land, outside, kind='broadleaf', size=0.07, density=2.4, cap=170, seed=11, colours=('#3f6b35', '#4a7a3c', '#36602e'), gaps=0.1, edge=0.0)
grass_drifts(land, None, size=0.028, density=1.6, cap=700, seed=4, colours=('#6f8f3e', '#8a9f4c', '#62823a'))

KP = Kit(PQ)
spots = []
for u, v in ((-6.0, -30.0), (-4.5, -31.0), (5.0, -20.0), (14.0, -26.0), (-22.0, -18.0), (24.0, -4.0), (-26.0, 6.0), (2.0, -46.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PQ.people_scale(1.5), seed=47001746)
KP.build({'dark': SHADE}, 'qzPeople')

render('quanzhou')
