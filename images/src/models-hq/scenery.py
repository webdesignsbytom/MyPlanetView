# Ready-made scenery for the high-quality landmark models (23 Dec 2026): the pieces agents kept
# rebuilding from scratch, and kept getting sent back for (rivers drawn as straight canals, trees
# dotted evenly or bunched like broccoli, rock in even stripes or onion rings, flat paint patches,
# smooth cones for firs and peaks, cliffs sheared off at the rim). Each piece here is built the way
# the approved models did it (Kibira's stream, Manovo-Gounda's river, Karthala's walls, Simien's
# cliff and tussocks, Everest's faces), once, so a model calls it.
#
# Everything is in tile units (the base's radius is PLINTH_R = 1.5, heights above its top G), and
# every piece keeps inside the base's edge. A landscape is one piece with its base (HQ-MODELS.md):
#
#     setup(base=False)
#     land = Land()                                   # the ground: a gentle meadow unless base= says otherwise
#     mountain(land, (0.4, 0.6), 0.6, 0.55)           # ground features first...
#     cliff(land, [(-1.2, 0.0), (-0.4, 0.15)], 0.22)
#     meander_river(land, [(1.7, -0.2), (-1.7, -0.8)], width=0.09)
#     land.build()                                    # ...then the ground tile, water, reeds, talus
#     wood(land, (-0.8, 0.7, 0.4), kind='conifer')    # then what stands on it
#     grass_drifts(land)
#
# wood() and grass_drifts() work on a flat base too (setup() with its turf): leave land out.
import math
import random
import bpy
import bmesh
from mathutils import Vector, Matrix, noise as mnoise
from mathutils.kdtree import KDTree
import hq
from hq import M, G, PLINTH_R, material, cavity, blob_cloud, ground_tile, sst

__all__ = ['Land', 'meander_river', 'wood', 'grass_drifts', 'cliff', 'rock_wall', 'mountain', 'scenery_rock']

REACH = PLINTH_R - 0.006          # the base's edge, less a hair (render() flags anything past 0.997 of it)
RIM_IN = PLINTH_R - 0.03          # the ground's outermost faces, whose material the base's side takes: only grass or water
RIM_BED = PLINTH_R - 0.02         # from here out a river's bed comes up under its surface, so no lip of it shows at the rim
_COUNT = {}


def _uid(prefix):
    n = _COUNT.get(prefix, 0) + 1
    _COUNT[prefix] = n
    return f'{prefix}{n}'


def _nz(x, y, z=0.0):
    """Perlin noise, about -0.6 to 0.6."""
    return mnoise.noise(Vector((x, y, z)))


def _shade(hexstr, f):
    h = hexstr.lstrip('#')
    return '#' + ''.join('%02x' % max(0, min(255, int(round(int(h[i:i + 2], 16) * f)))) for i in (0, 2, 4))


def _mesh(name, verts, faces, mats, idx=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    if idx is not None:
        me.polygons.foreach_set('material_index', idx)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(name, me)
    hq.COL.objects.link(ob)
    return ob


def scenery_rock(name, colour, dark=None, scale=0.08, bump=0.5, ao=0.025):
    """Rock: a quiet mottle at a large scale (never spots), a bump, its hollows darkened."""
    return cavity(material(name, colour, 0.88, vary=dark or _shade(colour, 0.9), vary_scale=1.0 / scale, bump=bump,
                           bump_scale=4.0 / scale), ao, 0.62)


# ------------------------------------------------------------------ lines: splines, even spacing, frames
def _spline(pts, per=16):
    """A Catmull-Rom curve through the points."""
    P = [tuple(pts[0])] + [tuple(p) for p in pts] + [tuple(pts[-1])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(per):
            t = j / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def _resample(pts, ds):
    """Points every ds along a polyline; returns them and the exact spacing."""
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    L = cum[-1]
    n = max(2, int(L / ds) + 1)
    out, j = [], 0
    for k in range(n):
        s = L * k / (n - 1)
        while j < len(pts) - 2 and cum[j + 1] < s:
            j += 1
        seg = cum[j + 1] - cum[j]
        t = (s - cum[j]) / seg if seg > 1e-12 else 0.0
        out.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * t, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * t))
    return out, L / (n - 1)


def _frames(P):
    """Each point with its left-hand normal and its tangent: (x, y, nx, ny, tx, ty)."""
    out = []
    for k in range(len(P)):
        a, b = P[max(k - 1, 0)], P[min(k + 1, len(P) - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1.0
        out.append((P[k][0], P[k][1], -ty / L, tx / L, tx / L, ty / L))
    return out


def _kd(P):
    tree = KDTree(len(P))
    for k, (x, y) in enumerate(P):
        tree.insert((x, y, 0.0), k)
    tree.balance()
    return tree


def _smooth(vals, m):
    """A running mean over 2m + 1 values."""
    pre = [0.0]
    for v in vals:
        pre.append(pre[-1] + v)
    n = len(vals)
    return [(pre[min(n, k + m + 1)] - pre[max(0, k - m)]) / (min(n, k + m + 1) - max(0, k - m)) for k in range(n)]


# ------------------------------------------------------------------ small solids, gathered into one mesh each
_ICO = []


def _ico():
    if not _ICO:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        _ICO.append(([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]))
        bm.free()
    return _ICO[0]


def _stone(V, F, c, rx, ry, rz, rot, seed):
    """A rounded stone, softly dented."""
    tv, tf = _ico()
    base = len(V)
    ca, sa = math.cos(rot), math.sin(rot)
    for v in tv:
        k = 1.0 + 0.16 * _nz(v.x * 1.4 + seed, v.y * 1.4, v.z * 1.4)
        x, y, z = v.x * k * rx, v.y * k * ry, v.z * k * rz
        V.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + z))
    F += [[base + i for i in f] for f in tf]


