# Two Lovers Point (Puntan Dos Amantes) on Guam in the high-quality look (hq.py, parts.py), laid out in
# metres: the top of the limestone cliff as a museum-cut block, kept low so the lookout is big on the
# tile; the two-tier lookout jutting out over the sea on its struts, its railings and the stair down
# between the decks; on the cliff top the paved plaza with its railing along the edge, the open
# pavilion on latte-stone pillars, and the arch hung with love locks; jungle and coconut palms behind;
# the sheer layered cliff dropping to the reef and the deep water of Tumon Bay below.
# Run: blender -b --factory-startup -P two-lovers-point.py -- two-lovers-point-1024.png 1024 two-lovers-point.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1520)
PL = Plan(0.07, origin=(0.0, 0.0))
S = PL.S

def streaked(mat, colour, run):
    """Darker weathering streaks run down a material: a noise stretched up the z axis, multiplied in."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    src = bsdf.inputs['Base Color'].links[0].from_socket
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (1.6 * S), 1.0 / (1.6 * S), 1.0 / (run * S))
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Detail'].default_value = 5.0
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.45, (1.0, 1.0, 1.0, 1.0)
    els[1].position, els[1].color = 0.7, lin(colour)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(src, mix.inputs['A'])
    l.new(ramp.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    return mat


M['tlLime'] = cavity(streaked(layered('tlLime', ['#d6cdb6', '#b3a88f', '#e0d8c4', '#a79c84', '#cbc1a9'], scale=0.314 / (1.4 * S), distortion=1.2, rough=0.9,
                                      bump=0.5, bump_scale=200), '#8d877c', 6.0), 0.05, 0.75)
M['tlLedge'] = material('tlLedge', '#5e8f3e', 0.92, vary='#6b9a46', vary_scale=0.5 / S, bump=0.4, bump_scale=300)
M['tlKarst'] = cavity(material('tlKarst', '#cbc4b2', 0.9, vary='#b9b19e', vary_scale=0.5 / S, bump=0.6, bump_scale=260), 0.04, 0.8)
M['tlPave'] = material('tlPave', '#ddd7cb', 0.75, vary='#d2cbbd', vary_scale=1.5 / S, bump=0.1, bump_scale=300)
M['tlLawn'] = material('tlLawn', '#6d9c45', 0.92, vary='#7ba84f', vary_scale=0.3 / S, bump=0.25, bump_scale=420)
M['tlFloor'] = material('tlFloor', '#4f7d36', 0.95, vary='#5a873c', vary_scale=0.4 / S, bump=0.3, bump_scale=300)
M['tlFoam'] = material('tlFoam', '#f1f7f6', 0.5)
for name, base, vary in (('tlReef', '#62d2c8', '#6dd8ce'), ('tlShallow', '#3cb2c0', '#46b9c5'), ('tlMid', '#2a8db4', '#3194b9'), ('tlDeep', '#1f6e9d', '#2575a3')):
    M[name] = material(name, base, 0.08, vary=vary, vary_scale=5, bump=0.05, bump_scale=40, coat=0.6)
M['tlConcrete'] = material('tlConcrete', '#c4beb2', 0.7, vary='#bab3a6', vary_scale=8)
M['tlFascia'] = material('tlFascia', '#8e8a84', 0.6)
M['tlPlanter'] = material('tlPlanter', '#b9b2a4', 0.8)
M['tlRail'] = material('tlRail', '#eeeeea', 0.35, metallic=0.3)
M['tlLatte'] = cavity(material('tlLatte', '#cdbf9f', 0.85, vary='#bfb08f', vary_scale=10, bump=0.4, bump_scale=200), 0.04, 0.8)
M['tlRoof'] = material('tlRoof', '#5d7f63', 0.6, vary='#56775c', vary_scale=10)
M['tlBeam'] = material('tlBeam', '#7a5f45', 0.7)
M['tlArch'] = material('tlArch', '#b8babd', 0.35, metallic=0.7)
M['tlGold'] = material('tlGold', '#cfa94a', 0.3, metallic=0.8)
M['tlSilver'] = material('tlSilver', '#c9cdd1', 0.3, metallic=0.8)
M['tlBlue'] = material('tlBlue', '#3f6fae', 0.4)
M['tlGreen'] = material('tlGreen', '#3f8f5a', 0.4)
M['tlLeaf'] = material('tlLeaf', '#4c8838', 0.85, vary='#57923f', vary_scale=8, bump=0.3, bump_scale=120)
M['tlLeafB'] = material('tlLeafB', '#3f7a33', 0.85, vary='#4a843a', vary_scale=8, bump=0.3, bump_scale=120)
M['tlLeafC'] = material('tlLeafC', '#62983f', 0.85, vary='#6ea247', vary_scale=8, bump=0.3, bump_scale=120)
M['palm'] = material('tlPalm', '#4f8f3c', 0.8, vary='#5a9a45', vary_scale=8)
M['trunk'] = material('tlPalmTrunk', '#8a7458', 0.9, vary='#7c6850', vary_scale=10, bump=0.4, bump_scale=150)
M['tlBark'] = material('tlBark', '#75685a', 0.9)
M['tlNut'] = material('tlNut', '#7a6a3a', 0.7)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the cliff top, the cliff, the sea below
# Measured from the cliff: s inland (the cliff faces the camera), t along it (to the left on the tile).
NX, NY = math.cos(math.radians(32.0)), math.sin(math.radians(32.0))
TX, TY = -NY, NX
A = math.atan2(TY, TX)
H, SEA = 6.5, -0.4


def frame(x, y):
    return x * TX + y * TY, x * NX + y * NY


def at(t, s):
    return t * TX + s * NX, t * TY + s * NY


def edge(t):
    """How far out the cliff's top edge runs at t, a headland under the lookout."""
    return (-1.0 - 1.5 * math.exp(-(t / 5.5) ** 2) + 0.5 * math.sin(0.4 * t + 1.0) + 0.25 * math.sin(1.3 * t) + 0.18 * math.sin(2.3 * t)
            + 0.12 * math.sin(4.7 * t + 1.0))


