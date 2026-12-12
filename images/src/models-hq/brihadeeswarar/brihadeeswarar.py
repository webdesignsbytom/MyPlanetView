# The Brihadeeswarar Temple in Thanjavur in the high-quality look (hq.py), laid out in metres: Rajaraja
# Chola's great granite temple: the vimana, a stepped pyramid of thirteen tiers, each ringed by its
# parapet of little shrines (square ones with domed caps at the corners, barrel-roofed ones in the
# middle of each side), on its two-storey ground floor of pilasters and niches and its moulded plinth,
# crowned by the octagonal cupola and the gilt kalasha; the mandapas in front, the porch with its
# steps, the pavilion of Nandi, the inner gateway tower (the Rajarajan gopuram) with its barrel-vaulted
# top and pots, the colonnaded cloister round the lawns, and the smaller shrine of Subrahmanya. The
# great Nandi bull and the deities of the niches are sculpture and are left out: the pavilion and the
# niches stand empty.
# Run: blender -b --factory-startup -P brihadeeswarar.py -- brihadeeswarar-1024.png 1024 brihadeeswarar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1010)
M['btStone'] = material('btStone', '#cfa978', 0.75, vary='#bf9767', vary_scale=20, bump=0.3, bump_scale=240)
M['btShade'] = material('btShade', '#b98f60', 0.8, vary='#a88054', vary_scale=20, bump=0.3, bump_scale=240)
M['btLight'] = material('btLight', '#ddbd90', 0.75, vary='#cdab7e', vary_scale=20, bump=0.3, bump_scale=240)
M['btDark'] = material('btDark', '#2c2522', 0.6)
M['btPave'] = material('btPave', '#d6c4a4', 0.85, vary='#c4b190', vary_scale=40, bump=0.2, bump_scale=300)

S = 0.0252              # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = -4.0, 12.0   # the composition's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


BEFORE = set(bpy.data.objects)
stone, shade, light = bmesh.new(), bmesh.new(), bmesh.new()
WIN, CAPS, GOLD = [], [], []


