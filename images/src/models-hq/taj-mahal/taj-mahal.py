# The Taj Mahal in the high-quality look (hq.py, parts.py), laid out in metres. The white marble tomb, its
# square with chamfered corners: on each face the great pishtaq standing proud, its pointed iwan going deep
# into the wall under a half-dome, the door and the jali window at its back, the arch outlined in black
# inlay, the calligraphy band of black script framing it, floral inlay in the spandrels, carved dado panels,
# its cresting of little merlons; either side and on the chamfers two storeys of pointed niches with their
# half-domes and jalis, each in its inlaid frame with floral spandrels, the band between the storeys, the
# cornice and the parapet of merlons; slender guldastas with lotus tops on every corner and beside every
# pishtaq. The drum ringed with blind arches between its mouldings, the onion dome with its lotus crown and
# the gilded finial with its crescent; the four chhatris round it, each on its octagonal base, eight columns
# with bases and capitals carrying pointed arches, the chhajja, a drum and its own onion dome, lotus and
# finial. The four minarets on the plinth's corners: octagonal pedestals, tapering shafts banded in black,
# three balconies on corbels with their railings, a chhatri on top. The plinth with its blind arcade of
# niches, its mouldings and the stair up its front; the red sandstone terrace, coursed and coped, with its
# arcade of panels and its steps. In front the char bagh: the water channel with its marble kerbs and a
# row of fountains running to the raised marble tank with its five jets and bench, the cross channel to
# either side, red sandstone walks with their edging, rows of cypresses, flower beds, striped lawns and
# shade trees, people. The ground is one piece with the base (ground_tile): the channels run out over it.
# Run: blender -b --factory-startup -P taj-mahal.py -- taj-mahal-1024.png 1024 taj-mahal.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1653)
PL = Plan(0.0135, origin=(0.0, -24.0))
S = PL.S


def lawn_material(name, light, dark, period):
    """Mown grass in stripes `period` metres across."""
    mat = material(name, light, 0.85, bump=0.15, bump_scale=420)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.wave_profile = 'SAW'
    wave.inputs['Scale'].default_value = 0.314 / (period * S)
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = lin(light)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = lin(dark)
    l.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


def figured_material(name, ground, stops, scale, stretch=1.0):
    """Marble inlaid with a figure: noise drawn through a constant ramp of (position, colour) stops over
    the ground colour (black script, where the noise crosses a thin band; floral inlay, where it peaks)."""
    mat = material(name, ground, 0.35)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale * stretch)
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 2.0
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].color = lin(ground)
    els[1].position, els[1].color = stops[0][0], lin(stops[0][1])
    for pos, col in stops[1:]:
        e = els.new(pos)
        e.color = lin(col)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['tjMarble'] = cavity(material('tjMarble', '#f6f3ec', 0.3, vary='#ebe6dc', vary_scale=14, bump=0.04, bump_scale=90, sss=0.05), 0.012, 0.55)
M['tjRecess'] = cavity(material('tjRecess', '#ddd4c3', 0.4, vary='#d0c6b3', vary_scale=14, bump=0.04, bump_scale=90), 0.02, 0.42)
M['tjPave'] = chequer('tjPave', '#f4f0e8', '#e2dccf', scale=25.0, rough=0.35)
M['tjInlay'] = material('tjInlay', '#2e2a27', 0.35)
M['tjScript'] = figured_material('tjScript', '#ebe6dc', [(0.43, '#2a2623'), (0.57, '#ebe6dc')], 150.0, 0.7)
M['tjFloral'] = figured_material('tjFloral', '#f3efe6', [(0.64, '#6f9460'), (0.7, '#c99f4c'), (0.74, '#f3efe6')], 260.0)
M['tjJali'] = chequer('tjJali', '#cfc7b8', '#7f786e', scale=260.0, rough=0.5)
M['tjShade'] = material('tjShade', '#3a332d', 0.85)
M['tjDoor'] = material('tjDoor', '#6b5034', 0.6, vary='#5c432b', vary_scale=40)
M['tjSand'] = cavity(ashlar('tjSand', '#b35c3f', '#d8c2aa', '#a5523a', 1.4, 0.7, S), 0.02, 0.55)
M['tjSandDark'] = cavity(material('tjSandDark', '#9a4a34', 0.7, vary='#8c432f', vary_scale=20), 0.02, 0.5)
M['tjWalk'] = ashlar('tjWalk', '#bb6443', '#dcc6ad', '#ab583b', 1.2, 1.2, S)
M['tjWater'] = material('tjWater', '#4596c4', 0.05, vary='#56a6d2', vary_scale=5, coat=0.9, bump=0.03, bump_scale=60)
M['tjJet'] = material('tjJet', '#eaf4fa', 0.15, coat=0.5)
M['tjLawn'] = lawn_material('tjLawn', '#6cbb48', '#5eab3f', 8.0)
M['tjGrass'] = material('tjGrass', '#67b345', 0.85, vary='#5da83f', vary_scale=10, bump=0.15, bump_scale=420)
M['tjSoil'] = material('tjSoil', '#6b4f36', 0.95, vary='#5d4430', vary_scale=40, bump=0.4, bump_scale=300)
M['tjCypress'] = material('tjCypress', '#2f6a35', 0.8, vary='#3b7b40', vary_scale=30, bump=0.5, bump_scale=200)
M['tjLeaf'] = material('tjLeaf', '#4f9a3a', 0.8, vary='#5ca844', vary_scale=14, bump=0.4, bump_scale=90)
M['tjLeafDark'] = material('tjLeafDark', '#3f8a33', 0.8, vary='#4a963b', vary_scale=14, bump=0.4, bump_scale=90)
for k, c in enumerate(('#f0c23a', '#f6f2ea', '#c77bb8', '#ef8a3a')):
    M[f'tjFlower{k}'] = material(f'tjFlower{k}', c, 0.7)

