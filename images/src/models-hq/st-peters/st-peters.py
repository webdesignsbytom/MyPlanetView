# St Peter's Basilica and St Peter's Square in the high-quality look (hq.py, parts.py), laid out in metres, the square drawn a
# little shorter to fit, the whole filling the tile, seen from the east-south-east over the square. Maderno's travertine front: the giant Corinthian columns
# and pilasters on their pedestals, the entablature breaking forward over every column, the central part stepped out under its
# pediment with the papal arms, five portals with their bronze doors set deep in the portico, the Benediction Loggia with its
# balcony, the loggia windows under triangular and segmental pediments, the arches at both ends, the attic with its windows and
# pilasters, Valadier's two clocks, and the balustrade with the thirteen statues of Christ, St John the Baptist and the apostles.
# Behind it Maderno's nave with its chapels' little domes, and Michelangelo's body: the chamfered corners and the three apses,
# all in the giant pilasters, aedicule windows, upper windows and attic windows cut into the walls, under lead roofs with their
# rolls. The great dome: the drum on its stepped podium with sixteen buttresses and their paired columns, the pedimented windows
# between them, the entablature breaking over the columns, the attic with its pedestals and festoons; sixteen stone ribs with
# the lead coursed between them and three tiers of lucarnes; the lantern with its columns and openings, its ribbed cupola and
# candelabra, the gilt ball and the cross. The two corner domes in the same parts. Bernini's colonnade: two curved arms four
# columns deep of Tuscan columns under the entablature and the balustrade of saints, the pavilions at their ends with their
# pediments, and the straight wings running to the front. The square: the obelisk on its pedestal with its lions and cross,
# the two fountains, the sampietrini laid with travertine bands raised from the obelisk, the meridian's roundels and the rose
# of the winds; St Peter and St Paul at the foot of the steps; a crowd. Round it, Rome and no green: the Apostolic Palace
# round its courtyard and the Sistine Chapel on the right, the Borgo's palazzi along the front rim, two framing the start of
# Via della Conciliazione with its obelisk lamps, the Palazzo del Sant'Uffizio and the Teutonic College on the left, the
# Sacristy with its dome, and blocks of ochre, cream and terracotta palazzi packed round paved courtyards, with shutters,
# tiled roofs in courses, chimneys and roof terraces, in a grid of narrow streets with two small piazzas and their
# fountains, parked cars, lamps and people. The statues are the scanned St John of Nepomuk (_sources/nepomuk/, CC0)
# in travertine.
# Run: blender -b --factory-startup -P st-peters.py -- st-peters-1024.png 1024 st-peters.blend [samples]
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
S = 0.0081                                      # scene units per metre
PL = Plan(S, origin=(0.0, 10.0))                # the tile's middle 10 m in from the obelisk: the square and the apse fit, the front at the rim
K = Kit(PL)
UID = itertools.count()
SMOOTH = {}                                     # round parts (columns, balls), shaded smooth
VIEW = (0.53, 0.85)                             # the camera's look across the ground: faces turned this way are never seen


def nm(prefix):
    return f'{prefix}{next(UID)}'


def sm(role):
    return SMOOTH.setdefault(role, bmesh.new())


# ------------------------------------------------------------------ materials
def stone(name, base, mortar, vary, w, h):
    return cavity(ashlar(name, base, mortar, vary, w, h, S), 0.01, 0.55)


def plain(name, colour, dark, rough=0.7, metallic=0.0, bump=0.08, ao=0.6):
    return cavity(material(name, colour, rough, vary=dark, vary_scale=1.0 / (3.0 * S), metallic=metallic, bump=bump,
                           bump_scale=1.0 / (0.25 * S)), 0.01, ao)


ROLES = {
    'trav': stone('spTrav', '#e2d5b6', '#c4b592', '#d8caa9', 2.2, 1.0),
    'trav2': stone('spTrav2', '#d9ccad', '#bcad8b', '#cfc1a1', 1.6, 0.8),
    'trim': plain('spTrim', '#efe6cf', '#e5dac0'),
    'carved': plain('spCarved', '#eae0c8', '#ddd2b7', bump=0.16),
    'shade': material('spShade', '#76695a', 0.9),
    'glass': material('spGlass', '#3c4855', 0.35, vary='#48545f', vary_scale=1.0 / (1.5 * S)),
    'bronze': material('spBronze', '#5d4c35', 0.45, vary='#4d3e2a', vary_scale=1.0 / (0.5 * S), metallic=0.5),
    'lead': plain('spLead', '#8d979e', '#818b92', rough=0.48, metallic=0.25, ao=0.55),
    'leadRoof': plain('spLeadRoof', '#9ba2a6', '#8f969a', rough=0.5, metallic=0.2),
    'roofTer': stone('spTerrace', '#c9bfaa', '#ada38f', '#c0b6a1', 1.5, 1.5),
    'gilt': material('spGilt', '#d9ab4c', 0.28, metallic=0.9),
    'dial': material('spDial', '#2f3e5c', 0.45),
    'granite': plain('spGranite', '#b9a69a', '#ab988c', rough=0.5),
    'travPave': plain('spTravPave', '#e8dfcc', '#ddd3bf', bump=0.1),
    'disc': plain('spDisc', '#f3efe6', '#e9e4d9', rough=0.4),
    'tile': plain('spTile', '#bb7350', '#ab6545', bump=0.1),
    'colRoof': plain('spColRoof', '#d6cdb8', '#cbc1ab', bump=0.1),
    'ochre': stone('spOchre', '#d9a663', '#c89452', '#d29d5a', 6.0, 3.0),
    'cream': stone('spCream', '#e8d5ab', '#d6c296', '#e0cc9f', 6.0, 3.0),
    'apricot': stone('spApricot', '#e2b583', '#d0a372', '#daad7b', 6.0, 3.0),
    'palace': stone('spPalace', '#e2cfa7', '#cdb991', '#d9c69e', 6.0, 3.0),
    'brick': plain('spBrick', '#b98c69', '#ab7e5c', bump=0.12),
    'water': material('spWater', '#5f9db7', 0.12, vary='#6eaac2', vary_scale=1.0 / (2.0 * S), coat=0.5),
    'spray': material('spSpray', '#e8f1f4', 0.35),
    'iron': material('spIron', '#3b3e42', 0.5, metallic=0.4),
    'terra': stone('spTerra', '#cc8058', '#ba7049', '#c47852', 6.0, 3.0),
    'shutter': plain('spShutter', '#5b6a48', '#515f40'),
    'carWhite': material('spCarWhite', '#e6e7e4', 0.3, coat=0.5),
    'carSilver': material('spCarSilver', '#a7abb0', 0.3, metallic=0.5),
    'carBlue': material('spCarBlue', '#34507a', 0.3, coat=0.5),
    'carBlack': material('spCarBlack', '#2d3034', 0.3, coat=0.5),
    'lampGlass': material('spLampGlass', '#f5e8bb', 0.4),
    'statue': plain('spStatue', '#e3d9c3', '#d5cab2', bump=0.1),
}
COBBLE = material('spCobble', '#8e8981', 0.86, vary='#7d7871', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.18 * S))
STREET = stone('spStreet', '#b3aa9b', '#9a9182', '#aaa192', 1.4, 1.0)
ROAD = material('spRoad', '#6f6c68', 0.85, vary='#666360', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.1 * S))

_src = import_model('nepomuk', 'spFigure')
stand_sourced(_src, cut=0.2, turn=0.0, height=S, z=0.0, mat=ROLES['statue'], report=False)
_dec = _src.modifiers.new('fewer', 'DECIMATE')   # the scan cut to a few thousand points: the figures stand 4 to 6 m tall
_dec.ratio = 0.02
bpy.context.view_layer.update()
FIG = bpy.data.meshes.new_from_object(_src.evaluated_get(bpy.context.evaluated_depsgraph_get()))   # a metre tall, facing -y
FIG.materials.clear()
FIG.materials.append(ROLES['statue'])
bpy.data.objects.remove(_src, do_unlink=True)
print('FIGURE', len(FIG.vertices), 'vertices', round(time.time() - T0, 1))


def statue(x, y, z, h, facing):
    """A carved figure h metres tall standing at (x, y, z), facing the bearing `facing` (radians)."""
    ob = bpy.data.objects.new(nm('statue'), FIG)
    hq.COL.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(h, 4)


# ------------------------------------------------------------------ shapes on a wall, in (u along it, z up)
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def outline(w, h, shape, n=10):
    """An opening's outline from its foot: 'rect', 'round' (a half-round head) or 'seg' (a segmental head)."""
    if shape == 'round':
        return window_outline(w, h, 'round', steps=n)
    if shape == 'seg':
        rise = w * 0.22
        R = (rise * rise + w * w / 4) / (2 * rise)
        a0 = math.asin(w / 2 / R)
        pts = [(-w / 2, 0.0), (w / 2, 0.0)]
        for k in range(n + 1):
            a = a0 - 2 * a0 * k / n
            pts.append((R * math.sin(a), h - R + R * math.cos(a)))
        return pts
    return [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)]


def circle(r, n=24, u=0.0, z=0.0):
    return [(u + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def band(wo, ho, wi, hi, shape):
    """The band between two openings' outlines, open at the foot: a frame."""
    o, i = outline(wo, ho, shape), outline(wi, hi, shape)
    return [o[1]] + o[2:] + [o[0], i[0]] + list(reversed(i[2:])) + [i[1]]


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

    def seen(self):
        return self.nx * VIEW[0] + self.ny * VIEW[1] < 0.3

    def prism(self, role, pts, d0, d1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u, z, d1))) for u, z in pts], [bm.verts.new(PL.p(*self.F(u, z, d0))) for u, z in pts])

    def run(self, role, prof, u0, u1):
        """An outline of (d, z) points run along the face from u0 to u1."""
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u0, z, d))) for d, z in prof], [bm.verts.new(PL.p(*self.F(u1, z, d))) for d, z in prof])

    def blob(self, role, u, z, d, r, squat=1.0):
        x, y = self.xy(u, d)
        K.blob(role, x, y, z, r, squat)

    def build(self, role, shape, t):
        """The wall itself, t metres thick behind its face, its openings cut through."""
        plate(K.bm(role), self.F, shape, self.holes, -t, 0.0)


def strip(f, role, p, q, t, d0, d1):
    """A straight bar on a face from p to q ((u, z) points), t wide."""
    (u0, z0), (u1, z1) = p, q
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * t / 2, (u1 - u0) / L * t / 2
    f.prism(role, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)], d0, d1)


