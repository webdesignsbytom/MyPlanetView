# ProjectWorld HQ landmark: Thimlich Ohinga (KE), the dry-stone enclosures in the hills north of Migori.
# Rebuilt 28 Dec 2026 (the user: "these all need to be upgraded to higher quality"; the old one was a
# pebble texture on low loops in the middle of an empty green disc). Now the main enclosure (the kokwiro,
# K'Ochieng') is drawn large across the tile with its inner ohingni (two cattle kraals, a house
# enclosure, house pits) and two linked outer enclosures. Every wall is laid stone by stone: undressed
# angular stones in rough courses on both faces round a rubble core, battered, 1.5 to 4 m high and up to
# 2.7 m thick at the gates, capped unevenly; the small, low doorways are real passages through the wall
# under flat stone lintels, lined with jamb stones, the main gate flanked by stepped stone buttresses
# (UNESCO 1450 and its nomination file: walls 1.5-4.2 m high, about 1 m thick and 2-3 m at the
# entrances, low gates, intermittent buttresses, ovoid enclosures meeting in curves). Round them dry
# savanna bush: tussock grass in drifts, umbrella acacias and candelabra euphorbias in groups, thickets,
# a sandy path in to the main gate, visitors.
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, grass_drifts, wood
from mathutils import noise as mn
from mathutils.kdtree import KDTree

S = 0.05
setup('grass', base=False)
PL = Plan(S)
K = Kit(PL)
TILE_RIM = 1.47


def nz(x, y, z=0.0):
    return mn.noise(Vector((x, y, z)))


