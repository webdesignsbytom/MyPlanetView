# Museum Island in the high-quality look (hq.py), laid out in metres: the island's northern tip in
# Berlin, where the Bode Museum stands straight out of the Spree: its rounded front at the tip under
# the great ribbed copper dome on its windowed drum and lantern, the giant columns and tall arched
# windows of its curve above the rusticated base, the portal on the little terrace at the water; its
# two long wings running back along the river's arms, three storeys of windows between pilasters
# under the cornice and balustrade, the grey roofs and the small dome near the back; the granite quay
# round the island, the Monbijou bridges' stone arches from the terrace to either bank, the river
# meeting in front with a tour boat on it, the paved embankments, the trees of Monbijou Park on the
# east bank, lamps and people.
# Run: blender -b --factory-startup -P museum-island.py -- museum-island-1024.png 1024 museum-island.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1904)
S = 0.0175              # metres to the tile's units
RC = 1.48 / S

M['bodeStone'] = cavity(ashlar('bodeStone', '#d3cab6', '#a19885', '#c9bfa9', 1.6, 0.65, S), 0.025, 0.5)
M['bodeRoof'] = material('bodeRoof', '#7d868b', 0.5, vary='#737c81', vary_scale=20, bump=0.1, bump_scale=300, metallic=0.2)
M['bodeCopper'] = banded(material('bodeCopper', '#5f8a7a', 0.45, vary='#557e6f', vary_scale=12, metallic=0.25), 'Z', 14.0)
M['spree'] = material('spree', '#3e6f79', 0.18, vary='#467a83', vary_scale=3, bump=0.03, bump_scale=40, coat=0.3)
M['quay'] = cavity(ashlar('quayGranite', '#8e8a83', '#5f5c57', '#858179', 1.4, 0.6, S), 0.02, 0.6)
M['embank'] = material('embankment', '#bab4a7', 0.75, vary='#ada79a', vary_scale=40, bump=0.1, bump_scale=300)
M['boatWhite'] = material('boatWhite', '#f1f0ec', 0.45)
M['boatBlue'] = material('boatBlue', '#2f4f78', 0.5)
bpy.data.objects['turf'].data.materials[0] = M['spree']

C = (0.0, -14.0)        # the round front's centre (the dome's)
RF = 18.0               # its radius
ZC = 21.0               # the cornice
TAN = math.tan(math.radians(20.0))
YB = 58.0               # the building's back


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def footprint(off=0.0, steps=28):
    """The museum's outline (offset outwards by `off`): the half-round front, the two wings' sides
    splaying back along the river, the back."""
    pts = []
    r = RF + off
    for k in range(steps + 1):
        a = math.radians(-160.0 + 140.0 * k / steps)
        pts.append((C[0] + r * math.cos(a), C[1] + r * math.sin(a)))
    ex, ey = pts[-1]
    t = (YB + off - ey) / math.cos(math.radians(20.0))
    pts.append((ex + t * math.sin(math.radians(20.0)), YB + off))
    pts.append((-(ex + t * math.sin(math.radians(20.0))), YB + off))
    return pts


def bank_x(y):
    """The banks' edge: the arms 24 m wide along the wings, the river as wide in front of the tip."""
    return 43.0 + max(0.0, y + 20.0) * TAN


BEFORE = set(bpy.data.objects)
STONE, ROOF, QUAY = bmesh.new(), bmesh.new(), bmesh.new()
GLASS, DARK, DOORS = [], [], []


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def spec(lst, x, y, z, w, h, nx, ny, shape):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


# ------------------------------------------------------------------ the banks and the island's quay
for sx in (-1, 1):
    edge = [(sx * bank_x(y), y) for y in (-120.0, -20.0, 120.0)]
    poly = edge + [(sx * 200.0, 120.0), (sx * 200.0, -120.0)]
    if sx < 0:
        poly = list(reversed(poly))
    ob = slab(f'bank{sx}', M['embank'], [(x * S, y * S) for x, y in poly], G - 0.004, G + 3.2 * S, margin=0.02)
    ob.data.materials.append(M['quay'])
    for f in ob.data.polygons:
        if abs(f.normal.z) < 0.5 and math.hypot(f.center.x, f.center.y) < 1.45:
            f.material_index = 1