# ------------------------------------------------------------------ mouldings swept along a building's plan
def offset_line(pts, d, closed):
    """A line of points moved d metres to its right (outward for a wall run anticlockwise), its corners mitred."""
    if closed:
        return offset_outline(pts, d)
    n = len(pts)
    segn = []
    for k in range(n - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        segn.append(((y1 - y0) / L, -(x1 - x0) / L))
    out = []
    for k in range(n):
        a = segn[max(0, k - 1)]
        b = segn[min(n - 2, k)]
        dot = a[0] * b[0] + a[1] * b[1]
        out.append((pts[k][0] + d * (a[0] + b[0]) / (1.0 + dot), pts[k][1] + d * (a[1] + b[1]) / (1.0 + dot)))
    return out


def sweep(role, pts, prof, closed=False):
    """A profile of (d, z) points (d out from the wall) swept along a plan line: a plinth, an entablature, a cornice, a roof."""
    bm = K.bm(role)
    rings = [[bm.verts.new(PL.p(x, y, z)) for x, y in offset_line(pts, d, closed)] for d, z in prof]
    n, m = len(pts), len(prof)
    for i in range(m):
        a, b = rings[i], rings[(i + 1) % m]
        for k in range(n if closed else n - 1):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if not closed:
        bm.faces.new([r[0] for r in rings])
        bm.faces.new([r[-1] for r in reversed(rings)])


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


def column(x, y, z0, z1, r, order='corinthian', role='trim', segs=14, plinth=True):
    """A column in the round: its square plinth and moulded base, the shaft narrowing as it rises, the necking, the capital
    (tuscan: an echinus; corinthian: a bell of acanthus leaves with its corner volutes) and the abacus."""
    capH = 1.25 * r if order == 'corinthian' else 0.5 * r
    abH = 0.22 * r
    if plinth:
        K.box(role, x - 1.32 * r, y - 1.32 * r, x + 1.32 * r, y + 1.32 * r, z0, z0 + 0.32 * r)
    zs0, zs1 = z0 + 0.95 * r, z1 - abH - capH
    prof = [(1.22 * r, z0 + 0.3 * r), (1.22 * r, z0 + 0.46 * r), (1.06 * r, z0 + 0.6 * r), (1.0 * r, z0 + 0.68 * r), (1.12 * r, z0 + 0.8 * r), (r, zs0)]
    for k in range(1, 6):
        t = k / 5
        prof.append((r * (1.0 - 0.14 * t ** 1.5), zs0 + (zs1 - zs0) * t))
    rt = r * 0.86
    prof += [(rt * 1.12, zs1 + 0.02 * r), (rt * 1.12, zs1 + 0.12 * r), (rt, zs1 + 0.16 * r)]
    if order == 'corinthian':
        prof += [(rt * 1.05, zs1 + 0.5 * capH), (rt * 1.3, zs1 + 0.9 * capH), (rt * 1.38, zs1 + capH + 0.02)]
    else:
        prof += [(rt * 1.3, zs1 + 0.6 * capH), (rt * 1.36, zs1 + capH + 0.02)]
    lathe_bm(sm(role), prof, x, y, segs)
    a = 1.32 * r if order == 'tuscan' else 1.48 * r
    K.box(role, x - a, y - a, x + a, y + a, z1 - abH, z1)
    if order == 'corinthian':
        for k in range(8):
            ang = 2 * math.pi * (k + 0.5) / 8
            K.blob('carved', x + 0.98 * r * math.cos(ang), y + 0.98 * r * math.sin(ang), zs1 + 0.38 * capH, 0.3 * r, 1.4)
        for sx in (-1, 1):
            for sy in (-1, 1):
                K.blob('carved', x + sx * 1.12 * r, y + sy * 1.12 * r, z1 - abH - 0.18 * r, 0.27 * r)


def pilaster(f, u, z0, z1, w=3.0, out=0.6, role='trim', capital=True):
    """A pilaster on a face: its base, its shaft and, under the entablature, its capital with the leaves on it."""
    f.prism(role, quad(u - w / 2, z0, u + w / 2, z1 - 0.6), -0.1, out)
    f.prism(role, quad(u - w / 2 - 0.2, z0, u + w / 2 + 0.2, z0 + 0.8), -0.1, out + 0.2)
    if capital:
        f.prism(role, quad(u - w / 2 - 0.25, z1 - 1.8, u + w / 2 + 0.25, z1 + 0.04), -0.1, out + 0.25)
        for t in (-0.32, 0.0, 0.32):
            f.blob('carved', u + t * w, z1 - 1.15, out + 0.3, w * 0.17, 1.3)


def mitre(a, b):
    dot = a[0] * b[0] + a[1] * b[1]
    return ((a[0] + b[0]) / (1.0 + dot), (a[1] + b[1]) / (1.0 + dot))


def corner_pier(C, nA, nB, w, out, z0, z1, role='trim', capital=True):
    """A pilaster folded round a building's outer corner C: nA the normal of the face before it, nB of the one after."""
    uA, uB = (-nA[1], nA[0]), (-nB[1], nB[0])
    cx, cy = C
    m = mitre(nA, nB)

    def pts(hw, o):
        return [(cx - uA[0] * hw - nA[0] * 0.3, cy - uA[1] * hw - nA[1] * 0.3), (cx - uA[0] * hw + nA[0] * o, cy - uA[1] * hw + nA[1] * o),
                (cx + m[0] * o, cy + m[1] * o), (cx + uB[0] * hw + nB[0] * o, cy + uB[1] * hw + nB[1] * o),
                (cx + uB[0] * hw - nB[0] * 0.3, cy + uB[1] * hw - nB[1] * 0.3), (cx - m[0] * 0.8, cy - m[1] * 0.8)]
    K.solid(role, pts(w / 2, out), z0, z1 - 0.6)
    K.solid(role, pts(w / 2 + 0.2, out + 0.2), z0, z0 + 0.8)
    if capital:
        K.solid(role, pts(w / 2 + 0.25, out + 0.25), z1 - 1.8, z1 + 0.04)
        for n_ in (nA, nB):
            ux_, uy_ = -n_[1], n_[0]
            for t in (-0.25, 0.25):
                K.blob('carved', cx + n_[0] * (out + 0.3) + ux_ * t * w, cy + n_[1] * (out + 0.3) + uy_ * t * w, z1 - 1.15, w * 0.17, 1.3)


# ------------------------------------------------------------------ openings, every one cut into its wall
def hood(f, u, top, hw, kind, role='trim', d=0.55):
    """A window's hood over `top`: a little cornice, with a triangular or segmental pediment on it."""
    if not kind:
        return
    f.prism(role, quad(u - hw + 0.15, top + 0.02, u + hw - 0.15, top + 0.4), -0.05, d - 0.15)
    f.prism(role, quad(u - hw, top + 0.4, u + hw, top + 0.72), -0.05, d)
    if kind == 'tri':
        f.prism(role, [(u - hw, top + 0.74), (u + hw, top + 0.74), (u, top + 0.74 + hw * 0.42)], -0.05, d - 0.08)
    elif kind == 'seg':
        rise = hw * 0.3
        R = (rise * rise + hw * hw) / (2 * rise)
        a0 = math.asin(hw / R)
        base = top + 0.74
        f.prism(role, [(u + R * math.sin(a), base - (R - rise) + R * math.cos(a)) for a in (a0 - 2 * a0 * k / 12 for k in range(13))], -0.05, d - 0.08)


def win(f, u, z, w, h, shape='rect', dep=0.9, fw=0.45, hd=None, sill=True, bars=False, role='trim', glass='glass'):
    """A window cut into its wall: the glass set back `dep`, its moulded frame standing out, a sill, a hood."""
    out = outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(glass, put(offset_outline(out, 0.08), u, z), -dep - 0.15, -dep)
    if bars:
        top = h - 0.1 if shape == 'rect' else h - 0.15
        f.prism('trim', quad(u - 0.17, z, u + 0.17, z + top), -dep - 0.04, -dep + 0.16)
        zt = z + (h if shape == 'rect' else h - w / 2) * 0.66
        f.prism('trim', quad(u - w / 2, zt - 0.17, u + w / 2, zt + 0.17), -dep - 0.05, -dep + 0.15)
    if fw:
        f.prism(role, put(band(w + 2 * fw, h + fw, w + 0.02, h + 0.01, shape), u, z), -0.05, 0.32)
    if sill:
        f.prism(role, quad(u - w / 2 - fw - 0.2, z - 0.42, u + w / 2 + fw + 0.2, z + 0.01), -0.05, 0.5)
    hood(f, u, z + h + fw, w / 2 + fw + 0.3, hd, role)


def aedicule(f, u, z, w, h, kind='tri', dep=0.9, role='trim'):
    """Michelangelo's window: cut into the wall in its frame, between two little pilasters on brackets carrying an entablature
    and a pediment."""
    win(f, u, z, w, h, dep=dep, fw=0.4, sill=False, role=role)
    hw = w / 2 + 0.4
    for s in (-1, 1):
        uu = u + s * (hw + 0.38)
        f.prism(role, quad(uu - 0.38, z - 0.2, uu + 0.38, z + h + 0.4), -0.05, 0.55)
        f.prism(role, quad(uu - 0.48, z - 1.1, uu + 0.48, z - 0.2), -0.05, 0.7)
    f.prism(role, quad(u - hw - 0.95, z - 0.36, u + hw + 0.95, z - 0.02), -0.05, 0.75)
    f.prism(role, quad(u - hw - 0.85, z + h + 0.4, u + hw + 0.85, z + h + 1.0), -0.05, 0.65)
    hood(f, u, z + h + 0.62, hw + 0.95, kind, role, d=0.8)


def portal(f, u, z, w, h, dep=2.6, leaf='bronze', kind='seg', fw=0.8, role='trim'):
    """A doorway cut deep into its wall: the bronze door set far back with its panels, the moulded frame, cornice and pediment."""
    out = outline(w, h, 'rect')
    f.holes.append(put(out, u, z))
    f.prism(leaf, put(offset_outline(out, 0.08), u, z), -dep - 0.25, -dep)
    for c in (-1, 1):
        for za, zb in ((0.08, 0.3), (0.36, 0.62), (0.68, 0.94)):
            f.prism(leaf, quad(u + c * w / 4 - w * 0.17, z + za * h, u + c * w / 4 + w * 0.17, z + zb * h), -dep - 0.05, -dep + 0.12)
    f.prism(leaf, quad(u - 0.12, z, u + 0.12, z + h), -dep - 0.05, -dep + 0.1)
    f.prism(role, put(band(w + 2 * fw, h + fw, w + 0.02, h + 0.01, 'rect'), u, z), -0.05, 0.42)
    hood(f, u, z + h + fw, w / 2 + fw + 0.45, kind, role, d=0.75)


def opening_dark(f, u, z, w, h, shape, dep, role='shade'):
    """An opening right through, its inside in shadow (an arch, the lantern's openings)."""
    out = outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(role, put(offset_outline(out, 0.08), u, z), -dep - 0.3, -dep)


def niche(f, u, z, w, h, dep=0.9, role='trim'):
    """A round-headed niche cut into the wall, its frame and its little shell-like cap."""
    out = outline(w, h, 'round')
    f.holes.append(put(out, u, z))
    f.prism('trav2', put(offset_outline(out, 0.08), u, z), -dep - 0.2, -dep)
    f.prism(role, put(band(w + 0.8, h + 0.4, w + 0.02, h + 0.01, 'round'), u, z), -0.05, 0.3)
    f.prism(role, quad(u - w / 2 - 0.5, z - 0.45, u + w / 2 + 0.5, z + 0.01), -0.05, 0.55)


# ------------------------------------------------------------------ roofs
def roll(role, p0, p1, w, h):
    """A roll (a lead seam, a ridge) from p0 to p1 (metres), w wide and standing h above the line."""
    (x0, y0, z0), (x1, y1, z1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    bm = K.bm(role)
    lo = [(x0 - px, y0 - py, z0 - 0.05), (x0 + px, y0 + py, z0 - 0.05), (x1 + px, y1 + py, z1 - 0.05), (x1 - px, y1 - py, z1 - 0.05)]
    add_prism(bm, [bm.verts.new(PL.p(x, y, z + h + 0.05)) for x, y, z in lo], [bm.verts.new(PL.p(x, y, z)) for x, y, z in lo])


def lead_gable(x0, x1, y0, y1, z0, z1, along, step=2.3, role='leadRoof'):
    """A lead roof over x0..x1, y0..y1, its ridge along x or y at z1, the eaves at z0, its rolls down both slopes."""
    if along == 'y':
        cx = (x0 + x1) / 2
        K.prism_y(role, y0, y1, [(x0 - 0.4, z0 - 0.2), (x0 - 0.4, z0), (cx, z1), (x1 + 0.4, z0), (x1 + 0.4, z0 - 0.2)])
        n = int((y1 - y0) / step)
        for k in range(1, n):
            y = y0 + (y1 - y0) * k / n
            for xe in (x0 - 0.4, x1 + 0.4):
                roll(role, (xe, y, z0), (cx, y, z1), 0.6, 0.5)
        roll(role, (cx, y0, z1), (cx, y1, z1), 0.6, 0.3)
    else:
        cy = (y0 + y1) / 2
        K.prism_x(role, x0, x1, [(y0 - 0.4, z0 - 0.2), (y0 - 0.4, z0), (cy, z1), (y1 + 0.4, z0), (y1 + 0.4, z0 - 0.2)])
        n = int((x1 - x0) / step)
        for k in range(1, n):
            x = x0 + (x1 - x0) * k / n
            for ye in (y0 - 0.4, y1 + 0.4):
                roll(role, (x, ye, z0), (x, cy, z1), 0.6, 0.5)
        roll(role, (x0, cy, z1), (x1, cy, z1), 0.6, 0.3)


def apse_roof(cx, cy, r, a0, a1, apex, z0, role='leadRoof', n=16):
    """A low lead half-cone over an apse from the angle a0 to a1 (radians), rising to the gable at `apex`, its rolls radiating."""
    ax, ay, az = apex
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    K.polygon_roof(role, pts, (ax, ay, az), z0)
    m = int(r * abs(a1 - a0) / 2.2)
    for k in range(1, m):
        a = a0 + (a1 - a0) * k / m
        ex, ey = cx + (r + 0.2) * math.cos(a), cy + (r + 0.2) * math.sin(a)
        roll(role, (ex, ey, z0 - 0.05), (ex + (ax - ex) * 0.94, ey + (ay - ey) * 0.94, z0 + (az - z0) * 0.94), 0.6, 0.5)


def hip_courses(role, x0, y0, x1, y1, z, rise, over=0.6, courses=6, lip=0.16, ridge=None, tf=None):
    """A hipped roof of Roman tiles in courses: each course a frustum stepping in, its lower edge standing proud; its ridge.
    tf turns the roof's own (x, y) into the ground's, for a block set at an angle."""
    T = tf or (lambda px, py: (px, py))
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    hx, hy = (xb - xa) / 2, (yb - ya) / 2
    m = min(hx, hy)
    courses = max(courses, int(m / 1.1))                    # a course of tiles every metre or so
    bm = K.bm(role)
    for c in range(courses):
        t0, t1 = c / courses, (c + 1) / courses
        a0, a1 = m * t0, m * t1 - 0.03
        lo = [(cx - hx + a0, cy - hy + a0), (cx + hx - a0, cy - hy + a0), (cx + hx - a0, cy + hy - a0), (cx - hx + a0, cy + hy - a0)]
        hi = [(cx - hx + a1, cy - hy + a1), (cx + hx - a1, cy - hy + a1), (cx + hx - a1, cy + hy - a1), (cx - hx + a1, cy + hy - a1)]
        za, zb = z + rise * t0, z + rise * t1
        ring_lo = [bm.verts.new(PL.p(*T(px, py), za - lip * 0.5)) for px, py in lo]
        ring_lip = [bm.verts.new(PL.p(*T(px, py), za + lip)) for px, py in lo]
        ring_hi = [bm.verts.new(PL.p(*T(px, py), zb)) for px, py in hi]
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((ring_lo[k], ring_lo[j], ring_lip[j], ring_lip[k]))
            bm.faces.new((ring_lip[k], ring_lip[j], ring_hi[j], ring_hi[k]))
        bm.faces.new(list(reversed(ring_lo)))
        bm.faces.new(ring_hi)
    rr = ridge or role
    for px, py in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)):      # the hips' rolls of ridge tiles
        ex, ey = cx + math.copysign(hx - m, px - cx), cy + math.copysign(hy - m, py - cy)
        roll(rr, (*T(px, py), z + lip), (*T(ex, ey), z + rise), 0.42, 0.26)
    rx, ry = max(hx - m, 0.0) + 0.3, max(hy - m, 0.0) + 0.3     # the ridge between the hips
    K.solid(rr, [T(cx + dx, cy + dy) for dx, dy in ((-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry))], z + rise - 0.08, z + rise + 0.3)


