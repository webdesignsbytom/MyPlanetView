# Diyarbakır Fortress and the Hevsel Gardens, south-east Turkey, in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: a stretch of the city's dark basalt walls on the edge of their plateau above
# the gardens, run across the tile on a diagonal and bowed in towards the city. The two great round towers,
# Ulu Beden and Yedi Kardeş, with their battered feet, their pale inscription bands and carved panels, their
# loopholes and the arched windows of their upper galleries; the curtain walls between, with their battered
# plinth, arrow slits, string course, wall-walk and merlons; D-shaped towers between and many-sided towers at
# the ends; inside, a few of the old city's flat-roofed houses and a square minaret; outside, the rocky scarp
# falling to the Hevsel Gardens: plots of green and fallow, joined masses of fruit trees, poplars by the
# tracks, and people.
# Run: blender -b --factory-startup -P diyarbakir-fortress.py -- diyarbakir-fortress-1024.png 1024 diyarbakir-fortress.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1488)
PL = Plan(0.026, origin=(0.0, 0.0))
S = PL.S


def dressed(mat):
    """Dressed basalt, not a brick grid: its joints only a hair darker than the stone (ashlar's mortar colour multiplies the
    stone's) and shallow."""
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeBump':
            nd.inputs['Strength'].default_value = 0.12
    return mat