def _block(V, F, x, y, z, r, rng):
    """An angular block of rock (a hull of random points), its foot sunk at z."""
    bm = bmesh.new()
    for _ in range(14):
        a, b, f = rng.uniform(0.0, 2 * math.pi), math.acos(rng.uniform(-1.0, 1.0)), rng.uniform(0.8, 1.0)
        bm.verts.new((f * math.sin(b) * math.cos(a), f * math.sin(b) * math.sin(a), f * math.cos(b)))
    hull = bmesh.ops.convex_hull(bm, input=list(bm.verts))
    bmesh.ops.delete(bm, geom=list({v for v in hull['geom_interior'] + hull['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    squat = rng.uniform(0.55, 0.85)
    m = (Matrix.Translation((x, y, G + z + 0.25 * r * squat)) @ Matrix.Rotation(rng.uniform(0.0, math.pi), 4, 'Z')
         @ Matrix.Diagonal((r, r * rng.uniform(0.65, 0.95), r * squat, 1.0)))
    bm.verts.index_update()
    base = len(V)
    V += [tuple(m @ v.co) for v in bm.verts]
    F += [[base + v.index for v in f.verts] for f in bm.faces]
    bm.free()


def _sedge(V, F, x, y, z, h, rng):
    """A clump of sedge or reed: stiff blades rising from a tussock, leaning out and arching at the tips."""
    for j in range(9):
        a = 2 * math.pi * j / 9 + rng.uniform(-0.3, 0.3)
        lean, tall = rng.uniform(0.15, 0.5), h * rng.uniform(0.7, 1.15)
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for i in range(4):
            t = i / 3
            out = (math.sin(lean) * t + 0.25 * t * t) * tall
            up = (math.cos(lean) * t - 0.2 * t * t) * tall
            half = h * (0.08 * (1.0 - t) + 0.012)
            cx, cy = x + out * ca, y + out * sa
            ring.append(len(V))
            V.append((cx - half * sa, cy + half * ca, G + z + up))
            V.append((cx + half * sa, cy - half * ca, G + z + up))
        for i in range(3):
            F.append((ring[i], ring[i] + 1, ring[i + 1] + 1, ring[i + 1]))


def _tussock(V, F, x, y, z, h, rng, blades=12):
    """A tussock: a fountain of narrow blades from one root, arching out and over."""
    for k in range(blades):
        a = 2.0 * math.pi * k / blades + rng.uniform(-0.25, 0.25)
        lean, length = rng.uniform(0.2, 0.7), h * rng.uniform(0.7, 1.1)
        ca, sa = math.cos(a), math.sin(a)
        mo, mu = 0.11 * h + 0.55 * length * math.sin(0.7 * lean), 0.55 * length * math.cos(0.7 * lean)
        to, tu = mo + 0.45 * length * math.sin(1.7 * lean), mu + 0.45 * length * math.cos(1.7 * lean)
        b0 = len(V)
        for s_ in (-1, 1):
            V.append((x + 0.11 * h * ca - s_ * 0.075 * h * sa, y + 0.11 * h * sa + s_ * 0.075 * h * ca, G + z))
        for s_ in (-1, 1):
            V.append((x + mo * ca - s_ * 0.048 * h * sa, y + mo * sa + s_ * 0.048 * h * ca, G + z + mu))
        V.append((x + to * ca, y + to * sa, G + z + tu))
        F.append((b0, b0 + 1, b0 + 3, b0 + 2))
        F.append((b0 + 2, b0 + 3, b0 + 4))


def _prism(V, F, x, y, z0, z1, r0, r1, sides=6):
    """A tapering post (a trunk, a leader)."""
    base = len(V)
    for k in range(sides):
        a = 2 * math.pi * k / sides
        V.append((x + r0 * math.cos(a), y + r0 * math.sin(a), G + z0))
        V.append((x + r1 * math.cos(a), y + r1 * math.sin(a), G + z1))
    for k in range(sides):
        j = (k + 1) % sides
        F.append((base + 2 * k, base + 2 * j, base + 2 * j + 1, base + 2 * k + 1))


def _conifer(V, F, x, y, z, h, r, rng):
    """A conifer: a narrow crown of layered, drooping, ragged tiers of branches, each tier's tips
    hanging below the next one's root, a thin leader at the top. Never stacked cones."""
    tiers = max(5, min(9, int(round(1.5 * h / r))))
    zb, zt = z + h * rng.uniform(0.1, 0.17), z + h
    lx, ly = rng.uniform(-0.05, 0.05) * r, rng.uniform(-0.05, 0.05) * r
    gap = (zt - zb) / tiers
    zi = zb + gap * rng.uniform(0.9, 1.1)
    for i in range(tiers):
        f = i / tiers
        ri = r * (1.0 - 0.88 * f) ** 0.9 * rng.uniform(0.85, 1.1)
        hx, hy, hz = x + lx * f * tiers, y + ly * f * tiers, min(zi, zt - 0.25 * gap)
        droop = gap * rng.uniform(1.35, 1.75)
        K = 9 if ri > 0.5 * r else 7
        hub = len(V)
        V.append((hx, hy, G + hz + 0.15 * gap))
        a0 = rng.uniform(0.0, 2 * math.pi)
        mids, outer = [], []
        for j in range(K):
            a = a0 + 2 * math.pi * j / K + rng.uniform(-0.2, 0.2)
            L = ri * rng.uniform(0.72, 1.08)
            mids.append(len(V))
            V.append((hx + math.cos(a) * L * 0.5, hy + math.sin(a) * L * 0.5, G + hz - droop * 0.3))
            outer.append(len(V))
            V.append((hx + math.cos(a) * L, hy + math.sin(a) * L, G + max(z + 0.04 * h, hz - droop * rng.uniform(0.85, 1.1))))
            an = a + math.pi / K
            Ln = ri * rng.uniform(0.42, 0.6)
            outer.append(len(V))
            V.append((hx + math.cos(an) * Ln, hy + math.sin(an) * Ln, G + max(z + 0.04 * h, hz - droop * 0.55)))
        for j in range(K):
            j1 = (j + 1) % K
            tip, notch, tip1 = outer[2 * j], outer[2 * j + 1], outer[2 * j1]
            F.append((hub, mids[j], mids[j1]))
            F.append((mids[j], tip, notch))
            F.append((mids[j], notch, mids[j1]))
            F.append((mids[j1], notch, tip1))
        zi += gap * rng.uniform(0.8, 1.2)
    _prism(V, F, x + lx * tiers, y + ly * tiers, zt - 0.6 * gap, zt + 0.07 * h, 0.09 * r, 0.0, sides=5)


# ------------------------------------------------------------------ areas: where a wood or a drift may go
def _area(area):
    """(mask(x, y), above 0 inside and growing inwards; its bounding box). area: None (the whole tile),
    (cx, cy, r) a circle, a list of (x, y) points a polygon, or a function mask(x, y)."""
    if area is None:
        return (lambda x, y: 1.0 - math.hypot(x, y) / REACH), (-REACH, REACH, -REACH, REACH)
    if callable(area):
        return area, (-REACH, REACH, -REACH, REACH)
    if len(area) == 3 and not isinstance(area[0], (tuple, list)):
        cx, cy, r = area
        return (lambda x, y: 1.0 - math.hypot(x - cx, y - cy) / r), (cx - r, cx + r, cy - r, cy + r)
    poly = [tuple(p) for p in area]
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    scale = 0.5 * min(max(xs) - min(xs), max(ys) - min(ys)) or 1.0

    def mask(x, y):
        inside, best = False, 1e9
        for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
            if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
                inside = not inside
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1.0)))
            best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
        return (best if inside else -best) / scale
    return mask, (min(xs), max(xs), min(ys), max(ys))


# ------------------------------------------------------------------ the ground
class Land:
    """A landscape's ground, one piece with its base (hq.py's ground_tile): base(x, y) is its height
    above G before any feature (a gentle meadow by default); mountain(), cliff() and meander_river()
    add to it; build() lays the tile and each feature's dressing (water, reeds, talus). z(x, y) is the
    finished ground's height above G, clear(x, y, r) whether a spot is free for a tree or a tussock.
    grass: the meadow's colour and its second tone (a quiet mottle, never patches)."""

    def __init__(self, base=None, grass=('#6f9a43', '#79a34a'), earth='#7a5f42', cut='#5f4a35', flat=False):
        self.base = base if base is not None else (lambda x, y: 0.006 * _nz(x * 1.6, y * 1.6, 3.7))
        self.feats = []
        self.taken = {}
        self.ob = None
        self.flat = flat
        self.mats = [] if flat else [
            material(_uid('scGrass'), grass[0], 0.92, vary=grass[1], vary_scale=5.0, bump=0.15, bump_scale=320.0),
            material(_uid('scEarth'), earth, 0.95, vary=_shade(earth, 0.9), vary_scale=40.0, bump=0.3, bump_scale=300.0),
            material(_uid('scCut'), cut, 0.95, vary=_shade(cut, 0.88), vary_scale=30.0, bump=0.2, bump_scale=200.0)]

    def add(self, feat):
        self.feats.append(feat)
        self.feats.sort(key=lambda f: f.order)
        return feat

    def mat(self, m):
        self.mats.append(m)
        return len(self.mats) - 1

    def z(self, x, y):
        z = self.base(x, y)
        for f in self.feats:
            z = f.shape(x, y, z)
        return z

    def z_upto(self, feat, x, y):
        """The height with only the features before `feat`."""
        z = self.base(x, y)
        for f in self.feats:
            if f is feat:
                break
            z = f.shape(x, y, z)
        return z

    def ground(self, x, y, r=0.0):
        """The lowest ground under a footprint of radius r (so nothing floats on a slope)."""
        if r <= 0.0:
            return self.z(x, y)
        return min(self.z(x + r * i, y + r * j) for i, j in ((0, 0), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)))

    def slope(self, x, y, e=0.008):
        return math.hypot(self.z(x + e, y) - self.z(x - e, y), self.z(x, y + e) - self.z(x, y - e)) / (2 * e)

    def pick(self, z, nzv, x, y):
        for f in reversed(self.feats):
            i = f.pick(z, nzv, x, y)
            if i is not None:
                return i
        if math.hypot(x, y) > RIM_IN:
            return 0                                                      # grass at the rim, so the base's side is grass
        return 1 if nzv < 0.45 else 0

    def occupy(self, x, y, r):
        self.taken.setdefault((int(math.floor(x / 0.1)), int(math.floor(y / 0.1))), []).append((x, y, r))

    def clear(self, x, y, r=0.0, margin=0.03):
        if math.hypot(x, y) + r > REACH - margin:
            return False
        if not all(f.clear(x, y, r) for f in self.feats):
            return False
        cx, cy = int(math.floor(x / 0.1)), int(math.floor(y / 0.1))
        return not any(math.hypot(x - ox, y - oy) < 0.8 * (r + orr) for i in (-1, 0, 1) for j in (-1, 0, 1)
                       for ox, oy, orr in self.taken.get((cx + i, cy + j), ()))

    def build(self, rings=300, segs=900):
        """Lays the ground tile (its cut side in the earth's colour) and each feature's dressing."""
        self.ob = ground_tile(self.z, self.mats, self.pick, rings=rings, segs=segs)   # the side in the top's own colour
        for f in self.feats:
            f.dress()
        return self.ob


