# The Alamo in the high-quality look (hq.py, parts.py), laid out in metres. The mission church's weathered
# limestone front: its two storeys of engaged columns on pedestals and pilasters, the empty shell-hooded
# niches between them, the round-arched doorway in its carved surround with its keystone, the carved choir
# window over it, the cornices, and the famous hump of its parapet with the scrolls at its shoulders; the
# stone patched and streaked with age. Behind, the thick rubble walls of the tower bases, nave, sacristy and
# transept under low roofs. Beside it, the Long Barrack and the low wall with its gate into the convento
# courtyard. In front, Alamo Plaza's paving with the Cenotaph, the tall white Spirit of Sacrifice on its
# stepped granite base, lamps and crowds of visitors. To the side and behind, the Alamo gardens: lawns,
# gravel walks, shrub beds, the stone-lined acequia, and live oaks grouped round them.
# Run: blender -b --factory-startup -P alamo.py -- alamo-1024.png 1024 alamo.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1836)
PL = Plan(0.046, origin=(0.0, 0.0))
S = PL.S
K = Kit(PL)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


# the plan's own frame: u along the church's front (to the right seen from the plaza), v back into the church
TH = math.radians(32.0)
UX, UY = xy(math.cos(TH), -math.sin(TH))
VX, VY = -UY, UX
OX, OY = xy(0.0, -13.0)                        # the front's middle
ANGU = math.atan2(UY, UX)
FN = (-VX, -VY)                                # the front's outward normal, to the plaza


def P2(u, v):
    return OX + u * UX + v * VX, OY + u * UY + v * VY


def local(x, y):
    dx, dy = x - OX, y - OY
    return dx * UX + dy * UY, dx * VX + dy * VY


def seg_dist(u, v, a, b):
    au, av = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * au + (v - a[1]) * av) / (au * au + av * av)))
    return math.hypot(u - a[0] - t * au, v - a[1] - t * av)


def poly_dist(u, v, pts):
    return min(seg_dist(u, v, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


# ------------------------------------------------------------------ materials
M['alFacade'] = ashlar('alFacade', '#d0c3a3', '#bdaf90', '#c3b594', 0.9, 0.45, S)
M['alRubble'] = rubble('alRubble', '#c8b893', '#a39573', 0.55, 0.3, S, vary='#b6a682')
M['alTrim'] = material('alTrim', '#ddd2b6', 0.8, vary='#cfc3a5', vary_scale=1.0 / (1.5 * S), bump=0.2, bump_scale=1.0 / (0.2 * S))
M['alCarve'] = material('alCarve', '#d4c7a7', 0.85, vary='#bfb192', vary_scale=1.0 / (0.4 * S), bump=0.8, bump_scale=1.0 / (0.08 * S))
M['alNiche'] = material('alNiche', '#9a8d72', 0.9, vary='#8c7f66', vary_scale=1.0 / (0.6 * S))
M['alDoor'] = material('alDoor', '#5a4330', 0.8, vary='#4c3828', vary_scale=1.0 / (0.3 * S))
M['alGlass'] = material('alGlass', '#3b4044', 0.35, coat=0.3)
M['alPatchL'] = material('alPatchL', '#e0d6bd', 0.85, vary='#d6cbb0', vary_scale=1.0 / (0.5 * S))
M['alPatchD'] = material('alPatchD', '#a69879', 0.9, vary='#988a6d', vary_scale=1.0 / (0.4 * S))
M['alRoof'] = material('alRoof', '#a29c90', 0.7, vary='#968f83', vary_scale=1.0 / (3.0 * S), metallic=0.2)
M['alRib'] = material('alRib', '#b6b0a4', 0.6, metallic=0.3)
M['alFlat'] = material('alFlat', '#8f877a', 0.9, vary='#847c70', vary_scale=1.0 / (2.0 * S))
M['alPlaza'] = ashlar('alPlaza', '#cbbfa7', '#c0b39a', '#c4b79d', 2.2, 1.3, S)
M['alLawn'] = material('alLawn', '#6d9643', 0.9, vary='#5d863a', vary_scale=1.0 / (2.5 * S), bump=0.6, bump_scale=1.0 / (0.1 * S))
M['alGravel'] = material('alGravel', '#cdb991', 0.95, vary='#bea980', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.06 * S))
M['alBed'] = material('alBed', '#5e4b37', 0.95, vary='#52412f', vary_scale=1.0 / (0.8 * S), bump=0.5, bump_scale=1.0 / (0.1 * S))
M['alOak'] = material('alOak', '#3e5f2e', 0.85, vary='#4c6e36', vary_scale=1.0 / (2.0 * S), bump=0.4, bump_scale=1.0 / (0.4 * S))
M['alBark'] = material('alBark', '#4e4236', 0.9)
M['alShrub'] = material('alShrub', '#57803a', 0.85, vary='#4a7032', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.2 * S))
M['alFlower'] = material('alFlower', '#c9a43c', 0.8, vary='#b8902f', vary_scale=1.0 / (0.6 * S))
M['alWater'] = material('alWater', '#3e6a61', 0.3)
M['alMarble'] = material('alMarble', '#e9e6dd', 0.6, vary='#dcd8cc', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.3 * S))
M['alRelief'] = material('alRelief', '#cdc7b9', 0.7, vary='#cfcabf', vary_scale=1.0 / (0.3 * S), bump=0.9, bump_scale=1.0 / (0.1 * S))
M['alGranite'] = material('alGranite', '#9d9890', 0.6, vary='#8e8981', vary_scale=1.0 / (0.5 * S), bump=0.2, bump_scale=1.0 / (0.1 * S))
M['alIron'] = material('alIron', '#2e2e2c', 0.5, metallic=0.6)
M['alLampGlass'] = material('alLampGlass', '#f1e7c8', 0.4)


