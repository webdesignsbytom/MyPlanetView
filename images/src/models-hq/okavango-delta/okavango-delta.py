# The Okavango Delta in the high-quality look (hq.py, parts.py), laid out in metres: a close patch of the
# delta's permanent swamp, the clear water filling it in winding channels and open lagoons between the
# papyrus, its feathery heads crowding the banks, and the reed beds and wet grass of the floodplain; lily
# pads with their flowers in the still water; an island raised out of it with its sandy edge, its real
# fan palms, its tall termite mound with a bush rooted in it; two elephants wading in the lagoon, the
# calf beside its mother, her trunk down to drink; a pod of hippos half under water; and a mokoro, the
# dugout canoe, poled along the channel by its poler standing at the stern, a visitor sitting in it.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P okavango-delta.py -- okavango-delta-1024.png 1024 okavango-delta.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.07, origin=(0.0, 0.0))
S = PL.S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def wet(mat, z_line, dark, amount):
    """The colour darker below z_line metres: wet and muddy where the animal has stood in the water."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    src = base_.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    xyz = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], xyz.inputs['Vector'])
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(xyz.outputs['Z'], r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = G + (z_line + 0.15) * S, G + (z_line - 0.15) * S
    r.inputs['To Max'].default_value = amount
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(r.outputs['Result'], m.inputs['Factor'])
    l.new(src, m.inputs[6])
    m.inputs[7].default_value = lin(dark)
    l.new(m.outputs[2], base_)


ZW, BED, FLOOD = -0.15, -1.0, 0.18                  # the water's level, the lagoons' bed, the floodplain's ground
SKIN = material('okSkin', '#7c746d', 0.85, vary='#6e6760', vary_scale=14, bump=1.1, bump_scale=220)
wet(SKIN, ZW + 1.1, '#554c44', 0.7)
M['okSkin'] = SKIN
M['okHippo'] = material('okHippo', '#6a5e56', 0.4, vary='#5e534c', vary_scale=14, bump=0.6, bump_scale=200, coat=0.5)
M['okIvory'] = material('okIvory', '#e8dfc8', 0.5)
M['okWater'] = material('okWater', '#2f6a78', 0.05, vary='#3a7784', vary_scale=4, bump=0.06, bump_scale=60, coat=0.7)
M['okBed'] = material('okBed', '#6e6a52', 0.9, vary='#605c47', vary_scale=20, bump=0.6, bump_scale=200)
M['okBank'] = material('okBank', '#6a5f49', 0.95, vary='#5c523f', vary_scale=20, bump=0.8, bump_scale=200)
M['okFlood'] = material('okFlood', '#7f9a45', 0.95, vary='#71893d', vary_scale=14, bump=0.7, bump_scale=300)
M['okIsland'] = material('okIsland', '#a8a45e', 0.95, vary='#999452', vary_scale=14, bump=0.6, bump_scale=300)
M['okSand'] = material('okSand', '#d8caa2', 0.9, vary='#c9ba92', vary_scale=40, bump=0.4, bump_scale=300)
M['okReed'] = material('okReed', '#6f8f3a', 0.8, vary='#628133', vary_scale=10)
M['okReedDry'] = material('okReedDry', '#a99d5c', 0.85, vary='#988c50', vary_scale=10)
M['okPapyrus'] = material('okPapyrus', '#5e8a33', 0.75, vary='#527a2c', vary_scale=10)
M['okPapyrusHead'] = material('okPapyrusHead', '#8fb04a', 0.8, vary='#7fa041', vary_scale=10)
M['okPad'] = material('okPad', '#4d7a30', 0.4, vary='#436c2a', vary_scale=8, coat=0.3)
M['okFlower'] = material('okFlower', '#e9ecf5', 0.5)
M['okFlowerBlue'] = material('okFlowerBlue', '#9fb4e0', 0.5)
M['okMound'] = cavity(material('okMound', '#a38c6c', 0.95, vary='#927c5e', vary_scale=10, bump=1.0, bump_scale=120), 0.05, 0.45)
M['okFrond'] = material('okFrond', '#7c9a52', 0.6, vary='#6e8b49', vary_scale=6, bump=0.3, bump_scale=120)
M['okFrondDead'] = material('okFrondDead', '#8f7a55', 0.8, vary='#7f6b4a', vary_scale=6)
M['okPalmTrunk'] = cavity(banded(material('okPalmTrunk', '#857a6c', 0.85, vary='#766c5f', vary_scale=20, bump=0.6, bump_scale=120), 'Z',
                                 0.314 / (0.12 * S), strength=1.0), 0.03, 0.5)
M['okBush'] = material('okBush', '#4d6a30', 0.9, vary='#435d2a', vary_scale=10, bump=0.8, bump_scale=160)
M['okMokoro'] = cavity(material('okMokoro', '#6f5235', 0.75, vary='#5f452c', vary_scale=60, bump=0.4, bump_scale=200), 0.02, 0.6)
M['okPole'] = material('okPole', '#a08a62', 0.7)

# ------------------------------------------------------------------ the water's lie: channels and lagoons
CHANNELS = [([(-4.0, -23.0), (-3.0, -15.0), (0.0, -9.0), (2.0, -4.0)], 2.3),
            ([(9.0, 5.5), (12.5, 11.0), (14.5, 16.0), (16.0, 22.0)], 1.8),
            ([(-3.0, 1.5), (-9.0, 1.0), (-15.0, -2.0), (-23.0, -3.5)], 1.7),
            ([(7.0, -3.0), (10.5, -7.0)], 1.3)]
LAGOONS = [(3.0, 2.0, 8.5, 6.0, 0.25), (12.0, -10.0, 4.2, 3.4, -0.4), (-11.0, -9.5, 3.4, 2.6, 0.5)]
ISLE = (-10.0, 10.0, 7.0, 5.2, 0.3)                  # the island: its middle, its half-length and half-width, its turn


def seg_distance(mx, my, pts):
    best = 99.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((mx - ax) * dx + (my - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(mx - ax - dx * t, my - ay - dy * t))
    return best


def ellipse_q(x, y, e):
    cx, cy, a, b, rot = e
    u = (x - cx) * math.cos(rot) + (y - cy) * math.sin(rot)
    v = -(x - cx) * math.sin(rot) + (y - cy) * math.cos(rot)
    return math.hypot(u / a, v / b)


def shore(x, y):
    """How far (x, y) is from the open water, in metres: below 0 out in the water."""
    wob = 0.35 * math.sin(0.9 * x + 0.3) * math.sin(0.8 * y - 0.5)
    best = min(seg_distance(x, y, pts) - w for pts, w in CHANNELS)
    for e in LAGOONS:
        best = min(best, (ellipse_q(x, y, e) - 1.0) * min(e[2], e[3]))
    return best + wob


def isle(x, y):
    """1 in the island's middle, 0 at its edge, below 0 off it."""
    return 1.0 - ellipse_q(x, y, ISLE)


