# Bali in the high-quality look (hq.py, parts.py, scenery.py): Garuda Wisnu Kencana, the giant statue of
# Vishnu riding Garuda on the Bukit peninsula, in metres. The statue sculpted as smooth, merged forms (metaballs):
# Garuda in front and below, his chest and haunches, the arms, the claws gripping the rock, the eagle head
# with its hooked beak, brows and eyes under its tall crown; his two wings spread wide and high in a fan of
# layered feathers, each a curved blade with its rib, the long primaries behind, the shorter rows laid over
# them; Vishnu standing on Garuda's back, turquoise with the copper's patina, in his golden skirt, sash,
# belt, necklace and armbands, four arms, the discus and conch raised, the tall crown. All on its rock, on the
# tall pedestal building in stepped tiers with their cornices, pilasters, carved panels, corner ornaments and
# front stair; the plaza round it between the park's cut limestone cliff walls, courses of sawn blocks with
# carved panels, the passages between them; trees outside; people for scale.
# Run: blender -b --factory-startup -P bali.py -- bali-1024.png 1024 bali.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood
import hq
from mathutils import Euler

setup(base=False)
S = 0.025
PL = Plan(S)
THETA = math.radians(-24.0)                     # the statue's face turned to the camera, a little to one side
TURN = Matrix.Rotation(THETA, 4, 'Z')
rng = random.Random(8104)

GOLD = material('gwkGold', '#d0a24c', 0.32, vary='#b88a3a', vary_scale=1.0 / (3.0 * S), bump=0.08, bump_scale=1.0 / (0.6 * S), metallic=0.7)
GOLD2 = material('gwkGoldDeep', '#b98a3e', 0.36, vary='#a37532', vary_scale=1.0 / (3.0 * S), bump=0.08, bump_scale=1.0 / (0.6 * S), metallic=0.7)
BRONZE = material('gwkBronze', '#966b3f', 0.4, vary='#946838', vary_scale=1.0 / (4.0 * S), bump=0.06, bump_scale=1.0 / (0.8 * S), metallic=0.6)
PATINA = material('gwkPatina', '#4f9488', 0.45, vary='#3f8077', vary_scale=1.0 / (3.0 * S), bump=0.05, bump_scale=1.0 / (0.8 * S), metallic=0.3)
DARKEYE = material('gwkEye', '#2a2420', 0.5)
ROCK = cavity(material('gwkRock', '#8e877a', 0.9, vary='#7b7468', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.5 * S)), 0.05, 0.5)
PED = cavity(ashlar('gwkPedestal', '#dcd6ca', '#c4bdb0', '#d4cdc0', 1.8, 0.9, S), 0.03, 0.55)
PTRIM = cavity(material('gwkPedTrim', '#e6e1d6', 0.7, vary='#d8d2c5', vary_scale=1.0 / (2.0 * S), bump=0.1, bump_scale=1.0 / (0.3 * S)), 0.03, 0.55)
ORN = cavity(material('gwkParas', '#77716a', 0.85, vary='#655f58', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)), 0.03, 0.5)
LIME = cavity(material('gwkLimestone', '#e3d9c1', 0.9, vary='#d2c6ab', vary_scale=1.0 / (6.0 * S), bump=0.35, bump_scale=1.0 / (0.4 * S)), 0.05, 0.5)
LIMEJ = material('gwkLimeJoint', '#b3a688', 0.95)
SHADE = material('gwkShade', '#2a2622', 0.95)
PAVE = ashlar('gwkPlaza', '#d3ccbc', '#bdb5a4', '#cbc4b3', 2.4, 2.4, S)
LAWN = material('gwkLawn', '#6f9c45', 0.9, vary='#7ca950', vary_scale=4, bump=0.3, bump_scale=200)
MATS = {'ped': PED, 'ptrim': PTRIM, 'orn': ORN, 'lime': LIME, 'limej': LIMEJ, 'shade': SHADE, 'rock': ROCK}

ZP = 25.5                                       # the pedestal's top, where the rock stands


def W(x, y, z):
    """Metres about the statue's foot (z from the plaza) to the tile."""
    return Vector((x * S, y * S, G + z * S))


# ------------------------------------------------------------------ the ground: the plaza's paving, lawn outside the cliffs
def ground_pick(z, nz, x, y):
    return 0 if math.hypot(x, y) / S < 38.5 else 1


