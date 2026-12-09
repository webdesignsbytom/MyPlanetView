# The Amphitheatre of El Jem in the high-quality look (hq.py), laid out in metres: Thysdrus's great
# ellipse of honey-coloured sandstone, its outer wall in three storeys of arches between engaged
# half-columns under their cornices, with what is left of the attic over the back; the breach blown
# through its western side in 1695, the storeys stepping down to stumps where the radial walls and the
# vaults behind them show; inside, the dark arches of the ambulatory, the stepped seating of the cavea
# falling to the podium wall and the arena with its two underground galleries open in a cross; the
# paved square and the ring road round it, and El Jem's low white houses with their flat roofs, the
# mosque's minaret, date palms and olive trees, and people.
# Run: blender -b --factory-startup -P el-jem.py -- el-jem-1024.png 1024 el-jem.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(1695)
M['ej'] = material('ejStone', '#d4a465', 0.82, vary='#c08f52', vary_scale=14, bump=0.22, bump_scale=180)
M['ejLight'] = material('ejStoneLight', '#e0b87c', 0.8, vary='#d1a568', vary_scale=14, bump=0.18, bump_scale=180)
M['ejDark'] = material('ejStoneDark', '#b98a52', 0.85, vary='#a47944', vary_scale=12, bump=0.25, bump_scale=180)
M['ejSeat'] = material('ejSeat', '#caa06a', 0.85, vary='#b98f5b', vary_scale=30, bump=0.2, bump_scale=200)
M['ejSeat2'] = material('ejSeat2', '#bd9462', 0.85, vary='#ab8455', vary_scale=30, bump=0.2, bump_scale=200)
M['ejShadow'] = material('ejShadow', '#4b3a27', 0.9)
M['arenaSand'] = material('ejArena', '#d6b88a', 0.95, vary='#c9a979', vary_scale=18, bump=0.15, bump_scale=300)
M['ground'] = material('ejGround', '#e3d6bd', 0.92, vary='#d6c7aa', vary_scale=6, bump=0.12, bump_scale=300)
M['square'] = masonry('ejSquare', '#ece5d8', '#cfc6b6', scale=90, rough=0.75, vary='#e2dacb')
M['asphalt'] = material('ejAsphalt', '#8d8a86', 0.85, vary='#82807c', vary_scale=20, bump=0.05, bump_scale=300)
M['olive'] = material('ejOlive', '#7d9a5a', 0.85, vary='#6b8a4c', vary_scale=14, bump=0.4, bump_scale=90)
M['palmTrunk'] = banded(material('ejPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 900.0, strength=0.3)
M['frond'] = material('ejFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)
M['minaretTile'] = material('ejGreenTile', '#3f8a5c', 0.45, vary='#357a50', vary_scale=20)
M['doorBlue'] = material('ejDoorBlue', '#2f6fb0', 0.6)
HOUSES = [material(f'ejHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=200) for k, c in enumerate(('#f4f1ea', '#ece4d4', '#f6f3ee', '#e8dcc6', '#efe9dd'))]
bpy.data.objects['turf'].data.materials[0] = M['ground']

S = 0.0135             # metres to the tile's units
Z0 = G + 0.004
R_MAX = (PLINTH_R - 0.05) / S
A, B = 74.0, 61.0       # the outer wall's half axes
NB = 64                 # its bays
TB = math.radians(215.0)  # the breach's middle
STOREY = ((0.0, 6.8, 10.8), (10.8, 16.6, 21.0), (21.0, 26.6, 30.6))   # each storey's foot, springing and top
CUT = (12.0, 17.0, 23.0)  # how far from the breach's middle (degrees) each storey stands again
AG, BG = A - 9.5, B - 9.5   # the ambulatory's inner wall (its inner face)
AR, BR = 32.5, 19.5         # the arena


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def E(a, b, t):
    return (a * math.cos(t), b * math.sin(t))


def gap(t):
    """Degrees from the breach's middle."""
    r = math.degrees((t - TB) % (2 * math.pi))
    return min(r, 360.0 - r)


def storeys(k):
    d = gap(2 * math.pi * (k + 0.5) / NB)
    return sum(1 for c in CUT if d >= c)


def run(cut):
    """The angles (t0, t1) of the stretch standing `cut` degrees or more from the breach's middle."""
    return TB + math.radians(cut), TB + 2 * math.pi - math.radians(cut)


def ring(name, mat, a_in, b_in, a_out, b_out, z0, z1, t0=0.0, t1=2 * math.pi, segs=160):
    """An elliptical band (or a stretch of one, from t0 to t1) between two ellipses, from z0 to z1."""
    closed = abs(t1 - t0 - 2 * math.pi) < 1e-6
    bm = bmesh.new()
    n = max(4, int(segs * (t1 - t0) / (2 * math.pi)))
    ts = [t0 + (t1 - t0) * k / n for k in range(n if closed else n + 1)]
    ob_ = [bm.verts.new(P(*E(a_out, b_out, t), z0)) for t in ts]
    ot = [bm.verts.new(P(*E(a_out, b_out, t), z1)) for t in ts]
    ib = [bm.verts.new(P(*E(a_in, b_in, t), z0)) for t in ts]
    it = [bm.verts.new(P(*E(a_in, b_in, t), z1)) for t in ts]
    m = len(ts)
    for k in range(n):
        j = (k + 1) % m
        bm.faces.new((ob_[k], ob_[j], ot[j], ot[k]))
        bm.faces.new((ib[j], ib[k], it[k], it[j]))
        bm.faces.new((ot[k], ot[j], it[j], it[k]))
        bm.faces.new((ib[k], ib[j], ob_[j], ob_[k]))
    if not closed:
        bm.faces.new((ob_[0], ot[0], it[0], ib[0]))
        bm.faces.new((ib[-1], it[-1], ot[-1], ob_[-1]))
    return finish(name, bm, mat, smooth_sides=False)


def cube(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


def chord(k, a=A, b=B):
    """Bay k's chord on the ellipse (a, b): its middle, unit tangent, half length and inward normal."""
    p = Vector((*E(a, b, 2 * math.pi * k / NB), 0))
    q = Vector((*E(a, b, 2 * math.pi * (k + 1) / NB), 0))
    mid = (p + q) / 2
    tan = q - p
    half = tan.length / 2
    tan.normalize()
    nrm = Vector((-tan.y, tan.x, 0))
    if nrm.dot(-mid) < 0:
        nrm = -nrm
    return mid, tan, half, nrm


BEFORE = set(bpy.data.objects)
WIN, DARK, HWIN, DOORS = [], [], [], []


def win(x, y, z, w, h, nrm, shape='round', kind='dark'):
    c = P(x, y, 0)
    {'dark': DARK, 'house': HWIN, 'door': DOORS}[kind].append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


# ------------------------------------------------------------------ the square and the ring road round it
ring('square', M['square'], 0.0, 0.0, A + 13.0, B + 13.0, -0.35, -0.015, segs=200)
ring('road', M['asphalt'], A + 13.0, B + 13.0, A + 20.0, B + 20.0, -0.35, -0.015, segs=200)
ring('kerb', M['ejLight'], A + 12.6, B + 12.6, A + 13.2, B + 13.2, -0.35, 0.18, segs=200)

# ------------------------------------------------------------------ the outer wall: three storeys of arches, broken at the breach
for s, (zb, zs, zt) in enumerate(STOREY):
    bm = bmesh.new()
    cols = bmesh.new()
    for k in range(NB):
        if storeys(k) <= s:
            continue
        mid, tan, half, nrm = chord(k)
        aa = min(2.15, half * 0.62)
        arc = [(aa * math.cos(th), zs + aa * math.sin(th)) for th in (math.pi - math.pi * j / 12 for j in range(1, 12))]
        outline = [(-half, zb), (-aa, zb), (-aa, zs)] + arc + [(aa, zs), (aa, zb), (half, zb), (half, zt), (-half, zt)]
        front = [bm.verts.new(P(*(mid + tan * u).xy, z)) for u, z in outline]
        back = [bm.verts.new(P(*(mid + tan * u + nrm * 2.3).xy, z)) for u, z in outline]
        add_prism(bm, front, back)
        # the engaged half-column at the bay's start, when the bay before it stands too
        if storeys((k - 1) % NB) > s:
            p = Vector((*E(A, B, 2 * math.pi * k / NB), 0)) - nrm * 0.25
            for z0, h, r in ((zb + 0.1, 0.5, 0.82), (zb + 0.55, zt - zb - 1.6, 0.6), (zt - 1.1, 0.5, 0.78)):
                bmesh.ops.create_cone(cols, cap_ends=True, segments=12, radius1=r * S, radius2=r * S, depth=h * S, matrix=Matrix.Translation(P(p.x, p.y, z0 + h / 2)))
        # the ambulatory's dark arches behind, seen through the outer ones (the lower two storeys)
        if s < 2:
            gm, _, _, gn = chord(k, AG + 2.0, BG + 2.0)
            win(gm.x - gn.x * 0.06, gm.y - gn.y * 0.06, zb + 0.4, 2.6, zs - zb + 1.6, (-gn.x, -gn.y))
    finish(f'storey{s}', bm, M['ej'] if s != 1 else M['ejLight'], smooth_sides=False)
    finish(f'columns{s}', cols, M['ejLight'] if s != 1 else M['ej'], smooth_sides=False)
    # the storey's cornice, a band standing out of the wall over its top
    t0, t1 = run(CUT[s])
    ring(f'cornice{s}', M['ejLight'] if s != 1 else M['ejDark'], A - 1.2, B - 1.2, A + 0.6, B + 0.6, zt - 0.85, zt + 0.12, t0, t1)
t0, t1 = run(CUT[0])
ring('plinthCourse', M['ejDark'], A - 1.0, B - 1.0, A + 0.5, B + 0.5, -0.1, 0.75, t0, t1)

# the attic, what is left of it over the back: a plain wall with pilasters and small windows, ragged
bm = bmesh.new()
for k in range(NB):
    t = 2 * math.pi * (k + 0.5) / NB
    if storeys(k) < 3 or math.sin(t) < 0.18 or k in (14, 15, 27):
        continue
    mid, tan, half, nrm = chord(k)
    h = 3.6 if math.sin(t) > 0.4 else 1.4 + 2.0 * rng.random()
    c = mid + nrm * 0.9
    cube(bm, P(c.x, c.y, 30.6 + h / 2 - 0.05), (2 * half * S, 1.7 * S, (h + 0.1) * S), math.atan2(tan.y, tan.x))
    if h > 3.0:
        c2 = mid + nrm * 0.6
        cube(bm, P(c2.x, c2.y, 30.6 + h + 0.25), (2 * half * S, 2.2 * S, 0.5 * S), math.atan2(tan.y, tan.x))
        if k % 2 == 0:
            win(mid.x - nrm.x * 0.02, mid.y - nrm.y * 0.02, 31.4, 1.2, 1.4, (-nrm.x, -nrm.y), shape='rect')
finish('attic', bm, M['ej'], smooth_sides=False)

# the breach: the bays' stumps, broken tops and rubble where the storeys end
bm = bmesh.new()
for k in range(NB):
    n = storeys(k)
    mid, tan, half, nrm = chord(k)
    rot = math.atan2(tan.y, tan.x)
    if n == 0:
        for u in (-half + 1.2, half - 1.2):
            c = mid + tan * u + nrm * 1.15
            h = 1.0 + 2.5 * rng.random()
            cube(bm, P(c.x, c.y, h / 2), (2.4 * S, 2.3 * S, h * S), rot)
    if n < 3 and storeys((k - 1) % NB) != n or n < 3 and storeys((k + 1) % NB) != n:
        top = STOREY[n - 1][2] if n else 3.0
        for j in range(5):
            c = mid + tan * rng.uniform(-half, half) + nrm * rng.uniform(0.3, 2.0)
            h = rng.uniform(0.8, 3.2)
            cube(bm, P(c.x, c.y, top + h / 2 - 0.3), (rng.uniform(1.2, 2.6) * S, rng.uniform(1.2, 2.2) * S, h * S), rot + rng.uniform(-0.3, 0.3))
for j in range(26):                       # fallen blocks on the ground in the gap
    t = TB + math.radians(rng.uniform(-18.0, 18.0))
    f = rng.uniform(0.62, 1.04)
    x, y = E(A * f, B * f, t)
    h = rng.uniform(0.6, 1.6)
    cube(bm, P(x, y, h / 2 - 0.1), (rng.uniform(1.2, 2.6) * S, rng.uniform(1.0, 2.0) * S, h * S), rng.random() * 3)
finish('ruins', bm, M['ejDark'], smooth_sides=False)

# ------------------------------------------------------------------ the ambulatory: its inner wall and its two vaulted floors
t0, t1 = run(14.0)
ring('ambulatoryWall', M['ejDark'], AG, BG, AG + 2.0, BG + 2.0, -0.1, 21.2, t0, t1)
ring('ambulatoryFloor', M['ejDark'], AG + 1.6, BG + 1.6, A - 1.4, B - 1.4, 10.1, 10.7, t0, t1)
t0, t1 = run(CUT[1])
ring('walkway', M['ejSeat2'], AG + 1.6, BG + 1.6, A - 1.4, B - 1.4, 20.3, 20.9, t0, t1)

# ------------------------------------------------------------------ the cavea: stepped seating falling to the podium wall, broken at the breach
N = 15
for k in range(N):
    a0, b0 = AR + 2.0 + (AG - AR - 2.0) * k / N, BR + 2.0 + (BG - BR - 2.0) * k / N
    a1, b1 = AR + 2.0 + (AG - AR - 2.0) * (k + 1) / N, BR + 2.0 + (BG - BR - 2.0) * (k + 1) / N
    t0, t1 = run(9.0 + 13.0 * k / (N - 1) + rng.uniform(-1.2, 1.2))
    ring(f'seats{k}', M['ejSeat'] if k % 2 else M['ejSeat2'], a0, b0, a1 + 0.02, b1 + 0.02, -0.1, 4.0 + 17.0 * (k + 1) / N, t0, t1)
# the radial walls left standing in the breach, and the vomitoria's dark doors
bm = bmesh.new()
for d in range(-20, 21, 4):
    t = TB + math.radians(d + 1.0)
    p, q = Vector((*E(AR + 2.0, BR + 2.0, t), 0)), Vector((*E(A - 2.2, B - 2.2, t), 0))
    h_out = 2.0 + 0.55 * abs(d) + 3.0 * rng.random()
    for j in range(6):
        u0, u1 = j / 6, (j + 1) / 6
        c = p.lerp(q, (u0 + u1) / 2)
        hh = min(h_out, 3.0 + 17.0 * u1) * rng.uniform(0.55, 1.0)
        cube(bm, P(c.x, c.y, hh / 2 - 0.1), ((q - p).length / 6 * S, 1.1 * S, hh * S), math.atan2((q - p).y, (q - p).x))
finish('radialWalls', bm, M['ej'], smooth_sides=False)
def step_ellipse(k):
    return AR + 2.0 + (AG - AR - 2.0) * k / N, BR + 2.0 + (BG - BR - 2.0) * k / N


for k in range(0, 360, 36):
    t = math.radians(k + 8.0)
    if gap(t) < 28.0:
        continue
    a, b = step_ellipse(8)
    x, y = E(a - 0.03, b - 0.03, t)
    nx, ny = math.cos(t) / a, math.sin(t) / b
    ln = math.hypot(nx, ny)
    win(x, y, 4.0 + 17.0 * 8 / N - 0.05, 2.6, 1.0, (-nx / ln, -ny / ln), shape='rect')

# ------------------------------------------------------------------ the podium wall and the arena with its open galleries
ring('podium', M['ejLight'], AR, BR, AR + 2.05, BR + 2.05, -0.1, 4.0)
bm = bmesh.new()
pts = [E(AR + 0.05, BR + 0.05, 2 * math.pi * k / 96) for k in range(96)]
add_prism(bm, [bm.verts.new(P(x, y, -0.1)) for x, y in pts], [bm.verts.new(P(x, y, 0.6)) for x, y in pts])
finish('arena', bm, M['arenaSand'], smooth_sides=False)
for k in range(0, 360, 45):
    t = math.radians(k + 22.5)
    x, y = E(AR - 0.02, BR - 0.02, t)
    nx, ny = math.cos(t) / AR, math.sin(t) / BR
    ln = math.hypot(nx, ny)
    win(x, y, 0.6, 1.3, 2.2, (-nx / ln, -ny / ln), shape='round')
bm = bmesh.new()
kerbs = bmesh.new()
for cx, cy, w, d in ((0.0, 0.0, 52.0, 3.6), (0.0, 0.0, 3.6, 30.0)):
    cube(bm, P(cx, cy, 0.5), (w * S, d * S, (0.35 if w > d else 0.33) * S))
    for s_ in (-1, 1):
        if w > d:
            for x0, x1 in ((-w / 2, -2.4), (2.4, w / 2)):
                cube(kerbs, P((x0 + x1) / 2, cy + s_ * (d / 2 + 0.3), 0.6), ((x1 - x0) * S, 0.6 * S, 0.6 * S))
        else:
            for y0, y1 in ((-d / 2, -2.1), (2.1, d / 2)):
                cube(kerbs, P(cx + s_ * (w / 2 + 0.3), (y0 + y1) / 2, 0.6), (0.6 * S, (y1 - y0) * S, 0.6 * S))
finish('galleries', bm, M['ejShadow'], smooth_sides=False)
finish('galleryKerbs', kerbs, M['ejLight'], smooth_sides=False)

# ------------------------------------------------------------------ the town: low white houses with flat roofs, the mosque, palms and olives
FOOT = []


def free(x0, x1, y0, y1, room=0.0):
    for fx0, fx1, fy0, fy1 in FOOT:
        if x0 < fx1 + room and x1 > fx0 - room and y0 < fy1 + room and y1 > fy0 - room:
            return False
    return True


def outside(x, y, pad):
    return (x / (A + pad)) ** 2 + (y / (B + pad)) ** 2 > 1.0


# the mosque: a white prayer hall with a small dome, and its square minaret
MX, MY = -88.0, 40.0
block_m = lambda name, mat, x0, x1, y0, y1, z0, z1: box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=0.0003)
block_m('mosque', HOUSES[0], MX - 2.0, MX + 12.0, MY - 4.0, MY + 10.0, -0.1, 7.0)
lathe('mosqueDome', HOUSES[0], [(r * S, z * S) for r, z in ((4.0, 0.0), (3.9, 1.2), (3.2, 2.8), (1.8, 3.8), (0.0, 4.2))], P(MX + 5.0, MY + 3.0, 6.95), segs=32, smooth=True)
block_m('minaret', HOUSES[1], MX - 5.5, MX - 1.5, MY - 7.5, MY - 3.5, -0.1, 19.0)
block_m('minaretGallery', HOUSES[0], MX - 6.0, MX - 1.0, MY - 8.0, MY - 3.0, 19.0, 19.8)
block_m('minaretLantern', HOUSES[1], MX - 4.7, MX - 2.3, MY - 6.7, MY - 4.3, 19.8, 23.0)
pyramid('minaretCap', M['minaretTile'], P(MX - 3.5, MY - 5.5, 0).x, P(MX - 3.5, MY - 5.5, 0).y, Z0 + 23.0 * S, 3.2 * S, 2.2 * S)
cylinder('minaretFinial', M['gold'], 0.18 * S, 1.6 * S, P(MX - 3.5, MY - 5.5, 25.1), segs=8)
for z in (8.0, 13.0):
    win(MX - 3.5, MY - 7.55, z, 0.9, 1.8, (0, -1), shape='round')
    win(MX - 5.55, MY - 5.5, z, 0.9, 1.8, (-1, 0), shape='round')
win(MX + 5.0, MY - 4.05, 0.0, 2.2, 3.6, (0, -1), shape='round', kind='door')
FOOT.append((MX - 6.0, MX + 12.0, MY - 8.0, MY + 10.0))

for gx in range(-104, 105, 10):
    for gy in range(-104, 105, 10):
        x = gx + rng.uniform(-1.5, 1.5)
        y = gy + rng.uniform(-1.5, 1.5)
        w, d = rng.uniform(6.5, 8.8), rng.uniform(6.5, 8.8)
        x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
        corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
        if any(math.hypot(cx, cy) > R_MAX - 2.0 for cx, cy in corners):
            continue
        if not all(outside(cx, cy, 21.5) for cx, cy in corners):
            continue
        if not free(x0, x1, y0, y1, room=1.0) or rng.random() < 0.08:
            continue
        FOOT.append((x0, x1, y0, y1))
        h = rng.choice((3.8, 4.2, 6.8, 7.2))
        mat = rng.choice(HOUSES)
        block_m(f'house{gx}_{gy}', mat, x0, x1, y0, y1, -0.1, h)
        for px0, px1, py0, py1 in ((x0 - 0.1, x1 + 0.1, y0 - 0.1, y0 + 0.3), (x0 - 0.1, x1 + 0.1, y1 - 0.3, y1 + 0.1), (x0 - 0.1, x0 + 0.3, y0 + 0.3, y1 - 0.3), (x1 - 0.3, x1 + 0.1, y0 + 0.3, y1 - 0.3)):
            block_m(f'houseParapet{gx}_{gy}_{px0:.1f}{py0:.1f}', mat, px0, px1, py0, py1, h - 0.05, h + 0.7)
        block_m(f'houseRoof{gx}_{gy}', M['ground'], x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, h - 0.05, h + 0.06)
        if rng.random() < 0.35:
            block_m(f'houseStair{gx}_{gy}', mat, x0 + 0.6, x0 + 3.0, y1 - 3.0, y1 - 0.6, h, h + 2.6)
        win(x0 + w * rng.uniform(0.25, 0.7), y0 - 0.05, 0.0, 1.3, 2.4, (0, -1), shape='rect', kind='door')
        for row in range(1 if h < 5 else 2):
            for u in (0.22, 0.78):
                if rng.random() < 0.75:
                    win(x0 + w * u, y0 - 0.05, 1.4 + 3.2 * row, 0.9, 1.2, (0, -1), shape='rect', kind='house')
                if rng.random() < 0.6:
                    win(x0 - 0.05, y0 + d * u, 1.4 + 3.2 * row, 0.9, 1.2, (-1, 0), shape='rect', kind='house')


def palm(name, x, y, h=10.0):
    lathe(name, M['palmTrunk'], [(0.45 * S, 0.0), (0.33 * S, h * 0.5 * S), (0.3 * S, h * S), (0.0, h * S)], P(x, y, -0.1), segs=10, smooth=True)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x
        tube(f'{name}Frond{f}', M['frond'], [P(x, y, h), P(x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), h + 0.9), P(x + 3.8 * math.cos(b), y + 3.8 * math.sin(b), h - 0.8)], 0.3 * S)


for k, (x, y) in enumerate(((-58.0, -70.0), (-36.0, -76.5), (-12.0, -79.0), (14.0, -79.0), (40.0, -75.0), (62.0, -67.5), (84.0, -44.0), (-84.0, -42.0), (-92.0, -12.0), (90.0, -16.0))):
    if math.hypot(x, y) + 4.0 < R_MAX and free(x - 2, x + 2, y - 2, y + 2):
        palm(f'palm{k}', x, y, 9.0 + 3.0 * rng.random())
for k in range(30):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(88.0, R_MAX - 5.0)
    x, y = r * math.cos(a), r * math.sin(a)
    if outside(x, y, 22.0) and free(x - 3, x + 3, y - 3, y + 3, room=0.5):
        FOOT.append((x - 2.5, x + 2.5, y - 2.5, y + 2.5))
        c = P(x, y, 0)
        tree(f'olive{k}', c.x, c.y, h=6.0 * S, r=3.2 * S, mat='olive', z=Z0 - 0.1 * S)

# people on the square, in the arena and on the seats
SPOTS = [(-30.0, -68.0, 0, 'red'), (-24.0, -70.5, 0, 'blue'), (8.0, -72.0, 0, 'yellow'), (36.0, -67.0, 0, 'green'), (-58.0, -50.0, 0, 'white'),
         (-6.0, -6.0, 0.6, 'red'), (4.0, 8.0, 0.6, 'blue'), (16.0, -10.0, 0.6, 'yellow')]
for k, deg, shirt in ((5, 70.0, 'green'), (9, 100.0, 'red'), (6, 40.0, 'blue'), (11, 130.0, 'yellow'), (3, 115.0, 'white')):
    a0, b0 = step_ellipse(k)
    a1, b1 = step_ellipse(k + 1)
    x, y = E((a0 + a1) / 2, (b0 + b1) / 2, math.radians(deg))
    SPOTS.append((x, y, 4.0 + 17.0 * (k + 1) / N, shirt))
for k, (x, y, z, shirt) in enumerate(SPOTS):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, shirt, z=c.z, scale=0.62)

windows('openings', M['ejShadow'], DARK, depth=0.5 * S)
windows('houseWindows', M['window'], HWIN, depth=0.3 * S)
windows('doors', M['doorBlue'], DOORS, depth=0.3 * S)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('el-jem')
