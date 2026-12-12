# Mont-Saint-Michel in the high-quality look (hq.py), laid out in metres: the tidal island at high tide,
# the sea all round it to the tile's edge; its granite rock, wooded on the north-west; the abbey on the
# summit: the west terrace and the church's classical west front, the Romanesque nave with its aisles,
# the transept, the crossing tower with its octagonal belfry and the slender crocketed spire carrying
# Saint Michael in gold (a scan: "Statue of St. Michael and dragon" by CUNO jiannibang, CC BY 4.0, in
# _sources/st-michael/), the Flamboyant Gothic choir with its ring of chapels, flying buttresses,
# pinnacles and balustrades; La Merveille on the north with its cloister and refectory, the abbots'
# lodgings and Tour Perrine on the south, Belle-Chaise and the Châtelet's two turrets; the village's
# granite and half-timbered houses under slate climbing the south-east slope round the parish church;
# the ramparts round its foot with their crenellations, machicolations and round towers, Tour Gabriel
# with its watch turret, the King's Gate and the Avancée; the footbridge across the bay on its slender
# piers, its shuttle, and people.
# Run: blender -b --factory-startup -P mont-saint-michel.py -- mont-saint-michel-1024.png 1024 mont-saint-michel.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
BEFORE = set(bpy.data.objects)
rng = random.Random(708)


def cavity(mat, distance, low):
    """Darkens a material in its hollows by ambient occlusion, so pale stone keeps its detail."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.samples = 8
    ao.inputs['Distance'].default_value = distance
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (low, low, low, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    l.new(ao.outputs['AO'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    base = bsdf.inputs['Base Color']
    if base.links:
        l.new(base.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = base.default_value
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], base)
    return mat


def streaked(name, light, dark, stretch=0.08, scale=60.0):
    """Granite streaked straight down its faces: noise stretched upright."""
    mat = material(name, light, 0.9, bump=0.45, bump_scale=90)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale * stretch)
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Detail'].default_value = 6.0
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = lin(dark)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = lin(light)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


def ashlar(name, base, mortar, vary, w, h, rough=0.82):
    """Coursed ashlar on every face: blocks w x h metres, laid on x and z on the faces turned to y, on
    y and z on those turned to x, and as paving on the tops."""
    mat = material(name, base, rough, vary=vary, vary_scale=12)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    cols, facs = [], []
    for a, b in (('X', 'Z'), ('Y', 'Z'), ('X', 'Y')):
        comb = n.new('ShaderNodeCombineXYZ')
        l.new(sep.outputs[a], comb.inputs['X'])
        l.new(sep.outputs[b], comb.inputs['Y'])
        br = n.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = (1, 1, 1, 1)
        br.inputs['Color2'].default_value = (0.86, 0.85, 0.83, 1)
        br.inputs['Mortar'].default_value = lin(mortar)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = 0.07 * S
        br.inputs['Brick Width'].default_value = w * S
        br.inputs['Row Height'].default_value = h * S
        l.new(comb.outputs['Vector'], br.inputs['Vector'])
        cols.append(br.outputs['Color'])
        facs.append(br.outputs['Fac'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])           # the object's own normal, as the blocks are laid in its space
    pick = []
    for axis in ('X', 'Z'):
        ab = n.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        l.new(nsep.outputs[axis], ab.inputs[0])
        gt = n.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = 0.5
        l.new(ab.outputs[0], gt.inputs[0])
        pick.append(gt.outputs[0])

    def choose(kind, outs):
        m1 = n.new('ShaderNodeMix')
        m1.data_type = kind
        l.new(pick[0], m1.inputs['Factor'])
        key = 'A' if kind == 'RGBA' else 2
        sa, sb = (m1.inputs['A'], m1.inputs['B']) if kind == 'RGBA' else (m1.inputs[2], m1.inputs[3])
        l.new(outs[0], sa)
        l.new(outs[1], sb)
        m2 = n.new('ShaderNodeMix')
        m2.data_type = kind
        l.new(pick[1], m2.inputs['Factor'])
        ta, tb = (m2.inputs['A'], m2.inputs['B']) if kind == 'RGBA' else (m2.inputs[2], m2.inputs[3])
        l.new(m1.outputs['Result'] if kind == 'RGBA' else m1.outputs[0], ta)
        l.new(outs[2], tb)
        return m2.outputs['Result'] if kind == 'RGBA' else m2.outputs[0]

    colour = choose('RGBA', cols)
    fac = choose('FLOAT', facs)
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    src = bsdf.inputs['Base Color'].links[0].from_socket
    l.new(src, mul.inputs['A'])
    l.new(colour, mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.55
    bump.inputs['Distance'].default_value = 0.0015
    l.new(fac, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


S = 0.0096              # metres to the tile's units
M['bay'] = material('msmBay', '#3a7fa2', 0.05, vary='#4a90b0', vary_scale=3, bump=0.05, bump_scale=40, coat=0.8)
bpy.data.objects['turf'].data.materials[0] = M['bay']
M['msmStone'] = cavity(material('msmStone', '#d6ccb6', 0.75, vary='#c8bda6', vary_scale=22, bump=0.25, bump_scale=260), 0.025, 0.42)
M['msmShade'] = cavity(material('msmShade', '#bdb29b', 0.8, vary='#b0a58e', vary_scale=22, bump=0.25, bump_scale=260), 0.025, 0.45)
M['msmBase'] = cavity(ashlar('msmBase', '#bdb39e', '#8f8572', '#b1a792', 1.6, 0.8), 0.03, 0.5)
M['msmWall'] = cavity(ashlar('msmWall', '#c4baa4', '#968c78', '#b8ae98', 1.4, 0.7), 0.03, 0.5)
M['msmDark'] = material('msmDark', '#24262d', 0.6)
M['msmLead'] = banded(material('msmLead', '#545e6c', 0.5, vary='#48525f', vary_scale=14, bump=0.12, bump_scale=200, metallic=0.2), 'Z', 150.0, 0.25)
M['msmSlate'] = banded(material('msmSlate', '#4a515d', 0.6, vary='#414753', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 160.0, 0.3)
M['msmPave'] = material('msmPave', '#cfc7b4', 0.8, vary='#c0b7a2', vary_scale=60, bump=0.2, bump_scale=300)
M['msmGranite'] = material('msmGranite', '#958d7f', 0.85, vary='#7c7569', vary_scale=7, bump=0.35, bump_scale=70)
M['msmWet'] = material('msmWet', '#5d584f', 0.5, vary='#6a645a', vary_scale=12, bump=0.4, bump_scale=120, coat=0.4)
M['msmGrass'] = material('msmGrass', '#7aa24a', 0.85, vary='#6b9341', vary_scale=9, bump=0.2, bump_scale=300)
M['msmWoods'] = material('msmWoods', '#4a6e38', 0.9, vary='#3f6131', vary_scale=9, bump=0.3, bump_scale=200)
M['msmLawn'] = material('msmLawn', '#6fa544', 0.85, vary='#639a3c', vary_scale=20, bump=0.1, bump_scale=300)
M['msmTimber'] = material('msmTimber', '#5a3e2b', 0.7)
M['msmDoor'] = material('msmDoor', '#4b3426', 0.7)
M['msmDeck'] = material('msmDeck', '#ddd8cc', 0.7, vary='#d1ccbf', vary_scale=30)
M['msmSteel'] = material('msmSteel', '#8e979f', 0.4, metallic=0.6)
M['msmShuttle'] = material('msmShuttle', '#efe9da', 0.35, coat=0.3)
HOUSE = [cavity(ashlar(f'msmHouse{i}', c, m, v, 1.0, 0.5) if i < 3 else material(f'msmHouse{i}', c, 0.8, vary=v, vary_scale=24, bump=0.15, bump_scale=200), 0.02, 0.55)
         for i, (c, m, v) in enumerate((('#b3aa98', '#8f8676', '#a79e8c'), ('#a39a89', '#81796a', '#978e7d'), ('#c2b9a6', '#9c9381', '#b6ad9a'),
                                         ('#e6dcc8', '', '#dad0bb'), ('#d9ccb2', '', '#cdbfa4')))]

Z0 = G
RC = (PLINTH_R - 0.006) / S
A, B = 128.0, 112.0     # the island's half-widths at the waterline, east and north
TW = 0.93               # the ramparts' line
R0, R1 = math.radians(-150.0), math.radians(50.0)    # the ramparts run from Tour Gabriel round to Tour du Nord
ZF = 78.0               # the abbey church's floor


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def edge(phi):
    return 1.0 + 0.04 * math.sin(3 * phi + 0.8) + 0.025 * math.cos(5 * phi + 0.3)


def polar(x, y):
    phi = math.atan2(y / B, x / A)
    return math.hypot(x / A, y / B) / edge(phi), phi


def at(t, phi):
    e = edge(phi)
    return t * A * e * math.cos(phi), t * B * e * math.sin(phi)


def rock(x, y):
    """The ground's height in metres above the sea."""
    t, phi = polar(x, y)
    tt = min(t, 1.0)
    h = 82.0 * (1.0 - tt ** 1.1) ** 1.05
    h += (1.8 * math.sin(0.21 * x + 1.3) * math.cos(0.17 * y) + 1.1 * math.sin(0.37 * x - 0.29 * y + 0.5)) * 4.0 * tt * (1.0 - tt)
    h += (0.5 * math.sin(0.83 * x + 0.4 * y) * math.cos(0.71 * y - 0.3 * x) + 0.3 * math.sin(1.37 * x + 2.1) * math.sin(1.21 * y)) * 4.0 * tt * (1.0 - tt)
    if R0 <= phi <= R1:
        if t <= TW:
            return max(h, 6.5)
        return 6.5 - 8.0 * min(1.0, (t - TW) / 0.03)
    if t <= 1.0:
        return h
    return max(-1.5, h - (t - 1.0) * 60.0)