GZ = 0.0                         # the garden
TZ = 1.6                         # the red sandstone terrace's top
PZ = TZ + 6.7                    # the marble plinth's top
P = 47.5                         # the plinth's half side
TX, TY0, TY1 = 62.0, -58.0, 58.0 # the terrace
W2, CH, D = 28.5, 8.0, 5.0       # the tomb's half side, its chamfers, the great iwans' depth
ROOF = PZ + 26.0
IW, IH = 12.4, 23.0              # the great iwans' arches
NW, NH1, NH2 = 6.2, 10.8, 10.0   # the niches' arches, below and above
YC = -100.0                      # the garden's crossing, its raised tank
OCT = Matrix.Rotation(math.pi / 8, 4, 'Z')


# ------------------------------------------------------------------ arches
def arch(w, h, n=8):
    """A Mughal pointed arch's opening as (u, z) points, its foot at 0: upright jambs, then two arcs of
    radius 0.75 w meeting in a point at h."""
    R = 0.75 * w
    ta = math.acos((w / 2 - R) / R)
    hs = h - R * math.sin(ta)
    left = []
    for k in range(n + 1):
        t = math.pi - (math.pi - ta) * k / n
        left.append((-w / 2 + R + R * math.cos(t), hs + R * math.sin(t)))
    return [(-w / 2, 0.0), (w / 2, 0.0)] + [(-u, z) for u, z in left] + [left[k] for k in range(n - 1, -1, -1)]


def springing(w, h):
    return h - 0.75 * w * math.sin(math.acos(-1.0 / 3.0))


def spandrel(hw, w, h, z0, top):
    """A wall hw either side of an arch w x h standing on z0, up to `top`: the arch open at its foot."""
    a = [(u, z0 + z) for u, z in arch(w, h)]
    return [(-hw, z0), a[0]] + [a[k] for k in range(len(a) - 1, 0, -1)] + [(hw, z0), (hw, top), (-hw, top)]


def arch_ring(w_out, h_out, w_in, h_in, z0):
    """The band between two arches standing on z0, open at the foot (an archivolt, an inlaid outline)."""
    o = [(u, z0 + z) for u, z in arch(w_out, h_out)]
    i = [(u, z0 + z) for u, z in arch(w_in, h_in)]
    return [o[1]] + o[2:] + [o[0], i[0]] + list(reversed(i[2:])) + [i[1]]


def rect(hw, z0, z1, u0=0.0):
    return [(u0 - hw, z0), (u0 + hw, z0), (u0 + hw, z1), (u0 - hw, z1)]


DOMES = bmesh.new()
PETALS = bmesh.new()


def half_dome(x, y, nx, ny, z, w, depth, rise, nu=12, nv=6):
    """The half-dome over an iwan or a niche: a quarter of an ellipsoid from the face (x, y) back `depth`
    metres into the wall, w wide, rising `rise` from its springing at z."""
    tx, ty = -ny, nx
    rows = []
    for i in range(nv):
        psi = math.pi / 2 * i / nv
        row = []
        for j in range(nu + 1):
            th = math.pi * j / nu
            u, d = w / 2 * math.cos(th) * math.cos(psi), -depth * math.sin(th) * math.cos(psi)
            row.append(DOMES.verts.new(PL.p(x + tx * u + nx * d, y + ty * u + ny * d, z + rise * math.sin(psi))))
        rows.append(row)
    top = DOMES.verts.new(PL.p(x, y, z + rise))
    for a, b in zip(rows, rows[1:]):
        for j in range(nu):
            DOMES.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    for j in range(nu):
        DOMES.faces.new((rows[-1][j], rows[-1][j + 1], top))


def petal_ring(x, y, z, r, n, length, width, slope):
    """A lotus: n petals lying round (x, y) at radius r and height z, sloping down at `slope` radians."""
    for k in range(n):
        a = 2 * math.pi * k / n
        m = Vector((math.cos(a) * math.cos(slope), math.sin(a) * math.cos(slope), -math.sin(slope)))
        t = Vector((-math.sin(a), math.cos(a), 0.0))
        nn = m.cross(t)
        rot = Matrix(((m.x, t.x, nn.x), (m.y, t.y, nn.y), (m.z, t.z, nn.z))).to_4x4()
        bmesh.ops.create_icosphere(PETALS, subdivisions=1, radius=1.0, matrix=Matrix.Translation(PL.p(x + r * math.cos(a), y + r * math.sin(a), z)) @ rot
                                   @ Matrix.Diagonal((length * S, width * S, length * 0.22 * S, 1.0)))


# the onion domes' profile, as fractions of the widest radius and the height
ONION = [(9.7, 0.0), (10.1, 0.6), (10.9, 2.5), (11.6, 5.0), (11.9, 7.5), (11.7, 10.0), (11.0, 12.5), (9.8, 15.0), (8.0, 17.5), (5.9, 19.8), (3.8, 21.7), (2.2, 23.2),
         (1.2, 24.4), (0.0, 25.2)]
ONION = [(r / 11.9, z / 25.2) for r, z in ONION]


