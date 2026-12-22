# Haeinsa, Korea, in the high-quality look (hq.py, parts.py), laid out in metres: the Janggyeong Panjeon,
# the depositories of the Tripitaka Koreana, standing for the temple. The two long halls of fifteen bays
# side by side, Sudarajang in front and Beopbojeon behind, with the two small halls closing the courtyard
# at its ends: their plain weathered timber frames on granite bases, the white plaster between, the
# slatted windows of different sizes front and back that keep the woodblocks aired, the grey tiled roofs;
# the granite terrace they stand on, its stair up to the passage through the front hall; the three-storey
# stone pagoda in the court below; pines, people. The main hall and the temple's other buildings are
# left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P haeinsa.py -- haeinsa-1024.png 1024 haeinsa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5309)
PL = Plan(0.031, origin=(0.0, 2.0))
S = PL.S
M['hsWood'] = material('hsWood', '#75583f', 0.8, vary='#684d36', vary_scale=20, bump=0.15, bump_scale=200)
M['hsPlaster'] = material('hsPlaster', '#ede7dc', 0.85, vary='#e3dccf', vary_scale=20)
M['hsGranite'] = masonry('hsGranite', '#aaa59b', '#86817a', scale=60, rough=0.85, vary='#9f9a90')
M['hsTile'] = material('hsTile', '#4b4f55', 0.65, vary='#43474c', vary_scale=14, bump=0.1, bump_scale=200)
M['hsEarth'] = material('hsEarth', '#cbb994', 0.93, vary='#bfad86', vary_scale=14, bump=0.4, bump_scale=300)
M['hsCourt'] = material('hsCourt', '#d3c6a8', 0.92, vary='#c8ba9b', vary_scale=12, bump=0.35, bump_scale=300)
M['hsMoss'] = material('hsMoss', '#7f9c55', 0.9, vary='#718e4a', vary_scale=8, bump=0.3, bump_scale=200)
M['hsPagoda'] = material('hsPagoda', '#b9b3a6', 0.85, vary='#aca598', vary_scale=14, bump=0.3, bump_scale=200)
M['hsPine'] = material('hsPine', '#3f6a3a', 0.85, vary='#365c32', vary_scale=10, bump=0.3, bump_scale=90)
Z0 = 0.12
ZT = Z0 + 2.2                              # the terrace's top
TX0, TX1, TY0, TY1 = -36.0, 36.0, -15.0, 25.0


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if abs(mx) < 14.0 and -32.0 < my < TY0:
        return 1                                                # the court below, swept earth
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['hsEarth'], M['hsCourt'], M['hsMoss']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the granite terrace, its earth top, the stair
K.box('granite', TX0, TY0, TX1, TY1, Z0 - 0.4, ZT - 0.1)
K.box('court', TX0 + 0.4, TY0 + 0.4, TX1 - 0.4, TY1 - 0.4, ZT - 0.1, ZT)
for k in range(9):
    K.box('granite', -3.0, TY0 - 4.2 + k * 0.45, 3.0, TY0 + 0.4, Z0 - 0.3, Z0 + (k + 1) * (ZT - Z0) / 9)
for sx in (-1, 1):
    K.box('granite', sx * 3.0 - 0.3, TY0 - 4.3, sx * 3.0 + 0.3, TY0 + 0.4, Z0 - 0.3, ZT + 0.3)

# ------------------------------------------------------------------ the halls: timber frame, plaster, slatted windows, the grey tiled roof
BAY = 4.0