def window(x, y, z, w, h, n, shape='round'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def barrel(bm, x0, y0, x1, y1, z, r):
    """A barrel roof (a half-cylinder) from (x0, y0) to (x1, y1) at height z."""
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    arc = [(r * math.cos(math.pi * k / 8), r * math.sin(math.pi * k / 8)) for k in range(9)]
    front = [bm.verts.new(P(x0 + nx * u, y0 + ny * u, z + v)) for u, v in arc]
    back = [bm.verts.new(P(x1 + nx * u, y1 + ny * u, z + v)) for u, v in arc]
    add_prism(bm, front, back)


def kuta(bm, x, y, z, w, h):
    """A little square shrine with a domed cap."""
    box(bm, x - w / 2, y - w / 2, x + w / 2, y + w / 2, z, z + h)
    q = P(x, y, z + h + w * 0.32)
    CAPS.append(((q.x, q.y, q.z), w * 0.58 * S, 0.9))


def hara(bm, cx, cy, s, z, depth=1.2, h=1.0, cam=True):
    """The parapet of little shrines round the ledge of side s at height z, centred on (cx, cy)."""
    hs = s / 2 - depth / 2 - 0.15
    for sx in (-1, 1):
        for sy in (-1, 1):
            kuta(bm, cx + sx * hs, cy + sy * hs, z, depth, h)
    for k in range(4):
        a = math.pi / 2 * k
        ux, uy = math.cos(a), math.sin(a)              # outward
        tx, ty = -uy, ux
        mx, my = cx + ux * hs, cy + uy * hs
        L = max(1.2, 0.26 * s)
        x0, y0, x1, y1 = mx - tx * L / 2, my - ty * L / 2, mx + tx * L / 2, my + ty * L / 2
        box(bm, min(x0, x1) - abs(ux) * depth / 2, min(y0, y1) - abs(uy) * depth / 2, max(x0, x1) + abs(ux) * depth / 2, max(y0, y1) + abs(uy) * depth / 2, z, z + h * 0.8)
        barrel(bm, x0, y0, x1, y1, z + h * 0.8, depth * 0.48)
        if cam and (ux < -0.5 or uy < -0.5):
            window(mx + ux * depth / 2, my + uy * depth / 2, z + 0.2, 0.55 * depth, 0.55 * h, (ux, uy))
        for f in (-0.5, 0.5):                          # the little pavilions between
            d = (L / 2 + (hs - L / 2) / 2) * (1 if f > 0 else -1)
            if hs - L / 2 > depth * 1.3:
                kuta(bm, mx + tx * d, my + ty * d, z, depth * 0.7, h * 0.75)


# ------------------------------------------------------------------ the vimana
VX, VY = 20.0, 4.0
box(shade, VX - 17.0, VY - 17.0, VX + 17.0, VY + 17.0, 0.0, 0.9)          # the plinth's mouldings
box(stone, VX - 16.4, VY - 16.4, VX + 16.4, VY + 16.4, 0.9, 1.9)
box(shade, VX - 16.8, VY - 16.8, VX + 16.8, VY + 16.8, 1.9, 2.6)
box(stone, VX - 14.5, VY - 14.5, VX + 14.5, VY + 14.5, 2.6, 16.0)          # the two-storey ground floor
for z0, z1 in ((8.8, 9.8), (15.2, 16.4)):
    box(shade, VX - 15.3, VY - 15.3, VX + 15.3, VY + 15.3, z0, z1)
for k in range(4):                                                             # the projecting middle bays
    a = math.pi / 2 * k
    ux, uy = round(math.cos(a)), round(math.sin(a))
    cx, cy = VX + ux * 14.5, VY + uy * 14.5
    box(stone, cx - abs(uy) * 4.0 - abs(ux) * 0.0, cy - abs(ux) * 4.0, cx + abs(uy) * 4.0 + ux * 1.2, cy + abs(ux) * 4.0 + uy * 1.2, 2.6, 15.2)
for u in [-12.0 + 2.4 * j for j in range(11)]:                                 # pilasters and niches on the sides we see
    for zz in (3.0, 10.2):
        if abs(u) > 4.6:
            box(light, VX + u - 0.35, VY - 14.9, VX + u + 0.35, VY - 14.5, zz, zz + 5.0)
            box(light, VX - 14.9, VY + u - 0.35, VX - 14.5, VY + u + 0.35, zz, zz + 5.0)
for u in (-9.6, -7.2, -2.0, 2.0, 7.2, 9.6, 12.0):
    for zz in (3.6, 10.6):
        ys = VY - 14.5 - (1.2 if abs(u) < 4.0 else 0.0)
        window(VX + u - (0.0 if abs(u) < 4.0 else 1.2), ys, zz, 1.3, 4.0, (0, -1))
TIERS = 13
s, z = 28.4, 16.4
for i in range(TIERS):
    box(shade, VX - s / 2, VY - s / 2, VX + s / 2, VY + s / 2, z, z + 0.5)
    core = s - 3.0
    box(stone, VX - core / 2, VY - core / 2, VX + core / 2, VY + core / 2, z + 0.5, z + 2.95)
    hara(light, VX, VY, s, z + 0.5, depth=1.25, h=1.35)
    s -= 1.42
    z += 2.95
TOP = z
box(shade, VX - s / 2, VY - s / 2, VX + s / 2, VY + s / 2, TOP, TOP + 0.6)
prism(stone, ngon(VX, VY, 4.3, 8, math.radians(22.5)), TOP + 0.6, TOP + 3.0)  # the neck
for sx in (-1, 1):
    for sy in (-1, 1):
        kuta(light, VX + sx * (s / 2 - 0.8), VY + sy * (s / 2 - 0.8), TOP + 0.6, 1.2, 1.2)
lathe('cupola', M['btStone'], [(5.0 * S, 0.0), (5.7 * S, 1.2 * S), (5.6 * S, 2.6 * S), (4.6 * S, 4.2 * S), (2.8 * S, 5.4 * S), (0.9 * S, 6.0 * S), (0.0, 6.1 * S)],
      P(VX, VY, TOP + 3.0), segs=8, matrix=None)
for k in range(4):                                                             # the cupola's four great arched gables
    a = math.pi / 2 * k + math.pi
    ux, uy = math.cos(a), math.sin(a)
    window(VX + ux * 5.55, VY + uy * 5.55, TOP + 3.4, 2.0, 2.8, (ux, uy))
lathe('kalasha', M['gold'], [(0.9 * S, 0.0), (1.2 * S, 0.7 * S), (0.9 * S, 1.4 * S), (0.4 * S, 1.8 * S), (0.35 * S, 2.6 * S), (0.55 * S, 2.9 * S), (0.0, 3.8 * S)],
      P(VX, VY, TOP + 9.0), segs=16, smooth=True)

# ------------------------------------------------------------------ the mandapas, the porch
def flat_hall(x0, x1, hw, h, pil=2.4):
    box(stone, x0, VY - hw, x1, VY + hw, 0.0, h)
    box(shade, x0 - 0.4, VY - hw - 0.4, x1 + 0.4, VY + hw + 0.4, h, h + 0.7)
    for x in [x0 + 0.6 + pil * j for j in range(int((x1 - x0 - 1.2) / pil) + 1)]:
        box(light, x - 0.3, VY - hw - 0.35, x + 0.3, VY - hw, 1.0, h - 0.4)
    for x in [x0 + 0.6 + pil * (j + 0.5) for j in range(int((x1 - x0 - 1.2) / pil))]:
        window(x, VY - hw, 2.2, 1.0, 3.2, (0, -1))
    for k in range(int((x1 - x0) / 1.6) + 1):
        x = x0 + (x1 - x0) * k / int((x1 - x0) / 1.6)
        for yy in (VY - hw, VY + hw):
            q = P(x, yy, h + 1.2)
            CAPS.append(((q.x, q.y, q.z), 0.5 * S, 1.1))


box(shade, -31.0, VY - 11.0, VX - 14.5, VY + 11.0, 0.0, 1.6)                # the halls' plinth
flat_hall(VX - 22.0, VX - 14.5, 8.5, 14.0)
flat_hall(-21.0, VX - 22.0, 10.2, 11.5)
box(stone, -28.0, VY - 7.5, -21.0, VY + 7.5, 1.6, 2.2)                         # the open porch
for x in (-27.4, -24.8, -22.2):
    for y in [VY - 6.6 + 2.2 * j for j in range(7)]:
        box(light, x - 0.35, y - 0.35, x + 0.35, y + 0.35, 2.2, 8.6)
box(shade, -28.4, VY - 7.9, -21.0, VY + 7.9, 8.6, 9.4)
for k in range(9):
    q = P(-28.4 + 7.4 * k / 8, VY - 7.9, 10.0)
    CAPS.append(((q.x, q.y, q.z), 0.45 * S, 1.1))
for k in range(3):                                                             # the steps
    box(stone, -31.0 - k * 0.0 - 0.8 * (2 - k), VY - 3.0, -28.0, VY + 3.0, 0.0, 0.55 * (k + 1))

# ------------------------------------------------------------------ the Nandi pavilion (the bull left out)
NX = -38.0
box(shade, NX - 4.6, VY - 4.6, NX + 4.6, VY + 4.6, 0.0, 1.4)
for x in (NX - 3.8, NX - 1.3, NX + 1.3, NX + 3.8):
    for y in (VY - 3.8, VY - 1.3, VY + 1.3, VY + 3.8):
        if abs(x - NX) > 2.0 or abs(y - VY) > 2.0:
            box(light, x - 0.35, y - 0.35, x + 0.35, y + 0.35, 1.4, 7.4)
box(shade, NX - 5.0, VY - 5.0, NX + 5.0, VY + 5.0, 7.4, 8.2)
box(stone, NX - 3.6, VY - 3.6, NX + 3.6, VY + 3.6, 8.2, 9.4)
kuta(light, NX, VY, 9.4, 2.6, 1.0)

# ------------------------------------------------------------------ the Rajarajan gopuram
GX0, GX1, GHW = -55.0, -45.0, 11.0
box(shade, GX0 - 0.5, VY - GHW - 0.5, GX1 + 0.5, VY + GHW + 0.5, 0.0, 1.2)
box(stone, GX0, VY - GHW, GX1, VY + GHW, 1.2, 9.0)
box(shade, GX0 - 0.4, VY - GHW - 0.4, GX1 + 0.4, VY + GHW + 0.4, 9.0, 9.7)
window(GX1, VY, 1.2, 3.4, 6.6, (1, 0))
for y in (VY - 7.5, VY - 4.5, VY + 4.5, VY + 7.5):
    window(GX1, y, 3.0, 1.0, 3.0, (1, 0))
for y in [VY - GHW + 1.6 + 2.7 * j for j in range(8)]:
    box(light, GX0 - 0.35, y - 0.3, GX0, y + 0.3, 1.6, 8.6)
gz, gd, gw = 9.7, 10.0, 2 * GHW
for i in range(4):
    gd -= 1.2
    gw -= 2.6
    gx = (GX0 + GX1) / 2
    box(stone, gx - gd / 2 + 0.6, VY - gw / 2 + 0.6, gx + gd / 2 - 0.6, VY + gw / 2 - 0.6, gz, gz + 3.0)
    box(shade, gx - gd / 2, VY - gw / 2, gx + gd / 2, VY + gw / 2, gz + 3.0, gz + 3.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kuta(light, gx + sx * (gd / 2 - 0.7), VY + sy * (gw / 2 - 0.7), gz + 3.5, 1.1, 0.9)
    window(gx + gd / 2 - 0.6, VY, gz + 0.6, 1.2, 1.8, (1, 0))
    gz += 3.5
gx = (GX0 + GX1) / 2
barrel(light, gx, VY - gw / 2 + 0.8, gx, VY + gw / 2 - 0.8, gz, 2.6)
for k in range(5):
    y = VY - gw / 2 + 1.6 + (gw - 3.2) * k / 4
    lathe(f'gopuramkalasha{k}', M['gold'], [(0.45 * S, 0.0), (0.6 * S, 0.4 * S), (0.3 * S, 0.9 * S), (0.0, 1.6 * S)], P(gx, y, gz + 2.5), segs=12, smooth=True)
window(gx + 1.0, VY - gw / 2 + 0.8, gz + 0.2, 2.0, 2.0, (0, -1))

# ------------------------------------------------------------------ the shrine of Subrahmanya
SX, SY = -14.0, 26.0
box(shade, SX - 5.0, SY - 5.0, SX + 5.0, SY + 5.0, 0.0, 1.4)
box(stone, SX - 4.0, SY - 4.0, SX + 4.0, SY + 4.0, 1.4, 7.5)
window(SX, SY - 4.0, 2.0, 1.2, 3.2, (0, -1))
window(SX - 4.0, SY, 2.0, 1.2, 3.2, (-1, 0))
s2, z2 = 9.0, 7.5
for i in range(3):
    box(shade, SX - s2 / 2, SY - s2 / 2, SX + s2 / 2, SY + s2 / 2, z2, z2 + 0.4)
    box(stone, SX - s2 / 2 + 1.2, SY - s2 / 2 + 1.2, SX + s2 / 2 - 1.2, SY + s2 / 2 - 1.2, z2 + 0.4, z2 + 2.4)
    hara(light, SX, SY, s2, z2 + 0.4, depth=0.9, h=0.9, cam=False)
    s2 -= 1.5
    z2 += 2.4
lathe('shrinecupola', M['btLight'], [(2.6 * S, 0.0), (2.9 * S, 0.8 * S), (2.2 * S, 2.2 * S), (0.0, 3.0 * S)], P(SX, SY, z2), segs=8)
lathe('shrinekalasha', M['gold'], [(0.4 * S, 0.0), (0.55 * S, 0.4 * S), (0.25 * S, 0.9 * S), (0.0, 1.6 * S)], P(SX, SY, z2 + 3.0), segs=12, smooth=True)

# ------------------------------------------------------------------ the cloister
for x in [-42.0 + 3.0 * j for j in range(28)]:
    box(light, x - 0.35, 32.6, x + 0.35, 33.3, 0.0, 6.4)
box(stone, -43.0, 38.0, 46.0, 39.0, 0.0, 7.0)
box(shade, -43.4, 32.2, 46.4, 39.4, 6.4, 7.4)
for y in [-7.0 + 3.0 * j for j in range(14)]:
    box(light, 40.5, y - 0.35, 41.2, y + 0.35, 0.0, 6.4)
box(stone, 45.0, -8.0, 46.0, 32.2, 0.0, 7.0)
box(shade, 40.1, -8.4, 46.4, 32.2, 6.4, 7.4)

finish('stone', stone, M['btStone'], smooth_sides=False)
finish('stoneShade', shade, M['btShade'], smooth_sides=False)
finish('stoneLight', light, M['btLight'], smooth_sides=False)
windows('windows', M['btDark'], WIN, depth=0.4 * S)
blob_cloud('caps', M['btLight'], CAPS, subdivisions=1)

# ------------------------------------------------------------------ the paths, lawns, palms, people
def pave(name, x0, y0, x1, y1, w):
    a, b = P(x0, y0, 0.0), P(x1, y1, 0.0)
    paving_strip(name, a.x, a.y, b.x, b.y, w * S, tile=1.4 * S, gap=0.1 * S)


pave('axis', GX1 + 0.5, VY, -31.0, VY, 7.0)
pave('round', VX - 19.0, VY - 19.5, VX + 19.0, VY - 19.5, 4.0)
pave('round2', VX + 19.5, VY - 21.0, VX + 19.5, VY + 21.0, 4.0)
pave('front', -2.0, VY - 19.5, -2.0, -40.0, 4.0)
LEAF = []
PALMS = [(-50.0, -22.0), (-36.0, -30.0), (-22.0, -36.0), (12.0, -38.0), (30.0, -32.0), (44.0, -22.0), (-46.0, 26.0), (6.0, -30.0), (-58.0, 0.0), (22.0, -22.0)]
for k, (x, y) in enumerate(PALMS):
    if rad(x, y) > RC - 4.0:
        continue
    bar(f'palmtrunk{k}', M['trunk'], P(x, y, 0.0), P(x + 0.8, y + 0.4, 10.0), 0.55 * S)
    q = P(x + 0.8, y + 0.4, 10.1)
    LEAF.append(((q.x, q.y, q.z), 0.9 * S, 1.0))
    for j in range(9):
        a = 2 * math.pi * j / 9 + rng.uniform(-0.2, 0.2)
        for f in (0.2, 0.45, 0.7, 0.92):
            d = 4.4 * f
            q = P(x + 0.8 + d * math.cos(a), y + 0.4 + d * math.sin(a), 10.2 + 0.9 * f - 2.6 * f * f)
            LEAF.append(((q.x, q.y, q.z), (0.95 - 0.45 * f) * S, 0.45))
blob_cloud('palms', M['leaf'], LEAF, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
for k in range(16):
    if k < 9:
        x, y = rng.uniform(-44.0, -30.0), VY + rng.uniform(-3.0, 3.0)
    else:
        x, y = VX + rng.uniform(-18.0, 18.0), VY - 19.5 + rng.uniform(-1.5, 1.5)
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'white', 'yellow', 'green', 'blue')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('brihadeeswarar')
