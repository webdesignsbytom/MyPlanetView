# Burgos Cathedral in the high-quality look (hq.py, parts.py), laid out in metres and drawn alone and big, every
# window and door a real opening cut through its wall: the west front over the Plaza de Santa María, its three
# portals in deep stepped orders with jamb shafts, doors and tympanum; the balustrade over them; the rose window in
# its square frame, its six-pointed star of interlaced triangles standing as real tracery in front of the glass;
# the gallery of eight kings standing in their arches; the openwork band of "Pulchra es" with the Virgin over it;
# the two towers with their stepped corner buttresses, tall traceried windows and belfry openings, the openwork
# parapets and pinnacles round their tops, and Juan de Colonia's two openwork spires, each face pierced in tiers of
# lancets and quatrefoils between crocketed ribs and rings; the nave and its aisles with clerestory, buttress
# piers, pinnacles and flying buttresses; the transept with the Sarmental front (its sculpted portal up its stair,
# the trumeau, the apostles on the lintel, the figures in the archivolts, the rose and the corner turrets); the
# octagonal cimborrio over the crossing ringed by turrets and pinnacles; the choir, the apse and the ambulatory;
# the Constable's Chapel at the east end with its pinnacled buttresses, tall three-light windows, heraldic
# shields and its own openwork crown; the two-storey cloister on the south with its traceried arcades round a
# garden; tiled roofs laid in courses with ridge and hip rolls; the paved squares round it, the terrace and steps
# before the west front, the Santa María fountain, trees on the hill behind, people.
# The statues are a scanned Madonna (UBICA.srl, CC BY 4.0, _sources/madonnina).
# Run: blender -b --factory-startup -P burgos-cathedral.py -- burgos-cathedral-1024.png 1024 burgos-cathedral.blend [samples]
import math, os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from mathutils.geometry import tessellate_polygon

setup()
BEFORE = set(bpy.data.objects)
S = 0.0237
PL = Plan(S, origin=(-2.0, 2.0))
K = Kit(PL)
THETA = math.radians(20.0)          # the whole cathedral turned so the west front and the south side face the camera
FL = 1.2                            # the floor of the west front over the plaza
rng = random.Random(1221)


# ------------------------------------------------------------------ materials
def top_pattern(mat, w, h, mortar, rot=0.0, nz=0.6, shade=(0.84, 0.83, 0.81, 1.0), strength=0.5):
    """Lays blocks w x h metres on the faces turned up (paving, roof tiles seen from above), the sides plain."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.0, 0.0, rot)
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = (1, 1, 1, 1)
    br.inputs['Color2'].default_value = shade
    br.inputs['Mortar'].default_value = lin(mortar)
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.06 * S
    br.inputs['Brick Width'].default_value = w * S
    br.inputs['Row Height'].default_value = h * S
    l.new(mp.outputs['Vector'], br.inputs['Vector'])
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs['Vector'])
    ab = n.new('ShaderNodeMath')
    ab.operation = 'ABSOLUTE'
    l.new(sep.outputs['Z'], ab.inputs[0])
    gt = n.new('ShaderNodeMath')
    gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = nz
    l.new(ab.outputs[0], gt.inputs[0])
    pick = n.new('ShaderNodeMix')
    pick.data_type = 'RGBA'
    pick.inputs['A'].default_value = (1, 1, 1, 1)
    l.new(gt.outputs[0], pick.inputs['Factor'])
    l.new(br.outputs['Color'], pick.inputs['B'])
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    base = bsdf.inputs['Base Color']
    if base.links:
        l.new(base.links[0].from_socket, mul.inputs['A'])
    else:
        mul.inputs['A'].default_value = base.default_value
    l.new(pick.outputs['Result'], mul.inputs['B'])
    l.new(mul.outputs['Result'], base)
    hm = n.new('ShaderNodeMath')
    hm.operation = 'MULTIPLY'
    l.new(br.outputs['Fac'], hm.inputs[0])
    l.new(gt.outputs[0], hm.inputs[1])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = strength
    bump.inputs['Distance'].default_value = 0.0015
    l.new(hm.outputs[0], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


WALL = cavity(ashlar('bgAshlar', '#e7dcbf', '#d3c7a8', '#ded3b5', 1.3, 0.6, S), 0.015, 0.45)
PIER = cavity(ashlar('bgPier', '#ddd2b2', '#cbbf9f', '#d4c8a8', 1.1, 0.55, S), 0.015, 0.45)
TRIM = cavity(material('bgTrim', '#f0e8cf', 0.7, vary='#e3d9bd', vary_scale=1.0 / S, bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.015, 0.5)
REVEAL = cavity(material('bgReveal', '#c9bc9b', 0.85, vary='#bcae8d', vary_scale=1.0 / S), 0.015, 0.5)
GLASS = material('bgGlass', '#34404f', 0.3, vary='#3d4a5a', vary_scale=1.0 / (2.0 * S))
SHADE = material('bgShade', '#5b5244', 0.95)
DOOR = material('bgDoor', '#5d3d27', 0.7, vary='#4c3121', vary_scale=1.0 / (0.3 * S))
ROOF = cavity(top_pattern(material('bgRoof', '#b8735a', 0.75, vary='#a5624b', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.2 * S)),
                          0.42, 0.34, '#7d4a37', shade=(0.88, 0.86, 0.84, 1.0), strength=0.6), 0.015, 0.6)
RIDGE = cavity(material('bgRidge', '#bd7c62', 0.75, vary='#b37259', vary_scale=1.0 / S), 0.015, 0.6)
STATUE = material('bgStatue', '#ece3c9', 0.72, vary='#ddd3b6', vary_scale=1.0 / (0.3 * S))
FLAGS = top_pattern(material('bgFlags', '#b2aa9b', 0.82, vary='#a59d8e', vary_scale=1.0 / (6.0 * S), bump=0.1, bump_scale=1.0 / (0.3 * S)),
                    1.1, 0.8, '#7f786d', rot=-THETA, shade=(0.9, 0.88, 0.86, 1.0))
TERRACE = top_pattern(material('bgTerrace', '#cfc4aa', 0.8, vary='#c2b69b', vary_scale=1.0 / (4.0 * S)), 0.9, 0.9, '#9a907c')
LAWN = material('bgLawn', '#6aa646', 0.85, vary='#5e9a3d', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.2 * S))
WATER = material('bgWater', '#4f86a8', 0.2, vary='#5b94b5', vary_scale=1.0 / S)
bpy.data.objects['turf'].data.materials[0] = FLAGS
ROLES = {'stone': WALL, 'pier': PIER, 'trim': TRIM, 'reveal': REVEAL, 'glass': GLASS, 'shade': SHADE, 'door': DOOR, 'iron': M['iron'],
         'roof': ROOF, 'ridge': RIDGE, 'terrace': TERRACE, 'lawn': LAWN, 'water': WATER, 'trunk': M['trunk']}
WB = bmesh.new()                    # the walls with their openings cut through, the openings' sides in the reveal's colour
LEAF = []
STATUES = []                        # (x, y, z, height, facing) in metres


# ------------------------------------------------------------------ shapes
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def circle(r, n=24, a0=0.0):
    return [(r * math.cos(a0 + 2 * math.pi * k / n), r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def quatrefoil(r, n=32):
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        rr = r * (0.76 + 0.24 * math.cos(4 * t))
        pts.append((rr * math.cos(t), rr * math.sin(t)))
    return pts


def poly(cx, cy, r, n=8, a0=math.pi / 8):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def band(wo, ho, wi, hi, shape, foot=-0.06):
    """An arch's band between two openings, its feet sunk a little below the sill."""
    return [(a, foot if b < 1e-6 else b) for a, b in K.arch_band(wo, ho, wi, hi, shape)]


def turn_tan(p, q, r):
    """The mitre at q, as the tangent of half the turn from p-q to q-r (left turns positive)."""
    ax, ay, bx, by = q[0] - p[0], q[1] - p[1], r[0] - q[0], r[1] - q[1]
    return math.tan(math.atan2(ax * by - ay * bx, ax * bx + ay * by) / 2)


def plate(bm, F, outer, holes, d0, d1, back_outer=None, reveal=False):
    """A slab from depth d0 to d1 in the frame F(u, z, d) -> plan (x, y, z): its outline `outer` (back face
    `back_outer`, for mitred ends) cut right through by `holes`, the holes' sides given the second material."""
    loops = [outer] + list(holes)
    bloops = [back_outer or outer] + list(holes)

    def tess(lps):
        return tessellate_polygon([[Vector((u, z, 0.0)) for u, z in lp] for lp in lps])

    fv = [bm.verts.new(PL.p(*F(u, z, d1))) for lp in loops for u, z in lp]
    bv = [bm.verts.new(PL.p(*F(u, z, d0))) for lp in bloops for u, z in lp]
    for a, b, c in tess(loops):
        if len({a, b, c}) == 3:
            bm.faces.new((fv[a], fv[b], fv[c]))
    for a, b, c in tess(bloops):
        if len({a, b, c}) == 3:
            bm.faces.new((bv[c], bv[b], bv[a]))
    off = 0
    for li, lp in enumerate(loops):
        n = len(lp)
        for k in range(n):
            j = (k + 1) % n
            f = bm.faces.new((fv[off + j], fv[off + k], bv[off + k], bv[off + j]))
            if li and reveal:
                f.material_index = 1
        off += n