def ground(x, y):
    d = shore(x, y)
    z = BED + (FLOOD + 0.08 * math.sin(0.5 * x) * math.sin(0.6 * y) - BED) * smooth((d + 0.5) / 1.4)
    i = isle(x, y)
    if i > 0.0:                                         # the island rising out of the floodplain
        z = max(z, FLOOD + 0.75 * smooth(i / 0.3) + 0.12 * math.sin(0.7 * x + 0.2) * smooth(i / 0.5))
    return z


def pick(z, nz, x, y):
    mx, my, zm = x / S + PL.ox, y / S + PL.oy, z / S
    if zm < ZW + 0.06:
        return 0
    i = isle(mx, my)
    if 0.0 < i < 0.16 and zm < FLOOD + 0.5:
        return 3
    if nz < 0.85:
        return 1
    return 4 if i > 0.0 else 2


NAMES = ['okBed', 'okBank', 'okFlood', 'okSand', 'okIsland']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=300, segs=900, side=1)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
K.clipped('water', [(-40.0, -40.0), (40.0, -40.0), (40.0, 40.0), (-40.0, 40.0)], ZW - 0.06, ZW)


def local(x0, y0, h):
    """A function placing points given in an animal's or a boat's own frame (forward, left, up) at (x0, y0) facing h."""
    c, s_ = math.cos(h), math.sin(h)
    return lambda f, l, z: PL.p(x0 + c * f - s_ * l, y0 + s_ * f + c * l, z)


