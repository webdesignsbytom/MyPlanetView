# St Kilda, Hirta's Village Bay, in the high-quality look (hq.py, parts.py, scenery.py). At the front the
# bay, deep blue at the edge shading to green over the sand, a boulder beach round its head, the jetty
# with a boat tied up and the feather store above it. Along the bay the village street in its gentle
# curve: the 1860s cottages in a row, a few restored under grey roofs, most of them roofless shells with
# their gable ends standing, the older blackhouses low between them under turf; the church and the manse
# at its east end. Behind the street the strip fields run up to the head dyke's long curving wall, and
# over the green hills above, up to the summits of Conachair, Oiseval and Mullach Mòr, hundreds of
# cleits, the islanders' little stone stores under their turf roofs.
# Run: blender -b --factory-startup -P st-kilda.py -- st-kilda-1024.png 1024 st-kilda.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1930)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a building's own frame (centre, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = HPlan(0.0085)                                 # the buildings, drawn large so the street reads
S = PL.S
K = Kit(PL)
SEA = -0.02                                         # the bay, tile units
ARC = (0.0, -1.62)                                 # the bay's and the street's curve: centre and radii
R_SH, R_ST, R_DYKE = 1.12, 1.32, 1.79


def nz(x, y, f=1.0, s=0.37):
    return mnoise.noise(Vector((x * f, y * f, s)))


def shore_d(x, y):
    """How far (x, y) lies inland of the bay's shore; below 0 is the sea."""
    return math.hypot(x - ARC[0], y - ARC[1]) - R_SH - 0.02 * nz(x, y, 3.0)


PEAKS = [(0.3, 0.85, 0.42, 0.42), (1.05, 0.15, 0.3, 0.3), (-0.6, 0.78, 0.34, 0.38), (-1.02, -0.72, 0.3, 0.24)]


def base(x, y):
    d = shore_d(x, y)
    if d < 0.0:
        return SEA
    r = math.hypot(x, y)
    hills = sum(A * math.exp(-((x - px) ** 2 + (y - py) ** 2) / s ** 2) for px, py, A, s in PEAKS)
    hills += 0.05 * sst(-0.5, 0.3, y)
    land = (hills * sst(1.46, 1.1, r) + 0.004 * nz(x, y, 6.0)) * sst(0.0, 0.25, d)
    return SEA + (land - SEA) * sst(0.0, 0.07, d)


class Bay:
    """The bay's water and its boulder beach, the street's track."""
    order = 3

    def __init__(self, land):
        self.i_sea = land.mat(self.sea_material())
        self.i_beach = land.mat(scenery_rock('skBeach', '#a49c8c', scale=0.03))
        self.i_track = land.mat(material('skTrack', '#b8ad94', 0.95, vary='#aa9f86', vary_scale=60.0, bump=0.3, bump_scale=400.0))

    @staticmethod
    def sea_material():
        m = material('skSea', '#2f8aa0', 0.1, bump=0.04, bump_scale=40.0, coat=0.5)
        n, l = m.node_tree.nodes, m.node_tree.links
        coord = n.new('ShaderNodeTexCoord')
        sep = n.new('ShaderNodeSeparateXYZ')
        l.new(coord.outputs['Object'], sep.inputs['Vector'])
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 2.5
        l.new(coord.outputs['Object'], tex.inputs['Vector'])
        mix = n.new('ShaderNodeMath')
        mix.operation = 'MULTIPLY_ADD'
        mix.inputs[1].default_value = 0.12
        l.new(tex.outputs['Fac'], mix.inputs[0])
        l.new(sep.outputs['Y'], mix.inputs[2])
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = -1.5
        mr.inputs['From Max'].default_value = -0.55
        l.new(mix.outputs['Value'], mr.inputs['Value'])
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.1
        ramp.color_ramp.elements[0].color = lin('#1c4f78')
        ramp.color_ramp.elements[1].position = 0.95
        ramp.color_ramp.elements[1].color = lin('#5bb3a6')
        ramp.color_ramp.elements.new(0.6).color = lin('#2a7f99')
        l.new(mr.outputs['Result'], ramp.inputs['Fac'])
        l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
        return m

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if z < SEA + 0.002:
            return self.i_sea
        d = shore_d(x, y)
        if d < 0.0:
            return None                                 # Dun, risen from the sea: its own rock and grass
        if d < 0.05 + 0.015 * nz(x, y, 9.0):
            return self.i_beach
        a = math.degrees(math.atan2(y - ARC[1], x - ARC[0]))
        if abs(math.hypot(x - ARC[0], y - ARC[1]) - R_ST) < 0.014 and 44.0 < a < 133.0:
            return self.i_track
        return None

    def clear(self, x, y, r):
        return shore_d(x, y) > 0.07 + r

    def dress(self):
        pass


