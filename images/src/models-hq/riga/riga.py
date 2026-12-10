# Riga's Town Hall Square in the high-quality look (hq.py), laid out in metres (drawn nearer together):
# the House of the Blackheads on the north side, red brick framed in white stone, its tall stepped
# gable climbing in tiers to a gilded spire, gold finials on every step and the astronomical clock in
# its blue and gold face; the narrower pink Schwab House beside it under its curved baroque gable;
# Saint Peter's Church behind, its brick tower and nave, and the green copper spire rising in two open
# lanterns and two bells to the needle, the gold ball and the weathercock (the tower a good deal shorter
# than its 123 m); pastel merchants' houses round the cobbles, café umbrellas, people. The statues on the
# Blackheads' front and the Roland statue in the square are sculpture and are left out.
# Run: blender -b --factory-startup -P riga.py -- riga-1024.png 1024 riga.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1201)
M['rgCobble'] = masonry('rgCobble', '#9e9384', '#776d60', scale=150.0, vary='#93897a')
bpy.data.objects['turf'].data.materials[0] = M['rgCobble']
M['rgBrick'] = masonry('rgBrick', '#a8432c', '#d2c2a8', scale=300.0, vary='#9b3c27')
M['rgTrim'] = material('rgTrim', '#f1ece0', 0.75, vary='#e6e0d2', vary_scale=20, bump=0.1, bump_scale=200)
M['rgStone'] = material('rgStone', '#cfc6b4', 0.85, vary='#c2b9a6', vary_scale=20, bump=0.15, bump_scale=200)
M['rgRoof'] = banded(material('rgRoof', '#9f4530', 0.75, vary='#8f3c29', vary_scale=9, bump=0.2, bump_scale=220), 'Z', 30.0, 0.6)
M['rgNaveRoof'] = banded(material('rgNaveRoof', '#7e3a2b', 0.75, vary='#703326', vary_scale=9, bump=0.2, bump_scale=220), 'Z', 30.0, 0.6)
M['rgCopper'] = banded(material('rgCopper', '#5e9c84', 0.45, vary='#518d76', vary_scale=14, metallic=0.3), 'Z', 40.0, 0.3)
M['rgClock'] = material('rgClock', '#22407a', 0.4)
M['rgSchwab'] = material('rgSchwab', '#e7c2b3', 0.85, vary='#dfb8a8', vary_scale=14, bump=0.1, bump_scale=160)
M['rgIron'] = material('rgIron', '#2e2c2a', 0.5, metallic=0.5)
M['rgLinden'] = material('rgLinden', '#5c8f3e', 0.8, vary='#4c7f34', vary_scale=14, bump=0.4, bump_scale=90)
FRONTS = [material(f'rgFront{k}', c, 0.85, vary=c, vary_scale=14, bump=0.12, bump_scale=160)
          for k, c in enumerate(('#e3c46a', '#9fc0d6', '#b9d3a8', '#e7b7a4', '#f0e3c2', '#d98f62', '#c9d8e6', '#e9d38a'))]
UMBRELLAS = [material(f'rgUmbrella{k}', c, 0.7) for k, c in enumerate(('#efe6d2', '#7a2f2a', '#2f5a45'))]

S = 0.033               # metres to the tile's units
CX0, CY0 = 1.0, 9.0
RC = (PLINTH_R - 0.006) / S
L = 0.5


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


land = terrain('cobbles', lambda xs, ys: L * S * (1.0 - smoothstep(1.30, 1.49, math.hypot(xs, ys))), [M['rgCobble']], lambda z, nz, x, y: 0, rings=60, segs=192)
BEFORE = set(bpy.data.objects)
BRICK, TRIM, STONE, ROOF, NAVE, GOLD, IRON, SCHWAB = (bmesh.new() for _ in range(8))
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
    add_prism(bm, [bm.verts.new(F(u, v0, z)) for u, z in pts], [bm.verts.new(F(u, v1, z)) for u, z in pts])


