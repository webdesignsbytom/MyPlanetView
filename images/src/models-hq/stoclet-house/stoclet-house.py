# The Stoclet Palace in the high-quality look (hq.py, parts.py), laid out in metres, drawn smaller and
# closer together than it is, seen from its garden. Josef Hoffmann's house of flat white blocks faced in
# panels of Norwegian marble, every edge, corner and roof line drawn in dark bronze mouldings: the long
# main block with its rows of tall bronze-framed windows and the band between its floors, the two-storey
# bow of the dining room, the lower music-room and service wings, the terrace with its marble parapet
# and steps; above the roofs the stepped stair tower with its tall window, its four bronze figures on the
# corners of the top drawn as simple shapes, holding up the gilt dome of laurel. In front the sunken
# formal garden on its axis: the long pool in its marble kerb, the lawns edged with clipped box, the rows
# of clipped cones and balls, the gravel walks and borders, old trees at the sides, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P stoclet-house.py -- stoclet-house-1024.png 1024 stoclet-house.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(-1.0, 1.0))
S = PL.S
M['stMarble'] = cavity(ashlar('stMarble', '#f3f1ea', '#e6e3db', '#eeebe3', 1.4, 2.6, S, rough=0.4), 0.02, 0.35)
M['stBronze'] = cavity(material('stBronze', '#5b4a2f', 0.4, vary='#4f4029', vary_scale=10, metallic=0.5), 0.02, 0.4)
M['stGilt'] = material('stGilt', '#b49a52', 0.35, vary='#c4aa60', vary_scale=20, metallic=0.6, bump=0.4, bump_scale=200)
M['stHedge'] = material('stHedge', '#3f6e34', 0.85, vary='#4a7a3d', vary_scale=14, bump=0.35, bump_scale=200)
M['stTopiary'] = material('stTopiary', '#345f2c', 0.85, vary='#3f6b35', vary_scale=14, bump=0.35, bump_scale=200)
M['stPool'] = material('stPool', '#4a8fa4', 0.08, vary='#559aae', vary_scale=6, bump=0.15, bump_scale=40)
M['stTerrace'] = cavity(ashlar('stTerrace', '#e3ddd0', '#f1ede5', '#dbd5c7', 1.2, 1.2, S), 0.02, 0.4)
M['stBorder'] = material('stBorder', '#8f62b8', 0.8, vary='#e2b93a', vary_scale=30, bump=0.4, bump_scale=300)
Z0 = 0.05
MB = (-16.0, 3.0, 10.0, 14.0)                      # the main block
H1 = 12.6
WEST = (-21.0, 5.0, -16.0, 12.0)                   # the music-room wing
EAST = (10.0, 4.0, 18.0, 13.0)                     # the service wing
BOW = (-3.0, 3.0, 3.4, 9.2)                        # the dining room's bow: centre, radius, height
TW = (-7.5, 11.0)                                  # the stair tower
TZ = 0.9                                           # the terrace
GD = (-16.0, -20.0, 10.0, -4.0)                    # the sunken garden
GZ = -0.45                                         # its floor
POOL = (-5.5, -17.0, -0.5, -6.0)
LAWNS = ((-14.0, -18.5, -6.5, -5.5), (0.5, -18.5, 8.0, -5.5))


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def height(x, y):
    """Level round the house; the garden parterre sunk half a metre below it."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    inside = min(mx - GD[0], GD[2] - mx, my - GD[1], GD[3] - my)
    return (Z0 + (GZ - Z0) * smooth((inside + 0.2) / 0.6)) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if any(x0 < mx < x1 and y0 < my < y1 for x0, y0, x1, y1 in LAWNS):
        return 0
    if GD[0] - 0.8 < mx < GD[2] + 0.8 and GD[1] - 0.8 < my < GD[3] + 0.8:
        return 1
    if abs(mx - BOW[0]) < 1.6 and GD[3] < my < 0.0:
        return 1
    return 0


land = ground_tile(height, [M['lawn'], M['gravel']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def block(x0, y0, x1, y1, z0, z1):
    """A white marble block, every edge in bronze."""
    K.box('marble', x0, y0, x1, y1, z0, z1)
    for cx, cy in rect(x0, y0, x1, y1):
        K.box('bronze', cx - 0.13, cy - 0.13, cx + 0.13, cy + 0.13, z0, z1 + 0.05)
    K.band('bronze', rect(x0, y0, x1, y1), z1 - 0.25, z1 + 0.08, 0.1)
    K.band('bronze', rect(x0, y0, x1, y1), z0, z0 + 0.3, 0.1)


def windows(a, b, n, z, w, h):
    """n bronze-framed windows spread along a wall from a to b, its normal to the right of that line."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = (b[1] - a[1]) / length, -(b[0] - a[0]) / length
    for k in range(n):
        t = (k + 0.5) / n
        K.window(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z, w, h, nx, ny, 'rect', frame='bronze', glass='glass', sill=False)


