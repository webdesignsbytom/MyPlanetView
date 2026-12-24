# Command Ridge in the high-quality look (hq.py, parts.py), laid out in metres: the top of Nauru's low
# ridge, its highest ground, among the grey coral-limestone pinnacles the phosphate mining left, with
# scrub, broad trees and palms between them. On the crest the two Japanese guns of the Second World War,
# each a rusting twin 127 mm mount (pedestal, carriage and standards, layers' seats and handwheels, the
# cradle with its two barrels, breeches and loading trays) in a round concrete pit with ready-use niches
# in its wall and an earth bank round it; one gun raised high to the west, one lower to the east. In the
# front of the ridge the concrete communications bunker dug into it, earth over its roof, its door and two
# firing slits facing out and wing walls holding back the bank; behind, on the top, the little octagonal
# lookout post with its viewing slit. A dirt track climbs past the bunker between the guns. Visitors at
# real size. The guns are turned and raised for the view; the pinnacles are kept low before them.
# Run: blender -b --factory-startup -P command-ridge.py -- command-ridge-1024.png 1024 command-ridge.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(2667931)
PL = Plan(0.115, origin=(0.0, 0.0))
S = PL.S


def patchy(name, shades, scale, rough=0.85, metallic=0.0, bump=0.4):
    """A worn surface: three shades in patches (`scale` metres across), with a fine bump."""
    mat = material(name, shades[0], rough, metallic=metallic)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (scale * S)
    tex.inputs['Detail'].default_value = 6.0
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.36, lin(shades[1])
    els[1].position, els[1].color = 0.64, lin(shades[2])
    els.new(0.5).color = lin(shades[0])
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    fine = n.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 600.0
    fine.inputs['Detail'].default_value = 8.0
    b = n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = bump
    b.inputs['Distance'].default_value = 0.002
    l.new(fine.outputs['Fac'], b.inputs['Height'])
    l.new(b.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


MATS = {
    'rust': patchy('crRust', ['#5f4636', '#4a3a30', '#74553b'], 0.6, rough=0.8, metallic=0.25),
    'concrete': patchy('crConcrete', ['#aaa69a', '#959186', '#9ea089'], 1.5, bump=0.5),
    'pad': patchy('crPad', ['#b6b1a4', '#a6a194', '#aeab98'], 1.2, bump=0.4),
    'dark': material('crDark', '#3b3732', 0.95),
    'coral': patchy('crCoral', ['#aca79c', '#929086', '#bab5a9'], 0.8, rough=0.95, bump=0.9),
    'palm': material('crPalm', '#4f8a3e', 0.85, vary='#5d9747', vary_scale=14),
}
M['trunk'] = material('crTrunk', '#7a6650', 0.9)
LEAF = material('crLeaf', '#4a8240', 0.9, vary='#579048', vary_scale=14)
BARK = material('crBark', '#5e5044', 0.9)
SCRUBS = (material('crScrub', '#5a8a3e', 0.9, vary='#669246', vary_scale=14), material('crScrubDark', '#4a7a3a', 0.9, vary='#55823f', vary_scale=14))
M['crGrass'] = material('crGrass', '#6e9447', 0.95, vary='#799d4e', vary_scale=40, bump=0.4, bump_scale=300)
M['crRubble'] = material('crRubble', '#a39b8b', 0.95, vary='#958d7e', vary_scale=120, bump=0.8, bump_scale=900)
M['crDirt'] = material('crDirt', '#a38a6a', 0.95, vary='#97805f', vary_scale=60, bump=0.5, bump_scale=500)

# ------------------------------------------------------------------ the plan
PITS = [(-6.2, 1.2), (6.0, 2.2)]                  # the gun pits' middles
RP = 3.5                                          # their inner radius
BX, BF, BB = 3.2, -6.0, -2.2                      # the bunker: half its width, its front, its back
LOOK = (0.4, 6.4)                                 # the lookout post
TRACK = [(2.6, -13.5), (4.4, -9.0), (4.6, -6.4), (3.6, -3.4), (1.2, -0.6), (0.0, 2.0)]


def ridge(X, Y):
    """The low ridge along the crest, brought down to the base's edge."""
    fade = min(1.0, max(0.0, (PL.reach - 0.6 - math.hypot(X, Y)) / 4.0))
    return (1.9 * math.exp(-((Y - 3.0) / 8.0) ** 2) + 0.2 * math.sin(X / 4.1) * math.cos(Y / 3.3)) * fade * fade * (3 - 2 * fade)


LEVELS = [ridge(cx, cy) + 0.1 for cx, cy in PITS]
LB = ridge(0.0, BF)                               # the ground at the bunker's door


def mound(X, Y):
    """The earth over the bunker, above its door's ground: 3.3 m up, over its roof, falling away at its
    sides and back, cut off just behind its front wall."""
    ex = max(0.0, abs(X) - BX)
    ey = max(Y - BB, (BF + 0.4 - Y) * 20.0, 0.0)
    return 3.3 * max(0.0, 1.0 - (math.hypot(ex, ey) / 3.2) ** 2)


def H(X, Y):
    h = ridge(X, Y)
    for (cx, cy), lv in zip(PITS, LEVELS):
        d = math.hypot(X - cx, Y - cy)
        if d < RP + 0.2:
            return lv
        w = min(1.0, max(0.0, (RP + 3.2 - d) / 2.8))
        h = h * (1.0 - w * w * (3 - 2 * w)) + lv * w * w * (3 - 2 * w) + 0.95 * max(0.0, 1.0 - ((d - RP - 0.8) / 1.8) ** 2)
    m = mound(X, Y)
    return max(h, LB + m) if m > 0.0 else h


def track_dist(X, Y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(TRACK, TRACK[1:]):
        f = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        best = min(best, math.hypot(X - ax - f * (bx - ax), Y - ay - f * (by - ay)))
    return best


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if track_dist(X, Y) < 1.3 or (abs(X) < BX + 1.6 and BF - 3.2 < Y < BF + 0.5):
        return 2
    if min(math.hypot(X - cx, Y - cy) for cx, cy in PITS) < RP + 2.6:
        return 0
    return 1 if math.sin(X / 3.1) * math.cos(Y / 2.7) + 0.5 * math.sin(X / 1.3 + Y / 1.7) > 0.15 else 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['crGrass'], M['crRubble'], M['crDirt']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
CROWNS, SCRUB = [], ([], [])


def bush(x, y, z, r, squat):
    SCRUB[rng.randrange(2)].append((PL.p(x, y, z), r * S, squat))


def frame(x, y, z, *turns):
    """A matrix moving what was built about the origin to (x, y, z), turned by `turns` in order."""
    m = Matrix.Translation(Vector((*PL.xy(x, y), G + z * S)))
    for t in turns:
        m = m @ t
    return m @ Matrix.Translation(Vector((0.0, 0.0, -G)))


def build_at(m, make):
    """Builds make(kit) about the origin, then moves it all by m."""
    before = set(bpy.data.objects)
    kit = Kit(PL)
    make(kit)
    kit.build(MATS)
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = m @ ob.matrix_world


def along_x(name, role, x, y, z, profile):
    """A lathe lying along x from (x, y, z): profile (radius, length) pairs."""
    lathe(name, MATS[role], [(r * S, t * S) for r, t in profile], (0.0, 0.0, 0.0), segs=16,
          matrix=Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))


# ------------------------------------------------------------------ the guns in their pits
def gun_base(kit):
    for name, prof in (('crFoot', [(1.15, 0.0), (1.15, 0.18), (0.0, 0.18)]), ('crPedestal', [(0.8, 0.1), (0.72, 0.95), (0.0, 0.95)]),
                       ('crTurntable', [(1.05, 0.92), (1.05, 1.12), (0.0, 1.12)])):
        lathe(name, MATS['rust'], [(r * S, z * S) for r, z in prof], PL.p(0.0, 0.0, 0.0), segs=24)
    kit.box('rust', -0.95, -0.85, 0.85, 0.85, 1.1, 1.55)
    for s in (-1, 1):
        kit.prism_y('rust', s * 0.6, s * 0.76, [(-0.8, 1.5), (0.7, 1.5), (0.32, 2.45), (-0.28, 2.45)])
        kit.box('rust', -0.62, min(s * 0.84, s * 1.05), -0.48, max(s * 0.84, s * 1.05), 1.3, 1.38)        # the seat's arm
        kit.box('rust', -0.6, s * 1.0 - 0.04, -0.5, s * 1.0 + 0.04, 1.36, 1.76)                            # its post
        kit.box('rust', -0.78, s * 1.0 - 0.2, -0.32, s * 1.0 + 0.2, 1.74, 1.82)                             # the seat
        annulus(f'crWheel{s}', MATS['rust'], 0.24 * S, 0.18 * S, -0.03 * S, 0.03 * S, segs=20,
                matrix=Matrix.Translation(PL.p(0.05, s * 0.86, 1.85)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))


def gun_top(kit):
    kit.box('rust', -1.15, -0.6, 1.45, 0.6, -0.32, 0.26)                       # the cradle
    for s in (-1, 1):
        y = s * 0.32
        along_x(f'crBarrel{s}', 'rust', 1.3, y, 0.0, [(0.17, 0.0), (0.15, 0.5), (0.12, 1.6), (0.1, 4.3), (0.115, 4.32), (0.115, 4.5), (0.0, 4.5)])
        kit.box('rust', -1.8, y - 0.19, -1.1, y + 0.19, -0.24, 0.22)           # the breech
        kit.box('rust', -2.45, y - 0.13, -1.75, y + 0.13, -0.16, -0.1)         # the loading tray
    along_x('crRecoil', 'rust', -0.9, 0.0, 0.3, [(0.1, 0.0), (0.1, 2.4), (0.0, 2.4)])


for (cx, cy), lv, az, el in zip(PITS, LEVELS, (math.radians(158), math.radians(12)), (math.radians(32), math.radians(16))):
    lathe('crPitFloor', MATS['pad'], [(RP * S, -0.2 * S), (RP * S, 0.12 * S), (0.0, 0.12 * S)], PL.p(cx, cy, lv), segs=64)
    for k in range(48):
        a0, a1 = 2 * math.pi * k / 48, 2 * math.pi * (k + 1) / 48
        K.solid('concrete', [(cx + RP * math.cos(a0), cy + RP * math.sin(a0)), (cx + (RP + 0.45) * math.cos(a0), cy + (RP + 0.45) * math.sin(a0)),
                             (cx + (RP + 0.45) * math.cos(a1), cy + (RP + 0.45) * math.sin(a1)), (cx + RP * math.cos(a1), cy + RP * math.sin(a1))],
                lv - 0.2, lv + 1.15)
    for a in (math.radians(62), math.radians(92), math.radians(122)):          # the ready-use niches in the far wall
        K.relief('dark', cx + RP * math.cos(a), cy + RP * math.sin(a), -math.cos(a), -math.sin(a), -0.1, 0.03, [(-0.4, lv + 0.3), (0.4, lv + 0.3), (0.4, lv + 0.9), (-0.4, lv + 0.9)])
        K.relief('concrete', cx + RP * math.cos(a), cy + RP * math.sin(a), -math.cos(a), -math.sin(a), -0.1, 0.12, [(-0.55, lv + 0.9), (0.55, lv + 0.9), (0.55, lv + 1.02), (-0.55, lv + 1.02)])
    turn = Matrix.Rotation(az, 4, 'Z')
    build_at(frame(cx, cy, lv + 0.12, turn), gun_base)
    build_at(frame(cx, cy, lv + 0.12, turn, Matrix.Translation(Vector((0.05 * S, 0.0, 2.2 * S))), Matrix.Rotation(-el, 4, 'Y')), gun_top)

# ------------------------------------------------------------------ the bunker dug into the ridge, and the lookout post
K.box('concrete', -BX, BF, BX, BB, LB - 0.4, LB + 2.62)
K.box('concrete', -BX - 0.3, BF - 0.3, BX + 0.3, BB + 0.2, LB + 2.6, LB + 3.0)
K.relief('dark', 0.0, BF, 0.0, -1.0, -0.2, 0.03, [(-0.6, LB - 0.1), (0.6, LB - 0.1), (0.6, LB + 2.0), (-0.6, LB + 2.0)])
K.relief('concrete', 0.0, BF, 0.0, -1.0, -0.2, 0.14, [(-0.85, LB - 0.1), (-0.6, LB - 0.1), (-0.6, LB + 2.0), (0.6, LB + 2.0), (0.6, LB - 0.1), (0.85, LB - 0.1),
                                                     (0.85, LB + 2.25), (-0.85, LB + 2.25)])
for u in (-2.3, 2.3):                             # the firing slits, each under a hood
    K.relief('dark', u, BF, 0.0, -1.0, -0.2, 0.03, [(-0.6, LB + 1.45), (0.6, LB + 1.45), (0.6, LB + 1.75), (-0.6, LB + 1.75)])
    K.relief('concrete', u, BF, 0.0, -1.0, -0.2, 0.32, [(-0.8, LB + 1.77), (0.8, LB + 1.77), (0.8, LB + 1.92), (-0.8, LB + 1.92)])
for s in (-1, 1):                                 # the wing walls holding back the bank
    for j in range(4):
        x0, x1 = BX + 0.85 * j, BX + 0.85 * (j + 1)
        top = LB + 3.3 * max(0.0, 1.0 - (0.85 * j / 3.2) ** 2) + 0.15
        K.box('concrete', s * x0, BF, s * x1, BF + 0.36, LB - 0.4, top)
lx, ly = LOOK
lz = H(lx, ly)
for name, role, prof in (('crLookout', 'concrete', [(1.5, -0.4), (1.5, 1.25), (0.0, 1.25)]), ('crSlit', 'dark', [(1.48, 1.2), (1.48, 1.58), (0.0, 1.58)]),
                         ('crLookoutRoof', 'concrete', [(1.85, 1.55), (1.85, 1.85), (0.0, 1.85)])):
    lathe(name, MATS[role], [(r * S, z * S) for r, z in prof], PL.p(lx, ly, lz), segs=8)

# ------------------------------------------------------------------ the coral pinnacles, kept clear of the guns, the bunker and the track


def clear(x, y, gap):
    return (min(math.hypot(x - cx, y - cy) for cx, cy in PITS) > RP + 2.0 + gap and not (abs(x) < BX + 3.0 + gap and BF - 3.0 < y < BB + 2.5)
            and math.hypot(x - lx, y - ly) > 3.0 + gap and track_dist(x, y) > 1.8 + gap and PL.r(x, y) < PL.reach - 1.4)


placed = 0
while placed < 16:
    x0, y0 = rng.uniform(-12.0, 12.0), rng.uniform(-12.5, 12.0)
    if not clear(x0, y0, 0.5):
        continue
    placed += 1
    for _ in range(rng.randint(3, 6)):
        x, y = x0 + rng.uniform(-1.8, 1.8), y0 + rng.uniform(-1.8, 1.8)
        if not clear(x, y, 0.0):
            continue
        h = rng.uniform(1.0, 2.4) * (0.6 if y < -7.0 else 1.0)
        r = rng.uniform(0.5, 0.9)
        prof = [(r * 1.1, -0.5), (r, 0.15 * h), (r * 0.8, 0.45 * h), (r * 0.5, 0.75 * h), (r * 0.22, 0.95 * h), (0.0, h)]
        lathe(f'crPinnacle{placed}', MATS['coral'], [(q * S, z * S) for q, z in prof], (0.0, 0.0, 0.0), segs=rng.choice((5, 6, 7)),
              matrix=Matrix.Translation(PL.p(x, y, H(x, y))) @ Matrix.Rotation(rng.uniform(-0.12, 0.12), 4, 'X') @ Matrix.Rotation(rng.uniform(-0.12, 0.12), 4, 'Y')
              @ Matrix.Rotation(rng.uniform(0.0, 3.1), 4, 'Z'), sx=rng.uniform(0.75, 1.2), sy=rng.uniform(0.75, 1.2))
        if rng.random() < 0.6:
            bush(x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9), H(x, y) + 0.2, rng.uniform(0.5, 0.9), 0.7)

