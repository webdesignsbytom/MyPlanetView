# Venice in the high-quality look (hq.py, parts.py): St Mark's from the Bacino, laid out in metres and seen from the
# south-west across the Molo. Every window, door and arch is a real opening through its wall, its glass, door leaf or
# mosaic set back in the reveal, its frame standing proud. The Doge's Palace: the portico of pointed arches on stout
# columns with leafy capitals, its back wall and doors deep inside; the loggia of slender columns behind their
# balustrade, its ogee arches and the quatrefoils cut right through the tracery over them; the heavy upper wall of pink
# marble with the white lozenge lattice standing out of it, the tall pointed windows deep in white frames with their
# little balustrades, the oculi, the two great balconies (the Gothic one on the water with its pinnacled piers, niches,
# crocketed gable and Justice, the Renaissance one on the Piazzetta with its columns, lion and Justice), the dentilled
# cornice, the white cresting and the corner pinnacles; the courtyard's arcades and windows over the roofs; the lead
# roofs laid in courses with batten rolls, hip and ridge rolls; the Porta della Carta with its niched piers, its
# traceried window, the Doge before the lion, its crocketed ogee and Justice. St Mark's Basilica: the five deep
# portals stepping in, their bronze doors and gold mosaics in the lunettes, the columns of coloured marble in two tiers
# on the piers, the terrace with its balustrade and the four horses, the upper arches with their mosaics and the great
# window, the ogee crowns with crockets and statues, St Mark and his angels, the gilt lion on its starry field, the
# tabernacles between; the five domes in ribbed lead on their windowed drums with their open lanterns, onions, balls
# and crosses. St Mark's Campanile: the brick shaft with its pilaster strips and arched heads, the open Istrian belfry
# with its bells, the attic with its lions and Justice, the copper spire in sheets with standing seams and the gilt
# angel. The Piazzetta's two granite columns with the lion and St Theodore; the Libreria Marciana's end and side (its
# Doric arcade, Ionic windows, frieze, balustrade, statues and obelisks); the Prisons, the Bridge of Sighs over the Rio
# di Palazzo and the Ponte della Paglia. Trachyte setts with the Istrian pattern standing out of them, the three
# flagpoles, the Molo's Istrian quay with gondolas moored at striped poles, gondolas on the Bacino and in the rio, the
# lagoon level and matte at the rim, people. Statues: the scanned lion of St Mark on its column (3mc), a scanned saint
# with his beast (noe-3d.at), the Madonnina (UBICA.srl) as the saints, the Winged Victory of Samothrace (CosmoWenman) as
# the angels, the equestrian Napoleon's horse as the four horses (all CC BY 4.0, _sources/).
# Run: blender -b --factory-startup -P venice.py -- venice-1024.png 1024 venice.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq
from parts import *
from mathutils.geometry import tessellate_polygon

setup(top='water')
BEFORE = set(bpy.data.objects)
S = 0.0167                                            # metres to the tile's units
Q = 0.7                                               # the quays' paving above the lagoon (metres)
WATER = -Q                                            # the lagoon, as a height above the paving


class QuayPlan(Plan):
    """The plan with heights measured from the quays' paving, the lagoon Q metres below it."""

    def p(self, x, y, z=0.0):
        return Vector(((x - self.ox) * self.S, (y - self.oy) * self.S, G + (z + Q) * self.S))


PL = QuayPlan(S, origin=(20.9, 46.1))
K = Kit(PL)
TURN = math.radians(16.0)                             # the scene turned on the tile at the end
_ca = math.atan2(-math.cos(math.radians(32.0)), -math.sin(math.radians(32.0))) - TURN
CAMX, CAMY = math.cos(_ca), math.sin(_ca)             # towards the camera, in the plan
rng = random.Random(1173)


def seen(nx, ny):
    return nx * CAMX + ny * CAMY > 0.05


# ------------------------------------------------------------------ materials
def stone(name, base, vary, rough=0.72, bump=0.1, cav=0.55):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (2.5 * S), bump=bump, bump_scale=1.0 / (0.3 * S)), 0.01, cav)


def marble(name, base, vary, rough=0.3):
    return material(name, base, rough, vary=vary, vary_scale=1.0 / (0.4 * S), bump=0.03, bump_scale=1.0 / (0.2 * S))


MATS = {
    'istria': cavity(ashlar('vnIstria', '#e9e3d6', '#cbc2b1', '#e0d9ca', 1.3, 0.55, S), 0.012, 0.5),
    'back': cavity(material('vnBack', '#d6cdbd', 0.85, vary='#cbc1b0', vary_scale=1.0 / (2.0 * S)), 0.02, 0.5),
    'trim': stone('vnTrim', '#f2ede3', '#e8e2d5'),
    'pink': stone('vnPink', '#e3ab98', '#daa291', rough=0.7, bump=0.05),
    'lattice': stone('vnLattice', '#f4efe6', '#ebe5d9', rough=0.65),
    'glass': material('vnGlass', '#34475a', 0.22, vary='#425769', vary_scale=1.0 / (1.5 * S)),
    'door': material('vnDoor', '#5d4430', 0.6, vary='#4f3a28', vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)),
    'bronzeDoor': material('vnBronzeDoor', '#6e5b38', 0.4, vary='#5f4f31', vary_scale=1.0 / (0.5 * S), metallic=0.7),
    'dark': material('vnDark', '#4d443c', 0.9),
    'lead': cavity(material('vnLead', '#8f989e', 0.45, vary='#868f96', vary_scale=1.0 / (4.0 * S), metallic=0.3, bump=0.06,
                            bump_scale=1.0 / (0.4 * S)), 0.008, 0.65),
    'roll': material('vnRoll', '#a6aeb4', 0.4, metallic=0.35),
    'marble': cavity(ashlar('vnMarble', '#e8dfce', '#d4c9b5', '#ded4c1', 1.0, 0.7, S), 0.012, 0.5),
    'verde': marble('vnVerde', '#46715f', '#3b6151'),
    'grey': marble('vnCipollino', '#aab0a8', '#99a098'),
    'giallo': marble('vnGiallo', '#d9c38f', '#cbb27c'),
    'pav': marble('vnPavonazzetto', '#ede7e2', '#d8cdd0'),
    'mosaic': mosaic('vnMosaic', [(0.58, '#d8aa45'), (0.12, '#e8c766'), (0.1, '#b98a30'), (0.08, '#3c5e92'), (0.06, '#ebe3d2'),
                                  (0.06, '#6f8f6a')], scale=1.0 / (0.5 * S), mortar='#a88a45', rough=0.3),
    'mosaicUp': mosaic('vnMosaicUp', [(0.5, '#d9ab47'), (0.12, '#ecca6a'), (0.1, '#b38630'), (0.1, '#3a5d94'), (0.1, '#eee6d6'),
                                      (0.08, '#7b9a73')], scale=1.0 / (0.5 * S), mortar='#a88a45', rough=0.3),
    'starBlue': material('vnStarBlue', '#2d5190', 0.45),
    'gilt': material('vnGilt', '#d7aa4e', 0.3, metallic=0.85),
    'brick': cavity(material('vnBrick', '#b0593d', 0.85, vary='#9d4d35', vary_scale=1.0 / (1.2 * S), bump=0.12,
                             bump_scale=1.0 / (0.2 * S)), 0.01, 0.6),
    'drum': cavity(material('vnDrum', '#d3b58e', 0.8, vary='#c8a982', vary_scale=1.0 / (1.5 * S), bump=0.08,
                            bump_scale=1.0 / (0.25 * S)), 0.01, 0.6),
    'copper': cavity(material('vnCopper', '#62a089', 0.5, vary='#57917c', vary_scale=1.0 / (2.0 * S), metallic=0.2, bump=0.05,
                              bump_scale=1.0 / (0.3 * S)), 0.008, 0.7),
    'seam': material('vnSeam', '#7ab39d', 0.45, metallic=0.25),
    'bronze': material('vnBronze', '#5d5b4b', 0.4, metallic=0.75),
    'bell': material('vnBell', '#7c6b44', 0.35, metallic=0.8),
    'horse': material('vnHorse', '#b8904f', 0.35, vary='#8e7b52', vary_scale=1.0 / (0.3 * S), metallic=0.75),
    'statue': stone('vnStatue', '#ede6d8', '#dfd7c7', rough=0.7),
    'tile': cavity(material('vnTile', '#b86a4b', 0.8, vary='#a75f44', vary_scale=1.0 / (2.0 * S), bump=0.1,
                            bump_scale=1.0 / (0.25 * S)), 0.008, 0.65),
    'tileRidge': material('vnTileRidge', '#a85e43', 0.8),
    'rustic': cavity(ashlar('vnRustic', '#e2dccd', '#a39a89', '#d8d1c1', 1.2, 0.6, S), 0.015, 0.45),
    'iron': material('vnIron', '#44413c', 0.5, metallic=0.5),
    'gondola': material('vnGondola', '#28292d', 0.25, coat=0.6),
    'steel': material('vnSteel', '#cfd2d4', 0.3, metallic=0.9),
    'seat': material('vnSeat', '#2e4b7b', 0.6),
    'wood': material('vnWood', '#7a5532', 0.6),
    'flag': material('vnFlag', '#a8343a', 0.7),
    'mast': material('vnMast', '#8c6c4a', 0.6),
    'band': cavity(ashlar('vnBand', '#e8e3d7', '#c9c2b2', '#dfd9cb', 1.0, 0.5, S), 0.01, 0.6),
    'pole': striped('vnPole', ['#f1eee7', '#2c5896'], 'Z', 0.314 / (0.55 * S)),
    'granite': marble('vnGranite', '#9a948d', '#86807a', rough=0.45),
}
MATS['domeLead'] = banded(material('vnDomeLead', '#97a0a5', 0.42, vary='#8b9499', vary_scale=1.0 / (3.0 * S), metallic=0.3),
                          'Z', 0.314 / (1.3 * S), strength=0.25)
SETTS = cavity(ashlar('vnSetts', '#8d8983', '#6e6a65', '#86827c', 1.0, 0.5, S), 0.01, 0.6)
LAGOON = material('vnLagoon', '#3f8781', 0.08, vary='#48918a', vary_scale=4.0, coat=0.6, bump=0.1, bump_scale=60.0)
_turf = bpy.data.objects['turf']
_turf.data.materials[0] = LAGOON
_turf.data.materials[1] = hq.matte_twin(LAGOON)


# ------------------------------------------------------------------ shapes in a wall's plane (u along it, z up)
def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def ogee(uc, w, h1, rise, n=8, f=0.5):
    """An ogee arch's head from its left springing over its point to its right springing: a convex curve up from
    each springing (f of the half-width) turning into a concave one up to the point, `rise` above the springing."""
    hw = w / 2
    a1, a2, k = f * hw, (1.0 - f) * hw, rise / hw
    c = uc - hw + a1
    left = [(c + a1 * math.cos(math.pi - math.pi / 2 * i / n), h1 + k * a1 * math.sin(math.pi - math.pi / 2 * i / n)) for i in range(n + 1)]
    left += [(c + a2 * math.cos(1.5 * math.pi + math.pi / 2 * i / n), h1 + k * (a1 + a2 + a2 * math.sin(1.5 * math.pi + math.pi / 2 * i / n)))
             for i in range(1, n + 1)]
    return left + [(2 * uc - u, z) for u, z in reversed(left[:-1])]


def head(uc, w, h1, shape, n=12):
    """An opening's head from its left springing (uc - w/2, h1) over to its right: rect, round, seg, ogee or an
    equilateral pointed arch."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'round':
        return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    if shape == 'seg':
        rr = w * 0.9
        a0 = math.asin(hw / rr)
        return [(uc + rr * math.sin(-a0 + 2 * a0 * k / n), h1 - rr * math.cos(a0) + rr * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]
    if shape == 'ogee':
        return ogee(uc, w, h1, 0.75 * w, max(4, n // 2))
    m = n // 2
    left = [(uc + hw + w * math.cos(math.pi - math.pi / 3 * k / m), h1 + w * math.sin(math.pi - math.pi / 3 * k / m)) for k in range(m + 1)]
    return left + [(2 * uc - u, z) for u, z in reversed(left[:-1])]


def rise(w, shape):
    return {'rect': 0.0, 'round': w / 2, 'ogee': 0.75 * w, 'seg': w * 0.9 * (1 - math.cos(math.asin(0.5 / 0.9)))}.get(shape, 0.866 * w)


def circle(uc, zc, r, n=32):
    return [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def outline(uc, w, h0, h1, shape, grow=0.0):
    """An opening's closed outline, grown all round by `grow`."""
    return tidy([(uc - w / 2 - grow, h0 - grow), (uc + w / 2 + grow, h0 - grow)] + head(uc, w + 2 * grow, h1 + (grow if shape == 'rect' else 0.0), shape)[::-1])


def band(uc, wo, wi, z0, ho, hi, shape):
    """The U-shaped band between an outer opening (wo wide, springing at ho) and an inner one (wi, hi), open at z0."""
    return tidy([(uc - wo / 2, z0)] + head(uc, wo, ho, shape) + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + head(uc, wi, hi, shape)[::-1] + [(uc - wi / 2, z0)])


def quatrefoil(uc, zc, R, n=56):
    """Four round lobes about (uc, zc), reaching R."""
    dd, r = 0.55 * R, 0.45 * R
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        best = 0.0
        for c in range(4):
            s = dd * math.sin(t - c * math.pi / 2)
            if abs(s) < r:
                best = max(best, dd * math.cos(t - c * math.pi / 2) + math.sqrt(r * r - s * s))
        pts.append((uc + best * math.cos(t), zc + best * math.sin(t)))
    return pts


# ------------------------------------------------------------------ solids
def pierced(role, x, y, nx, ny, d0, d1, outer, holes=()):
    """A slab in a wall's plane from d0 to d1 out from (x, y), its outline `outer` (u, z), pierced right through by
    its holes: real openings, their reveals the slab's own depth."""
    loops = [lp for lp in [tidy(outer)] + [tidy(h) for h in holes] if len(lp) >= 3]
    flat = [p for lp in loops for p in lp]
    tris = tessellate_polygon([[(u, z, 0.0) for u, z in lp] for lp in loops])
    bm = K.bm(role)
    F = [bm.verts.new(PL.p(*at(x, y, nx, ny, u, d1), z)) for u, z in flat]
    B = [bm.verts.new(PL.p(*at(x, y, nx, ny, u, d0), z)) for u, z in flat]
    for a, b, c in tris:
        for vs in ((F[a], F[b], F[c]), (B[c], B[b], B[a])):
            try:
                bm.faces.new(vs)
            except ValueError:
                pass
    k = 0
    for lp in loops:
        n = len(lp)
        for i in range(n):
            j = (i + 1) % n
            try:
                bm.faces.new((F[k + i], F[k + j], B[k + j], B[k + i]))
            except ValueError:
                pass
        k += n


def wbox(role, x, y, nx, ny, u0, u1, d0, d1, z0, z1):
    """A box given in a wall's own terms (an upright wall along x or y)."""
    ax_, ay_ = at(x, y, nx, ny, u0, d0)
    bx_, by_ = at(x, y, nx, ny, u1, d1)
    K.box(role, ax_, ay_, bx_, by_, z0, z1)


SM = {}                                               # smooth solids of revolution, by role


def turned(role, x, y, z0, prof, segs=12):
    """A solid of revolution: (r, z above z0) from its foot up, a zero radius closing it to a point."""
    bm = SM.setdefault(role, bmesh.new())
    rings = []
    for r, z in prof:
        if r < 1e-4:
            rings.append([bm.verts.new(PL.p(x, y, z0 + z))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z0 + z)) for k in range(segs)])
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for k in range(segs):
            j = (k + 1) % segs
            if len(a) == 1:
                bm.faces.new((a[0], b[k], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[j], b[0]))
            else:
                bm.faces.new((a[k], a[j], b[j], b[k]))


def loft(role, rings):
    """Closed rings of plan points (x, y, z) joined into one solid, capped at both ends."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(rings[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def rod(role, a, b, w, h):
    """A bar w x h from a to b (plan metres with z), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    v = B - A
    side = v.cross(Vector((0, 0, 1)))
    if side.length < 1e-9:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(v).normalized()
    sw, shh = side * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(A + p) for p in (-sw - shh, sw - shh, sw + shh, -sw + shh)], [bm.verts.new(B + p) for p in (-sw - shh, sw - shh, sw + shh, -sw + shh)])


