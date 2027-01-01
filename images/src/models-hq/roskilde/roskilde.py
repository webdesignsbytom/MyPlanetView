# Roskilde Cathedral in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen from the south-west
# over its square: Denmark's red-brick Gothic cathedral, the burial church of its kings. Every wall is coursed brick built as a
# slab with its openings cut right through it: each window a real recess, its jambs stepping in in brick orders to the glass
# set far back, brick mullions dividing it into lights under their own pointed heads with a ring of tracery over them, a
# sloped brick sill; buttresses stepping in with sloped weatherings; under every eave the little pointed arches of the brick
# frieze hanging on their corbels, a moulded course and a sawtooth course of bricks set corner-out. The west front between
# the towers: the portal cut deep in four brick orders to its door, the great three-light window with its transom, the
# frieze and the gable of graded blind niches under its coping. The two towers: clasping buttresses, string courses, blind
# niches and windows cut in, the belfry openings in their orders with two lancets, louvre boards, an oculus and the dark of
# the bell chamber behind; four stepped gables on each with their niches, copings and the cross roofs behind them, and the
# tall octagonal copper spires laid in courses with standing seams and hip rolls, gilt balls and crosses. The nave's
# clerestory and the aisles, flying buttresses over the aisle roofs; the round east end, the ambulatory and the apse in
# seven bays each, their roofs swept round it. The roofs copper in courses with standing seams and ridge rolls; the ridge
# turret's open lantern of pointed arches and its coursed spire. The chapels: Christian I's and Oluf Mortensen's porch under
# stepped gables with whitewashed niches; Frederick V's in pale stucco, its portico of four Tuscan columns under an
# entablature and pediment, pilasters, round-headed windows cut in with their frames, the drum with its windows, the ribbed
# copper dome in courses and its open lantern; Christian IV's under its stepped gable banded in sandstone (on the north
# side, behind the nave from here). The cobbled square with its flagstone paths, lamps, groups of lime trees and people, and
# old Roskilde houses round it: half-timbered, plastered and brick, every window and door cut in with white frames and
# glazing bars, tiled roofs in courses with ridges, dormers and chimneys. The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P roskilde.py -- roskilde-1024.png 1024 roskilde.blend [samples]
import itertools, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood
from mathutils.geometry import tessellate_polygon

setup(base=False)
S = 0.031
OX, OY = -2.5, -4.0                  # the plan's point at the tile's middle
PL = Plan(S, origin=(OX, OY))
TURN = math.radians(15.0)            # the plan turned on the tile, the west front towards the camera
CT, ST = math.cos(TURN), math.sin(TURN)
UID = itertools.count()

# ------------------------------------------------------------------ the plan, in metres (x east, y north)
XW, XT = -42.0, -33.0                # the towers' west and east faces
TOWERS = ((-13.5, -4.5), (4.5, 13.5))
ZT = 44.0                            # the towers' walls' top
XF = -41.4                           # the west front between the towers
NY, AY = 6.2, 11.8                   # the nave's and the aisles' half widths
ZN, ZA, ZI, ZR = 27.5, 13.5, 18.2, 41.5   # the clerestory's top, the aisles' top, where the aisle roofs meet the clerestory, the ridge
AX = 24.0                            # the apse's middle
NB = 9
BAY = (AX - XT) / NB
CH1 = (-33.2, -22.3, -22.0, -AY)     # Christian I's chapel
PORCH = (-13.3, -17.0, -8.4, -AY)    # Oluf Mortensen's porch
FRED = (5.6, -25.0, 18.6, -AY)       # Frederick V's chapel
CH4 = (-2.0, AY, 12.0, 24.3)         # Christian IV's chapel
FOOT = [(XW, -13.5, XT, 13.5), (XT, -AY, AX, AY), CH1, PORCH, (5.6, -29.6, 18.6, -AY), CH4]


def nm(prefix):
    return f'{prefix}{next(UID)}'


def to_plan(tx, ty):
    return (CT * tx + ST * ty) / S + OX, (-ST * tx + CT * ty) / S + OY


def to_tile(px, py):
    x, y = (px - OX) * S, (py - OY) * S
    return CT * x - ST * y, ST * x + CT * y


# ------------------------------------------------------------------ materials
def brick(name, base, alt, mortar, bw=0.95, bh=0.36, bump=0.8, rough=0.86):
    """Coursed brick in running bond, each brick a shade between base and alt, the joints pressed in, laid on each wall by
    the object's own space: along x on the faces turned to y, along y on those turned to x."""
    mat = material(name, base, rough)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])
    ab = n.new('ShaderNodeMath')
    ab.operation = 'ABSOLUTE'
    l.new(nsep.outputs['X'], ab.inputs[0])
    gt = n.new('ShaderNodeMath')
    gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = 0.6
    l.new(ab.outputs[0], gt.inputs[0])
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'FLOAT'
    l.new(gt.outputs[0], mx.inputs[0])
    l.new(sep.outputs['X'], mx.inputs[2])
    l.new(sep.outputs['Y'], mx.inputs[3])
    comb = n.new('ShaderNodeCombineXYZ')
    l.new(mx.outputs[0], comb.inputs['X'])
    l.new(sep.outputs['Z'], comb.inputs['Y'])
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.inputs['Color1'].default_value = lin(base)
    br.inputs['Color2'].default_value = lin(alt)
    br.inputs['Mortar'].default_value = lin(mortar)
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.06 * S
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


def plain(name, colour, dark, rough=0.8, scale=2.0, bump=0.06, metallic=0.0, ao=0.55):
    return cavity(material(name, colour, rough, vary=dark, vary_scale=1.0 / (scale * S), metallic=metallic, bump=bump,
                           bump_scale=1.0 / (0.15 * S)), 0.012, ao)


COPPER = plain('rkCopper', '#5fa184', '#53937a', 0.5, 4.0, 0.05, 0.2, 0.6)
ROLES = {
    'brick': brick('rkBrick', '#98402a', '#803423', '#a8927c'),
    'brickD': brick('rkBrickD', '#7a311e', '#6a2c1b', '#927e69', bump=0.6),
    'mould': plain('rkMould', '#8a4636', '#7b3e30', 0.85, 1.5, 0.1),
    'granite': plain('rkGranite', '#a39d93', '#918b81', 0.8, 0.6, 0.15),
    'white': plain('rkWhite', '#eee9de', '#e3ddd0', 0.85, 2.0, 0.04, ao=0.6),
    'copper': COPPER,
    'seam': plain('rkSeam', '#6cb092', '#61a387', 0.45, 4.0, 0.0, 0.25, 0.6),
    'glass': material('rkGlass', '#34414e', 0.25, vary='#425261', vary_scale=1.0 / (1.5 * S)),
    'shade': material('rkShade', '#2d2824', 0.95),
    'door': material('rkDoor', '#5a3a26', 0.7, vary='#4a2f1e', vary_scale=1.0 / (0.4 * S)),
    'louvre': material('rkLouvre', '#5a4d40', 0.8),
    'gilt': material('rkGilt', '#d4a84a', 0.3, metallic=0.8),
    'stucco': plain('rkStucco', '#ede4cf', '#e2d8c1', 0.8, 2.0, 0.05),
    'trim': plain('rkTrim', '#f6f1e6', '#ebe5d8', 0.7, 1.0, 0.03, ao=0.6),
    'sand': plain('rkSand', '#d9c59c', '#cbb78e', 0.75, 1.0, 0.1),
    'tile': plain('rkTile', '#bb593c', '#a94b32', 0.75, 3.0, 0.12, ao=0.6),
    'ridge': plain('rkRidge', '#a44a31', '#963f29', 0.75, 3.0, 0.1),
    'timber': material('rkTimber', '#3f3129', 0.8, vary='#34291f', vary_scale=1.0 / (0.5 * S)),
    'frame': material('rkFrame', '#f3f0e8', 0.55),
    'iron': M['iron'], 'lampGlass': material('rkLampGlass', '#f6e7b4', 0.4),
}
for _k, _c in enumerate(('#e9c46c', '#dca65a', '#f0e9d9', '#f0dcae', '#c8694a')):
    ROLES[f'p{_k}'] = plain(f'rkHouse{_k}', _c, '#' + ''.join(f'{int(int(_c[i:i + 2], 16) * 0.94):02x}' for i in (1, 3, 5)), 0.85, 2.0, 0.06)
for _k, _c in enumerate(('#3f5f4a', '#3c5677', '#6a4128')):
    ROLES[f'd{_k}'] = material(f'rkHouseDoor{_k}', _c, 0.6)
COBBLE = cavity(rubble('rkCobble', '#9d958a', '#6b655e', 0.55, 0.55, S, rough=0.9, vary='#b3ab9e', joint=0.12), 0.01, 0.6)
FLAGS = ashlar('rkFlags', '#c2baab', '#938b7f', '#b5ad9f', 1.3, 0.9, S)
GRASS = material('rkGrass', '#5f9a3c', 0.85, vary='#548d35', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.1 * S))

# ------------------------------------------------------------------ the ground: cobbles, flagstone paths and the church's apron, grass under the trees
PATHS = [((-43.0, 0.0), (-56.0, 0.0), 2.0), ((-10.8, -17.5), (3.5, -50.0), 1.4), ((12.1, -29.0), (3.5, -50.0), 1.3)]
GROVES = [(OX + r * math.cos(math.radians(g)), OY + r * math.sin(math.radians(g)), rad)
          for g, r, rad in ((-79.0, 41.0, 3.8), (-148.0, 41.5, 3.6), (163.0, 42.0, 3.2), (10.0, 41.5, 3.6))]