def beam(role, a, b, w):
    A, B = PL.p(*a), PL.p(*b)
    d = B - A
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=Matrix.Translation((A + B) / 2) @ rot @ Matrix.Diagonal((w * S, w * S, d.length, 1.0)))


class Face:
    """A wall's face from (ax, ay) to (bx, by), its outward normal to the right: u metres along it, z up, d out."""

    def __init__(self, ax, ay, bx, by):
        self.ax, self.ay = ax, ay
        self.L = math.hypot(bx - ax, by - ay)
        self.ux, self.uy = (bx - ax) / self.L, (by - ay) / self.L
        self.nx, self.ny = self.uy, -self.ux
        self.holes = []

    def xy(self, u, d=0.0):
        return self.ax + self.ux * u + self.nx * d, self.ay + self.uy * u + self.ny * d

    def F(self, u, z, d):
        x, y = self.xy(u, d)
        return (x, y, z)

    def prism(self, role, pts, d0, d1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u, z, d1))) for u, z in pts], [bm.verts.new(PL.p(*self.F(u, z, d0))) for u, z in pts])

    def blob(self, role, u, z, d, r, squat=1.0):
        x, y = self.xy(u, d)
        K.blob(role, x, y, z, r, squat)

    def build(self, z0, z1, t, ta=0.0, tb=0.0, outline=None):
        """The wall itself, t thick, its openings cut through; its ends mitred by ta, tb (tangents of half the turns)."""
        outer = outline or quad(0.0, z0, self.L, z1)
        span = self.L - t * ta - t * tb
        back = [(t * ta + u * span / self.L, z) for u, z in outer]
        plate(WB, self.F, outer, self.holes, -t, 0.0, back_outer=back, reveal=True)


def ring_faces(pts):
    n = len(pts)
    return [Face(*pts[k], *pts[(k + 1) % n]) for k in range(n)]


def ring(f, role, uc, zc, ro, ri, d0, d1, n=28):
    """A ring of tracery standing from d0 to d1."""
    bm = K.bm(role)
    rows = [[bm.verts.new(PL.p(*f.F(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n), d))) for k in range(n)]
            for r, d in ((ro, d1), (ri, d1), (ri, d0), (ro, d0))]
    for a, b in zip(rows, rows[1:] + rows[:1]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def strut(f, role, u0, z0, u1, z1, w, d0, d1):
    """A straight bar of tracery from (u0, z0) to (u1, z1) on a face."""
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * w / 2, (u1 - u0) / L * w / 2
    f.prism(role, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)], d0, d1)


# ------------------------------------------------------------------ openings, all cut through their walls
def splay(f, u, z, sizes, shape, dstep, dback):
    """The orders of a jamb stepping in from the wall's face, each a band round the next; returns the innermost face's depth."""
    n = len(sizes) - 1
    for k in range(n, 0, -1):
        dfront = -dstep * (n - k + 1)
        (wo, ho), (wi, hi) = sizes[k], sizes[k - 1]
        f.prism('trim' if (n - k) % 2 == 0 else 'reveal', put(band(wo + 0.1, ho + 0.05, wi, hi, shape), u, z), dback, dfront)
    return -dstep * n


def pane(f, u, z, w, h, shape, d, role='glass', grow=0.06):
    f.prism(role, put(offset_outline(window_outline(w, h, shape), grow), u, z), d - 0.1, d)


def tracery(f, u, z, w, h, lights, d0, d1, m=0.13):
    """Mullions rising into a pointed arch over each light, an oculus in the head over them."""
    if lights < 2:
        return
    wl = w / lights
    spring = h - 0.62 * w
    hs = spring + 0.62 * wl
    for i in range(lights):
        f.prism('trim', put(band(wl, hs, wl - 2 * m, hs - m, 'pointed'), u - w / 2 + wl * (i + 0.5), z), d0, d1)
    room = h - hs
    r = min(0.3 * w, room * 0.42)
    if r > 0.2:
        ring(f, 'trim', u, z + hs + r * 0.95, r, r - m, d0, d1, n=20)


def frame(f, u, z, wo, ho, shape='pointed', out=0.3, wid=0.32, role='trim'):
    f.prism(role, put(band(wo + 2 * wid, ho + wid, wo + 0.06, ho + 0.03, shape, foot=-0.04), u, z), -0.1, out)


def sill(f, u, z, wo, out=0.38, role='trim'):
    f.prism(role, quad(u - wo / 2 - 0.4, z - 0.42, u + wo / 2 + 0.4, z - 0.04), -0.1, out)


def gothic(f, u, z, w, h, lights=2, orders=2, step=0.25, dstep=0.28, back='glass', hood=True, has_sill=True):
    """A Gothic window cut through its wall: its jambs stepping in by orders, the glass set back behind them,
    mullions and tracery standing in front of the glass, a moulded frame and a sill on the wall's face."""
    sizes = [(w + 2 * step * k, h + step * k) for k in range(orders + 1)]
    wo, ho = sizes[-1]
    f.holes.append(put(window_outline(wo, ho, 'pointed'), u, z))
    d_in = -dstep * orders
    dg = d_in - 0.3
    splay(f, u, z, sizes, 'pointed', dstep, dg - 0.2)
    if back:
        pane(f, u, z, w, h, 'pointed', dg, back)
    tracery(f, u, z, w, h, lights, dg - 0.03, d_in - 0.07)
    if hood:
        frame(f, u, z, wo, ho)
    if has_sill:
        sill(f, u, z, wo)


def blind(f, u, z, w, h, depth=0.45, shape='pointed'):
    """A blind arch: an opening cut a little way into the wall, its back the wall's stone."""
    f.holes.append(put(window_outline(w, h, shape), u, z))
    pane(f, u, z, w, h, shape, -depth, 'reveal', grow=0.08)


def statue_at(f, u, z, d, h):
    x, y = f.xy(u, d)
    STATUES.append((x, y, z, h, math.atan2(f.ny, f.nx)))


def shaft(f, role, u, d, z0, z1, r):
    """A jamb shaft (a colonnette) with its base and capital."""
    for rr, a, b in ((r, z0, z1), (r * 1.45, z0, z0 + 0.3), (r * 1.6, z1 - 0.32, z1)):
        K.solid(role, [f.xy(u + rr * math.cos(2 * math.pi * k / 8), d + rr * math.sin(2 * math.pi * k / 8)) for k in range(8)], a, b)


def portal(f, u, z, w, h, orders=4, step=0.42, dstep=0.4, tymp=True, trumeau=False, rich=False, jamb_statues=0):
    """A doorway cut deep into its wall: its orders of arches stepping in, a shaft in each step, the door far
    back; with `tymp` a lintel and a tympanum over the door, with `rich` its sculpture: Christ in his mandorla
    and the evangelists, the apostles on the lintel, figures up the archivolts; a trumeau with its statue."""
    sizes = [(w + 2 * step * k, h + 1.1 * step * k) for k in range(orders + 1)]
    wo, ho = sizes[-1]
    f.holes.append(put(window_outline(wo, ho, 'pointed'), u, z))
    d_in = -dstep * orders
    dt = d_in - 0.25
    dd = dt - 0.45
    splay(f, u, z, sizes, 'pointed', dstep, dd - 0.35)
    for k in range(1, orders + 1):
        wi, hi = sizes[k - 1]
        dfront = -dstep * (orders - k + 1)
        if not (jamb_statues and k > orders - jamb_statues):
            for s in (-1, 1):
                shaft(f, 'trim', u + s * wi / 2, dfront, z, z + hi - 0.62 * wi, 0.15)
        if rich and k > 1:
            for j in range(1, 8):
                t = j / 8
                arc = window_outline(wi + step, hi + step * 0.55, 'pointed')[2:]
                a = t * (len(arc) - 1)
                i0 = min(int(a), len(arc) - 2)
                fr = a - i0
                qu = arc[i0][0] + (arc[i0 + 1][0] - arc[i0][0]) * fr
                qz = arc[i0][1] + (arc[i0 + 1][1] - arc[i0][1]) * fr
                f.blob('trim', u + qu, z + qz, dfront + 0.1, 0.2, 1.6)
        if jamb_statues and k > orders - jamb_statues:
            for s in (-1, 1):
                us = u + s * (sizes[k][0] + sizes[k - 1][0]) / 4
                statue_at(f, us, z + 0.9, dfront + 0.22, 1.9)
                K.solid('trim', [f.xy(us + a, dfront + b) for a, b in quad(-0.3, -0.1, 0.3, 0.5)], z, z + 0.9)
    spring = h - 0.62 * w
    if tymp:
        lint = spring - 0.1
        head = window_outline(w + 0.1, h + 0.06, 'pointed')
        f.prism('trim', put([(-(w + 0.1) / 2, lint), ((w + 0.1) / 2, lint)] + head[2:], u, z), dt - 0.3, dt)
        f.prism('reveal', quad(u - w / 2 - 0.05, z + lint - 0.85, u + w / 2 + 0.05, z + lint), dt - 0.3, dt + 0.14)
        door_top = lint - 0.83
        if rich:
            ell = [(0.62 * math.cos(2 * math.pi * k / 20), 1.0 * math.sin(2 * math.pi * k / 20)) for k in range(20)]
            zc = lint + (h - lint) * 0.42
            f.prism('trim', put(ell, u, z + zc), dt - 0.05, dt + 0.12)
            f.blob('trim', u, z + zc + 0.2, dt + 0.22, 0.32, 1.7)
            for s in (-1, 1):
                for a, b in ((1.05, 0.25), (0.78, 1.25)):
                    f.blob('trim', u + s * a, z + lint + b + 0.25, dt + 0.15, 0.26, 1.5)
            for j in range(12):
                f.blob('trim', u - w / 2 + 0.3 + (w - 0.6) * j / 11, z + lint - 0.42, dt + 0.24, 0.13, 2.2)
    else:
        door_top = h
    door = put(offset_outline(quad(-w / 2, 0.0, w / 2, door_top) if tymp else window_outline(w, h, 'pointed'), 0.05), u, z)
    f.prism('door', door, dd - 0.15, dd)
    top = door_top if tymp else spring
    for a in (-0.25 * w, 0.25 * w):
        for b in (0.22, 0.55, 0.85):
            f.prism('iron', quad(u + a - 0.32 * w * 0.5, z + top * b, u + a + 0.32 * w * 0.5, z + top * b + 0.12), dd - 0.05, dd + 0.05)
    if trumeau:
        f.prism('trim', quad(u - 0.32, z - 0.06, u + 0.32, z + door_top + 0.03), dd - 0.1, dt + 0.04)
        K.solid('trim', [f.xy(u + a, b) for a, b in quad(-0.42, dt - 0.1, 0.42, dt + 0.45)], z + 2.4, z + 2.75)
        statue_at(f, u, z + 2.75, dt + 0.18, 1.9)


