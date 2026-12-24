# The Orto Botanico of Padua, Italy, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and
# kept low, as a museum model of the oldest university botanic garden still in its place (1545). The Hortus Cinctus
# fills the tile, set off its middle and turned: the round brick wall with its white stone coping, balustrade and urns
# on piers, broken by four gates with iron arches over them; inside, the two crossing paths and the ring path in pale
# gravel, the square of four quarters, each laid out in its own pattern of small raised beds in white stone kerbs,
# planted in greens and in flower; ponds, round beds and clumps of trees between the square and the wall, and a
# fountain where the paths cross. Beside it on the left the long glass greenhouse of the Garden of Biodiversity in
# four compartments of stepped heights, white steel frames and the palms inside; behind, the Basilica of St Anthony
# showing its domes, its conical crossing dome and its two minaret-like towers over a clump of trees. Groups of trees
# round about, the paths out of the gates fading into the lawn before the rim.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P orto-botanico-padua.py -- orto-botanico-padua-1024.png 1024 orto-botanico-padua.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.024, origin=(0.0, 0.0))
S = PL.S
HCX, HCY, HR = 10.0, -10.0, 36.0                    # the Hortus Cinctus: its middle and its wall's outer radius
HT = math.radians(15.0)                             # its cross of paths, turned off the tile's axes
CH, SH = math.cos(HT), math.sin(HT)
RP = 31.5                                           # the ring path inside the wall, from this radius out
Q = 22.0                                            # the square of the four quarters: half its side
A, B = 3.5, 21.5                                    # a quarter's beds, from and to (metres off the cross's axes)
GATE = 2.6                                          # half a gate's opening
GX0, GX1 = -46.0, -30.0                             # the greenhouse (x), its compartments (y0, y1, height)
HALLS = [(-34.0, -24.0, 8.0), (-24.0, -14.0, 11.5), (-14.0, -4.0, 13.0), (-4.0, 6.0, 9.5)]


def to_tile(u, v):
    """The tile's metres of a point given in the hortus's own frame (u along the cross's first path)."""
    return HCX + u * CH - v * SH, HCY + u * SH + v * CH


def local(x, y):
    dx, dy = x - HCX, y - HCY
    return dx * CH + dy * SH, -dx * SH + dy * CH


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def seg(x, y, a, b):
    """How far along the segment a to b (metres) the point nearest (x, y) lies, and how far (x, y) is from it."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (L * L)))
    return t * L, math.hypot(x - ax - t * dx, y - ay - t * dy)


# the paths out of the gates: (outer end, inner end, half width, fading over metres from the outer end, or 0: ending at a building)
WAYS = [(to_tile(0.0, -46.0), to_tile(0.0, -33.0), 2.4, 6.0), (to_tile(50.0, 0.0), to_tile(33.0, 0.0), 2.4, 5.0),
        (to_tile(0.0, 47.0), to_tile(0.0, 33.0), 2.4, 0.0), (to_tile(-41.4, 0.0), to_tile(-33.0, 0.0), 2.4, 0.0)]


class Ways:
    """The paths in pale gravel (the cross, the ring inside the wall, the fountain's round, the paths out of the gates,
    those fading into the lawn) and the quarters' ground between their beds in a darker gravel: colours on the lawn."""
    order = 0

    def __init__(self, land_):
        self.mats = [land_.mat(material('obPath', '#e4d9c1', 0.95, vary='#d9cdb3', vary_scale=80.0, bump=0.3, bump_scale=500.0)),
                     land_.mat(material('obGround', '#c9b996', 0.95, vary='#bfae8b', vary_scale=90.0, bump=0.3, bump_scale=500.0))]

    @staticmethod
    def kind(x, y, r=0.0):
        """Which surface lies within r metres of (x, y) metres: 0 a path, 1 a quarter's ground, or None for the lawn."""
        u, v = local(x, y)
        d = math.hypot(u, v)
        if d < HR + r:
            if d > RP - r or min(abs(u), abs(v)) < 2.5 + r or d < 4.5 + r:
                return 0
            if max(abs(u), abs(v)) < Q + 1.2 + r:
                return 1
            return None
        for a, b, half, fade in WAYS:
            along, off = seg(x, y, a, b)
            if off < half * (smooth(along / fade + 0.4 * scenery._nz(x * 0.5, y * 0.5, 2.0)) if fade else 1.0) + r:
                return 0
        return None

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        k = self.kind(x / S, y / S)
        if k is None:
            return None
        return self.mats[k]

    def clear(self, x, y, r):
        return self.kind(x / S, y / S, r / S) is None

    def dress(self):
        """Nothing to lay: each surface is its colour."""


