# Bath in the high-quality look (hq.py, parts.py), laid out in metres, drawn closer together to fit, and seen from the south-west.
# Bath Abbey: the west front with its great window of seven lights, the doorway cut deep in its orders, the niches with St Peter
# and St Paul and the king above the door, the octagonal turrets with the angels climbing (and coming down) Jacob's ladders carved
# up their faces, and the gable with Christ in his niche; the aisles and the clerestory with every Perpendicular window cut into
# the wall, its mullions running up into the four-centred head, transoms and cusped heads, frame, sill and label; buttresses
# stepping up to crocketed pinnacles, flying buttresses, pierced parapets, the transepts with their turrets, low lead roofs and the
# oblong tower with its louvred belfry windows, pierced parapet and four octagonal corner turrets with their openwork crowns. The
# Roman Baths beside it: the Great Bath's green water in its kerb, the Victorian columns on their Roman piers carrying the
# terrace, its balustrade lined with statues over the columns, the ranges round it and the Concert Room's glass dome; the King's
# Bath before the Pump Room, whose tall round-headed windows stand between pilasters and whose west front has its engaged
# Corinthian columns under a pediment; the North Colonnade's Ionic columns. The Royal Crescent's curve: a rusticated ground floor
# with its doors and windows cut in, the giant Ionic columns in the round, sash windows, entablature and balustrade, the slate
# roof in courses with dormers and chimney stacks, the area railings and a strip of its lawn. Georgian terraces of Bath stone
# between: sash windows cut in with architraves, sills and hoods, doorcases with fanlights, string courses, cornices, parapets,
# slate roofs with dormers and chimney stacks, railings along their areas. The statues are the scanned St John of Nepomuk
# (_sources/nepomuk/, CC0) carved in stone. Trees in groups, visitors, lamps; Bath's paving out to the rim.
# Run: blender -b --factory-startup -P bath.py -- bath-1024.png 1024 bath.blend [samples]
import itertools, math, os, random, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
import hq
from parts import *
from mathutils.geometry import tessellate_polygon

T0 = time.time()
setup()
S = 0.021                                       # scene units per metre
PL = Plan(S)
K = Kit(PL)
TURN = math.radians(15.0)                        # the plan turned on the tile, so the camera sees its south and west faces alike
UID = itertools.count()
SMOOTH = {}                                      # round parts (column shafts, chimney pots), shaded smooth


def nm(prefix):
    return f'{prefix}{next(UID)}'


def sm(role):
    return SMOOTH.setdefault(role, bmesh.new())


# ------------------------------------------------------------------ materials
def stone(name, base, mortar, vary, w, h):
    return cavity(ashlar(name, base, mortar, vary, w, h, S), 0.012, 0.55)


def plain(name, colour, dark, rough=0.72, metallic=0.0, bump=0.08):
    return cavity(material(name, colour, rough, vary=dark, vary_scale=1.0 / (3.0 * S), metallic=metallic, bump=bump,
                           bump_scale=1.0 / (0.25 * S)), 0.012, 0.6)


def slates(name, colour, dark, axis):
    return cavity(banded(material(name, colour, 0.7, vary=dark, vary_scale=1.0 / (4.0 * S), bump=0.1, bump_scale=1.0 / (0.2 * S)),
                         axis, 0.314 / (0.32 * S), strength=0.28), 0.012, 0.6)


def lead(name, axis):
    return cavity(banded(material(name, '#a4aaae', 0.55, vary='#979da2', vary_scale=1.0 / (3.0 * S), metallic=0.15), axis,
                         0.314 / (0.7 * S), strength=0.2), 0.012, 0.6)


FLAGS = cavity(ashlar('baFlags', '#d9cdb0', '#b9aa8b', '#cfc1a2', 1.6, 1.1, S), 0.01, 0.6)
ROLES = {
    'stone': stone('baStone', '#e2c792', '#c4aa78', '#d6b985', 1.2, 0.45),
    'stone2': stone('baStone2', '#e9d3a2', '#ccb487', '#dfc796', 1.0, 0.4),
    'stone3': stone('baStone3', '#d5b885', '#b89c6c', '#c9ab78', 1.1, 0.5),
    'abbey': stone('baAbbey', '#e7d4ab', '#c9b48b', '#dcc79e', 0.9, 0.42),
    'pave': stone('baPave', '#c9b897', '#a99877', '#bead8c', 1.5, 1.0),
    'trim': plain('baTrim', '#eedcb3', '#e3cfa5'),
    'carved': plain('baCarved', '#ecdcb8', '#dfcca8', bump=0.15),
    'statue': plain('baStatue', '#d3bf98', '#c6b28a', bump=0.1),
    'glass': material('baGlass', '#3e4d5c', 0.32, vary='#4c5d6d', vary_scale=1.0 / (1.5 * S)),
    'louvre': plain('baLouvre', '#6b6152', '#5f5648'),
    'sash': plain('baSash', '#f3f1eb', '#e8e5de', rough=0.55),
    'oak': material('baOak', '#6a4a2e', 0.7, vary='#593e26', vary_scale=1.0 / (0.4 * S)),
    'iron': material('baIron', '#3c4044', 0.5, metallic=0.4),
    'slateX': slates('baSlateX', '#5e6873', '#56606b', 'X'),
    'slateY': slates('baSlateY', '#5e6873', '#56606b', 'Y'),
    'slateC': plain('baSlateC', '#5e6873', '#56606b'),
    'ridge': plain('baRidge', '#4f5760', '#49515a'),
    'lead': lead('baLead', 'X'),
    'leadY': lead('baLeadY', 'Y'),
    'flags': FLAGS,
    'water': material('baWater', '#5f9672', 0.62, vary='#6aa27c', vary_scale=1.0 / (4.0 * S)),
    'area': plain('baArea', '#9d927e', '#91866f'),
    'pot': plain('baPot', '#b0704f', '#a06446'),
    'glassRoof': material('baGlassRoof', '#8fa6b1', 0.3, vary='#9fb4be', vary_scale=1.0 / S, metallic=0.2),
    'shade': material('baShade', '#7d6d55', 0.9),
    'lawn': M['lawn'],
    'lampGlass': material('baLampGlass', '#f6e7b4', 0.4),
    'doorG': material('baDoorG', '#36533f', 0.55), 'doorN': material('baDoorN', '#34465e', 0.55),
    'doorB': material('baDoorB', '#5e4029', 0.6), 'doorS': material('baDoorS', '#4b5d6b', 0.55),
}
LEAVES = ('doorG', 'doorN', 'doorB', 'doorS', 'oak')

bpy.data.objects['turf'].data.materials[0] = FLAGS               # Bath's paving out to the rim
BEFORE = set(bpy.data.objects)

_src = import_model('nepomuk', 'baFigure')
stand_sourced(_src, cut=0.2, turn=0.0, height=S, z=0.0, mat=ROLES['statue'], report=False)
_dec = _src.modifiers.new('fewer', 'DECIMATE')   # the scan's 400,000 points cut to a few percent: the figures stand 1 to 2 m tall
_dec.ratio = 0.04
bpy.context.view_layer.update()
FIG = bpy.data.meshes.new_from_object(_src.evaluated_get(bpy.context.evaluated_depsgraph_get()))   # a metre tall, its foot at the origin, facing -y
FIG.materials.clear()
FIG.materials.append(ROLES['statue'])
bpy.data.objects.remove(_src, do_unlink=True)
print('FIGURE', len(FIG.vertices), 'vertices', round(time.time() - T0, 1))


def statue(x, y, z, h, facing, flip=False):
    """A carved figure h metres tall standing at (x, y, z), facing `facing` radians; flipped, it hangs head down (an angel coming
    down the ladder)."""
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(h, 4)
    if flip:
        m = m @ Matrix.Translation((0.0, 0.0, S)) @ Matrix.Rotation(math.pi, 4, 'Y')
    ob = bpy.data.objects.new(nm('statue'), FIG)
    hq.COL.objects.link(ob)
    ob.matrix_world = m


# ------------------------------------------------------------------ shapes on a wall, in (u along it, z up)
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def tudor_rise(w, h):
    return min(0.3 * w, 0.45 * h)


def arch_z(w, h, shape, du):
    """The height of an opening's head du metres from its middle."""
    t = min(1.0, abs(du) / (w / 2))
    if shape == 'tudor':
        ra = tudor_rise(w, h)
        return h - ra + ra * max(0.0, 1.0 - t ** 1.15) ** (1 / 2.4)
    if shape == 'round':
        r = w / 2
        return h - r + r * math.sqrt(max(0.0, 1.0 - t * t))
    return h


def outline(w, h, shape, n=12):
    """An opening's outline: its foot first, then its head from the right springing over to the left. 'tudor' is the four-centred
    Perpendicular arch."""
    if shape == 'tudor':
        pts = [(-w / 2, 0.0), (w / 2, 0.0)]
        for k in range(n + 1):
            t = 1.0 - 2.0 * k / n
            pts.append((t * w / 2, arch_z(w, h, 'tudor', t * w / 2)))
        return pts
    if shape == 'round':
        return window_outline(w, h, 'round', steps=n)
    return window_outline(w, h, shape)


def band(wo, ho, wi, hi, shape):
    """The band between two openings' outlines, open at the foot: a frame, an order of a doorway."""
    o, i = outline(wo, ho, shape), outline(wi, hi, shape)
    return [o[1]] + o[2:] + [o[0], i[0]] + list(reversed(i[2:])) + [i[1]]


def label(wo, ho, wi, hi, shape, foot):
    """A hood mould: the band over an opening's head, its legs coming down to `foot`."""
    o, i = outline(wo, ho, shape)[2:], outline(wi, hi, shape)[2:]
    return [(wo / 2, foot)] + o + [(-wo / 2, foot), (-wi / 2, foot)] + list(reversed(i)) + [(wi / 2, foot)]


def plate(bm, F, outer, holes, d0, d1):
    """A slab from depth d0 to d1 in the frame F(u, z, d): its outline `outer` cut right through by `holes`."""
    loops = [outer] + list(holes)
    tris = tessellate_polygon([[Vector((u, z, 0.0)) for u, z in lp] for lp in loops])
    fv = [bm.verts.new(PL.p(*F(u, z, d1))) for lp in loops for u, z in lp]
    bv = [bm.verts.new(PL.p(*F(u, z, d0))) for lp in loops for u, z in lp]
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

    def facing(self):
        return math.atan2(self.ny, self.nx)

    def prism(self, role, pts, d0, d1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u, z, d1))) for u, z in pts], [bm.verts.new(PL.p(*self.F(u, z, d0))) for u, z in pts])

    def run(self, role, prof, u0, u1):
        """An outline of (d, z) points run along the face from u0 to u1: a cornice, a string course, a buttress."""
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u0, z, d))) for d, z in prof], [bm.verts.new(PL.p(*self.F(u1, z, d))) for d, z in prof])

    def build(self, role, shape, t):
        """The wall itself, t metres thick behind its face, its openings cut through."""
        plate(K.bm(role), self.F, shape, self.holes, -t, 0.0)


def strip(f, role, p, q, t, d0, d1):
    """A straight bar on a face from p to q ((u, z) points), t wide."""
    (u0, z0), (u1, z1) = p, q
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
    f.prism(role, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)], d0, d1)


