# Warsaw's Old Town in the high-quality look (hq.py), laid out in metres (drawn nearer together): the
# Market Square framed by its tall narrow burghers' houses, rebuilt after the war in ochre, red, green,
# blue and pink, with their stone portals, rows of windows in white frames, painted bands, baroque
# gables and attic parapets over steep red roofs, café umbrellas on the cobbles; Castle Square below
# it and the Royal Castle on its east side, brick-red with white trim under its green-grey roofs, and
# the Sigismund Tower in the middle of its front with the clock and the copper helm; on the west the
# red-brick Barbican with its turrets and the walls running round the old town; people, trees.
# Run: blender -b --factory-startup -P warsaw.py -- warsaw-1024.png 1024 warsaw.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1953)
M['waCobble'] = masonry('waCobble', '#a89c8a', '#7f7464', scale=140.0, vary='#9c907e')
bpy.data.objects['turf'].data.materials[0] = M['waCobble']
M['waLawn'] = material('waLawn', '#6f9e4a', 0.9, vary='#5f8f3e', vary_scale=12, bump=0.3, bump_scale=200)
M['waTrim'] = material('waTrim', '#f2ebdc', 0.8, vary='#e7dfcf', vary_scale=20, bump=0.1, bump_scale=200)
M['waStone'] = material('waStone', '#cfc5b2', 0.85, vary='#c2b8a4', vary_scale=20, bump=0.15, bump_scale=200)
M['waRoof'] = banded(material('waRoof', '#a8442e', 0.75, vary='#963a27', vary_scale=9, bump=0.2, bump_scale=220), 'Z', 30.0, 0.6)
M['waCastle'] = material('waCastle', '#c4573a', 0.85, vary='#b84e33', vary_scale=14, bump=0.1, bump_scale=200)
M['waCastleRoof'] = banded(material('waCastleRoof', '#55705f', 0.6, vary='#4b6556', vary_scale=9, bump=0.15, bump_scale=220), 'Z', 30.0, 0.5)
M['waCopper'] = material('waCopper', '#5f9a82', 0.45, vary='#538c75', vary_scale=20, metallic=0.3)
M['waBrick'] = masonry('waBrick', '#a8452f', '#d6c7ae', scale=260.0, vary='#9a3d29')
M['waClock'] = material('waClock', '#f3efe4', 0.5)
M['waIron'] = material('waIron', '#2e2c2a', 0.5, metallic=0.5)
FRONTS = [material(f'waFront{k}', c, 0.85, vary=c, vary_scale=14, bump=0.12, bump_scale=160)
          for k, c in enumerate(('#d9a441', '#b5482f', '#7fa36b', '#6f8fb2', '#d9907f', '#ecdcb8', '#e8c35a', '#d97a3a', '#9a4a32', '#c9b38a'))]
UMBRELLAS = [material(f'waUmbrella{k}', c, 0.7) for k, c in enumerate(('#efe6d2', '#a8352a', '#3f6a4a'))]

S = 0.031               # metres to the tile's units
CX0, CY0 = -4.0, 4.0
RC = (PLINTH_R - 0.006) / S
L = 0.6                  # the ground's height


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


land = terrain('cobbles', lambda xs, ys: L * S * (1.0 - smoothstep(1.30, 1.49, math.hypot(xs, ys))), [M['waCobble']], lambda z, nz, x, y: 0, rings=60, segs=192)
BEFORE = set(bpy.data.objects)
TRIM, STONE, ROOF, CASTLE, CROOF, BRICK, IRON = (bmesh.new() for _ in range(7))
FRONTBM = [bmesh.new() for _ in FRONTS]
UMBBM = [bmesh.new() for _ in UMBRELLAS]
DARK = []


class Frame:
    """Local axes: u along a row, v into its block (the fronts at v = 0 face -v), z up."""
    def __init__(self, cx, cy, ang):
        self.cx, self.cy, self.ang = cx, cy, ang
        self.c, self.s = math.cos(ang), math.sin(ang)

    def xy(self, u, v):
        return (self.cx + u * self.c - v * self.s, self.cy + u * self.s + v * self.c)

    def local(self, x, y):
        return ((x - self.cx) * self.c + (y - self.cy) * self.s, -(x - self.cx) * self.s + (y - self.cy) * self.c)

    def __call__(self, u, v, z):
        return P(*self.xy(u, v), z)

    def normal(self, nu, nv):
        return (nu * self.c - nv * self.s, nu * self.s + nv * self.c)