# ------------------------------------------------------------------ the levels of the giant order (metres above the square)
PZ = 3.0          # the portico's floor, up the steps
ZB = 5.0          # the giant order's foot
ZC = 31.0         # the capitals' top
ZE = 36.5         # the entablature's top
ZA = 44.0         # the attic's top
ZT = 45.5         # the attic cornice's top
FY, FYC, FX, PX = 14.0, 11.6, 57.5, 16.8     # the front's face, its central part's face, its half width, the central part's half width
DY = 122.0                                    # the great dome's middle (on x = 0)

PLINTH = [(-0.4, -0.3), (1.0, -0.3), (1.0, 1.3), (0.78, 1.55), (0.78, ZB - 0.6), (1.05, ZB - 0.35), (1.05, ZB), (-0.4, ZB)]
ENTAB = [(-0.4, ZC), (0.55, ZC), (0.55, ZC + 0.8), (0.72, ZC + 0.88), (0.72, ZC + 1.65), (0.48, ZC + 1.7), (0.48, ZC + 3.25),
         (0.8, ZC + 3.3), (0.8, ZC + 3.62), (1.35, ZC + 3.92), (1.35, ZC + 4.42), (2.05, ZC + 4.62), (2.05, ZE), (-0.4, ZE)]
ATTIC_CORNICE = [(-0.4, ZA - 0.4), (0.45, ZA - 0.4), (0.45, ZA), (0.95, ZA + 0.3), (0.95, ZA + 0.85), (1.45, ZA + 1.05), (1.45, ZT), (-0.4, ZT)]


def body_bay(f, u, bw, k, upper=True):
    """One of Michelangelo's bays: an aedicule window below, a framed window over it, an attic window."""
    if bw >= 7.5:
        aedicule(f, u, 8.2, 3.0, 6.2, 'tri' if k % 2 == 0 else 'seg')
        win(f, u, 19.8, 2.8, 3.8, fw=0.42, hd='cornice')
    else:
        niche(f, u, 9.0, 2.4, 5.4)
        win(f, u, 19.8, 2.4, 3.4, fw=0.4, hd='cornice')
    if upper:
        win(f, u, 38.9, 2.4, 2.9, fw=0.38, sill=True)


# ------------------------------------------------------------------ the front
def facade():
    K.box('trav', -FX + 0.1, FY + 2.9, FX - 0.1, 27.0, -0.3, ZA - 0.1)                      # the portico's mass behind the front wall
    K.box('trav2', -FX - 0.4, -2.0, FX + 0.4, FY + 3.0, -0.3, PZ)                          # the terrace up the steps
    for i in range(7):                                                                      # the steps down to the square
        hw = 46.0 - 0.04 * i
        K.box('trav2', -hw, -14.0 + 1.6 * i, hw, -1.9, -0.3, 0.4 * (i + 1) - 0.2)
    fl = Face(-FX, FY, -PX + 0.4, FY)
    fr = Face(PX - 0.4, FY, FX, FY)
    fc = Face(-PX, FYC, PX, FYC)
    sl = Face(-FX, 27.0, -FX, FY + 3.05)                    # the side returns start behind the front wall's end: no face on another
    sr = Face(FX, FY + 3.05, FX, 27.0)

    def at(x):
        """The face of the front at x, and x's u on it."""
        if abs(x) < PX:
            return fc, x + PX
        return (fl, x + FX) if x < 0 else (fr, x - PX + 0.4)

    # the giant order: columns on the central part and beside it, pilasters, piers at the corners
    for x in (-34.0, -25.0, -15.0, -6.0, 6.0, 15.0, 25.0, 34.0):
        f, u = at(x)
        pilaster(f, u, PZ, ZC, w=3.0, out=0.35, capital=False)
        cx, cy = f.xy(u, 1.05)
        K.box('trav2', cx - 1.85, cy - 1.85, cx + 1.85, cy + 1.85, PZ - 0.1, ZB + 0.04)
        K.box('trim', cx - 2.0, cy - 2.0, cx + 2.0, cy + 2.0, ZB - 0.45, ZB + 0.05)
        column(cx, cy, ZB, ZC, 1.35, 'corinthian', segs=18)
    for x in (-43.0, 43.0):
        f, u = at(x)
        pilaster(f, u, PZ, ZC, w=3.0, out=0.7)
    for C, nA, nB in (((-FX, FY), (-1.0, 0.0), (0.0, -1.0)), ((FX, FY), (0.0, -1.0), (1.0, 0.0)),
                      ((-FX, 27.0), (0.0, 1.0), (-1.0, 0.0)), ((FX, 27.0), (1.0, 0.0), (0.0, 1.0))):
        corner_pier(C, nA, nB, 3.2, 0.7, PZ, ZC)
    for C, nA, nB in (((-PX, FYC), (-1.0, 0.0), (0.0, -1.0)), ((PX, FYC), (0.0, -1.0), (1.0, 0.0))):
        corner_pier(C, nA, nB, 2.4, 0.35, PZ, ZC, capital=False)

    # the five portals into the portico, the Benediction Loggia and the loggia windows over the doors
    portal(fc, PX, PZ, 6.0, 12.3, dep=4.4, kind='cornice', fw=0.85)
    for x, kind in ((-10.5, 'tri'), (10.5, 'tri'), (-20.3, 'seg'), (20.3, 'seg')):
        f, u = at(x)
        portal(f, u, PZ, 4.3, 10.8, dep=4.4 if f is fc else 2.6, kind=kind)
        win(f, u, 19.3, 3.8, 6.6, dep=1.2, fw=0.5, hd='seg' if kind == 'tri' else 'tri', bars=True)
    win(fc, PX, 17.9, 6.0, 10.2, 'round', dep=2.8, fw=0.85, sill=False, bars=True)
    for s in (-1, 1):                                                                       # the Benediction Loggia's columns
        cx, cy = fc.xy(PX + s * 3.9, 0.5)
        column(cx, cy, 17.9, 26.8, 0.5, 'corinthian', segs=10)
    fc.prism('trim', quad(PX - 4.6, 26.8, PX + 4.6, 27.6), -0.05, 1.1)
    # its balcony on brackets, with its balustrade
    fc.prism('trim', quad(PX - 4.4, 17.2, PX + 4.4, 17.85), -0.1, 2.5)
    for t in (-3.6, -1.2, 1.2, 3.6):
        fc.prism('carved', [(PX + t - 0.35, 15.9), (PX + t + 0.35, 15.9), (PX + t + 0.35, 17.2), (PX + t - 0.35, 17.2)], -0.1, 1.6)
    fc.prism('trim', quad(PX - 4.3, 18.85, PX + 4.3, 19.2), 1.95, 2.45)
    for k in range(13):
        fc.prism('trim', quad(PX - 3.9 + 0.65 * k - 0.13, 17.85, PX - 3.9 + 0.65 * k + 0.13, 18.85), 2.05, 2.3)
    # the bays beside them: windows below, a mezzanine, the loggia windows
    for x, kind in ((-29.5, 'tri'), (-38.5, 'seg'), (29.5, 'tri'), (38.5, 'seg')):
        f, u = at(x)
        win(f, u, 6.4, 3.2, 5.6, fw=0.45, hd='seg' if kind == 'tri' else 'tri')
        win(f, u, 14.6, 2.6, 2.2, fw=0.35, sill=False)
        win(f, u, 19.3, 3.4, 6.4, dep=1.1, fw=0.45, hd=kind, bars=True)
    # the end bays: the arches through, a window, the clocks in the attic
    for s in (-1, 1):
        f, u = at(s * 50.2)
        opening_dark(f, u, PZ, 7.2, 14.2, 'round', 2.4)
        f.prism('trim', put(band(8.8, 15.0, 7.22, 14.21, 'round'), u, PZ), -0.05, 0.4)
        f.prism('carved', quad(u - 0.7, PZ + 12.9, u + 0.7, PZ + 15.4), -0.05, 0.75)          # the keystone
        win(f, u, 20.2, 3.4, 6.2, fw=0.45, hd='seg')
        f.holes.append(circle(2.55, 28, u, 39.6))
        f.prism('dial', circle(2.62, 28, u, 39.6), -0.6, -0.4)
        plate(K.bm('trim'), f.F, circle(3.4, 28, u, 39.6), [circle(2.58, 28, u, 39.6)], -0.05, 0.5)
        for k in range(12):
            a = 2 * math.pi * k / 12
            f.blob('gilt', u + 2.15 * math.cos(a), 39.6 + 2.15 * math.sin(a), -0.35, 0.2)
        strip(f, 'gilt', (u, 39.6), (u + 1.2 * math.cos(1.0), 39.6 + 1.2 * math.sin(1.0)), 0.3, -0.42, -0.25)
        strip(f, 'gilt', (u, 39.6), (u - 0.2, 39.6 + 2.0), 0.22, -0.4, -0.22)
        f.prism('trim', [(u - 3.8, ZT - 0.05), (u + 3.8, ZT - 0.05), (u + 3.8, ZT + 0.5)] +
                [(u + 3.8 * math.cos(math.pi * k / 10), ZT + 0.5 + 1.9 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(u - 3.8, ZT + 0.5)],
                -0.3, 1.0)                                                                  # the clock's crown over the cornice
        f.blob('carved', u, ZT + 2.7, 0.4, 0.75, 1.3)
    # the attic: its windows between the pilasters over every column
    for x in (-38.5, -29.5, -20.3, 20.3, 29.5, 38.5):
        f, u = at(x)
        win(f, u, 39.2, 2.6, 2.9, fw=0.38)
    for x in (-34.0, -25.0, -15.0, -6.0, 6.0, 15.0, 25.0, 34.0, -43.0, 43.0):
        f, u = at(x)
        f.prism('trim', quad(u - 1.3, ZE, u + 1.3, ZA), -0.1, 0.45 if abs(x) >= PX else 0.4)
    # the side returns: a window over another, the attic window
    for f, u in ((sl, 27.0 - 21.0), (sr, 21.0 - FY - 3.05)):
        win(f, u, 6.4, 3.0, 5.6, fw=0.45, hd='seg')
        win(f, u, 19.3, 3.2, 6.4, fw=0.45, hd='tri')
        win(f, u, 39.2, 2.6, 2.9, fw=0.38)
        f.build('trav', quad(0.0, -0.3, f.L, ZA - 0.05), 1.6)
    fl.build('trav', quad(0.0, -0.3, fl.L, ZA - 0.05), 3.0)
    fr.build('trav', quad(0.0, -0.3, fr.L, ZA - 0.05), 3.0)
    fc.build('trav', quad(0.0, -0.3, fc.L, ZA), 5.4)
    # the mouldings run along the whole front: plinth, entablature, attic cornice; the entablature breaking forward over each column
    line = [(-FX, 27.2), (-FX, FY), (-PX, FY), (-PX, FYC), (PX, FYC), (PX, FY), (FX, FY), (FX, 27.2)]
    sweep('trim', line, [(-0.4, -0.3), (1.0, -0.3), (1.0, PZ + 0.6), (0.78, PZ + 0.85), (0.78, ZB - 0.6), (1.05, ZB - 0.35), (1.05, ZB), (-0.4, ZB)])
    sweep('trim', line, ENTAB)
    sweep('trim', line, ATTIC_CORNICE)
    for x in (-34.0, -25.0, -15.0, -6.0, 6.0, 15.0, 25.0, 34.0):
        f, u = at(x)
        f.run('trim', [(-0.3, ZC + 0.04), (2.55, ZC + 0.04), (2.55, ZC + 1.7), (2.3, ZC + 1.75), (2.3, ZC + 3.3), (2.6, ZC + 3.35), (3.3, ZC + 3.95),
                       (3.3, ZC + 4.45), (3.75, ZC + 4.65), (3.75, ZE + 0.06), (-0.3, ZE + 0.06)], u - 1.95, u + 1.95)
        f.run('trim', [(-0.3, ZA - 0.36), (0.95, ZA - 0.36), (1.4, ZA + 0.3), (1.4, ZA + 0.85), (1.9, ZA + 1.05), (1.9, ZT + 0.05), (-0.3, ZT + 0.05)],
              u - 1.6, u + 1.6)
    # the pediment over the central part, the papal arms in it
    fc.prism('trim', [(0.4, ZE + 0.02), (fc.L - 0.4, ZE + 0.02), (PX, ZE + 6.3)], -0.2, 1.2)
    strip(fc, 'trim', (-0.9, ZE + 0.5), (PX, ZE + 7.25), 1.1, -0.2, 2.45)
    strip(fc, 'trim', (fc.L + 0.9, ZE + 0.5), (PX, ZE + 7.25), 1.1, -0.2, 2.4)
    fc.blob('carved', PX, ZE + 2.6, 1.4, 1.35, 1.25)
    fc.blob('gilt', PX, ZE + 4.3, 1.5, 0.6, 1.4)
    for s in (-1, 1):
        fc.blob('carved', PX + s * 2.1, ZE + 2.2, 1.3, 0.8, 1.2)
    # the balustrade along the attic and the thirteen statues on it
    bal = [(-44.0, FY), (-PX, FY), (-PX, FYC), (PX, FYC), (PX, FY), (44.0, FY)]
    sweep('trim', bal, [(0.1, ZT - 0.05), (1.4, ZT - 0.05), (1.4, ZT + 0.35), (0.1, ZT + 0.35)])
    sweep('trim', bal, [(0.05, ZT + 1.55), (1.45, ZT + 1.55), (1.45, ZT + 1.9), (0.05, ZT + 1.9)])
    cl = offset_line(bal, 0.75, False)
    for (ax, ay), (bx, by) in zip(cl, cl[1:]):
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(L / 0.8))
        for k in range(n + 1):
            t = k / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            K.box('trim', x - 0.18, y - 0.18, x + 0.18, y + 0.18, ZT + 0.3, ZT + 1.6)
    for k in range(13):
        x = -42.0 + 7.0 * k
        y = (FYC if abs(x) < PX else FY) - 0.75
        K.box('trim', x - 0.85, y - 0.85, x + 0.85, y + 0.85, ZT - 0.05, ZT + 2.3)
        statue(x, y, ZT + 2.3, 5.7, -math.pi / 2)