# ------------------------------------------------------------------ statues, filled in from the sourced scans at the end
STATUES = []                                          # (kind, x, y, z, height, turn, slim, squash)
SPAN = {'saint': 0.45, 'angel': 0.78, 'gilt': 0.78, 'mark': 0.6, 'horse': 2.0, 'lion': 1.5, 'lionGilt': 1.5, 'lionBronze': 1.5}


def statue(x, y, z, h, facing, kind='saint', fit=None, squash=1.0):
    """A figure h tall facing `facing` (radians); `fit` the width it must stand in, slimmed to it."""
    slim = 1.0 if fit is None else min(1.0, fit / (SPAN[kind] * h))
    STATUES.append((kind, x, y, z, h, facing + math.pi / 2, slim, squash))


def lion_relief(x, y, z, length, nx, ny, kind='lion', squash=0.4):
    """The winged lion standing side-on along a wall (its normal nx, ny), `length` long, flattened into a relief."""
    STATUES.append((kind, x, y, z, length / 1.48, math.atan2(nx, -ny), 1.0, squash))


# ------------------------------------------------------------------ openings filled in their walls
FW = 0.3                                              # a window's frame, lining its hole


def window(x, y, nx, ny, t, uc, w, h0, h1, shape, frame='trim', glass='glass', fw=FW, surround=0.2, sill=True, hood=False,
           rail=False, lights=1, bars=True, grille=None):
    """A real window in a wall t thick whose hole is cut fw wider all round: the frame lining the reveal and standing
    proud of the face, a moulded surround, the sill, the glass set back at the reveal's back with its glazing bars,
    mullions, a hood mould, a little balustrade across its foot, an iron grille."""
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    top = h1 + rise(w, shape)
    pierced(frame, x, y, nx, ny, -t + 0.02, 0.1, outline(uc, w, h0, h1, shape, fw - 0.01), [outline(uc, w, h0, h1, shape)])
    if surround:
        pierced(frame, x, y, nx, ny, -0.04, 0.06, outline(uc, w, h0, h1, shape, fw + surround), [outline(uc, w, h0, h1, shape, fw - 0.05)])
    gb = -t + 0.06
    R_(glass, gb - 0.04, gb + 0.02, outline(uc, w, h0, h1, shape, 0.03))
    if sill:
        R_(frame, -0.05, 0.28, quad(uc - w / 2 - fw - 0.22, h0 - fw - 0.2, uc + w / 2 + fw + 0.22, h0 - fw + 0.03))
    if hood and shape != 'rect':
        g = fw + surround
        R_(frame, -0.05, 0.22, band(uc, w + 2 * g + 0.36, w + 2 * g - 0.04, h1, h1, h1, shape))
    lw = w / lights
    for k in range(1, lights):
        u = uc - w / 2 + lw * k
        R_(frame, gb, gb + 0.2, quad(u - 0.08, h0, u + 0.08, h1 + 0.05))
    if lights > 1 and shape != 'rect':
        for k in range(lights):
            lc = uc - w / 2 + lw * (k + 0.5)
            R_(frame, gb, gb + 0.2, band(lc, lw + 0.02, max(0.15, lw - 0.2), h1, h1, h1, shape))
        rr = min(0.32 * w, (top - h1 - rise(lw, shape)) * 0.45)
        if rr > 0.2:
            zc = h1 + rise(lw, shape) + rr + 0.08
            pierced(frame, x, y, nx, ny, gb, gb + 0.2, circle(uc, zc, rr, 20), [quatrefoil(uc, zc, rr - 0.1, 24)])
    if bars:
        for k in range(1, int((h1 - h0) / 1.05) + 1):
            z = h0 + (h1 - h0) * k / (int((h1 - h0) / 1.05) + 1)
            R_(frame, gb, gb + 0.08, quad(uc - w / 2, z - 0.03, uc + w / 2, z + 0.03))
    if grille:
        for k in range(1, int(w / 0.3)):
            u = uc - w / 2 + w * k / int(w / 0.3)
            R_(grille, -t * 0.5 - 0.04, -t * 0.5 + 0.04, quad(u - 0.03, h0, u + 0.03, top))
        for k in range(1, int((top - h0) / 0.4)):
            z = h0 + (top - h0) * k / int((top - h0) / 0.4)
            R_(grille, -t * 0.5 - 0.06, -t * 0.5 + 0.06, quad(uc - w / 2, z - 0.03, uc + w / 2, z + 0.03))
    if rail:
        R_(frame, -0.28, -0.08, quad(uc - w / 2 - 0.02, h0 + 0.85, uc + w / 2 + 0.02, h0 + 1.0))
        n = max(2, int(w / 0.24))
        for k in range(n + 1):
            u = uc - w / 2 + 0.06 + (w - 0.12) * k / n
            R_(frame, -0.24, -0.12, quad(u - 0.05, h0, u + 0.05, h0 + 0.86))


def door(x, y, nx, ny, t, uc, w, h0, h1, shape, leaf='door', frame='trim', fw=0.25, panels=True):
    """A real door: its frame lining the reveal and standing proud, the leaves set back with their panels."""
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    pierced(frame, x, y, nx, ny, -t + 0.02, 0.12, outline(uc, w, h0, h1, shape, fw - 0.01), [outline(uc, w, h0, h1, shape)])
    gb = -t + 0.08
    R_(leaf, gb - 0.06, gb, outline(uc, w, h0, h1, shape, 0.03))
    if panels:
        hh = h1 - h0
        for s_ in (-1, 1):
            u0, u1 = sorted((uc + s_ * 0.08, uc + s_ * (w / 2 - 0.12)))
            R_(leaf, gb - 0.02, gb + 0.08, quad(u0, h0 + 0.2, u1, h0 + 0.45 * hh))
            R_(leaf, gb - 0.02, gb + 0.08, quad(u0, h0 + 0.55 * hh, u1, h1 - 0.15))


# ------------------------------------------------------------------ roofs laid in courses
def rect_ring(x0, y0, x1, y1, g):
    """A rectangle grown by g (shrunk when negative), its corners anticlockwise."""
    return [(x0 - g, y0 - g), (x1 + g, y0 - g), (x1 + g, y1 + g), (x0 - g, y1 + g)]


def course_roof(role, outer, inner, ze, run, rise_, n, lip=0.13):
    """A hipped roof in n courses, each course's foot standing proud of the one below: over the rectangle `outer`
    (x0, y0, x1, y1 of its eaves) and round the courtyard `inner` (its eaves, or None), rising `rise_` over `run`,
    its hips and valleys where the courses' corners meet."""
    bm = K.bm(role)

    def rings(f, dz):
        z = ze + rise_ * f + dz
        o = [bm.verts.new(PL.p(px, py, z)) for px, py in rect_ring(*outer, -run * f)]
        i = None
        if inner:
            i = [bm.verts.new(PL.p(px, py, z)) for px, py in rect_ring(*inner, run * f)]
        return o, i
    top = 1.0 - 0.15 / run
    for k in range(n):
        f0, f1 = k / n, min((k + 1) / n, top)
        Bo, Bi = rings(f0, -0.25)
        Lo, Li = rings(f0, lip)
        To, Ti = rings(f1, 0.0)
        pairs = [(Bo, Lo), (Lo, To)] + ([(Bi, Li), (Li, Ti), (To, Ti), (Bo, Bi)] if inner else [])
        for A, B_ in pairs:
            for j in range(4):
                bm.faces.new((A[j], A[(j + 1) % 4], B_[(j + 1) % 4], B_[j]))
        if not inner:
            bm.faces.new(To)
            bm.faces.new(Bo[::-1])


def slope_rolls(role, p0, p1, inward, ze, run, rise_, step, inner=False, w=0.17):
    """Batten rolls down one slope of a course_roof, from its eave line p0-p1 up to its hips and ridge (`inner`: a
    courtyard's slope, widening up to its valleys)."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    ix, iy = inward
    sl = rise_ / run
    s = (-run if inner else 0.0) + step / 2
    end = (L + run) if inner else L
    while s < end - step / 2 + 1e-6:
        d0, d1 = (max(0.0, -s, s - L) + 0.15, run - 0.12) if inner else (0.05, min(run, s, L - s) - 0.12)
        if d1 - d0 > 0.4:
            px, py = x0 + ux * s, y0 + uy * s
            rod(role, (px + ix * d0, py + iy * d0, ze + d0 * sl + 0.2), (px + ix * d1, py + iy * d1, ze + d1 * sl + 0.2), w, w)
        s += step


def ridge_rolls(role, outer, ze, run, rise_, w=0.38):
    """The rolls up a course_roof's outer hips and along its ridge."""
    zr = ze + rise_
    o, r = rect_ring(*outer, 0.0), rect_ring(*outer, -run + 0.15)
    for j in range(4):
        rod(role, (o[j][0], o[j][1], ze + 0.3), (r[j][0], r[j][1], zr + 0.12), w, w)
        a, b = r[j], r[(j + 1) % 4]
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 0.5:
            rod(role, (a[0], a[1], zr + 0.15), (b[0], b[1], zr + 0.15), w + 0.05, w)


# ================================================================== the Doge's Palace
CP = 2.4                                              # the portico's corner piers
Z_SP, Z_A = 4.6, 7.8                                  # the portico's arches spring at Z_SP; its band tops at Z_A (the loggia's floor)
Z_LS, Z_LT = 11.0, 13.5                               # the loggia's arches spring at Z_LS; its tracery tops at Z_LT
Z_W0, Z_W1 = 13.95, 25.0                              # the upper wall
Z_QC, Q_R = 12.68, 0.55                               # the quatrefoils
DEPTH = 5.0                                           # the portico's and the loggia's depth
MERLON = [(-0.45, 0.0), (0.45, 0.0), (0.45, 0.35), (0.62, 0.62), (0.28, 0.55), (0.28, 0.9), (0.12, 1.0), (0.0, 1.65), (-0.12, 1.0),
          (-0.28, 0.9), (-0.28, 0.55), (-0.62, 0.62), (-0.45, 0.35)]


def frame(ax, ay, bx, by):
    """A wall from a to b, its outward normal to the right: its middle, normal and half-length."""
    L = math.hypot(bx - ax, by - ay)
    return (ax + bx) / 2, (ay + by) / 2, (by - ay) / L, -(bx - ax) / L, L / 2


def cresting(x, y, nx, ny, u0, u1, z, skip=(), step=1.55):
    """The white cresting of leaf-shaped merlons along a wall's head."""
    n = max(1, int((u1 - u0) / step))
    for k in range(n):
        u = u0 + (u1 - u0) * (k + 0.5) / n
        if not any(a <= u <= b for a, b in skip):
            K.relief('trim', x, y, nx, ny, -0.38, -0.08, [(u + a, z + b) for a, b in MERLON])


def cornice(x, y, nx, ny, u0, u1, z, dentils=True, role='trim'):
    """A cornice under z stepping out in mouldings over a row of dentils."""
    R_ = lambda d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    R_(-0.3, 0.12, quad(u0 - 0.12, z - 0.85, u1 + 0.12, z - 0.62))
    if dentils:
        n = int((u1 - u0) / 0.55)
        for k in range(n):
            u = u0 + (u1 - u0) * (k + 0.5) / n
            R_(-0.1, 0.22, quad(u - 0.13, z - 0.62, u + 0.13, z - 0.42))
    R_(-0.3, 0.38, quad(u0 - 0.38, z - 0.42, u1 + 0.38, z - 0.18))
    R_(-0.3, 0.52, quad(u0 - 0.52, z - 0.18, u1 + 0.52, z))


def leafy(px, py, z, r, n=6, role='istria'):
    """A capital's crown of leaves."""
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        K.blob(role, px + r * math.cos(a), py + r * math.sin(a), z, r * 0.36, 0.8)


def lattice(x, y, nx, ny, u0, u1, z0, z1, keeps, P=2.5, hw=0.15):
    """The upper wall's white lattice standing out of its pink: lines both ways at 45 degrees, P apart, stopping
    short of the windows and balconies (keeps: (u0, z0, u1, z1) boxes)."""
    H = z1 - z0
    for sgn in (1, -1):
        for k in range(int(math.floor(-H / P)) - 1, int((u1 + H - u0) / P) + 2):
            a = u0 + k * P
            lo, hi = (max(u0 + hw, a), min(u1 - hw, a + H)) if sgn > 0 else (max(u0 + hw, a - H), min(u1 - hw, a))
            if hi - lo < 0.35:
                continue
            segs = [(lo, hi)]
            for ku0, kz0, ku1, kz1 in keeps:
                c0, c1 = (a + kz0 - z0, a + kz1 - z0) if sgn > 0 else (a + z0 - kz1, a + z0 - kz0)
                c0, c1 = max(c0, ku0 - hw), min(c1, ku1 + hw)
                if c1 <= c0:
                    continue
                nxt = []
                for s0, s1 in segs:
                    if c1 <= s0 or c0 >= s1:
                        nxt.append((s0, s1))
                        continue
                    if c0 > s0:
                        nxt.append((s0, c0))
                    if c1 < s1:
                        nxt.append((c1, s1))
                segs = nxt
            for s0, s1 in segs:
                if s1 - s0 > 0.35:
                    z_0, z_1 = (z0 + s0 - a, z0 + s1 - a) if sgn > 0 else (z0 + a - s0, z0 + a - s1)
                    K.relief('lattice', x, y, nx, ny, -0.03, 0.07, [(s0 - hw, z_0), (s0 + hw, z_0), (s1 + hw, z_1), (s1 - hw, z_1)])