def onion(name, x, y, z, r, h, finial=1.0):
    """An onion dome r wide and h high on z, its lotus crown and its gilded finial."""
    lathe(name, M['tjMarble'], [(f * r * S, g * h * S) for f, g in ONION], PL.p(x, y, z), segs=64, smooth=True)
    petal_ring(x, y, z + h * 0.9, r * 0.22, 16 if r > 5 else 8, r * 0.17, r * 0.07, 0.95)
    zt = z + h * 0.95
    lathe(name + 'Lotus', M['tjMarble'], [(f * r * S, g * r * S) for f, g in ((0.11, 0.0), (0.14, 0.05), (0.1, 0.1), (0.05, 0.13), (0.0, 0.14))], PL.p(x, y, zt), segs=24,
          smooth=True)
    fz, fh = zt + r * 0.12, r * 0.6 * finial
    lathe(name + 'Finial', M['gold'], [(f * fh * S, g * fh * S) for f, g in ((0.09, 0.0), (0.14, 0.08), (0.08, 0.16), (0.15, 0.28), (0.06, 0.41), (0.12, 0.52),
                                                                        (0.04, 0.63), (0.06, 0.72), (0.02, 0.84), (0.02, 0.97), (0.0, 1.0))], PL.p(x, y, fz), segs=16, smooth=True)
    return fz + fh


# ------------------------------------------------------------------ the ground: the char bagh, its channels, walks, beds and lawns
LAWN, GRASS, WALK, WATER, SOIL = range(5)


def ground(mx, my):
    """What the garden is at (mx, my): water in the channels, walks, flower beds, lawn."""
    ax, ay = abs(mx), abs(my - YC)
    if my < TY0:
        if (ax < 3.0 and ay > 9.0) or (ay < 3.0 and ax > 9.0):
            return WATER
        if ax < 11.0 or ay < 11.0 or (my > TY0 - 12.0 and ax < TX):
            return WALK
        if (13.6 < ax < 16.6 and ay > 13.6 and my < TY0 - 14.6) or (13.6 < ay < 16.6 and ax > 13.6):
            return SOIL
        return LAWN
    return GRASS


def gh(mx, my):
    return -0.45 if ground(mx, my) == WATER else GZ


def pick(z, nz, x, y):
    return ground(x / S + PL.ox, y / S + PL.oy)


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['tjLawn'], M['tjGrass'], M['tjWalk'], M['tjWater'], M['tjSoil']], pick, rings=360,
                   segs=1100)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the red sandstone terrace: coursed walls, a coping, an arcade of panels, steps
TER = [(-TX, TY0), (TX, TY0), (TX, TY1), (-TX, TY1)]
K.solid('sand', TER, GZ - 0.3, TZ)
K.band('marble', TER, TZ - 0.25, TZ + 0.05, 0.3)
K.band('sand', TER, GZ - 0.3, GZ + 0.3, 0.25)
for k in range(28):
    u = -TX + 2.0 + (2 * TX - 4.0) * (k + 0.5) / 28
    if abs(u) > 9.0:
        K.relief('marble', u, TY0, 0.0, -1.0, -0.1, 0.04, arch_ring(2.6, 1.15, 2.3, 0.95, GZ + 0.35))
        K.relief('sandDark', u, TY0, 0.0, -1.0, -0.1, 0.02, [(uu, GZ + 0.35 + zz) for uu, zz in arch(2.3, 0.95)])
for k in range(4):                                                     # the steps up from the garden
    K.box('sand', -8.5 + 0.2 * k, TY0 - 2.4 + 0.6 * k, 8.5 - 0.2 * k, TY0 + 0.2, GZ - 0.3, GZ + 0.4 * (k + 1))
for s in (-1, 1):
    K.box('sand', s * 8.5, TY0 - 2.6, s * 9.4, TY0 + 0.2, GZ - 0.3, TZ + 0.3)

# ------------------------------------------------------------------ the plinth: its blind arcade, mouldings, the stair up its front
PLN = [(-P, -P), (P, -P), (P, P), (-P, P)]
K.solid('marble', offset_outline(PLN, -0.75), TZ - 0.2, PZ)
K.solid('pave', offset_outline(PLN, -0.75), PZ - 0.05, PZ + 0.03)
K.band('marble', offset_outline(PLN, -0.75), TZ - 0.2, TZ + 0.55, 1.05)
K.band('marble', offset_outline(PLN, -0.75), PZ - 0.85, PZ - 0.45, 0.95)
K.band('marble', offset_outline(PLN, -0.75), PZ - 0.45, PZ, 1.05)
NB = 16
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    tx, ty = -ny, nx
    fx, fy = nx * P, ny * P
    bw = 78.0 / NB
    for k in range(NB):
        u = -39.0 + bw * (k + 0.5)
        x, y = fx + tx * u, fy + ty * u
        if ny < 0 and abs(u) < 5.0:
            continue
        K.relief('marble', x, y, nx, ny, -0.8, 0.0, spandrel(bw / 2, 3.2, 4.6, TZ + 0.55, PZ - 0.85))
        K.relief('recess', x - nx * 0.75, y - ny * 0.75, nx, ny, -0.05, 0.02, [(uu, TZ + 0.55 + zz) for uu, zz in arch(3.2, 4.6)])
        K.relief('inlay', x, y, nx, ny, -0.1, 0.03, arch_ring(3.55, 4.85, 3.2, 4.6, TZ + 0.55))
    for s in (-1, 1):
        K.relief('marble', fx + tx * s * 43.25, fy + ty * s * 43.25, nx, ny, -0.8, 0.0, rect(4.25, TZ + 0.55, PZ - 0.85))
K.relief('marble', 0.0, -P, 0.0, -1.0, -0.8, 0.0, rect(4.875, TZ + 0.55, TZ + 1.0))
for k in range(12):                                                     # the stair up the plinth's front, between its walls
    K.box('marble', -3.6, -P - 9.0 + 0.75 * k, 3.6, -P + 0.2, TZ - 0.2, TZ + 0.56 * (k + 1))
