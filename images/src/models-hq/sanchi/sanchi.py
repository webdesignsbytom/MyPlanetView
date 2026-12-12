# The Great Stupa at Sanchi in the high-quality look (hq.py), laid out in metres: the great hemisphere of
# stone on its round terrace, the terrace's railing and the double stair up to it on the south, the square
# railing of the harmika on top and the three stone umbrellas on their pole; round it the paved path and
# the massive stone railing of posts, three crossbars and a rounded coping, open at the four points of the
# compass, where the four toranas stand, each two square pillars carrying three architraves that end in
# spiral volutes; the lawns of the hill, little votive stupas, the small Gupta temple with its pillared
# porch, trees, and pilgrims. The elephants, lions, dwarfs, yakshis and scenes carved on the gateways are
# sculpture and are left out.
# Run: blender -b --factory-startup -P sanchi.py -- sanchi-1024.png 1024 sanchi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(250)
M['scLawn'] = material('scLawn', '#69ad42', 0.85, vary='#75b84d', vary_scale=8, bump=0.2, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['scLawn']
M['scDome'] = masonry('scDome', '#bcae91', '#a89a7f', scale=38.0, vary='#a99a7e')
M['scVotive'] = material('scVotive', '#bba98a', 0.8, vary='#a8977a', vary_scale=8, bump=0.25, bump_scale=120)
M['scStone'] = material('scStone', '#cdb48a', 0.75, vary='#b9a077', vary_scale=10, bump=0.15, bump_scale=160)
M['scGate'] = material('scGate', '#c6a978', 0.75, vary='#b39566', vary_scale=10, bump=0.2, bump_scale=160)
M['scPath'] = material('scPath', '#d9c9a6', 0.9, vary='#cbb994', vary_scale=30, bump=0.2, bump_scale=400)

S = 0.038               # metres to the tile's units
CX0, CY0 = 0.0, 0.0
RC = (PLINTH_R - 0.006) / S
RD, HD = 18.3, 16.5     # the dome's radius and height
RT, ZT = 20.6, 4.3      # the terrace
RR = 25.5               # the ground railing
GATES = [-math.pi / 2, 0.0, math.pi / 2, math.pi]


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
STONE, GATE = bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def arc(bm, cx, cy, r_out, r_in, z0, z1, a0, a1, segs):
    """A piece of a ring from angle a0 to a1 (a whole ring when a1 - a0 is 2 pi)."""
    pts_o = [(cx + r_out * math.cos(a0 + (a1 - a0) * k / segs), cy + r_out * math.sin(a0 + (a1 - a0) * k / segs)) for k in range(segs + 1)]
    pts_i = [(cx + r_in * math.cos(a0 + (a1 - a0) * k / segs), cy + r_in * math.sin(a0 + (a1 - a0) * k / segs)) for k in range(segs + 1)]
    for k in range(segs):
        quad = [pts_o[k], pts_o[k + 1], pts_i[k + 1], pts_i[k]]
        add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in quad], [bm.verts.new(P(x, y, z1)) for x, y in quad])


def railing(cx, cy, r, h, gaps, post=0.62, spacing=1.7, thick=0.42):
    """A Buddhist stone railing (vedika): octagonal posts, three lens-shaped crossbars, a rounded coping."""
    n = int(2 * math.pi * r / spacing)
    for k in range(n):
        a = 2 * math.pi * k / n
        if any(abs(math.remainder(a - g, 2 * math.pi)) < w for g, w in gaps):
            continue
        q = P(cx + r * math.cos(a), cy + r * math.sin(a), 0.0)
        bmesh.ops.create_cone(STONE, cap_ends=True, cap_tris=False, segments=8, radius1=post / 2 * S, radius2=post / 2 * S, depth=h * S,
                              matrix=Matrix.Translation((q.x, q.y, q.z + h / 2 * S - 0.2 * S)))
    edges = sorted([(g - w) % (2 * math.pi) for g, w in gaps])
    runs = []
    for g, w in sorted(gaps, key=lambda t: t[0] % (2 * math.pi)):
        runs.append(((g + w) % (2 * math.pi), None))
    starts = sorted([(g + w) % (2 * math.pi) for g, w in gaps])
    ends = sorted([(g - w) % (2 * math.pi) for g, w in gaps])
    for a0 in starts:
        a1 = min([e for e in ends if e > a0] or [ends[0] + 2 * math.pi])
        seg = max(4, int((a1 - a0) * r / 1.2))
        for z in (0.22 * h, 0.45 * h, 0.68 * h):
            arc(STONE, cx, cy, r + thick / 2, r - thick / 2, z, z + 0.15 * h, a0, a1, seg)
        arc(STONE, cx, cy, r + post * 0.6, r - post * 0.6, 0.88 * h, 1.02 * h, a0, a1, seg)
        arc(STONE, cx, cy, r + post * 0.45, r - post * 0.45, 1.02 * h, 1.1 * h, a0, a1, seg)