def pick(z, nz, x, y):
    zm = z / S
    t, phi = polar(x / S, y / S)
    deg = math.degrees(phi)
    if zm < 0.7:
        return 0
    if (deg > 95.0 or deg < -168.0) and zm < 46.0 and nz > 0.5:
        return 3
    if zm > 47.0 or nz < 0.5:
        return 1
    xm, ym = x / S, y / S
    patch = math.sin(0.085 * xm + 1.0) * math.cos(0.11 * ym - 0.5) + 0.5 * math.sin(0.21 * xm - 0.16 * ym + 0.7)
    if -100.0 < deg < 40.0 and zm < 40.0:
        return 1 if patch > 0.75 else 2
    return 1 if patch > 0.05 + (47.0 - zm) / 60.0 else 2


terrain('mount', lambda x, y: rock(x / S, y / S) * S, [M['msmWet'], M['msmGranite'], M['msmGrass'], M['msmWoods']], pick,
        rings=130, segs=440, r_max=146.0 * S)

stone, shade, base, wall, roof, lead, pave, lawn = (bmesh.new() for _ in range(8))
WIN, FIN, CROCK, LCROCK, TIMB, DOORS = [], [], [], [], [], []


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    prism(bm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def obox(bm, cx, cy, ux, uy, w, d, z0, z1):
    """A box turned to face (uy, -ux) outward: w along (ux, uy), d across it."""
    nx, ny = uy, -ux
    pts = [(cx + ux * su * w / 2 + nx * sn * d / 2, cy + uy * su * w / 2 + ny * sn * d / 2) for su, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    prism(bm, pts, z0, z1)


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def ridge_x(bm, x0, x1, y0, y1, z0, z1):
    ym = (y0 + y1) / 2
    v = [bm.verts.new(P(x, y, z0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] + [bm.verts.new(P(x, ym, z1)) for x in (x0, x1)]
    bm.faces.new((v[0], v[1], v[2], v[3]))
    bm.faces.new((v[0], v[1], v[5], v[4]))
    bm.faces.new((v[3], v[2], v[5], v[4]))
    bm.faces.new((v[0], v[4], v[3]))
    bm.faces.new((v[1], v[2], v[5]))


def ridge_y(bm, x0, x1, y0, y1, z0, z1):
    xm = (x0 + x1) / 2
    v = [bm.verts.new(P(x, y, z0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] + [bm.verts.new(P(xm, y, z1)) for y in (y0, y1)]
    bm.faces.new((v[0], v[1], v[2], v[3]))
    bm.faces.new((v[0], v[4], v[5], v[3]))
    bm.faces.new((v[1], v[4], v[5], v[2]))
    bm.faces.new((v[0], v[1], v[4]))
    bm.faces.new((v[3], v[2], v[5]))


def oroof(bm, cx, cy, ux, uy, w, d, z0, rise, over=0.5):
    """A pitched roof on a turned box (as obox), its ridge along (ux, uy)."""
    nx, ny = uy, -ux
    hw, hd = w / 2 + over, d / 2 + over

    def q(su, sn, z):
        return bm.verts.new(P(cx + ux * su * hw + nx * sn * hd, cy + uy * su * hw + ny * sn * hd, z))
    add_prism(bm, [q(-1, -1, z0), q(-1, 1, z0), q(-1, 0, z0 + rise)], [q(1, -1, z0), q(1, 1, z0), q(1, 0, z0 + rise)])


def gable_x(bm, y0, y1, x0, x1, z0, h):
    yc = (y0 + y1) / 2
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in ((y0, z0), (y1, z0), (yc, z0 + h))],
              [bm.verts.new(P(x1, y, z)) for y, z in ((y0, z0), (y1, z0), (yc, z0 + h))])


def gable_y(bm, x0, x1, y0, y1, z0, h):
    xc = (x0 + x1) / 2
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in ((x0, z0), (x1, z0), (xc, z0 + h))],
              [bm.verts.new(P(x, y1, z)) for x, z in ((x0, z0), (x1, z0), (xc, z0 + h))])


def window(x, y, z, w, h, n, shape='pointed', into=None):
    q = P(x, y, z)
    (WIN if into is None else into).append((q.x, q.y, q.z, w * S, h * S, n, shape))


def gspire(cx, cy, z0, w, h, bm, crockets=True):
    """A square spirelet with crockets up its edges and a finial."""
    hw = w / 2
    b = [bm.verts.new(P(cx + dx, cy + dy, z0)) for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
    top = bm.verts.new(P(cx, cy, z0 + h))
    for k in range(4):
        bm.faces.new((b[k], b[(k + 1) % 4], top))
    bm.faces.new(list(reversed(b)))
    if crockets:
        for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)):
            for f in (0.35, 0.65):
                q = P(cx + dx * (1 - f), cy + dy * (1 - f), z0 + h * f)
                CROCK.append(((q.x, q.y, q.z), w * 0.17 * S, 1.0))
    q = P(cx, cy, z0 + h + w * 0.15)
    FIN.append(((q.x, q.y, q.z), w * 0.2 * S, 1.2))


def pinnacle(cx, cy, z0, h, w):
    box(shade, cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, z0 - 0.3, z0 + 0.45 * h)
    box(stone, cx - w * 0.62, cy - w * 0.62, cx + w * 0.62, cy + w * 0.62, z0 + 0.45 * h, z0 + 0.45 * h + 0.35)
    gspire(cx, cy, z0 + 0.45 * h + 0.35, w * 1.05, 0.55 * h - 0.35, stone)


def parapet(bm, pts, z, closed=False, step=1.3):
    """A pierced balustrade along a line of points: a rail on little posts."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for (ax, ay), (bx, by) in segs:
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L * 0.25, (bx - ax) / L * 0.25
        prism(bm, [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)], z + 0.95, z + 1.3)
        n = max(1, int(L / step))
        for k in range(n + 1):
            x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            box(bm, x - 0.17, y - 0.17, x + 0.17, y + 0.17, z - 0.2, z + 0.95)


def merlons(bm, pts, z, outward=True, gap=2.5, size=1.4, thick=0.9, high=1.5):
    """Crenellations along a line: blocks every `gap` metres."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        if L < 0.01:
            continue
        ux, uy = (bx - ax) / L, (by - ay) / L
        n = max(1, int(L / gap))
        for k in range(n):
            f = (k + 0.5) / n
            obox(bm, ax + (bx - ax) * f, ay + (by - ay) * f, ux, uy, size, thick, z, z + high)


# ================================================================== THE ABBEY
YC0, YC1, YM = 4.0, 16.0, 10.0      # the church's central vessel, south and north walls
box(base, -58.0, -9.0, 30.0, 31.0, 24.0, ZF - 0.4)                         # the platform built up round the summit
CHEV = [(29.5, -10.0)] + [(30.0 + 20.0 * math.cos(math.radians(a)), YM + 20.0 * math.sin(math.radians(a))) for a in range(-90, 91, 15)] + [(29.5, 30.0)]
prism(base, CHEV, 28.0, ZF - 0.6)                                            # the crypt of the great pillars under the choir
for k in range(7):                                                           # its buttresses
    a = math.radians(-90 + 30 * k)
    cx, cy = 30.0 + 20.6 * math.cos(a), YM + 20.6 * math.sin(a)
    obox(wall, cx, cy, -math.sin(a), math.cos(a), 2.2, 3.2, 28.0, ZF - 6.0 - 2.0 * (k % 2))
for x in (-50.0, -42.0, -26.0, -14.0, -2.0, 10.0, 22.0):                    # buttresses down the platform's south wall
    box(wall, x - 1.1, -11.2, x + 1.1, -8.6, 24.0, ZF - 5.0)
for y in (-4.0, 6.0, 16.0, 26.0):                                            # and its west wall
    box(wall, -60.4, y - 1.1, -57.6, y + 1.1, 24.0, ZF - 4.0)
for x in (-46.0, -38.0, -30.0, -20.0, -8.0, 4.0, 16.0, 26.0):              # its small windows
    window(x, -9.05, ZF - 14.0, 0.9, 2.4, (0, -1), 'round')
    window(x, -9.05, ZF - 7.0, 1.2, 2.8, (0, -1), 'round')
for y in (1.0, 11.0, 21.0):
    window(-58.05, y, ZF - 12.0, 1.0, 2.6, (-1, 0), 'round')
    window(-58.05, y, ZF - 6.5, 1.3, 3.0, (-1, 0), 'round')

# ------------------------------------------------------------------ the west terrace and the west front
box(pave, -57.6, -8.6, -38.2, 30.6, ZF - 0.8, ZF - 0.15)
parapet(stone, [(-57.8, 30.8), (-57.8, -8.8), (-38.4, -8.8)], ZF - 0.15)
FX0 = -38.6
box(stone, FX0, 2.4, FX0 + 2.6, 17.6, ZF - 0.5, ZF + 21.6)
gable_x(stone, 2.4, 17.6, FX0, FX0 + 2.6, ZF + 21.6, 10.0)
for y in (3.0, 7.6, 12.4, 17.0):                                            # the classical pilasters
    box(shade, FX0 - 0.7, y - 0.55, FX0 + 0.3, y + 0.55, ZF - 0.5, ZF + 20.4)
box(shade, FX0 - 0.9, 2.2, FX0 + 0.3, 17.8, ZF + 10.6, ZF + 11.5)          # the cornices
box(shade, FX0 - 1.0, 2.1, FX0 + 0.3, 17.9, ZF + 20.4, ZF + 21.9)
window(FX0 - 0.75, YM, ZF - 0.15, 3.2, 6.6, (-1, 0), 'round')              # the portal
window(FX0 - 0.75, YM, ZF + 12.6, 2.8, 6.2, (-1, 0), 'round')              # the window over it
for y in (5.3, 14.7):
    window(FX0 - 0.75, y, ZF + 3.0, 1.2, 4.0, (-1, 0), 'round')
window(FX0 - 0.3, YM, ZF + 24.2, 1.8, 1.8, (-1, 0), 'round')               # the oculus in the gable
q = P(FX0 + 0.6, YM, ZF + 31.9)
FIN.append(((q.x, q.y, q.z), 0.7 * S, 1.3))

# ------------------------------------------------------------------ the Romanesque nave and its aisles
NX0, NX1 = FX0 + 1.4, -5.5
box(stone, NX0, YC0, NX1, YC1, ZF - 0.5, ZF + 21.8)
ridge_x(roof, NX0 - 0.2, NX1, YC0 - 0.6, YC1 + 0.6, ZF + 21.8, ZF + 31.0)
for sy, (a0, a1) in ((-1, (-1.6, YC0 + 0.4)), (1, (YC1 - 0.4, 21.6))):
    box(stone, NX0, a0, NX1, a1, ZF - 0.5, ZF + 11.0)
    yo = a0 if sy < 0 else a1
    yi = YC0 if sy < 0 else YC1
    v = [roof.verts.new(P(x, y, z)) for x, y, z in ((NX0, yo + sy * 0.4, ZF + 10.8), (NX1, yo + sy * 0.4, ZF + 10.8), (NX1, yi, ZF + 14.6), (NX0, yi, ZF + 14.6))]
    roof.faces.new(v)
for k in range(4):
    x = NX0 + 1.0 + 7.4 * k
    for sy in (-1, 1):
        yo = -1.6 if sy < 0 else 21.6
        yw = YC0 if sy < 0 else YC1
        box(shade, x - 0.7, yo - sy * 0.3, x + 0.7, yo + sy * 1.1, ZF - 0.5, ZF + 10.0)          # the aisle's buttress strips
        box(shade, x - 0.55, yw - sy * 0.3, x + 0.55, yw + sy * 0.6, ZF + 14.0, ZF + 21.4)      # the clerestory's
        if k < 3:
            window(x + 3.7, yo + sy * 0.05, ZF + 3.0, 1.6, 4.4, (0, sy), 'round')
            window(x + 3.7, yw + sy * 0.05, ZF + 15.0, 1.7, 4.6, (0, sy), 'round')
box(shade, NX0, YC0 - 0.5, NX1, YC0 + 0.1, ZF + 21.2, ZF + 22.2)            # the eaves' corbel tables
box(shade, NX0, YC1 - 0.1, NX1, YC1 + 0.5, ZF + 21.2, ZF + 22.2)

# ------------------------------------------------------------------ the transept
box(stone, -6.0, -9.0, 6.0, 29.0, ZF - 0.5, ZF + 21.8)
ridge_y(roof, -6.6, 6.6, -8.4, 28.4, ZF + 21.8, ZF + 31.0)
for y0, y1, n in ((-9.2, -8.0, -1), (28.0, 29.2, 1)):
    gable_y(stone, -6.6, 6.6, y0, y1, ZF + 21.8, 9.6)
    yf = y0 if n < 0 else y1
    window(0.0, yf + n * 0.05, ZF + 4.0, 3.8, 11.5, (0, n))
    window(0.0, yf + n * 0.05, ZF + 24.0, 1.4, 3.0, (0, n))
    for x in (-6.0, 6.0):
        box(shade, x - 1.0, yf - 1.0, x + 1.0, yf + 1.0, 64.0, ZF + 23.0)
        pinnacle(x, yf, ZF + 23.0, 6.0, 1.3)
for x in (-6.0, 6.0):
    window(x + (0.05 if x > 0 else -0.05), -3.5, ZF + 13.5, 1.6, 6.0, (1 if x > 0 else -1, 0), 'round')

# ------------------------------------------------------------------ the crossing tower, its belfry and spire
TX0, TX1, TY0, TY1 = -6.3, 6.3, 3.7, 16.3
TT = ZF + 39.0
box(stone, TX0, TY0, TX1, TY1, ZF - 0.5, TT)
for cx in (TX0, TX1):
    for cy in (TY0, TY1):
        sx, sy = (1 if cx > 0 else -1), (1 if cy > YM else -1)
        box(shade, cx - sx * 1.4, cy - sy * 0.2, cx + sx * 0.5, cy + sy * 0.5, ZF + 24.0, TT - 0.8)
        box(shade, cx - sx * 0.2, cy - sy * 1.4, cx + sx * 0.5, cy + sy * 0.5, ZF + 24.0, TT - 1.0)
for u in (-2.8, 2.8):
    for n, (wx, wy) in (((0, -1), (u, TY0 - 0.05)), ((0, 1), (u, TY1 + 0.05)), ((-1, 0), (TX0 - 0.05, YM + u)), ((1, 0), (TX1 + 0.05, YM + u))):
        window(wx, wy, ZF + 31.2, 1.7, 6.2, n)
box(shade, TX0 - 0.6, TY0 - 0.6, TX1 + 0.6, TY1 + 0.6, TT - 0.8, TT + 0.1)
parapet(stone, [(TX0 - 0.3, TY0 - 0.3), (TX1 + 0.3, TY0 - 0.3), (TX1 + 0.3, TY1 + 0.3), (TX0 - 0.3, TY1 + 0.3)], TT + 0.1, closed=True)
for cx in (TX0 + 0.8, TX1 - 0.8):
    for cy in (TY0 + 0.8, TY1 - 0.8):
        pinnacle(cx, cy, TT + 0.1, 9.0, 1.4)
OCT = math.radians(22.5)
OT = TT + 10.5
prism(stone, ngon(0.0, YM, 5.0, 8, OCT), TT - 0.5, OT)
for k in range(8):
    a = 2 * math.pi * k / 8
    ca, sa = math.cos(a), math.sin(a)
    window(4.62 * ca + 0.05 * ca, YM + 4.62 * sa + 0.05 * sa, TT + 1.6, 1.5, 6.6, (ca, sa))
    gx, gy = 4.75 * ca, YM + 4.75 * sa                                          # a gablet over each opening
    tan = (-sa, ca)
    add_prism(shade, [shade.verts.new(P(gx + tan[0] * dx, gy + tan[1] * dx, z)) for dx, z in ((-1.1, OT - 2.2), (1.1, OT - 2.2), (0.0, OT + 0.9))],
              [shade.verts.new(P(gx - 0.5 * ca + tan[0] * dx, gy - 0.5 * sa + tan[1] * dx, z)) for dx, z in ((-1.1, OT - 2.2), (1.1, OT - 2.2), (0.0, OT + 0.9))])
prism(shade, ngon(0.0, YM, 5.45, 8, OCT), OT - 0.3, OT + 0.5)
for k in range(8):
    a = OCT + 2 * math.pi * k / 8
    pinnacle(5.1 * math.cos(a), YM + 5.1 * math.sin(a), OT + 0.5, 6.5, 0.85)
SPB, SPT = OT + 0.5, ZF + 75.5
ring = [lead.verts.new(P(3.7 * math.cos(OCT + 2 * math.pi * k / 8), YM + 3.7 * math.sin(OCT + 2 * math.pi * k / 8), SPB - 0.3)) for k in range(8)]
apex = lead.verts.new(P(0.0, YM, SPT))
for k in range(8):
    lead.faces.new((ring[k], ring[(k + 1) % 8], apex))
lead.faces.new(list(reversed(ring)))
for k in range(8):
    a = OCT + 2 * math.pi * k / 8
    for j in range(1, 10):
        f = j / 10.5
        q = P(3.65 * (1 - f) * math.cos(a), YM + 3.65 * (1 - f) * math.sin(a), SPB + (SPT - SPB) * f)
        LCROCK.append(((q.x, q.y, q.z), (0.5 - 0.28 * f) * S, 1.0))
for zb, rb in ((SPB + 6.0, 2.78), (SPB + 15.0, 1.62)):
    cylinder(f'spireband{zb:.0f}', M['msmShade'], (rb + 0.25) * S, 0.7 * S, P(0.0, YM, zb), segs=8, r2=(rb + 0.15) * S)
cylinder('statueFoot', M['gold'], 0.5 * S, 0.6 * S, P(0.0, YM, SPT - 0.4), segs=12)
src = import_model('st-michael', 'stMichaelSource')
if src is not None:
    stand_sourced(src, cut=0.33, turn=0.0, height=4.6 * S, z=0.0, mat=M['gold'], report=False)
    src.matrix_world = Matrix.Translation(P(0.0, YM, SPT + 0.15))

# ------------------------------------------------------------------ the Flamboyant choir
CX0, CX1 = 5.6, 30.0
CH = ZF + 26.0
box(stone, CX0, YC0, CX1, YC1, ZF - 0.5, CH)
ridge_x(roof, CX0, CX1, YC0 - 0.6, YC1 + 0.6, CH, CH + 9.0)
APS = [(CX1 - 0.5, YM - 6.0)] + [(CX1 + 6.0 * math.cos(math.radians(a)), YM + 6.0 * math.sin(math.radians(a))) for a in range(-90, 91, 18)] + [(CX1 - 0.5, YM + 6.0)]
prism(stone, APS, ZF - 0.5, CH)
lathe('apseroof', M['msmLead'], [(6.6 * S, 0.0), (0.0, 9.0 * S)], P(CX1, YM, CH), segs=20)
AH = ZF + 13.0
for sy, (a0, a1) in ((-1, (-2.6, YC0 + 0.4)), (1, (YC1 - 0.4, 22.6))):
    box(stone, CX0, a0, CX1, a1, ZF - 0.5, AH)
    yo = a0 if sy < 0 else a1
    yi = YC0 if sy < 0 else YC1
    v = [roof.verts.new(P(x, y, z)) for x, y, z in ((CX0, yo + sy * 0.3, AH + 0.6), (CX1, yo + sy * 0.3, AH + 0.6), (CX1, yi, AH + 3.6), (CX0, yi, AH + 3.6))]
    roof.faces.new(v)
    parapet(stone, [(CX0, yo), (CX1, yo)], AH)
AMB = [(CX1 - 0.4, YM - 12.6)] + [(CX1 + 12.6 * math.cos(math.radians(a)), YM + 12.6 * math.sin(math.radians(a))) for a in range(-90, 91, 15)] + [(CX1 - 0.4, YM + 12.6)]
prism(stone, AMB, ZF - 0.5, AH)
prism(roof, [(x, y) for x, y in AMB], AH, AH + 0.9)
parapet(stone, AMB[1:-1], AH + 0.9)
parapet(stone, [(CX0, YC0 - 0.15), (CX1, YC0 - 0.15)], CH)
parapet(stone, [(CX0, YC1 + 0.15), (CX1, YC1 + 0.15)], CH)
parapet(stone, [(CX1 + 6.15 * math.cos(math.radians(a)), YM + 6.15 * math.sin(math.radians(a))) for a in range(-90, 91, 18)], CH)
for k, a in enumerate(range(-60, 61, 30)):                                   # the ring of chapels
    ar = math.radians(a)
    cx, cy = CX1 + 15.0 * math.cos(ar), YM + 15.0 * math.sin(ar)
    prism(stone, ngon(cx, cy, 3.8, 8, OCT), ZF - 0.5, ZF + 11.5)
    lathe(f'chapelroof{k}', M['msmLead'], [(4.2 * S, 0.0), (0.0, 4.5 * S)], P(cx, cy, ZF + 11.5), segs=8)
    q = P(cx, cy, ZF + 16.2)
    FIN.append(((q.x, q.y, q.z), 0.4 * S, 1.3))
    for da in (-0.7, 0.0, 0.7):
        window(cx + 3.55 * math.cos(ar + da), cy + 3.55 * math.sin(ar + da), ZF + 2.5, 1.2, 6.5, (math.cos(ar + da), math.sin(ar + da)))
BAYS = [CX0 + 3.0 + 6.1 * k for k in range(4)]
for x in BAYS:
    for sy in (-1, 1):
        yp = -9.0 if sy < 0 else 29.0
        box(shade, x - 1.0, yp - 1.0, x + 1.0, yp + 1.0, 58.0, ZF + 19.0)               # the buttress pier
        pinnacle(x, yp, ZF + 19.0, 9.5, 1.5)
        yw = YC0 - 0.3 if sy < 0 else YC1 + 0.3
        bar(f'flyerhigh{sy}{x:.0f}', M['msmShade'], P(x, yp, ZF + 17.0), P(x, yw, ZF + 23.5), 0.75 * S)
        bar(f'flyerlow{sy}{x:.0f}', M['msmShade'], P(x, yp, ZF + 13.5), P(x, yw, ZF + 19.0), 0.75 * S)
        pinnacle(x, YC0 - 0.2 if sy < 0 else YC1 + 0.2, CH, 6.0, 1.0)
        box(shade, x - 0.7, (a := (-2.6 if sy < 0 else 22.6)) - 0.6, x + 0.7, a + 0.6, ZF - 0.5, AH + 2.5)
        pinnacle(x, a, AH + 2.5, 5.0, 1.0)
    if x + 3.05 < CX1 - 1.0:
        for sy in (-1, 1):
            window(x + 3.05, (YC0 - 0.05) if sy < 0 else (YC1 + 0.05), ZF + 15.5, 2.6, 9.6, (0, sy))
            window(x + 3.05, (-2.65) if sy < 0 else 22.65, ZF + 2.5, 2.4, 8.4, (0, sy))
for a in (-67.5, -22.5, 22.5, 67.5):                                          # the chevet's flyers
    ar = math.radians(a)
    x, y = CX1 + 20.0 * math.cos(ar), YM + 20.0 * math.sin(ar)
    box(shade, x - 1.0, y - 1.0, x + 1.0, y + 1.0, 40.0, ZF + 19.0)
    pinnacle(x, y, ZF + 19.0, 9.5, 1.5)
    bar(f'apseflyer{a:.0f}', M['msmShade'], P(x, y, ZF + 17.0), P(CX1 + 6.3 * math.cos(ar), YM + 6.3 * math.sin(ar), ZF + 23.5), 0.75 * S)
    bar(f'apseflyerlow{a:.0f}', M['msmShade'], P(x, y, ZF + 13.5), P(CX1 + 6.3 * math.cos(ar), YM + 6.3 * math.sin(ar), ZF + 19.0), 0.75 * S)
    pinnacle(CX1 + 6.2 * math.cos(ar), YM + 6.2 * math.sin(ar), CH, 6.0, 1.0)
for a in range(-72, 73, 36):
    ar = math.radians(a)
    window(CX1 + 6.0 * math.cos(ar), YM + 6.0 * math.sin(ar), ZF + 15.5, 2.0, 9.6, (math.cos(ar), math.sin(ar)))

# ------------------------------------------------------------------ the abbots' lodgings, Tour Perrine, Belle-Chaise and the Châtelet
box(base, -4.0, -31.0, 31.0, -12.6, 36.0, ZF - 6.0)
box(stone, -4.0, -31.0, 31.0, -12.6, ZF - 6.5, ZF + 3.0)
ridge_x(roof, -4.4, 31.4, -31.5, -12.1, ZF + 3.0, ZF + 11.0)
box(shade, -4.3, -31.4, 31.3, -30.6, ZF - 6.6, ZF - 5.8)
for k in range(8):
    x = -1.0 + 4.3 * k
    window(x, -31.05, ZF - 4.6, 1.3, 2.6, (0, -1), 'rect')
    window(x, -31.05, ZF - 0.2, 1.3, 2.6, (0, -1), 'rect')
    window(x, -31.05, ZF - 14.0, 0.8, 2.2, (0, -1), 'rect')
    if k % 2 == 0:
        box(stone, x - 1.0, -31.4, x + 1.0, -29.4, ZF + 2.6, ZF + 5.6)                  # a dormer
        ridge_y(roof, x - 1.3, x + 1.3, -31.7, -28.6, ZF + 5.6, ZF + 7.4)
        window(x, -31.45, ZF + 3.2, 1.0, 2.0, (0, -1), 'rect')
for x in (3.0, 11.6, 20.2, 28.8):                                           # its buttresses
    box(base, x - 0.9, -32.8, x + 0.9, -30.6, 36.0, ZF - 7.0)
box(base, -11.0, -34.0, -2.0, -24.0, 34.0, ZF + 12.0)                        # Tour Perrine
hip_roof('perrineRoof', M['msmSlate'], -6.5 * S, -29.0 * S, Z0 + (ZF + 12.0) * S, 9.8 * S, 10.8 * S, 7.5 * S, over=0.3 * S)
box(shade, -11.3, -34.3, -1.7, -23.7, ZF + 11.2, ZF + 12.3)
for z in (ZF - 10.0, ZF - 4.0, ZF + 2.0, ZF + 7.0):
    window(-6.5, -34.05, z, 1.1, 2.4, (0, -1), 'rect')
    window(-11.05, -29.0, z, 1.1, 2.4, (-1, 0), 'rect')
box(base, 30.6, -27.0, 46.0, -13.0, 42.0, ZF - 2.0)                         # Belle-Chaise
ridge_x(roof, 30.6, 46.4, -27.4, -12.6, ZF - 2.0, ZF + 5.5)
for x in (34.0, 38.5, 43.0):
    window(x, -27.05, ZF - 9.0, 1.6, 4.6, (0, -1))
box(base, 33.0, -34.0, 43.5, -26.5, 44.0, ZF - 5.5)                         # the Châtelet
box(shade, 32.7, -34.3, 43.8, -26.2, ZF - 6.2, ZF - 5.5)
merlons(stone, [(32.9, -34.1), (43.6, -34.1)], ZF - 5.5, gap=1.9, size=1.0, thick=0.7, high=1.3)
window(38.25, -34.05, 48.5, 3.0, 6.0, (0, -1), 'pointed')
for cx in (33.6, 42.9):                                                       # its two turrets on corbels
    lathe(f'chateletcorbel{cx:.0f}', M['msmShade'], [(0.6 * S, 0.0), (2.3 * S, 3.0 * S), (0.0, 3.0 * S)], P(cx, -34.4, 50.0), segs=20)
    cylinder(f'chateletturret{cx:.0f}', M['msmWall'], 2.3 * S, (ZF - 1.5 - 53.0) * S, P(cx, -34.4, 53.0), segs=24)
    cylinder(f'chateletmach{cx:.0f}', M['msmShade'], 2.7 * S, 1.2 * S, P(cx, -34.4, ZF - 3.2), segs=24)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        obox(stone, cx + 2.2 * math.cos(a), -34.4 + 2.2 * math.sin(a), -math.sin(a), math.cos(a), 1.0, 0.6, ZF - 1.6, ZF - 0.2)
    window(cx, -36.72, ZF - 10.0, 0.5, 1.6, (0, -1), 'rect')

# ------------------------------------------------------------------ La Merveille, the west buildings
box(base, -26.0, 29.0, 30.0, 51.0, 16.0, ZF - 0.6)
for x in range(-23, 30, 6):                                                    # its tall buttresses on the north
    box(wall, x - 0.9, 50.0, x + 0.9, 53.2, 16.0, ZF - 3.0)
    for z in (36.0, 50.0, 64.0):
        window(x + 3.0, 51.05, z, 1.4, 6.0 if z > 40 else 3.0, (0, 1))
box(stone, 4.0, 30.0, 30.0, 50.0, ZF - 1.0, ZF + 9.0)                         # the refectory and the guests' hall over it
ridge_x(roof, 3.6, 30.4, 29.6, 50.4, ZF + 9.0, ZF + 17.5)
gable_x(stone, 30.0, 50.0, 29.8, 30.6, ZF + 9.0, 8.5)
for y in (34.0, 40.0, 46.0):
    window(30.65, y, ZF + 1.0, 1.4, 6.5, (1, 0))
box(stone, -24.0, 30.0, 4.4, 31.6, ZF - 1.0, ZF + 5.0)                       # the cloister's walls
box(stone, -24.0, 48.4, 4.4, 50.0, ZF - 1.0, ZF + 5.0)
box(stone, -24.0, 30.0, -22.4, 50.0, ZF - 1.2, ZF + 4.8)
box(lawn, -17.0, 36.6, -2.6, 43.4, ZF - 0.9, ZF + 0.05)
for (x0, y0, x1, y1, side) in ((-22.4, 31.6, 4.0, 36.6, 's'), (-22.4, 43.4, 4.0, 48.4, 'n'), (-22.4, 36.6, -17.0, 43.4, 'w')):
    if side == 's':
        v = [roof.verts.new(P(x, y, z)) for x, y, z in ((x0, y0, ZF + 5.0), (x1, y0, ZF + 5.0), (x1, y1 + 0.4, ZF + 3.2), (x0, y1 + 0.4, ZF + 3.2))]
    elif side == 'n':
        v = [roof.verts.new(P(x, y, z)) for x, y, z in ((x0, y1, ZF + 5.0), (x1, y1, ZF + 5.0), (x1, y0 - 0.4, ZF + 3.2), (x0, y0 - 0.4, ZF + 3.2))]
    else:
        v = [roof.verts.new(P(x, y, z)) for x, y, z in ((x0, y0, ZF + 5.0), (x0, y1, ZF + 5.0), (x1 + 0.4, y1, ZF + 3.2), (x1 + 0.4, y0, ZF + 3.2))]
    roof.faces.new(v)
for k in range(11):                                                             # its colonnettes round the garden
    x = -17.0 + 14.4 * k / 10
    for y in (36.6, 43.4):
        box(stone, x - 0.2, y - 0.2, x + 0.2, y + 0.2, ZF - 0.7, ZF + 3.3)
for k in range(1, 5):
    y = 36.6 + 6.8 * k / 5
    box(stone, -17.2, y - 0.2, -16.8, y + 0.2, ZF - 0.7, ZF + 3.3)
box(base, -48.0, 22.0, -24.0, 44.0, 22.0, ZF + 2.0)                            # the west buildings and the Aquilon
ridge_y(roof, -48.4, -23.6, 21.6, 44.4, ZF + 2.0, ZF + 9.5)
for y in (26.0, 32.0, 38.0):
    window(-48.05, y, ZF - 6.0, 1.2, 3.0, (-1, 0), 'round')
    window(-48.05, y, ZF - 16.0, 0.9, 2.4, (-1, 0), 'round')

# ================================================================== THE RAMPARTS
def rampart_line(t, a0, a1, n):
    pts = [at(t, a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    norms = []
    for k in range(n + 1):
        ax, ay = pts[max(0, k - 1)]
        bx, by = pts[min(n, k + 1)]
        tx, ty = bx - ax, by - ay
        L = math.hypot(tx, ty)
        nx, ny = ty / L, -tx / L
        if nx * pts[k][0] + ny * pts[k][1] < 0:
            nx, ny = -nx, -ny
        norms.append((nx, ny))
    return pts, norms


def offset(pts, norms, d):
    return [(x + nx * d, y + ny * d) for (x, y), (nx, ny) in zip(pts, norms)]


RP, RN = rampart_line(TW, R0, R1, 80)
prism(wall, offset(RP, RN, -2.3) + list(reversed(offset(RP, RN, 2.2))), -1.6, 12.4)
prism(shade, offset(RP, RN, 1.8) + list(reversed(offset(RP, RN, 2.8))), 10.6, 12.2)          # the machicolations' band
prism(stone, offset(RP, RN, 1.4) + list(reversed(offset(RP, RN, 2.5))), 12.1, 13.3)          # the parapet
merlons(stone, offset(RP, RN, 1.95), 13.3, gap=2.6, size=1.4, thick=1.0, high=1.5)
for k in range(1, 80, 3):                                                                     # corbels under the band
    (x, y), (nx, ny) = RP[k], RN[k]
    obox(shade, x + nx * 2.4, y + ny * 2.4, -ny, nx, 0.6, 0.9, 9.6, 10.7)

TOWERS = [(-124.0, 4.8, 18.5), (-96.0, 5.4, 16.5), (-74.0, 5.6, 17.5), (-52.0, 5.0, 15.5), (-28.0, 7.2, 16.0), (-2.0, 5.4, 18.0), (24.0, 5.8, 20.5), (48.0, 7.2, 25.0)]
for k, (deg, r, top) in enumerate(TOWERS):
    x, y = at(TW + 0.012, math.radians(deg))
    cylinder(f'tower{k}', M['msmWall'], r * S, (top + 1.6) * S, P(x, y, -1.6), segs=36)
    cylinder(f'towerMach{k}', M['msmShade'], (r + 0.6) * S, 1.4 * S, P(x, y, top - 2.0), segs=36)
    cylinder(f'towerTop{k}', M['msmStone'], (r + 0.6) * S, 0.5 * S, P(x, y, top - 0.6), segs=36)
    nm = max(6, int(2 * math.pi * r / 2.5))
    for j in range(nm):
        a = 2 * math.pi * (j + 0.5) / nm
        obox(stone, x + (r + 0.15) * math.cos(a), y + (r + 0.15) * math.sin(a), -math.sin(a), math.cos(a), 1.3, 0.8, top - 0.2, top + 1.3)
    for j in range(2):
        a = math.radians(deg) + (j - 0.5) * 0.9
        window(x + r * math.cos(a), y + r * math.sin(a), top * 0.45, 0.4, 1.6, (math.cos(a), math.sin(a)), 'rect')
# Tour Gabriel: the great artillery tower at the south-west corner, its watch turret on top
gx, gy = at(TW + 0.02, R0)
cylinder('gabriel', M['msmWall'], 9.6 * S, 15.6 * S, P(gx, gy, -1.6), segs=48)
cylinder('gabrielMach', M['msmShade'], 10.2 * S, 1.3 * S, P(gx, gy, 12.0), segs=48)
cylinder('gabrielTop', M['msmStone'], 10.2 * S, 0.5 * S, P(gx, gy, 13.4), segs=48)
for j in range(24):
    a = 2 * math.pi * (j + 0.5) / 24
    obox(stone, gx + 9.9 * math.cos(a), gy + 9.9 * math.sin(a), -math.sin(a), math.cos(a), 1.3, 0.8, 13.7, 15.1)
for j in range(4):
    a = math.radians(-150 + 50 * (j - 1.5))
    window(gx + 9.6 * math.cos(a), gy + 9.6 * math.sin(a), 4.0, 1.2, 0.9, (math.cos(a), math.sin(a)), 'rect')
tx, ty = gx + 3.0, gy + 3.5
cylinder('gabrielTurret', M['msmWall'], 2.6 * S, 10.0 * S, P(tx, ty, 13.0), segs=24)
cylinder('gabrielTurretRing', M['msmShade'], 2.9 * S, 0.6 * S, P(tx, ty, 22.6), segs=24)
lathe('gabrielCap', M['msmSlate'], [(3.0 * S, 0.0), (0.0, 4.6 * S)], P(tx, ty, 23.2), segs=24)
q = P(tx, ty, 28.0)
FIN.append(((q.x, q.y, q.z), 0.35 * S, 1.3))
for z in (15.0, 19.0):
    window(tx - 0.3, ty - 2.55, z, 0.5, 1.6, (0, -1), 'rect')
# the King's Gate: the gatehouse over the gate, and the Avancée's forecourt before it
GPHI = math.radians(-112.0)
gp, gn = rampart_line(TW, GPHI - 0.01, GPHI + 0.01, 2)
(gx, gy), (nx, ny) = gp[1], gn[1]
ux, uy = -ny, nx
GATE = (gx, gy, nx, ny, ux, uy)
obox(base, gx, gy, ux, uy, 12.0, 10.0, -1.6, 19.0)
oroof(roof, gx, gy, ux, uy, 12.0, 10.0, 19.0, 7.0, over=0.5)
for f, z in ((0.0, 2.6), (-2.6, 11.0), (2.6, 11.0), (0.0, 15.0)):
    window(gx + nx * 5.05 + ux * f, gy + ny * 5.05 + uy * f, z, 4.0 if z < 5 else 1.2, 6.0 if z < 5 else 2.2, (nx, ny), 'pointed' if z < 5 else 'rect')
FC = [(gx + nx * d + ux * w, gy + ny * d + uy * w) for d, w in ((4.0, -9.0), (18.0, -9.0), (18.0, 9.0), (4.0, 9.0))]
prism(pave, FC, -1.6, 2.6)
for (ax, ay), (bx, by) in ((FC[0], FC[1]), (FC[1], FC[2]), (FC[2], FC[3])):
    L = math.hypot(bx - ax, by - ay)
    vx, vy = (bx - ax) / L, (by - ay) / L
    if abs(vx * ux + vy * uy) > 0.9:                                            # the front, its gate left open
        for s0, s1 in ((0.0, 0.38), (0.62, 1.0)):
            cx, cy = ax + (bx - ax) * (s0 + s1) / 2, ay + (by - ay) * (s0 + s1) / 2
            obox(wall, cx, cy, vx, vy, L * (s1 - s0), 1.6, -1.6, 8.0)
            merlons(stone, [(ax + (bx - ax) * s0, ay + (by - ay) * s0), (ax + (bx - ax) * s1, ay + (by - ay) * s1)], 8.0, gap=2.4, size=1.2, thick=1.0, high=1.3)
        obox(wall, ax + (bx - ax) * 0.5, ay + (by - ay) * 0.5, vx, vy, L * 0.3, 1.6, 6.2, 8.6)
    else:
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        obox(wall, cx, cy, vx, vy, L + 1.0, 1.6, -1.6, 8.0)
        merlons(stone, [(ax, ay), (bx, by)], 8.0, gap=2.4, size=1.2, thick=1.0, high=1.3)
BRIDGE0 = ((FC[1][0] + FC[2][0]) / 2, (FC[1][1] + FC[2][1]) / 2)

# ================================================================== THE ABBEY'S GARDENS AND THE FANILS ON THE SOUTH-WEST
def contour_wall(bm, t, a0, a1, n, h):
    """A retaining wall along the slope's contour, its top `h` above the ground all along."""
    pts = [at(t, a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    inner, outer = [], []
    for (x, y) in pts:
        nx_, ny_ = x / A ** 2, y / B ** 2
        L = math.hypot(nx_, ny_)
        nx_, ny_ = nx_ / L, ny_ / L
        g = rock(x, y)
        inner.append([bm.verts.new(P(x - nx_ * 0.6, y - ny_ * 0.6, z)) for z in (g - 1.5, g + h)])
        outer.append([bm.verts.new(P(x + nx_ * 0.6, y + ny_ * 0.6, z)) for z in (g - 1.5, g + h)])
    for k in range(n):
        bm.faces.new((inner[k][1], inner[k + 1][1], outer[k + 1][1], outer[k][1]))
        bm.faces.new((outer[k][0], outer[k + 1][0], outer[k + 1][1], outer[k][1]))
        bm.faces.new((inner[k][0], inner[k][1], inner[k + 1][1], inner[k + 1][0]))
        bm.faces.new((inner[k][0], inner[k + 1][0], outer[k + 1][0], outer[k][0]))
    bm.faces.new((inner[0][0], outer[0][0], outer[0][1], inner[0][1]))
    bm.faces.new((inner[n][0], inner[n][1], outer[n][1], outer[n][0]))


for t, a0, a1, h in ((0.79, -147.0, -103.0, 2.2), (0.70, -146.0, -103.0, 2.6), (0.61, -140.0, -103.0, 3.0), (0.53, -128.0, -104.0, 3.4)):
    contour_wall(wall, t, math.radians(a0), math.radians(a1), 40, h)
fx, fy = at(0.855, math.radians(-133.0))
fnx, fny = fx / A ** 2, fy / B ** 2
L = math.hypot(fnx, fny)
fnx, fny = fnx / L, fny / L
fux, fuy = -fny, fnx
fg = [rock(fx + fux * su * 13.0 + fnx * sn * 4.5, fy + fuy * su * 13.0 + fny * sn * 4.5) for su in (-1, 1) for sn in (-1, 1)]
obox(base, fx, fy, fux, fuy, 26.0, 9.0, min(fg) - 1.5, max(fg) + 7.5)                      # the Fanils
oroof(roof, fx, fy, fux, fuy, 26.0, 9.0, max(fg) + 7.5, 5.5, over=0.4)
for f in (-9.0, -4.5, 0.0, 4.5, 9.0):
    window(fx + fnx * 4.55 + fux * f, fy + fny * 4.55 + fuy * f, max(fg) + 1.5, 1.2, 2.4, (fnx, fny), 'round')
    window(fx + fnx * 4.55 + fux * f, fy + fny * 4.55 + fuy * f, max(fg) - 3.5, 1.0, 2.0, (fnx, fny), 'rect')

# ================================================================== THE VILLAGE
houses = [bmesh.new() for _ in HOUSE]
hroof = bmesh.new()


def frame(x, y):
    gx_, gy_ = x / A ** 2, y / B ** 2
    L = math.hypot(gx_, gy_)
    return gx_ / L, gy_ / L


SP_PHI, SP_T = math.radians(-40.0), 0.67                                         # the parish church of Saint-Pierre
spx, spy = at(SP_T, SP_PHI)
placed = [(spx, spy, 12.0), (GATE[0], GATE[1], 12.0)]
ABBEY = (-64.0, -40.0, 52.0, 56.0)
NWIN = len(WIN)
for row, t in enumerate((0.875, 0.815, 0.755, 0.695, 0.64, 0.59, 0.545, 0.505, 0.47)):
    phi = math.radians(-118.0)
    while phi < math.radians(36.0):
        tj, pj = t + rng.uniform(-0.012, 0.012), phi + rng.uniform(-0.01, 0.01)
        x, y = at(tj, pj)
        arc = tj * math.hypot(A * math.sin(pj), B * math.cos(pj))
        w = rng.uniform(6.5, 10.0)
        phi += (w + rng.uniform(0.8, 2.2)) / arc
        if pj < math.radians(-101.0) and t < 0.72:
            continue
        if ABBEY[0] < x < ABBEY[2] and ABBEY[1] < y < ABBEY[3]:
            continue
        if any(math.hypot(x - px, y - py) < pr + 3.0 for px, py, pr in placed):
            continue
        if rock(x, y) > 56.0:
            continue
        placed.append((x, y, 3.3))
        nx, ny = frame(x, y)
        ux, uy = -ny, nx
        d = rng.uniform(7.0, 9.0)
        grounds = [rock(x + ux * su * w / 2 + nx * sn * d / 2, y + uy * su * w / 2 + ny * sn * d / 2) for su in (-1, 1) for sn in (-1, 1)]
        g0, g1 = min(grounds), max(grounds)
        front = rock(x + nx * d / 2, y + ny * d / 2)
        eave = g1 + rng.uniform(4.2, 7.0)
        mi = rng.randrange(len(HOUSE))
        obox(houses[mi], x, y, ux, uy, w, d, g0 - 1.5, eave + 0.15)
        if rng.random() < 0.72:
            rise = d * 0.62
            oroof(hroof, x, y, ux, uy, w, d, eave, rise, over=0.45)
            cx, cy = x + ux * (w / 2 - 0.9), y + uy * (w / 2 - 0.9)
            obox(houses[mi], cx, cy, ux, uy, 0.9, 1.6, eave, eave + rise + 1.3)
            if w > 7.5:                                                          # a dormer on the front slope
                du = rng.choice((-1, 1)) * w * 0.18
                dx_, dy_ = x + ux * du + nx * d * 0.22, y + uy * du + ny * d * 0.22
                obox(houses[mi], dx_, dy_, ux, uy, 1.7, 2.2, eave - 0.3, eave + rise * 0.5)
                oroof(hroof, dx_, dy_, -nx, -ny, 2.2, 1.7, eave + rise * 0.5, 1.1, over=0.2)
                window(dx_ + nx * 1.12, dy_ + ny * 1.12, eave + 0.3, 0.9, 1.2, (nx, ny), 'rect')
        else:
            oroof(hroof, x, y, -nx, -ny, d, w, eave, w * 0.5, over=0.45)
        fx, fy = x + nx * (d / 2 + 0.02), y + ny * (d / 2 + 0.02)
        timber = rng.random() < 0.2
        z = front + 0.0
        floor = 0
        while z + 2.6 < eave:
            for f in (-w / 4, w / 4):
                if floor == 0 and f < 0:
                    DOORS.append((fx + ux * f, fy + uy * f, z, 1.2, 2.2))
                else:
                    window(fx + ux * f, fy + uy * f, z + 0.9, 1.1, 1.6, (nx, ny), 'rect')
            if timber and floor > 0:
                for f in (-w / 2 + 0.35, 0.0, w / 2 - 0.35):
                    window(fx + ux * f, fy + uy * f, z, 0.3, 3.0, (nx, ny), 'rect', into=TIMB)
                window(fx, fy, z + 2.75, w - 0.2, 0.3, (nx, ny), 'rect', into=TIMB)
            for su in (-1, 1):
                sx_, sy_ = x + ux * su * (w / 2 + 0.02), y + uy * su * (w / 2 + 0.02)
                if z > g1 - 1.0:
                    window(sx_, sy_, z + 0.9, 1.0, 1.5, (ux * su, uy * su), 'rect')
            z += 3.0
            floor += 1
for i, bm in enumerate(houses):
    finish(f'houses{i}', bm, HOUSE[i], smooth_sides=False)
finish('houseRoofs', hroof, M['msmSlate'], smooth_sides=False)
windows('houseWindows', M['msmDark'], WIN[NWIN:], depth=0.45 * S)
del WIN[NWIN:]
windows('timbers', M['msmTimber'], TIMB, depth=0.32 * S)
windows('doors', M['msmDoor'], [(P(x, y, z).x, P(x, y, z).y, P(x, y, z).z, w * S, h * S, frame(x, y), 'rect') for x, y, z, w, h in DOORS], depth=0.4 * S)

# the parish church of Saint-Pierre
nx, ny = frame(spx, spy)
ux, uy = -ny, nx
grounds = [rock(spx + ux * su * 7.5 + nx * sn * 3.5, spy + uy * su * 7.5 + ny * sn * 3.5) for su in (-1, 1) for sn in (-1, 1)]
g0, g1 = min(grounds), max(grounds)
obox(base, spx, spy, ux, uy, 15.0, 7.0, g0 - 1.5, g1 + 8.0)
oroof(roof, spx, spy, ux, uy, 15.0, 7.0, g1 + 8.0, 4.0, over=0.4)
tcx, tcy = spx - ux * 8.6, spy - uy * 8.6
obox(base, tcx, tcy, ux, uy, 5.0, 5.0, g0 - 1.5, g1 + 16.0)
pyramid('stPierreSpire', M['msmSlate'], tcx * S, tcy * S, Z0 + (g1 + 16.0) * S, 5.6 * S, 7.5 * S, rot=math.atan2(uy, ux))
for f in (-4.5, 0.0, 4.5):
    window(spx + nx * 3.55 + ux * f, spy + ny * 3.55 + uy * f, g1 + 1.5, 1.2, 4.5, (nx, ny))
for f in (-1.2, 1.2):
    window(tcx + nx * 2.55 + ux * f, tcy + ny * 2.55 + uy * f, g1 + 11.0, 0.8, 2.8, (nx, ny))

# ------------------------------------------------------------------ finishing the stone
finish('stone', stone, M['msmStone'], smooth_sides=False)
finish('stoneShade', shade, M['msmShade'], smooth_sides=False)
finish('abbeyBase', base, M['msmBase'], smooth_sides=False)
finish('ramparts', wall, M['msmWall'], smooth_sides=False)
finish('roofs', roof, M['msmLead'], smooth_sides=False)
finish('spire', lead, M['msmLead'], smooth_sides=False)
finish('paving', pave, M['msmPave'], smooth_sides=False)
finish('cloisterGarden', lawn, M['msmLawn'], smooth_sides=False)
windows('windows', M['msmDark'], WIN, depth=0.5 * S)
blob_cloud('crockets', M['msmStone'], CROCK, subdivisions=1)
blob_cloud('spireCrockets', M['msmLead'], LCROCK, subdivisions=1)
blob_cloud('finials', M['msmStone'], FIN, subdivisions=2)

# ================================================================== THE FOOTBRIDGE ACROSS THE BAY
deck, rails = bmesh.new(), bmesh.new()
bx0, by0 = BRIDGE0
dx0, dy0 = GATE[2], GATE[3]
line = []
for k in range(80):
    s = k * 2.0
    turn = min(1.0, s / 40.0)
    dx, dy = dx0 * (1 - turn) + 0.0 * turn, dy0 * (1 - turn) + (-1.0) * turn
    L = math.hypot(dx, dy)
    if k == 0:
        px, py = bx0 - dx0 * 1.0, by0 - dy0 * 1.0
    else:
        px, py = line[-1][0] + dx / L * 2.0, line[-1][1] + dy / L * 2.0
    if math.hypot(px, py) > RC - 1.2:
        break
    line.append((px, py))
dn = []
for k in range(len(line)):
    ax, ay = line[max(0, k - 1)]
    bx, by = line[min(len(line) - 1, k + 1)]
    tx, ty = bx - ax, by - ay
    L = math.hypot(tx, ty)
    dn.append((ty / L, -tx / L))
prism(deck, offset(line, dn, -3.8) + list(reversed(offset(line, dn, 3.8))), 2.0, 2.75)
for side in (-3.6, 3.6):
    edge_ = offset(line, dn, side)
    prism(rails, offset(line, dn, side - 0.08) + list(reversed(offset(line, dn, side + 0.08))), 3.75, 3.9)
    for k in range(0, len(line), 1):
        x, y = edge_[k]
        box(rails, x - 0.06, y - 0.06, x + 0.06, y + 0.06, 2.6, 3.8)
for k in range(3, len(line), 6):
    (x, y), (nx2, ny2) = line[k], dn[k]
    obox(deck, x, y, nx2, ny2, 4.6, 0.7, -1.6, 2.1)
finish('bridgeDeck', deck, M['msmDeck'], smooth_sides=False)
finish('bridgeRails', rails, M['msmSteel'], smooth_sides=False)
k = min(len(line) - 3, 9)
(x, y) = line[k]
tx, ty = line[k + 2][0] - line[k - 2][0], line[k + 2][1] - line[k - 2][1]
L = math.hypot(tx, ty)
tx, ty = tx / L, ty / L
sh = bmesh.new()
obox(sh, x + ty * 1.3, y - tx * 1.3, tx, ty, 11.0, 2.6, 2.75, 5.9)
finish('shuttle', sh, M['msmShuttle'], smooth_sides=False)
SW = []
for su in (-1, 1):
    q = P(x + ty * (1.3 + su * 1.32), y - tx * (1.3 + su * 1.32), 4.3)
    SW.append((q.x, q.y, q.z, 9.6 * S, 1.1 * S, (ty * su, -tx * su), 'rect'))
for su in (-1, 1):
    q = P(x + ty * 1.3 + tx * su * 5.52, y - tx * 1.3 + ty * su * 5.52, 3.9)
    SW.append((q.x, q.y, q.z, 2.2 * S, 1.6 * S, (tx * su, ty * su), 'rect'))
windows('shuttleWindows', M['msmDark'], SW, depth=0.3 * S)

# ================================================================== TREES, ROCKS, PEOPLE
LEAF = []
tries = 0
while len(LEAF) < 260 and tries < 5000:
    tries += 1
    t, deg = rng.uniform(0.48, 0.95), rng.uniform(96.0, 205.0)
    x, y = at(t, math.radians(deg if deg <= 180 else deg - 360))
    if ABBEY[0] < x < ABBEY[2] and ABBEY[1] < y < ABBEY[3]:
        continue
    g = rock(x, y)
    if g > 44.0 or g < 1.5:
        continue
    for j in range(3):
        q = P(x + rng.uniform(-2.0, 2.0), y + rng.uniform(-2.0, 2.0), g + rng.uniform(3.0, 6.0))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(2.2, 3.2) * S, 0.85))
for k in range(40):                                                                 # in the abbey's gardens on the south-west
    t, deg = rng.uniform(0.5, 0.88), rng.uniform(-148.0, -104.0)
    x, y = at(t, math.radians(deg))
    if any(math.hypot(x - px, y - py) < 6.0 for px, py, _ in placed) or math.hypot(x - fx, y - fy) < 15.0:
        continue
    g = rock(x, y)
    for j in range(3):
        q = P(x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1.5, 1.5), g + rng.uniform(2.5, 4.5))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(1.8, 2.5) * S, 0.85))