def fbox(bm, F, u0, v0, u1, v1, z0, z1):
    pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    add_prism(bm, [bm.verts.new(F(u, v, z0)) for u, v in pts], [bm.verts.new(F(u, v, z1)) for u, v in pts])


def fextv(bm, F, v0, v1, pts):
    """A (u, z) outline drawn out along v."""
    add_prism(bm, [bm.verts.new(F(u, v0, z)) for u, z in pts], [bm.verts.new(F(u, v1, z)) for u, z in pts])


def fextu(bm, F, u0, u1, pts):
    """A (v, z) outline drawn out along u."""
    add_prism(bm, [bm.verts.new(F(u0, v, z)) for v, z in pts], [bm.verts.new(F(u1, v, z)) for v, z in pts])


def dark(F, u, v, z, w, h, shape='rect', nu=0, nv=-1):
    q = F(u, v, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, F.normal(nu, nv), shape))


HOUSES = []


def tenement(F, u0, u1, depth):
    """A burgher's house: its front at v = 0, floors of windows in white frames over a stone portal,
    painted bands, crowned by a baroque gable or an attic parapet over a steep red roof; plain windows
    at the back."""
    w = u1 - u0
    floors = rng.choice((3, 4, 4, 4, 5))
    top = L + 4.2 + 3.2 * floors
    bm = FRONTBM[rng.randrange(len(FRONTBM))]
    fbox(bm, F, u0, 0.0, u1, depth, L - 0.5, top)
    if rng.random() < 0.4:                                               # a rusticated ground floor in stone
        fbox(STONE, F, u0 + 0.01, -0.08, u1 - 0.01, 0.2, L - 0.5, L + 4.2)
    fbox(TRIM, F, u0 + 0.02, -0.16, u1 - 0.02, 0.3, top - 0.45, top)    # the cornice
    n = max(2, int(w / 1.55))
    for j in range(floors):
        z = L + 4.2 + 3.2 * j + 0.7
        fbox(TRIM, F, u0 + 0.02, -0.07, u1 - 0.02, 0.2, z - 0.82, z - 0.68)   # a painted band
        for i in range(n):
            uu = u0 + w * (i + 0.5) / n
            dark(F, uu, 0.0, z, 0.8, 1.6)
            fbox(TRIM, F, uu - 0.52, -0.06, uu + 0.52, 0.1, z - 0.16, z)
            fbox(TRIM, F, uu - 0.52, -0.06, uu + 0.52, 0.1, z + 1.6, z + 1.85)
            dark(F, uu, depth, z, 0.8, 1.5, nv=1)
    um = u0 + w / 2
    dark(F, um, 0.0, L, 1.4, 2.8, 'round')                             # the portal in its stone frame
    fextv(STONE, F, -0.12, 0.15, [(um - 1.05, L), (um + 1.05, L), (um + 1.05, L + 3.4), (um - 1.05, L + 3.4)])
    if w > 5.5:
        for s in (-1, 1):
            dark(F, um + s * (w / 2 - 1.2), 0.0, L + 0.5, 1.3, 2.4)
    dark(F, um, depth, L, 1.2, 2.4, nv=1)
    rise = rng.uniform(5.5, 7.5)
    if rng.random() < 0.5:                                               # a baroque gable on the front, the ridge running back
        steps = [(u0, top), (u0 + 0.6, top), (u0 + 0.9, top + rise * 0.35), (u0 + w * 0.3, top + rise * 0.5), (u0 + w * 0.32, top + rise * 0.78),
                 (u0 + w * 0.42, top + rise * 0.86), (um, top + rise + 0.3)]
        outline = steps + [(u1 - (uu - u0), zz) for uu, zz in reversed(steps[:-1])]
        fextv(bm, F, -0.02, 0.4, outline)
        fextv(TRIM, F, -0.1, 0.42, [(um - 0.5, top + rise + 0.25), (um + 0.5, top + rise + 0.25), (um + 0.3, top + rise + 0.6), (um - 0.3, top + rise + 0.6)])
        dark(F, um, -0.02, top + rise * 0.35, 0.8, 1.4, 'round')
        ridge = [(u0 - 0.15, top), (u1 + 0.15, top), (um, top + rise * 0.95)]
        add_prism(ROOF, [ROOF.verts.new(F(uu, 0.35, zz)) for uu, zz in ridge], [ROOF.verts.new(F(uu, depth + 0.4, zz)) for uu, zz in ridge])
    else:                                                                # an attic parapet hiding a roof along the front
        par = 1.6
        outline = [(u0, top), (u1, top), (u1, top + par), (u1 - 0.5, top + par), (u1 - 0.5, top + par + 0.5), (u0 + w * 0.65, top + par + 0.5),
                   (um, top + par + 1.2), (u0 + w * 0.35, top + par + 0.5), (u0 + 0.5, top + par + 0.5), (u0 + 0.5, top + par), (u0, top + par)]
        fextv(bm, F, -0.02, 0.4, outline)
        fextv(TRIM, F, -0.1, 0.42, [(u0, top + par - 0.2), (u1, top + par - 0.2), (u1, top + par), (u0, top + par)])
        fextu(ROOF, F, u0 - 0.02, u1 + 0.02, [(0.3, top), (depth + 0.4, top), ((depth + 0.7) / 2, top + rise * 0.85)])
    HOUSES.append((F, u0, u1, depth))