_FLAT = []


def _flat():
    if not _FLAT:
        _FLAT.append(Land(base=lambda x, y: 0.0, flat=True))
    return _FLAT[0]


# ------------------------------------------------------------------ the river
def _water_cut(name, colour, top, bottom):
    """Water in section at the tile's edge: matte, darkening with depth, casting no shadow."""
    mat = material(name, _shade(colour, 0.9), 0.75)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + bottom
    span.inputs['From Max'].default_value = G + top
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = hq.lin(_shade(colour, 0.8))
    ramp.color_ramp.elements[1].color = hq.lin(_shade(colour, 0.95))
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    through = n.new('ShaderNodeBsdfTransparent')
    mix = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], mix.inputs[0])
    l.new(bsdf.outputs[0], mix.inputs[1])
    l.new(through.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


class _River:
    order = 1

    def __init__(self, land, points, width, depth, level, wiggle, seed, bar, reeds, riffles, colour, reed_h):
        self.land, self.width, self.seed, self.bar, self.reeds, self.riffles, self.colour = land, width, seed, bar, reeds, riffles, colour
        self.level = level
        self.depth = min(depth, (level + 0.07) / 1.3)          # the bed and the water's cut stay above the wooden base
        self.reed_h = reed_h or 0.45 * width
        self.bar_h = min(0.25 * self.depth, 0.06 * width + 0.003)
        rng = random.Random(seed)
        pts = [tuple(p) for p in points]
        for end in (0, -1):                                    # an end near or past the edge runs on off the tile
            p, q = pts[end], pts[1 if end == 0 else -2]
            if math.hypot(*p) > PLINTH_R - 0.35:
                dx, dy = p[0] - q[0], p[1] - q[1]
                L = math.hypot(dx, dy) or 1.0
                new = (p[0] + 0.45 * dx / L, p[1] + 0.45 * dy / L)
                if end == 0:
                    pts.insert(0, new)
                else:
                    pts.append(new)
        ctrl, ds0 = _resample(_spline(pts), 0.004)
        CF = _frames(ctrl)
        # meanders: a sine-generated curve about the general line, its wavelength (about eleven widths)
        # and swing wandering, so no two bends match; then centred on the line again
        lam0 = 11.0 * width
        omega = min(1.3, 1.05 * wiggle)
        theta, y, ys = rng.uniform(0.0, 2 * math.pi), 0.0, []
        for k in range(len(ctrl)):
            s = k * ds0
            theta += 2 * math.pi * ds0 / (lam0 * max(0.45, 1.0 + 0.9 * _nz(s / (0.9 * lam0), seed, 1.7)))
            om = omega * max(0.15, 0.7 + 1.1 * _nz(s / (0.8 * lam0), seed, 4.1))
            sk = 0.35 * _nz(s / (1.2 * lam0), seed, 6.2)                 # bends skewed up or down the valley, or fattened
            ang = max(-1.35, min(1.35, om * math.sin(theta) + om ** 3 * sk * math.sin(3 * theta)))
            y += math.tan(ang) * ds0
            ys.append(y)
        mean = _smooth(ys, max(1, int(lam0 / ds0 / 2)))
        # and the meander belt itself wandering slowly from side to side
        P = [(f[0] + f[2] * (yy - m + 0.5 * wiggle * lam0 * _nz(k * ds0 / (2.5 * lam0), seed, 12.0)),
              f[1] + f[3] * (yy - m + 0.5 * wiggle * lam0 * _nz(k * ds0 / (2.5 * lam0), seed, 12.0)))
             for k, (f, yy, m) in enumerate(zip(CF, ys, mean))]
        self.P, self.ds = _resample(P, 0.004)
        self.F = _frames(self.P)
        self.kd = _kd(self.P)
        N = len(self.P)
        head = [math.atan2(f[5], f[4]) for f in self.F]
        for k in range(1, N):
            while head[k] - head[k - 1] > math.pi:
                head[k] -= 2 * math.pi
            while head[k] - head[k - 1] < -math.pi:
                head[k] += 2 * math.pi
        kap = [0.0] + [(head[k + 1] - head[k - 1]) / (2 * self.ds) for k in range(1, N - 1)] + [0.0]
        kap = _smooth(kap, max(1, int(0.8 * width / self.ds)))
        self.b, self.ins, self.hwIn, self.hwOut, self.barW, self.reach = [], [], [], [], [], []
        for k in range(N):
            s = k * self.ds
            b = sst(0.1, 0.45, abs(kap[k]) * width)                  # how tight the bend
            hw = 0.5 * width * (1.0 + 0.22 * _nz(s / (2.5 * width), seed, 7.3)) * (1.0 + 0.2 * b)
            bw = width * (0.12 + 1.25 * b) * (1.0 + 0.3 * _nz(s / (1.5 * width), seed, 9.1))
            self.b.append(b)
            self.ins.append(1.0 if kap[k] >= 0.0 else -1.0)           # the bend's inside: +1 the left
            self.hwIn.append(hw * (1.0 - 0.4 * b))
            self.hwOut.append(hw * (1.0 + 0.06 * b))
            self.barW.append(bw)
            self.reach.append(hw + bw + 1.0 * width)
        side = material(_uid('scWaterSide'), _shade(colour, 0.85), 0.75)
        side['own_cut'] = True                                         # the base's side keeps the river's colour, never merged into the grass's
        self.i_side = land.mat(side)
        self.i_bed = land.mat(material(_uid('scBed'), '#5a5040', 0.9, vary='#4c4436', vary_scale=30.0))
        self.i_bank = land.mat(material(_uid('scBank'), '#6e5539', 0.95, vary='#5f4a33', vary_scale=60.0, bump=0.4, bump_scale=260.0))
        if bar == 'pebble':
            self.i_bar = land.mat(material(_uid('scPebbleBar'), '#a39a86', 0.9, vary='#8f8776', vary_scale=90.0, bump=0.5, bump_scale=500.0))
        else:
            self.i_bar = land.mat(material(_uid('scSandBar'), '#d8c294', 0.92, vary='#cbb382', vary_scale=40.0, bump=0.25, bump_scale=420.0))

    def local(self, x, y):
        """(sample, distance from the line, across towards the bend's inside)."""
        _, k, d = self.kd.find((x, y, 0.0))
        f = self.F[k]
        return k, d, ((x - f[0]) * f[2] + (y - f[1]) * f[3]) * self.ins[k]

    def wet(self, x, y):
        """Whether (x, y) is under the water's surface (the water mesh's own test): the shoreline at the rim."""
        _, k, d = self.kd.find((x, y, 0.0))
        return d < max(self.hwIn[k], self.hwOut[k]) * 1.08 + 0.012

    def shape(self, x, y, zn):
        _, k, d = self.kd.find((x, y, 0.0))
        if d > self.reach[k]:
            return zn
        f = self.F[k]
        v = ((x - f[0]) * f[2] + (y - f[1]) * f[3]) * self.ins[k]
        hi, ho, b, lv, w = self.hwIn[k], self.hwOut[k], self.b[k], self.level, self.width
        if -ho <= v <= hi:                                             # the bed: shelving from the inside, deepest under the cut bank
            p = (hi - v) / (hi + ho)
            al, be = 1.0 + 1.6 * b, 1.0 - 0.5 * b
            ps = al / (al + be)
            z = lv - self.depth * (1.0 + 0.3 * b) * (p ** al * (1.0 - p) ** be) / (ps ** al * (1.0 - ps) ** be)
        elif v > hi:                                                   # the inside: a bar shelving out of the water, then a soft bank
            e, bw = v - hi, self.barW[k]
            if e < bw:
                z = lv + self.bar_h * (e / bw) ** 0.7
            else:
                z = lv + self.bar_h + (zn - lv - self.bar_h) * sst(bw, bw + 0.7 * w, e)
        else:                                                          # the outside: a cut bank, steep where the bend is tight
            e = -v - ho
            z = lv + (zn - lv) * sst(0.0, w * (0.8 - 0.65 * b), e)
        z = min(zn, z)
        if z < lv - 0.0006 and math.hypot(x, y) > RIM_BED:            # at the rim the bed comes up under the water, so no lip of it shows
            z = lv - 0.0006
        return z

    def pick(self, z, nzv, x, y):
        k, d, v = self.local(x, y)
        if d > self.reach[k]:
            return None
        if math.hypot(x, y) > RIM_IN:                                    # at the rim only water or grass, never a cut bank: a shoreline test
            return self.i_side if self.wet(x, y) else None
        if z < self.level + 0.0008:
            return self.i_bed
        e = v - self.hwIn[k]
        if e > -0.002 and e < self.barW[k] * 1.05 and z < self.level + self.bar_h + 0.002:
            return self.i_bar
        if nzv < 0.75 and d < self.reach[k] - 0.3 * self.width:
            return self.i_bank
        return None

    def clear(self, x, y, r):
        _, k, d = self.kd.find((x, y, 0.0))
        return d > self.reach[k] * 0.85 + r

    def at(self, k, v):
        """The point v across from sample k, towards the bend's inside."""
        f = self.F[k]
        return f[0] + f[2] * v * self.ins[k], f[1] + f[3] * v * self.ins[k]

    def dress(self):
        rng = random.Random(self.seed + 101)
        w, lv, N = self.width, self.level, len(self.P)
        # the water: level, under the banks, and cut clean at the tile's edge over a matte section
        R_EDGE = PLINTH_R - 0.005
        NR, NS = 250, 720
        bottom = -hq.TURF + 0.002                                       # down to the wooden band: water stays water
        mat = material(_uid('scWater'), self.colour, 0.1, vary=_shade(self.colour, 1.15), vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
        cut = _water_cut(_uid('scWaterCut'), self.colour, lv, bottom)
        V, F, idx, vid = [], [], [], {}

        def vert(i, j):
            key = (i, j % NS) if i else (0, 0)
            if key not in vid:
                r, a = R_EDGE * i / NR, 2 * math.pi * key[1] / NS
                vid[key] = len(V)
                V.append((r * math.cos(a), r * math.sin(a), G + lv))
            return vid[key]

        def wet(r, a):
            return self.wet(r * math.cos(a), r * math.sin(a))
        edge = []
        for i in range(NR):
            r = R_EDGE * (i + 0.5) / NR
            for j in range(NS):
                if not wet(r, 2 * math.pi * (j + 0.5) / NS):
                    continue
                F.append((vert(0, 0), vert(1, j), vert(1, j + 1)) if i == 0 else (vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
                idx.append(2 if i == NR - 1 else 0)                      # the last ring matte, as a glossy top is over the base's edge
                if i == NR - 1:
                    edge.append(j)
        for j in edge:
            a0, a1 = 2 * math.pi * j / NS, 2 * math.pi * (j + 1) / NS
            b0 = len(V)
            V += [(R_EDGE * math.cos(a0), R_EDGE * math.sin(a0), G + bottom), (R_EDGE * math.cos(a1), R_EDGE * math.sin(a1), G + bottom)]
            F.append((vert(NR, j), b0, b0 + 1, vert(NR, j + 1)))
            idx.append(1)
        _mesh(_uid('scRiver'), V, F, [mat, cut, hq.matte_twin(mat)], idx, smooth=False)

        # riffles on the straighter runs: a line of stones across, white water breaking over them, tongues trailing
        far = int(2.0 * w / self.ds)
        cands = [k for k in range(far, N - far, 3) if math.hypot(*self.P[k]) < REACH - 0.3
                 and max(self.b[max(0, k - far):k + far]) < 0.15]
        rng.shuffle(cands)
        spots = []
        for k in cands:
            if len(spots) >= self.riffles:
                break
            if all(abs(k - o) * self.ds > 7.0 * w for o in spots):
                spots.append(k)
        SV, SF, FOAM = [], [], []
        for n, k in enumerate(spots):
            hi, ho = self.hwIn[k], self.hwOut[k]
            tx, ty = self.F[k][4], self.F[k][5]
            for j in range(5):
                v = -0.8 * ho + 1.6 * (hi + ho) / 2 * j / 4 + rng.uniform(-0.1, 0.1) * w
                x, y = self.at(k, v)
                u, r = rng.uniform(-0.1, 0.1) * w, w * rng.uniform(0.09, 0.14)
                _stone(SV, SF, (x + u * tx, y + u * ty, G + lv - 0.3 * r), 1.2 * r, r, 0.55 * r, rng.uniform(0.0, 3.0), 20.0 + 5 * n + j)
            j = 0
            v = -0.85 * ho
            while v < 0.85 * hi:
                x, y = self.at(k, v)
                u = rng.uniform(0.2, 0.4) * w
                FOAM.append(((x + u * tx, y + u * ty, G + lv), w * rng.uniform(0.09, 0.13), 0.16))
                v += 0.16 * w
            for j in range(4):
                v = -0.6 * ho + (hi + ho) * 0.4 * j / 3 + rng.uniform(-0.08, 0.08) * w
                r = w * rng.uniform(0.08, 0.12)
                for i in range(1 + rng.randrange(4)):
                    u = 0.5 * w + 0.17 * w * i
                    v += rng.uniform(-0.08, 0.08) * w
                    x, y = self.at(k, v)
                    FOAM.append(((x + u * tx, y + u * ty, G + lv), r - 0.012 * w * i, 0.14))
        # stones half in the water along its edges, away from the bars
        stones = []
        for _ in range(600):
            if len(stones) >= 14:
                break
            k, side = rng.randrange(N), rng.choice((-1.0, 1.0))
            if math.hypot(*self.P[k]) > REACH - 0.15 or (side > 0 and self.barW[k] > 0.35 * w) or any(abs(k - o) * self.ds < 1.5 * w for o in spots):
                continue
            v = side * ((self.hwIn[k] if side > 0 else self.hwOut[k]) + rng.uniform(-0.2, 0.05) * w)
            x, y = self.at(k, v)
            if all(math.hypot(x - ex, y - ey) > 1.5 * w for ex, ey in stones):
                stones.append((x, y))
                r = w * rng.uniform(0.1, 0.18)
                _stone(SV, SF, (x, y, G + lv - 0.2 * r), 1.2 * r, r, 0.6 * r, rng.uniform(0.0, 3.0), 40.0 + len(stones))
        if SV:
            _mesh(_uid('scRiverStones'), SV, SF, [material(_uid('scStone'), '#8b867a', 0.8, vary='#79746a', vary_scale=60.0)])
        if FOAM:
            blob_cloud(_uid('scRiffles'), material(_uid('scFoam'), '#eef5f4', 0.6), FOAM, subdivisions=3)
        # pebbles on the bars
        PEB = ([], [])
        for _ in range(4000):
            if len(PEB[0]) + len(PEB[1]) >= (90 if self.bar == 'pebble' else 24):
                break
            k = rng.randrange(N)
            if self.barW[k] < 0.4 * w:
                continue
            e = self.barW[k] * rng.uniform(0.08, 0.9)
            x, y = self.at(k, self.hwIn[k] + e)
            r = w * rng.uniform(0.025, 0.055)
            if math.hypot(x, y) > REACH - 0.05:
                continue
            PEB[rng.random() < 0.4].append(((x, y, G + self.land.z(x, y) + 0.15 * r), r, 0.55))
        for n, (pebs, c) in enumerate(zip(PEB, ('#b3aa96', '#7f786b'))):
            if pebs:
                blob_cloud(_uid('scPebbles'), material(_uid('scPebble'), c, 0.85), pebs, subdivisions=1)
        # sedges and reeds in drifts along the soft banks, open grass between; none on the cut banks or the bars
        RV, RF = ([], []), ([], [])
        clumps, grid = 0, {}
        cell = self.reed_h
        for _ in range(self.reeds * 60):
            if clumps >= self.reeds:
                break
            k, side = rng.randrange(N), rng.choice((-1.0, 1.0))
            s = k * self.ds
            inside = side > 0
            if (not inside and self.b[k] > 0.35) or (inside and self.barW[k] > 0.3 * w):
                continue
            drift = _nz(s / (3.0 * w), side * 5.0, 4.0 + self.seed)
            if rng.random() > (0.9 if drift > -0.1 else 0.05):
                continue
            half = self.hwIn[k] if inside else self.hwOut[k]
            v = side * (half + (self.barW[k] if inside else 0.0) + rng.uniform(-0.05, 0.45) * w)
            x, y = self.at(k, v)
            if math.hypot(x, y) > REACH - 0.04 - self.reed_h:
                continue
            gx, gy = int(x // cell), int(y // cell)
            if any(math.hypot(x - ox, y - oy) < 0.55 * self.reed_h for i in (-1, 0, 1) for j in (-1, 0, 1) for ox, oy in grid.get((gx + i, gy + j), ())):
                continue
            grid.setdefault((gx, gy), []).append((x, y))
            t = rng.random() < 0.3
            _sedge(RV[t], RF[t], x, y, self.land.z(x, y) - 0.1 * self.reed_h, self.reed_h * rng.uniform(0.8, 1.15), rng)
            clumps += 1
        for n, c in enumerate(('#567a2c', '#7f9140')):
            if RV[n]:
                _mesh(_uid('scSedge'), RV[n], RF[n], [material(_uid('scSedgeMat'), c, 0.85)])


def meander_river(land, points, width=0.09, depth=0.03, level=-0.025, wiggle=1.0, seed=3, bar='sand', reeds=140,
                  riffles=2, colour='#4a857c', reed_h=None):
    """A natural river or stream carved into `land`, from upstream to downstream through `points` (its
    general line; give an end at or past the edge for it to run off the tile there). It meanders about
    that line in bends of wandering length and swing (`wiggle` 0 to 1.2); its width varies and widens
    round the bends; each bend has a cut bank of bare earth on its outside, deepest water under it, and
    a `bar` ('sand' or 'pebble') shelving out of the water on its inside; low soft grassy banks
    elsewhere with sedges or reeds in drifts (`reeds` clumps, `reed_h` tall); `riffles` of white water
    over stones on the straighter runs; stones along its edges. The water lies level at `level` above G
    (keep the ground round it higher) and meets the tile's edge in a clean flat matte cut, no lip.
    Returns the river (its .P line, .local(x, y))."""
    return land.add(_River(land, points, width, depth, level, wiggle, seed, bar, reeds, riffles, colour, reed_h))


# ------------------------------------------------------------------ the cliff
class _Cliff:
    order = 0

    def __init__(self, land, points, height, seed, colours, talus_colour, fade, back):
        import numpy as np
        self.land, self.H, self.seed = land, height, seed
        rng = random.Random(seed)
        pts = _spline(points, 12) if len(points) > 2 else [tuple(p) for p in points]
        self.P, self.ds = _resample(pts, 0.004)
        self.F = _frames(self.P)
        self.kd = _kd(self.P)
        N = len(self.P)
        L = self.ds * (N - 1)
        fl = fade * L
        sc = height / 0.22
        self.T, self.Tng, self.bk, self.wf, self.th, self.tw, self.gu = [], [], [], [], [], [], []
        for k in range(N):
            s = k * self.ds
            x, y = self.P[k]
            # its ends lose height and lie back into slopes inside the tile; near the edge it dies away too
            taper = sst(0.0, fl, s) * sst(L, L - fl, s) * (1.0 - sst(PLINTH_R - 0.34, PLINTH_R - 0.14, math.hypot(x, y)))
            rb = _nz(s / 0.16, seed, 2.2) + 0.35 * _nz(s / 0.06, seed, 3.3)
            bu, gu = sst(0.12, 0.35, rb), sst(0.15, 0.38, -rb)          # buttresses standing out, gullies cut back
            tng = height * taper * (1.0 + 0.1 * _nz(s / 0.3, seed, 4.4))
            t = tng * (1.0 - 0.4 * gu)
            self.Tng.append(tng)
            self.T.append(t)
            self.gu.append(gu)
            self.bk.append((0.035 * gu - 0.012 * bu) * sc * taper)
            self.wf.append(t * (0.22 + 0.9 * (1.0 - taper)) + 0.004)
            self.th.append(t * (0.08 + 0.5 * gu))                        # talus heaped in cones below the gullies
            self.tw.append(t * (0.08 + 0.5 * gu) * 2.6 + 0.012)
        # the plateau far behind the brink: a smooth average of the crest's height (no seams where the
        # nearest point of the line jumps)
        sub = list(range(0, N, 3))
        px = np.array([self.P[k][0] for k in sub])
        py = np.array([self.P[k][1] for k in sub])
        tv = np.array([self.Tng[k] for k in sub])
        xs = np.linspace(-1.5, 1.5, 241)
        GX, GY = np.meshgrid(xs, xs)
        d2 = (GX[..., None] - px) ** 2 + (GY[..., None] - py) ** 2
        wgt = np.exp(-d2 / 0.25 ** 2)
        reach = back if back else 1.2                                     # how far back the high ground runs before it falls away
        c = 0.25 * math.sqrt(math.pi) / (3 * self.ds) * math.exp(-(reach / 0.25) ** 2)
        self.PF = ((wgt * tv).sum(axis=2) / (wgt.sum(axis=2) + c)).tolist()   # dies away smoothly behind and past the ends
        # the beds: hard and soft by turns, of uneven thickness, each its own rock
        nt = len(colours)
        self.beds = []
        z, last_hard, last_tone = -0.05 * height, False, -1
        while z < height * 1.35:
            t = height * rng.uniform(0.08, 0.2)
            hard = rng.random() < (0.35 if last_hard else 0.7)
            tone = rng.choice([i for i in range(nt) if i != last_tone] or [0])
            self.beds.append((z, t, hard, tone))
            z += t
            last_hard, last_tone = hard, tone
        self.R = 0.05 * height                                            # how far a hard bed stands out
        self.jw = 0.02 * sc                                               # the joints' spacing
        self.i_rock = [land.mat(scenery_rock(_uid('scBed'), c, scale=0.1 * sc, bump=0.6)) for c in colours]
        self.i_scree = land.mat(scenery_rock(_uid('scScree'), talus_colour, scale=0.05 * sc, bump=0.9, ao=0.015))
        self.talus_colour = talus_colour

    def frame(self, x, y):
        _, k, _ = self.kd.find((x, y, 0.0))
        f = self.F[k]
        d = (x - f[0]) * f[2] + (y - f[1]) * f[3]
        along = (x - f[0]) * f[4] + (y - f[1]) * f[5]
        beyond = (k == 0 and along < 0.0) or (k == len(self.P) - 1 and along > 0.0)
        return k, d, beyond

    def far(self, x, y):
        fx, fy = (x + 1.5) / 0.0125, (y + 1.5) / 0.0125
        i, j = min(239, max(0, int(fx))), min(239, max(0, int(fy)))
        tx, ty = min(1.0, max(0.0, fx - i)), min(1.0, max(0.0, fy - j))
        g = self.PF
        return (g[j][i] * (1 - tx) * (1 - ty) + g[j][i + 1] * tx * (1 - ty) + g[j + 1][i] * (1 - tx) * ty + g[j + 1][i + 1] * tx * ty)

    def plateau(self, x, y, k, d):
        bk = self.bk[k]
        zc = self.T[k] + (self.Tng[k] - self.T[k]) * sst(bk, bk + 0.05, d)    # rising again behind a gully's head
        zc += (self.far(x, y) - zc) * sst(0.0, 0.1, d - bk)
        zc += 0.0025 * (0.6 + _nz(x * 22.0, y * 22.0, self.seed + 0.5)) * sst(0.0, 0.03, zc)
        return zc * (1.0 - sst(PLINTH_R - 0.36, PLINTH_R - 0.04, math.hypot(x, y)))

    def shape(self, x, y, z):
        k, d, beyond = self.frame(x, y)
        if d >= self.bk[k]:
            return z + self.plateau(x, y, k, d)                           # past the ends too: it falls away there, no step
        if beyond:
            return z
        T, bk = self.T[k], self.bk[k]
        if d < bk - self.wf[k] - self.tw[k] - 0.01:
            return z
        ramp = T * sst(bk - 0.012, bk, d)                                 # behind the wall's face, hidden by it
        e = (bk - self.wf[k]) - d
        tal = self.th[k] if e <= 0.0 else self.th[k] * max(0.0, 1.0 - e / self.tw[k]) ** 1.6
        tal += 0.003 * _nz(x * 30.0, y * 30.0, self.seed + 2.5) * sst(0.0, 0.01, tal)
        return z + max(ramp, tal)

    def pick(self, z, nzv, x, y):
        k, d, beyond = self.frame(x, y)
        if beyond or self.T[k] < 0.003:
            return None
        bk = self.bk[k]
        if d >= bk:
            return self.i_rock[0] if d - bk < 0.008 and nzv < 0.8 else None
        e = (bk - self.wf[k]) - d
        if e < -0.002:
            return self.i_rock[0]
        if e < self.tw[k] and self.th[k] * max(0.0, 1.0 - e / self.tw[k]) ** 1.6 > 0.004 + 0.003 * _nz(x * 30.0, y * 30.0, self.seed + 3.5):
            return self.i_scree
        return None

    def clear(self, x, y, r):
        k, d, beyond = self.frame(x, y)
        if beyond or self.T[k] < 0.004:
            return True
        bk = self.bk[k]
        return not (bk - self.wf[k] - 0.7 * self.tw[k] - r < d < bk + 0.03 + r)

    def bounds(self, s):
        dip = 0.2 * self.H * _nz(s / 0.7, self.seed, 5.5)
        out, prev = [], -1e9
        for i, (z0, t, hard, tone) in enumerate(self.beds):
            prev = max(prev, z0 + dip + t * (1.5 * _nz(s / 0.2, self.seed + 0.37 * i, 6.6) + 0.5 * _nz(s / 0.07, self.seed + 0.37 * i, 7.7)))   # a bed thins to nothing: it pinches out
            out.append(prev)
        return out

    def relief(self, s, zr, b, bnds):
        z0, t, hard, tone = self.beds[b]
        lo = bnds[b]
        hi = bnds[b + 1] if b + 1 < len(bnds) else lo + t
        f = (zr - lo) / max(hi - lo, 1e-4)
        if hard:                                                          # a hard bed stands out, jointed into chunky blocks
            u = s / self.jw + 0.37 * b + 0.15 * _nz(zr / 0.03, b, 8.8)
            tri = abs(2.0 * (u - math.floor(u + 0.5)))
            o = self.R * (0.5 + 0.5 * tri) * (1.0 - 0.35 * sst(0.8, 1.0, f))
        else:                                                             # a soft one weathers back into a slope
            o = -0.4 * self.R * math.sin(math.pi * min(1.0, max(0.0, f)))
        return o + 0.18 * self.R * _nz(s / 0.025, zr / 0.025, self.seed)

    def dress(self):
        rng = random.Random(self.seed + 7)
        N = len(self.P)
        rows = max(24, min(90, int(self.H / 0.004)))
        V, F, idx = [], [], []
        cols = []
        for k in range(N):
            T = self.T[k]
            if T < 0.004:
                cols.append(None)
                continue
            x, y, nx, ny = self.F[k][:4]
            s = k * self.ds
            bk, wf = self.bk[k], self.wf[k]
            ztop = self.land.z_upto(self, x + nx * bk, y + ny * bk) + T
            zin = self.land.z_upto(self, x + nx * (bk - wf), y + ny * (bk - wf))
            zfoot = zin - 0.012
            bnds = self.bounds(s)
            col, tones = [], []
            for j in range(rows + 1):
                t = j / rows
                zz = zfoot + (ztop - zfoot) * t
                zr = zz - zin
                b = 0
                while b + 1 < len(bnds) and bnds[b + 1] <= zr:
                    b += 1
                out = self.relief(s, zr, b, bnds) * (1.0 - sst(0.88, 1.0, t))
                dd = bk - wf * (1.0 - t) ** 1.3 - out
                col.append(len(V))
                V.append((x + nx * dd, y + ny * dd, G + zz))
                tone = self.beds[b][3] + (1 if _nz(s / 0.35, self.seed + 10.0 + b, 0.5) > 0.22 else 0)
                tones.append(self.i_rock[tone % len(self.i_rock)])
            for dd, dz in ((0.003, -0.003), (0.01, -0.009)):            # the top rounding back under the plateau's turf
                col.append(len(V))
                V.append((x + nx * (bk + dd), y + ny * (bk + dd), G + ztop + dz))
                tones.append(tones[-1])
            cols.append((col, tones))
        for k in range(N - 1):
            if cols[k] is None or cols[k + 1] is None:
                continue
            a, b = cols[k][0], cols[k + 1][0]
            for j in range(len(a) - 1):
                F.append((a[j], b[j], b[j + 1], a[j + 1]))
                idx.append(cols[k][1][j])
        mats = self.land.mats
        _mesh(_uid('scCliff'), V, F, mats, idx, smooth=False)
        # blocks fallen onto the talus, heaped most below the gullies, strewn where the ends break down
        BV, BF = [], []
        weights = [(0.3 + self.gu[k]) * self.T[k] for k in range(N)]
        total = sum(weights)
        n = min(90, int(45 * self.ds * N / 0.22 * self.H / 0.22) + 10)
        sc = self.H / 0.22
        for _ in range(n if total > 0 else 0):
            pick_, k = rng.uniform(0.0, total), 0
            while k < N - 1 and pick_ > weights[k]:
                pick_ -= weights[k]
                k += 1
            x, y, nx, ny = self.F[k][:4]
            e = rng.uniform(0.0, 0.8) ** 1.5 * self.tw[k]
            d = self.bk[k] - self.wf[k] - e
            bx, by = x + nx * d, y + ny * d
            r = rng.uniform(0.004, 0.011) * sc * (1.3 if e < 0.3 * self.tw[k] else 1.0)
            if math.hypot(bx, by) + r > REACH - 0.03:
                continue
            _block(BV, BF, bx, by, self.land.ground(bx, by, 0.6 * r), r, rng)
        if BV:
            _mesh(_uid('scTalusBlocks'), BV, BF, [scenery_rock(_uid('scBlock'), self.talus_colour, scale=0.03, bump=0.6, ao=0.01)], smooth=False)


def cliff(land, points, height=0.22, seed=7, colours=('#8f8170', '#a39581', '#7b6e60', '#968672'), talus='#8a8070', fade=0.3, back=0.5):
    """A cliff or escarpment carved into `land` along `points`, its high ground on the left looking
    along them (so the face looks right). Its beds thicken, thin and pinch out, change rock along the
    way, the hard ones standing out jointed into chunky blocks, the soft ones weathered back; buttresses
    stand out between gullies cut back into the brink; talus is heaped at its foot (most below the
    gullies) with fallen blocks. Over the last `fade` of its length at each end it loses height and
    lies back until it is a slope, and it dies away before the tile's edge: never a sheared face at the
    rim. The high ground runs back `back` before falling away (None: on to near the edge). `colours`:
    the beds' rocks (one is chosen per bed, never stripes in order)."""
    return land.add(_Cliff(land, points, height, seed, list(colours), talus, fade, back))


rock_wall = cliff


# ------------------------------------------------------------------ the mountain
class _Mountain:
    order = 0

    def __init__(self, land, centre, radius, height, seed, snowline, ribs, rock, snow, scree):
        cx, cy = centre
        lim = PLINTH_R - 0.08
        if math.hypot(cx, cy) + radius * 1.2 > lim:
            radius = max(0.1, (lim - math.hypot(cx, cy)) / 1.2)
            print(f'scenery.mountain: radius cut to {radius:.3f} to keep it inside the tile')
        rng = random.Random(seed)
        self.c, self.R, self.Hh, self.seed, self.snowline = (cx, cy), radius, height, seed, snowline
        self.rmax = radius * 1.2
        self.ribs = ribs
        # the ridges: a main crest, bent, its summit off-centre and a shoulder summit along it, and spurs
        # (arêtes) branching off it to both sides, each kinked, falling to the foot; the faces fall from
        # every ridge and meet in couloirs between them
        slope = height / (0.7 * radius)
        ua = rng.uniform(0.0, 2 * math.pi)
        ux, uy = math.cos(ua), math.sin(ua)
        main = []
        for k, (u, hgt) in enumerate(zip((-0.62, -0.2, 0.22, 0.6), rng.choice(((0.5, 0.82, 1.0, 0.55), (0.55, 1.0, 0.78, 0.48))))):
            v = rng.uniform(-0.14, 0.14) * radius
            main.append((cx + u * radius * ux - v * uy, cy + u * radius * uy + v * ux, hgt * height))
        self.segs = []

        def seg(p0, p1, i):
            self.segs.append((p0[0], p0[1], p1[0], p1[1], p0[2], p1[2], slope * rng.uniform(0.85, 1.15), i))
        for k in range(3):
            seg(main[k], main[k + 1], k)
        n = 3
        for end, prev in ((main[0], main[1]), (main[-1], main[-2])):       # the crest running on down at each end
            dx, dy = end[0] - prev[0], end[1] - prev[1]
            L = math.hypot(dx, dy) or 1.0
            tip = (end[0] + 0.45 * radius * dx / L, end[1] + 0.45 * radius * dy / L, 0.06 * height)
            seg(end, tip, n)
            n += 1
        side = rng.choice((-1.0, 1.0))
        for k in range(1, 3):
            for frac in (0.0, 0.5):                                       # spurs from the crest's turns and middles, sides alternating
                (x0, y0, h0), (x1, y1, h1) = main[k], main[k + 1]
                if frac and rng.random() < 0.35:
                    continue
                bx, by, bh = x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac, h0 + (h1 - h0) * frac
                side = -side
                a = math.atan2(uy, ux) + side * (math.pi / 2 + rng.uniform(-0.55, 0.55))
                L = radius * rng.uniform(0.65, 1.0)
                kink = (bx + 0.5 * L * math.cos(a), by + 0.5 * L * math.sin(a), bh * rng.uniform(0.45, 0.6))
                a += rng.uniform(-0.45, 0.45)
                tx, ty = kink[0] + 0.5 * L * math.cos(a), kink[1] + 0.5 * L * math.sin(a)
                far = math.hypot(tx - cx, ty - cy) / (0.95 * radius)
                if far > 1.0:                                             # kept inside the mountain's foot
                    tx, ty = cx + (tx - cx) / far, cy + (ty - cy) / far
                tip = (tx, ty, 0.05 * height)
                seg((bx, by, bh), kink, n)
                seg(kink, tip, n + 1)
                n += 2
        a = rng.uniform(0.0, 2 * math.pi)                                 # the rock's beds dip one way: ledges across the faces
        self.dip = (0.7 * height / radius * math.cos(a), 0.7 * height / radius * math.sin(a))
        self.i_rock = land.mat(scenery_rock(_uid('scPeakRock'), rock[0], scale=0.12, bump=0.7))
        self.i_rock2 = land.mat(scenery_rock(_uid('scPeakRock'), rock[1], scale=0.12, bump=0.7))
        self.i_snow = land.mat(material(_uid('scSnow'), snow, 0.6, vary=_shade(snow, 0.95), vary_scale=20.0, bump=0.15, bump_scale=200.0, sss=0.08))
        self.i_scree = land.mat(scenery_rock(_uid('scPeakScree'), scree, scale=0.05, bump=0.8, ao=0.015))

    def field(self, x, y):
        """The mountain's height here and how deep in a couloir."""
        cx, cy = self.c
        dx, dy = x - cx, y - cy
        rho = math.hypot(dx, dy)
        if rho >= self.rmax:
            return 0.0, 0.0
        sd, H = self.seed, self.Hh
        best, bg = -1e9, 0.0
        for x0, y0, x1, y1, h0, h1, slope, i in self.segs:
            sx, sy = x1 - x0, y1 - y0
            L2 = sx * sx + sy * sy
            t = max(0.0, min(1.0, ((x - x0) * sx + (y - y0) * sy) / L2))
            d = math.hypot(x - x0 - t * sx, y - y0 - t * sy)
            crest = h0 + (h1 - h0) * t
            if crest + 0.03 * H - 0.35 * slope * d < max(best, -0.4 * H):
                continue                                                  # well below another face: skip the noise
            a = t * math.sqrt(L2)
            crest += 0.05 * H * ((1.0 - abs(_nz(a * 9.0, i, sd + 50.0))) ** 2 - 0.45) * sst(0.15, 0.4, crest / H)   # towers and notches
            w = 0.012 + 0.02 * sst(-0.2, 0.3, _nz(a * 5.0, i, sd + 51.0))
            p = d if d > w else d * d / (2 * w) + w / 2                   # the crest rounded under its snow
            rib = (0.28 * _nz(a / self.R * 1.2 * self.ribs + 2.0 * d, d * 7.0, sd + 52.0 + i) * (0.6 + 0.8 * sst(-0.3, 0.3, _nz(a * 3.0, d * 3.0, sd + 55.0 + i)))
                   + 0.12 * _nz(a * 40.0, d * 12.0, sd + 53.0 + i))       # ribs that branch and fade down the face, never even stripes
            gully = max(0.0, 1.0 - 4.0 * abs(_nz(a / self.R * 1.7 * self.ribs, d * 1.5, sd + 54.0 + i))) ** 2 * sst(0.03, 0.12, d)
            z = crest - slope * p * (1.4 - 0.75 * sst(0.0, 0.5 * self.R, p)) * (1.0 - rib) - 0.07 * H * gully   # concave: steep high, a long foot
            if z > best:
                best, bg = z, gully
        k = 0.18 * H
        z = 0.5 * (best + math.sqrt(best * best + k * k))                 # a scree apron at the foot, never a wall onto the meadow
        z = max(0.0, z - 0.02 * H) * (1.0 - sst(0.85 * self.rmax, self.rmax, rho))
        if z <= 0.0:
            return 0.0, 0.0
        # ledges where the dipping beds cross the faces, in patches: shelves for the snow, never rings round the peak
        f = (z + self.dip[0] * dx + self.dip[1] * dy + 0.07 * H * _nz(x * 5.0, y * 5.0, sd + 4.0)) / (0.11 * H) + 0.6 * _nz(x * 2.0, y * 2.0, sd + 4.5)
        fr = f - math.floor(f)
        z += 0.07 * H * (sst(0.5, 0.82, fr) - fr) * sst(0.08, 0.2, z / H) * sst(-0.05, 0.25, _nz(x * 3.5, y * 3.5, sd + 5.0))
        z += 0.006 * H * _nz(x * 28.0, y * 28.0, sd + 6.0) * sst(0.0, 0.1, z / H)
        return max(0.0, z), bg

    def shape(self, x, y, z):
        return z + self.field(x, y)[0]

    def pick(self, z, nzv, x, y):
        mz, gully = self.field(x, y)
        if mz < 0.02 * self.Hh:
            return None
        rel = mz / self.Hh
        sl = self.snowline + 0.06 * _nz(x * 4.0, y * 4.0, self.seed + 20.0) + 0.03 * _nz(x * 15.0, y * 15.0, self.seed + 21.0)
        if rel > sl and (nzv > 0.66 + 0.05 * _nz(x * 9.0, y * 9.0, self.seed + 22.0) or (gully > 0.35 and nzv > 0.3)):
            return self.i_snow                                            # snow on the shelves and down the couloirs
        if rel > sl + 0.2 and nzv > 0.48:
            return self.i_snow
        if nzv < 0.82:
            return self.i_rock if _nz(x * 2.5, y * 2.5, self.seed + 23.0) > -0.1 else self.i_rock2
        if rel > 0.18:
            return self.i_scree
        return None

    def clear(self, x, y, r):
        return self.field(x, y)[0] < 0.42 * self.Hh

    def dress(self):
        pass


def mountain(land, centre, radius=0.6, height=0.55, seed=5, snowline=0.45, ribs=7, rock=('#6d665e', '#7a7166'), snow='#f4f6f9', scree='#8d8576'):
    """A peak or massif raised from `land` about `centre`, `radius` across its foot (kept wholly inside
    the tile; cut down to fit with a printed note if not), `height` high: an uneven outline, concave
    flanks to a sharp summit with a lower shoulder summit beside it, ribs and buttresses down its faces
    with couloirs between them, bands of cliff with shelves between. Snow lies above `snowline` (a
    share of its height, wandering) on the shelves and down the couloirs with crisp edges, and covers
    the gentler upper slopes; bare rock on the steep, scree lower down. Never a smooth cone."""
    return land.add(_Mountain(land, centre, radius, height, seed, snowline, ribs, rock, snow, scree))


# ------------------------------------------------------------------ woods
BROADLEAF = ('#3a6529', '#476f2e', '#2c4a24')
CONIFER = ('#2d4a30', '#36573a', '#284236')


def wood(land=None, area=None, kind='broadleaf', size=0.045, density=1.0, cap=260, seed=21, colours=None,
         edge=0.35, gaps=0.3, trunks=True, avoid=None):
    """A wood grouped inside `area` ((cx, cy, r), a polygon, a mask function, or None for the whole
    tile), its edge ragged by noise, a few strays out in front, glades open in it (`gaps` 0 to 1),
    thick clumps and thinner stands. Crowns are mixed in size about `size` (a crown's radius), overlap
    (closer than their radius), stand taller in the wood's middle, and fall into a few toned groups
    (`colours`, three greens). kind: 'broadleaf' (soft blob crowns), 'conifer' (narrow, ragged, drooping
    layered crowns about four times as tall as wide) or 'mixed'. Trunks show at the wood's edge. On
    `land` it keeps off rivers, cliffs, high mountain slopes and earlier woods; leave land out on a flat
    base. avoid(x, y, r) -> True keeps a spot clear (the landmark). Returns [(x, y, r)]."""
    land = land or _flat()
    mask, (x0, x1, y0, y1) = _area(area)
    rng = random.Random(seed)
    cols = colours or (CONIFER if kind == 'conifer' else BROADLEAF)
    mats = [material(_uid('scCrown'), c, 0.85, vary=_shade(c, 0.9), vary_scale=40.0, bump=0.35, bump_scale=120.0) for c in cols]
    if kind == 'mixed' and not colours:
        mats += [material(_uid('scCrown'), c, 0.85, vary=_shade(c, 0.9), vary_scale=40.0, bump=0.35, bump_scale=120.0) for c in CONIFER]
    fe, fg, ft, fc = 1.0 / (2.5 * size), 1.0 / (7.0 * size), 1.0 / (6.0 * size), 1.0 / (3.0 * size)
    trees, grid, cell = [], {}, 3.0 * size
    for _ in range(cap * 150):
        if len(trees) >= cap:
            break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        m = mask(x, y) + edge * (_nz(x * fe, y * fe, seed) + 0.5 * _nz(x * fe * 2.3, y * fe * 2.3, seed + 1.5))
        if m < 0.0 and (m < -0.12 or rng.random() > 0.05):
            continue
        if _nz(x * fg, y * fg, seed + 3.1) > 0.42 - 0.35 * gaps:
            continue
        if rng.random() > 0.3 + 0.7 * sst(-0.25, 0.2, _nz(x * fc, y * fc, seed + 4.2)):
            continue
        con = kind == 'conifer' or (kind == 'mixed' and _nz(x * ft * 0.7, y * ft * 0.7, seed + 9.0) > 0.0)
        r = size * (0.55 + 0.9 * rng.random() ** 1.7) * (0.75 if con else 1.0)
        if math.hypot(x, y) + 1.35 * r > REACH - 0.02 or not land.clear(x, y, 0.5 * r) or (avoid and avoid(x, y, r)):
            continue
        if not land.flat and land.slope(x, y) > 1.4:
            continue
        gx, gy = int(x // cell), int(y // cell)
        k = (0.62 if con else 0.5) / math.sqrt(density)
        if any(math.hypot(x - ox, y - oy) < k * (r + orr) for i in (-1, 0, 1) for j in (-1, 0, 1) for ox, oy, orr in grid.get((gx + i, gy + j), ())):
            continue
        grid.setdefault((gx, gy), []).append((x, y, r))
        tone = _nz(x * ft, y * ft, seed + 5.5) + rng.uniform(-0.12, 0.12)
        ti = 0 if tone > 0.1 else (2 if tone < -0.15 else 1)
        trees.append((x, y, r, ti + (3 if con and kind == 'mixed' and not colours else 0), con, m))
    blobs = [[] for _ in mats]
    CV, CF = [[] for _ in mats], [[] for _ in mats]
    TV, TF = [], []
    for x, y, r, ti, con, m in trees:
        z = land.ground(x, y, 0.5 * r) if not land.flat else 0.0
        if con:
            h = r * rng.uniform(3.4, 4.6) * (1.0 + 0.25 * sst(0.0, 0.5, m))
            _conifer(CV[ti], CF[ti], x, y, z, h, r, rng)
            _prism(TV, TF, x, y, z - 0.004, z + 0.2 * h, 0.1 * r, 0.07 * r, sides=5)
        else:
            cz = z + r * rng.uniform(1.1, 1.5) + 0.5 * size * sst(0.0, 0.5, m)
            blobs[ti].append(((x, y, G + cz), r * rng.uniform(0.85, 1.0), rng.uniform(0.66, 0.82)))
            for _ in range(rng.randint(2, 4)):                            # a lumpy, uneven crown, never one round floret
                a, o = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.45, 0.7) * r
                blobs[ti].append(((x + o * math.cos(a), y + o * math.sin(a), G + cz - rng.uniform(0.05, 0.4) * r), r * rng.uniform(0.42, 0.66), rng.uniform(0.65, 0.85)))
            if trunks and m < 0.3:
                _prism(TV, TF, x, y, z - 0.004, cz - 0.4 * r, 0.13 * r, 0.09 * r)
        land.occupy(x, y, r)
    for n, mat in enumerate(mats):
        if blobs[n]:
            blob_cloud(_uid('scWood'), mat, blobs[n], subdivisions=2)
        if CV[n]:
            _mesh(_uid('scConifers'), CV[n], CF[n], [mat], smooth=True)
    if TV:
        _mesh(_uid('scTrunks'), TV, TF, [M['trunk']], smooth=True)
    return [(x, y, r) for x, y, r, *_ in trees]


# ------------------------------------------------------------------ grass
def grass_drifts(land=None, area=None, size=0.028, density=1.0, cap=380, seed=31, colours=('#7f8e40', '#94954c', '#6a8a3a'), avoid=None):
    """Tussock grass in drifts that thicken and thin, a stray or two between, bare ground in between:
    3D fountains of blades `size` tall, in three tones by drift (`colours`). In `area` (as wood()) or
    over the whole tile; keeps off rivers, cliffs, high mountain slopes, woods and steep ground."""
    land = land or _flat()
    mask, (x0, x1, y0, y1) = _area(area)
    rng = random.Random(seed)
    mats = [material(_uid('scTussock'), c, 0.9, vary=_shade(c, 1.08), vary_scale=200.0) for c in colours]
    fd, fd2 = 1.0 / (16.0 * size), 1.0 / (5.0 * size)
    pts, grid, cell = [], {}, 2.0 * size
    for _ in range(cap * 150):
        if len(pts) >= cap:
            break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if mask(x, y) + 0.2 * _nz(x * fd2, y * fd2, seed + 2.0) < 0.0:
            continue
        D = _nz(x * fd, y * fd, seed) + 0.45 * _nz(x * fd2, y * fd2, seed + 1.3)
        if rng.random() > min(1.0, (0.004 + 0.97 * sst(0.16, 0.36, D)) * density):
            continue
        h = size * (0.75 + 0.6 * sst(0.1, 0.5, D)) * rng.uniform(0.85, 1.15)
        if math.hypot(x, y) + 1.2 * h > REACH - 0.02 or not land.clear(x, y, 0.4 * h) or (avoid and avoid(x, y, h)):
            continue
        if not land.flat and land.slope(x, y) > 0.9:
            continue
        gx, gy = int(x // cell), int(y // cell)
        if any(math.hypot(x - ox, y - oy) < 0.6 * h for i in (-1, 0, 1) for j in (-1, 0, 1) for ox, oy in grid.get((gx + i, gy + j), ())):
            continue
        grid.setdefault((gx, gy), []).append((x, y))
        t = D + rng.uniform(-0.06, 0.06)
        pts.append((x, y, h, 0 if t > 0.36 else (1 if t > 0.26 else 2)))
    V, F = [[] for _ in mats], [[] for _ in mats]
    for x, y, h, ti in pts:
        z = land.z(x, y) if not land.flat else 0.0
        _tussock(V[ti], F[ti], x, y, z - 0.12 * h, h, rng)
    for n, mat in enumerate(mats):
        if V[n]:
            _mesh(_uid('scTussocks'), V[n], F[n], [mat], smooth=True)
    return [(x, y, h) for x, y, h, _ in pts]