prism(QUAY, footprint(2.6), -0.2, 2.4)
TER = []                # the terrace before the portal
for k in range(25):
    a = math.radians(-152.0 + 124.0 * k / 24)
    TER.append((C[0] + (RF + 8.0) * math.cos(a), C[1] + (RF + 8.0) * math.sin(a)))
for k in range(25):
    a = math.radians(-28.0 - 124.0 * k / 24)
    TER.append((C[0] + (RF - 1.0) * math.cos(a), C[1] + (RF - 1.0) * math.sin(a)))
prism(QUAY, TER, -0.2, 3.2)
for k in range(24):                                     # its balustrade
    a0, a1 = math.radians(-152.0 + 124.0 * k / 24), math.radians(-152.0 + 124.0 * (k + 1) / 24)
    if -120.0 < math.degrees(a0) < -60.0 and k % 1 == 0 and abs(math.degrees(a0) + 90.0) < 8.0:
        continue                                        # the gap at the portal's steps
    r0, r1 = RF + 7.6, RF + 8.0
    prism(STONE, [(C[0] + r0 * math.cos(a0), C[1] + r0 * math.sin(a0)), (C[0] + r1 * math.cos(a0), C[1] + r1 * math.sin(a0)),
                  (C[0] + r1 * math.cos(a1), C[1] + r1 * math.sin(a1)), (C[0] + r0 * math.cos(a1), C[1] + r0 * math.sin(a1))], 3.2, 4.3)

# ------------------------------------------------------------------ the museum: its body, rusticated base, cornice, balustrade, roofs
prism(STONE, footprint(0.0), 0.0, ZC)
prism(STONE, footprint(0.45), 0.0, 6.6)                 # the rusticated base, standing proud
prism(STONE, footprint(0.7), ZC - 0.9, ZC + 0.2)        # the cornice
prism(STONE, footprint(0.55), ZC + 0.2, ZC + 1.3)       # the balustrade


