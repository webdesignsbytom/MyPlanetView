# Avignon in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit): the
# Palais des Papes, the popes' Gothic fortress-palace in golden limestone: its west front on the
# square, the tall pointed arches rising between its buttresses to the machicolations under the
# battlements, the gate between its two slender turrets and their spires, the great square towers
# with their machicolated tops, the wings round the Cour d'Honneur under their low tiled roofs;
# Notre-Dame des Doms beside it, its porch tower (the gilded Virgin on top, being sculpture, left
# out); the garden of the Rocher des Doms; the town walls along the Rhône with their towers and the
# Châtelet gate, and the Pont Saint-Bénézet's four arches running out into the river and stopping
# halfway, the little chapel of Saint-Nicolas on its second pier; the old town's tiled roofs, and
# visitors.
# Run: blender -b --factory-startup -P avignon.py -- avignon-1024.png 1024 avignon.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1568)
S = 0.0125                      # scene units per metre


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


M['stone'] = ashlar('papalStone', '#dccdaa', '#b4a584', '#d0c09c', 1.2, 0.6)
M['bridge'] = ashlar('bridgeStone', '#d2c3a3', '#ab9c7e', '#c6b797', 1.0, 0.5)
M['flags'] = ashlar('squareFlags', '#d3c8b2', '#ada28c', '#c8bda7', 1.4, 1.4)
M['shade'] = material('archShade', '#a8987a', 0.9, vary='#9c8c6f', vary_scale=30)
M['carved'] = material('papalCarved', '#d4c4a1', 0.85, vary='#c4b491', vary_scale=40, bump=0.6, bump_scale=600)
M['dark'] = material('doorwayDark', '#2e2822', 0.8)
M['tiles'] = material('romanTiles', '#b8653f', 0.85, vary='#a65632', vary_scale=40, bump=0.5, bump_scale=400)
M['rhone'] = material('rhone', '#4f8a93', 0.08, vary='#5c97a0', vary_scale=6, coat=0.6)
for k, (c, v) in enumerate((('#e6d6b8', '#d8c8aa'), ('#e2c39a', '#d4b58c'), ('#ead9c6', '#dccbb8'), ('#d9c4a2', '#cbb694'))):
    M[f'house{k}'] = material(f'provenceHouse{k}', c, 0.9, vary=v, vary_scale=20, bump=0.3, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['flags']           # the town's paving to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = -4.0, -8.0               # the plan's middle
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def W(x, y, z, w, h, normal, shape):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def roof_x(bm, x0, x1, y0, y1, z, rise):
    ym = (y0 + y1) / 2
    lo = [bm.verts.new(P(x0, y, z0)) for y, z0 in ((y0, z), (y1, z), (ym, z + rise))]
    hi = [bm.verts.new(P(x1, y, z0)) for y, z0 in ((y0, z), (y1, z), (ym, z + rise))]
    add_prism(bm, lo, hi)


def roof_y(bm, x0, x1, y0, y1, z, rise):
    xm = (x0 + x1) / 2
    lo = [bm.verts.new(P(x, y0, z0)) for x, z0 in ((x0, z), (x1, z), (xm, z + rise))]
    hi = [bm.verts.new(P(x, y1, z0)) for x, z0 in ((x0, z), (x1, z), (xm, z + rise))]
    add_prism(bm, lo, hi)


def merlons(bm, x0, y0, x1, y1, z, h=1.6, t=0.7, step=2.2, w=1.2):
    """Battlements along a straight top edge (on x or on y)."""
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) // step))
    for i in range(n):
        f = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        if y0 == y1:
            mbox(bm, x - w / 2, x + w / 2, y - t / 2, y + t / 2, z, z + h)
        else:
            mbox(bm, x - t / 2, x + t / 2, y - w / 2, y + w / 2, z, z + h)


