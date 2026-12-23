# The Leifeng Pagoda by West Lake in Hangzhou, in the high-quality look (hq.py, parts.py), laid out in
# metres: the pagoda on the low rise of the south shore, its stone terraces with their balustrades and
# stair, five octagonal storeys of bronze walls between dark columns, lattice doors on every face, the
# brackets under each flaring roof with its upturned corners and ridges, the walkways round the upper
# storeys with their railings, and the tall spire. Before it the lake: a willow-lined causeway with its
# path crossing the water, a hump-backed stone bridge in it, a pavilion on a stone platform out on the
# water reached by a zigzag bridge, the three stone lanterns, lotus pads in flower and a covered boat.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P west-lake.py -- west-lake-1024.png 1024 west-lake.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(975)
PL = Plan(0.04, origin=(0.0, 3.0))
S = PL.S



def dressed(name, base, mortar, vary, w, h, squash=0.72):
    """Big dressed blocks in uneven courses: ashlar with its joints near the stone's colour, the blocks
    shortened on every third course and the courses set off unevenly, so they never read as brick."""
    mat = ashlar(name, base, mortar, vary, w, h, S, rough=0.88)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.offset, node.offset_frequency = 0.37, 2
            node.squash, node.squash_frequency = squash, 3
            node.inputs['Color2'].default_value = (0.95, 0.94, 0.93, 1)
        if node.bl_idname == 'ShaderNodeBump':
            node.inputs['Strength'].default_value = 0.22                # shallow joints: dressed stone, not brick
    return cavity(mat, 0.03, 0.5)


