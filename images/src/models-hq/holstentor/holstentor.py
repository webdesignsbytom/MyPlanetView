# The Holstentor in Lübeck in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen
# from the field side (the west), the Salzspeicher behind it to the right and the Trave at the back.
# The gate: its two round towers and the middle block between them, all in coursed brick; round each tower the
# bands of dark glazed brick and the terracotta friezes, their tiles standing out with a quatrefoil on each; the
# gun ports low down in their granite rings; the windows cut into the walls, the leaded glass set back behind its
# bars, each in a moulded frame of glazed brick on a stone sill; the blind arcade under the eaves with a window in
# every other niche, and the little arched frieze and the cornice under the roofs. The middle block: the deep
# pointed passage through it in three stepped orders with their imposts and a glazed hood, the gilt inscription
# CONCORDIA DOMI FORIS PAX on its dark band, the pointed windows and the blind arcade above, the gabled dormer with
# its lancets and oculus under its own roof, and the steep middle roof between the towers. The towers' cones and
# the middle roof are slate laid in courses, with dormers cut with their windows, and gilt finials and vanes.
# Behind, the six Salzspeicher side by side: stepped, curved Baroque and pointed Gothic gables in brick with their
# copings, scrolls, pinnacles and finials; every window, door and loading door cut into the wall, white frames and
# glazing bars, green loading doors with their straps, stone sills, and the hoist beams with their ropes and
# hooks at the gables' tops; tiled roofs in courses. The square in front laid with setts, people, lamps and a few
# lime trees; the quay along the Trave with its granite edge, bollards and a boat, the river level with the turf.
# The bronze lions are sculpture and are left out.
# Run: blender -b --factory-startup -P holstentor.py -- holstentor-1024.png 1024 holstentor.blend [samples]
import itertools, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
S = 0.036
PL = Plan(S)
K = Kit(PL)
BEFORE = set(bpy.data.objects)
UID = itertools.count()


def nm(prefix):
    return f'{prefix}{next(UID)}'


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------ the plan, in metres (y runs from the field side to the Trave)
GX, GY = -17.0, -18.0           # the gate's middle
TR = 6.4                        # its towers' radius
ZE = 20.9                       # the walls' top
FY, BY, MX = GY - 5.2, GY + 6.0, 7.4   # the middle block's field and city faces, its half-width
TOWERS = [(GX - 10.8, GY, (60.0, 302.0), 'towerL'), (GX + 10.8, GY, (-122.0, 120.0), 'towerR')]


# ------------------------------------------------------------------ materials
def brick(name, base, alt, mortar, drum=None, bw=0.56, bh=0.21, rough=0.84, coat=0.0, bump=0.5):
    """Coursed brick in running bond, each brick its own shade between base and alt, the joints pressed in. Laid on
    a wall's face by the object's own space, or round a drum (`drum` its radius in metres, the object's origin on
    its axis), so the courses run unbroken round a tower."""
    mat = material(name, base, rough, coat=coat)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    comb = n.new('ShaderNodeCombineXYZ')
    if drum:
        ang = n.new('ShaderNodeMath')
        ang.operation = 'ARCTAN2'
        l.new(sep.outputs['Y'], ang.inputs[0])
        l.new(sep.outputs['X'], ang.inputs[1])
        arc = n.new('ShaderNodeMath')
        arc.operation = 'MULTIPLY'
        arc.inputs[1].default_value = drum * S
        l.new(ang.outputs[0], arc.inputs[0])
        l.new(arc.outputs[0], comb.inputs['X'])
    else:
        nsep = n.new('ShaderNodeSeparateXYZ')
        l.new(coord.outputs['Normal'], nsep.inputs['Vector'])
        ab = n.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        l.new(nsep.outputs['X'], ab.inputs[0])
        gt = n.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = 0.5
        l.new(ab.outputs[0], gt.inputs[0])
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'FLOAT'
        l.new(gt.outputs[0], mx.inputs[0])
        l.new(sep.outputs['X'], mx.inputs[2])
        l.new(sep.outputs['Y'], mx.inputs[3])
        l.new(mx.outputs[0], comb.inputs['X'])
    l.new(sep.outputs['Z'], comb.inputs['Y'])
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.inputs['Color1'].default_value = lin(base)
    br.inputs['Color2'].default_value = lin(alt)
    br.inputs['Mortar'].default_value = lin(mortar)
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.042 * S
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Brick Width'].default_value = bw * S
    br.inputs['Row Height'].default_value = bh * S
    l.new(comb.outputs['Vector'], br.inputs['Vector'])
    l.new(br.outputs['Color'], bsdf.inputs['Base Color'])
    bn = n.new('ShaderNodeBump')
    bn.invert = True
    bn.inputs['Strength'].default_value = bump
    bn.inputs['Distance'].default_value = 0.0012
    l.new(br.outputs['Fac'], bn.inputs['Height'])
    l.new(bn.outputs['Normal'], bsdf.inputs['Normal'])
    return cavity(mat, 0.012, 0.5)


def plain(name, base, vary, rough=0.8, scale=1.5, bump=0.0, ao=True):
    m = material(name, base, rough, vary=vary, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (0.15 * S))
    return cavity(m, 0.01, 0.55) if ao else m


TBRICK = brick('htDrum', '#8e3e2a', '#74321f', '#9a8572', drum=TR)
GBRICK = brick('htBrick', '#8e3e2a', '#74321f', '#9a8572')
GLAZE_T = brick('htGlazeDrum', '#2e2a2b', '#433b3b', '#625850', drum=TR + 0.1, rough=0.34, coat=0.3, bump=0.35)
GLAZE_F = brick('htGlaze', '#2e2a2b', '#433b3b', '#625850', rough=0.34, coat=0.3, bump=0.35)
WB = [brick('htWb0', '#87402e', '#703424', '#9c8a78'), brick('htWb1', '#9a4e36', '#833f2b', '#a3907d'),
      brick('htWb2', '#773a2c', '#632f25', '#948270')]
