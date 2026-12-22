# Chan Chan, Peru, in the high-quality look (hq.py, parts.py), laid out in metres: the Chimú capital's
# Tschudi (Nik An) palace standing for it, all of mud adobe. Its high perimeter walls, battered on both
# faces, their tops worn uneven; the front wall eroded low round the one narrow entrance; inside, the
# ceremonial plaza between its inner walls, their faces covered in the fishing-net lattice of diamonds
# under a frieze of fish; the ramp up to the raised platform, its face a frieze of fish, and on it the
# three U-shaped audiencias lined with niches; the back wall's lattice under a frieze of pelicans; the
# corridors between the double walls. Outside, the sunken huachaque, its water ringed with totora
# reeds, slumped mounds and worn wall stubs, the wooden walkway in, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P chan-chan.py -- chan-chan-1024.png 1024 chan-chan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1470)
PL = Plan(0.048, origin=(0.0, -1.0))
S = PL.S

M['ccAdobe'] = cavity(material('ccAdobe', '#a98a63', 0.95, vary='#9b7c57', vary_scale=6, bump=0.5, bump_scale=90), 0.03, 0.5)
M['ccSand'] = material('ccSand', '#e2d4b4', 0.95, vary='#d6c6a2', vary_scale=10, bump=0.3, bump_scale=160)
M['ccFloor'] = material('ccFloor', '#cbb38e', 0.95, vary='#c0a780', vary_scale=14, bump=0.2, bump_scale=200)
M['ccWater'] = material('ccWater', '#4f7f80', 0.08, vary='#5b8b88', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['ccBank'] = material('ccBank', '#8c8758', 0.95, vary='#7d7b4e', vary_scale=10)
M['ccReed'] = material('ccReed', '#6f8a3e', 0.8, vary='#a19c56', vary_scale=8)
M['ccWood'] = material('ccWood', '#7a5a3c', 0.8, vary='#6b4f35', vary_scale=20)

HW, T0, T1 = 9.0, 3.0, 1.3                 # the perimeter walls: height, thickness at the foot and the top
SLOPE = (T0 - T1) / 2 / HW
PX0, PX1, PY0, PY1, BANK, DEPTH, WL = -17.0, -5.0, -24.0, -14.0, 1.8, 2.6, -1.6     # the huachaque
MOUNDS = [(10.0, -16.5, 3.0, 0.7), (16.0, -22.0, 2.5, 0.5), (13.0, -11.5, 2.2, 0.45), (-9.0, -12.0, 2.0, 0.4), (19.5, -14.0, 2.0, 0.5)]
PZ = 2.4                                   # the platform's top


# ------------------------------------------------------------------ the ground: sand, the plaza's floor, the huachaque
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def pool_in(X, Y):
    return min(X - PX0, PX1 - X, Y - PY0, PY1 - Y)


def gh(X, Y):
    h = sum(mh * math.exp(-((X - mx) ** 2 + (Y - my) ** 2) / mr ** 2) for mx, my, mr, mh in MOUNDS)
    m = pool_in(X, Y)
    if m > 0:
        h -= DEPTH * ease(m / BANK)
    return h


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if pool_in(X, Y) > 0:
        return 2 if gh(X, Y) <= WL + 0.02 else 3
    if -18.0 < X < 18.0 and -7.5 < Y < 18.0:
        return 1
    return 0


land = ground_tile(lambda x, y: max(gh(*plan_of(x, y)), WL) * S, [M['ccSand'], M['ccFloor'], M['ccWater'], M['ccBank']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def worn(t):
    return 0.16 * math.sin(t * 0.45) + 0.1 * math.sin(t * 1.3 + 1.2) - 0.55 * math.exp(-((t % 17.0 - 9.0) / 1.6) ** 2)


def wall(ax, ay, bx, by, t0, hfun, gap=(-1.0, -1.0)):
    """A battered adobe wall from a to b, its worn top running smoothly at the heights hfun gives along it."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    bm = K.bm('adobe')
    n = max(1, round(L * 2))
    for i in range(n):
        ta, tb = L * i / n, L * (i + 1) / n
        if gap[0] < (ta + tb) / 2 < gap[1]:
            continue
        rings = []
        for t in (ta, tb):
            h = hfun(t)
            d = SLOPE * h
            px, py = ax + ux * t, ay + uy * t
            rings.append([bm.verts.new(PL.p(px + uy * off, py - ux * off, z)) for off, z in ((-t0 / 2, -0.3), (t0 / 2, -0.3), (t0 / 2 - d, h), (-t0 / 2 + d, h))])
        add_prism(bm, rings[0], rings[1])


FISH = [(-0.5, 0.0), (-0.15, 0.2), (0.2, 0.12), (0.4, 0.25), (0.42, -0.25), (0.2, -0.12), (-0.15, -0.2)]
PELICAN = [(-0.5, 0.1), (-0.2, -0.2), (0.25, -0.2), (0.35, 0.05), (0.3, 0.38), (0.5, 0.42), (0.22, 0.48), (0.16, 0.12), (-0.25, 0.08)]


def lattice(x, y, nx, ny, u0, u1, z0, z1, push=0.0):
    """The fishing-net lattice: rows of raised diamonds, every other row set over by half a step."""
    a, r = 0.7, 0.27
    rows = int((z1 - z0) / (a / 2))
    for i in range(rows + 1):
        zc = z0 + i * a / 2
        k0 = u0 + (a / 2 if i % 2 else 0.0)
        for j in range(int((u1 - k0) / a) + 1):
            u = k0 + j * a
            K.relief('adobe', x - ny * u + nx * push * zc, y + nx * u + ny * push * zc, nx, ny, -0.06, 0.1,
                     [(-r, zc), (0.0, zc + r), (r, zc), (0.0, zc - r)])


def frieze(shape, x, y, nx, ny, u0, u1, zc, step, size, push=0.0):
    for j in range(int((u1 - u0) / step) + 1):
        u = u0 + j * step
        K.relief('adobe', x - ny * u + nx * push * zc, y + nx * u + ny * push * zc, nx, ny, -0.06, 0.12, [(size * a, zc + size * b) for a, b in shape])
    for zb in (zc - 0.62 * size - 0.12, zc + 0.62 * size):
        K.relief('adobe', x - ny * u0 + nx * push * zb, y + nx * u0 + ny * push * zb, nx, ny, -0.06, 0.1,
                 [(-0.6, zb), (u1 - u0 + 0.6, zb), (u1 - u0 + 0.6, zb + 0.12), (-0.6, zb + 0.12)])


# ------------------------------------------------------------------ the perimeter: the high battered walls, the front worn low round the entrance
wall(-21.0, 19.5, 21.0, 19.5, T0, lambda t: HW + worn(t))
for sx in (-1, 1):
    wall(sx * 19.5, -10.5, sx * 19.5, 21.0, T0, lambda t: HW - 1.5 * ease((5.0 - t) / 5.0) + worn(t * 1.3 + 3.0))
wall(-21.0, -9.0, 21.0, -9.0, T0, lambda t: max(1.0, 2.6 + 0.8 * math.sin(0.35 * t) + 0.4 * math.sin(0.9 * t + 0.6)), gap=(19.4, 22.6))

# ------------------------------------------------------------------ the plaza's inner walls, their lattice and fish
for sx in (-1, 1):
    K.box('adobe', sx * 14.5, -7.5, sx * 15.5, 8.0, -0.3, 6.5)
    lattice(sx * 14.5, 0.0, -sx, 0.0, -6.6, 7.4, 1.2, 4.6)
    frieze(FISH, sx * 14.5, 0.0, -sx, 0.0, -6.4, 7.0, 5.45, 1.2, 1.0)
    K.box('adobe', sx * 14.4, -7.5, sx * 15.6, 8.0, 6.5, 6.75)

# ------------------------------------------------------------------ the ramp and the platform with its fish frieze
K.box('adobe', -18.0, 8.0, 18.0, 18.0, -0.3, PZ)
K.prism_x('adobe', -2.2, 2.2, [(3.0, 0.0), (8.0, 0.0), (8.0, PZ)])
for sx in (-1, 1):
    K.prism_x('adobe', min(sx * 2.2, sx * 2.7), max(sx * 2.2, sx * 2.7), [(3.0, -0.3), (8.0, -0.3), (8.0, PZ + 0.7), (3.0, 0.7)])
    frieze(FISH, sx * 9.0, 8.0, 0.0, -1.0, -5.6, 5.4, 1.2, 1.25, 0.9)

# ------------------------------------------------------------------ the three audiencias on the platform, lined with niches
for c in (-9.5, 0.0, 9.5):
    K.box('adobe', c - 3.0, 10.5, c - 2.4, 15.5, PZ, PZ + 3.2)
    K.box('adobe', c + 2.4, 10.5, c + 3.0, 15.5, PZ, PZ + 3.2)
    K.box('adobe', c - 3.0, 14.9, c + 3.0, 15.5, PZ, PZ + 3.2)
    for y in (11.6, 12.9, 14.2):
        K.opening('shade', c - 2.4, y, PZ + 1.0, 0.6, 0.8, 1.0, 0.0, 'rect', 0.25)
        K.opening('shade', c + 2.4, y, PZ + 1.0, 0.6, 0.8, -1.0, 0.0, 'rect', 0.25)
    for x in (-1.6, -0.55, 0.55, 1.6):
        K.opening('shade', c + x, 14.9, PZ + 1.0, 0.6, 0.8, 0.0, -1.0, 'rect', 0.25)

# ------------------------------------------------------------------ the back wall's lattice and pelicans, its face leaning back as it rises
lattice(0.0, 18.0, 0.0, -1.0, -15.5, 15.5, 4.2, 6.8, push=-SLOPE)
frieze(PELICAN, 0.0, 18.0, 0.0, -1.0, -15.0, 15.0, 7.5, 1.5, 1.0, push=-SLOPE)

# ------------------------------------------------------------------ outside: worn wall stubs, the huachaque's reeds, the walkway, people
wall(5.0, -18.0, 17.0, -18.0, 1.8, lambda t: 1.6 + 0.6 * math.sin(0.6 * t) + 0.3 * math.sin(1.4 * t))
wall(17.0, -18.9, 17.0, -12.5, 1.8, lambda t: 1.9 + 0.5 * math.sin(0.9 * t))
for k in range(34):
    t = k / 34 * 2 * (PX1 - PX0 + PY1 - PY0)
    side = (PX1 - PX0, PY1 - PY0, PX1 - PX0, PY1 - PY0)
    s = 0
    while t > side[s]:
        t -= side[s]
        s += 1
    x, y = ((PX0 + t, PY0), (PX1, PY0 + t), (PX1 - t, PY1), (PX0, PY1 - t))[s]
    inward = ((0.0, 1.0), (-1.0, 0.0), (0.0, -1.0), (1.0, 0.0))[s]
    cx, cy = x + inward[0] * (BANK + 0.3), y + inward[1] * (BANK + 0.3)
    for j in range(6):
        a = rng.uniform(0.0, 2 * math.pi)
        bx, by = cx + 0.35 * math.cos(a), cy + 0.35 * math.sin(a)
        h = rng.uniform(1.3, 2.2)
        bar(f'reed{k}_{j}', M['ccReed'], PL.p(bx, by, WL - 0.1), PL.p(bx + 0.25 * math.cos(a), by + 0.25 * math.sin(a), WL + h), 0.08 * S)
K.box('wood', -1.3, -28.5, 1.3, 3.0, 0.1, 0.32)
for y in range(-28, -10, 3):
    for sx in (-1, 1):
        K.box('wood', sx * 1.25 - 0.07, y - 0.07, sx * 1.25 + 0.07, y + 0.07, 0.3, 1.1)
for sx in (-1, 1):
    K.box('wood', sx * 1.25 - 0.05, -28.0, sx * 1.25 + 0.05, -11.0, 0.95, 1.07)
K.people([(0.4, -25.0), (-0.4, -21.0), (0.3, -16.0), (-6.0, -2.0), (5.0, 1.0), (9.0, -4.0), (-10.0, 4.0), (-9.5, 9.8, PZ), (-3.8, -17.5), (6.5, -25.0)],
         PL.people_scale(), seed=1470)
K.build({'adobe': M['ccAdobe'], 'shade': M['shadow'], 'wood': M['ccWood']})

R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('chan-chan')