def rose_star(f, u, zc, r):
    """Burgos's west rose: two interlaced triangles making a six-pointed star, a rosette in the hexagon, a ring in each point."""
    sizes = [r, r + 0.3, r + 0.6]
    f.holes.append(put(circle(sizes[-1], 40), u, zc))
    for k, (ro, ri) in enumerate(((sizes[2] + 0.06, sizes[1]), (sizes[1] + 0.03, sizes[0]))):
        ring(f, 'trim' if k == 0 else 'reveal', u, zc, ro, ri, -1.1, -0.3 * (k + 1), n=40)
    dg = -0.9
    f.prism('glass', put(circle(r + 0.06, 40), u, zc), dg - 0.1, dg)
    d0, d1 = dg - 0.03, -0.66
    tips = [(u + (r - 0.05) * math.cos(math.radians(90 + 60 * k)), zc + (r - 0.05) * math.sin(math.radians(90 + 60 * k))) for k in range(6)]
    for k in range(6):
        a, b = tips[k], tips[(k + 2) % 6]
        strut(f, 'trim', a[0], a[1], b[0], b[1], 0.3, d0, d1)
    ring(f, 'trim', u, zc, r * 0.4, r * 0.4 - 0.16, d0, d1, n=24)
    ring(f, 'trim', u, zc, 0.38, 0.22, d0, d1 + 0.04, n=16)
    for k in range(6):
        a = math.radians(90 + 60 * k)
        strut(f, 'trim', u + 0.3 * math.cos(a), zc + 0.3 * math.sin(a), u + (r * 0.4 - 0.08) * math.cos(a), zc + (r * 0.4 - 0.08) * math.sin(a), 0.1, d0, d1 - 0.04)
        ring(f, 'trim', u + r * 0.72 * math.cos(a), zc + r * 0.72 * math.sin(a), r * 0.13, r * 0.13 - 0.1, d0, d1 - 0.02, n=14)
        a2 = a + math.radians(30)
        ring(f, 'trim', u + r * 0.8 * math.cos(a2), zc + r * 0.8 * math.sin(a2), r * 0.11, r * 0.11 - 0.09, d0, d1 - 0.02, n=14)
    ring(f, 'trim', u, zc, sizes[2] + 0.42, sizes[2] + 0.04, -0.1, 0.26, n=40)


def rose_wheel(f, u, zc, r, spokes=12):
    """A wheel rose: spokes from a ring round the middle to the rim, a ring of little roundels at their ends."""
    sizes = [r, r + 0.28, r + 0.56]
    f.holes.append(put(circle(sizes[-1], 40), u, zc))
    for k, (ro, ri) in enumerate(((sizes[2] + 0.06, sizes[1]), (sizes[1] + 0.03, sizes[0]))):
        ring(f, 'trim' if k == 0 else 'reveal', u, zc, ro, ri, -1.1, -0.28 * (k + 1), n=40)
    dg = -0.85
    f.prism('glass', put(circle(r + 0.06, 40), u, zc), dg - 0.1, dg)
    d0, d1 = dg - 0.03, -0.62
    ring(f, 'trim', u, zc, r * 0.3, r * 0.3 - 0.15, d0, d1, n=24)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        strut(f, 'trim', u + r * 0.28 * math.cos(a), zc + r * 0.28 * math.sin(a), u + (r - 0.02) * math.cos(a), zc + (r - 0.02) * math.sin(a), 0.16, d0, d1)
        a2 = a + math.pi / spokes
        ring(f, 'trim', u + r * 0.8 * math.cos(a2), zc + r * 0.8 * math.sin(a2), r * 0.15, r * 0.15 - 0.1, d0, d1 - 0.02, n=14)
    ring(f, 'trim', u, zc, sizes[2] + 0.4, sizes[2] + 0.04, -0.1, 0.26, n=40)


def openwork(pts, z, h=1.3, t=0.3, closed=False, kind='quatre', role='trim', lift=0.0):
    """A pierced parapet along a line of points (its face to the right of each step), mitred at its corners: a
    band cut through with quatrefoils, arches or letters under a moulded coping."""
    n = len(pts)
    hb = h - 0.26
    for k in range(n if closed else n - 1):
        a, b = pts[k], pts[(k + 1) % n]
        f = Face(*a, *b)
        ta = turn_tan(pts[k - 1], a, b) if (closed or k > 0) else 0.0
        tb = turn_tan(a, b, pts[(k + 2) % n]) if (closed or k < n - 2) else 0.0
        m0, m1 = t * abs(ta) + 0.18, t * abs(tb) + 0.18
        holes = []
        if kind == 'letters':
            cnt = max(1, int((f.L - m0 - m1) / 0.5))
            pitch = (f.L - m0 - m1) / cnt
            for j in range(cnt):
                uc = m0 + pitch * (j + 0.5)
                holes.append(put(window_outline(pitch * (0.4 if j % 3 else 0.55), hb * 0.5, 'round' if j % 2 else 'rect'), uc, z + hb * 0.1))
                if j % 2 == 0:
                    holes.append(put(quatrefoil(min(pitch * 0.4, hb * 0.14)), uc + pitch * 0.5, z + hb * 0.8))
        else:
            cnt = max(1, int((f.L - m0 - m1) / (hb * 0.95)))
            pitch = (f.L - m0 - m1) / cnt
            for j in range(cnt):
                uc = m0 + pitch * (j + 0.5)
                if kind == 'quatre':
                    holes.append(put(quatrefoil(min(pitch, hb) * 0.38), uc, z + hb / 2))
                else:
                    holes.append(put(window_outline(pitch * 0.56, hb * 0.72, 'pointed'), uc, z + hb * 0.13))
        span = f.L - t * ta - t * tb
        plate(K.bm(role), f.F, quad(0.0, z, f.L, z + hb), holes, -t, 0.0, back_outer=quad(t * ta, z, t * ta + span, z + hb))
        e0, e1, c0, c1 = 0.08 * ta, 0.08 * tb, (t + 0.08) * ta, (t + 0.08) * tb
        top = z + h + (lift * (k % 2))
        plate(K.bm(role), f.F, quad(-e0, z + hb - 0.02, f.L + e1, top), [], -t - 0.08, 0.08, back_outer=quad(c0, z + hb - 0.02, f.L - c1, top))


def spirelet(cx, cy, z0, r, h, n=8, a0=math.pi / 8, role='trim'):
    """A crocketed spirelet: faceted, crockets up every arris, a moulded band, a finial."""
    bm = K.bm(role)
    base = [bm.verts.new(PL.p(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n), z0)) for k in range(n)]
    tip = bm.verts.new(PL.p(cx, cy, z0 + h))
    for k in range(n):
        bm.faces.new((base[k], base[(k + 1) % n], tip))
    bm.faces.new(list(reversed(base)))
    K.solid(role, poly(cx, cy, r * 0.68 + 0.12, n, a0), z0 + h * 0.3 - 0.14, z0 + h * 0.3 + 0.14)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        for t in (0.15, 0.32, 0.5, 0.67, 0.82):
            rr = r * (1 - t) + 0.06
            K.blob(role, cx + rr * math.cos(a), cy + rr * math.sin(a), z0 + h * t, max(0.12, r * 0.19 * (1.1 - t * 0.5)))
    K.blob(role, cx, cy, z0 + h + max(0.2, r * 0.22), max(0.18, r * 0.26), 1.6)