def ledge(t):
    """How wide the vegetated ledge halfway down the cliff is at t."""
    return 0.45 + 0.3 * math.sin(0.7 * t + 2.0) + 0.15 * math.sin(1.9 * t)


def plaza(t, s):
    return -12.0 < t < 11.0 and s < 6.0 - 0.02 * t * t


def land(x, y):
    """The ground's height, running on below the sea as a gentle shelf (its depth colours the water)."""
    t, s = frame(x, y)
    u = s - edge(t)
    if u >= 0.0:
        return H if plaza(t, s) else H + 0.15 * noise.noise(Vector((x * 0.3, y * 0.3, 1.0))) + 0.25 * smooth((u - 10.0) / 8.0)
    LH, w = H - 2.6, max(0.1, ledge(t))
    if u > -0.45:                                                      # the sheer upper cliff
        return H + (H - LH) * u / 0.45
    if u > -0.45 - w:                                                  # the ledge, sloping out a little
        return LH - 0.25 * (-u - 0.45) / w
    if u > -1.25 - w:                                                  # the sheer lower cliff
        return LH - 0.25 + (LH - 0.25 - SEA) * (u + 0.45 + w) / 0.8
    return SEA - 0.25 * (-u - 1.25 - w)


def g(x, y):
    return max(SEA, land(x, y))