def battlements(bm, x0, x1, y0, y1, z, h=1.6):
    i = 0.35
    merlons(bm, x0 + 0.6, y0 + i, x1 - 0.6, y0 + i, z, h)
    merlons(bm, x0 + 0.6, y1 - i, x1 - 0.6, y1 - i, z, h)
    merlons(bm, x0 + i, y0 + 0.6, x0 + i, y1 - 0.6, z, h)
    merlons(bm, x1 - i, y0 + 0.6, x1 - i, y1 - 0.6, z, h)


def wing(x0, x1, y0, y1, h, along_x=True, rise=2.6):
    mbox(stone, x0, x1, y0, y1, 0.0, h)
    (roof_x if along_x else roof_y)(tiles, x0 + 0.8, x1 - 0.8, y0 + 0.8, y1 - 0.8, h, rise)
    battlements(stone, x0, x1, y0, y1, h)


def tower(x0, x1, y0, y1, h, slits=True):
    """A square tower: its machicolated gallery projecting at the top, the battlements over it."""
    mbox(stone, x0, x1, y0, y1, 0.0, h - 3.2)
    mbox(stone, x0 - 0.8, x1 + 0.8, y0 - 0.8, y1 + 0.8, h - 3.2, h)
    for x in [x0 + 0.6 + 1.6 * i for i in range(int((x1 - x0 - 0.4) // 1.6))]:
        mbox(carved, x - 0.3, x + 0.3, y0 - 0.75, y0, h - 4.2, h - 3.2)
    for y in [y0 + 0.6 + 1.6 * i for i in range(int((y1 - y0 - 0.4) // 1.6))]:
        mbox(carved, x0 - 0.75, x0, y - 0.3, y + 0.3, h - 4.2, h - 3.2)
    battlements(stone, x0 - 0.8, x1 + 0.8, y0 - 0.8, y1 + 0.8, h)
    if slits:
        for z in [h * f for f in (0.3, 0.52, 0.74)]:
            WINS.append(W((x0 + x1) / 2, y0, z, 0.8, 2.2, (0, -1), 'pointed'))
            WINS.append(W(x0, (y0 + y1) / 2, z, 0.8, 2.2, (-1, 0), 'pointed'))


def clip_x(poly, xmin):
    """The part of a polygon east of x = xmin (inside the walls)."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ina, inb = a[0] >= xmin, b[0] >= xmin
        if ina:
            out.append(a)
        if ina != inb:
            t = (xmin - a[0]) / (b[0] - a[0])
            out.append((xmin, a[1] + t * (b[1] - a[1])))
    return out


stone, carved, tiles, shade = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WINS, ARCH = [], []
LW = -62.0                       # the town wall's face on the river
YW = math.sqrt((RC - 5.0) ** 2 - (LW + XO) ** 2) - 2.0

# ------------------------------------------------------------------ the Rhône, the walls and their towers, the Châtelet
slab('rhone', M['rhone'], [Q(-200.0, -200.0), Q(LW - 0.2, -200.0), Q(LW - 0.2, 200.0), Q(-200.0, 200.0)], Z0, Z0 + 0.2 * S, margin=0.01)
mbox(stone, LW, LW + 3.0, -YW - YO, YW - YO, 0.0, 10.0)
merlons(stone, LW + 0.35, -YW - YO + 0.6, LW + 0.35, YW - YO - 0.6, 10.0)
YB = -14.0                                                            # the bridge's line
for y in [-84.0 + 30.0 * k for k in range(7)]:
    if abs(y + YO) < YW - 6.0 and abs(y - YB) > 12.0:
        tower(LW - 4.0, LW + 4.0, y - 4.0, y + 4.0, 15.0, slits=False)
tower(LW - 5.0, LW + 7.0, YB - 7.5, YB - 1.5, 18.0, slits=False)         # the Châtelet's two towers
tower(LW - 5.0, LW + 7.0, YB + 1.5, YB + 7.5, 18.0, slits=False)
mbox(stone, LW - 4.5, LW + 6.5, YB - 1.6, YB + 1.6, 0.0, 13.0)
merlons(stone, LW - 4.2, YB - 1.4, LW - 4.2, YB + 1.4, 13.0)
WINS.append(W(LW - 4.5, YB, 0.0, 2.8, 5.2, (-1, 0), 'pointed'))

# ------------------------------------------------------------------ the Pont Saint-Bénézet: four arches out into the river, then broken off
brg, brg_c = bmesh.new(), bmesh.new()
DZ, SPR, SPAN, PIER = 8.0, 2.4, 7.6, 2.4
ends = [LW - 4.5 - k * (SPAN + PIER) for k in range(5)]                 # each pier's near face, out from the gate
for k in range(4):
    a, b = ends[k] - (PIER if k > 0 else 0.0), ends[k + 1]
    prof = [(a, -0.4), (a, DZ), (b, DZ), (b, -0.4)]
    arc = [(a + (b - a) * (1 - math.cos(math.pi * i / 16)) / 2, SPR + (DZ - 1.3 - SPR) * math.sin(math.pi * i / 16)) for i in range(17)]
    sec = [(a, DZ)] + [(x, z) for x, z in arc] + [(b, DZ)]
    add_prism(brg, [brg.verts.new(P(x, YB - 2.4, z)) for x, z in sec], [brg.verts.new(P(x, YB + 2.4, z)) for x, z in sec])
for k in range(1, 5):                                                 # the piers and their cutwaters
    x1 = ends[k]
    x0 = x1 - PIER
    mbox(brg, x0, x1, YB - 3.6, YB + 3.6, -0.4, SPR + 0.6)
    mbox(brg, x0 + 0.1, x1 - 0.1, YB - 2.4, YB + 2.4, SPR, DZ)
    for s in (-1, 1):
        lo = [brg.verts.new(P(x, YB + s * y, -0.4)) for x, y in ((x0, 3.6), (x1, 3.6), ((x0 + x1) / 2, 6.0))]
        hi = [brg.verts.new(P(x, YB + s * y, SPR + 0.6)) for x, y in ((x0, 3.6), (x1, 3.6), ((x0 + x1) / 2, 6.0))]
        add_prism(brg, lo, hi)
xs = ends[4] - PIER                                                   # the broken stub of the fifth arch
sec = [(xs, DZ), (xs, SPR), (xs - 1.2, SPR + 2.2), (xs - 2.0, DZ - 0.6), (xs - 2.0, DZ)]
add_prism(brg, [brg.verts.new(P(x, YB - 2.4, z)) for x, z in sec], [brg.verts.new(P(x, YB + 2.4, z)) for x, z in sec])
for s in (-1, 1):                                                     # the parapets
    mbox(brg_c, ends[4] - PIER - 1.8, LW - 4.5, YB + s * 2.4 - 0.25, YB + s * 2.4 + 0.25, DZ, DZ + 0.9)
finish('bridge', brg, M['bridge'], smooth_sides=False)
CHX = ends[2] - PIER / 2                                              # the chapel of Saint-Nicolas on the second pier
cb = bmesh.new()
mbox(cb, CHX - 3.2, CHX + 3.2, YB - 6.2, YB - 2.4, SPR + 0.6, DZ + 5.0)
mbox(cb, CHX - 2.6, CHX + 2.6, YB - 2.4, YB - 1.2, DZ, DZ + 5.0)
mbox(cb, CHX - 0.9, CHX + 0.9, YB - 4.6, YB - 3.8, DZ + 6.9, DZ + 8.6)    # its little bell gable
finish('chapel', cb, M['bridge'], smooth_sides=False)
roof_x(tiles, CHX - 3.5, CHX + 3.5, YB - 6.5, YB - 1.0, DZ + 5.0, 2.0)
WINS.append(W(CHX, YB - 6.2, DZ - 1.0, 1.0, 2.2, (0, -1), 'round'))
WINS.append(W(CHX - 3.2, YB - 4.3, DZ + 1.0, 0.8, 2.0, (-1, 0), 'round'))

# ------------------------------------------------------------------ the palace
PX0, PX1, PY0, PY1 = -25.0, 58.0, -8.0, 62.0
FH = 27.0                                                             # the west front's height
mbox(stone, PX0, PX1, PY0, PY0 + 13.0, 0.0, FH)
roof_x(tiles, PX0 + 0.8, PX1 - 0.8, PY0 + 0.8, PY0 + 12.2, FH, 2.4)
merlons(stone, PX0 + 0.6, PY0 - 1.6 + 0.35, PX1 - 0.6, PY0 - 1.6 + 0.35, FH)
merlons(stone, PX0 + 0.6, PY0 + 13.0 - 0.35, PX1 - 0.6, PY0 + 13.0 - 0.35, FH)
mbox(stone, PX0, PX1, PY0 - 1.6, PY0, 21.4, FH)                        # the machicolations' band, carried on the arches
BUT = [PX0 + 1.0 + 8.3 * i for i in range(11)]
for x in BUT:                                                          # the buttresses, the tall arches between them
    mbox(stone, x - 1.0, x + 1.0, PY0 - 1.6, PY0, 0.0, 21.4)
for a, b in zip(BUT, BUT[1:]):
    if abs((a + b) / 2 - 20.0) > 5.0:
        ARCH.append(W((a + b) / 2, PY0, 1.0, b - a - 2.6, 20.0, (0, -1), 'pointed'))
GX = 20.0                                                              # the gate between its turrets
WINS.append(W(GX, PY0 - 1.6, 0.0, 3.6, 6.4, (0, -1), 'pointed'))
mbox(stone, GX - 3.0, GX + 3.0, PY0 - 1.6, PY0, 0.0, 21.4)
for s in (-1, 1):
    tx = GX + s * 4.6
    lathe(f'turretCorbel{s}', M['carved'], [(0.0, 0.0), (0.4 * S, 0.0), (1.5 * S, 2.6 * S), (1.9 * S, 3.2 * S), (0.0, 3.2 * S)], P(tx, PY0 - 2.6, 12.0), segs=8)
    cylinder(f'turret{s}', M['stone'], 1.9 * S, (FH + 6.0 - 15.2) * S, P(tx, PY0 - 2.6, 15.2), segs=8)
    lathe(f'turretSpire{s}', M['stone'], [(2.1 * S, 0.0), (2.1 * S, 0.5 * S), (1.2 * S, 3.0 * S), (0.0, 8.5 * S)], P(tx, PY0 - 2.6, FH + 6.0), segs=8)
    for z in (17.0, 22.0, 27.0):
        WINS.append(W(tx, PY0 - 4.4, z, 0.5, 1.6, (0, -1), 'rect'))
for x in (2.0, 38.0, 48.0):
    WINS.append(W(x, PY0 - 1.6, 23.0, 1.0, 2.6, (0, -1), 'pointed'))
tower(PX1 - 2.0, PX1 + 10.0, PY0 - 3.0, PY0 + 9.0, 37.0)                 # the Tour de la Gâche
wing(PX1 - 14.0, PX1, PY0 + 13.0, PY1 - 10.0, 31.0, along_x=False, rise=3.6)   # Clement VI's great chapel
for y in [PY0 + 17.0 + 7.5 * i for i in range(6)]:
    mbox(stone, PX1, PX1 + 1.4, y - 0.8, y + 0.8, 0.0, 27.0)
wing(PX0, PX0 + 13.0, PY0 + 13.0, PY1 - 8.0, 24.0, along_x=False)        # the north wing
wing(PX0 + 13.0, PX1 - 14.0, PY1 - 14.0, PY1, 25.0)                       # the east wing
wing(PX0 + 13.0, PX0 + 27.0, PY0 + 13.0, PY1 - 14.0, 21.0, along_x=False)  # round the old cloister
tower(PX0 - 3.0, PX0 + 13.0, PY1 - 8.0, PY1 + 7.0, 50.0)                  # the Tour de Trouillas
tower(PX0 + 30.0, PX0 + 44.0, PY1 - 4.0, PY1 + 9.0, 46.0)                 # the Tour des Anges
tower(PX0 - 2.0, PX0 + 8.0, PY0 + 30.0, PY0 + 40.0, 36.0)                 # the Tour de la Campane
tower(PX0 + 48.0, PX0 + 58.0, PY1 - 2.0, PY1 + 8.0, 40.0)                 # the Tour Saint-Jean
slab('courDHonneur', M['flags'], [Q(PX0 + 27.0, PY0 + 13.0), Q(PX1 - 14.0, PY0 + 13.0), Q(PX1 - 14.0, PY1 - 14.0), Q(PX0 + 27.0, PY1 - 14.0)], Z0, Z0 + 0.15 * S, margin=0.01)

# ------------------------------------------------------------------ Notre-Dame des Doms
NX0, NX1 = -50.0, -37.0
mbox(stone, NX0, NX1, -2.0, 44.0, 0.0, 16.0)
roof_y(tiles, NX0 - 0.4, NX1 + 0.4, -2.0, 44.0, 16.0, 4.2)
for x0, x1 in ((NX0 - 4.0, NX0), (NX1, NX1 + 4.0)):                   # the side chapels
    mbox(stone, x0, x1, 6.0, 38.0, 0.0, 9.0)
    (roof_y)(tiles, x0 - 0.2, x1 + 0.2, 6.0, 38.0, 9.0, 1.6)
lathe('apse', M['stone'], [(0.0, 0.0), (6.0 * S, 0.0), (6.0 * S, 13.0 * S), (0.0, 13.0 * S)], P((NX0 + NX1) / 2, 44.0, 0.0), segs=24)
lathe('apseRoof', M['tiles'], [(6.4 * S, 0.0), (0.0, 3.0 * S)], P((NX0 + NX1) / 2, 44.0, 13.0), segs=24)
lathe('nDome', M['stone'], [(4.6 * S, 0.0), (4.6 * S, 3.0 * S), (3.5 * S, 5.6 * S), (0.0, 6.6 * S)], P((NX0 + NX1) / 2, 30.0, 17.5), segs=8)
mbox(stone, NX0 + 0.5, NX1 - 0.5, -12.0, -2.0, 0.0, 30.0)                 # the porch tower
mbox(carved, NX0 + 0.2, NX1 - 0.2, -12.3, -1.7, 30.0, 31.0)
mbox(stone, NX0 + 1.5, NX1 - 1.5, -11.0, -3.0, 31.0, 37.0)
mbox(carved, NX0 + 1.2, NX1 - 1.2, -11.3, -2.7, 37.0, 37.8)
lathe('towerCap', M['stone'], [(2.6 * S, 0.0), (2.6 * S, 0.8 * S), (1.6 * S, 2.6 * S), (0.0, 3.4 * S)], P((NX0 + NX1) / 2, -7.0, 37.8), segs=8)
WINS.append(W((NX0 + NX1) / 2, -12.0, 0.0, 3.2, 5.0, (0, -1), 'round'))
for z in (20.0, 25.0):
    WINS.append(W((NX0 + NX1) / 2, -12.0, z, 1.4, 3.0, (0, -1), 'round'))
    WINS.append(W(NX0 + 0.5, -7.0, z, 1.4, 3.0, (-1, 0), 'round'))
for z, w in ((33.0, 1.2),):
    WINS.append(W((NX0 + NX1) / 2, -11.0, z, w, 2.6, (0, -1), 'round'))
    WINS.append(W(NX0 + 1.5, -7.0, z, w, 2.6, (-1, 0), 'round'))

finish('palace', stone, M['stone'], smooth_sides=False)
finish('palaceCarving', carved, M['carved'], smooth_sides=False)
finish('roofs', tiles, M['tiles'], smooth_sides=False)
finish('parapets', brg_c, M['bridge'], smooth_sides=False)
windows('openings', M['dark'], WINS, depth=0.005)
windows('arches', M['shade'], ARCH, depth=0.005)

# ------------------------------------------------------------------ the Rocher des Doms' garden, the square, the old town
slab('rocherGarden', M['lawn'], [Q(x, y) for x, y in ((LW + 3.0, -40.0), (-54.0, -40.0), (-54.0, 90.0), (LW + 3.0, 90.0))], Z0, Z0 + 0.12 * S, margin=0.01)
for k in range(16):
    x, y = rng.uniform(LW + 7.0, -57.0), rng.uniform(-36.0, 86.0)
    if math.hypot(x + XO, y + YO) < RC - 8.0:
        q = P(x, y, 0.0)
        tree(f'garden{k}', q.x, q.y, rng.uniform(8.0, 11.0) * S, 3.6 * S, 'leaf' if k % 2 else 'leafDark', z=Z0)
houses = [bmesh.new() for _ in range(4)]
tiles2, HW = bmesh.new(), []
FREE = ((-999.0, -52.0, -999.0, 999.0), (-54.0, PX1 + 12.0, -52.0, PY1 + 11.0), (-30.0, 20.0, -80.0, -52.0))
for i in range(-14, 16):
    for j in range(-16, 16):
        x0, y0 = i * 8.0, j * 8.0
        x1, y1 = x0 + 8.0 - rng.uniform(0.6, 1.6), y0 + 8.0 - rng.uniform(0.6, 1.6)
        if any(a < x1 and x0 < b and c < y1 and y0 < d for a, b, c, d in FREE):
            continue
        if max(math.hypot(x + XO, y + YO) for x in (x0, x1) for y in (y0, y1)) > RC - 2.5 or rng.random() < 0.22:
            continue
        h = rng.uniform(6.0, 10.5)
        k = rng.randrange(4)
        mbox(houses[k], x0, x1, y0, y1, 0.0, h)
        (roof_x if rng.random() < 0.5 else roof_y)(tiles2, x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, h, 2.0)
        HW.append(W(x0 + (x1 - x0) * 0.5, y0, h - 3.5, 0.9, 1.5, (0, -1), 'rect'))
        HW.append(W(x0, y0 + (y1 - y0) * 0.5, h - 3.5, 0.9, 1.5, (-1, 0), 'rect'))
for k in range(4):
    finish(f'houses{k}', houses[k], M[f'house{k}'], smooth_sides=False)
finish('houseRoofs', tiles2, M['tiles'], smooth_sides=False)
windows('houseWindows', M['dark'], HW, depth=0.004)
for k, (x, y) in enumerate(((-26.0, -46.0), (-14.0, -47.0), (-2.0, -48.0), (10.0, -49.0), (52.0, -42.0), (64.0, 20.0))):
    q = P(x, y, 0.0)
    tree(f'plane{k}', q.x, q.y, 10.0 * S, 4.8 * S, 'leaf', z=Z0)

# ------------------------------------------------------------------ visitors
for k, (x, y, rot, shirt) in enumerate(((0.0, -30.0, 0.3, 'red'), (2.0, -31.5, 2.6, 'white'), (18.0, -20.0, 1.4, 'blue'), (30.0, -36.0, 2.0, 'yellow'),
                                        (-10.0, -24.0, 0.5, 'green'), (40.0, -18.0, 3.1, 'white'), (-30.0, -20.0, 1.6, 'denim'), (10.0, -42.0, 4.5, 'red'),
                                        (LW - 25.0, YB + 1.0, 1.5, 'yellow'), (LW - 28.0, YB - 1.0, 4.7, 'blue'), (25.0, 30.0, 0.3, 'white'), (12.0, 20.0, 2.2, 'red'))):
    zz = DZ if x < LW else (0.15 if 2.0 < x < 44.0 and 5.0 < y < 48.0 else 0.0)
    q = P(x, y, zz)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('avignon')
