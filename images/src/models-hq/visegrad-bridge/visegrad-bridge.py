# The Mehmed Paša Sokolović Bridge at Višegrad in the high-quality look (hq.py), laid out in metres:
# Sinan's Ottoman bridge of pale stone over the emerald Drina, its eleven slightly pointed arches on piers
# with cutwaters, the archivolts round them, the cornice and parapets, and in its middle the kapija, the
# widened terrace with its stone seats on one side and the inscription panel on the other; on the left
# bank the ramp turning at a right angle on its small arches, poplars; on the right bank the town's white
# houses with their red roofs and the white minaret; grassy banks, people on the bridge.
# Turned a little towards the camera.
# Run: blender -b --factory-startup -P visegrad-bridge.py -- visegrad-bridge-1024.png 1024 visegrad-bridge.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1577)
S = 0.0135              # metres to the tile's units
CY0 = 0.0
RC = (PLINTH_R - 0.04) / S

M['vbStone'] = cavity(ashlar('vbStone', '#d8cfba', '#cbc1aa', '#e0d8c5', 1.3, 0.55, S), 0.02, 0.5)
M['vbRing'] = cavity(ashlar('vbRing', '#e3dccb', '#d3cab6', '#e9e3d4', 0.6, 1.0, S), 0.02, 0.5)
M['vbRoad'] = ashlar('vbRoad', '#b3aa98', '#a39a88', '#bbb2a0', 0.5, 0.4, S, rough=0.85)
M['vbMarble'] = material('vbMarble', '#f1efe9', 0.4)
M['drina'] = material('drina', '#1f9a87', 0.06, vary='#2aa995', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['vbGrass'] = material('vbGrass', '#6fa448', 0.9, vary='#5f963f', vary_scale=10, bump=0.3, bump_scale=300)
M['vbGravel'] = material('vbGravel', '#bcb29e', 0.9, vary='#a9a08c', vary_scale=40, bump=0.4, bump_scale=300)
M['vbRock'] = material('vbRock', '#8f8a80', 0.9, vary='#7c776e', vary_scale=18, bump=0.6, bump_scale=120)
M['vbPoplar'] = material('vbPoplar', '#4f8f3a', 0.85, vary='#5e9d44', vary_scale=14, bump=0.4, bump_scale=90)
M['vbHouse'] = cavity(material('vbHouse', '#efe9dd', 0.8, vary='#e5dfd2', vary_scale=20), 0.02, 0.6)
M['vbTile'] = cavity(ashlar('vbTile', '#b25a3c', '#94492f', '#bd6748', 0.3, 0.25, S, rough=0.75), 0.02, 0.5)
M['vbLead'] = material('vbLead', '#6f7479', 0.5, metallic=0.4)


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


WL = 0.8                      # the Drina's level
ZB = 7.0                      # the banks' top


def hm(x, y):
    ax = abs(x)
    h = -1.5 + (ZB + 1.5) * sst(40.0, 72.0, ax)
    hills = 8.0 * sst(18.0, 70.0, y) * sst(55.0, 88.0, ax)        # the valley's sides rising behind
    return h + hills + 0.8 * math.sin(x * 0.07 + 1.0) * math.sin(y * 0.05) * sst(70.0, 90.0, ax)


def H(xt, yt):
    rim = sst(0.0, 0.16, 1.48 - math.hypot(xt, yt))
    return hm(xt / S, yt / S + CY0) * S * rim + 0.001


def pick(z, nz, x, y):
    # the gravel shore by the river's own height, not the height brought down at the rim, so the shore keeps
    # its width out to the edge (28 Dec 2026: it spread into a pale block where the banks met the rim)
    if hm(x / S, y / S + CY0) * S + 0.001 < (WL + 0.6) * S and abs(x / S) < 66.0:
        return 1
    if nz < 0.6:
        return 2
    return 0


BEFORE = set(bpy.data.objects)
terrain('banks', H, [M['vbGrass'], M['vbGravel'], M['vbRock']], pick, rings=150, segs=360)
# the Drina a hair over the turf's top, so it meets the rim level with the banks there (28 Dec 2026, the user's
# rule: water at the rim level with the turf top, no step where land meets water), and cut at its shoreline so it
# runs off the edge no wider than it is inside
XW = 49.3
slab('drina', M['drina'], [(-XW * S, -2.0), (XW * S, -2.0), (XW * S, 2.0), (-XW * S, 2.0)], G - 0.002, G + 0.002, margin=0.012)

# ------------------------------------------------------------------ the bridge: one elevation with its arches, drawn across the river
SPANS = [9.5, 10.5, 11.5, 12.0, 12.5, 13.0, 12.5, 12.0, 11.5, 10.5, 9.5]
PW = 4.0                      # the piers' width
AB = 3.0                      # the abutments
L = sum(SPANS) + PW * (len(SPANS) - 1) + 2 * AB
X0, X1 = -L / 2, L / 2
BW = 6.6                      # the bridge's width
ZS = 3.0                      # the arches' springing
ZD = 13.0                     # the deck
ZBOT = -2.0
ARCH = []                     # (left, right) of each arch
x = X0 + AB
for s_ in SPANS:
    ARCH.append((x, x + s_))
    x += s_ + PW


def arch_curve(xl, xr, zs, grow=0.0, n=10):
    """A slightly pointed arch from xl to xr springing at zs, left to right; grow widens it (the extrados)."""
    s_ = xr - xl
    e = 0.1 * s_
    r = s_ / 2 + e + grow
    xm = (xl + xr) / 2
    hgt = math.sqrt(r * r - e * e)
    pts = []
    # the left half: centred at xm + e, from the angle pi to the crown
    t0, t1 = math.pi, math.atan2(hgt, -e)
    for j in range(n + 1):
        t = t0 + (t1 - t0) * j / n
        pts.append((xm + e + r * math.cos(t), zs + r * math.sin(t)))
    # the right half: centred at xm - e, from the crown down to 0
    t0, t1 = math.atan2(hgt, e), 0.0
    for j in range(1, n + 1):
        t = t0 + (t1 - t0) * j / n
        pts.append((xm - e + r * math.cos(t), zs + r * math.sin(t)))
    return pts


def elevation():
    """The bridge's face, x and z, counter-clockwise: the deck along the top, the arches cut from below."""
    pts = [(X0, ZD), (X1, ZD), (X1, ZBOT)]
    for xl, xr in reversed(ARCH):
        pts.append((xr, ZBOT))
        pts.append((xr, ZS))
        pts.extend(reversed(arch_curve(xl, xr, ZS)[1:-1]))
        pts.append((xl, ZS))
        pts.append((xl, ZBOT))
    pts.append((X0, ZBOT))
    return pts


def extrude_xz(name, mat, pts, y0, y1):
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(px, y0, pz)) for px, pz in pts], [bm.verts.new(P(px, y1, pz)) for px, pz in pts])
    return finish(name, bm, mat, smooth_sides=False)


