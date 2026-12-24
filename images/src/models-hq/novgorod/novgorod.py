# St Sophia and the Novgorod Kremlin in the high-quality look (hq.py, parts.py), laid out in metres:
# the cathedral of 1045-1050 on the lawn inside the kremlin. Its lime-washed walls divided by flat
# lesenes into bays, each crowned by a round-arched zakomara with its moulded rim and the metal roof
# following the arches; the galleries round its west, south and north sides, two storeys of small
# arched windows under their own zakomaras; the core rising over them with its windows and five domes:
# tall drums with narrow windows, arcading and cornices, the gilded helmet dome in the middle with its
# cross and dove, four leaden helmet domes round it; the round stair tower south of the west door with
# its own drum and dome; the west portal in three orders with its bronze doors in relief panels, the
# south portal; the three apses on the east and the galleries' chapel apses with their conch roofs.
# Round it a paved apron, paths across the lawn with lamps, lime trees, people; behind it a stretch of the red
# brick kremlin wall on its grassy rampart, with arched niches inside, a wooden roof over its walk,
# a round tower with a conical roof and a square one with a pyramid roof and a watch turret.
# Run: blender -b --factory-startup -P novgorod.py -- novgorod-1024.png 1024 novgorod.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup(base=False)
rng = random.Random(1050)
PL = Plan(0.048, origin=(1.5, 1.5))
S = PL.S
GX0, GX1, GY = -17.5, 12.0, 18.0          # the galleries' outer faces: the west one, the east end, north and south
CX0, CY = -12.0, 13.0                     # the core's west face and half its width; its east face is GX1
ZG = 9.0                                  # where the galleries' zakomaras spring
ZC = 17.0                                 # where the core's zakomaras spring
TX, TY, TR = GX0, -10.29, 3.0             # the stair tower
A0, A1 = -45.0, 112.0                     # the kremlin wall's arc, degrees round the tile's middle
RW1 = PL.reach - 1.2                      # the wall's outer face
RW0 = RW1 - 3.2                           # its inner face
RM = (RW0 + RW1) / 2
ZW = 8.5                                  # its walk

M['soWall'] = cavity(masonry('soWall', '#f0ebe1', '#d8d0c0', scale=1 / (0.55 * S), rough=0.9, vary='#e4ddcf'), 0.05, 0.45)     # lime-wash over rubble: the stones show through
M['soTrim'] = cavity(material('soTrim', '#f8f5ee', 0.7, vary='#efebe2', vary_scale=10, bump=0.12, bump_scale=120), 0.02, 0.6)
M['soRecess'] = cavity(material('soRecess', '#cfc7b7', 0.85, vary='#c2b9a8', vary_scale=8, bump=0.3, bump_scale=60), 0.03, 0.5)
M['soGlass'] = material('soGlass', '#38424e', 0.3, vary='#45515e', vary_scale=4)
M['soDoor'] = material('soDoor', '#5b3e29', 0.7)
M['soBronze'] = material('soBronze', '#4d3a22', 0.45, vary='#5f4a2c', vary_scale=8, metallic=0.7)
M['soBronzeHi'] = material('soBronzeHi', '#8c6b3b', 0.38, metallic=0.75)
for ax in ('X', 'Y', 'Z'):
    M['soRoof' + ax] = cavity(banded(material('soRoof' + ax, '#86919a', 0.38, vary='#6f7b84', vary_scale=6, metallic=0.45, bump=0.15, bump_scale=40), ax,
                                     0.314 / (0.5 * S), strength=0.8), 0.03, 0.5)
M['soLead'] = banded(material('soLead', '#a3adb3', 0.28, vary='#8e989e', vary_scale=6, metallic=0.65), 'Z', 0.314 / (0.55 * S), strength=0.45)    # the domes' lead sheets in courses
M['soLeadRib'] = material('soLeadRib', '#b7c0c5', 0.25, metallic=0.7)
M['soRim'] = material('soRim', '#4c5357', 0.6, metallic=0.4)
M['soBrick'] = cavity(ashlar('soBrick', '#a44c34', '#b8917c', '#b55a3f', 0.6, 0.24, S), 0.03, 0.55)
M['soBrickShade'] = material('soBrickShade', '#3a2520', 0.9)
M['soWood'] = cavity(banded(material('soWood', '#7d6a50', 0.88, vary='#6a5843', vary_scale=30, bump=0.35, bump_scale=160), 'Z', 0.314 / (0.4 * S),
                            strength=0.65), 0.03, 0.55)    # aspen shingles in rows
