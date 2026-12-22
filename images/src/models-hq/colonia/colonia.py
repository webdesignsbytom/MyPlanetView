# Colonia del Sacramento, Uruguay, in the high-quality look (hq.py, parts.py), laid out in metres: the
# old Portuguese quarter. The Calle de los Suspiros running down to the Río de la Plata, its cobbles
# split by the gutter down the middle, lined both sides by low colonial houses in ochre, pink, cream,
# blue and terracotta, their doors, barred and shuttered windows, some under tiled hip roofs, some flat
# behind a cornice, lanterns on the corners; the white lighthouse rising from the jagged rubble walls
# of the ruined San Francisco convent, its gallery, railing, glazed lantern and dark cap; the Portón de
# Campo in the town wall, its round arch between pilasters under a pediment, the wooden drawbridge
# let down over the moat on its chains; the plaza's plane trees, the river's rocky edge, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P colonia.py -- colonia-1024.png 1024 colonia.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1680)
PL = Plan(0.046, origin=(-3.0, 0.0))
S = PL.S

PAINTS = ['#e0a540', '#e08f7a', '#8fb0c2', '#c8693f', '#efe0bd', '#e7c15a']
for k, c in enumerate(PAINTS):
    M[f'coPaint{k}'] = cavity(material(f'coPaint{k}', c, 0.75, vary=c, vary_scale=14, bump=0.08, bump_scale=220), 0.02, 0.5)