M['dyBasalt'] = cavity(dressed(ashlar('dyBasalt', '#666059', '#ececec', '#5c5650', 0.7, 0.4, S, rough=0.9)), 0.025, 0.45)
M['dyBasalt2'] = cavity(dressed(ashlar('dyBasalt2', '#706a62', '#ececec', '#655f58', 0.9, 0.5, S, rough=0.9)), 0.025, 0.45)
M['dyRoofFlat'] = material('dyRoofFlat', '#625c55', 0.92, vary='#5a554f', vary_scale=10, bump=0.15, bump_scale=220)
M['dyLime'] = cavity(material('dyLime', '#ddd3bc', 0.8, vary='#cfc4aa', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.5)
M['dyDark'] = material('dyDark', '#2e2a26', 0.9)
M['dyRender'] = material('dyRender', '#d6cdb9', 0.88, vary='#cac0aa', vary_scale=12, bump=0.2, bump_scale=220)
M['dyPlateau'] = material('dyPlateau', '#b8a274', 0.93, vary='#a9945f', vary_scale=6, bump=0.3, bump_scale=300)
M['dyRock'] = material('dyRock', '#5f5952', 0.92, vary='#544f49', vary_scale=9, bump=0.5, bump_scale=160)
M['dyTrack'] = material('dyTrack', '#c8b083', 0.94, vary='#bba276', vary_scale=10, bump=0.3, bump_scale=300)
M['dyField'] = material('dyField', '#6f9a3e', 0.92, vary='#638e37', vary_scale=9, bump=0.3, bump_scale=300)
M['dyField2'] = material('dyField2', '#8cab4d', 0.92, vary='#80a046', vary_scale=9, bump=0.3, bump_scale=300)
M['dyFallow'] = material('dyFallow', '#ab9864', 0.94, vary='#9e8b58', vary_scale=9, bump=0.4, bump_scale=300)

HP = 5.0                                                   # the plateau's height above the gardens
WH, WT = 11.0, 4.0                                         # the curtain walls' height above it, their thickness
ZT = HP + WH                                               # the wall-walk
LINE = [(-42.0, 17.0), (-18.0, 11.0), (14.5, -2.6), (40.0, -18.5)]   # the walls' run; the gardens on its right, the city on its left
SEGS = list(zip(LINE, LINE[1:]))


def run(k):
    """Segment k's direction and its outward normal (to the gardens)."""
    (ax, ay), (bx, by) = SEGS[k]
    L = math.hypot(bx - ax, by - ay)
    return (bx - ax) / L, (by - ay) / L, (by - ay) / L, -(bx - ax) / L


def dsig(x, y):
    """Metres from the walls' run, + on the city's side; the end segments run on to the rim."""
    best = None
    for k, ((ax, ay), (bx, by)) in enumerate(SEGS):
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = ((x - ax) * dx + (y - ay) * dy) / L2
        t = max(-1e9 if k == 0 else 0.0, min(1e9 if k == len(SEGS) - 1 else 1.0, t))
        d = math.hypot(x - ax - t * dx, y - ay - t * dy)
        if best is None or d < best[0]:
            best = (d, 1.0 if (x - ax) * (-dy) + (y - ay) * dx >= 0.0 else -1.0)
    return best[0] * best[1]


def nz3(x, y, f, w):
    return mnoise.noise(Vector((x * f, y * f, w)))


def ground_m(x, y):
    """The ground in metres: the plateau, its rocky scarp, the gardens' flat; all brought to the base's top by the rim."""
    d = dsig(x, y)
    h = HP * sst(-17.0, -4.0, d)
    h += sst(-18.0, -12.0, d) * (1.0 - sst(-5.0, -3.0, d)) * 0.9 * nz3(x, y, 0.35, 1.7)   # the scarp's rock broken up
    h += sst(-3.0, 4.0, d) * 0.3 * nz3(x, y, 0.08, 4.1)                                   # the plateau's gentle swell
    return max(0.0, h) * (1.0 - sst(PL.reach - 9.0, PL.reach - 1.0, PL.r(x, y)))


def uv(x, y):
    return x * 0.92 - y * 0.39, x * 0.39 + y * 0.92


def garden_kind(x, y):
    """The gardens' tracks (2) and plots (3 green, 4 young green, 5 fallow), in a grid turned to the walls."""
    u, v = uv(x, y)
    if abs(v + 31.0) < 1.4 or (abs(u - 6.0) < 1.2 and v < -20.0):
        return 2
    j = math.floor((v + 1.0) / 6.5)
    i = math.floor((u + 3.0 + 4.0 * (j % 3)) / (8.0 + 3.0 * (j % 2)))
    return (3, 4, 3, 5, 4, 3, 5)[(i * 7 + j * 13) % 7]


def pick(z, nzv, x, y):
    X, Y = x / S, y / S
    d = dsig(X, Y) + 1.2 * nz3(X, Y, 0.12, 6.6)
    if d > -4.5:
        return 1 if nzv < 0.7 else 0
    if d > -17.5 and z > 0.15 * S:
        return 1                                                           # the scarp: one bank of dark basalt
    return garden_kind(X, Y)


ground_tile(lambda x, y: ground_m(x / S, y / S) * S, [M['dyPlateau'], M['dyRock'], M['dyTrack'], M['dyField'], M['dyField2'], M['dyFallow']],
            pick, rings=320, segs=960)
K = Kit(PL)


# ------------------------------------------------------------------ the curtain walls
def face_pts(k, off, a=0.0, b=0.0):
    """Segment k's line moved off metres outwards, lengthened a and b metres at its ends."""
    (ax, ay), (bx, by) = SEGS[k]
    tx, ty, ox, oy = run(k)
    return (ax - tx * a + ox * off, ay - ty * a + oy * off), (bx + tx * b + ox * off, by + ty * b + oy * off)


for k in range(len(SEGS)):
    tx, ty, ox, oy = run(k)
    (p, q), (r_, s_) = face_pts(k, WT / 2, 1.0, 1.0), face_pts(k, -WT / 2, 1.0, 1.0)
    quad = [p, q, s_, r_]
    K.solid('wall', quad, -0.3, ZT)
    K.band('wall', quad, -0.3, HP + 1.0, 0.5)                                     # the battered plinth
    K.band('wall', quad, HP + 1.0, HP + 1.4, 0.25)
    K.band('tower', quad, ZT - 1.9, ZT - 1.5, 0.2)                                 # the string course under the wall-walk
    a, b = face_pts(k, WT / 2 - 0.45)
    K.merlons([a, b], ZT, closed=False, w=1.3, h=1.7, step=2.5, depth=0.9, role='wall')
    a, b = face_pts(k, -WT / 2 + 0.3)
    K.merlons([a, b], ZT, closed=False, w=2.2, h=0.8, step=2.4, depth=0.6, role='wall')   # the low parapet on the city's side
    (ax, ay), (bx, by) = SEGS[k]
    L = math.hypot(bx - ax, by - ay)
    for n in range(int(L / 2.6)):
        t = 1.3 + 2.6 * n
        if t < 10.0 or t > L - 10.0 or abs(t - L / 2) < 6.0:
            continue                                                               # clear of the towers
        x, y = ax + tx * t + ox * WT / 2, ay + ty * t + oy * WT / 2
        K.opening('dark', x, y, HP + 4.0, 0.35, 1.7, ox, oy, 'rect', 0.3)
        if n % 2:
            K.opening('dark', x, y, HP + 8.2, 0.35, 1.5, ox, oy, 'rect', 0.3)


# ------------------------------------------------------------------ the towers
def loops(cx, cy, R, ox, oy, rows, spread, n, w=0.4, shape='rect'):
    """Loopholes round a round tower's face turned outwards."""
    a0 = math.atan2(oy, ox)
    for z, h in rows:
        for j in range(n):
            a = a0 + spread * (j / (n - 1) - 0.5) * 2.0 if n > 1 else a0
            K.opening('dark', cx + (R + 0.02) * math.cos(a), cy + (R + 0.02) * math.sin(a), z, w, h, math.cos(a), math.sin(a), shape, 0.3)


def ring(cx, cy, r, n):
    return [(cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n)) for j in range(n)]