land = Land(grass=('#74a246', '#7eaa4e'))
land.add(Ways(land))
land.build()
K = Kit(PL)


def keep(x, y, r):
    land.occupy(x * S, y * S, r * S)


def keep_rect(x0, y0, x1, y1):
    """Keeps trees and grass off a rectangle, metres."""
    nx, ny = max(1, int((x1 - x0) / 3.0)), max(1, int((y1 - y0) / 3.0))
    for i in range(nx + 1):
        for j in range(ny + 1):
            keep(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 2.2)


# ------------------------------------------------------------------ materials
BRICK = cavity(material('obBrick', '#b98c62', 0.85, vary='#ad8058', vary_scale=40, bump=0.25, bump_scale=400), 0.02, 0.5)
STONE = material('obStone', '#e9e4d6', 0.7, vary='#ddd7c7', vary_scale=40)
IRON = material('obIron', '#2c2f31', 0.5, metallic=0.6)
SOIL = material('obSoil', '#5b4733', 0.95)
POND = material('obPond', '#5d98a6', 0.4, vary='#6aa5b2', vary_scale=3, bump=0.03, bump_scale=40)
GLASS = material('obGlass', '#cfe5dc', 0.04, transmission=0.9, coat=0.3)
FRAME = material('obFrame', '#f3f2ee', 0.4)
CONCRETE = material('obConcrete', '#cfccc4', 0.85)
SANTO = cavity(material('obSanto', '#c79a6e', 0.85, vary='#bb8e63', vary_scale=40, bump=0.2, bump_scale=300), 0.02, 0.5)
LEAD = cavity(material('obLead', '#7c8487', 0.5, vary='#737b7e', vary_scale=20), 0.02, 0.5)
DARK = material('obDark', '#2b2724', 0.8)
PALM = material('obPalm', '#3f7d35', 0.8, vary='#4a8a3c', vary_scale=14)
PLANTS = {'pGreen1': '#4f8a3c', 'pGreen2': '#7aa64e', 'pGreen3': '#35632f', 'pSilver': '#a3b39a', 'pYellow': '#dcc055', 'pPurple': '#8e80b4',
          'pWhite': '#ebe9df', 'pOrange': '#d99a4c'}
ROLES = {'brick': BRICK, 'stone': STONE, 'iron': IRON, 'soil': SOIL, 'glass': GLASS, 'frame': FRAME, 'concrete': CONCRETE, 'santo': SANTO,
         'lead': LEAD, 'dark': DARK, 'palm': PALM}
ROLES.update({role: material(f'ob{role}', c, 0.85, bump=0.4, bump_scale=150) for role, c in PLANTS.items()})
RNG = random.Random(598)


def plant_role(pal):
    """A bed's plants, from its quarter's run (pal): mostly greens, a bed in four or so in flower."""
    return RNG.choice(pal)


# ------------------------------------------------------------------ the Hortus Cinctus, built about its middle in its own frame, then turned and set
HB = set(bpy.data.objects)
KH = Kit(PL)


