# St Kilda, Hirta's Village Bay, in the high-quality look (hq.py, parts.py, scenery.py), drawn big so the village reads.
# Main Street curves round the head of the bay across the tile: the 1860s cottages in a row facing the sea, each of
# coursed rubble laid stone by stone, its door and two windows cut into the front with dressed jambs, lintels and sills,
# white sashes set back in the reveals, a chimney stack on each gable; four under tarred-felt roofs with their rolls and
# laps, three roofless shells with their gables, fireplaces and chimneys standing and nettles inside. Between them,
# set back, the older blackhouses: thick double walls rounded at the corners, grass on their wall heads, thatch or turf
# humped over them and held down by a net of ropes weighted with stones. The flagged street runs along their fronts.
# At the east end the church with its round-headed windows and the school behind it, the manse and the factor's house;
# the feather store by the shore and the jetty running out into the bay, a boat at its steps and another moored.
# Behind the street the croft strips run up between their dry-stone walls, ridged with lazy-beds, the oval graveyard
# among them, to the long curve of the head dyke; above it Conachair, Oiseval and Mullach Mor rise rugged, rough grass
# in several greens broken by crags, outcrops and scree, with the cleits scattered over them, each a little dry-stone
# hut under its turf with a low door. Soay sheep graze in groups; people walk the street and the jetty. Across the
# mouth of the bay Dun, a jagged ridge of rock with grass on its bay side. No trees: St Kilda has none.
# The ground is one piece with the base (scenery.Land); the bay is level with the turf at the rim and matte.
# Run: blender -b --factory-startup -P st-kilda.py -- st-kilda-1024.png 1024 st-kilda.blend [samples]
import bisect, math, os, random, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import *
import scenery
from mathutils import noise as mnoise
from mathutils.geometry import tessellate_polygon

T_START = time.time()
setup(base=False)
rng = random.Random(1930)

AZ = math.radians(32.0)                          # the camera's bearing (hq.render): the layout is drawn in its frame
FX, FY = math.sin(AZ), math.cos(AZ)              # into the picture
RX, RY = FY, -FX                                 # to the right in the picture


def view(x, y):
    """World (x, y) to the picture's frame (u to the right, v into it)."""
    return x * RX + y * RY, x * FX + y * FY


def world(u, v):
    return u * RX + v * FX, u * RY + v * FY


def nz(x, y, f=1.0, s=0.37):
    return mnoise.noise(Vector((x * f, y * f, s)))


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a building's own frame (centre, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0, kx=0.0, ky=0.0):
        """kx, ky tilt the frame's floor with the ground (metres up a metre along x and y): a cleit on a slope."""
        self.cx, self.cy, self.c, self.s, self.zoff, self.kx, self.ky = cx, cy, math.cos(a), math.sin(a), z, kx, ky

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff + self.kx * x + self.ky * y) * self.S))


PL = HPlan(0.022)
S = PL.S
K = Kit(PL)

# ------------------------------------------------------------------ the layout, in the picture's frame (tile units)
CU, CV, R_ST = -0.15, -2.22, 2.1                 # Main Street's arc: its centre and radius; its crown at (-0.15, -0.12)
TH0, TH1 = -0.55, 0.426                          # the street's ends (radians from straight back, + to the right)
NC = 6                                           # the cottages
DTH = (TH1 - TH0) / NC
R_DYKE = 0.58
GR_TH, GR_RHO, GR_A, GR_B = 0.02, 0.36, 6.0 * S, 4.5 * S     # the graveyard: where, and its half-axes


def polar(u, v):
    du, dv = u - CU, v - CV
    return math.hypot(du, dv) - R_ST, math.atan2(du, dv)


def at(rho, th):
    return CU + (R_ST + rho) * math.sin(th), CV + (R_ST + rho) * math.cos(th)


def shore_d(u, v):
    """How far (u, v) lies inland of the bay's shore; below 0 is the sea."""
    a = 1.62 if u < 0.05 else 1.34
    q = ((u - 0.05) / a) ** 2 + ((v + 1.75) / 1.3) ** 2
    return (math.sqrt(q) - 1.0) * 1.35 + 0.012 * nz(u, v, 6.0, 1.1)


def dyke_rho(th):
    return R_DYKE + 0.014 * math.sin(7.0 * th + 0.6)


GU, GV = at(GR_RHO, GR_TH)


def in_grave(u, v, m=0.0):
    du, dv = u - GU, v - GV
    c, s_ = math.cos(GR_TH), math.sin(GR_TH)
    a, b = du * c - dv * s_, du * s_ + dv * c
    return (a / (GR_A + m)) ** 2 + (b / (GR_B + m)) ** 2 < 1.0


DUN = [(-0.93, -0.9), (-0.68, -1.04), (-0.42, -1.16), (-0.14, -1.27)]
DUN_CUM = [0.0]
for (ax_, ay_), (bx_, by_) in zip(DUN, DUN[1:]):
    DUN_CUM.append(DUN_CUM[-1] + math.hypot(bx_ - ax_, by_ - ay_))


def dun_z(u, v, info=None):
    """Dun: a jagged ridge across the bay's mouth, cliffs to the open sea, a steep grassy fall to the bay."""
    best = None
    for (ax, ay), (bx, by), L0 in zip(DUN, DUN[1:], DUN_CUM):
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((u - ax) * dx + (v - ay) * dy) / L2))
        px, py = ax + t * dx, ay + t * dy
        d = math.hypot(u - px, v - py)
        if best is None or d < best[0]:
            best = (d, (L0 + t * math.sqrt(L2)) / DUN_CUM[-1], (u - px) * (-dy) + (v - py) * dx)
    d, t, side = best
    if d > 0.16:
        return 0.0
    crest = 0.17 * math.sin(math.pi * t) ** 0.5 * (0.68 + 0.4 * (1.0 - abs(nz(t * 7.0, 0.2, 1.0, 6.3))) ** 1.5)
    w = (0.1 if side > 0 else 0.065) * (0.55 + 0.45 * math.sin(math.pi * t) ** 0.5)
    e = d / w
    if e >= 1.0:
        return 0.0
    prof = (1.0 - e ** 2.2) if side < 0 else (1.0 - e) ** 1.2
    z = crest * prof
    z += 0.014 * (1.0 - abs(nz(u * 16.0, v * 16.0, 1.0, 7.7))) ** 2 * prof ** 0.7
    z += 0.006 * nz(u, v, 55.0, 7.9) * prof
    if info is not None:
        info['dside'], info['dcrest'] = side, crest
    return z - 0.004


HILLS = [(0.3, 1.02, 0.34, 0.62, 0.55), (1.0, 0.44, 0.24, 0.38, 0.42), (-0.62, 0.94, 0.29, 0.52, 0.5), (-1.22, 0.36, 0.14, 0.3, 0.3)]


def hills(u, v):
    h = 0.0
    for hu, hv, A, su, sv in HILLS:
        d = math.hypot((u - hu) / su, (v - hv) / sv)
        if d < 1.9:
            f = A * (1.0 - sst(0.0, 1.9, d)) ** 1.3
            h = 0.5 * (h + f + math.sqrt((h - f) ** 2 + 0.0006))
    return h


def land_z(x, y, info=None):
    """The ground's height above the turf's top (tile units) at world (x, y); info gets what the painting needs."""
    u, v = view(x, y)
    r = math.hypot(x, y)
    sd = shore_d(u, v)
    rho, th = polar(u, v)
    k = rho - 0.1
    z = 0.034 + 0.005 * math.sin(3.0 * th + 0.5) + 0.004 * nz(u, v, 5.0, 2.2)
    z += 0.19 * 0.5 * (k + math.sqrt(k * k + 0.0016))                       # the crofts rising behind the street
    k = rho - R_DYKE
    z += 0.12 * 0.5 * (k + math.sqrt(k * k + 0.004))                        # the hill pasture above the dyke
    bed = 0.0
    if 0.2 < rho < R_DYKE and TH0 < th < TH1:                                # the lazy-beds, seven to a croft, running up it
        fade = sst(0.2, 0.235, rho) * sst(dyke_rho(th) - 0.018, dyke_rho(th) - 0.045, rho) * sst(1.36, 1.3, r)
        if fade > 0.0 and not in_grave(u, v, 0.03):
            s = (th - TH0) / DTH * 7.0
            bed = math.sin(math.pi * (s - math.floor(s))) ** 0.6 * fade
            z += 0.0045 * bed
    hraw = hills(u, v) * sst(R_DYKE - 0.04, R_DYKE + 0.36, rho)
    hm = min(1.0, hraw / 0.12)
    zh = 0.0
    if hraw > 0.0005:                                                       # rugged: ribs and spurs, crag bands, roughness
        n1 = nz(u, v, 3.2, 1.7)
        ridged = 1.0 - abs(nz(u * 5.5 + 0.3 * n1, v * 5.5, 1.0, 2.9))
        rug = 0.03 * hm * (ridged ** 4 - 0.25)
        f = (hraw + rug) / 0.04 + 0.6 * n1
        fr = f - math.floor(f)
        crag = 0.011 * (sst(0.6, 0.85, fr) - fr) * sst(0.0, 0.3, nz(u, v, 4.5, 5.1)) * sst(0.15, 0.45, hm)
        zh = hraw + rug + crag + 0.003 * hm * nz(u, v, 28.0, 3.3)
    z = z * sst(1.49, 1.3, r) + zh * sst(1.47, 1.16, r)
    z = z * sst(0.0, 0.24, sd) + 0.007 * sst(-0.012, 0.05, sd)
    zd = dun_z(u, v, info) if sd < 0.05 else 0.0
    if info is not None:
        info.update(u=u, v=v, r=r, sd=sd, rho=rho, th=th, bed=bed, hm=hm, dun=zd > z)
    return max(z, zd)