def fextu(bm, F, u0, u1, pts):
    add_prism(bm, [bm.verts.new(F(u0, v, z)) for v, z in pts], [bm.verts.new(F(u1, v, z)) for v, z in pts])


def dark(F, u, v, z, w, h, shape='rect', nu=0, nv=-1):
    q = F(u, v, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, F.normal(nu, nv), shape))


def framed(F, u, z, w, h, shape='rect', v=0.0):
    """A window or door in a white stone frame on a front at v."""
    for u0, u1, z0, z1 in ((u - w / 2 - 0.24, u - w / 2, z - 0.25, z + h + 0.3), (u + w / 2, u + w / 2 + 0.24, z - 0.25, z + h + 0.3),
                           (u - w / 2 - 0.3, u + w / 2 + 0.3, z - 0.3, z - 0.05), (u - w / 2 - 0.3, u + w / 2 + 0.3, z + h + 0.05, z + h + 0.4)):
        fbox(TRIM, F, u0, v - 0.1, u1, v + 0.1, z0, z1)
    dark(F, u, v, z, w, h, shape)


HOUSES = []


def house(F, u0, u1, depth, floors=None, bm=None):
    """A merchant's house: its front at v = 0, rows of windows in white frames, a door, and a gable to
    the street or a roof along it."""
    w = u1 - u0
    floors = floors or rng.choice((3, 4, 4))
    top = L + 3.8 + 3.1 * (floors - 1) + 2.6
    bm = bm or FRONTBM[rng.randrange(len(FRONTBM))]
    fbox(bm, F, u0, 0.0, u1, depth, L - 0.5, top)
    fbox(TRIM, F, u0 + 0.02, -0.14, u1 - 0.02, 0.3, top - 0.4, top)
    n = max(2, int(w / 1.7))
    for j in range(floors):
        z = L + 0.9 + 3.1 * j if j else L + 0.9
        for i in range(n):
            uu = u0 + w * (i + 0.5) / n
            if j == 0 and i == n // 2:
                fbox(STONE, F, uu - 0.9, -0.12, uu + 0.9, 0.1, L, L + 3.1)
                dark(F, uu, -0.12, L, 1.3, 2.6, 'round')
                continue
            fbox(TRIM, F, uu - 0.55, -0.06, uu + 0.55, 0.1, z - 0.15, z)
            dark(F, uu, 0.0, z, 0.85, 1.6 if j else 1.9)
            dark(F, uu, depth, z, 0.8, 1.5, nv=1)
    rise = rng.uniform(5.0, 7.0)
    um = (u0 + u1) / 2
    if rng.random() < 0.55:                                              # a gable to the street, its ridge running back
        steps = [(u0, top), (u0 + 0.5, top), (u0 + 0.8, top + rise * 0.4), (u0 + w * 0.3, top + rise * 0.55), (u0 + w * 0.32, top + rise * 0.8),
                 (u0 + w * 0.42, top + rise * 0.88), (um, top + rise + 0.3)]
        if rng.random() < 0.5:
            steps = [(u0, top), (um, top + rise)]
        outline = steps + [(u1 - (uu - u0), zz) for uu, zz in reversed(steps[:-1])]
        fextv(bm, F, -0.02, 0.4, outline)
        dark(F, um, -0.02, top + rise * 0.3, 0.8, 1.3, 'round')
        tri = [(u0 - 0.15, top), (u1 + 0.15, top), (um, top + rise * 0.95)]
        add_prism(ROOF, [ROOF.verts.new(F(uu, 0.35, zz)) for uu, zz in tri], [ROOF.verts.new(F(uu, depth + 0.4, zz)) for uu, zz in tri])
    else:                                                                # a roof along the street, with dormers
        fextu(ROOF, F, u0 - 0.02, u1 + 0.02, [(-0.4, top), (depth + 0.4, top), (depth / 2, top + rise * 0.8)])
        for i in range(max(1, int(w / 3.5))):
            uu = u0 + w * (i + 0.5) / max(1, int(w / 3.5))
            fbox(bm, F, uu - 0.7, 0.4, uu + 0.7, 2.0, top - 0.2, top + 1.9)
            fextu(ROOF, F, uu - 0.85, uu + 0.85, [(0.3, top + 1.8), (2.2, top + 1.8), (1.25, top + 2.6)])
            dark(F, uu, 0.4, top + 0.3, 0.8, 1.2)
    HOUSES.append((F, u0, u1, depth))


