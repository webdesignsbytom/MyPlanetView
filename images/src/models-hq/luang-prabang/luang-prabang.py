# Luang Prabang in the high-quality look (hq.py), laid out in metres: Wat Xieng Thong, the town's royal
# temple on the Mekong: the sim, its roofs sweeping low in three tiers stepping down at each end over a
# lower skirt on posts, the dark brown tiles, the gilded ridge spires (the dok so fa) and naga horns at
# every gable, the black lacquered walls stencilled in gold, the tree of life in glass mosaic on its back
# wall; the red chapel in its mosaic, the funeral carriage house with its gilded front, two white
# stupas; palms and frangipani round the paved courtyard; monks in saffron; the Mekong's bank and its
# brown water with long-tail boats.
# Run: blender -b --factory-startup -P luang-prabang.py -- luang-prabang-1024.png 1024 luang-prabang.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1560)
M['lpPave'] = masonry('lpPave', '#d2c3a8', '#b09f82', scale=70.0, vary='#c6b597')
bpy.data.objects['turf'].data.materials[0] = M['lpPave']
M['lpLawn'] = material('lpLawn', '#6f9a45', 0.85, vary='#5f8a3a', vary_scale=20, bump=0.3, bump_scale=200)
M['lpBank'] = material('lpBank', '#7d8a4c', 0.9, vary='#8c7656', vary_scale=8, bump=0.3, bump_scale=120)
M['lpRiver'] = material('lpRiver', '#9a7a52', 0.12, vary='#8c6e48', vary_scale=3, coat=0.5, bump=0.05, bump_scale=40)
M['lpStucco'] = material('lpStucco', '#eee8dc', 0.8, vary='#e2dbcc', vary_scale=20, bump=0.1, bump_scale=200)
M['lpBlack'] = material('lpBlack', '#1f1a17', 0.35, vary='#2a221d', vary_scale=20, coat=0.3)
M['lpRed'] = material('lpRed', '#8a2a22', 0.6, vary='#7a241d', vary_scale=20)
M['lpRoof'] = banded(material('lpRoof', '#5e4033', 0.75, vary='#4e352b', vary_scale=9, bump=0.2, bump_scale=220), 'Z', 26.0, 0.9)
M['lpRidge'] = material('lpRidge', '#4e362b', 0.7)
M['lpCarved'] = material('lpCarved', '#e0b04a', 0.35, vary='#c8963a', vary_scale=60, bump=0.8, bump_scale=320, metallic=1.0)
M['lpTree'] = mosaic('lpTree', ((0.35, '#e0b04a'), (0.2, '#4f9a5a'), (0.15, '#e6dccb'), (0.15, '#3a6fb0'), (0.15, '#c2413a')), scale=150.0, mortar='#5a1d18')
M['lpChapel'] = mosaic('lpChapel', ((0.6, '#b8473d'), (0.12, '#e0b04a'), (0.1, '#e6dccb'), (0.1, '#3a6fb0'), (0.08, '#4f9a5a')), scale=120.0, mortar='#8a2c25')
M['lpSaffron'] = material('lpSaffron', '#e8892b', 0.8, vary='#d97a22', vary_scale=40)
M['palmTrunk'] = material('palmTrunk', '#8a7560', 0.9, vary='#7a6550', vary_scale=60, bump=0.4, bump_scale=200)
M['frond'] = material('frond', '#4f8a32', 0.8, vary='#3f7a2a', vary_scale=14, bump=0.3, bump_scale=90)
M['lpBloom'] = material('lpBloom', '#f6efe0', 0.7, vary='#f2d98a', vary_scale=40)
M['lpPinkBloom'] = material('lpPinkBloom', '#d9478f', 0.8, vary='#c43a7f', vary_scale=20, bump=0.4, bump_scale=90)
M['lpYellowBloom'] = material('lpYellowBloom', '#f0b429', 0.8, vary='#e39a1c', vary_scale=20, bump=0.4, bump_scale=90)
M['lpBranch'] = material('lpBranch', '#9a9085', 0.85)
M['lpHull'] = material('lpHull', '#5a3c2b', 0.6, vary='#4e3324', vary_scale=30)
M['lpBoatRoof'] = material('lpBoatRoof', '#3f6f9a', 0.6)

S = 0.040               # metres to the tile's units
CX0, CY0 = 0.0, 2.0
RC = (PLINTH_R - 0.006) / S
L, W = 1.5, 0.25         # the courtyard's and the river's heights
THETA = -10.0            # the final turn; the camera then looks from PHI
PHI = math.radians(-122.0 - THETA)
AX, AY = -math.cos(PHI), -math.sin(PHI)      # away from the camera
RX, RY = -math.sin(PHI), math.cos(PHI)       # the picture's right
RIVER = 21.0             # the river's edge, measured away from the camera
TH = 0.35                # a roof's thickness


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def away(x, y):
    return (x - CX0) * AX + (y - CY0) * AY