# ------------------------------------------------------------------ broad trees, palms and scrub


def broad_tree(x, y, h, r):
    z = H(x, y)
    lathe(f'crTreeTrunk{len(CROWNS)}', BARK, [(0.0, 0.0), (0.28 * S, 0.0), (0.16 * S, 0.62 * h * S), (0.0, 0.62 * h * S)], PL.p(x, y, z - 0.2), segs=8)
    CROWNS.append((PL.p(x, y, z + h - 0.62 * r), 0.72 * r * S, 0.8))
    for _ in range(7):
        a, q = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.3, 0.6) * r
        CROWNS.append((PL.p(x + q * math.cos(a), y + q * math.sin(a), z + h - r * rng.uniform(0.55, 0.95)), rng.uniform(0.42, 0.58) * r * S, 0.75))


for x, y, h, r in ((-3.6, 9.4, 5.2, 2.0), (6.0, 9.0, 4.8, 1.9), (-9.0, -6.8, 4.4, 1.8), (9.2, -6.6, 4.2, 1.7)):
    broad_tree(x, y, h, r)
for x, y, h in ((-3.6, 7.6, 7.5), (3.6, 7.9, 6.8)):
    K.palm(x, y, h, z=H(x, y), name=f'crPalm{x:.0f}')
for _ in range(200):
    x, y = rng.uniform(-12.5, 12.5), rng.uniform(-12.8, 12.5)
    if clear(x, y, -0.6) and PL.r(x, y) < PL.reach - 1.2:
        bush(x, y, H(x, y) + 0.15, rng.uniform(0.55, 1.1), 0.65)
for _ in range(30):                               # on the earth over the bunker
    x, y = rng.uniform(-BX - 1.5, BX + 1.5), rng.uniform(BF + 1.2, BB + 1.5)
    bush(x, y, H(x, y) + 0.15, rng.uniform(0.45, 0.8), 0.6)
blob_cloud('crCrowns', LEAF, CROWNS, subdivisions=2)
for k, mat in enumerate(SCRUBS):
    blob_cloud(f'crScrub{k}', mat, SCRUB[k], subdivisions=2)

# ------------------------------------------------------------------ visitors
spots = [(-4.8, -0.6, LEVELS[0] + 0.12), (7.6, 0.6, LEVELS[1] + 0.12), (-1.5, BF - 1.3, H(-1.5, BF - 1.3)), (4.4, -8.6, H(4.4, -8.6)),
         (3.0, -11.4, H(3.0, -11.4)), (2.4, 5.4, H(2.4, 5.4))]
K.people(spots, PL.people_scale(1.0), seed=2667931)

K.build(MATS)
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the ridge turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('command-ridge')