extrude_xz('bridge', M['vbStone'], elevation(), -BW / 2, BW / 2)
# the archivolts, a ring of voussoirs standing proud on each face
for i, (xl, xr) in enumerate(ARCH):
    inner = arch_curve(xl, xr, ZS)
    outer = arch_curve(xl, xr, ZS, grow=0.9)
    ring = inner + list(reversed(outer))
    for sgn in (-1, 1):
        extrude_xz(f'archivolt{i}{sgn}', M['vbRing'], ring, sgn * (BW / 2 + 0.12), sgn * (BW / 2 - 0.05))
# the cutwaters, pointed, upstream and downstream, with their sloping caps
CUT = bmesh.new()
ZC = ZS + 0.6
for i in range(len(ARCH) - 1):
    pl, pr = ARCH[i][1], ARCH[i + 1][0]
    pm = (pl + pr) / 2
    for sgn in (-1, 1):
        yb = sgn * (BW / 2 - 0.2)
        tip = sgn * (BW / 2 + 3.0)
        tri = [(pl, yb), (pm, tip), (pr, yb)]
        lo = [CUT.verts.new(P(px, py, ZBOT)) for px, py in tri]
        hi = [CUT.verts.new(P(px, py, ZC)) for px, py in tri]
        add_prism(CUT, lo, hi)
        apex = CUT.verts.new(P(pm, yb, ZC + 3.2))
        h2 = [CUT.verts.new(P(px, py, ZC)) for px, py in tri]
        CUT.faces.new((h2[0], h2[1], apex))
        CUT.faces.new((h2[1], h2[2], apex))