def palace_front(ax, ay, bx, by, wins, balcony, oculi=()):
    """One of the palace's two fronts: the portico, the loggia and the upper wall with its windows (wins: (s from a,
    'big' or 'low')), oculi and the balcony's opening (s, shape), its lattice, cornice and cresting."""
    x, y, nx, ny, hl = frame(ax, ay, bx, by)
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    n = round((2 * hl - 2 * CP + 1.2) / 3.97)
    bay = (2 * hl - 2 * CP + 1.2) / n
    cols = [-hl + CP - 0.6 + bay * k for k in range(n + 1)]
    # the portico: pointed arches on stout columns with leafy capitals
    t = 0.9
    pts = [(-hl, -0.2), (-hl + CP, -0.2)]
    for k in range(n):
        pts += head((cols[k] + cols[k + 1]) / 2, bay - 1.2, Z_SP, 'pointed')
    pts += [(hl - CP, -0.2), (hl, -0.2), (hl, Z_A), (-hl, Z_A)]
    pierced('istria', x, y, nx, ny, -t, 0.0, pts)
    for k in range(n):
        R_('trim', -0.05, 0.12, band((cols[k] + cols[k + 1]) / 2, bay - 0.62, bay - 1.18, Z_SP, Z_SP, Z_SP, 'pointed'))
    for k in range(1, n):
        px, py = at(x, y, nx, ny, cols[k], -t / 2)
        turned('istria', px, py, 0.0, [(0.5, -0.2), (0.5, 3.45), (0.57, 3.62), (0.63, 3.78), (0.74, 4.25), (0.0, 4.25)], 14)
        K.box('istria', px - 0.62, py - 0.62, px + 0.62, py + 0.62, 4.25, Z_SP)
        leafy(px, py, 3.98, 0.66)
    R_('trim', -0.12, 0.28, quad(-hl - 0.28, Z_A - 0.3, hl + 0.28, Z_A + 0.04))
    # the loggia: slender columns behind their balustrade, ogee arches, quatrefoils cut through the tracery
    tl = 0.45
    lc = [-hl + CP - 0.6 + bay / 2 * j for j in range(2 * n + 1)]
    pts = [(-hl, Z_A), (-hl + CP - 0.35, Z_A)]
    for j in range(2 * n):
        a0 = -hl + CP - 0.35 if j == 0 else lc[j] + 0.25
        a1 = hl - CP + 0.35 if j == 2 * n - 1 else lc[j + 1] - 0.25
        pts += ogee((a0 + a1) / 2, a1 - a0, Z_LS, 0.75 * (a1 - a0), 6)
    pts += [(hl - CP + 0.35, Z_A), (hl, Z_A), (hl, Z_LT), (-hl, Z_LT)]
    pierced('istria', x, y, nx, ny, -tl, 0.0, pts, [quatrefoil(lc[j], Z_QC, Q_R) for j in range(1, 2 * n)])
    for j in range(1, 2 * n):
        pierced('trim', x, y, nx, ny, 0.0, 0.08, circle(lc[j], Z_QC, Q_R + 0.14, 32), [quatrefoil(lc[j], Z_QC, Q_R + 0.02)])
        px, py = at(x, y, nx, ny, lc[j], -tl / 2)
        turned('istria', px, py, Z_A, [(0.28, 0.0), (0.28, 0.2), (0.2, 0.32), (0.19, 2.6), (0.23, 2.7), (0.3, 3.05), (0.0, 3.05)], 12)
        K.box('istria', px - 0.27, py - 0.27, px + 0.27, py + 0.27, Z_A + 3.05, Z_LS)
    for j in range(2 * n):
        a0 = -hl + CP - 0.35 if j == 0 else lc[j] + 0.3
        a1 = hl - CP + 0.35 if j == 2 * n - 1 else lc[j + 1] - 0.3
        wbox('istria', x, y, nx, ny, a0, a1, -0.36, -0.09, Z_A + 0.88, Z_A + 1.03)
        wbox('istria', x, y, nx, ny, a0, a1, -0.33, -0.12, Z_A, Z_A + 0.12)
        m = max(2, int((a1 - a0) / 0.27))
        for k in range(m):
            u = a0 + (a1 - a0) * (k + 0.5) / m
            wbox('istria', x, y, nx, ny, u - 0.055, u + 0.055, -0.28, -0.17, Z_A + 0.12, Z_A + 0.88)
    R_('trim', -0.2, 0.25, quad(-hl - 0.25, Z_LT, hl + 0.25, Z_W0))
    # the upper wall: pink marble, its windows deep in white frames, the lattice standing out of it
    tw = 0.9
    holes, keeps, fills = [], [], []
    for s, kind in wins:
        u = s - hl
        w, h0, h1 = (2.3, 15.9, 19.8) if kind == 'big' else (2.3, 15.0, 18.2)
        holes.append(outline(u, w, h0, h1, 'pointed', FW))
        keeps.append((u - w / 2 - FW - 0.6, h0 - FW - 0.45, u + w / 2 + FW + 0.6, h1 + 0.866 * (w + 2 * FW + 0.76) + 0.3))
        fills.append((u, w, h0, h1))
    for s in oculi:
        u = s - hl
        holes.append(circle(u, 22.7, 0.85 + FW, 36))
        keeps.append((u - 1.7, 21.3, u + 1.7, 24.1))
    bu, bshape = balcony[0] - hl, balcony[1]
    holes.append(outline(bu, 3.0, 15.5, 20.3, bshape, 0.36))
    keeps.append((bu - 3.5, Z_W0 - 1.0, bu + 3.5, Z_W1 + 1.0))
    pierced('pink', x, y, nx, ny, -tw, 0.0, quad(-hl, Z_W0, hl, Z_W1), holes)
    for u, w, h0, h1 in fills:
        window(x, y, nx, ny, tw, u, w, h0, h1, 'pointed', hood=True, rail=True)
    for s in oculi:
        u = s - hl
        pierced('trim', x, y, nx, ny, -tw + 0.02, 0.1, circle(u, 22.7, 0.84 + FW, 36), [circle(u, 22.7, 0.85, 36)])
        pierced('trim', x, y, nx, ny, -0.04, 0.06, circle(u, 22.7, 1.05 + FW, 36), [circle(u, 22.7, 0.8 + FW, 36)])
        R_('glass', -tw + 0.02, -tw + 0.08, circle(u, 22.7, 0.88, 36))
        R_('trim', -tw + 0.08, -tw + 0.2, quad(u - 0.86, 22.64, u + 0.86, 22.76))
        R_('trim', -tw + 0.08, -tw + 0.2, quad(u - 0.06, 21.84, u + 0.06, 23.56))
    lattice(x, y, nx, ny, -hl + 0.55, hl - 0.55, Z_W0 + 0.05, Z_W1 - 0.85, keeps)
    cornice(x, y, nx, ny, -hl, hl, Z_W1)
    cresting(x, y, nx, ny, -hl + 0.5, hl - 0.5, Z_W1, skip=[(bu - 3.5, bu + 3.5)])
    return x, y, nx, ny, hl, cols, bay, bu


def portico_back(x, y, nx, ny, hl, cols, bay, lo, hi, flo, fhi):
    """The portico's and the loggia's back walls (their doors and windows real openings), the loggia's floor and
    ceiling, from u lo to hi."""
    xb, yb = at(x, y, nx, ny, 0.0, -DEPTH)
    doors, wins = [], []
    for k in range(len(cols) - 1):
        uc = (cols[k] + cols[k + 1]) / 2
        if lo + 1.6 < uc < hi - 1.6:
            (doors if k % 3 == 1 else wins).append(uc)
    pierced('back', xb, yb, nx, ny, -0.6, 0.0, quad(lo, -0.3, hi, Z_A), [outline(u, 1.7, 0.0, 3.3, 'round', 0.24) for u in doors]
            + [outline(u, 1.2, 2.2, 3.6, 'round', FW) for u in wins])
    for u in doors:
        door(xb, yb, nx, ny, 0.6, u, 1.7, 0.0, 3.3, 'round', frame='istria', fw=0.24)
    for u in wins:
        window(xb, yb, nx, ny, 0.6, u, 1.2, 2.2, 3.6, 'round', frame='istria', surround=0.12, grille='iron', bars=False)
    lw = [(cols[k] + cols[k + 1]) / 2 for k in range(len(cols) - 1) if k % 2 == 0 and lo + 1.6 < (cols[k] + cols[k + 1]) / 2 < hi - 1.6]
    pierced('back', xb, yb, nx, ny, -0.6, 0.0, quad(lo, Z_A, hi, Z_W0), [outline(u, 1.3, Z_A + 1.0, Z_A + 3.3, 'round', FW) for u in lw])
    for u in lw:
        window(xb, yb, nx, ny, 0.6, u, 1.3, Z_A + 1.0, Z_A + 3.3, 'round', frame='istria', surround=0.12)
    wbox('istria', x, y, nx, ny, flo, fhi, -0.85, -DEPTH - 0.1, Z_A - 0.45, Z_A)
    wbox('back', x, y, nx, ny, flo, fhi, -0.4, -DEPTH - 0.1, Z_LT - 0.25, Z_W0)


def court_face(ax, ay, bx, by):
    """A courtyard front: round arches on piers, the pointed loggia with its balustrade, and the white upper wall
    with two rows of windows, the lower under pediments."""
    x, y, nx, ny, hl = frame(ax, ay, bx, by)
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    n = round(2 * hl / 3.4)
    bay = 2 * hl / n
    ucs = [-hl + bay * (k + 0.5) for k in range(n)]
    for z0, z1, sp, shape, wd in ((-0.2, 6.8, 4.0, 'round', bay - 1.0), (6.8, 12.8, 9.4, 'pointed', bay - 0.9)):
        pts = [(-hl, z0)]
        for uc in ucs:
            pts += [(uc - wd / 2, z0)] + head(uc, wd, sp, shape) + [(uc + wd / 2, z0)]
        pts += [(hl, z0), (hl, z1), (-hl, z1)]
        pierced('istria', x, y, nx, ny, -0.8, 0.0, pts)
        for uc in ucs:
            R_('trim', -0.05, 0.1, band(uc, wd + 0.4, wd + 0.02, sp, sp, sp, shape))
        wbox('back', x, y, nx, ny, -hl, hl, -4.5, -5.6, z0, z1 + 0.4)
        wbox('istria', x, y, nx, ny, -hl, hl, -0.7, -4.5, z1 - 0.4, z1)
    for uc in ucs:
        a0, a1 = uc - (bay - 0.9) / 2, uc + (bay - 0.9) / 2
        wbox('istria', x, y, nx, ny, a0, a1, -0.6, -0.2, 7.7, 7.85)
        for k in range(int((a1 - a0) / 0.3)):
            u = a0 + 0.15 + 0.3 * k
            wbox('istria', x, y, nx, ny, u - 0.05, u + 0.05, -0.5, -0.3, 6.8, 7.7)
    holes, fills = [], []
    for uc in ucs:
        holes += [outline(uc, 1.3, 14.8, 17.4, 'rect', FW), outline(uc, 1.2, 19.6, 21.4, 'round', FW)]
    pierced('istria', x, y, nx, ny, -0.7, 0.0, quad(-hl, 12.8, hl, Z_W1), holes)
    for uc in ucs:
        window(x, y, nx, ny, 0.7, uc, 1.3, 14.8, 17.4, 'rect', surround=0.15)
        R_('trim', -0.05, 0.3, [(uc - 1.25, 17.98), (uc + 1.25, 17.98), (uc + 1.25, 18.12), (uc, 18.65), (uc - 1.25, 18.12)])
        window(x, y, nx, ny, 0.7, uc, 1.2, 19.6, 21.4, 'round', surround=0.15, hood=True)
    R_('trim', -0.15, 0.22, quad(-hl, 12.8, hl, 13.25))
    R_('trim', -0.1, 0.16, quad(-hl, 18.95, hl, 19.15))
    cornice(x, y, nx, ny, -hl, hl, Z_W1)
    cresting(x, y, nx, ny, -hl + 0.5, hl - 0.5, Z_W1)


def balcony_floor(x, y, nx, ny, bu):
    """A great balcony's floor on its corbels and its balustrade."""
    sx_, sy_ = at(x, y, nx, ny, bu, 0.0)
    K.side_prism('trim', sx_, sy_, nx, ny, 5.1, [(-0.1, 14.9), (1.5, 14.9), (1.5, 15.3), (-0.1, 15.3)])
    for du in (-2.0, 0.0, 2.0):
        cx_, cy_ = at(x, y, nx, ny, bu + du, 0.0)
        K.side_prism('trim', cx_, cy_, nx, ny, 0.45, [(-0.1, Z_W0), (0.3, Z_W0), (1.35, 14.9), (-0.1, 14.9)])
    wbox('trim', x, y, nx, ny, bu - 2.5, bu + 2.5, 1.22, 1.5, 16.25, 16.42)
    for s_ in (-1, 1):
        wbox('trim', x, y, nx, ny, bu + s_ * 2.42 - 0.1, bu + s_ * 2.42 + 0.1, 0.0, 1.5, 16.25, 16.42)
        for k in range(4):
            d = 0.25 + 0.3 * k
            wbox('trim', x, y, nx, ny, bu + s_ * 2.42 - 0.06, bu + s_ * 2.42 + 0.06, d - 0.06, d + 0.06, 15.3, 16.25)
    for k in range(18):
        u = bu - 2.35 + 4.7 * k / 17
        wbox('trim', x, y, nx, ny, u - 0.06, u + 0.06, 1.3, 1.42, 15.3, 16.25)


def niche_pier(x, y, nx, ny, u, z0, z1, niches, w=1.0, depth=0.75, kind='saint'):
    """A pier standing out of a wall, its front a slab with pointed niches cut into it, a statue in each under a
    little crocketed canopy."""
    px, py = at(x, y, nx, ny, u, 0.0)
    K.side_prism('trim', px, py, nx, ny, w, [(-0.2, z0), (depth - 0.32, z0), (depth - 0.32, z1), (-0.2, z1)])
    fx, fy = at(x, y, nx, ny, u, depth)
    nw = w - 0.4
    pierced('trim', fx, fy, nx, ny, -0.32, 0.0, quad(-w / 2, z0, w / 2, z1), [outline(0.0, nw, zs, zs + 1.75, 'pointed') for zs in niches])
    for zs in niches:
        K.relief('trim', fx, fy, nx, ny, -0.04, 0.16, [(-w / 2, zs + 1.75 + 0.5 * nw), (w / 2, zs + 1.75 + 0.5 * nw), (0.0, zs + 2.75 + 0.5 * nw)])
        K.blob('trim', *at(fx, fy, nx, ny, 0.0, 0.08), zs + 2.85 + 0.5 * nw, 0.15, 1.4)
        K.relief('trim', fx, fy, nx, ny, -0.32, -0.12, quad(-nw / 2, zs, nw / 2, zs + 0.12))
        statue(*at(fx, fy, nx, ny, 0.0, -0.2), zs + 0.12, 1.55, math.atan2(ny, nx), kind, fit=nw - 0.05)
    return px, py


def balcony_gothic(x, y, nx, ny, bu):
    """The balcony of 1404 on the water: the two-light window with its tracery, the balcony, the piers with their
    niches and pinnacles, the crocketed gable with its saint, and Justice over the cresting."""
    window(x, y, nx, ny, 0.9, bu, 3.0, 15.5, 20.3, 'pointed', fw=0.36, surround=0.22, sill=False, lights=2)
    balcony_floor(x, y, nx, ny, bu)
    for s_ in (-1, 1):
        niche_pier(x, y, nx, ny, bu + s_ * 3.0, Z_W0, 27.2, (16.6, 20.6))
        K.pinnacle(*at(x, y, nx, ny, bu + s_ * 3.0, 0.3), 27.2, 3.4, 0.85, shaft='trim', top='trim', crockets='trim')
    gx, gy = at(x, y, nx, ny, bu, 0.0)
    pierced('trim', gx, gy, nx, ny, -0.1, 0.42, [(-2.3, 24.2), (2.3, 24.2), (0.0, 28.4)], [outline(0.0, 1.0, 24.6, 26.0, 'pointed')])
    K.relief('trim', gx, gy, nx, ny, -0.4, -0.08, outline(0.0, 1.0, 24.6, 26.0, 'pointed', 0.06))
    statue(*at(gx, gy, nx, ny, 0.0, 0.1), 24.62, 1.3, math.atan2(ny, nx), 'saint', fit=0.9)
    for s_ in (-1, 1):
        for k in range(1, 7):
            f = k / 7.5
            K.blob('trim', *at(gx, gy, nx, ny, s_ * 2.3 * (1 - f), 0.16), 24.2 + 4.2 * f + 0.32, 0.27)
    K.blob('trim', *at(gx, gy, nx, ny, 0.0, 0.16), 28.75, 0.36, 1.5)
    wbox('trim', x, y, nx, ny, bu - 0.45, bu + 0.45, -0.1, 0.55, 28.3, 28.95)
    statue(*at(gx, gy, nx, ny, 0.0, 0.22), 28.95, 2.2, math.atan2(ny, nx), 'saint')


def balcony_renaissance(x, y, nx, ny, bu):
    """The balcony of 1536 on the Piazzetta: the window between pairs of columns, the entablature, the lion before
    the kneeling Doge in a sunk panel between volutes, the segmental pediment and Justice."""
    window(x, y, nx, ny, 0.9, bu, 3.0, 15.5, 20.3, 'round', fw=0.36, surround=0.22, sill=False, lights=2)
    balcony_floor(x, y, nx, ny, bu)
    for s_ in (-1, 1):
        for du in (2.2, 2.95):
            px, py = at(x, y, nx, ny, bu + s_ * du, 0.45)
            K.box('trim', px - 0.32, py - 0.32, px + 0.32, py + 0.32, Z_W0, 16.5)
            turned('trim', px, py, 16.5, [(0.25, 0.0), (0.25, 0.2), (0.19, 0.32), (0.17, 5.0), (0.25, 5.25), (0.0, 5.3)], 10)
            K.box('trim', px - 0.3, py - 0.3, px + 0.3, py + 0.3, 21.8, 22.0)
    wbox('trim', x, y, nx, ny, bu - 3.4, bu + 3.4, -0.1, 0.85, 22.0, 22.45)
    wbox('trim', x, y, nx, ny, bu - 3.55, bu + 3.55, -0.1, 1.0, 22.45, 22.75)
    gx, gy = at(x, y, nx, ny, bu, 0.0)
    pierced('trim', gx, gy, nx, ny, -0.1, 0.45, quad(-2.9, 22.75, 2.9, 25.6), [quad(-2.3, 23.0, 2.3, 25.25)])
    K.relief('trim', gx, gy, nx, ny, -0.35, -0.05, quad(-2.4, 22.95, 2.4, 25.3))
    lion_relief(*at(gx, gy, nx, ny, 0.5, -0.08), 23.0, 2.6, nx, ny, 'lion', 0.35)
    statue(*at(gx, gy, nx, ny, -1.6, -0.08), 23.0, 1.2, math.atan2(nx, -ny), 'saint', squash=0.6)
    for s_ in (-1, 1):
        K.blob('trim', *at(gx, gy, nx, ny, s_ * 3.15, 0.25), 23.5, 0.42, 1.3)
    K.relief('trim', gx, gy, nx, ny, -0.1, 0.55, [(-3.2, 25.6)] + head(0.0, 6.4, 25.6, 'seg', 12)[1:-1] + [(3.2, 25.6)])
    wbox('trim', x, y, nx, ny, bu - 0.45, bu + 0.45, -0.1, 0.55, 26.4, 26.85)
    statue(*at(gx, gy, nx, ny, 0.0, 0.22), 26.85, 2.2, math.atan2(ny, nx), 'saint')