def turret(cx, cy, r, z0, z1, rings=(), cap=6.0, panels=()):
    """An octagonal turret: its moulded rings, blind panels on its faces, a crocketed spirelet on top."""
    K.solid('pier', poly(cx, cy, r), z0, z1)
    for zr in rings:
        K.solid('trim', poly(cx, cy, r + 0.25), zr - 0.22, zr + 0.22)
    rf = r * math.cos(math.pi / 8)
    pw = 2 * r * math.sin(math.pi / 8) - 0.34
    for pz, ph in panels:
        for k in range(8):
            a = k * math.pi / 4
            f = Face(cx + rf * math.cos(a) + 0.5 * math.sin(a), cy + rf * math.sin(a) - 0.5 * math.cos(a),
                     cx + rf * math.cos(a) - 0.5 * math.sin(a), cy + rf * math.sin(a) + 0.5 * math.cos(a))
            f.prism('trim', put(band(pw + 0.26, ph + 0.13, pw, ph, 'pointed', foot=-0.12), 0.5, pz), -0.1, 0.16)
    K.solid('trim', poly(cx, cy, r + 0.3), z1 - 0.05, z1 + 0.35)
    spirelet(cx, cy, z1 + 0.35, r + 0.08, cap)


def basin(cx, cy, ro, ri, h, wz):
    """An octagonal basin: its rim of eight stones, the water standing in it."""
    po, pi_ = poly(cx, cy, ro), poly(cx, cy, ri)
    for k in range(8):
        j = (k + 1) % 8
        K.solid('trim', [po[k], po[j], pi_[j], pi_[k]], -0.2, h)
    K.solid('water', poly(cx, cy, ri + 0.03), -0.2, wz)


def deck(pts, z, t=0.25, role='stone'):
    K.solid(role, pts, z - t, z)