def row(F, ua, ub, depth, gaps=()):
    u = ua
    while u < ub - 3.0:
        w = min(rng.uniform(5.0, 7.5), ub - u)
        if not any(a < u + w / 2 < b for a, b in gaps):
            x, y = F.xy(u + w / 2, depth)
            if rad(x, y) < RC - 6.0:
                tenement(F, u, u + w, depth + rng.uniform(-0.5, 0.5))
        u += w


SQ = (-14.0, -2.0, 14.0, 22.0)                                           # the Market Square
row(Frame(0.0, SQ[3], 0.0), -24.0, 24.0, 10.0, gaps=((-8.0, -4.0),))     # the north side, fronts facing south
row(Frame(SQ[2], 10.0, -math.pi / 2), -12.0, 12.2, 10.0, gaps=((-1.5, 1.5),))   # the east side, facing west
row(Frame(SQ[0], 10.0, math.pi / 2), -12.2, 12.0, 10.0, gaps=((-1.5, 1.5),))    # the west side, facing east


# ------------------------------------------------------------------ café gardens round the square, people
def umbrella(x, y, k):
    q = P(x, y, L + 2.3)
    bmesh.ops.create_cone(UMBBM[k], cap_ends=True, segments=4, radius1=1.9 * S, radius2=0.05 * S, depth=0.7 * S,
                          matrix=Matrix.Translation(q) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    fbox(IRON, Frame(x, y, 0.0), -0.05, -0.05, 0.05, 0.05, L, L + 2.1)


for k in range(6):
    umbrella(-10.0 + 4.0 * k, 19.3, k % 3)
for k in range(5):
    umbrella(11.3, 1.0 + 3.8 * k, (k + 1) % 3)
    umbrella(-11.3, 1.0 + 3.8 * k, (k + 2) % 3)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-8.5, 8.5), rng.uniform(1.0, 16.0)) for _ in range(14)]