def tapered(name, mat, pts, radii, segs=12):
    """A round limb through pts (world points), its radius running through radii."""
    rings = []
    for k, (p, r) in enumerate(zip(pts, radii)):
        a = pts[max(0, k - 1)]
        b = pts[min(len(pts) - 1, k + 1)]
        d = (b - a).normalized()
        side = d.cross(Vector((0.0, 0.0, 1.0)))
        if side.length < 1e-4:
            side = Vector((1.0, 0.0, 0.0))
        side.normalize()
        up = side.cross(d).normalized()
        rings.append([p + (side * math.cos(2 * math.pi * j / segs) + up * math.sin(2 * math.pi * j / segs)) * r * S for j in range(segs)])
    loft(name, mat, rings)


# ------------------------------------------------------------------ the elephants
def elephant(name, x, y, h, sc, drinking):
    """An African elephant standing on the lagoon's bed at (x, y) facing h, sc times a cow's size; her
    trunk down into the water if `drinking`, else curled at the tip."""
    at = local(x, y, h)
    zb = ground(x, y)
    body = ((-1.75, 0.3, 0.45, 2.0), (-1.5, 0.75, 0.85, 1.95), (-0.9, 0.95, 1.0, 1.95), (-0.2, 1.0, 1.05, 2.0), (0.5, 0.98, 1.05, 2.1),
            (1.1, 0.85, 0.95, 2.2), (1.45, 0.55, 0.72, 2.3), (1.62, 0.22, 0.35, 2.35))
    loft(name + 'Body', SKIN, [[at(sc * f, sc * w * math.cos(2 * math.pi * j / 20), zb + sc * (c + hh * math.sin(2 * math.pi * j / 20)))
                                for j in range(20)] for f, w, hh, c in body])
    head = [(at(sc * 1.95, 0.0, zb + sc * 2.55), 0.72 * sc * S, 1.1), (at(sc * 2.3, 0.0, zb + sc * 2.2), 0.45 * sc * S, 1.2)]
    blob_cloud(name + 'Head', SKIN, head, subdivisions=3)
    for side in (-1.0, 1.0):                            # the great ears, spread a little from the head
        ear = [(-0.95, 2.0), (-0.8, 1.6), (-0.3, 1.45), (0.15, 1.8), (0.25, 2.6), (0.05, 3.2), (-0.55, 3.3), (-0.95, 2.9)]
        ex, ey = x + math.cos(h) * sc * 1.75 - math.sin(h) * sc * side * 0.62, y + math.sin(h) * sc * 1.75 + math.cos(h) * sc * side * 0.62
        ea = h + side * 0.35
        K.relief('skin', ex, ey, -math.sin(ea) * side, math.cos(ea) * side, -0.06 * sc, 0.06 * sc, [(-u * side * sc, zb + z * sc) for u, z in ear])
        for leg_f in (1.0, -1.1):                       # the legs, the front ones a little thicker
            tapered(f'{name}Leg{side}{leg_f}', SKIN, [at(sc * leg_f, sc * side * 0.5, zb - 0.2), at(sc * leg_f, sc * side * 0.5, zb + sc * 0.9),
                                                       at(sc * leg_f, sc * side * 0.48, zb + sc * 1.9)], [0.38 * sc, 0.33 * sc, 0.36 * sc])
        tapered(f'{name}Tusk{side}', M['okIvory'], [at(sc * 2.3, sc * side * 0.27, zb + sc * 2.0), at(sc * 2.7, sc * side * 0.33, zb + sc * 1.6),
                                                    at(sc * 3.0, sc * side * 0.3, zb + sc * 1.72)], [0.09 * sc, 0.07 * sc, 0.025 * sc], segs=8)
    if drinking:                                        # down into the water
        trunk = [at(sc * f, 0.0, zb + sc * z) for f, z in ((2.55, 2.3), (2.8, 1.6), (2.85, 0.8))] + [at(sc * 2.75, 0.0, ZW - 0.2)]
    else:                                               # hanging, its tip curled up
        trunk = [at(sc * f, 0.0, zb + sc * z) for f, z in ((2.55, 2.3), (2.85, 1.7), (2.95, 1.1), (3.15, 0.85), (3.3, 1.05))]
    tapered(name + 'Trunk', SKIN, trunk, [sc * r for r in (0.32, 0.24, 0.17, 0.12, 0.1)[:len(trunk)]])
    tapered(name + 'Tail', SKIN, [at(sc * -1.7, 0.0, zb + sc * 2.35), at(sc * -1.9, 0.0, zb + sc * 1.8), at(sc * -1.95, 0.0, zb + sc * 1.25)],
            [0.06 * sc, 0.05 * sc, 0.07 * sc], segs=8)