def porta_della_carta():
    """The Porta della Carta between the palace and the basilica: the stepped doorway, the Doge kneeling before the
    lion in a sunk panel, the four-light traceried window, the niched piers with their pinnacles, the crocketed
    ogee with St Mark's roundel and Justice on top."""
    x, y, nx, ny = 0.0, 77.25, -1.0, 0.0
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    pts = [(-2.3, -0.2), (-1.85, -0.2)] + head(0.0, 3.7, 5.6, 'pointed') + [(1.85, -0.2), (2.3, -0.2), (2.3, 19.4), (-2.3, 19.4)]
    pierced('trim', x, y, nx, ny, -0.6, 0.0, pts, [quad(-1.8, 9.2, 1.8, 11.2), outline(0.0, 3.2, 11.9, 15.0, 'pointed', FW)])
    R_('trim', -0.6, -0.2, band(0.0, 3.72, 3.1, -0.2, 5.6, 5.6, 'pointed'))
    R_('trim', -0.6, -0.4, band(0.0, 3.12, 2.6, -0.2, 5.6, 5.6, 'pointed'))
    R_('dark', -3.3, -3.1, quad(-2.0, -0.2, 2.0, 9.0))
    R_('trim', -0.05, 0.14, band(0.0, 4.3, 3.72, 5.6, 5.6, 5.6, 'pointed'))
    R_('trim', -0.5, -0.3, quad(-1.85, 9.15, 1.85, 11.25))
    lion_relief(*at(x, y, nx, ny, 0.45, -0.38), 9.25, 2.3, nx, ny, 'lion', 0.3)
    statue(*at(x, y, nx, ny, -1.15, -0.36), 9.25, 1.15, math.atan2(nx, -ny), 'saint', squash=0.5)
    window(x, y, nx, ny, 0.6, 0.0, 3.2, 11.9, 15.0, 'pointed', lights=4, surround=0.2, hood=True)
    for s_ in (-1, 1):
        niche_pier(x, y, nx, ny, s_ * 3.0, -0.2, 19.4, (2.8, 8.2, 13.4), w=1.4, depth=0.9)
        K.pinnacle(*at(x, y, nx, ny, s_ * 3.0, 0.3), 19.4, 4.6, 1.1, shaft='trim', top='trim', crockets='trim')
    og = [(-2.3, 19.4)] + ogee(0.0, 4.6, 19.4, 5.4, 8)[1:-1] + [(2.3, 19.4)]
    pierced('trim', x, y, nx, ny, -0.35, 0.3, og, [circle(0.0, 21.2, 0.75, 24)])
    R_('trim', -0.3, -0.1, circle(0.0, 21.2, 0.8, 24))
    K.blob('trim', *at(x, y, nx, ny, 0.0, 0.0), 21.2, 0.5, 1.2)
    for p_ in og[3:-3:2]:
        K.blob('trim', *at(x, y, nx, ny, p_[0] * 1.06, 0.1), p_[1] + 0.25, 0.26)
    wbox('trim', x, y, nx, ny, -0.45, 0.45, -0.3, 0.4, 24.7, 25.1)
    statue(*at(x, y, nx, ny, 0.0, 0.05), 25.1, 2.3, math.atan2(ny, nx), 'saint')
    K.box('back', 0.6, 74.9, 22.0, 79.6, -0.2, 17.0)
    K.box('lead', 0.5, 74.8, 22.1, 79.7, 17.0, 17.35)


# ------------------------------------------------------------------ the palace put together
S_WINS = [(6.5, 'big'), (14.5, 'big'), (23.0, 'big'), (46.5, 'big'), (55.5, 'low'), (64.0, 'low')]
W_WINS = [(75.0 - yy, 'big') for yy in (6.5, 15.0, 23.5, 32.0, 52.0, 60.5, 69.0)]
sx_, sy_, snx, sny, shl, scols, sbay, sbu = palace_front(0.0, 0.0, 71.0, 0.0, S_WINS, (35.5, 'pointed'), oculi=(55.5, 64.0))
balcony_gothic(sx_, sy_, snx, sny, sbu)
wx_, wy_, wnx, wny, whl, wcols, wbay, wbu = palace_front(0.0, 75.0, 0.0, 0.0, W_WINS, (33.0, 'round'))
balcony_renaissance(wx_, wy_, wnx, wny, wbu)
portico_back(sx_, sy_, snx, sny, shl, scols, sbay, -shl + DEPTH, shl - CP, -shl + 0.85, shl - CP)
portico_back(wx_, wy_, wnx, wny, whl, wcols, wbay, -whl + CP, whl - DEPTH, -whl + CP, whl - 0.85)
wbox('istria', sx_, sy_, snx, sny, shl - CP, shl, 0.0, -DEPTH - 0.6, -0.2, Z_W0)
wbox('istria', wx_, wy_, wnx, wny, -whl, -whl + CP, 0.0, -DEPTH - 0.6, -0.2, Z_W0)
K.box('istria', 0.0, 0.0, CP, CP, -0.2, Z_A)
for bx0, by0, bx1, by1 in ((0.9, 5.55, 70.1, 22.0), (5.55, 0.9, 22.0, 74.1), (54.5, 0.9, 70.1, 74.1), (0.9, 58.5, 70.1, 74.1)):
    K.box('back', bx0, by0, bx1, by1, -0.2, Z_W1)
K.box('istria', 70.1, 0.0, 71.0, 75.0, WATER - 0.3, Z_W1)
K.box('istria', 0.0, 74.1, 71.0, 75.0, -0.2, Z_W1)
for fa, fb in (((71.0, 0.0), (71.0, 75.0)), ((71.0, 75.0), (0.0, 75.0))):
    fx_, fy_, fnx, fny, fhl = frame(*fa, *fb)
    cornice(fx_, fy_, fnx, fny, -fhl, fhl, Z_W1, dentils=False)
    cresting(fx_, fy_, fnx, fny, -fhl + 0.5, fhl - 0.5, Z_W1)
court_face(22.0, 53.0, 49.0, 53.0)
court_face(49.0, 53.0, 49.0, 22.0)
porta_della_carta()
# the corners: a column with its sculpture group, the angel over it, the twisted corner shaft, the corner pinnacle
for cx_, cy_, dx, dy in ((0.0, 0.0, -1.0, -1.0), (71.0, 0.0, 1.0, -1.0), (0.0, 75.0, -1.0, 1.0)):
    dx, dy = dx / math.sqrt(2.0), dy / math.sqrt(2.0)
    face_a = math.atan2(dy, dx)
    turned('istria', cx_, cy_, 0.0, [(0.62, -0.2), (0.62, 3.6), (0.8, 4.3), (0.0, 4.3)], 16)
    K.box('istria', cx_ - 0.85, cy_ - 0.85, cx_ + 0.85, cy_ + 0.85, 4.3, 4.6)
    for side in (-1, 1):
        statue(cx_ + dx * 0.55 - dy * 0.5 * side, cy_ + dy * 0.55 + dx * 0.5 * side, 4.6, 1.9, face_a, 'saint')
    statue(cx_ + dx * 0.45, cy_ + dy * 0.45, Z_A + 0.1, 2.5, face_a, 'angel')
    turned('trim', cx_, cy_, Z_W0, [(0.24, 0.0), (0.24, Z_W1 - Z_W0 - 0.85), (0.0, Z_W1 - Z_W0 - 0.85)], 10)
    for k in range(int((Z_W1 - Z_W0 - 1.0) / 0.45)):
        a = k * 1.1
        K.blob('trim', cx_ + 0.2 * math.cos(a), cy_ + 0.2 * math.sin(a), Z_W0 + 0.3 + 0.45 * k, 0.11)
    K.pinnacle(cx_ - dx * 0.4, cy_ - dy * 0.4, Z_W1, 4.2, 0.95, shaft='trim', top='trim', crockets='trim')
# the lead roofs round the courtyard: courses, batten rolls on the slopes we see, hip and ridge rolls
P_OUT, P_INN = (0.6, 0.6, 70.4, 74.4), (21.4, 21.4, 49.6, 53.6)
course_roof('lead', P_OUT, P_INN, 25.2, 10.4, 5.6, 5)
slope_rolls('roll', (0.6, 0.6), (70.4, 0.6), (0.0, 1.0), 25.2, 10.4, 5.6, 1.4)
slope_rolls('roll', (0.6, 74.4), (0.6, 0.6), (1.0, 0.0), 25.2, 10.4, 5.6, 1.4)
slope_rolls('roll', (21.4, 53.6), (49.6, 53.6), (0.0, 1.0), 25.2, 10.4, 5.6, 1.4, inner=True)
slope_rolls('roll', (49.6, 21.4), (49.6, 53.6), (1.0, 0.0), 25.2, 10.4, 5.6, 1.4, inner=True)
ridge_rolls('roll', P_OUT, 25.2, 10.4, 5.6)


# ================================================================== St Mark's Basilica
BX, BYC = -8.0, 104.0                                 # the front's face and its middle (u = BYC - y)
T_P = 2.2                                             # the portals' depth
PORTALS = [(-19.0, 6.0, 8.0, 2), (-10.0, 6.0, 8.0, 2), (0.0, 8.0, 8.6, 3), (10.0, 6.0, 8.0, 2), (19.0, 6.0, 8.0, 2)]
UPPER = [(-19.0, 6.0), (-10.0, 6.0), (0.0, 8.6), (10.0, 6.0), (19.0, 6.0)]
Z_T, Z_US = 15.0, 18.6                                # the terrace; the upper arches' springing
COLOURS = ('verde', 'grey', 'giallo', 'pav')


def balustrade(x, y, nx, ny, u0, u1, z, d0=-0.4, d1=0.05, role='trim'):
    wbox(role, x, y, nx, ny, u0, u1, d0, d1, z, z + 0.2)
    wbox(role, x, y, nx, ny, u0, u1, d0 - 0.02, d1 + 0.02, z + 1.0, z + 1.18)
    n = max(2, int((u1 - u0) / 0.35))
    for k in range(n + 1):
        u = u0 + 0.12 + (u1 - u0 - 0.24) * k / n
        wbox(role, x, y, nx, ny, u - 0.07, u + 0.07, (d0 + d1) / 2 - 0.07, (d0 + d1) / 2 + 0.07, z + 0.2, z + 1.0)


def basilica_lower():
    """The five deep portals stepping in, their bronze doors and lunette mosaics, the columns in two tiers on the
    piers, the cornice, the terrace's balustrade and the four horses."""
    x, y, nx, ny = BX, BYC, -1.0, 0.0
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    pts = [(-24.5, -0.2)]
    for uc, w, sp, n in PORTALS:
        pts += [(uc - w / 2, -0.2)] + head(uc, w, sp, 'round', 16) + [(uc + w / 2, -0.2)]
    pts += [(24.5, -0.2), (24.5, Z_T), (-24.5, Z_T)]
    pierced('marble', x, y, nx, ny, -T_P, 0.0, pts)
    xb, yb = at(x, y, nx, ny, 0.0, -T_P)
    for uc, w, sp, n in PORTALS:
        R_('trim', -0.05, 0.16, band(uc, w + 0.6, w + 0.02, sp, sp, sp, 'round'))
        for k in range(n):
            wo_k, wi_k = w - 0.7 * k + 0.02, w - 0.7 * (k + 1)
            R_('marble' if k % 2 == 0 else 'trim', -T_P, -0.45 * (k + 1), band(uc, wo_k, wi_k, -0.2, sp, sp, 'round'))
            rr = (wo_k + wi_k) / 4
            for j in range(1, 12):
                a = math.pi * j / 12
                K.blob('trim', *at(x, y, nx, ny, uc - rr * math.cos(a), -0.45 * (k + 1) + 0.03), sp + rr * math.sin(a), 0.15)
        wi = w - 0.7 * n
        wd, hd = (3.6, 6.0) if n == 3 else (2.6, 4.6)
        zl = hd + 0.7
        pierced('marble', xb, yb, nx, ny, -0.55, 0.0, quad(uc - w / 2 - 0.1, -0.3, uc + w / 2 + 0.1, Z_T),
                [outline(uc, wd, 0.0, hd, 'rect', 0.25), outline(uc, wi - 0.5, zl, sp, 'round')])
        door(xb, yb, nx, ny, 0.55, uc, wd, 0.0, hd, 'rect', leaf='bronzeDoor', frame='trim', fw=0.25)
        K.relief('mosaic', xb, yb, nx, ny, -0.5, -0.42, outline(uc, wi - 0.5, zl, sp, 'round', 0.03))
        K.relief('trim', xb, yb, nx, ny, -0.03, 0.14, band(uc, wi - 0.12, wi - 0.48, zl, sp, sp, 'round'))
        K.relief('trim', xb, yb, nx, ny, -0.03, 0.2, quad(uc - wi / 2 + 0.06, zl - 0.25, uc + wi / 2 - 0.06, zl + 0.02))
    piers = [(-24.5, -22.0), (-16.0, -13.0), (-7.0, -4.0), (4.0, 7.0), (13.0, 16.0), (22.0, 24.5)]
    for k, (p0, p1) in enumerate(piers):
        pc = (p0 + p1) / 2
        us = [pc - 0.85, pc, pc + 0.85] if p1 - p0 > 2.8 else [pc - 0.55, pc + 0.55]
        wbox('marble', x, y, nx, ny, p0 - 0.05, p1 + 0.05, 0.0, 0.75, -0.2, 0.6)
        wbox('trim', x, y, nx, ny, p0 - 0.1, p1 + 0.1, 0.0, 0.8, 6.55, 7.05)
        wbox('trim', x, y, nx, ny, p0 - 0.1, p1 + 0.1, 0.0, 0.7, 12.35, 12.8)
        for j, u in enumerate(us):
            turned(COLOURS[(k + j) % 4], *at(x, y, nx, ny, u, 0.38), 0.6,
                   [(0.32, 0.0), (0.32, 0.15), (0.25, 0.25), (0.24, 5.55), (0.33, 5.95), (0.0, 5.95)], 10)
            turned(COLOURS[(k + j + 2) % 4], *at(x, y, nx, ny, u, 0.33), 7.05,
                   [(0.27, 0.0), (0.27, 0.15), (0.21, 0.25), (0.2, 4.95), (0.28, 5.3), (0.0, 5.3)], 10)
        for zz in (13.3, ):
            R_('trim', -0.05, 0.12, circle(pc, zz + 0.45, 0.62, 20))
            R_('verde', 0.1, 0.16, circle(pc, zz + 0.45, 0.42, 20))
    cornice(x, y, nx, ny, -24.5, 24.5, Z_T + 0.05)
    K.box('marble', -5.8, 79.5, -4.0, 128.5, Z_T - 0.3, Z_T)
    balustrade(x, y, nx, ny, -24.5, 24.5, Z_T + 0.05)
    for k, u in enumerate((-4.3, -1.5, 1.5, 4.3)):
        K.box('marble', *at(x, y, nx, ny, u - 0.55, -0.7), *at(x, y, nx, ny, u + 0.55, -3.9), Z_T, Z_T + 0.9)
        statue(*at(x, y, nx, ny, u, -2.3), Z_T + 0.9, 1.85, math.pi + (0.2, -0.12, 0.12, -0.2)[k], 'horse')