LAWN, FLOOR, PAVE, KARST, LIME, LEDGE, FOAM, REEF, SHALLOW, MID, DEEP = range(11)
NAMES = ['tlLawn', 'tlFloor', 'tlPave', 'tlKarst', 'tlLime', 'tlLedge', 'tlFoam', 'tlReef', 'tlShallow', 'tlMid', 'tlDeep']


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z / S <= SEA + 0.02:
        depth = SEA - land(mx, my)
        return FOAM if depth < 0.12 else REEF if depth < 0.6 else SHALLOW if depth < 1.4 else MID if depth < 2.6 else DEEP
    if nz < 0.5:
        return LIME
    t, s = frame(mx, my)
    if s - edge(t) < -0.3:
        return LEDGE
    if s - edge(t) < 1.0:
        return KARST
    if plaza(t, s):
        return PAVE
    return LAWN if s < 11.0 and abs(t) < 14.0 else FLOOR


ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=320, segs=940,
            side=lambda z, x, y: LIME if z / S > SEA + 0.05 else DEEP, side_rows=30)
K = Kit(PL)


def frame_box(role, t0, t1, s0, s1, z0, z1):
    cx, cy = at((t0 + t1) / 2, (s0 + s1) / 2)
    K.turned_box(role, cx, cy, t1 - t0, s1 - s0, z0, z1, A)


def rail(points, z_of, name, posts=1.2, h=1.05):
    """A white railing along points (t, s): posts, a top rail and two rails below it."""
    pts = []
    for (t0, s0), (t1, s1) in zip(points, points[1:]):
        n = max(1, int(math.hypot(t1 - t0, s1 - s0) / posts))
        pts += [(t0 + (t1 - t0) * k / n, s0 + (s1 - s0) * k / n) for k in range(n)]
    pts.append(points[-1])
    for i, (t, s) in enumerate(pts):
        x, y = at(t, s)
        cylinder(f'{name}Post{i}', M['tlRail'], 0.04 * S, h * S, PL.p(x, y, z_of(t, s)), segs=6)
    for k, hh in enumerate((h, h * 0.66, h * 0.33)):
        tube(f'{name}Rail{k}', M['tlRail'], [PL.p(*at(t, s), z_of(t, s) + hh) for t, s in pts], (0.035 if k == 0 else 0.02) * S).data.use_fill_caps = True
    return pts


# ------------------------------------------------------------------ the lookout: two decks on struts, the stair between them
UP, LOW = H + 0.3, H - 2.4
frame_box('concrete', -5.0, 2.0, -6.0, edge(-1.5) + 1.5, UP - 0.55, UP)
frame_box('concrete', 5.0, 11.0, -7.5, -1.2, LOW - 0.5, LOW)
for t0, t1, s0, z in ((-5.05, 2.05, -6.05, UP), (4.95, 11.05, -7.55, LOW)):  # the darker fascia round each deck's outer edges
    frame_box('fascia', t0, t1, s0, s0 + 0.12, z - 0.6, z - 0.08)
    frame_box('fascia', t0, t0 + 0.12, s0, s0 + 3.0, z - 0.6, z - 0.08)
    frame_box('fascia', t1 - 0.12, t1, s0, s0 + 3.0, z - 0.6, z - 0.08)
for t in (-4.4, -1.5, 1.4):                                            # the struts down to the cliff face
    a, b = PL.p(*at(t, -5.6), UP - 0.55), PL.p(*at(t, edge(t) - 0.55), UP - 3.75)
    tube(f'strutU{t:+.1f}', M['tlConcrete'], [a, b], 0.22 * S).data.use_fill_caps = True
for t in (5.6, 8.0, 10.4):
    a, b = PL.p(*at(t, -7.1), LOW - 0.5), PL.p(*at(t, edge(t) - 0.95), LOW - 3.6)
    tube(f'strutL{t:+.1f}', M['tlConcrete'], [a, b], 0.2 * S).data.use_fill_caps = True
STEPS = 8                                                              # the stair down from the upper deck to the lower one
for k in range(STEPS):
    t0 = 2.0 + 3.0 * k / STEPS
    z = UP - (UP - LOW) * (k + 1) / (STEPS + 1)
    frame_box('concrete', t0, t0 + 3.0 / STEPS + 0.02, -3.2, -1.9, z - 0.25, z)
