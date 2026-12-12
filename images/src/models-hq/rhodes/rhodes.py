# The Palace of the Grand Master of the Knights of St John in Rhodes in the high-quality look (hq.py), laid
# out in metres: the great square palace of honey-coloured stone round its courtyard, its gate deep between
# the two massive horseshoe towers with their corbelled battlements, the square towers at its corners, rows
# of stone-framed cross windows, the cornice and the merlons round its roofs; in the courtyard the arcades
# along the ground floor and the pointed windows above; in front Kleovoulou Square's paving with its big
# shade trees and palms, lawns at the sides, and visitors.
# Run: blender -b --factory-startup -P rhodes.py -- rhodes-1024.png 1024 rhodes.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1309)
S = 0.0178              # metres to the tile's units
CY0 = 4.0               # the plan's middle
Z0 = G + 0.002
RC = (PLINTH_R - 0.04) / S

M['rhStone'] = cavity(ashlar('rhStone', '#d6b684', '#c2a272', '#cfad7a', 1.2, 0.55, S), 0.02, 0.5)
M['rhTower'] = cavity(ashlar('rhTower', '#cfae7b', '#ba9a68', '#c7a571', 1.1, 0.5, S), 0.02, 0.5)
M['rhFrame'] = material('rhFrame', '#eadbbd', 0.7, vary='#dfcfae', vary_scale=30)
M['rhPave'] = ashlar('rhPave', '#cbbfa6', '#a99c82', '#bfb298', 1.6, 1.1, S, rough=0.8)
M['rhCourt'] = ashlar('rhCourt', '#d9d0bf', '#b4a991', '#ccc2ae', 1.0, 1.0, S, rough=0.8)
M['rhLawn'] = material('rhLawn', '#76a64a', 0.9, vary='#689a40', vary_scale=10, bump=0.3, bump_scale=300)
M['palmTrunk'] = banded(material('rhPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 900.0, strength=0.3)
M['frond'] = material('rhFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)
M['rhDoor'] = material('rhDoor', '#5a3a22', 0.7, vary='#4a2f1b', vary_scale=40)
bpy.data.objects['turf'].data.materials[0] = M['rhPave']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cubes(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BEFORE = set(bpy.data.objects)
BAT = bmesh.new()          # every merlon
TRIM = bmesh.new()         # string courses, cornices, corbels, parapets
WIN, ARCH, SLIT = [], [], []


def win(x, y, z, w, h, nrm, shape='rect', out=0.06):
    c = P(x + nrm[0] * out, y + nrm[1] * out, z)
    WIN.append((c.x, c.y, c.z, w * S, h * S, nrm, shape))


def merlons_along(x0, y0, x1, y1, z, nrm, inset=0.45, w=1.3, gap=2.5):
    """Merlons on a parapet's outer edge, from (x0, y0) to (x1, y1)."""
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    n = max(1, int(L / gap))
    for j in range(n):
        t = (j + 0.5) / n
        x = x0 + (x1 - x0) * t - nrm[0] * inset
        y = y0 + (y1 - y0) * t - nrm[1] * inset
        cubes(BAT, P(x, y, z + 0.75), (w * S, 0.8 * S, 1.5 * S), a)


def crown(x0, x1, y0, y1, z, sides='nsew', corbels=True):
    """A rectangle's top: the cornice over its corbels, the parapet, and merlons on the outer edges named."""
    pts = {'s': ((x0, y0), (x1, y0), (0, -1)), 'n': ((x1, y1), (x0, y1), (0, 1)),
           'w': ((x0, y1), (x0, y0), (-1, 0)), 'e': ((x1, y0), (x1, y1), (1, 0))}
    for side in sides:
        (ax, ay), (bx, by), nrm = pts[side]
        L = math.hypot(bx - ax, by - ay)
        a = math.atan2(by - ay, bx - ax)
        mx, my = (ax + bx) / 2, (ay + by) / 2
        # the cornice, 0.7 m proud, and the parapet over it
        cubes(TRIM, P(mx + nrm[0] * 0.35, my + nrm[1] * 0.35, z - 0.3), ((L + 1.4) * S, 0.7 * S + 0.8 * S, 0.6 * S), a)
        cubes(TRIM, P(mx + nrm[0] * 0.3, my + nrm[1] * 0.3, z + 0.6), ((L + 1.2) * S, 0.8 * S, 1.2 * S), a)
        if corbels:
            n = int(L / 1.6)
            for j in range(n):
                t = -L / 2 + (j + 0.5) * L / n
                cx, cy = mx + math.cos(a) * t + nrm[0] * 0.3, my + math.sin(a) * t + nrm[1] * 0.3
                cubes(TRIM, P(cx, cy, z - 1.05), (0.45 * S, 0.6 * S, 0.9 * S), a)
        merlons_along(ax + nrm[0] * 0.7, ay + nrm[1] * 0.7, bx + nrm[0] * 0.7, by + nrm[1] * 0.7, z + 1.2, nrm)


def course(x0, x1, y0, y1, z, sides='nsew', proud=0.3, h=0.45):
    pts = {'s': ((x0, y0), (x1, y0), (0, -1)), 'n': ((x1, y1), (x0, y1), (0, 1)),
           'w': ((x0, y1), (x0, y0), (-1, 0)), 'e': ((x1, y0), (x1, y1), (1, 0))}
    for side in sides:
        (ax, ay), (bx, by), nrm = pts[side]
        L = math.hypot(bx - ax, by - ay)
        cubes(TRIM, P((ax + bx) / 2 + nrm[0] * proud / 2, (ay + by) / 2 + nrm[1] * proud / 2, z), ((L + proud * 2) * S, proud * S + 0.2 * S, h * S), math.atan2(by - ay, bx - ax))


# ------------------------------------------------------------------ the four ranges round the courtyard
H = 19.0
XO, YF, YB = 38.0, -30.0, 44.0          # the outer walls
XI, YIF, YIB = 22.0, -14.0, 30.0        # the courtyard's walls
for name, (x0, x1, y0, y1) in (('rangeFront', (-XO, XO, YF, YIF)), ('rangeBack', (-XO, XO, YIB, YB)),
                               ('rangeWest', (-XO, -XI, YIF, YIB)), ('rangeEast', (XI, XO, YIF, YIB))):
    block(name, M['rhStone'], x0, x1, y0, y1, -0.5, H)
# a batter round the palace's foot
for side, (x0, x1, y0, y1) in (('s', (-XO, XO, YF - 1.0, YF + 0.5)), ('n', (-XO, XO, YB - 0.5, YB + 1.0)),
                               ('w', (-XO - 1.0, -XO + 0.5, YF, YB)), ('e', (XO - 0.5, XO + 1.0, YF, YB))):
    block(f'batter{side}', M['rhTower'], x0, x1, y0, y1, -0.5, 2.2)
crown(-XO, XO, YF, YB, H)
course(-XO, XO, YF, YB, 9.6)
# the courtyard's own low parapet
for (x0, x1, y0, y1) in ((-XI, XI, YIF, YIF + 0.8), (-XI, XI, YIB - 0.8, YIB), (-XI, -XI + 0.8, YIF, YIB), (XI - 0.8, XI, YIF, YIB)):
    cubes(TRIM, P((x0 + x1) / 2, (y0 + y1) / 2, H + 0.5), ((x1 - x0) * S, (y1 - y0) * S, 1.0 * S))
slab('courtyard', M['rhCourt'], [(x * S, (y - CY0) * S) for x, y in ((-XI, YIF), (XI, YIF), (XI, YIB), (-XI, YIB))], Z0 - 0.001, Z0 + 0.25 * S)

# the square towers at the corners
CORNERS = [(-34.0, -27.0, 12.5, 24.0), (34.0, -27.0, 12.5, 24.0), (-34.5, 40.5, 11.0, 22.5), (34.5, 40.5, 11.0, 22.5)]
for k, (cx, cy, w, h) in enumerate(CORNERS):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - w / 2, cy + w / 2
    block(f'corner{k}', M['rhTower'], x0, x1, y0, y1, -0.5, h)
    block(f'cornerBatter{k}', M['rhTower'], x0 - 0.9, x1 + 0.9, y0 - 0.9, y1 + 0.9, -0.5, 2.8)
    crown(x0, x1, y0, y1, h)
    course(x0, x1, y0, y1, 9.6)
    for side, nrm in (('s', (0, -1)), ('e', (1, 0)), ('w', (-1, 0))):
        for zz, ww, hh in ((5.5, 1.2, 1.8), (12.5, 1.6, 2.6), (17.8, 1.4, 2.0)):
            if side == 's':
                win(cx, y0, zz, ww, hh, nrm)
            else:
                win(x1 if side == 'e' else x0, cy, zz, ww, hh, nrm)

# the two horseshoe towers and the gate deep between them
GX, GY, GR, GH = 9.0, -31.0, 7.0, 25.5
for s in (-1, 1):
    x = s * GX
    lathe(f'gateTower{s}', M['rhTower'], [(r * S, z * S) for r, z in ((GR + 0.9, -0.5), (GR + 0.9, 1.0), (GR, 4.5), (GR, GH - 2.2), (GR + 0.75, GH - 1.4), (GR + 0.75, GH), (0.0, GH))], P(x, GY, 0.0), segs=56)
    annulus(f'gateTowerParapet{s}', M['rhTower'], (GR + 0.75) * S, (GR - 0.05) * S, P(0, 0, GH).z - 0.001, P(0, 0, GH + 1.2).z, segs=56, center=(P(x, GY, 0).x, P(x, GY, 0).y))
    n = 18
    for j in range(n):
        a = 2 * math.pi * (j + 0.5) / n
        cubes(BAT, P(x + (GR + 0.35) * math.cos(a), GY + (GR + 0.35) * math.sin(a), GH + 1.95), (1.25 * S, 0.8 * S, 1.5 * S), a + math.pi / 2)
    for j in range(28):                                   # the corbels under the overhang
        a = 2 * math.pi * (j + 0.5) / 28
        cubes(TRIM, P(x + (GR + 0.3) * math.cos(a), GY + (GR + 0.3) * math.sin(a), GH - 2.5), (0.45 * S, 0.7 * S, 0.9 * S), a + math.pi / 2)
    for a_deg, zz in ((-90 + s * 40, 7.0), (-90 + s * 75, 7.0), (-90 + s * 25, 14.0), (-90 + s * 60, 14.0), (-90 + s * 95, 14.0), (-90 + s * 45, 19.5)):
        a = math.radians(a_deg)
        c = P(x + (GR + 0.05) * math.cos(a), GY + (GR + 0.05) * math.sin(a), zz)
        SLIT.append((c.x, c.y, c.z, 0.8 * S, 2.0 * S, (math.cos(a), math.sin(a)), 'rect'))
# the gateway: its pointed arch, the doors, the panel of arms over it
gx0 = GX - math.sqrt(GR * GR - (YF - GY) ** 2)
block('gateFace', M['rhStone'], -gx0 - 0.5, gx0 + 0.5, YF - 1.6, YF + 0.1, -0.5, H)
c = P(0.0, YF - 1.65, 0.0)
glazed('gateArch', [(c.x, c.y, c.z, 3.6 * S, 7.4 * S, (0.0, -1.0), 'pointed')], M['rhFrame'], glass=M['rhDoor'], depth=0.3 * S)
c = P(0.0, YF - 1.7, 10.5)
glazed('gateArms', [(c.x, c.y, c.z, 2.2 * S, 2.8 * S, (0.0, -1.0), 'rect')], M['rhFrame'], glass=M['rhFrame'], depth=0.25 * S, bars=False)

# the outer faces' windows: small below, cross windows above
for x in (-25.0, -20.0, 20.0, 25.0):
    win(x, YF, 5.5, 1.2, 1.8, (0, -1))
    win(x, YF, 12.3, 1.9, 3.0, (0, -1))
    win(x, YF, 16.8, 1.3, 1.4, (0, -1))
for s, xf in ((1, XO), (-1, -XO)):
    for y in (-15.0, -9.0, -3.0, 3.0, 9.0, 15.0, 21.0, 27.0):
        win(xf, y, 5.5, 1.2, 1.8, (s, 0))
        win(xf, y, 12.3, 1.9, 3.0, (s, 0))
        win(xf, y, 16.8, 1.3, 1.4, (s, 0))
for x in (-25.0, -18.0, -11.0, -4.0, 4.0, 11.0, 18.0, 25.0):
    win(x, YB, 5.5, 1.2, 1.8, (0, 1))
    win(x, YB, 12.3, 1.9, 3.0, (0, 1))
# the courtyard: arcades along the ground floor, pointed windows over them
for x in (-17.5, -12.5, -7.5, -2.5, 2.5, 7.5, 12.5, 17.5):
    c = P(x, YIB - 0.06, 0.2)
    ARCH.append((c.x, c.y, c.z, 3.4 * S, 5.4 * S, (0.0, -1.0), 'round'))
    win(x, YIB, 9.0, 1.5, 3.2, (0, -1), shape='pointed')
    win(x, YIB, 14.2, 1.5, 3.0, (0, -1), shape='pointed')
for s, xf in ((1, -XI), (-1, XI)):
    for y in (-9.0, -4.0, 1.0, 6.0, 11.0, 16.0, 21.0, 26.0):
        c = P(xf + s * 0.06, y, 0.2)
        ARCH.append((c.x, c.y, c.z, 3.4 * S, 5.4 * S, (s, 0.0), 'round'))
        win(xf, y, 9.0, 1.5, 3.2, (s, 0), shape='pointed')
        win(xf, y, 14.2, 1.5, 3.0, (s, 0), shape='pointed')
for x in (-17.5, -12.5, -7.5, -2.5, 2.5, 7.5, 12.5, 17.5):
    win(x, YIF, 9.0, 1.5, 3.2, (0, 1), shape='pointed')
    win(x, YIF, 14.2, 1.5, 3.0, (0, 1), shape='pointed')
glazed('windows', WIN, M['rhFrame'], depth=0.2 * S)
windows('arcades', M['shadow'], ARCH, depth=0.2 * S)
windows('slits', M['shadow'], SLIT, depth=0.2 * S)
finish('trim', TRIM, M['rhStone'], smooth_sides=False)
finish('merlons', BAT, M['rhTower'], smooth_sides=False)

# ------------------------------------------------------------------ the square, the lawns, trees, people
LAWNS = [[(-46.0, -20.0), (-46.0, 58.0), (-95.0, 58.0), (-95.0, -20.0)], [(46.0, -20.0), (95.0, -20.0), (95.0, 58.0), (46.0, 58.0)],
         [(-30.0, 52.0), (30.0, 52.0), (30.0, 95.0), (-30.0, 95.0)]]
for k, poly in enumerate(LAWNS):
    slab(f'lawn{k}', M['rhLawn'], [(x * S, (y - CY0) * S) for x, y in poly], Z0 - 0.001, Z0 + 0.3 * S)
    # a low stone kerb along the lawn's edge nearest the square
for k, (x0, x1, y0, y1) in enumerate(((-95.0, -45.5, -20.6, -19.8), (45.5, 95.0, -20.6, -19.8), (-46.4, -45.6, -20.6, 58.0), (45.6, 46.4, -20.6, 58.0))):
    pts = clip_to_plinth([(x0 * S, (y0 - CY0) * S), (x1 * S, (y0 - CY0) * S), (x1 * S, (y1 - CY0) * S), (x0 * S, (y1 - CY0) * S)])
    if pts:
        slab(f'kerb{k}', M['rhTower'], pts, Z0 - 0.001, Z0 + 0.7 * S)


def palm(name, x, y, h=10.0):
    lathe(name, M['palmTrunk'], [(0.45 * S, 0.0), (0.33 * S, h * 0.5 * S), (0.3 * S, h * S), (0.0, h * S)], P(x, y, -0.1), segs=10, smooth=True)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x
        tube(f'{name}Frond{f}', M['frond'], [P(x, y, h), P(x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), h + 0.9), P(x + 3.8 * math.cos(b), y + 3.8 * math.sin(b), h - 0.8)], 0.3 * S)


for k, (x, y, h) in enumerate(((-52.0, -30.0, 11.0), (54.0, -32.0, 12.0), (-60.0, -5.0, 10.0), (60.0, 2.0, 10.5), (-66.0, 30.0, 11.5), (66.0, 26.0, 11.0))):
    if rad(x, y) + 4.5 < RC:
        palm(f'palm{k}', x, y, h)
for k, (x, y, h, r) in enumerate(((-72.0, -40.0, 11.0, 6.5), (72.0, -42.0, 11.0, 6.5), (-78.0, 10.0, 10.0, 5.5), (78.0, 12.0, 10.0, 5.5),
                                  (-60.0, 50.0, 12.0, 6.0), (60.0, 50.0, 12.0, 6.0), (-16.0, 70.0, 12.0, 6.0), (16.0, 72.0, 12.0, 6.0))):
    if rad(x, y) + r < RC:
        c = P(x, y, 0.0)
        tree(f'tree{k}', c.x, c.y, h=h * S, r=r * S, mat='leaf' if k % 2 else 'leafDark', z=Z0)
for k, (x, y) in enumerate(((-84.0, 34.0), (84.0, 36.0), (-44.0, 74.0), (44.0, 74.0))):
    if rad(x, y) + 2.0 < RC:
        c = P(x, y, 0.0)
        cypress(f'cypress{k}', c.x, c.y, h=12.0 * S, r=1.6 * S, z=Z0)
# lamp posts along the square
for k, x in enumerate((-30.0, -15.0, 15.0, 30.0)):
    y = -46.0
    cylinder(f'lamp{k}', M['iron'] if 'iron' in M else M['shadow'], 0.12 * S, 4.2 * S, P(x, y, 0.0), segs=8)
    box(f'lampHead{k}', M['shadow'], P(x, y, 4.4), (0.5 * S, 0.5 * S, 0.6 * S), bevel=0)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(500):
    zone = rng.random()
    if zone < 0.75:
        x, y = rng.uniform(-44.0, 44.0), rng.uniform(-76.0, -40.0)
    else:
        x, y = rng.uniform(-18.0, 18.0), rng.uniform(-10.0, 26.0)
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.25 if zone >= 0.75 else 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 30:
        break

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('rhodes')
