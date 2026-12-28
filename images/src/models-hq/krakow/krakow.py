# Kraków's Main Market Square in the high-quality look (hq.py, parts.py), laid out in metres, drawn closer together
# to fit, and seen from the west over the square. The Cloth Hall across the middle: its neo-Gothic loggias of pointed
# arches on columns with their moulded archivolts, roundels in the spandrels and tiled lean-to roofs, the shops' doors
# and windows cut into the wall behind; the upper windows cut in under their cornices; the Renaissance attic of blind
# niches between pilasters crowned by its cresting of lunettes with their carved masks between little obelisks; the
# central entrance in its avant-corps, its arch cut deep in orders, and the end pavilion with its great gate and its
# scrolled gable; the hipped roof in tile courses with dormers. St Mary's Basilica behind, in brick with stone
# dressings: the west front between its two unequal towers, the Baroque porch, the great traceried window and the
# gable of blind niches; aisles, clerestory and the long chancel with its polygonal apse, every window cut in with its
# tracery, sill and hood, buttresses stepping up the walls, a little arched frieze under every eave; the steep roofs
# in tile courses; the taller tower's octagonal top storey, its spire laid in courses and ringed by eight turrets with
# the gilded crown, the shorter tower's belfry and its Renaissance helmet of ribbed cupolas and an open lantern among
# four little corner cupolas. The Town Hall Tower: Gothic brick on a stone plinth with its diagonal stone buttresses,
# deep portal, traceried windows, clocks, the gallery with its balustrade and pinnacles and the Baroque helmet. St
# Adalbert's Church in stone with its Baroque front and green dome on a windowed drum, lantern and cross. The Adam
# Mickiewicz Monument on its stepped granite pedestal (the figures are the scanned St John of Nepomuk, CC0, in
# bronze). The tenements along the square's east side: every window, shop window and portal cut in, frames, sills,
# hoods, string courses and cornices standing proud; Renaissance attics, scrolled gables, pediments; tiled roofs in
# courses with dormers and chimneys; plaster in many colours. The square in granite setts, its flower stalls, café
# parasols, lamps and visitors. The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P krakow.py -- krakow-1024.png 1024 krakow.blend [samples]
import itertools, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline, import_model, stand_sourced
from parts import *
from mathutils.geometry import tessellate_polygon

setup(base=False)
S = 0.017
PL = Plan(S)
K = Kit(PL)
UID = itertools.count()
TURN = math.radians(-20.0)                      # the plan turned on the tile, so the camera looks over the square from the west


def nm(prefix):
    return f'{prefix}{next(UID)}'


def shade(hexstr, f):
    h = hexstr.lstrip('#')
    return '#' + ''.join(f'{max(0, min(255, int(int(h[i:i + 2], 16) * f))):02x}' for i in (0, 2, 4))


# ------------------------------------------------------------------ materials
def plaster(name, colour):
    return cavity(material(name, colour, 0.86, vary=shade(colour, 0.94), vary_scale=1.0 / (2.0 * S), bump=0.06,
                           bump_scale=1.0 / (0.12 * S)), 0.012, 0.55)


def tiles(name, colour, dark, axis):
    return cavity(banded(material(name, colour, 0.72, vary=dark, vary_scale=1.0 / (5.0 * S), bump=0.1, bump_scale=1.0 / (0.2 * S)),
                         axis, 0.314 / (0.34 * S), strength=0.3), 0.012, 0.6)


def plain(name, colour, dark, rough=0.72, metallic=0.0):
    return cavity(material(name, colour, rough, vary=dark, vary_scale=1.0 / (3.0 * S), metallic=metallic, bump=0.08,
                           bump_scale=1.0 / (0.25 * S)), 0.012, 0.6)


SETTS = cavity(rubble('krSetts', '#a59d91', '#6c6760', 0.85, 0.85, S, rough=0.88, vary='#bab2a5', joint=0.1), 0.01, 0.6)
ROLES = {
    'cloth': plaster('krCloth', '#ecd8a6'),
    'stone': cavity(material('krStone', '#e6dcc4', 0.74, vary='#d8ccb2', vary_scale=1.0 / S, bump=0.12, bump_scale=1.0 / (0.1 * S)), 0.012, 0.55),
    'mask': cavity(material('krMask', '#d3c3a0', 0.7, vary='#c5b492', vary_scale=1.0 / S), 0.012, 0.5),
    'brick': cavity(ashlar('krBrick', '#a64b31', '#c59a82', '#8f3f29', 1.1, 0.4, S), 0.015, 0.5),
    'glass': material('krGlass', '#3e4c5a', 0.35, vary='#4a5a6a', vary_scale=1.0 / (1.5 * S)),
    'shade': material('krShade', '#302c27', 0.95),
    'door': material('krDoor', '#5e3c25', 0.7, vary='#4c301d', vary_scale=1.0 / (0.4 * S)),
    'iron': M['iron'], 'gold': M['gold'], 'white': M['white'], 'wood': M['wood'],
    'roofX': tiles('krRoofX', '#b9553b', '#a6472f', 'X'), 'roofY': tiles('krRoofY', '#b9553b', '#a6472f', 'Y'),
    'roofC': plain('krRoofC', '#b8553b', '#a4472f'), 'ridge': plain('krRidge', '#a9492f', '#98402a'),
    'slateY': tiles('krSlateY', '#646a70', '#565b61', 'Y'), 'slateC': plain('krSlateC', '#646a70', '#565b61'),
    'slateRidge': plain('krSlateRidge', '#53585e', '#4a4f55'),
    'copper': plain('krCopper', '#5f9c80', '#548f75', 0.5, 0.25), 'copperDark': plain('krCopperDark', '#4c806b', '#41705d', 0.5, 0.3),
    'bronze': material('krBronze', '#5a6b5b', 0.45, vary='#4b5b4d', vary_scale=1.0 / (0.5 * S), metallic=0.5),
    'granite': cavity(material('krGranite', '#a49f99', 0.7, vary='#97918b', vary_scale=1.0 / (0.3 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)), 0.01, 0.6),
    'adalbert': cavity(ashlar('krAdalbert', '#e2d9c4', '#bfb399', '#d4c9b0', 1.2, 0.5, S), 0.012, 0.55),
    'trim': cavity(material('krTrim', '#f4efe4', 0.7, vary='#e8e1d3', vary_scale=1.0 / S), 0.012, 0.6),
    'canvas': material('krCanvas', '#f2ecdf', 0.8, vary='#e6dfcf', vary_scale=1.0 / S),
    'flowers': mosaic('krFlowers', ((2, '#d8433b'), (2, '#f0c23a'), (1.5, '#e98fb4'), (1, '#9b59b6'), (1.2, '#f4f2ec'), (2, '#4f8a3a')), scale=240.0, mortar='#4f8a3a'),
    'lampGlass': material('krLampGlass', '#f6e7b4', 0.4),
    'band': cavity(material('krBand', '#6f6a64', 0.85, vary='#7c766f', vary_scale=1.0 / (0.6 * S), bump=0.08, bump_scale=1.0 / (0.2 * S)), 0.01, 0.6),
    'canvasG': material('krCanvasG', '#3f6d57', 0.8, vary='#376250', vary_scale=1.0 / S),
    'planter': plain('krPlanter', '#5b4a37', '#4f4030'),
    'shrub': material('krShrub', '#4e7f3a', 0.85, vary='#5f9145', vary_scale=1.0 / (0.5 * S)),
    'bucket': material('krBucket', '#8f9ba4', 0.4, vary='#7f8b94', vary_scale=1.0 / S, metallic=0.5),
    'fRed': material('krFRed', '#d8433b', 0.7), 'fYel': material('krFYel', '#f0c23a', 0.7), 'fPink': material('krFPink', '#ec93b8', 0.7),
    'fWhite': material('krFWhite', '#f6f3ec', 0.7), 'fPurple': material('krFPurple', '#8e5bb5', 0.7), 'fOrange': material('krFOrange', '#ef8a2e', 0.7),
    'horseW': material('krHorseW', '#ece7de', 0.7), 'horseB': material('krHorseB', '#6e4a31', 0.7), 'horseG': material('krHorseG', '#a8a29a', 0.7),
    'carK': plain('krCarK', '#3a3633', '#332f2c', 0.45), 'hood': material('krHood', '#403b37', 0.6), 'seat': material('krSeat', '#7b5a3c', 0.7),
    'wheel': material('krWheel', '#4a3d33', 0.6),
}
PALETTE = ['#e9c47e', '#f1e2c0', '#e3a58c', '#c8d7ad', '#b7cbe0', '#f1d3a6', '#e8b9b2', '#f5ecd9', '#dcc596', '#cfe1cf']
for _k, _c in enumerate(PALETTE):
    ROLES[f'p{_k}'] = plaster(f'krHouse{_k}', _c)

ground_tile(lambda x, y: 0.0, [SETTS], lambda z, nz, x, y: 0, rings=60, segs=600)        # the square's setts out to the rim
BEFORE = set(bpy.data.objects)


# ------------------------------------------------------------------ shapes on a wall
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def band(wo, ho, wi, hi, shape):
    return Kit.arch_band(wo, ho, wi, hi, shape)


def circle(uc, zc, r, n=24):
    return [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def arc2(cl, cr, R, zc, n=8):
    """An arch's curve in (u, z): two arcs of radius R about cl and cr (one centre: a round arch; apart: a pointed one), from the
    left springing up to the crown and down to the right springing."""
    m = (cl + cr) / 2
    th = math.acos(max(-1.0, min(1.0, (m - cl) / R)))
    pts = [(cl + R * math.cos(math.pi - (math.pi - th) * i / n), zc + R * math.sin(math.pi - (math.pi - th) * i / n)) for i in range(n + 1)]
    pts += [(cr + R * math.cos((math.pi - th) * (1 - i / n)), zc + R * math.sin((math.pi - th) * (1 - i / n))) for i in range(1, n + 1)]
    return pts


def arch(a, b, zc, k=0.5, t=0.0, n=8):
    """An arch over the span a..b springing at zc (k 0.5 round, more pointed), t metres outside its intrados."""
    R = k * (b - a)
    return arc2(a + R, b - R, R + t, zc, n)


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

    def prism(self, role, pts, d0, d1):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u, z, d1))) for u, z in pts], [bm.verts.new(PL.p(*self.F(u, z, d0))) for u, z in pts])

    def run(self, role, prof, u0, u1):
        """An outline of (d, z) points run along the face from u0 to u1: a cornice, a string course."""
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u0, z, d))) for d, z in prof], [bm.verts.new(PL.p(*self.F(u1, z, d))) for d, z in prof])

    def blob(self, role, u, z, d, r, squat=1.0):
        x, y = self.xy(u, d)
        K.blob(role, x, y, z, r, squat)

    def build(self, role, outline, t, d0=None):
        plate(K.bm(role), self.F, outline, self.holes, -t if d0 is None else d0, 0.0 if d0 is None else d0 + t)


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


def ribs(role, prof, x, y, z, n, rot, w, out=0.05):
    """Ribs standing on a solid of revolution: n of them up its profile, from the bearing rot."""
    for k in range(n):
        a = rot + 2 * math.pi * k / n
        c, s_ = math.cos(a), math.sin(a)
        pts = [(x + (r + out) * c, y + (r + out) * s_, z + zz) for r, zz in prof]
        for A, B in zip(pts, pts[1:]):
            beam(role, A, B, w)