for s in (-1, 1):
    K.solid('marble', [(s * 3.6, -P - 9.4), (s * 4.6, -P - 9.4), (s * 4.6, -P + 0.2), (s * 3.6, -P + 0.2)], TZ - 0.2, TZ + 0.9)
    K.prism_x('marble', min(s * 3.6, s * 4.6), max(s * 3.6, s * 4.6), [(-P - 9.4, TZ + 0.9), (-P + 0.2, PZ + 0.9), (-P + 0.2, PZ + 0.3), (-P - 9.4, TZ + 0.3)])

# ------------------------------------------------------------------ the tomb: core, iwans, pishtaqs, bays of niches, parapets, guldastas
FAC = [(-W2 + CH, -W2), (W2 - CH, -W2), (W2, -W2 + CH), (W2, W2 - CH), (W2 - CH, W2), (-W2 + CH, W2), (-W2, W2 - CH), (-W2, -W2 + CH)]
MID = offset_outline(FAC, -1.5)
CORE = offset_outline(FAC, -D)
K.solid('recess', CORE, PZ - 0.2, ROOF)
K.solid('marble', offset_outline(FAC, -1.6), ROOF - 0.05, ROOF + 0.2)
HS = springing(IW, IH)


def bay(cx, cy, nx, ny, half):
    """A bay of the tomb's face: its dado with carved panels, two storeys of pointed niches with their
    half-domes and jalis, each in an inlaid frame with floral spandrels, the band between, the cornice."""
    K.relief('marble', cx, cy, nx, ny, -1.6, 0.0, rect(half, PZ - 0.2, PZ + 1.0))
    for u in (-half * 0.5, half * 0.5):
        K.relief('inlay', cx, cy, nx, ny, -0.1, 0.03, rect(half * 0.4, PZ + 0.2, PZ + 0.85, u))
        K.relief('floral', cx, cy, nx, ny, -0.1, 0.05, rect(half * 0.4 - 0.12, PZ + 0.32, PZ + 0.73, u))
    for z0, h in ((PZ + 1.0, NH1), (PZ + 13.4, NH2)):
        top = z0 + h + (1.6 if z0 < PZ + 5 else 2.1)
        K.relief('marble', cx, cy, nx, ny, -1.5, 0.0, spandrel(half, NW, h, z0, top))
        hs = springing(NW, h)
        half_dome(cx, cy, nx, ny, z0 + hs, NW, 1.5, (h - hs) * 0.92)
        K.relief('jali', cx - nx * 1.5, cy - ny * 1.5, nx, ny, -0.1, 0.06, [(u, z0 + 1.6 + zz) for u, zz in arch(2.8, h * 0.5)])
        K.relief('shade', cx - nx * 1.5, cy - ny * 1.5, nx, ny, -0.1, 0.04, rect(1.0, z0, z0 + 1.2))
        K.relief('inlay', cx, cy, nx, ny, -0.1, 0.03, arch_ring(NW + 0.4, h + 0.3, NW, h, z0))
        for s in (-1, 1):
            K.relief('inlay', cx, cy, nx, ny, -0.1, 0.03, rect(0.12, z0, z0 + h + 0.7, s * (NW / 2 + 0.62)))
        K.relief('inlay', cx, cy, nx, ny, -0.1, 0.03, rect(NW / 2 + 0.74, z0 + h + 0.58, z0 + h + 0.82))
        K.relief('floral', cx, cy, nx, ny, -0.1, 0.02, spandrel(NW / 2 + 0.5, NW + 0.4, (NW + 0.4) * 0.707, z0 + hs, z0 + h + 0.58))
    K.relief('marble', cx, cy, nx, ny, -1.6, 0.25, rect(half + 0.1, PZ + 12.6, PZ + 13.45))
    K.relief('marble', cx, cy, nx, ny, -1.6, 0.0, rect(half, PZ + 25.4, ROOF))
    K.relief('marble', cx, cy, nx, ny, -1.6, 0.35, rect(half + 0.15, ROOF - 0.6, ROOF + 0.15))
    K.relief('inlay', cx, cy, nx, ny, -0.1, 0.03, rect(half - 0.3, PZ + 25.0, PZ + 25.2))


def guldasta(x, y, z0, z1, r, name):
    """A slender pinnacle on a corner: an octagonal shaft ringed with mouldings and a lotus top."""
    lathe(name, M['tjMarble'], [(r * S, 0.0), (r * S, (z1 - z0) * S), (0.0, (z1 - z0) * S)], (0, 0, 0), segs=8, matrix=Matrix.Translation(PL.p(x, y, z0)) @ OCT)
    for zz in (PZ + 1.0, PZ + 12.9, ROOF - 0.3, z1 - 0.2):
        if z0 < zz < z1 + 0.1:
            lathe(f'{name}Ring{zz:.0f}', M['tjMarble'], [(r * 1.3 * S, 0.0), (r * 1.3 * S, 0.4 * S), (0.0, 0.4 * S)], (0, 0, 0), segs=8,
                  matrix=Matrix.Translation(PL.p(x, y, zz - 0.2)) @ OCT)
    lathe(name + 'Top', M['tjMarble'], [(f * r * S, g * r * S) for f, g in ((1.25, 0.0), (1.45, 0.45), (1.2, 1.3), (0.6, 2.0), (0.0, 2.6))], PL.p(x, y, z1 + 0.2), segs=12,
          smooth=True)
    lathe(name + 'Finial', M['gold'], [(f * r * S, g * r * S) for f, g in ((0.18, 0.0), (0.25, 0.3), (0.08, 0.7), (0.0, 1.4))], PL.p(x, y, z1 + 0.2 + 2.5 * r), segs=8)


