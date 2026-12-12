# The Maiden Tower in the high-quality look (hq.py), laid out in metres: Baku's great round stone tower
# at the Old City's south-eastern corner, its walls battered and ribbed with rows of projecting stones,
# the long buttress running its full height towards the sea, its slit windows, the arched door at its
# foot and the cornice and parapet round its top; in front the Old City's crenellated wall with its
# round towers and the double gate, and round the paved square the old town's flat-roofed stone houses
# with their enclosed wooden balconies, a little mosque and its minaret, plane trees, lamps and visitors.
# Run: blender -b --factory-startup -P maiden-tower.py -- maiden-tower-1024.png 1024 maiden-tower.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1283)
M['mtTower'] = masonry('mtTower', '#bf9f70', '#8c7150', scale=120.0, vary='#ae8f62')
M['mtTowerLight'] = masonry('mtTowerLight', '#ccb185', '#9c8260', scale=120.0, vary='#bfa478')
M['mtWall'] = masonry('mtWall', '#c9b38b', '#998462', scale=100.0, vary='#baa47d')
M['mtHouse'] = masonry('mtHouse', '#e2d4b6', '#b4a585', scale=90.0, vary='#d6c7a8')
M['mtHouse2'] = masonry('mtHouse2', '#cfb68e', '#a38c69', scale=90.0, vary='#c2a982')
M['mtTrim'] = material('mtTrim', '#e4d6b8', 0.8, vary='#d8c9a9', vary_scale=12, bump=0.25, bump_scale=200)
M['mtPave'] = masonry('mtPave', '#b7b0a2', '#948d7f', scale=42.0, vary='#aaa395')
M['mtKir'] = material('mtKir', '#4d4946', 0.9, vary='#433f3c', vary_scale=9, bump=0.3, bump_scale=260)
M['mtLawn'] = material('mtLawn', '#7fa053', 0.88, vary='#6f9047', vary_scale=7, bump=0.2, bump_scale=360)
M['mtBalcony'] = material('mtBalcony', '#5e7f5a', 0.6, vary='#527250', vary_scale=20, bump=0.1, bump_scale=200)
bpy.data.objects['turf'].data.materials[0] = M['mtPave']

S = 0.0300              # metres to the tile's units
CX0, CY0 = 0.0, 2.0
RC = (PLINTH_R - 0.006) / S
TX, TY = 2.0, 6.0       # the tower's middle


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
WL, HO, H2, TR, BA, KR = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, GLZ, DOORS, DARK = [], [], [], []


def spec(x, y, z0, w, h, nx, ny, shape='rect'):
    q = P(x, y, z0)
    return (q.x, q.y, q.z, w * S, h * S, (nx, ny), shape)


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism(bm, pts, z0, z1, shrink=1.0, about=None):
    cx, cy = about if about else (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    top = [(cx + (x - cx) * shrink, cy + (y - cy) * shrink) for x, y in pts]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in top])


# ------------------------------------------------------------------ the Maiden Tower
HT = 28.6
r_at = lambda z: 8.3 - 0.4 * z / HT                                              # the battered wall
prof = [(r_at(-0.3), -0.3)]
z = 2.2
while z < 19.0:                                                                  # the rows of projecting stones
    prof += [(r_at(z), z), (r_at(z) + 0.2, z + 0.02), (r_at(z) + 0.2, z + 0.42), (r_at(z), z + 0.44)]
    z += 1.25
rt = r_at(HT)
prof += [(rt, HT), (rt + 0.4, HT + 0.05), (rt + 0.4, HT + 0.6), (rt + 0.12, HT + 0.62)]
lathe('tower', M['mtTower'], [(r * S, zz * S) for r, zz in prof] + [(0.0, (HT + 0.62) * S)], P(TX, TY, 0), segs=96)
lathe('parapet', M['mtTowerLight'], [(r * S, zz * S) for r, zz in ((rt + 0.12, HT + 0.6), (rt + 0.12, HT + 1.7), (rt - 0.5, HT + 1.7), (rt - 0.5, HT + 0.6))], P(TX, TY, 0), segs=96)
# the buttress, towards the sea (east-south-east), with its rounded end
B = math.radians(-18.0)
ux, uy = math.cos(B), math.sin(B)
px, py = -uy, ux
pts = [(TX + 7.2 * math.cos(B + 0.42), TY + 7.2 * math.sin(B + 0.42))]
for k in range(13):
    a = math.pi / 2 - math.pi * k / 12
    pts.append((TX + ux * 11.6 + px * 2.7 * math.sin(a) + ux * 2.0 * math.cos(a), TY + uy * 11.6 + py * 2.7 * math.sin(a) + uy * 2.0 * math.cos(a)))