elephant('cow', 0.5, -0.6, math.radians(200.0), 1.0, True)
elephant('calf', 3.4, -1.4, math.radians(196.0), 0.55, False)

# ------------------------------------------------------------------ the hippos, half under water
HIPPOS = []
for x, y, h, sc in ((6.4, 0.6, math.radians(150.0), 1.0), (8.4, 3.0, math.radians(200.0), 0.95), (8.0, -1.4, math.radians(110.0), 0.85), (10.2, 1.2, 2.6, 0.7)):
    at = local(x, y, h)
    HIPPOS += [(at(0.0, 0.0, ZW - 0.45 * sc), 1.15 * sc * S, 0.55), (at(1.2 * sc, 0.0, ZW - 0.12), 0.55 * sc * S, 0.75),
               (at(1.75 * sc, 0.0, ZW - 0.12), 0.48 * sc * S, 0.65)]
    for side in (-1.0, 1.0):                           # the ears and the eyes, just out of the water
        HIPPOS += [(at(1.0 * sc, side * 0.28 * sc, ZW + 0.3 * sc), 0.1 * sc * S, 1.3), (at(1.3 * sc, side * 0.27 * sc, ZW + 0.24 * sc), 0.11 * sc * S, 0.9)]
blob_cloud('hippos', M['okHippo'], HIPPOS, subdivisions=3)

# ------------------------------------------------------------------ the papyrus and the reeds, as one mesh of thin blades
GB = bmesh.new()
rng = random.Random(2161)


def blade(x, y, z, h, a, lean, w, kind):
    """One thin blade from (x, y, z), h tall, leaning `lean` toward a."""
    tx, ty = x + lean * math.cos(a), y + lean * math.sin(a)
    px, py = -math.sin(a) * w, math.cos(a) * w
    f = GB.faces.new((GB.verts.new(PL.p(x - px, y - py, z)), GB.verts.new(PL.p(x + px, y + py, z)), GB.verts.new(PL.p(tx, ty, z + h))))
    f.material_index = kind


for gx in range(-62, 63):
    for gy in range(-62, 63):
        x, y = gx * 0.34 + rng.uniform(-0.15, 0.15), gy * 0.34 + rng.uniform(-0.15, 0.15)
        if PL.r(x, y) > PL.reach - 0.8 or isle(x, y) > -0.05:
            continue
        d = shore(x, y)
        far = smooth((y + 6.0) / 14.0)                  # taller to the back, so the water in front shows
        if 0.35 < d < 2.6 and rng.random() < 0.42:      # papyrus along the banks: a stem and its head of rays
            hp = (1.5 + 1.6 * far) * rng.uniform(0.8, 1.1)
            a, lean = rng.uniform(0.0, 6.28), rng.uniform(0.0, 0.3)
            blade(x, y, ground(x, y), hp, a, lean, 0.03, 2)
            tx, ty, tz = x + lean * math.cos(a), y + lean * math.sin(a), ground(x, y) + hp
            for k in range(9):
                b = 2 * math.pi * k / 9 + rng.uniform(-0.2, 0.2)
                ln = rng.uniform(0.35, 0.55)
                ex, ey, ox, oy = tx + ln * math.cos(b), ty + ln * math.sin(b), 0.06 * math.sin(b), 0.06 * math.cos(b)
                tri = (PL.p(tx, ty, tz), PL.p(ex - ox, ey + oy, tz - 0.12), PL.p(ex + ox, ey - oy, tz - 0.12))
                f = GB.faces.new([GB.verts.new(q) for q in tri])
                f.material_index = 3
        elif d >= 2.6 and rng.random() < 0.1:           # tufts of reed and grass on the floodplain
            hr = (0.7 + 1.3 * far) * rng.uniform(0.7, 1.1)
            for k in range(7):
                blade(x + rng.uniform(-0.15, 0.15), y + rng.uniform(-0.15, 0.15), ground(x, y), hr * rng.uniform(0.7, 1.0), rng.uniform(0.0, 6.28),
                      rng.uniform(0.1, 0.45), 0.035, 1 if k % 3 == 0 else 0)