finish('cutwaters', CUT, M['vbStone'], smooth_sides=False)
# the cornice at the deck, the road and the parapets (opened for the kapija)
KX = (ARCH[5][0] + ARCH[5][1]) / 2      # the kapija over the middle arch
KL = 4.6                                # half its length
box('cornice', M['vbRing'], P(0.0, 0.0, ZD - 0.35), (L * S, (BW + 0.6) * S, 0.5 * S), bevel=0.0002)
box('road', M['vbRoad'], P(0.0, 0.0, ZD + 0.03), (L * S, (BW - 1.0) * S, 0.1 * S), bevel=0)
for sgn in (-1, 1):
    for xa, xb in ((X0, KX - KL), (KX + KL, X1)):
        box(f'parapet{sgn}{xa:.0f}', M['vbStone'], P((xa + xb) / 2, sgn * (BW / 2 - 0.25), ZD + 0.5), ((xb - xa) * S, 0.5 * S, 1.0 * S), bevel=0.0002)
        box(f'parapetCap{sgn}{xa:.0f}', M['vbRing'], P((xa + xb) / 2, sgn * (BW / 2 - 0.25), ZD + 1.06), ((xb - xa) * S, 0.62 * S, 0.14 * S), bevel=0.0001)
# the kapija: the terrace out over both sides on corbels, its parapets, the seats and the inscription
KW = BW / 2 + 2.6
box('kapija', M['vbStone'], P(KX, 0.0, ZD - 0.4), (2 * KL * S, 2 * KW * S, 0.85 * S), bevel=0.0002)
box('kapijaFloor', M['vbRoad'], P(KX, 0.0, ZD + 0.05), ((2 * KL - 0.6) * S, (2 * KW - 0.6) * S, 0.1 * S), bevel=0)
for sgn in (-1, 1):
    for j in range(7):
        xx = KX - KL + 0.7 + j * (2 * KL - 1.4) / 6
        box(f'kapijaCorbel{sgn}{j}', M['vbRing'], P(xx, sgn * (BW / 2 + 1.3), ZD - 1.5), (0.6 * S, 2.6 * S, 1.4 * S), bevel=0.0002)
    box(f'kapijaParapet{sgn}', M['vbStone'], P(KX, sgn * (KW - 0.25), ZD + 0.5), (2 * KL * S, 0.5 * S, 1.0 * S), bevel=0.0002)
    for xs_ in (-1, 1):
        box(f'kapijaSide{sgn}{xs_}', M['vbStone'], P(KX + xs_ * (KL - 0.25), sgn * (BW / 2 + 1.3), ZD + 0.5), (0.5 * S, 2.6 * S, 1.0 * S), bevel=0.0002)
# the seats (the sofa) on the downstream side, the inscription panel on the upstream side
box('sofa', M['vbRing'], P(KX, -(KW - 1.0), ZD + 0.3), ((2 * KL - 1.2) * S, 1.0 * S, 0.5 * S), bevel=0.0002)
box('sofaStep', M['vbRing'], P(KX, -(KW - 1.9), ZD + 0.12), ((2 * KL - 1.2) * S, 0.8 * S, 0.18 * S), bevel=0.0002)
box('inscription', M['vbStone'], P(KX, KW - 0.35, ZD + 2.2), (2.8 * S, 0.6 * S, 4.4 * S), bevel=0.0002)
box('inscriptionTop', M['vbRing'], P(KX, KW - 0.35, ZD + 4.6), (3.2 * S, 0.8 * S, 0.4 * S), bevel=0.0002)
box('tablet', M['vbMarble'], P(KX, KW - 0.7, ZD + 2.4), (2.0 * S, 0.1 * S, 2.6 * S), bevel=0)

# ------------------------------------------------------------------ the left bank's ramp, at a right angle on its small arches
RX0, RX1 = X0 - 6.6, X0 + 0.0
RY1, RYE = -BW / 2, -40.0      # from the bridge's end towards the camera
ZR = ZB + 1.4                  # where it comes down to


def ramp_top(y):
    if y >= RY1:
        return ZD
    return ZD + (ZR - ZD) * min(1.0, (RY1 - y) / (RY1 - RYE + 5.0))