def H(x, y):
    h = L + (W - L) * smoothstep(RIVER - 7.0, RIVER, away(x, y))
    return h * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


LAWNS = [(-22.0, -31.0, -2.5, -13.5), (2.5, -31.0, 15.0, -13.5), (-31.0, -8.0, -19.0, 3.0), (17.5, -31.0, 31.0, -15.5)]


def on_lawn(x, y):
    return any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in LAWNS)


def ground(z, nz, x, y):
    x, y = x / S + CX0, y / S + CY0
    if away(x, y) > RIVER - 0.4 and z / S < W + 0.12:
        return 2
    if away(x, y) > RIVER - 7.4:
        return 1
    return 0


land = terrain('courtyard', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['lpPave'], M['lpBank'], M['lpRiver']],
               ground, rings=170, segs=520)
BEFORE = set(bpy.data.objects)
STUCCO, BLACK, RED, ROOF, RIDGE, GOLD, CARVED, TREE, CHAPEL, LAWN = (bmesh.new() for _ in range(10))
DARK = []


def ground_slab(bm, poly, z0, z1):
    """A flat piece of ground from a (x, y) outline in metres, cut where the base starts to fall away."""
    pts = clip_to_plinth([((x - CX0) * S, (y - CY0) * S) for x, y in poly], margin=0.0, radius=1.28)
    if len(pts) >= 3:
        add_prism(bm, [bm.verts.new((x, y, G + z0 * S)) for x, y in pts], [bm.verts.new((x, y, G + z1 * S)) for x, y in pts])


for x0, y0, x1, y1 in LAWNS:                                             # the lawns in their white kerbs
    ground_slab(STUCCO, [(x0 - 0.3, y0 - 0.3), (x1 + 0.3, y0 - 0.3), (x1 + 0.3, y1 + 0.3), (x0 - 0.3, y1 + 0.3)], L - 0.1, L + 0.14)
    ground_slab(LAWN, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], L - 0.1, L + 0.2)


class Frame:
    """A building's own axes: u along it, v across, z up from its floor."""
    def __init__(self, cx, cy, ang, z0):
        self.cx, self.cy, self.ang, self.z0 = cx, cy, ang, z0
        self.c, self.s = math.cos(ang), math.sin(ang)

    def __call__(self, u, v, z):
        return P(self.cx + u * self.c - v * self.s, self.cy + u * self.s + v * self.c, self.z0 + z)

    def normal(self, nu, nv):
        return (nu * self.c - nv * self.s, nu * self.s + nv * self.c)


def fbox(bm, F, u0, v0, u1, v1, z0, z1):
    pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    add_prism(bm, [bm.verts.new(F(u, v, z0)) for u, v in pts], [bm.verts.new(F(u, v, z1)) for u, v in pts])


def fext(bm, F, u0, u1, pts):
    """A (v, z) outline drawn out along u."""
    add_prism(bm, [bm.verts.new(F(u0, v, z)) for v, z in pts], [bm.verts.new(F(u1, v, z)) for v, z in pts])


def fextv(bm, F, v0, v1, pts):
    """A (u, z) outline drawn out along v."""
    add_prism(bm, [bm.verts.new(F(u, v0, z)) for u, z in pts], [bm.verts.new(F(u, v1, z)) for u, z in pts])


def dark(F, u, v, z, w, h, nu, nv, shape='rect'):
    q = F(u, v, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, F.normal(nu, nv), shape))


def g(t):
    t = max(0.0, min(1.0, t))
    return 0.65 * t + 0.35 * (1.0 - (1.0 - t) ** 2)


def prof(v, Z, Wd, E):
    """A Lao roof's section: steep at the ridge, easing towards the eaves."""
    return E + (Z - E) * (1.0 - g(abs(v) / Wd))


def curve(Z, Wd, E, off, lim, n=14):
    return [(v, prof(v, Z, Wd, E) + off) for v in (-lim + lim * k / n for k in range(2 * n + 1))]