def row(F, ua, ub, depth, wmin=5.0, wmax=7.5):
    u = ua
    while u < ub - 3.0:
        w = min(rng.uniform(wmin, wmax), ub - u)
        x, y = F.xy(u + w / 2, depth)
        if rad(x, y) < RC - 6.0:
            house(F, u, u + w, depth + rng.uniform(-0.5, 0.5))
        u += w


# ------------------------------------------------------------------ the House of the Blackheads
YB = 8.0
F0 = Frame(0.0, YB, 0.0)                                                 # u = x, v back from the square's north side
UC, BW, TOPB = -1.5, 13.0, L + 14.0
fbox(BRICK, F0, UC - BW / 2, 0.0, UC + BW / 2, 16.0, L - 0.5, TOPB)
for z in (L + 4.9, L + 9.4, TOPB - 0.5):                                 # cornices
    fbox(TRIM, F0, UC - BW / 2 - 0.15, -0.3, UC + BW / 2 + 0.15, 0.4, z, z + 0.5)
for du in (-6.3, 6.3):                                                   # white quoins
    fbox(TRIM, F0, UC + du - 0.2, -0.16, UC + du + 0.2, 0.2, L, TOPB)
for z, h in ((L + 1.0, 3.0), (L + 5.8, 2.8), (L + 10.2, 2.6)):
    for du in (-5.0, -2.5, 0.0, 2.5, 5.0):
        if z < L + 2 and du == 0.0:
            continue
        framed(F0, UC + du, z, 1.3, h, v=-0.16)
fbox(STONE, F0, UC - 1.7, -0.55, UC + 1.7, 0.1, L, L + 4.6)              # the portal and its steps
fbox(TRIM, F0, UC - 1.9, -0.65, UC + 1.9, 0.1, L + 4.6, L + 5.0)
dark(F0, UC, -0.55, L + 0.3, 2.0, 3.6, 'round')
for k in range(2):
    fbox(STONE, F0, UC - 2.0 + 0.2 * k, -1.6 + 0.5 * k, UC + 2.0 - 0.2 * k, -0.5, L - 0.2, L + 0.15 + 0.15 * k)
TIERS = [(13.0, TOPB, TOPB + 3.5), (10.0, TOPB + 3.5, TOPB + 6.5), (7.0, TOPB + 6.5, TOPB + 9.5), (4.2, TOPB + 9.5, TOPB + 12.0), (2.0, TOPB + 12.0, TOPB + 14.0)]
outline = []
for w, z0, z1 in TIERS:
    outline += [(UC - w / 2, z0), (UC - w / 2, z1)]
for w, z0, z1 in reversed(TIERS):
    outline += [(UC + w / 2, z1), (UC + w / 2, z0)]