# ------------------------------------------------------------------ the house
x0, y0, x1, y1 = MB
block(x0, y0, x1, y1, -0.3, H1)
K.band('bronze', rect(*MB), 5.9, 6.15, 0.08)
K.band('bronze', rect(*MB), 10.6, 10.85, 0.08)
windows((x0, y0), (BOW[0] - BOW[2] - 0.4, y0), 4, TZ + 0.4, 1.4, 3.6)
windows((BOW[0] + BOW[2] + 0.4, y0), (x1, y0), 4, TZ + 0.4, 1.4, 3.6)
windows((x0, y0), (x1, y0), 10, 6.7, 1.2, 3.0)
windows((x0, y0), (x1, y0), 14, 11.0, 0.8, 0.9)
block(*WEST, -0.3, 8.0)
windows((WEST[0], WEST[1]), (WEST[2], WEST[1]), 2, TZ + 0.4, 1.3, 4.8)
windows((WEST[0], WEST[3]), (WEST[0], WEST[1]), 3, TZ + 0.4, 1.3, 4.8)
block(*EAST, -0.3, 9.0)
windows((EAST[0], EAST[1]), (EAST[2], EAST[1]), 3, 1.0, 1.2, 2.6)
windows((EAST[0], EAST[1]), (EAST[2], EAST[1]), 3, 5.4, 1.2, 2.4)
# the bow of the dining room
bx, by, br, bh = BOW
arc = [(bx + br * math.cos(a), by + br * math.sin(a)) for a in (math.pi + math.pi * k / 16 for k in range(17))]
outline = arc + [(bx + br, by + 0.3), (bx - br, by + 0.3)]
K.solid('marble', outline, -0.3, bh)
K.band('bronze', outline, bh - 0.25, bh + 0.08, 0.1)
K.band('bronze', outline, 5.9, 6.15, 0.08)
for k in range(1, 8):
    a = math.pi + math.pi * k / 8
    c, s = math.cos(a), math.sin(a)
    K.relief('bronze', bx + br * c, by + br * s, c, s, -0.1, 0.12, [(-0.12, TZ), (0.12, TZ), (0.12, bh), (-0.12, bh)])
for k in range(8):
    a = math.pi + math.pi * (k + 0.5) / 8
    c, s = math.cos(a), math.sin(a)
    for z, h in ((TZ + 0.4, 4.0), (6.6, 2.0)):
        K.window(bx + br * c, by + br * s, z, 0.85, h, c, s, 'rect', frame='bronze', glass='glass', sill=False, bars=False)
for k in range(13):
    a = math.pi + math.pi * k / 12
    K.box('bronze', bx + (br - 0.05) * math.cos(a) - 0.05, by + (br - 0.05) * math.sin(a) - 0.05, bx + (br - 0.05) * math.cos(a) + 0.05,
          by + (br - 0.05) * math.sin(a) + 0.05, bh, bh + 0.95)
tube('bowRail', M['stBronze'], [PL.p(bx + (br - 0.05) * math.cos(a), by + (br - 0.05) * math.sin(a), bh + 0.95).to_tuple()
                                for a in (math.pi + math.pi * k / 24 for k in range(25))], 0.05 * S)
# the terrace, its parapet and steps
K.box('terrace', x0, -1.5, x1, y0, -0.3, TZ)
for xa, xb in ((x0, BOW[0] - 1.6), (BOW[0] + 1.6, x1)):
    K.box('marble', xa, -1.5, xb, -1.1, TZ, TZ + 0.9)
    K.box('bronze', xa - 0.05, -1.55, xb + 0.05, -1.05, TZ + 0.9, TZ + 1.0)
for k in range(4):
    K.box('terrace', BOW[0] - 1.6, -1.5 - 0.45 * (k + 1), BOW[0] + 1.6, -1.5 - 0.45 * k, GZ - 0.3, TZ - (TZ - GZ) * (k + 1) / 4)
# the stair tower, stepping in as it rises, its figures and dome of laurel
tx, ty = TW
z = -0.3
for hw, top in ((2.8, H1 + 4.6), (2.3, H1 + 7.8), (1.85, H1 + 10.3), (1.45, H1 + 12.2)):
    block(tx - hw, ty - hw, tx + hw, ty + hw, z, top)
    z = top
K.window(tx, ty - 2.8, H1 + 0.6, 0.9, 3.4, 0.0, -1.0, 'rect', frame='bronze', glass='glass', sill=False)
K.window(tx - 2.8, ty, H1 + 0.6, 0.9, 3.4, -1.0, 0.0, 'rect', frame='bronze', glass='glass', sill=False)
for k in range(3):
    u = (k - 1) * 0.9
    K.relief('bronze', tx + u, ty - 2.3, 0.0, -1.0, -0.1, 0.14, [(-0.1, H1 + 4.6), (0.1, H1 + 4.6), (0.1, H1 + 7.6), (-0.1, H1 + 7.6)])