def roofs(F, tiers, panel, sc=1.0, sunburst=True):
    """The tiers of a Lao roof, each a curved shell: its gables recessed under it, gold bargeboards along
    their edges, a ridge cap, naga horns (chofa) at the ridge's ends and little hooks at the eaves."""
    for k, (hx, Z, Wd, E) in enumerate(tiers):
        fext(ROOF, F, -hx, hx, curve(Z, Wd, E, 0.0, Wd) + curve(Z, Wd, E, -TH, Wd)[::-1])
        rv = 0.16 * sc
        fext(RIDGE, F, -hx - 0.02, hx + 0.02, [(-rv, prof(rv, Z, Wd, E) - 0.06), (rv, prof(rv, Z, Wd, E) - 0.06),
                                                (0.1 * sc, Z + 0.22 * sc), (-0.1 * sc, Z + 0.22 * sc)])
        lowest = k == len(tiers) - 1
        for s in (-1, 1):
            lim = Wd - 0.6 * sc
            pts = [(v, z - 0.4 * sc) for v, z in curve(Z, Wd, E, 0.0, lim)] + [(lim, E - 0.6 * sc), (-lim, E - 0.6 * sc)]
            fext(panel, F, s * (hx - 0.45 * sc), s * (hx - 0.25 * sc), pts)
            fext(GOLD, F, s * (hx + 0.005), s * (hx + 0.1 * sc), curve(Z, Wd, E, 0.03 * sc, Wd) + curve(Z, Wd, E, -0.38 * sc, Wd)[::-1])
            horn = [(0.0, -0.1), (0.25, 0.45), (0.42, 0.95), (0.45, 1.45), (0.33, 1.82), (0.12, 2.0)]
            tube(f'chofa{id(F)}{k}{s}', M['gold'], [tuple(F(s * (hx + du * sc), 0.0, Z + dz * sc)) for du, dz in horn], 0.09 * sc * S)
            for t in (-1, 1):
                hook = [(0.0, 0.0, -0.1), (0.06, 0.12, 0.18), (0.14, 0.2, 0.48), (0.06, 0.12, 0.72)]
                tube(f'hook{id(F)}{k}{s}{t}', M['gold'], [tuple(F(s * (hx + du * sc), t * (Wd - 0.12 * sc + dv * sc), E + dz * sc)) for du, dv, dz in hook], 0.06 * sc * S)
            # the gable's gilded carving: a medallion, and rays on the lowest gable
            uf = s * (hx - 0.25 * sc)
            if lowest and sunburst:
                zc, r = E + 0.3 * (Z - E), 0.11 * (Z - E)
                fext(GOLD, F, uf - s * 0.01, uf + s * 0.1 * sc, [(-lim, E - 0.6 * sc), (lim, E - 0.6 * sc), (lim, E - 0.38 * sc), (-lim, E - 0.38 * sc)])
                for a in (-150, -120, -60, -30, 0, 25, 50, 75, 105, 130, 155, 180):
                    rl = 0.3 * (Z - E) * (0.75 if a < 0 else 1.0)
                    q0 = F(uf + s * 0.04 * sc, r * 0.8 * math.cos(math.radians(a)), zc + r * 0.8 * math.sin(math.radians(a)))
                    q1 = F(uf + s * 0.04 * sc, rl * math.cos(math.radians(a)), zc + rl * math.sin(math.radians(a)))
                    bar(f'ray{id(F)}{k}{s}{a}', M['gold'], q0, q1, 0.12 * sc * S)
            else:
                zc, r = Z - 0.9 * sc, 0.3 * sc
            m = Matrix.Translation(F(uf, 0.0, zc)) @ Matrix.Rotation(F.ang, 4, 'Z') @ Matrix.Rotation(s * math.pi / 2, 4, 'Y')
            cylinder(f'medallion{id(F)}{k}{s}', M['gold'], r * S, 0.12 * sc * S, (0, 0, 0), segs=24, matrix=m)


def spire(name, F, u, z, h):
    prof_ = [(0.0, 0.0), (0.22, 0.0), (0.22, 0.12), (0.1, 0.18), (0.2, 0.32), (0.06, 0.4), (0.16, 0.52), (0.05, 0.6),
             (0.12, 0.7), (0.035, 0.78), (0.0, 1.0)]
    lathe(name, M['gold'], [(r * h * 0.55 * S, zz * h * S) for r, zz in prof_], F(u, 0.0, z), segs=12)


# ------------------------------------------------------------------ the courtyard's low white wall, open to the river bank
WR, GATE = 34.0, 3.0
N = 220
ring = [(CX0 + WR * math.cos(2 * math.pi * k / N), CY0 + WR * math.sin(2 * math.pi * k / N)) for k in range(N)]

def walled(k):
    (xa, ya), (xb, yb) = ring[k % N], ring[(k + 1) % N]
    return not (max(away(xa, ya), away(xb, yb)) > RIVER - 8.0 or (min(ya, yb) < CY0 - 20.0 and max(abs(xa), abs(xb)) < GATE + 0.45))