multi('swamp', GB, [M['okReed'], M['okReedDry'], M['okPapyrus'], M['okPapyrusHead']], smooth=False)

# ------------------------------------------------------------------ the lily pads and their flowers
PB = bmesh.new()
FLOWERS, BLUE = [], []
for cx, cy, n, spread in ((12.0, -10.0, 26, 3.0), (-11.0, -9.5, 22, 2.6), (3.5, -3.2, 10, 1.8), (5.0, 7.0, 12, 2.6), (-7.0, 0.5, 8, 1.6)):
    for k in range(n):
        x, y = cx + rng.gauss(0.0, spread * 0.5), cy + rng.gauss(0.0, spread * 0.5)
        if shore(x, y) > -0.4 or PL.r(x, y) > PL.reach - 1.0:
            continue
        r, notch = rng.uniform(0.25, 0.45), rng.uniform(0.0, 6.28)
        centre = PB.verts.new(PL.p(x, y, ZW + 0.015))
        rim = [PB.verts.new(PL.p(x + r * math.cos(notch + 0.25 + 5.8 * j / 14), y + r * math.sin(notch + 0.25 + 5.8 * j / 14), ZW + 0.015)) for j in range(15)]
        for a, b in zip(rim, rim[1:]):
            PB.faces.new((centre, a, b))
        if k % 5 == 0:
            (BLUE if k % 10 == 0 else FLOWERS).append((PL.p(x + 0.15, y, ZW + 0.08), 0.11 * S, 0.7))
multi('lilyPads', PB, [M['okPad']], smooth=False)
blob_cloud('lilies', M['okFlower'], FLOWERS, subdivisions=2)
blob_cloud('blueLilies', M['okFlowerBlue'], BLUE, subdivisions=2)

# ------------------------------------------------------------------ the island: its palms, its termite mound, its bushes
FB = bmesh.new()


def fan(base, yaw, pitch, lp, rl, kind):
    """A fan leaf of the real fan palm: its stalk lp long rising at `pitch` toward `yaw`, the round
    pleated fan rl across at its end."""
    dx, dy = math.cos(yaw), math.sin(yaw)
    bx, by, bz = base
    px, py, pz = bx + lp * math.cos(pitch) * dx, by + lp * math.cos(pitch) * dy, bz + lp * math.sin(pitch)
    pb = pitch - 0.5
    ux, uy, uz = math.cos(pb) * dx, math.cos(pb) * dy, math.sin(pb)
    nx, ny, nz = -math.sin(pb) * dx, -math.sin(pb) * dy, math.cos(pb)
    f = FB.faces.new([FB.verts.new(q) for q in (PL.p(bx - 0.05 * dy, by + 0.05 * dx, bz), PL.p(bx + 0.05 * dy, by - 0.05 * dx, bz), PL.p(px, py, pz))])
    f.material_index = kind
    centre = FB.verts.new(PL.p(px, py, pz))
    ribs = []
    for k in range(17):
        a = -2.3 + 4.6 * k / 16
        r = rl * (1.0 if k % 2 == 0 else 0.86)
        lift = 0.07 * r * (1.0 if k % 2 else -1.0)
        along, across = r * math.cos(a), r * math.sin(a)
        qx, qy = px + along * ux - across * dy + lift * nx, py + along * uy + across * dx + lift * ny
        ribs.append(FB.verts.new(PL.p(qx, qy, pz + along * uz + lift * nz - 0.2 * rl)))
    for a, b in zip(ribs, ribs[1:]):
        FB.faces.new((centre, a, b)).material_index = kind


