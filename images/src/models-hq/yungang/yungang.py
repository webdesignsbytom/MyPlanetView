# The Yungang Grottoes in the high-quality look (hq.py, parts.py), laid out in metres and drawn close,
# after the toon: a straight stretch of the sandstone cliff near Datong, cut square like a museum model,
# its face weathered along the beds of the stone. In the middle the open niche of Cave 20, its front
# long fallen away: the great seated Buddha in meditation as one softly sculpted shape, on a low ledge
# in a half-domed alcove, the halo ring round his head, the aureole and its flames carved on the wall
# behind him, a standing Buddha at his side. Either side, rows of round-headed niches each with a small
# seated Buddha, and the cliff honeycombed with little niches. Two wooden temple fronts of three storeys
# built against the cliff over their caves, on stone platforms, with lattice doors, brackets and eaves
# turned up at the corners. Soil, scrub and boulders on the cliff top; a paved walk along the foot with
# a low balustrade, the path out through the lawn, trees and shrubs, visitors.
# The temple fronts are in brown timber, not their real red, and the cliff is drawn shorter than it is.
# Run: blender -b --factory-startup -P yungang.py -- yungang-1024.png 1024 yungang.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(415460)


def sandstone(name, colours, patch, rough=0.95):
    """Weathered sandstone: patches of buffs and greys drawn out downwards into rain streaks."""
    mat = material(name, colours[0], rough, bump=0.8, bump_scale=600)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 0.3)
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector'])
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0 / (patch * S)
    noise.inputs['Detail'].default_value = 8.0
    noise.inputs['Roughness'].default_value = 0.6
    l.new(mp.outputs['Vector'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.3, lin(colours[0])
    els[1].position, els[1].color = 0.7, lin(colours[-1])
    for i in range(1, len(colours) - 1):
        els.new(0.3 + 0.4 * i / (len(colours) - 1)).color = lin(colours[i])
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['ygCliff'] = sandstone('ygCliff', ['#b49a6c', '#c4a978', '#a08a64', '#baa070', '#8f8573', '#bda57a', '#a48e68'], 2.4)
M['ygAlcove'] = material('ygAlcove', '#b39a6e', 0.95, vary='#a58d68', vary_scale=40, bump=0.6, bump_scale=300)
M['ygRelief'] = material('ygRelief', '#c6ac7e', 0.9, vary='#b9a078', vary_scale=40, bump=0.5, bump_scale=300)
M['ygNiche'] = material('ygNiche', '#6b5541', 0.95)
M['ygCarve'] = material('ygCarve', '#c8ad82', 0.9, vary='#b59c74', vary_scale=30, bump=0.3, bump_scale=300)
M['ygBoulder'] = material('ygBoulder', '#a28c68', 0.9, vary='#948670', vary_scale=20, bump=0.6, bump_scale=150)
M['ygWall'] = material('ygWall', '#7b5a40', 0.8, vary='#71533b', vary_scale=40, bump=0.2, bump_scale=300)
M['ygColumn'] = material('ygColumn', '#5e4330', 0.7)
M['ygLattice'] = chequer('ygLattice', '#cdb68c', '#6a4c36', scale=1 / (0.25 * S))
M['ygDoor'] = material('ygDoor', '#2f261e', 0.9)
M['ygTile'] = banded(material('ygTile', '#5d6366', 0.65, vary='#535a5d', vary_scale=40, bump=0.2, bump_scale=300), 'X', 1 / (0.3 * S), 0.35)
M['ygBracket'] = material('ygBracket', '#5c776f', 0.7)
M['ygBase'] = material('ygBase', '#aaa498', 0.9, vary='#9e988c', vary_scale=60, bump=0.3, bump_scale=400)
M['ygPave'] = masonry('ygPave', '#c4bba8', '#a89f8d', scale=1 / (1.3 * S), rough=0.9, vary='#b8af9c')
M['ygGrass'] = material('ygGrass', '#87a056', 0.9, vary='#7b944e', vary_scale=14, bump=0.4, bump_scale=300)
M['ygSoil'] = material('ygSoil', '#a8a26a', 0.95, vary='#9a9560', vary_scale=20, bump=0.5, bump_scale=300)
M['ygScrub'] = material('ygScrub', '#6b7d45', 0.9, vary='#77894e', vary_scale=14, bump=0.4, bump_scale=120)
M['ygLeaf'] = material('ygLeaf', '#6f9a45', 0.85, vary='#7ea850', vary_scale=12, bump=0.4, bump_scale=90)
M['ygShrub'] = material('ygShrub', '#5b8040', 0.9, vary='#679048', vary_scale=12, bump=0.5, bump_scale=120)
M['ygTuft'] = material('ygTuft', '#9db463', 0.9, vary='#8fa658', vary_scale=12, bump=0.5, bump_scale=150)
M['ygRail'] = material('ygRail', '#d0c9b9', 0.8, vary='#c4bdad', vary_scale=40, bump=0.2, bump_scale=300)

# ------------------------------------------------------------------ the plan
XL, YF, YB, ZT, Z0 = 27.0, -2.0, 6.5, 21.0, -0.5   # the cliff: half its length, its face, its back, its top, its foot below ground
GRID = 0.1                                          # the face's mesh, in metres
A_W, Z_SP, Z_AT, A_D = 8.8, 9.5, 18.5, 6.6          # Cave 20's open niche: half its width, where its dome springs, its crown, its depth
SC, BY, BZ = 5.5, YF + 3.2, 0.7                     # the great Buddha: metres to its unit, its middle, its seat
Z_HEAD = BZ + 1.92 * SC
PAV, PW, PD, PH = (-19.5, 19.5), 3.2, 3.4, 3.6      # the temple fronts: their middles, half their width, how far they stand out, a storey
ZP = 0.9                                            # the top of their platforms
YR = -10.0                                          # the balustrade along the walk
BEDS = (1.6, 4.9, 8.2, 11.5, 14.8, 17.4, 19.6)      # the softer beds of the sandstone, weathered back
JOINTS = (-24.4, -14.2, 9.4, 16.6, 23.4)                # the joints, worn into upright clefts
ROWS = ((2.0, 1.4, 2.5), (5.3, 1.4, 2.5), (8.6, 1.4, 2.5), (11.9, 1.4, 2.5))   # the niche rows: sill, width, height
COLS = (-25.9, -12.6, -10.4, 10.4, 12.6, 14.8)
HIGH = ((15.2, 1.1, 1.8), (17.8, 0.9, 1.4))         # the rows of smaller niches above the temple fronts
TREES = ((-14.4, -15.0, 7.5, 2.6), (9.5, -15.0, 7.5, 2.6), (-7.0, -22.5, 7.0, 2.5), (7.5, -23.0, 7.0, 2.5))   # clear of the temple fronts and the niche
SPOTS_XY = ((-4.5, -6.0), (-2.6, -7.4), (3.2, -5.6), (5.6, -8.1), (0.7, -12.8), (-0.9, -17.2), (11.2, -6.9), (-13.6, -7.4))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > YR or abs(X) < 2.4:
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['ygGrass'], M['ygPave']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the cliff face, carved as a fine mesh of depths behind its line
def weathered(x, z):
    """How far the weathered face stands back from its line at (x, z): leaning back a little, bulging,
    its softer beds and its joints worn into grooves, its top edge rounded off."""
    d = 0.03 * z + 0.32 * math.sin(x / 4.3 + 0.7) * math.sin(z / 3.3 + 1.1) + 0.1 * math.sin(x / 1.6 + z / 2.7)
    for k, zb in enumerate(BEDS):
        d += 0.24 * (0.6 + 0.4 * math.sin(x / 5.3 + k)) * math.exp(-((z - zb) / 0.25) ** 2)
    for xj in JOINTS:
        d += 0.18 * math.exp(-((x - xj) / 0.14) ** 2)
    return d + 0.7 * sst(ZT - 1.5, ZT, z) ** 2


def alcove(x, z):
    """How deep Cave 20's open niche runs at (x, z): a half-dome over a horseshoe; 0 outside it."""
    u = (x / A_W) ** 2 + max(0.0, (z - Z_SP) / (Z_AT - Z_SP)) ** 2
    if u >= 1.0:
        return 0.0
    return 0.6 + A_D * math.sqrt(1.0 - u)


def relief(x, z):
    """How far the carving on the niche's back wall stands out at (x, z): the ring of the head's halo
    and the two bands of the body's aureole."""
    h = math.hypot(x, z - Z_HEAD)
    e = math.hypot(x / 8.0, (z - 6.6) / 9.6)
    return 0.35 * max(sst(3.4, 3.5, h) - sst(4.0, 4.1, h), sst(0.8, 0.82, e) - sst(0.88, 0.9, e), sst(0.95, 0.97, e))


NX, NZ = round(2 * XL / GRID) + 1, round((ZT - Z0) / GRID) + 1
XS = [-XL + GRID * i for i in range(NX)]
ZS = [Z0 + GRID * j for j in range(NZ)]
DEPTH = [[weathered(x, z) for z in ZS] for x in XS]
CLS = [[0] * NZ for _ in XS]                       # 0 the face, 1 the alcove, 2 its carving, 3 a niche's back

for i in range(round((XL - A_W) / GRID), round((XL + A_W) / GRID) + 1):
    for j in range(NZ):
        a = alcove(XS[i], ZS[j])
        if a > 0.0:
            r = relief(XS[i], ZS[j])
            DEPTH[i][j] = 0.03 * ZS[j] + a - r
            CLS[i][j] = 1
            if r > 0.05:
                CLS[i][j] = 2


def cut(xc, z0, w, h, crown, dn):
    """Cuts a niche w x h metres into the face, its sill at z0, its head rounded `crown` metres high,
    dn metres deep at its middle."""
    hw, zs, back = w / 2, z0 + h - crown, weathered(xc, z0)
    for i in range(round((xc - hw + XL) / GRID), round((xc + hw + XL) / GRID) + 1):
        u = (XS[i] - xc) / hw
        for j in range(round((z0 - Z0) / GRID), round((z0 + h - Z0) / GRID) + 1):
            v = max(0.0, (ZS[j] - zs) / crown)
            if ZS[j] > z0 and u * u + v * v < 1.0:
                DEPTH[i][j] = back + dn * (0.8 + 0.2 * math.sqrt(1.0 - u * u))
                CLS[i][j] = 3


def sill(xc, z0, w):
    """The ledge under a niche, standing out from the face."""
    for i in range(round((xc - w / 2 - 0.15 + XL) / GRID), round((xc + w / 2 + 0.15 + XL) / GRID) + 1):
        for j in range(round((z0 - 0.28 - Z0) / GRID), round((z0 - Z0) / GRID) + 1):
            DEPTH[i][j] -= 0.12


MINI = []                                          # the small Buddhas: (x, y, z, sc)
TAKEN = []                                         # the niches cut: (x0, x1, z0, z1)


def niche(xc, z0, w, h):
    """A round-headed niche half as deep as it is wide, its sill under it, a small Buddha sitting in it."""
    sc = 0.43 * w
    cut(xc, z0, w, h, w / 2, 0.5 * w)
    sill(xc, z0, w)
    MINI.append((xc, YF + weathered(xc, z0) + 0.5 * w - 0.5 * sc, z0 + 0.05, sc))
    TAKEN.append((xc - w / 2, xc + w / 2, z0 - 0.3, z0 + h))


for z0, w, h in ROWS:
    for xc in COLS:
        niche(xc, z0, w, h)
for z0, w, h in HIGH:
    for xc in [s * (10.0 + 1.6 * k) for s in (-1, 1) for k in range(11)]:
        niche(xc, z0, w, h)


def free(x0, x1, z0, z1):
    """Whether a little niche fits there: on the open face, clear of the others and of the temple fronts."""
    clear = A_W + 0.8 < abs(x0 + x1) / 2 and max(abs(x0), abs(x1)) < XL - 0.8 and z0 > 0.8 and z1 < ZT - 1.8
    for px in PAV:
        clear = clear and not (abs((x0 + x1) / 2 - px) < PW + 1.6 and z1 < 15.0)
    return clear and all(x1 < a - 0.25 or x0 > b + 0.25 or z1 < c - 0.25 or z0 > d + 0.25 for a, b, c, d in TAKEN)


for _ in range(900):                               # the honeycomb of little niches
    w = rng.uniform(0.35, 0.6)
    x, z = rng.uniform(-XL, XL), rng.uniform(0.8, ZT - 2.0)
    if free(x - w / 2, x + w / 2, z, z + 1.3 * w):
        cut(x, z, w, 1.3 * w, 0.08, 0.3)
        TAKEN.append((x - w / 2, x + w / 2, z, z + 1.3 * w))

bm = bmesh.new()
V = [[bm.verts.new(PL.p(x, YF + DEPTH[i][j], z)) for j, z in enumerate(ZS)] for i, x in enumerate(XS)]
for i in range(NX - 1):
    for j in range(NZ - 1):
        f = bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
        f.material_index = max(CLS[i][j], CLS[i + 1][j], CLS[i + 1][j + 1], CLS[i][j + 1])
TOP = [bm.verts.new(PL.p(x, YB, ZT)) for x in XS]
for i in range(NX - 1):                                                        # the top, back to the cliff's back
    bm.faces.new((V[i][NZ - 1], V[i + 1][NZ - 1], TOP[i + 1], TOP[i]))
for i in (0, NX - 1):                                                          # the cut ends
    E = [bm.verts.new(PL.p(XS[i], YB, z)) for z in ZS]
    for j in range(NZ - 1):
        bm.faces.new((V[i][j], V[i][j + 1], E[j + 1], E[j]))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
multi('cliff', bm, [M['ygCliff'], M['ygAlcove'], M['ygRelief'], M['ygNiche']], smooth=False)

# soil, scrub and weathered boulders on the cliff top
K.box('soil', -XL + 0.3, YF + 1.6, XL - 0.3, YB - 0.3, ZT - 0.2, ZT + 0.3)
for _ in range(22):
    x = rng.uniform(-XL + 1.5, XL - 1.5)
    K.blob('boulder', x, rng.uniform(YF + 2.3, YF + 3.6), ZT + 0.3, rng.uniform(0.8, 1.6), 0.62)
for _ in range(90):
    K.blob('scrub', rng.uniform(-XL + 1.0, XL - 1.0), rng.uniform(YF + 2.2, YB - 1.0), ZT + 0.45, rng.uniform(0.4, 0.9), 0.6)


# ------------------------------------------------------------------ the Buddhas, as simple sculpted shapes
def ell(bm, x, y, z, rx, ry, rz, pitch, us, vs):
    """An ellipsoid with its radii in metres, tipped by pitch about y."""
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=us, v_segments=vs, radius=1.0, matrix=m)


SEATED = ((0.0, 0.0, 0.28, 0.95, 0.62, 0.3, 0.0),        # the crossed legs
          (-0.55, -0.12, 0.3, 0.4, 0.46, 0.24, 0.0),     # the knees
          (0.55, -0.12, 0.3, 0.4, 0.46, 0.24, 0.0),
          (0.0, 0.12, 0.95, 0.52, 0.37, 0.68, 0.0),      # the robed body
          (0.0, 0.12, 1.44, 0.66, 0.35, 0.22, 0.0),      # the broad shoulders
          (-0.48, 0.04, 1.02, 0.2, 0.22, 0.5, -0.2),     # the arms
          (0.48, 0.04, 1.02, 0.2, 0.22, 0.5, 0.2),
          (0.0, -0.26, 0.6, 0.36, 0.2, 0.12, 0.0),       # the hands in the lap
          (0.0, 0.12, 1.64, 0.18, 0.17, 0.2, 0.0),       # the neck
          (0.0, 0.1, 1.92, 0.27, 0.27, 0.33, 0.0),       # the head
          (0.0, -0.17, 1.9, 0.05, 0.05, 0.09, 0.0),      # the nose
          (-0.28, 0.12, 1.86, 0.06, 0.08, 0.22, 0.0),    # the long ears
          (0.28, 0.12, 1.86, 0.06, 0.08, 0.22, 0.0),
          (0.0, 0.14, 2.08, 0.28, 0.27, 0.24, 0.0),      # the hair
          (0.0, 0.14, 2.3, 0.14, 0.14, 0.12, 0.0))       # the topknot


def seated(bm, x, y, z, sc, us, vs):
    """A seated Buddha in meditation facing the front, sc metres to the unit, sitting at z."""
    for dx, dy, dz, rx, ry, rz, pitch in SEATED:
        ell(bm, x + dx * sc, y + dy * sc, z + dz * sc, rx * sc, ry * sc, rz * sc, pitch, us, vs)


K.solid('ledge', [(6.0 * math.cos(2 * math.pi * k / 40), BY + 0.4 + 4.1 * math.sin(2 * math.pi * k / 40)) for k in range(40)], -0.3, BZ)
bm = bmesh.new()
seated(bm, 0.0, BY, BZ, SC, 32, 18)
finish('greatBuddha', bm, M['ygCarve'], smooth_all=True)

SX, SYB, SH = -7.3, YF + 1.0, 8.0                  # the standing Buddha at his side
lathe('standBase', M['ygCarve'], [(r * S, z * S) for r, z in ((1.2, 0.0), (1.3, 0.25), (1.0, 0.5), (0.0, 0.5))], PL.p(SX, SYB, 0.0), segs=24)
lathe('standRobe', M['ygCarve'], [(r * SH * S, z * SH * S) for r, z in ((0.0, 0.0), (0.103, 0.0), (0.114, 0.05), (0.1, 0.31), (0.089, 0.44), (0.091, 0.54),
                                                                  (0.109, 0.63), (0.13, 0.71), (0.136, 0.75), (0.1, 0.79), (0.043, 0.82), (0.037, 0.84), (0.0, 0.84))],
      PL.p(SX, SYB, 0.5), segs=40, smooth=True, sy=0.62)
bm = bmesh.new()
for dx, dy, dz, rx, ry, rz, pitch in ((0.0, 0.0, 0.9, 0.06, 0.061, 0.078, 0.0), (0.0, 0.007, 0.958, 0.031, 0.031, 0.028, 0.0),    # the head, the topknot
                                      (-0.062, 0.007, 0.871, 0.014, 0.017, 0.048, 0.0), (0.062, 0.007, 0.871, 0.014, 0.017, 0.048, 0.0),
                                      (0.0, -0.062, 0.893, 0.011, 0.011, 0.018, 0.0),                                         # the nose
                                      (-0.131, 0.0, 0.657, 0.034, 0.043, 0.089, 0.0), (0.131, 0.0, 0.657, 0.034, 0.043, 0.089, 0.0),   # the upper arms
                                      (0.0, -0.071, 0.671, 0.117, 0.031, 0.029, 0.28), (0.0, -0.071, 0.671, 0.117, 0.031, 0.029, -0.28),  # the crossed forearms
                                      (-0.034, -0.086, 0.057, 0.021, 0.043, 0.014, 0.0), (0.034, -0.086, 0.057, 0.021, 0.043, 0.014, 0.0)):  # the feet
    ell(bm, SX + dx * SH, SYB + dy * SH, 0.5 + dz * SH, rx * SH, ry * SH, rz * SH, pitch, 24, 14)
finish('standBuddha', bm, M['ygCarve'], smooth_all=True)
bm = bmesh.new()
for x, y, z, sc in MINI:
    seated(bm, x, y, z, sc, 12, 8)
finish('smallBuddhas', bm, M['ygCarve'], smooth_all=True)


# ------------------------------------------------------------------ the temple fronts
def pavilion(name, cx):
    """A wooden temple front of three storeys built against the cliff over a cave: its stone platform and
    steps, each storey's columns, lattice doors and brackets, the eaves turned up at their corners, a
    hip-and-gable roof on top, each storey a little narrower and further back than the one below."""
    K.box('plinth', cx - PW - 0.9, YF - PD - 1.0, cx + PW + 0.9, YF + 0.5, -0.3, ZP)
    for k in (1, 2):
        K.box('plinth', cx - 1.5, YF - PD - 1.0 - 0.35 * k, cx + 1.5, YF - PD - 1.0, -0.3, ZP - 0.3 * k)
    K.opening('door', cx, YF - PD, ZP, 1.6, PH - 1.2, 0.0, -1.0, 'rect', 0.18)
    for k in range(3):
        z0, yf, hw = ZP + PH * k, YF - PD + 0.7 * k, PW - 0.45 * k
        K.box('wall', cx - hw, yf, cx + hw, YF + 0.5, z0, z0 + PH - 0.3)
        xs = [cx - hw + 2 * hw * j / 3 for j in range(4)]
        for x in xs:
            K.box('column', x - 0.22, yf - 0.2, x + 0.22, yf + 0.2, z0, z0 + PH - 0.3)
        for j in range(3):
            K.opening('lattice', (xs[j] + xs[j + 1]) / 2, yf, z0 + 0.5, xs[j + 1] - xs[j] - 0.6, PH - 1.5, 0.0, -1.0, 'rect', 0.12)
        K.box('bracket', cx - hw - 0.15, yf - 0.45, cx + hw + 0.15, YF + 0.5, z0 + PH - 0.85, z0 + PH - 0.3)
    for k in range(2):
        z0, yf, hw = ZP + PH * k, YF - PD + 0.7 * k, PW - 0.45 * k
        K.east_roof(f'{name}Eave{k}', M['ygTile'], cx, YF + 0.5, z0 + PH - 0.3, 2 * hw + 2.4, 2 * (YF + 1.7 - yf), 2 * hw, 1.8, 0.6,
                    ridge_h=0.45, roll_r=0.12, roll_step=0.6)
    yf, hw = YF - PD + 1.4, PW - 0.9
    K.east_roof(f'{name}Roof', M['ygTile'], cx, yf + 1.6, ZP + 3 * PH - 0.3, 2 * hw + 2.4, 5.6, hw, 2.6, 0.7, ridge_h=0.6, roll_r=0.12, roll_step=0.6,
                ends='chiwen', gable=0.45, gable_mat=M['ygWall'])


for k, cx in enumerate(PAV):
    pavilion(f'pavilion{k}', cx)

# ------------------------------------------------------------------ the walk, its balustrade, the lawn, trees, shrubs, visitors
for s in (-1, 1):
    xs = [s * (2.8 + 2.0 * k) for k in range(13)]
    xs = [x for x in xs if PL.r(x, YR) < PL.reach - 1.6]
    for x in xs:
        K.box('rail', x - 0.16, YR - 0.16, x + 0.16, YR + 0.16, -0.1, 0.95)
    K.box('rail', xs[0], YR - 0.1, xs[len(xs) - 1], YR + 0.1, 0.7, 0.84)
    K.box('rail', xs[0], YR - 0.08, xs[len(xs) - 1], YR + 0.08, 0.15, 0.25)
for k, (x, y, h, r) in enumerate(TREES):
    p = PL.p(x, y, 0.0)
    tree(f'tree{k}', p.x, p.y, h=h * S, r=r * S, mat='ygLeaf', z=p.z)


def open_lawn(X, Y, m):
    """Whether (X, Y) is open lawn, m metres clear of the walk, the path, the trees, the visitors and the edge."""
    clear = PL.r(X, Y) < PL.reach - 1.0 and Y < YR - 0.6 - m and abs(X) > 2.4 + m
    for t in TREES:
        clear = clear and math.hypot(X - t[0], Y - t[1]) > 0.8 + m
    return clear and all(math.hypot(X - px, Y - py) > 0.6 + m for px, py in SPOTS_XY)


def scatter(n, m):
    """n spots on open lawn, m metres clear."""
    spots = []
    while len(spots) < n:
        X, Y = rng.uniform(-30.0, 30.0), rng.uniform(-30.0, YR)
        if open_lawn(X, Y, m):
            spots.append((X, Y))
    return spots


for X, Y in scatter(26, 0.5):                                                       # shrubs
    r = rng.uniform(0.6, 1.0)
    K.blob('shrub', X, Y, 0.45 * r, r, 0.75)
    K.blob('shrub', X + 0.6 * r, Y - 0.3 * r, 0.3 * r, 0.7 * r, 0.75)
for X, Y in scatter(80, 0.2):                                                       # tufts of grass
    r = rng.uniform(0.25, 0.4)
    K.blob('tuft', X, Y, 0.4 * r, r, 1.0)
K.people(SPOTS_XY, PL.people_scale(), seed=415460)
K.build({'soil': M['ygSoil'], 'boulder': M['ygBoulder'], 'scrub': M['ygScrub'], 'ledge': M['ygAlcove'], 'plinth': M['ygBase'], 'wall': M['ygWall'],
         'column': M['ygColumn'], 'bracket': M['ygBracket'], 'lattice': M['ygLattice'], 'door': M['ygDoor'], 'rail': M['ygRail'], 'shrub': M['ygShrub'],
         'tuft': M['ygTuft']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('yungang')