TERRA = plain('htTerra', '#a86e48', '#9c6440', bump=0.1)
TILE = plain('htTile', '#d29a6b', '#c68d5f', bump=0.12)
TERRAL = material('htTerraL', '#e8c398', 0.75)
STONE = plain('htStone', '#cfc4ad', '#c2b79f', scale=1.0)
COPING = plain('htCoping', '#bdb6a8', '#aea798', scale=1.0)
GRANITE = plain('htGranite', '#9e9991', '#8c877f', scale=0.5, bump=0.1)
GLASS = material('htGlass', '#3c4b59', 0.35, vary='#4a5b6b', vary_scale=1.0 / (1.5 * S))
SHADE = material('htShade', '#2f2a26', 0.95)
LEADED = material('htLeaded', '#bfc0bc', 0.55)
WHITE = material('htWhite', '#f0ece3', 0.6)
SLATE = cavity(material('htSlate', '#4e555f', 0.6, vary='#444a53', vary_scale=1.0 / (3.0 * S), bump=0.12, bump_scale=1.0 / (0.3 * S)), 0.012, 0.6)
LEAD = material('htLead', '#6b7179', 0.5, metallic=0.2)
ROOFW = cavity(material('htTiles', '#a14f37', 0.74, vary='#8e432f', vary_scale=1.0 / (4.0 * S), bump=0.1, bump_scale=1.0 / (0.2 * S)), 0.012, 0.6)
DOOR = material('htDoor', '#5b3a24', 0.7, vary='#4a2e1c', vary_scale=1.0 / (0.4 * S))
DOORG = material('htDoorG', '#3e5f4b', 0.7, vary='#355343', vary_scale=1.0 / (0.5 * S))
WOOD = material('htWood', '#6b4a31', 0.75)
ROPE = material('htRope', '#9a8866', 0.9)
PLASTER = plain('htPlaster', '#ebe5d7', '#ded7c7', scale=1.0)
SETTS = cavity(rubble('htSetts', '#a39c8e', '#625c52', 0.45, 0.4, S, rough=0.86, vary='#bdb5a5', joint=0.075), 0.01, 0.6)
WATER = material('htWater', '#36667f', 0.14, vary='#43758d', vary_scale=1.0 / (8.0 * S), bump=0.12, bump_scale=1.0 / (2.5 * S), coat=0.5)
LAWN = material('htLawn', '#5d8d3a', 0.9, vary='#679743', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S))
LEAVES = [material(f'htLeaf{k}', c, 0.85, vary=v, vary_scale=1.0 / (1.6 * S), bump=0.35, bump_scale=1.0 / (0.35 * S))
          for k, (c, v) in enumerate((('#3d6a2b', '#48762f'), ('#4a7832', '#55843a'), ('#355e27', '#3f6a2d')))]
HULL = material('htHull', '#2b3a4f', 0.5)
ROLES = {'brick': GBRICK, 'glaze': GLAZE_F, 'terra': TERRA, 'tile': TILE, 'terraL': TERRAL, 'stone': STONE, 'coping': COPING,
         'granite': GRANITE, 'glass': GLASS, 'shade': SHADE, 'leaded': LEADED, 'white': WHITE, 'slate': SLATE, 'lead': LEAD,
         'roofW': ROOFW, 'ridgeW': ROOFW, 'door': DOOR, 'doorG': DOORG, 'wood': WOOD, 'rope': ROPE, 'plaster': PLASTER,
         'gold': M['gold'], 'iron': M['iron'], 'wb0': WB[0], 'wb1': WB[1], 'wb2': WB[2], 'hull': HULL,
         'lampGlass': material('htLampGlass', '#f2e6c2', 0.4)}


# ------------------------------------------------------------------ shapes on a wall: u along it, z up, d out from its face
def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def hquad(a, b, z0, z1):
    return quad(min(a, b), z0, max(a, b), z1)


def outline(w, h, shape, z=0.0, n=10):
    """An opening's outline from its foot at z, counter-clockwise: rect, round, seg (segmental), pointed or circle."""
    hw = w / 2
    if shape == 'circle':
        return [(hw * math.cos(2 * math.pi * k / 28), z + hw + hw * math.sin(2 * math.pi * k / 28)) for k in range(28)]
    if shape == 'rect':
        return quad(-hw, z, hw, z + h)
    if shape == 'round':
        sp = z + h - hw
        return [(-hw, z), (hw, z)] + [(hw * math.cos(math.pi * k / n), sp + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    if shape == 'seg':
        rise = 0.18 * w
        rr = (hw * hw + rise * rise) / (2 * rise)
        a0 = math.asin(hw / rr)
        return [(-hw, z), (hw, z)] + [(rr * math.sin(a0 - 2 * a0 * k / n), z + h - rr + rr * math.cos(a0 - 2 * a0 * k / n)) for k in range(n + 1)]
    rr = 0.8 * w                                       # pointed: a two-centred arch
    cx = hw - rr
    sp = z + h - math.sqrt(rr * rr - cx * cx)
    ta = math.acos(-cx / rr)
    right = [(cx + rr * math.cos(ta * k / n), sp + rr * math.sin(ta * k / n)) for k in range(n + 1)]
    return [(-hw, z)] + right + [(-u, v) for u, v in reversed(right[:-1])]


def spring_of(w, h, shape, z):
    return z + h - {'round': w / 2, 'seg': 0.18 * w, 'pointed': 0.742 * w}.get(shape, 0.0)


def from_br(pts):
    return pts[1:] + pts[:1]


def band(wo, ho, wi, hi, shape, z):
    """The U-shaped band between two openings of one shape (a frame, an order of an arch), open at its foot at z."""
    return from_br(outline(wo, ho, shape, z)) + list(reversed(from_br(outline(wi, hi, shape, z))))


def poly_band(pts, out, inn):
    """A band along an open run of (u, z) points: `out` to the outer side (the right of its travel), `inn` inside."""
    n = len(pts)
    nrm = []
    for k in range(n):
        (u0, z0), (u1, z1) = pts[max(k - 1, 0)], pts[min(k + 1, n - 1)]
        L = math.hypot(u1 - u0, z1 - z0)
        nrm.append(((z1 - z0) / L, -(u1 - u0) / L))
    return ([(u + a * out, z + b * out) for (u, z), (a, b) in zip(pts, nrm)]
            + [(u - a * inn, z - b * inn) for (u, z), (a, b) in reversed(list(zip(pts, nrm)))])


def strip(role, x, y, nx, ny, p, q, t, d0, d1):
    (u0, z0), (u1, z1) = p, q
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
    K.relief(role, x, y, nx, ny, d0, d1, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)])


def ring(role, x, y, nx, ny, uc, zc, r0, r1, d0, d1, n=20):
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        K.relief(role, x, y, nx, ny, d0, d1, [(uc + r1 * math.cos(a), zc + r1 * math.sin(a)), (uc + r1 * math.cos(b), zc + r1 * math.sin(b)),
                                              (uc + r0 * math.cos(b), zc + r0 * math.sin(b)), (uc + r0 * math.cos(a), zc + r0 * math.sin(a))])


def prism_into(bm, x, y, nx, ny, pts, d0, d1):
    add_prism(bm, [bm.verts.new(PL.p(*at(x, y, nx, ny, u, d1), z)) for u, z in pts],
              [bm.verts.new(PL.p(*at(x, y, nx, ny, u, d0), z)) for u, z in pts])


# ------------------------------------------------------------------ masonry with its openings carved out of it
GROUPS = {}