# ------------------------------------------------------------------ the ground: plaza paving in front, lawns and walks in the gardens and courtyard
ACEQUIA = [(-6.0, 36.0), (4.0, 37.5), (12.0, 33.0), (17.0, 25.0), (19.5, 16.0), (18.0, 8.0), (22.5, 4.5)]
WALKS = [[(17.5, -6.0), (17.5, 2.0), (14.0, 9.0), (14.5, 18.0), (11.0, 27.0), (3.0, 32.5), (-7.0, 33.0), (-14.0, 27.0), (-19.0, 19.0), (-24.0, 13.0)],
         [(-12.6, -1.0), (-12.6, 5.0), (-18.0, 9.5), (-24.0, 13.0), (-28.0, 8.0)]]


def in_garden(u, v):
    return (u > 10.5 and v > -5.0) or (u > 6.0 and v > 1.8) or v > 31.0 or (u < -6.0 and v > 1.0) or (u < -15.5 and v > -8.0)


def acq_dist(u, v):
    return poly_dist(u, v, ACEQUIA)


def H(u, v):
    if not in_garden(u, v):
        return 0.0
    z = 0.12 + 0.05 * nz(u * 0.15, v * 0.15, 1.3)
    a = acq_dist(u, v)
    z -= 0.8 * (1.0 - min(1.0, max(0.0, (a - 0.45) / 0.35)))
    return z * (1.0 - sst(PL.reach - 3.5, PL.reach - 0.6, PL.r(*P2(u, v))))     # eased to the turf's top before the rim


def kind(u, v):
    if not in_garden(u, v):
        return 'plaza'
    if acq_dist(u, v) < 1.0:
        return 'bed'
    if min(poly_dist(u, v, w) for w in WALKS) < 1.2 + 0.15 * nz(u * 0.4, v * 0.4, 2.0):
        return 'gravel'
    if nz(u * 0.12, v * 0.12, 4.0) > 0.12 and PL.r(*P2(u, v)) < PL.reach - 2.0:   # no bare beds at the rim: the lawn wraps over the edge
        return 'bed'
    return 'lawn'


KINDS = ['plaza', 'lawn', 'gravel', 'bed']
MATS = [M['alPlaza'], M['alLawn'], M['alGravel'], M['alBed']]
ground_tile(lambda x, y: H(*local(x / S, y / S)) * S, MATS, lambda z, nzv, x, y: KINDS.index(kind(*local(x / S, y / S))),
            rings=220, segs=760)


# ------------------------------------------------------------------ helpers in the plan's frame
def lb(role, u0, u1, v0, v1, z0, z1):
    K.solid(role, [P2(u0, v0), P2(u1, v0), P2(u1, v1), P2(u0, v1)], z0, z1)


def front(role, prof, d0, d1, v=0.0):
    """A shape on the church's front, as (u, z) points, standing out from d0 to d1 metres."""
    K.relief(role, *P2(0.0, v), *FN, d0, d1, prof)