M['soPost'] = material('soPost', '#5a4938', 0.85)
M['soLawn'] = material('soLawn', '#679c43', 0.9, vary='#7cad52', vary_scale=4, bump=0.4, bump_scale=200)
M['soPave'] = ashlar('soPave', '#c3b9a7', '#a39a89', '#b9af9c', 1.0, 1.0, S)
M['soPath'] = material('soPath', '#cdbfa1', 0.95, vary='#bfb091', vary_scale=60, bump=0.35, bump_scale=300)
M['soEarth'] = material('soEarth', '#8e7b5c', 0.95, vary='#7f6d50', vary_scale=40, bump=0.4, bump_scale=260)
M['soIron'] = material('soIron', '#2f3436', 0.5, metallic=0.6)
M['soLamp'] = material('soLamp', '#f4ecd2', 0.3)
M['soLime'] = material('soLime', '#5f8f3a', 0.8, vary='#77a24a', vary_scale=16, bump=0.5, bump_scale=200)


# ------------------------------------------------------------------ the ground: the lawn, the apron, the paths, the rampart
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def angle_of(X, Y):
    return math.degrees(math.atan2(Y - PL.oy, X - PL.ox))


def wall_weight(ang):
    """How far the rampart under the wall reaches round to an angle: all of it along the arc, fading past its towers."""
    return smooth((ang - A0 + 12.0) / 10.0) * smooth((A1 + 12.0 - ang) / 10.0)


def H(X, Y):
    """The lawn: level round the cathedral's apron, swelling gently away from it, up on to the rampart under the wall."""
    d = math.hypot(max(GX0 - 2.2 - X, 0.0, X - GX1 - 6.0), max(abs(Y) - GY - 2.2, 0.0))
    d = min(d, max(0.0, math.hypot(X - TX, Y - TY) - TR - 2.2))
    swell = 0.45 * (1.0 + math.sin(X / 7.0 + 0.4) * math.sin(Y / 8.0 + 1.1)) + 0.25 * math.sin(X / 3.1 - Y / 4.3)
    return smooth((d - 1.0) / 6.0) * swell + 1.8 * smooth((PL.r(X, Y) - RW0 + 6.0) / 5.0) * wall_weight(angle_of(X, Y))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if PL.r(X, Y) > RW0 - 1.0 and wall_weight(angle_of(X, Y)) > 0.3:
        return 3
    if (GX0 - 2.2 < X < GX1 + 6.0 and abs(Y) < GY + 2.2) or math.hypot(X - TX, Y - TY) < TR + 2.2:
        return 1
    if (X < GX0 and abs(Y) < 1.7) or (Y < -GY and abs(X + 0.29) < 1.5):
        return 2
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['soLawn'], M['soPave'], M['soPath'], M['soEarth']], pick, rings=300, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ shared pieces
def circle(x, y, r, n=10):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def ring(name, mat, prof, z0, cx, cy, segs=48, smooth_=False):
    return lathe(name, mat, [(r * S, z * S) for r, z in prof], PL.p(cx, cy, z0), segs=segs, smooth=smooth_)


def facade(nx, ny, c):
    """A wall's face `c` metres out along its normal: from (u, d) to a plan point, u the plan coordinate
    along the face (x on a north or south face, y on a west or east one), d out from it."""
    def at(u, d=0.0):
        return (nx * (c + d), u) if nx else (u, ny * (c + d))
    return at


def edges(u0, u1, n):
    return [u0 + (u1 - u0) * k / n for k in range(n + 1)]


def zakomara(nx, ny, c, u0, u1, zs, depth):
    """A bay's round-arched top: the wall filling the arch, its moulded rim, and the roof following
    the arch `depth` metres back into the building (none when depth is 0)."""
    at = facade(nx, ny, c)
    r, um = (u1 - u0) / 2, (u0 + u1) / 2
    x, y = at(um)
    arch = [(r * math.cos(math.pi * j / 16), zs + r * math.sin(math.pi * j / 16)) for j in range(17)]
    K.relief('stone', x, y, nx, ny, -0.9, 0.0, [(-r, zs - 0.2), (r, zs - 0.2)] + arch[1:-1])
    K.relief('trim', x, y, nx, ny, -0.1, 0.3, [(u, zs - 0.1 + z) for u, z in K.arch_band(2 * r + 0.2, r + 0.1, 2 * r - 0.4, r - 0.2, 'round')])
    if depth:
        ro = r + 0.15
        prof = [(-ro, zs - 0.45)] + [(ro * math.cos(math.pi * (1 - j / 16)), zs - 0.05 + ro * math.sin(math.pi * (1 - j / 16))) for j in range(17)] + \
               [(ro, zs - 0.45)]
        d0, d1 = c - 0.05, c - depth
        if nx:
            K.prism_x('roofX', min(nx * d0, nx * d1), max(nx * d0, nx * d1), [(um + u, z) for u, z in prof])
        else:
            K.prism_y('roofY', min(ny * d0, ny * d1), max(ny * d0, ny * d1), [(um + u, z) for u, z in prof])