def group(key, mat, origin=None):
    """A carved solid: its masonry, the cutters of its openings, its material, its origin (a drum's axis) or None."""
    if key not in GROUPS:
        GROUPS[key] = [bmesh.new(), bmesh.new(), mat, origin]
    return GROUPS[key]


def hole(key, x, y, nx, ny, pts, dep, out=0.8):
    prism_into(GROUPS[key][1], x, y, nx, ny, pts, -dep, out)


def build_groups():
    for key, (bm, cbm, mat, origin) in GROUPS.items():
        ob = finish(key, bm, mat, smooth_sides=False)
        if origin is not None:
            ob.data.transform(Matrix.Translation(-origin))
            ob.location = origin
        if cbm.faces:
            cob = finish(key + 'Cut', cbm, mat, smooth_sides=False)
            mod = ob.modifiers.new('openings', 'BOOLEAN')
            mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'EXACT', cob
            mod.use_self = True
            mod.material_mode = 'INDEX'
            bpy.context.view_layer.update()
            new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            ob.modifiers.clear()
            old = ob.data
            ob.data = new
            bpy.data.meshes.remove(old)
            cme = cob.data
            bpy.data.objects.remove(cob)
            bpy.data.meshes.remove(cme)
        else:
            cbm.free()
        for p in ob.data.polygons:      # a drum's face shaded smooth; its reveals, backs and every flat wall flat
            c = p.center
            p.use_smooth = bool(origin is not None and abs(p.normal.z) < 0.2 and abs(math.hypot(c.x, c.y) - TR * S) < 0.03 * S)