for k, (x, y, hp) in enumerate(((-12.5, 11.0, 9.5), (-8.5, 12.8, 8.0), (-6.4, 8.8, 10.5))):
    z0 = ground(x, y)
    tx, ty = x + 0.4 * math.cos(k), y + 0.4 * math.sin(k)       # leaning a little, each its own way
    tapered(f'palmTrunk{k}', M['okPalmTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.1 * math.cos(k), y + 0.1 * math.sin(k), z0 + 0.5 * hp),
                                                 PL.p(tx, ty, z0 + hp)], [0.28, 0.2, 0.18], segs=10)
    for j in range(16):
        g = j / 15
        fan((tx, ty, z0 + hp), 2.39996 * j + k, math.radians(70.0 - 95.0 * g), 1.3, 1.25, 0 if g < 0.8 else 1)
    for j in range(5):                                  # the skirt of dead leaves hanging under the crown
        fan((tx, ty, z0 + hp - 0.2), 1.3 * j + k, math.radians(-80.0), 0.6, 1.0, 1)
multi('palmFans', FB, [M['okFrond'], M['okFrondDead']], smooth=False)
MX, MY = -12.0, 7.2                                     # the termite mound, its main chimney and two lesser ones
zm = ground(MX, MY)
for k, (dx, dy, hm, rb) in enumerate(((0.0, 0.0, 4.2, 1.9), (0.9, 0.5, 2.6, 0.9), (-0.8, 0.6, 2.0, 0.8))):
    rings = []
    for j in range(9):
        f = j / 8
        r = rb * (1.0 - 0.82 * f ** 0.8)
        ts = [2 * math.pi * i / 20 for i in range(20)]
        rs = [r * (1.0 + 0.12 * math.sin(4 * t + k + 3 * f)) for t in ts]
        rings.append([PL.p(MX + dx + q * math.cos(t) + 0.15 * f * math.sin(k), MY + dy + q * math.sin(t), zm - 0.3 + f * (hm + 0.3)) for q, t in zip(rs, ts)])
    loft(f'mound{k}', M['okMound'], rings)
BUSH = []
for x, y, r in ((-13.4, 7.8, 1.1), (-12.8, 6.4, 0.9), (-7.0, 13.6, 1.2), (-14.0, 12.4, 1.0), (-9.6, 7.2, 0.8), (-15.0, 9.6, 0.9)):
    BUSH.append((PL.p(x, y, ground(x, y) + 0.5 * r), r * S, 0.8))
    BUSH.append((PL.p(x + 0.6 * r, y - 0.3 * r, ground(x, y) + 0.4 * r), 0.7 * r * S, 0.8))
blob_cloud('bushes', M['okBush'], BUSH, subdivisions=2)

# ------------------------------------------------------------------ the mokoro and its poler
MXK, MYK, MH = -2.0, -12.5, math.radians(62.0)
at = local(MXK, MYK, MH)
rings = []
for i in range(17):
    f = i / 16
    w = 0.36 * max(0.08, math.sin(math.pi * f) ** 0.5)
    zt = ZW + 0.28 + 0.08 * (2 * f - 1) ** 4
    rings.append([at((f - 0.5) * 5.6, l, z) for l, z in ((-w, zt), (-0.9 * w, ZW - 0.05), (0.0, ZW - 0.22), (0.9 * w, ZW - 0.05), (w, zt),
                                                         (0.75 * w, zt - 0.02), (0.65 * w, ZW + 0.05), (-0.65 * w, ZW + 0.05), (-0.75 * w, zt - 0.02))])
loft('mokoro', M['okMokoro'], rings)
tube('pole', M['okPole'], [at(-1.9, 0.35, ZW + 1.7), at(-3.4, 0.7, ZW - 0.6)], 0.045 * S)
SPOTS = [(MXK - 2.0 * math.cos(MH), MYK - 2.0 * math.sin(MH), ZW + 0.05),          # the poler standing at the stern
         (MXK + 0.4 * math.cos(MH), MYK + 0.4 * math.sin(MH), ZW - 0.45)]          # a visitor sitting low in the middle
K.people(SPOTS, PL.people_scale(1.0), seed=2161)
K.build({'water': M['okWater'], 'skin': SKIN})

# turned a little, so the elephants stand side-on to the camera
R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world

render('okavango-delta')