def basilica_upper():
    """The upper arches (their mosaics and doors, the great window behind its grid of bars), the ogee crowns with
    their gilt crockets and statues, St Mark and his angels over the gilt lion on its starry field, the tabernacles."""
    x, y, nx, ny = at(BX, BYC, -1.0, 0.0, 0.0, -4.0) + (-1.0, 0.0)
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    face = math.atan2(ny, nx)
    pts = [(-24.5, Z_T)]
    for uc, w in UPPER:
        pts += [(uc - w / 2, Z_T)] + head(uc, w, Z_US, 'round', 16) + [(uc + w / 2, Z_T)]
    pts += [(24.5, Z_T), (24.5, 23.9), (-24.5, 23.9)]
    pierced('marble', x, y, nx, ny, -1.0, 0.0, pts)
    xb, yb = at(x, y, nx, ny, 0.0, -1.0)
    for uc, w in UPPER:
        R_('trim', -0.05, 0.16, band(uc, w + 0.7, w + 0.02, Z_T, Z_US, Z_US, 'round'))
        if w > 7.0:
            r = (w - 0.5) / 2
            pierced('marble', xb, yb, nx, ny, -0.6, 0.0, quad(uc - w / 2 - 0.1, Z_T - 0.3, uc + w / 2 + 0.1, 23.9), [outline(uc, w - 0.5, Z_T + 0.6, Z_US, 'round')])
            K.relief('glass', xb, yb, nx, ny, -0.56, -0.5, outline(uc, w - 0.5, Z_T + 0.6, Z_US, 'round', 0.03))
            for k in range(1, 9):
                u = uc - r + 2 * r * k / 9
                K.relief('trim', xb, yb, nx, ny, -0.5, -0.3, quad(u - 0.07, Z_T + 0.6, u + 0.07, Z_US + math.sqrt(max(0.0, r * r - (u - uc) ** 2)) - 0.05))
            zz = Z_T + 1.5
            while zz < Z_US + r - 0.3:
                hwz = r if zz <= Z_US else math.sqrt(r * r - (zz - Z_US) ** 2)
                K.relief('trim', xb, yb, nx, ny, -0.5, -0.3, quad(uc - hwz, zz - 0.07, uc + hwz, zz + 0.07))
                zz += 0.9
        else:
            pierced('marble', xb, yb, nx, ny, -0.6, 0.0, quad(uc - w / 2 - 0.1, Z_T - 0.3, uc + w / 2 + 0.1, 23.9),
                    [outline(uc, w - 0.6, 18.0, Z_US, 'round'), outline(uc, 1.8, Z_T + 0.05, 17.2, 'rect', 0.2)])
            K.relief('mosaicUp', xb, yb, nx, ny, -0.56, -0.48, outline(uc, w - 0.6, 18.0, Z_US, 'round', 0.03))
            K.relief('trim', xb, yb, nx, ny, -0.03, 0.14, band(uc, w - 0.25, w - 0.62, 18.0, Z_US, Z_US, 'round'))
            door(xb, yb, nx, ny, 0.6, uc, 1.8, Z_T + 0.05, 17.2, 'rect', leaf='bronzeDoor', frame='trim', fw=0.2)
        # the crown: an ogee over the arch, its tympanum carved, gilt crockets up its edges, a statue on its point
        wa = w + 0.7
        wo = wa + 0.8
        rc = wa / 2 + (7.0 if w > 7.0 else 4.6)
        og = ogee(uc, wo, Z_US, rc, 10, f=0.68)
        poly = og + [(uc + wa / 2, Z_US)] + head(uc, wa, Z_US, 'round', 16)[::-1][1:-1] + [(uc - wa / 2, Z_US)]
        holes = [quad(uc - 1.6, 23.95, uc + 1.6, 26.0)] if w > 7.0 else []
        pierced('trim', x, y, nx, ny, -0.8, 0.28, poly, holes)
        for i in range(2, len(og) - 2, 2):
            pu, pz = og[i]
            if abs(pu - uc) < 0.4:
                continue
            s_ = -1.0 if pu < uc else 1.0
            K.blob('gilt', *at(x, y, nx, ny, pu + s_ * 0.22, 0.1), pz + 0.22, 0.27, 0.9)
        apex = Z_US + rc
        if w > 7.0:
            R_('starBlue', -0.72, -0.62, quad(uc - 1.65, 23.9, uc + 1.65, 26.05))
            lion_relief(*at(x, y, nx, ny, uc, -0.45), 24.05, 2.6, nx, ny, 'lionGilt', 0.35)
            for k in range(14):
                K.blob('gilt', *at(x, y, nx, ny, uc + rng.uniform(-1.45, 1.45), -0.6), rng.uniform(24.0, 25.9), 0.07)
            statue(*at(x, y, nx, ny, uc, 0.0), apex - 0.2, 2.9, face, 'mark')
            for i in (len(og) // 4, 3 * len(og) // 4):
                pu, pz = og[i]
                statue(*at(x, y, nx, ny, pu, 0.0), pz - 0.1, 1.8, face, 'angel')
        else:
            for du, dz, rr in ((-1.2, 22.9, 0.42), (1.2, 22.9, 0.42), (0.0, 23.0, 0.5)):
                K.blob('trim', *at(x, y, nx, ny, uc + du, 0.3), dz, rr, 1.4)
            statue(*at(x, y, nx, ny, uc, 0.0), apex - 0.2, 2.2, face, 'saint')
    # the tabernacles between the crowns: a pier, four posts round a saint, gablets, a crocketed pinnacle
    for u in (-23.6, -14.5, -5.65, 5.65, 14.5, 23.6):
        px, py = at(x, y, nx, ny, u, 0.0)
        K.side_prism('marble', px, py, nx, ny, 1.0, [(-0.4, Z_T), (0.7, Z_T), (0.7, 23.9), (-0.4, 23.9)])
        for su in (-0.42, 0.42):
            for sd in (-0.25, 0.55):
                wbox('trim', x, y, nx, ny, u + su - 0.09, u + su + 0.09, sd - 0.09, sd + 0.09, 23.9, 27.0)
        wbox('trim', x, y, nx, ny, u - 0.58, u + 0.58, -0.42, 0.72, 27.0, 27.3)
        tx, ty = at(x, y, nx, ny, u, 0.72)
        K.relief('trim', tx, ty, nx, ny, -0.1, 0.06, [(-0.58, 27.3), (0.58, 27.3), (0.0, 28.4)])
        K.blob('gilt', *at(tx, ty, nx, ny, 0.0, 0.0), 28.5, 0.16, 1.3)
        K.pinnacle(*at(x, y, nx, ny, u, 0.15), 27.3, 3.6, 0.7, shaft='trim', top='trim', crockets='gilt')
        statue(*at(x, y, nx, ny, u, 0.15), 23.95, 2.1, face, 'saint', fit=0.66)


def basilica_south():
    """The narthex's south end by the Porta della Carta: a deep blind arch with its mosaic between columns, the
    cornice and the terrace's balustrade round the corner; the Pillars of Acre in front."""
    x, y, nx, ny, hl = frame(-8.0, 79.5, 0.0, 79.5)
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    pierced('marble', x, y, nx, ny, -0.6, 0.0, quad(-hl + 2.2, -0.2, hl, Z_T), [outline(1.0, 4.4, 0.6, 7.2, 'round')])
    R_('marble', -0.58, -0.52, outline(1.0, 4.4, 0.6, 7.2, 'round', 0.04))
    R_('mosaic', -0.52, -0.46, outline(1.0, 4.1, 6.0, 7.2, 'round'))
    R_('trim', -0.52, -0.4, quad(-1.05, 5.8, 3.05, 6.0))
    R_('trim', -0.05, 0.15, band(1.0, 5.1, 4.42, 0.6, 7.2, 7.2, 'round'))
    for u in (-1.75, 3.75):
        wbox('marble', x, y, nx, ny, u - 0.5, u + 0.5, 0.0, 0.7, -0.2, 0.6)
        turned('verde', *at(x, y, nx, ny, u, 0.35), 0.6, [(0.32, 0.0), (0.32, 0.15), (0.25, 0.25), (0.24, 5.9), (0.33, 6.3), (0.0, 6.3)], 10)
    cornice(x, y, nx, ny, -hl, hl, Z_T + 0.05)
    balustrade(x, y, nx, ny, -hl + 2.2, -hl + 4.0, Z_T + 0.05)
    for px, py in ((-6.3, 77.0), (-2.9, 77.0)):
        K.box('trim', px - 0.65, py - 0.65, px + 0.65, py + 0.65, 0.0, 0.45)
        K.box('trim', px - 0.5, py - 0.5, px + 0.5, py + 0.5, 0.45, 4.0)
        K.box('trim', px - 0.62, py - 0.62, px + 0.62, py + 0.62, 4.0, 4.4)
        for k in range(5):
            for fx, fy in ((-0.5, 0.0), (0.0, -0.5)):
                K.blob('trim', px + fx * 1.02, py + fy * 1.02, 0.9 + 0.65 * k, 0.17)


def dome(cx, cy, r, z0, scale):
    """A dome: its drum of sixteen faces, each a wall pierced by its arched window, pilaster strips at the corners and
    a cornice; the lead dome with its ribs; the open lantern on its posts, its onion, gilt ball and cross."""
    n = 16
    side = 2 * r * math.tan(math.pi / n)
    rc = r / math.cos(math.pi / n)
    z1 = z0 + 5.5 * scale
    for k in range(n):
        a = 2 * math.pi * k / n
        fnx, fny = math.cos(a), math.sin(a)
        fx, fy = cx + r * fnx, cy + r * fny
        if seen(fnx, fny):
            pierced('drum', fx, fy, fnx, fny, -0.7, 0.0, quad(-side / 2, z0, side / 2, z1), [outline(0.0, 0.85, z1 - 3.1, z1 - 1.5, 'round', 0.22)])
            window(fx, fy, fnx, fny, 0.7, 0.0, 0.85, z1 - 3.1, z1 - 1.5, 'round', fw=0.22, surround=0.12, bars=False)
        else:
            K.relief('drum', fx, fy, fnx, fny, -0.7, 0.0, quad(-side / 2, z0, side / 2, z1))
        ca, sa = math.cos(a + math.pi / n), math.sin(a + math.pi / n)
        K.relief('trim', cx + rc * ca, cy + rc * sa, ca, sa, -0.25, 0.14, quad(-0.28, z0, 0.28, z1))
    turned('trim', cx, cy, z1 - 0.1, [(rc + 0.32, 0.0), (rc + 0.32, 0.45), (0.0, 0.45)], 32)
    base = z1 + 0.3
    prof = [(rr * r / 6.2, zz * scale) for rr, zz in ((6.55, 0.0), (6.9, 1.2), (6.95, 2.4), (6.7, 3.8), (6.1, 5.3), (5.1, 6.7), (3.7, 7.9),
                                                              (2.2, 8.8), (1.0, 9.3), (0.0, 9.45))]
    lathe(f'vnDome{cx:.0f}{cy:.0f}', MATS['domeLead'], [(rr * S, zz * S) for rr, zz in prof], PL.p(cx, cy, base), segs=48, smooth=True)
    for k in range(24):
        a = 2 * math.pi * k / 24
        ca, sa = math.cos(a), math.sin(a)
        rib = [(rr + 0.06, zz) for rr, zz in prof if rr > 1.3]
        for (r0, h0), (r1, h1) in zip(rib, rib[1:]):
            rod('roll', (cx + r0 * ca, cy + r0 * sa, base + h0), (cx + r1 * ca, cy + r1 * sa, base + h1), 0.3, 0.3)
    zt = base + prof[-1][1] - 0.15
    turned('lead', cx, cy, zt - 0.3, [(1.0, 0.0), (1.0, 0.3), (0.0, 0.3)], 16)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        px, py = cx + 0.8 * math.cos(a), cy + 0.8 * math.sin(a)
        K.box('lead', px - 0.11, py - 0.11, px + 0.11, py + 0.11, zt, zt + 1.6)
    turned('lead', cx, cy, zt + 1.6, [(1.08, 0.0), (1.08, 0.25), (1.0, 0.25), (1.15, 0.6), (1.0, 1.05), (0.55, 1.55), (0.18, 1.95), (0.0, 2.1)], 16)
    K.blob('gilt', cx, cy, zt + 4.05, 0.36)
    K.box('gilt', cx - 0.07, cy - 0.07, cx + 0.07, cy + 0.07, zt + 4.3, zt + 5.9)
    K.box('gilt', cx - 0.07, cy - 0.5, cx + 0.07, cy + 0.5, zt + 5.2, zt + 5.34)


basilica_lower()
basilica_upper()
basilica_south()
K.box('marble', -5.2, 80.1, 0.0, 128.5, -0.2, Z_T)
K.box('marble', -2.35, 94.5, 23.0, 113.5, -0.2, 23.9)
K.box('marble', 23.0, 79.5, 41.0, 128.5, -0.2, 23.9)
K.box('marble', 41.0, 94.5, 58.0, 113.5, -0.2, 23.9)
for bx0, by0, bx1, by1 in ((0.0, 79.5, 23.0, 94.5), (0.0, 113.5, 23.0, 128.5), (41.0, 79.5, 58.0, 94.5), (41.0, 113.5, 54.0, 127.0)):
    K.box('marble', bx0, by0, bx1, by1, -0.2, 17.5)
    K.box('lead', bx0 - 0.2, by0 - 0.2, bx1 + 0.2, by1 + 0.2, 17.5, 17.8)
K.prism_x('lead', -2.6, 23.0, coursed_profile(94.2, 113.8, 23.9, 104.0, 26.4, 4))
K.prism_y('lead', 79.2, 128.8, coursed_profile(22.7, 41.3, 23.9, 32.0, 26.4, 4))
K.prism_x('lead', 41.0, 58.3, coursed_profile(94.2, 113.8, 23.9, 104.0, 26.4, 4))
for xx in [-1.9 + 1.4 * k for k in range(18)] + [41.7 + 1.4 * k for k in range(12)]:
    rod('roll', (xx, 94.4, 24.15), (xx, 103.85, 26.55), 0.16, 0.16)
for yy in [80.2 + 1.4 * k for k in range(35)]:
    rod('roll', (22.9, yy, 24.15), (31.85, yy, 26.55), 0.16, 0.16)
for cx_, cy_, r_, sc in ((12.0, 104.0, 6.2, 1.0), (32.0, 104.0, 6.8, 1.1), (51.0, 104.0, 6.2, 1.0), (32.0, 86.0, 6.0, 0.97), (32.0, 122.0, 6.0, 0.97)):
    dome(cx_, cy_, r_, 23.5, sc)


# ================================================================== the Campanile
CX_, CY_ = -27.0, 68.0                                # its middle
H_ = 5.6                                              # the shaft's half-width at its pilaster strips
BAYS = [(-3.9, -2.75), (-1.95, -0.4), (0.4, 1.95), (2.75, 3.9)]
FACES = ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0))