def bed(u0, v0, u1, v1, pal):
    """A raised bed of soil in its white stone kerb, filled with its plants in one mass of low lumpy clumps."""
    role = plant_role(pal)
    KH.box('soil', u0, v0, u1, v1, -0.2, 0.3)
    for a0, b0, a1, b1 in ((u0 - 0.22, v0 - 0.22, u1 + 0.22, v0), (u0 - 0.22, v1, u1 + 0.22, v1 + 0.22), (u0 - 0.22, v0, u0, v1), (u1, v0, u1 + 0.22, v1)):
        KH.box('stone', a0, b0, a1, b1, -0.2, 0.45)
    nu, nv = max(1, round((u1 - u0) / 1.3)), max(1, round((v1 - v0) / 1.3))
    cu, cv = (u1 - u0) / nu, (v1 - v0) / nv
    tall = RNG.uniform(0.5, 0.75)
    for i in range(nu):
        for j in range(nv):
            r = 0.47 * min(cu, cv) * RNG.uniform(1.0, 1.15)
            KH.blob(role, u0 + cu * (i + 0.5) + RNG.uniform(-0.12, 0.12), v0 + cv * (j + 0.5) + RNG.uniform(-0.12, 0.12), 0.3 + 0.15 * r, r,
                    tall * RNG.uniform(0.9, 1.1))


def round_bed(u, v, r, tag, pal):
    """A round raised bed in its kerb, its plants in a ring about a taller middle clump."""
    role = plant_role(pal)
    lathe(f'{tag}Kerb', STONE, [((r + 0.22) * S, -0.2 * S), ((r + 0.22) * S, 0.45 * S), (r * S, 0.45 * S), (r * S, 0.0)], PL.p(u, v, 0.0), segs=32)
    lathe(f'{tag}Soil', SOIL, [(r * S, 0.0), (r * S, 0.3 * S)], PL.p(u, v, 0.0), segs=32)
    KH.blob(role, u, v, 0.5, 0.42 * r, 0.9)
    n = max(5, round(2 * math.pi * 0.62 * r / 1.2))
    for k in range(n):
        a = 2 * math.pi * k / n
        KH.blob(role, u + 0.62 * r * math.cos(a), v + 0.62 * r * math.sin(a), 0.4, 0.33 * r, 0.6)


def pond(u, v, r, tag, jet=True):
    """A round pond in its raised stone kerb, a little fountain in its middle."""
    lathe(f'{tag}Kerb', STONE, [((r + 0.4) * S, -0.2 * S), ((r + 0.4) * S, 0.6 * S), (r * S, 0.6 * S), (r * S, 0.1 * S)], PL.p(u, v, 0.0), segs=40)
    lathe(f'{tag}Water', POND, [(r * S, 0.3 * S), (r * S, 0.35 * S)], PL.p(u, v, 0.0), segs=40)
    if jet:
        lathe(f'{tag}Fountain', STONE, [(a * S, b * S) for a, b in ((0.3, 0.35), (0.3, 1.2), (0.75, 1.3), (0.75, 1.45), (0.12, 1.45), (0.12, 1.9),
                                                                    (0.0, 2.0))], PL.p(u, v, 0.0), segs=16, smooth=True)


# the four quarters, each in its own pattern and its own run of plants
NE = ('pGreen2', 'pGreen2', 'pYellow', 'pGreen1')
NW = ('pGreen3', 'pGreen3', 'pWhite', 'pGreen1')
SW = ('pSilver', 'pSilver', 'pPurple', 'pGreen1')
SE = ('pGreen1', 'pGreen3', 'pOrange', 'pGreen2')
for i in range(4):                                  # north-east: a grid of sixteen square beds
    for j in range(4):
        u0, v0 = A + 4.5 * i + 0.45, A + 4.5 * j + 0.45
        bed(u0, v0, u0 + 3.6, v0 + 3.6, NE)
bed(-B + 0.5, B - 3.0, -A - 0.5, B - 0.5, NW)      # north-west: a frame of long beds about a round bed and four small squares
bed(-B + 0.5, A + 0.5, -A - 0.5, A + 3.0, NW)
bed(-B + 0.5, A + 4.3, -B + 3.0, B - 4.3, NW)
bed(-A - 3.0, A + 4.3, -A - 0.5, B - 4.3, NW)
round_bed(-12.5, 12.5, 3.4, 'nwRound', NW)
for su, sv in ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)):
    bed(-12.5 + su * 4.4 - 0.95, 12.5 + sv * 4.4 - 0.95, -12.5 + su * 4.4 + 0.95, 12.5 + sv * 4.4 + 0.95, NW)