zt = z
for sx in (-1, 1):
    for sy in (-1, 1):
        fx, fy = tx + sx * 1.05, ty + sy * 1.05
        cylinder(f'figure{sx}{sy}', M['stBronze'], 0.34 * S, 1.9 * S, PL.p(fx, fy, zt), segs=12, r2=0.26 * S)
        K.blob('bronze', fx, fy, zt + 2.15, 0.24, 1.15)
        bar(f'figureArms{sx}{sy}', M['stBronze'], PL.p(fx, fy, zt + 1.75), PL.p(tx + sx * 0.75, ty + sy * 0.75, zt + 2.65), 0.16 * S)
lathe('laurelCore', M['stGilt'], [(0.0, 0.0), (1.2 * S, 0.0), (1.15 * S, 0.5 * S), (0.85 * S, 1.05 * S), (0.4 * S, 1.35 * S), (0.0, 1.42 * S)],
      PL.p(tx, ty, zt + 2.5), segs=24, smooth=True)
rnd = random.Random(1911)
for k in range(90):
    a, e = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.05, 1.45)
    r = 1.22 * math.cos(e)
    K.blob('laurel', tx + r * math.cos(a), ty + r * math.sin(a), zt + 2.5 + 1.3 * math.sin(e), rnd.uniform(0.14, 0.2), 0.8)

# ------------------------------------------------------------------ the formal garden
K.box('marble', POOL[0] - 0.45, POOL[1] - 0.45, POOL[2] + 0.45, POOL[3] + 0.45, GZ - 0.4, GZ + 0.35)
K.box('pool', *POOL, GZ - 0.3, GZ + 0.4)
for lx0, ly0, lx1, ly1 in LAWNS:
    for hx0, hy0, hx1, hy1 in ((lx0, ly0, lx1, ly0 + 0.6), (lx0, ly1 - 0.6, lx1, ly1), (lx0, ly0 + 0.6, lx0 + 0.6, ly1 - 0.6),
                               (lx1 - 0.6, ly0 + 0.6, lx1, ly1 - 0.6)):
        K.box('hedge', hx0, hy0, hx1, hy1, GZ - 0.2, GZ + 0.65)
    for k in range(5):
        y = ly0 + 1.5 + (ly1 - ly0 - 3.0) * k / 4
        for x in (lx0 - 1.1, lx1 + 1.1):
            cylinder(f'coneStem{x:.0f}{k}', M['trunk'], 0.1 * S, 0.8 * S, PL.p(x, y, GZ), segs=8)
            lathe(f'cone{x:.0f}{k}', M['stTopiary'], [(0.0, 0.0), (0.75 * S, 0.0), (0.6 * S, 1.2 * S), (0.0, 3.0 * S)], PL.p(x, y, GZ + 0.7), segs=16)
    for k in range(3):
        y = ly0 + 2.5 + (ly1 - ly0 - 5.0) * k / 2
        K.blob('border', (lx0 + lx1) / 2, y, GZ + 0.25, 0.9, 0.35)
for y in (-15.5, -12.0, -8.5):
    for x in (POOL[0] - 1.2, POOL[2] + 1.2):
        K.blob('topiary', x, y, GZ + 0.7, 0.7, 1.0)
        K.box('marble', x - 0.45, y - 0.45, x + 0.45, y + 0.45, GZ - 0.2, GZ + 0.15)

# ------------------------------------------------------------------ old trees and people
for k, (x, y) in enumerate(((-17.0, 15.5), (15.0, 16.0), (-16.5, -15.0), (13.5, -13.0))):
    tree(f'tree{k}', *PL.xy(x, y), h=rnd.uniform(9.0, 11.0) * S, r=rnd.uniform(2.1, 2.3) * S, mat=('leaf', 'leafDark')[k % 2], z=PL.p(0, 0, Z0).z)
SPOTS = [(-9.0, -0.5, TZ), (4.5, -0.3, TZ), (-3.0, -4.5, GZ), (-6.5, -19.5, GZ), (2.0, -19.6, GZ), (9.0, -11.0, GZ)]
K.people(SPOTS, PL.people_scale(), seed=1911)
K.build({'marble': M['stMarble'], 'bronze': M['stBronze'], 'glass': M['glass'], 'terrace': M['stTerrace'], 'pool': M['stPool'], 'hedge': M['stHedge'],
         'topiary': M['stTopiary'], 'border': M['stBorder'], 'laurel': M['stGilt']})

# turned so the garden front and its axis look towards the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('stoclet-house')