def tinted(mat):
    """Each stone a shade of its own: the material's colour times the mesh's per-stone 'tint'."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'tint'
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    base = bsdf.inputs['Base Color']
    if base.links:
        l.new(base.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = base.default_value
    l.new(att.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], base)
    return mat


# ------------------------------------------------------------------ materials
STONE_ROLES = {
    'toGrey': ('#8b8477', '#9d9585', 4),
    'toBrown': ('#8b7461', '#9b836d', 3),
    'toPale': ('#a69d89', '#b6ad98', 2),
    'toDark': ('#716b61', '#827b6f', 2),
    'toLichen': ('#9d9a83', '#b1ae95', 1),
    'toRust': ('#957559', '#a68666', 1),
}
for role, (c0, c1, _) in STONE_ROLES.items():
    M[role] = tinted(cavity(material(role, c0, 0.9, vary=c1, vary_scale=55, bump=0.35, bump_scale=420), 0.01, 0.62))
M['toSlab'] = tinted(cavity(material('toSlab', '#a49d8f', 0.88, vary='#b4ad9e', vary_scale=40, bump=0.3, bump_scale=380), 0.01, 0.65))
M['toCore'] = material('toCore', '#6e665a', 0.95, vary='#625b50', vary_scale=40, bump=0.45, bump_scale=300)
M['toBark'] = material('toBark', '#5d5044', 0.85, vary='#4d4238', vary_scale=60, bump=0.3, bump_scale=200)
M['toEuphBark'] = material('toEuphBark', '#77705f', 0.85, vary='#686150', vary_scale=60, bump=0.25, bump_scale=200)
M['toEuph'] = material('toEuph', '#5d7b45', 0.7, vary='#6c8a4f', vary_scale=30, bump=0.2, bump_scale=160)
M['toEuphDark'] = material('toEuphDark', '#4d6a3b', 0.7, vary='#5a7744', vary_scale=30, bump=0.2, bump_scale=160)
M['toAcacia'] = material('toAcacia', '#6c8443', 0.85, vary='#7a9149', vary_scale=40, bump=0.35, bump_scale=120)
M['toAcaciaDark'] = material('toAcaciaDark', '#56703a', 0.85, vary='#627c3f', vary_scale=40, bump=0.35, bump_scale=120)
M['toAcaciaLight'] = material('toAcaciaLight', '#7f9550', 0.85, vary='#8ea05a', vary_scale=40, bump=0.35, bump_scale=120)


def savanna():
    """The dry grass: tawny olive in broad soft drifts greener and drier, finely textured."""
    mat = material('toGrass', '#a69a5d', 0.95, bump=0.4, bump_scale=2.0 / S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    rgb = n.new('ShaderNodeRGB')
    rgb.outputs[0].default_value = lin('#a69a5d')
    col = rgb.outputs[0]
    for f, seed, a, b, hexcol in ((13.0, 0.0, 0.48, 0.64, '#8e9150'), (7.0, 5.0, 0.52, 0.66, '#bcab73'), (3.0, 9.0, 0.55, 0.7, '#979454')):
        tex = n.new('ShaderNodeTexNoise')
        tex.noise_dimensions = '4D'
        tex.inputs['Scale'].default_value = 1.0 / (f * S)
        tex.inputs['Detail'].default_value = 3.0
        tex.inputs['W'].default_value = seed
        l.new(coord, tex.inputs['Vector'])
        span = n.new('ShaderNodeMapRange')
        span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = a, b
        span.inputs['To Max'].default_value = 0.75
        l.new(tex.outputs['Fac'], span.inputs['Value'])
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        l.new(span.outputs['Result'], mix.inputs[0])
        l.new(col, mix.inputs[6])
        mix.inputs[7].default_value = lin(hexcol)
        col = mix.outputs[2]
    l.new(col, n['Principled BSDF'].inputs['Base Color'])
    return mat


GROUND_MATS = [savanna(),
               material('toEarth', '#a2805d', 0.95, vary='#957353', vary_scale=40, bump=0.3, bump_scale=300),
               material('toPath', '#c4a379', 0.95, vary='#b6956c', vary_scale=30, bump=0.25, bump_scale=400),
               material('toPit', '#8a6c51', 0.95, vary='#7d6149', vary_scale=30, bump=0.3, bump_scale=300)]


# ------------------------------------------------------------------ one undressed stone
CORNERS = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


def newell(pts):
    x = y = z = 0.0
    for i in range(len(pts)):
        (x0, y0, z0), (x1, y1, z1) = pts[i], pts[(i + 1) % len(pts)]
        x += (y0 - y1) * (z0 + z1)
        y += (z0 - z1) * (x0 + x1)
        z += (x0 - x1) * (y0 + y1)
    return x, y, z


def stone_faces(c=0.3):
    """A box with every corner cut off (a truncated cube): 24 points, 6 octagons and 8 corner facets."""
    pts = []
    for s in CORNERS:
        for a in range(3):
            p = list(s)
            p[a] = s[a] * (1 - c)
            pts.append(tuple(p))

    def orient(idx, want):
        n = newell([pts[i] for i in idx])
        return idx if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] > 0 else list(reversed(idx))
    faces = [orient([3 * k, 3 * k + 1, 3 * k + 2], s) for k, s in enumerate(CORNERS)]
    for axis in range(3):
        o = [b for b in range(3) if b != axis]
        for sign in (-1, 1):
            idx = [i for i, p in enumerate(pts) if abs(p[axis] - sign) < 1e-9]
            idx.sort(key=lambda i: math.atan2(pts[i][o[1]], pts[i][o[0]]))
            want = [0, 0, 0]
            want[axis] = sign
            faces.append(orient(idx, want))
    return faces


STONE_FACES = stone_faces()
STONES = {}
ROLE_NAMES = list(STONE_ROLES)
ROLE_WEIGHTS = [STONE_ROLES[r][2] for r in ROLE_NAMES]


def stone(c, v, L, D, H, rng, role=None, jit=0.16, chip=(0.05, 0.2), tilt=0.0):
    """An undressed stone, L long, D deep (along v, its outer face's normal on the ground plane) and H
    high, centred at c (metres): a box with its corners knocked off unevenly, every corner nudged, the
    top a little smaller than the bottom. tilt leans the outer face back (a wall's batter)."""
    role = role or rng.choices(ROLE_NAMES, ROLE_WEIGHTS)[0]
    V, F, T = STONES.setdefault(role, ([], [], []))
    tilt += rng.uniform(-0.05, 0.05)
    yaw = rng.uniform(-0.06, 0.06)
    vx, vy = v[0] * math.cos(yaw) - v[1] * math.sin(yaw), v[0] * math.sin(yaw) + v[1] * math.cos(yaw)
    ct, st = math.cos(tilt), math.sin(tilt)
    vv = (vx * ct, vy * ct, st)
    ww = (-vx * st, -vy * st, ct)
    uu = (vv[1] * ww[2] - vv[2] * ww[1], vv[2] * ww[0] - vv[0] * ww[2], vv[0] * ww[1] - vv[1] * ww[0])
    roll = rng.uniform(-0.05, 0.05)
    cr, sr = math.cos(roll), math.sin(roll)
    uu, ww = (tuple(uu[i] * cr + ww[i] * sr for i in range(3)), tuple(ww[i] * cr - uu[i] * sr for i in range(3)))
    half = (L / 2, D / 2, H / 2)
    taper = rng.uniform(0.0, 0.14)
    base = len(V)
    for s in CORNERS:
        cut = rng.uniform(*chip)
        j = (rng.uniform(-jit, jit), rng.uniform(-jit, jit), rng.uniform(-0.6 * jit, 0.6 * jit))
        for a in range(3):
            p = [s[0], s[1], s[2]]
            p[a] = s[a] * (1 - min(0.45, cut / half[a]))
            q = [p[i] + j[i] for i in range(3)]
            if s[2] > 0:
                q[0] *= 1 - taper
                q[1] *= 1 - taper
            lx, ly, lz = q[0] * half[0], q[1] * half[1], q[2] * half[2]
            x = c[0] + uu[0] * lx + vv[0] * ly + ww[0] * lz
            y = c[1] + uu[1] * lx + vv[1] * ly + ww[1] * lz
            z = c[2] + uu[2] * lx + vv[2] * ly + ww[2] * lz
            V.append((x * S, y * S, G + z * S))
    F.extend([[base + i for i in f] for f in STONE_FACES])
    f = rng.uniform(0.84, 1.12)
    e = rng.uniform(-0.04, 0.04)
    T.append((f * (1 + e), f, f * (1 - e), 1.0))


def build_stones():
    for role, (V, F, T) in STONES.items():
        me = bpy.data.meshes.new(role)
        me.from_pydata(V, [], F)
        me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
        att = me.color_attributes.new(name='tint', type='FLOAT_COLOR', domain='POINT')
        flat = []
        for t in T:
            flat.extend(t * 24)
        att.data.foreach_set('color', flat)
        me.materials.append(M[role])
        ob = bpy.data.objects.new(role + 'Stones', me)
        bpy.context.scene.collection.objects.link(ob)


def splits(a, b, lo, hi, rng):
    """[a, b] cut into pieces lo to hi long (the last piece takes the rest)."""
    out, x = [], a
    while b - x > hi:
        w = rng.uniform(lo, hi)
        out.append((x, x + w))
        x += w
    if out and b - x < 0.5 * lo:
        out[-1] = (out[-1][0], b)
    else:
        out.append((x, b))
    return out


# ------------------------------------------------------------------ the ground's shape
PITS = [(-5.5, 6.5, 2.4), (1.5, 1.0, 2.2), (-9.5, -3.5, 2.1), (8.5, -5.5, 1.9), (15.0, 2.5, 2.0), (-2.0, -7.0, 1.9)]
PATH = []
PATH_W = 0.95


def seg_dist(x, y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1.0)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def hm(X, Y):
    """The ground's height in metres: a gentle hillside rising to the back, soft swells, the house pits."""
    h = 0.8 * nz(X / 15.0, Y / 15.0, 1.7) + 0.3 * nz(X / 6.0, Y / 6.0, 4.3) + 0.03 * Y
    for px, py, pr in PITS:
        d = math.hypot(X - px, Y - py)
        if d < pr:
            h -= 0.45 * (1.0 - sst(0.3 * pr, pr, d))
    if PATH:
        d = seg_dist(X, Y, PATH)
        if d < PATH_W + 0.8:
            h -= 0.06 * (1.0 - sst(PATH_W, PATH_W + 0.8, d))
    return h


# ------------------------------------------------------------------ a dry-stone wall
def sdist(a, b, L, closed):
    d = abs(a - b)
    return min(d, L - d) if closed else d


class Wall:
    """A dry-stone wall along a path (metres): face stones in rough courses on both faces round a rubble
    core, battered, capped with stones laid across it; low doorways through it under lintels; gaps;
    stepped buttresses against either face. H and W are its height and base width; hfun(x, y) a height
    profile over the plan (multiplied in); unit the size of its stones."""

    def __init__(self, pts, closed, H, W, unit=1.0, batter=0.07, seed=1, hvar=0.07, hfun=None, gate_w=None):
        self.closed, self.H0, self.W0, self.unit, self.b, self.seed, self.hvar = closed, H, W, unit, batter, seed, hvar
        self.hfun, self.gate_w = hfun, gate_w
        P = [tuple(p) for p in pts] + ([tuple(pts[0])] if closed else [])
        cum = [0.0]
        for a, b in zip(P, P[1:]):
            cum.append(cum[-1] + math.dist(a, b))
        self.L = cum[-1]
        n = max(4, int(self.L / 0.1))
        self.ds = self.L / n
        self.px, self.py = [], []
        j = 0
        for i in range(n if closed else n + 1):
            s = i * self.ds
            while j < len(cum) - 2 and cum[j + 1] < s:
                j += 1
            t = (s - cum[j]) / max(cum[j + 1] - cum[j], 1e-9)
            self.px.append(P[j][0] + (P[j + 1][0] - P[j][0]) * t)
            self.py.append(P[j][1] + (P[j + 1][1] - P[j][1]) * t)
        self.n = len(self.px)
        self.tx, self.ty = [], []
        for i in range(self.n):
            if closed:
                a, b = (i - 5) % self.n, (i + 5) % self.n
            else:
                a, b = max(0, i - 5), min(self.n - 1, i + 5)
            dx, dy = self.px[b] - self.px[a], self.py[b] - self.py[a]
            ln = math.hypot(dx, dy) or 1.0
            self.tx.append(dx / ln)
            self.ty.append(dy / ln)
        self.doors, self.gaps, self.piers = [], [], []
        self.door_h = self.door_top = None
        self.rng = random.Random(seed)

    # -------------------------------------------------- along the path
    def at(self, s):
        if self.closed:
            s %= self.L
        else:
            s = min(max(s, 0.0), self.L)
        f = s / self.ds
        i = int(f)
        t = f - i
        if self.closed:
            i0, i1 = i % self.n, (i + 1) % self.n
        else:
            i0, i1 = min(i, self.n - 1), min(i + 1, self.n - 1)
        x = self.px[i0] + (self.px[i1] - self.px[i0]) * t
        y = self.py[i0] + (self.py[i1] - self.py[i0]) * t
        tx = self.tx[i0] + (self.tx[i1] - self.tx[i0]) * t
        ty = self.ty[i0] + (self.ty[i1] - self.ty[i0]) * t
        ln = math.hypot(tx, ty) or 1.0
        return x, y, tx / ln, ty / ln

    def nearest(self, x, y):
        k = min(range(self.n), key=lambda i: (self.px[i] - x) ** 2 + (self.py[i] - y) ** 2)
        return k * self.ds

    def H(self, s):
        x, y, _, _ = self.at(s)
        h = self.H0 * (self.hfun(x, y) if self.hfun else 1.0)
        h *= 1 + self.hvar * (1.3 * nz(s / 9.0, self.seed * 1.7, 0.4) + 0.5 * nz(s / 2.5, self.seed * 1.7, 2.4))
        for d in self.doors:
            h += d['raise'] * (1 - sst(2.0, 6.0, sdist(s, d['s'], self.L, self.closed)))
        return h

    def W(self, s):
        w = self.W0
        if self.gate_w:
            for d in self.doors:
                w = max(w, self.W0 + (self.gate_w - self.W0) * (1 - sst(1.6, 4.5, sdist(s, d['s'], self.L, self.closed))))
        return w

    # -------------------------------------------------- openings
    def door(self, x, y, w=1.05, h=1.4, lintel=0.32, raise_=0.0):
        s = self.nearest(x, y)
        self.doors.append({'s': s, 's0': s - w / 2, 's1': s + w / 2, 'raise': raise_})
        self.door_h, self.door_top = h, h + lintel
        return s

    def gap(self, x, y, w=1.4):
        s = self.nearest(x, y)
        self.gaps.append((s - w / 2, s + w / 2))
        return s

    def pier(self, x, y, side, proj=1.6, width=1.8, top=0.85, front=0.45, along=0.0):
        """A stepped buttress against the face on `side` (+1 the path's left, -1 its right) nearest (x, y)."""
        s = self.nearest(x, y) + along
        self.piers.append((s, side, proj, width, top, front))
        return s

    def blocked(self, z0, z1, ext):
        out = [(a, b) for a, b in self.gaps]
        for d in self.doors:
            if z0 < self.door_h - 0.02:
                out.append((d['s0'], d['s1']))
            elif z0 < self.door_top - 0.02:
                out.append((d['s0'] - ext, d['s1'] + ext))
        if self.closed:
            out = out + [(a - self.L, b - self.L) for a, b in out] + [(a + self.L, b + self.L) for a, b in out]
        return sorted(out)

    def courses(self, rng):
        u = self.unit
        zs = [-0.18 * u]
        top = self.H0 * 1.45 + 1.0
        while zs[-1] < top:
            ch = rng.uniform(0.46, 0.56) if len(zs) < 3 else rng.uniform(0.34, 0.48)
            zs.append(zs[-1] + ch * u)
        if self.doors:
            for fixed in (self.door_h, self.door_top):
                zs = [z for z in zs if abs(z - fixed) > 0.2 * u] + [fixed]
            zs.sort()
        return list(zip(zs, zs[1:]))

    # -------------------------------------------------- the build
    def ground(self, s):
        x, y, _, _ = self.at(s)
        return hm(x, y)

    def build(self):
        rng = self.rng
        u = self.unit
        ext = 0.55 * u
        for side in (1, -1):
            for z0, z1 in self.courses(rng):
                if z0 > self.H0 * 1.5:
                    break
                cuts = self.blocked(z0, z1, ext)
                start = rng.uniform(0.0, 1.0) if self.closed else 0.0
                end = start + self.L if self.closed else self.L
                s = start
                big = 1.15 if z0 < 0.5 else 1.0
                while s < end - 0.12 * u:
                    ln = (rng.uniform(1.3, 1.7) if rng.random() < 0.15 else rng.uniform(0.4, 1.3)) * u * big
                    a, b = s, min(s + ln, end)
                    if end - b < 0.3 * u:
                        b = end
                    hit = next(((ca, cb) for ca, cb in cuts if ca < b and cb > a), None)
                    if hit:
                        if hit[0] > a + 0.22 * u:
                            b = hit[0]
                        else:
                            s = max(hit[1], s + 0.05)
                            continue
                    self.face_stone(a, b, z0, z1, side, rng)
                    s = b
        self.caps(rng)
        for d in self.doors:
            self.lintel(d, rng)
            self.jambs(d['s0'], -1, self.door_h, rng)
            self.jambs(d['s1'], 1, self.door_h, rng)
        for a, b in self.gaps:
            self.jambs(a, -1, None, rng)
            self.jambs(b, 1, None, rng)
        for p in self.piers:
            self.build_pier(*p)
        self.core()

    def face_stone(self, a, b, z0, z1, side, rng):
        u = self.unit
        sc = (a + b) / 2
        x, y, tx, ty = self.at(sc)
        nx, ny = -ty * side, tx * side
        hg = self.ground(sc)
        rem = self.H(sc) - 0.3 * u - z0
        if rem < 0.12 * u:
            return
        room = z1 - z0 if rem > 1.5 * (z1 - z0) else rem
        h = room * (rng.uniform(0.58, 1.0) if rng.random() < 0.45 else 1.0)
        off = self.W(sc) / 2 - self.b * (z0 + h / 2)
        D = min(rng.uniform(0.38, 0.6) * u, off + 0.1)
        prot = rng.uniform(-0.04, 0.07) * u
        d = off - D / 2 + prot
        cz = hg + z0 + h / 2 + rng.uniform(-0.03, 0.03) * u
        stone((x + nx * d, y + ny * d, cz), (nx, ny), (b - a) - 0.06 * u, D, h - 0.05 * u, rng, tilt=math.atan(self.b))
        left = room - h
        if left > 0.13 * u:                               # a thin pinning slab wedged into the gap above
            ln = (b - a) * rng.uniform(0.45, 0.85)
            m = a + rng.uniform(0.0, (b - a) - ln) + ln / 2
            xm, ym, txm, tym = self.at(m)
            nxm, nym = -tym * side, txm * side
            Dp = min(rng.uniform(0.3, 0.45) * u, off + 0.1)
            dm = off - Dp / 2 + rng.uniform(-0.05, 0.02) * u
            stone((xm + nxm * dm, ym + nym * dm, hg + z0 + h + left / 2), (nxm, nym), ln - 0.05 * u, Dp, left - 0.04 * u, rng,
                  tilt=math.atan(self.b))

    def caps(self, rng):
        u = self.unit
        start = rng.uniform(0.0, 1.0) if self.closed else 0.0
        end = start + self.L if self.closed else self.L
        gaps = self.blocked(99.0, 100.0, 0.0)
        s = start
        while s < end - 0.15 * u:
            a, b = s, min(s + rng.uniform(0.5, 0.95) * u, end)
            hit = next(((ca, cb) for ca, cb in gaps if ca < b and cb > a), None)
            if hit:
                if hit[0] > a + 0.2 * u:
                    b = hit[0]
                else:
                    s = max(hit[1], s + 0.05)
                    continue
            s = b
            if rng.random() < 0.06:
                continue
            sc = (a + b) / 2
            x, y, tx, ty = self.at(sc)
            hg, Ht = self.ground(sc), self.H(sc)
            wt = self.W(sc) - 2 * self.b * Ht
            ch = rng.uniform(0.22, 0.36) * u
            ln = (b - a) - 0.05 * u
            if rng.random() < 0.09:
                ch *= 1.6
                ln *= 0.7
            rows = [(0.0, wt + 0.06)] if wt < 1.25 * u else [(-wt / 4, wt / 2 + 0.02), (wt / 4, wt / 2 + 0.02)]
            for off, D in rows:
                cz = hg + Ht - 0.3 * u + ch / 2 + rng.uniform(-0.04, 0.07) * u
                stone((x - ty * off, y + tx * off, cz), (-ty, tx), ln, D, ch, rng, jit=0.1)

    def lintel(self, d, rng):
        """The flat slab over a doorway, through the wall and a hand proud of each face."""
        sm = d['s']
        x, y, tx, ty = self.at(sm)
        hg = self.ground(sm)
        lt = self.door_top - self.door_h
        ln = (d['s1'] - d['s0']) + 2 * 0.55 * self.unit
        D = self.W(sm) - 2 * self.b * self.door_h + 0.24
        stone((x, y, hg + self.door_h + lt / 2), (-ty, tx), ln, D, lt, rng, role='toSlab', jit=0.04, chip=(0.03, 0.07))

    def jambs(self, se, dirn, top, rng):
        """Stones lining a passage's side (or a wall's free end) at se, the wall lying towards dirn."""
        u = self.unit
        x, y, tx, ty = self.at(se)
        hg = self.ground(se)
        Ht = self.H(se) - 0.3 * u
        zt = top if top is not None else Ht
        z = -0.15 * u
        while z < zt - 0.12 * u:
            ch = min(rng.uniform(0.32, 0.46) * u, zt - z)
            wz = self.W(se) - 2 * self.b * (z + ch / 2)
            for a, b in splits(-wz / 2, wz / 2, 0.45 * u, 0.8 * u, rng):
                D = rng.uniform(0.45, 0.6) * u
                prot = rng.uniform(-0.02, 0.03) * u
                k = se + dirn * (D / 2 - prot)
                xk, yk, txk, tyk = self.at(k)
                m = (a + b) / 2
                stone((xk - tyk * m, yk + txk * m, hg + z + ch / 2), (-dirn * txk, -dirn * tyk), (b - a) - 0.05 * u, D, ch - 0.04 * u, rng)
            z += ch

    def build_pier(self, s, side, proj, width, top, front):
        """A buttress: courses of stones stepping back up its front to the wall, battered on every side."""
        u = self.unit
        rng = random.Random(int(s * 100) + self.seed)
        x, y, tx, ty = self.at(s)
        nx, ny = -ty * side, tx * side
        hg = self.ground(s)
        Hw = self.H(s) * top
        Hf = Hw * front
        face0 = self.W(s) / 2
        z = -0.15
        while True:
            ch = rng.uniform(0.34, 0.46) * u
            z1 = z + ch
            if z1 > Hw:
                break
            full = proj - 0.1 * z
            dmax = full if z1 <= Hf else full * (Hw - z1) / (Hw - Hf)
            if dmax < 0.3:
                break
            hw = width / 2 - 0.07 * z
            dface = face0 - self.b * z
            for ua, ub in splits(-hw, hw, 0.55, 0.95, rng):
                for da, db in splits(dface - 0.35, dface + dmax, 0.45, 0.8, rng):
                    um, dm = (ua + ub) / 2, (da + db) / 2
                    stone((x + tx * um + nx * dm, y + ty * um + ny * dm, hg + z + ch / 2), (nx, ny), (ub - ua) - 0.05, (db - da) - 0.05,
                          ch - 0.04, rng)
            z = z1
        self.pier_spots = getattr(self, 'pier_spots', [])
        self.pier_spots.append((x + nx * (face0 + proj / 2), y + ny * (face0 + proj / 2), max(proj, width) / 2 + 0.2))

    def core(self):
        """The rubble core inside the faces: one loft per stretch between openings, and one over each door."""
        u = self.unit
        inset = 0.2 * u
        cuts = sorted([(d['s0'], d['s1']) for d in self.doors] + list(self.gaps))
        runs = []
        if self.closed:
            if not cuts:
                runs.append((0.0, self.L, True))
            else:
                for (a0, a1), (b0, b1) in zip(cuts, cuts[1:] + [(cuts[0][0] + self.L, cuts[0][1] + self.L)]):
                    runs.append((a1, b0, False))
        else:
            edge = 0.0
            for a, b in cuts:
                runs.append((edge, a, False))
                edge = b
            runs.append((edge, self.L, False))
        bm = bmesh.new()

        def section(s, zb_rel):
            x, y, tx, ty = self.at(s)
            hg = self.ground(s)
            Ht = self.H(s)
            Ws = self.W(s)
            zb, zt = hg + zb_rel, hg + Ht - 0.2 * u
            hb = max(0.06, Ws / 2 - self.b * max(zb_rel, 0.0) - inset)
            ht = max(0.06, Ws / 2 - self.b * (Ht - 0.2 * u) - inset)
            nx, ny = -ty, tx
            return [bm.verts.new(PL.p(x + nx * hb, y + ny * hb, zb)), bm.verts.new(PL.p(x - nx * hb, y - ny * hb, zb)),
                    bm.verts.new(PL.p(x - nx * ht, y - ny * ht, zt)), bm.verts.new(PL.p(x + nx * ht, y + ny * ht, zt))]

        def loft(a, b, zb_rel, wrap):
            n = max(1, int((b - a) / 0.25))
            secs = [section(a + (b - a) * i / n, zb_rel) for i in range(n if wrap else n + 1)]
            pairs = list(zip(secs, secs[1:])) + ([(secs[-1], secs[0])] if wrap else [])
            for p, q in pairs:
                for i in range(4):
                    j = (i + 1) % 4
                    bm.faces.new((p[i], q[i], q[j], p[j]))
            if not wrap:
                bm.faces.new(secs[0])
                bm.faces.new(list(reversed(secs[-1])))

        for a, b, wrap in runs:
            if b - a > 0.05:
                loft(a, b, -0.45, wrap)
        for d in self.doors:
            loft(d['s0'] - 0.02, d['s1'] + 0.02, self.door_top - 0.06, False)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        finish(f'wallCore{self.seed}', bm, M['toCore'], smooth_sides=False)

    def samples(self, step=0.4):
        out = []
        n = max(2, int(self.L / step))
        for i in range(n + 1):
            s = self.L * i / n
            x, y, _, _ = self.at(s)
            out.append((x, y, self.W(s) / 2))
        return out


# ------------------------------------------------------------------ the plan
def wobble(th, ph=0.8):
    return 1 + 0.035 * math.sin(3 * th + ph) + 0.025 * math.cos(5 * th - ph) + 0.015 * math.sin(7 * th + 2.0)


class Oval:
    def __init__(self, cx, cy, rx, ry, ph):
        self.cx, self.cy, self.rx, self.ry, self.ph = cx, cy, rx, ry, ph

    def pt(self, th):
        r = wobble(th, self.ph)
        return (self.cx + self.rx * r * math.cos(th), self.cy + self.ry * r * math.sin(th))

    def loop(self, n=240):
        return [self.pt(2 * math.pi * k / n) for k in range(n)]

    def norm(self, x, y):
        u, v = (x - self.cx) / self.rx, (y - self.cy) / self.ry
        return math.hypot(u, v) / wobble(math.atan2(v, u), self.ph)


def clip(oval, keep, n=360):
    """The runs of an oval's loop where keep(x, y) holds, each end found where the other wall's
    centreline is crossed (so it is buried in that wall)."""
    ths = [2 * math.pi * k / n for k in range(n)]
    ok = [keep(*oval.pt(t)) for t in ths]
    if all(ok):
        return []
    first = ok.index(False)
    order = [(first + i) % n for i in range(n)]
    runs, cur = [], []
    for i in order:
        if ok[i]:
            cur.append(i)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    out = []
    for run in runs:
        def edge(i_in, i_out):
            a, b = ths[i_in], ths[i_out]
            if i_out == 0 and i_in == n - 1:
                b += 2 * math.pi
            if i_in == 0 and i_out == n - 1:
                a += 2 * math.pi
            for _ in range(30):
                m = (a + b) / 2
                if keep(*oval.pt(m)):
                    a = m
                else:
                    b = m
            return oval.pt(b)
        pts = [edge(run[0], (run[0] - 1) % n)] + [oval.pt(ths[i]) for i in run] + [edge(run[-1], (run[-1] + 1) % n)]
        out.append(pts)
    return out


MAIN = Oval(-3.0, 1.5, 23.0, 18.0, 0.8)


def main_h(x, y):
    """The kokwiro's wall: tallest by the main gate, lower along its east side."""
    return 1.0 - 0.16 * sst(-2.0, 12.0, x) * sst(4.0, -12.0, y)


main = Wall(MAIN.loop(300), True, 3.45, 1.75, unit=1.0, batter=0.07, seed=11, hfun=main_h, gate_w=2.7)
th = math.radians(-112)
g = MAIN.pt(th)
s_gate = main.door(*g, w=1.1, h=1.45, lintel=0.34, raise_=0.45)
gx, gy, gtx, gty = main.at(s_gate)
OUT_N = (gty, -gtx)                                    # the loop runs anticlockwise: its outside is on the right
main.door(*MAIN.pt(math.radians(172)), w=1.0, h=1.45, lintel=0.34)
s_back = main.door(*MAIN.pt(math.radians(95)), w=1.0, h=1.45, lintel=0.34)
for off in (-2.45, 2.45):                             # the buttresses either side of the main gate
    main.pier(gx, gy, -1, proj=1.75, width=1.9, top=0.88, along=off)
w_s = main.nearest(*MAIN.pt(math.radians(172)))
for off in (-2.3, 2.3):
    main.pier(*main.at(w_s)[:2], -1, proj=1.5, width=1.7, top=0.85, along=off)
for deg in (-148, -82, -170):
    main.pier(*MAIN.pt(math.radians(deg)), -1, proj=1.45, width=1.6, top=0.82)
for deg in (112, 32, -10):
    main.pier(*MAIN.pt(math.radians(deg)), 1, proj=1.35, width=1.6, top=0.8)
for off in (-2.2, 2.2):                               # inside, either side of the back door
    main.pier(*main.at(s_back)[:2], 1, proj=1.3, width=1.6, top=0.8, along=off)

WALLS = [main]

# the kraals and the house enclosure inside, built against the kokwiro's wall
KA = Oval(-16.5, 10.0, 6.8, 5.9, 2.1)
KB = Oval(7.5, 12.0, 7.2, 6.3, -0.7)
HC = Oval(8.5, -5.5, 5.4, 4.6, 1.4)
inside = lambda x, y: MAIN.norm(x, y) < 0.985
kraals = []
for oval, seed, H, W in ((KA, 21, 1.7, 1.15), (KB, 22, 1.8, 1.2)):
    pts, = clip(oval, inside)
    kraals.append(Wall(pts, False, H, W, unit=0.82, batter=0.06, seed=seed))
kraal_a, kraal_b = kraals
WALLS += kraals
kraal_a.door(*KA.pt(math.radians(-70)), w=0.9, h=1.05, lintel=0.26)
kraal_b.door(*KB.pt(math.radians(-100)), w=0.95, h=1.1, lintel=0.27)
house = Wall(HC.loop(160), True, 1.4, 1.0, unit=0.75, batter=0.05, seed=23)
house.gap(*HC.pt(math.radians(180)), w=1.3)
WALLS.append(house)

# the two linked enclosures outside, meeting the kokwiro in curves
NE = Oval(16.0, 12.5, 7.6, 6.8, -1.9)
SE = Oval(16.5, -12.5, 7.2, 6.6, 0.4)
outside = lambda x, y: MAIN.norm(x, y) > 1.015
for oval, seed, H in ((NE, 31, 2.8), (SE, 32, 2.6)):
    pts, = clip(oval, outside)
    WALLS.append(Wall(pts, False, H, 1.45, unit=0.92, batter=0.07, seed=seed, gate_w=2.1))
se_wall = WALLS[-1]
sd = SE.pt(math.radians(-118))
se_wall.door(*sd, w=1.0, h=1.3, lintel=0.3, raise_=0.25)
for off in (-2.1, 2.1):
    se_wall.pier(*sd, -1, proj=1.4, width=1.6, top=0.85, along=off)

# the house pits, each a hollow ringed by a low kerb of stones
pit_rng = random.Random(41)
for i, (px, py, pr) in enumerate(PITS):
    ring = Oval(px, py, pr + 0.35, (pr + 0.35) * 0.96, i)
    kerb = Wall(ring.loop(90), True, 0.5, 0.72, unit=0.58, batter=0.04, seed=40 + i, hvar=0.15)
    kerb.gap(*ring.pt(pit_rng.uniform(0, 2 * math.pi)), w=0.9)
    WALLS.append(kerb)

# the sandy path in to the main gate
PATH[:] = [(gx + OUT_N[0] * 0.6, gy + OUT_N[1] * 0.6), (gx + OUT_N[0] * 4.0 - 0.3, gy + OUT_N[1] * 4.0),
           (-13.8, -23.0), (-15.0, -26.6), (-16.4, -30.5), (-17.6, -33.5)]
TRACK = [(gx - OUT_N[0] * 1.0, gy - OUT_N[1] * 1.0), (-9.5, -10.5), (-6.5, -6.0)]


# ------------------------------------------------------------------ what keeps clear of the walls
SAMPLES = []
for w in WALLS:
    SAMPLES += w.samples()
KD = KDTree(len(SAMPLES) + 64)
for i, (x, y, hw) in enumerate(SAMPLES):
    KD.insert((x, y, 0.0), i)
KD.balance()
EXTRA = []                                            # buttresses and trees: (x, y, r)


def near_wall(X, Y, R):
    for co, i, d in KD.find_range((X, Y, 0.0), R + 1.6):
        if d < SAMPLES[i][2] + R:
            return True
    return any(math.hypot(X - ex, Y - ey) < er + R for ex, ey, er in EXTRA)


def wall_gap(X, Y):
    """How far (X, Y) lies outside the nearest wall's base."""
    co, i, d = KD.find((X, Y, 0.0))
    return d - SAMPLES[i][2]


# ------------------------------------------------------------------ the ground
def pick(z, nzv, x, y):
    X, Y = x / S, y / S
    r = math.hypot(x, y)
    pd = seg_dist(X, Y, PATH)
    if pd < PATH_W + 0.25 * nz(X / 2.0, Y / 2.0, 6.0):
        return 2
    if r > TILE_RIM:
        return 0
    for px, py, pr in PITS:
        if math.hypot(X - px, Y - py) < 0.85 * pr:
            return 3
    wob = 0.12 * nz(X / 2.5, Y / 2.5, 8.0)
    if (KA.norm(X, Y) < 0.9 + wob or KB.norm(X, Y) < 0.9 + wob) and nz(X / 1.8, Y / 1.8, 14.0) > -0.18:
        return 1
    if seg_dist(X, Y, TRACK) < 1.0 + 0.4 * nz(X / 2.0, Y / 2.0, 7.0):
        return 1
    if wall_gap(X, Y) < 0.25 + 0.35 * nz(X / 1.5, Y / 1.5, 9.0) and nz(X / 4.0, Y / 4.0, 15.0) > -0.15:
        return 1
    return 0


land = Land(base=lambda x, y: hm(x / S, y / S) * S)
land.mats = GROUND_MATS
land.pick = pick
land.build(rings=300, segs=900)

# ------------------------------------------------------------------ the walls, stone by stone
for w in WALLS:
    w.build()
    EXTRA.extend(getattr(w, 'pier_spots', []))
build_stones()


# ------------------------------------------------------------------ the trees
def acacia(name, ax, ay, crown, height, seed):
    """An umbrella thorn: a leaning trunk forking into limbs that fan out under a wide flat crown of
    separate leafy clumps, lighter on top."""
    tr = random.Random(seed)
    z0 = hm(ax, ay)
    lean = tr.uniform(0.0, 2 * math.pi)
    fork = (ax + 0.5 * math.cos(lean), ay + 0.5 * math.sin(lean), z0 + 0.4 * height)
    tube(f'{name}Trunk', M['toBark'], [PL.p(ax, ay, z0 - 0.3), PL.p(ax + 0.2 * math.cos(lean), ay + 0.2 * math.sin(lean), z0 + 0.22 * height),
                                        PL.p(*fork)], 0.05 * height * S, 2)
    clumps = []
    n = tr.randint(5, 7)
    for j in range(n):
        a = 2 * math.pi * j / n + tr.uniform(-0.35, 0.35)
        reach_ = crown * tr.uniform(0.42, 0.6)
        end = (ax + reach_ * math.cos(a), ay + reach_ * math.sin(a), z0 + height * tr.uniform(0.82, 0.92))
        mid = (ax + 0.45 * reach_ * math.cos(a), ay + 0.45 * reach_ * math.sin(a), z0 + 0.68 * height)
        tube(f'{name}Limb', M['toBark'], [PL.p(*fork), PL.p(*mid), PL.p(*end)], 0.02 * height * S, 1)
        clumps.append((end[0], end[1], end[2] + 0.25, crown * tr.uniform(0.3, 0.36)))
    clumps.append((ax + 0.3 * math.cos(lean), ay + 0.3 * math.sin(lean), z0 + height, crown * 0.36))
    tones = {'toAcaciaDark': [], 'toAcacia': [], 'toAcaciaLight': []}
    for cx, cy, cz, cr in clumps:
        for i in range(11):
            b, d = 2.4 * i + tr.uniform(0, 1), cr * math.sqrt(tr.random()) * 0.75
            zz = cz + tr.uniform(-0.25, 0.3)
            key = 'toAcaciaLight' if zz > z0 + height * 0.97 else ('toAcaciaDark' if zz < z0 + height * 0.9 else 'toAcacia')
            tones[key].append((PL.p(cx + d * math.cos(b), cy + d * math.sin(b), zz), tr.uniform(0.55, 0.85) * S, 0.42))
    for key, blobs in tones.items():
        if blobs:
            blob_cloud(f'{name}{key}', M[key], blobs, subdivisions=2)
    EXTRA.append((ax, ay, 0.5))
    land.occupy(ax * S, ay * S, 0.6 * S)


def euphorbia(name, x, y, h, spread, seed):
    """A candelabra tree: a stout grey trunk and a dense round head of upright, jointed green stems."""
    tr = random.Random(seed)
    z0 = hm(x, y)
    tz = z0 + h * tr.uniform(0.3, 0.36)
    tube(f'{name}Trunk', M['toEuphBark'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.1, y, z0 + 0.5 * (tz - z0)), PL.p(x, y, tz)], 0.26 * S, 2)
    joints = {'toEuph': [], 'toEuphDark': []}

    def stem(tone, pts, tip_r=0.17):
        """One upright jointed stem through pts (metres), swelling a little at each joint."""
        tube(f'{name}Stem', M[tone], [PL.p(*p) for p in pts], 0.15 * S, 1)
        (ux, uy, uz), (vx, vy, vz) = pts[-2], pts[-1]
        zz = pts[len(pts) // 2][2]
        while zz < vz - 0.3:
            joints[tone].append((PL.p(vx, vy, zz), 0.18 * S, 1.4))
            zz += tr.uniform(0.75, 1.0)
        joints[tone].append((PL.p(vx, vy, vz), tip_r * S, 1.25))

    n = tr.randint(9, 12)
    for k in range(n):
        a = 2.4 * k + tr.uniform(-0.3, 0.3)
        out = spread * math.sqrt((k + 0.6) / n) * tr.uniform(0.72, 0.95)
        zb = tz + tr.uniform(-0.3, 0.3)
        tip = z0 + h * tr.uniform(0.86, 1.0) * (1 - 0.25 * (out / spread) ** 2)
        ca, sa = math.cos(a), math.sin(a)
        ex, ey = x + out * ca, y + out * sa
        pts = [(x + out * ca * (1 - (1 - q) ** 2), y + out * sa * (1 - (1 - q) ** 2), zb + 0.7 * q * q) for q in (0.0, 0.25, 0.5, 0.75, 1.0)]
        pts += [(ex, ey, zb + 0.7 + (tip - zb - 0.7) * q) for q in (0.25, 0.5, 0.75, 1.0)]
        tone = 'toEuph' if k % 3 else 'toEuphDark'
        stem(tone, pts)
        for j in range(tr.randint(1, 3)):                  # side stems rising from the elbow, so the head is dense and round
            b = a + tr.uniform(-1.5, 1.5)
            o2 = tr.uniform(0.35, 0.6)
            sx, sy = ex + o2 * math.cos(b), ey + o2 * math.sin(b)
            far = math.hypot(sx - x, sy - y)
            if far > spread:
                sx, sy = x + (sx - x) * spread / far, y + (sy - y) * spread / far
            z1 = zb + 0.7 + tr.uniform(0.3, 1.0)
            tip2 = max(z1 + 0.8, tip - tr.uniform(0.4, 1.3))
            stem('toEuphDark' if j == 1 else 'toEuph', [(ex, ey, z1), ((ex + sx) / 2, (ey + sy) / 2, z1 + 0.12), (sx, sy, z1 + 0.4),
                                                        (sx, sy, (z1 + 0.4 + tip2) / 2), (sx, sy, tip2)], 0.16)
    for key, blobs in joints.items():
        blob_cloud(f'{name}{key}', M[key], blobs, subdivisions=2)
    EXTRA.append((x, y, 0.6))
    land.occupy(x * S, y * S, 0.6 * S)


for i, (x, y, cr, ht) in enumerate([(-17.5, 17.5, 3.8, 6.4), (-5.5, 24.5, 3.2, 6.0), (25.0, 0.5, 2.6, 5.0), (10.0, 23.5, 2.8, 5.6)]):
    acacia(f'acacia{i}', x, y, cr, ht, 100 + i)
for i, (x, y, ht, sp) in enumerate([(-13.5, 21.5, 8.0, 2.6), (2.0, 23.0, 7.0, 2.2), (-24.0, 13.0, 6.5, 1.8), (-0.5, 14.5, 6.5, 1.9),
                                    (25.5, -4.5, 6.0, 1.8)]):
    euphorbia(f'euphorbia{i}', x, y, ht, sp, 200 + i)


# ------------------------------------------------------------------ bush and grass
def clear_of(X, Y, R):
    if near_wall(X, Y, R + 0.3):
        return False
    if seg_dist(X, Y, PATH) < PATH_W + R + 0.3:
        return False
    if seg_dist(X, Y, TRACK) < 1.0 + R:
        return False
    if any(math.hypot(X - px, Y - py) < pr + 0.6 + R for px, py, pr in PITS):
        return False
    return True


def bush_area(x, y):
    X, Y = x / S, y / S
    back = sst(6.0, 14.0, Y)                             # thickets behind the walls, never between them and the camera
    side = sst(24.0, 28.0, math.hypot(X, Y)) * sst(-4.0, 4.0, Y + X)
    return max(back, side) * (1.0 if MAIN.norm(X, Y) > 1.08 else 0.0) - 0.35


wood(land, area=bush_area, kind='broadleaf', size=0.036, density=0.9, cap=140, seed=61, colours=('#66783a', '#5a6d34', '#74843f'),
     edge=0.3, gaps=0.45, avoid=lambda x, y, r: not clear_of(x / S, y / S, r / S))


def grass_area(x, y):
    X, Y = x / S, y / S
    pen = 0.25 if MAIN.norm(X, Y) < 1.0 else 0.0
    if KA.norm(X, Y) < 1.0 or KB.norm(X, Y) < 1.0:   # the kraals trampled bare, a tuft here and there
        pen += 0.4
    return 0.6 - pen


grass_drifts(land, area=grass_area, size=0.032, density=1.4, cap=1300, seed=71, colours=('#b2a15c', '#a09950', '#8d8c48'),
             avoid=lambda x, y, h: not clear_of(x / S, y / S, 0.4 * h / S))

# ------------------------------------------------------------------ visitors
spots = [(-13.0, -22.4), (-7.4, -20.0), (15.8, -21.4), (-4.0, -2.5), (3.5, 5.0)]
K.people([(x, y, hm(x, y)) for x, y in spots], PL.people_scale(exaggerate=1.5), seed=9)
render('thimlich-ohinga')