def coursed_lean(y0, z0, y1, z1, courses, lip, t):
    """A lean-to roof's end profile, from its eaves (y0, z0) up to the wall (y1, z1), stepped in courses of tiles, t thick."""
    pts = [(y0, z0 - t), (y0, z0)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        pts.append((y0 + (y1 - y0) * t0, z0 + (z1 - z0) * t0 + lip))
        pts.append((y0 + (y1 - y0) * t1, z0 + (z1 - z0) * t1))
    return pts + [(y1, z1 - t)]


def fan_roof(pts, apex, z, t=0.3, rolls=True, closed=True):
    """A tiled roof from a polygon's eaves at z up to an apex, hip rolls up its corners."""
    bm = K.bm('roof')
    top = [bm.verts.new(PL.p(x, y, z)) for x, y in pts]
    low = [bm.verts.new(PL.p(x, y, z - t)) for x, y in pts]
    tip = bm.verts.new(PL.p(*apex))
    n = len(pts)
    for k in range(n if closed else n - 1):
        j = (k + 1) % n
        bm.faces.new((top[k], top[j], tip))
        bm.faces.new((low[j], low[k], top[k], top[j]))
    if not closed:
        bm.faces.new((top[-1], top[0], tip))
        bm.faces.new((low[0], low[-1], top[-1], top[0]))
    bm.faces.new(list(reversed(low)))
    if rolls:
        for k, (x, y) in enumerate(pts):
            if closed or 0 < k < n - 1:
                beam('ridge', (x, y, z + 0.1), (apex[0], apex[1], apex[2] + 0.05), 0.3)


def pier(x, y, ny, top, pin=8.0, depth=2.8, w=1.6):
    """A buttress pier against an aisle wall facing ±y, stepping in, a crocketed pinnacle on its head."""
    K.side_prism('pier', x, y, 0.0, ny, w, [(-0.3, -0.3), (depth, -0.3), (depth, 1.5), (depth - 0.3, 2.0), (depth - 0.3, top * 0.5), (depth - 0.8, top * 0.5 + 0.7),
                                           (depth - 0.8, top), (-0.3, top)])
    K.side_prism('trim', x, y, 0.0, ny, w + 0.2, [(depth - 0.8, top - 0.05), (depth - 0.5, top - 0.05), (depth - 0.5, top + 0.3), (-0.3, top + 0.3), (-0.3, top - 0.05)])
    K.pinnacle(x, y + ny * (depth - 0.8) * 0.55, top + 0.3, pin, 1.25, shaft='pier', top='trim', crockets='trim')


# ================================================================== the west towers and their spires
WX, TE = -50.0, -39.5                    # the towers' west and east faces
TI, TO = 5.6, 15.6                       # a tower's inner and outer sides, from the axis
TT = 56.0                                # the towers' tops
SPIRE0, SPIRE1, SR = 57.8, 84.0, 4.0     # the spires' foot, tip and radius


def openwork_spire(cx, cy, z0, z1, r0):
    """Juan de Colonia's openwork spire: eight faces pierced through in tiers of lancets and quatrefoils, crocketed
    ribs up the arrises, moulded rings between the tiers, a finial and cross."""
    H = z1 - z0

    def rad(z):
        return r0 * (z1 - z) / H

    A = [math.pi / 8 + k * math.pi / 4 for k in range(8)]
    levels = [z0 + H * t for t in (0.0, 0.16, 0.31, 0.45, 0.58, 0.7, 0.81, 0.9)]
    bm = K.bm('trim')
    for i in range(len(levels) - 1):
        za, zb = levels[i], levels[i + 1]
        hg = zb - za
        wid = 2 * rad((za + zb) / 2) * math.sin(math.pi / 8)

        def ab(pts, u0, v0):
            return [(0.5 + (u0 + u) / wid, (v0 + v) / hg) for u, v in pts]

        holes = []
        if wid > 2.0:
            lw, lh = wid * 0.34, hg * 0.58
            for s in (-1, 1):
                holes.append(ab(window_outline(lw, lh, 'pointed'), s * wid * 0.21, hg * 0.08))
            rq = min(wid * 0.24, hg * 0.14)
            holes.append(ab(quatrefoil(rq), 0.0, hg * 0.66 + rq + 0.1))
        elif wid > 1.05:
            holes.append(ab(window_outline(wid * 0.52, hg * 0.56, 'pointed'), 0.0, hg * 0.08))
            rq = min(wid * 0.3, hg * 0.15)
            holes.append(ab(quatrefoil(rq), 0.0, hg * 0.64 + rq + 0.08))
        else:
            holes.append(ab(quatrefoil(min(wid * 0.36, hg * 0.3)), 0.0, hg * 0.5))
        for k in range(8):
            a0, a1 = A[k], A[(k + 1) % 8]

            def F(a, b, d, za=za, zb=zb, a0=a0, a1=a1):
                z = za + (zb - za) * b
                r = rad(z) + d
                x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
                x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
                return (x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, z)

            plate(bm, F, quad(0.05, 0.0, 0.95, 1.0), holes, -0.24, 0.0)
    for z in levels:
        ro, ri = rad(z) + 0.24, max(0.15, rad(z) - 0.5)
        for k in range(8):
            a0, a1 = A[k], A[(k + 1) % 8]
            K.solid('trim', [(cx + ro * math.cos(a0), cy + ro * math.sin(a0)), (cx + ro * math.cos(a1), cy + ro * math.sin(a1)),
                             (cx + ri * math.cos(a1), cy + ri * math.sin(a1)), (cx + ri * math.cos(a0), cy + ri * math.sin(a0))], z - 0.22, z + 0.22)
    for k in range(8):
        a = A[k]
        beam('trim', (cx + (r0 + 0.08) * math.cos(a), cy + (r0 + 0.08) * math.sin(a), z0), (cx, cy, z1 - 0.2), 0.5)
        for j in range(1, 17):
            t = j / 17.5
            z = z0 + H * t
            rr = rad(z) + 0.34
            K.blob('trim', cx + rr * math.cos(a), cy + rr * math.sin(a), z, 0.34 * (1.0 - 0.45 * t), 1.15)
    K.blob('trim', cx, cy, z1 + 0.3, 0.62, 1.5)
    beam('trim', (cx, cy, z1 + 0.5), (cx, cy, z1 + 3.2), 0.22)
    beam('trim', (cx - 0.8, cy, z1 + 2.4), (cx + 0.8, cy, z1 + 2.4), 0.2)


for side in (-1, 1):
    ya, yb = sorted((side * TI, side * TO))
    out_y = side * TO
    corners = [(WX, ya), (TE, ya), (TE, yb), (WX, yb)]
    fS, fE, fN, fW = ring_faces(corners)
    inner = fN if side < 0 else fS
    outer = fS if side < 0 else fN
    for f in (fS, fE, fN, fW):
        mid = f.L / 2
        if f is fW:
            portal(f, mid, FL, 3.0, 6.6, orders=3, step=0.4, dstep=0.38)
        if f is fW or f is outer:
            gothic(f, mid, 16.8, 2.7, 9.6, lights=2, orders=2)
        if f is outer:
            gothic(f, mid, 4.4, 2.2, 6.0, lights=2, orders=1)
        if f is not inner:
            gothic(f, mid, 31.0, 2.4, 6.4, lights=2, orders=2)
        for s in (-1, 1):
            gothic(f, mid + s * 2.3, 42.4, 1.5, 9.6, lights=2, orders=1, back='shade', has_sill=False)
    for f, (ta, tb) in zip((fS, fE, fN, fW), ((1.0, 1.0),) * 4):
        f.build(-0.3, TT, 1.6, ta, tb)
    ol = corners
    for zz in (13.8, 30.0, 41.4):
        K.string_course('trim', ol, zz, out=0.3, h=0.42)
    K.cornice('trim', ol, TT + 0.3, out=0.6, h=1.0)
    deck([(WX + 1.6, ya + 1.6), (TE - 1.6, ya + 1.6), (TE - 1.6, yb - 1.6), (WX + 1.6, yb - 1.6)], TT - 0.05)
    openwork(offset_outline(ol, 0.35), TT + 0.3, h=1.35, t=0.32, closed=True, lift=0.02)
    # the stepped corner buttresses up the west face and round the outer corner, pinnacles on their heads
    prof = [(-0.3, -0.3), (1.9, -0.3), (1.9, 13.4), (1.5, 14.3), (1.5, 29.6), (1.1, 30.5), (1.1, 53.6), (-0.3, 53.6)]
    for yy in (ya, yb):
        K.side_prism('pier', WX, yy + (0.7 if yy == ya else -0.7), -1.0, 0.0, 1.4, prof)
        K.pinnacle(WX - 0.55, yy + (0.7 if yy == ya else -0.7), 53.6, 12.0, 1.5, shaft='pier', top='trim', crockets='trim')
        for pz, ph in ((3.0, 9.0), (16.0, 12.0), (32.0, 18.0)):
            dd = 1.9 if pz < 14 else (1.5 if pz < 30 else 1.1)
            f = Face(WX - dd, yy + (0.7 if yy == ya else -0.7) + 0.5, WX - dd, yy + (0.7 if yy == ya else -0.7) - 0.5)
            f.prism('trim', put(band(0.95, ph + 0.13, 0.7, ph, 'pointed', foot=-0.1), 0.5, pz), -0.1, 0.14)
    for xx in (WX + 0.7, TE - 0.7):
        K.side_prism('pier', xx, out_y, 0.0, float(side), 1.4, prof)
        K.pinnacle(xx, out_y + side * 0.55, 53.6, 12.0, 1.5, shaft='pier', top='trim', crockets='trim')
    for xx, yy in ((TE - 0.7, side * TI + side * 0.7),):
        K.pinnacle(xx, yy, TT + 0.3, 9.0, 1.2, shaft='pier', top='trim', crockets='trim')
    for xx, yy in (((WX + TE) / 2, out_y - side * 0.2), (TE - 0.2, (ya + yb) / 2), ((WX + TE) / 2, side * TI + side * 0.2), (WX + 0.2, (ya + yb) / 2)):
        K.pinnacle(xx, yy, TT + 1.6, 4.0, 0.7, shaft='pier', top='trim', crockets='trim')
    cx, cy = (WX + TE) / 2, (ya + yb) / 2
    K.solid('trim', poly(cx, cy, SR + 0.4), TT - 0.1, SPIRE0)
    openwork_spire(cx, cy, SPIRE0, SPIRE1, SR)

# ------------------------------------------------------------------ the west front between the towers
CW = WX + 0.4
fC = Face(CW, TI + 0.3, CW, -TI - 0.3)
CU = fC.L / 2
portal(fC, CU, FL, 3.6, 7.4, orders=4, step=0.42, dstep=0.42, tymp=True)
for j in range(7):                                       # the blind arcade under the rose
    blind(fC, CU - 3.9 + 1.3 * j, 15.4, 0.86, 2.1, depth=0.42)
rose_star(fC, CU, 23.2, 3.8)
for j in range(8):                                       # the gallery of kings
    uu = CU - 4.2 + 1.2 * j
    fC.holes.append(put(window_outline(1.0, 5.0, 'pointed'), uu, 30.0))
    pane(fC, uu, 30.0, 1.0, 5.0, 'pointed', -1.4, 'shade', grow=0.1)
    fC.prism('trim', put(band(1.06, 5.03, 0.8, 4.6, 'pointed'), uu, 30.0), -1.5, -0.12)
    statue_at(fC, uu, 30.0 - 0.02, -0.75, 2.7)
fC.build(-0.3, 37.2, 2.6)
fC.prism('trim', quad(CU - 5.3, 29.2, CU + 5.3, 29.75), -0.1, 0.42)
fC.prism('trim', quad(CU - 5.3, 35.6, CU + 5.3, 36.1), -0.1, 0.42)
for uu in (CU - 4.8, CU + 4.8):                            # the rose's square frame, a roundel in each spandrel
    fC.prism('trim', quad(uu - 0.22, 18.1, uu + 0.22, 28.3), -0.1, 0.34)
for zz in (18.1, 27.9):
    fC.prism('trim', quad(CU - 5.0, zz, CU + 5.0, zz + 0.42), -0.1, 0.36)
for su in (-1, 1):
    for sz in (-1, 1):
        ring(fC, 'trim', CU + su * 4.0, 23.2 + sz * 4.0, 0.42, 0.28, -0.1, 0.22, n=16)
# the balcony over the portals: a ledge on corbels, its pierced balustrade
fC.prism('trim', quad(CU - 4.8, 13.0, CU + 4.8, 13.5), -0.1, 1.2)
for j in range(9):
    fC.prism('trim', quad(CU - 4.4 + 1.1 * j - 0.18, 12.2, CU - 4.4 + 1.1 * j + 0.18, 13.0), -0.1, 0.8)
bx = CW - 1.0
openwork([(bx, TI - 0.75), (bx, -TI + 0.75)], 13.5, h=1.25, t=0.26, kind='arch')
# "Pulchra es et decora": the openwork band of letters on the front's head, the Virgin over it between two pinnacles
openwork([(CW + 0.3, TI + 0.2), (CW + 0.3, -TI - 0.2)], 37.2, h=2.5, t=0.4, kind='letters')
K.solid('trim', [fC.xy(CU + a, b) for a, b in quad(-0.7, -0.6, 0.7, 0.5)], 39.7, 40.5)
K.solid('trim', [fC.xy(CU + a, b) for a, b in quad(-0.5, -0.45, 0.5, 0.35)], 40.5, 41.0)
statue_at(fC, CU, 41.0, -0.05, 3.1)
for s in (-1, 1):
    K.pinnacle(*fC.xy(CU + s * 3.4, -0.1), 39.7, 6.0, 0.8, shaft='pier', top='trim', crockets='trim')
deck([(CW + 2.0, -TI), (TE, -TI), (TE, TI), (CW + 2.0, TI)], 26.9)

# the terrace before the west front, its steps down to the plaza and its balustrade
K.box('terrace', -56.6, -17.6, WX - 0.02, 17.6, -0.2, FL)
K.box('terrace', WX - 0.03, -TI, CW - 0.02, TI, -0.2, FL)
for j in range(4):
    K.box('terrace', -56.6 - 0.45 * (j + 1), -8.0 - 0.3 * j, -56.6 - 0.45 * j + 0.02, 8.0 + 0.3 * j, -0.2, FL - 0.3 * (j + 1))
K.parapet([(-56.3, -8.4), (-56.3, -17.3), (-52.4, -17.3)], FL, h=1.0, spacing=0.55, role='trim')
K.parapet([(-56.3, 8.4), (-56.3, 17.3), (-52.4, 17.3)], FL, h=1.0, spacing=0.55, role='trim')

# ================================================================== the nave and its aisles
NX0, NX1 = TE, -7.0
BAYS = 5
BAY = (NX1 - NX0) / BAYS
EAVE, RIDGE, AISLE = 27.0, 31.8, 14.2
for side in (-1, 1):
    fc = Face(NX0, -TI, NX1, -TI) if side < 0 else Face(NX1, TI, NX0, TI)
    fa = Face(NX0, -12.6, NX1, -12.6) if side < 0 else Face(NX1, 12.6, NX0, 12.6)
    for i in range(BAYS):
        u = BAY * (i + 0.5)
        gothic(fc, u, 18.6, 2.9, 6.4, lights=2, orders=2)
        gothic(fa, u, 4.2, 2.6, 7.0, lights=2, orders=2)
    fc.build(13.6, EAVE, 1.3)
    fa.build(-0.3, AISLE, 1.3)
    K.prism_x('roof', NX0, NX1, coursed_lean(side * 12.25, AISLE + 0.15, side * (TI - 0.25), 17.9, 3, 0.1, 0.4))
    K.box('trim', NX0, side * 12.55, NX1, side * 12.95, -0.2, FL + 0.4)
    K.box('trim', NX0, side * 12.55, NX1, side * 12.9, 3.4, 3.75)
    openwork([(NX0, side * 12.6), (NX1, side * 12.6)] if side < 0 else [(NX1, 12.6), (NX0, 12.6)], AISLE, h=1.2, t=0.3)
    openwork([(NX0, side * TI), (NX1, side * TI)] if side < 0 else [(NX1, TI), (NX0, TI)], EAVE, h=1.2, t=0.3)
    for i in range(1, BAYS):
        x = NX0 + BAY * i
        pier(x, side * 12.6, float(side), 19.5)
        K.flying_buttress(x, side * 13.6, 19.0, x, side * (TI + 0.05), 24.9, w=0.7, thick=0.9, drop=2.8, role='pier')
        K.pinnacle(x, side * (TI - 0.15), EAVE + 1.2, 4.2, 0.7, shaft='pier', top='trim', crockets='trim')
K.prism_x('roof', CW + 2.0, -6.0, coursed_profile(-5.45, 5.45, EAVE, 0.0, RIDGE, 5, lip=0.1))
beam('ridge', (CW + 2.0, 0.0, RIDGE + 0.12), (-6.0, 0.0, RIDGE + 0.12), 0.35)

# ================================================================== the transept and the Sarmental front
TX, TY, TWALL = 7.0, 29.5, 2.2
fTW = Face(-TX, TY - TWALL, -TX, -TY + TWALL)            # the west side of both arms, the crossing between
fTE = Face(TX, -TY + TWALL, TX, TY - TWALL)
for f in (fTW, fTE):
    for y in (-23.6, -16.4, 16.4, 23.6):
        u = (TY - TWALL - y) if f is fTW else (y + TY - TWALL)
        gothic(f, u, 16.8, 3.0, 7.4, lights=2, orders=2)
        if f is fTW:
            gothic(f, u, 4.0, 2.4, 6.8, lights=2, orders=1)
    f.build(-0.3, EAVE, 1.4)
    for y in (-20.0, 20.0):
        u = (TY - TWALL - y) if f is fTW else (y + TY - TWALL)
        x, yy = f.xy(u)
        K.side_prism('pier', x, yy, f.nx, f.ny, 1.5, [(-0.3, -0.3), (2.2, -0.3), (2.2, 12.0), (1.6, 12.8), (1.6, 24.0), (-0.3, 24.0)])
        K.pinnacle(x + f.nx * 0.9, yy + f.ny * 0.9, 24.0, 7.0, 1.1, shaft='pier', top='trim', crockets='trim')
    for a, b in ((TY - TWALL, 12.9), (-12.9, -TY + TWALL)):
        openwork([(-TX, a), (-TX, b)] if f is fTW else [(TX, -a), (TX, -b)], EAVE, h=1.2, t=0.3)
K.prism_y('roof', -TY + 1.2, TY - 1.2, coursed_profile(-TX + 0.15, TX - 0.15, EAVE, 0.0, RIDGE, 5, lip=0.1))
beam('ridge', (0.0, -TY + 1.2, RIDGE + 0.12), (0.0, TY - 1.2, RIDGE + 0.12), 0.35)
# the Sarmental front, up its stair
SF = 2.4
fSar = Face(-TX, -TY, TX, -TY)
portal(fSar, TX, SF, 3.4, 6.8, orders=5, step=0.36, dstep=0.36, tymp=True, trumeau=True, rich=True, jamb_statues=2)
for j in range(6):
    gothic(fSar, TX - 4.0 + 1.6 * j, 12.6, 0.9, 2.7, lights=1, orders=1, step=0.18, dstep=0.22, hood=False, has_sill=False)
rose_wheel(fSar, TX, 21.6, 3.4)
for j in range(5):
    blind(fSar, TX - 4.0 + 2.0 * j, 26.9, 1.3, 2.4, depth=0.4)
fSar.build(-0.3, 30.0, TWALL)
fSar.prism('trim', quad(TX - 6.6, 11.4, TX + 6.6, 11.9), -0.1, 0.45)
fSar.prism('trim', quad(TX - 6.6, 16.2, TX + 6.6, 16.6), -0.1, 0.4)
fSar.prism('trim', quad(TX - 6.6, 26.3, TX + 6.6, 26.7), -0.1, 0.4)
openwork([(-TX - 0.3, -TY), (TX + 0.3, -TY)], 30.0, h=1.6, t=0.36)
for s in (-1, 1):
    turret(s * (TX + 0.5), -TY - 0.4, 1.6, -0.3, 33.4, rings=(FL + 0.6, 11.6, 16.4, 26.5, 31.6), cap=8.0,
           panels=((2.4, 8.4), (12.4, 3.4), (17.2, 8.6), (27.2, 3.6)))
K.box('terrace', -6.6, -TY - 3.9, 6.6, -TY - 0.02, -0.2, SF)
for j in range(8):
    K.box('terrace', -6.6 + 0.1 * j, -TY - 3.9 - 0.42 * (j + 1), 6.6 - 0.1 * j, -TY - 3.9 - 0.42 * j + 0.02, -0.2, SF - 0.3 * (j + 1))
K.parapet([(-6.4, -TY - 0.4), (-6.4, -TY - 3.7)], SF, h=1.0, spacing=0.55)
K.parapet([(6.4, -TY - 3.7), (6.4, -TY - 0.4)], SF, h=1.0, spacing=0.55)
# the Coronería front on the north (behind)
fCor = Face(TX, TY, -TX, TY)
portal(fCor, TX, FL, 3.2, 6.4, orders=3, step=0.4, dstep=0.38)
rose_wheel(fCor, TX, 21.6, 3.2)
fCor.build(-0.3, 30.0, TWALL)
openwork([(TX + 0.3, TY), (-TX - 0.3, TY)], 30.0, h=1.6, t=0.36)
for s in (-1, 1):
    turret(s * (TX + 0.5), TY + 0.4, 1.6, -0.3, 33.4, rings=(11.6, 26.5, 31.6), cap=8.0)

# ================================================================== the cimborrio over the crossing
CR = 7.9
K.box('stone', -7.6, -7.6, 7.6, 7.6, 22.0, 33.0)
K.cornice('trim', [(-7.6, -7.6), (7.6, -7.6), (7.6, 7.6), (-7.6, 7.6)], 33.2, out=0.5, h=0.9)
OCT = poly(0.0, 0.0, CR)
mit = math.tan(math.pi / 8)
for f in ring_faces(OCT):
    gothic(f, f.L / 2, 34.2, 2.6, 5.4, lights=2, orders=1)
    gothic(f, f.L / 2, 41.2, 2.2, 3.6, lights=2, orders=1)
    f.build(32.9, 46.6, 1.0, mit, mit)
K.string_course('trim', OCT, 40.45, out=0.3, h=0.4)
K.cornice('trim', OCT, 46.9, out=0.55, h=0.8)
openwork(offset_outline(OCT, 0.3), 46.9, h=1.35, t=0.3, closed=True, lift=0.02)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    turret((CR + 0.45) * math.cos(a), (CR + 0.45) * math.sin(a), 1.15, 32.9, 50.6, rings=(40.45, 46.6), cap=7.0, panels=((34.2, 5.2), (41.0, 4.6)))
    am = k * math.pi / 4
    K.pinnacle(CR * 0.93 * math.cos(am), CR * 0.93 * math.sin(am), 48.2, 4.4, 0.62, shaft='pier', top='trim', crockets='trim')
for sx in (-1, 1):
    for sy in (-1, 1):
        turret(sx * 7.3, sy * 7.3, 1.25, 26.0, 48.6, rings=(33.2, 40.45, 46.6), cap=7.4, panels=((34.0, 5.4), (41.2, 4.4)))
deck(poly(0.0, 0.0, CR - 0.9), 46.7)
fan_roof(poly(0.0, 0.0, CR - 0.7), (0.0, 0.0, 51.2), 46.7)
K.blob('trim', 0.0, 0.0, 51.6, 0.7, 1.4)

# ================================================================== the choir, the apse and the ambulatory
HX = 25.0
for side in (-1, 1):
    fc = Face(TX, -TI, HX, -TI) if side < 0 else Face(HX, TI, TX, TI)
    fa = Face(TX, -12.6, HX, -12.6) if side < 0 else Face(HX, 12.6, TX, 12.6)
    for i in range(3):
        u = 3.0 + 6.0 * i
        gothic(fc, u, 18.6, 2.9, 6.4, lights=2, orders=2)
        if side > 0:
            gothic(fa, u, 4.2, 2.6, 7.0, lights=2, orders=2)
    fc.build(13.6, EAVE, 1.3)
    fa.build(-0.3, AISLE, 1.3)
    K.prism_x('roof', TX, HX, coursed_lean(side * 12.25, AISLE + 0.15, side * (TI - 0.25), 17.9, 3, 0.1, 0.4))
    openwork([(TX, -12.6), (HX, -12.6)] if side < 0 else [(HX, 12.6), (TX, 12.6)], AISLE, h=1.2, t=0.3)
    openwork([(TX + 0.5, -TI), (HX, -TI)] if side < 0 else [(HX, TI), (TX + 0.5, TI)], EAVE, h=1.2, t=0.3)
    for x in (13.0, 19.0):
        pier(x, side * 12.6, float(side), 19.5)
        K.flying_buttress(x, side * 13.6, 19.0, x, side * (TI + 0.05), 24.9, w=0.7, thick=0.9, drop=2.8, role='pier')
        K.pinnacle(x, side * (TI - 0.15), EAVE + 1.2, 4.2, 0.7, shaft='pier', top='trim', crockets='trim')
K.prism_x('roof', 6.0, HX, coursed_profile(-5.45, 5.45, EAVE, 0.0, RIDGE, 5, lip=0.1))
beam('ridge', (6.0, 0.0, RIDGE + 0.12), (HX, 0.0, RIDGE + 0.12), 0.35)
ANG = [math.radians(a) for a in (-90, -54, -18, 18, 54, 90)]
APS = [(HX + TI * math.cos(a), TI * math.sin(a)) for a in ANG]
AMB = [(HX + 12.6 * math.cos(a), 12.6 * math.sin(a)) for a in ANG]
m18 = math.tan(math.radians(18))
for k in range(5):
    f = Face(*APS[k], *APS[k + 1])
    gothic(f, f.L / 2, 18.6, 1.9, 6.4, lights=2, orders=1)
    f.build(13.6, EAVE, 1.2, 0.0 if k == 0 else m18, 0.0 if k == 4 else m18)
    g = Face(*AMB[k], *AMB[k + 1])
    if k != 2:
        gothic(g, g.L / 2, 4.2, 2.4, 6.8, lights=2, orders=2)
    g.build(-0.3, AISLE, 1.3, 0.0 if k == 0 else m18, 0.0 if k == 4 else m18)
openwork(AMB, AISLE, h=1.2, t=0.3)
openwork(APS, EAVE, h=1.2, t=0.3)
for k in (1, 2, 3, 4):
    a = ANG[k]
    x, y = HX + 12.6 * math.cos(a), 12.6 * math.sin(a)
    K.turned_box('pier', HX + 13.6 * math.cos(a), 13.6 * math.sin(a), 2.4, 1.5, -0.3, 19.0, a)
    K.pinnacle(HX + 13.9 * math.cos(a), 13.9 * math.sin(a), 19.0, 8.0, 1.2, shaft='pier', top='trim', crockets='trim')
    K.flying_buttress(HX + 13.4 * math.cos(a), 13.4 * math.sin(a), 18.6, HX + (TI + 0.1) * math.cos(a), (TI + 0.1) * math.sin(a), 24.6,
                      w=0.7, thick=0.9, drop=2.6, role='pier')
bm = K.bm('roof')                                            # the ambulatory's roof, leaning in to the apse
lo = [bm.verts.new(PL.p(HX + 12.95 * math.cos(a), 12.95 * math.sin(a), AISLE + 0.15)) for a in ANG]
hi = [bm.verts.new(PL.p(HX + (TI - 0.2) * math.cos(a), (TI - 0.2) * math.sin(a), 17.9)) for a in ANG]
lo2 = [bm.verts.new(PL.p(HX + 12.95 * math.cos(a), 12.95 * math.sin(a), AISLE - 0.25)) for a in ANG]
hi2 = [bm.verts.new(PL.p(HX + (TI - 0.2) * math.cos(a), (TI - 0.2) * math.sin(a), 17.5)) for a in ANG]
for k in range(5):
    bm.faces.new((lo[k], lo[k + 1], hi[k + 1], hi[k]))
    bm.faces.new((lo2[k + 1], lo2[k], hi2[k], hi2[k + 1]))
    bm.faces.new((lo[k + 1], lo[k], lo2[k], lo2[k + 1]))
    bm.faces.new((hi[k], hi[k + 1], hi2[k + 1], hi2[k]))
for e in (0, 5):
    bm.faces.new((lo[e], hi[e], hi2[e], lo2[e]) if e == 0 else (hi[e], lo[e], lo2[e], hi2[e]))
fan_roof([(HX + (TI - 0.05) * math.cos(a), (TI - 0.05) * math.sin(a)) for a in ANG], (HX, 0.0, RIDGE), EAVE, closed=False)

# ================================================================== the Constable's Chapel
CCX, CCR = 46.5, 9.0
CC = poly(CCX, 0.0, CCR)
SHIELDS = []
for k, f in enumerate(ring_faces(CC)):
    if k != 3:                                               # the west face opens into the ambulatory
        gothic(f, f.L / 2, 13.4, 3.3, 10.6, lights=3, orders=2)
        SHIELDS.append(f)
    f.build(-0.3, 27.0, 1.5, mit, mit)
K.box('stone', 36.0, -3.6, CCX - 7.0, 3.6, -0.3, 13.8)
K.plinth('trim', CC, h=FL + 0.6, out=0.35)
K.string_course('trim', CC, 11.8, out=0.3, h=0.45)
K.cornice('trim', CC, 27.2, out=0.55, h=0.9)
for f in SHIELDS:                                             # the Velasco and Mendoza arms on the walls, crests over them
    sh = [(-1.25, 3.0), (1.25, 3.0), (1.25, 1.0), (0.0, -0.5), (-1.25, 1.0)]
    f.prism('trim', put([(a * 1.18, b * 1.12 - 0.18) for a, b in sh], f.L / 2, 4.6), -0.1, 0.22)
    f.prism('reveal', put(sh, f.L / 2, 4.6), -0.1, 0.36)
    f.prism('trim', quad(f.L / 2 - 0.08, 4.4, f.L / 2 + 0.08, 7.8), 0.3, 0.46)
    f.prism('trim', quad(f.L / 2 - 1.3, 6.1, f.L / 2 + 1.3, 6.25), 0.3, 0.46)
    f.blob('trim', f.L / 2, 8.4, 0.3, 0.55, 0.9)
openwork(offset_outline(CC, 0.25), 27.2, h=1.4, t=0.32, closed=True, lift=0.02)
for k in range(8):
    if k in (3, 4):
        continue
    a = math.pi / 8 + k * math.pi / 4
    K.turned_box('pier', CCX + (CCR + 0.6) * math.cos(a), (CCR + 0.6) * math.sin(a), 2.6, 1.7, -0.3, 26.6, a)
    K.turned_box('pier', CCX + (CCR + 1.3) * math.cos(a), (CCR + 1.3) * math.sin(a), 1.4, 1.4, -0.3, 12.0, a)
    K.pinnacle(CCX + (CCR + 0.6) * math.cos(a), (CCR + 0.6) * math.sin(a), 26.6, 13.6, 1.7, shaft='pier', top='trim', crockets='trim')
deck(poly(CCX, 0.0, CCR - 1.2), 26.9)
CRN = poly(CCX, 0.0, 6.0)
for f in ring_faces(CRN):
    gothic(f, f.L / 2, 28.4, 1.8, 3.4, lights=2, orders=1, step=0.2, dstep=0.24)
    f.build(26.7, 33.4, 0.9, mit, mit)
K.cornice('trim', CRN, 33.6, out=0.45, h=0.7)
openwork(offset_outline(CRN, 0.25), 33.6, h=1.3, t=0.3, closed=True, kind='arch', lift=0.02)
for x, y in poly(CCX, 0.0, 6.35):
    K.pinnacle(x, y, 33.4, 7.6, 0.9, shaft='pier', top='trim', crockets='trim')
deck(poly(CCX, 0.0, 5.0), 33.5)
fan_roof(poly(CCX, 0.0, 5.3), (CCX, 0.0, 36.6), 33.5)
K.blob('trim', CCX, 0.0, 37.0, 0.55, 1.5)

# ================================================================== the cloister on the south
QX0, QX1, QY0, QY1, QD = TX, 37.0, -43.2, -13.2, 6.0
IX0, IX1, IY0, IY1 = QX0 + QD, QX1 - QD, QY0 + QD, QY1 - QD
QH = 12.5
fQS = Face(QX0, QY0, QX1, QY0)
fQW = Face(QX0, QY1, QX0, QY0)
fQE = Face(QX1, QY0, QX1, QY1)
fQN = Face(QX1, QY1, QX0, QY1)
for j in range(5):
    gothic(fQS, 3.0 + 6.0 * j, 8.0, 1.2, 2.6, lights=1, orders=1, step=0.18, dstep=0.22)
    gothic(fQE, 3.0 + 6.0 * j, 8.0, 1.2, 2.6, lights=1, orders=1, step=0.18, dstep=0.22)
for u in (16.5, 22.5, 27.2):
    gothic(fQW, u, 8.0, 1.2, 2.6, lights=1, orders=1, step=0.18, dstep=0.22)
portal(fQW, 21.0, 0.0, 2.2, 4.4, orders=2, step=0.3, dstep=0.3, tymp=False)
for f in (fQS, fQW, fQE, fQN):
    f.build(-0.3, QH, 1.0, 1.0, 1.0)
for f, us in ((fQS, (6.0, 12.0, 18.0, 24.0)), (fQE, (6.0, 12.0, 18.0, 24.0)), (fQW, (18.6, 24.8))):
    for u in us:
        x, y = f.xy(u)
        K.side_prism('pier', x, y, f.nx, f.ny, 1.1, [(-0.3, -0.3), (1.3, -0.3), (1.3, 5.5), (0.9, 6.2), (0.9, 11.2), (-0.3, 12.2)])
K.string_course('trim', [(QX0, QY0), (QX1, QY0), (QX1, QY1), (QX0, QY1)], 6.6, out=0.25, h=0.35)
COURT = [(IX0, IY1), (IX1, IY1), (IX1, IY0), (IX0, IY0)]          # clockwise: the court's walls face in
for k in range(4):
    a, b = COURT[k], COURT[(k + 1) % 4]
    f = Face(*a, *b)
    for j in range(4):
        u = f.L * (j + 0.5) / 4
        gothic(f, u, 0.7, 2.6, 4.5, lights=2, orders=1, back=None, has_sill=False)
        gothic(f, u, 7.0, 2.6, 3.6, lights=2, orders=1, back=None)
    f.build(-0.3, QH, 0.9, -1.0, -1.0)
    g = Face(*f.xy(-3.0, -3.0), *f.xy(f.L + 3.0, -3.0))           # the walks' back walls and the upper walk's floor
    g.build(-0.3, QH - 0.1, 0.3, -1.0, -1.0)
    K.solid('stone', [f.xy(-0.9, -0.9), f.xy(f.L + 0.9, -0.9), f.xy(f.L + 2.95, -2.95), f.xy(-2.95, -2.95)], 6.1, 6.45)
    for j in range(1, 4):
        x, y = f.xy(f.L * j / 4)
        K.side_prism('pier', x, y, f.nx, f.ny, 0.7, [(-0.3, -0.3), (1.0, -0.3), (1.0, 5.6), (0.7, 6.3), (0.7, 11.6), (-0.3, 11.6)])
        K.pinnacle(x + f.nx * 0.4, y + f.ny * 0.4, 11.6, 3.6, 0.6, shaft='pier', top='trim', crockets='trim')
O = [(QX0 - 0.35, QY0 - 0.35), (QX1 + 0.35, QY0 - 0.35), (QX1 + 0.35, QY1 + 0.3), (QX0 - 0.35, QY1 + 0.3)]
RR = [(QX0 + 3.0, QY0 + 3.0), (QX1 - 3.0, QY0 + 3.0), (QX1 - 3.0, QY1 - 3.0), (QX0 + 3.0, QY1 - 3.0)]
II = [(IX0 + 0.45, IY0 + 0.45), (IX1 - 0.45, IY0 + 0.45), (IX1 - 0.45, IY1 - 0.45), (IX0 + 0.45, IY1 - 0.45)]
bm = K.bm('roof')
vo = [bm.verts.new(PL.p(x, y, QH + 0.1)) for x, y in O]
vr = [bm.verts.new(PL.p(x, y, QH + 2.9)) for x, y in RR]
vi = [bm.verts.new(PL.p(x, y, QH + 0.1)) for x, y in II]
vob = [bm.verts.new(PL.p(x, y, QH - 0.3)) for x, y in O]
vib = [bm.verts.new(PL.p(x, y, QH - 0.3)) for x, y in II]
for k in range(4):
    j = (k + 1) % 4
    bm.faces.new((vo[k], vo[j], vr[j], vr[k]))
    bm.faces.new((vr[k], vr[j], vi[j], vi[k]))
    bm.faces.new((vi[k], vi[j], vib[j], vib[k]))
    bm.faces.new((vib[k], vib[j], vob[j], vob[k]))
    bm.faces.new((vob[k], vob[j], vo[j], vo[k]))
    beam('ridge', (*O[k], QH + 0.2), (*RR[k], QH + 3.0), 0.3)
    beam('ridge', (*RR[k], QH + 3.0), (*RR[j], QH + 3.0), 0.32)
    beam('ridge', (*RR[k], QH + 3.0), (*II[k], QH + 0.2), 0.3)
# the garden in the court
K.box('lawn', IX0, IY0, IX1, IY1, -0.2, 0.14)
K.box('terrace', IX0, (IY0 + IY1) / 2 - 0.8, IX1, (IY0 + IY1) / 2 + 0.8, -0.2, 0.18)
K.box('terrace', (IX0 + IX1) / 2 - 0.8, IY0, (IX0 + IX1) / 2 + 0.8, IY1, -0.2, 0.17)
GX, GY = (IX0 + IX1) / 2, (IY0 + IY1) / 2
basin(GX, GY, 1.6, 1.3, 0.8, 0.62)
K.solid('trim', poly(GX, GY, 0.25), 0.0, 1.9)
K.blob('trim', GX, GY, 2.0, 0.35, 1.0)


def tree(x, y, h, r, k):
    K.solid('trunk', poly(x, y, 0.3), 0.0, h * 0.55)
    for j in range(6):
        a = 2 * math.pi * j / 6 + k
        LEAF.append((PL.p(x + r * 0.45 * math.cos(a), y + r * 0.45 * math.sin(a), h * 0.62 + (j % 2) * r * 0.35), r * S * rng.uniform(0.62, 0.78), 0.85))
    LEAF.append((PL.p(x, y, h * 0.8), r * S * 0.75, 0.9))


for x, y in ((GX - 4.5, GY - 4.5), (GX + 4.5, GY + 4.5), (GX - 4.5, GY + 4.5), (GX + 4.5, GY - 4.5)):
    tree(x, y, 6.5, 1.9, x)

# ================================================================== the fountain of Santa María on the plaza
FX, FY = -53.0, -22.0
basin(FX, FY, 2.4, 2.05, 0.75, 0.6)
K.solid('trim', poly(FX, FY, 0.55), 0.0, 2.6)
K.solid('trim', poly(FX, FY, 1.05), 2.6, 2.9)
K.solid('trim', poly(FX, FY, 0.4), 2.9, 4.2)
K.pinnacle(FX, FY, 4.2, 2.6, 0.7, shaft='trim', top='trim', crockets='trim')

# ================================================================== the statues: a scanned Madonna, thinned and shared
src = import_model('madonnina', 'bgMadonnaSource')
stand_sourced(src, cut=0.34, turn=0.0, height=1.0, z=0.0, mat=None, report=False)
mod = src.modifiers.new('decimate', 'DECIMATE')
mod.ratio = min(1.0, 5000.0 / len(src.data.polygons))
bpy.context.view_layer.update()
SME = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.data.objects.remove(src, do_unlink=True)
SME.materials.clear()
SME.materials.append(STATUE)
for p in SME.polygons:
    p.material_index = 0
    p.use_smooth = True
for k, (x, y, z, h, facing) in enumerate(STATUES):
    ob = bpy.data.objects.new(f'bgStatue{k}', SME)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(h * S, 4)

# ================================================================== build, trees on the hill behind, people
for k, (x, y, h, r) in enumerate(((-14.0, 41.0, 10.0, 3.0), (16.0, 34.0, 10.0, 3.0), (22.0, 41.0, 9.0, 2.8),
                                  (24.0, 29.0, 9.5, 2.9), (31.0, 24.0, 10.5, 3.1), (34.0, 33.0, 9.0, 2.8), (41.0, 19.0, 9.5, 2.9),
                                  (-8.0, 46.0, 9.0, 2.8), (8.0, 46.0, 8.5, 2.7), (-35.0, -41.0, 9.0, 2.9), (-29.5, -45.5, 8.5, 2.7),
                                  (-25.0, -40.5, 9.5, 2.9))):
    if PL.r(x, y) + r < PL.reach - 4.0:
        tree(x, y, h, r, k)
blob_cloud('bgLeaves', M['leaf'], LEAF, subdivisions=2)
K.build(ROLES, 'bg')
walls = finish('bgWalls', WB, WALL, smooth_sides=False)
walls.data.materials.append(REVEAL)
SPOTS = [(-58.5, -6.0), (-59.5, 2.5), (-58.0, 7.0), (-60.0, -1.0), (-57.8, 11.5), (-54.0, -4.0, FL), (-53.5, 3.0, FL), (-55.0, 12.0, FL),
         (-49.0, -21.0), (-45.0, -25.0), (-36.0, -20.0), (-28.0, -24.0), (-20.0, -19.0), (-12.0, -30.0), (-4.0, -39.0), (3.0, -41.0),
         (-1.0, -44.5), (6.0, -38.5), (-9.0, -37.0), (-19.0, -46.0), (-33.0, -33.0), (20.0, -47.0), (-50.0, -28.0), (-42.0, -33.0),
         (-15.0, -24.0), (-6.0, -50.0), (12.0, -49.0), (-40.0, -18.0)]
K.people(SPOTS, PL.people_scale(1.5), seed=1221)

R = Matrix.Rotation(THETA, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('burgos-cathedral')