pts.append((TX + 7.2 * math.cos(B - 0.42), TY + 7.2 * math.sin(B - 0.42)))
prism(WL, pts, -0.3, HT - 0.6, shrink=0.97, about=(TX, TY))
# its slit windows and the door at its foot
for k, (ang, z0, h) in enumerate(((200, 6.5, 1.6), (232, 12.0, 1.4), (168, 17.5, 1.5), (250, 22.5, 1.3), (190, 25.0, 1.2), (150, 9.0, 1.3),
                                   (270, 15.0, 1.4), (120, 20.0, 1.4), (215, 3.6, 1.0))):
    a = math.radians(ang)
    r = r_at(z0) + 0.05
    WIN.append(spec(TX + r * math.cos(a), TY + r * math.sin(a), z0, 0.45, h, math.cos(a), math.sin(a)))
a = math.radians(212.0)
r = r_at(0.0) + 0.06
DOORS.append(spec(TX + r * math.cos(a), TY + r * math.sin(a), 0.0, 1.9, 3.2, math.cos(a), math.sin(a), 'pointed'))
r = r_at(0.0) + 0.02
WIN.append(spec(TX + r * math.cos(a), TY + r * math.sin(a), -0.2, 2.9, 4.0, math.cos(a), math.sin(a), 'pointed'))
DARK.append(spec(TX + (r + 0.1) * math.cos(a), TY + (r + 0.1) * math.sin(a), 3.7, 1.2, 0.5, math.cos(a), math.sin(a)))     # the inscription stone

# ------------------------------------------------------------------ the Old City's wall in front, its towers and the double gate
WY = -27.0
for (a0, a1) in ((-38.0, -24.5), (-3.5, 38.0)):
    box3(WL, a0, WY - 1.5, a1, WY + 1.5, -0.2, 6.0)
    x = a0 + 0.6
    while x + 1.2 < a1:                                                          # merlons along its outer edge
        prism(WL, [(x, WY - 1.5), (x + 1.2, WY - 1.5), (x + 1.2, WY - 0.7), (x, WY - 0.7)], 6.0, 7.2)
        prism(WL, [(x, WY - 1.5), (x + 1.2, WY - 1.5), (x + 1.2, WY - 0.7), (x, WY - 0.7)], 7.2, 7.7, shrink=0.2)
        x += 2.1
box3(WL, -24.5, WY - 1.5, -3.5, WY + 1.5, -0.2, 8.0)                             # the gate block between its towers
for x in (-17.0, -11.0):                                                         # the double gate's arches
    for s in (-1, 1):
        DARK.append(spec(x, WY + s * 1.52, 0.0, 3.2, 5.0, 0.0, float(s), 'pointed'))
for k, x in enumerate((-33.0, -24.5, -3.5, 14.0, 31.0)):                         # the round towers
    rr = 4.6 if x in (-24.5, -3.5) else 4.2
    hh = 9.0 if x in (-24.5, -3.5) else 7.8
    if rad(x, WY - rr) > RC - 1.0:
        continue
    lathe(f'wtower{k}', M['mtWall'], [(rr * S, -0.2 * S), ((rr - 0.4) * S, hh * S), ((rr - 0.4) * S, hh * S), (0.0, hh * S)], P(x, WY - 0.5, 0), segs=40)
    for j in range(10):
        aa = 2 * math.pi * j / 10
        cx, cy = x + (rr - 0.85) * math.cos(aa), WY - 0.5 + (rr - 0.85) * math.sin(aa)
        prism(WL, [(cx - 0.5, cy - 0.5), (cx + 0.5, cy - 0.5), (cx + 0.5, cy + 0.5), (cx - 0.5, cy + 0.5)], hh, hh + 1.2)
        prism(WL, [(cx - 0.5, cy - 0.5), (cx + 0.5, cy - 0.5), (cx + 0.5, cy + 0.5), (cx - 0.5, cy + 0.5)], hh + 1.2, hh + 1.7, shrink=0.2)
    for j, ang in enumerate((-60, -120)):
        aa = math.radians(ang)
        WIN.append(spec(x + (rr - 0.25) * math.cos(aa), WY - 0.5 + (rr - 0.25) * math.sin(aa), 3.4 + j, 0.4, 1.1, math.cos(aa), math.sin(aa)))
x = -20.5                                                                        # the merlons over the gate
while x + 1.2 < -7.0:
    prism(WL, [(x, WY - 1.5), (x + 1.2, WY - 1.5), (x + 1.2, WY - 0.7), (x, WY - 0.7)], 8.0, 9.2)
    prism(WL, [(x, WY - 1.5), (x + 1.2, WY - 1.5), (x + 1.2, WY - 0.7), (x, WY - 0.7)], 9.2, 9.7, shrink=0.2)
    x += 2.1


