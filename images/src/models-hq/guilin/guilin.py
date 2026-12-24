# Guilin and the Li River in the high-quality look (hq.py, parts.py), laid out in metres, after the toon:
# a stretch of the Li River below Guilin winding across the plain between six karst towers of grey
# limestone, sheer and rounded at the top, their faces fluted by the rain, stepped along their beds,
# streaked dark where the water runs, notched at the foot where the river has cut them, trees and scrub
# clinging to their ledges and crowding their tops. Two stand with their feet in the river. On its far
# bank a little village of whitewashed and grey-brick houses with tiled roofs and steps down to the
# water, bamboo clumps along the banks; on the near bank rice fields, some green, some flooded. On the
# river a fisherman on his narrow bamboo raft with his two cormorants, a raft of visitors under its
# parasol and another poled upstream; water buffalo wallowing in the shallows.
# Run: blender -b --factory-startup -P guilin.py -- guilin-1024.png 1024 guilin.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
PL = Plan(0.012, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(250022)


def limestone(name, base, vary, streak, stain):
    """Grey karst limestone: mottled, with dark streaks and ochre stains running down its steep faces."""
    mat = material(name, base, 0.9, vary=vary, vary_scale=0.25 / S, bump=0.6, bump_scale=0.8 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    col = n['Principled BSDF'].inputs['Base Color']
    src = col.links[0].from_socket
    coord = n.new('ShaderNodeTexCoord')
    for colour, across, down, lo, hi in ((streak, 2.5, 30.0, 0.5, 0.68), (stain, 9.0, 24.0, 0.56, 0.7)):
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


M['gnRock'] = limestone('gnRock', '#a8a59c', '#97938a', '#5f5c57', '#c2ab86')
M['gnCling'] = material('gnCling', '#4b6c3a', 0.9, vary='#56783f', vary_scale=0.1 / S, bump=0.5, bump_scale=0.6 / S)
M['gnLeaf'] = material('gnLeaf', '#4a7238', 0.85, vary='#5a8443', vary_scale=0.12 / S, bump=0.4, bump_scale=0.5 / S)
M['gnLeaf2'] = material('gnLeaf2', '#5f8a42', 0.85, vary='#6b954b', vary_scale=0.12 / S, bump=0.4, bump_scale=0.5 / S)
M['gnBamboo'] = material('gnBamboo', '#86a94b', 0.85, vary='#94b656', vary_scale=0.15 / S, bump=0.4, bump_scale=0.5 / S)
M['gnGrass'] = material('gnGrass', '#86a35a', 0.9, vary='#7a9852', vary_scale=0.06 / S, bump=0.4, bump_scale=0.8 / S)
M['gnShore'] = material('gnShore', '#b3ab98', 0.95, vary='#a39b88', vary_scale=0.1 / S, bump=0.5, bump_scale=1.2 / S)
M['gnBed'] = material('gnBed', '#4f7469', 0.9)
M['gnWater'] = material('gnWater', '#5d8f80', 0.06, vary='#679a88', vary_scale=0.03 / S, coat=0.7)
M['gnRice'] = banded(material('gnRice', '#8fbf55', 0.9, vary='#86b54e', vary_scale=0.1 / S, bump=0.5, bump_scale=2.0 / S), 'X', 1 / (0.5 * S), 0.4)
M['gnRice2'] = banded(material('gnRice2', '#b2c260', 0.9, vary='#a6b759', vary_scale=0.1 / S, bump=0.5, bump_scale=2.0 / S), 'Y', 1 / (0.5 * S), 0.4)
M['gnPaddy'] = material('gnPaddy', '#93aeaa', 0.1, vary='#86a39e', vary_scale=0.05 / S, coat=0.6)
M['gnBund'] = material('gnBund', '#738548', 0.9, vary='#7e8e50', vary_scale=0.1 / S)
M['gnWall'] = material('gnWall', '#ddd7ca', 0.85, vary='#d1cbbd', vary_scale=0.1 / S)
M['gnBrick'] = material('gnBrick', '#8f8b83', 0.9, vary='#85817a', vary_scale=0.1 / S, bump=0.3, bump_scale=3.0 / S)
M['gnRoof'] = banded(material('gnRoof', '#4d5254', 0.7, vary='#45494b', vary_scale=0.1 / S), 'X', 1 / (0.3 * S), 0.35)
M['gnDark'] = material('gnDark', '#2d2a27', 0.9)
M['gnStep'] = material('gnStep', '#a9a498', 0.9, vary='#9d988c', vary_scale=0.1 / S)
M['gnRaft'] = material('gnRaft', '#c9b47a', 0.8, vary='#bba66d', vary_scale=0.2 / S)
M['gnCanopy'] = material('gnCanopy', '#3f6e9e', 0.7)
M['gnBuffalo'] = material('gnBuffalo', '#3f3b39', 0.75, vary='#4a4542', vary_scale=0.5 / S)
M['gnHorn'] = material('gnHorn', '#9a9284', 0.6)
M['gnBird'] = material('gnBird', '#26292b', 0.6)

# ------------------------------------------------------------------ the plan
RW = 32.0                                                    # half the river's width
TOWERS = ((-58.0, 48.0, 25.0, 108.0), (18.0, 72.0, 22.0, 96.0), (80.0, 42.0, 20.0, 82.0), (-8.0, 6.0, 18.0, 72.0),
          (-95.0, 8.0, 16.0, 60.0), (55.0, 70.0, 14.0, 62.0))                                # x, y, radius, height
HOUSES = ((-62.0, -5.0, 9.0, 7.0, 'gnWall'), (-50.5, -3.5, 10.0, 7.5, 'gnBrick'), (-39.0, -6.0, 8.0, 6.5, 'gnWall'),
          (-56.0, 7.0, 9.0, 7.0, 'gnBrick'), (-44.0, 7.5, 8.0, 6.5, 'gnWall'))              # x, y, width, depth, walls
TOURIST, FISHER, POLED = (-22.0, -36.0, 0.15), (22.0, -16.0, 0.55), (52.0, -3.0, 0.7)        # the rafts: x, y, heading
WALLOW = ((-58.0, -73.0, 0.6), (-52.0, -72.5, 2.4), (-63.5, -75.5, -0.5))                     # buffalo in the shallows: x, y, heading
BAMBOO = ((-74.0, -13.0), (-31.0, -4.0), (-12.0, -73.0), (-40.0, -80.0), (8.0, -65.0), (36.0, -49.0), (62.0, -37.0))


def yc(X):
    """The river's middle line: y at x."""
    return -42.0 + 7.0 * math.sin(X / 28.0 + 1.2) + 62.0 * sst(-30.0, 110.0, X)


def river_dist(X, Y):
    return abs(Y - yc(X)) / math.hypot(1.0, yc(X + 0.5) - yc(X - 0.5))


def H(X, Y):
    """The ground: the river's bed, its banks, the plain gently rolling."""
    dr = river_dist(X, Y)
    return -2.5 + 4.0 * sst(RW - 8.0, RW + 3.0, dr) + 0.3 * math.sin(X / 23.0) * math.cos(Y / 19.0) * sst(RW, RW + 10.0, dr)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if H(X, Y) < -0.6:
        return 2
    if H(X, Y) < 0.9:
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['gnGrass'], M['gnShore'], M['gnBed']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the river
xs = [-130.0 + 5.0 * k for k in range(53)]
K.clipped('water', [(x, yc(x) + RW + 6.0) for x in xs] + [(x, yc(x) - RW - 6.0) for x in reversed(xs)], -3.0, 0.0)


# ------------------------------------------------------------------ the karst towers
def tower(name, cx, cy, R, h, seed):
    """A karst tower R metres across at its foot and h high: sheer sides lobed in plan, rounding over at
    the top; fluted by the rain, stepped along its beds, notched at the river's level, roughened; its
    ledges and top green, the rest bare rock; trees and scrub clinging where it is green."""
    tr = random.Random(seed)
    lobes = [(tr.uniform(0.04, 0.1), n, tr.uniform(0.0, 6.3)) for n in (2, 3, 5)]
    nf, pf = tr.randint(15, 23), tr.uniform(0.0, 6.3)
    bed, pb = tr.uniform(5.0, 8.0), tr.uniform(0.0, 8.0)
    td, taper = tr.uniform(0.58, 0.7), tr.uniform(0.22, 0.38)
    off = Vector((tr.uniform(0.0, 50.0), tr.uniform(0.0, 50.0), tr.uniform(0.0, 50.0)))
    na, nz, zb = 128, round(h + 3.0), -3.0
    pts = []
    for k in range(nz):
        z = zb + (h - zb) * k / nz
        t = max(0.0, z / h)
        p = (1.0 + 0.1 * (1.0 - sst(0.0, 0.12, t)) - taper * t) * math.sqrt(max(0.0, 1.0 - max(0.0, (t - td) / (1.0 - td)) ** 2))
        b = (z + pb) / bed
        ring = []
        for j in range(na):
            a = 2 * math.pi * j / na
            q = Vector((math.cos(a) * R / 14.0, math.sin(a) * R / 14.0, z / 14.0)) + off
            f = 1.0 + sum(am * math.sin(n * a + ph) for am, n, ph in lobes)
            f += 0.035 * math.sin(nf * a + pf + 0.4 * math.sin(z / 11.0)) * (1.0 - sst(td - 0.1, td + 0.1, t))
            f += 0.05 * (b % 1.0) * (0.5 + 0.5 * math.sin(2.0 * a + math.floor(b)))
            f += 0.07 * noise.noise(q) + 0.03 * noise.noise(q * 2.7) - 0.07 * math.exp(-((z - 1.0) / 2.0) ** 2)
            ring.append((cx + R * p * f * math.cos(a), cy + R * p * f * math.sin(a), z))
        pts.append(ring)
    bm = bmesh.new()
    V = [[bm.verts.new(PL.p(*c)) for c in ring] for ring in pts]
    top = bm.verts.new(PL.p(cx, cy, h))
    for k in range(nz):
        for j in range(na):
            jj = (j + 1) % na
            if k + 1 < nz:
                corners = (pts[k][j], pts[k][jj], pts[k + 1][jj], pts[k + 1][j])
                f = bm.faces.new((V[k][j], V[k][jj], V[k + 1][jj], V[k + 1][j]))
            else:
                corners = (pts[k][j], pts[k][jj], (cx, cy, h))
                f = bm.faces.new((V[k][j], V[k][jj], top))
            c = Vector(corners[0]) + Vector(corners[1]) + Vector(corners[2])
            nrm = (Vector(corners[1]) - Vector(corners[0])).cross(Vector(corners[2]) - Vector(corners[0])).normalized()
            c /= 3.0
            t = c.z / h
            patch = noise.noise(Vector((c.x / 9.0, c.y / 9.0, c.z / 26.0)) + off)
            green = (nrm.z > 0.5 and patch > -0.15) or t > td + 0.1 + 0.22 * patch or (patch > 0.42 and t > 0.12)
            if green and c.z > 1.0:
                f.material_index = 1
                if tr.random() < 0.025 + 0.05 * nrm.z:
                    r = tr.uniform(1.4, 2.6)
                    K.blob(tr.choice(('leaf', 'leaf2')), c.x + nrm.x * r * 0.5, c.y + nrm.y * r * 0.5, c.z + nrm.z * r * 0.4, r, 0.8)
    multi(name, bm, [M['gnRock'], M['gnCling']], smooth=False)


for k, (x, y, R, h) in enumerate(TOWERS):
    tower(f'tower{k}', x, y, R, h, 7311 + 97 * k)


# ------------------------------------------------------------------ the village on the far bank, its steps to the water
for x, y, w, d, wall in HOUSES:
    z = H(x, y)
    K.box(wall, x - w / 2, y - d / 2, x + w / 2, y + d / 2, z - 0.5, z + 5.2)
    K.prism_x('roof', x - w / 2 - 0.5, x + w / 2 + 0.5, [(y - d / 2 - 0.7, z + 5.0), (y + d / 2 + 0.7, z + 5.0), (y, z + 7.4)])
    for u in (-0.3, 0.3):
        K.opening('dark', x + u * w, y - d / 2, z + 2.8, 1.0, 1.3, 0.0, -1.0, 'rect', 0.12)
    K.opening('dark', x, y - d / 2, z, 1.2, 2.2, 0.0, -1.0, 'rect', 0.12)
for k in range(6):                                              # the steps down to the landing
    y = yc(-51.0) + RW + 3.0 - 1.0 * k
    K.box('step', -53.5, y - 1.0, -48.5, y, -1.0, 1.5 - 0.3 * k)


# ------------------------------------------------------------------ the rice fields on the near bank
def field_free(x0, y0, x1, y1):
    corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    clear = all(PL.r(x, y) < PL.reach - 3.0 and river_dist(x, y) > RW + 5.0 for x, y in corners)
    return clear and all(math.hypot(min(max(t[0], x0), x1) - t[0], min(max(t[1], y0), y1) - t[1]) > 1.15 * t[2] + 4.0 for t in TOWERS)


for i in range(8):
    for j in range(5):
        x0, y0 = -62.0 + 15.5 * i + rng.uniform(0.0, 1.5), -70.0 - 11.5 * j - rng.uniform(0.0, 1.2)
        x1, y1 = -62.0 + 15.5 * i + 14.1 - rng.uniform(0.0, 1.5), -70.0 - 11.5 * j - 10.1 + rng.uniform(0.0, 1.2)
        if field_free(x0, y1, x1, y0):
            z = H((x0 + x1) / 2, (y0 + y1) / 2) + rng.uniform(0.0, 0.25)
            K.box(rng.choice(('rice', 'rice', 'rice2', 'paddy')), x0, y1, x1, y0, z - 0.8, z + 0.15)
            for bx0, by0, bx1, by1 in ((x0 - 0.7, y0, x1 + 0.7, y0 + 0.7), (x0 - 0.7, y1 - 0.7, x1 + 0.7, y1), (x0 - 0.7, y1, x0, y0), (x1, y1, x1 + 0.7, y0)):
                K.box('bund', bx0, by0, bx1, by1, z - 0.8, z + 0.45)


# ------------------------------------------------------------------ on the river: the rafts, the fisherman's cormorants, the buffalo
def raft(x, y, a, length, width):
    """A bamboo raft, its ends turned up; (x, y) its middle, heading a."""
    h = length / 2
    K.relief('raft', x, y, math.sin(a), -math.cos(a), -width / 2, width / 2,
             [(1.2 - h, -0.15), (h - 1.2, -0.15), (h, 0.45), (h - 0.25, 0.55), (h - 1.4, 0.2), (1.4 - h, 0.2), (0.25 - h, 0.55), (-h, 0.45)])


def along(x, y, a, u, v=0.0):
    """The point u metres ahead and v to the left of (x, y), heading a."""
    return x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)


SPOTS = [(*along(*TOURIST, -3.0), 0.2), (*along(*TOURIST, 1.4, 0.3), 0.2), (*along(*TOURIST, -0.6, -0.3), 0.2), (*along(*FISHER, -2.2), 0.2),
         (*along(*POLED, -3.2), 0.2), (-51.0, yc(-51.0) + RW + 1.5, 1.2), (-49.0, yc(-51.0) + RW + 5.5, 1.5), (-24.0, -72.0, H(-24.0, -72.0))]
for (x, y, a), length, width in ((TOURIST, 9.0, 1.6), (FISHER, 7.0, 1.0), (POLED, 9.0, 1.6)):
    raft(x, y, a, length, width)
px, py = along(*TOURIST, 0.4)
bar('parasolPole', M['gnRaft'], PL.p(px, py, 0.2), PL.p(px, py, 2.4), 0.06 * S)
lathe('parasol', M['gnCanopy'], [(1.5 * S, 0.0), (0.0, 0.6 * S)], PL.p(px, py, 2.1), segs=12)
for u in (1.6, 2.5):                                           # the cormorants perched on the fisherman's raft
    bx, by = along(*FISHER, u)
    K.blob('bird', bx, by, 0.6, 0.26, 1.5)
    K.blob('bird', bx + 0.1, by, 1.02, 0.13, 1.0)


def ell(bm, x, y, z, rx, ry, rz, yaw, pitch):
    """An ellipsoid with its radii in metres, turned by yaw and tipped by pitch."""
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Diagonal((rx * S, ry * S, rz * S, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0, matrix=m)


def buffalo(name, x, y, z, a, legs):
    """A water buffalo as a simple sculpted shape heading a: its broad body, the head held low and forward,
    the horns swept back in a crescent; legs at the (along, across) spots given."""
    bm, hb = bmesh.new(), bmesh.new()
    for u, w, rx, ry, rz in ((0.0, 0.55, 1.25, 0.62, 0.55), (1.35, 0.55, 0.45, 0.33, 0.34), (1.8, 0.42, 0.24, 0.2, 0.2)):
        ell(bm, *along(x, y, a, u), z + w, rx, ry, rz, a, 0.0)
    for u, v in legs:
        ell(bm, *along(x, y, a, u, v), z - 0.1, 0.13, 0.13, 0.45, a, 0.0)
    for v in (-1, 1):
        ell(hb, *along(x, y, a, 1.2, 0.42 * v), z + 0.95, 0.42, 0.08, 0.08, a + 1.9 * v, -0.3)
    finish(name, bm, M['gnBuffalo'], smooth_all=True)
    finish(name + 'Horns', hb, M['gnHorn'], smooth_all=True)


for k, (x, y, a) in enumerate(WALLOW):
    buffalo(f'buffalo{k}', x, y, -0.45, a, ())
buffalo('buffaloBank', -44.0, -78.5, H(-44.0, -78.5) + 0.35, 1.2, ((-0.8, -0.35), (-0.8, 0.35), (0.8, -0.35), (0.8, 0.35)))

# ------------------------------------------------------------------ trees, bamboo and grass along the banks, visitors
for k, x in enumerate((-72.0, 22.0, 48.0, 78.0, 100.0)):
    y = yc(x) - (RW + 7.0) * math.hypot(1.0, yc(x + 0.5) - yc(x - 0.5))
    p = PL.p(x, y, H(x, y))
    tree(f'tree{k}', p.x, p.y, h=rng.uniform(9.0, 11.0) * S, r=rng.uniform(3.4, 4.0) * S, mat='gnLeaf', z=p.z)
for x, y in BAMBOO:
    z = H(x, y)
    for k in range(6):
        a = 2 * math.pi * k / 6 + rng.uniform(-0.3, 0.3)
        d = rng.uniform(0.8, 1.8)
        K.blob('bamboo', x + d * math.cos(a), y + d * math.sin(a), z + rng.uniform(4.0, 6.5), rng.uniform(1.6, 2.2), 2.0)
K.people(SPOTS, PL.people_scale(), seed=250022)
K.build({'water': M['gnWater'], 'leaf': M['gnLeaf'], 'leaf2': M['gnLeaf2'], 'gnWall': M['gnWall'], 'gnBrick': M['gnBrick'], 'roof': M['gnRoof'],
         'dark': M['gnDark'], 'step': M['gnStep'], 'rice': M['gnRice'], 'rice2': M['gnRice2'], 'paddy': M['gnPaddy'], 'bund': M['gnBund'],
         'raft': M['gnRaft'], 'bird': M['gnBird'], 'bamboo': M['gnBamboo']})

# turned a little, as the toon is
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('guilin')