fextv(BRICK, F0, -0.05, 0.6, outline)
fextv(ROOF, F0, 0.6, 15.0, [(UC - 6.6, TOPB), (UC + 6.6, TOPB), (UC, TOPB + 13.0)])
for k, (w, z0, z1) in enumerate(TIERS):
    fbox(TRIM, F0, UC - w / 2 - 0.15, -0.3, UC + w / 2 + 0.15, 0.65, z1 - 0.35, z1)          # the band on each step
    fbox(TRIM, F0, UC - w / 2 + 0.25, -0.2, UC + w / 2 - 0.25, 0.0, z0 + 0.05, z0 + 0.3)
    for s in (-1, 1):                                                     # gilded finials on the steps' corners
        u = UC + s * (w / 2 - 0.1)
        fbox(TRIM, F0, u - 0.3, -0.2, u + 0.3, 0.4, z1, z1 + 0.5)
        q = F0(u, 0.1, z1 + 0.5)
        bmesh.ops.create_cone(GOLD, cap_ends=True, segments=6, radius1=0.3 * S, radius2=0.02 * S, depth=1.6 * S, matrix=Matrix.Translation((q.x, q.y, q.z + 0.8 * S)))
        q = F0(u, 0.1, z1 + 2.15)
        bmesh.ops.create_icosphere(GOLD, subdivisions=1, radius=0.22 * S, matrix=Matrix.Translation(q))
    for i in range(max(1, int(w / 2.6))):                                # gilded ornaments along the bands
        n = max(1, int(w / 2.6))
        u = UC - w / 2 + w * (i + 0.5) / n
        fbox(GOLD, F0, u - 0.18, -0.36, u + 0.18, -0.25, z1 - 0.3, z1 - 0.05)
for du in (-3.3, 0.0, 3.3):
    framed(F0, UC + du, TOPB + 0.7, 1.0, 1.9, 'round', v=-0.05)
framed(F0, UC, TOPB + 7.0, 1.1, 1.7, 'round', v=-0.05)
framed(F0, UC, TOPB + 9.9, 0.7, 1.2, 'round', v=-0.05)
CZ = TOPB + 5.0                                                          # the astronomical clock
q0 = F0(UC, -0.1, CZ)
m = Matrix.Translation(q0) @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
cylinder('clockRim', M['gold'], 1.45 * S, 0.22 * S, (0, 0, 0), segs=40, matrix=m)
cylinder('clockFace', M['rgClock'], 1.18 * S, 0.3 * S, (0, 0, 0), segs=40, matrix=m)
for a, ln in ((1.0, 0.9), (2.2, 0.65)):
    c = q0 + Vector((0, -0.32 * S, 0))
    bar(f'hand{a}', M['gold'], c, c + Vector((math.cos(a) * ln * S, 0, math.sin(a) * ln * S)), 0.14 * S)
for k in range(12):
    a = 2 * math.pi * k / 12
    c = q0 + Vector((math.cos(a) * 0.95 * S, -0.31 * S, math.sin(a) * 0.95 * S))
    bmesh.ops.create_cube(GOLD, size=0.16 * S, matrix=Matrix.Translation(c))
q = F0(UC, 0.3, TOPB + 14.0)                                             # the spire on top
lathe('gableSpire', M['gold'], [(0.45 * S, 0.0), (0.45 * S, 0.5 * S), (0.2 * S, 0.7 * S), (0.3 * S, 1.2 * S), (0.05 * S, 3.4 * S), (0.0, 3.6 * S)], q, segs=8)
HOUSES.append((F0, UC - BW / 2, UC + BW / 2, 16.0))

# ------------------------------------------------------------------ the Schwab House
SU0, SU1 = UC + BW / 2, UC + BW / 2 + 6.5
SM = (SU0 + SU1) / 2
fbox(SCHWAB, F0, SU0, 0.0, SU1, 14.0, L - 0.5, TOPB)
for z in (L + 4.9, L + 9.4, TOPB - 0.5):
    fbox(TRIM, F0, SU0, -0.25, SU1 + 0.12, 0.3, z, z + 0.45)
for z, h in ((L + 1.0, 3.0), (L + 5.8, 2.8), (L + 10.2, 2.6)):
    for du in (-2.0, 0.0, 2.0):
        if z < L + 2 and du == 0.0:
            continue
        framed(F0, SM + du, z, 1.1, h, v=-0.05)