# ------------------------------------------------------------------ the old town's houses round the square
def roof(x0, y0, x1, y1, h):
    """A cornice, the parapet round the flat roof, and the roof's black kir (bitumen) inside it; never two
    boxes overlapping with their tops level, which renders black."""
    for (a, b, c, d) in ((x0 - 0.25, y0 - 0.25, x1 + 0.25, y0), (x0 - 0.25, y1, x1 + 0.25, y1 + 0.25), (x0 - 0.25, y0, x0, y1), (x1, y0, x1 + 0.25, y1)):
        box3(TR, a, b, c, d, h - 0.35, h - 0.01)
    for (a, b, c, d) in ((x0 - 0.25, y0 - 0.25, x1 + 0.25, y0 + 0.25), (x0 - 0.25, y1 - 0.25, x1 + 0.25, y1 + 0.25), (x0 - 0.25, y0 + 0.25, x0 + 0.25, y1 - 0.25), (x1 - 0.25, y0 + 0.25, x1 + 0.25, y1 - 0.25)):
        box3(TR, a, b, c, d, h - 0.02, h + 0.9)
    box3(KR, x0 + 0.27, y0 + 0.27, x1 - 0.27, y1 - 0.27, h - 0.05, h + 0.06)


def house(x0, y0, x1, y1, h, faces, bm, balcony=None):
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if max(rad(x, y) for x, y in corners) > RC - 1.2:
        return
    box3(bm, x0, y0, x1, y1, -0.2, h)
    roof(x0, y0, x1, y1, h)
    for f in faces:
        if f in 'SN':
            yy, ny = (y0, -1.0) if f == 'S' else (y1, 1.0)
            n = max(1, int((x1 - x0) / 3.2))
            for k in range(n):
                x = x0 + (k + 0.5) * (x1 - x0) / n
                for zf in ([1.1, 4.4] if h > 7.5 else [1.1]):
                    if balcony and f == balcony[0] and k == balcony[1] and zf > 2:
                        continue
                    GLZ.append(spec(x, yy + ny * 0.02, zf, 1.1, 1.8, 0.0, ny, 'round' if zf < 2 else 'rect'))
        else:
            xx, nx = (x0, -1.0) if f == 'W' else (x1, 1.0)
            n = max(1, int((y1 - y0) / 3.2))
            for k in range(n):
                y = y0 + (k + 0.5) * (y1 - y0) / n
                for zf in ([1.1, 4.4] if h > 7.5 else [1.1]):
                    if balcony and f == balcony[0] and k == balcony[1] and zf > 2:
                        continue
                    GLZ.append(spec(xx + nx * 0.02, y, zf, 1.1, 1.8, nx, 0.0, 'round' if zf < 2 else 'rect'))
    if balcony:                                                                  # an enclosed wooden balcony on the upper floor
        f, k = balcony
        if f in 'SN':
            n = max(1, int((x1 - x0) / 3.2))
            x = x0 + (k + 0.5) * (x1 - x0) / n
            yy, ny = (y0, -1.0) if f == 'S' else (y1, 1.0)
            a, b = sorted((yy, yy + ny * 1.3))
            box3(BA, x - 2.2, a, x + 2.2, b, 3.6, 6.6)
            box3(BA, x - 2.4, a - 0.15, x + 2.4, b + 0.15, 6.6, 6.9)
            for j in range(4):
                GLZ.append(spec(x - 1.6 + j * 1.07, yy + ny * 1.32, 4.3, 0.85, 1.7, 0.0, ny))
        else:
            n = max(1, int((y1 - y0) / 3.2))
            y = y0 + (k + 0.5) * (y1 - y0) / n
            xx, nx = (x0, -1.0) if f == 'W' else (x1, 1.0)
            a, b = sorted((xx, xx + nx * 1.3))
            box3(BA, a, y - 2.2, b, y + 2.2, 3.6, 6.6)
            box3(BA, a - 0.15, y - 2.4, b + 0.15, y + 2.4, 6.6, 6.9)
            for j in range(4):
                GLZ.append(spec(xx + nx * 1.32, y - 1.6 + j * 1.07, 4.3, 0.85, 1.7, nx, 0.0))


HOUSES = [(-44.0, -20.0, -27.0, -8.0, 8.5, 'EN', HO, ('E', 1)), (-41.0, -6.0, -25.0, 7.0, 10.0, 'E', H2, None),
          (-42.0, 9.0, -26.0, 21.0, 8.0, 'E', HO, ('E', 0)), (-34.0, 23.0, -22.0, 34.0, 9.0, 'ES', H2, None),
          (-4.0, 27.0, 9.0, 40.0, 8.0, 'S', HO, ('S', 1)), (11.0, 25.0, 23.0, 37.0, 10.0, 'SW', H2, None),
          (25.0, 13.0, 37.0, 27.0, 8.0, 'WS', HO, ('W', 1)), (28.0, -5.0, 44.0, 9.0, 7.0, 'WN', H2, None),
          (27.0, -21.0, 42.0, -10.0, 7.5, 'WN', HO, None), (-45.0, -24.0, -36.0, -21.0, 4.0, '', H2, None)]