def lesenes(nx, ny, c, us, z0, z1, w=1.0):
    at = facade(nx, ny, c)
    for u in us:
        x, y = at(u)
        K.relief('stone', x, y, nx, ny, -0.2, 0.38, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)])


def window(x, y, z, w, h, nx, ny, orders=2):
    """A small arched window set deep in the lime-washed wall: its arched surround standing proud in one or
    two stepped orders round the reveal, the glass well back inside them, the sill under it."""
    K.opening('recess', x, y, z - 0.12, w + 0.36, h + 0.26, nx, ny, 'round', 0.3)
    K.opening('glass', x, y, z, w, h, nx, ny, 'round', 0.4)
    K.relief('trim', x, y, nx, ny, -0.25, 0.36, [(u, z - 0.12 + v) for u, v in K.arch_band(w + 0.75, h + 0.45, w + 0.3, h + 0.22, 'round')])
    if orders > 1:
        K.relief('trim', x, y, nx, ny, -0.25, 0.52, [(u, z - 0.14 + v) for u, v in K.arch_band(w + 1.15, h + 0.68, w + 0.7, h + 0.43, 'round')])
    e = 0.62 if orders > 1 else 0.42
    K.relief('trim', x, y, nx, ny, -0.25, 0.58, [(-w / 2 - e, z - 0.42), (w / 2 + e, z - 0.42), (w / 2 + e, z - 0.1), (-w / 2 - e, z - 0.1)])


def helmet(r0, h):
    """A Novgorod helmet dome's profile: swelling a little over its drum, then drawn up to a point."""
    return [(r0, 0.0), (r0 * 1.03, 0.1 * h), (r0, 0.28 * h), (r0 * 0.9, 0.46 * h), (r0 * 0.7, 0.64 * h), (r0 * 0.44, 0.8 * h),
            (r0 * 0.2, 0.92 * h), (r0 * 0.07, h), (r0 * 0.04, 1.08 * h), (0.0, 1.12 * h)]


def cross(x, y, z, h, dove=False):
    """A gilded Orthodox cross on its ball: the post, the two bars and the slanted foot bar; the lead dove on top in the middle."""
    t = 0.035 * h
    K.blob('gold', x, y, z + 0.06 * h, 0.09 * h, 1.0)
    K.box('gold', x - t, y - t, x + t, y + t, z, z + h)
    K.box('gold', x - 0.26 * h, y - t, x + 0.26 * h, y + t, z + 0.62 * h, z + 0.62 * h + 2 * t)
    K.box('gold', x - 0.14 * h, y - t, x + 0.14 * h, y + t, z + 0.84 * h, z + 0.84 * h + 2 * t)
    K.prism_y('gold', y - t, y + t, [(x - 0.17 * h, z + 0.3 * h), (x + 0.17 * h, z + 0.4 * h), (x + 0.17 * h, z + 0.4 * h + 2 * t),
                                     (x - 0.17 * h, z + 0.3 * h + 2 * t)])
    if dove:
        K.blob('lead', x, y, z + h + 0.2, 0.24, 0.7)
        K.blob('lead', x + 0.22, y, z + h + 0.32, 0.12, 1.0)