fbox(TRIM, F0, SM - 1.2, -0.4, SM + 1.2, 0.1, L, L + 4.0)
dark(F0, SM, -0.4, L + 0.2, 1.5, 3.3, 'round')
SG = [(SU0, TOPB), (SU0 + 0.4, TOPB), (SU0 + 0.4, TOPB + 1.2), (SU0 + 1.2, TOPB + 1.6), (SU0 + 1.7, TOPB + 3.2), (SU0 + 2.0, TOPB + 3.6),
      (SU0 + 2.1, TOPB + 5.6), (SU0 + 2.6, TOPB + 6.2), (SM - 0.5, TOPB + 7.6), (SM, TOPB + 8.4)]
SG = SG + [(SU1 - (u - SU0), z) for u, z in reversed(SG[:-1])]
fextv(SCHWAB, F0, -0.05, 0.5, SG)
fextv(TRIM, F0, -0.15, 0.55, [(SU0 - 0.05, TOPB + 1.1), (SU1 + 0.05, TOPB + 1.1), (SU1 + 0.05, TOPB + 1.35), (SU0 - 0.05, TOPB + 1.35)])
fextv(TRIM, F0, -0.15, 0.55, [(SU0 + 1.9, TOPB + 5.4), (SU1 - 1.9, TOPB + 5.4), (SU1 - 1.9, TOPB + 5.65), (SU0 + 1.9, TOPB + 5.65)])
fextv(ROOF, F0, 0.5, 13.0, [(SU0 - 0.1, TOPB), (SU1 + 0.1, TOPB), (SM, TOPB + 7.8)])
for du in (-1.4, 1.4):
    framed(F0, SM + du, TOPB + 2.0, 0.9, 1.6, v=-0.05)
framed(F0, SM, TOPB + 5.9, 0.8, 1.2, 'round', v=-0.05)
q = F0(SM, 0.2, TOPB + 8.4)
lathe('schwabFinial', M['gold'], [(0.25 * S, 0.0), (0.3 * S, 0.4 * S), (0.05 * S, 1.8 * S), (0.0, 1.9 * S)], q, segs=8)
HOUSES.append((F0, SU0, SU1, 14.0))

# ------------------------------------------------------------------ the merchants' houses round the square
row(Frame(0.0, YB, 0.0), -26.0, UC - BW / 2 - 0.05, 12.0)               # the north side, west of the Blackheads
row(Frame(0.0, YB + 15.0, 0.0), -30.0, -10.5, 11.0)                     # a second row behind
row(Frame(14.0, YB, -math.pi / 2), 0.0, 32.0, 9.0)                      # the east side, facing west

# ------------------------------------------------------------------ Saint Peter's Church
TX, TY, TH = 9.5, 30.5, L + 24.0
FT = Frame(TX, TY, 0.0)
fbox(BRICK, FT, -4.5, -4.5, 4.5, 4.5, L - 0.5, TH)
for su in (-1, 1):                                                       # stepped buttresses on the corners
    for sv in (-1, 1):
        for k, (z1, o) in enumerate(((L + 8.0, 1.3), (L + 15.0, 0.9), (L + 20.5, 0.5))):
            fbox(BRICK, FT, su * 4.5 - (o if su < 0 else 0) - 0.0, sv * 4.5 - (o if sv < 0 else 0), su * 4.5 + (o if su > 0 else 0), sv * 4.5 + (o if sv > 0 else 0), L - 0.5, z1)
for z, h in ((L + 5.0, 4.5), (L + 11.5, 4.5), (L + 17.5, 2.6)):
    for nu, nv, u, v in ((0, -1, 0.0, -4.5), (-1, 0, -4.5, 0.0)):
        for d in (-1.6, 1.6):
            uu, vv = (u + d, v) if nv else (u, v + d)
            dark(FT, uu, vv, z, 1.2, h, 'pointed', nu=nu, nv=nv)