# ------------------------------------------------------------------ openings, every one cut into its wall
def perp(f, u, z, w, h, lights=4, dep=0.6, fw=0.3, transoms=1, hood=True, role='trim', glass='glass', mw=0.24):
    """A Perpendicular window cut into its wall under a four-centred head: the glass set back `dep`, the mullions running straight
    up into the head, transoms with the lights' little arched heads under them, every light split again in the head, the reveal
    stepping in, a moulded frame, a sill and a label with its stops."""
    out = outline(w, h, 'tudor')
    f.holes.append(put(out, u, z))
    f.prism(glass, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    f.prism(role, put(band(w + 2 * fw, h + fw, w + 0.02, h + 0.01, 'tudor'), u, z), -0.08, 0.16)
    f.prism(role, put(band(w + 0.04, h + 0.02, w - 0.26, h - 0.16, 'tudor'), u, z), -dep * 0.5, -0.03)
    d0, d1 = -dep - 0.04, -dep + 0.15
    wl = w / lights
    spring = h - tudor_rise(w, h)
    for k in range(1, lights):
        du = -w / 2 + wl * k
        f.prism(role, quad(u + du - mw / 2, z - 0.05, u + du + mw / 2, z + arch_z(w, h, 'tudor', du) + 0.06), d0, d1)
    tiers = [z + (spring - 0.15) * (j + 1) / (transoms + 1) for j in range(transoms)] + [z + spring - 0.15]
    hb = 0.62 * wl + 0.08
    for j, zt in enumerate(tiers):
        for k in range(lights):
            uc = u - w / 2 + wl * (k + 0.5)
            f.prism(role, put(band(wl + 0.02, hb, wl - 0.2, hb - 0.12, 'pointed'), uc, zt - hb), d0 + 0.01, d1 - 0.01)
        if j < transoms:
            f.prism(role, quad(u - w / 2 - 0.03, zt, u + w / 2 + 0.03, zt + 0.22), d0 + 0.015, d1 - 0.015)
    for k in range(lights):
        du = -w / 2 + wl * (k + 0.5)
        f.prism(role, quad(u + du - mw * 0.35, z + spring - 0.15, u + du + mw * 0.35, z + arch_z(w, h, 'tudor', du) + 0.06), d0 + 0.02, d1 - 0.02)
    f.prism(role, quad(u - w / 2 - fw - 0.1, z - 0.32, u + w / 2 + fw + 0.1, z - 0.02), -0.12, 0.24)
    if hood:
        foot = spring - 0.5
        f.prism(role, put(label(w + 2 * fw + 0.6, h + fw + 0.36, w + 2 * fw + 0.1, h + fw + 0.08, 'tudor', foot), u, z), -0.06, 0.26)
        for s in (-1, 1):
            uu = u + s * (w / 2 + fw + 0.22)
            f.prism(role, quad(uu - 0.3, z + foot - 0.24, uu + 0.3, z + foot), -0.06, 0.26)


def louvres(f, u, z, w, h, dep=0.6, role='louvre'):
    """A belfry window's louvre boards across its lights."""
    spring = h - tudor_rise(w, h)
    n = int((spring - 0.4) / 0.42)
    for k in range(1, n):
        zz = z + k * (spring - 0.4) / n
        f.prism(role, quad(u - w / 2, zz, u + w / 2, zz + 0.16), -dep - 0.11, -dep + 0.06)


def sash(f, u, z, w, h, shape='rect', dep=0.34, fw=0.16, sill=True, hood=None, role='trim', key=False, glass='glass'):
    """A sash window cut into its wall: the glass set back, the white sashes with their meeting rail and glazing bars, an architrave
    round it, a sill, a keystone and a hood ('cornice' or 'pediment')."""
    out = outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(glass, put(offset_outline(out, 0.07), u, z), -dep - 0.1, -dep)
    s0, s1 = -dep - 0.02, -dep + 0.06
    f.prism('sash', put(band(w + 0.04, h + 0.02, w - 0.2, h - 0.12, shape), u, z), s0, s1)
    f.prism('sash', quad(u - w / 2, z - 0.02, u + w / 2, z + 0.12), s0 + 0.004, s1 - 0.004)
    sp = h - w / 2 if shape == 'round' else h
    f.prism('sash', quad(u - w / 2, z + sp * 0.5 - 0.05, u + w / 2, z + sp * 0.5 + 0.05), s0 + 0.006, s1 + 0.02)
    for c in (-1, 1):
        du = c * w / 6
        f.prism('sash', quad(u + du - 0.04, z + 0.1, u + du + 0.04, z + arch_z(w, h, shape, du) - 0.04), s0 + 0.01, s1 - 0.02)
    for t in (0.25, 0.75):
        f.prism('sash', quad(u - w / 2, z + sp * t - 0.035, u + w / 2, z + sp * t + 0.035), s0 + 0.012, s1 - 0.022)
    if fw:
        f.prism(role, put(band(w + 2 * fw, h + fw, w + 0.02, h + 0.01, shape), u, z), -0.05, 0.1)
    if sill:
        f.prism(role, quad(u - w / 2 - fw - 0.08, z - 0.17, u + w / 2 + fw + 0.08, z - 0.01), -0.06, 0.2)
    top = z + h + fw
    if key:
        f.prism(role, [(u - 0.15, z + h - 0.06), (u + 0.15, z + h - 0.06), (u + 0.24, top + 0.14), (u - 0.24, top + 0.14)], -0.05, 0.17)
    hw = w / 2 + fw + 0.18
    if hood in ('cornice', 'pediment'):
        f.prism(role, quad(u - hw + 0.1, top + 0.01, u + hw - 0.1, top + 0.2), -0.05, 0.14)
        f.prism(role, quad(u - hw, top + 0.2, u + hw, top + 0.4), -0.05, 0.3)
    if hood == 'pediment':
        f.prism(role, [(u - hw, top + 0.41), (u + hw, top + 0.41), (u, top + 0.41 + hw * 0.42)], -0.05, 0.26)


def doorcase(f, u, z, w=1.1, h=2.1, leaf='doorG', fan='rect', kind='pediment', dep=0.42, role='trim', bridge=0.0):
    """A front door cut into its wall: the panelled leaf set back, the fanlight over it with its bars, the doorcase of pilasters,
    frieze, cornice and pediment standing out, and the bridge with its step over the area."""
    fh = 0.5 if fan == 'rect' else w / 2 + 0.08
    H = h + fh
    shape = 'rect' if fan == 'rect' else 'round'
    out = outline(w, H, shape)
    f.holes.append(put(out, u, z))
    f.prism('glass', put(offset_outline(out, 0.07), u, z), -dep - 0.24, -dep - 0.12)
    f.prism(leaf, quad(u - w / 2 - 0.07, z - 0.02, u + w / 2 + 0.07, z + h), -dep - 0.1, -dep)
    for c in (-1, 1):
        for za, zb in ((0.18, 0.82), (1.02, 1.9)):
            f.prism(leaf, quad(u + c * w / 4 - w * 0.16, z + za * h / 2.1, u + c * w / 4 + w * 0.16, z + zb * h / 2.1), -dep - 0.02, -dep + 0.045)
    f.prism('sash', quad(u - w / 2 - 0.04, z + h, u + w / 2 + 0.04, z + h + 0.1), -dep - 0.14, -dep + 0.04)
    if fan == 'rect':
        for k in (1, 2, 3):
            uu = u - w / 2 + w * k / 4
            f.prism('sash', quad(uu - 0.035, z + h + 0.1, uu + 0.035, z + H), -dep - 0.15, -dep - 0.06)
    else:
        for k in range(1, 5):
            a = math.pi * k / 5
            strip(f, 'sash', (u, z + h + 0.1), (u + w / 2 * math.cos(a), z + h + 0.1 + w / 2 * math.sin(a)), 0.06, -dep - 0.15, -dep - 0.06)
    for s in (-1, 1):
        ua, ub = sorted((u + s * (w / 2 + 0.06), u + s * (w / 2 + 0.42)))
        f.prism(role, quad(ua, z, ub, z + H), -0.05, 0.2)
        f.prism(role, quad(ua - 0.05, z + H - 0.24, ub + 0.05, z + H), -0.05, 0.27)
    f.prism(role, quad(u - w / 2 - 0.52, z + H, u + w / 2 + 0.52, z + H + 0.4), -0.05, 0.25)
    f.prism(role, quad(u - w / 2 - 0.64, z + H + 0.4, u + w / 2 + 0.64, z + H + 0.6), -0.05, 0.4)
    if kind == 'pediment':
        f.prism(role, [(u - w / 2 - 0.64, z + H + 0.61), (u + w / 2 + 0.64, z + H + 0.61), (u, z + H + 1.18)], -0.05, 0.34)
    if bridge:
        f.prism('stone2', quad(u - w / 2 - 0.32, 0.26, u + w / 2 + 0.32, z - 0.01), -0.05, bridge + 0.1)
        f.prism('stone2', quad(u - w / 2 - 0.32, 0.0, u + w / 2 + 0.32, 0.27), bridge - 0.1, bridge + 0.42)
    else:
        f.prism('stone2', quad(u - w / 2 - 0.4, 0.0, u + w / 2 + 0.4, z - 0.01), -0.05, 0.5)


def niche(f, u, z, w, h, figure=True, role='shade', frame='carved', dep=0.55, canopy=True, fh=None):
    """A statue's niche cut into the wall, its back set in, its moulded frame, corbel and canopy of a little gable between two
    shafts, and the figure standing in it."""
    out = outline(w, h, 'tudor')
    f.holes.append(put(out, u, z))
    f.prism(role, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    f.prism(frame, put(band(w + 0.36, h + 0.2, w + 0.02, h + 0.01, 'tudor'), u, z), -0.06, 0.14)
    f.prism(frame, quad(u - w / 2 - 0.22, z - 0.38, u + w / 2 + 0.22, z - 0.02), -0.1, 0.3)
    if canopy:
        top = z + h + 0.2
        f.prism(frame, [(u - w / 2 - 0.22, top), (u + w / 2 + 0.22, top), (u, top + 0.8)], -0.1, 0.3)
        for s in (-1, 1):
            uu = u + s * (w / 2 + 0.12)
            f.prism(frame, quad(uu - 0.1, z + h * 0.35, uu + 0.1, top + 0.55), -0.06, 0.24)
    if figure:
        x, y = f.xy(u, -dep * 0.45)
        statue(x, y, z, fh or h * 0.86, f.facing())


def blind(f, u, z, w, h, shape='rect', dep=0.18, fw=0.14, role='stone2', frame='trim'):
    """A blind window: its recess cut in, its back the wall's stone, its architrave and sill."""
    out = outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(role, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    f.prism(frame, put(band(w + 2 * fw, h + fw, w + 0.02, h + 0.01, shape), u, z), -0.05, 0.1)
    f.prism(frame, quad(u - w / 2 - fw - 0.08, z - 0.17, u + w / 2 + fw + 0.08, z - 0.01), -0.06, 0.2)


def portal(f, u, z, w, h, orders=3, step=0.3, dstep=0.3, frame='carved', back='oak'):
    """A doorway cut deep into its wall, its orders of four-centred arches stepping in, the oak door far back, a label over it."""
    sizes = [(w + 2 * step * k, h + 1.1 * step * k) for k in range(orders + 1)]
    wo, ho = sizes[-1]
    f.holes.append(put(outline(wo, ho, 'tudor'), u, z))
    rear = -dstep * orders - 0.45
    for k in range(orders, 0, -1):
        (a, b), (c, d) = sizes[k], sizes[k - 1]
        f.prism(frame, put(band(a + 0.08, b + 0.04, c, d, 'tudor'), u, z), rear, -dstep * (orders - k) + 0.12)
    f.prism(back, put(offset_outline(outline(w, h, 'tudor'), 0.07), u, z), rear - 0.05, -dstep * orders - 0.15)
    for zz in (0.9, 2.4):
        f.prism('iron', quad(u - w / 2, z + zz, u + w / 2, z + zz + 0.08), -dstep * orders - 0.17, -dstep * orders - 0.1)
    f.prism(frame, quad(u - 0.04, z, u + 0.04, z + h - 0.6), -dstep * orders - 0.17, -dstep * orders - 0.08)
    f.prism(frame, put(label(wo + 0.7, ho + 0.42, wo + 0.12, ho + 0.1, 'tudor', ho - tudor_rise(wo, ho) - 0.6), u, z), -0.06, 0.28)
    f.prism('stone2', quad(u - wo / 2 - 0.4, z - 0.3, u + wo / 2 + 0.4, z - 0.01), -0.3, 0.7)


def rusticate(f, u0, u1, z0, z1, gaps, step=0.55, proud=0.09, role='stone'):
    """Banded rustication: a course every `step` metres standing proud of the wall with a groove under it, broken round the
    openings (gaps: (u0, u1, z0, z1) boxes)."""
    n = max(1, round((z1 - z0) / step))
    st = (z1 - z0) / n
    for c in range(n):
        za, zb = z0 + c * st + 0.05, z0 + (c + 1) * st - 0.05
        cuts = sorted((a, b) for a, b, ga, gb in gaps if ga < zb and gb > za)
        ua = u0
        for a, b in cuts:
            if a > ua + 0.05:
                f.prism(role, quad(ua, za, a, zb), -0.05, proud)
            ua = max(ua, b)
        if u1 > ua + 0.05:
            f.prism(role, quad(ua, za, u1, zb), -0.05, proud)


def pierced(f, u0, u1, z, h=1.25, t=0.4, step=1.1, role='abbey', cope='trim', out=0.0):
    """An openwork parapet along a face from u0 to u1 on the wall's top at z: a slab pierced by a row of little pointed arches,
    its coping over it."""
    n = max(1, int((u1 - u0) / step))
    s = (u1 - u0) / n
    holes = [put(outline(s * 0.55, h * 0.62, 'pointed'), u0 + s * (k + 0.5), z + 0.18) for k in range(n)]
    plate(K.bm(role), lambda uu, zz, dd: f.F(uu, zz, dd + out), quad(u0, z, u1, z + h), holes, -t, 0.0)
    f.run(cope, [(out - t - 0.06, z + h), (out + 0.1, z + h), (out + 0.1, z + h + 0.2), (out - t - 0.06, z + h + 0.2)], u0 - 0.04, u1 + 0.04)


def buttress(f, u, w, depth, h, steps=3, role='abbey', back=0.35, z0=0.0):
    """A buttress against a face, stepping in as it rises, each stage's top weathered back, the last flat for its pinnacle."""
    for i in range(steps):
        d = depth * (1.0 - 0.28 * i)
        za, zb = z0 + (h - z0) * i / steps, z0 + (h - z0) * (i + 1) / steps
        if i + 1 < steps:
            dn = depth * (1.0 - 0.28 * (i + 1))
            f.run(role, [(-back, za), (d, za), (d, zb - 0.7), (dn, zb), (-back, zb)], u - w / 2, u + w / 2)
        else:
            f.run(role, [(-back, za), (d, za), (d, zb), (-back, zb)], u - w / 2, u + w / 2)
    return depth * (1.0 - 0.28 * (steps - 1))


def pinnacle(x, y, z0, h, w, role='abbey'):
    """A crocketed pinnacle: its shaft with a gablet on each face, the spirelet with its crockets and finial."""
    K.pinnacle(x, y, z0, h, w, shaft=role, top='carved', crockets='carved')


def oct_pts(cx, cy, r):
    """An octagon's corners, r from its middle; its face k between corners k and k + 1 faces k * 45 degrees (4 west, 6 south)."""
    return [(cx + r * math.cos((k - 0.5) * math.pi / 4), cy + r * math.sin((k - 0.5) * math.pi / 4)) for k in range(8)]


def oct_face(vs, k):
    return Face(*vs[k], *vs[(k + 1) % 8])


def turret(cx, cy, r, z0, z1, role='abbey', bands=(), crown=2.4, central=3.4, panels=(), corner=1.6):
    """An octagonal turret: its shaft with string courses and traceried panels on the faces that show, its cornice, the openwork
    crown of pointed arches on top with little pinnacles at its corners and a taller one rising from its middle."""
    vs = oct_pts(cx, cy, r)
    K.solid(role, vs, z0, z1)
    for zb in bands:
        K.band('trim', vs, zb - 0.16, zb + 0.16, 0.14)
    for k, za, zb in panels:
        f = oct_face(vs, k)
        pw = f.L * 0.66
        f.prism('trim', put(band(pw, zb - za, pw - 0.22, zb - za - 0.12, 'pointed'), f.L / 2, za), -0.02, 0.1)
        f.prism('trim', quad(f.L / 2 - 0.05, za, f.L / 2 + 0.05, zb - 0.12 - 0.62 * (pw - 0.22)), -0.02, 0.08)
    K.band('trim', vs, z1 - 0.45, z1, 0.24)
    for k in range(8):
        f = oct_face(vs, k)
        f.holes.append(put(outline(f.L * 0.62, crown * 0.72, 'pointed'), f.L / 2, z1 + 0.25))
        f.build(role, quad(0.0, z1, f.L, z1 + crown), 0.2)
        f.run('trim', [(-0.26, z1 + crown), (0.1, z1 + crown), (0.1, z1 + crown + 0.18), (-0.26, z1 + crown + 0.18)], -0.02, f.L + 0.02)
    for x, y in vs:
        pinnacle(x, y, z1 + crown + 0.18, corner, max(0.24, 0.22 * r), role)
    pinnacle(cx, cy, z1, crown + central, max(0.4, 0.5 * r), role)
    return vs


def ladder(vs, k, z0, z1, flips=()):
    """Jacob's ladder carved up a turret's face, its angels climbing it (and some coming down head first)."""
    f = oct_face(vs, k)
    uc = f.L / 2
    for s in (-1, 1):
        f.prism('carved', quad(uc + s * 0.3 - 0.08, z0, uc + s * 0.3 + 0.08, z1), -0.05, 0.18)
    n = int((z1 - z0) / 0.62)
    for i in range(1, n):
        zr = z0 + i * (z1 - z0) / n
        f.prism('carved', quad(uc - 0.3, zr - 0.05, uc + 0.3, zr + 0.05), -0.05, 0.12)
    m = int((z1 - z0 - 1.4) / 2.55)
    for i in range(m):
        x, y = f.xy(uc + (0.1 if i % 2 else -0.1), 0.3)
        statue(x, y, z0 + 0.5 + i * 2.55, 1.15, f.facing(), flip=i in flips)


def lathe_bm(bm, prof, x, y, segs=16):
    """A solid of revolution about (x, y) from (r, z) metres."""
    rows = [[bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), zz)) for k in range(segs)]
            for r, zz in prof]
    for a, b in zip(rows, rows[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])