SPOTS += [(rng.uniform(-10.0, 15.0), rng.uniform(-20.0, -5.0)) for _ in range(12)]
for k, (x, y) in enumerate(SPOTS):
    q = P(x, y, L)
    person(f'walker{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

# ------------------------------------------------------------------ the Royal Castle on Castle Square
CF = Frame(18.0, -12.0, -math.pi / 2)                                   # its front at x = 18, facing west
HU, DEP, TOP = 10.0, 9.0, L + 15.6
TU = 0.0
fbox(CASTLE, CF, -HU + 4.5, 0.0, HU - 4.5, DEP, L - 0.5, TOP)
for s in (-1, 1):                                                        # the corner pavilions, a little forward and taller
    fbox(CASTLE, CF, min(s * HU, s * (HU - 4.5)), -1.2, max(s * HU, s * (HU - 4.5)), DEP + 0.6, L - 0.5, TOP + 1.5)
fbox(STONE, CF, -HU - 0.1, -1.35, HU + 0.1, DEP + 0.7, L - 0.5, L + 1.2)
for j, z in enumerate((L + 1.6, L + 6.2, L + 10.8)):
    hh = 2.4 if j < 2 else 2.0
    fbox(TRIM, CF, -HU - 0.05, -1.3, HU + 0.05, DEP + 0.65, z + 4.3, z + 4.6)
    for i in range(11):
        uu = -HU + 1.0 + (2 * HU - 2.0) * i / 10
        if abs(uu - TU) < 3.0:
            continue
        v0 = -1.2 if abs(uu) > HU - 4.5 else 0.0
        dark(CF, uu, v0, z + 0.4, 1.1, hh)
        fbox(TRIM, CF, uu - 0.75, v0 - 0.08, uu + 0.75, v0 + 0.1, z + 0.25, z + 0.4)
        fbox(TRIM, CF, uu - 0.75, v0 - 0.08, uu + 0.75, v0 + 0.1, z + hh + 0.4, z + hh + 0.75)
    for i in range(4):                                                   # the south end
        vv = 0.8 + (DEP - 1.6) * (i + 0.5) / 4
        dark(CF, HU, vv, z + 0.4, 1.1, hh, nu=1, nv=0)
for s in (-1, 1):                                                        # quoins
    for v in (-1.2, DEP + 0.6):
        fbox(TRIM, CF, s * HU - 0.4, v - 0.4, s * HU + 0.4, v + 0.4, L + 1.2, TOP + 1.5)
fbox(TRIM, CF, -HU - 0.1, -1.35, HU + 0.1, DEP + 0.7, TOP - 0.6, TOP)
add_prism(CROOF, [CROOF.verts.new(CF(-HU + 4.3, v, z)) for v, z in ((-0.4, TOP), (DEP + 0.4, TOP), (DEP / 2, TOP + 5.5))],
          [CROOF.verts.new(CF(HU - 4.3, v, z)) for v, z in ((-0.4, TOP), (DEP + 0.4, TOP), (DEP / 2, TOP + 5.5))])
for s in (-1, 1):                                                        # the pavilions' hipped roofs
    uc = s * (HU - 2.25)
    pyr = [CROOF.verts.new(p) for p in (CF(uc - 2.65, -1.6, TOP + 1.5), CF(uc + 2.65, -1.6, TOP + 1.5), CF(uc + 2.65, DEP + 1.0, TOP + 1.5), CF(uc - 2.65, DEP + 1.0, TOP + 1.5))]
    ridge = [CROOF.verts.new(CF(uc, 1.8, TOP + 7.5)), CROOF.verts.new(CF(uc, DEP - 2.4, TOP + 7.5))]
    for f in ((pyr[0], pyr[1], ridge[0]), (pyr[1], pyr[2], ridge[1], ridge[0]), (pyr[2], pyr[3], ridge[1]), (pyr[3], pyr[0], ridge[0], ridge[1])):
        CROOF.faces.new(f)
    CROOF.faces.new(list(reversed(pyr)))
# the Sigismund Tower in the middle of the front
fbox(CASTLE, CF, TU - 3.6, -4.2, TU + 3.6, 3.0, L - 0.5, L + 30.0)
for z in (L + 6.0, L + 11.5, L + 17.0, L + 22.5):
    fbox(TRIM, CF, TU - 3.7, -4.3, TU + 3.7, 3.1, z, z + 0.3)
for uq in (TU - 3.6, TU + 3.6):
    fbox(TRIM, CF, uq - 0.35, -4.55, uq + 0.35, -3.85, L + 1.2, L + 30.0)
fbox(STONE, CF, TU - 3.75, -4.35, TU + 3.75, 3.15, L - 0.5, L + 1.2)
dark(CF, TU, -4.35, L, 2.4, 4.2, 'round')
for z in (L + 7.3, L + 12.8, L + 18.3):
    dark(CF, TU, -4.2, z, 1.2, 2.6, 'round')
fbox(TRIM, CF, TU - 3.75, -4.35, TU + 3.75, 3.15, L + 29.6, L + 30.4)
for nu, nv, (u, v) in ((0, -1, (TU, -4.2)), (1, 0, (TU + 3.6, -0.6)), (-1, 0, (TU - 3.6, -0.6))):   # the clock faces
    nx, ny = CF.normal(nu, nv)
    q0 = CF(u, v, L + 25.8) - Vector((nx, ny, 0)) * 0.05 * S
    m = Matrix.Translation(q0) @ Matrix.Rotation(math.atan2(ny, nx), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(f'clock{nu}{nv}', M['waClock'], 2.2 * S, 0.2 * S, (0, 0, 0), segs=32, matrix=m)
    cylinder(f'clockRim{nu}{nv}', M['gold'], 2.5 * S, 0.12 * S, (0, 0, 0), segs=32, matrix=m)
    c = q0 + Vector((nx, ny, 0)) * 0.24 * S
    for a, ln in ((1.2, 1.5), (2.6, 1.05)):
        q1 = c + Vector((-ny * math.cos(a) * ln * S, nx * math.cos(a) * ln * S, math.sin(a) * ln * S))
        bar(f'hand{nu}{nv}{a}', M['shadow'], c, q1, 0.2 * S)
hx, hy = CF.xy(TU, -0.6)
lathe('helm', M['waCopper'], [(4.3 * S, 0.0), (4.3 * S, 0.8 * S), (3.4 * S, 2.0 * S), (2.2 * S, 3.6 * S), (2.5 * S, 4.6 * S), (2.0 * S, 6.0 * S), (1.0 * S, 6.8 * S),
                              (1.1 * S, 8.6 * S), (0.75 * S, 9.4 * S), (1.1 * S, 10.4 * S), (0.8 * S, 11.8 * S), (0.3 * S, 13.0 * S), (0.18 * S, 16.0 * S), (0.0, 17.5 * S)],
      P(hx, hy, L + 30.4), segs=8)
lathe('helmOrb', M['gold'], [(0.0, 0.0), (0.5 * S, 0.5 * S), (0.0, 1.0 * S)], P(hx, hy, L + 47.6), segs=12, smooth=True)
bar('helmCross', M['gold'], P(hx, hy, L + 48.4), P(hx, hy, L + 50.2), 0.18 * S)

# ------------------------------------------------------------------ the Barbican and the walls on the west
BX, BY = -35.0, 12.0
WALL = [(-26.0, 40.0), (-29.5, 28.0), (-29.0, 18.0), (-29.0, 4.0), (-27.0, -8.0), (-19.0, -19.0), (-8.0, -26.0)]
WSEGS = []
for (xa, ya), (xb, yb) in zip(WALL, WALL[1:]):
    n = max(1, int(math.hypot(xb - xa, yb - ya) / 1.6))
    ang = math.atan2(yb - ya, xb - xa)
    for i in range(n):
        x0, y0 = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
        x1, y1 = xa + (xb - xa) * (i + 1) / n, ya + (yb - ya) * (i + 1) / n
        if max(rad(x0, y0), rad(x1, y1)) > RC - 5.0 or (abs(y0 - BY) < 3.0 and x0 < -27.0):
            continue
        WSEGS.append(((x0 + x1) / 2, (y0 + y1) / 2))
        F = Frame(x0, y0, ang)
        ln = math.hypot(x1 - x0, y1 - y0)
        fbox(BRICK, F, -0.01, -0.8, ln + 0.01, 0.8, L - 0.5, L + 6.0)
        if i % 2 == 0:
            fbox(BRICK, F, 0.15, -0.8, ln * 0.55, 0.8, L + 6.0, L + 6.9)
for xt, yt in WALL[1:-1]:                                                # towers on the wall's corners
    if rad(xt, yt) < RC - 6.0:
        fbox(BRICK, Frame(xt, yt, 0.0), -2.0, -2.0, 2.0, 2.0, L - 0.5, L + 8.5)
        q = P(xt, yt, L + 8.5)
        pyramid(f'towerRoof{xt}{yt}', M['waRoof'], q.x, q.y, q.z, 4.6 * S, 3.4 * S)
lathe('barbican', M['waBrick'], [(0.0, 0.0), (7.2 * S, 0.0), (7.2 * S, 7.5 * S), (0.0, 7.5 * S)], P(BX, BY, L - 0.5), segs=48)
for a in (math.pi - 0.95, math.pi - 0.32, math.pi + 0.32, math.pi + 0.95, -math.pi / 2):   # its turrets, round the outer side
    tx, ty = BX + 6.8 * math.cos(a), BY + 6.8 * math.sin(a)
    lathe(f'turret{a:.2f}', M['waBrick'], [(0.0, 0.0), (1.4 * S, 0.0), (1.4 * S, 9.5 * S), (0.0, 9.5 * S)], P(tx, ty, L - 0.5), segs=16)
    lathe(f'turretRoof{a:.2f}', M['waRoof'], [(1.75 * S, 0.0), (0.0, 3.4 * S)], P(tx, ty, L + 9.0), segs=16)
for k in range(0, 28, 2):
    a = 2 * math.pi * k / 28
    fbox(BRICK, Frame(BX + 6.95 * math.cos(a), BY + 6.95 * math.sin(a), a + math.pi / 2), -0.55, -0.25, 0.55, 0.25, L + 7.0, L + 8.0)
for a in (-3 * math.pi / 4, -math.pi / 4 + 0.15):                        # its gates and loopholes
    q = P(BX + 7.18 * math.cos(a), BY + 7.18 * math.sin(a), L)
    DARK.append((q.x, q.y, q.z, 2.4 * S, 3.6 * S, (math.cos(a), math.sin(a)), 'round'))
for k in range(9):
    a = math.pi * (0.55 + 0.9 * k / 8)
    q = P(BX + 7.18 * math.cos(a), BY + 7.18 * math.sin(a), L + 4.0)
    DARK.append((q.x, q.y, q.z, 0.4 * S, 1.2 * S, (math.cos(a), math.sin(a)), 'rect'))


# ------------------------------------------------------------------ the dry moat's lawns, trees
def near_wall(x, y, d):
    return any(math.hypot(x - a, y - b) < d for a, b in WSEGS)


for k, pts in enumerate(([(-41, 34), (-31.5, 34), (-31, 21), (-41, 21)], [(-41, 3), (-31, 3), (-29.5, -8), (-38, -8)],
                         [(-29.5, -13), (-22, -22.5), (-11, -29.5), (-15, -38), (-30, -30), (-38, -16)])):
    pts = clip_to_plinth([(P(x, y, 0).x, P(x, y, 0).y) for x, y in pts], margin=0.2)
    if len(pts) > 2:
        slab(f'lawn{k}', M['waLawn'], pts, G + L * S - 0.002, G + L * S + 0.05 * S, margin=0)
LEAF, DARKLEAF, TRUNKS, TREES = [], [], bmesh.new(), []
for _ in range(4000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if not rad(x, y) < RC - 4.0 or (15.0 < x < 31.0 and -25.0 < y < 1.0) or (-16.0 < x < 18.0 and -24.0 < y < 24.0):
        continue
    front = x + y < -22.0                                                # the side towards the camera: fewer, so the walls show
    if any(math.hypot(x - a, y - b) < (9.0 if front else 4.6) for a, b in TREES) or math.hypot(x - BX, y - BY) < 10.0 or near_wall(x, y, 6.0 if front else 3.0):
        continue
    if any(u0 - 2.0 < F.local(x, y)[0] < u1 + 2.0 and -2.0 < F.local(x, y)[1] < d + 2.0 for F, u0, u1, d in HOUSES):
        continue
    TREES.append((x, y))
    h = rng.uniform(6.0, 9.0)
    q0, q1 = P(x, y, L - 0.2), P(x, y, L + h * 0.55)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=7, radius1=0.3 * S, radius2=0.22 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    for j in range(5):
        c = P(x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1.5, 1.5), L + h * rng.uniform(0.7, 1.0))
        (LEAF if j % 2 else DARKLEAF).append((c.to_tuple(), rng.uniform(1.4, 2.0) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
blob_cloud('leavesDark', M['leafDark'], DARKLEAF, subdivisions=2)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)

for k, bm in enumerate(FRONTBM):
    finish(f'fronts{k}', bm, FRONTS[k], smooth_sides=False)
for k, bm in enumerate(UMBBM):
    finish(f'umbrellas{k}', bm, UMBRELLAS[k], smooth_sides=False)
finish('trim', TRIM, M['waTrim'], smooth_sides=False)
finish('stone', STONE, M['waStone'], smooth_sides=False)
finish('roofs', ROOF, M['waRoof'], smooth_sides=False)
finish('castle', CASTLE, M['waCastle'], smooth_sides=False)
finish('castleRoofs', CROOF, M['waCastleRoof'], smooth_sides=False)
finish('brick', BRICK, M['waBrick'], smooth_sides=False)
finish('iron', IRON, M['waIron'], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.3 * S)

R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('warsaw')