ENDS = []
for k in range(N):
    (xa, ya), (xb, yb) = ring[k], ring[(k + 1) % N]
    if not walled(k):
        continue
    if not walled(k - 1):
        ENDS.append((xa, ya))
    if not walled(k + 1):
        ENDS.append((xb, yb))
    def side(x, y, d):
        f = (WR + d) / WR
        return (CX0 + (x - CX0) * f, CY0 + (y - CY0) * f)
    poly = [side(xa, ya, -0.3), side(xb, yb, -0.3), side(xb, yb, 0.3), side(xa, ya, 0.3)]
    add_prism(STUCCO, [STUCCO.verts.new(P(x, y, L - 0.7)) for x, y in poly], [STUCCO.verts.new(P(x, y, L + 1.25)) for x, y in poly])
    cap = [side(xa, ya, -0.45), side(xb, yb, -0.45), side(xb, yb, 0.45), side(xa, ya, 0.45)]
    mid = [side(xa, ya, 0.0), side(xb, yb, 0.0)]
    add_prism(ROOF, [ROOF.verts.new(P(*cap[0], L + 1.2)), ROOF.verts.new(P(*cap[3], L + 1.2)), ROOF.verts.new(P(*mid[0], L + 1.55))],
              [ROOF.verts.new(P(*cap[1], L + 1.2)), ROOF.verts.new(P(*cap[2], L + 1.2)), ROOF.verts.new(P(*mid[1], L + 1.55))])
