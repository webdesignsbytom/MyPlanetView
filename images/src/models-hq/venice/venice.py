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
    'porphyry': marble('vnPorphyry', '#6e4a52', '#62414a'),
}
MATS['domeLead'] = banded(material('vnDomeLead', '#97a0a5', 0.42, vary='#8b9499', vary_scale=1.0 / (3.0 * S), metallic=0.3),
                          'Z', 0.314 / (1.3 * S), strength=0.25)
SETTS = cavity(ashlar('vnSetts', '#8d8983', '#6e6a65', '#86827c', 1.0, 0.5, S), 0.01, 0.6)
LAGOON = material('vnLagoon', '#3f8781', 0.08, vary='#48918a', vary_scale=4.0, coat=0.6, bump=0.1, bump_scale=60.0)
_turf = bpy.data.objects['turf']
_turf.data.materials[0] = LAGOON
_turf.data.materials[1] = matte_twin(LAGOON)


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


def ogee(uc, w, h1, rise, n=8):
    """An ogee arch's head from its left springing over its point to its right springing: a convex curve up from
    each springing turning into a concave one up to the point, `rise` above the springing."""
    hw = w / 2
    a, k = hw / 2, rise / hw
    left = [(uc - hw + a + a * math.cos(math.pi - math.pi / 2 * i / n), h1 + k * a * math.sin(math.pi - math.pi / 2 * i / n)) for i in range(n + 1)]
    left += [(uc - hw + a + a * math.cos(1.5 * math.pi + math.pi / 2 * i / n), h1 + k * (2 * a + a * math.sin(1.5 * math.pi + math.pi / 2 * i / n)))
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
SPAN = {'saint': 0.45, 'angel': 0.78, 'gilt': 0.78, 'mark': 0.6, 'horse': 2.0, 'lion': 1.5, 'lionGilt': 1.5}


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