rail([(-5.0, edge(-5.0) + 0.3), (-5.0, -6.0), (2.0, -6.0), (2.0, -3.3)], lambda t, s: UP, 'railUp')
rail([(5.0, -3.3), (5.0, -7.5), (11.0, -7.5), (11.0, edge(11.0) - 0.4)], lambda t, s: LOW, 'railLow')
rail([(2.0, -3.25), (5.0, -3.25)], lambda t, s: UP - (UP - LOW) * (t - 2.0) / 3.0, 'railStair')
EDGE_RAIL = [(t, edge(t) + 0.45) for t in (-11.5, -9.0, -7.0, -5.2)]
EDGE_RAIL_B = [(t, edge(t) + 0.45) for t in (2.2, 4.0, 6.0, 8.0, 10.0, 11.5)]
rail(EDGE_RAIL, lambda t, s: H, 'railEdgeA')
LOCK_SPOTS = rail(EDGE_RAIL_B, lambda t, s: H, 'railEdgeB')

# ------------------------------------------------------------------ the pavilion on latte stones
PT, PS, PW = -8.5, 4.2, 5.2
for dt in (-PW / 2 + 0.35, PW / 2 - 0.35):
    for ds in (-PW / 2 + 0.35, PW / 2 - 0.35):
        x, y = at(PT + dt, PS + ds)
        lathe(f'latte{dt:+.0f}{ds:+.0f}', M['tlLatte'], [(r * S, zz * S) for r, zz in ((0.0, 0.0), (0.3, 0.0), (0.24, 2.0), (0.2, 2.05), (0.42, 2.1), (0.5, 2.35),
                                                                               (0.42, 2.6), (0.0, 2.62))], PL.p(x, y, H), segs=16)
frame_box('beam', PT - PW / 2, PT + PW / 2, PS - PW / 2 + 0.2, PS - PW / 2 + 0.5, H + 2.62, H + 2.95)
frame_box('beam', PT - PW / 2, PT + PW / 2, PS + PW / 2 - 0.5, PS + PW / 2 - 0.2, H + 2.62, H + 2.95)
frame_box('beam', PT - PW / 2 + 0.2, PT - PW / 2 + 0.5, PS - PW / 2, PS + PW / 2, H + 2.62, H + 2.95)
frame_box('beam', PT + PW / 2 - 0.5, PT + PW / 2 - 0.2, PS - PW / 2, PS + PW / 2, H + 2.62, H + 2.95)
ROOF = bmesh.new()
o = PW / 2 + 0.7
add_prism(ROOF, [ROOF.verts.new(PL.p(*at(PT + dt, PS + ds), H + 2.95)) for dt, ds in ((-o, -o), (o, -o), (o, o), (-o, o))],
          [ROOF.verts.new(PL.p(*at(PT + dt, PS + ds), H + 4.9)) for dt, ds in ((-0.05, -0.05), (0.05, -0.05), (0.05, 0.05), (-0.05, 0.05))])
finish('pavilionRoof', ROOF, M['tlRoof'], bevel=0.05 * S)

# ------------------------------------------------------------------ the arch hung with love locks
AT, AS = 6.5, 3.2
for dt in (-1.3, 1.3):
    cylinder(f'archPost{dt:+.0f}', M['tlArch'], 0.08 * S, 2.1 * S, PL.p(*at(AT + dt, AS), H), segs=10)
arc = [PL.p(*at(AT + 1.3 * math.cos(math.pi * k / 16), AS), H + 2.1 + 1.3 * math.sin(math.pi * k / 16)) for k in range(17)]
tube('archBow', M['tlArch'], arc, 0.08 * S).data.use_fill_caps = True
LOCKS = {'tlGold': bmesh.new(), 'tlSilver': bmesh.new(), 'tlBlue': bmesh.new(), 'tlGreen': bmesh.new()}


def lock(p, a):
    bmesh.ops.create_cube(LOCKS[rng.choice(('tlGold', 'tlGold', 'tlSilver', 'tlSilver', 'tlBlue', 'tlGreen'))], size=1.0,
                          matrix=Matrix.Translation(p) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.16 * S, 0.07 * S, 0.2 * S, 1.0)))