def hall(cx, cy, bays, depth, wall_h, big_front, gate=False, name='hall'):
    """A depository hall of `bays` bays along x, its front to -y; big_front puts the large slatted
    windows low on the front and high on the back (as Sudarajang), else the other way about."""
    L = bays * BAY
    x0, x1, y0, y1 = cx - L / 2, cx + L / 2, cy - depth / 2, cy + depth / 2
    K.box('granite', x0 - 0.8, y0 - 0.8, x1 + 0.8, y1 + 0.8, ZT - 0.2, ZT + 0.45)
    K.box('plaster', x0, y0, x1, y1, ZT + 0.45, ZT + wall_h)
    K.band('wood', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ZT + wall_h - 0.7, ZT + wall_h, 0.12)
    K.band('wood', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ZT + 0.45, ZT + 0.75, 0.08)
    for k in range(bays + 1):
        x = x0 + k * BAY
        for y in (y0, y1):
            K.box('granite', x - 0.45, y - 0.45, x + 0.45, y + 0.45, ZT + 0.4, ZT + 0.7)
            K.box('wood', x - 0.25, y - 0.25, x + 0.25, y + 0.25, ZT + 0.7, ZT + wall_h)
    for y in (y0 + depth / 3, y1 - depth / 3):
        for x in (x0, x1):
            K.box('wood', x - 0.25, y - 0.25, x + 0.25, y + 0.25, ZT + 0.7, ZT + wall_h)
    for k in range(bays):
        x = x0 + (k + 0.5) * BAY
        if gate and k == bays // 2:
            K.opening('shade', x, y0, ZT + 0.45, 2.6, wall_h - 1.3, 0.0, -1.0, 'rect', depth + 0.4)
            continue
        for face, ny in ((y0, -1.0), (y1, 1.0)):
            big_low = big_front if ny < 0 else not big_front
            for z, w, h in ((ZT + 1.2, 2.6 if big_low else 1.6, 1.4 if big_low else 0.8), (ZT + wall_h - 1.95, 1.6 if big_low else 2.6, 0.8 if big_low else 1.25)):
                K.opening('shade', x, face, z, w, h, 0.0, ny, 'rect', 0.3)
                n = int(w / 0.3)
                for j in range(1, n):
                    sx = x - w / 2 + j * w / n
                    K.box('wood', sx - 0.05, face + ny * 0.02 - 0.06, sx + 0.05, face + ny * 0.02 + 0.06, z, z + h)
    K.east_roof(name + 'Roof', M['hsTile'], cx, cy, ZT + wall_h + 0.2, L + 3.4, depth + 3.6, L - 1.0, 3.4, 0.35, gable=0.92, gable_mat=M['hsWood'],
                roll_r=0.14, roll_step=0.7, ridge_h=0.6)


hall(0.0, -6.0, 15, 9.0, 4.2, True, gate=True, name='sudarajang')
hall(0.0, 15.0, 15, 9.0, 4.2, False, name='beopbojeon')
for sx in (-1, 1):
    hall(sx * 26.0, 4.5, 2, 6.0, 3.4, True, name=f'sagan{sx}')

# ------------------------------------------------------------------ the three-storey stone pagoda in the court below
PX, PY, Q = -9.0, -27.0, 1.45                 # its place, and its scale over the old drawing
K.box('pagoda', PX - 2.6 * Q, PY - 2.6 * Q, PX + 2.6 * Q, PY + 2.6 * Q, Z0 - 0.2, Z0 + 0.7 * Q)
K.box('pagoda', PX - 2.1 * Q, PY - 2.1 * Q, PX + 2.1 * Q, PY + 2.1 * Q, Z0 + 0.7 * Q, Z0 + 1.6 * Q)
z = Z0 + 1.6 * Q
for k, (w, h) in enumerate(((1.6, 1.6), (1.25, 0.75), (1.1, 0.7))):
    w, h = w * Q, h * Q
    K.box('pagoda', PX - w / 2, PY - w / 2, PX + w / 2, PY + w / 2, z, z + h)
    K.east_roof(f'pagodaRoof{k}', M['hsPagoda'], PX, PY, z + h, (2.6 - 0.25 * k) * Q, (2.6 - 0.25 * k) * Q, 0.0, 0.45 * Q, 0.12 * Q, rolls=False, curve=0.5, ridge_h=0.1, hips=False)
    z += h + 0.45 * Q
K.box('pagoda', PX - 0.3 * Q, PY - 0.3 * Q, PX + 0.3 * Q, PY + 0.3 * Q, z, z + 0.4 * Q)
bar('pagodaFinial', M['iron'], PL.p(PX, PY, z + 0.4 * Q), PL.p(PX, PY, z + 2.0 * Q), 0.2 * S)

# ------------------------------------------------------------------ pines round the terrace, people
for k, (x, y, h) in enumerate(((-28.0, 29.0, 0.3), (-20.0, 31.0, 0.26), (26.0, 30.0, 0.3), (37.0, 14.0, 0.26), (-39.0, 6.0, 0.24),
                               (39.0, -6.0, 0.24), (-30.0, -24.0, 0.22), (20.0, -30.0, 0.22), (32.0, -20.0, 0.2))):
    p = PL.p(x, y, Z0)
    (fir if k % 3 == 0 else tree)(f'pine{k}', p.x, p.y, h=h, r=0.075 if k % 3 == 0 else 0.1, z=p.z, mat='leafDark' if k % 3 == 0 else 'leaf')
K.people([(rng.uniform(-24.0, 24.0), rng.uniform(-0.5, 9.5), ZT) for _ in range(4)] + [(rng.uniform(-6.0, 10.0), rng.uniform(-30.0, -21.0), Z0) for _ in range(4)],
         PL.people_scale(), seed=5309)
K.build({'granite': M['hsGranite'], 'court': M['hsCourt'], 'plaster': M['hsPlaster'], 'wood': M['hsWood'], 'shade': M['shadow'],
         'pagoda': M['hsPagoda'], 'trim': M['hsGranite'], 'glass': M['shadow']})

# turned so the front hall's long side faces the camera
R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('haeinsa')