# ------------------------------------------------------------------ openings, all cut into their walls
def window(f, u, z, w, h, shape='rect', frame='stone', glass='glass', dep=0.42, bars=True, sill=True, fw=0.2, hood=None):
    """A window cut into its wall: the glass set back `dep`, glazing bars before it, a frame standing proud round the hole, a
    sill under it and a hood over it: 'cornice' or 'pediment'."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(glass, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    if bars:
        f.prism(frame, quad(u - 0.055, z - 0.04, u + 0.055, z + h + 0.04), -dep - 0.03, -dep + 0.07)
        spring = h - (w / 2 if shape == 'round' else (0.62 * w if shape == 'pointed' else 0.0))
        zb = z + spring * (0.62 if shape == 'rect' else 0.75)
        f.prism(frame, quad(u - w / 2 - 0.04, zb - 0.05, u + w / 2 + 0.04, zb + 0.05), -dep - 0.03, -dep + 0.07)
    if fw:
        f.prism(frame, put(band(w + 2 * fw, h + fw, w + 0.04, h + 0.02, shape), u, z), -0.06, 0.13)
    if sill:
        f.prism(frame, quad(u - w / 2 - fw - 0.12, z - 0.2, u + w / 2 + fw + 0.12, z - 0.02), -0.1, 0.2)
    top = z + h + fw
    hw = w / 2 + fw + 0.2
    if hood == 'cornice':
        f.prism(frame, quad(u - hw, top + 0.02, u + hw, top + 0.24), -0.08, 0.26)
    elif hood == 'pediment':
        f.prism(frame, [(u - hw, top + 0.02), (u + hw, top + 0.02), (u, top + 0.02 + hw * 0.5)], -0.08, 0.24)


def half_ring(f, uc, zc, ro, ri, d0, d1, role='stone'):
    b = band(2 * ro, ro + 0.02, 2 * ri, ri + 0.02, 'round')
    f.prism(role, [(uc + a, zc + v) for a, v in b], d0, d1)
    f.prism(role, [(uc + a, zc - v) for a, v in b], d0, d1)


def tracery(f, u, z, w, h, dep, lights=2, role='stone'):
    """Mullions dividing a pointed window into lights under their own arches, a ring of tracery in its head."""
    d0, d1 = -dep - 0.03, -dep + 0.11
    wl = w / lights
    spring = h - 0.62 * w
    hs = spring + 0.62 * wl
    for k in range(1, lights):
        uu = u - w / 2 + wl * k
        f.prism(role, quad(uu - 0.08, z - 0.04, uu + 0.08, z + hs - 0.05), d0, d1)
    for k in range(lights):
        uu = u - w / 2 + wl * (k + 0.5)
        f.prism(role, put(band(wl + 0.02, hs, wl - 0.24, hs - 0.12, 'pointed'), uu, z), d0, d1)
    rr = min(0.3 * w, (h - hs) * 0.42)
    if rr > 0.25:
        half_ring(f, u, z + hs + rr * 0.95, rr, rr - 0.13, d0, d1, role)


def gothic(f, u, z, w, h, lights=2, frame='stone', dep=0.5, fw=0.28, hood=True):
    """A pointed window cut in, its frame, sill, tracery and hood mould."""
    window(f, u, z, w, h, 'pointed', frame, 'glass', dep, bars=lights < 2, fw=fw)
    if lights > 1:
        tracery(f, u, z, w, h, dep, lights, frame)
    if hood:
        f.prism(frame, put(band(w + 2 * fw + 0.55, h + fw + 0.32, w + 2 * fw + 0.12, h + fw + 0.08, 'pointed'), u, z), -0.05, 0.2)


def doorway(f, u, z, w, h, shape='round', frame='stone', dep=0.5, orders=2, step=True):
    """A doorway cut into its wall: the leaf set back with its iron straps, the surround in orders standing proud, a step."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism('door', put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    for zz in (0.55, min(h - 0.5, 0.55 + (h - 0.9) * 0.6)):
        f.prism('iron', quad(u - w / 2, z + zz, u + w / 2, z + zz + 0.07), -dep - 0.03, -dep + 0.04)
    for k in range(orders):
        wi, hi = w + 0.5 * k + 0.04, h + 0.28 * k + 0.02
        f.prism(frame, put(band(wi + 0.46, hi + 0.26, wi, hi, shape), u, z), -0.06, 0.12 + 0.1 * (orders - 1 - k))
    if step:
        f.prism(frame, quad(u - w / 2 - 0.4, z - 0.45, u + w / 2 + 0.4, z - 0.03), -0.2, 0.55)


def portal(f, u, z, w, h, orders=3, step=0.35, dstep=0.28, frame='stone', alt='stone', shape='pointed', back='door'):
    """A doorway cut deep into its wall, its orders of arches stepping in, the door (or the dark of a passage) far back."""
    sizes = [(w + 2 * step * k, h + 1.1 * step * k) for k in range(orders + 1)]
    wo, ho = sizes[-1]
    f.holes.append(put(window_outline(wo, ho, shape), u, z))
    rear = -dstep * orders - 0.45
    for k in range(orders, 0, -1):
        (a, b), (c, d) = sizes[k], sizes[k - 1]
        f.prism(frame if k % 2 else alt, put(band(a + 0.08, b + 0.04, c, d, shape), u, z), rear, -dstep * (orders - k) + 0.12)
    f.prism(back, put(offset_outline(window_outline(w, h, shape), 0.07), u, z), rear - 0.05, -dstep * orders - 0.15)
    f.prism(frame, quad(u - wo / 2 - 0.4, z - 0.45, u + wo / 2 + 0.4, z - 0.03), -0.3, 0.6)