# ------------------------------------------------------------------ the nave and Michelangelo's body
def apse_pts(cx, cy, r, a0, a1, n=6):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


BODY = ([(42.0, 26.5), (42.0, 76.0), (48.0, 82.0)] + apse_pts(48.0, DY, 20.0, -90, 90) + [(48.0, 158.0), (38.0, 168.0)]
        + apse_pts(0.0, 168.0, 20.0, 0, 180) + [(-38.0, 168.0), (-48.0, 158.0)] + apse_pts(-48.0, DY, 20.0, 90, 270)
        + [(-48.0, 82.0), (-42.0, 76.0), (-42.0, 26.5)])


def body():
    n = len(BODY)
    dirs = []
    for k in range(n - 1):
        (x0, y0), (x1, y1) = BODY[k], BODY[k + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        dirs.append(((x1 - x0) / L, (y1 - y0) / L))
    bay = 0
    for k in range(n - 1):
        (x0, y0), (x1, y1) = BODY[k], BODY[k + 1]
        f = Face(x0, y0, x1, y1)
        nb = max(1, round(f.L / 10.4))
        for i in range(1, nb):
            pilaster(f, f.L * i / nb, ZB, ZC, w=3.0, out=0.6)
            f.prism('trim', quad(f.L * i / nb - 1.25, ZE, f.L * i / nb + 1.25, ZA), -0.1, 0.35)
        if f.seen():
            for i in range(nb):
                u = f.L * (i + 0.5) / nb
                if f.L < 6.0:
                    continue
                body_bay(f, u, f.L / nb - (1.7 if nb == 1 else 0.0), bay)
                bay += 1
        f.build('trav', quad(0.0, -0.3, f.L, ZA), 1.8)
    for k in range(1, n - 1):                                                               # piers folded round the outer corners
        a, b = dirs[k - 1], dirs[k]
        if a[0] * b[1] - a[1] * b[0] > 0.01:
            nA, nB = (a[1], -a[0]), (b[1], -b[0])
            corner_pier(BODY[k], nA, nB, 3.4, 0.6, ZB, ZC)
            m = mitre(nA, nB)
            cx, cy = BODY[k]
            uA, uB = (-nA[1], nA[0]), (-nB[1], nB[0])
            K.solid('trim', [(cx - uA[0] * 1.2 - nA[0] * 0.3, cy - uA[1] * 1.2 - nA[1] * 0.3), (cx - uA[0] * 1.2 + nA[0] * 0.35, cy - uA[1] * 1.2 + nA[1] * 0.35),
                             (cx + m[0] * 0.35, cy + m[1] * 0.35), (cx + uB[0] * 1.2 + nB[0] * 0.35, cy + uB[1] * 1.2 + nB[1] * 0.35),
                             (cx + uB[0] * 1.2 - nB[0] * 0.3, cy + uB[1] * 1.2 - nB[1] * 0.3), (cx - m[0] * 0.8, cy - m[1] * 0.8)], ZE - 0.02, ZA - 0.02)
    sweep('trim', BODY, PLINTH)
    sweep('trim', BODY, ENTAB)
    sweep('trim', BODY, ATTIC_CORNICE)
    K.solid('roofTer', BODY, 43.0, 45.25)
    # the roofs: the nave's and the arms' lead gables, the apses' half-cones
    lead_gable(-15.6, 15.6, 26.8, 96.0, 45.15, 53.0, 'y')
    lead_gable(-49.0, -26.0, 104.0, 140.0, 45.15, 53.6, 'x')
    lead_gable(26.0, 49.0, 104.0, 140.0, 45.15, 53.6, 'x')
    lead_gable(-18.0, 18.0, 148.0, 168.6, 45.15, 53.6, 'y')
    apse_roof(-48.0, DY, 19.2, math.radians(90), math.radians(270), (-48.6, DY, 53.4), 45.15)
    apse_roof(48.0, DY, 19.2, math.radians(-90), math.radians(90), (48.6, DY, 53.4), 45.15)
    apse_roof(0.0, 168.0, 19.2, 0.0, math.pi, (0.0, 168.6, 53.4), 45.15)
    # the nave's side walls carry their chapels' little domes
    for x in (-29.0, 29.0):
        for y in (37.0, 52.0, 67.0):
            chapel_dome(x, y)


def chapel_dome(cx, cy, r=4.6):
    """One of the side chapels' little domes: its octagonal drum with a window in each face, the cornice, the ribbed lead dome
    and its lantern."""
    z0, z1 = 45.1, 48.6
    vs = [(cx + r / math.cos(math.pi / 8) * math.cos(math.pi * (2 * k + 1) / 8), cy + r / math.cos(math.pi / 8) * math.sin(math.pi * (2 * k + 1) / 8))
          for k in range(8)]
    for k in range(8):
        f = Face(*vs[k], *vs[(k + 1) % 8])
        if f.seen():
            win(f, f.L / 2, z0 + 0.8, 1.2, 2.0, 'round', dep=0.5, fw=0.25, sill=False)
        f.build('trav', quad(0.0, z0 - 0.2, f.L, z1), 0.8)
    sweep('trim', vs, [(-0.3, z1 - 0.3), (0.5, z1 - 0.3), (0.5, z1 + 0.1), (-0.3, z1 + 0.1)], closed=True)
    prof = [((r - 0.25) * math.cos(math.pi / 2 * k / 7 * 0.86), z1 + 0.05 + 3.4 * math.sin(math.pi / 2 * k / 7 * 0.86)) for k in range(8)]
    lathe_bm(K.bm('lead'), prof, cx, cy, 24)
    for k in range(8):
        a = math.pi * (2 * k + 1) / 8
        pts = [(cx + (rr + 0.12) * math.cos(a), cy + (rr + 0.12) * math.sin(a), zz) for rr, zz in prof]
        for p0, p1 in zip(pts, pts[1:]):
            roll('trim', p0, p1, 0.36, 0.18)
    top = prof[-1][1]
    lathe_bm(K.bm('trim'), [(1.0, top - 0.3), (1.0, top + 1.5), (1.25, top + 1.6), (1.25, top + 1.85), (0.3, top + 2.5), (0.12, top + 2.9)], cx, cy, 8)
    K.blob('trim', cx, cy, top + 3.05, 0.28)


# ------------------------------------------------------------------ the domes
def dome_group(cx, cy, z0, R, n, k, tiers, name):
    """A dome on its drum: the stepped podium, the drum's buttresses with their paired columns and the pedimented windows
    between them, the entablature breaking out over the columns, the attic with its pedestals and festoons; the dome of lead
    coursed between its stone ribs, with its tiers of lucarnes; the lantern with its columns and openings, its ribbed cupola and
    candelabra, the gilt ball and the cross. R is the drum's apothem, n its bays, k the scale of its heights and details."""
    kd = max(k, 0.55)
    Rc = R / math.cos(math.pi / n)
    vs = [(cx + Rc * math.cos(2 * math.pi * i / n), cy + Rc * math.sin(2 * math.pi * i / n)) for i in range(n)]
    lathe_bm(K.bm('trav2'), [(R + 8.0 * k, z0 - 0.3), (R + 8.0 * k, z0 + 2.6 * k), (R + 6.6 * k, z0 + 2.6 * k), (R + 6.6 * k, z0 + 5.4 * k),
                             (R + 5.4 * k, z0 + 5.4 * k), (R + 5.4 * k, z0 + 7.5 * k), (R - 2.0, z0 + 7.5 * k)], cx, cy, 64)
    zd0 = z0 + 7.5 * k
    zd1 = zd0 + 18.5 * k
    # the buttresses and their paired columns
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s_ = math.cos(a), math.sin(a)
        tx, ty = -s_, c
        hw = 2.3 * k + 0.2

        def P(rr, t):
            return (cx + c * rr + tx * t, cy + s_ * rr + ty * t)
        K.solid('trav', [P(R - 1.5, -hw), P(R + 3.2 * k, -hw), P(R + 3.2 * k, hw), P(R - 1.5, hw)], zd0 - 0.1, zd1 + 0.05)
        K.solid('trim', [P(R - 1.0, -hw - 0.25), P(R + 4.4 * k + 0.4, -hw - 0.25), P(R + 4.4 * k + 0.4, hw + 0.25), P(R - 1.0, hw + 0.25)],
                zd0 - 0.12, zd0 + 1.4 * k)
        for t in (-1.25 * k - 0.1, 1.25 * k + 0.1):
            x, y = P(R + 3.2 * k + max(0.95 * k, 0.45) * 0.9, t)
            column(x, y, zd0 + 1.4 * k, zd1, max(0.95 * k, 0.45), 'corinthian', segs=12 if k > 0.6 else 8)
        K.solid('trim', [P(R - 1.0, -hw - 0.35), P(R + 4.9 * k + 0.5, -hw - 0.35), P(R + 4.9 * k + 0.5, hw + 0.35), P(R - 1.0, hw + 0.35)],
                zd1 + 0.03, zd1 + 2.4 * k + 0.05)
        K.solid('trim', [P(R - 1.0, -hw - 0.5), P(R + 5.5 * k + 0.6, -hw - 0.5), P(R + 5.5 * k + 0.6, hw + 0.5), P(R - 1.0, hw + 0.5)],
                zd1 + 2.4 * k + 0.03, zd1 + 3.5 * k + 0.08)
    # the drum's walls with their windows under pediments
    for i in range(n):
        f = Face(*vs[i], *vs[(i + 1) % n])
        if f.seen():
            win(f, f.L / 2, zd0 + 3.0 * k, 4.0 * kd, 8.6 * k, dep=1.0 * kd, fw=0.5 * kd, hd='tri' if i % 2 else 'seg', bars=k > 0.6)
        f.build('trav', quad(0.0, zd0 - 0.2, f.L, zd1 + 0.1), 1.6 * kd)
    ze = zd1 + 3.5 * k
    sweep('trim', vs, [(-0.6, zd1), (0.6 * k, zd1), (0.6 * k, zd1 + 1.2 * k), (0.75 * k, zd1 + 1.3 * k), (0.75 * k, zd1 + 2.2 * k), (1.4 * k, zd1 + 2.6 * k),
                       (1.8 * k, zd1 + 3.0 * k), (1.8 * k, ze), (-0.6, ze)], closed=True)
    # the attic: a panel sunk in each face, a pedestal over each buttress, festoons
    za1 = ze + 6.0 * k
    Ra = R - 0.5 * k
    vsa = [(cx + Ra / math.cos(math.pi / n) * math.cos(2 * math.pi * i / n), cy + Ra / math.cos(math.pi / n) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        f = Face(*vsa[i], *vsa[(i + 1) % n])
        if f.seen():
            pw = f.L * 0.5
            f.holes.append(quad(f.L / 2 - pw / 2, ze + 1.4 * k, f.L / 2 + pw / 2, ze + 4.4 * k))
            f.prism('trav2', quad(f.L / 2 - pw / 2 - 0.1, ze + 1.3 * k, f.L / 2 + pw / 2 + 0.1, ze + 4.5 * k), -0.6 * kd - 0.2, -0.6 * kd)
            for j in range(7):
                t = j / 6
                f.blob('carved', f.L * (0.2 + 0.6 * t), ze + 4.9 * k - 1.0 * k * math.sin(math.pi * t), 0.3, 0.42 * kd, 0.8)
        f.build('trav', quad(0.0, ze - 0.1, f.L, za1), 1.2 * kd)
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s_ = math.cos(a), math.sin(a)
        tx, ty = -s_, c
        hw = 2.1 * k + 0.2
        K.solid('trav', [(cx + c * rr + tx * t, cy + s_ * rr + ty * t) for rr, t in ((Ra - 1.0, -hw), (R + 2.6 * k, -hw), (R + 2.6 * k, hw), (Ra - 1.0, hw))],
                ze - 0.05, za1 + 0.05)
    sweep('trim', vsa, [(-0.6, za1 - 0.7 * k), (0.5 * k, za1 - 0.7 * k), (1.2 * k, za1 - 0.2 * k), (1.2 * k, za1 + 0.45 * k), (-0.6, za1 + 0.45 * k)], closed=True)
    # the dome: lead in courses between the ribs
    zb = za1 + 0.3 * k
    RD = Ra - 0.4 * k
    H = 1.28 * RD
    rl = 0.23 * RD
    th_t = math.acos(rl / RD)
    N = max(10, int(26 * k))
    prof = [(RD - 1.0, zb - 0.6)]
    for j in range(N):
        t0, t1 = th_t * j / N, th_t * (j + 1) / N
        prof.append((RD * math.cos(t0) + 0.3 * kd, zb + H * math.sin(t0) - 0.05))
        prof.append((RD * math.cos(t1), zb + H * math.sin(t1)))
    prof.append((rl - 0.6, zb + H * math.sin(th_t)))
    lathe(name, ROLES['lead'], [(r_ * S, (z_ - 0.0) * S) for r_, z_ in prof], PL.p(cx, cy, 0.0), segs=96 if k > 0.6 else 48)
    smooth_prof = [(RD * math.cos(th_t * j / 24), zb + H * math.sin(th_t * j / 24)) for j in range(25)]
    rw, rp = max(2.6 * k, 1.1), max(0.9 * k, 0.5)
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s_ = math.cos(a), math.sin(a)
        tx, ty = -s_, c
        bm = K.bm('trim')
        secs = []
        for rr, zz in smooth_prof:
            sec = [(rr - 0.5, -rw / 2), (rr + rp + 0.3 * kd, -rw / 2), (rr + rp + 0.3 * kd, rw / 2), (rr - 0.5, rw / 2)]
            secs.append([bm.verts.new(PL.p(cx + c * q + tx * t, cy + s_ * q + ty * t, zz)) for q, t in sec])
        for sa, sb in zip(secs, secs[1:]):
            for j in range(4):
                jj = (j + 1) % 4
                bm.faces.new((sa[j], sa[jj], sb[jj], sb[j]))
        bm.faces.new(secs[0])
        bm.faces.new(list(reversed(secs[-1])))
    # the lucarnes, every one a little dormer with its window cut in
    for th, W, Hh, shape, p in tiers:
        rd, zc = RD * math.cos(th), zb + H * math.sin(th)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            c, s_ = math.cos(a), math.sin(a)
            if c * VIEW[0] + s_ * VIEW[1] > 0.45:
                continue
            px, py = cx + c * (rd + p), cy + s_ * (rd + p)
            f = Face(px + s_ * W / 2, py - c * W / 2, px - s_ * W / 2, py + c * W / 2)
            hz = Hh + W / 2
            if shape == 'tri':
                body_out = [(-W / 2, 0.0), (W / 2, 0.0), (W / 2, Hh), (0.0, Hh + W * 0.32), (-W / 2, Hh)]
            else:
                body_out = outline(W, hz, 'round')
            z0w = zc - Hh * 0.35
            f.prism('lead', put([(uu * 0.97, zz * 0.98) for uu, zz in body_out], W / 2, z0w), -(p + 3.0 * kd), -0.85 * kd)
            ww, wh = W * 0.52, Hh * 0.62
            f.holes.append(put(outline(ww, wh, 'round' if shape != 'tri' else 'rect'), W / 2, z0w + Hh * 0.18))
            f.prism('glass', put(offset_outline(outline(ww, wh, 'round' if shape != 'tri' else 'rect'), 0.06), W / 2, z0w + Hh * 0.18), -0.95 * kd, -0.8 * kd)
            f.build('trim', put(body_out, W / 2, z0w), 0.9 * kd)
            if shape == 'tri':
                f.prism('trim', [(-0.25, z0w + Hh - 0.05), (W + 0.25, z0w + Hh - 0.05), (W / 2, z0w + Hh + W * 0.38)], -0.3, 0.3)
            else:
                f.prism('trim', put(band(W + 0.4, hz + 0.2, W - 0.02, hz - 0.01, 'round'), W / 2, z0w), -0.3, 0.25)
    # the lantern
    zt = zb + H * math.sin(th_t)
    RL = 0.78 * rl
    nl = 8
    lathe_bm(K.bm('trim'), [(rl + 0.4 * kd, zt - 0.9 * k), (rl + 0.4 * kd, zt + 0.5 * k), (RL + 0.5, zt + 0.5 * k)], cx, cy, 32)
    RLc = RL / math.cos(math.pi / nl)
    lv = [(cx + RLc * math.cos(2 * math.pi * i / nl), cy + RLc * math.sin(2 * math.pi * i / nl)) for i in range(nl)]
    zl1 = zt + 9.0 * k
    lathe_bm(K.bm('shade'), [(RL - 0.9 * kd, zt), (RL - 0.9 * kd, zl1)], cx, cy, 16)
    for i in range(nl):
        f = Face(*lv[i], *lv[(i + 1) % nl])
        if f.seen():
            opening_dark(f, f.L / 2, zt + 1.4 * k, f.L * 0.42, 5.6 * k, 'round', 0.5 * kd, role='shade')
            f.prism('trim', put(band(f.L * 0.42 + 0.5 * kd, 5.6 * k + 0.25 * kd, f.L * 0.42 + 0.02, 5.6 * k + 0.01, 'round'), f.L / 2, zt + 1.4 * k), -0.05, 0.2 * kd)
        f.build('trav', quad(0.0, zt + 0.4 * k, f.L, zl1), 0.7 * kd)
    for i in range(nl):
        a = 2 * math.pi * i / nl
        c, s_ = math.cos(a), math.sin(a)
        for t in (-0.55 * k, 0.55 * k):
            x, y = cx + c * (RLc + 0.45 * kd) - s_ * t, cy + s_ * (RLc + 0.45 * kd) + c * t
            column(x, y, zt + 0.5 * k, zl1, max(0.32 * k, 0.28), 'corinthian', segs=8, plinth=False)
    sweep('trim', lv, [(-0.5, zl1), (0.9 * kd, zl1), (0.9 * kd, zl1 + 0.6 * k), (1.4 * kd, zl1 + 0.9 * k), (1.4 * kd, zl1 + 1.3 * k), (-0.5, zl1 + 1.3 * k)], closed=True)
    zc0 = zl1 + 1.3 * k
    lathe_bm(K.bm('trav'), [(RL + 0.2, zc0 - 0.1), (RL + 0.2, zc0 + 1.0 * k), (RL - 0.2, zc0 + 1.0 * k)], cx, cy, 24)
    zc1 = zc0 + 1.0 * k
    cup = [(RL * (1.0 - 0.75 * (j / 8) ** 1.4) + 0.3 * kd * (1 - j / 8) * (j % 2), zc1 + 4.4 * k * j / 8) for j in range(9)]
    lathe_bm(K.bm('lead'), [(RL - 0.3, zc1 - 0.1)] + cup + [(0.8 * kd * 0.6, zc1 + 4.6 * k)], cx, cy, 24)
    for i in range(nl):
        a = 2 * math.pi * (i + 0.5) / nl
        c, s_ = math.cos(a), math.sin(a)
        pts = [(cx + c * (rr + 0.1), cy + s_ * (rr + 0.1), zz) for rr, zz in cup]
        for p0, p1 in zip(pts, pts[1:]):
            roll('trim', p0, p1, 0.45 * kd, 0.3 * kd)
        x, y = cx + c * (RL + 0.55 * kd), cy + s_ * (RL + 0.55 * kd)
        K.box('trim', x - 0.3 * kd, y - 0.3 * kd, x + 0.3 * kd, y + 0.3 * kd, zc0 - 0.1, zc0 + 1.6 * k)
        K.blob('trim', x, y, zc0 + 1.6 * k + 0.35 * kd, 0.4 * kd, 1.6)
    zn = zc1 + 4.6 * k
    lathe_bm(K.bm('trim'), [(0.75 * kd, zn - 0.2), (0.55 * kd, zn + 1.0 * k), (0.8 * kd, zn + 1.1 * k), (0.4 * kd, zn + 1.4 * k)], cx, cy, 12)
    zball = zn + 1.4 * k + 1.2 * kd
    lathe_bm(sm('gilt'), [(1.25 * kd * math.sin(math.pi * j / 10) + 0.01, zball - 1.25 * kd * math.cos(math.pi * j / 10)) for j in range(11)], cx, cy, 16)
    ct = max(0.5 * k, 0.32)
    K.box('gilt', cx - ct / 2, cy - ct / 2, cx + ct / 2, cy + ct / 2, zball + 1.0 * kd, zball + 1.2 * kd + 4.2 * k)
    K.box('gilt', cx - ct / 2, cy - 1.3 * kd, cx + ct / 2, cy + 1.3 * kd, zball + 3.4 * k, zball + 3.4 * k + ct)


# ------------------------------------------------------------------ Bernini's colonnade and the square
A, B, YO = 80.0, 58.0, -96.0                  # the oval's half axes inside the colonnade, and its middle
ARMS = ((math.radians(128.0), math.radians(236.0)), (math.radians(-56.0), math.radians(52.0)))


def ept(phi, d=0.0):
    """A point on the oval at the angle phi, d metres out along its normal; and the normal."""
    c, s_ = math.cos(phi), math.sin(phi)
    nx, ny = c / A, s_ / B
    L = math.hypot(nx, ny)
    nx, ny = nx / L, ny / L
    return (A * c + nx * d, YO + B * s_ + ny * d), (nx, ny)


def arm_line(p0, p1, n=90):
    return [ept(p0 + (p1 - p0) * k / n)[0] for k in range(n + 1)]


def arc_params(p0, p1, spacing, d, margin):
    """Angles along an arm spaced `spacing` metres apart at d out, `margin` metres clear of each end."""
    fine = [p0 + (p1 - p0) * k / 2000 for k in range(2001)]
    pts = [ept(p, d)[0] for p in fine]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    L = cum[-1] - 2 * margin
    m = max(1, round(L / spacing))
    out, j = [], 0
    for i in range(m + 1):
        s = margin + L * i / m
        while cum[j + 1] < s:
            j += 1
        t = (s - cum[j]) / (cum[j + 1] - cum[j])
        out.append(fine[j] + (fine[j + 1] - fine[j]) * t)
    return out


ROWS = (1.6, 6.0, 10.4, 14.8)
COL_ENT = [(-0.9, 13.5), (16.9, 13.5), (16.9, 14.9), (17.1, 15.0), (17.1, 16.3), (17.9, 16.6), (17.9, 17.4), (-1.9, 17.4), (-1.9, 16.6), (-1.1, 16.3),
           (-1.1, 15.0), (-0.9, 14.9)]


def balustrade_on(pts, d0, z, statues_every=None, spacing=0.85, h=1.85):
    """A balustrade on a line (its posts and rails), d0 out from it, standing at z."""
    sweep('trim', pts, [(d0 - 0.6, z - 0.05), (d0 + 0.6, z - 0.05), (d0 + 0.6, z + 0.32), (d0 - 0.6, z + 0.32)])
    sweep('trim', pts, [(d0 - 0.65, z + h - 0.35), (d0 + 0.65, z + h - 0.35), (d0 + 0.65, z + h), (d0 - 0.65, z + h)])
    cl = offset_line(pts, d0, False)
    acc = 0.0
    for (ax, ay), (bx, by) in zip(cl, cl[1:]):
        L = math.hypot(bx - ax, by - ay)
        while acc < L:
            t = acc / L
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            K.box('trim', x - 0.17, y - 0.17, x + 0.17, y + 0.17, z + 0.28, z + h - 0.3)
            acc += spacing
        acc -= L


def colonnade():
    for side, (p0, p1) in enumerate(ARMS):
        line = arm_line(p0, p1)
        sweep('travPave', line, [(-2.2, -0.05), (18.2, -0.05), (18.2, 0.24), (-2.2, 0.24)])
        sweep('trav2', line, [(-1.0, 0.2), (17.0, 0.2), (17.0, 0.55), (-1.0, 0.55)])
        params = arc_params(p0, p1, 4.05, 8.0, 7.5)
        for i, ph in enumerate(params):
            for d in ROWS:
                (x, y), _ = ept(ph, d)
                column(x, y, 0.5, 13.55, 0.78, 'tuscan', role='trim', segs=12)
        # the pavilions closing each end, with their pilasters and pediments
        for end in (0, 1):
            pe = p0 if end == 0 else p1
            dph, dp1 = (p1 - p0) * 5.5 / 150.0, (p1 - p0) * 1.2 / 150.0
            seg = arm_line(pe + dp1, pe + dph, 6) if end == 0 else arm_line(pe - dph, pe - dp1, 6)
            sweep('trav', seg, [(-0.8, -0.3), (16.8, -0.3), (16.8, 13.6), (-0.8, 13.6)])
            seg = arm_line(pe, pe + dph, 6) if end == 0 else arm_line(pe - dph, pe, 6)
            sweep('trim', seg, [(-1.2, 0.2), (17.2, 0.2), (17.2, 1.6), (-1.2, 1.6)])
            (ix, iy), _ = ept(pe, -0.8)
            (ox, oy), _ = ept(pe, 16.8)
            f = Face(ix, iy, ox, oy) if end == 0 else Face(ox, oy, ix, iy)
            for u in (1.2, f.L / 2 - 3.4, f.L / 2 + 3.4, f.L - 1.2):
                f.prism('trim', quad(u - 0.8, 1.6, u + 0.8, 13.5), -0.1, 0.5)
                f.prism('trim', quad(u - 1.0, 12.6, u + 1.0, 13.55), -0.1, 0.7)
            niche(f, f.L / 2, 3.2, 3.0, 7.4, dep=0.8)
            f.build('trav', quad(0.0, -0.3, f.L, 13.6), 1.6)
            f.prism('trim', [(-0.9, 17.42), (f.L + 0.9, 17.42), (f.L / 2, 22.4)], -0.6, 0.9)
            f.prism('trav', [(0.6, 17.4), (f.L - 0.6, 17.4), (f.L / 2, 21.2)], -0.8, 0.5)
            f.blob('carved', f.L / 2, 18.9, 0.7, 1.0, 1.2)
        sweep('trim', line, COL_ENT)
        balustrade_on(line, -0.8, 17.4)
        balustrade_on(line, 16.3, 17.4)
        sweep('colRoof', line, coursed_profile(0.0, 15.6, 17.35, 7.8, 20.4, 5, lip=0.16))
        sweep('colRoof', line, [(7.5, 20.25), (8.1, 20.25), (8.1, 20.75), (7.5, 20.75)])
        for i, ph in enumerate(params):                                                    # the saints along the square's side
            if i % 2:
                continue
            (x, y), (nx, ny) = ept(ph, -0.8)
            K.box('trim', x - 0.75, y - 0.75, x + 0.75, y + 0.75, 17.35, 19.6)
            statue(x, y, 19.6, 4.4, math.atan2(-ny, -nx))
        for pe in (p0, p1):
            (x, y), (nx, ny) = ept(pe, 0.3)
            K.box('trim', x - 0.8, y - 0.8, x + 0.8, y + 0.8, 17.35, 19.6)
            statue(x, y, 19.6, 4.4, math.atan2(-ny, -nx))


def wing_lines(s):
    """The straight wing's line along the square, from the colonnade to the front, its outward side to the right; mirrored for s."""
    (x0, y0), _ = ept(ARMS[0][0], 0.0)
    pts = [(x0, y0), (-FX - 0.1, FY), (-FX - 0.1, 27.0)]
    if s > 0:
        pts = [(-x, y) for x, y in reversed(pts)]
    return pts


def wings():
    for s in (-1, 1):
        inner = wing_lines(s)                                                               # the wing lies to its left
        outer = offset_line(inner, -11.0, False)
        ring = inner + list(reversed(outer))
        area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]))
        if area < 0:
            ring = list(reversed(ring))
        for k in range(len(ring)):
            (ax, ay), (bx, by) = ring[k], ring[(k + 1) % len(ring)]
            f = Face(ax, ay, bx, by)
            if f.L < 1.0:
                continue
            if f.seen() and f.L > 8.0:
                nb = max(1, round(f.L / 5.6))
                for i in range(nb):
                    u = f.L * (i + 0.5) / nb
                    win(f, u, 3.2, 2.0, 3.8, fw=0.32, hd='cornice' if i % 2 else None)
                    win(f, u, 9.4, 2.0, 2.6, fw=0.3, sill=True)
                for i in range(1, nb):
                    f.prism('trim', quad(f.L * i / nb - 0.7, 1.2, f.L * i / nb + 0.7, 13.5), -0.1, 0.45)
                    f.prism('trim', quad(f.L * i / nb - 0.9, 12.7, f.L * i / nb + 0.9, 13.52), -0.1, 0.6)
            f.build('trav', quad(0.0, -0.3, f.L, 13.6), 1.0)
        sweep('trim', ring, [(-0.4, -0.3), (0.5, -0.3), (0.5, 1.3), (-0.4, 1.3)], closed=True)
        sweep('trim', ring, [(-0.4, 13.5), (0.5, 13.5), (0.5, 14.9), (0.7, 15.0), (0.7, 16.3), (1.4, 16.6), (1.4, 17.4), (-0.4, 17.4)], closed=True)
        K.solid('trav2', ring, 12.5, 17.2)
        sweep('colRoof', inner, coursed_profile(-0.4, -10.6, 17.3, -5.5, 20.4, 5, lip=0.16))
        dd = -0.6
        sweep('trim', inner, [(dd - 0.6, 17.35), (dd + 0.6, 17.35), (dd + 0.6, 17.7), (dd - 0.6, 17.7)])
        sweep('trim', inner, [(dd - 0.65, 18.9), (dd + 0.65, 18.9), (dd + 0.65, 19.25), (dd - 0.65, 19.25)])
        cl = offset_line(inner, dd, False)
        (ax, ay), (bx, by) = cl[0], cl[1]
        L = math.hypot(bx - ax, by - ay)
        for k in range(int(L / 0.85)):
            t = k / int(L / 0.85)
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            K.box('trim', x - 0.17, y - 0.17, x + 0.17, y + 0.17, 17.65, 18.95)
        for k in range(1, 10):
            t = k / 10
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            K.box('trim', x - 0.75, y - 0.75, x + 0.75, y + 0.75, 17.35, 19.6)
            statue(x, y, 19.6, 4.4, 0.0 if s < 0 else math.pi)


