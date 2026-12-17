# The pilgrimage church of St John of Nepomuk at Zelená Hora in the high-quality look (hq.py, parts.py),
# laid out in metres: Santini's church of the 1720s on its five-pointed star, its walls with pointed
# windows and oculi under a cornice, its pleated roof rising from the star's points to the drum, the drum
# with its windows, the dome, the lantern and its gilt star; the ring cloister round the pilgrims' field in
# ten bowed arcs, its arcade openings to the field and its tiled roof, five gates with their gables and
# passages, five chapels with their roofs and lanterns; white render and grey-pink trim; the field, the
# path to the church, the woods round the hilltop and the pilgrims.
# Run: blender -b --factory-startup -P zelena-hora.py -- zelena-hora-1024.png 1024 zelena-hora.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(690)
PL = Plan(0.04, origin=(0.0, 0.0))
S = PL.S
M['zhRender'] = cavity(material('zhRender', '#f1ede4', 0.72, vary='#e8e3d8', vary_scale=14, bump=0.04), 0.02, 0.45)
M['zhTrim'] = cavity(material('zhTrim', '#c6b7ae', 0.65, vary='#bcada3', vary_scale=14, bump=0.06, bump_scale=200), 0.02, 0.45)
M['zhRoof'] = banded(material('zhRoof', '#8f4a36', 0.75, vary='#7f412f', vary_scale=12), 'Z', 160.0, strength=0.3)
M['zhGravel'] = material('zhGravel', '#d9cfba', 0.95, vary='#cdc2ab', vary_scale=60, bump=0.15, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

PTS = [-math.pi / 2 + 2 * math.pi * k / 5 for k in range(5)]                                     # the star's points, one to the front
STAR = []
for a in PTS:
    STAR += [(12.0 * math.cos(a), 12.0 * math.sin(a)), (7.2 * math.cos(a + math.pi / 5), 7.2 * math.sin(a + math.pi / 5))]
WALL, DR, DZ0, DZ1 = 12.0, 6.4, 16.6, 21.6


def roof_faces(role, rings):
    """Quads between successive rings of points (each a list of (x, y, z)), closed round."""
    bm, pl = K.bm(role), K.pl
    vs = [[bm.verts.new(pl.p(*p)) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))


# ------------------------------------------------------------------ the church on its star
K.solid('render', STAR, -0.2, WALL)
K.plinth('trim', STAR, h=1.0, out=0.3)
K.cornice('trim', STAR, WALL, out=0.6, h=0.8)
for k in range(10):
    (ax, ay), (bx, by) = STAR[k], STAR[(k + 1) % 10]
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    if nx * (ax + bx) + ny * (ay + by) < 0:
        nx, ny = -nx, -ny
    mx, my = (ax + bx) / 2, (ay + by) / 2
    K.window(mx, my, 3.4, 1.4, 4.6, nx, ny, shape='pointed', frame='trim', glass='glass', hood='cornice', depth=0.35)
    K.opening('trim', mx, my, 9.0, 1.6, 1.6, nx, ny, 'round', 0.4)
    K.opening('glass', mx, my, 9.2, 1.2, 1.2, nx, ny, 'round', 0.5)
for a in PTS:                                                                                     # a portal in each bay between the points
    b = a + math.pi / 5
    K.portal(7.6 * math.cos(b), 7.6 * math.sin(b), 0.0, 1.6, 3.0, math.cos(b), math.sin(b), orders=1, shape='round', frame='trim', inner='shade', step=0.3)
roof_faces('roof', [[(x * 1.04, y * 1.04, WALL) for x, y in STAR],
                    [(DR * 1.02 * math.cos(math.atan2(y, x)), DR * 1.02 * math.sin(math.atan2(y, x)), DZ0 + 0.4) for x, y in STAR]])
lathe('drum', M['zhRender'], [(DR * S, 0.0), (DR * S, (DZ1 - DZ0 + 1.0) * S)], PL.p(0.0, 0.0, DZ0 - 1.0), segs=30)
K.cornice('trim', [(DR * math.cos(2 * math.pi * k / 30), DR * math.sin(2 * math.pi * k / 30)) for k in range(30)], DZ1, out=0.5, h=0.7)
for k in range(10):
    a = 2 * math.pi * (k + 0.5) / 10
    K.window(DR * math.cos(a), DR * math.sin(a), DZ0 + 1.0, 0.9, 2.6, math.cos(a), math.sin(a), shape='pointed', frame='trim', glass='glass', depth=0.3)
lathe('dome', M['zhRoof'], [(r * S, z * S) for r, z in ((DR + 0.4, 0.0), (DR, 1.2), (5.0, 3.0), (3.0, 4.4), (1.2, 5.0))], PL.p(0.0, 0.0, DZ1), segs=30, smooth=True)
LZ = DZ1 + 5.0
lathe('lantern', M['zhRender'], [(1.2 * S, 0.0), (1.2 * S, 2.4 * S), (1.45 * S, 2.4 * S), (1.45 * S, 2.8 * S), (0.0, 2.8 * S)], PL.p(0.0, 0.0, LZ), segs=10)
for k in range(5):
    a = 2 * math.pi * k / 5
    K.opening('dark', 1.2 * math.cos(a), 1.2 * math.sin(a), LZ + 0.5, 0.5, 1.4, math.cos(a), math.sin(a), 'round', 0.3)
lathe('lanternCap', M['zhRoof'], [(1.45 * S, 0.0), (0.5 * S, 1.0 * S), (0.15 * S, 1.7 * S)], PL.p(0.0, 0.0, LZ + 2.8), segs=12, smooth=True)
SZ = LZ + 5.6                                                                                     # the gilt star
lathe('starBall', M['gold'], [(0.0, 0.0), (0.32 * S, 0.22 * S), (0.32 * S, 0.42 * S), (0.0, 0.64 * S)], PL.p(0.0, 0.0, SZ - 0.32), segs=12, smooth=True)
for k in range(5):
    a = math.pi / 2 + 2 * math.pi * k / 5
    bar(f'starRay{k}', M['gold'], PL.p(0.0, 0.0, SZ), PL.p(1.1 * math.cos(a), 0.0, SZ + 1.1 * math.sin(a)), 0.16 * S)
cylinder('starStem', M['gold'], 0.08 * S, 1.2 * S, PL.p(0.0, 0.0, SZ - 1.4), segs=6)

# ------------------------------------------------------------------ the ring cloister: ten bowed arcs, five gates and five chapels
RC, HALF, BOW, AH = 26.0, 2.0, 2.4, 4.6
VERT = [-math.pi / 2 + 2 * math.pi * k / 10 for k in range(10)]
SUB = 6
ring = []
for k in range(10):
    for j in range(SUB):
        f = j / SUB
        a = VERT[k] + 2 * math.pi / 10 * f
        r = RC - BOW * math.sin(math.pi * f)
        ring.append((a, r))
n = len(ring)
pt = lambda a, r: (r * math.cos(a), r * math.sin(a))
for i in range(n):
    (a0, r0), (a1, r1) = ring[i], ring[(i + 1) % n]
    if i % SUB == 0:
        continue                                                                                  # the gate's or chapel's own place
    K.solid('render', [pt(a0, r0 + HALF), pt(a1, r1 + HALF), pt(a1, r1 - HALF), pt(a0, r0 - HALF)], -0.2, AH)
    am, rm = (a0 + a1) / 2, (r0 + r1) / 2
    if i % SUB != SUB - 1:
        K.opening('dark', *pt(am, rm - HALF), 0.6, 1.6, 2.8, -math.cos(am), -math.sin(am), 'round', 0.5)
roof_faces('roof', [[(*pt(a, r + HALF + 0.5), AH - 0.1) for a, r in ring], [(*pt(a, r), AH + 2.4) for a, r in ring], [(*pt(a, r - HALF - 0.5), AH - 0.1) for a, r in ring]])
for k, a in enumerate(VERT):
    cx, cy = pt(a, RC)
    if k % 2 == 0:                                                                                # a gate
        K.turned_box('render', cx, cy, 5.4, 6.0, -0.2, 7.2, a + math.pi / 2)
        tx, ty = -math.sin(a), math.cos(a)
        K.pediment(cx - tx * 2.7 + math.cos(a) * 3.0, cy - ty * 2.7 + math.sin(a) * 3.0, cx + tx * 2.7 + math.cos(a) * 3.0, cy + ty * 2.7 + math.sin(a) * 3.0,
                   7.2, 2.4, out=0.4, role='trim', fill='render')
        K.pediment(cx + tx * 2.7 - math.cos(a) * 3.0, cy + ty * 2.7 - math.sin(a) * 3.0, cx - tx * 2.7 - math.cos(a) * 3.0, cy - ty * 2.7 - math.sin(a) * 3.0,
                   7.2, 2.4, out=0.4, role='trim', fill='render')
        bm, pl = K.bm('roof'), K.pl
        e = [pl.p(cx + tx * s * 2.9 + math.cos(a) * d * 3.2, cy + ty * s * 2.9 + math.sin(a) * d * 3.2, 7.2) for s, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        rg = [pl.p(cx + math.cos(a) * d * 3.2, cy + math.sin(a) * d * 3.2, 9.6) for d in (-1, 1)]
        v = [bm.verts.new(p) for p in e + rg]
        bm.faces.new((v[0], v[3], v[5], v[4]))
        bm.faces.new((v[1], v[4], v[5], v[2]))
        for d in (-1, 1):
            K.opening('dark', cx + math.cos(a) * d * 3.0, cy + math.sin(a) * d * 3.0, 0.0, 2.2, 3.8, math.cos(a) * d, math.sin(a) * d, 'round', 0.5)
    else:                                                                                         # a chapel
        C = [(cx + 3.4 * math.cos(a + math.pi * m / 2.5), cy + 3.4 * math.sin(a + math.pi * m / 2.5)) for m in range(5)]
        K.solid('render', C, -0.2, 7.8)
        K.cornice('trim', C, 7.8, out=0.4, h=0.5)
        bm, pl = K.bm('roof'), K.pl
        base = [bm.verts.new(pl.p(x, y, 7.75)) for x, y in offset_outline(C, 0.35)]
        tip = bm.verts.new(pl.p(cx, cy, 11.2))
        for m in range(5):
            bm.faces.new((base[m], base[(m + 1) % 5], tip))
        bm.faces.new(list(reversed(base)))
        lathe(f'chapelLantern{k}', M['zhRender'], [(0.45 * S, 0.0), (0.45 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(cx, cy, 10.6), segs=8)
        lathe(f'chapelCap{k}', M['zhRoof'], [(0.6 * S, 0.0), (0.0, 1.0 * S)], PL.p(cx, cy, 11.5), segs=8)
        K.window(cx - 3.4 * 0.81 * math.cos(a), cy - 3.4 * 0.81 * math.sin(a), 3.0, 0.9, 2.2, -math.cos(a), -math.sin(a), shape='pointed', frame='trim', glass='glass', depth=0.3)

# ------------------------------------------------------------------ the path, the woods and the pilgrims
slab('path', M['zhGravel'], [PL.xy(x, y) for x, y in ((-1.6, -40.0), (1.6, -40.0), (1.6, -11.0), (-1.6, -11.0))], G - 0.003, G, margin=0.005)
for k in range(14):
    a = -math.pi / 2 + 2 * math.pi * (k + 0.5) / 14
    if min((a + math.pi / 2) % (2 * math.pi), (-a - math.pi / 2) % (2 * math.pi)) < 1.2:
        continue
    r = rng.uniform(32.0, 33.0)
    x, y = r * math.cos(a), r * math.sin(a)
    if PL.r(x, y) < PL.reach - 3.2:
        tree(f'tree{k}', *PL.xy(x, y), h=rng.uniform(7.5, 9.5) * S, r=2.8 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-14.0, 14.0), rng.uniform(-20.0, -13.0)) for _ in range(8)] + [(rng.uniform(-3.0, 3.0), rng.uniform(-34.0, -30.0)) for _ in range(3)],
         PL.people_scale(), seed=690)

K.build({'render': M['zhRender'], 'trim': M['zhTrim'], 'roof': M['zhRoof'], 'glass': M['window'], 'dark': M['shadow'], 'shade': M['shadow'],
         'door': M['door'], 'gold': M['gold'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('zelena-hora')