for x0, y0, x1, y1, h, faces, bm, bal in HOUSES:
    house(x0, y0, x1, y1, h, faces, bm, bal)

# the little mosque and its minaret
box3(HO, -20.0, 26.0, -8.0, 37.0, -0.2, 7.0)
roof(-20.0, 26.0, -8.0, 37.0, 7.0)
lathe('mosqueDrum', M['mtHouse2'], [(3.6 * S, 0.0), (3.6 * S, 1.4 * S), (0.0, 1.4 * S)], P(-14.0, 31.5, 7.2), segs=40)
lathe('mosqueDome', M['mtTrim'], [((3.6 - 3.6 * (1 - math.cos(math.pi / 2 * k / 10))) * S, 3.6 * math.sin(math.pi / 2 * k / 10) * S) for k in range(11)], P(-14.0, 31.5, 8.6), segs=40, smooth=True)
for k in range(3):
    GLZ.append(spec(-17.0 + k * 3.0, 25.98, 1.3, 1.3, 3.0, 0.0, -1.0, 'pointed'))
MX, MY = -7.0, 25.5
lathe('minaret', M['mtHouse'], [(r * S, z * S) for r, z in ((1.9, -0.2), (1.9, 1.2), (1.45, 1.4), (1.35, 13.0), (2.0, 13.4), (2.1, 14.4), (1.25, 14.5), (1.2, 17.4), (1.55, 17.6), (1.0, 18.6), (0.0, 20.4))], P(MX, MY, 0), segs=32)
DOORS.append(spec(-14.0, 25.98, 0.0, 1.8, 3.6, 0.0, -1.0, 'pointed'))

# ------------------------------------------------------------------ the square: paving, plane trees, lamps; outside the wall a garden
slab('lawnR', M['mtLawn'], [P(x, y, 0).to_tuple()[:2] for x, y in ((4.0, -33.0), (46.0, -33.0), (46.0, -46.0), (4.0, -46.0))], G - 0.002, G + 0.004)
CROWNS = []
for k, (x, y, h) in enumerate(((-17.0, -15.0, 8.0), (20.0, -15.0, 7.5), (-19.0, 14.0, 8.5), (19.0, 18.0, 7.0), (-38.0, -38.0, 6.5), (14.0, -39.0, 6.0), (30.0, -40.0, 6.5))):
    if rad(x, y) > RC - 4.0:
        continue
    bar(f'plane{k}', M['trunk'], P(x, y, -0.2), P(x, y, h * 0.55), 0.35 * S)
    for j in range(12):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 2.4)
        CROWNS.append((P(x + d * math.cos(a), y + d * math.sin(a), h * rng.uniform(0.62, 0.95)).to_tuple(), rng.uniform(1.4, 2.0) * S, 0.85))
blob_cloud('planes', M['leaf'], CROWNS, subdivisions=2)
for k, (x, y) in enumerate(((-12.0, -21.0), (12.0, -21.0), (-24.0, -2.0), (22.0, 4.0), (-6.0, 22.0), (-20.0, -37.0), (-6.0, -37.0), (24.0, -36.0))):
    if rad(x, y) > RC - 2.0:
        continue
    cylinder(f'lamp{k}', M['iron'], 0.09 * S, 3.6 * S, P(x, y, 0.0), segs=8)
    cylinder(f'lampHead{k}', M['iron'], 0.3 * S, 0.5 * S, P(x, y, 3.6), segs=8, r2=0.15 * S)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(-8.0, -12.0), (-3.0, -8.0), (10.0, -6.0), (-12.0, 2.0), (14.0, -10.0), (-6.0, -18.0), (6.0, -16.0), (-14.0, -31.0),
         (-18.0, -34.0), (0.0, -36.0), (-12.0, 20.0), (16.0, 10.0), (-9.0, -3.0), (20.0, -24.0)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

windows('slits', M['shadow'], WIN, depth=0.004)
windows('dark', M['shadow'], DARK, depth=0.0035)
windows('doors', M['door'], DOORS, depth=0.005)
glazed('housewindows', GLZ, M['wood'], depth=0.004)
finish('walls', WL, M['mtWall'], smooth_sides=False)
finish('houses', HO, M['mtHouse'], smooth_sides=False)
finish('houses2', H2, M['mtHouse2'], smooth_sides=False)
finish('trim', TR, M['mtTrim'], smooth_sides=False)
finish('balconies', BA, M['mtBalcony'], smooth_sides=False)
finish('kir', KR, M['mtKir'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('maiden-tower')