def square():
    # the ground: the city's paving, the square's sampietrini, the road
    slab('street', STREET, [PL.xy(x, y) for x, y in ((-220.0, -220.0), (220.0, -220.0), (220.0, 220.0), (-220.0, 220.0))], G - 0.003, G + 0.0004,
         margin=0.006)                                                          # the whole tile paved: Rome, no lawn
    ov = [ept(ARMS[0][0] + (ARMS[1][1] + 2 * math.pi - ARMS[0][0]) * k / 120)[0] for k in range(121)]
    slab('square', COBBLE, [PL.xy(x, y) for x, y in ov + [wing_lines(1)[1], wing_lines(-1)[1]]], G - 0.003, G + 0.0009, margin=0.006)
    slab('road', ROAD, [PL.xy(x, y) for x, y in ((-22.0, -146.0), (-22.0, -220.0), (22.0, -220.0), (22.0, -146.0))], G - 0.003, G + 0.0007, margin=0.006)
    # the travertine bands raised from the obelisk, the ring round it and the oval near the colonnade
    for k in range(16):
        th = 2 * math.pi * k / 16
        c, s_ = math.cos(th), math.sin(th)
        re = 1.0 / math.sqrt((c / A) ** 2 + (s_ / B) ** 2) - 3.6
        if 0.6 < th < 2.5:
            re = min(re, 64.0)
        hw = 0.75
        K.solid('travPave', [(c * 11.0 + s_ * hw, YO + s_ * 11.0 - c * hw), (c * re + s_ * hw, YO + s_ * re - c * hw),
                             (c * re - s_ * hw, YO + s_ * re + c * hw), (c * 11.0 - s_ * hw, YO + s_ * 11.0 + c * hw)], -0.05, 0.42)
    ring = [(11.0 * math.cos(2 * math.pi * k / 64), YO + 11.0 * math.sin(2 * math.pi * k / 64)) for k in range(64)]
    sweep('travPave', ring, [(-0.8, -0.05), (0.8, -0.05), (0.8, 0.46), (-0.8, 0.46)], closed=True)
    sweep('travPave', ring, [(8.2, -0.05), (9.6, -0.05), (9.6, 0.46), (8.2, 0.46)], closed=True)
    ovl = [ept(2 * math.pi * k / 120, -3.6)[0] for k in range(120)]
    sweep('travPave', ovl, [(-0.75, -0.05), (0.75, -0.05), (0.75, 0.44), (-0.75, 0.44)], closed=True)
    for k in range(7):                                                                    # the meridian's roundels of the zodiac
        r = 16.0 + 6.0 * k
        lathe_bm(K.bm('disc'), [(1.0, -0.05), (1.0, 0.5), (0.0 + 0.01, 0.5)], r, YO + (2.2 if k % 2 else -2.2), 16)
    for k in range(16):                                                                   # the rose of the winds
        th = 2 * math.pi * (k + 0.5) / 16
        lathe_bm(K.bm('disc'), [(1.05, -0.05), (1.05, 0.5), (0.01, 0.5)], 20.5 * math.cos(th), YO + 20.5 * math.sin(th), 16)
    for x in (-28.0, 28.0):                                                               # the colonnade's centres
        lathe_bm(K.bm('disc'), [(1.3, -0.05), (1.3, 0.5), (0.01, 0.5)], x, YO, 20)
    # the obelisk on its pedestal and its lions, the cross on its top; the posts round it
    K.box('trav2', -6.0, YO - 6.0, 6.0, YO + 6.0, -0.3, 0.9)
    K.box('trav2', -5.0, YO - 5.0, 5.0, YO + 5.0, 0.85, 1.9)
    K.box('trim', -3.9, YO - 3.9, 3.9, YO + 3.9, 1.85, 2.6)
    K.box('trav', -3.4, YO - 3.4, 3.4, YO + 3.4, 2.55, 7.4)
    K.box('trim', -3.9, YO - 3.9, 3.9, YO + 3.9, 7.35, 8.2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.blob('bronze', sx * 1.7, YO + sy * 1.7, 8.9, 0.95, 0.9)
            K.blob('bronze', sx * 2.3, YO + sy * 2.3, 8.7, 0.55, 0.8)
    K.box('granite', -1.9, YO - 1.9, 1.9, YO + 1.9, 9.0, 9.6)
    bm = K.bm('granite')
    add_prism(bm, [bm.verts.new(PL.p(x, YO + y, 9.55)) for x, y in ((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5))],
              [bm.verts.new(PL.p(x, YO + y, 34.6)) for x, y in ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))])
    K.polygon_roof('granite', [(-1.0, YO - 1.0), (1.0, YO - 1.0), (1.0, YO + 1.0), (-1.0, YO + 1.0)], (0.0, YO, 35.9), 34.55)
    for dz, r in ((36.3, 0.6), (37.0, 0.55), (37.6, 0.45)):
        K.blob('bronze', 0.0, YO, dz, r, 0.8)
    K.blob('gilt', 0.0, YO, 38.4, 0.45)
    K.box('bronze', -0.14, YO - 0.14, 0.14, YO + 0.14, 38.7, 41.2)
    K.box('bronze', -0.75, YO - 0.14, 0.75, YO + 0.14, 40.2, 40.45)
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16
        x, y = 8.9 * math.cos(a), YO + 8.9 * math.sin(a)
        K.box('trav2', x - 0.3, y - 0.3, x + 0.3, y + 0.3, -0.1, 1.2)
        K.blob('trav2', x, y, 1.3, 0.3)
    # the two fountains: the basin on its steps, the pier, the upturned dish the water falls from, the bowl and the jet
    for fx in (-46.0, 46.0):
        bm = K.bm('trav2')
        lathe_bm(bm, [(9.6, -0.2), (9.6, 0.4), (8.6, 0.4), (8.6, 0.8), (7.9, 0.8)], fx, YO, 48)
        lathe_bm(K.bm('granite'), [(7.6, 0.6), (7.6, 1.5), (7.9, 1.7), (7.9, 1.95), (7.2, 1.95), (7.2, 1.2)], fx, YO, 48)
        lathe_bm(K.bm('water'), [(7.25, 1.0), (7.25, 1.42), (0.5, 1.42)], fx, YO, 48)
        lathe_bm(sm('granite'), [(1.6, 1.0), (1.6, 2.0), (1.1, 2.6), (0.9, 4.6), (1.3, 4.9), (3.9, 5.3), (4.1, 5.6), (3.2, 6.1), (1.4, 6.5),
                                 (0.7, 6.9), (0.6, 7.6), (1.7, 7.9), (1.8, 8.3), (0.5, 8.4), (0.4, 9.2)], fx, YO, 32)
        for k in range(28):
            a = 2 * math.pi * k / 28
            K.blob('spray', fx + 4.2 * math.cos(a), YO + 4.2 * math.sin(a), 5.0, 0.55, 1.3)
            K.blob('spray', fx + 4.7 * math.cos(a + 0.1), YO + 4.7 * math.sin(a + 0.1), 3.6, 0.5, 1.6)
            K.blob('spray', fx + 5.1 * math.cos(a + 0.05), YO + 5.1 * math.sin(a + 0.05), 2.2, 0.55, 1.4)
        K.blob('spray', fx, YO, 9.9, 0.5, 1.6)
        K.blob('spray', fx, YO, 8.6, 0.9, 0.6)
    # St Peter and St Paul at the foot of the steps
    for x in (-31.0, 31.0):
        y = -17.0
        K.box('trav2', x - 2.2, y - 2.2, x + 2.2, y + 2.2, -0.2, 0.8)
        K.box('trav', x - 1.7, y - 1.7, x + 1.7, y + 1.7, 0.75, 5.0)
        K.box('trim', x - 2.0, y - 2.0, x + 2.0, y + 2.0, 4.95, 5.6)
        statue(x, y, 5.6, 5.6, -math.pi / 2)