def inset(pts, d):
    """The outline pulled in by d (each side moved along its normal), for the roofs' ridges."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e1 = (p1[0] - p0[0], p1[1] - p0[1])
        e2 = (p2[0] - p1[0], p2[1] - p1[1])
        n1 = Vector((e1[1], -e1[0])).normalized() if math.hypot(*e1) > 1e-6 else Vector((0, 0))
        n2 = Vector((e2[1], -e2[0])).normalized() if math.hypot(*e2) > 1e-6 else Vector((0, 0))
        nn = (n1 + n2)
        nn = nn.normalized() if nn.length > 1e-6 else n1
        cosh = max(0.4, nn.dot(n1))
        out.append((p1[0] - nn.x * d / cosh, p1[1] - nn.y * d / cosh))
    return out


outer = footprint(-0.4)
ridge = inset(outer, 7.0)
inner = inset(outer, 14.0)
vo = [ROOF.verts.new(P(x, y, ZC + 0.2)) for x, y in outer]
vr = [ROOF.verts.new(P(x, y, ZC + 5.6)) for x, y in ridge]
vi = [ROOF.verts.new(P(x, y, ZC + 0.6)) for x, y in inner]
for i in range(len(outer)):                             # the pitched roofs round the edge
    j = (i + 1) % len(outer)
    ROOF.faces.new((vo[i], vo[j], vr[j], vr[i]))
    ROOF.faces.new((vr[i], vr[j], vi[j], vi[i]))
ROOF.faces.new(list(reversed(vi)))                      # the lower roof between them
GL = bmesh.new()                                        # the basilica's glass ridge down the middle
add_prism(GL, [GL.verts.new(P(x, y, ZC + 0.6)) for x, y in ((-4.5, 6.0), (4.5, 6.0), (4.5, 46.0), (-4.5, 46.0))],
          [GL.verts.new(P(x, y, ZC + 4.0)) for x, y in ((-0.1, 6.0), (0.1, 6.0), (0.1, 46.0), (-0.1, 46.0))])
finish('basilicaGlass', GL, M['glass'], smooth_sides=False)
for k in range(9):                                      # its iron ribs
    y = 6.0 + 40.0 * k / 8
    tube(f'glassRib{k}', M['iron'], [P(-4.6, y, ZC + 0.6), P(0.0, y, ZC + 4.1), P(4.6, y, ZC + 0.6)], 0.15 * S)
# the rounded front: giant columns and tall arched windows above, round-headed openings in the base, the portal
NB = 7
for k in range(NB):
    a = math.radians(-160.0 + 140.0 * (k + 0.5) / NB)
    ca, sa = math.cos(a), math.sin(a)
    x, y = C[0] + RF * ca, C[1] + RF * sa
    if abs(math.degrees(a) + 90.0) < 6.0:
        spec(DOORS, x, y, 3.2, 3.6, 6.4, ca, sa, 'round')
    spec(GLASS, x, y, 8.4, 3.0, 9.0, ca, sa, 'round')
    if abs(math.degrees(a) + 90.0) >= 6.0:
        spec(GLASS, C[0] + RF * math.cos(a - 0.13), C[1] + RF * math.sin(a - 0.13), 1.8, 1.2, 3.0, math.cos(a - 0.13), math.sin(a - 0.13), 'round')
        spec(GLASS, C[0] + RF * math.cos(a + 0.13), C[1] + RF * math.sin(a + 0.13), 1.8, 1.2, 3.0, math.cos(a + 0.13), math.sin(a + 0.13), 'round')
for k in range(NB + 1):
    a = math.radians(-160.0 + 140.0 * k / NB)
    for d in (-1.0, 1.0):
        aa = a + math.radians(d * 2.6)
        cylinder(f'frontCol{k}{d}', M['bodeStone'], 0.62 * S, 12.6 * S, P(C[0] + (RF + 0.75) * math.cos(aa), C[1] + (RF + 0.75) * math.sin(aa), 6.8), segs=16, r2=0.55 * S)
# the wings: bays of windows between pilasters
for sx in (-1, 1):
    a0x, a0y = C[0] + sx * RF * math.cos(math.radians(20.0)), C[1] - RF * math.sin(math.radians(20.0))
    dx, dy = sx * math.sin(math.radians(20.0)), math.cos(math.radians(20.0))
    nx, ny = sx * math.cos(math.radians(20.0)), -math.sin(math.radians(20.0))
    L = (YB - a0y) / dy
    n = int(L / 5.6)
    for i in range(n):
        t = L * (i + 0.5) / n
        x, y = a0x + dx * t, a0y + dy * t
        spec(GLASS, x, y, 2.0, 1.7, 3.0, nx, ny, 'rect')
        spec(GLASS, x, y, 8.4, 2.0, 6.0, nx, ny, 'round')
        spec(GLASS, x, y, 15.6, 1.7, 3.0, nx, ny, 'rect')
    for i in range(n + 1):
        t = L * i / n
        x, y = a0x + dx * t, a0y + dy * t
        p = [(x - dx * 0.45, y - dy * 0.45), (x + dx * 0.45, y + dy * 0.45), (x + dx * 0.45 + nx * 0.4, y + dy * 0.45 + ny * 0.4), (x - dx * 0.45 + nx * 0.4, y - dy * 0.45 + ny * 0.4)]
        prism(STONE, p, 6.6, ZC - 0.8)
xb = 45.4
for i in range(14):                                     # the back's windows
    x = -xb + 2 * xb * (i + 0.5) / 14
    spec(GLASS, x, YB, 2.0, 1.7, 3.0, 0.0, 1.0, 'rect')
    spec(GLASS, x, YB, 8.4, 2.0, 6.0, 0.0, 1.0, 'round')

# ------------------------------------------------------------------ the great dome and the small one
cylinder('drumBase', M['bodeStone'], (RF - 3.0) * S, 1.5 * S, P(*C, ZC + 1.2), segs=64)
cylinder('drum', M['bodeStone'], 11.5 * S, 9.5 * S, P(*C, ZC + 2.6), segs=64)
lathe('drumCornice', M['bodeStone'], [(12.4 * S, 0.0), (12.4 * S, 0.9 * S), (11.4 * S, 1.3 * S), (0.0, 1.3 * S)], P(*C, ZC + 12.0), segs=64)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    spec(GLASS, C[0] + 11.5 * math.cos(a), C[1] + 11.5 * math.sin(a), ZC + 4.4, 1.6, 5.2, math.cos(a), math.sin(a), 'round')
    a2 = 2 * math.pi * k / 16
    cylinder(f'drumCol{k}', M['bodeStone'], 0.45 * S, 9.0 * S, P(C[0] + 12.0 * math.cos(a2), C[1] + 12.0 * math.sin(a2), ZC + 2.7), segs=12)
ZD = ZC + 13.3
prof = [(11.3 * S, 0.0)]
for k in range(1, 15):
    t = k / 14
    prof.append((11.3 * S * math.cos(t * math.pi / 2) ** 0.9, 13.5 * S * math.sin(t * math.pi / 2)))
lathe('dome', M['bodeCopper'], prof + [(0.0, 13.5 * S)], P(*C, ZD), segs=64, smooth=True)
for k in range(16):                                     # its ribs
    a = 2 * math.pi * k / 16
    pts = [P(C[0] + (r / S + 0.25) * math.cos(a), C[1] + (r / S + 0.25) * math.sin(a), ZD + z / S) for r, z in prof[:-2]]
    tube(f'rib{k}', M['bodeCopper'], pts, 0.32 * S)
cylinder('lantern', M['bodeStone'], 2.2 * S, 4.2 * S, P(*C, ZD + 12.8), segs=16)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    spec(DARK, C[0] + 2.2 * math.cos(a), C[1] + 2.2 * math.sin(a), ZD + 13.6, 0.9, 2.4, math.cos(a), math.sin(a), 'round')
lathe('lanternCap', M['bodeCopper'], [(2.6 * S, 0.0), (2.4 * S, 0.8 * S), (1.2 * S, 2.2 * S), (0.3 * S, 3.0 * S), (0.0, 4.4 * S)], P(*C, ZD + 17.0), segs=24, smooth=True)
cylinder('finial', M['gold'], 0.18 * S, 2.2 * S, P(*C, ZD + 21.2), segs=8, r2=0.02 * S)
SD = (27.0, 40.0)
cylinder('smallDrum', M['bodeStone'], 5.6 * S, 4.5 * S, P(*SD, ZC + 5.5), segs=48)
for k in range(10):
    a = 2 * math.pi * (k + 0.5) / 10
    spec(GLASS, SD[0] + 5.6 * math.cos(a), SD[1] + 5.6 * math.sin(a), ZC + 6.3, 1.0, 2.6, math.cos(a), math.sin(a), 'round')
lathe('smallDome', M['bodeCopper'], [(5.9 * S, 0.0)] + [(5.9 * S * math.cos(t * math.pi / 2), 6.0 * S * math.sin(t * math.pi / 2)) for t in [k / 10 for k in range(1, 10)]] + [(0.0, 6.0 * S)],
      P(*SD, ZC + 10.0), segs=48, smooth=True)
cylinder('smallLantern', M['bodeStone'], 1.0 * S, 2.4 * S, P(*SD, ZC + 15.8), segs=12)
lathe('smallCap', M['bodeCopper'], [(1.2 * S, 0.0), (0.6 * S, 1.2 * S), (0.0, 2.0 * S)], P(*SD, ZC + 18.2), segs=12, smooth=True)

# ------------------------------------------------------------------ the Monbijou bridges from the terrace to either bank
for sx in (-1, 1):
    a = math.radians(-90.0 - sx * 58.0)
    p0 = (C[0] + (RF + 7.0) * math.cos(a), C[1] + (RF + 7.0) * math.sin(a))
    p1 = (sx * (bank_x(-40.0) + 3.0), -44.0)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    N = 36
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        tm = (t0 + t1) / 2
        deck = 3.2 + 1.4 * math.sin(math.pi * tm)
        arch = 0.0 if (tm * 3) % 1.0 < 0.12 or (tm * 3) % 1.0 > 0.88 else 2.6 * math.sin(math.pi * ((tm * 3) % 1.0))
        q0 = (p0[0] + dx * t0, p0[1] + dy * t0)
        q1 = (p0[0] + dx * t1, p0[1] + dy * t1)
        quad = [(q0[0] - nx * 4.2, q0[1] - ny * 4.2), (q1[0] - nx * 4.2, q1[1] - ny * 4.2), (q1[0] + nx * 4.2, q1[1] + ny * 4.2), (q0[0] + nx * 4.2, q0[1] + ny * 4.2)]
        prism(QUAY, quad, arch - 0.2 if arch > 0 else -0.2, deck)
        for k0, k1 in ((-4.2, -3.8), (3.8, 4.2)):
            prism(STONE, [(q0[0] + nx * k0, q0[1] + ny * k0), (q1[0] + nx * k0, q1[1] + ny * k0), (q1[0] + nx * k1, q1[1] + ny * k1), (q0[0] + nx * k1, q0[1] + ny * k1)], deck, deck + 1.1)

# ------------------------------------------------------------------ the tour boat, trees in Monbijou Park, lamps, people
BX, BY = -12.0, -66.0
box('boatHull', M['boatBlue'], P(BX, BY, 0.4), (5.6 * S, 26.0 * S, 1.6 * S), bevel=0.002)
box('boatDeck', M['boatWhite'], P(BX, BY, 1.5), (5.8 * S, 26.4 * S, 0.6 * S), bevel=0.002)
box('boatCabin', M['boatWhite'], P(BX, BY - 1.0, 2.8), (4.6 * S, 18.0 * S, 2.2 * S), bevel=0.002)
box('boatRoof', M['boatBlue'], P(BX, BY - 1.0, 4.0), (4.9 * S, 18.4 * S, 0.3 * S), bevel=0.001)
for k in range(8):
    for sx in (-1, 1):
        spec(GLASS, BX + sx * 2.32, BY - 9.0 + 2.2 * k, 2.2, 1.5, 1.2, sx, 0.0, 'rect')
TREES = []
for k in range(60):
    x, y = rng.uniform(58.0, 90.0), rng.uniform(-30.0, 80.0)
    if x < bank_x(y) + 9.0 or math.hypot(x, y) > RC - 6.0:
        continue
    TREES.append((x, y))
    if len(TREES) >= 16:
        break
for k, (x, y) in enumerate(TREES):
    q = P(x, y, 3.2)
    tree(f'park{k}', q.x, q.y, h=11.0 * S, r=4.6 * S, z=q.z)
LAMPS = bmesh.new()
for sx in (-1, 1):
    for y in (-70.0, -52.0, -34.0, -16.0, 2.0, 20.0):
        x = sx * (bank_x(y) + 2.0)
        if math.hypot(x, y) < RC - 3.0:
            q = P(x, y, 3.2)
            bmesh.ops.create_cone(LAMPS, cap_ends=True, segments=8, radius1=0.12 * S, radius2=0.1 * S, depth=4.5 * S, matrix=Matrix.Translation((q.x, q.y, q.z + 2.25 * S)))
            bmesh.ops.create_cone(LAMPS, cap_ends=True, segments=8, radius1=0.4 * S, radius2=0.2 * S, depth=0.8 * S, matrix=Matrix.Translation((q.x, q.y, q.z + 4.8 * S)))
finish('lamps', LAMPS, M['iron'], smooth_sides=False)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.choice((-1, 1)) * rng.uniform(46.0, 60.0), rng.uniform(-80.0, -20.0)) for _ in range(18)]
SPOTS += [(C[0] + (RF + 4.0) * math.cos(math.radians(a)), C[1] + (RF + 4.0) * math.sin(math.radians(a))) for a in (-140.0, -118.0, -100.0, -75.0, -52.0, -35.0)]
for k, (x, y) in enumerate(SPOTS):
    if math.hypot(x, y) > RC - 3.0 or (abs(x) < bank_x(y) + 1.0 and math.hypot(x - C[0], y - C[1]) > RF + 8.0):
        continue
    q = P(x, y, 3.2)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('stone', STONE, M['bodeStone'], smooth_sides=False)
finish('roof', ROOF, M['bodeRoof'], smooth_sides=False)
finish('quay', QUAY, M['quay'], smooth_sides=False)
glazed('windows', GLASS, M['bodeStone'], depth=0.4 * S, bars=True)
glazed('doors', DOORS, M['bodeStone'], glass=M['door'], depth=0.4 * S)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('museum-island')