M['wlStone'] = dressed('wlStone', '#d6d2c6', '#c2beb2', '#d0ccc0', 2.4, 0.9)
M['wlWhite'] = cavity(material('wlWhite', '#e9e6dd', 0.6, vary='#dfdcd2', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['wlWall'] = cavity(material('wlWall', '#a17c47', 0.45, vary='#96723f', vary_scale=10, metallic=0.4), 0.02, 0.5)
M['wlCol'] = material('wlCol', '#5f4329', 0.45, metallic=0.4)
M['wlGold'] = cavity(material('wlGold', '#c49d4c', 0.35, vary='#b58f42', vary_scale=12, metallic=0.6), 0.02, 0.55)
M['wlRoof'] = cavity(banded(material('wlRoof', '#7f6537', 0.4, vary='#735a30', vary_scale=14, metallic=0.5), 'Z', 0.314 / (0.3 * S), strength=0.25), 0.02, 0.55)
M['wlLattice'] = material('wlLattice', '#3f2f22', 0.7)
M['wlWood'] = material('wlWood', '#5b3e27', 0.6)
M['wlAwning'] = material('wlAwning', '#3b3a36', 0.8)
M['wlTile'] = material('wlTile', '#4b4f52', 0.6)
M['wlWillow'] = material('wlWillow', '#8fb852', 0.8, vary='#80a948', vary_scale=14, bump=0.3, bump_scale=160)
M['wlFrond'] = material('wlFrond', '#a5c962', 0.8, vary='#97bc55', vary_scale=14, bump=0.3, bump_scale=160)
M['wlPad'] = material('wlPad', '#4f8a3b', 0.6, vary='#5d9845', vary_scale=20)
M['wlLotus'] = material('wlLotus', '#eaa7c4', 0.5)
M['wlGrass'] = material('wlGrass', '#6fa246', 0.9, vary='#62943f', vary_scale=12, bump=0.3, bump_scale=200)
M['wlPath'] = material('wlPath', '#cbbf9f', 0.9, vary='#c0b493', vary_scale=40, bump=0.2, bump_scale=300)
M['wlPave'] = ashlar('wlPave', '#cfcabd', '#b2ad9f', '#c6c1b3', 1.0, 1.0, S)
M['wlWater'] = material('wlWater', '#5d97a6', 0.1, vary='#68a2b0', vary_scale=4, coat=0.8, bump=0.06, bump_scale=40)
M['wlBank'] = material('wlBank', '#a59a80', 0.9, vary='#988d74', vary_scale=20, bump=0.5, bump_scale=120)
M['wlSoil'] = material('wlSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['wlSideSand'] = cavity(banded(material('wlSideSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['wlClay'] = banded(material('wlClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

PG = (-3.0, 18.0)                                # the pagoda
HZ = 3.0                                         # the rise's top
WZ = -0.8                                        # the lake
CY, CW, CZ = -12.0, 5.0, 0.5                     # the causeway's middle, width and height
GAP = (3.0, 10.0)                                # the bridge's span through it
PAV = (-10.0, -24.0)                             # the pavilion on the water
STOREYS = [(8.5, 7.2), (7.9, 6.3), (7.3, 6.1), (6.7, 5.9), (6.1, 5.7)]   # each storey's radius and height


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def shore(X):
    return 0.5 + 1.5 * math.sin(X / 13.0 + 0.6)


# ------------------------------------------------------------------ the ground: the rise and its shore, the causeway, the lake
def gh(X, Y):
    u = Y - shore(X)
    if u > 0.0:
        d = math.hypot(X - PG[0], Y - PG[1])
        return 0.3 + (HZ - 0.3) * (1.0 - smooth(14.0, 30.0, d)) * smooth(0.0, 5.0, u)
    z = WZ + (0.3 - WZ) * smooth(-1.6, 0.0, u)
    c = abs(Y - CY)
    if not GAP[0] - 0.6 < X < GAP[1] + 0.6:
        z = max(z, WZ + (CZ - WZ) * smooth(CW / 2 + 1.2, CW / 2, c))
    return z


NAMES = ['wlGrass', 'wlPath', 'wlPave', 'wlWater', 'wlBank', 'wlSoil', 'wlSideSand', 'wlClay']
GRASS, PATH, PAVE, WATER, BANK, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    zz = gh(X, Y)
    if zz < WZ + 0.12:
        return WATER
    if zz < 0.2:
        return BANK
    u = Y - shore(X)
    if u < 0.0:
        return PATH if abs(Y - CY) < 1.4 else GRASS
    if math.hypot(X - PG[0], Y - PG[1]) < 16.5 or abs(X - PG[0]) < 3.2 and Y < PG[1]:
        return PAVE
    if abs(X - 20.0 - 2.0 * math.sin(Y / 5.0)) < 1.1 or 0.0 < u < 1.8:
        return PATH
    return GRASS


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
COLS = bmesh.new()


def ring_pts(cx, cy, R, n=8, rot=math.pi / 8):
    return [(cx + R * math.cos(rot + 2 * math.pi * k / n), cy + R * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def flared_roof(cx, cy, z0, r_body, r_eave, r_top, rise, lift, n=8, rot=math.pi / 8, role='roof'):
    """A roof flaring out from a storey: its soffit, the eaves with their corners turned up, the hollow
    slopes rising to the storey above."""
    bm = K.bm(role)

    def ring(R, z, up):
        vs = []
        for k in range(n):
            a = rot + 2 * math.pi * k / n
            vs.append(bm.verts.new(PL.p(cx + R * math.cos(a), cy + R * math.sin(a), z + up)))
            am, rm = a + math.pi / n, R * math.cos(math.pi / n)
            vs.append(bm.verts.new(PL.p(cx + rm * math.cos(am), cy + rm * math.sin(am), z)))
        return vs
    rings = [ring(r_body, z0 - 0.45, 0.0), ring(r_eave, z0 - 0.45, lift), ring(r_eave, z0, lift),
             ring(r_eave * 0.55 + r_top * 0.45, z0 + rise * 0.3, lift * 0.35), ring(r_top, z0 + rise, 0.0)]
    m = 2 * n
    for ra, rb in zip(rings, rings[1:]):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((ra[i], ra[j], rb[j], rb[i]))
    bm.faces.new(rings[-1])
    bm.faces.new(list(reversed(rings[0])))
    for k in range(n):
        a = rot + 2 * math.pi * k / n
        p0 = PL.p(cx + (r_top - 0.2) * math.cos(a), cy + (r_top - 0.2) * math.sin(a), z0 + rise + 0.1)
        p1 = PL.p(cx + (r_eave + 0.1) * math.cos(a), cy + (r_eave + 0.1) * math.sin(a), z0 + lift + 0.2)
        bar(f'ridge{role}{z0:.0f}{k}', M['wlGold'], p0, p1, 0.32 * S)
        K.blob('gold', cx + (r_eave + 0.25) * math.cos(a), cy + (r_eave + 0.25) * math.sin(a), z0 + lift + 0.45, 0.32, 1.3)


# ------------------------------------------------------------------ the pagoda: terraces, stair, storeys, roofs, walkways, spire
px, py = PG
K.solid('stone', ring_pts(px, py, 14.0), HZ - 1.5, HZ + 2.2)
K.band('white', ring_pts(px, py, 14.0), HZ + 1.9, HZ + 2.25, 0.25)
K.parapet(ring_pts(px, py, 13.6), HZ + 2.25, closed=True, h=1.0, spacing=0.9, role='white')
K.solid('stone', ring_pts(px, py, 11.2), HZ + 2.1, HZ + 4.0)
K.band('white', ring_pts(px, py, 11.2), HZ + 3.7, HZ + 4.05, 0.22)
K.parapet(ring_pts(px, py, 10.8), HZ + 4.05, closed=True, h=1.0, spacing=0.9, role='white')


def stair(cx, y_top, z0, z1, w, n, tread=0.5):
    """A flight of n steps down from a terrace's edge at y_top (height z1) towards -y, to z0, between low walls."""
    rise = (z1 - z0) / n
    prof = [(y_top + 0.3, z0 - 0.6), (y_top + 0.3, z1)]
    for k in range(n):
        prof += [(y_top - k * tread, z1 - k * rise), (y_top - k * tread, z1 - (k + 1) * rise)]
    prof.append((y_top - (n - 1) * tread, z0 - 0.6))
    K.prism_x('white', cx - w / 2, cx + w / 2, prof)
    run = (n - 1) * tread + 0.3
    for sx in (-1, 1):
        K.relief('stone', cx + sx * (w / 2 + 0.25), y_top, 1.0, 0.0, -0.25, 0.25,
                 [(0.3, z1 + 0.6), (0.3, z0 - 0.6), (-run, z0 - 0.6), (-run, z0 + 0.5)])


ap1, ap2 = 14.0 * math.cos(math.pi / 8), 11.2 * math.cos(math.pi / 8)
stair(px, py - ap1, gh(px, py - ap1 - 3.0), HZ + 2.2, 6.0, 7)
stair(px, py - ap2, HZ + 2.2, HZ + 4.0, 5.0, 5)

z = HZ + 4.0
for s, (R, h) in enumerate(STOREYS):
    body = ring_pts(px, py, R)
    K.solid('wall', body, z - 0.3, z + h - 1.8)
    K.band('gold', body, z + h - 2.6, z + h - 1.8, 0.55)
    K.band('gold', body, z - 0.3, z + 0.35, 0.25)
    for k in range(8):
        a = math.pi / 8 + math.pi / 4 * k
        bmesh.ops.create_cone(COLS, cap_ends=True, segments=12, radius1=0.42 * S, radius2=0.42 * S, depth=(h - 2.4) * S,
                              matrix=Matrix.Translation(PL.p(px + (R + 0.15) * math.cos(a), py + (R + 0.15) * math.sin(a), z + (h - 2.4) / 2 - 0.1)))
        am = math.pi / 4 * k
        ap = R * math.cos(math.pi / 8)
        fx, fy = px + ap * math.cos(am), py + ap * math.sin(am)
        K.opening('gold', fx, fy, z + 0.4, 2.8, h - 3.0, math.cos(am), math.sin(am), 'rect', 0.26)
        K.opening('lattice', fx, fy, z + 0.55, 2.3, h - 3.35, math.cos(am), math.sin(am), 'round', 0.34)
        for t in (-2.3, 2.3):                    # the brackets under the eaves, either side of the door
            K.turned_box('gold', fx - t * math.sin(am) + 0.3 * math.cos(am), fy + t * math.cos(am) + 0.3 * math.sin(am), 0.7, 0.6, z + h - 3.05, z + h - 2.55, am)
    nxt = STOREYS[s + 1][0] if s + 1 < len(STOREYS) else 1.6
    flared_roof(px, py, z + h - 1.8, R + 0.2, R + 3.2, nxt + 0.25, 1.85, 0.9)
    z += h
    if s + 1 < len(STOREYS):
        K.band('stone', ring_pts(px, py, nxt), z - 0.35, z, 1.3)
        K.parapet(ring_pts(px, py, nxt + 1.2), z, closed=True, h=0.95, spacing=0.8, role='gold')
lathe('spire', M['wlGold'], [(1.5 * S, 0.0), (1.3 * S, 1.0 * S), (0.9 * S, 1.3 * S), (1.1 * S, 2.0 * S), (0.5 * S, 2.6 * S), (0.75 * S, 3.4 * S),
                              (0.35 * S, 3.9 * S), (0.55 * S, 4.6 * S), (0.25 * S, 5.2 * S), (0.4 * S, 5.8 * S), (0.12 * S, 6.6 * S), (0.0, 8.0 * S)],
      PL.p(px, py, z - 0.2), segs=16, smooth=True)

# ------------------------------------------------------------------ the causeway's hump-backed bridge
bx = (GAP[0] + GAP[1]) / 2
half, arch = (GAP[1] - GAP[0]) / 2 + 2.2, 3.0
prof = [(-half, WZ - 0.4), (-arch, WZ - 0.4)] + [(-arch * math.cos(math.pi * k / 12), WZ - 0.4 + (arch + 0.6) * math.sin(math.pi * k / 12)) for k in range(1, 12)]
prof += [(arch, WZ - 0.4), (half, WZ - 0.4), (half, CZ + 0.1)] + [(half - 2 * half * k / 16, CZ + 0.1 + 2.3 * math.sin(math.pi * k / 16)) for k in range(1, 16)] + [(-half, CZ + 0.1)]
K.relief('stone', bx, CY, 0.0, -1.0, -2.6, 2.6, prof)
for s in (-1, 1):
    pts = [(bx - half + 2 * half * k / 16, CZ + 0.1 + 2.3 * math.sin(math.pi * k / 16)) for k in range(17)]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        yy = CY + s * 2.45
        bm = K.bm('white')
        add_prism(bm, [bm.verts.new(PL.p(xa, yy + dy, za + dz)) for dy, dz in ((-0.12, 0.0), (0.12, 0.0), (0.12, 0.95), (-0.12, 0.95))],
                  [bm.verts.new(PL.p(xb, yy + dy, zb + dz)) for dy, dz in ((-0.12, 0.0), (0.12, 0.0), (0.12, 0.95), (-0.12, 0.95))])
K.relief('white', bx, CY - 2.6, 0.0, -1.0, -0.05, 0.12, [(u, z) for u, z in prof[2:13]] + [(arch + 0.5, WZ - 0.4), (-arch - 0.5, WZ - 0.4)])

# ------------------------------------------------------------------ the pavilion on the water and its zigzag bridge
vx, vy = PAV
P2 = 4.0                                         # the platform's half size
K.box('stone', vx - P2, vy - P2, vx + P2, vy + P2, WZ - 0.6, 0.6)
K.band('white', [(vx - P2, vy - P2), (vx + P2, vy - P2), (vx + P2, vy + P2), (vx - P2, vy + P2)], 0.35, 0.65, 0.15)
K.parapet([(vx - 1.3, vy + P2 - 0.3), (vx - P2 + 0.3, vy + P2 - 0.3), (vx - P2 + 0.3, vy - P2 + 0.3), (vx + P2 - 0.3, vy - P2 + 0.3),
           (vx + P2 - 0.3, vy + P2 - 0.3), (vx + 1.3, vy + P2 - 0.3)], 0.6, h=0.85, spacing=0.9, role='white')
for sx in (-1, 1):
    for sy in (-1, 1):
        bmesh.ops.create_cone(COLS, cap_ends=True, segments=12, radius1=0.25 * S, radius2=0.25 * S, depth=3.2 * S,
                              matrix=Matrix.Translation(PL.p(vx + sx * 2.3, vy + sy * 2.3, 2.2)))
K.band('wood', [(vx - 2.45, vy - 2.45), (vx + 2.45, vy - 2.45), (vx + 2.45, vy + 2.45), (vx - 2.45, vy + 2.45)], 3.45, 3.85, 0.05)
K.east_roof('pavRoof', M['wlTile'], vx, vy, 3.8, 7.2, 7.2, 0.5, 2.6, 0.9, rolls=True, curve=1.2)
zig = [(vx, vy + P2), (vx + 1.8, vy + 5.5), (vx, vy + 7.0), (vx + 1.6, vy + 8.8)]
for (xa, ya), (xb, yb) in zip(zig, zig[1:]):
    a = math.atan2(yb - ya, xb - xa)
    L = math.hypot(xb - xa, yb - ya)
    K.turned_box('white', (xa + xb) / 2, (ya + yb) / 2, L + 1.4, 1.4, 0.05, 0.4, a)
    for t in (0.0, 1.0):
        K.box('stone', xa + (xb - xa) * t - 0.3, ya + (yb - ya) * t - 0.3, xa + (xb - xa) * t + 0.3, ya + (yb - ya) * t + 0.3, WZ - 0.4, 0.06)


# ------------------------------------------------------------------ willows on the causeway, trees on the rise, lanterns, lotus, the boat
def willow(x, y, h, z):
    """A weeping willow: its crown and the fronds hanging round it nearly to the ground."""
    cylinder(f'willow{x:+.0f}{y:+.0f}', M['trunk'], 0.3 * S, h * 0.7 * S, PL.p(x, y, z), segs=10, r2=0.2 * S)
    K.blob('willow', x, y, z + h * 0.8, 2.0, 0.72)
    for k in range(11):
        a = 2 * math.pi * k / 11 + rng.uniform(-0.2, 0.2)
        rr = rng.uniform(1.45, 1.85)
        K.blob('frond', x + rr * math.cos(a), y + rr * math.sin(a), z + h * 0.52 + rng.uniform(-0.3, 0.3), 0.55, 3.0)


for k in range(18):                              # along the causeway, a side at a time, the water showing between
    wx, wy = -37.0 + 4.4 * k, CY + (2.0 if k % 2 else -2.0)
    if not GAP[0] - 2.5 < wx < GAP[1] + 2.5 and PL.r(wx, wy) < PL.reach - 2.6:
        willow(wx, wy, 7.0, CZ)
for x, y, h, r in ((-22.0, 13.0, 8.5, 3.4), (-20.0, 25.0, 9.0, 3.6), (14.0, 24.0, 8.5, 3.4), (16.0, 13.0, 8.0, 3.2), (6.0, 32.0, 8.0, 3.0),
                   (-13.0, 33.0, 8.0, 3.0), (-28.0, 5.0, 7.5, 3.0), (25.0, 9.0, 7.5, 3.0), (26.0, 19.0, 8.0, 3.0)):
    if PL.r(x, y) < PL.reach - r - 0.5:
        tree(f'tree{x:+.0f}{y:+.0f}', *PL.xy(x, y), h=h * S, r=r * S, mat='leafDark', z=PL.p(0, 0, gh(x, y) - 0.2).z)
for x, y in ((14.0, -26.0), (19.0, -21.5), (24.0, -17.5)):
    cylinder(f'lanternBase{x:+.0f}', M['wlStone'], 0.45 * S, 1.6 * S, PL.p(x, y, WZ - 0.4), segs=12)
    K.blob('stone', x, y, WZ + 1.9, 0.8, 0.85)
    lathe(f'lanternTop{x:+.0f}', M['wlStone'], [(0.85 * S, 0.0), (0.2 * S, 0.65 * S), (0.25 * S, 0.85 * S), (0.0, 1.25 * S)], PL.p(x, y, WZ + 2.55), segs=12)
LOTUS = [(2.0, -28.0, 7.0, 2.5), (-22.0, -21.0, 4.0, 2.5), (20.0, -4.0, 5.0, 2.0)]   # beds: middle and half sizes
PADS = []                                        # (x, y, r): pads never overlap, as touching flat tops render black
for k in range(160):
    a, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random())
    lx, ly, rx, ry = LOTUS[k % 3]
    x, y, pr = lx + rx * r * math.cos(a), ly + ry * r * math.sin(a), rng.uniform(0.55, 0.85)
    if PL.r(x, y) < PL.reach - 1.5 and gh(x, y) < WZ + 0.05 and math.hypot(x - vx, y - vy) > 6.0 and \
            all(math.hypot(x - qx, y - qy) > pr + qr + 0.08 for qx, qy, qr in PADS):
        PADS.append((x, y, pr))
        cylinder(f'pad{k}', M['wlPad'], pr * S, 0.06 * S, PL.p(x, y, WZ + 0.02), segs=14)
        if len(PADS) % 3 == 1:
            K.blob('lotus', x, y, WZ + 0.45, 0.3, 1.2)
BX, BYb = 6.0, -20.0
hull = [(BX - 4.0, BYb - 1.1), (BX + 3.0, BYb - 1.1), (BX + 4.4, BYb), (BX + 3.0, BYb + 1.1), (BX - 4.0, BYb + 1.1), (BX - 4.6, BYb)]
K.solid('wood', hull, WZ - 0.4, WZ + 0.5)
K.prism_x('awning', BX - 2.0, BX + 1.8, [(BYb - 1.0, WZ + 0.45), (BYb + 1.0, WZ + 0.45), (BYb + 1.0, WZ + 1.1), (BYb, WZ + 1.65), (BYb - 1.0, WZ + 1.1)])
spots = [(rng.uniform(-32.0, 30.0), CY + rng.uniform(-1.0, 1.0), CZ) for _ in range(9)] + [(px + rng.uniform(-9.0, 9.0), py - 11.5, HZ + 2.25) for _ in range(4)]
spots += [(vx + 1.0, vy - 1.0, 0.6), (vx - 1.5, vy + 1.5, 0.6), (BX - 3.2, BYb, WZ + 0.5), (-2.0, 1.5), (-16.0, 1.0), (12.0, 2.0)]
K.people(spots, PL.people_scale(), seed=975)

finish('columns', COLS, M['wlCol'])
K.build({'stone': M['wlStone'], 'white': M['wlWhite'], 'wall': M['wlWall'], 'gold': M['wlGold'], 'roof': M['wlRoof'], 'lattice': M['wlLattice'],
         'wood': M['wlWood'], 'awning': M['wlAwning'], 'willow': M['wlWillow'], 'frond': M['wlFrond'], 'lotus': M['wlLotus']})
TURN = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('west-lake')