def seg_d(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def near(px, py, m):
    return (any(x0 - m < px < x1 + m and y0 - m < py < y1 + m for x0, y0, x1, y1 in FOOT)
            or math.hypot(px - AX, py) < AY + 1.6 + m)


def pick(z, nz, x, y):
    px, py = to_plan(x, y)
    if any(math.hypot(px - gx, py - gy) < gr + 0.5 for gx, gy, gr in GROVES):
        return 2
    if near(px, py, 2.2) or any(seg_d(px, py, a, b) < hw for a, b, hw in PATHS):
        return 1
    return 0


ground_tile(lambda x, y: 0.0, [COBBLE, FLAGS, GRASS], pick, rings=150, segs=720)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ shapes on a wall
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def circle(uc, zc, r, n=20):
    return [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def dedupe(pts):
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-4:
            out.append(p)
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-4:
        out.pop()
    return out


def arch_pts(w, h, shape='pointed', n=5):
    """An opening's outline w wide and h high from its sill, as (u, z): its feet, up the right side, over its head and down
    the left: 'rect', 'round', or 'pointed' (two arcs of radius 0.8 w struck from the springing line)."""
    if shape == 'rect':
        return [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)]
    if shape == 'round':
        r = w / 2
        hs = max(0.0, h - r)
        return dedupe([(-w / 2, 0.0), (w / 2, 0.0)] + [(r * math.cos(math.pi * k / (2 * n)), hs + r * math.sin(math.pi * k / (2 * n)))
                                                    for k in range(2 * n + 1)])
    R = 0.8 * w
    uc = w / 2 - R
    tha = math.acos(-uc / R)
    rise = R * math.sin(tha)
    hs = h - rise
    k_ = 1.0
    if hs < 0.0:
        k_, hs = h / rise, 0.0
    right = [(uc + R * math.cos(tha * i / n), hs + k_ * R * math.sin(tha * i / n)) for i in range(n + 1)]
    left = [(-a, b) for a, b in reversed(right[:-1])]
    return dedupe([(-w / 2, 0.0), (w / 2, 0.0)] + right + left)


def band(wo, ho, wi, hi, shape='pointed'):
    """The arched band between two openings, open at its feet."""
    outer, inner = arch_pts(wo, ho, shape), arch_pts(wi, hi, shape)
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


def plate(bm, P, outer, holes, d0, d1):
    """A slab from depth d0 to d1 in the frame P(u, z, d): its outline cut right through by `holes`."""
    loops = [outer] + list(holes)
    tris = tessellate_polygon([[Vector((u, z, 0.0)) for u, z in lp] for lp in loops])
    fv = [bm.verts.new(P(u, z, d1)) for lp in loops for u, z in lp]
    bv = [bm.verts.new(P(u, z, d0)) for lp in loops for u, z in lp]
    for a, b, c in tris:
        if len({a, b, c}) == 3:
            bm.faces.new((fv[a], fv[b], fv[c]))
            bm.faces.new((bv[c], bv[b], bv[a]))
    off = 0
    for lp in loops:
        n = len(lp)
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((fv[off + j], fv[off + k], bv[off + k], bv[off + j]))
        off += n


class Face:
    """A wall's face from (ax, ay) to (bx, by), its outward normal to the right: u metres along it, z up, d out of it."""

    def __init__(self, ax, ay, bx, by):
        self.ax, self.ay = ax, ay
        self.L = math.hypot(bx - ax, by - ay)
        self.ux, self.uy = (bx - ax) / self.L, (by - ay) / self.L
        self.nx, self.ny = self.uy, -self.ux
        self.holes = []

    def xy(self, u, d=0.0):
        return self.ax + self.ux * u + self.nx * d, self.ay + self.uy * u + self.ny * d

    def P(self, u, z, d):
        x, y = self.xy(u, d)
        return PL.p(x, y, z)

    def prism(self, role, pts, d0, d1):
        plate(K.bm(role), self.P, pts, (), d0, d1)

    def run(self, role, prof, u0, u1):
        """An outline of (d, z) points run along the face from u0 to u1: a course, a buttress, a roof."""
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(self.P(u0, z, d)) for d, z in prof], [bm.verts.new(self.P(u1, z, d)) for d, z in prof])

    def build(self, role, outline, t):
        plate(K.bm(role), self.P, outline, self.holes, -t, 0.0)
        self.holes = []


def strip(f, role, p, q, t, d0, d1):
    """A straight bar on a face from p to q ((u, z) points), t wide."""
    (u0, z0), (u1, z1) = p, q
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
    f.prism(role, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)], d0, d1)


def beam(role, A, B, w):
    """A square bar between two plan points (x, y, z metres)."""
    PA, PB = PL.p(*A), PL.p(*B)
    d = PB - PA
    if d.length < 1e-7:
        return
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=Matrix.Translation((PA + PB) / 2) @ rot @ Matrix.Diagonal((w * S, w * S, d.length, 1.0)))


def rev(name, mat, prof, x, y, z, segs=48, smooth=False, rot=0.0, ring=False):
    """A solid of revolution from (r, z) metres about (x, y, z); `smooth` a flag or one per band of the profile."""
    bm = bmesh.new()
    rows = [[bm.verts.new(PL.p(x + r * math.cos(rot + 2 * math.pi * k / segs), y + r * math.sin(rot + 2 * math.pi * k / segs), z + zz))
             for k in range(segs)] for r, zz in prof]
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if ring else [])
    flags = list(smooth) if isinstance(smooth, (list, tuple)) else [smooth] * len(pairs)
    for (a, b), fl in zip(pairs, flags):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k])).smooth = bool(fl)
    if not ring:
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
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------ openings, all cut into their walls
def lancet(f, u, z, w, h, lights=2, dep=0.75, orders=2, step=0.26, glass='glass', transom=None):
    """A brick Gothic window cut into its wall: its jambs and head stepping in in brick orders, the glass set far back,
    brick mullions dividing it into lights under their own pointed heads, a ring of tracery over them, a sloped sill."""
    sizes = [(w + 2 * step * k, h + step * k) for k in range(orders + 1)]
    wo, ho = sizes[-1]
    f.holes.append(put(arch_pts(wo, ho), u, z))
    for k in range(orders, 0, -1):
        (a, b), (c, d) = sizes[k], sizes[k - 1]
        f.prism('brick' if (orders - k) % 2 == 0 else 'mould', put(band(a + 0.14, b + 0.13, c, d + 0.06), u, z - 0.06),
                -dep - 0.17, -0.2 * (orders - k + 1))
    f.prism(glass, put(offset_outline(arch_pts(w, h), 0.08), u, z), -dep - 0.12, -dep)
    f.run('mould', [(-dep - 0.1, z - 0.14), (0.16, z - 0.14), (0.16, z + 0.02), (-dep - 0.1, z + 0.36)], u - wo / 2 - 0.15, u + wo / 2 + 0.15)
    if lights > 1:
        d0 = -dep - 0.08
        wl = w / lights
        spring = h - 0.742 * w
        hl = spring + 0.742 * wl + 0.05
        for k in range(lights):
            f.prism('mould', put(band(wl, hl, wl - 0.24, hl - 0.13), u - w / 2 + wl * (k + 0.5), z - 0.05), d0, -dep + 0.1)
        for k in range(1, lights):
            uu = u - w / 2 + wl * k
            f.prism('mould', quad(uu - 0.1, z - 0.05, uu + 0.1, z + spring + 0.25), d0 + 0.01, -dep + 0.14)
        room = h - hl
        rr = min(0.21 * w, room * 0.45)
        if rr > 0.2:
            zc = z + hl + room * 0.5 - 0.03
            plate(K.bm('mould'), f.P, circle(u, zc, rr), [circle(u, zc, rr - 0.12)], d0 + 0.02, -dep + 0.08)
        if transom:
            f.prism('mould', quad(u - w / 2 - 0.04, z + transom - 0.09, u + w / 2 + 0.04, z + transom + 0.09), d0 + 0.02, -dep + 0.12)