for k in range(8):
    a, b = FAC[k], FAC[(k + 1) % 8]
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    tx, ty = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    nx, ny = ty, -tx
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if k % 2:                                                           # a chamfer: one bay
        K.solid('recess', [CORE[k], CORE[(k + 1) % 8], MID[(k + 1) % 8], MID[k]], PZ - 0.2, ROOF)
        bay(mx, my, nx, ny, ln / 2)
        K.merlons([(a[0] - nx * 0.3, a[1] - ny * 0.3), (b[0] - nx * 0.3, b[1] - ny * 0.3)], ROOF, closed=False, w=0.6, h=1.0, step=1.35, depth=0.5, role='marble',
                  caps='marble')
        continue
    c = lambda u: (nx * (W2 - D) + tx * u, ny * (W2 - D) + ty * u)
    m = lambda u: (nx * (W2 - 1.5) + tx * u, ny * (W2 - 1.5) + ty * u)
    K.solid('recess', [CORE[k], c(-IW / 2 - 0.3), m(-IW / 2 - 0.3), MID[k]], PZ - 0.2, ROOF)
    K.solid('recess', [c(IW / 2 + 0.3), CORE[(k + 1) % 8], MID[(k + 1) % 8], m(IW / 2 + 0.3)], PZ - 0.2, ROOF)
    for s in (-1, 1):
        u = s * 15.5
        bay(mx + tx * u, my + ty * u, nx, ny, 5.0)
        e0, e1 = s * 10.6, s * (W2 - CH)
        K.merlons([(mx + tx * e0 - nx * 0.3, my + ty * e0 - ny * 0.3), (mx + tx * e1 - nx * 0.3, my + ty * e1 - ny * 0.3)], ROOF, closed=False, w=0.6, h=1.0,
                  step=1.35, depth=0.5, role='marble', caps='marble')
    # the pishtaq: its frame round the iwan, standing a metre proud of the bays
    cx, cy = nx * (W2 - D), ny * (W2 - D)
    fx, fy = nx * (W2 + 1.0), ny * (W2 + 1.0)
    K.relief('marble', cx, cy, nx, ny, 0.0, D + 1.0, spandrel(10.5, IW, IH, PZ - 0.2, PZ + 30.5))
    K.relief('marble', cx, cy, nx, ny, 0.0, D + 1.25, rect(10.7, PZ + 29.8, PZ + 30.75))
    K.merlons([(fx - tx * 10.2 - nx * 0.4, fy - ty * 10.2 - ny * 0.4), (fx + tx * 10.2 - nx * 0.4, fy + ty * 10.2 - ny * 0.4)], PZ + 30.75, closed=False, w=0.6, h=1.0,
              step=1.3, depth=0.6, role='marble', caps='marble')
    # the iwan: its half-dome, the door and the jali window at its back, the inlaid arch
    half_dome(nx * W2, ny * W2, nx, ny, PZ + HS, IW, D, (IH - HS) * 0.92, nu=16, nv=8)
    K.relief('marble', cx, cy, nx, ny, -0.1, 0.25, [(u, PZ + z) for u, z in arch(5.2, 9.0)])
    K.relief('shade', cx, cy, nx, ny, -0.1, 0.32, [(u, PZ + z) for u, z in arch(4.0, 8.2)])
    K.relief('door', cx, cy, nx, ny, -0.1, 0.36, rect(1.3, PZ, PZ + 4.6))
    K.relief('marble', cx, cy, nx, ny, -0.1, 0.25, [(u, PZ + 10.0 + z) for u, z in arch(5.2, 7.6)])
    K.relief('jali', cx, cy, nx, ny, -0.1, 0.32, [(u, PZ + 10.5 + z) for u, z in arch(4.2, 6.8)])
    K.relief('inlay', cx, cy, nx, ny, -0.1, 0.3, rect(3.2, PZ + 9.2, PZ + 9.5))
    K.relief('inlay', fx, fy, nx, ny, -0.1, 0.03, arch_ring(IW + 0.6, IH + 0.4, IW, IH, PZ - 0.2))
    # the calligraphy round it, its inlaid borders, the floral spandrels, the dado panels
    for s in (-1, 1):
        K.relief('script', fx, fy, nx, ny, -0.1, 0.04, rect(0.55, PZ + 0.6, PZ + 26.1, s * 7.8))
        for e in (7.15, 8.45):
            K.relief('inlay', fx, fy, nx, ny, -0.1, 0.05, rect(0.1, PZ + 0.5, PZ + 27.4, s * e))
        K.relief('inlay', fx, fy, nx, ny, -0.1, 0.03, rect(1.0, PZ + 0.5, PZ + 2.8, s * 9.25))
        K.relief('floral', fx, fy, nx, ny, -0.1, 0.05, rect(0.85, PZ + 0.65, PZ + 2.65, s * 9.25))
        K.relief('inlay', fx, fy, nx, ny, -0.1, 0.03, rect(1.0, PZ + 3.4, PZ + 27.4, s * 9.25))
        K.relief('marble', fx, fy, nx, ny, -0.1, 0.05, rect(0.86, PZ + 3.55, PZ + 27.25, s * 9.25))
    K.relief('script', fx, fy, nx, ny, -0.1, 0.04, rect(8.35, PZ + 26.1, PZ + 27.2))
    for z in (PZ + 25.95, PZ + 27.3):
        K.relief('inlay', fx, fy, nx, ny, -0.1, 0.05, rect(8.55, z, z + 0.2))
    K.relief('floral', fx, fy, nx, ny, -0.1, 0.02, spandrel(7.05, IW + 0.6, (IW + 0.6) * 0.707, PZ - 0.2 + springing(IW + 0.6, IH + 0.4), PZ + 25.95))
    for s in (-1, 1):
        u = s * 10.5
        guldasta(fx + tx * u - nx * 0.2, fy + ty * u - ny * 0.2, PZ - 0.2, PZ + 33.0, 0.75, f'guldasta{k}{s}')