GY = CY0 - math.sqrt(WR ** 2 - GATE ** 2)
for k, (x, y) in enumerate([(-GATE, GY), (GATE, GY)] + [e for e in ENDS if e[1] > CY0 - 20.0]):   # the gate's pillars, the wall's ends
    q = P(x, y, L - 0.7)
    lathe(f'gatePier{k}', M['lpStucco'], [(0.0, 0.0), (0.6 * S, 0.0), (0.6 * S, 3.1 * S), (0.75 * S, 3.1 * S), (0.75 * S, 3.35 * S), (0.45 * S, 3.35 * S),
                                          (0.0, 3.5 * S)], (0, 0, 0), segs=4, matrix=Matrix.Translation(q) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    lathe(f'gateFinial{k}', M['gold'], [(0.0, 3.45 * S), (0.22 * S, 3.45 * S), (0.12 * S, 3.9 * S), (0.05 * S, 4.4 * S), (0.0, 4.7 * S)], q, segs=12, smooth=True)

# ------------------------------------------------------------------ the sim
SIM = Frame(0.0, 0.0, 0.0, L + 1.3)
fbox(STUCCO, SIM, -16.0, -9.9, 16.0, 9.9, -1.6, -0.8)
fbox(STUCCO, SIM, -15.5, -9.4, 15.5, 9.4, -0.8, 0.0)
fbox(RED, SIM, -15.53, -9.43, 15.53, 9.43, -0.32, -0.2)               # a red band round the plinth
for k in range(5):                                                       # the stairs on the south side
    fbox(STUCCO, SIM, -2.0, -9.4 - 0.5 * (5 - k), 2.0, -9.3, -1.6, -1.3 + 0.26 * (k + 1))
for u in (-2.25, 2.25):                                                  # their naga balustrades
    bar(f'naga{u}', M['lpStucco'], SIM(u, -12.0, -0.65), SIM(u, -9.6, 0.75), 0.42 * S)
    bar(f'nagaHead{u}', M['lpStucco'], SIM(u, -11.9, -0.9), SIM(u, -12.5, 0.65), 0.5 * S)
    bar(f'nagaCrest{u}', M['gold'], SIM(u, -12.45, 0.45), SIM(u, -12.75, 1.05), 0.3 * S)
fbox(BLACK, SIM, -11.5, -4.4, 11.5, 4.4, -0.05, 5.1)                    # the hall's walls

for t in (-1, 1):                                                        # the long walls: windows and gold stencils
    def strip(bm, u0, u1, z0, z1, d0=0.0, d1=0.04):
        fextv(bm, SIM, t * (4.4 + d0), t * (4.4 + d1), [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
    for uc in (-9.0, -6.0, -3.0, 0.0, 3.0, 6.0, 9.0):
        if uc in (-6.0, 0.0, 6.0):
            dark(SIM, uc, t * 4.4, 1.3, 1.3, 2.2, 0, t)
            for side in (-1, 1):                                         # the shutters, opened back
                strip(CARVED, uc + side * 0.68, uc + side * 1.3, 1.3, 3.5)
            strip(GOLD, uc - 0.78, uc + 0.78, 3.5, 3.68)
            strip(GOLD, uc - 0.78, uc + 0.78, 1.12, 1.3)
            continue
        for u0, u1, z0, z1 in ((uc - 1.1, uc + 1.1, 0.5, 0.58), (uc - 1.1, uc + 1.1, 4.3, 4.38),
                               (uc - 1.1, uc - 1.02, 0.5, 4.38), (uc + 1.02, uc + 1.1, 0.5, 4.38)):
            strip(GOLD, u0, u1, z0, z1)
        for i in range(3):                                               # the stencilled lozenges
            for j in range(6):
                u, z = uc - 0.6 + 0.6 * i, 0.95 + 0.62 * j
                fextv(GOLD, SIM, t * 4.4, t * 4.43, [(u - 0.17, z), (u, z - 0.22), (u + 0.17, z), (u, z + 0.22)])
    strip(GOLD, -11.4, 11.4, 0.0, 0.18)
# the back wall's tree of life on its red ground
fext(RED, SIM, -11.56, -11.48, [(-4.0, 0.15), (4.0, 0.15), (4.0, 4.2), (-4.0, 4.2)])
fext(TREE, SIM, -11.6, -11.54, [(-0.3, 0.15), (0.3, 0.15), (0.14, 2.4), (-0.14, 2.4)])
for (v0, z0, v1, z1) in ((0.0, 1.2, -1.9, 2.2), (0.0, 1.2, 1.9, 2.2), (0.0, 1.9, -2.9, 3.0), (0.0, 1.9, 2.9, 3.0), (0.0, 2.3, -1.3, 3.5), (0.0, 2.3, 1.3, 3.5)):
    bar('bough', M['lpTree'], SIM(-11.58, v0, z0), SIM(-11.58, v1, z1), 0.14 * S)
for _ in range(34):
    v, z = rng.uniform(-3.6, 3.6), rng.uniform(1.6, 3.9)
    if abs(v) > 3.6 * (1.0 - (z - 1.6) / 4.6) + 0.4:
        continue
    r = rng.uniform(0.18, 0.32)
    fext(TREE, SIM, -11.62, -11.55, [(v + r * math.cos(2 * math.pi * a / 8), z + r * math.sin(2 * math.pi * a / 8)) for a in range(8)])
for v in (-3.0, 3.0):                                                    # birds and deer at its foot
    fext(TREE, SIM, -11.6, -11.54, [(v - 0.45, 0.3), (v + 0.45, 0.3), (v + 0.3, 0.8), (v - 0.3, 0.8)])
# the front: three gilded doors
for v0, v1, h in ((-0.8, 0.8, 3.4), (-3.2, -1.8, 2.8), (1.8, 3.2, 2.8)):
    fext(CARVED, SIM, 11.48, 11.56, [(v0, 0.0), (v1, 0.0), (v1, h), (v0, h)])
# the posts under the skirt and the porches
SKIRT = (13.0, 4.8, 5.05, 9.0, 2.5)
TIERS = [(6.5, 12.2, 5.6, 5.4), (9.75, 10.9, 6.05, 4.8), (13.0, 9.6, 6.5, 4.2)]


def skirt_z(v):
    hxs, v0, z0, v1, z1 = SKIRT
    return z1 + (z0 - z1) * (1.0 - g((v - v0) / (v1 - v0)))


def post(F, u, v, top, w=0.22):
    fbox(BLACK, F, u - w, v - w, u + w, v + w, -0.02, top)
    fbox(GOLD, F, u - w - 0.04, v - w - 0.04, u + w + 0.04, v + w + 0.04, -0.02, 0.28)
    fbox(GOLD, F, u - w - 0.04, v - w - 0.04, u + w + 0.04, v + w + 0.04, top - 0.42, top - 0.2)


for t in (-1, 1):
    for u in range(-12, 13, 3):
        post(SIM, float(u), t * 8.6, skirt_z(8.6) - TH + 0.05)
for s in (-1, 1):
    for v in (-4.4, -1.6, 1.6, 4.4):
        post(SIM, s * 12.42, v, TIERS[2][3] - 0.58)
roofs(SIM, TIERS, RED)
hxs, v0, z0, v1, z1 = SKIRT
for t in (-1, 1):
    vs = [v0 + (v1 - v0) * k / 16 for k in range(17)]
    top = [(t * v, skirt_z(v)) for v in vs]
    bot = [(t * v, skirt_z(v) - TH) for v in vs]
    fext(ROOF, SIM, -hxs, hxs, top + bot[::-1])
    for s in (-1, 1):
        fext(GOLD, SIM, s * (hxs + 0.005), s * (hxs + 0.09), [(t * v, skirt_z(v) + 0.03) for v in vs] + [(t * v, skirt_z(v) - 0.38) for v in vs][::-1])
for k in range(-4, 5):                                                   # the dok so fa on the top ridge
    spire(f'dokSoFa{k}', SIM, 0.6 * k, TIERS[0][1] + 0.12, 2.5 - 0.3 * abs(k))

# ------------------------------------------------------------------ the red chapel
RC_ = Frame(-24.0, 10.0, math.pi, L + 0.7)
fbox(STUCCO, RC_, -4.3, -3.4, 4.3, 3.4, -1.0, 0.0)
fbox(CHAPEL, RC_, -3.0, -2.2, 3.0, 2.2, -0.05, 4.0)
dark(RC_, 3.0, 0.0, 0.0, 1.3, 2.4, 1, 0)
for v in (-0.78, 0.78):
    fext(GOLD, RC_, 2.98, 3.08, [(v - 0.1, 0.0), (v + 0.1, 0.0), (v + 0.1, 2.6), (v - 0.1, 2.6)])
fext(GOLD, RC_, 2.98, 3.08, [(-0.88, 2.4), (0.88, 2.4), (0.88, 2.62), (-0.88, 2.62)])
for u in (-1.5, 0.0, 1.5):
    for t in (-1, 1):
        dark(RC_, u, t * 2.2, 1.4, 0.7, 1.2, 0, t)
for v in (-2.0, 2.0):
    post(RC_, 3.4, v, 2.82, w=0.16)
roofs(RC_, [(2.6, 7.0, 3.0, 3.9), (3.8, 5.9, 3.4, 3.4)], RED, sc=0.6)
spire('chapelSpire', RC_, 0.0, 7.1, 1.6)

# ------------------------------------------------------------------ the funeral carriage house
CH = Frame(23.0, -5.0, -math.pi / 2, L + 0.9)
fbox(STUCCO, CH, -6.6, -4.4, 6.6, 4.4, -1.2, 0.0)
fbox(STUCCO, CH, -5.5, -3.5, 5.5, 3.5, -0.05, 4.6)
fext(CARVED, CH, 5.48, 5.6, [(-3.2, 0.0), (3.2, 0.0), (3.2, 4.4), (-3.2, 4.4)])          # its gilded front
for v in (-3.25, -1.1, 1.1, 3.25):
    fext(BLACK, CH, 5.55, 5.66, [(v - 0.08, 0.0), (v + 0.08, 0.0), (v + 0.08, 4.4), (v - 0.08, 4.4)])
for z in (0.0, 3.3, 4.28):
    fext(BLACK, CH, 5.55, 5.66, [(-3.33, z), (3.33, z), (3.33, z + 0.14), (-3.33, z + 0.14)])
for t in (-1, 1):
    for u in (-3.3, -1.1, 1.1, 3.3):
        dark(CH, u, t * 3.5, 1.2, 0.9, 1.7, 0, t)
        fextv(GOLD, CH, t * 3.5, t * 3.55, [(u - 0.6, 2.9), (u + 0.6, 2.9), (u + 0.6, 3.08), (u - 0.6, 3.08)])
for v in (-3.5, -1.1, 1.1, 3.5):
    post(CH, 5.85, v, 3.97, w=0.18)
roofs(CH, [(3.8, 9.2, 4.3, 5.0), (6.1, 8.2, 4.7, 4.4)], CARVED, sc=0.75, sunburst=False)

# ------------------------------------------------------------------ the stupas
def stupa(name, x, y, h):
    k = h / 8.5
    q = P(x, y, L - 0.1)
    lathe(name + 'Base', M['lpStucco'], [(0.0, 0.0), (2.0 * k * S, 0.0), (2.0 * k * S, 0.8 * k * S), (1.7 * k * S, 0.8 * k * S), (1.7 * k * S, 1.5 * k * S),
                                          (1.45 * k * S, 1.5 * k * S), (1.45 * k * S, 2.1 * k * S), (0.0, 2.1 * k * S)], (0, 0, 0), segs=4, matrix=Matrix.Translation(q) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    lathe(name + 'Bell', M['lpStucco'], [(0.0, 2.05 * k * S), (1.35 * k * S, 2.05 * k * S), (1.4 * k * S, 2.6 * k * S), (1.28 * k * S, 3.4 * k * S), (0.95 * k * S, 4.1 * k * S),
                                          (0.55 * k * S, 4.5 * k * S), (0.45 * k * S, 5.0 * k * S), (0.0, 5.0 * k * S)], q, segs=28, smooth=True)
    lathe(name + 'Spire', M['gold'], [(0.0, 4.95 * k * S), (0.42 * k * S, 4.95 * k * S), (0.3 * k * S, 5.8 * k * S), (0.2 * k * S, 6.0 * k * S), (0.12 * k * S, 7.4 * k * S), (0.0, 8.5 * k * S)], q, segs=16, smooth=True)


stupa('stupaA', -14.0, 15.0, 8.5)
stupa('stupaB', -26.0, -10.0, 7.0)

# ------------------------------------------------------------------ palms, frangipani, shrubs
def palm(name, x, y, h):
    z = H(x, y)
    lathe(name, M['palmTrunk'], [(0.38 * S, 0.0), (0.3 * S, h * 0.5 * S), (0.26 * S, h * S), (0.0, h * S)], P(x, y, z - 0.2), segs=10, smooth=True)
    bm = bmesh.new()
    for f in range(11):
        b = 2 * math.pi * f / 11 + x
        m = Matrix.Translation(P(x + 1.9 * math.cos(b), y + 1.9 * math.sin(b), z + h - 0.5)) @ Matrix.Rotation(b, 4, 'Z') @ Matrix.Rotation(0.42, 4, 'Y') @ Matrix.Diagonal((2.3 * S, 0.5 * S, 0.12 * S, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m)
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


LEAF, DARKLEAF, BLOOM, PINK, YELLOW, BRANCH = [], [], [], [], [], bmesh.new()


def frangipani(x, y, h):
    z = H(x, y)
    for a in range(3):
        b = 2 * math.pi * a / 3 + x
        q0 = P(x, y, z + 0.2)
        q1 = P(x + 1.4 * math.cos(b), y + 1.4 * math.sin(b), z + h * 0.7)
        bmesh.ops.create_cone(BRANCH, cap_ends=True, segments=6, radius1=0.16 * S, radius2=0.1 * S, depth=(q1 - q0).length,
                              matrix=Matrix.Translation((q0 + q1) / 2) @ (q1 - q0).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())
        for j in range(3):
            c = P(x + 1.6 * math.cos(b) + rng.uniform(-0.7, 0.7), y + 1.6 * math.sin(b) + rng.uniform(-0.7, 0.7), z + h * rng.uniform(0.8, 0.98))
            LEAF.append((c.to_tuple(), rng.uniform(0.8, 1.1) * S, 0.7))
            for _ in range(4):
                BLOOM.append(((c + Vector((rng.uniform(-0.7, 0.7) * S, rng.uniform(-0.7, 0.7) * S, rng.uniform(0.3, 0.6) * S))).to_tuple(), 0.2 * S, 0.7))


for k, (x, y, h) in enumerate(((-30.0, -6.0, 11.0), (-28.0, 8.0, 12.0), (-20.0, 18.0, 10.5), (18.0, 14.0, 11.5), (31.0, 4.0, 11.0),
                               (27.0, -15.0, 10.0), (6.0, 20.0, 12.0), (-31.5, -16.0, 9.5))):
    if rad(x, y) < RC - 5.0:
        palm(f'palm{k}', x, y, h)
for x, y in ((-20.0, -20.0), (8.0, -26.0), (-19.0, 3.5), (-12.0, -30.0), (14.5, -14.5)):
    if rad(x, y) < RC - 5.0:
        frangipani(x, y, rng.uniform(4.5, 5.5))
for x0, y0, x1, y1 in LAWNS:                                             # clumps of shrubs and flowers on the lawns
    for _ in range(int((x1 - x0) * (y1 - y0) / 9.0)):
        x, y = rng.uniform(x0 + 0.8, x1 - 0.8), rng.uniform(y0 + 0.8, y1 - 0.8)
        if min(x - x0, x1 - x, y - y0, y1 - y) > 2.2 or rad(x, y) > 30.5:
            continue
        pick = rng.random()
        for _ in range(rng.randint(2, 4)):
            r = rng.uniform(0.45, 0.85)
            xx, yy = x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6)
            (DARKLEAF if pick < 0.5 else PINK if pick < 0.75 else YELLOW if pick < 0.88 else LEAF).append((P(xx, yy, L + 0.2 + r * 0.4).to_tuple(), r * S, 0.75))
for _ in range(900):                                                     # bushes and trees on the river bank
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    a = away(x, y)
    if not (RIVER - 6.8 < a < RIVER - 0.8) or rad(x, y) > RC - 3.0:
        continue
    r = rng.uniform(0.7, 1.5)
    (LEAF if rng.random() < 0.5 else DARKLEAF).append((P(x, y, H(x, y) + r * 0.5).to_tuple(), r * S, 0.8))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], DARKLEAF, subdivisions=2)
blob_cloud('frangipaniFlowers', M['lpBloom'], BLOOM, subdivisions=1)
blob_cloud('bougainvillea', M['lpPinkBloom'], PINK, subdivisions=2)
blob_cloud('marigolds', M['lpYellowBloom'], YELLOW, subdivisions=2)
finish('branches', BRANCH, M['lpBranch'], smooth_sides=False)

# ------------------------------------------------------------------ long-tail boats on the Mekong
def boat(k, along, out, length, roofed):
    x = CX0 + AX * (RIVER + out) + RX * along
    y = CY0 + AY * (RIVER + out) + RY * along
    ang = math.atan2(RY, RX)
    m = Matrix.Translation(P(x, y, W - 0.3)) @ Matrix.Rotation(ang, 4, 'Z')
    sx = length / 1.6
    lathe(f'hull{k}', M['lpHull'], [(0.0, 0.0), (0.45 * S, 0.06 * S), (0.72 * S, 0.4 * S), (0.8 * S, 0.75 * S)], (0, 0, 0), segs=28, matrix=m, sx=sx, sy=1.0, smooth=True)
    lathe(f'deck{k}', M['trunk'], [(0.74 * S, 0.0), (0.0, 0.0)], (0, 0, 0.74 * S), segs=28, matrix=m, sx=sx, sy=0.95)
    if roofed:
        bm = bmesh.new()
        half = length * 0.32
        for uu in (-half, 0.0, half):
            for vv in (-0.55, 0.55):
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((uu * S, vv * S, 1.5 * S)) @ Matrix.Diagonal((0.1 * S, 0.1 * S, 1.5 * S, 1)))
        posts = finish(f'boatPosts{k}', bm, M['trunk'], smooth_sides=False)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.0, 0.0, 2.3 * S)) @ Matrix.Diagonal(((2 * half + 0.8) * S, 1.7 * S, 0.14 * S, 1)))
        bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
        finish(f'boatRoof{k}', bm, M['lpBoatRoof'], smooth_sides=False)
        posts.matrix_world = m
    else:                                                                # the long-tail engine and its shaft
        q0 = m @ Vector((-length * 0.48 * S, 0.0, 0.9 * S))
        q1 = m @ Vector((-length * 0.48 * S - 2.4 * S, 0.0, 0.2 * S))
        bar(f'shaft{k}', M['lpBlack'], q0, q1, 0.08 * S)
        bar(f'engine{k}', M['lpBlack'], q0 + Vector((0.4 * S * math.cos(ang), 0.4 * S * math.sin(ang), 0.0)), q0, 0.5 * S)