M['coTrim'] = cavity(material('coTrim', '#f4efe3', 0.6, vary='#ebe5d6', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['coStone'] = cavity(rubble('coStone', '#b6a891', '#8c8271', 0.8, 0.45, S, vary='#a69882'), 0.03, 0.45)
M['coDressed'] = cavity(ashlar('coDressed', '#cfc3ab', '#a99e88', '#c5b9a0', 1.2, 0.5, S), 0.02, 0.5)
M['coTile'] = cavity(banded(material('coTile', '#b65a36', 0.75, vary='#a54c2c', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['coWhite'] = cavity(material('coWhite', '#f3f1ec', 0.55, vary='#e9e6df', vary_scale=12, bump=0.05, bump_scale=200), 0.02, 0.55)
M['coIron'] = material('coIron', '#2e3134', 0.5, metallic=0.6)
M['coLampGlass'] = material('coLampGlass', '#f4e7c4', 0.3)
M['coFlat'] = cavity(material('coFlat', '#8f857a', 0.9, vary='#81786d', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.5)
M['coLantern'] = material('coLantern', '#cfe0e3', 0.15, vary='#bfd2d6', vary_scale=4, coat=0.8)
M['coShutter'] = material('coShutter', '#3f6b50', 0.7, vary='#365f46', vary_scale=30)
M['coDoor'] = material('coDoor', '#5c3b23', 0.7, vary='#4f321d', vary_scale=30)
M['coWood'] = cavity(material('coWood', '#76583b', 0.8, vary='#674c33', vary_scale=20), 0.02, 0.5)
M['coRiver'] = material('coRiver', '#7f8f86', 0.08, vary='#8b9a8f', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['coShore'] = material('coShore', '#9d917e', 0.95, vary='#8a7f6d', vary_scale=8, bump=0.5, bump_scale=120)
M['coGrass'] = material('coGrass', '#6fa04c', 0.9, vary='#62913f', vary_scale=12, bump=0.3, bump_scale=200)
M['coCobble'] = ashlar('coCobble', '#b1a690', '#887e6c', '#a69b85', 0.45, 0.35, S)
M['coGutter'] = material('coGutter', '#7c7568', 0.9, vary='#6f695d', vary_scale=20, bump=0.3, bump_scale=200)

CX = -19.5                                  # the Calle's middle; its houses' fronts at CX -/+ 2.5
WL = -0.9
MOAT = (-6.0, 18.5, -23.0, -18.5)


# ------------------------------------------------------------------ the ground: the river, its rocky edge, cobbles, the gutter, grass, the moat
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shore(X):
    return 19.0 + 1.5 * math.sin(0.2 * X) + 0.6 * math.sin(0.55 * X + 1.0)


def gh(X, Y):
    h = -1.8 * ease((Y - shore(X)) / 3.0)
    x0, x1, y0, y1 = MOAT
    if x0 < X < x1 and y0 < Y < y1:
        h -= 0.8 * ease(min(Y - y0, y1 - Y) / 1.0) * ease(min(X - x0, x1 - X) / 1.0)
    return h


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    h = gh(X, Y)
    if h <= WL + 0.01:
        return 0
    if Y > shore(X) - 1.0:
        return 1
    if (-8.0 < X < 1.0 and -14.0 < Y < 0.0) or (3.0 < X < 19.0 and 1.0 < Y < 15.0) or (Y < -18.0 and X > -7.0):
        return 2
    if abs(X - CX) < 0.35 and Y < shore(X) - 1.0:
        return 4
    return 3


land = ground_tile(lambda x, y: max(gh(*plan_of(x, y)), WL) * S, [M['coRiver'], M['coShore'], M['coGrass'], M['coCobble'], M['coGutter']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring(x, y, r, n=16):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ------------------------------------------------------------------ the Calle de los Suspiros: its houses on both sides, lanterns
def casa(xf, y0, y1, nx, depth, h, paint, tiled):
    """A low colonial house whose front at x = xf faces (nx, 0): a plinth, its door and barred, shuttered
    windows, a tiled hip roof or a flat roof behind a cornice; windows on its back too."""
    x0, x1 = sorted((xf, xf - nx * depth))
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(paint, x0, y0, x1, y1, -0.2, h)
    K.band('stone', outline, -0.2, 0.55, 0.06)
    if tiled:
        K.cornice('trim', outline, h - 0.1, out=0.15, h=0.25)
        K.hip('tile', x0, y0, x1, y1, h + 0.1, 1.7, over=0.35)
    else:
        K.cornice('trim', outline, h, out=0.22, h=0.35)
        K.box('flat', x0, y0, x1, y1, h + 0.35, h + 0.5)
        for a0, b0, a1, b1 in ((x0, y0, x1, y0 + 0.3), (x0, y1 - 0.3, x1, y1), (x0, y0, x0 + 0.3, y1), (x1 - 0.3, y0, x1, y1)):
            K.box(paint, a0, b0, a1, b1, h + 0.35, h + 0.95)
            K.box('trim', a0 - 0.04, b0 - 0.04, a1 + 0.04, b1 + 0.04, h + 0.95, h + 1.05)
    n = max(2, int((y1 - y0) / 2.0))
    door = rng.randrange(n)
    for k in range(n):
        y = y0 + (y1 - y0) * (k + 0.5) / n
        if k == door:
            K.window(xf, y, 0.15, 1.1, 2.45, nx, 0.0, frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(xf, y, 1.0, 0.95, 1.55, nx, 0.0, frame='trim', glass='shutter', bars=True)
        if k % 2 == 0:
            K.window(xf - nx * depth, y, 1.1, 0.85, 1.35, -nx, 0.0, frame='trim', glass='shutter', bars=False)


PAINT = iter([0, 1, 2, 3, 4, 5, 3, 0, 2, 5, 1, 4, 0, 2, 3, 1, 5, 4, 2, 0, 1, 3])
for nx, xf in ((1.0, CX - 2.5), (-1.0, CX + 2.5)):
    y = -19.0 if nx > 0 else -17.5
    while y < 15.0:
        L = min(rng.uniform(4.5, 7.0), 16.5 - y)
        casa(xf, y, y + L, nx, 6.5, rng.uniform(4.2, 5.3), f'paint{next(PAINT)}', rng.random() < 0.5)
        y += L
for x, y in ((CX - 2.35, -8.0), (CX + 2.35, 4.0), (CX - 2.35, 11.5)):
    K.lamp(x, y, h=3.6, role='iron')

# ------------------------------------------------------------------ the convent's ruined walls, jagged, with their window voids
def ruin(ax, ay, bx, by, t, hfun, gap=(-1.0, -1.0)):
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    bm = K.bm('stone')
    n = max(1, round(L * 2))
    for i in range(n):
        ta, tb = L * i / n, L * (i + 1) / n
        if gap[0] < (ta + tb) / 2 < gap[1]:
            continue
        rings = []
        for s in (ta, tb):
            h = max(1.0, hfun(s))
            px, py = ax + ux * s, ay + uy * s
            rings.append([bm.verts.new(PL.p(px + uy * off, py - ux * off, z)) for off, z in ((-t / 2, -0.3), (t / 2, -0.3), (t / 2, h), (-t / 2, h))])
        add_prism(bm, rings[0], rings[1])


north = lambda s: 4.8 + 2.0 * math.sin(0.5 * s) + 0.8 * math.sin(1.7 * s)
ruin(3.0, 15.0, 19.0, 15.0, 1.1, north)
ruin(3.0, 1.0, 3.0, 15.0, 1.1, lambda s: 3.4 + 1.5 * math.sin(0.6 * s + 1.0) + 0.5 * math.sin(1.9 * s))
ruin(19.0, 1.0, 19.0, 15.0, 1.1, lambda s: 4.6 + 1.2 * math.sin(0.4 * s) + 0.6 * math.sin(1.5 * s + 2.0), gap=(6.0, 8.5))
ruin(3.0, 1.0, 19.0, 1.0, 1.1, lambda s: 2.0 + 0.8 * math.sin(0.9 * s) + 0.4 * math.sin(2.3 * s), gap=(5.0, 9.0))
for s in (3.0, 7.5, 12.5):
    if north(s) > 5.0:
        for ny in (-1.0, 1.0):
            K.opening('shade', 3.0 + s, 15.0 + ny * 0.55, 2.0, 1.2, 2.3, 0.0, ny, 'round', 0.3)
for k, (x, y, w, d, h) in enumerate(((6.0, 4.5, 1.2, 0.8, 0.6), (16.5, 12.0, 0.9, 1.1, 0.5), (8.5, 12.8, 1.4, 0.7, 0.45))):
    K.box('stone', x - w / 2, y - d / 2, x + w / 2, y + d / 2, -0.1, h)

# ------------------------------------------------------------------ the lighthouse: its white shaft, gallery, railing, lantern and cap
FX, FY = 12.0, 9.0
lathe('faro', M['coWhite'], [(2.4 * S, 0.0), (2.4 * S, 1.0 * S), (2.05 * S, 1.0 * S), (1.7 * S, 24.0 * S), (0.0, 24.0 * S)], PL.p(FX, FY, -0.2), segs=40)
lathe('faroBase', M['coWhite'], [(2.55 * S, 0.0), (2.55 * S, 0.25 * S), (0.0, 0.25 * S)], PL.p(FX, FY, 0.9), segs=40)
lathe('faroCorbel', M['coWhite'], [(1.7 * S, 0.0), (2.55 * S, 0.7 * S), (2.55 * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(FX, FY, 23.5), segs=40)
K.parapet(ring(FX, FY, 2.4, 20), 24.5, closed=True, h=1.0, spacing=0.3, role='iron')
cylinder('faroLanternFoot', M['coIron'], 1.3 * S, 0.6 * S, PL.p(FX, FY, 24.5), segs=24)
cylinder('faroLantern', M['coLantern'], 1.18 * S, 2.0 * S, PL.p(FX, FY, 25.1), segs=24)
for k in range(8):
    a = 2 * math.pi * k / 8
    bar(f'faroMullion{k}', M['coIron'], PL.p(FX + 1.2 * math.cos(a), FY + 1.2 * math.sin(a), 25.1), PL.p(FX + 1.2 * math.cos(a), FY + 1.2 * math.sin(a), 27.1), 0.08 * S)
lathe('faroCap', M['coIron'], [(1.42 * S, 0.0), (1.32 * S, 0.3 * S), (0.85 * S, 0.9 * S), (0.2 * S, 1.2 * S), (0.0, 1.25 * S)], PL.p(FX, FY, 27.1), segs=24)
bar('faroFinial', M['coIron'], PL.p(FX, FY, 28.3), PL.p(FX, FY, 29.3), 0.12 * S)
for k, z in enumerate((5.0, 10.0, 15.0, 20.0)):
    a = -1.35 - 0.45 * (k % 2)
    r = 2.05 - 0.35 * z / 24.0
    K.window(FX + r * math.cos(a), FY + r * math.sin(a), z, 0.65, 1.2, math.cos(a), math.sin(a), frame='trim', glass='glass', sill=False, bars=False)
K.window(FX + 2.3 * math.cos(-1.6), FY + 2.3 * math.sin(-1.6), 1.15, 1.0, 2.1, math.cos(-1.6), math.sin(-1.6), frame='trim', glass='door', sill=False, bars=False)

# ------------------------------------------------------------------ the Portón de Campo in the town wall, the drawbridge over the moat
GX = 8.0
K.box('stone', -6.0, -18.0, 20.0, -16.0, -0.3, 5.0)
K.box('stone', -6.2, -18.2, 20.2, -15.8, 5.0, 5.3)
for x in (GX - 2.4, GX + 1.7):
    K.box('dressed', x, -18.5, x + 0.7, -18.0, -0.3, 5.6)
K.box('dressed', GX - 2.7, -18.7, GX + 2.7, -18.0, 5.6, 6.2)
K.relief('dressed', GX, -18.0, 0.0, -1.0, 0.0, 0.55, [(-2.5, 6.2), (2.5, 6.2), (0.0, 7.3)])
K.portal(GX, -18.5, 0.0, 2.8, 3.8, 0.0, -1.0, orders=1, shape='round', frame='dressed', inner='shade', door='shade')
K.box('wood', GX - 1.4, -23.3, GX + 1.4, -18.5, -0.1, 0.12)
for sx in (-1, 1):
    bar(f'chain{sx:+d}', M['coIron'], PL.p(GX + sx * 1.25, -23.0, 0.12), PL.p(GX + sx * 1.55, -18.6, 5.1), 0.08 * S)

# ------------------------------------------------------------------ the plaza's plane trees, people
for k, (x, y) in enumerate(((-6.5, -12.0), (-1.0, -1.5), (-6.0, -2.0), (-1.0, -12.5), (-11.0, -22.0))):
    p = PL.p(x, y, 0.0)
    tree(f'plane{k}', p.x, p.y, h=8.5 * S, r=2.5 * S, z=p.z, mat='leaf')
K.people([(CX + 0.6, -10.0), (CX - 0.8, 1.5), (CX + 0.9, 9.0), (CX - 0.5, -18.0), (-3.0, -8.0), (-4.5, -6.5), (10.0, 4.0), (7.0, 11.5),
          (GX + 0.3, -21.0, 0.12), (2.0, -25.0), (12.0, -25.5), (-10.0, -14.5), (-14.0, -24.0)], PL.people_scale(), seed=1680)
roles = {f'paint{k}': M[f'coPaint{k}'] for k in range(len(PAINTS))}
roles.update({'trim': M['coTrim'], 'stone': M['coStone'], 'dressed': M['coDressed'], 'tile': M['coTile'], 'iron': M['coIron'], 'shade': M['shadow'],
              'door': M['coDoor'], 'shutter': M['coShutter'], 'glass': M['coLantern'], 'wood': M['coWood'], 'dark': M['shadow'], 'lampGlass': M['coLampGlass'], 'flat': M['coFlat']})
K.build(roles)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('colonia')
