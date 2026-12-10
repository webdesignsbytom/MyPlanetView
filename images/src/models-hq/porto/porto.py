# Porto in the high-quality look (hq.py), laid out in metres (the river drawn narrower and the town
# nearer): the Ribeira, its tall narrow houses in ochre, red, pink, blue and tiled fronts, with their
# balconies and terracotta roofs, stacked up the hill above the quay, café umbrellas along it; the
# Dom Luís I bridge over the Douro, its iron arch a lattice crescent between granite abutments, the
# upper deck on the arch's crown and lattice piers with a tram on it, the lower deck hung from the arch
# between its granite pylons; the Sé on the hilltop with its two crenellated towers; across the river,
# Vila Nova de Gaia's white port lodges under their tiled roofs, the rabelo boats moored at the quay
# with their barrels and square sails.
# Run: blender -b --factory-startup -P porto.py -- porto-1024.png 1024 porto.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1886)
M['poGranite'] = masonry('poGranite', '#b7b0a3', '#8e877a', scale=60.0, vary='#a9a295')
bpy.data.objects['turf'].data.materials[0] = M['poGranite']
M['poRiver'] = material('poRiver', '#3f6f6a', 0.06, vary='#4a7d77', vary_scale=3, coat=0.7, bump=0.06, bump_scale=40)
M['poHill'] = material('poHill', '#6f8f48', 0.85, vary='#5f7f3c', vary_scale=14, bump=0.3, bump_scale=120)
M['poIron'] = material('poIron', '#45474a', 0.45, vary='#3c3e41', vary_scale=20, metallic=0.4)
M['poRoof'] = banded(material('poRoof', '#b8573a', 0.75, vary='#a44a30', vary_scale=9, bump=0.2, bump_scale=220), 'X', 40.0, 0.5)
M['poRoofB'] = banded(material('poRoofB', '#a85234', 0.75, vary='#97462c', vary_scale=9, bump=0.2, bump_scale=220), 'Y', 40.0, 0.5)
M['poWhite'] = material('poWhite', '#f1ece2', 0.8, vary='#e6e0d4', vary_scale=20, bump=0.1, bump_scale=200)
M['poTram'] = material('poTram', '#e9e9e4', 0.4)
M['poTramNose'] = material('poTramNose', '#f0c419', 0.4)
M['poWood'] = material('poWood', '#6b4a32', 0.7, vary='#5a3d28', vary_scale=40, bump=0.15, bump_scale=200)
M['poSail'] = material('poSail', '#efe6d2', 0.9)
M['poBarrel'] = banded(material('poBarrel', '#7a5234', 0.7, vary='#6b4529', vary_scale=40), 'Z', 120.0, 0.6)
FRONTS = [material(f'poFront{k}', c, 0.85, vary=c, vary_scale=14, bump=0.12, bump_scale=160)
          for k, c in enumerate(('#e3a83a', '#c0503a', '#e8d5b0', '#d98a7a', '#6f9bb5', '#8db07a', '#f2ece0', '#c96d42', '#e7c36a'))]
FRONTS += [chequer('poAzulejoBlue', '#3a6fb0', '#e9eef4', scale=180.0), chequer('poAzulejoGreen', '#3f8a6a', '#e6efe9', scale=180.0)]
UMBRELLAS = [material(f'poUmbrella{k}', c, 0.7) for k, c in enumerate(('#f2ece0', '#b8372c', '#2f5f8a'))]

S = 0.030               # metres to the tile's units
CX0, CY0 = 2.0, 6.0
RC = (PLINTH_R - 0.006) / S
W, Q = 0.3, 2.6          # the river's and the quays' heights
RS, RN = -18.0, 16.0     # the river's south and north walls
XB, YB = 14.0, -1.0      # the bridge's middle


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def H0(x, y):
    if RS < y < RN:
        return W
    if y >= RN:                                                          # the Ribeira's hill, its top flat
        return Q + 19.0 * smoothstep(21.0, 34.0, y)
    return Q + 19.0 * smoothstep(-6.0, 8.0, x) * smoothstep(-22.0, -32.0, y)   # Gaia: low lodges, the hill by the bridge


def H(x, y):
    return H0(x, y) * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


