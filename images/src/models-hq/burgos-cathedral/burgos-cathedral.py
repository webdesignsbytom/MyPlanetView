# Burgos Cathedral in the high-quality look (hq.py), laid out in metres: the pale limestone Gothic
# cathedral from the Plaza de Santa María: the west front with its three portals, the rose window with
# its six-pointed star, the arcaded gallery above it and the pierced parapet; the two towers crowned by
# Juan de Colonia's openwork spires with their corner pinnacles; the nave and aisles with clerestory,
# flying buttresses and pinnacles, the transept with its rose windows, the octagonal crossing lantern
# ringed by pinnacled turrets, the apse and the Constable's Chapel with its own lantern at the east end;
# the plaza in front and the town's houses round the rest. The statues of the gallery of kings are
# sculpture and are left out, so its arches stand empty.
# Run: blender -b --factory-startup -P burgos-cathedral.py -- burgos-cathedral-1024.png 1024 burgos-cathedral.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1221)
M['bgStone'] = material('bgStone', '#e5dac0', 0.7, vary='#d3c6a8', vary_scale=22, bump=0.25, bump_scale=260)
M['bgStoneShade'] = material('bgStoneShade', '#d2c4a4', 0.75, vary='#c0b190', vary_scale=22, bump=0.25, bump_scale=260)
M['bgDark'] = material('bgDark', '#2a2a30', 0.6)
M['bgRoof'] = banded(material('bgRoof', '#b86a4b', 0.65, vary='#a65b3e', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 130.0, 0.3)
M['bgPlaza'] = material('bgPlaza', '#cbbd9f', 0.8, vary='#baab8c', vary_scale=50, bump=0.2, bump_scale=300)
M['bgHouse'] = [material(f'bgHouse{i}', c, 0.8, vary=v, vary_scale=24, bump=0.15, bump_scale=200) for i, (c, v) in
                enumerate((('#e2c99a', '#d2b886'), ('#ece2cf', '#ddd2bd'), ('#d9b07e', '#c79f6e'), ('#e8d6b0', '#d8c49c')))]
bpy.data.objects['turf'].data.materials[0] = M['bgPlaza']

S = 0.021               # metres to the tile's units
Z0 = G + 0.002
OFF = 7.0               # the composition's middle along the nave
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector((x * S, (y - OFF) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x, y - OFF)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


BEFORE = set(bpy.data.objects)
stone, shade, spires, roof = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, FIN, CROCK = [], [], []


def window(x, y, z, w, h, n, shape='pointed'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def spire(cx, cy, z0, w, h):
    hw = w / 2
    b = [spires.verts.new(P(cx + dx, cy + dy, z0)) for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
    top = spires.verts.new(P(cx, cy, z0 + h))
    for k in range(4):
        spires.faces.new((b[k], b[(k + 1) % 4], top))
    spires.faces.new(list(reversed(b)))
    for k, (dx, dy) in enumerate(((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))):
        for f in (0.35, 0.65):
            q = P(cx + dx * (1 - f), cy + dy * (1 - f), z0 + h * f)
            CROCK.append(((q.x, q.y, q.z), w * 0.17 * S, 1.0))
    q = P(cx, cy, z0 + h + w * 0.15)
    FIN.append(((q.x, q.y, q.z), w * 0.2 * S, 1.2))


def pinnacle(cx, cy, z0, h, w):
    box(shade, cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, z0, z0 + 0.45 * h)
    box(stone, cx - w * 0.6, cy - w * 0.6, cx + w * 0.6, cy + w * 0.6, z0 + 0.45 * h, z0 + 0.45 * h + 0.3)
    spire(cx, cy, z0 + 0.45 * h + 0.3, w * 1.05, 0.55 * h - 0.3)


def parapet(pts, z, closed=False):
    """A pierced balustrade along a line of points: a rail on little posts."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for (ax, ay), (bx, by) in segs:
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L * 0.25, (bx - ax) / L * 0.25
        prism(stone, [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)], z + 1.0, z + 1.35)
        for k in range(int(L / 1.2) + 1):
            f = k / max(1, int(L / 1.2))
            x, y = ax + (bx - ax) * f, ay + (by - ay) * f
            box(stone, x - 0.18, y - 0.18, x + 0.18, y + 0.18, z, z + 1.0)


def open_spire(cx, cy, z0, h, r0):
    """Juan de Colonia's openwork spire: eight crocketed ribs, rings of tracery, open between."""
    top = P(cx, cy, z0 + h)
    for k in range(8):
        a = math.radians(22.5 + 45.0 * k)
        p0 = P(cx + r0 * math.cos(a), cy + r0 * math.sin(a), z0)
        bar(f'rib{cx:.0f}{k}', M['bgStone'], p0, top, 0.75 * S)
        for f in [j / 9.0 for j in range(1, 9)]:
            q = p0.lerp(top, f)
            CROCK.append(((q.x, q.y, q.z), 0.42 * (1 - f * 0.6) * S, 1.0))
    for f in (0.0, 0.18, 0.36, 0.54, 0.72):
        r = r0 * (1 - f)
        z = z0 + h * f
        pts = [P(cx + r * math.cos(math.radians(22.5 + 45.0 * k)), cy + r * math.sin(math.radians(22.5 + 45.0 * k)), z) for k in range(8)]
        for k in range(8):
            bar(f'ring{cx:.0f}{f:.2f}{k}', M['bgStone'], pts[k], pts[(k + 1) % 8], 0.45 * S)
        if f < 0.7:                                                # tracery: a cross in each face's panel
            r2 = r0 * (1 - f - 0.18)
            z2 = z0 + h * (f + 0.18)
            up = [P(cx + r2 * math.cos(math.radians(22.5 + 45.0 * k)), cy + r2 * math.sin(math.radians(22.5 + 45.0 * k)), z2) for k in range(8)]
            for k in range(8):
                bar(f'trac{cx:.0f}{f:.2f}{k}', M['bgStone'], pts[k].lerp(pts[(k + 1) % 8], 0.5), up[k].lerp(up[(k + 1) % 8], 0.5), 0.3 * S)
    q = P(cx, cy, z0 + h + 0.8)
    FIN.append(((q.x, q.y, q.z), 0.8 * S, 1.3))


# ------------------------------------------------------------------ the west towers
FY = -48.0                                  # the west front
for sx in (-1, 1):
    x0, x1 = sorted((sx * 5.0, sx * 15.0))
    box(stone, x0, FY, x1, FY + 10.0, 0.0, 56.0)
    for bx in (x0, x1):                                            # corner buttresses
        box(shade, bx - 1.0, FY - 1.4, bx + 1.0, FY + 0.6, 0.0, 50.0)
        pinnacle(bx, FY - 0.4, 50.0, 9.0, 1.7)
    cx = (x0 + x1) / 2
    for zz, h in ((14.0, 9.0), (28.0, 9.0), (42.0, 10.0)):         # the towers' tall openings
        for u in (-2.2, 2.2):
            window(cx + u, FY, zz, 1.7, h, (0, -1))
        if sx < 0:
            for u in (-2.2, 2.2):
                window(x0, FY + 5.0 + u, zz, 1.7, h, (-1, 0))
    box(shade, x0 - 0.4, FY - 0.4, x1 + 0.4, FY + 10.4, 55.6, 56.4)
    parapet([(x0 - 0.2, FY - 0.2), (x1 + 0.2, FY - 0.2), (x1 + 0.2, FY + 10.2), (x0 - 0.2, FY + 10.2)], 56.4, closed=True)
    for px in (x0 + 0.9, x1 - 0.9):
        for py in (FY + 0.9, FY + 9.1):
            pinnacle(px, py, 56.4, 12.0, 1.5)
    prism(stone, ngon(cx, FY + 5.0, 4.0, 8, math.radians(22.5)), 56.4, 60.0)
    for k in range(8):
        a = math.radians(45.0 * k)
        window(cx + 3.8 * math.cos(a), FY + 5.0 + 3.8 * math.sin(a), 56.9, 1.2, 2.6, (math.cos(a), math.sin(a)))
    open_spire(cx, FY + 5.0, 60.0, 24.0, 4.0)

# ------------------------------------------------------------------ the west front between the towers
box(stone, -5.0, FY + 1.0, 5.0, FY + 10.0, 0.0, 44.0)
box(shade, -5.4, FY + 0.4, 5.4, FY + 1.2, 0.0, 12.0)
window(0.0, FY + 0.4, 0.0, 4.6, 10.0, (0, -1))                    # the portals
for sx in (-1, 1):
    window(sx * 10.0, FY, 0.0, 3.4, 8.0, (0, -1))
window(0.0, FY + 1.0, 21.8, 8.0, 8.0, (0, -1), 'round')            # the rose
rose = P(0.0, FY + 0.5, 25.8)
pts = []
for k in range(6):
    a = math.radians(90.0 + 60.0 * k)
    pts.append(rose + Vector((3.6 * math.cos(a) * S, 0.0, 3.6 * math.sin(a) * S)))
for k in range(6):
    bar(f'star{k}', M['bgStone'], pts[k], pts[(k + 2) % 6], 0.35 * S)
annulus('roserim', M['bgStoneShade'], 4.6 * S, 3.9 * S, -0.2 * S, 0.6 * S, segs=40,
        matrix=Matrix.Translation(P(0.0, FY + 0.6, 25.8)) @ Matrix.Rotation(math.radians(90.0), 4, 'X'))
for k in range(8):                                                 # the gallery's empty arches
    window(-4.2 + 1.2 * k, FY + 1.0, 32.5, 0.8, 4.2, (0, -1))
box(shade, -5.2, FY + 0.6, 5.2, FY + 1.4, 31.6, 32.4)
box(shade, -5.2, FY + 0.6, 5.2, FY + 1.4, 37.4, 38.0)
parapet([(-5.0, FY + 0.8), (5.0, FY + 0.8)], 44.0)
pinnacle(0.0, FY + 1.6, 44.0, 9.0, 1.6)
for sx in (-1, 1):
    pinnacle(sx * 2.8, FY + 1.4, 38.0, 6.0, 0.9)

# ------------------------------------------------------------------ the nave, aisles, buttresses
NY0, NY1 = FY + 10.0, 40.0
box(stone, -7.0, NY0, 7.0, NY1, 0.0, 30.0)
for sx in (-1, 1):
    x0, x1 = sorted((sx * 7.0, sx * 14.5))
    box(stone, x0, NY0, x1, NY1, 0.0, 17.0)
roofline = [(-7.0, NY0, 30.0), (7.0, NY0, 30.0), (7.0, NY1, 30.0), (-7.0, NY1, 30.0)]
v = [roof.verts.new(P(x, y, z)) for x, y, z in roofline] + [roof.verts.new(P(0.0, y, 34.5)) for y in (NY0, NY1)]
roof.faces.new((v[0], v[1], v[2], v[3]))
roof.faces.new((v[0], v[4], v[5], v[3]))
roof.faces.new((v[1], v[2], v[5], v[4]))
roof.faces.new((v[0], v[1], v[4]))
roof.faces.new((v[3], v[5], v[2]))
for sx in (-1, 1):
    x0, x1 = sorted((sx * 7.0, sx * 14.5))
    xo = x0 if sx < 0 else x1
    v = [roof.verts.new(P(x, y, z)) for x, y, z in ((xo, NY0, 17.0), (xo, NY1, 17.0), (sx * 7.0, NY1, 21.5), (sx * 7.0, NY0, 21.5))]
    roof.faces.new(v)
parapet([(-7.2, NY0), (-7.2, NY1)], 30.0)
parapet([(7.2, NY0), (7.2, NY1)], 30.0)
BAYS = [NY0 + 4.0 + 6.0 * k for k in range(7)]
for y in BAYS:
    if 6.0 < y < 24.0:
        continue
    for sx in (-1, 1):
        xo = sx * 14.5
        box(shade, xo - 0.9 + sx * 0.9, y - 0.9, xo + 0.9 + sx * 0.9, y + 0.9, 0.0, 20.0)     # aisle buttress
        pinnacle(xo + sx * 0.9, y, 20.0, 8.0, 1.4)
        bar(f'flyer{sx}{y:.0f}', M['bgStoneShade'], P(xo + sx * 0.5, y, 19.0), P(sx * 7.3, y, 27.0), 0.8 * S)
        pinnacle(sx * 7.0, y, 30.0, 6.0, 1.0)
    for yy in (y + 3.0,):
        if yy < NY1 - 1.0:
            window(-14.5, yy, 4.0, 2.2, 9.0, (-1, 0))
            window(-7.0, yy, 20.0, 2.4, 7.4, (-1, 0))

# ------------------------------------------------------------------ the transept, the crossing lantern
TY0, TY1 = 8.0, 22.0
box(stone, -30.0, TY0, 30.0, TY1, 0.0, 28.0)
v = [roof.verts.new(P(x, y, 28.0)) for x, y in ((-30.0, TY0), (30.0, TY0), (30.0, TY1), (-30.0, TY1))] + \
    [roof.verts.new(P(x, (TY0 + TY1) / 2, 32.0)) for x in (-30.0, 30.0)]
roof.faces.new((v[0], v[1], v[5], v[4]))
roof.faces.new((v[3], v[2], v[5], v[4]))
roof.faces.new((v[0], v[3], v[4]))
roof.faces.new((v[1], v[2], v[5]))
for sx in (-1, 1):
    window(sx * 30.0, 15.0, 16.0, 6.0, 6.0, (sx, 0), 'round')
    window(sx * 30.0, 15.0, 0.0, 3.6, 8.5, (sx, 0))
    for yy in (TY0, TY1):
        box(shade, sx * 30.0 - 1.0, yy - 1.0, sx * 30.0 + 1.0, yy + 1.0, 0.0, 30.0)
        pinnacle(sx * 30.0, yy, 30.0, 10.0, 1.6)
    parapet([(sx * 30.2, TY0), (sx * 30.2, TY1)], 28.0)
    for xx in (sx * 19.0,):
        window(xx, TY0, 12.0, 2.4, 10.0, (0, -1))
CX, CYC = 0.0, 15.0
box(stone, -8.0, TY0 - 1.0, 8.0, TY1 + 1.0, 0.0, 36.0)
prism(stone, ngon(CX, CYC, 8.6, 8, math.radians(22.5)), 36.0, 52.0)
for k in range(8):
    a = math.radians(45.0 * k)
    for u in (-1.6, 1.6):
        window(CX + 8.0 * math.cos(a) - u * math.sin(a), CYC + 8.0 * math.sin(a) + u * math.cos(a), 39.0, 1.6, 9.5, (math.cos(a), math.sin(a)))
for k in range(8):
    a = math.radians(22.5 + 45.0 * k)
    x, y = CX + 9.1 * math.cos(a), CYC + 9.1 * math.sin(a)
    cylinder(f'turret{k}', M['bgStoneShade'], 1.0 * S, 18.0 * S, P(x, y, 36.0), segs=8)
    spire(x, y, 54.0, 1.9, 8.5)
parapet(ngon(CX, CYC, 8.8, 8, math.radians(22.5)), 52.0, closed=True)
prism(roof, ngon(CX, CYC, 8.2, 8, math.radians(22.5)), 52.0, 52.6)
lathe('lanternroof', M['bgStoneShade'], [(r * S, z * S) for r, z in ((7.6, 0.0), (5.0, 2.4), (2.2, 4.0), (0.0, 4.6))], P(CX, CYC, 52.6), segs=8)
open_spire(CX, CYC, 56.0, 9.0, 2.4)

# ------------------------------------------------------------------ the apse and the Constable's Chapel
APS = [(0.0 + 14.5 * math.cos(math.radians(a)), NY1 + 14.5 * math.sin(math.radians(a))) for a in range(0, 181, 30)]
prism(stone, APS, 0.0, 17.0)
prism(stone, [(7.0 * math.cos(math.radians(a)), NY1 + 7.0 * math.sin(math.radians(a))) for a in range(0, 181, 30)], 0.0, 30.0)
for a in range(15, 180, 30):
    window(14.2 * math.cos(math.radians(a)), NY1 + 14.2 * math.sin(math.radians(a)), 4.0, 2.0, 8.0, (math.cos(math.radians(a)), math.sin(math.radians(a))))
    x, y = 15.3 * math.cos(math.radians(a + 15)), NY1 + 15.3 * math.sin(math.radians(a + 15))
    if a < 170:
        pinnacle(x, y, 17.0, 8.0, 1.3)
prism(roof, APS, 17.0, 17.4)
lathe('apseroof', M['bgRoof'], [(7.2 * S, 0.0), (0.0, 4.0 * S)], P(0.0, NY1, 30.0), segs=12)
CCX, CCY = 0.0, 64.0
prism(stone, ngon(CCX, CCY, 10.0, 8, math.radians(22.5)), 0.0, 26.0)
prism(stone, ngon(CCX, CCY, 6.8, 8, math.radians(22.5)), 26.0, 36.0)
for k in range(8):
    a = math.radians(45.0 * k)
    window(CCX + 9.3 * math.cos(a), CCY + 9.3 * math.sin(a), 8.0, 2.6, 11.0, (math.cos(a), math.sin(a)))
    window(CCX + 6.3 * math.cos(a), CCY + 6.3 * math.sin(a), 28.0, 1.8, 5.6, (math.cos(a), math.sin(a)))
    a2 = math.radians(22.5 + 45.0 * k)
    pinnacle(CCX + 10.4 * math.cos(a2), CCY + 10.4 * math.sin(a2), 26.0, 10.0, 1.4)
    pinnacle(CCX + 7.2 * math.cos(a2), CCY + 7.2 * math.sin(a2), 36.0, 8.0, 1.1)
parapet(ngon(CCX, CCY, 10.2, 8, math.radians(22.5)), 26.0, closed=True)
lathe('chapelroof', M['bgStoneShade'], [(6.6 * S, 0.0), (3.4 * S, 2.2 * S), (0.0, 3.4 * S)], P(CCX, CCY, 36.0), segs=8)
box(stone, -5.0, NY1 + 12.0, 5.0, CCY - 8.0, 0.0, 20.0)

finish('stone', stone, M['bgStone'], smooth_sides=False)
finish('stoneShade', shade, M['bgStoneShade'], smooth_sides=False)
finish('spires', spires, M['bgStone'], smooth_sides=False)
finish('roofs', roof, M['bgRoof'], smooth_sides=False)
windows('windows', M['bgDark'], WIN, depth=0.5 * S)
blob_cloud('crockets', M['bgStone'], CROCK, subdivisions=1)
blob_cloud('finials', M['bgStone'], FIN, subdivisions=2)

# ------------------------------------------------------------------ the town round it, the plaza in front
FOOT = [(-16.5, FY - 2.0), (16.5, FY - 2.0), (16.5, TY0 - 2.0), (32.5, TY0 - 2.0), (32.5, TY1 + 2.0), (17.0, TY1 + 2.0), (17.0, CCY + 12.0),
        (-17.0, CCY + 12.0), (-17.0, TY1 + 2.0), (-32.5, TY1 + 2.0), (-32.5, TY0 - 2.0), (-16.5, TY0 - 2.0)]


def inside(u, v, poly):
    c = False
    for k in range(len(poly)):
        (x1, y1), (x2, y2) = poly[k - 1], poly[k]
        if (y1 > v) != (y2 > v) and u < x1 + (v - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


houses = [bmesh.new() for _ in M['bgHouse']]
NW = len(WIN)
STEP = 11.0
for gx in range(-7, 8):
    for gy in range(-7, 9):
        cx, cy = gx * STEP, OFF + gy * STEP
        x0, x1, y0, y1 = cx - STEP / 2 + 0.6, cx + STEP / 2 - 0.6, cy - STEP / 2 + 0.6, cy + STEP / 2 - 0.6
        if cy < -22.0 or (cx < 0.0 and cy < 12.0):
            continue
        if any(inside(x, y, FOOT) for x in (x0 - 4.0, x1 + 4.0, cx) for y in (y0 - 4.0, y1 + 4.0, cy)):
            continue
        if max(rad(x, y) for x in (x0, x1) for y in (y0, y1)) > RC - 1.5:
            continue
        h = rng.choice((7.5, 9.0, 10.5, 12.0))
        mi = rng.randrange(len(houses))
        box(houses[mi], x0, y0, x1, y1, 0.0, h)
        hip_roof(f'houseroof{gx}{gy}', M['bgRoof'], cx * S, (cy - OFF) * S, Z0 + h * S, (x1 - x0) * S, (y1 - y0) * S, 3.0 * S, over=0.4 * S)
        for st in range(int(h / 3.0)):
            for j in range(3):
                window(x0 + (x1 - x0) * (j + 0.5) / 3, y0, st * 3.0 + 1.0, 1.0, 1.6, (0, -1), 'rect')
                window(x0, y0 + (y1 - y0) * (j + 0.5) / 3, st * 3.0 + 1.0, 1.0, 1.6, (-1, 0), 'rect')
for i, bm in enumerate(houses):
    finish(f'houses{i}', bm, M['bgHouse'][i], smooth_sides=False)
windows('housewindows', M['bgDark'], WIN[NW:], depth=0.4 * S)

TREES = [(-26.0, -40.0), (26.0, -40.0), (-30.0, -28.0), (30.0, -27.0), (-30.0, -10.0), (-34.0, 2.0)]
cylinder('fountainbasin', M['bgStoneShade'], 3.4 * S, 0.8 * S, P(-16.0, -55.0, 0.0), segs=32)
cylinder('fountainwater', M['water'], 2.9 * S, 0.85 * S, P(-16.0, -55.0, 0.0), segs=32)
cylinder('fountaincolumn', M['bgStone'], 0.5 * S, 3.2 * S, P(-16.0, -55.0, 0.0), segs=12)
cylinder('fountaincup', M['bgStone'], 1.3 * S, 0.4 * S, P(-16.0, -55.0, 3.2), segs=16, r2=0.6 * S)
LEAF = []
for k, (x, y) in enumerate(TREES):
    if rad(x, y) > RC - 5.0:
        continue
    cylinder(f'trunk{k}', M['trunk'], 0.35 * S, 4.5 * S, P(x, y, 0.0), segs=8)
    for j in range(5):
        q = P(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), 5.5 + rng.uniform(0.0, 2.2))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(1.6, 2.4) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
for k in range(14):
    x, y = rng.uniform(-24.0, 24.0), rng.uniform(-60.0, -52.0)
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('burgos-cathedral')