def niche(f, role, u, z, w, h, shape='pointed', dep=0.3):
    """A blind niche: cut into the wall, its back the wall's own material."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(role, put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)


def roundel(f, role, uc, zc, r, dep=0.25, ring='stone'):
    """A blind roundel cut into the wall, a moulded ring round it."""
    f.holes.append(circle(uc, zc, r))
    f.prism(role, circle(uc, zc, r + 0.07), -dep - 0.12, -dep)
    half_ring(f, uc, zc, r + 0.2, r + 0.02, -0.05, 0.12, ring)


def belfry(f, u, z, w, h, frame='stone', dep=0.7):
    """A belfry opening cut through, dark behind its louvre boards, framed, on a sill."""
    out = window_outline(w, h, 'pointed')
    f.holes.append(put(out, u, z))
    f.prism('shade', put(offset_outline(out, 0.07), u, z), -dep - 0.12, -dep)
    for k in range(int((h - 0.62 * w - 0.4) / 0.45)):
        f.prism('door', quad(u - w / 2 - 0.03, z + 0.3 + 0.45 * k, u + w / 2 + 0.03, z + 0.42 + 0.45 * k), -dep + 0.05, -dep + 0.3)
    f.prism(frame, put(band(w + 0.5, h + 0.25, w + 0.04, h + 0.02, 'pointed'), u, z), -0.06, 0.13)
    f.prism(frame, quad(u - w / 2 - 0.35, z - 0.2, u + w / 2 + 0.35, z - 0.02), -0.1, 0.2)


def dial(f, uc, zc, r):
    """A clock: its white dial set back in a round hole, a stone ring round it, hour marks and gilded hands."""
    f.holes.append(circle(uc, zc, r, 32))
    f.prism('white', circle(uc, zc, r + 0.07, 32), -0.32, -0.18)
    half_ring(f, uc, zc, r + 0.34, r + 0.02, -0.05, 0.2, 'stone')
    for k in range(12):
        a = 2 * math.pi * k / 12
        cu, cz = uc + (r - 0.22) * math.cos(a), zc + (r - 0.22) * math.sin(a)
        f.prism('iron', quad(cu - 0.08, cz - 0.08, cu + 0.08, cz + 0.08), -0.22, -0.12)
    strip(f, 'gold', (uc, zc), (uc + 0.5 * r * math.cos(1.1), zc + 0.5 * r * math.sin(1.1)), 0.14, -0.22, -0.1)
    strip(f, 'gold', (uc, zc), (uc + 0.82 * r * math.cos(2.6), zc + 0.82 * r * math.sin(2.6)), 0.1, -0.2, -0.08)


def frieze(f, u0, u1, z, role='brick', size=1.1):
    """The little pointed arches of a brick frieze in relief under an eave."""
    n = max(2, int((u1 - u0) / size))
    sp = (u1 - u0) / n
    for k in range(n):
        f.prism(role, put(band(sp - 0.05, 0.75, sp - 0.35, 0.55, 'pointed'), u0 + sp * (k + 0.5), z), -0.05, 0.16)


def obelisk(f, u, z, d, s=1.0, role='stone'):
    """A little obelisk on a face's top: its pedestal and cap, a four-sided spike and a ball."""
    f.prism(role, quad(u - 0.3 * s, z - 0.05, u + 0.3 * s, z + 0.55 * s), d - 0.3 * s, d + 0.3 * s)
    f.prism(role, quad(u - 0.37 * s, z + 0.55 * s, u + 0.37 * s, z + 0.68 * s), d - 0.37 * s, d + 0.37 * s)
    hw = 0.2 * s
    pts = [f.xy(u + a, d + b) for a, b in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
    x, y = f.xy(u, d)
    K.polygon_roof(role, pts, (x, y, z + 2.0 * s), z + 0.66 * s)
    f.blob(role, u, z + 2.08 * s, d, 0.15 * s)


def lunette(f, uc, z, r, d, s=1.0):
    """A lunette of the cresting with its carved mask: a half disc on a little base, the face with its nose and curls."""
    pts = [(uc - r - 0.12 * s, z - 0.05), (uc + r + 0.12 * s, z - 0.05), (uc + r + 0.12 * s, z + 0.2 * s)]
    pts += [(uc + r * math.cos(math.pi * k / 10), z + 0.2 * s + r * math.sin(math.pi * k / 10)) for k in range(11)]
    pts += [(uc - r - 0.12 * s, z + 0.2 * s)]
    f.prism('stone', pts, d - 0.22 * s, d + 0.18 * s)
    zc = z + 0.2 * s + r * 0.42
    f.blob('mask', uc, zc, d + 0.18 * s + r * 0.12, r * 0.46, 1.2)
    f.blob('mask', uc, zc - 0.06 * r, d + 0.18 * s + r * 0.55, r * 0.14)
    for sg in (-1, 1):
        f.blob('mask', uc + sg * r * 0.5, zc + r * 0.28, d + 0.2 * s, r * 0.2)
    f.blob('stone', uc, z + 0.2 * s + r + 0.12 * s, d, 0.13 * s)


def crest(f, u0, u1, n, z, d=-0.45, s=1.0):
    """The attic's cresting from u0 to u1: n lunettes, each with its mask, between n + 1 obelisks."""
    sp = (u1 - u0) / n
    for k in range(n + 1):
        obelisk(f, u0 + sp * k, z, d, s)
    for k in range(n):
        lunette(f, u0 + sp * (k + 0.5), z, min(0.78 * s, sp * 0.33), d, s)


def volute_gable(uc, hw, z0, rise, n=6):
    """A Renaissance gable's top over a front, from its right foot (uc + hw, z0) round to its left foot: a scroll stepping in
    each side, a convex shoulder and a rounded top."""
    right = [(hw, 0.0), (hw, 0.12 * rise)]
    right += [(hw + 0.45 * hw * math.cos(a), 0.45 * rise + 0.33 * rise * math.sin(a)) for a in
              (1.5 * math.pi - 0.5 * math.pi * k / n for k in range(1, n + 1))]
    right += [(0.55 * hw, 0.6 * rise)]
    right += [(0.25 * hw + 0.3 * hw * math.cos(0.5 * math.pi * k / n), 0.6 * rise + 0.25 * rise * math.sin(0.5 * math.pi * k / n)) for k in range(1, n + 1)]
    top = [(0.25 * hw * math.cos(math.pi * k / n), 0.85 * rise + 0.15 * rise * math.sin(math.pi * k / n)) for k in range(1, n)]
    left = [(-a, b) for a, b in reversed(right)]
    return [(uc + a, z0 + b) for a, b in right + top + left]


# ------------------------------------------------------------------ roofs
def gable_y(role, x0, x1, y0, y1, eave, apex, over=0.35, lip=0.1, course=0.62, ridge='ridge'):
    """A tiled roof whose ridge runs along y over x0..x1, laid in courses, its ridge tiles on top."""
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2
    sl = (apex - eave) / hw
    n = max(4, round(hw * math.hypot(1.0, sl) / course))
    K.prism_y(role, y0, y1, coursed_profile(x0 - over, x1 + over, eave - over * sl, xc, apex, n, lip))
    K.prism_y(ridge, y0, y1, [(xc - 0.22, apex - 0.12), (xc + 0.22, apex - 0.12), (xc + 0.15, apex + 0.15), (xc, apex + 0.24), (xc - 0.15, apex + 0.15)])
    return n


def gable_x(role, x0, x1, y0, y1, eave, apex, over=0.35, lip=0.1, course=0.62, ridge='ridge'):
    """A tiled roof whose ridge runs along x over y0..y1."""
    yc, hw = (y0 + y1) / 2, (y1 - y0) / 2
    sl = (apex - eave) / hw
    n = max(4, round(hw * math.hypot(1.0, sl) / course))
    K.prism_x(role, x0, x1, coursed_profile(y0 - over, y1 + over, eave - over * sl, yc, apex, n, lip))
    K.prism_x(ridge, x0, x1, [(yc - 0.22, apex - 0.12), (yc + 0.22, apex - 0.12), (yc + 0.15, apex + 0.15), (yc, apex + 0.24), (yc - 0.15, apex + 0.15)])


def roof_to_apex(role, pts, apex, z0, courses=6, lip=0.1):
    """A roof from a closed outline of eave points at z0 up to one apex (x, y, z), laid in courses: a hipped end, an apse's half
    pyramid."""
    ax, ay, az = apex
    bm = K.bm(role)
    n = len(pts)
    for c in range(courses):
        t0, t1 = c / courses, min((c + 1) / courses, 0.995)
        za, zb = z0 + (az - z0) * t0, z0 + (az - z0) * t1
        lo = [bm.verts.new(PL.p(x + (ax - x) * t0, y + (ay - y) * t0, za - lip * 0.4)) for x, y in pts]
        lp = [bm.verts.new(PL.p(x + (ax - x) * t0, y + (ay - y) * t0, za + lip)) for x, y in pts]
        hi = [bm.verts.new(PL.p(x + (ax - x) * t1, y + (ay - y) * t1, zb)) for x, y in pts]
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((lo[k], lo[j], lp[j], lp[k]))
            bm.faces.new((lp[k], lp[j], hi[j], hi[k]))
        bm.faces.new(list(reversed(lo)))
        bm.faces.new(hi)


def hip_tiled(role, x0, y0, x1, y1, z, rise, over=0.4, courses=6, lip=0.1):
    """A hipped roof in courses: each course a frustum stepping in, its lower edge standing proud."""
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


def lean(role, axis, a0, a1, c_out, z_out, c_in, z_in, courses=5, lip=0.1, thick=0.45):
    """A lean-to roof along x (axis 'x', c being y) or y, its eave at c_out rising to c_in against a wall, laid in courses."""
    prof = [(c_out, z_out - thick), (c_out, z_out)]
    for c in range(courses):
        t0, t1 = c / courses, (c + 1) / courses
        prof.append((c_out + (c_in - c_out) * t0, z_out + (z_in - z_out) * t0 + lip))
        prof.append((c_out + (c_in - c_out) * t1, z_out + (z_in - z_out) * t1))
    prof.append((c_in, z_out - thick))
    (K.prism_x if axis == 'x' else K.prism_y)(role, a0, a1, prof)


def spire8(x, y, z, R, h, mat, rib_role, courses=None, lip=0.12, rot=math.pi / 8, rib=0.16, nribs=8, name='spire'):
    """An octagonal spire laid in courses, each course's foot standing proud, ribs up its eight edges."""
    n = courses or max(4, round(math.hypot(R, h) / 0.85))
    prof, flags = [(0.0, 0.0), (R, 0.0)], [False]
    for c in range(n):
        t0, t1 = c / n, (c + 1) / n
        prof += [(R * (1.0 - t0), h * t0 + lip), (R * (1.0 - t1), h * t1)]
        flags += [False, False]
    rev(nm(name), mat, prof, x, y, z, segs=8, smooth=flags, rot=rot)
    if nribs:
        tops = [(R * (1.0 - c / n) + 0.02, h * c / n + lip) for c in range(n)] + [(0.02, h + 0.02)]
        ribs(rib_role, tops, x, y, z, nribs, rot, rib, out=0.0)


def dome(x, y, z, prof, mat, rib_role='copper', nribs=8, rot=0.0, rib=0.14):
    """A dome from its (r, z) profile, smooth, with ribs standing on it."""
    rev(nm('dome'), mat, prof, x, y, z, segs=40, smooth=True, rot=rot)
    if nribs:
        ribs(rib_role, [(r + 0.02, zz) for r, zz in prof[:-1]], x, y, z, nribs, rot, rib, out=0.0)


def lantern(x, y, z, r, h, mat, role='copper', posts=8):
    """An open lantern: its base and cornice discs, posts round a dark core."""
    rev(nm('lanternCore'), ROLES['shade'], [(0.0, 0.1), (r * 0.72, 0.1), (r * 0.72, h - 0.1), (0.0, h - 0.1)], x, y, z, segs=16)
    rev(nm('lanternBase'), mat, [(0.0, -0.1), (r + 0.18, -0.1), (r + 0.18, 0.28), (0.0, 0.28)], x, y, z, segs=16)
    rev(nm('lanternTop'), mat, [(0.0, h - 0.25), (r + 0.3, h - 0.25), (r + 0.3, h + 0.08), (0.0, h + 0.08)], x, y, z, segs=16)
    for k in range(posts):
        a = 2 * math.pi * (k + 0.5) / posts
        K.turned_box(role, x + r * math.cos(a), y + r * math.sin(a), 0.32, 0.32, z + 0.2, z + h - 0.2, a)


def buttress(x, y, nx, ny, w, depth, h, steps=2, role='brick', back=0.3, z0=-0.2):
    """A buttress against a wall, stepping in as it rises, each stage's top sloped back (back: how far it reaches into the wall)."""
    for i in range(steps):
        d = depth * (1.0 - 0.38 * i)
        d_next = depth * (1.0 - 0.38 * (i + 1)) if i + 1 < steps else 0.0
        za, zb = z0 + (h - z0) * i / steps, z0 + (h - z0) * (i + 1) / steps
        K.side_prism(role, x, y, nx, ny, w, [(-back, za), (d, za), (d, zb - 0.9), (d_next, zb), (-back, zb)])


def walls4(x0, y0, x1, y1, z0, z1, role, t=0.8, dec=None, tops=None):
    """A building's four walls as faces, each with its openings cut in by dec(face, side) (side 0 front -y, 1 right +x, 2 back
    +y, 3 left -x), each built from z0 up to z1, or to the outline tops(side, u0, u1) gives."""
    e, e2 = 0.03, 0.06
    faces = [(Face(x0, y0, x1, y0), -e, (x1 - x0) + e), (Face(x1, y0, x1, y1), e2, (y1 - y0) - e2),
             (Face(x1, y1, x0, y1), -e, (x1 - x0) + e), (Face(x0, y1, x0, y0), e2, (y1 - y0) - e2)]
    for side, (f, ua, ub) in enumerate(faces):
        if dec:
            dec(f, side)
        f.build(role, tops(side, ua, ub) if tops else quad(ua, z0, ub, z1), t)
    return [f for f, _, _ in faces]


def octagon(cx, cy, flat, z0, z1, role, t=0.6, dec=None):
    """An octagonal storey's eight walls, each with its openings cut in by dec(face, k)."""
    R = flat / math.cos(math.pi / 8)
    vs = [(cx + R * math.cos(math.pi / 8 + k * math.pi / 4), cy + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    for k in range(8):
        f = Face(*vs[k], *vs[(k + 1) % 8])
        if dec:
            dec(f, k)
        f.build(role, quad(0.0, z0, f.L, z1), t)
    return vs


def placed(fn, ox, oy, ang, grow=1.0):
    """Builds a part of the scene in its own axes (fn, with its own kit) and stands it at (ox, oy) on the plan, turned by ang degrees
    and drawn `grow` times its size."""
    global K
    before = set(bpy.data.objects)
    K = Kit(PL)
    fn()
    K.build(ROLES, name=fn.__name__)
    mtx = Matrix.Translation((ox * S, oy * S, G)) @ Matrix.Rotation(math.radians(ang), 4, 'Z') @ Matrix.Scale(grow, 4) @ Matrix.Translation((0.0, 0.0, -G))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mtx @ ob.matrix_world


# ------------------------------------------------------------------ the Cloth Hall (its own axes: x along it, its west front facing -y)
CL, CW, LO = 45.6, 8.5, 13.0                    # half its length and width, its loggias' outer face
ZC, ZT, ZR = 4.4, 8.2, 10.4                     # the arcades' capitals and top, the loggia roofs against the wall
EAVE, AT = 14.6, 18.2                           # the cornice under the attic, the attic's top
RUNS = ((0.0, 39.6), (51.6, 91.2))             # the loggias' runs along a long side (u), the avant-corps between


def column(x, y, z1, r=0.36):
    """A loggia column: square plinth, moulded base, the shaft, its capital and abacus."""
    K.box('stone', x - 0.5, y - 0.5, x + 0.5, y + 0.5, -0.3, 0.45)
    rev(nm('column'), ROLES['stone'], [(0.0, 0.4), (r + 0.14, 0.4), (r + 0.14, 0.6), (r + 0.04, 0.78), (r, 0.85), (r * 0.9, z1 - 0.8),
                                       (r * 0.95, z1 - 0.72), (r + 0.12, z1 - 0.3), (r + 0.12, z1 - 0.28), (0.0, z1 - 0.28)],
        x, y, 0.0, segs=16, smooth=[False, False, True, True, True, True, True, False, False])
    K.box('stone', x - 0.47, y - 0.47, x + 0.47, y + 0.47, z1 - 0.32, z1 + 0.06)


def arcade(fargs, ua, ub, n, pier=1.3, col=0.9, k=0.78):
    """A loggia's arcade: n pointed arches springing from columns, a pier at each end, the spandrel wall over them with its
    roundels, the archivolts standing proud, a cornice on top."""
    f = Face(*fargs)
    bw = (ub - ua) / n
    out = [(ua, -0.3), (ua + pier, -0.3)]
    for j in range(n):
        a = ua + bw * j + (pier if j == 0 else col / 2)
        b = ua + bw * (j + 1) - (pier if j == n - 1 else col / 2)
        out += arch(a, b, ZC, k)
        f.prism('stone', arch(a, b, ZC, k, t=0.24) + list(reversed(arch(a, b, ZC, k))), -0.05, 0.14)
    out += [(ub - pier, -0.3), (ub, -0.3), (ub, ZT), (ua, ZT)]
    for j in range(1, n):
        u = ua + bw * j
        roundel(f, 'stone', u, ZC + 2.5, 0.42, dep=0.22)
        column(*f.xy(u, -0.4), ZC)
    for u0 in (ua, ub - pier):
        f.prism('stone', quad(u0 - 0.06, ZC - 0.32, u0 + pier + 0.06, ZC + 0.05), -0.12, 0.1)
    f.run('stone', [(-0.85, ZT - 0.4), (0.12, ZT - 0.4), (0.24, ZT - 0.12), (0.24, ZT + 0.05), (-0.85, ZT + 0.05)], ua, ub)
    plate(K.bm('stone'), f.F, out, f.holes, -0.8, 0.0)


def attic(f, ua, ub, n):
    """The Renaissance attic along a face: blind niches between pilasters under its cornice, the cresting on top."""
    sp = (ub - ua) / n
    for j in range(n):
        niche(f, 'cloth', ua + sp * (j + 0.5), EAVE + 0.55, 1.0, 2.2, 'round', dep=0.32)
    for j in range(n + 1):
        f.prism('stone', quad(ua + sp * j - 0.26, EAVE + 0.05, ua + sp * j + 0.26, AT - 0.4), -0.05, 0.16)
    crest(f, ua, ub, n, AT + 0.08)


def cornices(f, u0, u1, top):
    f.run('stone', [(-0.1, EAVE - 0.95), (0.18, EAVE - 0.95), (0.32, EAVE - 0.65), (0.52, EAVE - 0.4), (0.78, EAVE - 0.15), (0.78, EAVE + 0.02),
                    (-0.1, EAVE + 0.02)], u0, u1)
    f.run('stone', [(-1.0, top - 0.4), (0.3, top - 0.4), (0.42, top - 0.15), (0.42, top + 0.08), (-1.0, top + 0.08)], u0, u1)


def dormer(xc, yfront, zb, w, h, wall='cloth', frame='stone', roof='roofY', depth=2.6):
    """A dormer facing -y from a roof: its front with a window cut in, its cheeks, a little gable roof in tile courses."""
    f = Face(xc - w / 2, yfront, xc + w / 2, yfront)
    window(f, w / 2, zb + 0.4, w - 1.0, h - 0.95, 'round', frame, dep=0.18, sill=False, fw=0.14, bars=True)
    f.build(wall, quad(-0.03, zb, w + 0.03, zb + h), 0.35)
    K.box(wall, xc - w / 2 + 0.03, yfront + 0.33, xc + w / 2 - 0.03, yfront + depth, zb - 0.6, zb + h - 0.05)
    gable_y(roof, xc - w / 2, xc + w / 2, yfront - 0.35, yfront + depth, zb + h, zb + h + w * 0.48, over=0.18, course=0.5)


def cloth_hall():
    for s in (-1, 1):
        body = Face(-CL, -CW, CL, -CW) if s < 0 else Face(CL, CW, -CL, CW)
        for ua, ub in RUNS:
            for k in range(9):
                uc = ua + 4.4 * (k + 0.5)
                doorway(body, uc, 0.12, 2.0, 3.3, 'round', 'stone', dep=0.45, orders=1, step=False)
                window(body, uc, 4.9, 1.3, 1.6, 'rect', 'stone', dep=0.35, sill=False)
                window(body, uc, 11.0, 1.15, 1.95, 'round', 'stone', dep=0.4, hood='cornice')
            attic(body, ua, ub, 18)
        cornices(body, -0.03, 91.23, AT)
        body.build('cloth', quad(-0.03, -0.3, 91.23, AT), 0.9)
        fa = (-CL, -LO, CL, -LO) if s < 0 else (CL, LO, -CL, LO)
        arcade(fa, -0.04, 39.6, 9)
        arcade(fa, 51.6, 91.24, 9)
        for x0, x1 in ((-CL, -6.1), (6.1, CL)):
            lean('roofX', 'x', x0, x1, s * (LO + 0.4), ZT + 0.05, s * (CW - 0.25), ZR, courses=4)
        for e in (-1, 1):                                                         # the loggias' open ends
            a, b = (e * CL, s * (CW - 0.2)), (e * CL, s * (LO - 0.05))
            f = Face(*a, *b) if s == e else Face(*b, *a)
            out = arch(f.L / 2 - 1.3, f.L / 2 + 1.3, 3.0, 0.78)
            f.holes.append([(f.L / 2 - 1.3, -0.1), (f.L / 2 + 1.3, -0.1)] + out[1:-1])
            f.prism('stone', arch(f.L / 2 - 1.3, f.L / 2 + 1.3, 3.0, 0.78, t=0.24) + list(reversed(out)), -0.05, 0.14)
            f.build('stone', quad(0.0, -0.3, f.L, ZT), 0.8)
        avant(s)
    for e in (-1, 1):
        end = Face(e * CL, e * CW, e * CL, -e * CW)
        cornices(end, 0.06, end.L - 0.06, AT)
        end.build('cloth', quad(0.06, -0.3, end.L - 0.06, AT), 0.9)
        pavilion(e)
    hip_tiled('roofX', -CL + 0.4, -CW + 0.5, CL - 0.4, CW - 0.5, 15.0, 6.3, over=0.0, courses=9)
    K.prism_x('ridge', -CL + 8.4, CL - 8.4, [(-0.22, 21.2), (0.22, 21.2), (0.15, 21.45), (0.0, 21.55), (-0.15, 21.45)])
    for xc in (-33.0, -22.0, -11.0, 11.0, 22.0, 33.0):
        dormer(xc, -5.4, 16.6, 1.9, 2.1)


def avant(s):
    """The avant-corps in the middle of a long side: its entrance cut deep in orders, windows, the city's arms, the attic and a
    crowning lunette with a great mask."""
    yo = s * 14.2
    front = Face(-6.0, yo, 6.0, yo) if s < 0 else Face(6.0, yo, -6.0, yo)
    portal(front, 6.0, 0.15, 4.4, 7.6, orders=3, frame='stone', alt='cloth', back='shade')
    for du in (-2.7, 2.7):
        window(front, 6.0 + du, 11.0, 1.15, 2.1, 'round', 'stone', hood='cornice')
    front.prism('stone', [(5.2, 11.3), (6.8, 11.3), (6.8, 12.9), (6.6, 13.3), (6.0, 13.6), (5.4, 13.3), (5.2, 12.9)], -0.05, 0.18)
    front.prism('stone', quad(5.5, 11.7, 6.5, 12.2), 0.1, 0.3)
    front.prism('stone', quad(5.65, 12.2, 5.9, 12.9), 0.1, 0.3)
    front.prism('stone', quad(6.1, 12.2, 6.35, 12.9), 0.1, 0.3)
    front.blob('gold', 6.0, 13.85, 0.15, 0.3, 0.8)
    for k in range(3):
        niche(front, 'cloth', 2.6 + 3.4 * k, EAVE + 0.65, 1.1, 2.4, 'round', dep=0.32)
    for u0 in (-0.03, 11.38):
        front.prism('stone', quad(u0, 0.5, u0 + 0.65, AT + 0.2), -0.05, 0.2)
    cornices(front, -0.03, 12.03, AT + 0.6)
    front.build('cloth', quad(-0.03, -0.3, 12.03, AT + 0.6), 0.8)
    crest(front, 0.3, 11.7, 4, AT + 0.68)
    lunette(front, 6.0, AT + 2.6, 1.3, -0.4, 1.4)
    front.prism('stone', quad(4.3, AT + 0.6, 7.7, AT + 2.7), -0.7, -0.1)
    yi = s * (CW - 0.3)
    for sx in (-1, 1):
        a, b = (sx * 6.0, yi), (sx * 6.0, yo)
        f = Face(*a, *b) if sx * s > 0 else Face(*b, *a)
        u0, u1 = (0.0, f.L - 0.06) if sx * s > 0 else (0.06, f.L)
        window(f, f.L / 2, 11.0, 1.0, 2.0, 'round', 'stone', hood='cornice')
        cornices(f, u0, u1, AT + 0.6)
        f.build('cloth', quad(u0, -0.3, u1, AT + 0.6), 0.8)
    K.box('cloth', -5.9, min(yi, yo) + 0.1, 5.9, max(yi, yo) - 0.1, AT + 0.1, AT + 0.5)
    gable_y('roofY', -6.0, 6.0, yo - s * 0.5, yi - s * 1.5, AT + 0.6, AT + 3.4, over=0.2)


def pavilion(e):
    """An end pavilion: its great round-arched gate, windows, attic niches and a scrolled Renaissance gable."""
    xo, xi = e * (CL + 4.5), e * (CL - 0.3)
    front = Face(xo, 6.0, xo, -6.0) if e < 0 else Face(xo, -6.0, xo, 6.0)
    portal(front, 6.0, 0.15, 4.2, 6.6, orders=3, frame='stone', alt='cloth', shape='round', back='shade')
    for du in (-2.8, 2.8):
        window(front, 6.0 + du, 11.0, 1.15, 2.1, 'round', 'stone', hood='pediment')
    roundel(front, 'cloth', 6.0, 12.2, 0.55)
    for k in range(3):
        niche(front, 'cloth', 2.6 + 3.4 * k, EAVE + 0.65, 1.1, 2.4, 'round', dep=0.32)
    for u0 in (-0.03, 11.38):
        front.prism('stone', quad(u0, 0.5, u0 + 0.65, AT + 0.2), -0.05, 0.2)
    cornices(front, -0.03, 12.03, AT + 0.6)
    front.build('cloth', quad(-0.03, -0.3, 12.03, AT + 0.6), 0.8)
    z0 = AT + 0.6
    g = volute_gable(6.0, 5.4, z0, 4.4)
    oc = circle(6.0, z0 + 2.2, 0.55)
    plate(K.bm('cloth'), front.F, [(11.4, z0 - 0.15)] + g[1:-1] + [(0.6, z0 - 0.15)], [oc], -0.75, -0.05)
    front.prism('glass', circle(6.0, z0 + 2.2, 0.62), -0.55, -0.45)
    half_ring(front, 6.0, z0 + 2.2, 0.75, 0.57, -0.1, 0.06)
    for p, q in zip(g[1:-2], g[2:-1]):
        strip(front, 'stone', p, q, 0.26, -0.82, 0.05)
    for u in (0.85, 11.15):
        obelisk(front, u, z0 + 0.6, -0.4)
    for u in (6.0 - 2.97, 6.0 + 2.97):
        obelisk(front, u, z0 + 2.65, -0.4, 0.8)
    front.blob('stone', 6.0, z0 + 4.65, -0.4, 0.3)
    for sy in (-1, 1):
        a, b = (xo, sy * 6.0), (xi, sy * 6.0)
        f = Face(*a, *b) if e * sy < 0 else Face(*b, *a)
        u0, u1 = (0.06, f.L) if e * sy < 0 else (0.0, f.L - 0.06)
        cornices(f, u0, u1, AT + 0.6)
        f.build('cloth', quad(u0, -0.3, u1, AT + 0.6), 0.8)
    K.box('cloth', min(xo, xi) + 0.1, -5.9, max(xo, xi) - 0.1, 5.9, AT + 0.1, AT + 0.5)
    gable_x('roofX', min(xo - e * 0.3, e * (CL - 7.0)), max(xo - e * 0.3, e * (CL - 7.0)), -6.0, 6.0, AT + 0.6, AT + 3.9, over=0.25)


# ------------------------------------------------------------------ St Mary's Basilica (its own axes: x across, north -x; y along it, its west front at 0 facing -y)
NX, AX = 6.0, 15.5
YN, YC, YA = 41.0, 62.48, 60.0                  # the nave's east end, where the chancel's straight walls end, the apse's middle
NE, NR, AE, AR, CE, CR = 27.4, 39.4, 15.0, 20.6, 25.5, 37.0


def tower_sq(x0, y0, x1, y1, top, courses, dec, faces=(0, 3), bh=34.0):
    """A square brick tower: four walls with their openings cut in, stone plinth, string courses and cornice, a little arched
    frieze under it, buttresses at the corners of the faces seen."""
    walls4(x0, y0, x1, y1, -0.3, top, 'brick', 0.8, dec)
    sq = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('stone', sq, -0.3, 1.2, 0.3)
    for z in courses:
        K.string_course('stone', sq, z, 0.28, 0.45)
    K.cornice('stone', sq, top + 0.2, 0.55, 0.9)
    K.box('brick', x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, top - 0.6, top - 0.05)
    for side in faces:
        f = (Face(x0, y0, x1, y0), Face(x1, y0, x1, y1), Face(x1, y1, x0, y1), Face(x0, y1, x0, y0))[side]
        frieze(f, 0.2, f.L - 0.2, top - 1.85)
        for u in (0.8, f.L - 0.8):
            x, y = f.xy(u)
            buttress(x, y, f.nx, f.ny, 1.5, 1.9, bh, steps=3)


def st_marys():
    # ---- the west front between the towers: the great window, a string course over the porch, the gable of blind niches
    wf = Face(-NX - 0.2, 0.3, NX + 0.2, 0.3)
    c = NX + 0.2
    gothic(wf, c, 10.6, 5.4, 13.2, lights=4, dep=0.6, fw=0.35)
    wf.prism('stone', quad(0.0, 8.6, 2 * c, 9.0), -0.1, 0.2)
    for du, hh in ((0.0, 6.6), (-2.3, 4.4), (2.3, 4.4)):
        niche(wf, 'brick', c + du, NE + 0.8, 1.0, hh, 'pointed', dep=0.35)
    wf.build('brick', [(0.0, -0.3), (2 * c, -0.3), (2 * c, NE), (c, NR + 0.6), (0.0, NE)], 0.8)
    strip(wf, 'stone', (2 * c + 0.1, NE - 0.05), (c, NR + 0.65), 0.35, -0.85, 0.12)
    strip(wf, 'stone', (c, NR + 0.65), (-0.1, NE - 0.05), 0.35, -0.85, 0.12)
    K.pinnacle(0.0, 0.7, NR + 0.5, 4.2, 0.9, shaft='stone', top='stone', crockets='stone')
    # ---- the Baroque porch
    pf = Face(-4.6, -4.0, 4.6, -4.0)
    doorway(pf, 4.6, 0.12, 2.3, 4.0, 'round', 'stone', dep=0.5, orders=2)
    pf.prism('stone', put(band(4.4, 5.6, 3.7, 5.2, 'round'), 4.6, 0.12), 0.1, 0.34)
    for du in (-3.5, -2.6, 2.6, 3.5):
        pf.prism('stone', quad(4.6 + du - 0.28, 0.4, 4.6 + du + 0.28, 6.2), -0.05, 0.26)
        pf.prism('stone', quad(4.6 + du - 0.38, 5.9, 4.6 + du + 0.38, 6.25), -0.05, 0.34)
    pf.run('stone', [(-0.1, 6.2), (0.35, 6.2), (0.5, 6.6), (0.7, 7.0), (0.7, 7.25), (-0.1, 7.25)], -0.03, 9.23)
    pf.build('stone', quad(-0.03, -0.3, 9.23, 7.6), 0.6)
    for a, b in (((-4.6, 0.5), (-4.6, -4.0)), ((4.6, -4.0), (4.6, 0.5))):
        f = Face(*a, *b)
        u0, u1 = (0.0, f.L - 0.06) if a[1] > b[1] else (0.06, f.L)
        roundel(f, 'stone', f.L / 2 - 0.2, 4.4, 0.55)
        f.run('stone', [(-0.1, 6.2), (0.35, 6.2), (0.5, 6.6), (0.7, 7.0), (0.7, 7.25), (-0.1, 7.25)], u0, u1)
        f.build('stone', quad(u0, -0.3, u1, 7.6), 0.6)
    hip_tiled('copper', -4.6, -4.0, 4.6, 0.4, 7.55, 2.3, over=0.35, courses=5)
    K.blob('gold', 0.0, -1.8, 10.05, 0.3)
    # ---- the towers
    def hejnal(f, side):
        if side not in (0, 3):
            return
        c_ = f.L / 2
        gothic(f, c_, 4.6, 2.4, 6.5, 2)
        for zb in (15.0, 26.8):
            for sg in (-1, 1):
                window(f, c_ + sg * 1.6, zb, 1.1, 6.8, 'pointed', 'stone', dep=0.5, bars=False)
        gothic(f, c_, 37.6, 2.8, 8.0, 2)
        for sg in (-1, 1):
            window(f, c_ + sg * 1.7, 48.6, 1.4, 5.4, 'pointed', 'stone', dep=0.5)

    def bell(f, side):
        if side not in (0, 3):
            return
        c_ = f.L / 2
        if side == 0:
            gothic(f, c_, 4.6, 2.2, 6.2, 2)
            for zb in (15.0, 26.8):
                for sg in (-1, 1):
                    window(f, c_ + sg * 1.5, zb, 1.0, 6.6, 'pointed', 'stone', dep=0.5, bars=False)
        else:
            window(f, c_, 29.6, 1.1, 5.0, 'pointed', 'stone', dep=0.5, bars=False)
        gothic(f, c_, 37.2, 2.4, 7.0, 2)
        for sg in (-1, 1):
            belfry(f, c_ + sg * 1.8, 46.3, 1.5, 5.4)

    tower_sq(-17.0, 0.0, -6.0, 11.0, 57.0, (13.5, 25.0, 36.0, 47.0), hejnal, faces=(0, 3), bh=36.0)
    tower_sq(6.0, 0.0, 16.0, 10.0, 53.0, (13.5, 25.0, 36.0, 45.5), bell, faces=(0, 1), bh=34.0)
    # ---- the taller tower's top: the octagonal storey, the spire in courses ringed by eight turrets, the gilded crown
    hx, hy = -11.5, 5.5
    octagon(hx, hy, 4.9, 56.6, 63.6, 'brick', 0.6, dec=lambda f, k: window(f, f.L / 2, 58.7, 1.1, 3.5, 'pointed', 'stone', dep=0.4, bars=False, fw=0.16))
    rev(nm('octCap'), ROLES['brick'], [(0.0, 63.0), (5.0, 63.0), (5.0, 63.55), (0.0, 63.55)], hx, hy, 0.0, segs=8, rot=math.pi / 8)
    R8 = 4.9 / math.cos(math.pi / 8)
    K.band('stone', [(hx + R8 * math.cos(math.pi / 8 + k * math.pi / 4), hy + R8 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], 63.05, 63.75, 0.3)
    spire8(hx, hy, 63.5, 4.0, 17.5, ROLES['copperDark'], 'copper', courses=16, rib=0.18, name='hejnalSpire')
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        tx, ty = hx + 4.85 * math.cos(a), hy + 4.85 * math.sin(a)
        rev(nm('turret'), ROLES['copperDark'], [(0.0, 63.5), (0.72, 63.5), (0.72, 66.6), (0.94, 66.6), (0.94, 66.85), (0.0, 66.85)], tx, ty, 0.0,
            segs=8, rot=math.pi / 8)
        spire8(tx, ty, 66.8, 0.85, 5.2, ROLES['copperDark'], 'copper', courses=5, lip=0.08, rib=0.08, name='turretSpire')
        K.blob('gold', tx, ty, 72.15, 0.2)
    zc = 63.5 + 17.5 * 0.4
    rc = 4.0 * 0.6
    rev(nm('crown'), M['gold'], [(rc - 0.02, zc - 0.35), (rc + 0.28, zc - 0.35), (rc + 0.28, zc + 0.55), (rc - 0.02, zc + 0.55)], hx, hy, 0.0,
        segs=8, rot=math.pi / 8, ring=True)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        fx, fy = hx + (rc + 0.1) * math.cos(a), hy + (rc + 0.1) * math.sin(a)
        K.polygon_roof('gold', [(fx - 0.22, fy - 0.22), (fx + 0.22, fy - 0.22), (fx + 0.22, fy + 0.22), (fx - 0.22, fy + 0.22)], (fx, fy, zc + 1.5), zc + 0.5)
        b = a + math.pi / 8
        K.blob('gold', hx + (rc + 0.05) * math.cos(b), hy + (rc + 0.05) * math.sin(b), zc + 0.75, 0.17)
    K.blob('gold', hx, hy, 81.25, 0.5)
    K.box('gold', hx - 0.08, hy - 0.08, hx + 0.08, hy + 0.08, 81.6, 83.6)
    K.box('gold', hx - 0.65, hy - 0.08, hx + 0.65, hy + 0.08, 82.8, 82.98)
    # ---- the shorter tower's Renaissance helmet among four little corner cupolas
    bx, by = 11.0, 5.0
    for cx_, cy_ in ((6.9, 0.9), (15.1, 0.9), (6.9, 9.1), (15.1, 9.1)):
        rev(nm('cupolaShaft'), ROLES['stone'], [(0.0, 52.9), (0.7, 52.9), (0.7, 55.3), (0.85, 55.3), (0.85, 55.5), (0.0, 55.5)], cx_, cy_, 0.0, segs=8,
            rot=math.pi / 8)
        dome(cx_, cy_, 55.45, [(0.9, 0.0), (0.88, 0.35), (0.6, 0.85), (0.22, 1.15), (0.0, 1.2)], ROLES['copper'], nribs=4, rot=math.pi / 4, rib=0.08)
        K.box('gold', cx_ - 0.05, cy_ - 0.05, cx_ + 0.05, cy_ + 0.05, 56.5, 57.7)
        K.blob('gold', cx_, cy_, 57.0, 0.14)
    rev(nm('bellDrum'), ROLES['stone'], [(0.0, 52.9), (4.3, 52.9), (4.3, 53.5), (4.0, 53.5), (4.0, 54.8), (4.35, 54.8), (4.35, 55.2), (0.0, 55.2)],
        bx, by, 0.0, segs=8, rot=math.pi / 8)
    dome(bx, by, 55.15, [(4.15, 0.0), (4.25, 0.45), (3.95, 1.6), (3.2, 2.8), (2.1, 3.7), (1.35, 4.05), (0.0, 4.15)], ROLES['copper'], rot=math.pi / 8)
    lantern(bx, by, 59.1, 1.2, 2.6, ROLES['copper'])
    dome(bx, by, 61.75, [(1.55, 0.0), (1.45, 0.55), (1.0, 1.3), (0.4, 1.75), (0.0, 1.85)], ROLES['copper'], rot=math.pi / 8, rib=0.1)
    spire8(bx, by, 63.5, 0.42, 3.6, ROLES['copper'], 'copper', courses=4, lip=0.05, nribs=0, name='bellSpire')
    K.blob('gold', bx, by, 67.35, 0.38)
    K.box('gold', bx - 0.06, by - 0.06, bx + 0.06, by + 0.06, 67.6, 69.0)
    K.box('gold', bx - 0.45, by - 0.06, bx + 0.45, by + 0.06, 68.4, 68.55)
    # ---- the aisles: their windows, sill course, frieze, buttresses; their lean-to roofs
    for sx in (-1, 1):
        xw = sx * AX
        f = Face(xw, YN + 0.04, xw, 10.7) if sx < 0 else Face(xw, 10.7, xw, YN + 0.04)
        for yb in (14.0, 20.0, 26.0, 32.0, 38.0):
            gothic(f, (YN + 0.04 - yb) if sx < 0 else (yb - 10.7), 3.6, 2.9, 9.0, lights=3)
        f.prism('stone', quad(0.0, 2.9, f.L, 3.25), -0.1, 0.2)
        f.prism('stone', quad(0.0, -0.3, f.L, 0.9), -0.1, 0.25)
        frieze(f, 0.0, f.L, AE - 1.05)
        f.run('brick', [(-0.1, AE - 0.3), (0.3, AE - 0.3), (0.3, AE + 0.02), (-0.1, AE + 0.02)], 0.0, f.L)
        f.build('brick', quad(0.0, -0.3, f.L, AE), 0.8)
        for yb in (17.0, 23.0, 29.0, 35.0, YN - 0.4):
            buttress(xw, yb, sx, 0.0, 1.3, 2.0, AE - 0.4, steps=2)
        a, b = (sx * 5.8, YN + 0.1), (sx * (AX + 0.03), YN + 0.1)
        g = Face(*a, *b) if sx < 0 else Face(*b, *a)
        g.build('brick', [(0.0, -0.3), (g.L, -0.3), (g.L, AE if sx < 0 else AR), (0.0, AR if sx < 0 else AE)], 0.8)
        lean('slateY', 'y', 10.6, YN + 0.35, sx * (AX + 0.5), AE + 0.05, sx * (NX - 0.25), AR, courses=6)
    # ---- the clerestory and the nave's east gable
    for sx in (-1, 1):
        xw = sx * NX
        f = Face(xw, YN + 0.1, xw, 10.7) if sx < 0 else Face(xw, 10.7, xw, YN + 0.1)
        for yb in (14.0, 20.0, 26.0, 32.0, 38.0):
            gothic(f, (YN + 0.1 - yb) if sx < 0 else (yb - 10.7), 21.0, 2.2, 4.6, lights=2, dep=0.45, fw=0.22)
        frieze(f, 0.0, f.L, NE - 1.05)
        f.run('brick', [(-0.1, NE - 0.3), (0.3, NE - 0.3), (0.3, NE + 0.02), (-0.1, NE + 0.02)], 0.0, f.L)
        f.build('brick', quad(0.0, AE - 0.8, f.L, NE), 0.8)
    ge = Face(NX, YN + 0.2, -NX, YN + 0.2)
    ge.build('brick', [(-0.03, NE - 0.6), (12.03, NE - 0.6), (12.03, NE), (6.0, NR + 0.3), (-0.03, NE)], 0.8)
    # ---- the chancel and its apse
    for sx in (-1, 1):
        xw = sx * NX
        f = Face(xw, YC, xw, YN - 0.3) if sx < 0 else Face(xw, YN - 0.3, xw, YC)
        for yb in (43.7, 49.05, 54.35, 59.74):
            gothic(f, (YC - yb) if sx < 0 else (yb - YN + 0.3), 5.6, 2.5, 15.2, lights=3)
        f.prism('stone', quad(0.0, 4.9, f.L, 5.25), -0.1, 0.2)
        f.prism('stone', quad(0.0, -0.3, f.L, 0.9), -0.1, 0.25)
        frieze(f, 0.0, f.L, CE - 1.05)
        f.run('brick', [(-0.1, CE - 0.3), (0.3, CE - 0.3), (0.3, CE + 0.02), (-0.1, CE + 0.02)], 0.0, f.L)
        f.build('brick', quad(0.0, -0.3, f.L, CE), 0.8)
        for yb in (46.4, 51.7, 57.0):
            buttress(xw, yb, sx, 0.0, 1.3, 2.3, CE - 1.5, steps=3)
    AP = [(6.0, YC), (2.48, 66.0), (-2.48, 66.0), (-6.0, YC)]
    for (ax_, ay_), (bx_, by_) in zip(AP, AP[1:]):
        f = Face(ax_, ay_, bx_, by_)
        gothic(f, f.L / 2, 5.6, 2.2, 15.2, lights=2)
        f.prism('stone', quad(0.0, 4.9, f.L, 5.25), -0.1, 0.2)
        f.prism('stone', quad(0.0, -0.3, f.L, 0.9), -0.1, 0.25)
        frieze(f, 0.0, f.L, CE - 1.05)
        f.run('brick', [(-0.1, CE - 0.3), (0.3, CE - 0.3), (0.3, CE + 0.02), (-0.1, CE + 0.02)], 0.0, f.L)
        f.build('brick', quad(0.0, -0.3, f.L, CE), 0.8)
    for (px, py), (nx_, ny_) in (((6.0, YC), (0.924, 0.383)), ((2.48, 66.0), (0.383, 0.924)), ((-2.48, 66.0), (-0.383, 0.924)), ((-6.0, YC), (-0.924, 0.383))):
        buttress(px, py, nx_, ny_, 1.3, 2.3, CE - 1.5, steps=3, back=0.9)
    # ---- the steep roofs in tile courses
    gable_y('slateY', -NX, NX, 0.9, YN + 0.25, NE, NR, over=0.4, lip=0.12, course=0.7, ridge='slateRidge')
    n = gable_y('slateY', -NX, NX, YN - 0.5, YA, CE, CR, over=0.4, lip=0.12, course=0.7, ridge='slateRidge')
    sl = (CR - CE) / NX
    roof_to_apex('slateC', [(6.4, YA), (6.4, 62.65), (2.65, 66.4), (-2.65, 66.4), (-6.4, 62.65), (-6.4, YA)], (0.0, YA, CR), CE - 0.4 * sl, courses=n, lip=0.12)
    K.pinnacle(0.0, YA - 0.2, CR + 0.1, 3.0, 0.7, shaft='stone', top='stone', crockets='stone')


# ------------------------------------------------------------------ the Town Hall Tower (its own axes, centred)
def town_hall():
    H = 4.75

    def openings(f, side):
        c = f.L / 2
        if side == 0:
            portal(f, c, 0.15, 2.2, 3.9, orders=3, frame='stone', alt='brick')
        elif side == 3:
            window(f, c, 5.0, 1.1, 2.4, 'pointed', 'stone', dep=0.45)
        for zb in (13.6, 23.6, 33.6):
            if side in (0, 3):
                gothic(f, c, zb, 1.9, 6.6, lights=2, dep=0.5, fw=0.25)
            else:
                window(f, c, zb, 1.6, 6.0, 'pointed', 'stone', bars=False)
        dial(f, c, 44.6, 1.45)

    walls4(-H, -H, H, H, -0.3, 47.0, 'brick', 0.8, openings)
    sq = [(-H, -H), (H, -H), (H, H), (-H, H)]
    K.band('stone', sq, -0.3, 1.5, 0.3)
    for z in (12.0, 22.0, 32.0, 42.0):
        K.string_course('stone', sq, z, 0.3, 0.45)
    K.cornice('stone', sq, 47.4, 0.65, 1.0)
    K.box('brick', -H + 0.3, -H + 0.3, H - 0.3, H - 0.3, 46.5, 47.35)
    for f in (Face(-H, -H, H, -H), Face(-H, H, -H, -H)):
        frieze(f, 0.3, f.L - 0.3, 46.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            buttress(sx * H, sy * H, sx * 0.7071, sy * 0.7071, 1.5, 2.4, 32.0, steps=3, role='stone', back=1.0)
    K.parapet([(-H - 0.35, -H - 0.35), (H + 0.35, -H - 0.35), (H + 0.35, H + 0.35), (-H - 0.35, H + 0.35)], 47.4, closed=True, h=1.1, spacing=0.55, role='stone')
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.pinnacle(sx * (H + 0.1), sy * (H + 0.1), 47.4, 4.6, 0.9, shaft='stone', top='stone', crockets='stone')
    rev(nm('thDrum'), ROLES['copper'], [(0.0, 47.3), (3.7, 47.3), (3.7, 49.1), (0.0, 49.1)], 0.0, 0.0, 0.0, segs=8, rot=math.pi / 8)
    dome(0.0, 0.0, 49.0, [(3.95, 0.0), (4.1, 0.5), (3.8, 1.6), (2.8, 3.1), (1.7, 4.4), (1.25, 5.1), (0.0, 5.2)], ROLES['copper'], rot=math.pi / 8)
    lantern(0.0, 0.0, 54.0, 1.15, 2.9, ROLES['copper'])
    dome(0.0, 0.0, 56.9, [(1.5, 0.0), (1.95, 0.8), (1.7, 1.8), (0.85, 2.7), (0.35, 3.3), (0.0, 3.4)], ROLES['copper'], rot=math.pi / 8, rib=0.1)
    spire8(0.0, 0.0, 60.1, 0.32, 5.6, ROLES['copper'], 'copper', courses=6, lip=0.04, nribs=0, name='thSpire')
    K.blob('gold', 0.0, 0.0, 65.95, 0.42)
    K.box('gold', -0.07, -0.07, 0.07, 0.07, 66.2, 68.2)
    K.box('gold', -0.55, -0.07, 0.55, 0.07, 67.4, 67.56)


# ------------------------------------------------------------------ St Adalbert's Church (its own axes: its west front at 0 facing -y)
def adalbert():
    W2, LEN, EA = 5.0, 14.0, 9.5

    def openings(f, side):
        c = f.L / 2
        if side == 0:
            doorway(f, c, 0.12, 1.8, 3.2, 'round', 'stone', dep=0.5, orders=2)
            f.prism('stone', put(band(3.4, 4.5, 2.8, 4.1, 'round'), c, 0.12), 0.1, 0.32)
            window(f, c, 5.0, 1.3, 2.3, 'round', 'stone', dep=0.45, hood='cornice')
            for du in (-4.3, -2.0, 2.0, 4.3):
                f.prism('stone', quad(c + du - 0.3, 0.5, c + du + 0.3, EA - 0.6), -0.05, 0.22)
            f.holes.append(circle(c, EA + 1.6, 0.5))
            f.prism('glass', circle(c, EA + 1.6, 0.57), -0.5, -0.4)
            half_ring(f, c, EA + 1.6, 0.7, 0.52, -0.05, 0.12)
        elif side in (1, 3):
            for u in (f.L * 0.3, f.L * 0.7):
                window(f, u, 4.4, 1.1, 2.4, 'round', 'stone', dep=0.45)
            for u in (0.4, f.L / 2, f.L - 0.4):
                f.prism('stone', quad(u - 0.3, 0.5, u + 0.3, EA - 0.6), -0.05, 0.18)

    def tops(side, u0, u1):
        if side == 0:
            return [(u0, -0.3), (u1, -0.3), (u1, EA)] + volute_gable(W2, W2 - 0.2, EA, 3.8)[1:-1] + [(u0, EA)]
        if side == 2:
            return [(u0, -0.3), (u1, -0.3), (u1, EA), (W2, EA + 3.2), (u0, EA)]
        return quad(u0, -0.3, u1, EA)

    walls4(-W2, 0.0, W2, LEN, -0.3, EA, 'adalbert', 0.7, openings, tops)
    outline = [(-W2, 0.0), (W2, 0.0), (W2, LEN), (-W2, LEN)]
    K.band('stone', outline, -0.3, 0.7, 0.2)
    K.cornice('stone', outline, EA, 0.5, 0.7)
    front = Face(-W2, 0.0, W2, 0.0)
    g = volute_gable(W2, W2 - 0.2, EA, 3.8)
    for p, q in zip(g[1:-2], g[2:-1]):
        strip(front, 'stone', p, q, 0.24, -0.75, 0.06)
    for u in (0.5, 2 * W2 - 0.5):
        obelisk(front, u, EA + 0.05, -0.35, 0.8)
    K.box('stone', -0.06, -0.41, 0.06, -0.29, EA + 3.8, EA + 5.0)
    K.box('stone', -0.4, -0.41, 0.4, -0.29, EA + 4.45, EA + 4.6)
    gable_y('roofY', -W2, W2, 0.4, LEN + 0.3, EA, EA + 3.2, over=0.4)
    def drum(f, k):
        if k % 2 == 0:
            window(f, f.L / 2, EA + 2.3, 0.7, 1.7, 'round', 'stone', dep=0.35, sill=False, fw=0.12)

    octagon(0.0, 7.0, 2.9, EA + 1.4, EA + 4.9, 'adalbert', 0.5, dec=drum)
    R8 = 2.9 / math.cos(math.pi / 8)
    K.band('stone', [(R8 * math.cos(math.pi / 8 + k * math.pi / 4), 7.0 + R8 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], EA + 4.6, EA + 5.0, 0.25)
    dome(0.0, 7.0, EA + 4.95, [(3.05, 0.0), (3.1, 0.35), (2.85, 1.4), (2.15, 2.45), (1.1, 3.15), (0.62, 3.3), (0.0, 3.35)], ROLES['copper'], rot=math.pi / 8)
    lantern(0.0, 7.0, EA + 8.15, 0.62, 1.5, ROLES['copper'], posts=6)
    dome(0.0, 7.0, EA + 9.7, [(0.8, 0.0), (0.7, 0.4), (0.35, 0.8), (0.0, 0.9)], ROLES['copper'], nribs=0)
    K.blob('gold', 0.0, 7.0, EA + 10.75, 0.22)
    K.box('gold', -0.05, 6.95, 0.05, 7.05, EA + 10.9, EA + 12.3)
    K.box('gold', -0.4, 6.95, 0.4, 7.05, EA + 11.7, EA + 11.84)
    rev(nm('adalbertApse'), ROLES['adalbert'], [(0.0, -0.3), (3.4, -0.3), (3.4, 7.2), (0.0, 7.2)], 0.0, LEN, 0.0, segs=32)
    prof = [(0.0, 7.1), (3.85, 7.1)]
    for c in range(5):
        prof += [(3.85 * (1 - c / 5), 7.1 + 3.0 * c / 5 + 0.1), (3.85 * (1 - (c + 1) / 5), 7.1 + 3.0 * (c + 1) / 5)]
    rev(nm('adalbertApseRoof'), ROLES['roofC'], prof, 0.0, LEN, 0.0, segs=32)


# ------------------------------------------------------------------ the Adam Mickiewicz Monument (its own axes, centred)
FIGURE = None


def statue(x, y, z, h, turn):
    ob = bpy.data.objects.new(nm('figure'), FIGURE)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(h, 4)


def monument():
    K.box('granite', -4.8, -4.8, 4.8, 4.8, -0.3, 0.38)
    K.box('granite', -4.2, -4.2, 4.2, 4.2, 0.3, 0.74)
    K.box('granite', -3.6, -3.6, 3.6, 3.6, 0.7, 1.1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = 2.75 * sx, 2.75 * sy
            K.box('granite', cx - 0.85, cy - 0.85, cx + 0.85, cy + 0.85, 1.05, 2.0)
            K.box('granite', cx - 0.95, cy - 0.95, cx + 0.95, cy + 0.95, 1.95, 2.18)
            statue(cx, cy, 2.15, 2.6, math.atan2(sy, sx) - math.pi / 2)
    K.box('granite', -1.95, -1.95, 1.95, 1.95, 1.05, 2.9)
    K.band('granite', [(-1.95, -1.95), (1.95, -1.95), (1.95, 1.95), (-1.95, 1.95)], 2.75, 3.05, 0.15)
    K.box('granite', -1.55, -1.55, 1.55, 1.55, 2.85, 7.0)
    K.band('granite', [(-1.55, -1.55), (1.55, -1.55), (1.55, 1.55), (-1.55, 1.55)], 2.9, 3.35, 0.22)
    for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
        K.relief('granite', 1.55 * nx, 1.55 * ny, nx, ny, -0.05, 0.1, quad(-1.15, 3.3, 1.15, 6.6))
        K.relief('bronze', 1.55 * nx, 1.55 * ny, nx, ny, -0.05, 0.16, quad(-0.8, 4.3, 0.8, 5.4))
    K.cornice('granite', [(-1.55, -1.55), (1.55, -1.55), (1.55, 1.55), (-1.55, 1.55)], 7.4, 0.35, 0.6)
    K.box('granite', -1.3, -1.3, 1.3, 1.3, 7.3, 8.2)
    statue(0.0, 0.0, 8.15, 4.6, -math.pi / 2)


# ------------------------------------------------------------------ the tenements along the square's east side (on the plan's own axes)


def chimney(x, y, z0, h, wall):
    K.chimney(x, y, z0, h, 0.9, role=wall, cap='trim')


def tenement(x0, x1, yf, depth, floors, kind, wall, seed, left_end=False, right_end=False, ends=(True, True)):
    """A burgher's house on the square: every shop window, portal and window cut into its front, frames, sills and hoods,
    string courses and cornices; on top a Renaissance attic, a scrolled gable, a pediment or plain eaves; a tiled roof in
    courses with dormers and chimneys."""
    r_ = random.Random(seed)
    w, hw = x1 - x0, (x1 - x0) / 2
    GF, ST = 4.6, 3.55
    e = GF + ST * (floors - 1) + 0.55
    yb = yf + depth
    n = 2 if w < 7.6 else (3 if w < 10.2 else 4)
    us = [(j + 0.5) * w / n for j in range(n)]
    dk = r_.randrange(n)
    top_z = {'attic': e + 2.6, 'eaves': e + 0.1, 'pediment': e + 0.1}.get(kind, e)
    gable = volute_gable(hw, hw - 0.15, e, min(6.5, w * 0.62))

    def dec(f, side):
        if side == 0:
            for j, u in enumerate(us):
                if j == dk:
                    doorway(f, u, 0.12, 1.7, 3.3, 'round', 'trim', dep=0.5, orders=2)
                    f.prism('trim', quad(u - 0.22, 3.5, u + 0.22, 3.95), 0.1, 0.42)
                else:
                    window(f, u, 0.85, min(2.0, w / n - 1.3), 2.6, 'round' if (seed + j) % 2 else 'rect', 'trim', dep=0.45, sill=False)
            du = us[dk]
            for a, b in ((-0.03, du - 1.35), (du + 1.35, w + 0.03)):
                if b - a > 0.3:
                    f.prism('trim', quad(a, -0.3, b, 0.55), -0.1, 0.12)
            f.run('trim', [(-0.1, GF - 0.45), (0.2, GF - 0.45), (0.35, GF - 0.2), (0.35, GF), (-0.1, GF)], -0.03, w + 0.03)
            for fl in range(1, floors):
                z = GF + ST * (fl - 1)
                hood = ''
                if fl == 1:
                    hood = 'pediment' if kind in ('pediment', 'eaves') else 'cornice'
                elif fl == 2 and kind != 'attic':
                    hood = 'cornice'
                for u in us:
                    window(f, u, z + 0.75, 1.15, 2.15 if fl == 1 else 1.85, 'rect', 'trim', dep=0.42, hood=hood)
                if fl >= 2:
                    f.prism('trim', quad(-0.03, z - 0.12, w + 0.03, z + 0.12), -0.1, 0.12)
            f.run('trim', [(-0.1, e - 0.75), (0.15, e - 0.75), (0.3, e - 0.5), (0.5, e - 0.3), (0.62, e - 0.1), (0.62, e + 0.05), (-0.1, e + 0.05)],
                  -0.03, w + 0.03)
            if kind in ('eaves', 'pediment'):
                for u0 in (-0.03, w - 0.37):
                    f.prism('trim', quad(u0, GF, u0 + 0.4, e - 0.75), -0.05, 0.12)
            if kind == 'attic':
                m = max(3, int(w / 1.7))
                sp = w / m
                for j in range(m):
                    niche(f, wall, sp * (j + 0.5), e + 0.45, 0.8, 1.45, 'round', dep=0.25)
                for j in range(m + 1):
                    f.prism('trim', quad(max(-0.03, sp * j - 0.15), e + 0.1, min(w + 0.03, sp * j + 0.15), e + 2.3), -0.05, 0.12)
                f.run('trim', [(-0.7, e + 2.55), (0.15, e + 2.55), (0.15, e + 2.82), (-0.7, e + 2.82)], -0.03, w + 0.03)
                for u in (0.35, hw, w - 0.35):
                    obelisk(f, u, e + 2.84, -0.3, 0.75, role='trim')
            if kind == 'gable':
                window(f, hw, e + 0.7, 1.0, 1.7, 'round', 'trim', dep=0.4, hood='cornice')
                for p, q in zip(gable[1:-2], gable[2:-1]):
                    strip(f, 'trim', p, q, 0.24, -0.65, 0.08)
                for u in (hw - 0.55 * (hw - 0.15), hw + 0.55 * (hw - 0.15)):
                    obelisk(f, u, e + 0.6 * min(6.5, w * 0.62), -0.3, 0.6, role='trim')
                f.blob('trim', hw, e + min(6.5, w * 0.62) + 0.2, -0.3, 0.22)
        elif (side == 3 and left_end) or (side == 1 and right_end):
            m = max(2, int((depth - 2.0) / 3.2))
            for fl in range(floors):
                z = 0.85 if fl == 0 else GF + ST * (fl - 1) + 0.75
                for j in range(m):
                    window(f, 1.2 + (j + 0.5) * (depth - 2.4) / m, z, 1.05, 1.8 if fl else 2.2, 'rect', 'trim', dep=0.42)
            f.run('trim', [(-0.1, e - 0.6), (0.4, e - 0.6), (0.4, e + 0.05), (-0.1, e + 0.05)], 0.06, depth - 0.06)
            f.run('trim', [(-0.1, GF - 0.4), (0.3, GF - 0.4), (0.3, GF), (-0.1, GF)], 0.06, depth - 0.06)

    def tops(side, u0, u1):
        if side == 0 and kind == 'gable':
            return [(u0, -0.3), (u1, -0.3), (u1, e)] + gable[1:-1] + [(u0, e)]
        return quad(u0, -0.3, u1, top_z if side == 0 else (e + 0.1 if kind in ('eaves', 'pediment') else e))

    walls4(x0, yf, x1, yb, -0.3, e, wall, 0.6, dec, tops)
    if kind in ('eaves', 'pediment'):
        sl = 0.95
        apex = e + 0.08 + (0.7 + depth / 2) * sl
        gable_x('roofX', x0 + (0.45 if ends[0] else -0.02), x1 - (0.45 if ends[1] else -0.02), yf, yb, e + 0.08 + 0.7 * sl, apex, over=0.7)
        yc = yf + depth / 2
        for g_, open_ in ((Face(x0 - 0.05, yb, x0 - 0.05, yf), ends[0]), (Face(x1 + 0.05, yf, x1 + 0.05, yb), ends[1])):
            if open_:                                                                # a gable end over a lower roof: an attic window cut in
                window(g_, depth / 2, e + 1.0, 0.8, 1.3, 'round', 'trim', dep=0.3, fw=0.14)
            g_.build(wall, [(0.1, e + 0.05), (depth - 0.1, e + 0.05), (depth / 2, apex - 0.35)], 0.6 if open_ else 0.3)
        nd = 1 if w < 9.0 else 2
        for j in range(nd):
            xc = x0 + w * (j + 0.5) / nd
            zr = e + 0.08 + (0.7 + 1.4) * sl
            dormer(xc, yf + 1.4, zr - 0.45, 1.8, 2.1, wall=wall, frame='trim')
        if kind == 'pediment':
            pw = min(hw - 0.4, 3.4)
            f = Face(x0, yf, x1, yf)
            tri = [(hw - pw, e + 0.05), (hw + pw, e + 0.05), (hw, e + 0.05 + pw * 0.42)]
            oc = circle(hw, e + 0.05 + pw * 0.16, 0.38)
            plate(K.bm(wall), f.F, tri, [oc], -1.6, -0.02)
            f.prism('glass', circle(hw, e + 0.05 + pw * 0.16, 0.45), -0.9, -0.8)
            half_ring(f, hw, e + 0.05 + pw * 0.16, 0.55, 0.4, -0.06, 0.08, 'trim')
            strip(f, 'trim', (hw - pw - 0.25, e + 0.02), (hw, e + 0.12 + pw * 0.42), 0.26, -1.6, 0.14)
            strip(f, 'trim', (hw, e + 0.12 + pw * 0.42), (hw + pw + 0.25, e + 0.02), 0.26, -1.6, 0.14)
        chimney(x0 + w * r_.uniform(0.2, 0.8), yc + 1.2, apex - 2.0, 3.6, wall)
    else:
        if kind == 'attic':
            apex = e + hw * 0.42
            gable_y('roofY', x0, x1, yf + 0.5, yb + 0.35, e, apex, over=0.15)
        else:
            apex = e + min(6.5, w * 0.62) - 0.7
            gable_y('roofY', x0, x1, yf + 0.4, yb + 0.35, e, apex)
        for _ in range(r_.randint(1, 2)):
            cy = yf + depth * r_.uniform(0.35, 0.8)
            chimney(x0 + hw + r_.choice((-1, 1)) * 0.9, cy, apex - 1.6, 3.4, wall)


def square():
    """The houses along the east side, café parasols before them and on the open west side, the flower stalls, lamps."""
    hr = random.Random(5)
    x, k = -30.0, 0
    kinds = ('eaves', 'attic', 'gable', 'pediment', 'eaves', 'attic', 'gable', 'eaves', 'pediment', 'attic', 'gable', 'eaves')
    while x < 70.0:
        w = hr.uniform(8.4, 10.8)
        if x + w > 75.0:
            break
        kind = kinds[k % len(kinds)]
        floors = 4 if kind in ('eaves', 'pediment') else hr.choice((3, 4))
        depth = 14.0 if kind in ('eaves', 'pediment') else 17.0
        yf = YH + (0.15 if k % 2 else -0.1)
        flat = ('eaves', 'pediment')
        ends = (k == 0 or kinds[(k - 1) % len(kinds)] not in flat, kinds[(k + 1) % len(kinds)] not in flat)
        tenement(x, x + w, yf, depth, floors, kind, f'p{(3 * k + 2) % len(PALETTE)}', 400 + k, left_end=(k == 0), ends=ends)
        x += w
        k += 1
    for px, py in PARASOLS:
        K.box('iron', px - 0.06, py - 0.06, px + 0.06, py + 0.06, -0.2, 2.5)
        K.box('canvas', px - 1.65, py - 1.65, px + 1.65, py + 1.65, 2.15, 2.36)
        K.polygon_roof('canvas', [(px - 1.7, py - 1.7), (px + 1.7, py - 1.7), (px + 1.7, py + 1.7), (px - 1.7, py + 1.7)], (px, py, 3.05), 2.35)
        K.box('wood', px - 0.6, py - 0.6, px + 0.6, py + 0.6, 0.7, 0.78)
        K.box('iron', px - 0.05, py - 0.05, px + 0.05, py + 0.05, -0.2, 0.72)
    fr = random.Random(9)
    for k, (sx, sy) in enumerate(STALLS):
        flower_stall(sx, sy, fr, 'canvasG' if k % 2 else 'canvas')
    for lx, ly in LAMPS:
        K.lamp(lx, ly, 4.2)


def south_row():
    """Three houses of the square's south side, their fronts facing north over the square, the nearest one's flank to the west."""
    x = 0.0
    for k, (w, kind, floors) in enumerate(((9.4, 'gable', 4), (10.2, 'eaves', 4), (9.0, 'attic', 4))):
        tenement(x, x + w, 0.0, 14.0 if kind == 'eaves' else 15.0, floors, kind, f'p{(7 * k + 4) % len(PALETTE)}', 470 + k, right_end=(k == 2))
        x += w


FLOWERS = ('fRed', 'fYel', 'fPink', 'fWhite', 'fPurple', 'fOrange')


def octo(x, y, r, n=8):
    return [(x + r * math.cos(2 * math.pi * (k + 0.5) / n), y + r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]


def flower_stall(sx, sy, fr, canvas):
    """A flower seller's stall: a stand stepping up in three tiers, rows of zinc buckets on each with their bunches, more buckets on
    the setts before it, a big umbrella over it."""
    K.box('wood', sx - 1.7, sy - 0.2, sx + 1.7, sy + 1.2, -0.3, 0.45)
    K.box('wood', sx - 1.7, sy + 0.4, sx + 1.7, sy + 1.2, 0.4, 0.85)
    K.box('wood', sx - 1.7, sy + 0.85, sx + 1.7, sy + 1.2, 0.8, 1.25)
    for yy, zz in ((sy + 0.1, 0.45), (sy + 0.62, 0.85), (sy + 1.02, 1.25), (sy - 0.75, 0.0)):
        for k in range(5):
            bx = sx - 1.36 + 0.68 * k + fr.uniform(-0.06, 0.06)
            K.solid('bucket', octo(bx, yy, 0.17), zz - 0.05, zz + 0.38)
            role = FLOWERS[fr.randrange(len(FLOWERS))]
            for _ in range(3):
                K.blob(role, bx + fr.uniform(-0.12, 0.12), yy + fr.uniform(-0.1, 0.1), zz + 0.55 + fr.uniform(0.0, 0.15), fr.uniform(0.15, 0.21))
            K.blob('shrub', bx, yy, zz + 0.42, 0.16)
    K.box('iron', sx - 0.05, sy + 0.5, sx + 0.05, sy + 0.6, 1.2, 3.1)
    K.solid(canvas, octo(sx, sy + 0.4, 2.5), 2.75, 2.92)
    K.polygon_roof(canvas, octo(sx, sy + 0.4, 2.55), (sx, sy + 0.4, 3.7), 2.9)


def garden(cx, cy, ang, w, d, canvas, seed):
    """A café garden on the setts: a wooden deck, low planters with their shrubs round its front and ends, big square parasols,
    tables and chairs under them."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    rr = random.Random(seed)

    def P(u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    def rect(role, u0, v0, u1, v1, z0, z1):
        K.solid(role, [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], z0, z1)

    rect('wood', -w / 2, -d / 2, w / 2, d / 2, -0.25, 0.14)
    for u0, v0, u1, v1 in ((-w / 2, -d / 2, w / 2, -d / 2 + 0.55), (-w / 2, -d / 2 + 0.6, -w / 2 + 0.55, d / 2 - 0.4),
                           (w / 2 - 0.55, -d / 2 + 0.6, w / 2, d / 2 - 0.4)):
        rect('planter', u0, v0, u1, v1, 0.1, 0.72)
        n = max(1, round(max(u1 - u0, v1 - v0) / 0.75))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = P(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t) if u1 - u0 > v1 - v0 else P((u0 + u1) / 2, v0 + (v1 - v0) * t)
            if u1 - u0 > v1 - v0:
                x, y = P(u0 + (u1 - u0) * t, (v0 + v1) / 2)
            K.blob('shrub' if rr.random() < 0.75 else FLOWERS[rr.randrange(len(FLOWERS))], x, y, 0.9, 0.36)
    m = 2 if w < 10 else 3
    for j in range(m):
        pu = -w / 2 + w * (j + 0.5) / m
        x, y = P(pu, 0.3)
        K.box('iron', x - 0.07, y - 0.07, x + 0.07, y + 0.07, 0.1, 2.75)
        h = min(1.9, w / (2 * m) + 0.15)
        sq = [P(pu - h, 0.3 - h), P(pu + h, 0.3 - h), P(pu + h, 0.3 + h), P(pu - h, 0.3 + h)]
        K.solid(canvas, sq, 2.45, 2.66)
        K.polygon_roof(canvas, sq, (x, y, 3.3), 2.64)
        for du in (-0.85, 0.85):
            tx, ty = P(pu + du, 0.3)
            K.solid('white', octo(tx, ty, 0.42), 0.74, 0.8)
            K.box('iron', tx - 0.05, ty - 0.05, tx + 0.05, ty + 0.05, 0.12, 0.76)
            for dv in (-0.7, 0.7):
                qx, qy = P(pu + du, 0.3 + dv)
                K.solid('iron', octo(qx, qy, 0.22, 4), 0.42, 0.48)
                bx, by = P(pu + du, 0.3 + dv * 1.3)
                K.solid('iron', octo(bx, by, 0.2, 4), 0.42, 0.92)


def cafes():
    for (cx, cy, ang), w, canvas in GARDENS:
        garden(cx, cy, ang, w, 5.0, canvas, int(37 * cx + 11 * cy))


def carriage(horse, body):
    def dorozka():
        """A dorożka waiting for its fare: the carriage with its folded hood and seats, spoked wheels on their axles, the driver's box
        and lamps, two horses in the shafts."""
        K.box(body, -0.7, -0.9, 0.7, 1.45, 0.75, 1.3)
        K.box(body, -0.7, -1.25, 0.7, -0.85, 0.75, 1.62)
        K.box(body, -0.62, -1.75, 0.62, -1.2, 1.3, 1.78)
        K.box('seat', -0.58, -1.7, 0.58, -1.25, 1.75, 1.88)
        K.box('seat', -0.62, 0.35, 0.62, 1.15, 1.28, 1.48)
        K.box('seat', -0.62, 1.1, 0.62, 1.35, 1.28, 1.95)
        side = Face(-0.72, 0.0, -0.72, 1.0)
        hood = [(1.3 + 0.8 * math.cos(math.radians(a)), 1.3 + 0.8 * math.sin(math.radians(a))) for a in range(0, 125, 15)] + [(1.3, 1.3)]
        side.prism('hood', hood, -1.44, 0.0)
        for sx in (-0.78, 0.78):
            K.blob('gold', sx, -1.3, 1.75, 0.1)
        for yc, r in ((-0.55, 0.5), (1.05, 0.68)):
            for xw in (-0.86, 0.86):
                f = Face(xw, 0.0, xw, 1.0)
                plate(K.bm('wheel'), f.F, circle(yc, r, r), [circle(yc, r, r - 0.07)], -0.04, 0.04)
                f.prism('wheel', circle(yc, r, 0.11, 12), -0.07, 0.07)
                for k in range(10):
                    a = 2 * math.pi * k / 10
                    strip(f, 'wheel', (yc, r), (yc + (r - 0.04) * math.cos(a), r + (r - 0.04) * math.sin(a)), 0.04, -0.02, 0.02)
            beam('iron', (-0.86, yc, r), (0.86, yc, r), 0.07)
        for sx in (-0.95, 0.95):
            beam('wood', (sx * 0.5, -1.0, 0.95), (sx, -4.3, 1.3), 0.07)
        for hx in (-0.45, 0.45):
            for lx, ly in ((-0.13, -2.35), (0.13, -2.35), (-0.13, -3.75), (0.13, -3.75)):
                K.box(horse, hx + lx - 0.06, ly - 0.06, hx + lx + 0.06, ly + 0.06, 0.0, 1.15)
            for ly, z, r in ((-2.45, 1.38, 0.4), (-2.95, 1.36, 0.42), (-3.45, 1.4, 0.4), (-3.85, 1.62, 0.3), (-4.05, 1.9, 0.24), (-4.2, 2.08, 0.2),
                             (-4.42, 1.98, 0.17), (-4.55, 1.86, 0.13)):
                K.blob(horse, hx, ly, z, r)
            K.blob(horse, hx, -2.05, 1.15, 0.14, 1.6)
            K.blob('carK', hx, -3.72, 1.62, 0.33, 0.6)
    return dorozka


def paving():
    """The square's darker granite bands laid in a grid over the setts, lined up with the Cloth Hall."""
    a = math.radians(HALL[2])
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    for fam, (p, q, top) in enumerate(((d, n, 0.03), (n, d, 0.045))):
        for k in range(-8, 9):
            c = 10.0 * k + (HALL[1] * q[1] + HALL[0] * q[0]) % 10.0
            L = math.sqrt(max(0.0, 85.0 ** 2 - c * c)) - 0.6
            if L < 3.0:
                continue
            ends = [(c * q[0] + sgn * L * p[0], c * q[1] + sgn * L * p[1]) for sgn in (-1, 1)]
            (ax, ay), (bx, by) = ends
            K.solid('band', [(ax - 0.32 * q[0], ay - 0.32 * q[1]), (bx - 0.32 * q[0], by - 0.32 * q[1]), (bx + 0.32 * q[0], by + 0.32 * q[1]),
                             (ax + 0.32 * q[0], ay + 0.32 * q[1])], -0.2, top)


# ------------------------------------------------------------------ the scene: where each stands on the plan (metres; x south, y east)
YH = 24.0                                       # the houses' fronts
HALL, MARYS, TOWER, ADALBERT, POET = (-8.0, -44.0, 16.0), (-44.0, -10.0, 14.0), (34.0, -68.0, 10.0), (60.0, -36.0, 12.0), (-64.0, -26.0, 16.0)
PARASOLS = ((-22.0, 18.5), (-15.0, 18.5), (-4.0, 18.0), (3.0, 18.0), (17.0, 18.5), (24.0, 18.5), (38.0, 18.0), (45.0, 18.0), (52.0, 18.0),
            (59.0, 18.0))
SOUTH = (66.0, 20.0, -90.0)
STALLS = ((-64.0, -49.0), (-71.5, -42.0), (-77.5, -33.0))


def hall_front(t, out):
    """A spot `out` metres before the Cloth Hall's front arcade, t metres along it from its middle, and the hall's turn."""
    a = math.radians(HALL[2])
    return (HALL[0] + t * math.cos(a) + (13.0 + out) * math.sin(a), HALL[1] + t * math.sin(a) - (13.0 + out) * math.cos(a), HALL[2])


GARDENS = ((hall_front(-32.0, 8.0), 9.0, 'canvas'), (hall_front(-18.0, 8.0), 9.0, 'canvasG'), (hall_front(12.0, 8.0), 9.0, 'canvas'),
           (hall_front(24.0, 8.0), 8.0, 'canvasG'), (hall_front(-10.0, 18.0), 10.0, 'canvasG'), (hall_front(6.0, 18.0), 10.0, 'canvas'),
           ((56.0, -56.0, 10.0), 9.0, 'canvas'))
CARRIAGES = (((-24.0, 5.0), 'horseW', 'carK'), ((-24.0, 14.0), 'horseB', 'trim'), ((-24.0, 23.0), 'horseG', 'carK'))
LAMPS = (hall_front(-25.0, 8.0)[:2], hall_front(-6.0, 8.0)[:2], hall_front(18.0, 8.0)[:2], hall_front(-2.0, 18.0)[:2], (-12.0, 14.0), (12.0, 14.0), (34.0, 15.0), (-52.0, -30.0), (48.0, -10.0))

src = import_model('nepomuk', 'mickiewiczFigure')
stand_sourced(src, cut=0.2, turn=0.0, height=S, z=0.0, mat=ROLES['bronze'], report=False)
FIGURE = src.data
bpy.data.objects.remove(src, do_unlink=True)

placed(cloth_hall, *HALL)
placed(st_marys, *MARYS)
placed(town_hall, *TOWER)
placed(adalbert, *ADALBERT)
placed(monument, *POET, grow=1.4)
placed(square, 0.0, 0.0, 0.0)
placed(south_row, *SOUTH)
placed(cafes, 0.0, 0.0, 0.0)
placed(paving, 0.0, 0.0, 0.0)
CAR_SPOTS = []
for (lx, ly), horse, body in CARRIAGES:                                       # along St Mary's north side, facing the square
    a = math.radians(MARYS[2])
    x, y = MARYS[0] + lx * math.cos(a) - ly * math.sin(a), MARYS[1] + lx * math.sin(a) + ly * math.cos(a)
    placed(carriage(horse, body), x, y, MARYS[2])
    CAR_SPOTS.append((x, y))


# ------------------------------------------------------------------ visitors on the square
def in_box(x, y, where, x0, x1, y0, y1):
    ox, oy, ang = where
    a = math.radians(-ang)
    lx, ly = (x - ox) * math.cos(a) - (y - oy) * math.sin(a), (x - ox) * math.sin(a) + (y - oy) * math.cos(a)
    return x0 < lx < x1 and y0 < ly < y1


def clear_of_buildings(x, y):
    if math.hypot(x, y) > PL.reach - 4.0 or y > YH - 2.0 or (x > 63.0 and y > -12.0):
        return False
    if in_box(x, y, HALL, -CL - 6.5, CL + 6.5, -16.0, 16.0) or in_box(x, y, TOWER, -8.5, 8.5, -8.5, 8.5):
        return False
    if in_box(x, y, ADALBERT, -7.0, 7.0, -3.0, 20.0) or in_box(x, y, MARYS, -20.0, 19.0, -7.0, 70.0) or in_box(x, y, POET, -9.0, 9.0, -9.0, 9.0):
        return False
    if any(in_box(x, y, g, -w / 2 - 0.8, w / 2 + 0.8, -3.3, 3.3) for g, w, _ in GARDENS):
        return False
    if any(in_box(x, y, (cx, cy, MARYS[2]), -1.8, 1.8, -5.4, 2.4) for cx, cy in CAR_SPOTS):
        return False
    return all(math.hypot(x - a, y - b) > 3.2 for a, b in STALLS + PARASOLS)


prng = random.Random(1257)
SPOTS, HEADS = [], []
for cx, cy in CAR_SPOTS:                                                      # the drivers by their carriages
    a = math.radians(MARYS[2])
    SPOTS.append((cx + 1.7 * math.cos(a) + 1.0 * math.sin(a), cy + 1.7 * math.sin(a) - 1.0 * math.cos(a)))
for _ in range(8000):
    x, y = prng.uniform(-86.0, 86.0), prng.uniform(-86.0, 24.0)
    if not clear_of_buildings(x, y) or any(math.hypot(x - a, y - b) < 4.5 for a, b in HEADS):
        continue
    group = []
    for j in range(prng.choice((1, 2, 2, 3, 3, 3, 4, 5))):
        a, r = prng.uniform(0.0, 2 * math.pi), (0.0 if j == 0 else prng.uniform(0.75, 1.5))
        gx, gy = x + r * math.cos(a), y + r * math.sin(a)
        if clear_of_buildings(gx, gy) and all(math.hypot(gx - p, gy - q) > 0.72 for p, q in SPOTS + group):
            group.append((gx, gy))
    if group:
        HEADS.append((x, y))
        SPOTS += group
    if len(SPOTS) >= 110:
        break
K = Kit(PL)
K.people(SPOTS, PL.people_scale(1.5), seed=5)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('krakow')