# ------------------------------------------------------------------ Rome round it
def palazzo(x0, y0, x1, y1, floors, wall, roof='tile', storey=4.4, ground=5.0, rusticated=True, altana=False, a=0.0, shutters=False,
            terrace=False):
    """A Roman palazzo: its ground floor banded with arched doors and windows, the piano nobile's windows under pediments, the
    upper windows in frames, string courses, a cornice on brackets, and a low hipped roof of tiles in courses, or a paved roof
    terrace behind the parapet; open shutters beside the upper windows if asked; turned by a (radians) about its middle."""
    h = ground + storey * (floors - 1) + 1.2
    mx, my, ca, sa = (x0 + x1) / 2, (y0 + y1) / 2, math.cos(a), math.sin(a)

    def T(px, py):
        return mx + ca * (px - mx) - sa * (py - my), my + sa * (px - mx) + ca * (py - my)

    ring = [T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)]
    for k in range(4):
        (ax, ay), (bx, by) = ring[k], ring[(k + 1) % 4]
        f = Face(ax, ay, bx, by)
        if f.seen():
            n = max(1, int(f.L / 4.6))
            gaps = []
            for i in range(n):
                u = f.L * (i + 0.5) / n
                if i == n // 2 and k == 0:
                    portal(f, u, 0.15, 2.6, 4.0, dep=0.7, leaf='bronze', kind='cornice', fw=0.45)
                    gaps.append((u - 2.0, u + 2.0))
                elif rusticated:
                    win(f, u, 1.4, 1.5, 2.6, fw=0.3, hd=None)
                    gaps.append((u - 1.3, u + 1.3))
                for fl in range(1, floors):
                    z = ground + storey * (fl - 1) + 0.9
                    if fl == 1:
                        ww, wh, wf = 1.6, 2.7, 0.32
                        win(f, u, z, ww, wh, fw=wf, hd='tri' if i % 2 == 0 else 'seg')
                    else:
                        ww, wh, wf = 1.5, 2.3 if fl < floors - 1 else 1.9, 0.28
                        win(f, u, z, ww, wh, fw=wf, sill=True)
                    if shutters:                                                    # the shutters folded back against the wall
                        for e in (-1.0, 1.0):
                            ua, ub = sorted((u + e * (ww / 2 + wf + 0.06), u + e * (ww / 2 + wf + 0.06 + 0.72)))
                            f.prism('shutter', quad(ua, z, ub, z + wh), 0.03, 0.13)
            if rusticated:                                                                  # the ground floor's bands, broken round its openings
                for j in (1, 2, 3):
                    zz = ground * j / 4
                    ua = 0.3
                    for a, b in sorted(gaps):
                        if a > ua + 0.2:
                            f.prism(wall, quad(ua, zz - 0.12, a, zz + 0.06), -0.05, 0.14)
                        ua = max(ua, b)
                    if f.L - 0.3 > ua + 0.2:
                        f.prism(wall, quad(ua, zz - 0.12, f.L - 0.3, zz + 0.06), -0.05, 0.14)
        f.build(wall, quad(0.0, -0.3, f.L, h), 0.7)
    K.band('trim', ring, -0.3, 0.9, 0.25)
    K.band('trim', ring, ground - 0.25, ground + 0.15, 0.22)
    K.band('trim', ring, ground + storey - 0.2, ground + storey + 0.1, 0.18)
    K.band('trim', ring, h - 1.0, h - 0.6, 0.35)
    K.band('trim', ring, h - 0.6, h, 0.8)
    def sq(cx_, cy_, hw, hd):
        return [T(cx_ + dx, cy_ + dy) for dx, dy in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]

    if terrace:                                                                     # a paved terrace behind the parapet
        rise = 0.0
        K.solid('roofTer', sq(mx, my, (x1 - x0) / 2 - 0.6, (y1 - y0) / 2 - 0.6), h - 0.9, h - 0.7)
        altana = True
    else:
        rise = min(x1 - x0, y1 - y0) * 0.17
        hip_courses(roof, x0, y0, x1, y1, h - 0.05, rise, over=0.9, courses=6, tf=T)

    for fx, fy in ((0.22, 0.3), (0.78, 0.62), (0.45, 0.8)):                           # chimneys with their caps, out of the slopes
        cx_, cy_ = x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy
        K.solid(wall, sq(cx_, cy_, 0.6, 0.6), h - 0.75 if terrace else h, h + rise + 1.2)
        K.solid('trim', sq(cx_, cy_, 0.85, 0.85), h + rise + 1.2, h + rise + 1.55)
    if altana:
        ax_, ay_ = x0 + (x1 - x0) * 0.7, y0 + (y1 - y0) * 0.35
        K.solid(wall, sq(ax_, ay_, 3.0, 2.5), h - 0.75 if terrace else h, h + rise + 3.2)
        hip_courses(roof, ax_ - 3.0, ay_ - 2.5, ax_ + 3.0, ay_ + 2.5, h + rise + 3.15, 1.2, over=0.5, courses=3, tf=T)
    return h