fbox(TRIM, FT, -4.65, -4.65, 4.65, 4.65, TH - 0.5, TH)
for nu, nv, (u, v) in ((0, -1, (0.0, -4.5)), (-1, 0, (-4.5, 0.0))):      # its clocks
    nx, ny = FT.normal(nu, nv)
    q0 = FT(u, v, L + 21.6) - Vector((nx, ny, 0)) * 0.05 * S
    m = Matrix.Translation(q0) @ Matrix.Rotation(math.atan2(ny, nx), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(f'stClock{nu}{nv}', M['rgClock'], 1.3 * S, 0.2 * S, (0, 0, 0), segs=32, matrix=m)
    cylinder(f'stClockRim{nu}{nv}', M['gold'], 1.5 * S, 0.12 * S, (0, 0, 0), segs=32, matrix=m)
    c = q0 + Vector((nx, ny, 0)) * 0.24 * S
    for a, ln in ((1.3, 1.0), (2.5, 0.7)):
        bar(f'stHand{nu}{nv}{a}', M['gold'], c, c + Vector((-ny * math.cos(a) * ln * S, nx * math.cos(a) * ln * S, math.sin(a) * ln * S)), 0.14 * S)
SP = P(TX, TY, TH)
lathe('spireDrum', M['rgCopper'], [(3.9 * S, 0.0), (3.9 * S, 3.0 * S)], SP, segs=8)
lathe('spireGallery', M['rgCopper'], [(4.4 * S, 2.7 * S), (4.4 * S, 3.0 * S), (4.0 * S, 3.0 * S)], SP, segs=8)
lathe('spireBellA', M['rgCopper'], [(4.0 * S, 3.0 * S), (4.15 * S, 3.7 * S), (3.4 * S, 5.4 * S), (2.2 * S, 6.9 * S), (1.75 * S, 7.6 * S)], SP, segs=8, smooth=True)
lathe('spireLanternB', M['rgCopper'], [(1.75 * S, 7.6 * S), (1.75 * S, 10.4 * S)], SP, segs=8)
lathe('spireBellB', M['rgCopper'], [(1.85 * S, 10.4 * S), (1.95 * S, 10.9 * S), (1.35 * S, 12.2 * S), (0.9 * S, 13.0 * S)], SP, segs=8, smooth=True)
lathe('spireLanternC', M['rgCopper'], [(0.9 * S, 13.0 * S), (0.9 * S, 14.8 * S)], SP, segs=8)
lathe('spireNeedle', M['rgCopper'], [(1.0 * S, 14.8 * S), (0.7 * S, 15.4 * S), (0.4 * S, 18.0 * S), (0.08 * S, 26.6 * S), (0.0, 27.0 * S)], SP, segs=8, smooth=True)
for r, z0, h, n in ((3.9, 0.4, 2.0, 8), (1.75, 8.0, 2.0, 8), (0.9, 13.3, 1.1, 8)):
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        d = r * math.cos(math.pi / n) + 0.02
        DARK.append((SP.x + d * math.cos(a) * S, SP.y + d * math.sin(a) * S, SP.z + z0 * S, 2 * r * math.sin(math.pi / n) * 0.55 * S, h * S, (math.cos(a), math.sin(a)), 'round'))
q = P(TX, TY, TH + 27.0)
lathe('spireBall', M['gold'], [(0.0, -0.45 * S), (0.45 * S, 0.0), (0.0, 0.45 * S)], q + Vector((0, 0, 0.3 * S)), segs=16, smooth=True)
bar('spireRod', M['gold'], q, q + Vector((0, 0, 2.6 * S)), 0.12 * S)
COCK = [(-0.9, 0.0), (0.2, -0.1), (0.6, 0.3), (0.65, 0.9), (0.95, 1.0), (0.75, 1.25), (0.5, 1.15), (0.35, 0.6), (-0.3, 0.5), (-0.8, 1.2), (-1.05, 0.6)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(q + Vector((u * S, -0.06 * S, (1.6 + z) * S))) for u, z in COCK], [bm.verts.new(q + Vector((u * S, 0.06 * S, (1.6 + z) * S))) for u, z in COCK])
finish('weathercock', bm, M['gold'], smooth_sides=False)
FN = Frame(TX + 4.5, TY, 0.0)                                            # the nave, east of the tower
NL, NW, NH = 14.0, 10.0, L + 12.0
fbox(BRICK, FN, 0.0, -NW / 2, NL, NW / 2, L - 0.5, NH)
for i in range(4):
    u = NL * (i + 0.5) / 4
    dark(FN, u, -NW / 2, L + 2.2, 1.5, 7.5, 'pointed')
    if i:
        u0 = NL * i / 4
        fbox(BRICK, FN, u0 - 0.45, -NW / 2 - 1.3, u0 + 0.45, -NW / 2, L - 0.5, NH - 2.0)