for k in range(5):                                  # south-west: five rows of long beds, each broken in two
    v0 = -B + 0.5 + 3.6 * k
    bed(-B + 0.5, v0, -12.8, v0 + 2.6, SW)
    bed(-12.2, v0, -A - 0.5, v0 + 2.6, SW)
for i in range(3):                                  # south-east: nine squares, a pond in the middle one
    for j in range(3):
        if i == 1 and j == 1:
            continue
        u0, v0 = A + 6.0 * i + 0.5, -B + 6.0 * j + 0.5
        bed(u0, v0, u0 + 5.0, v0 + 5.0, SE)
pond(12.5, -12.5, 2.2, 'sePond')
pond(0.0, 0.0, 1.8, 'crossPond')                    # the fountain where the paths cross
pond(27.0, 8.5, 2.2, 'eastPond', jet=False)         # between the square and the wall: ponds and round beds
pond(-27.0, -8.5, 2.2, 'westPond', jet=False)
for k, (u, v) in enumerate(((27.0, -8.5), (-27.0, 8.5), (9.5, -27.0), (-9.5, -27.0))):
    round_bed(u, v, 2.0, f'segBed{k}', (NE, NW, SW, SE)[k])


# the wall: brick, its stone coping and balustrade, piers with urns, broken by the four gates
def arc_ring(bm, r0, r1, a0, a1, z0, z1, n=24):
    """A curved slab between the angles a0 and a1 (radians), from radius r0 out to r1, in the hortus's frame."""
    angs = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    rings = [[bm.verts.new(PL.p(r * math.cos(a), r * math.sin(a), z)) for a in angs] for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
    for p, q in zip(rings, rings[1:] + rings[:1]):
        for k in range(n):
            bm.faces.new((p[k], p[k + 1], q[k + 1], q[k]))
    bm.faces.new([ring[0] for ring in rings])
    bm.faces.new([ring[n] for ring in rings])


def urn(u, v, z, tag):
    lathe(tag, STONE, [(r * S, h * S) for r, h in ((0.25, 0.0), (0.45, 0.15), (0.55, 0.5), (0.35, 0.85), (0.45, 0.95), (0.1, 1.05), (0.0, 1.2))],
          PL.p(u, v, z), segs=16, smooth=True)


WALL, COPING = bmesh.new(), bmesh.new()
G_A = (GATE + 0.7) / HR
RW = HR - 0.45                                      # the wall's middle line
for g in range(4):
    a0, a1 = g * math.pi / 2 + G_A, (g + 1) * math.pi / 2 - G_A
    arc_ring(WALL, HR - 0.9, HR, a0, a1, -0.2, 2.4)
    arc_ring(COPING, HR - 1.02, HR + 0.12, a0, a1, 2.4, 2.7)
    KH.parapet([(RW * math.cos(a0 + (a1 - a0) * k / 24), RW * math.sin(a0 + (a1 - a0) * k / 24)) for k in range(25)], 2.7, h=1.0, spacing=0.75,
               role='stone')
    for k in range(5):                              # piers with urns: the two at the arc's ends stand at the gates
        a = a0 + (a1 - a0) * k / 4
        u, v = RW * math.cos(a), RW * math.sin(a)
        KH.turned_box('stone', u, v, 1.2, 1.2, -0.2, 4.1, a)
        urn(u, v, 4.1, f'urn{g}{k}')
    b0, b1 = g * math.pi / 2 - G_A, g * math.pi / 2 + G_A   # the gate's iron arch from pier to pier
    p0, p1 = Vector((RW * math.cos(b0), RW * math.sin(b0))), Vector((RW * math.cos(b1), RW * math.sin(b1)))
    tube(f'gateArch{g}', IRON, [PL.p(*(p0 + (p1 - p0) * (k / 8)), 3.7 + 1.3 * math.sin(math.pi * k / 8)) for k in range(9)], 0.09 * S)
for bm_ in (WALL, COPING):
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
finish('hortusWall', WALL, BRICK)
finish('hortusCoping', COPING, STONE)
KH.build(ROLES, name='hortus')
MH = Matrix.Translation(Vector((HCX * S, HCY * S, 0.0))) @ Matrix.Rotation(HT, 4, 'Z')
for ob in set(bpy.data.objects) - HB:
    ob.matrix_world = MH @ ob.matrix_world
for u, v, r in ((0.0, 0.0, 2.4), (12.5, -12.5, 2.8), (27.0, 8.5, 2.8), (-27.0, -8.5, 2.8), (27.0, -8.5, 2.6), (-27.0, 8.5, 2.6), (9.5, -27.0, 2.6),
                (-9.5, -27.0, 2.6)):
    keep(*to_tile(u, v), r)

# ------------------------------------------------------------------ the Garden of Biodiversity: the greenhouse in four compartments
K.box('concrete', GX0 - 0.6, HALLS[0][0] - 0.6, GX1 + 0.6, HALLS[-1][1] + 0.6, -0.2, 0.5)
for n, (y0, y1, h) in enumerate(HALLS):
    K.box('glass', GX0, y0, GX1, y1, 0.5, h)
    K.box('soil', GX0 + 0.4, y0 + 0.4, GX1 - 0.4, y1 - 0.4, 0.5, 0.8)
    for k in range(5):                              # mullions down the long sides
        y = y0 + (y1 - y0) * k / 4
        for x in (GX0, GX1):
            K.box('frame', x - 0.13, y - 0.13, x + 0.13, y + 0.13, 0.5, h)
    for k in range(1, 6):                           # and across the ends
        x = GX0 + (GX1 - GX0) * k / 6
        for y in (y0, y1):
            K.box('frame', x - 0.13, y - 0.13, x + 0.13, y + 0.13, 0.5, h)
    z = 3.5
    while z < h - 1.0:                              # the transoms round about
        K.box('frame', GX0 - 0.1, y0 - 0.1, GX1 + 0.1, y0 + 0.1, z - 0.1, z + 0.1)
        K.box('frame', GX0 - 0.1, y1 - 0.1, GX1 + 0.1, y1 + 0.1, z - 0.1, z + 0.1)
        K.box('frame', GX0 - 0.1, y0, GX0 + 0.1, y1, z - 0.1, z + 0.1)
        K.box('frame', GX1 - 0.1, y0, GX1 + 0.1, y1, z - 0.1, z + 0.1)
        z += 3.0
    for k in range(1, 6):                           # the roof's beams
        x = GX0 + (GX1 - GX0) * k / 6
        K.box('frame', x - 0.12, y0, x + 0.12, y1, h - 0.05, h + 0.2)
    K.box('frame', GX0 - 0.3, y0 - 0.3, GX1 + 0.3, y0 + 0.3, h - 0.4, h + 0.3)
    K.box('frame', GX0 - 0.3, y1 - 0.3, GX1 + 0.3, y1 + 0.3, h - 0.4, h + 0.3)
    K.box('frame', GX0 - 0.3, y0, GX0 + 0.3, y1, h - 0.4, h + 0.3)
    K.box('frame', GX1 - 0.3, y0, GX1 + 0.3, y1, h - 0.4, h + 0.3)
    for i in range(3):                              # the planting inside: lush masses, silver ones in the dry compartment
        for j in range(3):
            x, y = GX0 + 3.5 + 4.5 * i + RNG.uniform(-0.8, 0.8), y0 + 2.8 + 2.2 * j + RNG.uniform(-0.3, 0.3)
            r = RNG.uniform(1.4, 2.2)
            K.blob('pSilver' if n == 0 else RNG.choice(('pGreen1', 'pGreen3', 'palm')), x, y, 0.8 + 0.6 * r, r, 0.75)
    if h > 10.0:
        for k in range(3):
            K.palm(GX0 + 4.5 + 3.5 * k, y0 + 3.0 + 2.0 * k, h - 3.0, z=0.8, name=f'palm{n}{k}')
K.box('dark', GX1 - 0.05, -22.2, GX1 + 0.18, -19.2, 0.5, 3.4)                    # the door at the end of the path from the west gate
keep_rect(GX0 - 1.0, HALLS[0][0] - 1.0, GX1 + 1.0, HALLS[-1][1] + 1.0)

# ------------------------------------------------------------------ the Basilica of St Anthony behind: its domes, the conical dome, the two towers
K.box('santo', -42.0, 32.0, -10.0, 40.0, -0.2, 12.0)                              # the nave and the choir
K.box('santo', -28.0, 26.0, -21.0, 46.0, -0.2, 12.0)                              # the transept
K.prism_x('lead', -42.0, -10.0, [(31.6, 12.0), (40.4, 12.0), (36.0, 14.0)])        # the low roof the domes rise from
K.apse(-10.0, 36.0, 5.5, 6.5, 1.8, 0.0, wall='santo', roof='lead', trim='stone', recess='dark', sides=9)
K.apse(-10.0, 36.0, 3.6, 11.0, 2.4, 0.0, wall='santo', roof='lead', trim='stone', recess='dark', windows=(-40.0, 0.0, 40.0))
K.box('santo', -42.8, 31.0, -42.0, 41.0, -0.2, 15.0)                              # the west front, its gable over the roofs
K.prism_x('santo', -42.8, -42.0, [(31.0, 15.0), (41.0, 15.0), (36.0, 18.0)])
K.spire(-42.4, 36.0, 18.0, 0.6, 3.0, LEAD, sides=8, finial='ball', finial_mat=STONE, name='frontTurret')
K.prism_y('santo', 25.6, 26.4, [(-28.0, 12.0), (-21.0, 12.0), (-24.5, 15.0)])      # the transept's south gable
K.opening('dark', -24.5, 26.0, 6.0, 2.4, 3.6, 0.0, -1.0, 'round', 0.3)
K.opening('dark', -24.5, 26.0, -0.1, 2.4, 3.6, 0.0, -1.0, 'round', 0.3)
for x0, x1, n in ((-42.0, -28.0, 10), (-21.0, -10.0, 8)):
    K.arch_frieze(x0, 32.0, x1, 32.0, 11.8, n, 0.75, 'stone', 'dark')
for x in (-39.5, -35.2, -30.8, -15.5, -12.5):
    K.opening('dark', x, 32.0, 5.5, 1.2, 3.0, 0.0, -1.0, 'round', 0.3)
for n, (x, y, r) in enumerate(((-38.6, 36.0, 2.8), (-31.8, 36.0, 2.8), (-16.0, 36.0, 2.8), (-24.5, 28.6, 2.3), (-24.5, 43.4, 2.3))):
    K.dome(x, y, 12.0, r, r, LEAD, drum=2.4 if r > 2.5 else 1.6, drum_mat=SANTO, cornice_mat=STONE, lantern_mat=LEAD, finial='ball', finial_mat=STONE,
           name=f'dome{n}')
lathe('crossDrum', SANTO, [(3.6 * S, 0.0), (3.6 * S, 3.2 * S)], PL.p(-24.5, 36.0, 12.0), segs=16)         # the conical crossing dome
lathe('crossCornice', STONE, [(4.0 * S, 0.0), (4.0 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(-24.5, 36.0, 15.2), segs=16)
lathe('crossCone', LEAD, [(3.8 * S, 0.0), (S, 8.0 * S), (0.0, 8.2 * S)], PL.p(-24.5, 36.0, 15.7), segs=12)
for k in range(12):                                # its ribs up the facets' edges
    a = 2 * math.pi * k / 12
    c, s_ = math.cos(a), math.sin(a)
    tube(f'crossRib{k}', STONE, [PL.p(-24.5 + 3.86 * c, 36.0 + 3.86 * s_, 15.7), PL.p(-24.5 + 1.06 * c, 36.0 + 1.06 * s_, 23.7)], 0.13 * S)
lathe('crossLantern', LEAD, [(0.9 * S, 0.0), (0.9 * S, 2.0 * S), (0.0, 2.6 * S)], PL.p(-24.5, 36.0, 23.3), segs=8)
urn(-24.5, 36.0, 25.8, 'crossFinial')
for n, y in enumerate((30.4, 41.6)):              # the two minaret-like towers by the choir
    lathe(f'tower{n}', SANTO, [(1.4 * S, 0.0), (1.4 * S, 19.2 * S)], PL.p(-19.5, y, -0.2), segs=8)
    for z in (12.0, 19.0, 22.4):
        lathe(f'tower{n}Gallery{z:.0f}', STONE, [(1.85 * S, 0.0), (1.85 * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(-19.5, y, z), segs=8)
    lathe(f'tower{n}Belfry', SANTO, [(1.25 * S, 0.0), (1.25 * S, 3.1 * S)], PL.p(-19.5, y, 19.35), segs=8)
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 8
        K.opening('dark', -19.5 + 1.2 * math.cos(a), y + 1.2 * math.sin(a), 19.7, 0.7, 2.0, math.cos(a), math.sin(a), 'round', 0.3)
    K.spire(-19.5, y, 22.75, 1.3, 7.0, LEAD, sides=8, finial='ball', finial_mat=STONE, name=f'tower{n}Spire')
keep_rect(-43.5, 25.0, -3.0, 47.0)


# ------------------------------------------------------------------ groups of trees round about and inside the wall, grass drifts
def avoid(x, y, r):
    """Keeps trees off the hortus and its wall (tile units) and every spot already taken."""
    u, v = local(x / S, y / S)
    return math.hypot(u, v) < HR + 1.5 + r / S or not land.clear(x, y, r)


def avoid_in(x, y, r):
    """Keeps the trees inside the wall between the square and the ring path."""
    u, v = local(x / S, y / S)
    return math.hypot(u, v) > RP - 0.8 - r / S or max(abs(u), abs(v)) < Q + 1.6 + r / S or not land.clear(x, y, r)


def avoid_grass(x, y, r):
    u, v = local(x / S, y / S)
    return abs(math.hypot(u, v) - HR + 0.45) < 1.6 + r / S or not land.clear(x, y, r)


for k, (x, y, r, cap) in enumerate(((30.0, 32.0, 9.0, 30), (-42.0, 18.0, 6.0, 18), (-20.0, -48.0, 5.0, 14), (-16.0, 20.0, 4.5, 12),
                                    (34.0, -44.0, 3.5, 8), (50.0, 18.0, 5.0, 12), (-5.0, -54.0, 3.0, 6))):
    wood(land, (x * S, y * S, r * S), kind='broadleaf', size=0.07, density=2.0, cap=cap, seed=81 + k, edge=0.05, gaps=0.0, avoid=avoid)
for k, (u, v) in enumerate(((10.0, 28.0), (-10.0, 28.0))):
    x, y = to_tile(u, v)
    wood(land, (x * S, y * S, 3.2 * S), kind='broadleaf', size=0.065, density=2.0, cap=6, seed=91 + k, edge=0.05, gaps=0.0, avoid=avoid_in)
grass_drifts(land, None, size=0.028, density=1.8, cap=820, seed=95, avoid=avoid_grass)

# ------------------------------------------------------------------ people: on the paths in the hortus and out of it, at the greenhouse, by the basilica
SPOTS = [to_tile(0.8, -14.0), to_tile(-1.2, -24.0), to_tile(1.0, 9.0), to_tile(-14.0, 0.6), to_tile(16.0, -1.0), to_tile(20.0, -26.0),
         to_tile(-26.0, 20.5), to_tile(0.5, -40.0), (-27.5, -21.5), (-28.2, -19.0), (-8.0, 27.5), to_tile(1.2, 40.0), to_tile(-0.6, 44.0)]
K.people([(x, y, 0.0) for x, y in SPOTS], PL.people_scale(1.5), seed=598)
K.build(ROLES)

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the hortus's south gate and the greenhouse's long side to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('orto-botanico-padua')