boat(0, -20.0, 4.5, 12.0, True)
boat(1, 21.0, 3.0, 8.0, False)

# ------------------------------------------------------------------ monks and visitors
SC = 1.75 * S / 0.075 * 1.5


def monk(name, x, y, rot, z=None, bowl=True):
    q = P(x, y, L if z is None else z)
    m = Matrix.Translation(q) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(SC, 4)
    lathe(name + 'Robe', M['lpSaffron'], [(0.0, 0.0), (0.0105, 0.0), (0.011, 0.006), (0.0100, 0.03), (0.0102, 0.045), (0.0092, 0.056), (0.0, 0.0585)],
          (0, 0, 0), segs=14, matrix=m, smooth=True)
    cylinder(name + 'Head', M['skin'], 0.0072, 0.0125, (0, 0, 0), segs=12, r2=0.0068, matrix=m @ Matrix.Translation((0, 0, 0.0585)))
    lathe(name + 'Pate', M['skin'], [(0.0069, 0.0), (0.006, 0.003), (0.0, 0.0045)], (0, 0, 0), segs=12, matrix=m @ Matrix.Translation((0, 0, 0.071)))
    if bowl:
        cylinder(name + 'Bowl', M['lpBlack'], 0.0045, 0.006, (0, 0, 0), segs=12, r2=0.0058, matrix=m @ Matrix.Translation((0.011, 0, 0.032)))