land = Land(base=base, grass=('#7b9a4b', '#86a155'))
land.add(Bay(land))
mountain(land, (-0.35, -1.05), radius=0.22, height=0.24, seed=41, snowline=9.0, ribs=5, rock=('#5f5a52', '#6d665c'), scree='#7c766b')
land.build()


def gz(X, Y):
    return land.z(X * S, Y * S) / S


def on_arc(a, rr):
    return ARC[0] + rr * math.cos(a), ARC[1] + rr * math.sin(a)


def footing(X, Y, th, w, d):
    """The highest and lowest ground under a footprint w x d metres turned th at (X, Y)."""
    c, s_ = math.cos(th), math.sin(th)
    zs = [gz(X + u * c - v * s_, Y + u * s_ + v * c) for u in (-w / 2, 0.0, w / 2) for v in (-d / 2, d / 2)]
    return max(zs), min(zs)


# ------------------------------------------------------------------ the street: cottages, blackhouses, church and manse
A0, A1 = math.radians(52.0), math.radians(124.0)
N = 16
SPOTS = []
for k in range(N):
    a = A1 - (A1 - A0) * (k + 0.5) / N
    x, y = on_arc(a, R_ST + 0.04)
    X, Y = x / S, y / S
    th = a - math.pi / 2
    z, zlo = footing(X, Y, th, 10.0, 5.5)
    PL.set(X, Y, th, z)
    roofed = k in (2, 5, 6, 9, 12, 14)
    if roofed:
        K.house(-5.0, -2.75, 5.0, 2.75, 2.6, 'stone', roof='zinc' if k % 2 else 'felt', trim='stoneTrim', front=(0.0, -1.0),
                roof_kind='gable', door='door', glass='glass')
    else:                                              # a roofless shell: four walls, its gable ends standing
        for x0, y0, x1, y1 in ((-5.0, -2.75, 5.0, -2.15), (-5.0, 2.15, 5.0, 2.75), (-5.0, -2.75, -4.4, 2.75), (4.4, -2.75, 5.0, 2.75)):
            K.box('stone', x0, y0, x1, y1, -0.6, 2.4)
        for x0, x1 in ((-5.0, -4.4), (4.4, 5.0)):
            K.prism_x('stone', x0, x1, [(-2.75, 2.4), (2.75, 2.4), (0.0, 4.6)])
        K.opening('dark', -1.5, -2.75, 0.0, 1.0, 1.9, 0.0, -1.0, 'rect', 0.7)
        K.opening('dark', 1.8, -2.75, 0.8, 0.8, 0.9, 0.0, -1.0, 'rect', 0.7)
    K.box('stone', -5.0, -2.75, 5.0, 2.75, zlo - z - 0.6, 0.0)
    for cx_ in (-4.7, 4.7):
        K.chimney(cx_, 0.0, 3.6 if roofed else 3.2, 1.6, w=0.8, role='stone', cap='stoneTrim')
    if k < N - 1:                                      # a blackhouse behind, between this cottage and the next
        a2 = A1 - (A1 - A0) * (k + 1.0) / N
        bx, by = on_arc(a2, R_ST + 0.095)
        BX, BY = bx / S, by / S
        bz = gz(BX, BY)
        PL.set(BX, BY, a2 - math.pi / 2, bz)
        K.turned_box('stone', 0.0, 0.0, 6.0, 3.8, -0.6, 1.5, 0.0)
        if k % 3 != 1:
            for u in (-1.5, 1.5):
                K.blob('turf', u, 0.0, 1.5, 2.2, 0.45)
    SPOTS.append((X, Y, a))
