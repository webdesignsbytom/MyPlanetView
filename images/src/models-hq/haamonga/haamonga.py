# Ha'amonga 'a Maui, Tonga, in the high-quality look (hq.py, parts.py), laid out in metres: the trilithon
# raised about 1200, its two great uprights of coral limestone some five metres high, weathered, lichened
# and pitted, the lintel laid across them in notches cut into their tops; the mown lawn round it, the
# path to it, coconut palms and low tropical shrubs behind, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P haamonga.py -- haamonga-1024.png 1024 haamonga.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5402)
PL = Plan(0.16, origin=(0.0, 1.0))
S = PL.S
M['hmStone'] = layered('hmStone', ['#aaa498', '#8f897d', '#b7b1a5', '#7b756a', '#9d978b'], scale=3.0, distortion=4.5, detail=4.0, rough=0.95, bump=0.9, bump_scale=40)
M['hmLichen'] = material('hmLichen', '#6f7160', 0.95, vary='#5f6151', vary_scale=9, bump=0.8, bump_scale=60)
M['hmLawn'] = material('hmLawn', '#74a646', 0.9, vary='#689a3e', vary_scale=7, bump=0.25, bump_scale=200)
M['hmPath'] = material('hmPath', '#cdbf9c', 0.92, vary='#c0b18d', vary_scale=24, bump=0.4, bump_scale=360)
M['hmShrub'] = material('hmShrub', '#3f7a35', 0.85, vary='#366c2e', vary_scale=8, bump=0.3, bump_scale=90)
M['hmFlower'] = material('hmFlower', '#d2473a', 0.7, vary='#c13d31', vary_scale=8)
M['palm'] = material('hmPalm', '#4f8a3c', 0.8, vary='#457b34', vary_scale=8)
M['trunk'] = material('hmTrunk', '#8a7458', 0.9, vary='#7b664c', vary_scale=10, bump=0.4, bump_scale=150)
Z0 = 0.03


def on_path(mx, my):
    return abs(mx - 0.15 * my) < 0.9 and my < -1.2


land = ground_tile(lambda x, y: Z0 * S, [M['hmLawn'], M['hmPath']],
                   lambda z, nz, x, y: 1 if on_path(x / S + PL.ox, y / S + PL.oy) else 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rough_block(name, x0, x1, y0, y1, z0, z1, amp=0.12, seed=0.0, notch=None):
    """A weathered block of coral limestone: a box worn and pitted all over, lichen low on it and on
    its top; `notch` (depth, x0, x1) cuts the seat for the lintel into its top."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=7, use_grid_fill=True)
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    for v in bm.verts:
        u = v.co.copy()
        x, y, z = cx + u.x * (x1 - x0), cy + u.y * (y1 - y0), cz + u.z * (z1 - z0)
        if notch and u.z > 0.49 and notch[1] < x < notch[2]:
            z -= notch[0]
        n = u.normalized()
        wear = amp * (0.5 * math.sin(3.1 * x + seed) * math.sin(2.3 * y + 1.7 * z) + 0.35 * math.sin(7.3 * z + 1.3 * x + seed)
                      + 0.25 * math.sin(11.0 * y - 5.0 * x + 2.0 * seed))
        edge = max(abs(u.x), abs(u.y), abs(u.z))
        x, y, z = x + n.x * wear - u.x * 0.12 * (edge > 0.45), y + n.y * wear - u.y * 0.12 * (edge > 0.45), z + n.z * wear * 0.6
        v.co = PL.p(x, y, z)
    bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median()
        f.material_index = 1 if (c.z - G) / S < z0 + 0.9 + 0.3 * math.sin(c.x / S * 2.0) or f.normal.z > 0.8 else 0
    return multi(name, bm, [M['hmStone'], M['hmLichen']], smooth=True)


# ------------------------------------------------------------------ the trilithon: two uprights, the lintel seated in their tops
GAP, UW, UD, UH = 3.3, 1.6, 3.6, 5.0       # the opening, an upright's width (along the lintel), depth, height
for sx in (-1, 1):
    xa, xb = sorted((sx * GAP / 2, sx * (GAP / 2 + UW)))
    rough_block(f'upright{sx}', xa, xb, -UD / 2, UD / 2, Z0 - 0.4, Z0 + UH, amp=0.22, seed=1.0 + sx,
                notch=(0.45, min(xa, xb) - 1.0, max(xa, xb) + 1.0))
rough_block('lintel', -GAP / 2 - UW + 0.1, GAP / 2 + UW - 0.1, -0.7, 0.7, Z0 + UH - 0.45, Z0 + UH + 0.15, amp=0.12, seed=3.3)

# ------------------------------------------------------------------ palms and shrubs behind, a few flowers, people
for k, (x, y) in enumerate(((-5.8, 4.4), (5.9, 4.8))):          # breadfruit trees behind
    p = PL.p(x, y, Z0)
    tree(f'tree{k}', p.x, p.y, h=0.46, r=0.19, z=p.z)
for k in range(18):
    a = rng.uniform(math.radians(20), math.radians(160))
    r = rng.uniform(5.4, 7.6)
    x, y = r * math.cos(a), 1.0 + r * math.sin(a) * 0.9
    K.blob('shrub', x, y, Z0 + 0.35, rng.uniform(0.5, 0.85), 0.8)
    if k % 3 == 0:
        K.blob('flower', x + 0.3, y - 0.3, Z0 + 0.7, 0.25, 0.8)
K.people([(-1.0, -3.4, Z0), (0.8, -4.2, Z0), (3.4, -1.2, Z0)], PL.people_scale() * 0.55, seed=5402)
K.build({'shrub': M['hmShrub'], 'flower': M['hmFlower'], 'palm': M['palm'], 'trim': M['hmStone']})

# turned a little so the opening and one upright's side both show
R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('haamonga')
