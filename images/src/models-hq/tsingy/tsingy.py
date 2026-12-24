# The Tsingy de Bemaraha in the high-quality look (hq.py, parts.py), laid out in metres, after the toon:
# a close patch of Madagascar's grey limestone needles, two tightly packed massifs and a lower one behind,
# their blades sharp-tipped and fluted by the rain, split by deep fissures along the joints of the rock,
# the canyon between the two with forest in its floor and in every gully. The suspension bridge of
# planks and rope slung across the canyon between two platforms, the walkways on to either side threading
# through the pinnacles on their posts, visitors on them, a white sifaka sitting at the bridge's end;
# the dry forest round the massifs.
# Run: blender -b --factory-startup -P tsingy.py -- tsingy-1024.png 1024 tsingy.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(186667)


def limestone(name, base, vary, streak, stain):
    """Grey tsingy limestone: mottled, with dark streaks and paler stains running down its steep faces."""
    mat = material(name, base, 0.9, vary=vary, vary_scale=0.3 / S, bump=0.7, bump_scale=1.5 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    src = col.links[0].from_socket
    coord = n.new('ShaderNodeTexCoord')
    for colour, across, down, lo, hi in ((streak, 0.35, 8.0, 0.52, 0.68), (stain, 2.0, 5.0, 0.55, 0.7)):
        stretch = n.new('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = (1.0 / (across * S), 1.0 / (across * S), 1.0 / (down * S))
        l.new(coord.outputs['Object'], stretch.inputs[0])
        tex = n.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 1.0
        tex.inputs['Detail'].default_value = 4.0
        l.new(stretch.outputs['Vector'], tex.inputs['Vector'])
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = lo, (1.0, 1.0, 1.0, 1.0)
        ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = hi, lin(colour)
        l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = 1.0
        l.new(src, mix.inputs[6])
        l.new(ramp.outputs['Color'], mix.inputs[7])
        src = mix.outputs[2]
    l.new(src, col)
    return mat


M['tsRock'] = limestone('tsRock', '#95989a', '#85898b', '#4c4f52', '#c9c6bd')
M['tsFloor'] = material('tsFloor', '#5d6a3d', 0.95, vary='#6b7444', vary_scale=0.1 / S, bump=0.5, bump_scale=1.0 / S)
M['tsGround'] = material('tsGround', '#7a8a4c', 0.95, vary='#8a8f55', vary_scale=0.06 / S, bump=0.4, bump_scale=1.0 / S)
M['tsLeaf'] = material('tsLeaf', '#3e7637', 0.85, vary='#4a8440', vary_scale=0.15 / S, bump=0.4, bump_scale=0.6 / S)
M['tsLeaf2'] = material('tsLeaf2', '#5a8a3f', 0.85, vary='#679649', vary_scale=0.15 / S, bump=0.4, bump_scale=0.6 / S)
M['tsPlank'] = material('tsPlank', '#8c6b4a', 0.8, vary='#7d5f41', vary_scale=0.5 / S)
M['tsRope'] = material('tsRope', '#a08a63', 0.85)
M['tsRail'] = material('tsRail', '#6c7174', 0.5, metallic=0.4)
M['tsFur'] = material('tsFur', '#f1eee5', 0.8)
M['tsFace'] = material('tsFace', '#2b2724', 0.7)

# ------------------------------------------------------------------ the plan
ZG = 1.0                                                       # the gullies' floor
ZB = 15.0                                                      # the bridge's ends
MASSIFS = ((-13.0, 0.0, 13.0, 15.5, 1.0), (14.0, 1.0, 13.0, 15.5, 1.0), (1.0, 19.0, 11.0, 7.5, 0.75))   # x, y, half-axes, how tall
A, B = (-5.6, 5.4), (7.2, 7.2)                                 # the bridge's ends
WALKS = (((-5.6, 5.4), (-9.0, 3.6), (-12.8, 5.0)), ((7.2, 7.2), (10.6, 8.8), (13.8, 7.0)))
SAG = 1.3


def canyon_x(y):
    return 1.0 + 1.2 * math.sin(y / 5.0)


# ------------------------------------------------------------------ the needles, as a fine grid of heights
STEP, HALF = 0.2, 32.0
N = round(2 * HALF / STEP) + 1
GX, GY = np.meshgrid(np.linspace(-HALF, HALF, N), np.linspace(-HALF, HALF, N), indexing='ij')
E = np.full(GX.shape, -1.0)                                    # how far inside a massif (1 at its middle, 0 at its edge)
for mx, my, ax, ay, tall in MASSIFS:
    wob = 1.0 + 0.08 * np.sin(np.arctan2(GY - my, GX - mx) * 5.0 + mx)
    E = np.maximum(E, (1.0 - ((GX - mx) / (ax * wob)) ** 2 - ((GY - my) / (ay * wob)) ** 2) * tall)

land = ground_tile(lambda x, y: 0.0, [M['tsGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
H = np.zeros(GX.shape)


def blade(px, py, h, s, nf, ph):
    """Raises a blade to h at (px, py): drawn out along the joints, its sides falling s metres a metre,
    fluted nf times round; worked out only near it."""
    reach = (h / s) ** (1 / 1.3) * 1.6 + 1.0
    rows = np.arange(max(0, round((px - reach + HALF) / STEP)), min(N, round((px + reach + HALF) / STEP) + 1))
    cols = np.arange(max(0, round((py - reach + HALF) / STEP)), min(N, round((py + reach + HALF) / STEP) + 1))
    win = np.ix_(rows, cols)
    du = (GX[win] - px) * 0.866 + (GY[win] - py) * 0.5
    dv = -(GX[win] - px) * 0.5 + (GY[win] - py) * 0.866
    d = np.sqrt((du / 1.5) ** 2 + dv ** 2)
    flute = 3.2 * (0.5 - 0.5 * np.cos(nf * np.arctan2(dv, du) + ph)) * np.clip((d - 0.3) / 2.0, 0.0, 1.0)
    H[win] = np.maximum(H[win], h - s * d ** 1.3 - flute)


for pitch, low, high, s0, s1 in ((2.8, 0.72, 1.0, 3.2, 4.6), (1.6, 0.4, 0.75, 4.0, 6.0)):   # the great blades, then the lesser spikes among them
    count = round(2 * HALF / pitch)
    for i in range(count):
        for j in range(count):
            px, py = -HALF + pitch * (i + rng.uniform(0.15, 0.85)), -HALF + pitch * (j + rng.uniform(0.15, 0.85))
            e = max(MASSIFS, key=lambda m: 1.0 - ((px - m[0]) / m[2]) ** 2 - ((py - m[1]) / m[3]) ** 2)
            inside = 1.0 - ((px - e[0]) / e[2]) ** 2 - ((py - e[1]) / e[3]) ** 2
            if inside > 0.05:
                blade(px, py, (11.0 + 17.0 * math.sqrt(inside)) * e[4] * rng.uniform(low, high), rng.uniform(s0, s1), rng.randint(7, 11), rng.uniform(0.0, 6.3))

U = GX * 0.866 + GY * 0.5                                       # the joints: two sets of fissures, wavy and of varying depth
V = -GX * 0.5 + GY * 0.866
for along, across, gap, deep in ((U, V, 8.5, 0.0), (V, U, 11.0, 2.0)):
    w = across + 1.3 * np.sin(along / 7.0 + deep)
    dist = np.abs(w - gap * np.round(w / gap))
    floor = ZG + 7.0 * (0.5 + 0.5 * np.sin(along / 9.0 + np.round(w / gap) * 1.7))
    H = np.minimum(H, floor + 6.0 * np.maximum(0.0, dist - 0.45))
H = np.minimum(H, ZG + 7.0 * np.maximum(0.0, np.abs(GX - (1.0 + 1.2 * np.sin(GY / 5.0))) - 3.3) + 40.0 * np.maximum(0.0, GY - 14.0))
H = np.minimum(H, 0.3 + 55.0 * np.maximum(E, 0.0))              # the massifs' edges, steep walls down to the forest
for cx, cy in (A, B):                                           # the platforms at the bridge's ends, cut flat
    d = np.hypot(GX - cx, GY - cy)
    H = np.where(d < 1.8, ZB - 0.12, np.maximum(H, ZB - 0.12 - 6.0 * (d - 1.8)))
for walk in WALKS:                                              # the walkways' way cut through the pinnacles
    for k in range(len(walk) - 1):
        (x0, y0), (x1, y1) = walk[k], walk[k + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        t = np.clip(((GX - x0) * (x1 - x0) + (GY - y0) * (y1 - y0)) / (L * L), 0.0, 1.0)
        d = np.hypot(GX - x0 - t * (x1 - x0), GY - y0 - t * (y1 - y0))
        H = np.where(d < 0.9, np.minimum(H, ZB - 0.3), H)
H = np.where(np.hypot(GX, GY) < PL.reach - 1.5, H, 0.0)


def height_at(x, y):
    i, j = round((x + HALF) / STEP), round((y + HALF) / STEP)
    return float(H[i, j])


bm = bmesh.new()
verts = {}
for i in range(N - 1):
    for j in range(N - 1):
        quad = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
        top = max(H[a, b] for a, b in quad)
        if top > 0.08:
            vs = []
            for a, b in quad:
                if (a, b) not in verts:
                    verts[(a, b)] = bm.verts.new(PL.p(float(GX[a, b]), float(GY[a, b]), max(float(H[a, b]), -0.3)))
                vs.append(verts[(a, b)])
            f = bm.faces.new(vs)
            if top < ZG + 1.0:
                f.material_index = 1
multi('needles', bm, [M['tsRock'], M['tsFloor']], smooth=False)


# ------------------------------------------------------------------ the bridge, its platforms and the walkways
AB = math.atan2(B[1] - A[1], B[0] - A[0])
SPAN = math.hypot(B[0] - A[0], B[1] - A[1])


def deck(t, lift=0.0, side=0.0):
    """The point t of the way across the bridge, side metres to its left and lift above its sagging deck."""
    return (A[0] + (B[0] - A[0]) * t - math.sin(AB) * side, A[1] + (B[1] - A[1]) * t + math.cos(AB) * side, ZB - SAG * math.sin(math.pi * t) + lift)


for k in range(1, 30):                                         # the planks
    x, y, z = deck(k / 30)
    K.turned_box('plank', x, y, 0.3, 1.1, z - 0.07, z + 0.01, AB)
for side in (-0.6, 0.6):                                       # the ropes, the hangers
    tube(f'handRope{side}', M['tsRope'], [PL.p(*deck(k / 24, 1.0, side)) for k in range(25)], 0.05 * S)
    tube(f'footRope{side}', M['tsRope'], [PL.p(*deck(k / 24, 0.0, side)) for k in range(25)], 0.05 * S)
    for k in range(1, 12):
        bar(f'hanger{side}{k}', M['tsRope'], PL.p(*deck(k / 12, 0.0, side)), PL.p(*deck(k / 12, 1.0, side)), 0.035 * S)
for cx, cy in (A, B):                                          # the platforms, their posts and rails
    K.box('plank', cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6, ZB - 0.25, ZB)
    for sy in (-1.5, 1.5):
        for sx in (-1.5, 1.5):
            K.box('rail', cx + sx - 0.06, cy + sy - 0.06, cx + sx + 0.06, cy + sy + 0.06, ZB, ZB + 1.1)
        K.box('rail', cx - 1.5, cy + sy - 0.04, cx + 1.5, cy + sy + 0.04, ZB + 1.0, ZB + 1.08)
for walk in WALKS:                                             # the walkways on their posts, railed both sides
    for k in range(len(walk) - 1):
        (x0, y0), (x1, y1) = walk[k], walk[k + 1]
        a, L = math.atan2(y1 - y0, x1 - x0), math.hypot(x1 - x0, y1 - y0)
        K.turned_box('plank', (x0 + x1) / 2, (y0 + y1) / 2, L + 0.6, 1.0, ZB - 0.22, ZB - 0.08, a)
        for side in (-0.5, 0.5):
            px, py = -math.sin(a) * side, math.cos(a) * side
            K.turned_box('rail', (x0 + x1) / 2 + px, (y0 + y1) / 2 + py, L + 0.4, 0.07, ZB + 0.82, ZB + 0.9, a)
            for q in range(round(L / 1.6) + 1):
                t = q / round(L / 1.6)
                x, y = x0 + (x1 - x0) * t + px, y0 + (y1 - y0) * t + py
                K.box('rail', x - 0.05, y - 0.05, x + 0.05, y + 0.05, min(height_at(x, y), ZB - 0.3) - 0.2, ZB + 0.9)

# ------------------------------------------------------------------ the white sifaka at the bridge's end
x, y, z = A[0] - 0.9, A[1] - 0.7, ZB
K.blob('fur', x, y, z + 0.4, 0.24, 1.5)
K.blob('fur', x - 0.03, y - 0.05, z + 0.85, 0.15, 1.0)
K.blob('face', x - 0.06, y - 0.17, z + 0.82, 0.07, 1.0)
bar('sifakaTail', M['tsFur'], PL.p(x + 0.1, y + 0.12, z + 0.2), PL.p(x + 0.15, y + 0.25, z - 0.6), 0.08 * S)


# ------------------------------------------------------------------ the forest: in the gullies and round the massifs
def massif(x, y):
    return max((1.0 - ((x - m[0]) / m[2]) ** 2 - ((y - m[1]) / m[3]) ** 2) for m in MASSIFS)


CROWNS = {'leaf': [], 'leaf2': []}


def crown(x, y, z, r):
    """A tree's crown of two smooth blobs."""
    CROWNS[rng.choice(('leaf', 'leaf2'))].append((PL.p(x, y, z), r * S, 0.85))
    CROWNS[rng.choice(('leaf', 'leaf2'))].append((PL.p(x + 0.6 * r, y + 0.3 * r, z - 0.4 * r), 0.75 * r * S, 0.85))


gully = 0
while gully < 120:
    x, y = rng.uniform(-28.0, 28.0), rng.uniform(-16.0, 28.0)
    if massif(x, y) > 0.0 and height_at(x, y) < ZG + 0.3:
        crown(x, y, ZG + rng.uniform(2.5, 5.0), rng.uniform(1.2, 1.9))
        gully += 1
around = 0
while around < 115:
    x, y = rng.uniform(-32.0, 32.0), rng.uniform(-32.0, 32.0)
    if massif(x, y) < -0.25 and PL.r(x, y) < PL.reach - 3.5:
        low = sst(-26.0, -6.0, y)                              # low scrub in front, so the needles show to their feet
        crown(x, y, 1.0 + 5.5 * low, 1.1 + 1.4 * low)
        around += 1
for role, blobs in CROWNS.items():
    blob_cloud(f'{role}Crowns', M[f'ts{role.capitalize()}'], blobs, subdivisions=3)

K.people([deck(0.3), deck(0.62), (B[0] + 0.6, B[1] + 0.5, ZB), (-9.6, 3.4, ZB - 0.08), (11.6, 8.5, ZB - 0.08)], PL.people_scale(), seed=186667)
K.build({'plank': M['tsPlank'], 'rail': M['tsRail'], 'fur': M['tsFur'], 'face': M['tsFace']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('tsingy')