def ramp_elevation():
    """The ramp's face, y and z: the top falling towards the camera, small arches cut from below."""
    top = [(BW / 2, ZD)] + [(RY1 - j * (RY1 - RYE) / 12, ramp_top(RY1 - j * (RY1 - RYE) / 12)) for j in range(13)]
    pts = list(top)
    pts.append((RYE, ZB - 2.0))
    arches = []
    ya = RY1 - 6.0
    zs = ZB + 0.2
    for k in range(4):
        yr, yl = ya, ya - 4.6                     # the arch from yr down to yl
        if ramp_top(yl) - (zs + 0.592 * 4.6) < 1.2:
            break
        arches.append((yl, yr))
        ya = yl - 2.6
    # walking back up the bottom towards +y, the arch nearest the end first
    for yl, yr in reversed(arches):
        pts.append((yl, ZB - 2.0))
        pts.append((yl, zs))
        pts.extend(arch_curve(yl, yr, zs, n=6)[1:-1])
        pts.append((yr, zs))
        pts.append((yr, ZB - 2.0))
    pts.append((BW / 2, ZB - 2.0))
    return pts


def extrude_yz(name, mat, pts, x0, x1):
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x0, py, pz)) for py, pz in pts], [bm.verts.new(P(x1, py, pz)) for py, pz in pts])
    return finish(name, bm, mat, smooth_sides=False)


# the bottom walk above goes from RYE back to +y, so the outline runs top (falling to -y) then bottom (rising to +y)
extrude_yz('ramp', M['vbStone'], ramp_elevation(), RX0, RX1)
box('rampBackParapet', M['vbStone'], P((RX0 + RX1) / 2, BW / 2 - 0.25, ZD + 0.5), ((RX1 - RX0) * S, 0.5 * S, 1.0 * S), bevel=0.0002)
for sgn, xx in ((-1, RX0 + 0.25), (1, RX1 - 0.25)):
    if sgn == 1:
        ys_ = [RY1 - j * (RY1 - RYE) / 12 for j in range(13)]
    else:
        ys_ = [BW / 2] + [RY1 - j * (RY1 - RYE) / 12 for j in range(13)]
    for ya, yb in zip(ys_, ys_[1:]):
        za, zb = ramp_top(ya), ramp_top(yb)
        bm = bmesh.new()
        lo = [bm.verts.new(P(xx - 0.25, ya, za)), bm.verts.new(P(xx + 0.25, ya, za)), bm.verts.new(P(xx + 0.25, yb, zb)), bm.verts.new(P(xx - 0.25, yb, zb))]
        hi = [bm.verts.new(P(xx - 0.25, ya, za + 1.0)), bm.verts.new(P(xx + 0.25, ya, za + 1.0)), bm.verts.new(P(xx + 0.25, yb, zb + 1.0)), bm.verts.new(P(xx - 0.25, yb, zb + 1.0))]
        add_prism(bm, lo, hi)
        finish(f'rampParapet{sgn}{ya:.0f}', bm, M['vbStone'], smooth_sides=False)
# the right bank's end: the road running down onto the bank
EX = X1 + 16.0
bm = bmesh.new()
prof = [(X1 - 0.5, ZD), (EX, ZB - 0.3), (EX, ZB - 2.5), (X1 - 0.5, ZB - 2.5)]
add_prism(bm, [bm.verts.new(P(px, -BW / 2, pz)) for px, pz in prof], [bm.verts.new(P(px, BW / 2, pz)) for px, pz in prof])
finish('approach', bm, M['vbStone'], smooth_sides=False)

# ------------------------------------------------------------------ the right bank's town and minaret, the left bank's poplars
HOUSES = [(92.0, 9.0, 8.0, 7.0), (99.0, -10.0, 7.0, 6.5), (90.0, -16.0, 8.0, 7.0), (86.0, -27.0, 8.0, 7.0), (95.0, -26.0, 7.5, 6.5), (80.0, 34.0, 8.0, 7.0), (78.0, 46.0, 8.0, 7.0)]
for k, (hx, hy, w, d) in enumerate(HOUSES):
    if rad(hx, hy) + 6.5 > RC:
        continue
    z = hm(hx, hy)
    box(f'house{k}', M['vbHouse'], P(hx, hy, z + 2.5), (w * S, d * S, 6.0 * S), bevel=0.0003)
    hip_roof(f'houseRoof{k}', M['vbTile'], P(hx, hy, 0).x, P(hx, hy, 0).y, P(0, 0, z + 5.5).z, w * S, d * S, 3.4 * S, over=0.6 * S)