for j in range(6):                                                       # walking up the path to the sim
    monk(f'monk{j}', 0.0 + (0.25 if j % 2 else -0.25), -14.5 - 1.9 * j, math.pi / 2)
monk('monkPorch', -13.6, -2.5, 0.4, z=L + 1.3, bowl=False)
monk('monkChapel', -19.5, 8.0, 3.6, bowl=False)
for k, (x, y, rot, shirt) in enumerate(((-6.0, -11.5, 1.2, 'white'), (6.5, -11.8, 2.2, 'red'), (14.0, -24.0, 0.3, 'blue'),
                                        (-17.0, -11.0, 0.9, 'yellow'), (-18.6, -10.2, 4.0, 'green'), (19.5, -13.5, 2.8, 'denim'),
                                        (21.0, -14.2, 5.6, 'white'), (-24.0, 2.5, 0.2, 'red'))):
    q = P(x, y, L)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=SC, z=q.z)

finish('stucco', STUCCO, M['lpStucco'], smooth_sides=False)
finish('black', BLACK, M['lpBlack'], smooth_sides=False)
finish('red', RED, M['lpRed'], smooth_sides=False)
finish('roofs', ROOF, M['lpRoof'], smooth_sides=False)
finish('ridges', RIDGE, M['lpRidge'], smooth_sides=False)
finish('gold', GOLD, M['gold'], smooth_sides=False)
finish('carved', CARVED, M['lpCarved'], smooth_sides=False)
finish('treeOfLife', TREE, M['lpTree'], smooth_sides=False)
finish('chapelWalls', CHAPEL, M['lpChapel'], smooth_sides=False)
finish('lawns', LAWN, M['lpLawn'], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.3 * S)

R = Matrix.Rotation(math.radians(THETA), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('luang-prabang')