def campanile():
    """The brick shaft with its pilaster strips and the arches heading its sunk panels (slit windows in them), the
    white belfry open on its arcades round the bells, the attic with the lions and Justice, the copper spire laid in
    sheets with its seams, and the gilt angel."""
    K.box('istria', CX_ - 6.2, CY_ - 6.2, CX_ + 6.2, CY_ + 6.2, -0.2, 0.9)
    K.box('istria', CX_ - 5.95, CY_ - 5.95, CX_ + 5.95, CY_ + 5.95, 0.9, 1.6)
    K.box('trim', CX_ - 6.05, CY_ - 6.05, CX_ + 6.05, CY_ + 6.05, 1.6, 2.0)
    K.box('brick', CX_ - 4.9, CY_ - 4.9, CX_ + 4.9, CY_ + 4.9, 2.0, 50.0)
    for nx, ny in FACES:
        x, y = CX_ + nx * 4.9, CY_ + ny * 4.9
        vis = seen(nx, ny)
        for b0, b1 in BAYS:
            bc, bw = (b0 + b1) / 2, b1 - b0
            slits = [outline(bc, 0.32, z, z + 1.5, 'round', 0.0) for z in (9.0, 21.0, 33.0)] if vis else []
            pierced('brick', x, y, nx, ny, 0.0, 0.3, quad(b0, 2.0, b1, 47.0), slits)
        for u0, u1 in ((-5.6, -3.9), (-2.75, -1.95), (-0.4, 0.4), (1.95, 2.75), (3.9, 5.6)):
            wbox('brick', x, y, nx, ny, u0, u1, 0.0, 0.7, 2.0, 46.0)
        pts = [(-5.6, 50.0), (-5.6, 46.0)]
        for b0, b1 in BAYS:
            pts += [(b0, 46.0)] + head((b0 + b1) / 2, b1 - b0, 46.0, 'round', 10) + [(b1, 46.0)]
        pts += [(5.6, 46.0), (5.6, 50.0)]
        pierced('brick', x, y, nx, ny, 0.0, 0.7, pts)
        for b0, b1 in BAYS:
            K.relief('brick', x, y, nx, ny, 0.25, 0.42, band((b0 + b1) / 2, b1 - b0 + 0.02, b1 - b0 - 0.3, 45.5, 46.0, 46.0, 'round'))
        # the belfry: corner piers, three columns, the arcade's band, balustrades between
        bx, by = CX_ + nx * H_, CY_ + ny * H_
        pts = [(-5.6, 55.6)]
        for uc in (-3.0, -1.0, 1.0, 3.0):
            pts += [(uc - 0.82, 55.6)] + head(uc, 1.64, 55.6, 'round', 10) + [(uc + 0.82, 55.6)]
        pts += [(5.6, 55.6), (5.6, 58.4), (-5.6, 58.4)]
        pierced('trim', bx, by, nx, ny, -0.7, 0.0, pts)
        wbox('istria', bx, by, nx, ny, -5.6, -3.82, -1.4, 0.0, 50.6, 55.6)
        for uc in (-2.0, 0.0, 2.0):
            turned('trim', *at(bx, by, nx, ny, uc, -0.35), 50.6, [(0.34, 0.0), (0.34, 0.2), (0.26, 0.32), (0.24, 4.6), (0.36, 4.75), (0.36, 5.0), (0.0, 5.0)], 12)
        for u0, u1 in ((-3.82, -2.3), (-1.7, -0.3), (0.3, 1.7), (2.3, 3.82)):
            n = int((u1 - u0) / 0.32)
            K.relief('trim', bx, by, nx, ny, -0.5, -0.2, quad(u0, 50.6, u1, 50.8))
            K.relief('trim', bx, by, nx, ny, -0.52, -0.18, quad(u0, 51.6, u1, 51.78))
            for k in range(n):
                u = u0 + (u1 - u0) * (k + 0.5) / n
                K.relief('trim', bx, by, nx, ny, -0.42, -0.28, quad(u - 0.06, 50.8, u + 0.06, 51.6))
        cornice(bx, by, nx, ny, -5.6, 5.6, 50.6, dentils=vis, role='trim')
        cornice(bx, by, nx, ny, -5.6, 5.6, 59.0, dentils=vis, role='trim')
        # the attic: brick between white pilasters, a lion on two faces, Justice on the others
        ax_, ay_ = CX_ + nx * 5.2, CY_ + ny * 5.2
        for u0, u1 in ((-5.6, -4.5), (4.5, 5.6)):
            wbox('istria', ax_, ay_, nx, ny, u0, u1, -0.6, 0.4, 59.0, 66.4)
        if vis:
            K.relief('trim', ax_, ay_, nx, ny, -0.05, 0.75, quad(-3.6, 59.75, 3.6, 60.15))
            if ny != 0.0:
                lion_relief(*at(ax_, ay_, nx, ny, 0.0, 0.42), 60.15, 5.2, nx, ny, 'lion', 0.32)
            else:
                statue(*at(ax_, ay_, nx, ny, 0.0, 0.4), 60.15, 4.6, math.atan2(ny, nx), 'saint', squash=0.5)
                for s_ in (-1, 1):
                    lion_relief(*at(ax_, ay_, nx, ny, s_ * 2.3, 0.35), 60.15, 1.9, nx, ny, 'lion', 0.35)
            K.relief('trim', ax_, ay_, nx, ny, -0.05, 0.2, band(0.0, 8.0, 7.5, 59.75, 61.9, 61.9, 'round'))
        cornice(ax_, ay_, nx, ny, -5.6, 5.6, 67.0, dentils=vis)
    K.box('istria', CX_ - 5.6, CY_ - 5.6, CX_ + 5.6, CY_ + 5.6, 49.6, 50.6)
    K.box('trim', CX_ - 5.6, CY_ - 5.6, CX_ + 5.6, CY_ + 5.6, 58.4, 59.0)
    K.box('brick', CX_ - 5.2, CY_ - 5.2, CX_ + 5.2, CY_ + 5.2, 59.0, 66.9)
    # the bells on their frame
    K.box('wood', CX_ - 3.4, CY_ - 0.2, CX_ + 3.4, CY_ + 0.2, 57.2, 57.6)
    for k, (bu, br) in enumerate(((-2.4, 0.75), (-1.2, 0.95), (0.0, 1.2), (1.2, 0.95), (2.4, 0.75))):
        turned('bell', CX_ + bu, CY_, 57.2 - 1.9 * br, [(br, 0.0), (br * 0.95, 0.15 * br), (br * 0.7, 0.7 * br), (br * 0.62, 1.4 * br), (br * 0.4, 1.75 * br), (0.0, 1.9 * br)], 16)
    # the copper spire in courses of sheets, its seams and hip rolls, the angel
    course_roof('copper', (CX_ - 5.0, CY_ - 5.0, CX_ + 5.0, CY_ + 5.0), None, 67.0, 5.0, 27.4, 14, lip=0.11)
    for p0, p1, inward in (((CX_ - 5.0, CY_ - 5.0), (CX_ + 5.0, CY_ - 5.0), (0.0, 1.0)), ((CX_ - 5.0, CY_ + 5.0), (CX_ - 5.0, CY_ - 5.0), (1.0, 0.0))):
        slope_rolls('seam', p0, p1, inward, 67.0, 5.0, 27.4, 0.95, w=0.13)
    ridge_rolls('seam', (CX_ - 5.0, CY_ - 5.0, CX_ + 5.0, CY_ + 5.0), 67.0, 5.0, 27.4, w=0.3)
    turned('gilt', CX_, CY_, 93.45, [(0.5, 0.0), (0.5, 0.3), (0.3, 0.6), (0.0, 0.7)], 12)
    statue(CX_, CY_, 94.1, 3.8, math.atan2(CAMY, CAMX), 'gilt')


campanile()


# ================================================================== the Piazzetta's columns
def piazzetta_column(x, y, granite, beast):
    """A column on its three steps: the carved base, the granite shaft, the Veneto-Byzantine capital, the block it
    carries and the lion or St Theodore."""
    for k, (hw, z0, z1) in enumerate(((2.6, -0.2, 0.4), (2.15, 0.4, 0.8), (1.7, 0.8, 1.2))):
        K.box('istria', x - hw, y - hw, x + hw, y + hw, z0, z1)
    turned('istria', x, y, 1.2, [(1.35, 0.0), (1.35, 0.35), (1.15, 0.6), (1.15, 1.6), (1.0, 1.85), (1.0, 2.0), (0.0, 2.0)], 8)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        K.blob('istria', x + 1.18 * math.cos(a), y + 1.18 * math.sin(a), 2.1, 0.3, 1.3)
    turned(granite, x, y, 3.2, [(0.92, 0.0), (0.88, 0.3), (0.84, 5.0), (0.76, 11.0), (0.72, 11.6), (0.0, 11.6)], 24)
    turned('trim', x, y, 14.8, [(0.8, 0.0), (0.8, 0.2), (0.95, 0.6), (1.2, 1.15), (1.25, 1.35), (0.0, 1.35)], 16)
    leafy(x, y, 15.35, 0.95, 8, 'trim')
    K.box('trim', x - 1.25, y - 1.25, x + 1.25, y + 1.25, 16.15, 16.55)
    K.box('istria', x - 1.05, y - 1.05, x + 1.05, y + 1.05, 16.55, 17.3)
    if beast == 'lion':
        STATUES.append(('lionBronze', x, y, 17.3, 4.2 / 1.48, math.atan2(CAMX, -CAMY), 1.0, 1.0))
    else:
        K.box('istria', x - 0.55, y - 0.55, x + 0.55, y + 0.55, 17.3, 17.7)
        statue(x, y, 17.7, 3.4, math.atan2(CAMY, CAMX) + 0.35, 'mark')


piazzetta_column(-7.0, -11.0, 'granite', 'lion')
piazzetta_column(-33.0, -11.0, 'granite', 'theodore')


# ================================================================== the Libreria Marciana (its front's design on the faces the camera sees)
LX0, LY0, LX1, LY1 = -53.0, -1.0, -40.0, 52.0
L_DEEP = 4.4                                          # its portico's depth


def obelisk(x, y, z0, h, w):
    loft('istria', [[(x - w / 2, y - w / 2, z0), (x + w / 2, y - w / 2, z0), (x + w / 2, y + w / 2, z0), (x - w / 2, y + w / 2, z0)],
                    [(x - w / 5, y - w / 5, z0 + h), (x + w / 5, y - w / 5, z0 + h), (x + w / 5, y + w / 5, z0 + h), (x - w / 5, y + w / 5, z0 + h)]])
    K.blob('gilt', x, y, z0 + h + 0.15, w * 0.32)


def libreria_face(ax, ay, bx, by, nb):
    """Sansovino's front: the Doric arcade between its half-columns, the shops' doors behind, the triglyph frieze; the
    Ionic floor of arched windows on their balustrades between smaller columns; the deep frieze with its oval windows
    and garlands; the cornice, the balustrade with its statues."""
    x, y, nx, ny, hl = frame(ax, ay, bx, by)
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    face = math.atan2(ny, nx)
    bay = 2 * hl / nb
    cs = [-hl + bay * k for k in range(nb + 1)]
    mids = [-hl + bay * (k + 0.5) for k in range(nb)]
    aw = 0.56 * bay
    pts = [(-hl, -0.2)]
    for uc in mids:
        pts += [(uc - aw / 2, -0.2)] + head(uc, aw, 4.8, 'round', 12) + [(uc + aw / 2, -0.2)]
    pts += [(hl, -0.2), (hl, 9.6), (-hl, 9.6)]
    pierced('istria', x, y, nx, ny, -0.9, 0.0, pts)
    for uc in mids:
        R_('trim', -0.05, 0.12, band(uc, aw + 0.5, aw + 0.02, 4.8, 4.8, 4.8, 'round'))
        K.blob('trim', *at(x, y, nx, ny, uc, 0.12), 4.8 + aw / 2 + 0.3, 0.28, 1.4)
        for s_ in (-1, 1):
            K.blob('trim', *at(x, y, nx, ny, uc + s_ * (aw / 2 + 0.55), 0.05), 6.6, 0.32, 0.6)
            K.blob('trim', *at(x, y, nx, ny, uc + s_ * (aw / 2 + 0.95), 0.05), 6.35, 0.26, 0.6)
            R_('trim', -0.05, 0.1, quad(uc + s_ * (aw / 2) - 0.3, 4.5, uc + s_ * (aw / 2) + 0.3, 4.8))
    for u in cs:
        wbox('istria', x, y, nx, ny, u - 0.6, u + 0.6, 0.0, 0.75, -0.2, 0.4)
        turned('istria', *at(x, y, nx, ny, u, 0.18), 0.4, [(0.55, 0.0), (0.55, 0.2), (0.45, 0.35), (0.43, 6.6), (0.5, 6.75), (0.6, 7.0), (0.62, 7.2), (0.0, 7.2)], 16)
    R_('trim', -0.05, 0.85, quad(-hl - 0.3, 7.6, hl + 0.3, 8.1))
    R_('istria', -0.05, 0.7, quad(-hl - 0.25, 8.1, hl + 0.25, 8.9))
    n = int(2 * hl / 1.3)
    for k in range(n):
        u = -hl + 2 * hl * (k + 0.5) / n
        R_('trim', 0.6, 0.85, quad(u - 0.22, 8.1, u + 0.22, 8.9))
        if k < n - 1:
            K.blob('trim', *at(x, y, nx, ny, u + 2 * hl / n / 2, 0.72), 8.5, 0.18, 0.7)
    cornice(x, y, nx, ny, -hl - 0.3, hl + 0.3, 9.6)
    # the shops behind the arcade
    xb, yb = at(x, y, nx, ny, 0.0, -L_DEEP)
    pierced('back', xb, yb, nx, ny, -0.6, 0.0, quad(-hl, -0.3, hl, 8.0),
            [outline(uc, 1.6, 0.0, 3.4, 'rect', 0.2) for uc in mids] + [outline(uc, 1.3, 4.3, 5.4, 'rect', FW) for uc in mids])
    for uc in mids:
        door(xb, yb, nx, ny, 0.6, uc, 1.6, 0.0, 3.4, 'rect', frame='istria', fw=0.2)
        window(xb, yb, nx, ny, 0.6, uc, 1.3, 4.3, 5.4, 'rect', frame='istria', surround=0.1, grille='iron', bars=False)
    wbox('back', x, y, nx, ny, -hl, hl, -0.9, -L_DEEP, 7.4, 8.0)
    # the Ionic floor
    pts = [(-hl, 9.6), (hl, 9.6), (hl, 18.0), (-hl, 18.0)]
    holes = [outline(uc, 1.9, 10.75, 13.6, 'round', FW) for uc in mids]
    ovals = [[(uc + 0.6 * math.cos(2 * math.pi * k / 20), 17.0 + 0.36 * math.sin(2 * math.pi * k / 20)) for k in range(20)] for uc in mids]
    pierced('istria', x, y, nx, ny, -0.6, 0.0, pts, holes + ovals)
    R_('istria', -0.05, 0.5, quad(-hl - 0.2, 9.6, hl + 0.2, 10.55))
    for uc in mids:
        window(x, y, nx, ny, 0.6, uc, 1.9, 10.75, 13.6, 'round', surround=0.12, sill=False, rail=True, hood=True)
        for s_ in (-1, 1):
            turned('trim', *at(x, y, nx, ny, uc + s_ * 1.48, 0.12), 10.55, [(0.17, 0.0), (0.17, 0.12), (0.13, 0.2), (0.12, 2.9), (0.2, 3.05), (0.0, 3.05)], 10)
            K.blob('trim', *at(x, y, nx, ny, uc + s_ * 1.0, 0.05), 14.9, 0.3, 0.55)
        R_('glass', -0.56, -0.5, [(uc + 0.62 * math.cos(2 * math.pi * k / 20), 17.0 + 0.38 * math.sin(2 * math.pi * k / 20)) for k in range(20)])
        R_('trim', -0.04, 0.12, band(uc, 1.5, 1.22, 16.9, 16.9, 16.9, 'round'))
        for s_ in (-1, 1):
            for j in range(5):
                t = j / 4
                K.blob('trim', *at(x, y, nx, ny, uc + s_ * (0.85 + 0.6 * t), 0.12), 17.55 - 0.55 * math.sin(math.pi * t), 0.15)
    for u in cs:
        wbox('istria', x, y, nx, ny, u - 0.48, u + 0.48, 0.0, 0.6, 10.55, 11.2)
        turned('istria', *at(x, y, nx, ny, u, 0.16), 11.2, [(0.38, 0.0), (0.38, 0.15), (0.32, 0.25), (0.3, 4.35), (0.42, 4.5), (0.45, 4.65), (0.0, 4.65)], 16)
        K.blob('trim', *at(x, y, nx, ny, u, 0.45), 15.65, 0.2, 0.8)
        K.blob('trim', *at(x, y, nx, ny, u + 0.2, 0.42), 15.62, 0.16)
        K.blob('trim', *at(x, y, nx, ny, u - 0.2, 0.42), 15.62, 0.16)
    R_('trim', -0.05, 0.62, quad(-hl - 0.25, 15.85, hl + 0.25, 16.3))
    cornice(x, y, nx, ny, -hl - 0.3, hl + 0.3, 18.75)
    balustrade(x, y, nx, ny, -hl, hl, 18.75, 0.0, 0.42)
    for k, u in enumerate(cs):
        wbox('istria', x, y, nx, ny, u - 0.42, u + 0.42, -0.2, 0.62, 18.75, 20.05)
        if 0 < k < len(cs) - 1:
            statue(*at(x, y, nx, ny, u, 0.2), 20.05, 1.9, face, 'saint')


libreria_face(LX0, LY0, LX1, LY0, 3)
libreria_face(LX0, LY1, LX0, LY0, 14)
K.box('istria', LX1 - 0.6, LY0, LX1, LY0 + L_DEEP + 0.6, -0.2, 8.0)
K.box('istria', LX0, LY1 - 0.6, LX0 + L_DEEP + 0.6, LY1, -0.2, 8.0)
K.box('back', LX0 + 0.9, LY0 + L_DEEP, LX0 + L_DEEP, LY1 - 0.6, 7.4, 8.0)
K.box('back', LX0 + L_DEEP + 0.6, LY0 + L_DEEP + 0.6, LX1, LY1, -0.2, 9.6)
K.box('istria', LX0 + 0.6, LY0 + 0.6, LX1, LY1, 9.6, 18.75)
K.box('istria', LX1 - 0.5, LY0, LX1, LY1, -0.2, 18.75)
K.box('istria', LX0, LY1 - 0.5, LX1, LY1, -0.2, 18.75)
for ox, oy in ((LX0, LY0), (LX1, LY0), (LX0, LY1)):
    K.box('istria', ox - 0.5, oy - 0.5, ox + 0.5, oy + 0.5, 18.75, 20.05)
    obelisk(ox, oy, 20.05, 3.2, 0.7)
course_roof('lead', (LX0 + 0.5, LY0 + 0.5, LX1 - 0.3, LY1 - 0.3), None, 18.9, 6.0, 3.4, 4)
slope_rolls('roll', (LX0 + 0.5, LY0 + 0.5), (LX1 - 0.3, LY0 + 0.5), (0.0, 1.0), 18.9, 6.0, 3.4, 1.0)
slope_rolls('roll', (LX0 + 0.5, LY1 - 0.3), (LX0 + 0.5, LY0 + 0.5), (1.0, 0.0), 18.9, 6.0, 3.4, 1.0)
ridge_rolls('roll', (LX0 + 0.5, LY0 + 0.5, LX1 - 0.3, LY1 - 0.3), 18.9, 6.0, 3.4)