for k, (x, y) in enumerate(FAC):
    guldasta(x, y, PZ - 0.2, ROOF + 3.4, 0.8, f'cornerGuldasta{k}')

# ------------------------------------------------------------------ the drum and the great dome
DZ = ROOF + 0.2
RD = 10.8                                                                # the drum's radius
lathe('drumBase', M['tjMarble'], [(f * S, g * S) for f, g in ((RD + 0.9, 0.0), (RD + 0.9, 0.5), (RD + 0.4, 0.8), (RD + 0.4, 1.2), (0.0, 1.2))], PL.p(0.0, 0.0, DZ - 0.05),
      segs=64)
lathe('drum', M['tjMarble'], [(RD * S, 0.0), (RD * S, 8.0 * S), (0.0, 8.0 * S)], PL.p(0.0, 0.0, DZ), segs=64)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    c, s_ = math.cos(a), math.sin(a)
    K.relief('marble', (RD - 0.1) * c, (RD - 0.1) * s_, c, s_, -0.3, 0.12, arch_ring(3.2, 5.0, 2.7, 4.6, DZ + 1.6))
    K.relief('recess', (RD - 0.1) * c, (RD - 0.1) * s_, c, s_, -0.3, 0.05, [(u, DZ + 1.6 + z) for u, z in arch(2.7, 4.6)])
    K.relief('inlay', (RD - 0.1) * c, (RD - 0.1) * s_, c, s_, -0.3, 0.14, rect(0.08, DZ + 1.6, DZ + 6.8, 2.1))
lathe('drumCornice', M['tjMarble'], [(f * S, g * S) for f, g in ((RD, 0.0), (RD + 0.6, 0.4), (RD + 0.6, 0.8), (RD + 0.2, 1.1), (0.0, 1.1))], PL.p(0.0, 0.0, DZ + 7.5),
      segs=64)
lathe('drumBand', M['tjInlay'], [((RD + 0.05) * S, 0.0), ((RD + 0.05) * S, 0.25 * S), (0.0, 0.25 * S)], PL.p(0.0, 0.0, DZ + 7.0), segs=64)
DOME_Z = DZ + 8.5
FZ = onion('dome', 0.0, 0.0, DOME_Z, 12.8, 27.5, finial=0.55)             # the finial's tip, and its crescent
tube('crescent', M['gold'], [PL.p(0.85 * math.cos(math.radians(a)), 0.0, FZ + 0.9 + 0.85 * math.sin(math.radians(a))) for a in range(200, 345, 12)], 0.16 * S)
K.blob('gold', 0.0, 0.0, FZ + 0.25, 0.35)