def niche(f, u, z, w, h, shape='pointed', dep=0.3, back='brickD'):
    """A blind niche cut into the wall, its back (brick, or whitewashed) set in."""
    out = arch_pts(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(back, put(offset_outline(out, 0.08), u, z), -dep - 0.15, -dep)


def belfry(f, u, z, w, h):
    """A belfry opening cut through the tower wall: a pointed recess in two brick orders, in it two lancets and an oculus
    open to the dark of the bell chamber, louvre boards across the lancets, a sloped sill."""
    sizes = [(w + 0.5 * k, h + 0.25 * k) for k in range(3)]
    wo, ho = sizes[-1]
    f.holes.append(put(arch_pts(wo, ho), u, z))
    for k in (2, 1):
        (a, b), (c, d) = sizes[k], sizes[k - 1]
        f.prism('brick' if k == 2 else 'mould', put(band(a + 0.14, b + 0.13, c, d + 0.06), u, z - 0.06), -1.0, -0.2 * (3 - k))
    lw = (w - 0.3) / 2 - 0.12
    spring = h - 0.742 * w
    rr = 0.2 * w
    zc = z + spring + 0.742 * w * 0.45
    lh = zc - rr - 0.2 - z
    holes = [put(arch_pts(lw, lh), u + s * (lw / 2 + 0.15), z) for s in (-1, 1)] + [circle(u, zc, rr)]
    plate(K.bm('brick'), f.P, put(offset_outline(arch_pts(w, h), 0.08), u, z), holes, -0.92, -0.55)
    f.prism('shade', put(offset_outline(arch_pts(wo, ho), 0.12), u, z), -1.6, -1.45)
    for s in (-1, 1):
        ul = u + s * (lw / 2 + 0.15)
        zz = z + 0.35
        while zz < z + lh - 0.4:
            f.prism('louvre', quad(ul - lw / 2 - 0.05, zz, ul + lw / 2 + 0.05, zz + 0.13), -0.82, -0.66)
            zz += 0.42
    f.run('mould', [(-0.95, z - 0.12), (0.16, z - 0.12), (0.16, z + 0.02), (-0.95, z + 0.3)], u - wo / 2 - 0.15, u + wo / 2 + 0.15)


def portal(f, u, w, h, orders=4, step=0.32, dstep=0.3):
    """A doorway cut deep into its wall, its brick orders stepping in to the door far back, a step before it."""
    sizes = [(w + 2 * step * k, h + step * k) for k in range(orders + 1)]
    wo, ho = sizes[-1]
    f.holes.append(put(arch_pts(wo, ho), u, 0.0))
    rear = -dstep * orders - 0.3
    for k in range(orders, 0, -1):
        (a, b), (c, d) = sizes[k], sizes[k - 1]
        f.prism('brick' if (orders - k) % 2 == 0 else 'mould', put(band(a + 0.14, b + 0.13, c, d + 0.06), u, -0.06), rear - 0.1,
                -dstep * (orders - k) - 0.06)
    f.prism('door', put(offset_outline(arch_pts(w, h), 0.08), u, 0.0), rear - 0.15, rear)
    for zz in (1.2, h * 0.55):
        f.prism('iron', quad(u - w / 2, zz, u + w / 2, zz + 0.1), rear - 0.05, rear + 0.05)
    f.run('granite', [(rear - 0.1, -0.3), (0.8, -0.3), (0.8, 0.16), (rear - 0.1, 0.16)], u - wo / 2 - 0.3, u + wo / 2 + 0.3)


def rwin(f, u, z, w, h, dep=0.5, frame='trim', hood=False):
    """A round-headed window cut into a stucco wall: the glass set back behind its glazing bars, an architrave round the
    hole, a sill under it and a cornice over it."""
    out = arch_pts(w, h, 'round')
    f.holes.append(put(out, u, z))
    f.prism('glass', put(offset_outline(out, 0.08), u, z), -dep - 0.12, -dep)
    f.prism(frame, quad(u - 0.045, z - 0.05, u + 0.045, z + h + 0.05), -dep - 0.03, -dep + 0.05)
    for t in (0.33, 0.62):
        f.prism(frame, quad(u - w / 2 - 0.04, z + h * t - 0.04, u + w / 2 + 0.04, z + h * t + 0.04), -dep - 0.03, -dep + 0.05)
    f.prism(frame, put(band(w + 0.5, h + 0.28, w - 0.04, h + 0.01, 'round'), u, z - 0.03), -0.06, 0.14)
    f.prism(frame, quad(u - w / 2 - 0.35, z - 0.26, u + w / 2 + 0.35, z - 0.02), -0.08, 0.22)
    if hood:
        f.prism(frame, quad(u - w / 2 - 0.45, z + h + 0.34, u + w / 2 + 0.45, z + h + 0.6), -0.08, 0.32)


def hwin(f, u, z, w, h, frame='frame'):
    """A house window cut into its wall: the glass set back behind white glazing bars, a white frame round it, a sill."""
    f.holes.append(quad(u - w / 2, z, u + w / 2, z + h))
    f.prism('glass', quad(u - w / 2 - 0.06, z - 0.06, u + w / 2 + 0.06, z + h + 0.06), -0.34, -0.22)
    f.prism(frame, quad(u - 0.04, z - 0.03, u + 0.04, z + h + 0.03), -0.25, -0.17)
    for t in (0.36, 0.68):
        f.prism(frame, quad(u - w / 2 - 0.03, z + h * t - 0.035, u + w / 2 + 0.03, z + h * t + 0.035), -0.25, -0.17)
    plate(K.bm(frame), f.P, quad(u - w / 2 - 0.13, z - 0.02, u + w / 2 + 0.13, z + h + 0.13), [quad(u - w / 2 + 0.02, z + 0.02, u + w / 2 - 0.02, z + h - 0.02)],
          -0.05, 0.07)
    f.prism(frame, quad(u - w / 2 - 0.18, z - 0.15, u + w / 2 + 0.18, z - 0.01), -0.06, 0.13)


def hdoor(f, u, w, h, leaf):
    """A house door cut in: the leaf set back with its panels, a white frame, a granite step."""
    f.holes.append(quad(u - w / 2, 0.15, u + w / 2, 0.15 + h))
    f.prism(leaf, quad(u - w / 2 - 0.06, 0.1, u + w / 2 + 0.06, h + 0.21), -0.36, -0.24)
    for pu in (-w / 4, w / 4):
        for pz in (0.5, h * 0.55):
            f.prism(leaf, quad(u + pu - w / 4 + 0.1, pz, u + pu + w / 4 - 0.1, pz + h * 0.35), -0.25, -0.2)
    plate(K.bm('frame'), f.P, quad(u - w / 2 - 0.14, 0.1, u + w / 2 + 0.14, h + 0.3), [quad(u - w / 2 + 0.02, 0.05, u + w / 2 - 0.02, h + 0.13)],
          -0.05, 0.08)
    f.run('granite', [(-0.4, -0.2), (0.45, -0.2), (0.45, 0.18), (-0.4, 0.18)], u - w / 2 - 0.25, u + w / 2 + 0.25)


# ------------------------------------------------------------------ brickwork on a wall
def course(f, z, h, out, u0, u1, role='mould'):
    f.run(role, [(-0.06, z), (out, z), (out, z + h), (-0.06, z + h)], u0, u1)


def teeth(f, u0, u1, z0, z1, size=0.5, d=0.2, role='mould'):
    """A sawtooth course: bricks set corner-out along the wall."""
    bm = K.bm(role)
    n = max(1, int((u1 - u0) / size))
    sp = (u1 - u0) / n
    for k in range(n):
        a, b = u0 + sp * k, u0 + sp * (k + 1)
        tri = [(a, -0.05), (b, -0.05), ((a + b) / 2, d)]
        add_prism(bm, [bm.verts.new(f.P(u, z0, dd)) for u, dd in tri], [bm.verts.new(f.P(u, z1, dd)) for u, dd in tri])


def frieze(f, u0, u1, top, size=0.95, ext=0.0):
    """Under an eave whose top is at `top`: the little pointed arches of the brick frieze hanging from a moulded course,
    a corbel under each foot, a sawtooth course over them and the eaves course; the courses run on `ext` past u1."""
    z = top - 1.62
    n = max(2, round((u1 - u0) / size))
    sp = (u1 - u0) / n
    inner = arch_pts(sp - 0.24, 0.62)
    bottom = [(u0, z)]
    for k in range(n):
        ua, ub = u0 + sp * k, u0 + sp * (k + 1)
        uc = (ua + ub) / 2
        bottom += [(ua + 0.12, z)] + [(uc + a, z + b) for a, b in reversed(inner[2:])] + [(ub - 0.12, z)]
    bottom.append((u1, z))
    f.prism('mould', dedupe(bottom + [(u1, z + 0.86), (u0, z + 0.86)]), -0.06, 0.16)
    for k in range(n + 1):
        ul = u0 + sp * k
        f.prism('mould', quad(max(u0, ul - 0.11), z - 0.3, min(u1, ul + 0.11), z + 0.01), -0.06, 0.13)
    course(f, z + 0.84, 0.24, 0.3, u0, u1 + ext)
    teeth(f, u0, u1, z + 1.12, z + 1.38)
    course(f, z + 1.36, 0.26, 0.36, u0, u1 + ext)


def buttress(f, u, w, depth, z1, steps=2, z0=-0.2, role='brick'):
    """A buttress against the wall, stepping in as it rises, each stage's top a sloped weathering."""
    ds = [depth * (1.0 - 0.55 * i / steps) for i in range(steps)] + [0.0]
    prof = [(-0.4, z0), (depth, z0)]
    for i in range(steps):
        zb = z0 + (z1 - z0) * (i + 1) / steps
        prof += [(ds[i], zb - 1.2 * (ds[i] - ds[i + 1])), (ds[i + 1], zb)]
    prof.append((-0.4, z1))
    f.run(role, prof, u - w / 2, u + w / 2)


def stepped(u0, u1, z0, rise, steps):
    """A stepped gable's outline from its foot u0..u1 at z0, `steps` steps each side up to a pier `rise` high, and the tops
    of its steps as (ua, ub, z)."""
    um = (u0 + u1) / 2
    sw = (u1 - u0) / 2 / (steps + 0.5)
    dz = rise / (steps + 1)
    pts, tops = [(u0, z0), (u1, z0)], []
    for k in range(steps):
        pts += [(u1 - k * sw, z0 + (k + 1) * dz), (u1 - (k + 1) * sw, z0 + (k + 1) * dz)]
        tops.append((u1 - (k + 1) * sw, u1 - k * sw, z0 + (k + 1) * dz))
    pts += [(um + sw / 2, z0 + rise), (um - sw / 2, z0 + rise)]
    tops.append((um - sw / 2, um + sw / 2, z0 + rise))
    for k in reversed(range(steps)):
        pts += [(u0 + (k + 1) * sw, z0 + (k + 1) * dz), (u0 + k * sw, z0 + (k + 1) * dz)]
        tops.append((u0 + k * sw, u0 + (k + 1) * sw, z0 + (k + 1) * dz))
    return pts, tops, sw, dz


def stepped_gable(f, u0, u1, z0, rise, steps, t=0.9, back='brickD', middle=None, bands=(), role='brick', niches=True):
    """A stepped gable on the face's line: blind niches in its columns of steps (backs brick, whitewashed or dark), a
    saddle coping on every step, sandstone bands across it when given."""
    pts, tops, sw, dz = stepped(u0, u1, z0, rise, steps)
    um = (u0 + u1) / 2
    if niches:
        for k in range(steps):
            hgt = (k + 1) * dz - 1.3
            if hgt > 1.2:
                for uc in (u0 + (k + 0.5) * sw, u1 - (k + 0.5) * sw):
                    niche(f, uc, z0 + 0.7, sw * 0.5, hgt, back=back, dep=0.25)
        niche(f, um, z0 + 0.7, sw * 0.5, rise - 1.5, back=middle or back, dep=0.3 if middle is None else 0.45)
    for ua, ub, zt in tops:
        f.run('mould', [(-t - 0.12, zt - 0.02), (0.14, zt - 0.02), (0.14, zt + 0.12), (-t / 2, zt + 0.34), (-t - 0.12, zt + 0.12)], ua - 0.12, ub + 0.12)
    for zb in bands:
        k = min(steps, max(0, int((zb + 0.35 - z0) / dz)))
        if zb + 0.35 < z0 + rise - 0.2:
            course(f, zb, 0.35, 0.1, u0 + k * sw + 0.03, u1 - k * sw - 0.03, 'sand')
    f.build(role, pts, t)


def block(x0, y0, x1, y1, z0, z1, role='brick', t=1.2, dec=None, tops=None, sides=(0, 1, 2, 3)):
    """A block's walls as Faces (0 south, 1 east, 2 north, 3 west), each with its openings cut in by dec(face, side) and
    built z0..z1 or to the outline tops(side, face, ua, ub) gives. South and north faces run 3 cm past the corners, east
    and west stop 6 cm short, so no two faces lie on one another."""
    faces = [Face(x0, y0, x1, y0), Face(x1, y0, x1, y1), Face(x1, y1, x0, y1), Face(x0, y1, x0, y0)]
    for side, f in enumerate(faces):
        if side not in sides:
            continue
        ua, ub = (-0.03, f.L + 0.03) if side % 2 == 0 else (0.06, f.L - 0.06)
        if dec:
            dec(f, side)
        f.build(role, tops(side, f, ua, ub) if tops else quad(ua, z0, ub, z1), t)
    return faces


def ring_courses(outline, zs, h=0.36, out=0.3, role='mould'):
    for z in zs:
        K.band(role, offset_outline(outline, -0.05), z - h / 2, z + h / 2, out + 0.05)


def plinth(outline, h=1.3, out=0.35):
    K.band('granite', offset_outline(outline, -0.05), -0.25, h, out + 0.05)
    K.band('granite', offset_outline(outline, -0.05), h - 0.01, h + 0.18, out * 0.5 + 0.05)


# ------------------------------------------------------------------ copper roofs
def roof(axis, a0, a1, c0, c1, eave, ridge, over=0.45, course_len=1.6, lip=0.07, th=0.25, seam=1.3, role='copper', ridge_roll=True, seams=True):
    """A copper roof whose ridge runs along `axis` from a0 to a1 over c0..c1: its sheets laid in courses, each course's foot
    standing proud, a thin slab under them, standing seams from the eaves to the ridge and a roll along the ridge."""
    cm, hw = (c0 + c1) / 2, (c1 - c0) / 2
    sl = (ridge - eave) / hw
    hyp = math.hypot(1.0, sl)
    n = max(3, round((hw + over) * hyp / course_len))
    ze = eave - over * sl
    tv = th * hyp
    top = coursed_profile(c0 - over, c1 + over, ze, cm, ridge, n, lip * hyp)
    prism = K.prism_x if axis == 'x' else K.prism_y
    prism(role, a0, a1, top + [(c1 + over, ze - tv), (cm, ridge - tv), (c0 - over, ze - tv)])
    if seams:
        m = max(1, round((a1 - a0) / seam))
        for k in range(1, m):
            a = a0 + (a1 - a0) * k / m
            for ce in (c0 - over, c1 + over):
                prism('seam', a - 0.06, a + 0.06, [(ce, ze - 0.03 * hyp), (cm, ridge - 0.03 * hyp), (cm, ridge + 0.15 * hyp), (ce, ze + 0.15 * hyp)])
    if ridge_roll:
        prism('seam', a0, a1, [(cm - 0.2, ridge - 0.1), (cm + 0.2, ridge - 0.1), (cm + 0.2, ridge + 0.16), (cm, ridge + 0.34), (cm - 0.2, ridge + 0.16)])
    return n, ze


def lean(axis, a0, a1, c_out, z_out, c_in, z_in, over=0.45, course_len=1.6, lip=0.07, th=0.25, seam=1.3, role='copper'):
    """A lean-to copper roof along `axis` from its eave at c_out (z_out) up to a wall at c_in (z_in), laid in courses with
    standing seams, run 0.15 into the wall."""
    sg = 1.0 if c_in > c_out else -1.0
    sl = (z_in - z_out) / abs(c_in - c_out)
    hyp = math.hypot(1.0, sl)
    ce, ze = c_out - sg * over, z_out - over * sl
    ci, zi = c_in + sg * 0.15, z_in + 0.15 * sl
    n = max(2, round(abs(ci - ce) * hyp / course_len))
    pts = [(ce, ze)]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        pts += [(ce + (ci - ce) * t0, ze + (zi - ze) * t0 + lip * hyp), (ce + (ci - ce) * t1, ze + (zi - ze) * t1)]
    tv = th * hyp
    pts += [(ci, zi - tv), (ce, ze - tv)]
    prism = K.prism_x if axis == 'x' else K.prism_y
    prism(role, a0, a1, pts)
    m = max(1, round((a1 - a0) / seam))
    for k in range(1, m):
        a = a0 + (a1 - a0) * k / m
        prism('seam', a - 0.06, a + 0.06, [(ce, ze - 0.03 * hyp), (ci, zi - 0.03 * hyp), (ci, zi + 0.15 * hyp), (ce, ze + 0.15 * hyp)])
    return n


def loft(outer, inner, z_out, z_in, n, lip, th, role='copper', t_max=1.0, seams=3, seam_lift=0.15):
    """A roof swept along a chain of stations, each from its outer eave point (x, y) at z_out up to its inner point at z_in,
    in n courses each standing `lip` proud at its foot, th thick, its end stations closed; standing seams on each bay and
    rolls on the hips."""
    bm = K.bm(role)
    N = len(outer)

    def row(t, dz):
        return [bm.verts.new(PL.p(o[0] + (i[0] - o[0]) * t, o[1] + (i[1] - o[1]) * t, z_out + (z_in - z_out) * t + dz)) for o, i in zip(outer, inner)]

    rows = [row(0.0, -th), row(0.0, 0.0)]
    for c in range(n):
        rows += [row(min(c / n, t_max), lip), row(min((c + 1) / n, t_max), 0.0)]
    rows.append(row(t_max, -th))
    R = len(rows)
    for r in range(R):
        a, b = rows[r], rows[(r + 1) % R]
        for k in range(N - 1):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    for k in (0, N - 1):
        bm.faces.new([rows[r][k] for r in range(R)])

    def at(k, f, t):
        o = (outer[k][0] + (outer[k + 1][0] - outer[k][0]) * f, outer[k][1] + (outer[k + 1][1] - outer[k][1]) * f)
        i = (inner[k][0] + (inner[k + 1][0] - inner[k][0]) * f, inner[k][1] + (inner[k + 1][1] - inner[k][1]) * f)
        return (o[0] + (i[0] - o[0]) * t, o[1] + (i[1] - o[1]) * t, z_out + (z_in - z_out) * t + seam_lift)

    for k in range(N - 1):
        for j in range(1, seams + 1):
            beam('seam', at(k, j / (seams + 1), 0.0), at(k, j / (seams + 1), t_max), 0.12)
        if k:
            beam('seam', at(k, 0.0, 0.0), at(k, 0.0, t_max), 0.24)


def spire(x, y, z0, R, h, n, lip=0.1, seams=2, bands=(), finial='cross'):
    """An octagonal copper spire laid in courses, each course's foot standing proud, rolls up its hips, standing seams on its
    faces, moulded bands round it, a gilt ball and a cross on its tip."""
    prof, flags = [(0.0, 0.0), (R, 0.0)], [False]
    for c in range(n):
        t0, t1 = c / n, (c + 1) / n
        prof += [(R * (1 - t0) + lip, h * t0), (R * (1 - t1), h * t1)]
        flags += [False, False]
    rev(nm('rkSpire'), COPPER, prof, x, y, z0, segs=8, smooth=flags, rot=math.pi / 8)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        beam('seam', (x + (R + lip * 0.5) * math.cos(a), y + (R + lip * 0.5) * math.sin(a), z0), (x, y, z0 + h), 0.22)
        b = a + math.pi / 4
        for j in range(1, seams + 1):
            f = j / (seams + 1)
            px = (R + lip * 0.6) * (math.cos(a) + (math.cos(b) - math.cos(a)) * f)
            py = (R + lip * 0.6) * (math.sin(a) + (math.sin(b) - math.sin(a)) * f)
            beam('seam', (x + px, y + py, z0), (x + px / 33, y + py / 33, z0 + h * 0.97), 0.12)
    for t in bands:
        rr = R * (1 - t)
        rev(nm('rkSpireBand'), ROLES['seam'], [(rr - 0.2, -0.22), (rr + lip + 0.2, -0.22), (rr + lip + 0.2, 0.22), (rr - 0.2, 0.22)], x, y, z0 + h * t,
            segs=8, rot=math.pi / 8, ring=True)
    K.blob('gilt', x, y, z0 + h + 0.35, max(0.4, R * 0.16))
    if finial == 'cross':
        beam('gilt', (x, y, z0 + h + 0.5), (x, y, z0 + h + 3.4), 0.16)
        beam('gilt', (x - 0.75, y, z0 + h + 2.6), (x + 0.75, y, z0 + h + 2.6), 0.14)
    else:
        beam('gilt', (x, y, z0 + h + 0.5), (x, y, z0 + h + 1.9), 0.14)


# ------------------------------------------------------------------ the towers
for y0, y1 in TOWERS:
    south = y0 < 0
    yc = (y0 + y1) / 2
    xc = (XW + XT) / 2
    OL = [(XW, y0), (XT, y0), (XT, y1), (XW, y1)]

    def tdec(f, side, south=south):
        um = f.L / 2
        full = side == 3 or (side == 0 and south)
        if full:
            lancet(f, um, 3.2, 1.8, 6.0, lights=1, dep=0.9)
            for s in (-1, 1):
                niche(f, um + s * 2.5, 2.2, 0.9, 7.2)
                niche(f, um + s * 2.45, 13.2, 1.3, 9.2)
                lancet(f, um + s * 1.9, 25.0, 1.4, 6.4, lights=1, dep=0.9)
            lancet(f, um, 13.6, 1.3, 8.4, lights=1, dep=0.9)
            corner = f.L - 0.65 if (side == 3) == south else 0.65
            buttress(f, corner, 1.3, 1.5, 33.0, steps=3)
        for s in (-1, 1):
            belfry(f, um + s * 2.05, 34.2, 2.3, 6.6)
        frieze(f, 0.07, f.L, ZT, ext=0.36)

    faces = block(XW, y0, XT, y1, -0.3, ZT, t=1.8, dec=tdec)
    plinth(OL)
    ring_courses(OL, (12.2, 24.0, 33.3))
    for side, f in enumerate(faces):
        g = Face(f.ax, f.ay, *f.xy(f.L))
        visible = side == 3 or side == 0
        if side % 2 == 0:
            stepped_gable(g, -0.03, f.L + 0.03, ZT, 8.0, 4, middle='shade' if visible else None, niches=visible)
        else:
            stepped_gable(g, 0.85, f.L - 0.85, ZT, 7.88, 4, middle='shade' if visible else None, niches=visible)
    roof('x', XW + 0.45, XT - 0.45, y0, y1, ZT, ZT + 5.6, over=-0.3, course_len=1.4)
    roof('y', y0 + 0.45, y1 - 0.45, XW, XT, ZT, ZT + 5.6, over=-0.3, course_len=1.4)
    spire(xc, yc, ZT + 4.0, 3.1, 33.0, 18, lip=0.1, bands=(0.1, 0.42))

# ------------------------------------------------------------------ the west front between the towers
WEST = Face(XF, 4.55, XF, -4.55)
GE, GA = 31.8, 42.6                                         # the gable's foot at the towers and its apex
portal(WEST, 4.55, 3.0, 6.0)
lancet(WEST, 4.55, 9.6, 4.2, 11.5, lights=3, dep=0.9, transom=5.2)
for du in (-3.0, -1.5, 0.0, 1.5, 3.0):                      # the gable's graded blind niches
    top = GA - (GA - GE) / 4.55 * (abs(du) + 0.5) - 1.0
    niche(WEST, 4.55 + du, ZN + 1.0, 1.0, top - ZN - 1.0, dep=0.35)
frieze(WEST, 0.0, WEST.L, ZN - 1.2)
WEST.build('brick', [(0.0, -0.3), (WEST.L, -0.3), (WEST.L, GE), (WEST.L / 2, GA), (0.0, GE)], 2.0)
for a, b in (((-0.3, GE - 0.15 - 0.3 * (GA - GE) / 4.55), (4.55, GA - 0.15)), ((WEST.L + 0.3, GE - 0.15 - 0.3 * (GA - GE) / 4.55), (4.55, GA - 0.15))):
    WEST.prism('mould', [a, b, (b[0], b[1] + 0.5), (a[0], a[1] + 0.5)], -1.2, 0.22)
WEST.prism('mould', quad(4.55 - 0.45, GA + 0.2, 4.55 + 0.45, GA + 1.3), -0.6, 0.15)
beam('sand', (XF + 0.1, 0.0, GA + 1.2), (XF + 0.1, 0.0, GA + 3.6), 0.24)
beam('sand', (XF + 0.1, -0.7, GA + 2.8), (XF + 0.1, 0.7, GA + 2.8), 0.22)

# ------------------------------------------------------------------ the nave, its aisles, buttresses and flying buttresses
SKIP_S = {0, 1, 3, 6, 7}                                     # the south aisle's bays behind the chapels and the porch
SKIP_N = {5, 6}
for sy in (-1.0, 1.0):
    south = sy < 0
    skip = SKIP_S if south else SKIP_N
    ux0 = XT - 0.3
    aisle = Face(ux0, -AY, AX, -AY) if south else Face(AX, AY, ux0, AY)

    def U(x):
        return x - ux0 if south else AX - x

    for k in range(NB):
        if k not in skip:
            lancet(aisle, U(XT + BAY * (k + 0.5)), 3.6, 2.5, 6.4, lights=2)
    for k in range(1, NB):
        x = XT + BAY * k
        if any(c[0] - 0.9 < x < c[2] + 0.9 for c in ((CH1, PORCH, FRED) if south else (CH4,))) and not (south and k in (3, 4)):
            continue
        flyer = k in ((2, 4, 5, 6) if south else (2, 4, 7, 8))
        buttress(aisle, U(x), 1.5, 1.7, ZA + (3.4 if flyer else -0.6), steps=3 if flyer else 2)
        if flyer:
            K.flying_buttress(x, sy * (AY + 0.9), ZA + 2.6, x, sy * (NY + 0.1), ZN - 3.6, w=0.75, thick=0.85, drop=2.2, role='brick')
    spans = [(XT, AX)]
    for c in ((CH1, PORCH, FRED) if south else (CH4,)):
        spans = [s for a, b in spans for s in ((a, min(b, c[0])), (max(a, c[2]), b)) if s[1] - s[0] > 1.0]
    for a, b in spans:
        u0, u1 = sorted((U(a), U(b)))
        frieze(aisle, u0, u1, ZA - 0.7)
    course(aisle, 3.2, 0.3, 0.22, 0.0, aisle.L)
    aisle.build('brick', quad(0.0, -0.3, aisle.L, ZA - 0.05), 1.2)
    lean('x', XT - 0.2, AX + 0.3, sy * AY, ZA, sy * NY, ZI)
    K.solid('granite', [(XT, sy * (AY - 0.05)), (AX, sy * (AY - 0.05)), (AX, sy * (AY + 0.4)), (XT, sy * (AY + 0.4))], -0.25, 1.3)
    K.solid('granite', [(XT, sy * (AY - 0.05)), (AX, sy * (AY - 0.05)), (AX, sy * (AY + 0.22)), (XT, sy * (AY + 0.22))], 1.29, 1.48)
    # the clerestory
    clere = Face(ux0, -NY, AX, -NY) if south else Face(AX, NY, ux0, NY)
    for k in range(NB):
        if not (south and k in (0, 1)):
            lancet(clere, U(XT + BAY * (k + 0.5)), 19.0, 2.2, 4.6, lights=2)
    frieze(clere, 0.0, clere.L, ZN - 1.6)
    clere.build('brick', quad(0.0, ZA - 2.0, clere.L, ZN - 0.05), 1.2)
roof('x', XF + 0.45, AX + 0.3, -NY, NY, ZN, ZR, course_len=1.6)

# the ridge turret: its base, the open lantern of pointed arches, its coursed spire
FX = 15.0
rev(nm('rkFlecheBase'), COPPER, [(2.0, -5.5), (2.0, -1.6), (2.12, -1.6), (2.0, -1.4), (2.0, 1.0), (2.3, 1.0), (2.3, 1.4), (0.0, 1.4)], FX, 0.0, ZR, segs=8,
    rot=math.pi / 8)
rev(nm('rkFlecheCore'), ROLES['shade'], [(1.05, 1.3), (1.05, 4.8), (0.0, 4.8)], FX, 0.0, ZR, segs=8, rot=math.pi / 8)
VL = [(FX + 1.85 * math.cos(math.pi / 8 + k * math.pi / 4), 1.85 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
for k in range(8):
    f = Face(*VL[k], *VL[(k + 1) % 8])
    f.prism('copper', put(band(f.L + 0.12, 3.6, f.L - 0.42, 3.2), f.L / 2, ZR + 1.35), -0.35, 0.0)
rev(nm('rkFlecheCornice'), COPPER, [(1.4, 0.0), (2.25, 0.0), (2.25, 0.45), (1.4, 0.45)], FX, 0.0, ZR + 4.9, segs=8, rot=math.pi / 8, ring=True)
spire(FX, 0.0, ZR + 5.3, 1.9, 13.0, 10, lip=0.08, seams=1, finial='ball')

# ------------------------------------------------------------------ the round east end: the ambulatory and the apse
ANG = [-math.pi / 2 + math.pi * k / 7 for k in range(8)]


def poly(r):
    return [(AX + r * math.cos(a), r * math.sin(a)) for a in ANG]


VA, VN = poly(AY), poly(NY)
for k in range(7):
    f = Face(*VA[k], *VA[k + 1])
    lancet(f, f.L / 2, 3.6, 2.0, 6.0, lights=2)
    frieze(f, 0.0, f.L, ZA - 0.7, size=0.9)
    course(f, 3.2, 0.3, 0.22, -0.05, f.L + 0.05)
    f.run('granite', [(-0.05, -0.25), (0.4, -0.25), (0.4, 1.3), (-0.05, 1.3)], -0.1, f.L + 0.1)
    f.build('brick', quad(-0.05, -0.3, f.L + 0.05, ZA - 0.05), 1.2)
    g = Face(*VN[k], *VN[k + 1])
    lancet(g, g.L / 2, 19.0, 1.4, 4.6, lights=1)
    frieze(g, 0.0, g.L, ZN - 1.6, size=0.9)
    g.build('brick', quad(-0.05, ZA - 2.0, g.L + 0.05, ZN - 0.05), 1.2)
for k in range(1, 7):
    a = ANG[k]
    vx, vy = VA[k]
    tx, ty = -math.sin(a), math.cos(a)
    buttress(Face(vx - tx * 0.1, vy - ty * 0.1, vx + tx * 0.1, vy + ty * 0.1), 0.1, 1.5, 1.7, ZA - 0.6, steps=2)
sl_a = (ZI - ZA) / (AY - NY)
n_a = max(2, round((AY + 0.45 - (NY - 0.15)) * math.hypot(1.0, sl_a) / 1.6))
loft([(AX + (AY + 0.45) * math.cos(a), (AY + 0.45) * math.sin(a)) for a in ANG], [(AX + (NY - 0.15) * math.cos(a), (NY - 0.15) * math.sin(a)) for a in ANG],
     ZA - 0.45 * sl_a, ZI + 0.15 * sl_a, n_a, 0.07 * math.hypot(1, sl_a), 0.25 * math.hypot(1, sl_a), seam_lift=0.16)
sl_n = (ZR - ZN) / NY
n_n = max(3, round((NY + 0.45) * math.hypot(1.0, sl_n) / 1.6))
loft([(AX + (NY + 0.45) * math.cos(a), (NY + 0.45) * math.sin(a)) for a in ANG], [(AX, 0.0)] * 8, ZN - 0.45 * sl_n, ZR, n_n,
     0.07 * math.hypot(1, sl_n), 0.25 * math.hypot(1, sl_n), t_max=0.985, seams=2, seam_lift=0.3)
K.blob('seam', AX, 0.0, ZR + 0.1, 0.45)

# ------------------------------------------------------------------ Christian I's chapel and Oluf Mortensen's porch, under stepped gables
x0, y0, x1, y1 = CH1
ZC = 14.0


def ch1_dec(f, side):
    if side == 0:
        lancet(f, f.L / 2, 3.4, 3.2, 7.4, lights=3, transom=3.6)
        for u in (0.7, f.L - 0.7):
            buttress(f, u, 1.3, 1.5, ZC - 1.0, steps=2)
    if side == 3:
        lancet(f, f.L / 2 + 0.6, 3.6, 2.2, 6.2, lights=2)
        buttress(f, f.L - 0.7, 1.3, 1.5, ZC - 1.0, steps=2)
    if side in (1, 3):
        frieze(f, 0.06, f.L - 0.06, ZC - 1.1)


block(x0, y0, x1, y1, -0.3, ZC, dec=ch1_dec, sides=(0, 1, 3))
plinth([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
G1 = Face(x0, y0, x1, y0)
stepped_gable(G1, -0.03, G1.L + 0.03, ZC, 10.6, 5, back='white')
roof('y', y0 + 0.45, -NY + 0.4, x0, x1, ZC, ZC + 8.4, over=0.35, course_len=1.5)

x0, y0, x1, y1 = PORCH
ZP = 7.4


def porch_dec(f, side):
    if side == 0:
        portal(f, f.L / 2, 1.8, 3.6, orders=3, step=0.28, dstep=0.24)
    if side in (1, 3):
        frieze(f, 0.06, f.L - 0.06, ZP - 1.3, size=0.85)


block(x0, y0, x1, y1, -0.3, ZP, dec=porch_dec, sides=(0, 1, 3))
plinth([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h=0.9)
G2 = Face(x0, y0, x1, y0)
stepped_gable(G2, -0.03, G2.L + 0.03, ZP, 6.2, 3, back='white')
roof('y', y0 + 0.45, -AY + 0.4, x0, x1, ZP, ZP + 4.4, over=0.3, course_len=1.4)

# ------------------------------------------------------------------ Christian IV's chapel on the north side, banded in sandstone
x0, y0, x1, y1 = CH4
ZC4 = 15.0


def ch4_dec(f, side):
    if side in (1, 2, 3):
        for u in ((f.L / 2,) if side == 2 else (f.L * 0.3, f.L * 0.7)):
            lancet(f, u, 3.6, 2.6 if side == 2 else 2.2, 7.4, lights=2)
        for zb in (2.9, 12.2):
            course(f, zb, 0.4, 0.12, 0.07, f.L + 0.12, 'sand')
        if side != 2:
            frieze(f, 0.06, f.L - 0.06, ZC4 - 1.05)


block(x0, y0, x1, y1, -0.3, ZC4, dec=ch4_dec, sides=(1, 2, 3))
plinth([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
G4 = Face(x1, y1, x0, y1)
stepped_gable(G4, -0.03, G4.L + 0.03, ZC4, 11.5, 5, back='white', bands=(ZC4 + 2.4, ZC4 + 5.2, ZC4 + 8.0))
roof('y', NY - 0.4, y1 - 0.45, x0, x1, ZC4, ZC4 + 10.0, over=0.35, course_len=1.5)

# ------------------------------------------------------------------ Frederick V's chapel: stucco, its portico, the drum and the dome
x0, y0, x1, y1 = FRED
ZF = 12.0
FCX, FCY = (x0 + x1) / 2, (y0 + y1) / 2 - 0.6
COLS = [x0 + 1.5 + (x1 - x0 - 3.0) * k / 3 for k in range(4)]


def fred_dec(f, side):
    if side == 0:
        for k in range(3):
            um = (COLS[k] + COLS[k + 1]) / 2 - x0
            if k == 1:
                f.holes.append(put(arch_pts(1.8, 4.2, 'round'), um, 1.15))
                f.prism('door', put(offset_outline(arch_pts(1.8, 4.2, 'round'), 0.08), um, 1.15), -0.75, -0.6)
                f.prism('trim', put(band(2.5, 4.55, 1.76, 4.21, 'round'), um, 1.12), -0.06, 0.16)
                rwin(f, um, 6.9, 1.3, 2.6)
            else:
                rwin(f, um, 3.4, 1.4, 4.8, hood=True)
    if side == 3:
        for u in (f.L * 0.3, f.L * 0.7):
            rwin(f, u, 3.4, 1.5, 5.0, hood=True)
        for u in (0.5, f.L / 2, f.L - 0.5):
            f.prism('trim', quad(u - 0.45, 1.1, u + 0.45, ZF - 0.6), -0.05, 0.28)
            f.prism('trim', quad(u - 0.6, ZF - 0.75, u + 0.6, ZF - 0.05), -0.05, 0.42)
            f.prism('trim', quad(u - 0.58, 1.1, u + 0.58, 1.55), -0.05, 0.4)
    if side == 1:
        rwin(f, f.L * 0.5, 3.4, 1.5, 5.0, hood=True)


block(x0, y0, x1, y1, -0.3, ZF + 0.2, role='stucco', t=1.0, dec=fred_dec, sides=(0, 1, 3))
OLF = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
plinth(OLF, h=1.1, out=0.3)
K.band('trim', offset_outline(OLF, -0.05), ZF, ZF + 0.7, 0.3)                    # the entablature: architrave, frieze, cornice
K.band('trim', offset_outline(OLF, -0.05), ZF + 0.7, ZF + 1.1, 0.5)
K.band('trim', offset_outline(OLF, -0.05), ZF + 1.1, ZF + 1.45, 0.8)
K.band('stucco', offset_outline(OLF, -0.05), ZF + 1.45, ZF + 2.4, 0.1)            # the attic
K.band('trim', offset_outline(OLF, -0.05), ZF + 2.35, ZF + 2.6, 0.25)
# the portico: its podium and steps, four Tuscan columns, the entablature and the pediment
PY = y0 - 2.9
K.box('granite', x0 + 0.4, PY, x1 - 0.4, y0 + 0.2, -0.3, 1.1)
for k in range(3):
    K.box('granite', x0 + 1.4 + 0.2 * k, PY - 0.55 * (k + 1), x1 - 1.4 - 0.2 * k, PY - 0.55 * k + 0.05, -0.3, 1.1 - 0.36 * (k + 1))
CR = 0.45
for cx in COLS:
    cy = y0 - 1.9
    K.box('trim', cx - 1.35 * CR, cy - 1.35 * CR, cx + 1.35 * CR, cy + 1.35 * CR, 1.0, 1.35)
    hcol = ZF - 1.1 - 1.1
    rev(nm('rkColumn'), ROLES['trim'], [(0.0, 0.0), (1.18 * CR, 0.0), (1.24 * CR, 0.1), (1.18 * CR, 0.2), (1.0 * CR, 0.26), (0.98 * CR, 0.34),
                                        (0.86 * CR, hcol - 0.72), (0.98 * CR, hcol - 0.7), (0.98 * CR, hcol - 0.6), (0.86 * CR, hcol - 0.58),
                                        (0.86 * CR, hcol - 0.44), (1.3 * CR, hcol - 0.22), (0.0, hcol - 0.22)], cx, cy, 1.34, segs=20, smooth=True)
    K.box('trim', cx - 1.4 * CR, cy - 1.4 * CR, cx + 1.4 * CR, cy + 1.4 * CR, 1.1 + hcol - 0.24, 1.1 + hcol - 0.02)
K.box('trim', x0 + 0.6, y0 - 2.75, x1 - 0.6, y0 + 0.1, ZF - 1.1, ZF - 0.4)
K.box('stucco', x0 + 0.65, y0 - 2.7, x1 - 0.65, y0 + 0.1, ZF - 0.4, ZF + 0.62)
K.box('trim', x0 + 0.3, y0 - 3.15, x1 - 0.3, y0 + 0.1, ZF + 0.6, ZF + 1.05)
PR = 2.9
K.prism_y('stucco', y0 - 2.6, y0 + 0.2, [(x0 + 0.9, ZF + 1.0), (x1 - 0.9, ZF + 1.0), (FCX, ZF + 1.0 + PR * 0.86)])
K.prism_y('trim', y0 - 3.2, y0 + 0.2, [(x0 + 0.25, ZF + 0.98), (FCX, ZF + 1.05 + PR), (x1 - 0.25, ZF + 0.98), (x1 - 0.85, ZF + 0.98), (FCX, ZF + 0.9 + PR * 0.84),
                                       (x0 + 0.85, ZF + 0.98)])
roof('y', y0 - 3.05, y0 + 0.3, x0 + 0.25, x1 - 0.25, ZF + 1.4, ZF + 1.35 + PR, over=0.0, course_len=1.2, seam=1.1, ridge_roll=False)
# the low roof over the chapel, the drum with its windows, the dome and its lantern
FH = ZF + 2.0
loft([(x0, y0), (x1, y0), (x1, y1 + 0.3), (x0, y1 + 0.3), (x0, y0)],
     [(FCX - 3.2, FCY - 3.2), (FCX + 3.2, FCY - 3.2), (FCX + 3.2, FCY + 3.2), (FCX - 3.2, FCY + 3.2), (FCX - 3.2, FCY - 3.2)],
     FH, FH + 1.6, 3, 0.07, 0.25, seams=4, seam_lift=0.12)
K.box('copper', FCX - 3.0, FCY - 3.0, FCX + 3.0, FCY + 3.0, FH + 1.3, FH + 1.62)
DR, DZ0, DZ1 = 4.3, FH + 1.4, FH + 5.0
VD = [(FCX + DR * math.cos(2 * math.pi * k / 16), FCY + DR * math.sin(2 * math.pi * k / 16)) for k in range(16)]
for k in range(16):
    f = Face(*VD[k], *VD[(k + 1) % 16])
    if k % 2:
        rwin(f, f.L / 2, DZ0 + 0.7, 0.75, 1.9, dep=0.35)
    else:
        f.prism('trim', quad(f.L / 2 - 0.3, DZ0 + 0.3, f.L / 2 + 0.3, DZ1 - 0.2), -0.05, 0.22)
    f.build('stucco', quad(-0.05, DZ0 - 0.4, f.L + 0.05, DZ1), 0.7)
rev(nm('rkDrumBase'), ROLES['trim'], [(DR - 0.5, 0.0), (DR + 0.35, 0.0), (DR + 0.35, 0.4), (DR - 0.5, 0.4)], FCX, FCY, DZ0 - 0.1, segs=16, ring=True)
rev(nm('rkDrumCornice'), ROLES['trim'], [(DR - 0.5, 0.0), (DR + 0.15, 0.0), (DR + 0.4, 0.2), (DR + 0.55, 0.45), (DR - 0.5, 0.45)], FCX, FCY, DZ1 - 0.05, segs=16, ring=True)
DOMER, DRISE, NDC = 4.75, 4.6, 8
prof, flags = [(DOMER, 0.0)], []
for c in range(NDC):
    a0, a1 = (math.pi / 2) * c / NDC, (math.pi / 2) * (c + 1) / NDC
    prof += [(DOMER * math.cos(a0) + 0.1, DRISE * math.sin(a0)), (DOMER * math.cos(a1), DRISE * math.sin(a1))]
    flags += [False, True]
DZ = DZ1 + 0.38
rev(nm('rkDome'), COPPER, prof, FCX, FCY, DZ, segs=48, smooth=flags)
for k in range(12):
    b = 2 * math.pi * k / 12
    pts = [(DOMER * math.cos(a) + 0.14, DRISE * math.sin(a)) for a in ((math.pi / 2) * c / NDC for c in range(NDC))] + [(0.9, DRISE * 0.985)]
    for (ra, za), (rb, zb) in zip(pts, pts[1:]):
        beam('seam', (FCX + ra * math.cos(b), FCY + ra * math.sin(b), DZ + za), (FCX + rb * math.cos(b), FCY + rb * math.sin(b), DZ + zb), 0.22)
LZ = DZ + DRISE - 0.15
rev(nm('rkLanternCore'), ROLES['shade'], [(0.62, 0.0), (0.62, 2.0), (0.0, 2.0)], FCX, FCY, LZ, segs=16)
rev(nm('rkLanternBase'), COPPER, [(1.2, -0.1), (1.2, 0.3), (0.0, 0.3)], FCX, FCY, LZ, segs=16)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.turned_box('copper', FCX + 0.95 * math.cos(a), FCY + 0.95 * math.sin(a), 0.28, 0.28, LZ + 0.25, LZ + 2.05, a)
rev(nm('rkLanternCap'), COPPER, [(1.35, 0.0), (1.35, 0.3), (1.1, 0.3), (1.0, 0.6), (0.82, 0.9), (0.6, 1.1), (0.4, 1.25), (0.0, 1.35)], FCX, FCY, LZ + 2.0,
    segs=16, smooth=[False, False, False, True, True, True, True])
K.blob('gilt', FCX, FCY, LZ + 3.6, 0.32)
beam('gilt', (FCX, FCY, LZ + 3.3), (FCX, FCY, LZ + 5.0), 0.12)
beam('gilt', (FCX - 0.45, FCY, LZ + 4.45), (FCX + 0.45, FCY, LZ + 4.45), 0.1)


# ------------------------------------------------------------------ the old houses of Roskilde round the square
HOUSE_SPOTS = []


def timbers(f, u0, u1, rails, posts, braces=()):
    """Half-timbering standing proud of the plaster: rails along at heights `rails` (segments (ua, ub, z) or full-width z),
    posts at `posts`, braces from (u, z) to (u', z')."""
    for r in rails:
        ua, ub, z = r if isinstance(r, tuple) else (u0, u1, r)
        f.prism('timber', quad(ua, z - 0.11, ub, z + 0.11), -0.05, 0.1)
    for u in posts:
        f.prism('timber', quad(u - 0.1, rails[0] if not isinstance(rails[0], tuple) else rails[0][2], u + 0.1,
                               rails[-1] if not isinstance(rails[-1], tuple) else rails[-1][2]), -0.05, 0.11)
    for p, q in braces:
        strip(f, 'timber', p, q, 0.17, -0.05, 0.105)


def house(ang, r_front, w, dep, storeys, kind, wall, leaf, seed, dormer=False, gable_street=False):
    """An old Roskilde house: its front w metres wide on the ring r_front from the tile's middle at bearing `ang`, looking in
    over the square, dep deep, `storeys` storeys; kind 'timber' (half-timbered), 'plaster' or 'brick' (a stepped gable to
    the street when gable_street). Every window and the door cut in; a tiled roof in courses with its ridge, a chimney,
    and a dormer when asked."""
    rng = random.Random(seed)
    a = math.radians(ang)
    cx, cy = OX + r_front * math.cos(a), OY + r_front * math.sin(a)
    nx, ny = -math.cos(a), -math.sin(a)
    ux, uy = -ny, nx
    A = (cx - ux * w / 2, cy - uy * w / 2)
    B = (cx + ux * w / 2, cy + uy * w / 2)
    Bb, Ab = (B[0] - nx * dep, B[1] - ny * dep), (A[0] - nx * dep, A[1] - ny * dep)
    HOUSE_SPOTS.append((cx - nx * dep / 2, cy - ny * dep / 2, math.hypot(w, dep) / 2 + 1.0))
    faces = [Face(*A, *B), Face(*B, *Bb), Face(*Bb, *Ab), Face(*Ab, *A)]
    hs, zb = 2.8, 0.45
    z1 = zb + storeys * hs
    sl = 1.05
    span = w if gable_street else dep
    ridge = z1 + sl * span / 2
    role = 'brick' if kind == 'brick' else wall
    for s, f in enumerate(faces):
        gable = (s % 2 == 0) if gable_street else (s % 2 == 1)
        ua, ub = (-0.03, f.L + 0.03) if s % 2 == 0 else (0.06, f.L - 0.06)
        n_w = max(1, round((f.L - 2.2) / 2.1))
        bay = (f.L - 2.2) / n_w
        mids = [1.1 + bay * (k + 0.5) for k in range(n_w)]
        door = mids[n_w // 2] if s == 0 else None
        for st in range(storeys):
            for u in mids:
                if st == 0 and u == door:
                    hdoor(f, u, 1.1, 2.2, leaf)
                else:
                    hwin(f, u, zb + st * hs + 0.85, 0.95, 1.35)
        if kind == 'timber':
            rails = [zb] + [zb + st * hs for st in range(1, storeys)] + [z1 - 0.2]
            if door is not None:
                rails = [(ua + 0.05, door - 0.7, zb), (door + 0.7, ub - 0.05, zb)] + rails[1:]
            posts = [0.12, 1.1] + [1.1 + bay * k for k in range(1, n_w)] + [f.L - 1.1, f.L - 0.12]
            braces = []
            for st in range(storeys):
                z0_, z1_ = zb + st * hs + 0.12, zb + (st + 1) * hs - (0.32 if st == storeys - 1 else 0.12)
                braces += [((0.22, z0_), (1.0, z1_)), ((f.L - 0.22, z0_), (f.L - 1.0, z1_))]
            timbers(f, ua + 0.05, ub - 0.05, rails, posts, braces)
        else:
            f.run('granite' if kind == 'brick' else 'trim', [(-0.05, -0.25), (0.12, -0.25), (0.12, zb), (-0.05, zb)], ua, ub + (0.12 if s % 2 == 0 else 0.0))
            if not gable:
                f.run('trim' if kind == 'plaster' else 'mould', [(-0.05, z1 - 0.5), (0.18, z1 - 0.5), (0.18, z1 - 0.3), (0.3, z1 - 0.15), (-0.05, z1 - 0.15)], ua, ub)
        if gable and kind == 'brick' and s == 0:
            f.build(role, quad(ua, -0.25, ub, z1), 0.5)
            g = Face(f.ax, f.ay, *f.xy(f.L))
            hwin(g, f.L / 2, z1 + 0.9, 0.9, 1.2)
            stepped_gable(g, ua, ub, z1, (ridge - z1) * 1.2 + 0.6, 4, t=0.5, niches=False)
            continue
        if gable:
            m = f.L / 2
            if kind == 'timber':
                f.prism('timber', quad(ua + 0.05, z1 - 0.06, ub - 0.05, z1 + 0.16), -0.05, 0.1)
                f.prism('timber', quad(m - 0.1, z1 + 0.16, m + 0.1, ridge - 0.55), -0.05, 0.11)
                strip(f, 'timber', (0.3, z1 + 0.05), (m, z1 + sl * m - 0.3), 0.18, -0.05, 0.105)
                strip(f, 'timber', (f.L - 0.3, z1 + 0.05), (m, z1 + sl * m - 0.3), 0.18, -0.05, 0.105)
            hwin(f, m + (0.0 if kind != 'timber' else 1.0), z1 + 0.55, 0.75, 1.0)
            f.build(role, [(ua, -0.25), (ub, -0.25), (ub, z1 - 0.05), (m, ridge - 0.15), (ua, z1 - 0.05)], 0.5)
        else:
            f.build(role, quad(ua, -0.25, ub, z1 - 0.05), 0.5)
    over, og = 0.45, 0.4
    hyp = math.hypot(1.0, sl)
    nc = max(6, round((span / 2 + over) * hyp / 0.42))
    ze = z1 - over * sl
    tv = 0.25 * hyp
    F0 = faces[0] if not gable_street else faces[3]
    L0 = F0.L
    if not gable_street:
        prof = coursed_profile(over, -dep - over, ze, -dep / 2, ridge, nc, 0.05 * hyp) + [(-dep - over, ze - tv), (-dep / 2, ridge - tv), (over, ze - tv)]
        F0.run('tile', prof, -og, L0 + og)
        F0.run('ridge', [(-dep / 2 - 0.2, ridge - 0.12), (-dep / 2 + 0.2, ridge - 0.12), (-dep / 2 + 0.2, ridge + 0.1), (-dep / 2, ridge + 0.24),
                         (-dep / 2 - 0.2, ridge + 0.1)], -og, L0 + og)
        ch = (F0.xy(L0 * rng.choice((0.25, 0.72)), -dep / 2 - 0.4))
    else:
        prof = coursed_profile(over, -w - over, ze, -w / 2, ridge, nc, 0.05 * hyp) + [(-w - over, ze - tv), (-w / 2, ridge - tv), (over, ze - tv)]
        front_end = L0 - 0.2 if kind == 'brick' else L0 + og
        F0.run('tile', prof, -og, front_end)
        F0.run('ridge', [(-w / 2 - 0.2, ridge - 0.12), (-w / 2 + 0.2, ridge - 0.12), (-w / 2 + 0.2, ridge + 0.1), (-w / 2, ridge + 0.24),
                         (-w / 2 - 0.2, ridge + 0.1)], -og, front_end)
        ch = F0.xy(L0 * 0.35, -w / 2 - 0.4)
    K.turned_box('brick', ch[0], ch[1], 0.9, 0.7, ridge - 1.6, ridge + 1.3, math.atan2(uy, ux))
    K.turned_box('mould', ch[0], ch[1], 1.1, 0.9, ridge + 1.3, ridge + 1.5, math.atan2(uy, ux))
    if dormer and not gable_street:
        f = faces[0]
        dw, dd = 1.9, 1.1
        zd = z1 + dd * sl
        dh = min(1.6, ridge - 0.3 - zd - dw / 2 * 0.9)
        um = f.L / 2
        D = Face(*f.xy(um - dw / 2, -dd), *f.xy(um + dw / 2, -dd))
        hwin(D, dw / 2, zd + 0.22, 1.0, dh - 0.45)
        D.build(wall if kind != 'brick' else 'brick', [(-0.03, zd - 1.4), (dw + 0.03, zd - 1.4), (dw + 0.03, zd + dh), (dw / 2, zd + dh + dw / 2 * 0.9 - 0.1),
                                                      (-0.03, zd + dh)], 0.25)
        depth = min(2.4, dep / 2 - dd - 0.1)
        for Fs in (Face(*f.xy(um - dw / 2, -dd - depth), *f.xy(um - dw / 2, -dd)), Face(*f.xy(um + dw / 2, -dd), *f.xy(um + dw / 2, -dd - depth))):
            Fs.build(wall if kind != 'brick' else 'brick', quad(0.06, zd - 1.4, depth - 0.06, zd + dh), 0.2)
        Fl = Face(*f.xy(um - dw / 2, -dd - depth), *f.xy(um - dw / 2, -dd))
        zt = zd + dh
        Fl.run('tile', coursed_profile(0.25, -dw - 0.25, zt - 0.225, -dw / 2, zt + dw / 2 * 0.9, 3, 0.07)
               + [(-dw - 0.25, zt - 0.5), (-dw / 2, zt + dw / 2 * 0.9 - 0.3), (0.25, zt - 0.5)], 0.0, depth + 0.3)
        Fl.run('ridge', [(-dw / 2 - 0.12, zt + dw / 2 * 0.9 - 0.08), (-dw / 2 + 0.12, zt + dw / 2 * 0.9 - 0.08), (-dw / 2, zt + dw / 2 * 0.9 + 0.14)], 0.0, depth + 0.3)


house(-24.0, 37.5, 8.6, 8.0, 2, 'plaster', 'p2', 'd2', 1, dormer=True)
house(-44.0, 37.0, 8.0, 9.0, 2, 'brick', 'brick', 'd1', 2, gable_street=True)
house(-64.5, 37.5, 8.2, 7.5, 2, 'timber', 'p1', 'd0', 4)
house(-95.0, 38.0, 9.0, 6.0, 2, 'plaster', 'p3', 'd1', 5)
house(-110.0, 38.5, 8.6, 6.0, 1, 'timber', 'p4', 'd2', 6)
house(-125.0, 38.0, 8.0, 6.5, 2, 'brick', 'brick', 'd0', 7, gable_street=True)
house(145.0, 41.0, 8.0, 5.5, 2, 'timber', 'p2', 'd1', 8)
house(42.0, 38.0, 8.4, 6.5, 2, 'plaster', 'p0', 'd2', 9)

# ------------------------------------------------------------------ lamps and people on the square
for x, y in ((-46.0, -7.5), (-46.0, 7.5), (-28.0, -27.0), (-6.0, -24.0), (3.5, -34.0), (21.0, -29.0), (-17.0, -30.5)):
    K.lamp(x, y, 4.2)
SPOTS = [(-45.0, -2.5), (-46.5, 1.0), (-44.0, 3.5), (-47.5, -5.5), (-43.5, -1.0), (-36.0, -16.5), (-30.0, -25.0), (-24.5, -26.5), (-17.0, -22.0),
         (-12.0, -20.5), (-9.5, -19.5), (-4.0, -27.0), (0.5, -31.0), (2.5, -38.5), (8.0, -30.5), (11.5, -31.5), (14.0, -30.8), (16.5, -29.8),
         (22.0, -21.0), (26.0, -16.0), (-20.0, -33.0), (-8.0, -35.5), (6.0, -40.5), (-38.0, -19.0)]
K.people([(x, y) for x, y in SPOTS], PL.people_scale(1.5), seed=1170)

K.build(ROLES, 'rk')
R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world


# ------------------------------------------------------------------ groups of lime trees
def avoid(x, y, r):
    px, py = to_plan(x, y)
    rr = r / S
    return near(px, py, rr + 1.5) or any(math.hypot(px - hx, py - hy) < hr + rr for hx, hy, hr in HOUSE_SPOTS)


for k, (gx, gy, gr) in enumerate(GROVES):
    tx, ty = to_tile(gx, gy)
    wood(None, (tx, ty, gr * S), kind='broadleaf', size=0.075, density=2.2, cap=8, seed=31 + 7 * k, edge=0.08, gaps=0.05, avoid=avoid)

render('roskilde')