def drum(name, cx, cy, z0, z1, r, n, dome_mat, dome_h, cross_h, dove=False, rib_mat=None):
    """A tall drum: its base, n narrow windows between lesenes, the arcading and cornice under its rim,
    the helmet dome and the cross."""
    ring(name, M['soWall'], [(r, -0.3), (r, z1 - z0), (0.0, z1 - z0)], z0, cx, cy)
    ring(name + 'Base', M['soTrim'], [(r + 0.25, 0.0), (r + 0.25, 0.45), (0.0, 0.45)], z0, cx, cy)
    wh = (z1 - z0) * 0.42
    runner = z1 - z0 > 5.0                                      # the tall drums carry the runner frieze under their arcading
    zl = z1 - 1.92 if runner else z1 - 1.45
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        c, s_ = math.cos(a), math.sin(a)
        window(cx + r * c, cy + r * s_, z0 + 1.2, 0.5, wh, c, s_, orders=1)
        b = 2 * math.pi * k / n
        cb, sb = math.cos(b), math.sin(b)
        K.relief('stone', cx + r * cb, cy + r * sb, cb, sb, -0.2, 0.26, [(-0.24, z0 + 0.45), (0.24, z0 + 0.45), (0.24, zl), (-0.24, zl)])
    for k in range(2 * n):
        a = 2 * math.pi * (k + 0.5) / (2 * n)
        c, s_ = math.cos(a), math.sin(a)
        wa = math.pi * r / n - 0.3
        K.opening('recess', cx + r * c, cy + r * s_, z1 - 1.25, wa, 0.7, c, s_, 'round', 0.14)
        K.relief('trim', cx + r * c, cy + r * s_, c, s_, -0.2, 0.2, [(u, z1 - 1.27 + v) for u, v in K.arch_band(wa + 0.28, 0.86, wa - 0.04, 0.68, 'round')])
    ring(name + 'Course', M['soTrim'], [(r + 0.12, 0.0), (r + 0.12, 0.2), (0.0, 0.2)], z1 - 1.5, cx, cy)
    nt = int(2 * math.pi * r / 0.5)
    for k in range(nt if runner else 0):                        # the 'runner': a frieze of little triangles under the course
        a = 2 * math.pi * (k + 0.25) / nt
        c, s_ = math.cos(a), math.sin(a)
        K.relief('trim', cx + r * c, cy + r * s_, c, s_, -0.15, 0.1, [(-0.19, z1 - 1.52), (0.19, z1 - 1.52), (0.0, z1 - 1.8)])
    if runner:
        ring(name + 'Course2', M['soTrim'], [(r + 0.08, 0.0), (r + 0.08, 0.14), (0.0, 0.14)], z1 - 1.93, cx, cy)
    ring(name + 'Cornice', M['soTrim'], [(r, 0.0), (r + 0.2, 0.0), (r + 0.35, 0.25), (r + 0.35, 0.45), (0.0, 0.45)], z1 - 0.3, cx, cy)
    ring(name + 'Dome', dome_mat, helmet(r + 0.2, dome_h), z1 + 0.15, cx, cy, segs=48, smooth_=True)
    prof = helmet(r + 0.2, dome_h)[:-2]
    for k in range(16 if r > 3.0 else 12):                     # the seams of its sheets, up from the rim to the neck
        a = 2 * math.pi * k / (16 if r > 3.0 else 12)
        c, s_ = math.cos(a), math.sin(a)
        tube(f'{name}Rib{k}', rib_mat, [PL.p(cx + (rr + 0.05) * c, cy + (rr + 0.05) * s_, z1 + 0.15 + zz) for rr, zz in prof], 0.07 * S)
    ring(name + 'Rim', M['soRim'], [(r + 0.3, 0.0), (r + 0.3, 0.16), (0.0, 0.16)], z1 + 0.06, cx, cy)
    cross(cx, cy, z1 + 0.15 + 1.12 * dome_h - 0.15, cross_h, dove)


# ------------------------------------------------------------------ the core and the galleries
K.box('stone', CX0, -CY, GX1, CY, -0.5, ZC - 0.1)
K.box('roofZ', CX0 + 0.1, -CY + 0.1, GX1 - 0.1, CY - 0.1, ZC - 0.1, ZC + 0.6)
K.box('stone', GX0, -GY, CX0, GY, -0.5, ZG - 0.1)
K.box('stone', CX0, -GY, GX1, -CY, -0.5, ZG - 0.1)
K.box('stone', CX0, CY, GX1, GY, -0.5, ZG - 0.1)
K.box('roofZ', GX0 + 0.1, -GY + 0.1, CX0, GY - 0.1, ZG - 0.1, ZG + 0.3)
K.box('roofZ', CX0, -GY + 0.1, GX1 - 0.1, -CY, ZG - 0.1, ZG + 0.3)
K.box('roofZ', CX0, CY, GX1 - 0.1, GY - 0.1, ZG - 0.1, ZG + 0.3)
K.band('trim', [(GX0, -GY), (GX1, -GY), (GX1, GY), (GX0, GY)], -0.3, 0.55, 0.22)

GAL_S = edges(GX0, GX1, 6)
GAL_W = edges(-GY, GY, 7)
for nx, ny, c, es, depth in ((0.0, -1.0, GY, GAL_S, GY - CY), (0.0, 1.0, GY, GAL_S, GY - CY), (-1.0, 0.0, -GX0, GAL_W, CX0 - GX0),
                             (1.0, 0.0, GX1, [-GY, -CY], 4.9), (1.0, 0.0, GX1, [CY, GY], 4.9)):
    for u0, u1 in zip(es, es[1:]):
        zakomara(nx, ny, c, u0, u1, ZG, depth)
    if len(es) > 2:
        lesenes(nx, ny, c, [es[0] + 0.45] + es[1:-1] + [es[-1] - 0.45], 0.55, ZG - 0.1)

