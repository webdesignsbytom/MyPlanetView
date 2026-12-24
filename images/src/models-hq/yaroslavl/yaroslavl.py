# The historic centre of Yaroslavl in the high-quality look (hq.py, parts.py, scenery.py): the Church of
# Elijah the Prophet (1647-50) in its square. The white cube on its raised basement, pilasters and a cornice,
# two tiers of windows in ochre frames, under a hipped green roof; five green onion domes on drums, ribbed in
# their sheet panels, gilt crosses; three apses to the east; the covered galleries on the west and north,
# arcaded, under green roofs; at the north-west corner the bell tower, square then an octagonal belfry, its
# tall eight-sided green tent laid in courses with rows of little dormers, a small dome on top; at the
# south-west the chapel under a smaller tent. A porch and stair on the south. Paving round it, lawns and lime
# trees in clumps, visitors.
# Run: blender -b --factory-startup -P yaroslavl.py -- yaroslavl-1024.png 1024 yaroslavl.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.035
PY = Plan(S)
TH = math.radians(-22.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.0, 0.06                      # the church's centre on the tile
APRON = (-20.0, 16.8, -20.6, 20.4)          # the paving's apron hugging the church, metres in its own frame


def to_tile(u, v):
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST, -u * ST + v * CT)


def walk(u, v, m=0.0):
    return abs(u) < 3.0 + m and v < APRON[2] + 1.0


def apron(u, v, m=0.0):
    return APRON[0] - m < u < APRON[1] + m and APRON[2] - m < v < APRON[3] + m