def sea_material():
    m = material('skSea', '#276f8f', 0.42, bump=0.05, bump_scale=90.0)
    n, l = m.node_tree.nodes, m.node_tree.links
    coord = n.new('ShaderNodeTexCoord')
    dot = n.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = (FX, FY, 0.0)
    l.new(coord.outputs['Object'], dot.inputs[0])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 3.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    mix = n.new('ShaderNodeMath')
    mix.operation = 'MULTIPLY_ADD'
    mix.inputs[1].default_value = 0.1
    l.new(tex.outputs['Fac'], mix.inputs[0])
    l.new(dot.outputs['Value'], mix.inputs[2])
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -1.45
    mr.inputs['From Max'].default_value = -0.5
    l.new(mix.outputs['Value'], mr.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = lin('#1b4c70')
    ramp.color_ramp.elements[1].position = 0.97
    ramp.color_ramp.elements[1].color = lin('#3f9196')
    ramp.color_ramp.elements.new(0.6).color = lin('#256c8c')
    l.new(mr.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return m


class Site:
    """The painting of the ground: bay, boulder beach, the street, the infield and the crofts' lazy-beds in their own
    greens, the hills' rough grass in several greens and heath, crags and scree, Dun's rock and its grassy slope."""
    order = 5

    def __init__(self, land_):
        def g(name, c, c2, sc=8.0, bump=0.25):
            return land_.mat(material(name, c, 0.93, vary=c2, vary_scale=sc, bump=bump, bump_scale=420.0))
        self.sea = land_.mat(sea_material())
        self.beach = land_.mat(scenery_rock('skBeach', '#9a948a', scale=0.01, bump=0.7))
        self.track = land_.mat(material('skTrack', '#8a8170', 0.95, vary='#7a7262', vary_scale=150.0, bump=0.4, bump_scale=700.0))
        self.inf = [g('skInfield', '#7a9b49', '#86a553'), g('skInfield2', '#6e9042', '#79984b')]
        self.beds = [(g('skBedHiA', '#8aa858', '#90ac5d', 40.0), g('skBedLoA', '#5e7e3a', '#64843e', 40.0)),
                     (g('skBedHiB', '#93ab5c', '#98ae62', 40.0), g('skBedLoB', '#6a8741', '#6f8b45', 40.0)),
                     (g('skBedHiC', '#82a052', '#88a457', 40.0), g('skBedLoC', '#5a783a', '#5f7d3d', 40.0))]
        self.hill = [g('skHill1', '#6b8944', '#738f49', 14.0), g('skHill2', '#7b9450', '#829854', 14.0),
                     g('skHill3', '#5c793d', '#627f41', 14.0), g('skHill4', '#74874a', '#7a8c4e', 14.0)]
        self.heath = g('skHeath', '#6c7443', '#737a48', 14.0)
        self.rock = [land_.mat(scenery_rock('skRock1', '#6e6961', scale=0.02, bump=0.8)),
                     land_.mat(scenery_rock('skRock2', '#5f5b55', scale=0.02, bump=0.8))]
        self.scree = land_.mat(scenery_rock('skScree', '#87827a', scale=0.006, bump=0.9))
        self.dunrock = [land_.mat(scenery_rock('skDunRock', '#57514a', scale=0.02, bump=0.9)),
                        land_.mat(scenery_rock('skDunRock2', '#635c53', scale=0.02, bump=0.9))]
        self.dungrass = g('skDunGrass', '#7d9a4c', '#86a052', 14.0)

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        info = {}
        zt = land_z(x, y, info)                 # the ground's own height: the base lowers it to the turf's top at the very edge
        u, v, r, sd, rho, th = info['u'], info['v'], info['r'], info['sd'], info['rho'], info['th']
        if info['dun'] and zt > 0.0009:
            if info['dside'] > 0 and nzv > 0.62 and z < 0.85 * info['dcrest'] and z > 0.012 and nz(u, v, 9.0, 4.4) > -0.2:
                return self.dungrass
            return self.dunrock[0] if nz(u, v, 6.0, 4.6) > 0.0 else self.dunrock[1]
        if zt < 0.0009:
            return self.sea
        if sd < 0.035 + 0.01 * nz(u, v, 9.0, 4.1):
            return self.beach
        if r < 1.42:
            if -0.072 < rho < -0.022 and TH0 - 0.02 < th < TH1 + 0.13:
                return self.track
            if 0.2 < rho < dyke_rho(th) and TH0 < th < TH1 and info['bed'] > 0.0:
                hi, lo = self.beds[int((th - TH0) / DTH) % 3]
                return hi if info['bed'] > 0.55 else lo
            hm = info['hm']
            if hm > 0.08:
                if nzv < 0.55 or (nzv < 0.74 and nz(u, v, 6.0, 4.2) > 0.36):
                    return self.rock[0] if nz(u, v, 5.0, 4.9) > -0.1 else self.rock[1]
                if nzv < 0.84 and hm > 0.35 and nz(u, v, 7.0, 6.6) > 0.36:
                    return self.scree
        if rho > dyke_rho(th) + 0.015 or info['hm'] > 0.08:
            if z > 0.31 + 0.03 * nz(u, v, 4.0, 8.1) and r < 1.42:
                return self.heath
            t = nz(u, v, 2.2, 8.8) + 0.45 * nz(u, v, 7.0, 9.1)
            return self.hill[0 if t > 0.12 else (1 if t > -0.05 else (2 if t > -0.22 else 3))]
        return self.inf[0 if nz(u, v, 4.0, 9.7) > -0.1 else 1]

    def clear(self, x, y, r):
        """Room for a tussock: the hill pasture, or the meadow between the street and the shore away from what stands there."""
        info = {}
        land_z(x, y, info)
        if info['dun']:
            return False
        if info['hm'] > 0.15 and info['rho'] > dyke_rho(info['th']) + 0.05:
            return not any(math.hypot(info['u'] - cu_, info['v'] - cv_) < 0.07 for cu_, cv_, *_ in CLEITS)
        return info['rho'] < -0.1 and info['sd'] > 0.07 and not any(math.hypot(info['u'] - bu, info['v'] - bv) < 0.2 for bu, bv in BUILT + PLANTI)

    def dress(self):
        """Nothing to lay: the painting is the ground's."""


land = Land(base=land_z, grass=('#7a9b49', '#86a553'))
land.add(Site(land))
land.build(rings=360, segs=1100)
print('KILDA ground', round(time.time() - T_START, 1))


def gz(X, Y):
    """The ground's height in metres at world (X, Y) metres."""
    return land.z(X * S, Y * S) / S


def footing(X, Y, th, w, d):
    """The highest and lowest ground (metres) under a footprint w x d metres turned th at (X, Y)."""
    c, s_ = math.cos(th), math.sin(th)
    zs = [gz(X + u * c - v * s_, Y + u * s_ + v * c) for u in (-w / 2, 0.0, w / 2) for v in (-d / 2, 0.0, d / 2)]
    return max(zs), min(zs)


def frame_at(u, v, th):
    """World metres and turn of a building at (u, v) in the picture's frame, its front facing down the street's radius."""
    x, y = world(u, v)
    tx, ty = world(math.cos(th), -math.sin(th))
    return x / S, y / S, math.atan2(ty, tx)


# ------------------------------------------------------------------ small solids gathered by role
class Bag:
    def __init__(self, smooth=False):
        self.d, self.smooth = {}, smooth

    def lists(self, role):
        return self.d.setdefault(role, ([], []))

    def hexa(self, role, c):
        """A six-faced solid from eight corners: a loop of four, then the loop opposite it in the same order."""
        V, F = self.lists(role)
        b = len(V)
        V.extend(c)
        F.extend(((b + 3, b + 2, b + 1, b), (b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5),
                  (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)))

    def make(self, mats, prefix):
        for role, (V, F) in self.d.items():
            if F:
                scenery._mesh(f'{prefix}{role}', V, F, [mats[role]], smooth=self.smooth)


STN = Bag()                                       # stones, slabs, ropes: flat-shaded
SM = Bag(smooth=True)                             # turf caps, thatch, sheep, boulders: smooth
TONES = ('st1', 'st2', 'st3', 'st4')


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def band(wo, ho, wi, hi, shape):
    """The band between two openings' outlines, open at the foot: a frame."""
    o, i = window_outline(wo, ho, shape, 10), window_outline(wi, hi, shape, 10)
    return [o[1]] + o[2:] + [o[0], i[0]] + list(reversed(i[2:])) + [i[1]]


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
    """A wall's face from (ax, ay) to (bx, by) in the plan's current frame, its outward normal to the right: u metres along it,
    z up, d out; `lean` metres in for each metre up (a battered wall)."""

    def __init__(self, ax, ay, bx, by, lean=0.0):
        L = math.hypot(bx - ax, by - ay)
        self.ax, self.ay, self.L = ax, ay, L
        self.ux, self.uy = (bx - ax) / L, (by - ay) / L
        self.nx, self.ny = self.uy, -self.ux
        self.lean = lean
        self.holes = []

    def P(self, u, z, d):
        dd = d - self.lean * z
        return PL.p(self.ax + self.ux * u + self.nx * dd, self.ay + self.uy * u + self.ny * dd, z)

    def prism(self, role, pts, d0, d1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(self.P(u, z, d1)) for u, z in pts], [bm.verts.new(self.P(u, z, d0)) for u, z in pts])

    def plate(self, role, outer, d0, d1, holes=None):
        plate(K.bm(role), self.P, outer, self.holes if holes is None else holes, d0, d1)


def stone(face, role, u0, z0, u1, z1, d0, d1, j=0.014):
    """One stone on a face, its front a little uneven."""
    jj = [rng.uniform(-j, j) for _ in range(4)]
    STN.hexa(role, [face.P(u0, z0, d0), face.P(u1, z0, d0), face.P(u1, z1, d0), face.P(u0, z1, d0),
                    face.P(u0, z0, d1 + jj[0]), face.P(u1, z0, d1 + jj[1]), face.P(u1, z1, d1 + jj[2]), face.P(u0, z1, d1 + jj[3])])


def courses(face, u0, u1, z0, z1, top=None, holes=(), ch=(0.2, 0.34), sl=(0.3, 0.8), gap=0.06, out=(0.03, 0.09), back=-0.14, tones=TONES):
    """Coursed rubble laid on a face from u0 to u1, z0 up to z1 (or under top(u), a gable's rakes), round the holes."""
    z = z0
    while z < z1 - 0.08:
        h = rng.uniform(*ch)
        if z + h > z1 - 0.06:
            h = z1 - z
        u = u0 - rng.uniform(0.0, sl[1] * 0.7)
        while u < u1:
            L = rng.uniform(*sl)
            a, b = max(u, u0), min(u + L - gap, u1)
            u += L
            if b - a < 0.12:
                continue
            zt = z + h - gap
            if top is not None:
                lim = min(top(a), top(b)) - 0.02
                if lim - z < 0.1:
                    continue
                zt = min(zt, lim)
            if any(a < hb and b > ha and z < zb and zt > za for ha, za, hb, zb in holes):
                continue
            stone(face, rng.choice(tones), a, z, b, zt, back, rng.uniform(*out))
        z += h


def jambs(face, u, z, w, h, shape='rect', out=0.08, role='dressed', sill=True):
    """An opening's dressed surround: jamb stones long and short in turn, a lintel (or an arch of voussoirs with its
    keystone), a projecting sill; each a hair into the opening so none lies on the reveal's face."""
    spring = h - w / 2 if shape == 'round' else h
    n = max(2, int(round(spring / 0.32)))
    for s in (-1, 1):
        for k in range(n):
            za, zb = z + spring * k / n, z + spring * (k + 1) / n - 0.035
            wd = 0.34 if (k + (s > 0)) % 2 else 0.22
            if s < 0:
                stone(face, role, u - w / 2 - wd, za, u - w / 2 + 0.03, zb, -0.16, out)
            else:
                stone(face, role, u + w / 2 - 0.03, za, u + w / 2 + wd, zb, -0.16, out)
    if shape == 'round':
        face.prism(role, put(band(w + 0.56, h + 0.28, w - 0.06, h - 0.03, 'round'), u, z - 0.04), -0.16, out)
        face.prism(role, [(u - 0.13, z + h - 0.08), (u + 0.13, z + h - 0.08), (u + 0.19, z + h + 0.34), (u - 0.19, z + h + 0.34)], -0.16, out + 0.04)
    else:
        stone(face, role, u - w / 2 - 0.34, z + h - 0.03, u + w / 2 + 0.34, z + h + 0.27, -0.16, out + 0.01, j=0.0)
    if sill:
        stone(face, role, u - w / 2 - 0.13, z - 0.13, u + w / 2 + 0.13, z + 0.03, -0.2, 0.16, j=0.0)
    return (u - w / 2 - 0.3, z - 0.15, u + w / 2 + 0.3, z + h + (0.38 if shape == 'round' else 0.3))


def sash(face, u, z, w, h, dep=0.34, shape='rect', bars=(2, 2)):
    """A sash window set back in its reveal: the glass, the white frame, its meeting rail and glazing bars."""
    face.prism('glass', put(window_outline(w + 0.1, h + 0.05, shape, 10), u, z - 0.04), -dep - 0.05, -dep)
    s0, s1 = -dep + 0.005, -dep + 0.07
    spring = h - w / 2 if shape == 'round' else h
    if shape == 'round':
        face.prism('sash', put(band(w + 0.04, h + 0.02, w - 0.13, h - 0.08, 'round'), u, z), s0, s1)
    else:
        face.prism('sash', quad(u - w / 2 - 0.02, z + h - 0.08, u + w / 2 + 0.02, z + h + 0.02), s0, s1)
        for s in (-1, 1):
            face.prism('sash', quad(u + s * w / 2 - 0.07, z - 0.02, u + s * w / 2 + 0.07, z + h), s0, s1)
    face.prism('sash', quad(u - w / 2 - 0.02, z - 0.02, u + w / 2 + 0.02, z + 0.08), s0, s1)
    face.prism('sash', quad(u - w / 2, z + spring * 0.5 - 0.045, u + w / 2, z + spring * 0.5 + 0.045), s0 + 0.004, s1 + 0.03)
    cols, rows = bars
    for k in range(1, cols):
        uu = u - w / 2 + w * k / cols
        face.prism('sash', quad(uu - 0.03, z + 0.05, uu + 0.03, z + (h - 0.05 if shape == 'round' else h - 0.05)), s0 + 0.008, s1 - 0.015)
    for half in (0, 1):
        for k in range(1, rows):
            zz = z + spring * 0.5 * (half + k / rows)
            face.prism('sash', quad(u - w / 2, zz - 0.025, u + w / 2, zz + 0.025), s0 + 0.01, s1 - 0.017)


def plank_door(face, u, z, w, h, role, dep=0.32, fan=False):
    """A ledged door of planks set back in its opening, a fanlight over it when the head is round."""
    hh = h - w / 2 if fan else h
    face.prism('doorDk', quad(u - w / 2 - 0.05, z - 0.02, u + w / 2 + 0.05, z + hh), -dep - 0.06, -dep)
    n = 4
    for k in range(n):
        u0 = u - w / 2 + w * k / n + 0.015
        face.prism(role, quad(u0, z, u0 + w / n - 0.03, z + hh - 0.02), -dep + 0.005, -dep + 0.04)
    if fan:
        face.prism('glass', put(window_outline(w + 0.1, h + 0.05, 'round', 10), u, z - 0.03), -dep - 0.12, -dep - 0.07)
        face.prism('sash', quad(u - w / 2, z + hh - 0.02, u + w / 2, z + hh + 0.08), -dep - 0.07, -dep + 0.03)
        for a in (-0.5, 0.0, 0.5):
            face.prism('sash', [(u + 0.02 * math.cos(a), z + hh), (u - 0.02, z + hh), (u - 0.02 + 0.4 * w * math.sin(a), z + hh + 0.45 * w * math.cos(a)),
                                (u + 0.03 + 0.4 * w * math.sin(a), z + hh + 0.45 * w * math.cos(a))], -dep - 0.07, -dep - 0.02)


def step_stone(face, u, w):
    stone(face, 'dressed', u - w / 2 - 0.12, -0.3, u + w / 2 + 0.12, -0.04, -0.2, 0.42, j=0.0)


def roof(role, x0, x1, y0, y1, ze, zr, over=0.28, courses_=9, lip=0.03, thick=0.16, rolls=0.0, ridge='ridge'):
    """A gabled roof along x: each slope a slab from its eave (its top ze over the wall's face) to the ridge (zr), its
    courses' lower edges standing proud; rolls running down it every `rolls` metres; a capping along the ridge."""
    ym = (y0 + y1) / 2
    slope = (zr - ze) / (ym - y0)
    for a in (y0 - over, y1 + over):
        za = ze - over * slope
        pts = [(a, za - thick)]
        for i in range(courses_):
            t0, t1 = i / courses_, (i + 1) / courses_
            pts.append((a + (ym - a) * t0, za + (zr - za) * t0 + lip))
            pts.append((a + (ym - a) * t1, za + (zr - za) * t1))
        pts.append((ym, zr - thick))
        K.prism_x(role, x0, x1, pts)
        if rolls:
            n = int((x1 - x0 - 0.3) / rolls)
            for k in range(n + 1):
                xr = x0 + 0.15 + (x1 - x0 - 0.3) * k / max(1, n)
                K.prism_x(role, xr - 0.04, xr + 0.04, [(a + 0.02 * (1 if a < ym else -1), za + lip + 0.004), (ym, zr + lip + 0.004),
                                                       (ym, zr + lip + 0.07), (a + 0.02 * (1 if a < ym else -1), za + lip + 0.07)])
    K.prism_x(ridge, x0 - 0.02, x1 + 0.02, [(ym - 0.22, zr - 0.04), (ym + 0.22, zr - 0.04), (ym + 0.1, zr + lip + 0.13), (ym - 0.1, zr + lip + 0.13)])


def roof_under(y, y0, y1, ze, zr):
    """The roof's underside over a wall face's point y (the gable's rake), for the gable's own top."""
    ym = (y0 + y1) / 2
    return ze + (zr - ze) * (1.0 - abs(y - ym) / (ym - y0)) + 0.02


def stack(x, y, z0, z1, wx, wy, pots=1):
    """A chimney stack in coursed stone, its cement cope and its pots."""
    K.box('core', x - wx / 2 + 0.02, y - wy / 2 + 0.02, x + wx / 2 - 0.02, y + wy / 2 - 0.02, z0, z1)
    for f, L in ((Face(x - wx / 2, y - wy / 2, x + wx / 2, y - wy / 2), wx), (Face(x + wx / 2, y - wy / 2, x + wx / 2, y + wy / 2), wy),
                 (Face(x + wx / 2, y + wy / 2, x - wx / 2, y + wy / 2), wx), (Face(x - wx / 2, y + wy / 2, x - wx / 2, y - wy / 2), wy)):
        courses(f, -0.02, L + 0.02, z0, z1 - 0.1, ch=(0.17, 0.24), sl=(0.22, 0.45), gap=0.045, out=(0.02, 0.05), back=-0.08)
    K.box('cope', x - wx / 2 - 0.07, y - wy / 2 - 0.07, x + wx / 2 + 0.07, y + wy / 2 + 0.07, z1 - 0.12, z1 + 0.04)
    for k in range(pots):
        py = y + (0.0 if pots == 1 else (k - (pots - 1) / 2) * 0.36)
        K.solid('pot', [(x + 0.12 * math.cos(a * math.pi / 4), py + 0.12 * math.sin(a * math.pi / 4)) for a in range(8)], z1 + 0.03, z1 + 0.42)
        K.solid('pot', [(x + 0.15 * math.cos(a * math.pi / 4), py + 0.15 * math.sin(a * math.pi / 4)) for a in range(8)], z1 + 0.36, z1 + 0.46)


# ------------------------------------------------------------------ the 1860s cottages
def cottage(th, roofed, door_role):
    L, D, T, E, RG = 9.6, 5.2, 0.6, 2.4, 4.5
    u, v = at(0.048, th)
    X, Y, a = frame_at(u, v, th)
    zt, zl = footing(X, Y, a, L + 1.0, D + 1.0)
    PL.set(X, Y, a, zt + 0.06)
    base = zl - zt - 0.6
    sb = zl - zt - 0.3                                       # the stones start a little under the ground
    x0, x1, y0, y1 = -L / 2, L / 2, -D / 2, D / 2
    fr, bk = Face(x0, y0, x1, y0), Face(x1, y1, x0, y1)
    gl, gr = Face(x0, y1, x0, y0), Face(x1, y0, x1, y1)
    WW, WH, WZ, DW, DH = 0.78, 0.98, 0.85, 0.86, 1.86
    fo = [(L / 2, 0.0, DW, DH, 'door'), (L / 2 - 2.55, WZ, WW, WH, 'win'), (L / 2 + 2.55, WZ, WW, WH, 'win')]
    bo = [(L / 2 - 1.7, 1.05, 0.6, 0.72, 'win')]
    for face, ops in ((fr, fo), (bk, bo)):
        rects = []
        for uu, zz, w, h, kind in ops:
            face.holes.append(put(quad(-w / 2, 0.0, w / 2, h), uu, zz))
            rects.append(jambs(face, uu, zz, w, h, sill=kind == 'win'))
            if roofed:
                if kind == 'win':
                    sash(face, uu, zz, w, h)
                else:
                    plank_door(face, uu, zz, w, h, door_role)
            if kind == 'door':
                step_stone(face, uu, w)
        face.plate('core', quad(0.0, base, L, E - 0.01), -T, 0.0)
        courses(face, -0.06, L + 0.06, sb, E - 0.01, holes=rects)
    def rake(uu):
        return roof_under(uu, 0.0, D, E - 0.02, RG - 0.02) if roofed else E + (RG - E) * (1.0 - abs(uu - D / 2) / (D / 2))
    gable = [(T, base), (D - T, base), (D - T, E), (D, E), (D / 2, RG), (0.0, E), (T, E)]
    for face in (gl, gr):
        if roofed:
            face.plate('core', gable, -T, 0.0, holes=[])
        else:                                                    # the inner half cut for the fireplace
            face.plate('core', gable, -T * 0.5, 0.0, holes=[])
            face.plate('core', gable, -T, -T * 0.5 + 0.005, holes=[put(quad(-0.5, 0.0, 0.5, 0.95), D / 2, 0.0)])
        courses(face, -0.06, D + 0.06, sb, RG, top=rake)
    for sx in (x0 + T / 2, x1 - T / 2):
        stack(sx, 0.0, RG - 0.9, RG + 0.95, 0.76, 1.0)
    if roofed:
        roof('felt', x0 - 0.18, x1 + 0.18, y0, y1, E + 0.18, RG + 0.18, rolls=0.62)
    else:
        # the shell: cope stones on the wall heads and up the rakes, the inner faces, the fireplaces, nettles and fallen stone
        for face, Lf in ((fr, L), (bk, L)):
            uu = -0.05
            while uu < Lf:
                w = rng.uniform(0.4, 0.7)
                stone(face, rng.choice(TONES), uu, E - 0.02, min(uu + w - 0.05, Lf + 0.05), E + rng.uniform(0.1, 0.16), -T - 0.04, 0.05)
                uu += w
        for face in (gl, gr):
            for s in (-1, 1):
                for k in range(6):
                    t0, t1 = k / 6, (k + 1) / 6 - 0.02
                    ua, ub = D / 2 + s * (D / 2) * (1.0 - t0), D / 2 + s * (D / 2) * (1.0 - t1)
                    za, zb = E + (RG - E) * t0, E + (RG - E) * t1
                    face.prism('dressed', [(ua, za - 0.1), (ub, zb - 0.1), (ub, zb + 0.12), (ua, za + 0.12)], -T - 0.05, 0.06)
        fi, bi = Face(x1 - T, y0 + T, x0 + T, y0 + T), Face(x0 + T, y1 - T, x1 - T, y1 - T)
        gli, gri = Face(x0 + T, y0 + T, x0 + T, y1 - T), Face(x1 - T, y1 - T, x1 - T, y0 + T)
        Li, Di = L - 2 * T, D - 2 * T
        courses(fi, 0.0, Li, 0.02, E - 0.01, holes=[((L / 2 - T) - (x - L / 2) - w / 2 - 0.05, zz - 0.05, (L / 2 - T) - (x - L / 2) + w / 2 + 0.05, zz + h + 0.32)
                                                     for x, zz, w, h, _ in fo], out=(0.02, 0.06))
        courses(bi, 0.0, Li, 0.02, E - 0.01, holes=[((x - T) - w / 2 - 0.05, zz - 0.05, (x - T) + w / 2 + 0.05, zz + h + 0.32) for x, zz, w, h, _ in
                                                     [(L - uu, zz, w, h, k) for uu, zz, w, h, k in bo]], out=(0.02, 0.06))
        for face in (gli, gri):
            fp = (Di / 2 - 0.62, -0.1, Di / 2 + 0.62, 1.3)
            courses(face, 0.0, Di, 0.02, RG, top=lambda uu: E + (RG - E) * (1.0 - abs(uu + T - D / 2) / (D / 2)) - 0.05, holes=[fp], out=(0.02, 0.06))
            stone(face, 'dressed', Di / 2 - 0.65, 0.95, Di / 2 + 0.65, 1.22, -0.2, 0.06, j=0.0)
            for s in (-1, 1):
                stone(face, 'dressed', Di / 2 + s * 0.5 - 0.1, 0.0, Di / 2 + s * 0.5 + 0.1, 0.95, -0.15, 0.03, j=0.0)
            face.prism('soot', quad(Di / 2 - 0.5, 0.0, Di / 2 + 0.5, 0.95), -T * 0.5 - 0.02, -T * 0.5 + 0.003)
        K.box('floor', x0 + T - 0.02, y0 + T - 0.02, x1 - T + 0.02, y1 - T + 0.02, base, 0.02)
        V, F = SM.lists('nettle')
        for _ in range(9):
            nx_, ny_ = rng.uniform(x0 + T + 0.3, x1 - T - 0.3), rng.uniform(y0 + T + 0.3, y1 - T - 0.3)
            scenery._stone(V, F, PL.p(nx_, ny_, 0.15), rng.uniform(0.3, 0.55) * S, rng.uniform(0.3, 0.5) * S, 0.3 * S, rng.uniform(0, 3), rng.random())
        for _ in range(7):
            sx_, sy_ = rng.uniform(x0 + T + 0.2, x1 - T - 0.2), rng.uniform(y0 + T + 0.2, y1 - T - 0.2)
            K.turned_box(rng.choice(TONES), sx_, sy_, rng.uniform(0.3, 0.6), rng.uniform(0.2, 0.4), 0.0, rng.uniform(0.12, 0.25), rng.uniform(0, 3))
    PL.set()
    return X, Y, a


# ------------------------------------------------------------------ rounded walls: blackhouses and cleits
def loop_pts(hx, hy, m, n):
    """A rounded rectangle (a superellipse) half hx by hy, n points evenly spaced along it, counter-clockwise."""
    dense = []
    for k in range(n * 24):
        t = 2 * math.pi * k / (n * 24)
        c, s_ = math.cos(t), math.sin(t)
        dense.append((hx * math.copysign(abs(c) ** (2 / m), c), hy * math.copysign(abs(s_) ** (2 / m), s_)))
    cum = [0.0]
    for p, q in zip(dense, dense[1:] + dense[:1]):
        cum.append(cum[-1] + math.dist(p, q))
    out = []
    for k in range(n):
        s = cum[-1] * k / n
        j = min(len(dense) - 1, bisect.bisect_right(cum, s) - 1)
        p, q = dense[j], dense[(j + 1) % len(dense)]
        t = (s - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
        out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def normals(pts):
    n = len(pts)
    out = []
    for k in range(n):
        (ax, ay), (bx, by) = pts[k - 1], pts[(k + 1) % n]
        L = math.hypot(bx - ax, by - ay)
        out.append(((by - ay) / L, -(bx - ax) / L))
    return out


def ring_wall(role, outer, inner, z0, z1, lean, gap=None, gap_top=0.0):
    """A wall round a building from z0 to z1: between an outer loop (battered in by `lean` a metre) and an inner one
    (the same count of points); segments where gap(x, y) is true are built only from gap_top up (a doorway)."""
    bm = K.bm(role)
    no = normals(outer)
    n = len(outer)
    for k in range(n):
        j = (k + 1) % n
        mx, my = (outer[k][0] + outer[j][0]) / 2, (outer[k][1] + outer[j][1]) / 2
        lo = gap_top if gap is not None and gap(mx, my) else z0
        def o(i, z):
            return (outer[i][0] - no[i][0] * lean * (z - z0), outer[i][1] - no[i][1] * lean * (z - z0))
        bot = [o(k, lo), o(j, lo), inner[j], inner[k]]
        top = [o(k, z1), o(j, z1), inner[j], inner[k]]
        add_prism(bm, [bm.verts.new(PL.p(x, y, lo)) for x, y in bot], [bm.verts.new(PL.p(x, y, z1)) for x, y in top])


def loop_courses(outer, z0, z1, lean, skip=None, ch=(0.2, 0.32), sl=(0.32, 0.7), gap=0.06, out=(0.04, 0.11), back=-0.2, tones=TONES, cap=None):
    """Coursed dry stone round a loop (counter-clockwise): each stone a chord of it, battered in with the wall; skip(x, y, z0,
    z1) leaves a doorway; cap=(h, out) lays a last course of flat slabs standing out (a cleit's lintels under its turf)."""
    P = outer + outer[:1]
    cum = [0.0]
    for p, q in zip(P, P[1:]):
        cum.append(cum[-1] + math.dist(p, q))
    Ltot = cum[-1]

    def pt(s):
        s %= Ltot
        j = min(len(P) - 2, bisect.bisect_right(cum, s) - 1)
        t = (s - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
        return P[j][0] + (P[j + 1][0] - P[j][0]) * t, P[j][1] + (P[j + 1][1] - P[j][1]) * t

    z = z0
    while z < z1 - 0.06:
        last = cap is not None and z1 - z < cap[0] + 0.12
        h = cap[0] if last else rng.uniform(*ch)
        if z + h > z1:
            h = z1 - z
        s = rng.uniform(0.0, Ltot)
        end = s + Ltot
        while s < end - 0.1:
            Ls = rng.uniform(0.45, 0.8) if last else rng.uniform(*sl)
            Ls = min(Ls, end - s)
            (ax, ay), (bx, by) = pt(s), pt(s + Ls - gap)
            s += Ls
            cl = math.hypot(bx - ax, by - ay)
            if cl < 0.1:
                continue
            nx_, ny_ = (by - ay) / cl, -(bx - ax) / cl
            zt = z + h - (0.02 if last else gap)
            if skip is not None and skip((ax + bx) / 2, (ay + by) / 2, z, zt):
                continue
            d1 = rng.uniform(cap[1], cap[1] + 0.06) if last else rng.uniform(*out)
            j = [rng.uniform(-0.015, 0.015) for _ in range(4)]

            def c(px, py, zz, d):
                dd = d - lean * (zz - z0)
                return PL.p(px + nx_ * dd, py + ny_ * dd, zz)
            STN.hexa(rng.choice(tones), [c(ax, ay, z, back), c(bx, by, z, back), c(bx, by, zt, back), c(ax, ay, zt, back),
                                         c(ax, ay, z, d1 + j[0]), c(bx, by, z, d1 + j[1]), c(bx, by, zt, d1 + j[2]), c(ax, ay, zt, d1 + j[3])])
        z += h


def loaf(bag, role, z0, a, b, rise, m=4.0, nr=9, ns=48, wob=0.0, seed=0.0):
    """A rounded hump in the plan's frame: its foot the outline (|x|/a)^m + (y/b)^2 = 1 at z0, rising `rise`; closed under."""
    V, F = bag.lists(role)
    rings = []
    for i in range(nr + 1):
        psi = 0.5 * math.pi * i / (nr + 0.35)
        q = math.cos(psi)
        zz = z0 + rise * math.sin(psi)
        ring = []
        for j in range(ns):
            t = 2 * math.pi * j / ns
            c, s_ = math.cos(t), math.sin(t)
            x = a * q ** (2 / m) * math.copysign(abs(c) ** (2 / m), c)
            y = b * q * s_
            w = wob * nz(x + seed, y + 3.1 * seed, 1.4, seed) * math.sin(psi + 0.3) if wob else 0.0
            V.append(PL.p(x, y, zz + w))
            ring.append(len(V) - 1)
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(ns):
            j2 = (j + 1) % ns
            F.append((r0[j], r0[j2], r1[j2], r1[j]))
    V.append(PL.p(0.0, 0.0, z0 + rise))
    c = len(V) - 1
    top = rings[-1]
    for j in range(ns):
        F.append((top[j], top[(j + 1) % ns], c))
    F.append(tuple(reversed(rings[0])))


def loaf_z(x, y, z0, a, b, rise, m):
    q = 1.0 - (abs(x) / a) ** m - (y / b) ** 2
    return z0 + rise * math.sqrt(max(0.0, q))


def rope(pts, w=0.07):
    """A rope through (x, y, z) points in the plan's frame: a chain of square bars."""
    for p0, p1 in zip(pts, pts[1:]):
        A, B = PL.p(*p0), PL.p(*p1)
        d = B - A
        if d.length < 1e-9:
            continue
        d.normalize()
        side = d.cross(Vector((0.0, 0.0, 1.0)))
        if side.length < 1e-6:
            side = Vector((1.0, 0.0, 0.0))
        side.normalize()
        up = side.cross(d)
        hw = w * S / 2
        A, B = A - d * hw, B + d * hw
        STN.hexa('rope', [A - side * hw - up * hw, A + side * hw - up * hw, A + side * hw + up * hw, A - side * hw + up * hw,
                          B - side * hw - up * hw, B + side * hw - up * hw, B + side * hw + up * hw, B - side * hw + up * hw])


def weight(x, y, z, r=0.2):
    V, F = SM.lists('weight')
    scenery._stone(V, F, PL.p(x, y, z), r * S * rng.uniform(0.9, 1.2), r * S * rng.uniform(0.8, 1.0), r * S * 0.85, rng.uniform(0, 3), rng.random() * 9)


def blackhouse(u, v, th, kind):
    """A blackhouse of the 1830s: a thick double wall rounded at the corners, grass on its wall head, a low door with its
    lintel; thatch or turf humped over it inside the wall head, held by ropes over it both ways, weighted with stones."""
    L, W, T, H = 7.6, 5.0, 1.1, 1.65 if kind != 'ruin' else 1.3
    X, Y, a = frame_at(u, v, th)
    zt, zl = footing(X, Y, a, L, W)
    PL.set(X, Y, a, zt + 0.02)
    z0 = zl - zt - 0.4
    lean = 0.12
    outer = loop_pts(L / 2, W / 2, 3.2, 64)
    inner = loop_pts(L / 2 - T, W / 2 - T, 3.6, 64)
    door = (lambda x, y: abs(x - 0.6) < 0.45 and y < 0.0)
    DH = 1.25
    ring_wall('core', outer, inner, z0, H, lean, gap=door, gap_top=DH)
    loop_courses(outer, z0 + 0.25, H, lean, skip=lambda x, y, za, zb: abs(x - 0.6) < 0.7 and y < 0.0 and za < DH + 0.05)
    no = normals(outer)
    sx = 1.0 - lean * (H - z0) / (L / 2)
    head = [(px - nx_ * (lean * (H - z0) - 0.04), py - ny_ * (lean * (H - z0) - 0.04)) for (px, py), (nx_, ny_) in zip(outer, no)]
    ring_wall('turfHead', head, inner, H - 0.02, H + 0.12, 0.0)
    # the door: a lintel over it, the door set back in the passage, a sill stone
    PL.set(X, Y, a, zt + 0.02)
    yf = -W / 2 + lean * (DH - z0)
    lf = Face(-0.4, yf, 1.6, yf)
    stone(lf, 'dressed', 0.25, DH - 0.02, 1.75, DH + 0.26, -0.5, 0.14, j=0.0)
    if kind != 'ruin':
        K.box('doorT', 0.18, -W / 2 + T - 0.18, 1.02, -W / 2 + T - 0.1, -0.02, DH - 0.01)
        for k in range(3):
            K.box('door2', 0.2 + 0.27 * k + 0.01, -W / 2 + T - 0.21, 0.2 + 0.27 * (k + 1) - 0.01, -W / 2 + T - 0.17, 0.0, DH - 0.03)
    else:
        K.box('floor', -L / 2 + T - 0.05, -W / 2 + T - 0.05, L / 2 - T + 0.05, W / 2 - T + 0.05, z0, 0.03)
        Vn, Fn = SM.lists('nettle')
        for _ in range(5):
            scenery._stone(Vn, Fn, PL.p(rng.uniform(-L / 2 + T + 0.4, L / 2 - T - 0.4), rng.uniform(-0.4, 0.4), 0.15), 0.45 * S, 0.35 * S, 0.3 * S, 0.0, rng.random())
        PL.set()
        return
    # the roof over the wall head, and its ropes
    ra, rb, rz, rise, m = L / 2 - T + 0.45, W / 2 - T + 0.45, H - 0.05, (1.75 if kind == 'thatch' else 1.4), 4.0
    loaf(SM, 'thatch' if kind == 'thatch' else 'turfRoof', rz, ra, rb, rise, m=m, nr=10, ns=56, wob=0.05 if kind == 'turf' else 0.025, seed=X * 0.01)
    n = 7
    for k in range(n):
        xr = -ra * 0.82 + 1.64 * ra * k / (n - 1)
        ym = rb * math.sqrt(max(0.0, 1.0 - (abs(xr) / ra) ** m))
        pts = [(xr, -ym - 0.32, H + 0.12)]
        pts += [(xr, -ym + 2 * ym * i / 14, loaf_z(xr, -ym + 2 * ym * i / 14, rz, ra, rb, rise, m) + 0.05) for i in range(15)]
        pts += [(xr, ym + 0.32, H + 0.12)]
        rope(pts)
        weight(xr, -ym - 0.4, H + 0.3)
        weight(xr, ym + 0.4, H + 0.3)
    for yr in (-0.5 * rb, 0.0, 0.5 * rb):
        xm = ra * (1.0 - (yr / rb) ** 2) ** (1 / m)
        pts = [(-xm - 0.32, yr, H + 0.12)]
        pts += [(-xm + 2 * xm * i / 18, yr, loaf_z(-xm + 2 * xm * i / 18, yr, rz, ra, rb, rise, m) + 0.05) for i in range(19)]
        pts += [(xm + 0.32, yr, H + 0.12)]
        rope(pts)
        weight(-xm - 0.4, yr, H + 0.3)
        weight(xm + 0.4, yr, H + 0.3)
    PL.set()


def cleit(x, y, L, W, H, a, door_side):
    """A cleit: a dry-stone store battered in, a course of flat lintels standing out under its turf, a rounded turf top, a
    low door with its lintel on one end or the downhill side."""
    X, Y = x / S, y / S
    c_, s_ = math.cos(a), math.sin(a)

    def g(u, v):
        return gz(X + u * c_ - v * s_, Y + u * s_ + v * c_)
    g0 = g(0.0, 0.0)
    kx, ky = (g(L / 2, 0.0) - g(-L / 2, 0.0)) / L, (g(0.0, W / 2) - g(0.0, -W / 2)) / W
    dev = [g(u, v) - g0 - kx * u - ky * v for u in (-L / 2, 0.0, L / 2) for v in (-W / 2, 0.0, W / 2)]
    PL.set(X, Y, a, g0, kx, ky)                             # the hut follows its slope, so it stays low on the downhill side
    zt, zl = max(dev), min(dev)
    top = H + min(zt, 0.3)
    z0 = zl - 0.35
    lean = 0.15
    outer = loop_pts(L / 2, W / 2, 3.4, 44)
    inner = loop_pts(L / 2 - 0.6, W / 2 - 0.6, 3.4, 44)
    DW, DH = 0.6, min(0.95, H - 0.5)
    dtop = min(top - 0.35, DH + max(0.0, 0.5 * zt))
    if door_side == 'end':
        gap = (lambda px, py: px > 0.0 and abs(py) < DW / 2 + 0.05)
        skip = (lambda px, py, za, zb: px > 0.0 and abs(py) < DW / 2 + 0.2 and za < dtop)
    else:
        gap = (lambda px, py: py < 0.0 and abs(px) < DW / 2 + 0.05)
        skip = (lambda px, py, za, zb: py < 0.0 and abs(px) < DW / 2 + 0.2 and za < dtop)
    ring_wall('core', outer, inner, z0, top, lean, gap=gap, gap_top=dtop)
    loop_courses(outer, z0 + 0.2, top, lean, skip=skip, cap=(0.14, 0.1))
    K.box('dark', -L / 2 + 0.7, -W / 2 + 0.7, L / 2 - 0.7, W / 2 - 0.7, z0, zl + 0.02)
    if door_side == 'end':
        xf = L / 2 - lean * (dtop - z0)
        f = Face(xf, -1.0, xf, 1.0)
        stone(f, 'dressed', 1.0 - DW / 2 - 0.35, dtop - 0.02, 1.0 + DW / 2 + 0.35, dtop + 0.22, -0.4, 0.12, j=0.0)
    else:
        yf = -W / 2 + lean * (dtop - z0)
        f = Face(-1.0, yf, 1.0, yf)
        stone(f, 'dressed', 1.0 - DW / 2 - 0.35, dtop - 0.02, 1.0 + DW / 2 + 0.35, dtop + 0.22, -0.4, 0.12, j=0.0)
    sh = lean * (top - z0)
    loaf(SM, rng.choice(('turf1', 'turf2', 'turf3')), top - 0.05, L / 2 - sh + 0.14, W / 2 - sh + 0.14, rng.uniform(0.7, 1.0), m=3.0, nr=8, ns=40,
         wob=0.07, seed=x * 7.0)
    PL.set()


# ------------------------------------------------------------------ dry-stone walls along the ground
def drystone(path, H=1.15, wb=0.75, wt=0.45, closed=False, ends=(True, True)):
    """A dry-stone wall along a path of world (X, Y) metres, on the ground: battered, both faces in courses of stone
    stepping with the ground, a cope of upright slabs leaning along it."""
    P, _ = scenery._resample(path + (path[:1] if closed else []), 0.5)
    fr_ = scenery._frames(P)
    gs = [gz(x, y) for x, y in P]
    bm = K.bm('core')
    rows = []
    for (x, y, nx_, ny_, tx, ty), g in zip(fr_, gs):
        rows.append([bm.verts.new(PL.p(x + nx_ * wb / 2, y + ny_ * wb / 2, g - 0.4)), bm.verts.new(PL.p(x - nx_ * wb / 2, y - ny_ * wb / 2, g - 0.4)),
                     bm.verts.new(PL.p(x - nx_ * wt / 2, y - ny_ * wt / 2, g + H - 0.12)), bm.verts.new(PL.p(x + nx_ * wt / 2, y + ny_ * wt / 2, g + H - 0.12))])
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(4):
            bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
    if not closed:
        bm.faces.new(rows[0])
        bm.faces.new(list(reversed(rows[-1])))
    cum = [0.0]
    for p, q in zip(P, P[1:]):
        cum.append(cum[-1] + math.dist(p, q))
    Ltot = cum[-1]

    def pt(s):
        s = max(0.0, min(Ltot, s))
        j = min(len(P) - 2, bisect.bisect_right(cum, s) - 1)
        t = (s - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
        return P[j][0] + (P[j + 1][0] - P[j][0]) * t, P[j][1] + (P[j + 1][1] - P[j][1]) * t

    def half(zr):
        return wb / 2 + (wt / 2 - wb / 2) * (zr + 0.4) / (H - 0.12 + 0.4)

    for side in (1, -1):
        zr = -0.15
        while zr < H - 0.35:
            h = rng.uniform(0.2, 0.3)
            s = -rng.uniform(0.0, 0.4) if not closed else rng.uniform(0.0, 0.4)
            while s < Ltot:
                Ls = rng.uniform(0.3, 0.65)
                a0, a1 = max(0.0, s), min(Ltot, s + Ls - 0.05)
                s += Ls
                if a1 - a0 < 0.12:
                    continue
                (ax, ay), (bx, by) = pt(a0), pt(a1)
                cl = math.hypot(bx - ax, by - ay)
                if cl < 0.08:
                    continue
                nx_, ny_ = -(by - ay) / cl * side, (bx - ax) / cl * side
                g = gz((ax + bx) / 2, (ay + by) / 2)
                zb, zt_ = g + zr, g + zr + h - 0.05
                d1 = rng.uniform(0.03, 0.09)
                j = [rng.uniform(-0.015, 0.015) for _ in range(4)]

                def c(px, py, zz, d):
                    off = half(zz - g) + d
                    return PL.p(px + nx_ * off, py + ny_ * off, zz)
                STN.hexa(rng.choice(TONES), [c(ax, ay, zb, -0.18), c(bx, by, zb, -0.18), c(bx, by, zt_, -0.18), c(ax, ay, zt_, -0.18),
                                             c(ax, ay, zb, d1 + j[0]), c(bx, by, zb, d1 + j[1]), c(bx, by, zt_, d1 + j[2]), c(ax, ay, zt_, d1 + j[3])])
            zr += h
    s = 0.15
    while s < Ltot - 0.1:                                       # the cope: upright slabs leaning along the wall
        th_ = rng.uniform(0.16, 0.26)
        (ax, ay), (bx, by) = pt(s), pt(s + th_)
        s += th_ + rng.uniform(0.04, 0.09)
        cl = math.hypot(bx - ax, by - ay)
        if cl < 0.05:
            continue
        tx, ty = (bx - ax) / cl, (by - ay) / cl
        nx_, ny_ = -ty, tx
        g = gz((ax + bx) / 2, (ay + by) / 2)
        hh, lean_ = rng.uniform(0.28, 0.42), rng.uniform(-0.1, 0.12)
        w2 = wt / 2 + rng.uniform(0.03, 0.08)
        zb = g + H - 0.2
        corners = []
        for (zz, sh) in ((zb, 0.0), (zb + hh, lean_)):
            loop_ = [(ax + tx * sh - nx_ * w2, ay + ty * sh - ny_ * w2), (bx + tx * sh - nx_ * w2, by + ty * sh - ny_ * w2),
                     (bx + tx * sh + nx_ * w2, by + ty * sh + ny_ * w2), (ax + tx * sh + nx_ * w2, ay + ty * sh + ny_ * w2)]
            corners += [PL.p(px, py, zz) for px, py in loop_]
        STN.hexa(rng.choice(TONES), corners)


def clip_path(pts, rmax=1.36):
    """The part of a path (world metres) from its start that stays inside rmax of the tile's centre."""
    out = []
    for X, Y in pts:
        if math.hypot(X * S, Y * S) > rmax:
            break
        out.append((X, Y))
    return out


def vpath(fn, n):
    """A path of world metres from a function of t (0..1) giving (u, v) in the picture's frame."""
    out = []
    for k in range(n + 1):
        x, y = world(*fn(k / n))
        out.append((x / S, y / S))
    return out


# ------------------------------------------------------------------ the street
COT = [TH0 + (k + 0.5) * DTH for k in range(NC)]
ROOFED = (False, True, True, False, True, True)
DOORS = ('doorG', 'doorB', 'doorG', 'doorB', 'doorG', 'doorB')
for k, th in enumerate(COT):
    cottage(th, ROOFED[k], DOORS[k])
for k, kind in enumerate(('thatch', 'turf', 'ruin', 'thatch', 'turf')):
    th = TH0 + (k + 1) * DTH
    blackhouse(*at(0.152, th), th, kind)
print('KILDA street', round(time.time() - T_START, 1))

# the flagged path along the fronts
s_th = TH0 - 0.01
while s_th < TH1 + 0.12:
    rr = R_ST - 0.07
    while rr < R_ST - 0.024:
        lw = rng.uniform(0.6, 1.0) * S / R_ST
        dw = rng.uniform(0.5, 0.85) * S
        th0, th1 = s_th + 0.03 * S / R_ST, s_th + lw - 0.06 * S / R_ST
        r0, r1 = rr + 0.03 * S, min(rr + dw - 0.03 * S, R_ST - 0.022)
        cs = []
        g = gz(*[c / S for c in world(*at(0.5 * (r0 + r1) - R_ST, 0.5 * (th0 + th1)))])
        top = g + 0.05 + rng.uniform(-0.015, 0.015)
        for zz in (g - 0.12, top):
            for rho_, th_ in ((r0, th0), (r0, th1), (r1, th1), (r1, th0)):
                xw, yw = world(*at(rho_ - R_ST, th_))
                cs.append(PL.p(xw / S, yw / S, zz))
        STN.hexa(rng.choice(('flag1', 'flag2', 'flag1')), cs)
        rr += dw
    s_th += rng.uniform(0.6, 1.0) * S / R_ST


# ------------------------------------------------------------------ the church and school, the manse, the factor's house, the feather store
def building(u, v, th, L, D, E, RG, wall, roofrole, fronts, backs=(), lefts=(), rights=(), T=0.65, chimneys=(True, True), storeys=1,
             face_th=None):
    """A gabled building facing down its radius (or turned to face_th), its openings given as (u along the face, z, w, h, kind, shape)."""
    X, Y, a = frame_at(u, v, th if face_th is None else face_th)
    zt, zl = footing(X, Y, a, L + 1.0, D + 1.0)
    PL.set(X, Y, a, zt + 0.08)
    base = zl - zt - 0.6
    sb = zl - zt - 0.3
    x0, x1, y0, y1 = -L / 2, L / 2, -D / 2, D / 2
    faces = [(Face(x0, y0, x1, y0), L, fronts), (Face(x1, y1, x0, y1), L, backs)]
    gables = [(Face(x0, y1, x0, y0), lefts), (Face(x1, y0, x1, y1), rights)]
    stonewall = wall == 'stone'
    for face, Lf, ops in faces:
        rects = []
        for uu, zz, w, h, kind, shape in ops:
            face.holes.append(put(window_outline(w, h, shape, 10), uu, zz))
            if stonewall:
                rects.append(jambs(face, uu, zz, w, h, shape=shape, sill=kind != 'door'))
            else:
                face.prism('dressed', put(band(w + 0.4, h + 0.2, w - 0.06, h - 0.03, shape), uu, zz - 0.04), -0.1, 0.07)
                if kind != 'door':
                    stone(face, 'dressed', uu - w / 2 - 0.15, zz - 0.14, uu + w / 2 + 0.15, zz + 0.03, -0.2, 0.14, j=0.0)
            if kind == 'door':
                plank_door(face, uu, zz, w, h, 'doorG' if wall == 'harl' else 'doorB', fan=shape == 'round')
                step_stone(face, uu, w)
            else:
                sash(face, uu, zz, w, h, shape=shape, bars=(2, 3) if h > 1.6 else (2, 2))
        face.plate('core' if stonewall else 'harl', quad(0.0, base, Lf, E - 0.01), -T, 0.0)
        if stonewall:
            courses(face, -0.06, Lf + 0.06, sb, E - 0.01, holes=rects)
        else:
            for uq in (0.0, Lf):                                       # raised quoins at the corners
                z = sb + 0.2
                k = 0
                while z < E - 0.3:
                    w = 0.55 if k % 2 else 0.32
                    ua, ub = (uq - 0.02, uq + w) if uq == 0.0 else (uq - w, uq + 0.02)
                    stone(face, 'dressed', ua, z, ub, z + 0.3, -0.1, 0.05, j=0.0)
                    z += 0.34
                    k += 1
    gable = [(T, base), (D - T, base), (D - T, E), (D, E), (D / 2, RG), (0.0, E), (T, E)]
    for face, ops in gables:
        rects = []
        for uu, zz, w, h, kind, shape in ops:
            face.holes.append(put(window_outline(w, h, shape, 10), uu, zz))
            if stonewall:
                rects.append(jambs(face, uu, zz, w, h, shape=shape, sill=kind != 'door'))
            else:
                face.prism('dressed', put(band(w + 0.4, h + 0.2, w - 0.06, h - 0.03, shape), uu, zz - 0.04), -0.1, 0.07)
            if kind == 'door':
                plank_door(face, uu, zz, w, h, 'doorB', fan=shape == 'round')
                step_stone(face, uu, w)
            else:
                sash(face, uu, zz, w, h, shape=shape, bars=(2, 3) if h > 1.6 else (2, 2))
        face.plate('core' if stonewall else 'harl', gable, -T, 0.0)
        if stonewall:
            courses(face, -0.06, D + 0.06, sb, RG, top=lambda uu: roof_under(uu, 0.0, D, E - 0.02, RG - 0.02), holes=rects)
        else:
            for uq in (0.0, D):
                z = sb + 0.2
                k = 1
                while z < E - 0.3:
                    w = 0.55 if k % 2 else 0.32
                    ua, ub = (uq - 0.02, uq + w) if uq == 0.0 else (uq - w, uq + 0.02)
                    stone(face, 'dressed', ua, z, ub, z + 0.3, -0.1, 0.05, j=0.0)
                    z += 0.34
                    k += 1
    for sx, on in zip((x0 + T / 2, x1 - T / 2), chimneys):
        if on:
            stack(sx, 0.0, RG - 1.0, RG + 1.0, 0.8, 1.2, pots=2)
    slope_len = math.hypot(D / 2 + 0.28, RG - E)
    roof(roofrole, x0 - 0.15, x1 + 0.15, y0, y1, E + 0.18, RG + 0.18, courses_=max(8, int(slope_len / 0.27)), lip=0.035, thick=0.15)
    PL.set()
    return X, Y, a


# the church (Robert Stevenson's, 1828): round-headed windows, the door in its west gable, the schoolroom of 1898 behind it
th_c = 0.53
cu, cv = at(0.05, th_c)
building(cu, cv, th_c, 15.0, 7.2, 3.9, 6.6, 'stone', 'slate',
         fronts=[(3.2, 0.9, 1.1, 2.4, 'win', 'round'), (7.5, 0.9, 1.1, 2.4, 'win', 'round'), (11.8, 0.9, 1.1, 2.4, 'win', 'round')],
         lefts=[(3.6, 0.0, 1.1, 2.5, 'door', 'round')], chimneys=(False, False))
su, sv = at(0.05 + 0.148, th_c - 0.01)
building(su, sv, th_c - 0.01, 9.0, 6.4, 3.2, 5.6, 'stone', 'slate',
         fronts=[], lefts=[(3.2, 0.95, 0.9, 1.3, 'win', 'rect')], backs=[(2.6, 0.95, 0.9, 1.3, 'win', 'rect'), (6.4, 0.95, 0.9, 1.3, 'win', 'rect')],
         chimneys=(False, True))
# the manse, nearer the shore, facing the bay
mu, mv = 1.03, -0.66
m_th = math.atan2(mu - 0.05, mv + 1.75) - 0.15
building(mu, mv, m_th, 11.0, 7.0, 5.2, 7.9, 'harl', 'slate', face_th=m_th,
         fronts=[(2.6, 0.95, 0.9, 1.45, 'win', 'rect'), (5.5, 0.0, 1.0, 2.15, 'door', 'rect'), (8.4, 0.95, 0.9, 1.45, 'win', 'rect'),
                 (2.6, 3.35, 0.85, 1.25, 'win', 'rect'), (5.5, 3.35, 0.85, 1.25, 'win', 'rect'), (8.4, 3.35, 0.85, 1.25, 'win', 'rect')],
         lefts=[(3.5, 3.35, 0.7, 1.0, 'win', 'rect')])
# the factor's house, up behind the church
fu, fv = at(0.42, 0.565)
building(fu, fv, 0.565, 9.4, 6.6, 5.0, 7.6, 'stone', 'slate',
         fronts=[(2.3, 0.95, 0.85, 1.35, 'win', 'rect'), (4.7, 0.0, 0.95, 2.1, 'door', 'rect'), (7.1, 0.95, 0.85, 1.35, 'win', 'rect'),
                 (2.3, 3.25, 0.8, 1.2, 'win', 'rect'), (7.1, 3.25, 0.8, 1.2, 'win', 'rect')])
# the feather store by the shore
fs_th = 0.31
fsu, fsv = at(-0.2, fs_th)
building(fsu, fsv, fs_th, 14.0, 6.0, 2.7, 4.7, 'stone', 'slate',
         fronts=[(2.4, 0.0, 1.2, 2.0, 'door', 'rect'), (5.4, 1.0, 0.6, 0.75, 'win', 'rect'), (8.6, 1.0, 0.6, 0.75, 'win', 'rect'), (11.6, 0.0, 1.2, 2.0, 'door', 'rect')],
         chimneys=(False, False))
print('KILDA buildings', round(time.time() - T_START, 1))

# ------------------------------------------------------------------ the jetty and the boats
JU0, JV0, JU1, JV1 = 0.19, -0.43, 0.09, -0.9
jx0, jy0 = world(JU0, JV0)
jx1, jy1 = world(JU1, JV1)
JA = math.atan2(jy1 - jy0, jx1 - jx0)
JL = math.hypot(jx1 - jx0, jy1 - jy0) / S
PL.set(jx0 / S, jy0 / S, JA, 0.0)
gr = land.z(jx0, jy0) / S
JW, JT = 4.4, 1.35
prof = [(-2.0, -1.6), (JL, -1.6), (JL, JT), (5.0, JT), (-2.0, max(JT - 0.05, gr + 0.12))]
K.prism_y('jetty', -JW / 2, JW / 2, prof)
for face, Lf in ((Face(-2.0, -JW / 2, JL, -JW / 2), JL + 2.0), (Face(JL, JW / 2, -2.0, JW / 2), JL + 2.0), (Face(JL, -JW / 2, JL, JW / 2), JW)):
    courses(face, 0.0, Lf, -0.6, JT - 0.25, ch=(0.42, 0.55), sl=(0.9, 1.5), gap=0.05, out=(0.02, 0.05), back=-0.1, tones=('jet1', 'jet2'))
for s in (-1, 1):
    K.box('jettyTop', 3.0, s * JW / 2 - 0.2, JL + 0.12, s * JW / 2 + 0.2, JT - 0.25, JT + 0.16)
K.box('jettyTop', JL - 0.2, -JW / 2 - 0.2, JL + 0.15, JW / 2 + 0.2, JT - 0.25, JT + 0.16)
for xb in (8.0, 15.0, JL - 1.2):
    K.solid('iron', [(xb + 0.18 * math.cos(k * math.pi / 4), JW / 2 - 0.55 + 0.18 * math.sin(k * math.pi / 4)) for k in range(8)], JT, JT + 0.55)
    K.solid('iron', [(xb + 0.25 * math.cos(k * math.pi / 4), JW / 2 - 0.55 + 0.25 * math.sin(k * math.pi / 4)) for k in range(8)], JT + 0.5, JT + 0.62)
for k in range(7):                                             # steps down its side to the water
    zt_ = JT - 0.2 * (k + 1)
    K.box('jetty', JL - 9.0 + 0.55 * k, -JW / 2 - 1.1, JL - 9.0 + 0.55 * (k + 1) + 0.02, -JW / 2 + 0.05, -1.4, zt_)
PL.set()


def hull(name, x, y, head, L, B, D, paint, deck, open_=False):
    """A boat's hull: a transom stern, full in the middle, a sharp bow sheering up; decked, or open with thwarts."""
    c, s_ = math.cos(head), math.sin(head)
    rings = []
    for i in range(15):
        t = i / 14
        b = max(0.03, 0.5 * B * (0.8 + 0.2 * sst(0.0, 0.4, t)) * math.sqrt(max(0.0, 1.0 - (max(0.0, t - 0.45) / 0.55) ** 2)))
        sh = D * (1.0 + 0.3 * t ** 2)
        kz = -0.5 * D * (1.0 - 0.7 * t)
        ring_ = [(-b, sh), (-0.96 * b, 0.45 * sh), (-0.6 * b, 0.25 * kz), (0.0, kz), (0.6 * b, 0.25 * kz), (0.96 * b, 0.45 * sh), (b, sh)]
        if open_:
            ring_ += [(0.85 * b, sh), (0.8 * b, 0.35 * D), (-0.8 * b, 0.35 * D), (-0.85 * b, sh)]
        along = -L / 2 + L * t
        rings.append([PL.p(x + c * along - s_ * a, y + s_ * along + c * a, z) for a, z in ring_])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a_, b_ in zip(vs, vs[1:]):
        for j in range(n):
            f = bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
            f.material_index = 0 if j < 6 else 1
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    multi(name, bm, [M[paint], M[deck]], smooth=True)


M['skHull'] = material('skHull', '#2e5f86', 0.45)
M['skHullW'] = material('skHullW', '#e9e6dd', 0.5)
M['skDeck'] = material('skDeck', '#a88a60', 0.7)
# the rowing boat at the jetty's steps, its thwarts and oars
PL.set(jx0 / S, jy0 / S, JA, 0.0)
q = PL.p(JL - 5.5, -JW / 2 - 2.6, 0.0)
PL.set()
hull('skRowboat', q.x / S, q.y / S, JA, 6.2, 1.9, 0.55, 'skHullW', 'skDeck', open_=True)
PL.set(q.x / S, q.y / S, JA, 0.0)
for xt in (-1.4, 0.0, 1.3):
    K.box('timber', xt - 0.14, -0.75, xt + 0.14, 0.75, 0.3, 0.38)
K.turned_box('timber', 0.3, 0.2, 3.4, 0.09, 0.4, 0.46, 0.12)
K.turned_box('timber', 0.1, -0.25, 3.4, 0.09, 0.4, 0.46, -0.1)
PL.set()
# a launch moored out in the bay: decked, its wheelhouse with real windows
mx, my = world(0.62, -1.06)
MH = 2.2
hull('skLaunch', mx / S, my / S, MH, 9.5, 3.1, 0.9, 'skHull', 'skDeck')
PL.set(mx / S, my / S, MH, 0.95)
for f, Lf in ((Face(-2.0, -0.9, 0.6, -0.9), 2.6), (Face(0.6, 0.9, -2.0, 0.9), 2.6), (Face(0.6, -0.84, 0.6, 0.84), 1.68), (Face(-2.0, 0.84, -2.0, -0.84), 1.68)):
    n = 2 if Lf > 2 else 1
    for k in range(n):
        uu = Lf * (k + 0.5) / n
        f.holes.append(put(quad(-0.36, 0.0, 0.36, 0.55), uu, 0.95))
        f.prism('glass', put(quad(-0.41, -0.04, 0.41, 0.6), uu, 0.95), -0.16, -0.09)
    f.plate('cabin', quad(0.0, -0.1, Lf, 1.8), -0.08, 0.0)
K.box('cabinRoof', -2.15, -1.05, 0.75, 1.05, 1.78, 1.92)
K.box('iron', -0.85, -0.05, -0.75, 0.05, 1.9, 3.6)
PL.set()
print('KILDA jetty', round(time.time() - T_START, 1))

# ------------------------------------------------------------------ the croft walls, the head dyke, the graveyard
for k in range(NC + 1):
    th = TH0 + k * DTH
    r_start = 0.215 if 0 < k < NC else 0.12
    path = vpath(lambda t, th=th, r0=r_start: at(r0 + (dyke_rho(th) - 0.012 - r0) * t, th + 0.012 * math.sin(5.0 * t + k)), 24)
    path = clip_path(path)
    if len(path) > 2:
        drystone(path)
DYKE = clip_path(vpath(lambda t: at(dyke_rho(-0.46 + 1.04 * t), -0.46 + 1.04 * t), 160))
DYKE = [p for p in DYKE if math.hypot(p[0] * S, p[1] * S) < 1.36]
drystone(DYKE, H=1.65, wb=1.0, wt=0.55)
# the graveyard: its oval wall with a gap on the street side, the small rough gravestones inside
GPTS = []
for k in range(64):
    t = 2 * math.pi * k / 64
    if abs(math.atan2(math.sin(t + math.pi / 2), math.cos(t + math.pi / 2))) < 0.22:
        continue
    a_, b_ = GR_A * math.cos(t), GR_B * math.sin(t)
    c, s_ = math.cos(GR_TH), math.sin(GR_TH)
    gu, gv = GU + a_ * c + b_ * s_, GV - a_ * s_ + b_ * c
    x, y = world(gu, gv)
    GPTS.append((x / S, y / S))
k0 = next(i for i in range(1, len(GPTS)) if math.dist(GPTS[i], GPTS[i - 1]) > 1.5 * math.dist(GPTS[1], GPTS[2]))
drystone(GPTS[k0:] + GPTS[:k0], H=1.3, wb=0.8, wt=0.5)
for k in range(14):
    gu = GU + rng.uniform(-0.65, 0.65) * GR_A
    gv = GV + rng.uniform(-0.5, 0.6) * GR_B
    x, y = world(gu, gv)
    X, Y = x / S, y / S
    g = gz(X, Y)
    PL.set(X, Y, math.atan2(*reversed(world(math.cos(GR_TH), -math.sin(GR_TH)))) + rng.uniform(-0.15, 0.15), g)
    hgt = rng.uniform(0.45, 0.85)
    tilt = rng.uniform(-0.12, 0.12)
    K.prism_x('grave', -rng.uniform(0.18, 0.28), rng.uniform(0.18, 0.28), [(-0.06, -0.3), (0.06, -0.3), (0.06 + tilt * hgt, hgt), (-0.06 + tilt * hgt, hgt)])
PL.set()
print('KILDA walls', round(time.time() - T_START, 1))

# the planticrubs: little round dry-stone yards on the meadow below the street, where kale seedlings were raised
PLANTI = [at(-0.19, th) for th in (-0.42, -0.2, 0.06)]
for pu, pv in PLANTI:
    x, y = world(pu, pv)
    drystone([(x / S + 1.8 * math.cos(2 * math.pi * k / 20), y / S + 1.8 * math.sin(2 * math.pi * k / 20)) for k in range(20)], H=1.0, wb=0.6, wt=0.4,
             closed=True)
# a boat hauled up on the beach
bu_, bv_ = at(-0.31, -0.08)
x, y = world(bu_, bv_)
PL.set(0.0, 0.0, 0.0, gz(x / S, y / S) + 0.32)
hull('skBeached', x / S, y / S, math.atan2(*reversed(world(math.cos(-0.08), -math.sin(-0.08)))) + 0.35, 5.8, 1.8, 0.55, 'skHullW', 'skDeck', open_=True)
PL.set()

# ------------------------------------------------------------------ the cleits
BUILT = []
for th in COT:
    BUILT.append(at(0.05, th))
for k in range(NC - 1):
    BUILT.append(at(0.152, TH0 + (k + 1) * DTH))
BUILT += [(cu, cv), (su, sv), (mu, mv), (fu, fv), (fsu, fsv), (GU, GV)] + PLANTI + [(bu_, bv_)]
CLEITS = []
inside = 0
tries = 0
while len(CLEITS) < 78 and tries < 30000:
    tries += 1
    u, v = rng.uniform(-1.4, 1.4), rng.uniform(-0.7, 1.4)
    x, y = world(u, v)
    if math.hypot(x, y) > 1.33:
        continue
    info = {}
    land_z(x, y, info)
    rho, th = info['rho'], info['th']
    if info['sd'] < 0.15 or info['dun']:
        continue
    if any(math.hypot(u - bu, v - bv) < 0.16 for bu, bv in BUILT):
        continue
    if rho < dyke_rho(th) + 0.06:
        if inside >= 7 or rho < 0.26 or not (TH0 < th < TH1):
            continue
        s = (th - TH0) / DTH
        if abs(s - round(s)) < 0.22 or in_grave(u, v, 0.05):
            continue
    elif nz(u, v, 3.5, 2.2) < -0.12 + 0.25 * rng.random():
        continue
    if land.slope(x, y) > 0.62:
        continue
    if any(math.hypot(u - cu_, v - cv_) < 0.085 for cu_, cv_, *_ in CLEITS):
        continue
    if rho < dyke_rho(th) + 0.06:
        inside += 1
    e = 0.01
    gx_ = (land.z(x + e, y) - land.z(x - e, y)) / (2 * e)
    gy_ = (land.z(x, y + e) - land.z(x, y - e)) / (2 * e)
    a = math.atan2(gy_, gx_) + math.pi / 2 if math.hypot(gx_, gy_) > 0.02 else rng.uniform(0, math.pi)
    big = rng.random()
    CLEITS.append((u, v, x, y, 3.4 + 2.6 * big, 2.2 + 0.7 * big, 1.15 + 0.45 * rng.random(), a))
for u, v, x, y, L, W, H, a in CLEITS:
    # the long axis along the contour; the door on the downhill side (towards the camera) or on an end
    ca, sa = math.cos(a), math.sin(a)
    down = (-sa, ca)
    e = 0.02
    if land.z(x + down[0] * e, y + down[1] * e) < land.z(x - down[0] * e, y - down[1] * e):
        a += math.pi                                         # so the plan's -y (where a side door goes) is downhill
    cleit(x, y, L, W, H, a, 'side' if rng.random() < 0.6 else 'end')
print('KILDA cleits', len(CLEITS), round(time.time() - T_START, 1))

# ------------------------------------------------------------------ crags, scree, boulders, Dun's rocks
RV, RF = [], []
SV, SF = [], []
crags = 0
for _ in range(9000):
    if crags >= 80:
        break
    u, v = rng.uniform(-1.4, 1.4), rng.uniform(0.2, 1.45)
    x, y = world(u, v)
    if math.hypot(x, y) > 1.36:
        continue
    info = {}
    z = land_z(x, y, info)
    if info['hm'] < 0.3 or land.slope(x, y) < 0.55 or nz(u, v, 4.5, 5.1) < 0.08:
        continue
    if any(math.hypot(u - cu_, v - cv_) < 0.1 for cu_, cv_, *_ in CLEITS):
        continue
    e = 0.01
    gx_ = (land.z(x + e, y) - land.z(x - e, y)) / (2 * e)
    gy_ = (land.z(x, y + e) - land.z(x, y - e)) / (2 * e)
    gl_ = math.hypot(gx_, gy_) or 1.0
    tx, ty = -gy_ / gl_, gx_ / gl_
    crags += 1
    for j in range(rng.randint(3, 7)):
        o = rng.uniform(-0.05, 0.05)
        px, py = x + tx * o, y + ty * o
        r_ = rng.uniform(0.008, 0.024)
        scenery._block(RV, RF, px, py, land.z(px, py) - 0.35 * r_, r_, rng)
    for j in range(rng.randint(6, 14)):
        o, dn = rng.uniform(-0.05, 0.05), rng.uniform(0.02, 0.09)
        px, py = x + tx * o - gx_ / gl_ * dn, y + ty * o - gy_ / gl_ * dn
        if math.hypot(px, py) > 1.4:
            continue
        r_ = rng.uniform(0.0025, 0.006)
        scenery._block(SV, SF, px, py, land.z(px, py) - 0.3 * r_, r_, rng)
for _ in range(7000):                                        # stones on the painted rock and scree, so none of it is flat paint
    u, v = rng.uniform(-1.4, 1.4), rng.uniform(0.2, 1.45)
    x, y = world(u, v)
    if math.hypot(x, y) > 1.38:
        continue
    info = {}
    land_z(x, y, info)
    if info['hm'] < 0.08 or info['rho'] < dyke_rho(info['th']) + 0.015:
        continue
    sl = land.slope(x, y)
    nzv = 1.0 / math.sqrt(1.0 + sl * sl)
    if nzv < 0.55 or (nzv < 0.74 and nz(u, v, 6.0, 4.2) > 0.36):
        r_ = rng.uniform(0.006, 0.015)
        scenery._block(RV, RF, x, y, land.z(x, y) - 0.5 * r_, r_, rng)
    elif nzv < 0.84 and info['hm'] > 0.35 and nz(u, v, 7.0, 6.6) > 0.36:
        for _k in range(3):
            px, py = x + rng.uniform(-0.01, 0.01), y + rng.uniform(-0.01, 0.01)
            r_ = rng.uniform(0.002, 0.0045)
            scenery._block(SV, SF, px, py, land.z(px, py) - 0.3 * r_, r_, rng)
DV, DF = [], []
for k in range(90):                                          # Dun's crags along its crest and down its seaward cliffs
    t = rng.uniform(0.06, 0.94)
    j = min(len(DUN) - 2, int(t * (len(DUN) - 1)))
    f = t * (len(DUN) - 1) - j
    u = DUN[j][0] + (DUN[j + 1][0] - DUN[j][0]) * f
    v = DUN[j][1] + (DUN[j + 1][1] - DUN[j][1]) * f
    dx, dy = DUN[j + 1][0] - DUN[j][0], DUN[j + 1][1] - DUN[j][1]
    dl = math.hypot(dx, dy)
    off = rng.uniform(-0.05, 0.0)
    u, v = u - dy / dl * off, v + dx / dl * off
    x, y = world(u, v)
    r_ = rng.uniform(0.01, 0.024)
    scenery._block(DV, DF, x, y, land.z(x, y) - 0.45 * r_, r_, rng)
for k in range(40):                                          # skerries at its foot
    t = rng.uniform(0.0, 1.0)
    j = min(len(DUN) - 2, int(t * (len(DUN) - 1)))
    f = t * (len(DUN) - 1) - j
    u = DUN[j][0] + (DUN[j + 1][0] - DUN[j][0]) * f
    v = DUN[j][1] + (DUN[j + 1][1] - DUN[j][1]) * f
    dx, dy = DUN[j + 1][0] - DUN[j][0], DUN[j + 1][1] - DUN[j][1]
    dl = math.hypot(dx, dy)
    off = rng.choice((-1, 1)) * rng.uniform(0.07, 0.11)
    u, v = u - dy / dl * off, v + dx / dl * off
    x, y = world(u, v)
    if math.hypot(x, y) > 1.38:
        continue
    r_ = rng.uniform(0.005, 0.014)
    scenery._block(DV, DF, x, y, max(0.0, land.z(x, y)) - 0.45 * r_, r_, rng)
BV, BF = [], []
for _ in range(5000):                                        # the boulder beach
    if len(BV) > 700 * 162:
        break
    u, v = rng.uniform(-1.3, 1.3), rng.uniform(-1.2, -0.3)
    sd = shore_d(u, v)
    if not (-0.004 < sd < 0.04):
        continue
    x, y = world(u, v)
    if math.hypot(x, y) > 1.4:
        continue
    jx_, jy_ = view(x, y)
    if abs(jx_ - (JU0 + JU1) / 2) < 0.09 and jy_ > JV1:
        continue
    r_ = rng.uniform(0.0035, 0.008)
    scenery._stone(BV, BF, (x, y, G + max(0.0, land.z(x, y)) + 0.2 * r_), r_, r_ * rng.uniform(0.7, 1.0), r_ * rng.uniform(0.55, 0.8), rng.uniform(0, 3), rng.random() * 9)
scenery._mesh('skCrags', RV, RF, [scenery_rock('skCragRock', '#6c675f', scale=0.03, bump=0.8)], smooth=False)
scenery._mesh('skScreeStones', SV, SF, [scenery_rock('skScreeStone', '#8a857d', scale=0.01, bump=0.6)], smooth=False)
scenery._mesh('skDunCrags', DV, DF, [scenery_rock('skDunCrag', '#544e48', scale=0.03, bump=0.9)], smooth=False)
scenery._mesh('skBoulders', BV, BF, [scenery_rock('skBoulder', '#99938a', scale=0.02, bump=0.4)], smooth=True)
print('KILDA rocks', crags, round(time.time() - T_START, 1))

# rough grass in tussocks over the hills
grass_drifts(land, size=0.0085, cap=1300, seed=41, colours=('#617a3a', '#6d8040', '#55703a'))

# ------------------------------------------------------------------ Soay sheep, people
WOOL = ('wool1', 'wool1', 'wool2', 'wool3')


def sheep(X, Y, a):
    k = 1.5                                                  # drawn a little larger so they read, as the people are
    g = gz(X, Y)
    c, s_ = math.cos(a), math.sin(a)
    V, F = SM.lists(rng.choice(WOOL))
    scenery._stone(V, F, PL.p(X, Y, g + 0.5 * k), 0.5 * k * S, 0.23 * k * S, 0.24 * k * S, a, rng.random() * 9)
    V2, F2 = SM.lists('sheepHead')
    graze = rng.random() < 0.5
    hx, hy = X + c * 0.55 * k, Y + s_ * 0.55 * k
    scenery._stone(V2, F2, PL.p(hx, hy, g + (0.22 if graze else 0.62) * k), 0.17 * k * S, 0.09 * k * S, 0.1 * k * S, a, rng.random() * 9)
    for lx, ly in ((0.3, 0.12), (0.3, -0.12), (-0.3, 0.12), (-0.3, -0.12)):
        px, py = X + (c * lx - s_ * ly) * k, Y + (s_ * lx + c * ly) * k
        q = PL.p(px, py, g)
        scenery._prism(V2, F2, q.x, q.y, (g - 0.05) * S, (g + 0.42 * k) * S, 0.045 * k * S, 0.035 * k * S, sides=5)


HERDS = [(-0.92, -0.62, 6), (-0.35, -0.38, 4), (0.62, 0.62, 7), (-0.55, 0.5, 6), (0.05, 0.62, 5), (1.15, -0.32, 4), (-1.05, 0.55, 5), (0.35, 0.3, 3)]
nsheep = 0
for hu, hv, n in HERDS:
    for _ in range(n):
        for _try in range(20):
            u, v = hu + rng.gauss(0.0, 0.05), hv + rng.gauss(0.0, 0.04)
            x, y = world(u, v)
            info = {}
            land_z(x, y, info)
            if math.hypot(x, y) < 1.34 and info['sd'] > 0.05 and land.slope(x, y) < 0.65 and not any(math.hypot(u - bu, v - bv) < 0.12 for bu, bv in BUILT) \
                    and not any(math.hypot(u - cu_, v - cv_) < 0.06 for cu_, cv_, *_ in CLEITS):
                sheep(x / S, y / S, rng.uniform(0, 2 * math.pi))
                nsheep += 1
                break
SC = PL.people_scale(exaggerate=1.5)
spots = []
for th, dr in ((-0.43, 0.0), (-0.2, 0.0), (0.02, 0.0), (0.1, 0.005), (0.27, 0.0), (0.49, 0.0)):
    x, y = world(*at(-0.047 + dr, th))
    spots.append((x / S, y / S, gz(x / S, y / S) + 0.05))
PL.set(jx0 / S, jy0 / S, JA, 0.0)
for xx, yy in ((9.0, 0.6), (16.0, -0.8), (21.0, 0.3)):
    q = PL.p(xx, yy, JT)
    spots.append((q.x / S, q.y / S, JT))
PL.set()
x, y = world(*at(-0.1, 0.43))
spots.append((x / S, y / S, gz(x / S, y / S)))
K.people(spots, SC, seed=23)
print('KILDA sheep', nsheep, 'people', len(spots), round(time.time() - T_START, 1))


# ------------------------------------------------------------------ materials
def stonemat(name, c, c2):
    return cavity(material(name, c, 0.9, vary=c2, vary_scale=1.0 / (0.25 * S), bump=0.35, bump_scale=1.0 / (0.06 * S)), 0.012, 0.5)


MATS = {'core': material('skCore', '#56514a', 0.95, vary='#4d4943', vary_scale=1.0 / (0.3 * S)),
        'st1': stonemat('skSt1', '#8b8579', '#827c70'), 'st2': stonemat('skSt2', '#7a746a', '#726c62'),
        'st3': stonemat('skSt3', '#9a9386', '#90897c'), 'st4': stonemat('skSt4', '#8f8b72', '#87836a'),
        'dressed': cavity(material('skDressed', '#a7a194', 0.85, vary='#9e988b', vary_scale=1.0 / (0.3 * S), bump=0.2, bump_scale=1.0 / (0.05 * S)), 0.012, 0.55),
        'harl': cavity(material('skHarl', '#e7e1d2', 0.85, vary='#ddd7c7', vary_scale=1.0 / (0.6 * S), bump=0.15, bump_scale=1.0 / (0.04 * S)), 0.015, 0.6),
        'felt': cavity(material('skFelt', '#45484b', 0.78, vary='#3e4144', vary_scale=1.0 / (0.8 * S)), 0.012, 0.55),
        'slate': cavity(material('skSlate', '#59606a', 0.6, vary='#515861', vary_scale=1.0 / (0.4 * S), bump=0.2, bump_scale=1.0 / (0.05 * S)), 0.012, 0.55),
        'ridge': material('skRidge', '#6d6a64', 0.8),
        'sash': material('skSash', '#efece4', 0.5),
        'glass': material('skGlass', '#2c3540', 0.25),
        'doorG': material('skDoorG', '#3f5a48', 0.6), 'doorB': material('skDoorB', '#3d5068', 0.6), 'doorDk': material('skDoorDk', '#232624', 0.8),
        'doorT': material('skDoorT', '#4b3d2e', 0.8), 'door2': material('skDoor2', '#5c4a37', 0.8),
        'cope': material('skCope', '#a9a59b', 0.8), 'pot': material('skPot', '#8c8277', 0.8),
        'soot': material('skSoot', '#3a3633', 0.95),
        'floor': material('skFloor', '#5f7e3b', 0.95, vary='#68853f', vary_scale=1.0 / (0.5 * S)),
        'turfHead': material('skTurfHead', '#66813e', 0.95, vary='#6f8844', vary_scale=1.0 / (0.4 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)),
        'dark': material('skDark', '#2d2a26', 0.95),
        'jetty': cavity(material('skJetty', '#aaa59a', 0.85, vary='#a09b90', vary_scale=1.0 / (0.6 * S)), 0.012, 0.6),
        'jettyTop': material('skJettyTop', '#bcb7ac', 0.85, vary='#b2ada2', vary_scale=1.0 / (0.6 * S)),
        'jet1': stonemat('skJet1', '#a49f94', '#9c978c'), 'jet2': stonemat('skJet2', '#b0ab9f', '#a8a397'),
        'iron': material('skIron', '#2f3236', 0.5, metallic=0.5),
        'timber': material('skTimber', '#8a6b48', 0.75),
        'cabin': material('skCabin', '#eeede6', 0.5), 'cabinRoof': material('skCabinRoof', '#d8d5cc', 0.6),
        'grave': cavity(material('skGrave', '#9b968b', 0.85, vary='#8f8a7f', vary_scale=1.0 / (0.2 * S)), 0.01, 0.55),
        'flag1': stonemat('skFlag1', '#9c968a', '#948e82'), 'flag2': stonemat('skFlag2', '#8b8579', '#837d71'),
        'rope': material('skRope', '#5e4d36', 0.9),
        'weight': scenery_rock('skWeight', '#8a847a', scale=0.01, bump=0.4),
        'thatch': thatch('skThatch', '#ad9764', '#7d6a45', scale=1.0 / (0.06 * S), streak=10.0),
        'turfRoof': material('skTurfRoof', '#647a3c', 0.95, vary='#6f8343', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.1 * S)),
        'turf1': material('skTurf1', '#5f7a39', 0.95, vary='#68823e', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.1 * S)),
        'turf2': material('skTurf2', '#6a8040', 0.95, vary='#728745', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.1 * S)),
        'turf3': material('skTurf3', '#566f35', 0.95, vary='#5e773a', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.1 * S)),
        'nettle': material('skNettle', '#3f5e2c', 0.9, vary='#4a6832', vary_scale=1.0 / (0.3 * S), bump=0.5, bump_scale=1.0 / (0.05 * S)),
        'wool1': material('skWool1', '#4b3324', 0.95, vary='#56392a', vary_scale=1.0 / (0.2 * S), bump=0.6, bump_scale=1.0 / (0.04 * S)),
        'wool2': material('skWool2', '#634530', 0.95, vary='#6d4c35', vary_scale=1.0 / (0.2 * S), bump=0.6, bump_scale=1.0 / (0.04 * S)),
        'wool3': material('skWool3', '#7d5b3b', 0.95, vary='#876342', vary_scale=1.0 / (0.2 * S), bump=0.6, bump_scale=1.0 / (0.04 * S)),
        'sheepHead': material('skSheepHead', '#33251b', 0.9)}
K.build(MATS)
STN.make(MATS, 'skS')
SM.make(MATS, 'skM')
print('KILDA built', round(time.time() - T_START, 1))
render('st-kilda')