def torana(g, r):
    """A gateway facing outwards at angle g: two pillars, capitals, three architraves with spiral ends."""
    c, s_ = math.cos(g), math.sin(g)
    def L(u, v, z):
        return P(r * c + v * c - u * s_, r * s_ + v * s_ + u * c, z)
    def blk(u0, u1, v0, v1, z0, z1):
        pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        add_prism(GATE, [GATE.verts.new(L(u, v, z0)) for u, v in pts], [GATE.verts.new(L(u, v, z1)) for u, v in pts])
    for u in (-3.1, 3.1):
        blk(u - 0.42, u + 0.42, -0.42, 0.42, -0.2, 6.3)                               # the pillars
        blk(u - 0.6, u + 0.6, -0.6, 0.6, 6.3, 7.5)                                    # the capitals
        blk(u - 0.42, u + 0.42, -0.42, 0.42, 7.5, 7.7)
    for k, z in enumerate((7.7, 9.3, 10.9)):
        half = 5.2 + 0.25 * k
        n = 10
        prof = []
        for i in range(n + 1):
            u = -half + 2 * half * i / n
            lift = 0.18 * (abs(u) / half) ** 2
            prof.append((u, z + lift))
        top = [(u, zz + 0.62) for u, zz in reversed(prof)]
        poly = prof + top
        add_prism(GATE, [GATE.verts.new(L(u, -0.3, zz)) for u, zz in poly], [GATE.verts.new(L(u, 0.3, zz)) for u, zz in poly])
        for sgn in (-1, 1):                                                           # the volutes
            q = L(sgn * (half + 0.15), 0.0, z + 0.18 + 0.31)
            m = Matrix.Translation(q) @ Vector((c, s_, 0.0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cone(GATE, cap_ends=True, cap_tris=False, segments=16, radius1=0.5 * S, radius2=0.5 * S, depth=0.7 * S, matrix=m)
        if k < 2:
            for u in (-3.1, 3.1):
                blk(u - 0.42, u + 0.42, -0.25, 0.25, z + 0.62, z + 1.6)
            for u in (-1.6, 0.0, 1.6):
                blk(u - 0.16, u + 0.16, -0.2, 0.2, z + 0.62, z + 1.6)
    for u in (-3.1, 0.0, 3.1):                                                        # the finials on top
        blk(u - 0.22, u + 0.22, -0.22, 0.22, 11.52, 12.6 if u == 0.0 else 12.1)
    q = L(0.0, 0.0, 13.3)
    m = Matrix.Translation(q) @ Vector((c, s_, 0.0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    annulus(f'wheel{g:.1f}', M['scGate'], 0.75 * S, 0.5 * S, -0.08 * S, 0.08 * S, segs=20, matrix=m)


# ------------------------------------------------------------------ the dome, its terrace and stair, the harmika
prof = []
for k in range(13):
    t = (math.pi / 2) * 0.86 * k / 12
    prof.append((RD * math.cos(t), HD * math.sin(t)))
prof.append((0.0, prof[-1][1]))
lathe('anda', M['scDome'], [(r * S, z * S) for r, z in [(RD, -0.2)] + prof], P(0.0, 0.0, 0.0), segs=96, smooth=True)
ZTOP = prof[-1][1]
annulus('terrace', M['scStone'], RT * S, (RD - 1.2) * S, P(0, 0, -0.2).z, P(0, 0, ZT).z, segs=96, center=P(0, 0, 0)[:2])
annulus('terraceTop', M['scPath'], (RT - 0.05) * S, (RD - 1.0) * S, P(0, 0, ZT - 0.05).z, P(0, 0, ZT + 0.06).z, segs=96, center=P(0, 0, 0)[:2])
annulus('terraceBand', M['scStone'], (RT + 0.15) * S, (RT - 0.4) * S, P(0, 0, ZT - 0.6).z, P(0, 0, ZT - 0.2).z, segs=96, center=P(0, 0, 0)[:2])
n = int(2 * math.pi * (RT - 0.4) / 1.3)                                              # the terrace's railing
for k in range(n):
    a = 2 * math.pi * k / n
    if abs(math.remainder(a + math.pi / 2, 2 * math.pi)) < 0.11:
        continue
    q = P((RT - 0.4) * math.cos(a), (RT - 0.4) * math.sin(a), ZT)
    bmesh.ops.create_cone(STONE, cap_ends=True, segments=8, radius1=0.22 * S, radius2=0.22 * S, depth=1.5 * S, matrix=Matrix.Translation((q.x, q.y, q.z + 0.75 * S)))
for z in (ZT + 0.5, ZT + 1.0):
    arc(STONE, 0.0, 0.0, RT - 0.27, RT - 0.53, z, z + 0.16, -math.pi / 2 + 0.11, 3 * math.pi / 2 - 0.11, 120)
arc(STONE, 0.0, 0.0, RT - 0.17, RT - 0.63, ZT + 1.45, ZT + 1.7, -math.pi / 2 + 0.11, 3 * math.pi / 2 - 0.11, 120)
box3(STONE, -2.2, -RT - 3.2, 2.2, -RT + 1.0, -0.2, ZT)                                 # the double stair
for sgn in (-1, 1):
    for i in range(9):
        x0, x1 = sorted((sgn * 2.2, sgn * (2.2 + 9.0 * (9 - i) / 9)))
        box3(STONE, x0, -RT - 3.2, x1, -RT - 1.0, -0.2, ZT * (i + 1) / 9)
    x0, x1 = sorted((sgn * 2.2, sgn * 11.2))
    for i in range(9):
        xa, xb = sorted((sgn * 2.2, sgn * (2.2 + 9.0 * (9 - i) / 9)))
        box3(STONE, xa, -RT - 3.5, xb, -RT - 3.2, -0.2, ZT * (i + 1) / 9 + 0.9)
box3(STONE, -2.2, -RT - 3.5, 2.2, -RT - 3.2, -0.2, ZT + 0.9)
HZ = ZTOP - 0.3                                                                       # the harmika and the umbrellas
for sgn in (-1, 1):
    box3(STONE, -3.0, sgn * 3.0 - 0.3, 3.0, sgn * 3.0 + 0.3, HZ, HZ + 2.2)
    box3(STONE, sgn * 3.0 - 0.3, -3.0, sgn * 3.0 + 0.3, 3.0, HZ, HZ + 2.2)
for sgn in (-1, 1):
    box3(STONE, -3.4, sgn * 3.0 - 0.45, 3.4, sgn * 3.0 + 0.45, HZ + 2.2, HZ + 2.55)
    box3(STONE, sgn * 3.0 - 0.45, -3.0, sgn * 3.0 + 0.45, 3.0, HZ + 2.2, HZ + 2.55)
cylinder('chattraPole', M['scStone'], 0.3 * S, 6.2 * S, P(0.0, 0.0, HZ), segs=12)
for k, (z, r) in enumerate(((HZ + 3.4, 2.4), (HZ + 4.6, 1.9), (HZ + 5.7, 1.4))):
    lathe(f'chattra{k}', M['scStone'], [(0.3 * S, 0.0), (r * S, 0.1 * S), (r * S, 0.32 * S), (0.3 * S, 0.5 * S)], P(0.0, 0.0, z), segs=24)

# ------------------------------------------------------------------ the paths, the railing, the gateways
annulus('innerPath', M['scPath'], (RR - 0.2) * S, (RT - 0.2) * S, G - 0.004, P(0, 0, 0.06).z, segs=128, center=P(0, 0, 0)[:2])
annulus('outerPath', M['scPath'], (RR + 4.5) * S, (RR + 0.4) * S, G - 0.004, P(0, 0, 0.05).z, segs=128, center=P(0, 0, 0)[:2])
for g in GATES:
    c, s_ = math.cos(g), math.sin(g)
    pts = [(RR * c - 2.6 * s_, RR * s_ + 2.6 * c), (60 * c - 2.6 * s_, 60 * s_ + 2.6 * c), (60 * c + 2.6 * s_, 60 * s_ - 2.6 * c), (RR * c + 2.6 * s_, RR * s_ - 2.6 * c)]
    slab(f'gatePath{g:.1f}', M['scPath'], clip_to_plinth([P(x, y, 0)[:2] for x, y in pts], 0.05), G - 0.004, P(0, 0, 0.04).z, margin=0.05)
railing(0.0, 0.0, RR, 3.1, [(g, 0.135) for g in GATES])
for g in GATES:
    torana(g, RR + 1.6)

# ------------------------------------------------------------------ Temple 17, votive stupas, trees, pilgrims
TX, TY = 26.0, -19.0
box3(STONE, TX - 4.2, TY - 3.0, TX + 4.2, TY + 3.0, -0.2, 1.0)
box3(STONE, TX - 3.0, TY - 0.5, TX + 3.0, TY + 2.6, 1.0, 5.6)
for u in (-2.7, -0.9, 0.9, 2.7):
    box3(STONE, TX + u - 0.32, TY - 2.7, TX + u + 0.32, TY - 2.06, 1.0, 4.8)
box3(STONE, TX - 3.4, TY - 3.0, TX + 3.4, TY + 3.0, 4.8, 5.9)
spec_ = []
q = P(TX, TY - 0.5, 1.0)
spec_.append((q.x, q.y, q.z, 1.4 * S, 2.6 * S, (0.0, -1.0), 'rect'))
windows('templeDoor', M['shadow'], spec_, depth=0.4 * S)
for x, y, r in ((-24.0, 24.0, 2.6), (-30.0, 14.0, 1.8), (20.0, 26.0, 2.2), (28.0, 16.0, 1.6), (-10.0, 33.0, 2.0), (8.0, 34.0, 1.5)):
    if rad(x, y) + r > RC - 1.5:
        continue
    box3(STONE, x - r - 0.4, y - r - 0.4, x + r + 0.4, y + r + 0.4, -0.2, 0.7)
    lathe(f'votive{x:.0f}{y:.0f}', M['scVotive'], [(r * S, 0.0), (r * 0.98 * S, r * 0.35 * S), (r * 0.8 * S, r * 0.72 * S), (r * 0.45 * S, r * 0.95 * S), (0.0, r * 1.0 * S)],
          P(x, y, 0.7), segs=32, smooth=True)
    cylinder(f'votivePole{x:.0f}{y:.0f}', M['scStone'], 0.12 * S, r * 0.8 * S, P(x, y, 0.7 + r * 0.95), segs=8)
for x, y in ((-34.0, -6.0), (-32.0, 8.0), (-22.0, 30.0), (0.0, 37.0), (14.0, 34.0), (33.0, 4.0), (35.0, -6.0), (-31.0, -16.0)):
    if rad(x, y) < RC - 4.0:
        tree(f'tree{x:.0f}{y:.0f}', (x - CX0) * S, (y - CY0) * S, h=9.0 * S * 1.15, r=3.2 * S, mat='leaf')
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [((RR - 2.5) * math.cos(a), (RR - 2.5) * math.sin(a)) for a in [rng.uniform(-2.6, -0.5) for _ in range(9)]] + \
        [(rng.uniform(-2.4, 2.4), rng.uniform(-36.0, -29.0)) for _ in range(5)] + [(rng.uniform(-14.0, 14.0), rng.uniform(-31.0, -28.0)) for _ in range(6)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'pilgrim{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'yellow', 'white', 'blue', 'green')), scale=SC, z=q.z + 0.06 * S + 0.0005)
for k in range(5):
    a = rng.uniform(-2.4, -0.7)
    q = P((RT - 1.6) * math.cos(a), (RT - 1.6) * math.sin(a), ZT + 0.06)
    person(f'terracePilgrim{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'yellow')), scale=SC, z=q.z)

finish('stone', STONE, M['scStone'], smooth_sides=False)
finish('gateways', GATE, M['scGate'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sanchi')