KEEP = []                                       # the ground the buildings stand on, with a margin, kept clear for the streets


def fit(x0, y0, x1, y1, margin=5.0, least=14.0):
    """A block drawn back from the base's edge: its far corner pulled in until every corner is inside; None if too little is left."""
    for _ in range(200):
        far = max(((x, y) for x in (x0, x1) for y in (y0, y1)), key=lambda q: PL.r(*q))
        if PL.r(*far) <= PL.reach - margin:
            break
        if far[0] == x1 and abs(x1) > abs(x0):
            x1 -= 0.5
        elif far[0] == x0:
            x0 += 0.5
        if far[1] == y1 and abs(y1 - PL.oy) > abs(y0 - PL.oy):
            y1 -= 0.5
        elif far[1] == y0:
            y0 += 0.5
    if x1 - x0 < least or y1 - y0 < least:
        return None
    return x0, y0, x1, y1


def rim_block(bearing, w, d, floors, wall, **kw):
    """A palazzo w by d set along the base's edge at `bearing` (degrees from the tile's middle), its long side to the rim."""
    th = math.radians(bearing)
    rc = math.sqrt((PL.reach - 4.0) ** 2 - (w / 2) ** 2) - d / 2
    cx, cy = PL.ox + rc * math.cos(th), PL.oy + rc * math.sin(th)
    a = th + math.pi / 2
    xs = [cx + math.cos(a) * u - math.sin(a) * v for u in (-w / 2, w / 2) for v in (-d / 2, d / 2)]
    ys = [cy + math.sin(a) * u + math.cos(a) * v for u in (-w / 2, w / 2) for v in (-d / 2, d / 2)]
    KEEP.append((min(xs) - 2.0, min(ys) - 2.0, max(xs) + 2.0, max(ys) + 2.0))
    return palazzo(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, floors, wall, a=a, **kw)


def block(x0, y0, x1, y1, floors, wall, least=14.0, **kw):
    b = fit(x0, y0, x1, y1, least=least)
    if b:
        KEEP.append((b[0] - 2.0, b[1] - 2.0, b[2] + 2.0, b[3] + 2.0))
        return b, palazzo(*b, floors, wall, **kw)
    return None, None


def surroundings():
    # the Apostolic Palace round the Cortile di San Damaso: Sixtus V's block on the square, its wings back towards the basilica
    block(106.0, -88.0, 150.0, -42.0, 6, 'palace', storey=4.8, ground=5.6, altana=True)
    block(106.0, -38.0, 130.0, 20.0, 5, 'palace', storey=4.6, ground=5.4)
    block(140.0, -36.0, 168.0, 18.0, 5, 'palace', storey=4.6, ground=5.4)
    block(84.0, 26.0, 136.0, 46.0, 4, 'cream', storey=4.6, ground=5.2)
    # the Sistine Chapel: brick, its tall arched windows, its tiled roof
    sist = [(64.0, 32.0), (78.0, 32.0), (78.0, 74.0), (64.0, 74.0)]
    KEEP.append((62.0, 30.0, 80.0, 76.0))
    for k in range(4):
        (ax, ay), (bx, by) = sist[k], sist[(k + 1) % 4]
        f = Face(ax, ay, bx, by)
        if f.seen():
            n = max(1, round(f.L / 6.5))
            for i in range(n):
                win(f, f.L * (i + 0.5) / n, 19.5, 2.4, 6.2, 'round', dep=0.8, fw=0.35, sill=True)
        f.build('brick', quad(0.0, -0.3, f.L, 30.0), 1.2)
    K.band('trim', sist, 29.2, 30.0, 0.5)
    K.band('trim', sist, 17.5, 17.9, 0.25)
    hip_courses('tile', 64.0, 32.0, 78.0, 74.0, 29.95, 3.2, over=0.7, courses=5)
    # the Borgo's palazzi along the front rim beyond the arms, two framing the start of Via della Conciliazione,
    # and the Via's obelisk lamps along its carriageway
    rim_block(232.0, 20.0, 15.0, 5, 'ochre', storey=4.2, ground=5.0)
    rim_block(223.5, 18.0, 13.0, 4, 'cream', storey=4.2, ground=5.0, altana=True)
    rim_block(308.0, 20.0, 15.0, 5, 'apricot', storey=4.2, ground=5.0, altana=True)
    rim_block(316.5, 18.0, 13.0, 4, 'ochre', storey=4.2, ground=5.0)
    rim_block(239.0, 14.0, 8.5, 3, 'apricot', storey=4.0, ground=4.6)
    rim_block(301.0, 14.0, 8.5, 3, 'cream', storey=4.0, ground=4.6)
    block(26.0, -164.0, 38.0, -150.0, 4, 'cream', least=10.0, storey=4.0, ground=4.8)
    block(-38.0, -164.0, -26.0, -150.0, 4, 'ochre', least=10.0, storey=4.0, ground=4.8)
    for x in (-23.6, 23.6):
        for y in (-156.0, -168.0):
            if PL.r(x, y) > PL.reach - 4.0:
                continue
            K.box('trav2', x - 0.8, y - 0.8, x + 0.8, y + 0.8, -0.1, 1.2)
            bm = K.bm('trav')
            add_prism(bm, [bm.verts.new(PL.p(x + dx, y + dy, 1.15)) for dx, dy in ((-0.45, -0.45), (0.45, -0.45), (0.45, 0.45), (-0.45, 0.45))],
                      [bm.verts.new(PL.p(x + dx, y + dy, 6.2)) for dx, dy in ((-0.28, -0.28), (0.28, -0.28), (0.28, 0.28), (-0.28, 0.28))])
            K.polygon_roof('trav', [(x - 0.28, y - 0.28), (x + 0.28, y - 0.28), (x + 0.28, y + 0.28), (x - 0.28, y + 0.28)], (x, y, 6.9), 6.15)
            for s in (-1, 1):
                K.box('iron', x + s * 0.2, y - 0.06, x + s * 1.1, y + 0.06, 5.3, 5.45)
                K.blob('lampGlass', x + s * 1.1, y, 5.05, 0.32, 1.3)
    # on the left of the square: the Palazzo del Sant'Uffizio, and the Teutonic College by the basilica
    block(-146.0, -92.0, -104.0, -50.0, 5, 'ochre', storey=4.4, ground=5.2, altana=True)
    block(-132.0, -36.0, -96.0, -8.0, 4, 'apricot', storey=4.2, ground=5.0)
    # the Sacristy beside the basilica, its octagonal dome
    b, sac = block(-116.0, 94.0, -88.0, 132.0, 4, 'cream', storey=5.0, ground=6.0)
    if b:
        chapel_dome_big((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, sac)


def chapel_dome_big(cx, cy, z0, r=7.0):
    vs = [(cx + r / math.cos(math.pi / 8) * math.cos(math.pi * (2 * k + 1) / 8), cy + r / math.cos(math.pi / 8) * math.sin(math.pi * (2 * k + 1) / 8))
          for k in range(8)]
    z1 = z0 + 5.5
    for k in range(8):
        f = Face(*vs[k], *vs[(k + 1) % 8])
        if f.seen():
            win(f, f.L / 2, z0 + 1.6, 1.6, 2.6, 'round', dep=0.6, fw=0.3, sill=True)
        f.build('trav', quad(0.0, z0 - 1.5, f.L, z1), 0.8)
    for k in range(8):
        a = math.pi * k / 4
        K.solid('trim', [(cx + (r - 0.5) * math.cos(a - 0.09), cy + (r - 0.5) * math.sin(a - 0.09)), (cx + (r + 1.0) * math.cos(a - 0.09), cy + (r + 1.0) * math.sin(a - 0.09)),
                         (cx + (r + 1.0) * math.cos(a + 0.09), cy + (r + 1.0) * math.sin(a + 0.09)), (cx + (r - 0.5) * math.cos(a + 0.09), cy + (r - 0.5) * math.sin(a + 0.09))],
                z0 - 0.2, z1)
    sweep('trim', vs, [(-0.3, z1 - 0.4), (0.7, z1 - 0.4), (1.1, z1), (1.1, z1 + 0.4), (-0.3, z1 + 0.4)], closed=True)
    prof = [((r - 0.2) * math.cos(math.pi / 2 * k / 8 * 0.86), z1 + 0.3 + 5.2 * math.sin(math.pi / 2 * k / 8 * 0.86)) for k in range(9)]
    lathe_bm(K.bm('lead'), prof, cx, cy, 32)
    for k in range(8):
        a = math.pi * k / 4
        pts = [(cx + (rr + 0.12) * math.cos(a), cy + (rr + 0.12) * math.sin(a), zz) for rr, zz in prof]
        for p0, p1 in zip(pts, pts[1:]):
            roll('trim', p0, p1, 0.5, 0.25)
    top = prof[-1][1]
    lathe_bm(K.bm('trim'), [(1.3, top - 0.3), (1.3, top + 2.0), (1.6, top + 2.1), (1.6, top + 2.4), (0.4, top + 3.2), (0.15, top + 3.7)], cx, cy, 8)
    K.blob('gilt', cx, cy, top + 3.9, 0.32)


# ------------------------------------------------------------------ the city round it
def near_basilica(x, y, r):
    """Inside the basilica's plan, or within r of its walls."""
    poly = BODY + [(-57.5, 26.5), (-57.5, 11.0), (57.5, 11.0), (57.5, 26.5)]
    inside = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L2))
        if math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) < r:
            return True
    return inside


def off_colonnade(x, y, r):
    """Clear of the colonnade's arms (and of the square between them)."""
    return (x / (A + 19.0 + r)) ** 2 + ((y - YO) / (B + 19.0 + r)) ** 2 > 1.0


def in_keep(x, y, r=0.0):
    return any(x0 - r < x < x1 + r and y0 - r < y < y1 + r for x0, y0, x1, y1 in KEEP)


def on_street(x, y, r):
    """Open paving: inside the base, clear of every building, the basilica and the colonnade."""
    return PL.r(x, y) + r < PL.reach - 3.0 and not in_keep(x, y, r) and not near_basilica(x, y, r + 1.5) and off_colonnade(x, y, r)