class Site:
    """The paving round the church and the walk out to the square's edge."""
    order = 0

    def __init__(self, land):
        self.pave = land.mat(ashlar('ysPaving', '#b9b4aa', '#a19c92', '#c3beb4', 1.0, 0.7, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if apron(u, v) or walk(u, v):
            return self.pave
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.0
        return not (apron(u, v, m) or walk(u, v, m))

    def dress(self):
        pass


land = Land(grass=('#6f9443', '#88a754'), earth='#7d6a4f')
land.add(Site(land))
land.build(rings=320, segs=1000)
ZC = land.z(OX, OY)

# ------------------------------------------------------------------ materials
WHITE = cavity(material('ysWhite', '#ece6da', 0.85, vary='#e1d9ca', vary_scale=1.0 / (2.0 * S), bump=0.12, bump_scale=1.0 / (0.25 * S)), 0.02, 0.6)
BASEW = material('ysBase', '#d6cdbd', 0.9, vary='#cbc1b0', vary_scale=1.0 / (1.5 * S), bump=0.2, bump_scale=1.0 / (0.2 * S))
OCHRE = material('ysOchre', '#c9a161', 0.7, vary='#bb9354', vary_scale=1.0 / (1.0 * S))
GREEN = material('ysGreen', '#467a5a', 0.5, vary='#3d6e50', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.3 * S))
DOME = material('ysDome', '#3a7052', 0.4, vary='#33654a', vary_scale=1.0 / (1.0 * S), bump=0.25, bump_scale=1.0 / (0.15 * S))
GILT = material('ysGilt', '#d2a548', 0.3, metallic=0.7)
SHADE = material('ysShade', '#2b2724', 0.95)
MATS = {'white': WHITE, 'base': BASEW, 'ochre': OCHRE, 'green': GREEN, 'dome': DOME, 'gilt': GILT, 'shade': SHADE, 'dark': SHADE,
        'trim': OCHRE, 'glass': SHADE}


def lathe_m(name, mat, prof, cx, cy, segs=8, rot=22.5, smooth=False):
    """A solid of revolution from (radius, height) pairs in metres about (cx, cy) in the group's own frame."""
    m = Matrix.Translation(PY.p(cx, cy, 0.0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-PY.p(cx, cy, 0.0))
    lathe(name, mat, [(r * S, z * S) for r, z in prof], PY.p(cx, cy, 0.0), segs=segs, matrix=m, smooth=smooth)


def tent(name, cx, cy, z0, z1, R0, course, lip=0.12):
    """An eight-sided tent roof laid in courses, each course's foot a lip proud of the one above, so every
    course throws a line of shadow; a slight flare at its foot."""
    def rad(z):
        t = (z - z0) / (z1 - z0)
        return R0 * (1.0 - t) * (1.0 + 0.25 * (1.0 - t) ** 8) / 1.25
    n = max(4, int(round((z1 - z0) / course)))
    prof = []
    for j in range(n):
        za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        prof += [(rad(za) + lip * (1.0 - j / n), za), (rad(zb) + 0.02, zb)]
    prof.append((0.0, z1))
    lathe_m(name, GREEN, prof, cx, cy)
    return rad


def onion(name, K, cx, cy, z0, r0):
    """An onion dome on its neck, ribbed: sixteen flat sheet panels, never a smooth bulb; a gilt cross on top."""
    prof = [(r0 * 0.95, 0.0), (r0 * 1.3, 0.5 * r0), (r0 * 1.45, 1.05 * r0), (r0 * 1.32, 1.55 * r0), (r0 * 0.95, 2.05 * r0),
            (r0 * 0.5, 2.55 * r0), (r0 * 0.2, 2.95 * r0), (r0 * 0.1, 3.3 * r0), (0.0, 3.35 * r0)]
    lathe_m(name, DOME, [(r, z0 + z) for r, z in prof], cx, cy, segs=16, rot=0.0)
    zt = z0 + 3.3 * r0
    K.box('gilt', cx - 0.09, cy - 0.09, cx + 0.09, cy + 0.09, zt, zt + 0.9 * r0 + 0.6)
    K.box('gilt', cx - 0.09, cy - 0.35 * r0, cx + 0.09, cy + 0.35 * r0, zt + 0.55 * r0 + 0.3, zt + 0.55 * r0 + 0.45)


def drum(name, K, cx, cy, z0, z1, r, n):
    """A round drum with its blind arcade and a cornice, the onion on top."""
    lathe_m(name, WHITE, [(r, z0), (r, z1), (r + 0.25, z1 + 0.2), (r + 0.25, z1 + 0.5), (0.0, z1 + 0.5)], cx, cy, segs=20, rot=0.0)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        K.opening('ochre' if i % 2 else 'shade', cx + r * math.cos(a), cy + r * math.sin(a), z0 + (z1 - z0) * 0.25,
                  0.55, (z1 - z0) * 0.5, math.cos(a), math.sin(a), 'round', 0.22)
    onion(name + 'Dome', K, cx, cy, z1 + 0.45, r * 0.92)


def church():
    K = Kit(Plan(S))
    # the raised basement and the main cube
    K.box('base', -10.0, -10.0, 10.0, 10.0, -2.0, 2.6)
    K.box('white', -9.0, -9.0, 9.0, 9.0, 2.5, 17.0)
    for t in (-9.0, -3.0, 3.0, 9.0):                                  # pilasters on the faces
        for nx, ny in ((0.0, -1.0), (0.0, 1.0), (1.0, 0.0), (-1.0, 0.0)):
            x, y = (t, 9.0 * ny) if nx == 0.0 else (9.0 * nx, t)
            K.box('white', x - 0.45 + 0.3 * nx, y - 0.45 + 0.3 * ny, x + 0.45 + 0.3 * nx, y + 0.45 + 0.3 * ny, 2.6, 16.4)
    K.box('white', -9.5, -9.5, 9.5, 9.5, 16.3, 17.2)                    # the cornice
    K.box('ochre', -9.6, -9.6, 9.6, 9.6, 15.9, 16.3)
    for nx, ny in ((0.0, -1.0), (0.0, 1.0), (1.0, 0.0), (-1.0, 0.0)):
        for t in (-6.0, 0.0, 6.0):
            x, y = (t, 9.0 * ny) if nx == 0.0 else (9.0 * nx, t)
            for z in (4.6, 10.6):
                K.window(x, y, z, 1.3, 2.4, nx, ny, 'round', frame='trim', glass='glass', sill=True, hood='pediment' if z > 10 else None)
    K.hip('green', -9.0, -9.0, 9.0, 9.0, 17.1, 4.2, over=0.7)
    drum('ysDrumC', K, 0.0, 0.0, 18.5, 25.0, 2.4, 10)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            drum(f'ysDrum{int(sx)}{int(sy)}', K, 5.3 * sx, 5.3 * sy, 17.6, 22.6, 1.75, 8)
    # the three apses to the east
    for cy, r, h in ((0.0, 4.6, 12.5), (-5.8, 3.0, 10.5), (5.8, 3.0, 10.5)):
        lathe_m(f'ysApse{int(cy)}', WHITE, [(r, -1.5), (r, h), (r + 0.3, h + 0.3), (0.0, h + 0.3)], 9.0, cy, segs=16, rot=0.0)
        tent(f'ysApseRoof{int(cy)}', 9.0, cy, h + 0.25, h + 0.25 + r * 0.6, r + 0.5, 0.45)
        K.window(9.0 + r, cy, 4.8, 0.9, 2.2, 1.0, 0.0, 'round', frame='trim', glass='glass', sill=False)
    # the galleries, west and north, on their arcades, under green roofs
    K.box('base', -16.5, -9.5, -9.0, 10.0, -2.0, 1.6)
    K.box('white', -16.0, -9.0, -9.0, 9.5, 1.5, 7.2)
    K.prism_y('green', -9.6, 10.0, [(-16.8, 7.0), (-8.6, 7.0), (-12.7, 9.6)])
    K.box('base', -9.5, 9.0, 9.5, 16.5, -2.0, 1.6)
    K.box('white', -9.0, 9.0, 9.0, 16.0, 1.5, 7.2)
    K.prism_x('green', -9.6, 9.6, [(8.6, 7.0), (16.8, 7.0), (12.7, 9.6)])
    for i in range(6):
        K.opening('shade', -16.0, -7.2 + 2.9 * i, 2.2, 1.7, 3.4, -1.0, 0.0, 'round', 0.4)
        K.opening('shade', -7.2 + 2.9 * i, 16.0, 2.2, 1.7, 3.4, 0.0, 1.0, 'round', 0.4)
    # the bell tower at the north-west corner
    K.box('base', -17.0, 9.5, -9.0, 17.5, -2.0, 1.6)
    K.box('white', -16.6, 9.9, -9.4, 17.1, 1.5, 13.0)
    K.box('ochre', -16.9, 9.6, -9.1, 17.4, 12.6, 13.2)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
        cx, cy = -13.0 + 3.6 * nx, 13.5 + 3.6 * ny
        K.window(cx, cy, 8.0, 0.9, 1.8, nx, ny, 'round', frame='trim', glass='glass', sill=False)
    lathe_m('ysBelfry', WHITE, [(3.9, 13.0), (3.9, 19.2), (4.3, 19.5), (4.3, 20.0), (0.0, 20.0)], -13.0, 13.5)
    AP = math.cos(math.radians(22.5))
    for f in range(8):
        a = math.radians(45 * f)
        K.opening('shade', -13.0 + 3.9 * AP * math.cos(a), 13.5 + 3.9 * AP * math.sin(a), 14.0, 1.6, 3.8, math.cos(a), math.sin(a), 'round', 0.5)
    rad = tent('ysBellTent', -13.0, 13.5, 19.9, 33.0, 4.9, 0.55)
    for z, w in ((23.0, 0.9), (26.6, 0.7), (29.6, 0.5)):              # the tent's rows of little dormers
        r = rad(z) * AP
        for f in range(8):
            a = math.radians(45 * f)
            K.opening('shade', -13.0 + r * math.cos(a), 13.5 + r * math.sin(a), z, w, w * 1.3, math.cos(a), math.sin(a), 'round', 0.6)
    lathe_m('ysBellNeck', WHITE, [(0.7, 32.0), (0.7, 33.6), (0.0, 33.6)], -13.0, 13.5, segs=12, rot=0.0)
    onion('ysBellDome', K, -13.0, 13.5, 33.5, 0.85)
    # the chapel at the south-west corner, under its own small tent
    K.box('base', -16.5, -16.0, -9.5, -9.0, -2.0, 1.6)
    K.box('white', -16.0, -15.5, -10.0, -9.5, 1.5, 10.0)
    K.box('ochre', -16.3, -15.8, -9.7, -9.2, 9.6, 10.2)
    K.window(-13.0, -15.5, 4.0, 1.1, 2.2, 0.0, -1.0, 'round', frame='trim', glass='glass', sill=True)
    K.window(-16.0, -12.5, 4.0, 1.1, 2.2, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=True)
    tent('ysChapelTent', -13.0, -12.5, 10.1, 17.2, 4.3, 0.5)
    lathe_m('ysChapelNeck', WHITE, [(0.5, 16.6), (0.5, 17.8), (0.0, 17.8)], -13.0, -12.5, segs=12, rot=0.0)
    onion('ysChapelDome', K, -13.0, -12.5, 17.7, 0.6)
    # the south porch and its stair
    K.box('base', -3.0, -14.0, 3.0, -9.0, -2.0, 2.4)
    K.box('white', -2.6, -13.4, -1.8, -9.0, 2.4, 6.6)
    K.box('white', 1.8, -13.4, 2.6, -9.0, 2.4, 6.6)
    K.box('white', -2.8, -13.6, 2.8, -12.9, 5.4, 6.8)
    K.prism_y('green', -14.1, -9.0, [(-3.4, 6.6), (3.4, 6.6), (0.0, 8.8)])
    for k in range(5):
        K.box('base', -2.2, -14.0 - 0.75 * (k + 1), 2.2, -14.0 - 0.75 * k, -1.0, 2.4 - 0.48 * (k + 1))
    K.build(MATS, 'ysChurch')


before = set(bpy.data.objects)
church()
MW = Matrix.Translation((OX, OY, ZC)) @ Matrix.Rotation(TH, 4, 'Z')
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = MW @ ob.matrix_world


# ------------------------------------------------------------------ lime trees in clumps round the square, grass, visitors
def clumps(x, y):
    u, v = to_local(x, y)
    if apron(u, v, 3.0) or walk(u, v, 3.0):
        return -1.0
    return (mnoise.noise(Vector((x * 1.3, y * 1.3, 4.4))) + 0.22) * 7.0


wood(land, clumps, kind='broadleaf', size=0.07, density=2.4, cap=210, seed=17, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.1, edge=0.0)
grass_drifts(land, None, size=0.03, density=2.0, cap=1000, seed=5, colours=('#6a8c3c', '#86a04c', '#5f8236'))
grass_drifts(land, None, size=0.02, density=1.6, cap=600, seed=23, colours=('#7d9a46', '#94a656', '#6f8f3e'))

KP = Kit(PY)
spots = []
for u, v in ((-1.5, -24.0), (0.5, -25.0), (12.0, -18.5), (15.5, -12.0), (-18.5, -4.0), (1.0, -30.0), (15.0, 18.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PY.people_scale(1.5), seed=4204534)
KP.build({'dark': SHADE}, 'ysPeople')

render('yaroslavl')