def pillar(x, y, z0, z1, r, order='ionic', role='trim', facing=(0.0, -1.0), segs=16):
    """A column from z0 to z1 in the round: its square plinth and moulded base, its shaft narrowing as it rises, the capital
    (tuscan; ionic with its volutes; corinthian with its bell of leaves and corner volutes) and the abacus."""
    nx, ny = facing
    tx, ty = -ny, nx
    capH = 1.3 * r if order == 'corinthian' else 0.5 * r
    abH = 0.22 * r
    K.box(role, x - 1.3 * r, y - 1.3 * r, x + 1.3 * r, y + 1.3 * r, z0, z0 + 0.3 * r)
    zs0, zs1 = z0 + 0.95 * r, z1 - abH - capH
    prof = [(1.2 * r, z0 + 0.3 * r), (1.2 * r, z0 + 0.46 * r), (1.06 * r, z0 + 0.6 * r), (1.0 * r, z0 + 0.68 * r), (1.12 * r, z0 + 0.8 * r), (r, zs0)]
    for k in range(1, 6):
        t = k / 5
        prof.append((r * (1.0 - 0.14 * t ** 1.5), zs0 + (zs1 - zs0) * t))
    rt = r * 0.86
    prof += [(rt * 1.12, zs1 + 0.02 * r), (rt * 1.12, zs1 + 0.12 * r), (rt, zs1 + 0.16 * r)]
    if order == 'corinthian':
        prof += [(rt * 1.05, zs1 + 0.5 * capH), (rt * 1.28, zs1 + 0.88 * capH), (rt * 1.36, zs1 + capH)]
    else:
        prof += [(rt * 1.28, zs1 + 0.6 * capH), (rt * 1.34, zs1 + capH)]
    lathe_bm(sm(role), prof, x, y, segs)
    a = 1.3 * r if order == 'tuscan' else 1.45 * r
    K.box(role, x - a, y - a, x + a, y + a, z1 - abH, z1)
    if order == 'ionic':
        for s in (-1, 1):
            K.blob(role, x + s * tx * 1.1 * r + nx * 0.4 * r, y + s * ty * 1.1 * r + ny * 0.4 * r, z1 - abH - 0.26 * r, 0.36 * r)
    elif order == 'corinthian':
        for k in range(8):
            ang = 2 * math.pi * (k + 0.5) / 8
            K.blob(role, x + 0.95 * r * math.cos(ang), y + 0.95 * r * math.sin(ang), zs1 + 0.35 * capH, 0.3 * r, 1.4)
        for sx in (-1, 1):
            for sy in (-1, 1):
                K.blob(role, x + sx * 1.12 * r, y + sy * 1.12 * r, z1 - abH - 0.2 * r, 0.26 * r)


def entab_ring(outline_pts, z, arch=0.55, frieze=0.6, cor=0.6, out=0.75, role='trim'):
    """An entablature round a building: the architrave in two fasciae, the frieze, the cornice stepping out. Returns its top."""
    K.band(role, outline_pts, z, z + arch * 0.5, 0.1)
    K.band(role, outline_pts, z + arch * 0.5, z + arch, 0.16)
    K.band('stone2', outline_pts, z + arch, z + arch + frieze, 0.08)
    top = z + arch + frieze + cor
    K.cornice(role, outline_pts, top, out=out, h=cor)
    return top


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def walls(x0, y0, x1, y1, z1, role, dec=None, t=0.6, top=None):
    """A building's four walls (side 0 south, 1 east, 2 north, 3 west), each with its openings cut in by dec(face, side), each
    from the ground to z1 or to the outline top(side, u0, u1) gives. The south and north faces run past the corners."""
    e, e2 = 0.03, 0.06
    faces = [(Face(x0, y0, x1, y0), -e, (x1 - x0) + e), (Face(x1, y0, x1, y1), e2, (y1 - y0) - e2),
             (Face(x1, y1, x0, y1), -e, (x1 - x0) + e), (Face(x0, y1, x0, y0), e2, (y1 - y0) - e2)]
    for side, (f, ua, ub) in enumerate(faces):
        if dec:
            dec(f, side)
        f.build(role, top(side, ua, ub) if top else quad(ua, 0.0, ub, z1), t)
    return [f for f, _, _ in faces]