ground_tile(lambda x, y: 0.0, [PAVE, LAWN], ground_pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the pedestal building in its stepped tiers
def rect(h):
    return [(-h, -h), (h, -h), (h, h), (-h, h)]


TIERS = ((17.0, -0.3, 7.0), (14.0, 6.9, 14.5), (11.5, 14.4, 21.0), (9.5, 20.9, ZP))
for i, (h, z0, z1) in enumerate(TIERS):
    K.box('ped', -h, -h, h, h, z0, z1)
    K.band('ptrim', rect(h), z0 + 0.25, z0 + 1.0, 0.35)                  # its plinth
    K.cornice('ptrim', rect(h), z1, out=0.9, h=1.1)
    for f in range(4):                                                    # each face: corner pilasters, carved panels between
        a = math.pi / 2 * f - math.pi / 2
        nx, ny = round(math.cos(a)), round(math.sin(a))
        px, py = nx * h, ny * h
        for s in (-1.0, 1.0):
            u = s * (h - 0.8)
            K.relief('ptrim', px - ny * u, py + nx * u, nx, ny, -0.1, 0.45, [(-0.8, z0 + 1.0), (0.8, z0 + 1.0), (0.8, z1 - 1.1), (-0.8, z1 - 1.1)])
        n = max(2, int((2 * h - 3.2) / 4.2))
        for k in range(n):
            u = -h + 1.6 + (2 * h - 3.2) * (k + 0.5) / n
            if i == 0 and f == 0 and abs(u) < 6.0:
                continue                                                  # the front stair runs there
            x, y = px - ny * u, py + nx * u
            pw, ph = (2 * h - 3.2) / n - 1.0, z1 - z0 - 3.0
            K.relief('ptrim', x, y, nx, ny, -0.1, 0.35, [(uu, z0 + 1.4 + v) for uu, v in K.arch_band(pw, ph, pw - 0.6, ph - 0.4, 'rect')])
            K.relief('ptrim', x, y, nx, ny, -0.1, 0.38, [(-pw / 2, z0 + 1.25), (pw / 2, z0 + 1.25), (pw / 2, z0 + 1.55), (-pw / 2, z0 + 1.55)])
            cz = z0 + 1.4 + ph / 2 - 0.2                                  # a carved lozenge of dark stone in the panel
            K.relief('orn', x, y, nx, ny, -0.1, 0.5, [(0.0, cz - ph * 0.3), (pw * 0.28, cz), (0.0, cz + ph * 0.3), (-pw * 0.28, cz)])
    for sx in (-1.0, 1.0):                                                # the corner ornaments (karang) on the cornice
        for sy in (-1.0, 1.0):
            K.blob('orn', sx * (h + 0.3), sy * (h + 0.3), z1 + 0.9, 0.9, 1.4)
            K.blob('orn', sx * (h + 0.3), sy * (h + 0.3), z1 + 1.9, 0.55, 1.3)
# the front stair to the first tier, its cheeks stepped beside it
STEPS = 14
for k in range(STEPS):
    y0 = -17.0 - 5.0 + 5.0 * k / STEPS
    z = 7.0 * (k + 1) / STEPS + 0.03
    K.box('ptrim', -5.0, y0, 5.0, -16.9, -0.3, z)
    K.box('ptrim', -5.05, y0 - 0.06, 5.05, y0 + 0.18, z - 0.1, z + 0.04)
for s in (-1.0, 1.0):
    for k in range(5):
        y0 = -22.0 + 1.0 * k
        K.box('ped', s * 5.0, y0, s * 6.2, -16.9, -0.3, 1.8 + 1.4 * k)
        K.box('ptrim', s * 4.9, y0 - 0.1, s * 6.3, y0 + 1.0, 1.7 + 1.4 * k, 2.0 + 1.4 * k)
# the rock on the summit
ROCKS = [((0.0, 1.0, ZP + 2.0), (10.0, 9.0, 3.2), 0.0), ((-4.0, -2.5, ZP + 3.6), (5.0, 4.0, 3.0), 20.0), ((4.5, -1.5, ZP + 3.8), (5.0, 4.5, 3.0), -15.0),
         ((0.0, 4.5, ZP + 4.2), (6.0, 4.0, 3.4), 0.0), ((-6.5, 3.0, ZP + 2.6), (3.5, 3.0, 2.2), 0.0), ((6.0, 4.0, ZP + 2.8), (3.5, 3.0, 2.4), 0.0)]


# ------------------------------------------------------------------ sculpted forms: metaballs, each family one smooth surface
def mball(name, mat, parts, res=0.35):
    """A smooth merged form from ('ell', centre, (a, b, c) semi-axes in metres, turn) and ('limb', p0, p1, r)."""
    mb = bpy.data.metaballs.new(name)
    mb.render_resolution = res * S
    mb.resolution = res * S * 2
    for p in parts:
        e = mb.elements.new()
        e.type = 'ELLIPSOID'
        if p[0] == 'ell':
            _, c, (a, b, cz), turn = p
            m = min(a, b, cz)
            e.co = W(*c)
            e.radius = m * S / 0.574
            e.size_x, e.size_y, e.size_z = a / m, b / m, cz / m
            e.rotation = Euler((0.0, 0.0, math.radians(turn))).to_quaternion() if not isinstance(turn, tuple) else Euler(tuple(math.radians(t) for t in turn)).to_quaternion()
        else:
            _, p0, p1, r = p
            v0, v1 = Vector(p0), Vector(p1)
            L = (v1 - v0).length
            e.co = W(*((v0 + v1) / 2))
            e.radius = r * S / 0.574
            e.size_x, e.size_y, e.size_z = (L / 2 + r * 0.5) / r, 1.0, 1.0
            e.rotation = Vector((1.0, 0.0, 0.0)).rotation_difference((v1 - v0).normalized())
    mb.materials.append(mat)
    ob = bpy.data.objects.new(name, mb)
    hq.COL.objects.link(ob)
    return ob


mball('gwkRockForm', ROCK, [('ell', c, ax, t) for c, ax, t in ROCKS], res=0.5)

# Garuda: haunches, chest, arms, legs and claws, neck and head
ZG = ZP + 5.0
GARUDA = [('ell', (0.0, 2.5, ZG + 4.5), (6.0, 5.5, 5.0), 0.0),                     # haunches
          ('ell', (0.0, -3.2, ZG + 9.0), (4.2, 3.2, 4.0), 0.0),                     # belly
          ('ell', (0.0, -0.5, ZG + 14.0), (6.4, 5.0, 7.5), (-12.0, 0.0, 0.0)),      # chest
          ('limb', (0.0, -2.0, ZG + 20.5), (0.0, -5.0, ZG + 24.5), 2.6)]            # neck
for s in (-1.0, 1.0):
    GARUDA += [('ell', (s * 2.7, -4.4, ZG + 16.5), (3.2, 2.0, 2.6), 0.0),             # the breast's muscles
               ('limb', (s * 4.5, 0.5, ZG + 4.5), (s * 6.5, -5.5, ZG + 3.5), 2.4),    # thigh
               ('limb', (s * 6.5, -5.5, ZG + 3.5), (s * 5.8, -6.2, ZG - 1.6), 1.5),   # shank
               ('limb', (s * 6.8, -1.0, ZG + 18.0), (s * 11.0, -3.5, ZG + 14.0), 1.9),  # upper arm
               ('limb', (s * 11.0, -3.5, ZG + 14.0), (s * 9.5, -8.5, ZG + 12.5), 1.5),  # forearm
               ('ell', (s * 9.2, -9.4, ZG + 12.3), (1.5, 1.4, 1.2), 0.0)]               # fist
    for k in (-1.0, 0.0, 1.0):                                                      # the claws gripping the rock
        GARUDA.append(('limb', (s * 5.8 + k * 0.9, -6.6, ZG - 2.2), (s * 5.8 + k * 1.4, -8.8, ZG - 3.2), 0.55))
mball('gwkGaruda', BRONZE, GARUDA)
GGOLD = [('ell', (0.0, -3.0, ZG + 7.2), (5.0, 4.0, 0.8), 0.0)]                     # his belt
for k in range(16):                                                                # the jewelled collar about his neck
    a = 2 * math.pi * k / 16
    GGOLD.append(('ell', (4.4 * math.cos(a), -2.0 + 3.6 * math.sin(a), ZG + 20.0 - 0.8 * math.sin(a)), (0.9, 0.9, 0.7), 0.0))
for s in (-1.0, 1.0):
    GGOLD += [('ell', (s * 8.9, -2.2, ZG + 16.0), (1.3, 1.6, 0.6), (0.0, s * 45.0, 0.0)),     # armbands
              ('ell', (s * 10.2, -6.6, ZG + 13.2), (1.0, 1.3, 0.5), (0.0, 0.0, 0.0)),          # wristbands
              ('ell', (s * 6.0, -6.0, ZG + 0.2), (1.2, 1.2, 0.45), 0.0)]                       # anklets
mball('gwkGarudaGold', GOLD, GGOLD, res=0.25)
HEAD = [('ell', (0.0, -6.2, ZG + 27.2), (5.2, 5.0, 5.0), 0.0),                      # the head
        ('ell', (0.0, -9.2, ZG + 25.4), (3.2, 2.4, 2.4), 0.0)]                       # the cheeks and jaw
mball('gwkGarudaHead', BRONZE, HEAD)
BEAK = [('limb', (0.0, -9.5, ZG + 27.4), (0.0, -15.5, ZG + 26.0), 1.8),              # the upper beak, hooked
        ('limb', (0.0, -15.5, ZG + 26.0), (0.0, -16.4, ZG + 23.4), 1.0),
        ('limb', (0.0, -10.0, ZG + 23.6), (0.0, -13.6, ZG + 22.4), 1.0)]                # the lower, the mouth open between
mball('gwkBeak', GOLD, BEAK, res=0.22)
BROWS = []
for s in (-1.0, 1.0):
    BROWS += [('limb', (s * 0.8, -10.2, ZG + 30.6), (s * 4.0, -8.6, ZG + 31.2), 0.9),           # the brow
              ('ell', (s * 2.4, -9.7, ZG + 28.6), (1.6, 0.6, 1.6), 0.0)]                         # the ring round the eye
mball('gwkBrows', GOLD, BROWS, res=0.22)
K.blob('shade', 0.0, -11.8, ZG + 24.1, 1.0)                                          # the open mouth
for s in (-1.0, 1.0):
    K.blob('eye', s * 2.4, -10.2, ZG + 28.6, 1.1)


# Garuda's crown: tiers rising to a point, the flames standing round it, the ear ornaments
CROWN_Z = ZG + 30.2
lathe('gwkGarudaCrown', GOLD, [(4.4 * S, 0.0), (4.6 * S, 0.9 * S), (3.9 * S, 1.1 * S), (4.1 * S, 2.6 * S), (3.3 * S, 2.9 * S), (3.5 * S, 4.6 * S),
                                (2.5 * S, 5.0 * S), (2.6 * S, 6.6 * S), (1.5 * S, 7.2 * S), (0.6 * S, 9.6 * S), (0.0, 10.6 * S)],
      W(0.0, -6.0, CROWN_Z), segs=24, smooth=True)

# ------------------------------------------------------------------ the feathers: blades with a rib, in fans and layers
FEATHER_BM = {'gold': bmesh.new(), 'gold2': bmesh.new()}


def blade(bm, root, d, n, L, Wd, T, curl, rib=True):
    """A feather from root along d, its face to n: widest past its middle, a rounded point, curling back by
    `curl` metres at its tip, a rib standing on its face."""
    side = d.cross(n).normalized()
    rows = []
    for i in range(12):
        t = i / 11
        w = Wd / 2 * (0.5 + 0.5 * math.sin(math.pi * min(1.0, t * 0.85))) * max(0.06, (1.0 - t ** 3.5)) ** 0.5
        c = root + d * (L * t) - n * (curl * t * t)
        th = T * (1.0 - 0.6 * t) / 2
        rows.append([bm.verts.new(W(*(c + side * w + n * th))), bm.verts.new(W(*(c - side * w + n * th))),
                     bm.verts.new(W(*(c - side * w - n * th))), bm.verts.new(W(*(c + side * w - n * th)))])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    if rib:
        rr = []
        for i in range(8):
            t = 0.02 + 0.8 * i / 7
            c = root + d * (L * t) - n * (curl * t * t)
            th = T * (1.0 - 0.6 * t) / 2
            w = Wd * 0.05
            rr.append([bm.verts.new(W(*(c + side * w + n * th * 0.5))), bm.verts.new(W(*(c - side * w + n * th * 0.5))),
                       bm.verts.new(W(*(c - side * w + n * (th + T * 0.55)))), bm.verts.new(W(*(c + side * w + n * (th + T * 0.55))))])
        for a, b in zip(rr, rr[1:]):
            for k in range(4):
                j = (k + 1) % 4
                bm.faces.new((a[k], a[j], b[j], b[k]))
        bm.faces.new(list(reversed(rr[0])))
        bm.faces.new(rr[-1])


FRONT = Vector((0.0, -1.0, 0.0))
LAYERS = ((10, 4.0, 72.0, 21.0, 7.0, 3.4, 4.0, 0.0, 'gold2'),          # the long primaries, behind
          (9, 8.0, 68.0, 14.0, 5.0, 3.2, 3.4, 0.9, 'gold'),
          (8, 12.0, 64.0, 8.5, 3.0, 2.9, 2.8, 1.8, 'gold2'),
          (6, 18.0, 58.0, 4.6, 1.2, 2.5, 2.3, 2.6, 'gold'))             # the coverts over the wing's root, in front
for s in (-1.0, 1.0):
    shoulder = Vector((s * 6.5, 3.5, ZG + 19.0))
    for n_, a0, a1, L0, Lv, Wd, r0, fwd, role in LAYERS:
        for k in range(n_):
            t = k / (n_ - 1)
            a = math.radians(a0 + (a1 - a0) * t)
            d = Vector((s * math.cos(a), 0.28 * math.cos(a), math.sin(a))).normalized()       # swept a little back as it spreads
            nrm = (FRONT - d * FRONT.dot(d)).normalized()
            L = L0 + Lv * math.sin(math.pi * t)
            root = shoulder + d * r0 + nrm * fwd
            blade(FEATHER_BM[role], root, d, nrm, L, Wd, 0.55, 1.2 + 0.05 * L)
    # the wing's arm, the bone the feathers spring from
    mball(f'gwkWingArm{int(s)}', GOLD, [('limb', (s * 4.5, 2.0, ZG + 17.0), (s * 10.5, 3.8, ZG + 21.0), 2.0),
                                         ('limb', (s * 10.5, 3.8, ZG + 21.0), (s * 13.0, 3.2, ZG + 27.5), 1.6)], res=0.3)
for s in (-1.0, 1.0):
    for k, a in enumerate((25.0, 50.0, 75.0)):                                     # the flaring ornaments at Garuda's ears
        d = Vector((s * math.cos(math.radians(a)), 0.15, math.sin(math.radians(a)))).normalized()
        nrm = (FRONT - d * FRONT.dot(d)).normalized()
        blade(FEATHER_BM['gold'], Vector((s * 4.2, -6.8, ZG + 27.5)) + d * 0.5, d, nrm, 6.5 - 1.2 * k, 2.4, 0.5, 0.6)
finish('gwkFeathers', FEATHER_BM['gold'], GOLD, smooth_all=True)
finish('gwkFeathersDeep', FEATHER_BM['gold2'], GOLD2, smooth_all=True)

# ------------------------------------------------------------------ Vishnu standing on Garuda's back
ZV = ZG + 20.5                                  # his feet
VY = 4.0
VISHNU = [('ell', (0.0, VY, ZV + 25.0), (5.0, 3.2, 5.4), 0.0),                     # chest
          ('ell', (0.0, VY + 0.2, ZV + 19.6), (3.8, 2.7, 3.2), 0.0),               # waist
          ('limb', (0.0, VY, ZV + 29.5), (0.0, VY, ZV + 31.6), 1.6),                 # neck
          ('ell', (0.0, VY - 0.3, ZV + 33.8), (2.6, 2.7, 3.3), 0.0),                # head
          ('ell', (0.0, VY - 3.0, ZV + 33.5), (0.5, 0.8, 0.9), 0.0)]                # nose
for s in (-1.0, 1.0):
    VISHNU += [('ell', (s * 5.4, VY, ZV + 28.0), (2.3, 2.1, 2.1), 0.0),                       # shoulder
               ('limb', (s * 5.8, VY, ZV + 28.4), (s * 9.0, VY - 0.8, ZV + 32.0), 1.6),       # upper arm, raised
               ('limb', (s * 9.0, VY - 0.8, ZV + 32.0), (s * 9.4, VY - 1.4, ZV + 37.0), 1.3),  # forearm
               ('ell', (s * 9.5, VY - 1.5, ZV + 38.0), (1.1, 0.9, 1.3), 0.0),                 # hand
               ('limb', (s * 5.2, VY, ZV + 26.8), (s * 7.4, VY - 1.5, ZV + 21.8), 1.5),      # lower arm, the upper part
               ('limb', (s * 7.4, VY - 1.5, ZV + 21.8), (s * 7.0, VY - 4.2, ZV + 18.4), 1.25),  # forearm forward
               ('ell', (s * 6.9, VY - 4.8, ZV + 17.8), (0.9, 1.0, 0.8), 0.0),                 # hand
               ('limb', (s * 1.8, VY, ZV + 1.2), (s * 1.9, VY, ZV + 9.0), 1.25),              # shin
               ('ell', (s * 1.9, VY - 1.3, ZV + 0.6), (0.9, 1.9, 0.6), 0.0)]                  # foot
mball('gwkVishnu', PATINA, VISHNU, res=0.25)
SKIRT = [('ell', (0.0, VY, ZV + 14.0), (4.6, 3.3, 6.5), 0.0),                        # the skirt over the hips and thighs
         ('ell', (0.0, VY - 0.4, ZV + 8.5), (3.9, 2.9, 3.4), 0.0),
         ('ell', (0.0, VY - 0.9, ZV + 11.0), (1.4, 1.0, 6.2), 0.0)]                  # the sash hanging in front
for s in (-1.0, 1.0):
    SKIRT += [('limb', (s * 4.3, VY + 0.3, ZV + 17.5), (s * 6.0, VY + 0.6, ZV + 5.0), 0.7)]   # the scarf's ends falling at his sides
mball('gwkSkirt', GOLD, SKIRT, res=0.25)
JEWELS = []
for k in range(12):                                                                # the broad collar over the chest
    a = math.pi * (0.08 + 0.84 * k / 11)
    JEWELS.append(('ell', (-3.7 * math.cos(a), VY - 3.1 * math.sin(a) - 0.6, ZV + 27.8 - 2.4 * math.sin(a)), (1.0, 0.7, 0.85), 0.0))
for s in (-1.0, 1.0):
    JEWELS += [('ell', (s * 7.4, VY - 0.4, ZV + 30.2), (1.0, 1.0, 0.5), (0.0, s * 40.0, 0.0)),     # armbands
               ('ell', (s * 9.3, VY - 1.2, ZV + 35.6), (0.9, 0.9, 0.4), 0.0),                       # bracelets
               ('ell', (s * 2.4, VY - 0.3, ZV + 33.2), (0.5, 0.5, 1.1), 0.0)]                       # ear ornaments
JEWELS += [('ell', (0.0, VY, ZV + 20.8), (4.2, 3.1, 0.7), 0.0)]                     # the belt
mball('gwkJewels', GOLD, JEWELS, res=0.2)
for s in (-1.0, 1.0):
    K.blob('eye', s * 1.0, VY - 2.75, ZV + 34.5, 0.38)
# his crown, tall and tiered, and the discus and conch he holds up
lathe('gwkVishnuCrown', GOLD, [(2.3 * S, 0.0), (2.5 * S, 0.8 * S), (2.1 * S, 1.0 * S), (2.2 * S, 2.6 * S), (1.7 * S, 2.9 * S), (1.8 * S, 4.4 * S),
                                (1.25 * S, 4.8 * S), (1.3 * S, 6.0 * S), (0.7 * S, 6.6 * S), (0.3 * S, 8.4 * S), (0.0, 9.0 * S)],
      W(0.0, VY - 0.2, ZV + 35.6), segs=24, smooth=True)
disc = Matrix.Translation(W(10.0, VY - 1.6, ZV + 40.6)) @ Matrix.Rotation(math.radians(90.0), 4, 'X')
cylinder('gwkDiscus', GOLD, 2.3 * S, 0.5 * S, (0.0, 0.0, 0.0), segs=32, matrix=disc)
cylinder('gwkDiscusHub', GOLD2, 0.9 * S, 0.9 * S, (0.0, 0.0, 0.0), segs=16, matrix=disc)
mball('gwkConch', GOLD, [('ell', (-9.9, VY - 1.6, ZV + 40.2), (1.3, 1.1, 2.1), (0.0, -20.0, 0.0)),
                         ('ell', (-9.6, VY - 1.6, ZV + 42.2), (0.6, 0.6, 1.0), 0.0)], res=0.2)

# ------------------------------------------------------------------ the limestone cliffs round the plaza, sawn in courses, carved
R0, R1 = 40.5, 46.5
SEG = 12.0                                       # degrees each block of cliff spans
a = 18.0
while a < 162.0:
    if any(abs(a + SEG / 2 - g) < SEG / 2 + 1.0 for g in (54.0, 126.0)):      # the passages through
        a += SEG
        continue
    top = rng.uniform(15.0, 22.0)
    a0, a1 = math.radians(a + 0.4), math.radians(a + SEG - 0.4)
    z, c = -0.5, 0
    while z < top - 0.5:
        z1 = min(top, z + 3.4)
        jut = rng.uniform(-0.3, 0.35)
        pts = [(math.cos(a0 + (a1 - a0) * i / 6) * (R0 - jut), math.sin(a0 + (a1 - a0) * i / 6) * (R0 - jut)) for i in range(7)]
        pts += [(math.cos(a1 - (a1 - a0) * i / 6) * R1, math.sin(a1 - (a1 - a0) * i / 6) * R1) for i in range(7)]
        last = z1 >= top - 0.01
        K.solid('lime', pts, z, z1 if last else z1 - 0.32)                # a sawn course, the joint below the next set in
        if last:
            break
        ins = [(math.cos(a0 + (a1 - a0) * i / 6) * (R0 + 0.45), math.sin(a0 + (a1 - a0) * i / 6) * (R0 + 0.45)) for i in range(7)]
        ins += [(math.cos(a1 - (a1 - a0) * i / 6) * (R1 - 0.4), math.sin(a1 - (a1 - a0) * i / 6) * (R1 - 0.4)) for i in range(7)]
        K.solid('limej', ins, z1 - 0.34, z1 + 0.02)
        z, c = z1, c + 1
    am = (a0 + a1) / 2
    if rng.random() < 0.6:                                                # a carved panel on its face to the plaza
        nx, ny = -math.cos(am), -math.sin(am)
        px, py = math.cos(am) * (R0 - 0.3), math.sin(am) * (R0 - 0.3)
        pw, z0 = 2 * R0 * math.sin((a1 - a0) / 2) - 2.4, rng.uniform(3.5, 5.0)
        ph = min(top - z0 - 3.5, 10.0)
        K.relief('lime', px, py, nx, ny, -0.2, 0.7, [(uu, z0 + v) for uu, v in K.arch_band(pw, ph, pw - 1.0, ph - 0.8, 'rect')])
        for fx in (-0.25, 0.0, 0.25):                                     # figures standing out in it
            u = fx * pw
            K.relief('lime', px, py, nx, ny, -0.2, 0.9, [(u - 0.8, z0 + 0.6), (u + 0.8, z0 + 0.6), (u + 0.6, z0 + ph * 0.62), (u - 0.6, z0 + ph * 0.62)])
            K.blob('lime', px - ny * u + nx * 0.8, py + nx * u + ny * 0.8, z0 + ph * 0.7, 0.75)
    a += SEG

K.build({**MATS, 'eye': DARKEYE}, 'gwk')
KP = Kit(PL)
KP.people([(-12.0, -26.0), (-9.5, -27.5), (8.0, -25.0), (11.0, -29.0), (2.0, -34.0), (-22.0, -12.0), (24.0, -8.0), (20.0, 14.0),
           (-1.5, -19.0, 3.5), (1.5, -18.0, 4.5), (-7.0, -15.2, 7.0), (9.0, -15.2, 7.0)], PL.people_scale(1.6), seed=8104)
for ob in set(bpy.data.objects) - BEFORE:
    if ob.type in ('MESH', 'CURVE', 'META'):
        ob.matrix_world = TURN @ ob.matrix_world


# ------------------------------------------------------------------ trees outside the cliffs, at the back and sides
def outside(x, y):
    X, Y = x / S, y / S
    c, s_ = math.cos(-THETA), math.sin(-THETA)
    lx, ly = X * c - Y * s_, X * s_ + Y * c
    return (math.hypot(lx, ly) - 48.5) / 5.0 if ly > -22.0 else -1.0


wood(area=outside, kind='broadleaf', size=3.2 * S, density=1.2, cap=140, seed=81, colours=('#3f7a32', '#4b8a3a', '#356a2b'),
     edge=0.2, gaps=0.05)
render('bali')