PL.set()
# the church and the manse at the east end, the feather store and the jetty by the shore
for (a, rr, w, d, h, wall, roof) in ((math.radians(47.5), R_ST + 0.05, 14.0, 7.0, 3.6, 'harl', 'felt'), (math.radians(43.5), R_ST + 0.15, 10.0, 7.0, 5.2, 'harl', 'zinc')):
    x, y = on_arc(a, rr)
    X, Y = x / S, y / S
    th = a - math.pi / 2
    z, zlo = footing(X, Y, th, w, d)
    PL.set(X, Y, th, z)
    K.house(-w / 2, -d / 2, w / 2, d / 2, h, wall, roof=roof, trim='stoneTrim', front=(0.0, -1.0), roof_kind='gable', door='door', glass='glass')
    K.box('stone', -w / 2, -d / 2, w / 2, d / 2, zlo - z - 0.6, 0.0)
PL.set()
fx, fy = on_arc(math.radians(60.0), R_SH + 0.1)
z, zlo = footing(fx / S, fy / S, math.radians(60.0) - math.pi / 2, 10.0, 6.0)
PL.set(fx / S, fy / S, math.radians(60.0) - math.pi / 2, z)
K.house(-5.0, -3.0, 5.0, 3.0, 3.0, 'stone', roof='felt', trim='stoneTrim', front=(0.0, -1.0), roof_kind='gable', door='door', glass='glass')
K.box('stone', -5.0, -3.0, 5.0, 3.0, zlo - z - 0.6, 0.0)
PL.set()
AJ = math.radians(67.0)
SEA_M = SEA / S
jx, jy = on_arc(AJ, R_SH + 0.035)
JX, JY = jx / S, jy / S                                 # the jetty's land end, running out into the bay
UX, UY = -math.cos(AJ), -math.sin(AJ)
K.turned_box('jetty', JX + UX * 14.0, JY + UY * 14.0, 28.0, 4.0, SEA_M - 1.5, SEA_M + 1.2, AJ)


def hull(name, x, y, head, L, B, D, paint, deck):
    """A boat's hull: a transom stern, full in the middle, a sharp bow sheering up; decked."""
    c, s_ = math.cos(head), math.sin(head)
    rings = []
    for i in range(15):
        t = i / 14
        b = max(0.03, 0.5 * B * (0.8 + 0.2 * sst(0.0, 0.4, t)) * math.sqrt(max(0.0, 1.0 - (max(0.0, t - 0.45) / 0.55) ** 2)))
        sh = D * (1.0 + 0.3 * t ** 2)
        kz = -0.5 * D * (1.0 - 0.7 * t)
        ring_ = [(-b, sh), (-0.96 * b, 0.45 * sh), (-0.6 * b, 0.25 * kz), (0.0, kz), (0.6 * b, 0.25 * kz), (0.96 * b, 0.45 * sh), (b, sh)]
        along = -L / 2 + L * t
        rings.append([PL.p(x + c * along - s_ * a, y + s_ * along + c * a, SEA_M + z) for a, z in ring_])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a_, b_ in zip(vs, vs[1:]):
        for j in range(n):
            f = bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
            f.material_index = 0 if j < 6 else 1
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    multi(name, bm, [M[paint], M[deck]], smooth=True)


M['skHull'] = material('skHull', '#2e5f86', 0.4, coat=0.4)
M['skDeck'] = material('skDeck', '#c9bda4', 0.7)
for k, (bx, by, hd, L) in enumerate(((JX + UX * 18.0 - UY * 6.0, JY + UY * 18.0 + UX * 6.0, AJ, 11.0), (0.3 / S, -1.05 / S, 2.4, 16.0))):
    hull(f'skBoat{k}', bx, by, hd, L, 0.33 * L, 0.12 * L, 'skHull', 'skDeck')
    PL.set(bx, by, hd, SEA_M + 0.12 * L)
    K.box('cabinW', -0.25 * L, -0.1 * L, 0.05 * L, 0.1 * L, 0.0, 0.16 * L)
    PL.set()

# ------------------------------------------------------------------ the strip fields' walls, the head dyke, the cleits