HWIN = []
for k, (hx, hy, w, d) in enumerate(HOUSES):
    if rad(hx, hy) + 6.5 > RC:
        continue
    z = hm(hx, hy)
    for j in (-1, 1):
        c = P(hx + j * w * 0.25, hy - d / 2 - 0.05, z + 2.2)
        HWIN.append((c.x, c.y, c.z, 1.1 * S, 1.4 * S, (0, -1), 'rect'))
glazed('houseWindows', HWIN, M['vbHouse'], depth=0.1 * S)
# the minaret: its shaft, the balcony, the pencil roof, and the small mosque by it
MX, MY = 84.0, 22.0
zm = hm(MX, MY)
box('mosque', M['vbHouse'], P(MX + 6.0, MY + 3.0, zm + 3.0), (9.0 * S, 9.0 * S, 7.0 * S), bevel=0.0003)
hip_roof('mosqueRoof', M['vbTile'], P(MX + 6.0, MY + 3.0, 0).x, P(MX + 6.0, MY + 3.0, 0).y, P(0, 0, zm + 6.5).z, 9.0 * S, 9.0 * S, 3.8 * S, over=0.7 * S)
lathe('minaret', M['vbHouse'], [(r * S, z * S) for r, z in ((1.6, 0.0), (1.6, 3.0), (1.25, 3.5), (1.15, 18.0), (1.9, 18.6), (1.9, 19.4), (1.15, 19.6), (1.05, 23.0), (0.0, 23.0))], P(MX, MY, zm - 0.5), segs=16)
lathe('minaretRoof', M['vbLead'], [(1.2 * S, 0.0), (0.0, 6.0 * S)], P(MX, MY, zm + 22.4), segs=16)
cylinder('crescentRod', M['gold'], 0.08 * S, 1.6 * S, P(MX, MY, zm + 28.3), segs=6)
annulus('balconyRail', M['vbHouse'], 2.0 * S, 1.75 * S, P(0, 0, zm + 18.9).z, P(0, 0, zm + 20.0).z, segs=24, center=(MX * S, (MY - CY0) * S))


def poplar(name, x, y, h):
    z = hm(x, y)
    cylinder(name + 'Trunk', M['trunk'], 0.25 * S, 2.5 * S, P(x, y, z - 0.2), segs=8)
    lathe(name, M['vbPoplar'], [(r * S, zz * S) for r, zz in ((0.0, 0.0), (1.4, h * 0.08), (1.9, h * 0.35), (1.6, h * 0.65), (0.8, h * 0.9), (0.0, h))], P(x, y, z + 1.5), segs=16, smooth=True)


for k, (x, y) in enumerate(((-96.0, 14.0), (-90.0, 26.0), (-99.0, 32.0), (-84.0, 40.0), (-93.0, 46.0), (-76.0, 52.0), (-86.0, 58.0), (-102.0, -12.0), (-98.0, -26.0), (96.0, 40.0), (100.0, 4.0))):
    if rad(x, y) + 2.5 < RC and hm(x, y) > ZB - 1.5:
        poplar(f'poplar{k}', x, y, rng.uniform(11.0, 15.0))

for k, (x, y) in enumerate(((-74.0, -42.0), (-66.0, -60.0), (-60.0, 70.0), (66.0, 66.0), (74.0, -52.0), (62.0, -72.0))):
    if rad(x, y) + 5.0 < RC:
        z = hm(x, y)
        c = P(x, y, z)
        tree(f'tree{k}', c.x, c.y, h=rng.uniform(7.5, 9.5) * S, r=rng.uniform(3.4, 4.2) * S, z=c.z - 0.1 * S)

# ------------------------------------------------------------------ people on the bridge and the banks
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(600):
    u = rng.random()
    if u < 0.6:
        x, y, z = rng.uniform(X0 + 2.0, X1 - 2.0), rng.uniform(-BW / 2 + 1.2, BW / 2 - 1.2), ZD + 0.08
    elif u < 0.8:
        x, y, z = rng.uniform(KX - KL + 1.0, KX + KL - 1.0), rng.uniform(-KW + 1.0, KW - 1.0), ZD + 0.1
    else:
        x, y = rng.uniform(-100.0, 100.0), rng.uniform(-60.0, 60.0)
        z = hm(x, y)
        if z < ZB - 0.5 or abs(y) < BW + 4.0:
            continue
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 22:
        break

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('visegrad-bridge')