CORE_NS = [-12.0, -7.8, -3.2, 3.2, 7.8, 12.0]
CORE_WE = [-13.0, -8.6, -3.8, 3.8, 8.6, 13.0]
for nx, ny, c, es, across in ((0.0, -1.0, CY, CORE_NS, 2 * CY + 0.15), (0.0, 1.0, CY, CORE_NS, 0.0), (-1.0, 0.0, -CX0, CORE_WE, GX1 - CX0 + 0.15),
                              (1.0, 0.0, GX1, CORE_WE, 0.0)):
    for k, (u0, u1) in enumerate(zip(es, es[1:])):
        zakomara(nx, ny, c, u0, u1, ZC, across if k == 2 else 4.5)
    lesenes(nx, ny, c, [es[0] + 0.45] + es[1:-1] + [es[-1] - 0.45], 0.55, ZC - 0.1)

# windows: two storeys in each gallery bay on the south and west, one in each bay of the core over them
at = facade(0.0, -1.0, GY)
for k, (u0, u1) in enumerate(zip(GAL_S, GAL_S[1:])):
    um = (u0 + u1) / 2
    if k != 3:
        window(*at(um), 1.8, 0.8, 1.9, 0.0, -1.0)
    window(*at(um), 5.7, 0.8, 1.9, 0.0, -1.0)
at = facade(-1.0, 0.0, -GX0)
for k, (u0, u1) in enumerate(zip(GAL_W, GAL_W[1:])):
    um = (u0 + u1) / 2
    if k == 1:
        continue
    if k != 3:
        window(*at(um), 1.8, 0.8, 1.9, -1.0, 0.0)
    window(*at(um), 6.6 if k == 3 else 5.7, 0.8, 1.9, -1.0, 0.0)
for nx, ny, c, es in ((0.0, -1.0, CY, CORE_NS), (-1.0, 0.0, -CX0, CORE_WE)):
    at = facade(nx, ny, c)
    for k, (u0, u1) in enumerate(zip(es, es[1:])):
        um = (u0 + u1) / 2
        for off in ((-1.2, 1.2) if k == 2 else (0.0,)):
            window(*at(um + off), 12.4, 0.9, 2.4, nx, ny)
        if k == 2:
            window(*at(um), ZC + 0.8, 0.8, 1.7, nx, ny)

# the west portal with its bronze doors in relief panels, the south portal
K.portal(GX0, 0.0, 0.0, 2.8, 4.6, -1.0, 0.0, orders=3, shape='round', frame='trim', inner='recess', door='bronze', step=0.3)
for i in range(4):
    u = -1.05 + 0.7 * i
    for j in range(6):
        z = 0.35 + 0.5 * j
        K.relief('bronzeHi', GX0, 0.0, -1.0, 0.0, 0.08, 0.15, [(u - 0.25, z), (u + 0.25, z), (u + 0.25, z + 0.38), (u - 0.25, z + 0.38)])
K.portal(-0.29, -GY, 0.0, 2.2, 3.8, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='recess', door='door', step=0.3)


# ------------------------------------------------------------------ the apses
def apse(cy, r, h, windows):
    ring(f'apse{cy:.0f}', M['soWall'], [(r, -0.5), (r, h), (0.0, h)], 0.0, GX1, cy)
    ring(f'apsePlinth{cy:.0f}', M['soTrim'], [(r + 0.22, -0.5), (r + 0.22, 0.55), (0.0, 0.55)], 0.0, GX1, cy)
    ring(f'apseEave{cy:.0f}', M['soTrim'], [(r + 0.25, 0.0), (r + 0.25, 0.35), (0.0, 0.35)], h - 0.35, GX1, cy)
    ring(f'apseRoof{cy:.0f}', M['soRoofZ'], [((r + 0.35) * math.cos(math.pi / 2 * j / 10), (r + 0.35) * 0.75 * math.sin(math.pi / 2 * j / 10)) for j in range(11)],
         h, GX1, cy, smooth_=True)
    for a in (-45.0, 45.0):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        K.relief('stone', GX1 + r * c, cy + r * s_, c, s_, -0.2, 0.18, [(-0.4, 0.55), (0.4, 0.55), (0.4, h - 0.35), (-0.4, h - 0.35)])
    for a, z in windows:
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        window(GX1 + r * c, cy + r * s_, z, 0.7, 2.0, c, s_)