def lamp_post(x, y):
    K.box('iron', x - 0.13, y - 0.13, x + 0.13, y + 0.13, -0.1, 4.4)
    K.box('iron', x - 0.3, y - 0.3, x + 0.3, y + 0.3, -0.1, 0.6)
    K.blob('lampGlass', x, y, 4.75, 0.36, 1.3)


CARS = []
CAR_ROLES = ('carWhite', 'carSilver', 'carBlue', 'carBlack', 'carWhite', 'carSilver')


def car(x, y, a, role):
    """A parked car: its dark underside and tyres, the painted body, the glasshouse and the roof."""
    K.turned_box('iron', x, y, 3.6, 1.6, 0.0, 0.45, a)
    K.turned_box(role, x, y, 4.3, 1.8, 0.3, 1.05, a)
    cx, cy = x - 0.25 * math.cos(a), y - 0.25 * math.sin(a)
    K.turned_box('glass', cx, cy, 2.2, 1.62, 1.0, 1.48, a)
    K.turned_box(role, cx, cy, 1.9, 1.5, 1.47, 1.55, a)
    CARS.append((x, y))


def blocked(x0, y0, x1, y1, gap=6.0):
    """Too close to a building, the basilica or the colonnade for a street between them."""
    if any(x0 < kx1 + gap - 2.0 and x1 > kx0 - gap + 2.0 and y0 < ky1 + gap - 2.0 and y1 > ky0 - gap + 2.0 for kx0, ky0, kx1, ky1 in KEEP):
        return True
    nx, ny = int((x1 - x0) / 3.0) + 2, int((y1 - y0) / 3.0) + 2
    return any(near_basilica(x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1), gap)
               or not off_colonnade(x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1), gap - 4.0)
               for i in range(nx) for j in range(ny))


PALETTE = ('ochre', 'cream', 'apricot', 'terra')
BUILT = []                                      # the city's blocks, for the cars and lamps along them


def city_block(x0, y0, x1, y1, rng):
    """A block of palazzi: four wings round a paved courtyard when it is big enough, else two or three side by side, their
    heights, colours and building lines each a little different."""
    BUILT.append((x0, y0, x1, y1))
    KEEP.append((x0 - 2.0, y0 - 2.0, x1 + 2.0, y1 + 2.0))
    cols = rng.sample(PALETTE, 4)

    def p(bx0, by0, bx1, by1, k, storey, ground):
        palazzo(bx0, by0, bx1, by1, rng.choice((4, 5, 5, 6)), cols[k % 4], storey=storey, ground=ground, shutters=True,
                terrace=rng.random() < 0.3, altana=rng.random() < 0.25)

    w, d = x1 - x0, y1 - y0
    if w >= 30.0 and d >= 28.0:
        D = 11.0
        p(x0, y0, x1, y0 + D, 0, 4.0, 4.8)
        p(x0, y1 - D, x1, y1, 1, 4.2, 5.1)
        p(x0 + 0.4, y0 + D - 0.6, x0 + D, y1 - D + 0.6, 2, 4.1, 4.95)
        p(x1 - D, y0 + D - 0.6, x1 - 0.4, y1 - D + 0.6, 3, 4.3, 5.25)
    elif w >= d:
        n = max(1, min(3, round(w / 15.0)))
        for i in range(n):
            a, b = x0 + w * i / n - (0.4 if i else 0.0), x0 + w * (i + 1) / n
            off = 0.35 if i % 2 else 0.0
            p(a, y0 + off, b, y1 - off, i, 4.0 + 0.15 * i, 4.8 + 0.3 * i)
    else:
        n = max(1, min(3, round(d / 15.0)))
        for i in range(n):
            a, b = y0 + d * i / n - (0.4 if i else 0.0), y0 + d * (i + 1) / n
            off = 0.35 if i % 2 else 0.0
            p(x0 + off, a, x1 - off, b, i, 4.0 + 0.15 * i, 4.8 + 0.3 * i)


def fountain(x, y):
    """A piazza's fountain: a travertine basin, its water, the pier and bowl in the middle."""
    lathe_bm(K.bm('trav2'), [(3.6, -0.2), (3.6, 0.75), (3.15, 0.75), (3.15, 0.3)], x, y, 32)
    lathe_bm(K.bm('water'), [(3.2, 0.3), (3.2, 0.55), (0.65, 0.55)], x, y, 32)
    lathe_bm(sm('trav'), [(0.7, 0.3), (0.7, 1.6), (1.3, 1.85), (1.4, 2.1), (0.35, 2.3), (0.25, 2.9), (0.4, 3.1)], x, y, 24)
    K.blob('spray', x, y, 3.3, 0.35, 1.4)


def city():
    """Rome packed round the Vatican: blocks of palazzi in a grid of narrow streets, two small piazzas with fountains,
    parked cars, lamps at the corners."""
    rng = random.Random(2027)
    KEEP.extend([(-71.0, -62.0, -40.0, 30.0), (40.0, -62.0, 71.0, 30.0)])      # the colonnade's wings
    cells = []
    for xs, ys in (([(-114.0, -80.0), (-156.0, -122.0), (-198.0, -164.0)],
                    [(-100.0 + 38.0 * k, -70.0 + 38.0 * k) for k in range(8)]),
                   ([(84.0, 118.0), (126.0, 160.0), (168.0, 202.0)], [(54.0 + 38.0 * k, 84.0 + 38.0 * k) for k in range(4)])):
        cells += [(xa, ya, xb, yb) for xa, xb in xs for ya, yb in ys]
    cells += [(56.0, 146.0, 80.0, 180.0), (-80.0, 146.0, -56.0, 180.0)]
    piazzas = [(-156.0, -24.0, -122.0, 6.0), (126.0, 92.0, 160.0, 122.0)]
    for c in cells:
        if c in piazzas:
            continue
        b = fit(*c, margin=4.0, least=12.0)
        if b and not blocked(*b):
            city_block(*b, rng)
            continue
        x0, y0, x1, y1 = c                                                      # too big here: try its quarters
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        for q in ((x0, y0, xm - 3.0, ym - 3.0), (xm + 3.0, y0, x1, ym - 3.0), (x0, ym + 3.0, xm - 3.0, y1), (xm + 3.0, ym + 3.0, x1, y1)):
            b = fit(*q, margin=4.0, least=10.0)
            if b and not blocked(*b):
                city_block(*b, rng)
    for x0, y0, x1, y1 in piazzas:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if on_street(cx, cy, 4.0):
            fountain(cx, cy)
            for dx, dy in ((-11.0, -9.0), (11.0, -9.0), (-11.0, 9.0), (11.0, 9.0)):
                if on_street(cx + dx, cy + dy, 0.5):
                    lamp_post(cx + dx, cy + dy)
    rim_fill(rng)
    # cars parked along the blocks, lamps at their corners
    for x0, y0, x1, y1 in BUILT:
        for (ax, ay), (bx, by), (nx, ny) in ((((x0, y0), (x1, y0), (0.0, -1.0))), (((x1, y0), (x1, y1), (1.0, 0.0))),
                                             (((x1, y1), (x0, y1), (0.0, 1.0))), (((x0, y1), (x0, y0), (-1.0, 0.0)))):
            L = math.hypot(bx - ax, by - ay)
            a = math.atan2(by - ay, bx - ax)
            for _ in range(rng.choice((0, 1, 1, 2))):
                t = rng.uniform(0.15, 0.85)
                x, y = ax + (bx - ax) * t + 2.1 * nx, ay + (by - ay) * t + 2.1 * ny
                if on_street(x, y, 0.0) and all(math.hypot(x - cx, y - cy) > 5.0 for cx, cy in CARS):
                    car(x, y, a + rng.choice((0.0, math.pi)), rng.choice(CAR_ROLES))
        for x, y in ((x0 - 2.6, y0 - 2.6), (x1 + 2.6, y0 - 2.6), (x1 + 2.6, y1 + 2.6), (x0 - 2.6, y1 + 2.6)):
            if rng.random() < 0.6 and on_street(x, y, 0.0) and all(math.hypot(x - cx, y - cy) > 3.0 for cx, cy in CARS):
                lamp_post(x, y)


def rim_fill(rng):
    """Palazzi set along the base's edge wherever the city's grid left a strip of paving there."""
    b = 0.0
    while b < 360.0:
        for w, d in ((22.0, 14.0), (17.0, 11.0), (13.0, 9.0)):
            th = math.radians(b)
            rc = math.sqrt((PL.reach - 4.0) ** 2 - (w / 2) ** 2) - d / 2
            cx, cy = PL.ox + rc * math.cos(th), PL.oy + rc * math.sin(th)
            tx, ty, nx, ny = -math.sin(th), math.cos(th), math.cos(th), math.sin(th)
            pts = [(cx + tx * w * i / 10.0 + nx * d * j / 6.0, cy + ty * w * i / 10.0 + ny * d * j / 6.0) for i in range(-5, 6) for j in range(-3, 4)]
            if all(not in_keep(x, y, 3.5) and not near_basilica(x, y, 6.0) and off_colonnade(x, y, 2.0) and (abs(x) > 30.0 or y > -130.0)
                   for x, y in pts):
                rim_block(b, w, d, rng.choice((4, 5, 6)), rng.choice(PALETTE), storey=rng.choice((4.0, 4.2)), ground=rng.choice((4.8, 5.1)),
                          shutters=True, terrace=rng.random() < 0.3)
                b += math.degrees((w + 7.0) / rc)
                break
        else:
            b += 1.5


def streets():
    """Street lamps along the pavements at the front rim beyond the arms."""
    for b in (220.0, 228.0, 236.0, 243.0, 297.0, 306.0, 312.0):
        th = math.radians(b)
        x, y = PL.ox + (PL.reach - 7.0) * math.cos(th), PL.oy + (PL.reach - 7.0) * math.sin(th)
        if on_street(x, y, 0.5):
            lamp_post(x, y)


# ------------------------------------------------------------------ build it all
facade()
print('FRONT', round(time.time() - T0, 1))
body()
dome_group(0.0, DY, 45.25, 27.5, 16, 1.0, [(math.radians(11.0), 3.2, 3.8, 'tri', 1.3), (math.radians(33.0), 2.6, 2.8, 'round', 1.1),
                                           (math.radians(52.0), 2.0, 1.8, 'round', 0.9)], 'dome')
for x in (-36.0, 36.0):
    dome_group(x, 86.0, 45.25, 9.0, 8, 0.4, [(math.radians(26.0), 2.0, 2.0, 'round', 0.7)], nm('cupola'))
print('BASILICA', round(time.time() - T0, 1))
colonnade()
wings()
square()
print('SQUARE', round(time.time() - T0, 1))
surroundings()
city()
streets()
print('SURROUNDINGS', round(time.time() - T0, 1))


def free(x, y):
    """Clear ground in the square for a visitor."""
    if PL.r(x, y) > PL.reach - 6.0:
        return False
    if math.hypot(x, y - YO) < 10.5 or any(math.hypot(x - fx, y - YO) < 10.5 for fx in (-46.0, 46.0)):
        return False
    if any(math.hypot(x - sx, y + 17.0) < 3.0 for sx in (-31.0, 31.0)):
        return False
    inside = (x / (A - 4.0)) ** 2 + ((y - YO) / (B - 4.0)) ** 2 < 1.0
    retta = -50.0 < y < -15.0 and abs(x) < 47.0
    via = -205.0 < y < -150.0 and abs(x) < 20.0
    pavement = (y < -90.0 and PL.r(x, y) > PL.reach - 20.0 and off_colonnade(x, y, 0.5) and abs(x) > 24.0
                and not in_keep(x, y) and all(math.hypot(x - cx, y - cy) > 3.0 for cx, cy in CARS))
    return inside or retta or via or pavement


prng = random.Random(1506)
SPOTS = []
for _ in range(4000):
    x, y = prng.uniform(-80.0, 80.0), prng.uniform(-205.0, -15.0)
    if free(x, y) and all(math.hypot(x - p[0], y - p[1]) > 3.2 for p in SPOTS):
        SPOTS.append((x, y))
    if len(SPOTS) >= 170:
        break
walkers = 0
for _ in range(3000):                           # people on the pavements beyond the arms
    x, y = prng.uniform(-140.0, 140.0), prng.uniform(-180.0, -90.0)
    if abs(x) > 60.0 and free(x, y) and all(math.hypot(x - p[0], y - p[1]) > 3.2 for p in SPOTS):
        SPOTS.append((x, y))
        walkers += 1
    if walkers >= 40:
        break
for _ in range(30):
    x, y = prng.uniform(-42.0, 42.0), prng.uniform(-13.5, 12.0)
    z = PZ if y > -2.0 else 0.4 * (int((y + 14.0) / 1.6) + 1) - 0.2
    SPOTS.append((x, y, z))
crng = random.Random(1870)
CITIZENS = []
for _ in range(6000):                           # Romans in the side streets and the piazzas
    x, y = crng.uniform(-185.0, 185.0), crng.uniform(-100.0, 190.0)
    if (abs(x) > 74.0 or y > 140.0) and on_street(x, y, 0.6) and all(math.hypot(x - cx, y - cy) > 3.0 for cx, cy in CARS) \
            and all(math.hypot(x - p[0], y - p[1]) > 3.2 for p in SPOTS + CITIZENS):
        CITIZENS.append((x, y))
    if len(CITIZENS) >= 90:
        break
K.people(SPOTS + CITIZENS, PL.people_scale(1.5), seed=33)

K.build(ROLES, name='sp')
for role, bm in SMOOTH.items():
    finish(f'spRound{role}', bm, ROLES[role], smooth_sides=True)
print('BUILT all', round(time.time() - T0, 1))
render('st-peters')