# ================================================================== the Prisons, the Bridge of Sighs and the Ponte della Paglia
PX0, PY0, PX1, PY1 = 80.5, -4.0, 93.0, 48.0


def voussoirs(x, y, nx, ny, uc, r, zc, a0, a1, n, depth, role='rustic', d0=-0.05, d1=0.16):
    """Rusticated voussoirs round an arch (radius r about (uc, zc), from angle a0 to a1), every other one longer."""
    for k in range(n):
        t0, t1 = a0 + (a1 - a0) * (k + 0.08) / n, a0 + (a1 - a0) * (k + 0.92) / n
        dd = depth * (1.25 if k % 2 else 1.0)
        K.relief(role, x, y, nx, ny, d0, d1, [(uc + r * math.cos(t0), zc + r * math.sin(t0)), (uc + r * math.cos(t1), zc + r * math.sin(t1)),
                                             (uc + (r + dd) * math.cos(t1), zc + (r + dd) * math.sin(t1)), (uc + (r + dd) * math.cos(t0), zc + (r + dd) * math.sin(t0))])


def prisons():
    """The New Prisons: a rusticated portico of three arches on the quay, the barred windows above between paired
    columns under their pediments, the cornice and the tiled roof; its side on the canal, barred too."""
    x, y, nx, ny, hl = frame(PX0, PY0, PX1, PY0)
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    mids = (-3.9, 0.0, 3.9)
    pts = [(-hl, -0.2)]
    for uc in mids:
        pts += [(uc - 1.3, -0.2)] + head(uc, 2.6, 3.6, 'round', 12) + [(uc + 1.3, -0.2)]
    pts += [(hl, -0.2), (hl, 6.6), (-hl, 6.6)]
    pierced('rustic', x, y, nx, ny, -0.8, 0.0, pts)
    for uc in mids:
        voussoirs(x, y, nx, ny, uc, 1.3, 3.6, 0.0, math.pi, 9, 0.6)
        R_('rustic', -0.05, 0.12, quad(uc - 1.62, 3.3, uc - 1.25, 3.6))
        R_('rustic', -0.05, 0.12, quad(uc + 1.25, 3.3, uc + 1.62, 3.6))
    for u in (-hl + 0.45, -1.95, 1.95, hl - 0.45):
        for k in range(6):
            R_('rustic', -0.02, 0.14 + 0.04 * (k % 2), quad(u - 0.45, 0.1 + 1.0 * k, u + 0.45, 0.95 + 1.0 * k))
    xb, yb = at(x, y, nx, ny, 0.0, -3.4)
    pierced('back', xb, yb, nx, ny, -0.6, 0.0, quad(-hl + 0.8, -0.3, hl - 0.8, 6.6),
            [outline(0.0, 1.5, 0.0, 3.2, 'round', 0.22), outline(-3.9, 1.0, 1.4, 2.6, 'rect', FW), outline(3.9, 1.0, 1.4, 2.6, 'rect', FW)])
    door(xb, yb, nx, ny, 0.6, 0.0, 1.5, 0.0, 3.2, 'round', frame='istria', fw=0.22)
    for uc in (-3.9, 3.9):
        window(xb, yb, nx, ny, 0.6, uc, 1.0, 1.4, 2.6, 'rect', frame='istria', surround=0.1, grille='iron', bars=False)
    wbox('back', x, y, nx, ny, -hl + 0.8, hl - 0.8, -0.8, -3.4, 5.9, 6.6)
    R_('istria', -0.05, 0.4, quad(-hl - 0.1, 6.6, hl + 0.1, 7.1))
    pierced('istria', x, y, nx, ny, -0.7, 0.0, quad(-hl, 7.1, hl, 15.0), [outline(uc, 1.5, 8.2, 10.9, 'rect', FW) for uc in mids])
    for k, uc in enumerate(mids):
        window(x, y, nx, ny, 0.7, uc, 1.5, 8.2, 10.9, 'rect', surround=0.14, grille='iron', bars=False)
        R_('trim', -0.05, 0.42, quad(uc - 1.35, 7.4, uc + 1.35, 7.85))
        R_('trim', -0.05, 0.36, quad(uc - 1.2, 11.35, uc + 1.2, 11.65))
        if k == 1:
            R_('trim', -0.05, 0.34, band(uc, 2.6, 2.0, 11.65, 11.65, 11.65, 'seg'))
        else:
            R_('trim', -0.05, 0.34, [(uc - 1.3, 11.65), (uc + 1.3, 11.65), (uc, 12.45)])
            R_('istria', 0.1, 0.3, [(uc - 0.95, 11.75), (uc + 0.95, 11.75), (uc, 12.25)])
    for u, pair in ((-5.85, (0.0,)), (-1.95, (-0.32, 0.32)), (1.95, (-0.32, 0.32)), (5.85, (0.0,))):
        for s_ in pair:
            turned('istria', *at(x, y, nx, ny, u + s_, 0.18), 7.1, [(0.22, 0.0), (0.22, 0.12), (0.17, 0.2), (0.16, 6.0), (0.24, 6.15), (0.0, 6.15)], 10)
    for zz in (13.25, ):
        R_('trim', -0.05, 0.4, quad(-hl - 0.2, zz, hl + 0.2, zz + 0.4))
    cornice(x, y, nx, ny, -hl - 0.2, hl + 0.2, 15.0)
    # the canal side: rusticated to the floor, barred windows; plain where the palace hides it
    x, y, nx, ny, hl = frame(PX0, PY1, PX0, PY0 + 0.8)
    pierced('rustic', x, y, nx, ny, -0.8, 0.0, quad(-hl, WATER - 0.3, hl, 6.6),
            [outline(u, 0.9, 1.5, 2.7, 'rect', FW) for u in (hl - 2.6, hl - 14.9)])
    for u in (hl - 2.6, hl - 14.9):
        window(x, y, nx, ny, 0.8, u, 0.9, 1.5, 2.7, 'rect', frame='istria', surround=0.1, grille='iron', bars=False)
    pierced('istria', x, y, nx, ny, -0.8, 0.0, quad(-hl, 6.6, hl, 15.0), [outline(u, 1.3, 8.2, 10.6, 'rect', FW) for u in (hl - 2.6, hl - 14.9)])
    for u in (hl - 2.6, hl - 14.9):
        window(x, y, nx, ny, 0.8, u, 1.3, 8.2, 10.6, 'rect', surround=0.12, grille='iron', bars=False, hood=False)
        K.relief('trim', x, y, nx, ny, -0.05, 0.34, quad(u - 1.05, 11.05, u + 1.05, 11.35))
    K.relief('istria', x, y, nx, ny, -0.05, 0.4, quad(-hl - 0.1, 6.6, hl + 0.1, 7.1))
    cornice(x, y, nx, ny, -hl, hl + 0.2, 15.0)
    K.box('back', PX0 + 0.8, PY0 + 0.7, PX1, PY1, 6.6, 15.0)
    K.box('back', PX0 + 0.8, PY0 + 3.4, PX1, PY1, -0.2, 6.6)
    K.box('rustic', PX1 - 0.8, PY0 + 0.8, PX1, PY0 + 3.4, -0.2, 6.6)
    course_roof('tile', (PX0 - 0.3, PY0 - 0.3, PX1 + 0.3, PY1 + 0.3), None, 15.0, 5.8, 3.0, 6)
    slope_rolls('tileRidge', (PX0 - 0.3, PY0 - 0.3), (PX1 + 0.3, PY0 - 0.3), (0.0, 1.0), 15.0, 5.8, 3.0, 0.45, w=0.15)
    slope_rolls('tileRidge', (PX0 - 0.3, PY1 + 0.3), (PX0 - 0.3, PY0 - 0.3), (1.0, 0.0), 15.0, 5.8, 3.0, 0.45, w=0.15)
    ridge_rolls('tileRidge', (PX0 - 0.3, PY0 - 0.3, PX1 + 0.3, PY1 + 0.3), 15.0, 5.8, 3.0, w=0.34)
    for cx_, cy_ in ((86.0, 10.0), (88.0, 30.0)):
        K.box('tile', cx_ - 0.5, cy_ - 0.4, cx_ + 0.5, cy_ + 0.4, 16.0, 19.3)
        K.box('tileRidge', cx_ - 0.65, cy_ - 0.55, cx_ + 0.65, cy_ + 0.55, 19.3, 19.6)


def segment_arc(xc, chord, rise_, z_spring, n=16):
    """A segmental arch's curve from its left springing to its right: (u, z) points."""
    R = (chord * chord / 4 + rise_ * rise_) / (2 * rise_)
    a0 = math.asin(chord / 2 / R)
    zc = z_spring + rise_ - R
    return [(xc + R * math.sin(-a0 + 2 * a0 * k / n), zc + R * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)], R, zc, a0


def bridge_of_sighs():
    """The enclosed white bridge from the palace to the prisons: its arch over the canal with its voussoirs and the
    mask on its key, the two windows behind their stone grilles, rusticated pilasters, the cornice and the scrolled
    crest with the doge's arms."""
    x, y, nx, ny, hl = frame(71.0, 1.5, 80.5, 1.5)
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    arc, R, zc, a0 = segment_arc(0.0, 2 * hl, 1.6, 2.6)
    top = [(u, 9.8 + 0.5 * math.cos(math.pi * u / (2 * hl))) for u in [hl - 2 * hl * k / 12 for k in range(13)]]
    outline_ = arc + top
    pierced('istria', x, y, nx, ny, -0.5, 0.0, outline_, [outline(u, 0.85, 5.4, 6.9, 'rect', FW) for u in (-1.7, 1.7)])
    for u in (-1.7, 1.7):
        window(x, y, nx, ny, 0.5, u, 0.85, 5.4, 6.9, 'rect', surround=0.14, grille='trim', bars=False)
        R_('trim', -0.05, 0.3, quad(u - 0.85, 7.25, u + 0.85, 7.5))
    voussoirs(x, y, nx, ny, 0.0, R, zc, math.pi / 2 - a0 + 0.02, math.pi / 2 + a0 - 0.02, 15, 0.55, 'trim', -0.05, 0.14)
    K.blob('trim', *at(x, y, nx, ny, 0.0, 0.18), 4.55, 0.32, 1.2)
    for u in (-hl + 0.35, hl - 0.35):
        for k in range(7):
            R_('rustic', -0.02, 0.2, quad(u - 0.35, 2.7 + 1.0 * k, u + 0.35, 3.55 + 1.0 * k))
    K.prism_y('istria', 1.95, 5.5, [(75.75 + u, z) for u, z in outline_])
    R_('trim', -0.05, 0.3, [(u, z + 0.05) for u, z in top] + [(u, z - 0.25) for u, z in reversed(top)])
    for s_ in (-1, 1):
        K.blob('trim', *at(x, y, nx, ny, s_ * 1.1, 0.1), 10.55, 0.35, 0.7)
        K.blob('trim', *at(x, y, nx, ny, s_ * 0.6, 0.1), 10.9, 0.28, 0.8)
    R_('trim', -0.05, 0.22, circle(0.0, 10.95, 0.5, 18))
    K.blob('trim', *at(x, y, nx, ny, 0.0, 0.1), 11.6, 0.25, 1.4)


def ponte_della_paglia():
    """The quay's bridge over the canal: its arch, the steps up and down, the balustrades of little columns."""
    arc, R, zc, a0 = segment_arc(75.75, 9.5, 1.95, WATER - 0.05)
    prof = [(69.0, -0.3), (71.0, -0.3)] + arc + [(80.5, -0.3), (82.5, -0.3)]
    run, rr = 0.85, 1.9 / 7
    east, west = [], []
    for i in range(7):
        east += [(82.5 - run * i, rr * i), (82.5 - run * i, rr * (i + 1))]
        west += [(69.0 + run * i, rr * i), (69.0 + run * i, rr * (i + 1))]
    prof += east + west[::-1]
    K.prism_y('istria', -15.8, -8.2, prof)
    x, y, nx, ny = 75.75, -15.8, 0.0, -1.0
    voussoirs(x, y, nx, ny, 0.0, R, zc, math.pi / 2 - a0 + 0.02, math.pi / 2 + a0 - 0.02, 17, 0.5, 'trim', -0.05, 0.12)

    def deck(u):
        return max(0.0, min(1.9, (6.75 - abs(u)) / (7 * run) * 1.9 + 0.12))
    for yy, d0 in ((-15.8, 0.0), (-8.5, 0.0)):
        us = [-6.75 + 13.5 * k / 40 for k in range(41)]
        line = [(75.75 + u, deck(u)) for u in us]
        K.prism_y('istria', yy, yy + 0.3, [(px, pz - 0.15) for px, pz in line] + [(px, pz + 0.3) for px, pz in reversed(line)])
        K.prism_y('istria', yy - 0.03, yy + 0.33, [(px, pz + 1.0) for px, pz in line] + [(px, pz + 1.2) for px, pz in reversed(line)])
        for k in range(38):
            u = -6.55 + 13.1 * (k + 0.5) / 38
            K.box('trim', 75.75 + u - 0.07, yy + 0.08, 75.75 + u + 0.07, yy + 0.22, deck(u) + 0.3, deck(u) + 1.0)
    for px in (69.0, 82.5):
        for yy in (-15.8, -8.5):
            K.box('istria', px - 0.25, yy - 0.05, px + 0.25, yy + 0.35, -0.1, 1.45)


prisons()
bridge_of_sighs()
ponte_della_paglia()


# ================================================================== the Procuratie Nuove's end, rising from the canal beside the Libreria
NX0, NY0, NX1, NY1 = -66.0, 52.0, -40.0, 64.0