apse(0.0, 4.0, 12.0, [(-65.0, 2.6), (0.0, 2.6), (65.0, 2.6), (-65.0, 7.0), (0.0, 7.0), (65.0, 7.0)])
apse(-6.5, 2.3, 10.0, [(-62.0, 2.6), (-62.0, 6.4)])
apse(6.5, 2.3, 10.0, [(0.0, 2.6)])
apse(-15.5, 1.9, 7.0, [(-55.0, 2.4)])
apse(15.5, 1.9, 7.0, [(0.0, 2.4)])

# ------------------------------------------------------------------ the stair tower
ZT = 18.6
ring('stairTower', M['soWall'], [(TR, -0.5), (TR, ZT), (0.0, ZT)], 0.0, TX, TY)
ring('stairPlinth', M['soTrim'], [(TR + 0.22, -0.5), (TR + 0.22, 0.55), (0.0, 0.55)], 0.0, TX, TY)
for k, a in enumerate((165.0, 195.0, 225.0, 255.0, 200.0, 240.0)):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    window(TX + TR * c, TY + TR * s_, 2.3 + 2.3 * k, 0.32, 1.15, c, s_, orders=1)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    c, s_ = math.cos(a), math.sin(a)
    K.opening('recess', TX + TR * c, TY + TR * s_, ZT - 1.4, 0.85, 0.75, c, s_, 'round', 0.14)
    K.relief('trim', TX + TR * c, TY + TR * s_, c, s_, -0.2, 0.2, [(u, ZT - 1.42 + v) for u, v in K.arch_band(1.12, 0.92, 0.8, 0.73, 'round')])
ring('stairCornice', M['soTrim'], [(TR, 0.0), (TR + 0.2, 0.0), (TR + 0.35, 0.25), (TR + 0.35, 0.45), (0.0, 0.45)], ZT - 0.3, TX, TY)
ring('stairRoof', M['soRoofZ'], [(TR + 0.3, 0.0), (1.9, 0.9), (0.0, 0.9)], ZT + 0.1, TX, TY)
drum('stairDrum', TX, TY, ZT + 0.9, ZT + 4.3, 1.75, 6, M['soLead'], 3.0, 2.0, rib_mat=M['soLeadRib'])

# ------------------------------------------------------------------ the drums and domes
ZD0 = ZC + 3.2
K.solid('stone', circle(0.0, 0.0, 4.0, 8), ZC + 0.5, ZD0)
ring('drumCCollar', M['soRoofZ'], [(4.5, 0.0), (3.6, 0.7), (0.0, 0.7)], ZD0 - 0.55, 0.0, 0.0)
drum('drumC', 0.0, 0.0, ZD0, ZD0 + 8.0, 3.6, 12, M['gold'], 5.4, 3.8, dove=True, rib_mat=M['gold'])
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        dx, dy = 5.5 * sx, 6.2 * sy
        K.solid('stone', circle(dx, dy, 2.6, 8), ZC + 0.5, ZC + 1.6)
        ring(f'drumCollar{sx:.0f}{sy:.0f}', M['soRoofZ'], [(2.95, 0.0), (2.3, 0.5), (0.0, 0.5)], ZC + 1.2, dx, dy)
        drum(f'drum{sx:.0f}{sy:.0f}', dx, dy, ZC + 1.6, ZC + 7.8, 2.3, 8, M['soLead'], 3.6, 2.6, rib_mat=M['soLeadRib'])