def round_tower(name, cx, cy, R, top, z0, mat, segs=64, flare=1.0):
    """A round tower: its battered foot, the shaft, a parapet round a floor at its top, merlons."""
    lathe(name, mat, [((R + flare) * S, 0.0), ((R + 0.15) * S, (HP + 1.2 - z0) * S), (R * S, (HP + 1.6 - z0) * S), (R * S, (top - z0) * S),
                      ((R - 0.8) * S, (top - z0) * S), ((R - 0.8) * S, (top - 1.1 - z0) * S), (0.0, (top - 1.1 - z0) * S)], PL.p(cx, cy, z0), segs=segs)
    K.merlons(ring(cx, cy, R - 0.4, segs // 2), top, closed=True, w=1.3, h=1.6, step=2.4, depth=0.8, role='wall')


def band_ring(name, cx, cy, R, z0, z1, mat, out=0.15, segs=64):
    lathe(name, mat, [((R - 0.3) * S, 0.0), ((R + out) * S, 0.0), ((R + out) * S, (z1 - z0) * S), ((R - 0.3) * S, (z1 - z0) * S)], PL.p(cx, cy, z0), segs=segs)


def bend_normal(j):
    _, _, ax, ay = run(j - 1)
    _, _, bx, by = run(j)
    L = math.hypot(ax + bx, ay + by)
    return (ax + bx) / L, (ay + by) / L


# the great towers at the walls' bends: Ulu Beden (left) and Yedi Kardeş (right)
GREAT = []
for j, name in ((1, 'uluBeden'), (2, 'yediKardes')):
    ox, oy = bend_normal(j)
    R = 9.0
    cx, cy = LINE[j][0] + ox * (R - 3.0), LINE[j][1] + oy * (R - 3.0)
    top = ZT + 5.0
    GREAT.append((cx, cy, R))
    round_tower(name, cx, cy, R, top, -0.5, M['dyBasalt2'], segs=72, flare=1.4)
    band_ring(f'{name}Course', cx, cy, R, HP + 6.0, HP + 6.4, M['dyBasalt'], out=0.2, segs=72)
    band_ring(f'{name}Inscription', cx, cy, R, ZT - 0.6, ZT + 0.9, M['dyLime'], out=0.14, segs=72)   # the inscription band
    band_ring(f'{name}Cornice', cx, cy, R, top - 1.6, top - 1.2, M['dyBasalt'], out=0.3, segs=72)
    loops(cx, cy, R, ox, oy, ((HP + 2.6, 1.8), (HP + 7.4, 1.8)), 1.25, 7)
    loops(cx, cy, R, ox, oy, ((ZT + 1.5, 2.2),), 1.2, 6, w=1.0, shape='pointed')                    # the upper gallery's arched windows
    a0 = math.atan2(oy, ox)
    for sgn in (-1, 1):                                                                              # the two carved panels on its face
        a = a0 + sgn * 0.33
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        K.relief('lime', px, py, math.cos(a), math.sin(a), -0.4, 0.18, [(-1.5, ZT - 3.4), (1.5, ZT - 3.4), (1.5, ZT - 1.1), (-1.5, ZT - 1.1)])
        K.relief('tower', px, py, math.cos(a), math.sin(a), -0.4, 0.24, [(-1.1, ZT - 3.0), (1.1, ZT - 3.0), (1.1, ZT - 1.5), (-1.1, ZT - 1.5)])

# D-shaped towers half-way along each stretch
for k in range(len(SEGS)):
    tx, ty, ox, oy = run(k)
    (ax, ay), (bx, by) = SEGS[k]
    if math.hypot(bx - ax, by - ay) < 28.0:
        continue
    cx, cy = (ax + bx) / 2 + ox * (WT / 2 + 1.2), (ay + by) / 2 + oy * (WT / 2 + 1.2)
    round_tower(f'dTower{k}', cx, cy, 4.6, ZT + 2.5, 1.0, M['dyBasalt'], segs=40, flare=0.8)
    band_ring(f'dTowerCourse{k}', cx, cy, 4.6, ZT - 1.9, ZT - 1.5, M['dyBasalt2'], out=0.2, segs=40)
    loops(cx, cy, 4.6, ox, oy, ((HP + 3.5, 1.7), (HP + 8.0, 1.5)), 1.0, 4)

# many-sided towers where the stretch ends
for j, k in ((0, 0), (3, 2)):
    tx, ty, ox, oy = run(k)
    cx, cy = LINE[j][0] + ox * 1.5, LINE[j][1] + oy * 1.5
    lathe(f'endTower{j}', M['dyBasalt'], [(6.6 * S, 0.0), (6.0 * S, (HP + 1.5) * S), (5.8 * S, (HP + 2.0) * S), (5.8 * S, (ZT + 3.0 + 0.5) * S),
                                          (5.0 * S, (ZT + 3.0 + 0.5) * S), (5.0 * S, (ZT + 2.4 + 0.5) * S), (0.0, (ZT + 2.4 + 0.5) * S)],
          PL.p(cx, cy, -0.5), segs=8)
    K.merlons(ring(cx, cy, 5.4, 8), ZT + 3.0, closed=True, w=1.3, h=1.6, step=2.3, depth=0.8, role='wall')
    band_ring(f'endTowerCourse{j}', cx, cy, 5.8, ZT - 1.9, ZT - 1.5, M['dyBasalt2'], out=0.2, segs=8)
    loops(cx, cy, 5.8, ox, oy, ((HP + 4.0, 1.7), (HP + 9.0, 1.5)), 1.1, 3)

# ------------------------------------------------------------------ the old city behind: flat-roofed houses and a minaret
MX, MY = 6.0 * 0.92 + 40.0 * 0.39, -6.0 * 0.39 + 40.0 * 0.92                      # the square minaret's middle
HOUSES = []
for _ in range(400):
    if len(HOUSES) >= 16:
        break
    u, v = rng.uniform(-36.0, 36.0), rng.uniform(13.0, 44.0)
    x, y = u * 0.92 + v * 0.39, -u * 0.39 + v * 0.92
    w, dp = rng.uniform(7.0, 11.0), rng.uniform(6.0, 9.0)
    if PL.r(x, y) + 0.6 * max(w, dp) > PL.reach - 10.0 or dsig(x, y) < 9.0 + dp / 2 or math.hypot(x - MX, y - MY) < 0.6 * max(w, dp) + 4.0:
        continue
    if any(math.hypot(x - hx, y - hy) < 0.55 * (max(w, dp) + hw) + 2.0 for hx, hy, hw in HOUSES):
        continue
    HOUSES.append((x, y, max(w, dp)))
    ta, tb = (0.92, -0.39), (0.39, 0.92)
    quad = [(x + sa * w / 2 * ta[0] + sb * dp / 2 * tb[0], y + sa * w / 2 * ta[1] + sb * dp / 2 * tb[1]) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    zb = min(ground_m(px, py) for px, py in quad) - 0.3
    h = HP + rng.choice((3.6, 7.0, 7.0))
    role = rng.choice(('wall', 'render', 'wall'))
    K.solid(role, quad, zb, h)
    K.band(role, quad, h, h + 0.7, 0.12)                                           # the roof's parapet
    if role == 'wall':                                                             # a basalt house's flat roof plain, a hair above its walls' top
        cx_, cy_ = sum(px for px, _ in quad) / 4, sum(py for _, py in quad) / 4
        K.solid('roof', [(cx_ + (px - cx_) * 0.99, cy_ + (py - cy_) * 0.99) for px, py in quad], h - 0.1, h + 0.04)
    K.band('tower', quad, zb, HP + 0.5, 0.15)
    storeys = 1 if h < HP + 4.0 else 2
    for sb, (nx, ny) in ((-1, (-tb[0], -tb[1])), (-2, (ta[0], ta[1]))):
        if sb == -1:
            p0 = (x - dp / 2 * tb[0], y - dp / 2 * tb[1])
            span, along = w, ta
        else:
            p0 = (x + w / 2 * ta[0], y + w / 2 * ta[1])
            span, along = dp, tb
        cols = max(1, int(span / 3.0))
        for c in range(cols):
            off = (c + 0.5) / cols * span - span / 2
            for st in range(storeys):
                door = st == 0 and c == 0 and sb == -1
                K.opening('dark', p0[0] + along[0] * off, p0[1] + along[1] * off, HP + 0.1 if door else HP + 1.2 + 3.4 * st, 0.9, 2.0 if door else 1.3,
                          nx, ny, 'round' if st else 'rect', 0.25)

MH = HP + 26.0                                                                   # the square minaret
K.box('wall', MX - 2.3, MY - 2.3, MX + 2.3, MY + 2.3, HP - 0.5, MH)
SQ = [(MX - 2.3, MY - 2.3), (MX + 2.3, MY - 2.3), (MX + 2.3, MY + 2.3), (MX - 2.3, MY + 2.3)]
K.band('tower', SQ, HP - 0.5, HP + 1.2, 0.3)
for z in (HP + 8.0, HP + 15.0, MH - 5.2):
    K.band('lime', SQ, z, z + 0.5, 0.15)
K.band('lime', SQ, MH - 0.6, MH, 0.35)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0)):
    for u in (-0.9, 0.9):
        K.opening('dark', MX + nx * 2.3 + ny * u, MY + ny * 2.3 - nx * u, MH - 4.4, 0.8, 2.6, nx, ny, 'round', 0.3)
    K.opening('dark', MX + nx * 2.3, MY + ny * 2.3, HP + 11.0, 0.5, 1.4, nx, ny, 'rect', 0.3)
K.hip('lime', MX - 2.5, MY - 2.5, MX + 2.5, MY + 2.5, MH, 2.6, over=0.1)

# ------------------------------------------------------------------ the Hevsel Gardens: joined masses of fruit trees, poplars by the tracks


class Gardens:
    """The ground as wood() reads it, trees kept to the gardens off the tracks."""
    flat = False

    def __init__(self):
        self.taken = []

    def z(self, x, y):
        return ground_m(x / S, y / S) * S

    def ground(self, x, y, r=0.0):
        return self.z(x, y)

    def slope(self, x, y, e=0.008):
        return math.hypot(self.z(x + e, y) - self.z(x - e, y), self.z(x, y + e) - self.z(x, y - e)) / (2 * e)

    def clear(self, x, y, r=0.0):
        X, Y = x / S, y / S
        if math.hypot(x, y) + r > PL.reach * S - 0.07 or dsig(X, Y) > -21.0 - r / S or garden_kind(X, Y) == 2:
            return False
        return all(math.hypot(x - a, y - b) > 0.8 * (r + c) for a, b, c in self.taken)

    def occupy(self, x, y, r):
        self.taken.append((x, y, r))


GARDENS = Gardens()


MASSES = [(-24.0, -38.0, 13.0), (6.0, -46.0, 12.0), (30.0, -27.0, 11.0)]          # (u, v, r): the orchards' joined masses


def orchards(x, y):
    u, v = uv(x / S, y / S)
    return min((-21.0 - dsig(x / S, y / S)) / 6.0, max(1.0 - math.hypot(u - mu, v - mv) / mr for mu, mv, mr in MASSES))


def poplar_rows(x, y):
    u, v = uv(x / S, y / S)
    return 0.6 - min(abs(abs(v + 31.0) - 3.2), abs(abs(u - 6.0) - 3.0) + (0.0 if v < -22.0 else 99.0)) / 1.6


wood(GARDENS, orchards, kind='broadleaf', size=0.045, cap=300, seed=1488, colours=('#4f7f34', '#5f8e3b', '#466f2e'), gaps=0.15, edge=0.25)
wood(GARDENS, poplar_rows, kind='conifer', size=0.022, cap=26, seed=1489, colours=('#6e9a44', '#7aa34b', '#618d3d'), gaps=0.0, edge=0.1)

SPOTS = []
for _ in range(60):
    u = rng.uniform(-45.0, 45.0)
    x, y = u * 0.92 + (-31.0) * 0.39, -u * 0.39 + (-31.0) * 0.92
    if PL.r(x, y) < PL.reach - 6.0 and all(math.hypot(x - a, y - b) > 6.0 for a, b, _ in SPOTS):
        SPOTS.append((x, y, 0.0))
SPOTS = SPOTS[:9]
for k, t in ((1, 12.0), (1, 30.0), (2, 9.0)):                                    # on the wall-walk
    tx, ty, ox, oy = run(k)
    SPOTS.append((SEGS[k][0][0] + tx * t, SEGS[k][0][1] + ty * t, ZT))
K.people(SPOTS, PL.people_scale(), seed=1488)

K.build({'wall': M['dyBasalt'], 'tower': M['dyBasalt2'], 'lime': M['dyLime'], 'dark': M['dyDark'], 'render': M['dyRender'], 'roof': M['dyRoofFlat']})

R = Matrix.Rotation(math.radians(-50.0), 4, 'Z')                                # the walls run corner to corner in the picture
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('diyarbakir-fortress')