def rect(u0, u1, z0, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def roofed(u0, u1, v0, v1, z):
    """A flat roof behind a parapet on a block whose top is at z."""
    lb('flat', u0 + 0.35, u1 - 0.35, v0 + 0.35, v1 - 0.35, z, z + 0.05)
    for a0, a1, b0, b1 in ((u0, u1, v0, v0 + 0.35), (u0, u1, v1 - 0.35, v1), (u0, u0 + 0.35, v0, v1), (u1 - 0.35, u1, v0, v1)):
        lb('trim', a0, a1, b0, b1, z, z + 0.55)


def gable_v(u0, u1, v0, v1, z0, z1, ribs):
    """A low roof along v, its ridge at z1, ribs of its standing seams running down each slope."""
    bm = K.bm('roof')
    prof = [(u0, z0 - 0.1), (u0, z0), (0.5 * (u0 + u1), z1), (u1, z0), (u1, z0 - 0.1)]
    add_prism(bm, [bm.verts.new(PL.p(*P2(u, v0), z)) for u, z in prof], [bm.verts.new(PL.p(*P2(u, v1), z)) for u, z in prof])
    um = 0.5 * (u0 + u1)
    for k in range(ribs):
        v = v0 + (k + 0.5) * (v1 - v0) / ribs
        for ue in (u0, u1):
            b = K.bm('rib')
            ring0 = [b.verts.new(PL.p(*P2(ue, v + dv), z0 + dz)) for dv, dz in ((-0.05, 0.0), (0.05, 0.0), (0.05, 0.09), (-0.05, 0.09))]
            ring1 = [b.verts.new(PL.p(*P2(um, v + dv), z1 + dz)) for dv, dz in ((-0.05, 0.0), (0.05, 0.0), (0.05, 0.09), (-0.05, 0.09))]
            add_prism(b, ring0, ring1)


def gable_u(u0, u1, v0, v1, z0, z1, ribs):
    """A low roof along u, its ridge at z1."""
    bm = K.bm('roof')
    vm = 0.5 * (v0 + v1)
    prof = [(v0, z0 - 0.1), (v0, z0), (vm, z1), (v1, z0), (v1, z0 - 0.1)]
    add_prism(bm, [bm.verts.new(PL.p(*P2(u0, v), z)) for v, z in prof], [bm.verts.new(PL.p(*P2(u1, v), z)) for v, z in prof])
    for k in range(ribs):
        u = u0 + (k + 0.5) * (u1 - u0) / ribs
        for ve in (v0, v1):
            b = K.bm('rib')
            ring0 = [b.verts.new(PL.p(*P2(u + du, ve), z0 + dz)) for du, dz in ((-0.05, 0.0), (0.05, 0.0), (0.05, 0.09), (-0.05, 0.09))]
            ring1 = [b.verts.new(PL.p(*P2(u + du, vm), z1 + dz)) for du, dz in ((-0.05, 0.0), (0.05, 0.0), (0.05, 0.09), (-0.05, 0.09))]
            add_prism(b, ring0, ring1)


# ------------------------------------------------------------------ the church's front
W2 = 9.6
lb('facade', -W2, W2, 0.0, 1.8, -0.4, 9.3)
front('trim', rect(-W2 - 0.1, W2 + 0.1, -0.4, 0.55), -0.2, 0.22)                     # the base course
for z0, z1, out in ((4.55, 4.85, 0.42), (4.85, 5.1, 0.3), (5.1, 5.5, 0.72)):           # the entablature between the storeys
    front('trim', rect(-W2 - 0.15, W2 + 0.15, z0, z1), -0.2, out)
for z0, z1, out in ((8.6, 8.85, 0.38), (8.85, 9.3, 0.62)):                             # the top cornice
    front('trim', rect(-W2 - 0.15, W2 + 0.15, z0, z1), -0.2, out)
CU = (-5.15, -2.65, 2.65, 5.15)
for k, u in enumerate(CU):                                                             # the lower storey's engaged columns on their pedestals
    front('trim', rect(u - 0.55, u + 0.55, -0.4, 1.15), -0.2, 0.62)
    front('trim', rect(u - 0.62, u + 0.62, 1.0, 1.15), -0.2, 0.7)
    x, y = P2(u, -0.15)
    r = 0.34
    lathe(f'colLow{k}', M['alTrim'], [(p * S, q * S) for p, q in ((0.0, 0.0), (r * 1.3, 0.0), (r * 1.3, 0.14), (r * 1.1, 0.28), (r, 0.38), (r * 0.88, 3.05),
                                                                   (r * 1.0, 3.12), (r * 1.4, 3.42), (0.0, 3.42))], PL.p(x, y, 1.15), segs=20)
    front('trim', rect(u - 0.58, u + 0.58, 4.4, 4.58), -0.2, 0.7)
    front('trim', rect(u - 0.42, u + 0.42, 5.5, 5.9), -0.2, 0.45)                     # the upper storey's pilasters, their bases and capitals
    front('trim', rect(u - 0.3, u + 0.3, 5.9, 8.25), -0.2, 0.32)
    front('carve', rect(u - 0.45, u + 0.45, 8.25, 8.6), -0.2, 0.42)
for side in (-1, 1):                                                                   # the niches, shell-hooded, on their corbels
    u = side * 3.9
    for z, w, h in ((1.45, 1.0, 2.55), (6.15, 0.9, 1.95)):
        K.window(*P2(u, 0.0), z, w, h, *FN, shape='round', frame='trim', glass='niche', sill=False, bars=False, depth=0.36)
        front('carve', [(u + 0.62 * math.cos(math.pi * q / 10), z + h - w / 2 + 0.25 + 0.62 * math.sin(math.pi * q / 10)) for q in range(11)]
              + [(u - 0.4, z + h - w / 2 + 0.25)], -0.2, 0.3)
        front('carve', [(u - 0.5, z - 0.35), (u + 0.5, z - 0.35), (u + 0.35, z - 0.05), (u - 0.35, z - 0.05)], -0.2, 0.34)
K.portal(*P2(0.0, 0.0), 0.0, 3.0, 4.3, *FN, orders=2, shape='round', frame='carve', inner='trim', door='door', step=0.38)
front('carve', [(-0.35, 4.6), (0.35, 4.6), (0.45, 5.3), (-0.45, 5.3)], -0.2, 1.05)          # the keystone
K.window(*P2(0.0, 0.0), 5.95, 1.45, 2.15, *FN, shape='round', frame='carve', glass='glass', sill=True, bars=False, depth=0.4)
front('carve', [(u, 5.75 + z) for u, z in K.arch_band(2.6, 3.0, 2.0, 2.6, 'round')], -0.2, 0.32)
for side in (-1, 1):                                                                   # little carved scrolls beside the choir window
    front('carve', [(side * (1.35 + 0.28 * math.cos(math.pi * q / 6)), 6.4 + 0.5 * math.sin(math.pi * q / 6)) for q in range(-6, 7)], -0.2, 0.25)
# the hump: the parapet rising from scrolled shoulders to its broad rounded top, its coping
TOP = [(-7.9, 9.3), (-7.9, 9.75), (-7.4, 10.05), (-6.9, 9.95), (-6.5, 10.1), (-5.8, 10.6), (-4.8, 11.15), (-3.6, 11.6), (-2.2, 11.92), (-0.8, 12.08)]
TOP = TOP + [(0.0, 12.1)] + [(-u, z) for u, z in reversed(TOP)]
front('facade', TOP, -1.05, 0.0)
front('trim', TOP[1:-1] + [(u, z - 0.26) for u, z in reversed(TOP[1:-1])], -1.15, 0.12)
for side in (-1, 1):
    tube(f'scroll{side}', M['alTrim'], [PL.p(*P2(side * (7.15 + 0.42 * (1 - t / 20) * math.cos(side * 2 * math.pi * 1.2 * t / 20)), -0.12),
                                            10.2 + 0.42 * (1 - t / 20) * math.sin(2 * math.pi * 1.2 * t / 20)) for t in range(21)], 0.09 * S)
# age on the stone: lighter patches of old repairs and lime wash, darker streaks under the cornices
for k in range(18):
    dark = k % 2 == 1
    u, z = rng.uniform(-9.2, 9.2), (rng.uniform(5.6, 8.2) if dark else rng.uniform(0.7, 8.6))
    rx, rz = (rng.uniform(0.25, 0.5), rng.uniform(0.9, 1.8)) if dark else (rng.uniform(0.5, 1.2), rng.uniform(0.4, 0.9))
    zc = z - rz * 0.6 if dark else z
    pts = [(u + rx * rng.uniform(0.7, 1.15) * math.cos(2 * math.pi * q / 8), zc + rz * rng.uniform(0.7, 1.15) * math.sin(2 * math.pi * q / 8)) for q in range(8)]
    front('patchD' if dark else 'patchL', pts, -0.05, 0.02 + 0.004 * k)

# ------------------------------------------------------------------ the church's body: tower bases, nave, sacristy, transept, all thick rubble
for u0, u1 in ((-W2, -6.0), (6.0, W2)):
    lb('rubble', u0, u1, 1.8, 8.5, -0.4, 8.9)
    roofed(u0, u1, 1.8, 8.5, 8.9)
lb('rubble', -6.0, 6.0, 1.8, 31.0, -0.4, 8.2)
lb('rubble', -12.5, -6.0, 8.5, 18.0, -0.4, 7.0)
roofed(-12.5, -6.0, 8.5, 18.0, 7.0)
lb('rubble', -12.5, 12.5, 18.0, 25.5, -0.4, 7.8)
lb('trim', -6.0, -5.6, 8.5, 31.0, 8.2, 8.45)
lb('trim', 5.6, 6.0, 8.5, 31.0, 8.2, 8.45)
lb('trim', -6.0, 6.0, 30.6, 31.0, 8.2, 8.45)
gable_v(-5.6, 5.6, 1.8, 30.6, 8.0, 9.6, 24)
gable_u(-12.1, 12.1, 18.4, 25.1, 7.65, 9.1, 20)
nx, ny = UX, UY                                                                         # small high windows down the south side
for v in (11.0, 15.0, 28.0):
    K.window(*P2(6.0, v), 5.0, 0.8, 1.3, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.window(*P2(12.5, 21.75), 4.2, 1.0, 1.6, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.window(*P2(W2, 5.0), 5.8, 0.7, 1.0, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the Long Barrack, the low wall and its gate into the convento courtyard
lb('rubble', -28.0, -15.5, -8.0, 1.0, -0.4, 6.0)
roofed(-28.0, -15.5, -8.0, 1.0, 6.0)
for u in (-25.5, -19.0):
    K.window(*P2(u, -8.0), 1.2, 1.0, 1.7, *FN, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
for u in (-25.5, -22.2, -19.0):
    K.window(*P2(u, -8.0), 4.0, 0.7, 0.8, *FN, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
K.opening('trim', *P2(-22.2, -8.0), -0.1, 2.0, 3.1, *FN, 'round', 0.3)
K.opening('door', *P2(-22.2, -8.0), 0.0, 1.5, 2.8, *FN, 'round', 0.36)
for u in (-27.4, -16.1):
    K.buttress(*P2(u, -8.0), *FN, 0.9, 0.9, 5.2, steps=2, role='rubble')
K.window(*P2(-15.5, -4.0), 1.4, 0.9, 1.5, UX, UY, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
lb('rubble', -15.5, -13.6, -1.2, 0.0, -0.4, 3.6)
lb('rubble', -11.6, -9.6, -1.2, 0.0, -0.4, 3.6)
lb('rubble', -13.6, -11.6, -1.2, 0.0, 2.85, 3.6)
lb('trim', -15.6, -9.6, -1.3, 0.1, 3.6, 3.8)
lb('door', -13.6, -11.6, -0.75, -0.45, 0.0, 2.85)

# ------------------------------------------------------------------ the Cenotaph: the Spirit of Sacrifice on its stepped granite base
CEN = (-12.5, -14.0)


def cbox(role, a0, b0, a1, b1, z0, z1):
    """A block on the Cenotaph's axis (a along the front, b across), a0 x b0 half sizes at z0 narrowing to a1 x b1 at z1."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*P2(CEN[0] + a * a0, CEN[1] + b * b0), z0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              [bm.verts.new(PL.p(*P2(CEN[0] + a * a1, CEN[1] + b * b1), z1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


cbox('granite', 7.0, 3.0, 7.0, 3.0, -0.2, 0.4)
cbox('granite', 6.4, 2.5, 6.4, 2.5, 0.4, 0.8)
cbox('granite', 5.9, 2.0, 5.8, 1.95, 0.8, 2.3)
cbox('marble', 5.3, 1.6, 3.7, 1.15, 2.3, 16.4)
cbox('marble', 4.0, 1.3, 4.0, 1.3, 16.4, 16.9)
cbox('marble', 3.6, 1.1, 3.0, 0.9, 16.9, 17.6)
bm = K.bm('marble')                                                                    # its rounded crown
arc = [(3.0 * math.cos(math.pi * q / 16), 17.6 + 1.3 * math.sin(math.pi * q / 16)) for q in range(17)]
add_prism(bm, [bm.verts.new(PL.p(*P2(CEN[0] + a, CEN[1] - 0.9), z)) for a, z in arc], [bm.verts.new(PL.p(*P2(CEN[0] + a, CEN[1] + 0.9), z)) for a, z in arc])
for side in (-1, 1):                                                                   # the carved groups of the defenders on its faces, as panels
    for a0, a1 in ((-4.4, -1.0), (1.0, 4.4)):
        us = sorted((-side * a0, -side * a1))
        K.relief('relief', *P2(CEN[0], CEN[1] + side * 1.52), VX * side, VY * side, -0.2, 0.12, rect(us[0], us[1], 2.7, 8.6))
        for q in range(5):                                             # the figures standing in the panel, as rounded uprights
            uc, top = us[0] + (q + 0.5) * (us[1] - us[0]) / 5, rng.uniform(7.2, 8.2)
            K.relief('relief', *P2(CEN[0], CEN[1] + side * 1.52), VX * side, VY * side, -0.2, 0.26,
                     [(uc - 0.28, 2.9), (uc + 0.28, 2.9), (uc + 0.3, top - 1.1), (uc + 0.2, top - 0.6)] + [(uc + 0.2 * math.cos(math.pi * i / 6), top - 0.6 + 0.5 * math.sin(math.pi * i / 6)) for i in range(1, 6)] + [(uc - 0.2, top - 0.6), (uc - 0.3, top - 1.1)])
    K.relief('relief', *P2(CEN[0], CEN[1] + side * 1.3), VX * side, VY * side, -0.2, 0.22, [(-1.1, 10.0), (1.1, 10.0), (0.8, 15.6), (0.0, 16.2), (-0.8, 15.6)])
    K.relief('dark', *P2(CEN[0], CEN[1] + side * 2.0), VX * side, VY * side, -0.05, 0.03, rect(-4.8, 4.8, 1.2, 1.9))   # the names cut in the base

# ------------------------------------------------------------------ the acequia: its stone-lined channel through the gardens
water, kerb = K.bm('water'), K.bm('kerbs')
for (a0, b0), (a1, b1) in zip(ACEQUIA, ACEQUIA[1:]):
    L = math.hypot(a1 - a0, b1 - b0)
    pu, pv = -(b1 - b0) / L, (a1 - a0) / L
    for w0, w1, z0, z1, bm in ((-0.45, 0.45, -0.75, -0.35, water), (-0.85, -0.45, -0.85, 0.28, kerb), (0.45, 0.85, -0.85, 0.28, kerb)):
        quad = [(a0 + pu * w0, b0 + pv * w0), (a1 + pu * w0, b1 + pv * w0), (a1 + pu * w1, b1 + pv * w1), (a0 + pu * w1, b0 + pv * w1)]
        add_prism(bm, [bm.verts.new(PL.p(*P2(*q), z0)) for q in quad], [bm.verts.new(PL.p(*P2(*q), z1)) for q in quad])

# ------------------------------------------------------------------ the gardens' low wall along the plaza, shrubs in the beds
for k in range(12):
    u0, u1 = 10.5 + 2.0 * k, 12.5 + 2.0 * k
    if 16.2 < u1 and u0 < 18.8 or PL.r(*P2(u1, -5.0)) > PL.reach - 1.5:
        continue                                                       # the gate, and the rim
    lb('rubble', u0, u1, -5.25, -4.75, -0.2, 1.1)
lb('rubble', 10.25, 10.75, -5.25, 0.0, -0.2, 1.1)
shrubs = 0
for _ in range(4000):
    if shrubs >= 380:
        break
    u, v = rng.uniform(-40.0, 40.0), rng.uniform(-12.0, 45.0)
    x, y = P2(u, v)
    if PL.r(x, y) > PL.reach - 1.5 or kind(u, v) != 'bed' or acq_dist(u, v) < 1.3:
        continue
    shrubs += 1
    K.blob('flower' if rng.random() < 0.15 else 'shrub', x, y, H(u, v) + 0.3, rng.uniform(0.6, 1.1), 0.75)


# ------------------------------------------------------------------ live oaks grouped round the gardens and the courtyard: short trunks, long limbs, broad low crowns
def limb(name, p0, p1, r0, r1):
    a, b = PL.p(*P2(p0[0], p0[1]), p0[2]), PL.p(*P2(p1[0], p1[1]), p1[2])
    dv = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r0 * S, radius2=r1 * S, depth=dv.length,
                          matrix=Matrix.Translation((a + b) / 2) @ dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())
    finish(name, bm, M['alBark'])


CROWNS = []


def live_oak(k, u, v, h, R):
    z = H(u, v)
    fork = (u, v, z + 2.6)
    limb(f'oakTrunk{k}', (u, v, z - 0.3), fork, 0.75, 0.55)
    for j in range(5):
        a = 2 * math.pi * j / 5 + rng.uniform(-0.4, 0.4)
        limb(f'oakLimb{k}{j}', fork, (u + 0.62 * R * math.cos(a), v + 0.62 * R * math.sin(a), z + h * 0.55), 0.4, 0.15)
    for j in range(9):
        a, rr = rng.uniform(0.0, 2 * math.pi), 0.62 * R * math.sqrt(rng.random())
        CROWNS.append((PL.p(*P2(u + rr * math.cos(a), v + rr * math.sin(a)), z + h * 0.68 + rng.uniform(-0.5, 0.7) - 0.12 * rr), rng.uniform(0.38, 0.48) * R * S, 0.5))


for k, (u, v, h, R) in enumerate(((17.0, 4.0, 10.0, 6.0), (18.0, 14.0, 11.0, 6.0), (0.0, 33.0, 10.0, 6.0), (-24.0, 21.0, 11.0, 7.5),
                                  (-15.0, 29.0, 10.0, 6.5), (-26.0, 10.0, 10.0, 6.5), (-30.0, 18.0, 9.0, 5.5))):
    live_oak(k, u, v, h, R)
blob_cloud('oakCrowns', M['alOak'], CROWNS, subdivisions=2)
for u, v in ((-6.5, -8.0), (6.5, -8.5), (-20.0, -11.0), (11.5, -13.0), (-4.0, -21.0)):
    K.lamp(*P2(u, v), h=4.5, role='iron')

# ------------------------------------------------------------------ crowds of visitors in the plaza, at the door and round the Cenotaph; a few in the gardens
SPOTS = []
for _ in range(600):
    if len(SPOTS) >= 46:
        break
    u, v = rng.uniform(-24.0, 14.0), rng.uniform(-24.0, -1.0)
    near_door = abs(u) < 4.0 and v > -6.0
    if abs(u - CEN[0]) < 7.6 and abs(v - CEN[1]) < 3.4 or (u < -15.5 and v > -9.0) or (u > 10.5 and v > -5.5):
        continue
    if not near_door and rng.random() < 0.35:
        continue
    if any(math.hypot(u - a, v - b) < 1.3 for a, b in SPOTS):
        continue
    SPOTS.append((u, v))
SPOTS += [(17.6, -1.0), (14.5, 9.5), (14.0, 17.0), (-12.6, 3.5), (-19.0, 10.5), (2.0, 32.6)]
K.people([(*P2(u, v), H(u, v)) for u, v in SPOTS], PL.people_scale(1.5), seed=1836)

K.build({'facade': M['alFacade'], 'rubble': M['alRubble'], 'trim': M['alTrim'], 'carve': M['alCarve'], 'niche': M['alNiche'], 'door': M['alDoor'],
         'glass': M['alGlass'], 'patchL': M['alPatchL'], 'patchD': M['alPatchD'], 'roof': M['alRoof'], 'rib': M['alRib'], 'flat': M['alFlat'],
         'granite': M['alGranite'], 'marble': M['alMarble'], 'relief': M['alRelief'], 'dark': M['alNiche'], 'water': M['alWater'], 'kerbs': M['alRubble'],
         'shrub': M['alShrub'], 'flower': M['alFlower'], 'iron': M['alIron'], 'lampGlass': M['alLampGlass'], 'shade': M['alNiche']})
render('alamo')