# ------------------------------------------------------------------ the kremlin wall and its towers
def sweep(role, prof, a0, a1, step=1.0):
    """A closed (r, z) profile swept round the tile's middle from angle a0 to a1 (degrees)."""
    bm = K.bm(role)
    n = max(2, int(abs(a1 - a0) / step))
    rings = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        c, s_ = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(PL.p(PL.ox + r * c, PL.oy + r * s_, z)) for r, z in prof])
    m = len(prof)
    for ra, rb in zip(rings, rings[1:]):
        for j in range(m):
            bm.faces.new((ra[j], ra[(j + 1) % m], rb[(j + 1) % m], rb[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


def polar(r, ang):
    a = math.radians(ang)
    return PL.ox + r * math.cos(a), PL.oy + r * math.sin(a)


sweep('brick', [(RW0, -1.0), (RW1, -1.0), (RW1, ZW + 1.0), (RW1 - 0.9, ZW + 1.0), (RW1 - 0.9, ZW), (RW0, ZW)], A0, A1)
sweep('brick', [(RW0 - 0.3, -1.0), (RW0, -1.0), (RW0, 2.6), (RW0 - 0.3, 2.3)], A0, A1)
sweep('brick', [(RW0 - 0.25, ZW - 0.9), (RW0 + 0.1, ZW - 0.9), (RW0 + 0.1, ZW - 0.45), (RW0 - 0.25, ZW - 0.55)], A0, A1)       # a corbelled course under the walk
RMER = RW1 - 0.47                                         # the merlons' middle, a hair inside the faces of the breastwork
N_MER = int(math.radians(A1 - A0 - 14.0) * RMER / 2.7)
for k in range(N_MER):                                    # swallow-tail merlons along the breastwork
    ang = A0 + 7.0 + (A1 - A0 - 14.0) * (k + 0.5) / N_MER
    a = math.radians(ang)
    x, y = polar(RMER, ang)
    K.relief('brick', x, y, math.cos(a), math.sin(a), -0.42, 0.42,
             [(-0.95, ZW + 0.95), (0.95, ZW + 0.95), (1.08, ZW + 2.95), (0.0, ZW + 2.2), (-1.08, ZW + 2.95)])
for ang in range(int(A0) + 14, int(A1) - 10, 9):
    a = math.radians(ang)
    x, y = polar(RW0, ang)
    zn = H(*polar(RW0 - 0.5, ang)) + 0.2
    K.opening('brickShade', x, y, zn, 2.4, 3.4, -math.cos(a), -math.sin(a), 'round', 0.6)
    K.relief('brick', x, y, -math.cos(a), -math.sin(a), -0.3, 0.6, [(u, zn - 0.2 + v) for u, v in K.arch_band(3.3, 4.15, 2.34, 3.54, 'round')])

# the round tower at the wall's left end: loopholes, a corbelled band, a conical wooden roof
TA = math.radians(A1)
tx1, ty1 = polar(PL.reach - 5.5, A1)
ring('towerRound', M['soBrick'], [(4.4, -1.0), (4.4, 15.5), (0.0, 15.5)], 0.0, tx1, ty1, segs=40)
ring('towerRoundBand', M['soBrick'], [(4.4, 0.0), (4.75, 0.3), (4.75, 0.8), (0.0, 0.8)], 13.6, tx1, ty1, segs=40)
ring('towerRoundRoof', M['soWood'], [(5.0, 0.0), (5.0, 0.3), (0.3, 9.0), (0.0, 9.3)], 15.4, tx1, ty1, segs=40)
K.box('post', tx1 - 0.08, ty1 - 0.08, tx1 + 0.08, ty1 + 0.08, 24.4, 26.0)
for z, angs in ((4.5, (215.0, 255.0, 295.0)), (8.6, (235.0, 275.0, 315.0))):
    for d in angs:
        c, s_ = math.cos(math.radians(d)), math.sin(math.radians(d))
        K.opening('brickShade', tx1 + 4.4 * c, ty1 + 4.4 * s_, z, 0.45, 1.3, c, s_, 'round', 0.3)
        K.relief('brick', tx1 + 4.4 * c, ty1 + 4.4 * s_, c, s_, -0.25, 0.32, [(u, z - 0.25 + v) for u, v in K.arch_band(1.05, 1.85, 0.42, 1.52, 'round')])
for k in range(18):                                       # a blind arcade round its top under the corbelled band
    a = 2 * math.pi * (k + 0.5) / 18
    c, s_ = math.cos(a), math.sin(a)
    K.opening('brickShade', tx1 + 4.4 * c, ty1 + 4.4 * s_, 11.6, 0.8, 1.3, c, s_, 'round', 0.2)
    K.relief('brick', tx1 + 4.4 * c, ty1 + 4.4 * s_, c, s_, -0.25, 0.28, [(u, 11.45 + v) for u, v in K.arch_band(1.32, 1.7, 0.76, 1.42, 'round')])

# the square tower at its right end: loopholes, a corbelled band, a pyramid roof and its watch turret
TB = math.radians(A0)
tx2, ty2 = polar(PL.reach - 5.4, A0)


def square(cx, cy, half, a):
    c, s_ = math.cos(a), math.sin(a)
    return [(cx + half * (c * i - s_ * j), cy + half * (s_ * i + c * j)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


K.turned_box('brick', tx2, ty2, 8.0, 8.0, -1.0, 16.5, TB)
K.turned_box('brick', tx2, ty2, 8.7, 8.7, 14.6, 15.4, TB)
K.polygon_roof('wood', square(tx2, ty2, 4.6, TB), (tx2, ty2, 25.0), 16.4)
K.turned_box('post', tx2, ty2, 1.9, 1.9, 22.0, 24.8, TB)
K.polygon_roof('wood', square(tx2, ty2, 1.3, TB), (tx2, ty2, 26.8), 24.8)
for fx, fy in ((-math.cos(TB), -math.sin(TB)), (math.sin(TB), -math.cos(TB))):
    for u in (-2.0, 0.0, 2.0):
        for z in (4.5, 8.6):
            K.opening('brickShade', tx2 + 4.0 * fx - fy * u, ty2 + 4.0 * fy + fx * u, z, 0.45, 1.3, fx, fy, 'round', 0.3)
            K.relief('brick', tx2 + 4.0 * fx - fy * u, ty2 + 4.0 * fy + fx * u, fx, fy, -0.25, 0.32,
                     [(w_, z - 0.25 + v) for w_, v in K.arch_band(1.05, 1.85, 0.42, 1.52, 'round')])
    for u in (-3.0, -1.5, 0.0, 1.5, 3.0):                 # and its blind arcade under the band
        K.opening('brickShade', tx2 + 4.0 * fx - fy * u, ty2 + 4.0 * fy + fx * u, 11.6, 0.8, 1.3, fx, fy, 'round', 0.2)
        K.relief('brick', tx2 + 4.0 * fx - fy * u, ty2 + 4.0 * fy + fx * u, fx, fy, -0.25, 0.28,
                 [(w_, 11.45 + v) for w_, v in K.arch_band(1.32, 1.7, 0.76, 1.42, 'round')])


# ------------------------------------------------------------------ lime trees in groups on the lawn, lamps, people
def kept_clear(x, y, r):
    """No tree on the apron, the paths, the rampart or the towers, nor leaning over the cathedral."""
    X, Y = plan_of(x, y)
    m = 0.5 * r / S
    if GX0 - 2.2 - m < X < GX1 + 6.0 + m and abs(Y) < GY + 2.2 + m:
        return True
    if math.hypot(X - TX, Y - TY) < TR + 2.2 + m or (X < GX0 and abs(Y) < 1.7 + m) or (Y < -GY and abs(X + 0.29) < 1.5 + m):
        return True
    if (PL.r(X, Y) > RW0 - 4.5 and wall_weight(angle_of(X, Y)) > 0.05) or math.hypot(X - tx1, Y - ty1) < 5.0 + m or math.hypot(X - tx2, Y - ty2) < 6.0 + m:
        return True
    return False


for (X, Y, rr), seed in (((-23.0, 14.5, 4.5), 11), ((20.5, -6.0, 5.0), 12)):
    wood(area=(*PL.xy(X, Y), rr * S), kind='broadleaf', size=3.2 * S, cap=12, seed=seed, colours=('#4f8a35', '#5f9a3f', '#437a2e'),
         edge=0.2, gaps=0.0, avoid=kept_clear)

for x, y in ((-22.0, 2.6), (-27.0, 2.6), (-22.0, -2.6), (-27.0, -2.6), (2.0, -22.5), (2.0, -27.0), (-2.6, -22.5), (-2.6, -27.0)):
    if PL.r(x, y) < PL.reach - 1.5:
        K.box('iron', x - 0.08, y - 0.08, x + 0.08, y + 0.08, H(x, y) - 0.2, H(x, y) + 3.6)
        K.box('iron', x - 0.22, y - 0.22, x + 0.22, y + 0.22, H(x, y) - 0.2, H(x, y) + 0.5)
        K.blob('lampGlass', x, y, H(x, y) + 3.9, 0.3, 1.2)
        K.blob('iron', x, y, H(x, y) + 4.25, 0.18, 0.8)

spots = [(-21.0, 0.9), (-23.5, -0.6), (-28.0, 0.5), (0.3, -22.0), (-1.0, -25.5), (-20.5, -21.0), (6.0, -21.5), (-6.0, -20.0), (14.5, 4.0)]
K.people([(x, y, H(x, y)) for x, y in spots], PL.people_scale(1.3), seed=1050)

K.build({'stone': M['soWall'], 'trim': M['soTrim'], 'recess': M['soRecess'], 'glass': M['soGlass'], 'door': M['soDoor'], 'bronze': M['soBronze'],
         'bronzeHi': M['soBronzeHi'], 'roofX': M['soRoofX'], 'roofY': M['soRoofY'], 'roofZ': M['soRoofZ'], 'gold': M['gold'], 'lead': M['soLead'],
         'brick': M['soBrick'], 'brickShade': M['soBrickShade'], 'wood': M['soWood'], 'post': M['soPost'], 'leaf': M['soLime'], 'iron': M['soIron'],
         'lampGlass': M['soLamp']})

R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('novgorod')
