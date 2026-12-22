# Holašovice, South Bohemia, Czechia, in the high-quality look (hq.py, parts.py), laid out in metres: the
# farming village round its long green. The farmhouses turn their gables to the green, each gable in the
# South Bohemian folk baroque: its curving outline of scrolls and steps edged in white, pilaster strips,
# cornice bands, little attic windows and a niche, the walls in white, ochre, pink, green and blue; the
# white-framed windows below; between the houses the farmyard walls with their great round-arched gates,
# wooden doors and little side doors under curving crests; steep tiled roofs running back, chimneys.
# On the green the chapel of St John of Nepomuk with its own scrolled gable and the bell turret on its
# roof, the pond, lindens, the lane round the green, a wayside cross, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P holasovice.py -- holasovice-1024.png 1024 holasovice.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1840)
PL = Plan(0.048, origin=(0.0, 8.0))
S = PL.S

PAINTS = ['#f2efe6', '#ead08a', '#e8b9a8', '#b9cfa2', '#b4c8d8', '#efd9b0']
for k, c in enumerate(PAINTS):
    M[f'hoPaint{k}'] = cavity(material(f'hoPaint{k}', c, 0.75, vary=c, vary_scale=14, bump=0.08, bump_scale=220), 0.02, 0.5)
M['hoWhite'] = cavity(material('hoWhite', '#f7f5ef', 0.6, vary='#efece4', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['hoTile'] = cavity(banded(material('hoTile', '#a8553a', 0.75, vary='#97492f', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.28 * S), strength=0.35), 0.02, 0.5)
M['hoStone'] = cavity(rubble('hoStone', '#a59d8e', '#857d70', 0.6, 0.35, S, vary='#988f80'), 0.03, 0.45)
M['hoWood'] = cavity(banded(material('hoWood', '#6b4a2e', 0.75, vary='#5c3f27', vary_scale=30), 'X', 0.314 / (0.18 * S), strength=0.3), 0.02, 0.5)
M['hoGlass'] = material('hoGlass', '#3e4b55', 0.3, vary='#4a5966', vary_scale=4)
M['hoGrass'] = material('hoGrass', '#79a650', 0.9, vary='#6a9545', vary_scale=12, bump=0.3, bump_scale=200)
M['hoLane'] = material('hoLane', '#b9ad95', 0.95, vary='#ab9f87', vary_scale=14, bump=0.3, bump_scale=200)
M['hoPond'] = material('hoPond', '#4f7f86', 0.06, vary='#5a8c90', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['hoBank'] = material('hoBank', '#6f8a4a', 0.95, vary='#617d3f', vary_scale=10)
M['hoIron'] = material('hoIron', '#2e3134', 0.5, metallic=0.6)
M['hoCopper'] = cavity(material('hoCopper', '#5f8a78', 0.55, vary='#6b9784', vary_scale=10, metallic=0.3), 0.02, 0.5)

GY = 11.0                                   # the back row's gable fronts
POND = (-11.0, -15.0, 6.0, 3.2)
WL = -0.5

# the gable's half outline, (u from the middle, z), from the eaves to the top
HALF = [(3.5, 3.6), (3.0, 3.9), (3.15, 4.4), (2.8, 4.85), (2.45, 4.65), (2.25, 5.4), (2.55, 5.9), (2.05, 6.45), (1.65, 6.3), (1.55, 7.15),
        (1.85, 7.6), (1.25, 8.3), (0.85, 8.2), (0.75, 9.0), (0.38, 9.45), (0.0, 9.55)]


# ------------------------------------------------------------------ the ground: the green, the lane round it, the pond
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pond_t(X, Y):
    px, py, rx, ry = POND
    return math.hypot((X - px) / rx, (Y - py) / ry)


def gh(X, Y):
    t = pond_t(X, Y)
    return -1.0 * (1.0 - t * t) if t < 1.0 else 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    t = pond_t(X, Y)
    if t < 1.0:
        return 2 if gh(X, Y) <= WL + 0.01 else 3
    if 8.0 < Y < GY or -9.5 < Y < -6.0 or (abs(X) > 20.5 and -9.5 < Y < GY) or (abs(X - 6.0) < 1.0 and -6.0 < Y < -2.0):
        return 1
    return 0


land = ground_tile(lambda x, y: max(gh(*plan_of(x, y)), WL) * S, [M['hoGrass'], M['hoLane'], M['hoPond'], M['hoBank']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def gable_outline(w, scale=1.0):
    """The scrolled gable's whole outline as (u, z) points round from the left foot, for a front w wide."""
    k = w / 7.0
    half = [(u * k * scale, 3.6 + (z - 3.6) * scale) for u, z in HALF]
    return [(-w / 2 * scale, -0.2)] + [(-u, z) for u, z in half] + [(u, z) for u, z in reversed(half[:-1])] + [(w / 2 * scale, -0.2)]


def farmhouse(xc, y, w, depth, nx, ny, paint):
    """A farmhouse whose scrolled gable at (xc, y) faces (nx, ny): its body, roof, gable and windows."""
    tx, ty = -ny, nx                                       # along the front
    corners = [(xc + tx * s * w / 2 - nx * d, y + ty * s * w / 2 - ny * d) for s, d in ((-1, 0.0), (1, 0.0), (1, depth), (-1, depth))]
    xs, ys = [c[0] for c in corners], [c[1] for c in corners]
    K.box('white', min(xs), min(ys), max(xs), max(ys), -0.2, 3.6)
    K.band('stone', [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))], -0.2, 0.5, 0.05)
    if ny != 0.0:
        K.prism_y('tile', min(ys) + 0.2, max(ys) + 0.4, coursed_profile(min(xs) - 0.35, max(xs) + 0.35, 3.5, xc, 9.0, 16, lip=0.08))
    else:
        K.prism_x('tile', min(xs) - 0.4, max(xs) - 0.2, coursed_profile(min(ys) - 0.35, max(ys) + 0.35, 3.5, y, 9.0, 16, lip=0.08))
    K.chimney(xc + 0.8 * tx - nx * depth * 0.6, y + 0.8 * ty - ny * depth * 0.6, 8.0, 2.0, w=0.7, role='white', cap='stone')
    K.relief('white', xc, y, nx, ny, -0.35, 0.12, gable_outline(w, 1.035))
    K.relief(paint, xc, y, nx, ny, -0.3, 0.2, gable_outline(w))
    for zb in (3.55, 6.1):                                 # cornice bands across the gable
        half = max(u for u, z in gable_outline(w) if z <= zb + 0.4)
        K.relief('white', xc, y, nx, ny, 0.15, 0.32, [(-half + 0.1, zb), (half - 0.1, zb), (half - 0.1, zb + 0.28), (-half + 0.1, zb + 0.28)])
    for u in (-0.42 * w, 0.42 * w, -0.2 * w, 0.2 * w):  # pilaster strips
        top = 5.95 if abs(u) > 0.3 * w else 8.0
        K.relief('white', xc + tx * u, y + ty * u, nx, ny, 0.15, 0.3, [(-0.17, 3.85), (0.17, 3.85), (0.17, top), (-0.17, top)])
    for u in (-0.31 * w, 0.31 * w):
        K.window(xc + tx * u, y + ty * u, 4.5, 0.5, 0.75, nx, ny, shape='rect', frame='white', glass='glass', sill=False, bars=False, depth=0.25)
    K.opening('shade', xc, y, 6.65, 0.55, 0.95, nx, ny, 'round', 0.3)
    K.relief('white', xc, y, nx, ny, 0.15, 0.3, [(-0.5, 7.7), (0.5, 7.7), (0.0, 8.05)])
    for u in (-0.3 * w, 0.0, 0.3 * w):                    # the windows below, white framed
        K.window(xc + tx * u, y + ty * u, 1.1, 0.85, 1.3, nx, ny, shape='rect', frame='white', glass='glass', sill=True, bars=False)


def gateway(xa, ya, xb, yb, nx, ny, paint):
    """The farmyard wall between two houses: the great round-arched gate, the little door, the curving crest."""
    L = math.hypot(xb - xa, yb - ya)
    tx, ty = (xb - xa) / L, (yb - ya) / L
    xc, yc = (xa + xb) / 2, (ya + yb) / 2
    xs, ys = (xa, xb, xa - nx * 0.6, xb - nx * 0.6), (ya, yb, ya - ny * 0.6, yb - ny * 0.6)
    K.box(paint, min(xs), min(ys), max(xs), max(ys), -0.2, 3.4)
    K.box('tile', min(xs) - 0.1 * abs(nx), min(ys) - 0.1 * abs(ny), max(xs) + 0.1 * abs(nx), max(ys) + 0.1 * abs(ny), 3.4, 3.6)
    crest = [(-1.9, 3.3), (-1.6, 3.9), (-1.2, 3.75), (-0.9, 4.45), (-0.45, 4.35), (0.0, 4.85), (0.45, 4.35), (0.9, 4.45), (1.2, 3.75), (1.6, 3.9), (1.9, 3.3)]
    gx, gy = xc - tx * 0.6, yc - ty * 0.6
    K.relief('white', gx, gy, nx, ny, -0.3, 0.12, [(u * 1.05, 3.3 + (z - 3.3) * 1.06) for u, z in crest])
    K.relief(paint, gx, gy, nx, ny, -0.25, 0.2, crest)
    K.portal(gx, gy, 0.0, 2.8, 2.9, nx, ny, orders=1, shape='round', frame='white', inner='shade', door='wood')
    dx, dy = xc + tx * 1.7, yc + ty * 1.7
    K.window(dx, dy, 0.05, 0.85, 2.0, nx, ny, shape='rect', frame='white', glass='wood', sill=False, bars=False)


# ------------------------------------------------------------------ the farmsteads: the back row facing the green, one at each end
x = -24.0
for k in range(4):
    paint = f'paint{(k * 2 + 1) % len(PAINTS)}'
    farmhouse(x + 3.6, GY, 7.2, 10.0, 0.0, -1.0, paint)
    gateway(x + 7.2, GY, x + 12.0, GY, 0.0, -1.0, f'paint{(k * 2 + 2) % len(PAINTS)}')
    x += 12.0
for sx, paint in ((-1, 'paint4'), (1, 'paint2')):
    farmhouse(sx * 23.0, 2.5, 7.0, 6.0, -sx, 0.0, paint)
    gateway(sx * 23.0, 6.0, sx * 23.0, 10.5, -sx, 0.0, 'paint0')

# ------------------------------------------------------------------ the chapel of St John of Nepomuk, its bell turret
CXc, CYc = 6.0, -2.0
K.box('white', CXc - 2.6, CYc, CXc + 2.6, CYc + 7.0, -0.2, 4.6)
K.band('stone', [(CXc - 2.6, CYc), (CXc + 2.6, CYc), (CXc + 2.6, CYc + 7.0), (CXc - 2.6, CYc + 7.0)], -0.2, 0.5, 0.05)
K.cornice('white', [(CXc - 2.6, CYc), (CXc + 2.6, CYc), (CXc + 2.6, CYc + 7.0), (CXc - 2.6, CYc + 7.0)], 4.6, out=0.2, h=0.3)
K.prism_y('tile', CYc + 0.2, CYc + 7.3, coursed_profile(CXc - 2.95, CXc + 2.95, 4.8, CXc, 8.0, 10, lip=0.07))
K.apse(CXc, CYc + 7.0, 2.2, 4.4, 1.8, 90.0, wall='white', roof='tile', trim='white', recess='shade')
K.relief('white', CXc, CYc, 0.0, -1.0, -0.35, 0.12, gable_outline(5.2, 1.04))
K.relief('paint1', CXc, CYc, 0.0, -1.0, -0.3, 0.2, gable_outline(5.2))
K.portal(CXc, CYc, 0.0, 1.5, 2.7, 0.0, -1.0, orders=1, shape='round', frame='white', inner='shade', door='wood')
K.window(CXc, CYc, 5.2, 0.6, 1.0, 0.0, -1.0, shape='round', frame='white', glass='glass', sill=False, bars=False)
for y in (CYc + 2.0, CYc + 5.0):
    K.window(CXc - 2.6, y, 1.6, 0.8, 1.9, -1.0, 0.0, shape='round', frame='white', glass='glass', sill=True, bars=False)
    K.window(CXc + 2.6, y, 1.6, 0.8, 1.9, 1.0, 0.0, shape='round', frame='white', glass='glass', sill=True, bars=False)
K.box('white', CXc - 0.8, CYc + 1.6, CXc + 0.8, CYc + 3.2, 7.0, 9.6)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    K.opening('shade', CXc + nx * 0.8, CYc + 2.4 + ny * 0.8, 8.3, 0.5, 0.9, nx, ny, 'round', 0.25)
lathe('chapelCap', M['hoCopper'], [(1.05 * S, 0.0), (1.1 * S, 0.3 * S), (0.75 * S, 0.9 * S), (0.2 * S, 1.6 * S), (0.35 * S, 1.9 * S), (0.1 * S, 2.4 * S), (0.0, 3.0 * S)],
      PL.p(CXc, CYc + 2.4, 9.6), segs=16)
bar('chapelCross', M['hoIron'], PL.p(CXc, CYc + 2.4, 12.5), PL.p(CXc, CYc + 2.4, 13.4), 0.08 * S)

# ------------------------------------------------------------------ lindens, the wayside cross, people
for k, (x, y) in enumerate(((-3.0, 2.0), (15.0, 3.0), (-16.0, 3.0), (13.0, -4.5), (-19.0, -12.0), (15.0, -14.0), (2.0, -16.0))):
    p = PL.p(x, y, 0.0)
    tree(f'linden{k}', p.x, p.y, h=rng.uniform(7.5, 9.0) * S, r=rng.uniform(2.4, 3.0) * S, z=p.z, mat='leaf')
K.box('stone', -2.4, -12.0, -1.6, -11.2, 0.0, 0.6)
bar('crossPost', M['hoIron'], PL.p(-2.0, -11.6, 0.6), PL.p(-2.0, -11.6, 3.2), 0.12 * S)
bar('crossArm', M['hoIron'], PL.p(-2.6, -11.6, 2.5), PL.p(-1.4, -11.6, 2.5), 0.1 * S)
K.people([(-10.0, 9.5), (2.0, 9.6), (14.0, 9.4), (-4.0, -8.0), (9.0, -7.5), (6.3, -4.5), (-17.0, -7.0), (19.5, 1.0), (-5.0, -14.0)], PL.people_scale(), seed=1840)
roles = {f'paint{k}': M[f'hoPaint{k}'] for k in range(len(PAINTS))}
roles.update({'white': M['hoWhite'], 'tile': M['hoTile'], 'stone': M['hoStone'], 'wood': M['hoWood'], 'glass': M['hoGlass'], 'shade': M['shadow'],
              'trim': M['hoWhite'], 'door': M['hoWood'], 'dark': M['shadow'], 'brick': M['hoWhite']})
K.build(roles)

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('holasovice')