fextu(NAVE, FN, -0.2, NL + 0.4, [(-NW / 2 - 0.5, NH - 0.3), (NW / 2 + 0.5, NH - 0.3), (0.0, NH + 8.5)])
HOUSES.append((FN, 0.0, NL, NW))

# ------------------------------------------------------------------ the square: café umbrellas, lamps, lindens, people
def umbrella(x, y, k):
    q = P(x, y, L + 2.3)
    bmesh.ops.create_cone(UMBBM[k], cap_ends=True, segments=4, radius1=1.9 * S, radius2=0.05 * S, depth=0.7 * S,
                          matrix=Matrix.Translation(q) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    fbox(IRON, Frame(x, y, 0.0), -0.05, -0.05, 0.05, 0.05, L, L + 2.1)


for k in range(6):
    umbrella(11.0, 4.0 - 4.2 * k, k % 3)
for k in range(3):
    umbrella(-14.5, -4.0 - 6.0 * k, (k + 1) % 3)
for k, (x, y) in enumerate(((-13.0, 3.0), (-13.0, -9.0), (-13.0, -21.0), (8.0, -20.0))):
    fbox(IRON, Frame(x, y, 0.0), -0.1, -0.1, 0.1, 0.1, L, L + 4.0)
    q = P(x, y, L + 4.0)
    lathe(f'lamp{k}', M['rgIron'], [(0.0, 0.0), (0.35 * S, 0.1 * S), (0.4 * S, 0.7 * S), (0.5 * S, 0.8 * S), (0.0, 1.2 * S)], q, segs=6)
LEAF = []
TRUNKS = bmesh.new()
for x, y in ((-18.0, -1.0), (-19.5, 5.0), (-19.0, -8.0), (-18.5, -15.5), (-19.5, -23.0)):
    q0, q1 = P(x, y, L), P(x, y, L + 3.5)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=7, radius1=0.25 * S, radius2=0.2 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    for j in range(6):
        LEAF.append((P(x + rng.uniform(-1.3, 1.3), y + rng.uniform(-1.3, 1.3), L + rng.uniform(4.0, 6.0)).to_tuple(), rng.uniform(1.4, 1.9) * S, 0.85))
blob_cloud('lindens', M['rgLinden'], LEAF, subdivisions=2)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-13.0, 8.0), rng.uniform(-30.0, 5.0)) for _ in range(32)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 6.0:
        continue
    q = P(x, y, L)
    person(f'walker{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

for k, bm in enumerate(FRONTBM):
    finish(f'fronts{k}', bm, FRONTS[k], smooth_sides=False)
for k, bm in enumerate(UMBBM):
    finish(f'umbrellas{k}', bm, UMBRELLAS[k], smooth_sides=False)
for bm, name, mat in ((BRICK, 'brick', 'rgBrick'), (TRIM, 'trim', 'rgTrim'), (STONE, 'stone', 'rgStone'), (ROOF, 'roofs', 'rgRoof'),
                      (GOLD, 'gilding', 'gold'), (IRON, 'iron', 'rgIron'), (SCHWAB, 'schwab', 'rgSchwab'), (NAVE, 'naveRoof', 'rgNaveRoof')):
    finish(name, bm, M[mat], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.3 * S)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('riga')