def hip_courses(role, x0, y0, x1, y1, z, rise, over=0.4, courses=6, lip=0.1, ridge='ridge'):
    """A hipped roof in courses of slates: each course a frustum stepping in, its lower edge standing proud; its ridge on top."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    hx, hy = (xb - xa) / 2, (yb - ya) / 2
    m = min(hx, hy)
    bm = K.bm(role)
    for c in range(courses):
        t0, t1 = c / courses, (c + 1) / courses
        a0, a1 = m * t0, m * t1 - 0.02
        lo = [(cx - hx + a0, cy - hy + a0), (cx + hx - a0, cy - hy + a0), (cx + hx - a0, cy + hy - a0), (cx - hx + a0, cy + hy - a0)]
        hi = [(cx - hx + a1, cy - hy + a1), (cx + hx - a1, cy - hy + a1), (cx + hx - a1, cy + hy - a1), (cx - hx + a1, cy + hy - a1)]
        za, zb = z + rise * t0, z + rise * t1
        ring_lo = [bm.verts.new(PL.p(px, py, za - lip * 0.4)) for px, py in lo]
        ring_lip = [bm.verts.new(PL.p(px, py, za + lip)) for px, py in lo]
        ring_hi = [bm.verts.new(PL.p(px, py, zb)) for px, py in hi]
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((ring_lo[k], ring_lo[j], ring_lip[j], ring_lip[k]))
            bm.faces.new((ring_lip[k], ring_lip[j], ring_hi[j], ring_hi[k]))
        bm.faces.new(list(reversed(ring_lo)))
        bm.faces.new(ring_hi)
    if hx > hy + 0.3:
        K.box(ridge, cx - (hx - m) - 0.3, cy - 0.2, cx + (hx - m) + 0.3, cy + 0.2, z + rise - 0.06, z + rise + 0.2)
    elif hy > hx + 0.3:
        K.box(ridge, cx - 0.2, cy - (hy - m) - 0.3, cx + 0.2, cy + (hy - m) + 0.3, z + rise - 0.06, z + rise + 0.2)


def stack(x, y, a, length, z0, z1, pots=4, role='stone'):
    """A chimney stack, `length` along the bearing a, its capping and its row of pots."""
    K.turned_box(role, x, y, length, 0.95, z0, z1, a)
    K.turned_box('trim', x, y, length + 0.24, 1.18, z1 - 0.22, z1, a)
    c, s_ = math.cos(a), math.sin(a)
    for k in range(pots):
        t = (k + 0.5) / pots - 0.5
        px, py = x + c * t * (length - 0.3), y + s_ * t * (length - 0.3)
        lathe_bm(sm('pot'), [(0.15, z1 - 0.02), (0.15, z1 + 0.42), (0.12, z1 + 0.52), (0.17, z1 + 0.6), (0.17, z1 + 0.7)], px, py, 8)


def dormer(df, zb, w=1.5, h=1.3, back=3.4, wall='stone2', roof='slateC'):
    """A dormer on a roof's slope (its front df): the sash cut into its front, its cheeks and its little slated gable roof running back
    into the slope."""
    sash(df, w / 2, zb + 0.22, w - 0.62, h - 0.42, fw=0.1, sill=False, dep=0.22)
    df.build(wall, quad(0.0, zb - 0.6, w, zb + h), 0.18)
    df.prism(wall, quad(0.02, zb - 0.9, w - 0.02, zb + h), -back, -0.36)
    for ua, ub in ((0.0, 0.16), (w - 0.16, w)):
        df.prism(wall, quad(ua, zb - 0.9, ub, zb + h), -0.37, -0.17)
    df.prism(roof, [(-0.18, zb + h - 0.05), (w + 0.18, zb + h - 0.05), (w / 2, zb + h + 0.62)], -back, 0.22)


def railings(f, u0, u1, doors, d=1.95, z0=0.28, z1=1.3, gap=0.78):
    """Iron railings along an area's kerb in front of a face, broken at the doors' bridges."""
    spans, ua = [], u0
    for ud in sorted(doors):
        if ud - gap > ua + 0.3:
            spans.append((ua, ud - gap))
        ua = max(ua, ud + gap)
    if u1 > ua + 0.3:
        spans.append((ua, u1))
    for a, b in spans:
        n = max(1, int((b - a) / 0.3))
        for k in range(n + 1):
            uu = a + (b - a) * k / n
            f.prism('iron', quad(uu - 0.04, z0, uu + 0.04, z1), d - 0.04, d + 0.04)
        f.prism('iron', quad(a, z1 - 0.17, b, z1 - 0.08), d - 0.055, d + 0.055)
        f.prism('iron', quad(a, z0 + 0.1, b, z0 + 0.17), d - 0.055, d + 0.055)


def area(f, u0, u1, d=1.95):
    """The area before a house front: its sunken strip and the kerb the railings stand on."""
    f.prism('area', quad(u0, 0.0, u1, 0.03), -0.02, d - 0.12)
    f.prism('stone2', quad(u0, 0.0, u1, 0.28), d - 0.12, d + 0.14)


# ================================================================== BATH ABBEY (x east along the nave, its west front at XW)
XW, YA, BAY = 2.0, 10.0, 6.0
XC0, XC1, XE = 32.0, 40.0, 64.0
NW, AW, TW = 5.0, 11.0, 13.2                     # half widths: nave, aisles, transepts
AH, NH, TT = 11.0, 22.5, 44.0                    # aisle walls, nave walls, tower walls
TX0, TX1, TY = 32.4, 39.6, 5.6                   # the oblong tower over the crossing


def aisle_side(x0, x1):
    """The south aisle from x0 to x1: its windows, plinth, cornice, pierced parapet and the buttresses stepping up to their pinnacles."""
    y = YA - AW
    f = Face(x0, y, x1, y)
    L = x1 - x0
    n = round(L / BAY)
    for k in range(n):
        perp(f, (k + 0.5) * L / n, 2.8, 3.4, 6.4, lights=4, transoms=1)
    f.run('abbey', [(-0.3, 0.0), (0.4, 0.0), (0.4, 0.55), (0.22, 0.8), (-0.3, 0.8)], -0.03, L + 0.03)
    f.run('trim', [(-0.3, 2.1), (0.18, 2.1), (0.18, 2.3), (0.08, 2.4), (-0.3, 2.4)], -0.03, L + 0.03)
    f.run('trim', [(-0.3, AH - 0.5), (0.14, AH - 0.5), (0.32, AH - 0.22), (0.32, AH), (-0.3, AH)], -0.03, L + 0.03)
    f.build('abbey', quad(-0.03, 0.0, L + 0.03, AH), 0.7)
    pierced(f, 0.0, L, AH, h=1.2, t=0.45, step=1.0)
    for k in range(1, n):
        u = k * L / n
        top = buttress(f, u, 0.95, 1.6, AH + 0.9, steps=3)
        x, y0 = f.xy(u, top * 0.45)
        pinnacle(x, y0, AH + 0.9, 3.8, 0.72)
        bx, by = f.xy(u, 0.2)
        K.flying_buttress(bx, by, AH + 0.5, bx, YA - NW - 0.45, NH - 3.6, w=0.55, thick=0.85, drop=2.6, role='abbey')


def clerestory(x0, x1, y, south=True):
    """A nave or choir wall above the aisle roof: its windows (on the south side), shallow piers rising to pinnacles, cornice and
    pierced parapet; the low lead roof of the aisle leaning against it."""
    f = Face(x0, y, x1, y) if south else Face(x1, y, x0, y)
    L = x1 - x0
    n = round(L / BAY)
    if south:
        for k in range(n):
            perp(f, (k + 0.5) * L / n, 13.8, 4.0, 7.2, lights=5, transoms=1)
    f.run('trim', [(-0.3, NH - 0.5), (0.14, NH - 0.5), (0.32, NH - 0.22), (0.32, NH), (-0.3, NH)], -0.03, L + 0.03)
    f.build('abbey', quad(-0.03, AH - 0.6, L + 0.03, NH), 0.7)
    pierced(f, 0.0, L, NH, h=1.3, t=0.45, step=1.0)
    for k in range(0 if south else 1, n + 1 if south else n):
        u = k * L / n
        f.run('abbey', [(-0.3, AH), (0.5, AH), (0.5, NH - 0.6), (0.3, NH), (-0.3, NH)], u - 0.45, u + 0.45)
        x, yy = f.xy(u, 0.2)
        pinnacle(x, yy, NH, 4.8, 0.78)
    yo = YA - AW + 0.4 if south else YA + AW - 0.4
    yi = y - 0.1 if south else y + 0.1
    prof = [(yo, AH - 0.7), (yo, AH - 0.1), (yi, AH + 2.2), (yi, AH - 0.7)]
    K.prism_x('lead', x0 + 0.3, x1 - 0.3, prof)


aisle_side(XW, XC0)
aisle_side(XC1, XE)
clerestory(XW, XC0, YA - NW)
clerestory(XC1, XE, YA - NW)
clerestory(XW, XC0, YA + NW, south=False)
clerestory(XC1, XE, YA + NW, south=False)
for xa, xb in ((XW, XC0), (XC1, XE)):                                       # the north aisle's plain wall and the hidden ends
    f = Face(xb, YA + AW, xa, YA + AW)
    f.build('abbey', quad(-0.03, 0.0, xb - xa + 0.03, AH + 1.2), 0.7)
for xa, xb in ((XW + 0.5, XC0 + 0.6), (XC1 - 0.6, XE - 0.5)):     # the nave and choir roofs, low, of lead
    K.prism_x('lead', xa, xb, [(YA - NW + 0.4, NH - 0.4), (YA - NW + 0.4, NH + 0.3), (YA, NH + 2.6), (YA + NW - 0.4, NH + 0.3), (YA + NW - 0.4, NH - 0.4)])
K.box('abbey', XW + 0.8, YA - NW + 0.8, XE - 0.8, YA + NW - 0.8, 0.0, NH - 0.5)                  # the cores behind the walls
K.box('abbey', XW + 0.8, YA - AW + 0.8, XE - 0.8, YA - NW, 0.0, AH - 0.8)
K.box('abbey', XW + 0.8, YA + NW, XE - 0.8, YA + AW - 0.8, 0.0, AH - 0.8)

# ---- the transepts
f = Face(XC0, YA - TW, XC1, YA - TW)                                       # the south transept's front
perp(f, 4.0, 3.4, 5.0, 13.6, lights=6, transoms=2)
f.run('abbey', [(-0.3, 0.0), (0.4, 0.0), (0.4, 0.55), (0.22, 0.8), (-0.3, 0.8)], -0.03, 8.03)
f.run('trim', [(-0.3, NH - 0.5), (0.14, NH - 0.5), (0.32, NH - 0.22), (0.32, NH), (-0.3, NH)], -0.03, 8.03)
f.build('abbey', quad(-0.03, 0.0, 8.03, NH), 0.7)
pierced(f, 0.0, 8.0, NH, h=1.4, t=0.45, step=1.0)
f = Face(XC0, YA - NW, XC0, YA - TW)                                       # its west face, above the aisle roof
perp(f, 2.7, 14.6, 2.8, 6.2, lights=3, transoms=0)
f.build('abbey', [(0.06, AH - 0.6), (AW - NW - 0.6, AH - 0.6), (AW - NW - 0.6, 0.0), (TW - NW - 0.06, 0.0), (TW - NW - 0.06, NH), (0.06, NH)], 0.7)
pierced(f, 0.06, TW - NW - 0.9, NH, h=1.4, t=0.45, step=1.0)
f = Face(XC0, YA + TW, XC0, YA + NW)                                       # the north transept's west face
perp(f, TW - NW - 2.7, 14.6, 2.8, 6.2, lights=3, transoms=0)
f.build('abbey', quad(0.06, 0.0, TW - NW - 0.06, NH), 0.7)
pierced(f, 0.9, TW - NW - 0.06, NH, h=1.4, t=0.45, step=1.0)
for fa in (Face(XC1, YA - TW, XC1, YA - NW), Face(XC1, YA + NW, XC1, YA + TW), Face(XC1, YA + TW, XC0, YA + TW)):   # the hidden sides
    fa.build('abbey', quad(0.06, 0.0, fa.L - 0.06, NH), 0.7)
K.prism_y('leadY', YA - TW + 0.4, YA + TW - 0.4, [(XC0 + 0.4, NH - 0.4), (XC0 + 0.4, NH + 0.3), ((XC0 + XC1) / 2, NH + 2.6), (XC1 - 0.4, NH + 0.3), (XC1 - 0.4, NH - 0.4)])
K.box('abbey', XC0 + 0.8, YA - TW + 0.8, XC1 - 0.8, YA + TW - 0.8, 0.0, NH - 0.5)
for cx, cy in ((XC0, YA - TW), (XC1, YA - TW), (XC0, YA + TW), (XC1, YA + TW)):
    turret(cx, cy, 0.95, 0.0, NH + 1.6, bands=(AH, 17.0), crown=1.9, central=2.6, panels=((5, AH + 0.6, 16.4), (6, AH + 0.6, 16.4)), corner=1.3)

# ---- the tower
tw = Face(TX0, YA + TY, TX0, YA - TY)                                      # its west face, 11.2 m
ts = Face(TX0, YA - TY, TX1, YA - TY)                                      # its south face, 7.2 m
for u in (3.2, 8.0):
    perp(tw, u, NH + 1.9, 2.3, 4.4, lights=2, transoms=0, dep=0.7)
    perp(tw, u, 30.8, 2.6, 10.4, lights=2, transoms=1, dep=0.7, glass='louvre')
    louvres(tw, u, 30.8, 2.6, 10.4, dep=0.7)
perp(ts, 3.6, NH + 1.9, 2.3, 4.4, lights=2, transoms=0, dep=0.7)
perp(ts, 3.6, 30.8, 2.8, 10.4, lights=2, transoms=1, dep=0.7, glass='louvre')
louvres(ts, 3.6, 30.8, 2.8, 10.4, dep=0.7)
for f in (tw, ts):
    f.run('trim', [(-0.3, 29.6), (0.2, 29.6), (0.3, 29.9), (0.3, 30.2), (-0.3, 30.2)], -0.03, f.L + 0.03)
    f.run('trim', [(-0.3, TT - 0.6), (0.16, TT - 0.6), (0.36, TT - 0.25), (0.36, TT), (-0.3, TT)], -0.03, f.L + 0.03)
    f.build('abbey', quad(-0.03, NH - 1.0, f.L + 0.03, TT), 0.8)
    pierced(f, 0.0, f.L, TT, h=1.6, t=0.5, step=1.1)
for fa in (Face(TX1, YA - TY, TX1, YA + TY), Face(TX1, YA + TY, TX0, YA + TY)):
    fa.build('abbey', quad(0.06, NH - 1.0, fa.L - 0.06, TT), 0.8)
    pierced(fa, 0.0, fa.L, TT, h=1.6, t=0.5, step=1.1)
K.box('lead', TX0 + 0.6, YA - TY + 0.6, TX1 - 0.6, YA + TY - 0.6, TT - 0.5, TT - 0.2)
for cx, cy in ((TX0, YA - TY), (TX1, YA - TY), (TX0, YA + TY), (TX1, YA + TY)):
    turret(cx, cy, 1.0, NH - 0.5, TT + 2.2, bands=(29.9,), crown=2.0, central=3.0, panels=((4, 31.0, 40.5), (6, 31.0, 40.5)), corner=1.4)
x, y = tw.xy(TY, 0.1)
pinnacle(x, y, TT + 1.6, 3.6, 0.6)
x, y = ts.xy(3.6, 0.1)
pinnacle(x, y, TT + 1.6, 3.6, 0.6)

# ---- the west front
wf = Face(XW, YA + AW, XW, YA - AW)                                        # u = 21 - y, its middle at u = 11
WM = AW
portal(wf, WM, 0.0, 2.6, 4.6, orders=3)
niche(wf, WM - 3.1, 1.4, 0.95, 2.75, fh=2.3)                               # St Peter
niche(wf, WM + 3.1, 1.4, 0.95, 2.75, fh=2.3)                               # St Paul
niche(wf, WM, 6.45, 1.05, 2.3, fh=1.95, canopy=False)                                     # the king over the door
perp(wf, WM, 9.6, 6.4, 11.2, lights=7, transoms=2, dep=0.7, fw=0.34)
niche(wf, WM, NH + 0.55, 1.0, 1.9, fh=1.6, canopy=False)                   # Christ in the gable
for u in (2.75, 2 * WM - 2.75):
    perp(wf, u, 3.0, 2.4, 6.0, lights=3, transoms=1)
wf.run('abbey', [(-0.3, 0.0), (0.4, 0.0), (0.4, 0.55), (0.22, 0.8), (-0.3, 0.8)], -0.03, 2 * WM + 0.03)
wf.build('abbey', [(-0.03, 0.0), (2 * WM + 0.03, 0.0), (2 * WM + 0.03, AH + 0.2), (WM + 5.6, AH + 2.6), (WM + 5.6, NH), (WM, NH + 3.4),
                   (WM - 5.6, NH), (WM - 5.6, AH + 2.6), (-0.03, AH + 0.2)], 0.8)
for s in (-1, 1):                                                          # the copings up the gable and the aisles' ends
    strip(wf, 'trim', (WM, NH + 3.55), (WM + s * 5.7, NH + 0.1), 0.34, -0.9, 0.16)
    a = 2 * WM + 0.03 if s > 0 else -0.03
    strip(wf, 'trim', (a, AH + 0.32), (WM + s * 5.6, AH + 2.72), 0.3, -0.9, 0.16)
WT = []
for s in (-1, 1):                                                          # the great turrets flanking the window
    vs = turret(XW + 0.25, YA + s * 5.4, 1.5, 0.0, 29.0, bands=(5.0, 11.5, 17.5, 23.5), crown=2.6, central=3.6,
                panels=((3, 23.9, 28.4), (5, 23.9, 28.4), (6, 23.9, 28.4)), corner=1.7)
    ladder(vs, 4, 5.6, 28.4, flips=(1, 4))
    WT.append(vs)
for cy in (YA - AW, YA + AW):                                              # the aisles' corner turrets
    turret(XW + 0.1, cy, 0.85, 0.0, AH + 2.0, bands=(2.4, 7.0), crown=1.6, central=2.2,
           panels=((4, 2.8, 6.6), (5, 2.8, 6.6), (6, 2.8, 6.6)) if cy < YA else ((3, 2.8, 6.6), (4, 2.8, 6.6)), corner=1.1)
x, y = wf.xy(WM, -0.3)
pinnacle(x, y, NH + 3.4, 2.6, 0.7)

# ---- the east end (out of sight) and its turrets for the skyline
ef = Face(XE, YA - AW, XE, YA + AW)
ef.build('abbey', [(-0.03, 0.0), (2 * AW + 0.03, 0.0), (2 * AW + 0.03, AH + 0.2), (AW + 5.6, AH + 2.6), (AW + 5.6, NH), (AW, NH + 3.0),
                   (AW - 5.6, NH), (AW - 5.6, AH + 2.6), (-0.03, AH + 0.2)], 0.8)
for s in (-1, 1):
    turret(XE - 0.25, YA + s * 5.4, 1.2, 0.0, NH + 2.0, bands=(AH, 17.0), crown=2.0, central=2.8, corner=1.4)
    turret(XE - 0.1, YA + s * AW, 0.85, 0.0, AH + 2.0, crown=1.6, central=2.2, corner=1.1)


print('BUILT abbey', round(time.time() - T0, 1))
# ================================================================== THE ROMAN BATHS
GX0, GX1, GY0, GY1 = -6.0, 22.0, -55.5, -39.5    # the Great Bath's column line
OX0, OX1, OY0, OYN = -11.5, 27.5, -61.0, -35.0   # the block's outer walls; OYN the north range's front
TZ = 5.0                                         # the terrace
GRECT = rect(GX0, GY0, GX1, GY1)
GCX, GCY = (GX0 + GX1) / 2, (GY0 + GY1) / 2

K.box('pave', OX0 + 0.3, OY0 + 0.3, OX1 - 0.3, OYN + 0.3, 0.0, 0.04)                      # the Roman paving round the bath
PR = rect(GX0 + 1.4, GY0 + 1.4, GX1 - 1.4, GY1 - 1.4)
K.band('stone3', PR, 0.0, 0.55, 0.6)                                                       # the pool's kerb
K.box('water', GX0 + 1.2, GY0 + 1.2, GX1 - 1.2, GY1 - 1.2, -0.05, 0.32)                    # its green water
COLS = sorted({(round(GX0 + 3.5 * k, 2), y) for k in range(9) for y in (GY0, GY1)} | {(x, round(GY0 + 4.0 * k, 2)) for k in range(5) for x in (GX0, GX1)})
for x, y in COLS:
    K.box('stone3', x - 0.62, y - 0.62, x + 0.62, y + 0.62, 0.0, 1.1)                       # the Roman piers
    pillar(x, y, 1.1, TZ - 0.9, 0.34, 'tuscan', 'stone2', facing=(GCX - x, GCY - y))
K.band('stone2', offset_outline(GRECT, -0.4), TZ - 0.9, TZ - 0.5, 0.8)                      # the beam on the columns
plate(K.bm('flags'), lambda a, b, c: (a, b, c), rect(OX0, OY0, OX1, OYN + 0.3), [GRECT], TZ - 0.5, TZ)   # the terrace
K.band('trim', offset_outline(GRECT, -0.55), TZ - 0.45, TZ + 0.12, 0.6)                     # its cornice over the bath
K.parapet(GRECT, TZ + 0.12, closed=True, h=1.1, spacing=0.45, role='trim')                 # the balustrade
for x, y in COLS:
    K.box('trim', x - 0.42, y - 0.42, x + 0.42, y + 0.42, TZ + 0.12, TZ + 1.5)
    if (y in (GY0, GY1) and round((x - GX0) / 3.5) % 2 == 1) or (x in (GX0, GX1) and round((y - GY0) / 4.0) in (1, 3)):
        statue(x, y, TZ + 1.5, 2.1, math.atan2(GCY - y, GCX - x))

gs = Face(OX0, OY0, OX1, OY0)                                              # the outer south wall: round-headed windows, rusticated
gaps = []
for k in range(10):
    u = (GX0 - 1.75 - OX0) + 3.5 * k
    sash(gs, u, 1.0, 1.45, 2.6, 'round', key=True, fw=0.16)
    gaps.append((u - 1.0, u + 1.0, 0.7, 4.0))
rusticate(gs, -0.03, gs.L + 0.03, 0.0, TZ - 0.85, gaps, step=0.5, proud=0.08, role='stone')
gs.build('stone', quad(-0.03, 0.0, gs.L + 0.03, TZ - 0.5), 0.6)
ge = Face(OX1, OY0, OX1, OYN)                                              # the east wall, out of sight
ge.build('stone', quad(0.06, 0.0, ge.L - 0.06, TZ - 0.5), 0.6)
GB = rect(OX0, OY0, OX1, OYN)
K.band('trim', GB, TZ - 0.85, TZ - 0.6, 0.15)                              # the cornice under the terrace's outer balustrade
K.band('trim', GB, TZ - 0.6, TZ - 0.35, 0.3)
K.band('trim', GB, TZ - 0.35, TZ + 0.05, 0.55)
K.parapet([(OX0, OY0 - 0.15), (OX1 + 0.15, OY0 - 0.15), (OX1 + 0.15, OYN)], TZ + 0.05, h=1.1, spacing=0.45, role='trim')


def nr_dec(f, side):
    if side == 0:                                                          # facing the bath: niches under the terrace, windows over it
        for k in range(8):
            u = (GX0 - OX0) + 3.5 * (k + 0.5)
            niche(f, u, 0.9, 1.5, 2.9, figure=False, role='shade', frame='stone2', dep=0.6, canopy=False)
        for k in range(11):
            u = 1.75 + 3.5 * k
            sash(f, u, 5.9, 1.3, 2.4, 'round', key=True, fw=0.15)


NRY = -23.0                                      # the north range's back
walls(OX0, OYN, OX1, NRY, 9.5, 'stone', nr_dec)
K.cornice('trim', rect(OX0, OYN, OX1, NRY), 9.5, out=0.6, h=0.6)
K.parapet([(OX0, OYN - 0.35), (OX1, OYN - 0.35)], 9.5, h=0.9, spacing=0.42, role='trim')
hip_courses('slateX', OX0, OYN, OX1, NRY, 9.52, 2.8, over=-0.2, courses=5)
K.dome(-2.0, (OYN + NRY) / 2, 11.4, 3.0, 2.6, ROLES['glassRoof'], ribs=12, rib_mat=ROLES['iron'], drum=1.6, drum_mat=ROLES['stone2'],
       cornice_mat=ROLES['trim'], name='concertDome')
K.blob('trim', -2.0, (OYN + NRY) / 2, 11.4 + 1.6 + 2.6 + 0.3, 0.4)


def wr_dec(f, side):
    if side == 0:                                                          # the west range's south front
        gaps = []
        for k in range(3):
            u = 2.2 + 4.0 * k + 0.05
            sash(f, u, 1.0, 1.4, 2.6, 'round', key=True)
            gaps.append((u - 0.95, u + 0.95, 0.7, 4.0))
            sash(f, u, 5.5, 1.3, 2.6, hood='cornice' if k != 1 else 'pediment')
            sash(f, u, 8.7, 1.2, 1.2, fw=0.12)
        rusticate(f, -0.03, f.L + 0.03, 0.0, 4.4, gaps, step=0.5, proud=0.08)
    elif side == 3:                                                        # its west front over the King's Bath and the lane
        gaps = []
        for k in range(8):
            u = 4.6 + 3.6 * k
            sash(f, u, 1.0, 1.35, 2.6, 'round', key=True)
            gaps.append((u - 0.95, u + 0.95, 0.7, 4.0))
            sash(f, u, 5.5, 1.25, 2.6, hood='cornice')
            sash(f, u, 8.7, 1.15, 1.2, fw=0.12)
        rusticate(f, 3.4, f.L + 0.03, 0.0, 4.4, gaps, step=0.5, proud=0.08)


WRX0, WRX1, WRY0, WRY1 = -24.0, -11.5, OY0 - 0.4, -28.0
walls(WRX0, WRY0, WRX1, WRY1, 10.5, 'stone', wr_dec)
K.string_course('trim', rect(WRX0, WRY0, WRX1, WRY1), 4.55, out=0.2, h=0.3)
K.cornice('trim', rect(WRX0, WRY0, WRX1, WRY1), 10.5, out=0.6, h=0.6)
K.parapet([(WRX0 - 0.35, WRY1), (WRX0 - 0.35, WRY0 - 0.35), (WRX1, WRY0 - 0.35)], 10.5, h=0.9, spacing=0.42, role='trim')
hip_courses('slateX', WRX0, WRY0, WRX1, WRY1, 10.52, 3.0, over=-0.2, courses=5)

# ---- the King's Bath and the ranges round it
for x0, y0, x1, y1, seen, rail in ((-44.0, -31.0, -24.0, -28.0, (0, 3), [(-44.2, -28.0), (-44.2, -31.2), (-24.0, -31.2)]),
                                   (-44.0, -28.0, -41.0, -14.0, (3,), [(-44.2, -14.0), (-44.2, -28.0)]),
                                   (-27.0, -28.0, -24.0, -14.0, (3,), [(-27.2, -14.0), (-27.2, -28.0)])):
    def kb_dec(f, side, seen=seen):
        if side in seen and f.L > 6.0:
            n = int(f.L / 3.4)
            for k in range(n):
                sash(f, (k + 0.5) * f.L / n, 0.9, 1.35, 2.5, 'round', key=True)
    walls(x0, y0, x1, y1, 4.6, 'stone', kb_dec)
    K.cornice('trim', rect(x0, y0, x1, y1), 4.6, out=0.45, h=0.5)
    K.box('lead', x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, 4.3, 4.5)
    K.parapet(rail, 4.6, h=0.9, spacing=0.42, role='trim')
KB = rect(-39.5, -26.0, -28.5, -16.0)
K.band('stone3', KB, 0.0, 0.5, 0.5)
K.box('water', -39.7, -26.2, -28.3, -15.8, -0.05, 0.3)
K.box('pave', -40.9, -27.9, -27.1, -14.1, 0.0, 0.04)

# ---- the Pump Room
PX0, PX1, PY0, PY1, PE = -44.0, -20.0, -14.0, -2.0, 10.2


def pump_dec(f, side):
    if side == 0:                                                          # over the King's Bath: tall round-headed windows between pilasters
        gaps = []
        bay = 23.0 / 7
        for k in range(7):
            u = 0.5 + bay * (k + 0.5)
            sash(f, u, 0.7, 1.3, 1.1, fw=0.12, sill=False)
            gaps.append((u - 0.85, u + 0.85, 0.5, 2.0))
            sash(f, u, 3.0, 1.9, 5.0, 'round', key=True, fw=0.18)
            sash(f, u, 8.75, 1.5, 1.0, fw=0.12, sill=False)
        for k in range(8):
            u = 0.5 + bay * k
            f.prism('trim', quad(u - 0.38, 2.7, u + 0.38, PE - 0.6), -0.05, 0.24)
            f.prism('trim', quad(u - 0.5, PE - 0.6, u + 0.5, PE), -0.05, 0.36)
            f.prism('trim', quad(u - 0.48, 2.7, u + 0.48, 3.1), -0.05, 0.32)
        rusticate(f, -0.03, f.L + 0.03, 0.0, 2.3, gaps, step=0.46, proud=0.08)
        f.run('trim', [(-0.3, 2.3), (0.3, 2.3), (0.3, 2.7), (-0.3, 2.7)], -0.03, f.L + 0.03)
    elif side == 3:                                                        # the west front: engaged Corinthian columns under a pediment
        gaps = []
        for u in (1.6, 4.5, 7.5, 10.4):
            f.prism('stone2', quad(u - 0.62, 0.0, u + 0.62, 2.62), -0.1, 0.95)
            f.prism('trim', quad(u - 0.72, 2.3, u + 0.72, 2.62), -0.1, 1.05)
            gaps.append((u - 0.7, u + 0.7, 0.0, 2.7))
            x, y = f.xy(u, 0.32)
            pillar(x, y, 2.62, PE, 0.42, 'corinthian', 'trim', facing=(f.nx, f.ny))
        for u in (3.05, 6.0, 8.95):
            sash(f, u, 0.6, 1.2, 1.1, fw=0.12, sill=False)
            gaps.append((u - 0.75, u + 0.75, 0.4, 1.9))
            sash(f, u, 3.4, 1.55, 4.3, 'round', key=True, fw=0.16)
            sash(f, u, 8.6, 1.3, 0.95, fw=0.1, sill=False)
        rusticate(f, 0.06, f.L - 0.06, 0.0, 2.3, gaps, step=0.46, proud=0.08)


PTOP = PE + 0.55 + 0.6 + 0.6
walls(PX0, PY0, PX1, PY1, PTOP, 'stone', pump_dec)
entab_ring(rect(PX0, PY0, PX1, PY1), PE, out=0.75)
pw = Face(PX0, PY1, PX0, PY0)
pw.run('trim', [(0.6, PE + 0.02), (1.1, PE + 0.02), (1.1, PE + 0.3), (1.16, PE + 0.3), (1.16, PE + 0.57), (0.6, PE + 0.57)], 0.75, 11.25)    # the entablature over the columns
pw.run('stone2', [(0.6, PE + 0.57), (1.08, PE + 0.57), (1.08, PE + 1.17), (0.6, PE + 1.17)], 0.75, 11.25)
pw.run('trim', [(0.6, PE + 1.17), (1.25, PE + 1.17), (1.25, PE + 1.37), (1.55, PE + 1.57), (1.75, PE + 1.62), (1.75, PTOP + 0.02), (0.6, PTOP + 0.02)], 0.75, 11.25)
pw.prism('stone2', [(1.0, PTOP), (11.0, PTOP), (6.0, PTOP + 2.0)], -3.0, 1.0)
pw.prism('slateC', [(0.9, PTOP - 0.05), (11.1, PTOP - 0.05), (6.0, PTOP + 2.3)], -4.2, -0.5)         # the pediment's roof running back
for p, q in (((0.55, PTOP - 0.1), (6.0, PTOP + 2.4)), ((6.0, PTOP + 2.4), (11.45, PTOP - 0.1))):
    strip(pw, 'trim', p, q, 0.5, -0.6, 1.7)
x, y = pw.xy(6.0, 1.0)
K.blob('trim', x, y, PTOP + 2.6, 0.35)
K.parapet([(PX0 - 0.4, PY0 - 0.4), (PX1 + 0.4, PY0 - 0.4)], PTOP, h=1.0, spacing=0.42, role='trim')
hip_courses('slateX', PX0, PY0, PX1, PY1, PTOP + 0.02, 3.0, over=-0.3, courses=5)

# ---- the North Colonnade
K.box('stone2', -46.5, -1.9, -44.7, 5.9, 0.0, 0.4)
for k in range(5):
    pillar(-45.6, -1.0 + 1.5 * k, 0.4, 5.1, 0.3, 'ionic', 'trim', facing=(-1.0, 0.0))
CR = rect(-45.95, -1.5, -45.25, 5.5)
K.box('stone2', -45.95, -1.5, -45.25, 5.5, 5.1, 6.0)
K.band('trim', CR, 5.1, 5.45, 0.08)
K.cornice('trim', CR, 6.4, out=0.45, h=0.4)
K.box('stone2', -45.95, -1.5, -45.25, 5.5, 6.0, 6.4)
K.parapet([(-45.6, -1.5), (-45.6, 5.5)], 6.4, h=0.8, spacing=0.4, role='trim')


print('BUILT baths', round(time.time() - T0, 1))
# ================================================================== THE ROYAL CRESCENT
CC = (-30.0, -8.0)
CR0, CR1 = 32.0, 43.0                            # its front and back walls' radii about the lawn's middle
CA0, CA1 = math.radians(55.0), math.radians(145.0)
NB = 18                                          # bays, each a flat face between two columns
CE = 13.2                                        # the top of its cornice
ANG = [CA0 + (CA1 - CA0) * k / NB for k in range(NB + 1)]


def cpt(r, a):
    return (CC[0] + r * math.cos(a), CC[1] + r * math.sin(a))


def csweep(role, prof, a0, a1, n=None):
    """A profile of (radius, z) points about the crescent's middle swept from angle a0 to a1."""
    n = n or max(4, int(abs(a1 - a0) / math.radians(2.5)))
    bm = K.bm(role)
    rings = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        c, s_ = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(PL.p(CC[0] + r * c, CC[1] + r * s_, z)) for r, z in prof])
    m = len(prof)
    for A, B in zip(rings, rings[1:]):
        for k in range(m):
            j = (k + 1) % m
            bm.faces.new((A[k], A[j], B[j], B[k]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


EA = 0.3 / CR0                                   # the front's mouldings run this far past each end
DOORS = []
for b in range(NB):
    a0, a1 = ANG[b], ANG[b + 1]
    f = Face(*cpt(CR0, a1), *cpt(CR0, a0))
    uc = f.L / 2
    gaps = []
    if b % 3 == (0 if (b // 3) % 2 == 0 else 2):
        doorcase(f, uc, 0.55, 1.1, 2.25, LEAVES[b % 5], fan='rect', kind='plain', bridge=2.1)
        gaps.append((uc - 1.25, uc + 1.25, 0.0, 4.0))
        DOORS.append((a0 + a1) / 2)
    else:
        sash(f, uc, 1.4, 1.1, 2.1, fw=0.14)
        gaps.append((uc - 0.72, uc + 0.72, 1.2, 3.68))
    sash(f, uc, 5.3, 1.15, 2.6, fw=0.15)
    sash(f, uc, 9.0, 1.1, 1.7, fw=0.14)
    rusticate(f, -0.03 if b == NB - 1 else 0.0, f.L + (0.03 if b == 0 else 0.0), 0.0, 4.3, gaps, step=0.54, proud=0.09)
    f.build('stone', quad(-0.03 if b == NB - 1 else 0.0, 0.0, f.L + (0.03 if b == 0 else 0.0), CE + 0.4), 0.6)
for a in ANG:
    x, y = cpt(CR0 - 0.36, a)
    pillar(x, y, 4.75, 11.4, 0.38, 'ionic', 'trim', facing=(-math.cos(a), -math.sin(a)))
csweep('stone2', [(CR0 + 0.1, 4.3), (CR0 - 0.95, 4.3), (CR0 - 0.95, 4.6), (CR0 - 0.85, 4.75), (CR0 + 0.1, 4.75)], CA0 - EA, CA1 + EA)
csweep('trim', [(CR0 + 0.1, 11.4), (CR0 - 0.8, 11.4), (CR0 - 0.8, 11.7), (CR0 - 0.86, 11.7), (CR0 - 0.86, 12.0), (CR0 + 0.1, 12.0)], CA0 - EA, CA1 + EA)
csweep('stone2', [(CR0 + 0.1, 12.0), (CR0 - 0.78, 12.0), (CR0 - 0.78, 12.6), (CR0 + 0.1, 12.6)], CA0 - EA, CA1 + EA)
csweep('trim', [(CR0 + 0.1, 12.6), (CR0 - 0.92, 12.6), (CR0 - 1.06, 12.8), (CR0 - 1.32, 13.0), (CR0 - 1.32, CE), (CR0 + 0.1, CE)], CA0 - EA, CA1 + EA)
csweep('trim', [(CR0 - 0.3, CE), (CR0 - 1.02, CE), (CR0 - 1.02, CE + 0.22), (CR0 - 0.3, CE + 0.22)], CA0 - EA, CA1 + EA)        # the balustrade
csweep('trim', [(CR0 - 0.32, CE + 1.0), (CR0 - 1.04, CE + 1.0), (CR0 - 1.04, CE + 1.24), (CR0 - 0.32, CE + 1.24)], CA0 - EA, CA1 + EA)
n = int((CA1 - CA0) * (CR0 - 0.68) / 0.36)
for k in range(n + 1):
    a = CA0 + (CA1 - CA0) * k / n
    x, y = cpt(CR0 - 0.68, a)
    K.turned_box('trim', x, y, 0.2, 0.2, CE + 0.22, CE + 1.0, a)
for a in ANG:
    x, y = cpt(CR0 - 0.68, a)
    K.turned_box('trim', x, y, 0.78, 0.78, CE, CE + 1.34, a)
CROOF = coursed_profile(CR0 + 0.5, CR1 + 0.35, CE + 0.02, CR0 + 5.2, CE + 4.3, 7, 0.12)
csweep('slateC', CROOF, CA0 + 0.004, CA1 - 0.004)
RZ = CE + 4.3
csweep('ridge', [(CR0 + 4.95, RZ - 0.12), (CR0 + 5.45, RZ - 0.12), (CR0 + 5.35, RZ + 0.15), (CR0 + 5.2, RZ + 0.24), (CR0 + 5.05, RZ + 0.15)], CA0 + 0.004, CA1 - 0.004)
csweep('stone', [(CR1 - 0.6, 0.0), (CR1, 0.0), (CR1, CE + 0.1), (CR1 - 0.6, CE + 0.1)], CA0 + 0.004, CA1 - 0.004)       # the back wall
for h in range(NB // 3 + 1):                                                                                        # the stacks between the houses
    a = min(max(ANG[3 * h], CA0 + 0.012), CA1 - 0.012)
    x, y = cpt(CR0 + 5.2, a)
    stack(x, y, a, 5.4, CE + 1.6, RZ + 1.6, pots=6)
for h in range(NB // 3):                                                                                            # a dormer to each house
    a = (ANG[3 * h + 1] + ANG[3 * h + 2]) / 2
    r = CR0 + 1.55
    dw = 1.5
    df = Face(*cpt(r, a + dw / 2 / r), *cpt(r, a - dw / 2 / r))
    dormer(df, CE + 0.02 + (r - CR0 - 0.5) * 4.28 / 4.7 + 0.3)
D = CR1 - CR0
ew = Face(*cpt(CR1, CA1), *cpt(CR0, CA1))                                  # the west end, seen: u 0 at the back, D at the front
gaps = []
for u in (2.4, 5.5, 8.4):
    sash(ew, u, 1.4, 1.1, 2.1, fw=0.14)
    gaps.append((u - 0.72, u + 0.72, 1.2, 3.68))
    sash(ew, u, 5.3, 1.15, 2.6, fw=0.15)
    sash(ew, u, 9.0, 1.1, 1.7, fw=0.14)
rusticate(ew, 0.0, D - 0.06, 0.0, 4.3, gaps, step=0.54, proud=0.09)
ew.run('stone2', [(-0.1, 4.3), (0.3, 4.3), (0.3, 4.75), (-0.1, 4.75)], 0.0, D - 0.06)
ew.run('trim', [(-0.1, 11.4), (0.25, 11.4), (0.25, 12.6), (0.6, 12.8), (0.6, CE), (-0.1, CE)], 0.0, D - 0.06)
ew.build('stone', [(0.0, 0.0), (D - 0.06, 0.0), (D - 0.06, CE + 1.3), (D - 5.2, CE + 4.68), (0.0, CE + 0.64)], 0.6)
strip(ew, 'trim', (D - 0.06, CE + 1.42), (D - 5.2, CE + 4.8), 0.3, -0.7, 0.14)
strip(ew, 'trim', (D - 5.2, CE + 4.8), (-0.05, CE + 0.76), 0.3, -0.7, 0.14)
ee = Face(*cpt(CR0, CA0), *cpt(CR1, CA0))                                  # the east end, out of sight
ee.build('stone', [(0.06, 0.0), (D, 0.0), (D, CE + 0.64), (5.2, CE + 4.68), (0.06, CE + 1.3)], 0.6)
csweep('area', [(CR0 - 2.1, 0.0), (CR0 + 0.02, 0.0), (CR0 + 0.02, 0.03), (CR0 - 2.1, 0.03)], CA0, CA1)
csweep('stone2', [(CR0 - 2.36, 0.0), (CR0 - 2.06, 0.0), (CR0 - 2.06, 0.28), (CR0 - 2.36, 0.28)], CA0, CA1)
spans, a_prev = [], CA0 + 0.004
for ad in DOORS:
    spans.append((a_prev, ad - 0.8 / CR0))
    a_prev = ad + 0.8 / CR0
spans.append((a_prev, CA1 - 0.004))
RR = CR0 - 2.21
for a0, a1 in spans:
    n = max(1, int((a1 - a0) * RR / 0.3))
    for k in range(n + 1):
        x, y = cpt(RR, a0 + (a1 - a0) * k / n)
        K.box('iron', x - 0.04, y - 0.04, x + 0.04, y + 0.04, 0.28, 1.3)
    csweep('iron', [(RR - 0.055, 1.13), (RR + 0.055, 1.13), (RR + 0.055, 1.22), (RR - 0.055, 1.22)], a0, a1, n=max(2, int((a1 - a0) / 0.02)))
    csweep('iron', [(RR - 0.055, 0.38), (RR + 0.055, 0.38), (RR + 0.055, 0.45), (RR - 0.055, 0.45)], a0, a1, n=max(2, int((a1 - a0) / 0.02)))
csweep('lawn', [(22.0, 0.0), (26.5, 0.0), (26.5, 0.12), (22.0, 0.12)], CA0 + 0.06, CA1 - 0.06)                        # a strip of its lawn
for r0 in (21.75, 26.5):
    csweep('stone2', [(r0, 0.0), (r0 + 0.25, 0.0), (r0 + 0.25, 0.24), (r0, 0.24)], CA0 + 0.06, CA1 - 0.06)


print('BUILT crescent', round(time.time() - T0, 1))
# ================================================================== GEORGIAN TERRACES
def terrace(x0, y0, x1, y1, front, seed, kind=0, storeys=3, dormers=True, wall='stone'):
    """A terrace of Georgian houses in Bath stone, its front to the south ('S') or the west ('W'), its end on that side seen: every
    window and door cut in, string courses, cornice and parapet, a slate roof in courses with dormers and chimney stacks, the
    area and its railings along the front. kind: 0 plain, 1 rusticated with hoods, 2 rusticated with pediments and a balustrade."""
    rng = random.Random(seed)
    if front == 'S':
        f, e = Face(x0, y0, x1, y0), Face(x0, y1, x0, y0)
        L, D = x1 - x0, y1 - y0
    else:
        f, e = Face(x0, y1, x0, y0), Face(x0, y0, x1, y0)
        L, D = y1 - y0, x1 - x0
    eu = (lambda p: D - p) if front == 'S' else (lambda p: p)              # the end face's u at p metres back from the front
    zc = 11.4 if storeys == 3 else 8.1
    rise = min(4.2, 0.8 * D / 2)
    n = max(1, round(L / 6.4))
    hw = L / n
    gaps, doors = [], []
    for i in range(n):
        leaf = LEAVES[rng.randrange(len(LEAVES))]
        bd = 0 if i % 2 == 0 else 2
        pedi = kind == 2 or (kind == 1 and rng.random() < 0.5)
        for b in range(3):
            u = hw * (i + (b + 0.5) / 3)
            if b == bd:
                doorcase(f, u, 0.55, 1.05, 2.1, leaf, fan='round' if kind == 2 else 'rect', kind='pediment' if pedi else 'cornice', bridge=1.95)
                gaps.append((u - 1.05, u + 1.05, 0.0, 4.5))
                doors.append(u)
            else:
                sash(f, u, 1.15, 1.08, 2.15, fw=0.14)
                gaps.append((u - 0.72, u + 0.72, 0.9, 3.5))
            hood = None if kind == 0 else ('pediment' if kind == 2 and b == 1 else 'cornice')
            sash(f, u, 5.0, 1.12, 2.6, fw=0.15, hood=hood)
            if storeys == 3:
                sash(f, u, 8.75, 1.06, 1.85, fw=0.13)
    if kind:
        rusticate(f, -0.03, L + 0.03, 0.0, 4.45, gaps, step=0.5, proud=0.08, role=wall)
    f.build(wall, quad(-0.03, 0.0, L + 0.03, zc), 0.6)
    egaps = []
    for p in (D * 0.3, D * 0.7):
        u = eu(p)
        sash(e, u, 1.15, 1.08, 2.15, fw=0.14)
        egaps.append((u - 0.72, u + 0.72, 0.9, 3.5))
        sash(e, u, 5.0, 1.12, 2.6, fw=0.15)
        if storeys == 3:
            sash(e, u, 8.75, 1.06, 1.85, fw=0.13)
    ua, ub = sorted((eu(0.06), eu(D)))
    if kind:
        rusticate(e, ua, ub, 0.0, 4.45, egaps, step=0.5, proud=0.08, role=wall)
    zback = zc + 0.02 + (rise - 0.02) * 0.35 / (D / 2 + 0.35)
    gpts = [(eu(0.06), 0.0), (eu(D), 0.0), (eu(D), zback + 0.35), (eu(D / 2), zc + rise + 0.35), (eu(0.06), zc + 0.85)]
    e.build(wall, gpts, 0.6)
    strip(e, 'trim', (eu(0.06), zc + 0.97), (eu(D / 2), zc + rise + 0.47), 0.26, -0.7, 0.12)
    strip(e, 'trim', (eu(D / 2), zc + rise + 0.47), (eu(D), zback + 0.47), 0.26, -0.7, 0.12)
    K.box(wall, x0 + 0.7, y0 + 0.7, x1, y1, 0.0, zc)                        # the rest of the block behind its seen walls
    block = rect(x0, y0, x1, y1)
    K.string_course('trim', block, 4.58, out=0.18, h=0.26)
    if storeys == 3 and kind:
        K.string_course('trim', block, 8.35, out=0.14, h=0.2)
    K.cornice('trim', block, zc, out=0.55, h=0.6)
    if kind == 2:
        K.parapet([f.xy(0.4, 0.2), f.xy(L - 0.4, 0.2)], zc, h=0.85, spacing=0.4, role='trim')
    else:
        f.run('trim', [(-0.5, zc), (0.05, zc), (0.05, zc + 0.7), (0.1, zc + 0.7), (0.1, zc + 0.85), (-0.5, zc + 0.85)], -0.03, L + 0.03)
    prof = coursed_profile(0.45, D + 0.35, zc + 0.02, D / 2, zc + rise, 6, 0.12)
    ridge = [(D / 2 - 0.22, zc + rise - 0.12), (D / 2 + 0.22, zc + rise - 0.12), (D / 2 + 0.15, zc + rise + 0.15), (D / 2, zc + rise + 0.24), (D / 2 - 0.15, zc + rise + 0.15)]
    if front == 'S':
        K.prism_x('slateX', x0 + 0.3, x1 + 0.3, [(y0 + p, z) for p, z in prof])
        K.prism_x('ridge', x0 + 0.3, x1 + 0.3, [(y0 + p, z) for p, z in ridge])
    else:
        K.prism_y('slateY', y0 + 0.3, y1 + 0.3, [(x0 + p, z) for p, z in prof])
        K.prism_y('ridge', y0 + 0.3, y1 + 0.3, [(x0 + p, z) for p, z in ridge])
    inward = math.atan2(-f.ny, -f.nx)
    for i in range(n + 1):
        u = min(max(hw * i, 0.7), L - 0.7)
        x, y = f.xy(u, -D / 2)
        stack(x, y, inward, 2.8, zc + rise - 1.6, zc + rise + 1.5, pots=4)
    if dormers:
        for i in range(n):
            u = hw * (i + 0.5)
            p = 1.45
            df = Face(*f.xy(u - 0.75, -p), *f.xy(u + 0.75, -p))
            dormer(df, zc + 0.02 + (rise - 0.02) * (p - 0.45) / (D / 2 - 0.45) + 0.3, back=min(3.4, D / 2 - p - 0.3))
    area(f, -0.03, L + 0.03)
    railings(f, 0.1, L - 0.1, doors)


TERRACES = [(-49.0, -47.0, -27.0, -37.0), (30.0, -46.0, 48.0, -35.0), (0.0, 30.0, 28.0, 42.0), (-40.0, 44.0, -18.0, 54.0), (30.0, 40.0, 46.0, 50.0)]
terrace(*TERRACES[0], 'S', 11, kind=2)
terrace(*TERRACES[1], 'S', 12, kind=1)
terrace(*TERRACES[2], 'S', 13, kind=0)
terrace(*TERRACES[3], 'S', 14, kind=1, dormers=False)
terrace(*TERRACES[4], 'S', 15, kind=0)


print('BUILT terraces', round(time.time() - T0, 1))
# ================================================================== trees, lamps, visitors
TREES = []


def grove(name, spots, mat='leaf'):
    for k, (x, y, h, r) in enumerate(spots):
        TREES.append((x, y, r))
        tree(f'{name}{k}', *PL.xy(x, y), h=h * S, r=r * S, mat=mat)


grove('orangeGrove', [(46.0, -27.0, 10.0, 4.2), (50.5, -24.5, 11.0, 4.4), (54.0, -28.5, 9.5, 4.0), (49.5, -31.0, 9.0, 3.8), (57.5, -25.0, 10.0, 4.0)])
grove('eastTrees', [(61.0, -14.0, 10.5, 4.0), (65.0, -8.0, 9.5, 3.8), (57.0, -9.5, 9.0, 3.4)], 'leafDark')
grove('westTrees', [(-63.0, -3.0, 9.5, 3.8), (-60.0, -10.0, 9.0, 3.6), (-63.0, -17.0, 9.0, 3.4)])   # at the rim, clear of the portico
grove('westGarden', [(-58.0, -24.0, 9.0, 3.4), (-57.0, -33.0, 8.0, 3.0)])
grove('eastGarden', [(31.2, -57.2, 8.0, 2.8), (33.6, -54.4, 7.5, 2.6)], 'leafDark')
grove('streetTrees', [(-5.0, -65.4, 6.2, 2.1), (-1.8, -66.3, 5.8, 1.9), (10.5, -65.2, 6.2, 2.1), (13.8, -65.3, 5.8, 1.9)])
ROLES['shrub'] = M['leaf']
FURN, LAWNS = [], []                                                       # kept clear of the visitors


def planter(x, y, a=0.0):
    """A stone trough with a row of clipped shrubs."""
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('stone2', x, y, 2.4, 1.0, 0.0, 0.5, a)
    K.turned_box('trim', x, y, 2.6, 1.2, 0.5, 0.62, a)
    for u in (-0.72, 0.0, 0.72):
        K.blob('shrub', x + c * u, y + s_ * u, 0.98, 0.5, 0.8)
    FURN.append((x, y, 2.0))


def bench(x, y, a=0.0):
    """A park bench: an oak seat and back on iron ends, the back on the left of its run."""
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('oak', x, y, 1.8, 0.45, 0.4, 0.47, a)
    K.turned_box('oak', x - s_ * 0.2, y + c * 0.2, 1.8, 0.06, 0.55, 0.88, a)
    for u in (-0.78, 0.78):
        K.turned_box('iron', x + c * u, y + s_ * u, 0.07, 0.5, 0.0, 0.88, a)
    FURN.append((x, y, 1.6))


def lawn(poly):
    """A small kerbed lawn (poly anticlockwise)."""
    K.solid('lawn', offset_outline(poly, 0.03), 0.0, 0.1)
    K.band('trim', poly, 0.0, 0.18, 0.3)
    LAWNS.append((min(p[0] for p in poly) - 0.6, min(p[1] for p in poly) - 0.6, max(p[0] for p in poly) + 0.6, max(p[1] for p in poly) + 0.6))


lawn([(-60.5, -31.0), (-55.5, -35.5), (-50.5, -35.5), (-50.5, -21.0), (-60.5, -21.0)])     # the garden by the King's Bath
lawn([(30.0, -59.0), (33.8, -59.0), (38.5, -53.6), (38.5, -50.8), (30.0, -50.8)])          # the garden below the south-east terrace
lawn([(-65.5, -19.0), (-57.5, -19.0), (-57.0, -1.0), (-65.0, 0.5)])                       # under the trees at the west rim
lawn([(-7.6, -66.9), (0.6, -67.3), (0.6, -64.0), (-7.6, -64.0)])                          # the street trees' beds along the Roman Baths' south front
lawn([(8.2, -66.8), (16.2, -66.0), (16.2, -63.6), (8.2, -63.8)])
for x in (-18.0, 19.5):
    planter(x, -64.3)
for x in (-10.5, 4.2):
    bench(x, -64.3)
planter(-36.0, -53.3)                                                      # in front of the south-west terrace
bench(-31.0, -54.6)
planter(-26.8, -56.6)
planter(43.5, -50.2)
bench(-49.8, -25.0, math.pi / 2)                                           # facing the King's Bath
bench(-49.8, -31.0, math.pi / 2)
bench(-56.0, -5.0, math.pi / 2)
planter(-50.5, -6.5, math.pi / 2)                                          # in the lane by the Pump Room
planter(-50.5, 1.5, math.pi / 2)
for x, y in ((-16.0, 2.0), (-16.0, 12.0), (-8.0, -2.5), (-1.5, 18.5), (-10.0, -20.0), (6.0, -20.0), (22.0, -20.0), (-48.0, -12.0),
             (-13.5, -63.4), (22.0, -63.4), (-41.0, -51.6), (39.8, -50.2), (-49.4, -19.8), (-56.0, -14.0)):
    K.lamp(x, y, 3.9, role='iron')

K.build(ROLES, name='ba')
for role, bm in SMOOTH.items():
    finish(f'baRound{role}', bm, ROLES[role], smooth_sides=True)


def free(x, y):
    """Clear of every building, the crescent and the trees, for a visitor."""
    if math.hypot(x, y) > PL.reach - 4.0:
        return False
    boxes = [(XW - 2.0, YA - TW - 1.5, XE + 1.5, YA + TW + 1.5), (OX0 - 1.0, OY0 - 1.5, OX1 + 1.0, NRY + 1.0), (WRX0 - 1.0, WRY0 - 1.0, WRX1, WRY1 + 1.0),
             (-45.0, -32.0, -23.0, -13.0), (PX0 - 2.0, PY0 - 1.0, PX1 + 1.0, PY1 + 1.0), (-47.0, -2.5, -44.0, 6.5)]
    boxes += [(a - 1.0, b - 3.5, c + 1.0, d + 1.0) for a, b, c, d in TERRACES] + LAWNS
    if any(a <= x <= c and b <= y <= d for a, b, c, d in boxes):
        return False
    if any(math.hypot(x - tx, y - ty) < tr + 0.8 for tx, ty, tr in TREES + FURN):
        return False
    r, a = math.hypot(x - CC[0], y - CC[1]), math.atan2(y - CC[1], x - CC[0])
    if CA0 - 0.08 <= a <= CA1 + 0.08 and (21.5 <= r <= 26.8 or r >= CR0 - 2.6):
        return False
    return True


prng = random.Random(1559)
SPOTS = []
ZONES = [((-18.0, -2.0, 0.0, 20.0), 9), ((-10.0, -21.0, 30.0, -5.0), 10), ((-24.0, -68.0, 28.0, -62.5), 6), ((-50.0, -60.0, -26.0, -50.5), 4),
         ((28.0, -60.0, 50.0, -49.5), 4), ((-68.0, -14.0, -47.0, 6.0), 5), ((-48.0, 8.0, -20.0, 22.0), 3), ((30.0, -34.0, 45.0, -5.0), 4)]
for (xa, ya, xb, yb), want in ZONES:
    got = 0
    for _ in range(600):
        x, y = prng.uniform(xa, xb), prng.uniform(ya, yb)
        if free(x, y) and all(math.hypot(x - p[0], y - p[1]) > 2.6 for p in SPOTS):
            SPOTS.append((x, y))
            got += 1
        if got >= want:
            break
for x0, y0, x1, y1, want in ((OX0 + 0.8, OY0 + 0.8, OX1 - 0.8, GY0 - 0.9, 5), (OX0 + 0.8, GY0, GX0 - 0.9, GY1, 2), (GX1 + 0.9, GY0, OX1 - 0.8, GY1, 2)):
    got = 0
    for _ in range(300):
        x, y = prng.uniform(x0, x1), prng.uniform(y0, y1)
        if all(math.hypot(x - p[0], y - p[1]) > 2.6 for p in SPOTS):
            SPOTS.append((x, y, TZ))
            got += 1
        if got >= want:
            break
SPOTS += [(GX0 + 0.75, GY0 + 3.0), (GX1 - 0.75, GY1 - 4.0), (GX0 + 9.0, GY1 - 0.7)]
K = Kit(PL)
K.people(SPOTS, PL.people_scale(1.5), seed=9)

print('BUILT all', round(time.time() - T0, 1))
R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('bath')