blob_cloud('woods', M['leafDark'] if 'leafDark' in M else M['leaf'], LEAF, subdivisions=2)
ROCKS = []
for k in range(70):
    deg = rng.uniform(50.0, 210.0)
    phi = math.radians(deg if deg <= 180 else deg - 360)
    x, y = at(rng.uniform(0.985, 1.025), phi)
    q = P(x, y, rng.uniform(-0.8, 0.2))
    ROCKS.append(((q.x, q.y, q.z), rng.uniform(1.4, 3.2) * S, 0.55))
blob_cloud('boulders', M['msmGranite'], ROCKS, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
SHIRTS = ('red', 'white', 'blue', 'yellow', 'green', 'denim')
for k in range(10):
    x, y = rng.uniform(-56.0, -42.0), rng.uniform(-7.0, 29.0)
    q = P(x, y, ZF - 0.15)
    person(f'terrace{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(SHIRTS), scale=SC, z=q.z)
for k in range(14):
    j = rng.randrange(2, len(line) - 1)
    if abs(j - 9) < 5:
        continue
    (x, y), (nx2, ny2) = line[j], dn[j]
    o = rng.uniform(-2.8, 2.8)
    q = P(x + nx2 * o, y + ny2 * o, 2.75)
    person(f'bridge{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(SHIRTS), scale=SC, z=q.z)
gx, gy, nx, ny, ux, uy = GATE
for k in range(5):
    f, d = rng.uniform(-6.0, 6.0), rng.uniform(7.0, 15.0)
    q = P(gx + nx * d + ux * f, gy + ny * d + uy * f, 2.6)
    person(f'avancee{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(SHIRTS), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('mont-saint-michel')