def procuratie_face(ax, ay, bx, by, nb):
    """A face of the Procuratie Nuove's end on the water: its rusticated foot with water gates and barred windows,
    two floors of arched windows on their balustrades between half-columns, the frieze, cornice and balustrade."""
    x, y, nx, ny, hl = frame(ax, ay, bx, by)
    R_ = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    face = math.atan2(ny, nx)
    bay = 2 * hl / nb
    cs = [-hl + bay * k for k in range(nb + 1)]
    mids = [-hl + bay * (k + 0.5) for k in range(nb)]
    gate = mids[len(mids) // 2]
    holes = [outline(gate, 1.9, WATER + 0.1, 3.2, 'round', 0.24)] + [outline(u, 1.0, 1.6, 3.0, 'rect', FW) for u in mids if u != gate]
    pierced('rustic', x, y, nx, ny, -0.7, 0.0, quad(-hl, WATER - 0.4, hl, 6.4), holes)
    door(x, y, nx, ny, 0.7, gate, 1.9, WATER + 0.1, 3.2, 'round', frame='istria', fw=0.24)
    voussoirs(x, y, nx, ny, gate, 1.19, 3.2, 0.0, math.pi, 9, 0.5)
    for u in mids:
        if u != gate:
            window(x, y, nx, ny, 0.7, u, 1.0, 1.6, 3.0, 'rect', frame='istria', surround=0.1, grille='iron', bars=False)
    for k in range(6):
        R_('rustic', -0.02, 0.12, quad(-hl, WATER - 0.3 + 1.1 * k, -hl + 0.9, WATER + 0.65 + 1.1 * k))
        R_('rustic', -0.02, 0.12, quad(hl - 0.9, WATER - 0.3 + 1.1 * k, hl, WATER + 0.65 + 1.1 * k))
    R_('istria', -0.05, 0.5, quad(-hl - 0.2, 6.4, hl + 0.2, 7.0))
    floors = ((7.0, 7.9, 10.6, 12.6), (12.6, 13.5, 16.0, 17.8))
    pierced('istria', x, y, nx, ny, -0.6, 0.0, quad(-hl, 7.0, hl, 19.4), [outline(u, 1.6, f[1], f[2], 'round', FW) for f in floors for u in mids])
    for z0, w0, w1, z1 in floors:
        for u in mids:
            window(x, y, nx, ny, 0.6, u, 1.6, w0, w1, 'round', surround=0.12, sill=False, rail=True, hood=True)
            K.blob('trim', *at(x, y, nx, ny, u, 0.12), w1 + 1.15, 0.22, 1.3)
        for u in cs:
            turned('istria', *at(x, y, nx, ny, u, 0.15), z0, [(0.34, 0.0), (0.34, 0.15), (0.27, 0.25), (0.26, z1 - z0 - 0.45), (0.38, z1 - z0 - 0.3), (0.0, z1 - z0 - 0.3)], 14)
        R_('trim', -0.05, 0.55, quad(-hl - 0.2, z1 - 0.3, hl + 0.2, z1))
    cornice(x, y, nx, ny, -hl - 0.3, hl + 0.3, 19.4)
    balustrade(x, y, nx, ny, -hl, hl, 19.4, 0.0, 0.42)
    for k, u in enumerate(cs):
        wbox('istria', x, y, nx, ny, u - 0.42, u + 0.42, -0.2, 0.62, 19.4, 20.7)
        if 0 < k < len(cs) - 1:
            statue(*at(x, y, nx, ny, u, 0.2), 20.7, 1.9, face, 'saint')


procuratie_face(NX0, NY0, LX0, NY0, 3)
procuratie_face(NX0, NY1, NX0, NY0, 3)
K.box('istria', NX0 + 0.6, NY0 + 0.6, NX1, NY1, WATER - 0.4, 19.4)
K.box('istria', LX0, NY0, NX1, NY0 + 0.6, -0.2, 19.4)
K.box('istria', NX0, NY0, NX0 + 0.5, NY0 + 0.5, 19.4, 20.7)
obelisk(NX0, NY0, 20.7, 3.2, 0.7)
course_roof('lead', (NX0 + 0.5, NY0 + 0.5, NX1 - 0.3, NY1 - 0.3), None, 19.55, 5.6, 3.2, 4)
slope_rolls('roll', (NX0 + 0.5, NY0 + 0.5), (NX1 - 0.3, NY0 + 0.5), (0.0, 1.0), 19.55, 5.6, 3.2, 1.0)
slope_rolls('roll', (NX0 + 0.5, NY1 - 0.3), (NX0 + 0.5, NY0 + 0.5), (1.0, 0.0), 19.55, 5.6, 3.2, 1.0)
ridge_rolls('roll', (NX0 + 0.5, NY0 + 0.5, NX1 - 0.3, NY1 - 0.3), 19.55, 5.6, 3.2)


# ================================================================== the quays: trachyte setts, the Istrian bands in them, the kerbs and steps
PAVE = PL.p(0.0, 0.0, 0.0).z
slab('vnPaveW', SETTS, [PL.xy(x, y) for x, y in ((-55.5, -16.0), (71.0, -16.0), (71.0, 200.0), (-150.0, 200.0), (-150.0, 52.0), (-55.5, 52.0))],
     G - 0.004, PAVE)
slab('vnPaveE', SETTS, [PL.xy(x, y) for x, y in ((80.5, -16.0), (200.0, -16.0), (200.0, 200.0), (80.5, 200.0))], G - 0.004, PAVE)
for nm, poly in (('vnLagoonS', ((-200.0, -200.0), (200.0, -200.0), (200.0, -16.0), (-200.0, -16.0))),
                 ('vnCanal', ((-200.0, -16.0), (-55.5, -16.0), (-55.5, 52.0), (-200.0, 52.0))),
                 ('vnRio', ((71.0, -16.0), (80.5, -16.0), (80.5, 200.0), (71.0, 200.0)))):
    slab(nm, LAGOON, [PL.xy(x, y) for x, y in poly], G - 0.004, G + 0.0004)  # the water as ground, so the rim wraps in it
EDGE = 0.045                                          # the kerbs and bands stop where the paving does
K.clipped('istria', [(-55.9, -16.3), (70.6, -16.3), (70.6, -15.5), (-55.9, -15.5)], WATER - 0.25, 0.08, EDGE)
K.clipped('istria', [(-55.9, -16.3), (-55.1, -16.3), (-55.1, 52.0), (-55.9, 52.0)], WATER - 0.25, 0.08, EDGE)
K.clipped('istria', [(-150.0, 51.6), (NX0, 51.6), (NX0, 52.4), (-150.0, 52.4)], WATER - 0.25, 0.08, EDGE)
K.clipped('istria', [(70.4, -16.3), (71.2, -16.3), (71.2, 0.0), (70.4, 0.0)], WATER - 0.25, 0.08, EDGE)
K.clipped('istria', [(80.3, -16.3), (200.0, -16.3), (200.0, -15.5), (80.3, -15.5)], WATER - 0.25, 0.08, EDGE)
K.clipped('istria', [(80.3, -16.3), (81.1, -16.3), (81.1, -4.0), (80.3, -4.0)], WATER - 0.25, 0.08, EDGE)
for k, (y0, y1, zt) in enumerate(((-16.9, -16.25, -0.3), (-17.5, -16.85, -0.52))):
    K.box('istria', -24.6, y0, -15.4, y1, WATER - 0.3, zt)
OBST = [(-150.0, -16.0, -55.0, 52.0), (NX0, NY0, NX1, NY1), (0.0, 0.0, 71.0, 75.0), (-8.9, 79.0, 60.0, 135.0), (LX0 - 1.0, LY0 - 1.0, LX1 + 0.3, LY1 + 0.5), (CX_ - 6.6, CY_ - 6.6, CX_ + 6.6, CY_ + 6.6),
        (-9.9, -13.9, -4.1, -8.1), (-35.9, -13.9, -30.1, -8.1), (-7.3, 76.0, -1.9, 78.0), (0.0, 74.6, 23.0, 80.0), (69.0, -16.5, 82.5, -8.0),
        (71.0, -16.5, 80.5, 200.0), (PX0, PY0, PX1 + 0.5, PY1 + 0.5)]


def free(x, y, pad=0.3):
    return not any(x0 - pad < x < x1 + pad and y0 - pad < y < y1 + pad for x0, y0, x1, y1 in OBST) and PL.r(x, y) < PL.reach - 2.6


def band_line(ax, ay, bx, by, z1, w=0.45):
    """An Istrian band set in the setts from a to b, standing a hair proud, stopping short of what stands on them."""
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / 0.5))
    ux, uy = (bx - ax) / L, (by - ay) / L
    px, py = -uy * w / 2, ux * w / 2
    keep = [free(ax + (bx - ax) * (k + 0.5) / n, ay + (by - ay) * (k + 0.5) / n) for k in range(n)]
    run0 = None
    for k in range(n + 1):
        ok = k < n and keep[k]
        if ok and run0 is None:
            run0 = k
        elif not ok and run0 is not None:
            a, b = L * run0 / n, L * k / n
            if b - a > 0.8:
                K.clipped('band', [(ax + ux * a - px, ay + uy * a - py), (ax + ux * b - px, ay + uy * b - py), (ax + ux * b + px, ay + uy * b + py),
                                   (ax + ux * a + px, ay + uy * a + py)], -0.03, z1, EDGE)
            run0 = None


def band_grid(xs, ys):
    for x in xs:
        band_line(x, ys[0], x, ys[-1], 0.06)
    for y in ys:
        band_line(xs[0], y, xs[-1], y, 0.065)
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            for a, b in (((xm, y0), (x1, ym)), ((x1, ym), (xm, y1)), ((xm, y1), (x0, ym)), ((x0, ym), (xm, y0))):
                band_line(*a, *b, 0.055, 0.3)


band_grid([-39.6, -32.0, -24.0, -16.0, -8.0, -0.4], [-15.2, -6.0, 3.5, 13.0, 22.5, 32.0, 41.5, 51.0, 60.5, 70.0, 79.0])
band_grid([-50.0, -40.0, -32.0, -24.0, -16.0, -9.2], [79.0, 88.5, 98.0, 107.5, 117.0, 126.5])
band_grid([-0.4, 8.6, 17.6, 26.6, 35.6, 44.6, 53.6, 62.6, 69.6], [-15.2, -7.6, -0.4])
band_grid([-55.0, -47.5, -39.6], [-15.2, -6.0, -1.8])


# ================================================================== gondolas at their striped poles, and on the water
def gondola(x, y, a, rower=False):
    """A gondola a (radians) along its length, its bow there: the black hull lofted in sections, open over its floor,
    the steel ferro with its teeth at the bow, the seats, the gilt sea-horses, the forcola and, rowed, its oar."""
    L = 10.8
    ca, sa = math.cos(a), math.sin(a)

    def P(s, v, z=0.0):
        return (x + ca * s - sa * v, y + sa * s + ca * v, z)

    def top_at(t):
        return WATER + 0.5 + 0.45 * abs(t) ** 3 + (0.35 * t ** 8 if t > 0 else 0.0)
    rings = []
    for k in range(19):
        t = -1.0 + 2.0 * k / 18
        w = 0.06 + 0.66 * max(0.0, 1.0 - abs(t) ** 2.2) ** 0.75
        top = top_at(t)
        bot = WATER - 0.18 + 0.55 * abs(t) ** 2.5
        g = min(0.09, 0.4 * w)
        fl = max(bot + 0.06, top - 0.3)
        sec = [(-w, top), (-0.97 * w, top - 0.35 * (top - bot)), (-0.72 * w, bot + 0.1 * (top - bot)), (-0.25 * w, bot), (0.25 * w, bot),
               (0.72 * w, bot + 0.1 * (top - bot)), (0.97 * w, top - 0.35 * (top - bot)), (w, top), (w - g, top), (w - g, fl), (-w + g, fl), (-w + g, top)]
        rings.append([P(L / 2 * t, v, z) for v, z in sec])
    loft('gondola', rings)
    z0 = top_at(1.0) - 0.15
    ferro = [(5.2, z0), (5.6, z0 + 0.08), (5.72, z0 + 0.45), (5.6, z0 + 0.95), (5.78, z0 + 1.12), (5.42, z0 + 1.22), (5.28, z0 + 0.98),
             (5.36, z0 + 0.45), (5.16, z0 + 0.2)]
    K.relief('steel', x, y, -sa, ca, -0.045, 0.045, [(-s, z) for s, z in ferro][::-1])
    for j in range(6):
        zz = z0 + 0.18 + 0.12 * j
        K.relief('steel', x, y, -sa, ca, -0.04, 0.04, [(-5.6, zz), (-5.6, zz + 0.055), (-6.0, zz + 0.055), (-6.0, zz)])
    K.blob('steel', *P(-5.42, 0.0)[:2], top_at(-1.0) + 0.05, 0.13, 1.2)
    fx, fy, _ = P(0.0, 0.0)
    K.turned_box('wood', fx, fy, 4.0, 0.95, WATER + 0.18, WATER + 0.24, a)
    sx_, sy_, _ = P(-0.6, 0.0)
    K.turned_box('seat', sx_, sy_, 1.0, 1.0, WATER + 0.18, WATER + 0.62, a)
    sx_, sy_, _ = P(-1.2, 0.0)
    K.turned_box('seat', sx_, sy_, 0.25, 1.0, WATER + 0.62, WATER + 1.0, a)
    sx_, sy_, _ = P(0.9, 0.0)
    K.turned_box('seat', sx_, sy_, 0.55, 0.85, WATER + 0.18, WATER + 0.52, a)
    for v in (-0.72, 0.72):
        K.blob('gilt', *P(0.2, v)[:2], top_at(0.04) + 0.05, 0.13, 1.3)
    ox_, oy_, _ = P(-2.7, 0.6)
    K.turned_box('wood', ox_, oy_, 0.2, 0.14, top_at(-0.5) - 0.1, top_at(-0.5) + 0.62, a)
    if rower:
        rod('wood', P(-2.7, 0.62, top_at(-0.5) + 0.55), P(1.8, 1.9, WATER - 0.25), 0.11, 0.11)
        return [P(-4.25, 0.0, top_at(-0.79) - 0.08)]
    return []


def pole(x, y):
    turned('pole', x, y, WATER - 0.4, [(0.15, 0.0), (0.15, 4.4), (0.0, 4.4)], 12)
    K.blob('gilt', x, y, WATER + 4.15, 0.2)


ROWERS = []
for gx in (-24.0, -21.6, -19.2, -16.8, 13.0, 15.4, 17.8):
    gondola(gx, -23.0, -math.pi / 2)
for px in (-25.2, -22.8, -20.4, -18.0, -15.6, 11.8, 14.2, 16.6, 19.0):
    for py in (-18.3, -27.7):
        pole(px, py)
ROWERS += gondola(33.0, -31.5, math.pi, True)
ROWERS += gondola(52.0, -27.0, 0.25, True)
ROWERS += gondola(75.75, -1.2, math.pi / 2, True)
for gy in (16.0, 28.0, 40.0):
    gondola(-57.6, gy, math.pi / 2)
for py in (10.2, 22.0, 34.0, 45.8):
    pole(-59.1, py)


# ================================================================== people on the quays, in the porticoes, on the bridge
def step_z(x):
    u = abs(x - 75.75)
    if u <= 1.65:
        return 1.9
    i = int((6.75 - u) / 0.85)
    return 1.9 / 7 * (i + 1)


SPOTS = []
prng = random.Random(4417)
for (x0, x1, y0, y1), want in (((-45.0, 68.0, -14.8, -1.0), 30), ((-39.0, -1.0, -1.0, 78.0), 36), ((-50.0, -9.5, 79.0, 130.0), 16),
                               ((81.5, 96.0, -14.8, -5.0), 5)):
    got = 0
    for _ in range(4000):
        if got >= want:
            break
        x, y = prng.uniform(x0, x1), prng.uniform(y0, y1)
        if free(x, y, 1.0) and all(math.hypot(x - sx, y - sy) > 1.6 for sx, sy, *_ in SPOTS):
            SPOTS.append((x, y))
            got += 1
for k in range(6):
    SPOTS.append((0.9 + prng.uniform(0.0, 3.0), 5.0 + 11.0 * k + prng.uniform(0.0, 5.0)))
for k in range(5):
    SPOTS.append((6.0 + 12.0 * k + prng.uniform(0.0, 5.0), 0.9 + prng.uniform(0.0, 3.0)))
for k in range(4):
    SPOTS.append((-54.6 + prng.uniform(-0.3, 0.3), 4.0 + 12.0 * k + prng.uniform(0.0, 6.0)))
for k in range(4):
    SPOTS.append((LX0 + 1.4 + prng.uniform(0.0, 2.2), 6.0 + 11.0 * k + prng.uniform(0.0, 4.0)))
for x in (70.2, 72.6, 75.0, 76.8, 79.3):
    SPOTS.append((x, prng.uniform(-14.6, -9.4), step_z(x)))
K.people(SPOTS, PL.people_scale(1.5), seed=1931)
K.people(ROWERS, PL.people_scale(1.5), seed=77)


# ================================================================== build, the statues, turn the scene and render
K.build(MATS, 'vn')
for role, bm_ in SM.items():
    finish(f'vnTurned_{role}', bm_, MATS[role], smooth_sides=True)


def sourced_mesh(folder, cut, faces, mat, keep=None):
    src = import_model(folder, 'vn' + folder)
    if keep is not None:
        b = bmesh.new()
        b.from_mesh(src.data)
        bmesh.ops.delete(b, geom=[v for v in b.verts if not keep(v.co)], context='VERTS')
        bmesh.ops.holes_fill(b, edges=b.edges[:], sides=0)
        b.to_mesh(src.data)
        b.free()
    stand_sourced(src, cut=cut, turn=0.0, height=1.0, z=0.0, mat=None, report=False)
    if len(src.data.polygons) > faces:
        mod = src.modifiers.new('decimate', 'DECIMATE')
        mod.ratio = faces / len(src.data.polygons)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(src, do_unlink=True)
    me.materials.clear()
    me.materials.append(mat)
    for p in me.polygons:
        p.material_index = 0
        p.use_smooth = True
    return me


def recoloured(me, mat):
    out = me.copy()
    out.materials.clear()
    out.materials.append(mat)
    return out


MESHES = {'saint': sourced_mesh('madonnina', 0.34, 3000, MATS['statue']),
          'angel': sourced_mesh('winged-victory', 0.1, 3000, MATS['statue']),
          'mark': sourced_mesh('st-mark-statue', 0.0, 3000, MATS['statue']),
          'horse': sourced_mesh('equestrian-napoleon', 0.0, 4000, MATS['horse'], keep=lambda c: c.z > 36.5 and not (c.z > 63.0 and -13.0 < c.y < 13.0)),
          'lion': sourced_mesh('lion-of-st-mark', 0.0, 3000, MATS['trim'], keep=lambda c: c.z > 9.72)}
MESHES['gilt'] = recoloured(MESHES['angel'], MATS['gilt'])
MESHES['lionGilt'] = recoloured(MESHES['lion'], MATS['gilt'])
MESHES['lionBronze'] = recoloured(MESHES['lion'], MATS['bronze'])
for k, (kind, x, y, z, h, rot, slim, squash) in enumerate(STATUES):
    ob = bpy.data.objects.new(f'vnStatue{k}', MESHES[kind])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(h * S, 4) @ Matrix.Diagonal((slim, squash, 1.0, 1.0))

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
print('STATUES', len(STATUES), 'PEOPLE', len(SPOTS) + len(ROWERS))
render('venice')