for k in range(1, 16):                                                 # locks clustered round the arch's bow and up its posts
    th = math.pi * k / 16
    for _ in range(5):
        dr = rng.uniform(-0.15, 0.15)
        lock(PL.p(*at(AT + (1.3 + dr) * math.cos(th), AS + rng.uniform(-0.12, 0.12)), H + 2.1 + (1.3 + dr) * math.sin(th) - 0.12), A)
for dt in (-1.3, 1.3):
    for _ in range(18):
        lock(PL.p(*at(AT + dt + rng.uniform(-0.14, 0.14), AS + rng.uniform(-0.12, 0.12)), H + rng.uniform(0.4, 2.0)), A)
for t, s in LOCK_SPOTS[:-1]:                                           # and along the cliff-top railing
    for _ in range(6):
        lock(PL.p(*at(t + rng.uniform(0.0, 0.9), s + rng.uniform(-0.06, 0.06)), H + rng.choice((1.05, 0.69, 0.35)) - 0.12), A)
for name, bm in LOCKS.items():
    finish(f'locks{name}', bm, M[name])

# ------------------------------------------------------------------ jungle, palms, cliff growth, rocks at the foot
ROUND = {}


def round_blob(role, x, y, z, r, squat=1.0):
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


FRONDS = bmesh.new()


def palm(x, y, h, lean):
    """A coconut palm: a curving trunk, a crown of arching fronds, smooth and folded down their midribs,
    and its nuts."""
    z0 = g(x, y)
    lx, ly = math.cos(lean) * 0.18 * h, math.sin(lean) * 0.18 * h
    top = (x + lx, y + ly, z0 + h)
    tube(f'palmTrunk{x:+.0f}{y:+.0f}', M['trunk'], [PL.p(x, y, z0 - 0.2), PL.p(x + lx * 0.3, y + ly * 0.3, z0 + h * 0.5), PL.p(*top)], 0.2 * S).data.use_fill_caps = True
    for j in range(11):
        a = 2 * math.pi * j / 11 + rng.uniform(-0.15, 0.15)
        L, droop = rng.uniform(2.4, 3.0), rng.uniform(1.0, 1.5)
        ca, sa = math.cos(a), math.sin(a)
        rows = []
        for k in range(7):
            t = k / 6
            w = 0.36 * math.sin(math.pi * min(1.0, t * 1.15)) + 0.04
            cx, cy = top[0] + ca * L * t, top[1] + sa * L * t
            cz = top[2] + 0.5 * t - droop * t * t
            rows.append([FRONDS.verts.new(PL.p(cx - sa * w * s, cy + ca * w * s, cz - 0.12 * abs(s) * w)) for s in (-1.0, 0.0, 1.0)])
        for r0, r1 in zip(rows, rows[1:]):
            for i in range(2):
                FRONDS.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    for j in range(4):
        a = 2 * math.pi * j / 4 + 0.4
        round_blob('nut', top[0] + 0.25 * math.cos(a), top[1] + 0.25 * math.sin(a), top[2] - 0.3, 0.16)


for t, s, h in ((-13.5, 5.5, 7.0), (13.0, 4.5, 6.6), (-3.0, 9.5, 7.4), (10.0, 9.0, 6.8)):
    x, y = at(t, s)
    palm(x, y, h, rng.uniform(0, 2 * math.pi))