def ground(z, nz, x, y):
    x, y = x / S + CX0, y / S + CY0
    if RS + 0.3 < y < RN - 0.3:
        return 1
    if y < RS and (nz < 0.8 or (x > -4.0 and z / S > Q + 1.0)):
        return 2
    return 0


land = terrain('banks', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['poGranite'], M['poRiver'], M['poHill']], ground, rings=180, segs=560)
BEFORE = set(bpy.data.objects)
GRANITE, IRON, WHITE, ROOFX, ROOFY, WOOD, SAIL = (bmesh.new() for _ in range(7))
FRONTBM = [bmesh.new() for _ in FRONTS]
UMBBM = [bmesh.new() for _ in UMBRELLAS]
DARK = []


def box(bm, x0, y0, x1, y1, z0, z1):
    pts = [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def beam(bm, p0, p1, w):
    """A square bar from p0 to p1 (scene units) added to a mesh."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((w, w, d.length + w * 0.6, 1)))


def hip(bm, x0, y0, x1, y1, z0, rise, over=0.35):
    x0, y0, x1, y1 = x0 - over, y0 - over, x1 + over, y1 + over
    w, d = x1 - x0, y1 - y0
    c = [bm.verts.new(P(x, y, z0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    if w >= d:
        r = [bm.verts.new(P(x0 + d / 2, (y0 + y1) / 2, z0 + rise)), bm.verts.new(P(x1 - d / 2, (y0 + y1) / 2, z0 + rise))]
        faces = [(c[0], c[1], r[1], r[0]), (c[1], c[2], r[1]), (c[2], c[3], r[0], r[1]), (c[3], c[0], r[0])]
    else:
        r = [bm.verts.new(P((x0 + x1) / 2, y0 + w / 2, z0 + rise)), bm.verts.new(P((x0 + x1) / 2, y1 - w / 2, z0 + rise))]
        faces = [(c[0], c[1], r[0]), (c[1], c[2], r[1], r[0]), (c[2], c[3], r[1]), (c[3], c[0], r[0], r[1])]
    for f in faces:
        bm.faces.new(f)
    bm.faces.new(list(reversed(c)))


def dark(x, y, z, w, h, nrm, shape='rect'):
    q = P(x, y, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, nrm, shape))


# ------------------------------------------------------------------ the river walls and the quays' edges
for y0, y1, top in ((RN - 0.6, RN + 0.4, Q + 0.05), (RS - 0.4, RS + 0.6, Q + 0.05)):
    for k in range(60):
        xa, xb = -48.0 + 2.0 * k, -46.0 + 2.0 * k
        if max(rad(xa, y0), rad(xb, y0), rad(xa, y1), rad(xb, y1)) < RC - 4.0 and not (XB - 7.0 < xa < XB + 5.0):
            box(GRANITE, xa, y0, xb + 0.01, y1, -0.3, top)

# ------------------------------------------------------------------ the Dom Luís I bridge
A, ZS, RISE = 17.0, 1.0, 17.4              # the arch: half span, springing, rise
DECK = 20.9                                 # the upper deck's underside
LOW = 7.0                                   # the lower deck's top


def bp(u, v, z):
    return P(XB + v, YB + u, z)


def arch_low(u):
    return ZS + RISE * (1.0 - (u / A) ** 2)


def arch_up(u):
    return arch_low(u) + 0.35 + 2.15 * (1.0 - (u / A) ** 2)


def rib_v(u):
    return 2.6 + 2.0 * (u / A) ** 2


for s in (-1, 1):                                                        # the abutments at the water's edge
    box(GRANITE, XB - 6.0, YB + s * 15.6, XB + 6.0, YB + s * 19.4, -0.3, ZS + 0.1)
N = 22
US = [-A + 2 * A * k / N for k in range(N + 1)]
for t in (-1, 1):                                                        # the two ribs, lattice crescents
    for a, b in zip(US, US[1:]):
        beam(IRON, bp(a, t * rib_v(a), arch_low(a)), bp(b, t * rib_v(b), arch_low(b)), 0.55 * S)
        beam(IRON, bp(a, t * rib_v(a), arch_up(a)), bp(b, t * rib_v(b), arch_up(b)), 0.55 * S)
        beam(IRON, bp(a, t * rib_v(a), arch_low(a)), bp(b, t * rib_v(b), arch_up(b)), 0.28 * S)
    for u in US[1:-1]:
        beam(IRON, bp(u, t * rib_v(u), arch_low(u)), bp(u, t * rib_v(u), arch_up(u)), 0.3 * S)
for k, u in enumerate(US[1:-1]):                                         # the bracing between them
    beam(IRON, bp(u, -rib_v(u), arch_up(u)), bp(u, rib_v(u), arch_up(u)), 0.3 * S)
    if k % 2 == 0:
        beam(IRON, bp(u, -rib_v(u), arch_low(u)), bp(u, rib_v(u), arch_low(u)), 0.25 * S)
    if k + 2 < len(US) - 1:
        u2 = US[k + 2]
        beam(IRON, bp(u, -rib_v(u), arch_up(u)), bp(u2, rib_v(u2), arch_up(u2)), 0.2 * S)
        beam(IRON, bp(u, rib_v(u), arch_up(u)), bp(u2, -rib_v(u2), arch_up(u2)), 0.2 * S)


def tower(u, z0, z1, half_u=0.9, half_v=3.6):
    """A lattice pier: four legs braced crosswise every few metres."""
    n = max(1, int((z1 - z0) / 3.0))
    for su in (-1, 1):
        for sv in (-1, 1):
            beam(IRON, bp(u + su * half_u, sv * half_v, z0), bp(u + su * half_u, sv * half_v, z1), 0.42 * S)
    for j in range(n + 1):
        z = z0 + (z1 - z0) * j / n
        for su in (-1, 1):
            beam(IRON, bp(u + su * half_u, -half_v, z), bp(u + su * half_u, half_v, z), 0.22 * S)
        for sv in (-1, 1):
            beam(IRON, bp(u - half_u, sv * half_v, z), bp(u + half_u, sv * half_v, z), 0.22 * S)
        if j < n:
            z2 = z0 + (z1 - z0) * (j + 1) / n
            for su in (-1, 1):
                beam(IRON, bp(u + su * half_u, -half_v, z), bp(u + su * half_u, half_v, z2), 0.16 * S)
                beam(IRON, bp(u + su * half_u, half_v, z), bp(u + su * half_u, -half_v, z2), 0.16 * S)


for s in (-1, 1):
    tower(s * A, ZS, DECK)                                               # the tall piers at the springings
for u in (-12.0, -7.5, 7.5, 12.0):                                       # the short ones on the arch
    tower(u, arch_up(u) - 0.3, DECK, half_u=0.5, half_v=rib_v(u))
U1, U2 = -29.5, 34.0                                                     # the upper deck's ends, on the hills
for u in (-23.5, 23.0, 27.5):
    g0 = H0(XB, YB + u)
    if g0 < DECK - 2.0:
        tower(u, g0 - 0.5, DECK)
# the upper deck: a slab on two lattice girders, railings, the tram
box(IRON, XB - 4.0, YB + U1, XB + 4.0, YB + U2, DECK + 1.1, DECK + 1.45)
for t in (-1, 1):
    for k in range(int((U2 - U1) / 1.5)):
        a, b = U1 + 1.5 * k, U1 + 1.5 * (k + 1)
        beam(IRON, bp(a, t * 3.7, DECK), bp(b, t * 3.7, DECK), 0.4 * S)
        beam(IRON, bp(a, t * 3.7, DECK), bp(b, t * 3.7, DECK + 1.1), 0.18 * S)
        beam(IRON, bp(a, t * 3.7, DECK), bp(a, t * 3.7, DECK + 1.1), 0.18 * S)
        beam(IRON, bp(a, t * 3.85, DECK + 2.4), bp(b, t * 3.85, DECK + 2.4), 0.14 * S)
        beam(IRON, bp(a, t * 3.85, DECK + 1.45), bp(a, t * 3.85, DECK + 2.4), 0.1 * S)
for k, (u0, u1) in enumerate(((-9.5, 2.0), (2.3, 13.8))):               # two tram cars
    box(WHITE, XB - 1.35, YB + u0, XB + 1.35, YB + u1, DECK + 1.6, DECK + 4.6)
    for u in [u0 + 0.9 + 1.6 * j for j in range(int((u1 - u0 - 1.0) / 1.6))]:
        for t in (-1, 1):
            dark(XB + t * 1.35, YB + u + 0.6, DECK + 2.9, 1.1, 1.2, (t, 0))
NOSE = bmesh.new()
for u0, u1 in ((-9.75, -9.45), (13.75, 14.05)):
    box(NOSE, XB - 1.37, YB + u0, XB + 1.37, YB + u1, DECK + 1.6, DECK + 4.62)
finish('tramNoses', NOSE, M['poTramNose'], smooth_sides=False)
# the lower deck, hung from the arch between the granite pylons
box(IRON, XB - 3.4, YB - 20.5, XB + 3.4, YB + 20.5, LOW - 0.9, LOW)
for t in (-1, 1):
    for k in range(27):
        a, b = -20.0 + 1.5 * k, -20.0 + 1.5 * (k + 1)
        beam(IRON, bp(a, t * 3.45, LOW + 1.1), bp(b, t * 3.45, LOW + 1.1), 0.14 * S)
        beam(IRON, bp(a, t * 3.45, LOW), bp(a, t * 3.45, LOW + 1.1), 0.1 * S)
    for u in (-10.5, -7.5, -4.5, -1.5, 1.5, 4.5, 7.5, 10.5):
        beam(IRON, bp(u, t * 3.3, LOW), bp(u, t * rib_v(u), arch_low(u)), 0.16 * S)
for s in (-1, 1):
    for t in (-1, 1):                                                    # the pylons
        box(GRANITE, XB + t * 4.0 - 1.1, YB + s * 20.0 - 1.1, XB + t * 4.0 + 1.1, YB + s * 20.0 + 1.1, Q - 0.5, 15.0)
        box(GRANITE, XB + t * 4.0 - 1.35, YB + s * 20.0 - 1.35, XB + t * 4.0 + 1.35, YB + s * 20.0 + 1.35, 15.0, 15.6)
        pyramid(f'pylonCap{s}{t}', M['poGranite'], (XB + t * 4.0 - CX0) * S, (YB + s * 20.0 - CY0) * S, G + 15.6 * S, 2.4 * S, 1.8 * S)
    box(GRANITE, XB - 5.1, YB + s * 20.0 - 0.8, XB + 5.1, YB + s * 20.0 + 0.8, 12.6, 14.0)
    box(GRANITE, XB - 3.4, YB + s * 21.1, XB + 3.4, YB + s * 28.5, Q - 0.5, LOW - 0.02)   # the ramps' walls behind them

# ------------------------------------------------------------------ the Ribeira's houses
HOUSES = []


def house(x0, x1, yf, depth, k):
    """A tall narrow house, its front at yf facing the river, its floors of windows and balconies."""
    g = H0(x0, yf + depth * 0.3) if yf > RN + 6.0 else Q
    gb = min(H0(x0, yf), H0(x1, yf))
    floors = rng.choice((3, 4, 4, 5))
    top = g + 1.0 + 3.1 * floors
    front = rng.randrange(len(FRONTS))
    box(FRONTBM[front], x0, yf, x1, yf + depth, gb - 1.5, top)
    box(WHITE, x0 - 0.05, yf - 0.06, x1 + 0.05, yf + 0.3, top - 0.35, top)                      # the cornice
    w = x1 - x0
    n = max(1, int(w / 1.7))
    for j in range(floors):
        z = g + 1.0 + 3.1 * j + 0.6
        for i in range(n):
            xx = x0 + w * (i + 0.5) / n
            if j == 0 and yf < RN + 6.0:
                dark(xx, yf, g, min(1.5, w / n - 0.4), 2.6, (0, -1), 'round')
                continue
            dark(xx, yf, z, 0.85, 1.9, (0, -1))
            box(WHITE, xx - 0.55, yf - 0.05, xx + 0.55, yf + 0.1, z - 0.15, z)
            if j > 0 and rng.random() < 0.55:                             # an iron balcony
                box(GRANITE, xx - 0.7, yf - 0.55, xx + 0.7, yf, z - 0.15, z)
                box(IRON, xx - 0.7, yf - 0.6, xx + 0.7, yf - 0.5, z + 0.95, z + 1.05)
                for b in range(5):
                    bx = xx - 0.65 + 1.3 * b / 4
                    box(IRON, bx - 0.03, yf - 0.58, bx + 0.03, yf - 0.52, z, z + 0.97)
    hip(ROOFX if w >= depth else ROOFY, x0, yf, x1, yf + depth, top, rng.uniform(1.6, 2.4), over=0.3)
    HOUSES.append((x0, yf, x1, yf + depth))


def row(xa, xb, yf, depth):
    x = xa
    k = len(HOUSES)
    while x < xb - 2.5:
        w = min(rng.uniform(4.0, 6.5), xb - x)
        d = depth + rng.uniform(-0.6, 0.6)
        y = yf + rng.uniform(-0.4, 0.4)
        if max(rad(x, y), rad(x + w, y), rad(x, y + d), rad(x + w, y + d)) < RC - 5.0:
            house(x, x + w, y, d, k)
        k += 1
        x += w


row(-44.0, 6.5, 21.0, 6.5)
row(-43.0, 8.5, 26.0, 6.5)
row(-41.0, -15.6, 31.0, 6.0)
row(1.6, 8.5, 31.0, 6.0)
row(-39.0, -16.0, 36.5, 5.5)
row(1.8, 8.5, 36.5, 5.5)

# the Sé on the hilltop: its two crenellated towers, the rose window, the nave and the cloister's roofs
SX, SY = -7.0, 33.0
GS = H0(SX, SY + 6.0)
box(GRANITE, SX - 6.0, SY + 4.0, SX + 6.0, SY + 12.5, GS - 2.0, GS + 12.0)
for s in (-1, 1):
    box(GRANITE, SX + s * 6.2 - 2.8, SY, SX + s * 6.2 + 2.8, SY + 6.0, GS - 2.0, GS + 19.0)
    for j in range(4):                                                   # the crenellations
        for a in range(4):
            cx = SX + s * 6.2 - 2.5 + 5.0 * a / 3
            box(GRANITE, cx - 0.35, SY - 0.05, cx + 0.35, SY + 0.6, GS + 19.0, GS + 20.0)
            box(GRANITE, cx - 0.35, SY + 5.4, cx + 0.35, SY + 6.05, GS + 19.0, GS + 20.0)
            cy = SY + 0.3 + 5.4 * a / 3
            box(GRANITE, SX + s * 6.2 - 2.85, cy - 0.35, SX + s * 6.2 - 2.25, cy + 0.35, GS + 19.0, GS + 20.0)
            box(GRANITE, SX + s * 6.2 + 2.25, cy - 0.35, SX + s * 6.2 + 2.85, cy + 0.35, GS + 19.0, GS + 20.0)
    lathe(f'seCupola{s}', M['poGranite'], [(1.2 * S, 0.0), (1.1 * S, 0.8 * S), (0.6 * S, 2.2 * S), (0.0, 3.0 * S)], P(SX + s * 6.2, SY + 3.0, GS + 19.0), segs=16, smooth=True)
    for z in (GS + 7.0, GS + 13.0):
        dark(SX + s * 6.2, SY, z, 0.8, 2.4, (0, -1), 'round')
box(GRANITE, SX - 3.4, SY + 0.6, SX + 3.4, SY + 4.2, GS - 2.0, GS + 15.0)
lathe('roseWindow', M['shadow'], [(1.5 * S, 0.0), (1.5 * S, 0.12 * S), (0.0, 0.12 * S)], (0, 0, 0), segs=24,
      matrix=Matrix.Translation(P(SX, SY + 0.6, GS + 10.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
dark(SX, SY + 0.6, GS, 1.8, 4.0, (0, -1), 'round')
add_prism(ROOFY, [ROOFY.verts.new(P(x, SY + 4.0, z)) for x, z in ((SX - 6.3, GS + 12.0), (SX + 6.3, GS + 12.0), (SX, GS + 15.6))],
          [ROOFY.verts.new(P(x, SY + 12.8, z)) for x, z in ((SX - 6.3, GS + 12.0), (SX + 6.3, GS + 12.0), (SX, GS + 15.6))])

# ------------------------------------------------------------------ the quay: café umbrellas, people; trees on the hills
def umbrella(x, y, z, k):
    bm = UMBBM[k]
    q = P(x, y, z + 2.3)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.4 * S, radius2=0.05 * S, depth=0.6 * S, matrix=Matrix.Translation(q))
    box(IRON, x - 0.04, y - 0.04, x + 0.04, y + 0.04, z, z + 2.3)


for k in range(14):
    x = -38.0 + 3.0 * k
    if rad(x, 18.5) < RC - 4.0:
        umbrella(x, 18.6, Q, k % len(UMBRELLAS))
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-40.0, 4.0), rng.uniform(16.8, 20.2), Q) for _ in range(16)]
SPOTS += [(rng.uniform(-30.0, -2.0), rng.uniform(-21.4, -19.0), Q) for _ in range(12)]
SPOTS += [(XB + rng.uniform(-2.5, 2.5), YB + rng.uniform(-16.0, 16.0), LOW) for _ in range(4)]
SPOTS += [(XB + rng.uniform(-3.2, -1.8), YB + rng.uniform(-20.0, 26.0), DECK + 1.45) for _ in range(3)]
for k, (x, y, z) in enumerate(SPOTS):
    if rad(x, y) < RC - 4.0:
        q = P(x, y, z)
        person(f'walker{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)
LEAF, DARKLEAF, TRUNKS, TREES = [], [], bmesh.new(), []
for _ in range(4000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 4.0:
        continue
    gaia_hill = y < RS - 4.0 and x > 2.0 and H0(x, y) > Q + 3.0 and abs(x - XB) > 6.0
    north = y > RN + 5.0 and (x > XB + 5.5 or x < XB - 7.0) and not (SX - 8.0 < x < SX + 8.0 and SY - 1.0 < y < SY + 14.0)
    if not (gaia_hill or north):
        continue
    if any(x0 - 1.5 < x < x1 + 1.5 and y0 - 1.5 < y < y1 + 1.5 for x0, y0, x1, y1 in HOUSES):
        continue
    if any(math.hypot(x - a, y - b) < 3.0 for a, b in TREES):
        continue
    TREES.append((x, y))
    g = H0(x, y)
    h = rng.uniform(4.5, 7.0)
    q0, q1 = P(x, y, g - 0.2), P(x, y, g + h * 0.55)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=7, radius1=0.28 * S, radius2=0.2 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    for j in range(4):
        c = P(x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), g + h * rng.uniform(0.7, 1.0))
        (LEAF if j % 2 else DARKLEAF).append((c.to_tuple(), rng.uniform(1.2, 1.8) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], DARKLEAF, subdivisions=2)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)

# ------------------------------------------------------------------ Gaia's port lodges
for k in range(7):
    x0 = -30.0 + 5.6 * k
    y0, y1 = -28.0, -21.8
    if max(rad(x0, y0), rad(x0 + 5.2, y0)) > RC - 5.5 or x0 + 5.2 > -1.0:
        continue
    box(WHITE, x0, y0, x0 + 5.2, y1, Q - 0.5, Q + 4.2)
    dark(x0 + 2.6, y1, Q, 1.8, 2.6, (0, 1), 'round')
    for xx in (x0 + 1.0, x0 + 4.2):
        dark(xx, y1, Q + 2.8, 0.5, 0.8, (0, 1))
    tri = [(x0 - 0.25, Q + 4.2), (x0 + 5.45, Q + 4.2), (x0 + 2.6, Q + 6.4)]
    add_prism(ROOFY, [ROOFY.verts.new(P(x, y0 - 0.3, z)) for x, z in tri], [ROOFY.verts.new(P(x, y1 + 0.45, z)) for x, z in tri])

# ------------------------------------------------------------------ rabelo boats at the Gaia quay, a tour boat on the river
def rabelo(k, x, y, ang, sail):
    m = Matrix.Translation(P(x, y, W - 0.25)) @ Matrix.Rotation(ang, 4, 'Z')
    lathe(f'rabeloHull{k}', M['poWood'], [(0.0, 0.0), (0.5 * S, 0.05 * S), (0.75 * S, 0.45 * S), (0.85 * S, 0.9 * S)], (0, 0, 0), segs=28, matrix=m, sx=6.5, sy=1.9, smooth=True)
    lathe(f'rabeloDeck{k}', M['poWood'], [(0.8 * S, 0.0), (0.0, 0.0)], (0, 0, 0.86 * S), segs=28, matrix=m, sx=6.5, sy=1.8)
    bm = bmesh.new()
    for i in range(4):                                                    # the barrels
        for j in (-1, 1):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.42 * S, radius2=0.42 * S, depth=0.9 * S,
                                  matrix=Matrix.Translation((-1.6 * S + i * 0.95 * S, j * 0.48 * S, 1.3 * S)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    finish(f'barrels{k}', bm, M['poBarrel'], smooth_all=True)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-4.0 * S, 0.0, 1.9 * S)) @ Matrix.Diagonal((1.4 * S, 1.6 * S, 0.15 * S, 1)))
    for i in (-1, 1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-4.0 * S, i * 0.7 * S, 1.4 * S)) @ Matrix.Diagonal((0.12 * S, 0.12 * S, 1.0 * S, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.5 * S, 0.0, 4.0 * S)) @ Matrix.Diagonal((0.18 * S, 0.18 * S, 6.4 * S, 1)))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    finish(f'rabeloMast{k}', bm, M['poWood'], smooth_sides=False)
    beam(WOOD, m @ Vector((-4.4 * S, 0.0, 2.0 * S)), m @ Vector((-8.2 * S, 0.0, 0.2 * S)), 0.16 * S)        # the long steering oar
    if sail:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.7 * S, 0.0, 4.4 * S)) @ Matrix.Diagonal((0.08 * S, 4.4 * S, 4.2 * S, 1)))
        bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
        finish(f'sail{k}', bm, M['poSail'], smooth_sides=False)
    else:
        beam(SAIL, m @ Vector((0.6 * S, -2.2 * S, 6.6 * S)), m @ Vector((0.6 * S, 2.2 * S, 6.6 * S)), 0.4 * S)


for k, x in enumerate((-32.0, -22.0, -12.5)):
    if rad(x, RS + 2.4) < RC - 6.0:
        rabelo(k, x, RS + 2.4, 0.0, k == 1)
rabelo(3, -8.0, 2.0, math.radians(8.0), True)
m = Matrix.Translation(P(-26.0, 8.5, W - 0.3)) @ Matrix.Rotation(math.radians(-6.0), 4, 'Z')
lathe('tourHull', M['poWhite'], [(0.0, 0.0), (0.5 * S, 0.06 * S), (0.8 * S, 0.5 * S), (0.9 * S, 1.1 * S)], (0, 0, 0), segs=28, matrix=m, sx=6.0, sy=2.0, smooth=True)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-0.5 * S, 0.0, 1.9 * S)) @ Matrix.Diagonal((7.0 * S, 2.6 * S, 1.6 * S, 1)))
bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
finish('tourCabin', bm, M['poRiver'], smooth_sides=False)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-0.5 * S, 0.0, 2.8 * S)) @ Matrix.Diagonal((7.4 * S, 3.0 * S, 0.18 * S, 1)))
bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
finish('tourRoof', bm, M['poWhite'], smooth_sides=False)

for k, bm in enumerate(FRONTBM):
    finish(f'fronts{k}', bm, FRONTS[k], smooth_sides=False)
for k, bm in enumerate(UMBBM):
    finish(f'umbrellas{k}', bm, UMBRELLAS[k], smooth_sides=False)
finish('granite', GRANITE, M['poGranite'], smooth_sides=False)
finish('iron', IRON, M['poIron'], smooth_sides=False)
finish('white', WHITE, M['poWhite'], smooth_sides=False)
finish('roofsX', ROOFX, M['poRoof'], smooth_sides=False)
finish('roofsY', ROOFY, M['poRoofB'], smooth_sides=False)
finish('wood', WOOD, M['poWood'], smooth_sides=False)
finish('furledSails', SAIL, M['poSail'], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.3 * S)

R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('porto')