def rev(name, mat, prof, cx, cy, segs=96, smooth=False, ring_=False):
    """A solid of revolution of (r, z) metres about the axis at plan (cx, cy), its object's origin on the axis."""
    bm = bmesh.new()
    rows = [[bm.verts.new((r * S * math.cos(2 * math.pi * k / segs), r * S * math.sin(2 * math.pi * k / segs), z * S)) for k in range(segs)]
            for r, z in prof]
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if ring_ else [])
    flags = list(smooth) if isinstance(smooth, (list, tuple)) else [smooth] * len(pairs)
    for (a, b), fl in zip(pairs, flags):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k])).smooth = bool(fl)
    if not ring_:
        if prof[0][0] > 1e-4:
            bm.faces.new(list(reversed(rows[0])))
        if prof[-1][0] > 1e-4:
            bm.faces.new(rows[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = link(bpy.data.objects.new(name, me))
    ob.location = PL.p(cx, cy, 0.0)
    return ob


# ------------------------------------------------------------------ what stands in an opening
def bars(x, y, nx, ny, z, w, h, shape, back, role):
    d0, d1 = back - 0.02, back + 0.08
    if w >= 0.72:
        K.relief(role, x, y, nx, ny, d0, d1, quad(-0.045, z - 0.03, 0.045, z + h + 0.05))
    sp = spring_of(w, h, shape, z)
    n = max(1, int((sp - z) / 0.7))
    for k in range(1, n + 1):
        zz = z + (sp - z) * k / (n + 0.6)
        K.relief(role, x, y, nx, ny, d0, d1, quad(-w / 2 - 0.03, zz - 0.035, w / 2 + 0.03, zz + 0.035))


def fill(kind, x, y, nx, ny, z, w, h, shape, dep, frame='glaze', sill='stone', fw=0.2, arch='stone', plaster=False):
    R = lambda role, d0, d1, pts: K.relief(role, x, y, nx, ny, d0, d1, pts)
    pts = outline(w, h, shape, z)
    back = -dep
    if kind == 'win':                    # leaded glass set back behind its bars, a moulded frame, a stone sill
        R('glass', back - 0.06, back + 0.03, offset_outline(pts, 0.05))
        bars(x, y, nx, ny, z, w, h, shape, back, 'leaded')
        if frame:
            R(frame, -0.08, 0.12, band(w + 2 * fw, h + fw + 0.03, w + 0.04, h + 0.05, shape, z - 0.03))
        if sill:
            R(sill, -0.06, 0.22, quad(-w / 2 - fw - 0.1, z - 0.25, w / 2 + fw + 0.1, z - 0.015))
    elif kind == 'oculus':
        R('glass', back - 0.06, back + 0.03, offset_outline(pts, 0.05))
        R('leaded', back - 0.02, back + 0.08, quad(-0.045, z - 0.03, 0.045, z + w + 0.03))
        R('leaded', back - 0.02, back + 0.08, quad(-w / 2 - 0.03, z + w / 2 - 0.045, w / 2 + 0.03, z + w / 2 + 0.045))
        ring(frame, x, y, nx, ny, 0.0, z + w / 2, w / 2 + 0.02, w / 2 + fw, -0.08, 0.12, n=24)
    elif kind == 'niche':                # a blind arch: its moulded frame, the back brick or plastered
        R(frame, -0.06, 0.09, band(w + 2 * fw, h + fw + 0.03, w + 0.04, h + 0.05, shape, z - 0.03))
        if plaster:
            R('plaster', back - 0.05, back + 0.025, offset_outline(pts, 0.05))
    elif kind == 'port':                 # a gun port: dark at its back, in a granite ring
        R('shade', back - 0.06, back + 0.03, offset_outline(pts, 0.05))
        ring('granite', x, y, nx, ny, 0.0, z + w / 2, w / 2 + 0.03, w / 2 + 0.3, -0.08, 0.13)
    elif kind == 'gwin':                 # a warehouse window: white frame and glazing bars set back, a stone sill
        R('glass', back - 0.06, back + 0.02, offset_outline(pts, 0.05))
        R('white', back - 0.03, back + 0.1, band(w + 0.06, h + 0.07, w - 0.26, h - 0.12, shape, z - 0.04))
        R('white', back - 0.02, back + 0.08, quad(-0.04, z - 0.03, 0.04, z + h + 0.03))
        zz = z + 0.6 * (spring_of(w, h, shape, z) - z)
        R('white', back - 0.02, back + 0.08, quad(-w / 2 - 0.02, zz - 0.04, w / 2 + 0.02, zz + 0.04))
        if sill:
            R(sill, -0.06, 0.17, quad(-w / 2 - 0.14, z - 0.2, w / 2 + 0.14, z - 0.015))
    elif kind == 'hatch':                # a loading door: two green leaves set back with iron straps, a timber frame, a sill
        R('doorG', back - 0.06, back + 0.04, offset_outline(pts, 0.05))
        for s in (-1, 1):
            u0, u1 = sorted((0.04 * s, s * (w / 2 - 0.1)))
            R('doorG', back - 0.02, back + 0.09, quad(u0, z + 0.1, u1, z + h - 0.1))
        for zz in (z + 0.3, z + h - 0.38):
            R('iron', back + 0.05, back + 0.13, quad(-w / 2 + 0.06, zz, w / 2 - 0.06, zz + 0.06))
        R('wood', back - 0.03, back + 0.12, band(w + 0.06, h + 0.05, w - 0.14, h - 0.07, 'rect', z - 0.04))
        R('stone', -0.06, 0.17, quad(-w / 2 - 0.15, z - 0.2, w / 2 + 0.15, z - 0.015))
    elif kind == 'door':                 # an arched doorway: panelled leaves set back, an arch of stone round it, a step
        R('door', back - 0.06, back + 0.04, offset_outline(pts, 0.05))
        for s in (-1, 1):
            u0, u1 = sorted((0.06 * s, s * (w / 2 - 0.12)))
            R('door', back - 0.02, back + 0.1, quad(u0, z + 0.15, u1, z + h * 0.45))
            R('door', back - 0.02, back + 0.1, quad(u0, z + h * 0.52, u1, spring_of(w, h, shape, z) - 0.1))
        R(arch, -0.08, 0.1, band(w + 0.5, h + 0.25, w + 0.04, h + 0.03, shape, z - 0.03))
        R('stone', -0.1, 0.3, quad(-w / 2 - 0.3, z - 0.3, w / 2 + 0.3, z - 0.015))


def opening(key, x, y, nx, ny, u, z, w, h, shape, kind, dep, **o):
    """An opening cut `dep` deep into the wall of `key` at u along it, its foot at z, and what stands in it."""
    px, py = at(x, y, nx, ny, u)
    hole(key, px, py, nx, ny, outline(w, h, shape, z), dep)
    if kind:
        fill(kind, px, py, nx, ny, z, w, h, shape, dep, **o)


# ------------------------------------------------------------------ roofs and their tops
def slate_cone(cx, cy, z0, rb, h, name):
    """A conical roof of slates laid in courses, each course's foot standing proud, its eaves a little bell-cast."""
    n = max(6, round(math.hypot(rb, h) / 0.6))
    rad = lambda t: rb * (1.0 - t) ** 1.12
    prof, flags = [(0.0, z0), (rb, z0)], [False]
    for c in range(n):
        t0, t1 = c / n, (c + 1) / n
        prof += [(rad(t0), z0 + h * t0 + 0.1), (rad(t1), z0 + h * t1)]
        flags += [False, True]
    rev(name, SLATE, prof, cx, cy, segs=96, smooth=flags)
    return rad


def finial(x, y, z, h=3.2, ball=0.38):
    """An iron finial: its spike, a gilt ball, a vane and a gilt star at the top."""
    K.box('iron', x - 0.08, y - 0.08, x + 0.08, y + 0.08, z - 0.6, z + h)
    K.blob('gold', x, y, z + 0.45, ball)
    K.blob('iron', x, y, z + 0.05, ball * 0.8, 0.6)
    K.relief('iron', x, y, 0.0, -1.0, -0.03, 0.03, [(0.06, z + h * 0.62), (1.25, z + h * 0.66), (0.95, z + h * 0.74), (1.25, z + h * 0.82),
                                                   (0.06, z + h * 0.86)])
    K.blob('gold', x, y, z + h + 0.12, 0.2)


def dormer(x, y, nx, ny, zf):
    """A dormer on a slate roof: its slate-hung front with a window cut in, under its own little roof of slates."""
    prism_into(group('dorm', SLATE)[0], x, y, nx, ny, quad(-0.8, zf - 1.0, 0.8, zf + 1.9), -2.6, 0.0)
    opening('dorm', x, y, nx, ny, 0.0, zf + 0.35, 0.62, 1.05, 'seg', 'gwin', 0.25)
    K.relief('slate', x, y, nx, ny, -3.0, 0.3, coursed_profile(-1.02, 1.02, zf + 1.82, 0.0, zf + 2.85, 3, 0.07))
    px, py = at(x, y, nx, ny, 0.0, 0.26)
    K.blob('iron', px, py, zf + 2.95, 0.13)


def pinnacle(x, y, z0, h, role, cap='coping'):
    K.box(role, x - 0.24, y - 0.24, x + 0.24, y + 0.24, z0, z0 + h)
    K.box(cap, x - 0.3, y - 0.3, x + 0.3, y + 0.3, z0 + h - 0.02, z0 + h + 0.16)
    K.blob(cap, x, y, z0 + h + 0.4, 0.26, 1.4)


# ------------------------------------------------------------------ the gate's towers
LETTER_Z = 9.35


def frieze_tiles(cx, cy, a0, a1, rr, z0, z1):
    """Terracotta tiles round a drum, standing out of their band, a quatrefoil on each."""
    step = math.degrees(0.62 / rr)
    a = a0 + step / 2
    while a < a1 - step / 2:
        nx, ny = math.cos(math.radians(a)), math.sin(math.radians(a))
        x, y = cx + rr * nx, cy + rr * ny
        K.relief('tile', x, y, nx, ny, -0.03, 0.07, quad(-0.27, z0 + 0.07, 0.27, z1 - 0.07))
        zc = (z0 + z1) / 2
        for du, dz in ((0.0, 0.13), (0.0, -0.13), (0.13, 0.0), (-0.13, 0.0)):
            qx, qy = at(x, y, nx, ny, du, 0.07)
            K.blob('terraL', qx, qy, zc + dz, 0.085, 0.7)
        a += step


for cx, cy, (a0, a1), key in TOWERS:
    g = group(key, TBRICK, PL.p(cx, cy, 0.0))
    rows = [[g[0].verts.new(PL.p(cx + TR * math.cos(2 * math.pi * k / 192), cy + TR * math.sin(2 * math.pi * k / 192), z)) for k in range(192)]
            for z in (-0.4, ZE - 0.05)]
    add_prism(g[0], rows[1], rows[0])
    left = cx < GX

    def tw(adeg, z, w, h, shape, kind, dep, **o):
        nx, ny = math.cos(math.radians(adeg)), math.sin(math.radians(adeg))
        opening(key, cx + TR * nx, cy + TR * ny, nx, ny, 0.0, z, w, h, shape, kind, dep, **o)

    # the plinth, the bands of glazed brick, the terracotta friezes, the cornice
    ringz = lambda mat, r0, r1, z0, z1: rev(nm('htRing'), mat, [(r0, z0), (r1, z0), (r1, z1), (r0, z1)], cx, cy, segs=192, ring_=True)
    ringz(TBRICK, TR - 0.3, TR + 0.36, -0.4, 0.82)
    rev(nm('htRing'), GLAZE_T, [(TR - 0.3, 0.8), (TR + 0.36, 0.8), (TR + 0.08, 1.16), (TR - 0.3, 1.16)], cx, cy, segs=192, ring_=True)
    for z0, z1 in ((3.4, 3.9), (7.55, 8.05), (14.75, 15.25), (9.35, 9.57), (10.63, 10.85), (15.45, 15.62), (16.38, 16.55), (20.3, 20.52)):
        ringz(GLAZE_T, TR - 0.1, TR + 0.08 if z1 - z0 < 0.3 else TR + 0.07, z0, z1)
    for z0, z1 in ((9.55, 10.65), (15.6, 16.4)):
        ringz(TERRA, TR - 0.1, TR + 0.1, z0, z1)
        frieze_tiles(cx, cy, a0, a1, TR + 0.1, z0, z1)
    rev(nm('htRing'), TBRICK, [(TR - 0.1, 20.5), (TR + 0.22, 20.5), (TR + 0.42, 20.68), (TR + 0.42, 20.92), (TR - 0.1, 20.92)], cx, cy, segs=192,
        ring_=True)

    # its openings: gun ports, the windows of two storeys, the blind arcade, the little arched frieze
    for a in ((165, 200, 235, 270) if left else (-112, -80, -50)):
        tw(a, 1.85, 0.8, 0.8, 'circle', 'port', 1.0)
    for a in ((182, 222, 262) if left else (-96, -60)):
        tw(a, 4.4, 0.8, 2.2, 'round', 'win', 0.6)
    for a in ((150, 180, 210, 240, 270, 296) if left else (-116, -88, -60)):
        tw(a, 11.5, 1.05, 2.5, 'pointed', 'win', 0.65)
    for k, a in enumerate(range(145, 296, 20) if left else range(-115, -44, 20)):
        tw(a, 17.0, 1.4, 2.4, 'pointed', 'niche', 0.35, fw=0.13)
        if k % 2 == 0:
            tw(a, 17.45, 0.5, 1.35, 'round', 'win', 0.75, frame=None, sill=None)
    step = math.degrees(0.8 / TR)
    a = a0 + step / 2
    while a < a1 - step / 2:
        tw(a, 19.72, 0.5, 0.56, 'round', None, 0.14)
        a += step

    # the cone of slates, its dormers and finial
    rad = slate_cone(cx, cy, ZE + 0.07, TR + 0.75, 17.0, nm('htCone'))
    for a in ((158, 212, 266) if left else (-104, -56)):
        zf = ZE + 2.2
        rc = rad((zf - ZE - 0.07) / 17.0) + 0.35
        nx, ny = math.cos(math.radians(a)), math.sin(math.radians(a))
        dormer(cx + rc * nx, cy + rc * ny, nx, ny, zf)
    finial(cx, cy, ZE + 0.07 + 17.0)

# ------------------------------------------------------------------ the middle block
g = group('middle', GBRICK)
PL.box(g[0], GX - MX, FY, GX + MX, BY, -0.4, ZE - 0.05)
ZW = [(-2.9, 20.4), (2.9, 20.4), (2.9, 23.25), (0.0, 27.5), (-2.9, 23.25)]    # the dormer gable's front
prism_into(g[0], GX, FY, 0.0, -1.0, ZW, -0.8, -0.002)
M_ = lambda u, z, w, h, shape, kind, dep, **o: opening('middle', GX, FY, 0.0, -1.0, u, z, w, h, shape, kind, dep, **o)
MR = lambda role, d0, d1, pts: K.relief(role, GX, FY, 0.0, -1.0, d0, d1, pts)

# the passage, its three orders stepping in, their imposts, a glazed order and the hood round them
PW, PH, SW, SH, SD = 4.8, 7.4, 0.42, 0.48, 0.42
hole('middle', GX, FY, 0.0, -1.0, outline(PW, PH + 0.6, 'pointed', -0.6), BY - FY + 1.0, 1.0)
for k in (1, 2, 3):
    hole('middle', GX, FY, 0.0, -1.0, outline(PW + 2 * SW * k, PH + SH * k + 0.6, 'pointed', -0.6), SD * (4 - k), 1.0)
MR('glaze', -SD * 2 - 0.05, -SD * 2 + 0.05, band(PW + 4 * SW - 0.06, PH + 2 * SH - 0.03, PW + 2 * SW + 0.06, PH + SH + 0.03, 'pointed', 0.0))
MR('glaze', -0.1, 0.14, band(PW + 6 * SW + 0.75, PH + 3 * SH + 0.4, PW + 6 * SW + 0.06, PH + 3 * SH + 0.03, 'pointed', 0.0))
zi = spring_of(PW, PH, 'pointed', 0.0)
for k in range(4):
    d = -SD * (3 - k) if k < 3 else 0.0
    hi, ho = PW / 2 + SW * k, PW / 2 + SW * (k + 1) if k < 3 else PW / 2 + SW * 3 + 0.4
    for s in (-1, 1):
        u0, u1 = sorted((s * (hi + 0.03), s * (ho - 0.03)))
        MR('terra', d - 0.06, d + (0.2 if k == 3 else 0.12), quad(u0, zi - 0.3, u1, zi + 0.02))
for s in (-1, 1):                                       # the plinth either side of the passage
    MR('brick', -0.2, 0.3, hquad(s * 4.2, s * 7.3, -0.3, 0.82))
    MR('glaze', -0.2, 0.18, hquad(s * 4.2, s * 7.3, 0.8, 1.16))
    MR('glaze', -0.1, 0.08, hquad(s * 4.05, s * 7.3, 3.4, 3.9))

# the inscription band and its gilt letters
MR('glaze', -0.1, 0.08, quad(-7.3, 9.35, 7.3, 10.85))
FONT = {'C': ['###', '#..', '#..', '#..', '###'], 'O': ['###', '#.#', '#.#', '#.#', '###'], 'N': ['#..#', '##.#', '#.##', '#..#', '#..#'],
        'R': ['##.', '#.#', '##.', '#.#', '#.#'], 'D': ['##.', '#.#', '#.#', '#.#', '##.'], 'I': ['###', '.#.', '.#.', '.#.', '###'],
        'A': ['.#.', '#.#', '###', '#.#', '#.#'], 'M': ['#...#', '##.##', '#.#.#', '#...#', '#...#'], 'F': ['###', '#..', '##.', '#..', '#..'],
        'S': ['###', '#..', '###', '..#', '###'], 'P': ['##.', '#.#', '##.', '#..', '#..'], 'X': ['#.#', '#.#', '.#.', '#.#', '#.#']}
TEXT, PX = 'CONCORDIA DOMI FORIS PAX', 0.145
cols = sum(len(FONT[c][0]) + 1 if c != ' ' else 2 for c in TEXT) - 1
u = -cols * PX / 2
for c in TEXT:
    if c == ' ':
        u += 2 * PX
        continue
    rows_ = FONT[c]
    for r, line in enumerate(rows_):
        zr = 10.1 + 2.5 * PX - (r + 1) * PX
        k = 0
        while k < len(line):
            if line[k] == '#':
                j = k
                while j < len(line) and line[j] == '#':
                    j += 1
                MR('gold', 0.05, 0.13, quad(u + k * PX + 0.012, zr + 0.012, u + j * PX - 0.012, zr + PX - 0.012))
                k = j
            else:
                k += 1
    u += (len(rows_[0]) + 1) * PX

# the bands across the front, the windows, the blind arcade with its windows, the arched frieze, the cornice
MR('glaze', -0.1, 0.07, quad(-7.3, 14.75, 7.3, 15.25))
MR('glaze', -0.1, 0.08, quad(-7.3, 15.45, 7.3, 15.62))
MR('terra', -0.1, 0.1, quad(-7.3, 15.6, 7.3, 16.4))
MR('glaze', -0.1, 0.08, quad(-7.3, 16.38, 7.3, 16.55))
for k in range(22):
    uc = -6.82 + 13.64 * k / 21
    MR('tile', 0.07, 0.17, quad(uc - 0.27, 15.67, uc + 0.27, 16.33))
    for du, dz in ((0.0, 0.13), (0.0, -0.13), (0.13, 0.0), (-0.13, 0.0)):
        K.blob('terraL', GX + uc + du, FY - 0.17, 16.0 + dz, 0.085, 0.7)
for uu in (-5.0, -1.9, 1.9, 5.0):
    M_(uu, 11.5, 1.05, 2.5, 'pointed', 'win', 0.7)
for k, uu in enumerate((-5.4, -2.7, 0.0, 2.7, 5.4)):
    M_(uu, 17.0, 1.45, 2.4, 'pointed', 'niche', 0.35, fw=0.13)
    M_(uu, 17.45, 0.52, 1.35, 'round', 'win', 0.75, frame=None, sill=None)
for k in range(18):
    hole('middle', *at(GX, FY, 0.0, -1.0, -6.8 + 13.6 * k / 17), 0.0, -1.0, outline(0.5, 0.56, 'round', 19.72), 0.14)
MR('glaze', -0.1, 0.12, quad(-7.3, 20.3, 7.3, 20.52))
MR('brick', -0.1, 0.22, quad(-7.3, 20.5, 7.3, 20.68))
MR('brick', -0.1, 0.42, quad(-7.3, 20.66, 7.3, 20.92))

# the dormer gable over the middle: its lancets and oculus, coping, pinnacles and finial, its roof
for s in (-1, 1):
    M_(s * 0.95, 21.15, 0.72, 1.85, 'pointed', 'win', 0.55, fw=0.15)
M_(0.0, 23.75, 0.95, 0.95, 'circle', 'oculus', 0.5, fw=0.2)
for s in (-1, 1):
    strip('coping', GX, FY, 0.0, -1.0, (s * 3.05, 23.15), (0.0, 27.68), 0.34, -0.85, 0.1)
    pinnacle(GX + s * 2.9, FY - 0.05, 23.1, 1.5, 'brick')
pinnacle(GX, FY - 0.05, 27.4, 1.3, 'brick', cap='gold')
K.box('brick', GX - 2.88, FY + 0.6, GX + 2.88, FY + 4.6, 20.4, 22.93)
K.prism_y('slate', FY + 0.35, FY + 5.0, coursed_profile(GX - 3.05, GX + 3.05, 22.9, GX, 27.08, 5, 0.08))
K.prism_y('lead', FY + 0.35, FY + 5.0, [(GX - 0.2, 26.98), (GX + 0.2, 26.98), (GX + 0.12, 27.24), (GX - 0.12, 27.24)])

# the middle roof between the cones, its ridge and dormers
ZR = ZE + 0.07 + ((BY - FY) / 2 + 0.6) * 1.45
YM = (FY + BY) / 2
K.prism_x('slate', GX - 8.6, GX + 8.6, coursed_profile(FY - 0.6, BY + 0.6, ZE + 0.07, YM, ZR, 18, 0.1))
K.prism_x('lead', GX - 8.6, GX + 8.6, [(YM - 0.25, ZR - 0.1), (YM + 0.25, ZR - 0.1), (YM + 0.15, ZR + 0.2), (YM - 0.15, ZR + 0.2)])
for s in (-1, 1):
    dormer(GX + s * 4.4, FY + 1.1, 0.0, -1.0, 23.4)


# ------------------------------------------------------------------ the Salzspeicher
def stepped_gable(w, e, sl, n):
    hw, tw = w / 2, 0.48
    sw = (hw - tw) / n
    tops = [e + sl * (k + 1) * sw + 0.55 for k in range(n)]
    top = e + sl * hw + 0.95
    pts = [(0.0, -0.4), (w, -0.4)]
    for k in range(n):
        pts += [(w - k * sw, tops[k]), (w - (k + 1) * sw, tops[k])]
    pts += [(hw + tw, top), (hw - tw, top)]
    for k in reversed(range(n)):
        pts += [((k + 1) * sw, tops[k]), (k * sw, tops[k])]
    return pts, sw, tops, top


def curved_gable(w, e, H):
    hw = w / 2
    h1, h2 = 0.64 * hw, 0.34 * hw
    L1, L2 = e + 0.36 * H, e + 0.7 * H

    def scurve(u0, z0, u1, z1, n=8):
        return [(u0 + (u1 - u0) * sst(0.0, 1.0, k / n), z0 + (z1 - z0) * k / n) for k in range(1, n + 1)]
    half = [(hw, -0.4), (hw, e + 0.25)] + scurve(hw, e + 0.25, h1, L1) + [(h1, L1 + 0.45)] + scurve(h1, L1 + 0.45, h2, L2) + [(h2, L2 + 0.4)]
    for k in range(1, 9):
        a = math.pi / 2 * k / 8
        half.append((h2 * math.cos(a), L2 + 0.4 + (e + H - L2 - 0.4) * math.sin(a)))
    pts = [(hw + du, z) for du, z in half] + [(hw - du, z) for du, z in reversed(half[:-1])]
    return pts, (h1, L1, h2, L2)


def span(poly, z):
    xs = []
    for k in range(len(poly)):
        (u0, z0), (u1, z1) = poly[k], poly[(k + 1) % len(poly)]
        if (z0 - z) * (z1 - z) < 0:
            xs.append(u0 + (u1 - u0) * (z - z0) / (z1 - z0))
    return (min(xs), max(xs)) if len(xs) >= 2 else None


def fits(poly, u, w, z0, z1, m=0.3):
    for zz in (z0 + 0.013, z1 + 0.25):
        sp = span(poly, zz)
        if not sp or sp[0] + m > u - w / 2 or u + w / 2 > sp[1] - m:
            return False
    return True


WH = [(1.0, 6.2, -15.5, 8.6, 11.2, 'stepped', 0), (7.2, 5.8, -15.85, 8.4, 10.3, 'curved', 1), (13.0, 6.4, -15.4, 8.2, 11.8, 'stepped', 2),
      (19.4, 6.6, -15.75, 8.0, 10.0, 'gothic', 0), (26.0, 5.6, -15.5, 7.6, 10.75, 'curved', 2), (31.6, 6.0, -15.8, 7.0, 10.55, 'stepped', 1)]
SL = 1.55
for k, (x0, w, yf, depth, e, style, bi) in enumerate(WH):
    key, role = f'wh{bi}', f'wb{bi}'
    g = group(key, WB[bi])
    hw, xc, yb = w / 2, x0 + w / 2, yf + depth
    apex = e + (hw - 0.03) * SL
    if style == 'stepped':
        poly, sw, tops, top = stepped_gable(w, e, SL, 5 if w > 6.1 else 4)
    elif style == 'curved':
        poly, (h1, L1, h2, L2) = curved_gable(w, e, 2.15 * hw)
    else:
        poly = [(0.0, -0.4), (w, -0.4), (w, e + 0.45), (hw, apex + 0.45), (0.0, e + 0.45)]
    prism_into(g[0], x0, yf, 0.0, -1.0, poly, -0.85, 0.0)
    W_ = lambda u, z, ww, hh, shape, kind, dep, **o: opening(key, x0, yf, 0.0, -1.0, u, z, ww, hh, shape, kind, dep, **o)
    WR = lambda rl, d0, d1, pts: K.relief(rl, x0, yf, 0.0, -1.0, d0, d1, pts)

    # the body behind, its back gable, the tiled roof in courses with its ridge
    K.box(role, x0 + 0.03, yf + 0.6, x0 + w - 0.03, yb, -0.4, e - 0.03)
    K.relief(role, xc, yb, 0.0, 1.0, -0.6, 0.0, [(-hw + 0.03, -0.4), (hw - 0.03, -0.4), (hw - 0.03, e), (0.0, apex), (-hw + 0.03, e)])
    K.prism_y('roofW', yf + 0.45, yb + 0.35, coursed_profile(x0 + 0.03, x0 + w - 0.03, e, xc, apex, max(6, round(hw * 1.84 / 0.55)), 0.09))
    K.prism_y('ridgeW', yf + 0.45, yb + 0.35, [(xc - 0.2, apex - 0.06), (xc + 0.2, apex - 0.06), (xc + 0.12, apex + 0.2), (xc - 0.12, apex + 0.2)])
    if k in (1, 4):
        K.chimney(xc - 1.1, yf + depth * 0.6, apex - 1.1 * SL - 0.6, 2.4, 0.8, role=role, cap='coping')

    # the ground floor's doorway and windows, the floors' loading doors and windows, plinth and eaves course
    W_(hw, 0.15, 1.8, 2.85, 'seg', 'door', 0.55, arch='coping')
    for s in (-1, 1):
        W_(hw + s * 1.75, 1.1, 0.8, 1.4, 'seg', 'gwin', 0.42)
        WR('granite', -0.1, 0.1, hquad(hw + s * 1.25, hw + s * (hw - 0.02), -0.3, 0.5))
    z = 3.9
    while z + 1.35 <= e - 0.5:
        W_(hw, z - 0.1, 1.0, 1.7, 'rect', 'hatch', 0.45)
        for s in (-1, 1):
            W_(hw + s * 1.75, z, 0.8, 1.35, 'seg', 'gwin', 0.42)
        z += 2.6
    WR(role, -0.1, 0.13, quad(0.02, e - 0.14, w - 0.02, e + 0.13))

    # the gable: its loading doors one over another, the windows beside them, the hoist beam at the top
    z, top_door = e + 0.6, None
    while fits(poly, hw, 0.95, z, z + 1.55):
        W_(hw, z, 0.95, 1.55, 'rect', 'hatch', 0.45)
        top_door = z + 1.55
        for s in (-1, 1):
            if fits(poly, hw + s * 1.55, 0.68, z + 0.2, z + 1.35):
                W_(hw + s * 1.55, z + 0.2, 0.68, 1.15, 'seg', 'gwin', 0.4)
        z += 2.45
    if top_door is not None:
        zt = top_door + 0.32
        K.box('wood', xc - 0.15, yf - 1.55, xc + 0.15, yf + 0.3, zt, zt + 0.3)
        K.box('iron', xc - 0.12, yf - 1.47, xc + 0.12, yf - 1.2, zt - 0.28, zt + 0.02)
        K.box('rope', xc - 0.035, yf - 1.37, xc + 0.035, yf - 1.3, top_door - 1.5, zt - 0.26)
        K.blob('iron', xc, yf - 1.335, top_door - 1.6, 0.13)
    if style == 'curved' and fits(poly, hw, 0.75, z, z + 0.75, 0.2):
        W_(hw, z, 0.75, 0.75, 'circle', 'oculus', 0.35, frame='coping', fw=0.16)

    # the gable's coping, steps, scrolls, pinnacles and finial
    if style == 'stepped':
        n = len(tops)
        for i in range(n):
            for u0, u1 in ((w - (i + 1) * sw, w - i * sw), (i * sw, (i + 1) * sw)):
                WR('coping', -0.9, 0.09, quad(u0 - 0.06, tops[i] - 0.04, u1 + 0.06, tops[i] + 0.2))
        WR('coping', -0.9, 0.09, quad(hw - 0.54, top - 0.04, hw + 0.54, top + 0.2))
        pinnacle(xc, yf - 0.3, top + 0.16, 0.6, role)
    elif style == 'curved':
        up = poly[1:-1]
        WR('coping', -0.9, 0.1, poly_band(up, 0.12, 0.16))
        for s in (-1, 1):
            for uu, zz, r in ((hw + s * (hw - 0.05), e + 0.42, 0.34), (hw + s * (h1 - 0.05), L1 + 0.6, 0.3)):
                K.blob('coping', x0 + uu, yf - 0.12, zz, r, 0.9)
        K.box('coping', xc - 0.22, yf - 0.32, xc + 0.22, yf + 0.12, poly[len(poly) // 2][1] + 0.08, poly[len(poly) // 2][1] + 0.5)
        K.blob('coping', xc, yf - 0.1, poly[len(poly) // 2][1] + 0.78, 0.3, 1.2)
    else:
        for s in (-1, 1):
            strip('coping', x0, yf, 0.0, -1.0, (hw + s * (hw + 0.1), e + 0.36), (hw, apex + 0.62), 0.34, -0.9, 0.1)
            pinnacle(x0 + hw + s * (hw - 0.26), yf - 0.05, e + 0.4, 1.3, role)
            if fits(poly, hw + s * 1.45, 0.62, e + 0.7, e + 2.6, 0.25):
                W_(hw + s * 1.45, e + 0.7, 0.62, 1.9, 'pointed', 'niche', 0.3, frame=role, fw=0.1, plaster=True)
        pinnacle(xc, yf - 0.05, apex + 0.6, 1.4, role)

# ------------------------------------------------------------------ the square, the street, the quay and the Trave
Q = lambda pts: [(x * S, y * S) for x, y in pts]
for name, pts in (('htSquare', [(-60, -60), (60, -60), (60, -12), (-60, -12)]), ('htStreet', [(-60, -12), (-11.5, -12), (-11.5, 2), (-60, 2)]),
                  ('htYard', [(-11.5, -12), (60, -12), (60, 2), (-11.5, 2)]), ('htQuayside', [(-60, 2), (60, 2), (60, 11.0), (-60, 11.0)])):
    slab(name, SETTS, Q(pts), G - 0.002, G + 0.0012, margin=0.005)
slab('htTrave', WATER, Q([(-60, 11.0), (60, 11.0), (60, 60), (-60, 60)]), G - 0.0008, G + 0.0004, margin=0.005)
slab('htQuayEdge', GRANITE, Q([(-60, 10.7), (60, 10.7), (60, 11.7), (-60, 11.7)]), G - 0.001, G + 0.33 * S, margin=0.075, ground=False)
for k in range(13):
    bx = -36.0 + 6.0 * k
    if math.hypot(bx, 11.2) < PL.reach - 3.0:
        K.box('iron', bx - 0.16, 11.04, bx + 0.16, 11.36, 0.28, 0.95)
        K.blob('iron', bx, 11.2, 0.98, 0.2, 0.7)
# a boat moored at the quay: its hull, deck and cabin, the cabin's windows set in under its roof
BXc, BYc = -29.5, 14.8
K.solid('hull', [(BXc + u, BYc + v) for u, v in ((-4.8, -1.35), (3.4, -1.35), (5.2, 0.0), (3.4, 1.35), (-4.8, 1.35))], -0.4, 0.85)
K.solid('white', [(BXc + u, BYc + v) for u, v in ((-4.7, -1.25), (3.3, -1.25), (5.0, 0.0), (3.3, 1.25), (-4.7, 1.25))], 0.83, 1.0)
K.box('white', BXc - 3.4, BYc - 0.95, BXc + 2.2, BYc + 0.95, 0.98, 1.5)
K.box('glass', BXc - 3.34, BYc - 0.89, BXc + 2.14, BYc + 0.89, 1.48, 2.06)
for k in range(6):
    xx = BXc - 3.36 + 5.52 * k / 5
    K.box('white', xx - 0.07, BYc - 0.93, xx + 0.07, BYc + 0.93, 1.48, 2.06)
K.box('white', BXc - 3.6, BYc - 1.1, BXc + 2.45, BYc + 1.1, 2.04, 2.22)

# lamps, people, and a few lime trees as accents
for x, y in ((GX - 9.0, -30.0), (GX + 9.0, -30.0), (6.0, -20.0), (24.0, -20.0), (GX - 9.0, 4.0)):
    K.lamp(x, y, 4.2, 'iron')
SPOTS = [(GX + rng_x, rng_y) for rng_x, rng_y in ((-1.2, -18.5), (0.9, -20.0), (-0.4, -23.5), (1.8, -25.0), (-2.6, -27.0), (3.4, -21.5),
                                                   (-5.5, -19.5), (-7.2, -24.0), (6.5, -19.0), (8.8, -26.0), (-10.5, -21.0), (12.5, -22.5),
                                                   (0.3, -12.5), (-0.8, -9.0), (1.0, -5.5), (-13.5, -27.5), (4.6, -30.0), (-3.8, -31.0))]
SPOTS += [(5.0, -9.0), (9.5, -11.5), (14.0, -8.5), (18.5, -13.0), (23.0, -9.5), (28.5, -12.5), (31.0, -8.0), (16.0, -18.0), (-26.0, 12.0),
          (-22.5, 11.0), (2.0, 11.5), (11.0, 12.0)]
K.people([(x, y - 8.0, 0.04) for x, y in SPOTS], PL.people_scale(1.5), seed=1478)


CROWNS = [[], [], []]


def lime(x, y, h, r, seed):
    """A lime tree: its trunk, and a lumpy crown of a few smooth blobs grouped round the main one."""
    rr = random.Random(seed)
    cylinder(nm('htTrunk'), M['trunk'], 0.24 * S, 0.62 * h * S, PL.p(x, y, 0.0), segs=8, r2=0.15 * S)
    cz, crowns = 0.68 * h, CROWNS[seed % 3]
    crowns.append((PL.p(x, y, cz), r * S, 0.84))
    crowns.append((PL.p(x, y, cz + 0.4 * r), 0.62 * r * S, 0.8))
    for k in range(4):
        a, o = rr.uniform(0.0, 2 * math.pi), rr.uniform(0.45, 0.65) * r
        crowns.append((PL.p(x + o * math.cos(a), y + o * math.sin(a), cz - rr.uniform(0.1, 0.4) * r), rr.uniform(0.5, 0.66) * r * S, rr.uniform(0.72, 0.86)))


def bed(cx, cy, rx, ry, seed):
    """A lawn bed in the setts, raised in its granite kerb."""
    pts = [(cx + rx * math.cos(2 * math.pi * k / 40), cy + ry * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    slab(nm('htBed'), LAWN, Q(pts), G + 0.0006, G + 0.14 * S, margin=0.06, ground=False)
    for k in range(40):
        a = 2 * math.pi * (k + 0.5) / 40
        px, py = cx + (rx + 0.14) * math.cos(a), cy + (ry + 0.14) * math.sin(a)
        tx, ty = -(rx + 0.14) * math.sin(a), (ry + 0.14) * math.cos(a)
        K.turned_box('granite', px, py, 2 * math.pi / 40 * math.hypot(tx, ty) + 0.04, 0.26, 0.0, 0.24, math.atan2(ty, tx))


bed(-32.6, -0.8, 5.4, 6.2, 1)
for k, (x, y, h, r) in enumerate(((-31.0, -5.2, 8.2, 2.5), (-35.4, -2.6, 7.4, 2.3), (-30.2, -0.6, 8.8, 2.6), (-35.6, 2.2, 7.8, 2.3),
                                  (-31.8, 3.6, 8.4, 2.5), (-27.6, 4.6, 7.6, 2.3))):
    lime(x, y, h, r, 11 + k)
bed(12.3, -31.0, 3.9, 3.4, 2)
for k, (x, y, h, r) in enumerate(((10.4, -31.4, 7.6, 2.2), (13.6, -29.6, 8.2, 2.3), (13.8, -32.8, 7.2, 2.0))):
    lime(x, y, h, r, 21 + k)
for k, blobs in enumerate(CROWNS):
    if blobs:
        blob_cloud(f'htCrowns{k}', LEAVES[k], blobs, subdivisions=2)

K.build(ROLES, 'ht')
build_groups()

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('holstentor')