# ------------------------------------------------------------------ the four chhatris round the dome
def chhatri(name, x, y, z, R, h_col, dome_r, dome_h):
    """A chhatri: its octagonal base, eight columns with bases and capitals carrying pointed arches, the
    sloping chhajja, a drum and an onion dome with its lotus and finial."""
    lathe(name + 'Base', M['tjMarble'], [(f * S, g * S) for f, g in ((R * 1.06, 0.0), (R * 1.06, 0.3), (R * 0.98, 0.45), (R * 0.98, 1.15), (R * 1.1, 1.3),
                                                                        (R * 1.1, 1.55), (0.0, 1.55))], (0, 0, 0), segs=8, matrix=Matrix.Translation(PL.p(x, y, z - 0.05)) @ OCT)
    zc, rc = z + 1.5, R * 0.8
    for k in range(8):
        a = math.pi / 8 + 2 * math.pi * k / 8
        column(f'{name}Col{k}', M['tjMarble'], *PL.xy(x + rc * math.cos(a), y + rc * math.sin(a)), PL.p(0, 0, zc).z, h_col * S, R * 0.075 * S, segs=10)
        am = a + math.pi / 8
        fw = 2 * rc * math.sin(math.pi / 8)
        K.relief('marble', x + rc * math.cos(math.pi / 8) * math.cos(am), y + rc * math.cos(math.pi / 8) * math.sin(am), math.cos(am), math.sin(am), -R * 0.06, R * 0.06,
                 spandrel(fw / 2 + 0.05, fw - R * 0.2, h_col - 0.15, zc, zc + h_col + 0.35))
    ze = zc + h_col + 0.35
    lathe(name + 'Chhajja', M['tjMarble'], [(f * S, g * S) for f, g in ((0.0, -0.05), (rc + 0.2, -0.05), (R * 1.18, -0.55), (R * 1.2, -0.4), (rc + 0.3, 0.3), (0.0, 0.3))],
          (0, 0, 0), segs=8, matrix=Matrix.Translation(PL.p(x, y, ze)) @ OCT)
    lathe(name + 'Drum', M['tjMarble'], [(dome_r * 0.86 * S, 0.0), (dome_r * 0.86 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(x, y, ze + 0.25), segs=32)
    onion(name + 'Dome', x, y, ze + 1.15, dome_r, dome_h)


for sx in (-1, 1):
    for sy in (-1, 1):
        chhatri(f'chhatri{sx}{sy}', sx * 17.5, sy * 17.5, ROOF + 0.2, 4.2, 4.6, 3.3, 6.4)

# ------------------------------------------------------------------ the four minarets
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 43.5, sy * 43.5
        name = f'minaret{sx}{sy}'
        lathe(name + 'Pedestal', M['tjMarble'], [(f * S, g * S) for f, g in ((4.3, 0.0), (4.3, 0.4), (4.0, 0.6), (4.0, 2.2), (4.4, 2.4), (4.4, 2.7), (0.0, 2.7))],
              (0, 0, 0), segs=8, matrix=Matrix.Translation(PL.p(x, y, PZ - 0.05)) @ OCT)
        r_at = lambda z: 3.3 - 0.6 * (z - PZ - 2.6) / 30.0
        for z0, z1 in ((PZ + 2.6, PZ + 13.0), (PZ + 13.5, PZ + 23.0), (PZ + 23.5, PZ + 32.0)):
            lathe(f'{name}Shaft{z0:.0f}', M['tjMarble'], [(r_at(z0) * S, 0.0), (r_at(z1) * S, (z1 - z0 + 0.1) * S), (0.0, (z1 - z0 + 0.1) * S)], PL.p(x, y, z0 - 0.05), segs=32)
            for zz in (z0 + 0.5, z1 - 0.9):
                lathe(f'{name}Band{zz:.0f}', M['tjInlay'], [((r_at(zz) + 0.04) * S, 0.0), ((r_at(zz) + 0.04) * S, 0.22 * S), (0.0, 0.22 * S)], PL.p(x, y, zz), segs=32)
        for zb in (PZ + 13.0, PZ + 23.0, PZ + 32.0):                     # the balconies: slab, corbels, railing
            rb = r_at(zb)
            annulus(f'{name}Slab{zb:.0f}', M['tjMarble'], (rb + 1.4) * S, rb * 0.5 * S, G + zb * S, G + (zb + 0.5) * S, segs=32, center=PL.xy(x, y))
            annulus(f'{name}Rail{zb:.0f}', M['tjMarble'], (rb + 1.4) * S, (rb + 1.2) * S, G + (zb + 1.35) * S, G + (zb + 1.5) * S, segs=32, center=PL.xy(x, y))
            for j in range(16):
                a = 2 * math.pi * j / 16
                c, s_ = math.cos(a), math.sin(a)
                K.side_prism('marble', x + rb * c, y + rb * s_, c, s_, 0.4, [(-0.2, zb - 1.3), (0.25, zb - 1.3), (1.3, zb - 0.05), (-0.2, zb - 0.05)])
            for j in range(24):
                a = 2 * math.pi * j / 24
                px, py = x + (rb + 1.3) * math.cos(a), y + (rb + 1.3) * math.sin(a)
                K.box('marble', px - 0.09, py - 0.09, px + 0.09, py + 0.09, zb + 0.45, zb + 1.4)
        chhatri(name + 'Top', x, y, PZ + 32.5, 2.6, 3.2, 2.5, 4.6)

# ------------------------------------------------------------------ the garden: kerbs, fountains, the tank, cypresses, beds and flowers, trees
for s in (-1, 1):
    K.box('kerb', s * 2.9, YC + 8.9, s * 3.9, TY0 - 0.3, GZ - 0.6, GZ + 0.3)
    K.clipped('kerb', [(s * 2.9, -200.0), (s * 3.9, -200.0), (s * 3.9, YC - 8.9), (s * 2.9, YC - 8.9)], GZ - 0.6, GZ + 0.3)
    for e in (-1, 1):
        K.clipped('kerb', [(s * 8.9, YC + e * 2.9), (s * 200.0, YC + e * 2.9), (s * 200.0, YC + e * 3.9), (s * 8.9, YC + e * 3.9)], GZ - 0.6, GZ + 0.3)
        K.clipped('edge', [(s * 11.0, YC + e * 11.0), (s * 200.0, YC + e * 11.0), (s * 200.0, YC + e * 11.35), (s * 11.0, YC + e * 11.35)], GZ - 0.2, GZ + 0.12)
    K.box('edge', s * 11.0, YC + 11.0, s * 11.35, TY0 - 12.0, GZ - 0.2, GZ + 0.12)
    K.clipped('edge', [(s * 11.0, -200.0), (s * 11.35, -200.0), (s * 11.35, YC - 11.0), (s * 11.0, YC - 11.0)], GZ - 0.2, GZ + 0.12)
    K.box('edge', s * 11.0, TY0 - 12.35, s * TX, TY0 - 12.0, GZ - 0.2, GZ + 0.12)
    K.box('edge', s * TX, TY0 - 12.35, s * (TX + 0.35), TY0, GZ - 0.2, GZ + 0.12)
JETS = [(0.0, y) for y in (-62.0, -68.0, -74.0, -80.0, -86.0)] + [(0.0, y) for y in (-114.0, -120.0, -126.0)] + [(s * x, YC) for s in (-1, 1) for x in (16.0, 24.0, 32.0)]
JETS += [(0.0, YC), (-3.6, YC - 3.6), (3.6, YC - 3.6), (-3.6, YC + 3.6), (3.6, YC + 3.6)]
for k, (x, y) in enumerate(JETS):
    base = GZ + 1.05 if abs(y - YC) < 8.0 and abs(x) < 8.0 else GZ - 0.45
    if PL.r(x, y) < PL.reach - 3.0:
        cylinder(f'jetNozzle{k}', M['gold'], 0.12 * S, 0.3 * S, PL.p(x, y, base - 0.1), segs=8)
        lathe(f'jet{k}', M['tjJet'], [(0.1 * S, 0.0), (0.06 * S, 1.6 * S), (0.0, 1.9 * S)], PL.p(x, y, base), segs=8)
        K.blob('jet', x, y, base + 1.75, 0.28, 0.8)
TANK = [(-9.0, YC - 9.0), (9.0, YC - 9.0), (9.0, YC + 9.0), (-9.0, YC + 9.0)]
K.band('marble', offset_outline(TANK, -1.4), GZ - 0.5, GZ + 1.3, 1.4)
K.band('marble', offset_outline(TANK, -1.4), GZ + 1.0, GZ + 1.45, 1.6)
K.solid('pool', offset_outline(TANK, -1.35), GZ - 0.5, GZ + 1.05)
K.box('marble', -3.0, YC - 11.4, 3.0, YC - 9.6, GZ - 0.2, GZ + 0.55)                     # the bench on its south side
K.box('marble', -2.8, YC - 11.4, 2.8, YC - 11.0, GZ + 0.55, GZ + 1.3)


def cypress(x, y, h):
    lathe(f'cypress{x:.0f}_{y:.0f}', M['tjCypress'], [(f * S, g * h * S) for f, g in ((0.0, 0.0), (0.7, 0.06), (1.15, 0.24), (1.08, 0.5), (0.75, 0.75), (0.32, 0.93),
                                                                                  (0.0, 1.0))], PL.p(x, y, GZ - 0.1), segs=16, smooth=True)


for s in (-1, 1):
    for y in [-74.0, -80.0, -86.0] + [-114.0, -120.0, -126.0]:
        if PL.r(s * 12.3, y) < PL.reach - 3.0:
            cypress(s * 12.3, y, rng.uniform(8.0, 9.5))
    for e in (-1, 1):
        for x in range(16, 100, 6):
            if PL.r(s * x, YC + e * 12.3) < PL.reach - 3.0:
                cypress(s * x, YC + e * 12.3, rng.uniform(8.0, 9.5))
for k in range(900):                                                     # the flowers in their beds
    x, y = rng.uniform(-100.0, 100.0), rng.uniform(-135.0, TY0 - 14.0)
    if ground(x, y) == SOIL and PL.r(x, y) < PL.reach - 2.0:
        K.blob(f'flower{k % 4}', x, y, GZ + 0.25, rng.uniform(0.3, 0.45), 0.7)


def shade_tree(x, y, h, r, seed):
    """A broad shade tree: its trunk and a crown of clustered leaf blobs in two greens."""
    lr = random.Random(seed)
    lathe(f'treeTrunk{seed}', M['trunk'], [(0.6 * S, 0.0), (0.45 * S, h * 0.55 * S), (0.0, h * 0.6 * S)], PL.p(x, y, GZ - 0.1), segs=10, smooth=True)
    for k in range(16):
        a, e = lr.uniform(0, 2 * math.pi), lr.uniform(0.0, 1.0)
        K.blob('leaf' if k % 2 else 'leafDark', x + r * 0.7 * e * math.cos(a), y + r * 0.7 * e * math.sin(a), h * 0.68 + r * 0.45 * (1 - e) + lr.uniform(-0.6, 0.6),
               r * lr.uniform(0.38, 0.5), 0.85)


for k, (x, y) in enumerate(((-40.0, -78.0), (42.0, -76.0), (-70.0, -76.0), (70.0, -78.0), (-28.0, -118.0), (30.0, -118.0), (-84.0, -40.0), (84.0, -40.0),
                            (-86.0, 8.0), (86.0, 8.0), (-78.0, 40.0), (78.0, 40.0))):
    shade_tree(x, y, rng.uniform(11.0, 13.0), rng.uniform(5.5, 6.5), 300 + k)
spots = [(rng.uniform(-9.5, 9.5), rng.uniform(-70.0, -60.0), GZ) for _ in range(6)] + [(s * rng.uniform(5.0, 10.0), rng.uniform(-130.0, -72.0), GZ) for s in (-1, 1) for _ in range(5)]
spots += [(rng.uniform(-60.0, 60.0), rng.uniform(-57.0, -50.0), TZ) for _ in range(6)] + [(rng.uniform(-40.0, 40.0), rng.uniform(-46.0, -31.0), PZ) for _ in range(6)]
spots += [(s * rng.uniform(20.0, 60.0), YC + e * rng.uniform(5.0, 10.0), GZ) for s in (-1, 1) for e in (-1, 1)]
K.people(spots, PL.people_scale(), seed=1653)
finish('halfDomes', DOMES, M['tjRecess'], smooth_all=True)
finish('lotusPetals', PETALS, M['tjMarble'], smooth_all=True)
K.build({'marble': M['tjMarble'], 'recess': M['tjRecess'], 'inlay': M['tjInlay'], 'script': M['tjScript'], 'floral': M['tjFloral'], 'jali': M['tjJali'],
         'shade': M['tjShade'], 'door': M['tjDoor'], 'pave': M['tjPave'], 'sand': M['tjSand'], 'sandDark': M['tjSandDark'], 'kerb': M['tjMarble'], 'edge': M['tjSand'],
         'pool': M['tjWater'],
         'gold': M['gold'], 'jet': M['tjJet'], 'leaf': M['tjLeaf'], 'leafDark': M['tjLeafDark'], 'flower0': M['tjFlower0'], 'flower1': M['tjFlower1'],
         'flower2': M['tjFlower2'], 'flower3': M['tjFlower3']})
render('taj-mahal')