def wall_line(pts, h=1.2, t=0.7):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        za, zb = gz(ax, ay), gz(bx, by)
        K.turned_box('stone', (ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay) + 0.3, t, min(za, zb) - 0.8, max(za, zb) + h,
                     math.atan2(by - ay, bx - ax))


DYKE = []
for k in range(121):
    a = math.radians(48.0 + 84.0 * k / 120)
    x, y = on_arc(a, R_DYKE + 0.02 * nz(a, 0.0, 4.0))
    if math.hypot(x, y) < PLINTH_R - 0.12:
        DYKE.append((x / S, y / S))
wall_line(DYKE, h=1.6, t=0.9)
for k in range(N + 1):
    a = A1 - (A1 - A0) * k / N
    wall_line([(x / S, y / S) for x, y in (on_arc(a, R_ST + 0.13 + 0.02 * j) for j in range(int((R_DYKE - R_ST - 0.14) / 0.02)))])
CLEITS = []
BUILT = [on_arc(math.radians(43.5), R_ST + 0.15), on_arc(math.radians(47.5), R_ST + 0.05)]
tries = 0
while len(CLEITS) < 150 and tries < 12000:
    tries += 1
    x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4)
    r = math.hypot(x, y)
    if r > PLINTH_R - 0.08 or shore_d(x, y) < 0.12:
        continue
    da = math.hypot(x - ARC[0], y - ARC[1])
    ang = math.degrees(math.atan2(y - ARC[1], x - ARC[0]))
    if (da < R_ST + 0.1 and 40.0 < ang < 140.0) or (da < R_DYKE and 47.0 < ang < 133.0 and rng.random() < 0.85):
        continue                                        # few inside the dyke, none on the street
    if any(math.hypot(x - bx, y - by) < 0.09 for bx, by in BUILT):
        continue
    if nz(x, y, 4.0, 2.2) < 0.18 + 0.12 * rng.random() or land.slope(x, y) > 1.2:
        continue                                        # in tight clusters, few strays, not on the steepest ground
    if any(math.hypot(x - cx, y - cy) < 0.045 for cx, cy in CLEITS):
        continue
    CLEITS.append((x, y))
for k, (x, y) in enumerate(CLEITS):
    X, Y = x / S, y / S
    z = gz(X, Y)
    a = rng.uniform(0.0, math.pi)
    PL.set(X, Y, a, z)
    K.turned_box('stone', 0.0, 0.0, 4.2, 2.6, -0.8, 1.3, 0.0)
    K.blob('turf', 0.0, 0.0, 1.3, 1.9, 0.42)
PL.set()
print('KILDA cleits', len(CLEITS))

SC = PL.people_scale(exaggerate=1.5)
spots = []
for X, Y, a in SPOTS[::3]:
    px, py = X - 5.0 * math.cos(a), Y - 5.0 * math.sin(a)
    spots.append((px, py, gz(px, py)))
spots += [(JX + UX * u, JY + UY * u, SEA_M + 1.2) for u in (9.0, 17.0, 24.0)]
K.people(spots, SC, seed=23)

K.build({'stone': cavity(rubble('skStone', '#8e887c', '#5f5a52', 0.55, 0.4, S, vary='#7f796e'), 0.02, 0.5),
         'stoneTrim': material('skStoneTrim', '#9a9488', 0.85),
         'harl': material('skHarl', '#e6e2d8', 0.85, vary='#dcd7cb', vary_scale=40.0),
         'zinc': material('skZinc', '#6c7277', 0.5, metallic=0.4, bump=0.25, bump_scale=900.0),
         'felt': material('skFelt', '#44474a', 0.8),
         'turf': material('skTurf', '#6d8a44', 0.95, vary='#7a9450', vary_scale=60.0, bump=0.4, bump_scale=400.0),
         'jetty': material('skJetty', '#b9b4aa', 0.85, vary='#aea99f', vary_scale=40.0),
         'cabinW': material('skCabin', '#efeee8', 0.5),
         'door': material('skDoor', '#4d5a4f', 0.7),
         'glass': material('skGlass', '#3a434b', 0.3),
         'dark': material('skDark', '#2e2b28', 0.95),
         'lampGlass': material('skLampGlass', '#f1e8c8', 0.4)})
render('st-kilda')