finish('palmFronds', FRONDS, M['palm'], smooth_all=True)
placed = 0
for _ in range(4000):                                                  # the jungle behind and at the sides
    if placed >= 30:
        break
    x, y = rng.uniform(-21.0, 21.0), rng.uniform(-21.0, 21.0)
    t, s = frame(x, y)
    if PL.r(x, y) > PL.reach - 3.2 or s - edge(t) < 2.5 or (s < 11.0 and abs(t) < 14.0):
        continue
    placed += 1
    h, r = rng.uniform(3.5, 5.5), rng.uniform(1.8, 2.6)
    tube(f'tree{placed}', M['tlBark'], [PL.p(x, y, g(x, y) - 0.2), PL.p(x, y, g(x, y) + h * 0.6)], 0.16 * S).data.use_fill_caps = True
    role = rng.choice(('leaf', 'leafB', 'leafC'))
    round_blob(role, x, y, g(x, y) + h * 0.75, r * 0.7, 0.75)
    for j in range(5):
        a = 2 * math.pi * j / 5 + rng.uniform(0.0, 0.6)
        round_blob(role, x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), g(x, y) + h * rng.uniform(0.6, 0.72), r * 0.5, 0.75)
for t in (-16.5, -14.0, -12.5, -9.5, -7.5, 12.5, 14.0, 16.0):           # shrubs on the cliff's ledge
    if ledge(t) < 0.4:
        continue
    x, y = at(t, edge(t) - 0.45 - ledge(t) * 0.5)
    if PL.r(x, y) < PL.reach - 1.5:
        r = rng.uniform(0.45, 0.7)
        round_blob('leafB', x, y, H - 2.6 + r * 0.3, r, 0.6)
for t, s in ((-11.0, 1.5), (-4.0, 4.6), (3.0, 4.8), (10.0, 1.6)):      # planters and benches on the plaza
    frame_box('planter', t - 0.9, t + 0.9, s - 0.6, s + 0.6, H - 0.1, H + 0.5)
    x, y = at(t, s)
    round_blob('leafC', x, y, H + 0.75, 0.75, 0.7)
for t, s in ((-1.0, 1.2), (2.5, 1.2), (-6.5, 4.6)):
    frame_box('beam', t - 0.8, t + 0.8, s - 0.2, s + 0.2, H + 0.4, H + 0.5)
    frame_box('fascia', t - 0.7, t - 0.55, s - 0.15, s + 0.15, H, H + 0.4)
    frame_box('fascia', t + 0.55, t + 0.7, s - 0.15, s + 0.15, H, H + 0.4)
STONES = bmesh.new()
for t in (-14.0, -9.5, -3.0, 3.5, 9.0, 13.5, -6.5, 6.0):               # fallen blocks at the cliff's foot
    x, y = at(t + rng.uniform(-0.6, 0.6), edge(t) - rng.uniform(1.7, 2.8))
    if PL.r(x, y) > PL.reach - 1.5:
        continue
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=1.0)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), 0.0))
    for v in tmp.verts:
        v.co *= 1.0 + 0.25 * noise.noise(v.co * 1.5 + off)
    r = rng.uniform(0.6, 1.1)
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, SEA)) @ Matrix.Diagonal((r * S, r * 0.8 * S, r * 0.7 * S, 1.0)), verts=tmp.verts)
    me = bpy.data.meshes.new('stoneTmp')
    tmp.to_mesh(me)
    tmp.free()
    STONES.from_mesh(me)
    bpy.data.meshes.remove(me)
finish('footStones', STONES, M['tlKarst'])

K.people([(*at(t, s), z) for t, s, z in ((-3.0, -4.6, UP), (0.6, -5.2, UP), (-1.5, -2.6, UP), (7.0, -6.2, LOW), (9.6, -4.6, LOW), (8.0, -2.4, LOW),
                                          (4.2, 1.8, H), (6.0, 2.4, H), (7.4, 2.2, H), (-6.0, 1.8, H), (-2.5, 3.5, H), (-10.0, 2.0, H))],
         PL.people_scale(1.0), seed=1520)
K.build({'concrete': M['tlConcrete'], 'beam': M['tlBeam'], 'fascia': M['tlFascia'], 'planter': M['tlPlanter']})
ROUND_MATS = {'nut': M['tlNut'], 'leaf': M['tlLeaf'], 'leafB': M['tlLeafB'], 'leafC': M['tlLeafC']}
for role, blobs in ROUND.items():
    blob_cloud(f'tl{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('two-lovers-point')
