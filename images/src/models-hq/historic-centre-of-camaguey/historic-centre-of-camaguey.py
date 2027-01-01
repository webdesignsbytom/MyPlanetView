# Historic Centre of Camaguey (Cuba): the Plaza del Carmen in the high-quality look (hq.py, parts.py), laid out in metres
# in a frame turned on the tile so the square is seen corner-on, every front facing the camera. Across the back the
# twin-towered church of Nuestra Senora del Carmen on its stepped atrium: the central bay between paired pilasters, its
# portal cut deep in two orders under an entablature and a segmental pediment, the choir window, the string course and
# main cornice, the Baroque gable with its scrolls, oculus, urns and cross; the towers with their side doors, oculus
# and windows cut in, corner pilasters, the belfries open on all four sides with their bells, cornices with urns, the
# drums and the ribbed tiled cupolas with lanterns and crosses; the nave's side with its pilaster-buttresses, windows
# and side door, the tiled roof in courses. Down the right the old convent: its ground-floor arcade cut in real depth
# (piers with pilasters, imposts, archivolts and keystones, the gallery's floor, ceiling and back wall with its doors
# and windows), the upper floor's French windows on wooden balconies of turned balusters, cornice and tiled wings round
# a patio. The one-storey colonial houses in strong colours: tall windows cut in behind projecting turned wooden
# rejas on their sills with tiled hoods, louvred shutters set back, framed doors between pilasters under entablatures,
# plinths, corner pilasters, tiled roofs in courses with ridge tiles on eaves carried by brackets. The square in
# setts with its bands of flags, the great earthenware tinajones with their rolled rims and ribs, some half sunk,
# grouped by the houses and round the square's middle; iron lamp posts, benches, laurels in groups, people.
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from mathutils.geometry import tessellate_polygon

setup()
REACH = 26.0                                          # the base's radius in metres
S = (PLINTH_R - 0.006) / REACH
PL = Plan(S)
K = Kit(PL)
TURN = math.radians(13.0)                             # the plan turned on the tile, so the camera looks in on the square's open corner
rng = random.Random(2911)
UID = [0]


def nm(prefix):
    UID[0] += 1
    return f'{prefix}{UID[0]}'


def shade(hexstr, f):
    h = hexstr.lstrip('#')
    return '#' + ''.join(f'{max(0, min(255, int(int(h[i:i + 2], 16) * f))):02x}' for i in (0, 2, 4))


# ------------------------------------------------------------------ materials
def plaster(name, colour, f=0.94):
    return cavity(material(name, colour, 0.86, vary=shade(colour, f), vary_scale=1.0 / (2.0 * S), bump=0.06, bump_scale=1.0 / (0.12 * S)), 0.012, 0.55)


def tiles(name, colour, dark, axis):
    return cavity(banded(material(name, colour, 0.72, vary=dark, vary_scale=1.0 / (4.0 * S), bump=0.1, bump_scale=1.0 / (0.2 * S)),
                         axis, 0.314 / (0.3 * S), strength=0.32), 0.012, 0.6)


def plain(name, colour, dark=None, rough=0.72, metallic=0.0):
    return cavity(material(name, colour, rough, vary=dark or shade(colour, 0.92), vary_scale=1.0 / (3.0 * S), metallic=metallic, bump=0.08,
                           bump_scale=1.0 / (0.25 * S)), 0.012, 0.6)


def louvred(name, colour):
    return cavity(banded(material(name, colour, 0.66, vary=shade(colour, 0.9), vary_scale=1.0 / (3.0 * S)), 'Z', 0.314 / (0.11 * S), strength=0.4), 0.006, 0.6)


SETTS = cavity(ashlar('cgSetts', '#b8ab95', '#7f776b', '#a99c86', 0.5, 0.34, S), 0.01, 0.6)
bpy.data.objects['turf'].data.materials[0] = SETTS
ROLES = {
    'church': plaster('cgChurch', '#efdfb5'),
    'convent': plaster('cgConvent', '#e8c98e'),
    'trim': plaster('cgTrim', '#f7f2e7', 0.96),
    'flag': cavity(ashlar('cgFlag', '#d8cdb6', '#a49a88', '#cdc1a8', 0.9, 0.6, S), 0.01, 0.6),
    'stone': plain('cgKerb', '#aaa49a', '#9c968c', 0.75),
    'roofX': tiles('cgRoofX', '#b95f3b', '#a65233', 'X'), 'roofY': tiles('cgRoofY', '#b95f3b', '#a65233', 'Y'),
    'ridge': plain('cgRidge', '#a24e31', '#93452b'),
    'cupola': plain('cgCupola', '#c56c45', '#b4603d', 0.62),
    'tileP': plain('cgTileHood', '#b65d3a', '#a65334'),
    'glass': material('cgGlass', '#3d4b58', 0.35, vary='#4a5a69', vary_scale=1.0 / (1.5 * S)),
    'shade': material('cgShade', '#2f2a25', 0.95),
    'door': cavity(material('cgDoor', '#6a4128', 0.66, vary='#583622', vary_scale=1.0 / (0.5 * S), bump=0.08, bump_scale=1.0 / (0.1 * S)), 0.01, 0.6),
    'doorG': cavity(material('cgDoorG', '#3f6a4c', 0.62, vary='#365c42', vary_scale=1.0 / (0.5 * S)), 0.01, 0.6),
    'doorU': cavity(material('cgDoorU', '#3d6990', 0.62, vary='#355d80', vary_scale=1.0 / (0.5 * S)), 0.01, 0.6),
    'wdB': plain('cgWoodB', '#5e3d27', '#4f331f', 0.66), 'wdG': plain('cgWoodG', '#3e6b4d', '#355d43', 0.62),
    'wdW': plain('cgWoodW', '#efe9dc', '#e2dbcc', 0.66), 'wdU': plain('cgWoodU', '#3d6b94', '#355f85', 0.62),
    'shB': louvred('cgShutB', '#6b4a32'), 'shG': louvred('cgShutG', '#477a57'), 'shW': louvred('cgShutW', '#e8e2d4'),
    'shU': louvred('cgShutU', '#4a7aa3'),
    'beam': plain('cgBeam', '#6b4b33', '#5a3e2a', 0.7),
    'iron': M['iron'], 'bronze': M['bronze'],
    'lampGlass': material('cgLampGlass', '#f6e8b8', 0.4),
    'soil': material('cgSoil', '#6e5a44', 0.95, vary='#5f4d3a', vary_scale=1.0 / (0.6 * S)),
}
COLOURS = ['#5b8fc6', '#e8cf5a', '#7fb685', '#e7a548', '#4fb0a5', '#b391c6', '#f1ece0', '#8fc3e0']
for _k, _c in enumerate(COLOURS):
    ROLES[f'w{_k}'] = plaster(f'cgWall{_k}', _c)
    ROLES[f'z{_k}'] = plaster(f'cgZocalo{_k}', shade(_c, 0.78))
CLAY = [cavity(material(f'cgClay{k}', c, 0.8, vary=v, vary_scale=1.0 / (0.7 * S), bump=0.1, bump_scale=1.0 / (0.15 * S)), 0.02, 0.6)
        for k, (c, v) in enumerate((('#b86a40', '#a85e38'), ('#a95e39', '#9a5433'), ('#c27a4b', '#b26d42')))]
CROWNS = [material(f'cgCrown{k}', c, 0.85, vary=v, vary_scale=1.0 / (2.5 * S), bump=0.3, bump_scale=1.0 / (0.5 * S))
          for k, (c, v) in enumerate((('#4d8a3b', '#437a34'), ('#5c9a45', '#4f8a3d'), ('#3f7a37', '#376c30')))]
WOODS = [('wdB', 'shB'), ('wdG', 'shG'), ('wdW', 'shU'), ('wdU', 'shW'), ('wdW', 'shG')]


# ------------------------------------------------------------------ shapes in a wall's plane (u along it, z up, d out)
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def put(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def band(wo, ho, wi, hi, shape):
    return Kit.arch_band(wo, ho, wi, hi, shape)


def head_band(uc, zs, ro, ri, n=12):
    """An arch's head alone: the band between radius ri and ro about (uc, zs), from its left springing over to its right."""
    outer = [(uc - ro * math.cos(math.pi * k / n), zs + ro * math.sin(math.pi * k / n)) for k in range(n + 1)]
    inner = [(uc - ri * math.cos(math.pi * k / n), zs + ri * math.sin(math.pi * k / n)) for k in range(n + 1)]
    return outer + inner[::-1]


def seg_band(uc, z_foot, half, rise, th, n=12):
    """A segmental arch's band (a pediment's curve) over a chord of half-width `half` at z_foot, rising `rise`, th thick."""
    R = (half * half + rise * rise) / (2 * rise)
    zc = z_foot + rise - R
    a0 = math.asin(half / R)
    angs = [math.pi / 2 + a0 - 2 * a0 * k / n for k in range(n + 1)]
    outer = [(uc + R * math.cos(a), zc + R * math.sin(a)) for a in angs]
    inner = [(uc + (R - th) * math.cos(a), zc + (R - th) * math.sin(a)) for a in angs]
    return outer + inner[::-1]


def circle(uc, zc, r, n=24):
    return [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def plate(bm, F, outer, holes, d0, d1):
    """A slab from depth d0 to d1 in the frame F(u, z, d): its outline cut right through by its holes."""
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
        """An outline of (d, z) points run along the face from u0 to u1: a plinth, a string course."""
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*self.F(u0, z, d))) for d, z in prof], [bm.verts.new(PL.p(*self.F(u1, z, d))) for d, z in prof])

    def side(self, role, u, w, prof):
        """A shape seen side-on, (d, z) points, w wide along the face at u: a bracket, a corbel."""
        x, y = self.xy(u)
        K.side_prism(role, x, y, self.nx, self.ny, w, prof)

    def build(self, role, outline, t):
        plate(K.bm(role), self.F, outline, self.holes, -t, 0.0)


def walls4(x0, y0, x1, y1, z0, z1, role, t, dec=None, tops=None, skip=()):
    """A building's four walls as faces (0 front -y, 1 right +x, 2 back +y, 3 left -x), each with its openings cut in by
    dec(face, side) and built from z0 up to z1, or to the outline tops(side, ua, ub) gives."""
    e, e2 = 0.02, 0.06
    faces = [(Face(x0, y0, x1, y0), -e, (x1 - x0) + e), (Face(x1, y0, x1, y1), e2, (y1 - y0) - e2),
             (Face(x1, y1, x0, y1), -e, (x1 - x0) + e), (Face(x0, y1, x0, y0), e2, (y1 - y0) - e2)]
    for side, (f, ua, ub) in enumerate(faces):
        if side in skip:
            continue
        if dec:
            dec(f, side)
        f.build(role, tops(side, ua, ub) if tops else quad(ua, z0, ub, z1), t)
    return [f for f, _, _ in faces]


def runs_with_gaps(f, role, u0, u1, z0, z1, d1, gaps=()):
    """A flat band along a face (a plinth) broken where doors and arches come down to the ground."""
    cur = u0
    for a, b in sorted(gaps):
        if a > cur + 0.01:
            f.prism(role, quad(cur, z0, a, z1), -0.05, d1)
        cur = max(cur, b)
    if u1 > cur + 0.01:
        f.prism(role, quad(cur, z0, u1, z1), -0.05, d1)


def lathe_bm(role, prof, x, y, z, segs=8, rot=0.0):
    """A turned solid of (r, dz) metres added to a role's mesh: a baluster, an urn, a post."""
    bm = K.bm(role)
    rings = [[bm.verts.new(PL.p(x + r * math.cos(rot + 2 * math.pi * k / segs), y + r * math.sin(rot + 2 * math.pi * k / segs), z + dz))
              for k in range(segs)] for r, dz in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def rev(name, mat, prof, x, y, z, segs=32, smooth=True, rot=0.0):
    """A smooth solid of revolution from (r, dz) metres about (x, y, z), as its own object; `smooth` a flag or one per band."""
    bm = bmesh.new()
    rows = [[bm.verts.new(PL.p(x + max(r, 0.004) * math.cos(rot + 2 * math.pi * k / segs), y + max(r, 0.004) * math.sin(rot + 2 * math.pi * k / segs), z + dz))
             for k in range(segs)] for r, dz in prof]
    flags = list(smooth) if isinstance(smooth, (list, tuple)) else [smooth] * (len(rows) - 1)
    for (a, b), fl in zip(zip(rows, rows[1:]), flags):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k])).smooth = bool(fl)
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def beam(role, A, B, w, h=None):
    """A bar w x h between two plan points (x, y, z metres)."""
    PA, PB = PL.p(*A), PL.p(*B)
    d = PB - PA
    if d.length < 1e-7:
        return
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(K.bm(role), size=1.0, matrix=Matrix.Translation((PA + PB) / 2) @ rot @ Matrix.Diagonal((w * S, (h or w) * S, d.length, 1.0)))


BAL = [(0.62, 0.0), (1.0, 0.03), (1.0, 0.06), (0.55, 0.1), (0.5, 0.2), (1.0, 0.3), (0.55, 0.4), (0.5, 0.5), (1.0, 0.6), (0.55, 0.7), (0.5, 0.82),
       (1.0, 0.92), (1.0, 0.96), (0.62, 1.0)]


def baluster(role, x, y, z0, h, r):
    """A turned baluster: rings, bulbs and necks up its height."""
    lathe_bm(role, [(r * a, h * b) for a, b in BAL], x, y, z0, segs=6)


def urn(role, x, y, z, s=1.0):
    lathe_bm(role, [(a * s, b * s) for a, b in ((0.2, 0.0), (0.2, 0.1), (0.11, 0.16), (0.1, 0.24), (0.21, 0.36), (0.25, 0.48), (0.2, 0.6), (0.1, 0.67),
                                                 (0.13, 0.72), (0.06, 0.8), (0.08, 0.86), (0.015, 0.95))], x, y, z, segs=10)


def cross(role, x, y, z, nx, ny, h=1.5):
    """An iron cross standing at (x, y, z), its arms along the wall whose normal is (nx, ny)."""
    a = math.atan2(ny, nx)
    K.turned_box(role, x, y, 0.12, 0.12, z, z + h, a)
    K.turned_box(role, x, y, 0.12, 0.7, z + h * 0.62, z + h * 0.72, a)
    lathe_bm(role, [(0.12, 0.0), (0.16, 0.08), (0.12, 0.16), (0.03, 0.2)], x, y, z - 0.05, segs=8)


def pilaster(f, role, u, z0, z1, w=0.5, out=0.18):
    """A pilaster on a face: its shaft, base and capital."""
    f.prism(role, quad(u - w / 2, z0, u + w / 2, z1), -0.05, out)
    f.prism(role, quad(u - w / 2 - 0.07, z0, u + w / 2 + 0.07, z0 + 0.38), -0.05, out + 0.06)
    f.prism(role, quad(u - w / 2 - 0.04, z1 - 0.42, u + w / 2 + 0.04, z1 - 0.3), -0.05, out + 0.03)
    f.prism(role, quad(u - w / 2 - 0.09, z1 - 0.3, u + w / 2 + 0.09, z1), -0.05, out + 0.09)


def cornice_prof(z, out=0.5, h=0.6):
    """A cornice's mouldings seen side-on, stepping out to `out`, its top at z."""
    return [(-0.1, z - h), (out * 0.28, z - h), (out * 0.28, z - h * 0.72), (out * 0.55, z - h * 0.56), (out * 0.55, z - h * 0.38),
            (out, z - h * 0.2), (out, z), (-0.1, z)]


# ------------------------------------------------------------------ openings, all cut into their walls
def shutters(f, u, z, w, h, shut, dep, shape='rect'):
    """Louvred shutters set back in the reveal: their leaves, the stile between them and rails across."""
    out = window_outline(w, h, shape)
    f.prism(shut, put(offset_outline(out, 0.05), u, z), -dep - 0.1, -dep)
    hs = h - (w / 2 if shape == 'round' else 0.0)
    f.prism(shut, quad(u - 0.04, z, u + 0.04, z + h), -dep - 0.02, -dep + 0.05)
    for k in range(1, 4):
        zz = z + hs * k / 4
        f.prism(shut, quad(u - w / 2, zz - 0.035, u + w / 2, zz + 0.035), -dep - 0.02, -dep + 0.045)


def glazing(f, u, z, w, h, dep, shape='rect', bars='trim'):
    """Glass set back in the reveal with its glazing bars."""
    out = window_outline(w, h, shape)
    f.prism('glass', put(offset_outline(out, 0.05), u, z), -dep - 0.1, -dep)
    hs = h - (w / 2 if shape == 'round' else 0.0)
    f.prism(bars, quad(u - 0.045, z, u + 0.045, z + h), -dep - 0.02, -dep + 0.06)
    for k in range(1, 3):
        zz = z + hs * k / 3
        f.prism(bars, quad(u - w / 2, zz - 0.04, u + w / 2, zz + 0.04), -dep - 0.02, -dep + 0.06)


def reja(f, u, z, w, h, wood, shut, frame='trim', dep=0.3):
    """A tall window cut into its wall, its shutters set back and a plaster frame round it, behind a reja standing out on
    its sill: posts, rails and turned balusters, front and sides, under a moulded hood with a little tiled slope."""
    f.holes.append(put(window_outline(w, h, 'rect'), u, z))
    shutters(f, u, z, w, h, shut, dep)
    f.prism(frame, put(band(w + 0.36, h + 0.18, w + 0.02, h + 0.01, 'rect'), u, z), -0.05, 0.07)
    D, hw = 0.44, w / 2 + 0.15
    f.prism(wood, quad(u - hw - 0.07, z - 0.2, u + hw + 0.07, z - 0.02), -0.05, D + 0.08)
    f.prism(wood, quad(u - hw + 0.06, z - 0.4, u + hw - 0.06, z - 0.2), -0.05, D - 0.12)
    f.prism(wood, quad(u - hw - 0.04, z - 0.03, u + hw + 0.04, z + 0.07), -0.05, D + 0.03)
    f.prism(wood, quad(u - hw - 0.05, z + h, u + hw + 0.05, z + h + 0.14), -0.05, D + 0.05)
    for s in (-1, 1):
        f.prism(wood, quad(u + s * hw - 0.05, z - 0.02, u + s * hw + 0.05, z + h + 0.01), D - 0.09, D + 0.02)
        for d in (0.13, 0.28):
            x, y = f.xy(u + s * (hw - 0.02), d)
            baluster(wood, x, y, z + 0.07, h - 0.07, 0.05)
    n = max(4, round(2 * hw / 0.19))
    for k in range(1, n):
        x, y = f.xy(u - hw + 2 * hw * k / n, D - 0.04)
        baluster(wood, x, y, z + 0.07, h - 0.07, 0.052)
    zt = z + h + 0.14
    f.prism(frame, quad(u - hw - 0.18, zt, u + hw + 0.18, zt + 0.12), -0.05, D + 0.18)
    f.side('tileP', u, 2 * hw + 0.34, [(-0.05, zt + 0.12), (D + 0.26, zt + 0.12), (D + 0.26, zt + 0.19), (-0.05, zt + 0.46)])


def framed_window(f, u, z, w, h, fill, frame='trim', dep=0.35, shape='rect', hood='cornice', sill=True, fw=0.2):
    """A window cut in: glass or shutters set back, its frame standing proud, a sill and a hood."""
    f.holes.append(put(window_outline(w, h, shape), u, z))
    if fill == 'glass':
        glazing(f, u, z, w, h, dep, shape)
    else:
        shutters(f, u, z, w, h, fill, dep, shape)
    f.prism(frame, put(band(w + 2 * fw, h + fw, w + 0.02, h + 0.01, shape), u, z), -0.05, 0.1)
    if sill:
        f.prism(frame, quad(u - w / 2 - fw - 0.1, z - 0.2, u + w / 2 + fw + 0.1, z - 0.02), -0.05, 0.22)
    top = z + h + fw
    hw = w / 2 + fw + 0.16
    if hood == 'cornice':
        f.prism(frame, quad(u - hw + 0.1, top + 0.01, u + hw - 0.1, top + 0.12), -0.05, 0.17)
        f.prism(frame, quad(u - hw, top + 0.12, u + hw, top + 0.28), -0.05, 0.28)
    elif hood == 'pediment':
        f.prism(frame, quad(u - hw, top + 0.01, u + hw, top + 0.16), -0.05, 0.26)
        f.prism(frame, [(u - hw, top + 0.16), (u + hw, top + 0.16), (u, top + 0.16 + hw * 0.42)], -0.05, 0.24)
    elif hood == 'arch':
        zs = z + h - w / 2
        f.prism(frame, head_band(u, zs, w / 2 + fw + 0.24, w / 2 + fw + 0.02), -0.05, 0.2)


def balcony_window(f, u, z, w, h, wood, shut, frame='trim', dep=0.35):
    """A French window cut in, shutters set back, framed, opening onto a wooden balcony of turned balusters on brackets."""
    framed_window(f, u, z, w, h, shut, frame, dep, 'rect', 'cornice', sill=False)
    D, hw = 0.68, w / 2 + 0.45
    f.prism(wood, quad(u - hw, z - 0.18, u + hw, z + 0.02), -0.05, D)
    for s in (-1, 1):
        f.side(wood, u + s * (hw - 0.2), 0.14, [(-0.05, z - 0.75), (0.1, z - 0.75), (D - 0.08, z - 0.18), (-0.05, z - 0.18)])
        f.prism(wood, quad(u + s * hw - 0.06, z, u + s * hw + 0.06, z + 1.05), D - 0.12, D)
        for d in (0.18, 0.4):
            x, y = f.xy(u + s * (hw - 0.04), d)
            baluster(wood, x, y, z + 0.06, 0.88, 0.05)
        x0, y0 = f.xy(u + s * (hw - 0.04), -0.05)
        x1, y1 = f.xy(u + s * (hw - 0.04), D - 0.06)
        beam(wood, (x0, y0, z + 0.99), (x1, y1, z + 0.99), 0.1)
    f.prism(wood, quad(u - hw - 0.03, z + 0.95, u + hw + 0.03, z + 1.07), D - 0.13, D + 0.02)
    n = max(4, round(2 * hw / 0.18))
    for k in range(1, n):
        x, y = f.xy(u - hw + 2 * hw * k / n, D - 0.06)
        baluster(wood, x, y, z + 0.06, 0.88, 0.05)


def door_framed(f, u, z, w, h, leaf, frame='trim', dep=0.36, shape='rect', top='cornice', pw=0.28):
    """A doorway cut in: its two leaves set back with raised panels, an architrave round it, pilasters on bases with
    capitals each side, a frieze and cornice over them, a pediment on top, a stone threshold. Returns its width on
    the wall."""
    out = window_outline(w, h, shape)
    f.holes.append(put(out, u, z))
    f.prism(leaf, put(offset_outline(out, 0.05), u, z), -dep - 0.1, -dep)
    hs = h - (w / 2 if shape == 'round' else 0.0)
    for s in (-1, 1):
        a0, a1 = sorted((u + s * 0.08, u + s * (w / 2 - 0.1)))
        f.prism(leaf, quad(a0, z + 0.25, a1, z + hs * 0.42), -dep - 0.02, -dep + 0.06)
        f.prism(leaf, quad(a0, z + hs * 0.5, a1, z + hs - 0.15), -dep - 0.02, -dep + 0.06)
    f.prism('shade', quad(u - 0.018, z, u + 0.018, z + hs), -dep - 0.02, -dep + 0.02)
    f.prism(frame, put(band(w + 0.24, h + 0.12, w + 0.02, h + 0.01, shape), u, z), -0.05, 0.1)
    pu = w / 2 + 0.14 + pw / 2
    ztop = z + h + 0.12
    for s in (-1, 1):
        c = u + s * pu
        f.prism(frame, quad(c - pw / 2, z, c + pw / 2, ztop), -0.05, 0.16)
        f.prism(frame, quad(c - pw / 2 - 0.06, z, c + pw / 2 + 0.06, z + 0.38), -0.05, 0.21)
        f.prism(frame, quad(c - pw / 2 - 0.06, ztop - 0.18, c + pw / 2 + 0.06, ztop), -0.05, 0.22)
    W = 2 * pu + pw + 0.2
    f.prism(frame, quad(u - W / 2, ztop, u + W / 2, ztop + 0.34), -0.05, 0.15)
    f.prism(frame, quad(u - W / 2 - 0.13, ztop + 0.34, u + W / 2 + 0.13, ztop + 0.5), -0.05, 0.31)
    if top == 'pediment':
        f.prism(frame, [(u - W / 2 - 0.08, ztop + 0.5), (u + W / 2 + 0.08, ztop + 0.5), (u, ztop + 0.5 + 0.42)], -0.05, 0.24)
    elif top == 'seg':
        f.prism(frame, seg_band(u, ztop + 0.5, W / 2 + 0.08, 0.5, 0.17, n=14), -0.05, 0.24)
    f.prism('stone', quad(u - w / 2 - 0.08, z - 0.2, u + w / 2 + 0.08, z + 0.02), -dep, 0.3)
    return 2 * pu + pw + 0.12


def open_arch(f, u, z, w, h, frame, ring=0.2, proud=0.08, key=True, imposts=True):
    """An arch cut right through its wall, nothing in it: the archivolt round its head, a keystone, imposts at its springing."""
    f.holes.append(put(window_outline(w, h, 'round'), u, z))
    zs = z + h - w / 2
    f.prism(frame, head_band(u, zs, w / 2 + ring, w / 2 + 0.01, n=14), -0.05, proud)
    if key:
        f.prism(frame, [(u - 0.16, z + h - 0.06), (u + 0.16, z + h - 0.06), (u + 0.22, z + h + ring + 0.16), (u - 0.22, z + h + ring + 0.16)], -0.05, proud + 0.08)
    if imposts:
        for s in (-1, 1):
            a0, a1 = sorted((u + s * (w / 2 + 0.01), u + s * (w / 2 + ring + 0.04)))
            f.prism(frame, quad(a0, zs - 0.2, a1, zs), -0.05, proud + 0.04)


def oculus(f, u, zc, r, frame='trim', glass='glass', dep=0.35):
    """A round window cut in, glass set back with a cross of bars, a moulded ring round it."""
    f.holes.append(circle(u, zc, r))
    f.prism(glass, circle(u, zc, r + 0.06), -dep - 0.1, -dep)
    f.prism(frame, quad(u - 0.04, zc - r, u + 0.04, zc + r), -dep - 0.02, -dep + 0.05)
    f.prism(frame, quad(u - r, zc - 0.04, u + r, zc + 0.04), -dep - 0.02, -dep + 0.05)
    for sgn in (1, -1):
        b = head_band(0.0, 0.0, r + 0.2, r + 0.01, n=12)
        f.prism(frame, [(u + a, zc + sgn * v) for a, v in b], -0.05, 0.14)


def portal(f, u, z, w, h, leaf='door', frame='trim', orders=2, step=0.28, dstep=0.24):
    """A doorway cut deep into its wall, its orders of round arches stepping in to the door far back, with its panels."""
    sizes = [(w + 2 * step * k, h + step * k) for k in range(orders + 1)]
    wo, ho = sizes[-1]
    f.holes.append(put(window_outline(wo, ho, 'round'), u, z))
    rear = -dstep * orders - 0.3
    for k in range(orders, 0, -1):
        (a, b), (c, d) = sizes[k], sizes[k - 1]
        f.prism(frame, put(band(a + 0.06, b + 0.03, c, d, 'round'), u, z), rear, -dstep * (orders - k) + 0.06)
    out = window_outline(w, h, 'round')
    f.prism(leaf, put(offset_outline(out, 0.05), u, z), rear - 0.1, rear + 0.04)
    hs = h - w / 2
    for s in (-1, 1):
        a0, a1 = sorted((u + s * 0.1, u + s * (w / 2 - 0.12)))
        for z0, z1 in ((0.3, hs * 0.36), (hs * 0.44, hs * 0.78), (hs * 0.86, hs - 0.1)):
            f.prism(leaf, quad(a0, z + z0, a1, z + z1), rear - 0.02, rear + 0.11)
    f.prism('shade', quad(u - 0.02, z, u + 0.02, z + h - 0.02), rear - 0.02, rear + 0.07)
    f.prism('stone', quad(u - wo / 2 - 0.1, z - 0.2, u + wo / 2 + 0.1, z + 0.02), rear, 0.35)
    return wo, ho


# ------------------------------------------------------------------ roofs in courses
PITCH = math.tan(math.radians(27.0))


def gable_roof(role, x0, y0, x1, y1, ze, along, tp=PITCH, ov=0.6, ovg=0.3, th=0.22, course=0.55, lip=0.08, ridge='ridge'):
    """A pitched roof whose ridge runs along x or y: a shell of tiles in courses, each course's foot standing proud, its
    underside meeting the walls just under ze, ridge tiles along its top. Returns the ridge's height."""
    if along == 'x':
        p0, p1, a0, a1 = y0, y1, x0, x1
    else:
        p0, p1, a0, a1 = x0, x1, y0, y1
    m, half = (p0 + p1) / 2, (p1 - p0) / 2
    zu = ze - 0.05
    z_eu, z_ru = zu - ov * tp, zu + half * tp
    n = max(3, round((half + ov) * math.hypot(1.0, tp) / course))
    top = coursed_profile(p0 - ov, p1 + ov, z_eu + th, m, z_ru + th, n, lip)
    shell = top + [(p1 + ov, z_eu), (m, z_ru), (p0 - ov, z_eu)]
    prism = K.prism_x if along == 'x' else K.prism_y
    prism(f'{role}{along.upper()}', a0 - ovg, a1 + ovg, shell)
    zt = z_ru + th
    if ridge:
        prism(ridge, a0 - ovg - 0.04, a1 + ovg + 0.04, [(m - 0.2, zt - 0.1), (m + 0.2, zt - 0.1), (m + 0.14, zt + 0.1), (m, zt + 0.17), (m - 0.14, zt + 0.1)])
    return zt


def coursed_dome(name, mat, x, y, z, R, H, n=6, lip=0.09):
    """A dome laid in courses of tiles, each course's foot standing proud of the one above."""
    prof, flags = [(0.004, 0.0), (R + lip, 0.0)], [False]
    for c in range(n):
        a0, a1 = (math.pi / 2) * c / n, (math.pi / 2) * (c + 1) / n
        prof += [(R * math.cos(a0) + lip, H * math.sin(a0) + lip * 0.6), (max(R * math.cos(a1), 0.004), H * math.sin(a1))]
        flags += [False, True]
    rev(name, mat, prof[:-1] + [(0.004, H)], x, y, z, segs=32, smooth=flags[:len(prof) - 1])
    return [(R * math.cos((math.pi / 2) * c / n) + lip + 0.03, H * math.sin((math.pi / 2) * c / n) + lip * 0.6) for c in range(n)] + [(0.05, H + 0.02)]




# ================================================================== the layout (plan metres; the camera looks in from -x, -y)
BF = -2.0                                             # the church's front (its central bay); the towers stand 0.6 before it
TL = (-17.1, -13.1)                                   # the left tower's x
TR = (-5.5, -1.5)                                     # the right tower's x
TY0, TY1 = BF - 0.6, 1.4                              # the towers' front and back
NX0, NX1, NY1 = -16.3, -2.3, 19.0                     # the nave
ZE_N = 11.55                                          # the nave's eaves
CW = -1.0                                             # the convent's front (x), the houses' fronts in line with it
CY0, CY1, CX1 = -11.6, 10.0, 15.5                     # the convent's south, north and east
PX0, PX1, PY0, PY1 = 5.2, 10.2, -5.6, 4.4             # its patio
ZE_C = 9.98                                           # its eaves
ARC0 = TY0                                            # the arcade runs from the tower's front line south to the convent's corner


# ------------------------------------------------------------------ the atrium before the church
K.box('flag', TL[0] - 0.4, BF - 2.4, TR[1] + 0.3, BF + 0.2, -0.05, 0.18)
K.box('flag', TL[0] - 0.1, BF - 1.6, TR[1] + 0.05, BF + 0.25, 0.1, 0.35)


# ------------------------------------------------------------------ the church: the towers
def tower(tx0, tx1, left):
    def dec(f, side):
        L = f.L
        if side == 0:                                 # the front: the side door, the oculus, the upper window
            dw = door_framed(f, L / 2, 0.35, 1.4, 3.2, 'door', 'trim', shape='round', top='seg')
            oculus(f, L / 2, 6.1, 0.4)
            framed_window(f, L / 2, 8.75, 0.85, 1.6, 'glass', hood='cornice')
            runs_with_gaps(f, 'trim', -0.096 if left else -0.04, L + 0.04, 0.35, 0.85, 0.1, [(L / 2 - dw / 2, L / 2 + dw / 2)])
            f.run('trim', [(-0.05, 7.88), (0.16, 7.88), (0.16, 8.12), (-0.05, 8.12)], -0.156 if left else -0.02, L + 0.02)
        elif side == 3 and left:                      # the outer side we see
            framed_window(f, L / 2, 4.4, 0.8, 1.4, 'glass', hood='cornice')
            framed_window(f, L / 2, 8.75, 0.85, 1.6, 'glass', hood='cornice')
            runs_with_gaps(f, 'trim', 0.0, L + 0.096, 0.0, 0.85, 0.1)
            f.run('trim', [(-0.05, 7.88), (0.16, 7.88), (0.16, 8.12), (-0.05, 8.12)], -0.02, L + 0.156)
        if side == 0 or (side == 3 and left):
            for uu in (0.32, L - 0.32):
                pilaster(f, 'trim', uu, 0.35, 12.05, w=0.56, out=0.18)

    outline = [(tx0, TY0), (tx1, TY0), (tx1, TY1), (tx0, TY1)]
    walls4(tx0, TY0, tx1, TY1, -0.2, 12.7, 'church', 0.7, dec)
    K.cornice('trim', outline, 12.85, out=0.55, h=0.8)
    K.box('trim', tx0 + 0.05, TY0 + 0.05, tx1 - 0.05, TY1 - 0.05, 12.55, 12.8)
    # the belfry: open on all four sides, its bell hung in the middle
    bx0, by0, bx1, by1 = tx0 + 0.3, TY0 + 0.3, tx1 - 0.3, TY1 - 0.3

    def bel(f, side):
        L = f.L
        open_arch(f, L / 2, 13.3, 1.5, 2.8, 'trim', ring=0.2)
        for uu in (0.26, L - 0.26):
            pilaster(f, 'trim', uu, 12.75, 16.45, w=0.42, out=0.16)
        f.prism('trim', quad(L / 2 - 0.95, 13.12, L / 2 + 0.95, 13.3), -0.05, 0.14)

    walls4(bx0, by0, bx1, by1, 12.72, 17.0, 'church', 0.45, bel)
    K.box('trim', bx0 + 0.25, by0 + 0.25, bx1 - 0.25, by1 - 0.25, 12.8, 13.24)
    K.box('church', bx0 + 0.25, by0 + 0.25, bx1 - 0.25, by1 - 0.25, 16.45, 16.95)
    K.box('church', bx0 + 0.06, by0 + 0.06, bx1 - 0.06, by1 - 0.06, 16.9, 17.12)
    K.cornice('trim', [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], 17.3, out=0.45, h=0.75)
    cx, cy = (tx0 + tx1) / 2, (TY0 + TY1) / 2
    rev(nm('bell'), M['bronze'], [(0.004, 0.02), (0.5, 0.0), (0.53, 0.06), (0.35, 0.32), (0.31, 0.72), (0.22, 0.9), (0.004, 0.95)], cx, cy, 14.85, segs=20)
    K.box('beam', cx - 1.2, cy - 0.09, cx + 1.2, cy + 0.09, 15.8, 16.02)
    for sx in (bx0 - 0.14, bx1 + 0.14):
        for sy in (by0 - 0.14, by1 + 0.14):
            urn('trim', sx, sy, 17.3, 1.25)
    # the drum, the ribbed cupola in courses, the open lantern and its cross
    R8 = 1.3 / math.cos(math.pi / 8)
    octo = [(cx + R8 * math.cos(math.pi / 8 + k * math.pi / 4), cy + R8 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    K.solid('church', octo, 17.05, 18.45)
    K.band('trim', octo, 17.05, 17.4, 0.12)
    K.cornice('trim', octo, 18.6, out=0.28, h=0.45)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        K.turned_box('trim', cx + R8 * 0.97 * math.cos(a), cy + R8 * 0.97 * math.sin(a), 0.3, 0.3, 17.4, 18.2, a)
    ribs = coursed_dome(nm('cupola'), ROLES['cupola'], cx, cy, 18.55, 1.32, 1.85, n=6)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        pts = [(cx + r * math.cos(a), cy + r * math.sin(a), 18.55 + zz) for r, zz in ribs]
        for A, B in zip(pts, pts[1:]):
            beam('trim', A, B, 0.16)
    lathe_bm('trim', [(0.46, 0.0), (0.46, 0.14), (0.001, 0.15)], cx, cy, 20.3, segs=8)
    lathe_bm('shade', [(0.17, 0.0), (0.17, 0.66), (0.001, 0.67)], cx, cy, 20.38, segs=8)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        K.turned_box('trim', cx + 0.33 * math.cos(a), cy + 0.33 * math.sin(a), 0.11, 0.11, 20.4, 20.98, a)
    lathe_bm('trim', [(0.47, 0.0), (0.47, 0.12), (0.26, 0.26), (0.12, 0.42), (0.1, 0.5), (0.16, 0.56), (0.02, 0.68)], cx, cy, 20.96, segs=8)
    cross('iron', cx, cy, 21.6, 0.0, -1.0, 1.5)


tower(*TL, True)
tower(*TR, False)


# ------------------------------------------------------------------ the church: the central bay, its portal, window and Baroque gable
def bay(f):
    L, uc = f.L, f.L / 2
    wo, ho = portal(f, uc, 0.35, 2.4, 4.6, 'door', 'trim', orders=2, step=0.28)
    pu = wo / 2 + 0.48
    ztop = 0.35 + ho + 0.32
    for s in (-1, 1):
        c = uc + s * pu
        f.prism('trim', quad(c - 0.38, 0.35, c + 0.38, 1.25), -0.05, 0.42)                       # the pedestal
        f.prism('trim', quad(c - 0.28, 1.25, c + 0.28, ztop), -0.05, 0.3)                        # the pilaster
        f.prism('trim', quad(c - 0.36, ztop - 0.36, c + 0.36, ztop), -0.05, 0.4)                 # its capital
        f.prism('trim', quad(c - 0.33, 1.25, c + 0.33, 1.6), -0.05, 0.36)                        # its base
    W = 2 * pu + 0.9
    f.prism('trim', quad(uc - W / 2, ztop, uc + W / 2, ztop + 0.32), -0.05, 0.32)                # the architrave
    f.prism('church', quad(uc - W / 2 + 0.05, ztop + 0.32, uc + W / 2 - 0.05, ztop + 0.7), -0.05, 0.25)   # the frieze
    f.prism('trim', quad(uc - W / 2 - 0.18, ztop + 0.7, uc + W / 2 + 0.18, ztop + 0.92), -0.05, 0.5)     # the cornice
    f.prism('trim', seg_band(uc, ztop + 0.92, W / 2 + 0.1, 0.78, 0.24, n=18), -0.05, 0.42)       # the segmental pediment
    f.prism('trim', [(uc - 0.3, 0.35 + ho - 0.08), (uc + 0.3, 0.35 + ho - 0.08), (uc + 0.38, ztop + 0.02), (uc - 0.38, ztop + 0.02)], -0.05, 0.36)
    # the choir window over it, the string course, the bay's pilasters, plinth and cornice
    framed_window(f, uc, 8.65, 1.5, 2.55, 'glass', hood='arch', fw=0.24)
    f.prism('trim', quad(uc - 1.25, 8.4, uc + 1.25, 8.6), -0.05, 0.26)
    f.run('trim', [(-0.05, 7.9), (0.2, 7.9), (0.2, 8.16), (-0.05, 8.16)], -0.03, L + 0.03)
    for uu in (0.6, L - 0.6):
        pilaster(f, 'trim', uu, 0.35, 12.15, w=0.7, out=0.32)
    runs_with_gaps(f, 'trim', -0.03, L + 0.03, 0.35, 0.9, 0.12, [(uc - pu - 0.4, uc + pu + 0.4)])
    f.run('trim', cornice_prof(13.05, out=0.62, h=0.8), -0.03, L + 0.03)


FB = Face(TL[1] - 0.05, BF, TR[0] + 0.05, BF)
bay(FB)
FB.build('church', quad(0.0, -0.2, FB.L, 12.9), 0.8)
# the gable: concave scrolls rising to convex shoulders and a crest, its coping, oculus, scroll bosses, urns and cross
G0 = 12.75
GU = FB.L / 2
half = [(3.85, 0.0), (3.85, 0.95)]
half += [(3.85 - 1.05 * math.sin(t), 2.0 - 1.05 * math.cos(t)) for t in (math.pi / 2 * k / 6 for k in range(1, 7))]
half += [(2.55, 2.15)]
half += [(0.62 + 1.93 * math.cos(t), 2.15 + 2.05 * math.sin(t)) for t in (math.pi / 2 * k / 8 for k in range(1, 8))]
half += [(0.62, 4.2), (0.4, 4.42), (0.0, 4.55)]
gable_pts = [(GU + a, G0 + b) for a, b in half] + [(GU - a, G0 + b) for a, b in reversed(half[:-1])]
GF = Face(TL[1] - 0.05, BF, TR[0] + 0.05, BF)
oculus(GF, GU, G0 + 2.25, 0.55)
GF.build('church', gable_pts[::-1], 0.6)
edge = gable_pts[1:-1]
for (u0, z0), (u1, z1) in zip(edge, edge[1:]):
    L = math.hypot(u1 - u0, z1 - z0)
    nu, nz = (z1 - z0) / L, -(u1 - u0) / L
    if nz < 0:
        nu, nz = -nu, -nz
    GF.prism('trim', [(u0 - nu * 0.04, z0 - nz * 0.04), (u1 - nu * 0.04, z1 - nz * 0.04), (u1 + nu * 0.24, z1 + nz * 0.24), (u0 + nu * 0.24, z0 + nz * 0.24)], -0.08, 0.18)
for s in (-1, 1):
    GF.prism('trim', circle(GU + s * 3.35, G0 + 0.62, 0.3, 16), -0.05, 0.3)
    GF.prism('church', circle(GU + s * 3.35, G0 + 0.62, 0.13, 12), -0.05, 0.36)
x, y = GF.xy(GU, -0.3)
lathe_bm('trim', [(0.3, 0.0), (0.3, 0.2), (0.18, 0.28), (0.12, 0.4)], x, y, G0 + 4.5, segs=8)
cross('iron', x, y, G0 + 4.88, 0.0, -1.0, 1.6)
for uu in (0.6, FB.L - 0.6):
    x, y = FB.xy(uu, 0.3)
    lathe_bm('trim', [(0.4, 0.0), (0.4, 0.4), (0.3, 0.45), (0.3, 0.52)], x, y, 13.0, segs=4, rot=math.pi / 4)
    urn('trim', x, y, 13.52, 1.4)


# ------------------------------------------------------------------ the church: the nave, its side wall and roof
def nave(f, side):
    L = f.L
    if side == 3:                                     # the long side we see: buttress-pilasters, windows, the side door
        for uu in (0.45, 5.25, 15.3):
            f.side('church', uu, 0.95, [(-0.3, -0.2), (0.75, -0.2), (0.75, 6.8), (0.48, 7.6), (0.48, 10.4), (-0.3, 10.4)])
            f.side('trim', uu, 1.05, [(-0.3, -0.2), (0.85, -0.2), (0.85, 0.9), (-0.3, 0.9)])
        for uu in (2.8, 7.7, 12.85):
            framed_window(f, uu, 6.7, 1.3, 2.5, 'glass', shape='round', hood='arch', fw=0.22)
        dw = door_framed(f, 10.25, 0.12, 1.7, 3.6, 'door', 'trim', shape='round', top='pediment')
        runs_with_gaps(f, 'trim', 0.0, L, 0.0, 0.9, 0.12, [(10.25 - dw / 2, 10.25 + dw / 2)])
        f.run('trim', [(-0.05, 5.6), (0.16, 5.6), (0.16, 5.84), (-0.05, 5.84)], 0.0, L)


def nave_tops(side, ua, ub):
    if side == 2:
        return [(ua, -0.2), (ub, -0.2), (ub, ZE_N + 0.03), ((ua + ub) / 2, ZE_N - 0.05 + (NX1 - NX0) / 2 * PITCH + 0.1), (ua, ZE_N + 0.03)]
    return quad(ua, -0.2, ub, ZE_N + 0.03)


walls4(NX0, TY1, NX1, NY1, -0.2, ZE_N, 'church', 0.8, nave, nave_tops, skip=(0,))
K.cornice('trim', [(NX0, TY1), (NX1, TY1), (NX1, NY1), (NX0, NY1)], 11.2, out=0.55, h=0.75)
gable_roof('roof', NX0, BF + 0.45, NX1, NY1, ZE_N, 'y', ov=0.5, ovg=0.3, course=0.6)


# ------------------------------------------------------------------ the convent: the arcade in real depth, balconies above, its wings round a patio
BAYS = [ARC0 - 0.35 - 2.1 * (k + 0.5) for k in range(4)]          # the arcade bays' middles (y)
WIN_HIDDEN = [8.0, 4.5, 1.0]                                     # windows behind the church (y)
WR, ER = (CW + PX0) / 2, (PX1 + CX1) / 2                         # the west and east wings' ridges (x)
ZT_C = ZE_C + 0.03
ZG_W = ZE_C - 0.05 + (PX0 - CW) / 2 * PITCH + 0.1
ZG_E = ZE_C - 0.05 + (CX1 - PX1) / 2 * PITCH + 0.1
ZG_S = ZE_C - 0.05 + (PY0 - CY0) / 2 * PITCH + 0.1


def convent(f, side):
    L = f.L
    if side == 3:                                     # the front over the square: u runs south from y = CY1
        uy = lambda y: CY1 - y
        for y in BAYS:
            u = uy(y)
            open_arch(f, u, 0.1, 1.6, 3.4, 'trim', ring=0.18, proud=0.07)
            balcony_window(f, u, 5.42, 1.1, 2.55, 'wdB', 'shG')
        for u in [uy(ARC0 - 0.3)] + [uy(y) + 1.05 for y in BAYS]:
            f.prism('trim', quad(u - 0.15, 0.24, u + 0.15, 4.3), -0.05, 0.13)
            f.prism('trim', quad(u - 0.21, 0.24, u + 0.21, 0.6), -0.05, 0.18)
            f.prism('trim', quad(u - 0.2, 4.0, u + 0.2, 4.3), -0.05, 0.2)
        for y in WIN_HIDDEN:
            framed_window(f, uy(y), 5.7, 1.1, 2.2, 'shG', hood='cornice')
            framed_window(f, uy(y), 1.1, 1.0, 1.9, 'shG', hood='cornice')
        runs_with_gaps(f, 'trim', 0.0, L + 0.075, -0.2, 0.55, 0.08, [(uy(y) - 0.8, uy(y) + 0.8) for y in BAYS])
        f.run('trim', [(-0.05, 4.45), (0.2, 4.45), (0.2, 4.72), (-0.05, 4.72)], 0.0, L + 0.196)
    elif side == 0:                                   # the south side, over the houses' roofs: u runs east from x = CW
        for u in (3.1, 8.4, 11.6, 14.8):
            framed_window(f, u, 5.7, 1.1, 2.2, 'shG', hood='cornice')
        for u in (8.4, 11.6, 14.8):
            framed_window(f, u, 1.1, 1.0, 1.9, 'shG', hood='cornice')
        runs_with_gaps(f, 'trim', -0.075, L, -0.2, 0.55, 0.08)
        f.run('trim', [(-0.05, 4.45), (0.2, 4.45), (0.2, 4.72), (-0.05, 4.72)], -0.196, L)
        pilaster(f, 'trim', 0.34, 0.55, 9.0, w=0.55, out=0.15)


def convent_tops(side, ua, ub):
    """The outer walls up under the eaves, rising into the gable ends of the wings whose roofs end over them."""
    if side == 0:                                     # south: the west wing's gable end (u = x - CW)
        return [(ua, -0.2), (ub, -0.2), (ub, ZT_C), (PX0 - CW, ZT_C), (WR - CW, ZG_W), (ua, ZT_C)]
    if side == 1:                                     # east: the south wing's gable end (u = y - CY0)
        return [(ua, -0.2), (ub, -0.2), (ub, ZT_C), (PY0 - CY0, ZT_C), ((PY0 - CY0) / 2, ZG_S), (ua, ZT_C)]
    if side == 2:                                     # north: both side wings' gable ends (u = CX1 - x)
        return [(ua, -0.2), (ub, -0.2), (ub, ZT_C), (CX1 - WR, ZG_W), (CX1 - PX0, ZT_C), (CX1 - PX1, ZT_C), (CX1 - ER, ZG_E), (ua, ZT_C)]
    return quad(ua, -0.2, ub, ZT_C)


walls4(CW, CY0, CX1, CY1, -0.2, ZT_C, 'convent', 0.7, convent, convent_tops)
# the patio's walls, their faces turned in on it, the upper windows cut into the two sides we look down on, its flags
PE, PN = Face(PX1, PY1, PX1, PY0), Face(PX0, PY1, PX1, PY1)
for f_ in (PE, PN):
    n_ = max(2, int(f_.L / 2.4))
    for k in range(n_):
        framed_window(f_, f_.L * (k + 0.5) / n_, 5.9, 1.0, 2.0, 'shG', hood='cornice')
PE.build('convent', quad(-0.4, -0.2, PE.L + 0.4, ZT_C), 0.4)
PN.build('convent', quad(0.0, -0.2, PN.L, ZT_C), 0.4)
PW = Face(PX0, PY0, PX0, PY1)
PW.build('convent', quad(-0.4, -0.2, PW.L + 0.4, ZT_C), 0.4)
PS = Face(PX1, PY0, PX0, PY0)
PS.build('convent', quad(0.0, -0.2, PS.L, ZT_C), 0.4)
K.box('flag', PX0 - 0.1, PY0 - 0.1, PX1 + 0.1, PY1 + 0.1, -0.05, 0.06)
K.cornice('trim', [(CW, CY0), (CX1, CY0), (CX1, CY1), (CW, CY1)], 9.62, out=0.55, h=0.75)
# the gallery behind the arcade: its floor and step, beamed ceiling, back wall with doors and rejas, and its north end
K.box('flag', CW - 0.6, CY0 + 0.2, 2.25, ARC0, -0.05, 0.24)
K.box('stone', CW - 0.9, CY0 + 0.2, CW - 0.55, ARC0, -0.05, 0.12)
K.box('convent', CW + 0.62, CY0 + 0.62, 2.28, ARC0 + 0.05, 4.22, 4.62)
for k in range(9):
    y = ARC0 - 0.5 - (ARC0 - CY0 - 1.2) * k / 8
    K.box('beam', CW + 0.65, y - 0.09, 2.2, y + 0.09, 4.02, 4.24)
GB = Face(2.2, ARC0, 2.2, CY0 + 0.65)
for k, y in enumerate(BAYS):
    u = ARC0 - y
    if k % 2 == 0:
        door_framed(GB, u, 0.24, 1.15, 2.7, 'doorG', 'trim', shape='round', top='cornice', pw=0.2)
    else:
        reja(GB, u, 1.0, 0.95, 1.8, 'wdB', 'shG')
GB.build('convent', quad(0.0, 0.0, GB.L, 4.4), 0.35)
GN = Face(CW + 0.65, ARC0, 2.25, ARC0)
door_framed(GN, GN.L / 2, 0.24, 0.95, 2.5, 'door', 'trim', shape='rect', top='cornice', pw=0.18)
GN.build('convent', quad(0.0, 0.0, GN.L, 4.3), 0.3)
# the wings' roofs: the west wing's runs the whole length, the south wing's from it to the east end, the east and north
# wings' between the ridges
gable_roof('roof', CW, CY0, PX0, CY1, ZE_C, 'y', ov=0.55)
gable_roof('roof', WR + 0.3, CY0, CX1, PY0, ZE_C, 'x', ov=0.55)
gable_roof('roof', PX1, (CY0 + PY0) / 2 + 0.3, CX1, CY1, ZE_C, 'y', ov=0.55)
gable_roof('roof', WR + 0.3, PY1, ER - 0.3, CY1, ZE_C, 'x', ov=0.55)


# ------------------------------------------------------------------ the colonial houses
def house(x0, y0, x1, y1, front, ze, tone, seed, plan, side_plan=(), skip=()):
    """A one-storey colonial house fronting -y ('S') or -x ('W'): walls cut by its tall rejas and framed door, a plinth,
    corner pilasters, a frieze, eaves on brackets and a tiled roof in courses whose ridge runs along its front."""
    hr = random.Random(seed)
    wall, zoc = f'w{tone}', f'z{tone}'
    wood, shut = WOODS[hr.randrange(len(WOODS))]
    leaf = hr.choice(('door', 'doorG', 'doorU', 'door'))
    fs, gs = (0, (1, 3)) if front == 'S' else (3, (0, 2))
    vis_side = 0 if front == 'W' else 3
    depth = (y1 - y0) if front == 'S' else (x1 - x0)
    ov = 0.85
    zu = ze - 0.05
    z_ru = zu + depth / 2 * PITCH

    def dec(f, side):
        L = f.L
        if side == fs:
            gaps = []
            for kind, u in plan:
                if kind == 'win':
                    reja(f, u, 0.72, 1.0, 2.95, wood, shut)
                else:
                    dw = door_framed(f, u, 0.22, 1.3, 3.4, leaf, 'trim', top=hr.choice(('cornice', 'pediment', 'seg')), pw=0.2)
                    gaps.append((u - dw / 2, u + dw / 2))
            runs_with_gaps(f, zoc, -0.06, L + 0.06, -0.2, 0.5, 0.06, gaps)
            for uu in (0.22, L - 0.22):
                pilaster(f, 'trim', uu, 0.5, ze - 0.78, w=0.44, out=0.14)
            nb = int((L - 0.4) / 0.62)
            for k in range(nb + 1):
                uu = 0.2 + (L - 0.4) * k / nb
                f.side('beam', uu, 0.13, [(-0.1, ze - 0.52), (0.14, ze - 0.52), (ov - 0.1, zu - (ov - 0.1) * PITCH - 0.13),
                                          (ov - 0.1, zu - (ov - 0.1) * PITCH + 0.03), (-0.1, zu + 0.1 * PITCH + 0.03)])
        elif side == vis_side and side_plan:
            for kind, u in side_plan:
                reja(f, u, 0.72, 1.0, 2.7, wood, shut)
            runs_with_gaps(f, zoc, -0.06, L + 0.06, -0.2, 0.5, 0.06)
            pilaster(f, 'trim', L - 0.22 if front == 'S' else 0.22, 0.5, ze - 0.78, w=0.44, out=0.14)

    def tops(side, ua, ub):
        if side in gs:
            return [(ua, -0.2), (ub, -0.2), (ub, ze), ((ua + ub) / 2, z_ru + 0.1), (ua, ze)]
        return quad(ua, -0.2, ub, ze + 0.03)

    walls4(x0, y0, x1, y1, -0.2, ze, wall, 0.45, dec, tops, skip)
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('trim', outline, ze - 0.78, ze - 0.62, 0.1)
    K.band(wall, outline, ze - 0.62, ze - 0.54, 0.05)
    gable_roof(f'r{tone % 3}', x0, y0, x1, y1, ze, 'x' if front == 'S' else 'y', ov=ov, ovg=0.3, course=0.5)


for k in range(3):
    ROLES[f'r{k}X'] = tiles(f'cgHouseRoofX{k}', ('#bf633d', '#b35a39', '#c76f47')[k], ('#ab5534', '#a14f31', '#b4613d')[k], 'X')
    ROLES[f'r{k}Y'] = tiles(f'cgHouseRoofY{k}', ('#bf633d', '#b35a39', '#c76f47')[k], ('#ab5534', '#a14f31', '#b4613d')[k], 'Y')
HY = [-12.0, -18.8, -24.2]                            # the right-hand houses' party walls (y)
house(CW, HY[1], 6.0, HY[0], 'W', 5.95, 0, 31, [('win', 1.3), ('door', 3.4), ('win', 5.5)])
house(CW, HY[2], 6.0, HY[1], 'W', 5.55, 1, 37, [('door', 1.75), ('win', 4.1)], side_plan=[('win', 3.4)], skip=(2,))
house(-24.4, BF, -17.6, BF + 7.0, 'S', 6.05, 2, 43, [('win', 1.3), ('door', 3.4), ('win', 5.5)], side_plan=[('win', 3.0)])
house(7.2, -20.8, 12.8, -14.8, 'S', 5.4, 3, 47, [('win', 1.35), ('door', 3.85)])
# the pavements before the houses, with their kerbs
K.box('flag', CW - 1.75, HY[2] - 0.3, CW + 0.05, HY[0] + 0.3, -0.05, 0.2)
K.box('stone', CW - 1.95, HY[2] - 0.3, CW - 1.7, HY[0] + 0.3, -0.05, 0.24)
K.box('flag', -24.7, BF - 1.7, -17.4, BF + 0.05, -0.05, 0.2)
K.box('stone', -24.7, BF - 1.95, -17.4, BF - 1.65, -0.05, 0.24)


# ------------------------------------------------------------------ the square: bands of flags across the setts, its round middle
MX, MY = -10.9, -11.3                                 # the square's middle
for a0, a1, b0, b1 in ((-17.0, -4.6, -17.0, -16.4), (-17.0, -4.6, -5.6, -5.0)):
    K.box('flag', a0, b0, a1, b1, -0.03, 0.05)
for a0, a1 in ((-17.0, -16.4), (-5.2, -4.6)):
    K.box('flag', a0, -16.4, a1, -5.6, -0.03, 0.05)
for ang in (math.pi / 4, -math.pi / 4):
    K.turned_box('flag', MX, MY, 15.0, 0.55, -0.025, 0.04, ang)
K.solid('stone', [(MX + 2.75 * math.cos(2 * math.pi * k / 40), MY + 2.75 * math.sin(2 * math.pi * k / 40)) for k in range(40)], -0.04, 0.17)
K.solid('flag', [(MX + 2.45 * math.cos(2 * math.pi * k / 40), MY + 2.45 * math.sin(2 * math.pi * k / 40)) for k in range(40)], 0.0, 0.21)


# ------------------------------------------------------------------ the tinajones: great earthenware jars, rolled rims and ribs, some half sunk
JAR = [(0.3, 0.0), (0.36, 0.02), (0.44, 0.1), (0.58, 0.25), (0.68, 0.4), (0.715, 0.42), (0.715, 0.46), (0.7, 0.48), (0.765, 0.62), (0.79, 0.78),
       (0.828, 0.8), (0.828, 0.85), (0.79, 0.87), (0.765, 0.98), (0.69, 1.12), (0.728, 1.14), (0.722, 1.18), (0.67, 1.2), (0.55, 1.32), (0.45, 1.42),
       (0.43, 1.47), (0.47, 1.5), (0.56, 1.53), (0.6, 1.59), (0.58, 1.65), (0.52, 1.69), (0.46, 1.7), (0.41, 1.66), (0.39, 1.5), (0.004, 1.48)]
JARS = []


def tinajon(x, y, s=1.0, sunk=0.0, tone=0, z0=0.0):
    z = z0 - sunk * 1.7 * s
    rev(nm('tinajon'), CLAY[tone % 3], [(r * s, h * s) for r, h in JAR], x, y, z, segs=28, rot=rng.uniform(0, 1))
    JARS.append((x, y, 0.83 * s))
    if sunk:
        n = 28
        r0, r1 = 0.8 * s, 0.8 * s + 0.3
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            K.solid('stone', [(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a)),
                              (x + r1 * math.cos(b), y + r1 * math.sin(b)), (x + r0 * math.cos(b), y + r0 * math.sin(b))], z0 - 0.04, z0 + 0.12)


for k, (s, tone) in enumerate(((1.35, 0), (1.15, 1), (1.2, 2))):    # round the square's middle
    a = math.pi / 2 + 2 * math.pi * k / 3
    tinajon(MX + 1.3 * math.cos(a), MY + 1.3 * math.sin(a), s, 0.0, tone, 0.21)
tinajon(CW - 1.3, HY[0] - 0.15, 0.95, 0.0, 1, 0.2)   # on the pavements by the houses
tinajon(CW - 1.3, HY[1] - 0.3, 1.0, 0.0, 2, 0.2)
tinajon(-24.0, BF - 1.3, 0.95, 0.0, 0, 0.2)
tinajon(CW - 1.6, -6.5, 1.1, 0.0, 2)                  # by the arcade
tinajon(-21.0, -7.0, 1.25, 0.0, 2)                    # a pair on the square's west side, one half sunk
tinajon(-19.4, -5.9, 1.05, 0.38, 0)
tinajon(-8.4, -20.4, 1.2, 0.0, 1)                     # and on its south side
tinajon(-6.4, -21.0, 1.05, 0.36, 0)


# ------------------------------------------------------------------ lamp posts, wall lanterns and benches
def lamp(x, y, h=3.9):
    lathe_bm('iron', [(0.27, 0.0), (0.27, 0.22), (0.19, 0.28), (0.19, 0.5), (0.11, 0.62), (0.085, 0.85), (0.075, h - 0.35), (0.13, h - 0.28),
                      (0.13, h - 0.14), (0.08, h - 0.06), (0.08, h)], x, y, 0.0, segs=8)
    K.box('iron', x - 0.25, y - 0.25, x + 0.25, y + 0.25, h - 0.02, h + 0.06)
    K.box('lampGlass', x - 0.17, y - 0.17, x + 0.17, y + 0.17, h + 0.04, h + 0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('iron', x + sx * 0.17 - 0.03, y + sy * 0.17 - 0.03, x + sx * 0.17 + 0.03, y + sy * 0.17 + 0.03, h + 0.03, h + 0.62)
    K.box('iron', x - 0.27, y - 0.27, x + 0.27, y + 0.27, h + 0.6, h + 0.67)
    K.box('iron', x - 0.18, y - 0.18, x + 0.18, y + 0.18, h + 0.67, h + 0.76)
    K.box('iron', x - 0.09, y - 0.09, x + 0.09, y + 0.09, h + 0.76, h + 0.85)
    lathe_bm('iron', [(0.04, 0.0), (0.07, 0.06), (0.04, 0.12), (0.01, 0.16)], x, y, h + 0.85, segs=6)


def wall_lantern(f, u, z):
    """An iron lantern on its bracket, out from a wall."""
    x0, y0 = f.xy(u, -0.05)
    x1, y1 = f.xy(u, 0.66)
    beam('iron', (x0, y0, z + 0.55), (x1, y1, z + 0.55), 0.07)
    beam('iron', (x0, y0, z + 0.05), (*f.xy(u, 0.45), z + 0.52), 0.05)
    x, y = f.xy(u, 0.62)
    K.box('iron', x - 0.03, y - 0.03, x + 0.03, y + 0.03, z + 0.42, z + 0.56)
    K.box('lampGlass', x - 0.13, y - 0.13, x + 0.13, y + 0.13, z - 0.08, z + 0.36)
    K.box('iron', x - 0.17, y - 0.17, x + 0.17, y + 0.17, z + 0.34, z + 0.42)
    K.box('iron', x - 0.15, y - 0.15, x + 0.15, y + 0.15, z - 0.12, z - 0.06)


def bench(x, y, ang):
    """A bench facing ang: three seat slats and two back slats on iron ends with arms."""
    fx, fy = math.cos(ang), math.sin(ang)
    a = ang + math.pi / 2
    for d in (0.16, 0.0, -0.16):
        K.turned_box('beam', x + fx * d, y + fy * d, 1.9, 0.13, 0.42, 0.48, a)
    for z in (0.62, 0.82):
        K.turned_box('beam', x - fx * 0.3, y - fy * 0.3, 1.9, 0.06, z, z + 0.13, a)
    for s in (-0.82, 0.82):
        cx, cy = x - fy * s, y + fx * s
        K.turned_box('iron', cx + fx * 0.2, cy + fy * 0.2, 0.06, 0.07, 0.0, 0.66, a)
        K.turned_box('iron', cx - fx * 0.28, cy - fy * 0.28, 0.06, 0.07, 0.0, 0.98, a)
        K.turned_box('iron', cx - fx * 0.04, cy - fy * 0.04, 0.52, 0.06, 0.36, 0.42, ang)
        K.turned_box('iron', cx - fx * 0.04, cy - fy * 0.04, 0.52, 0.06, 0.62, 0.68, ang)


for lx, ly in ((-18.0, -4.6), (-2.8, -5.0), (-3.3, -13.6), (-3.3, -23.2), (-22.0, -4.6), (MX - 3.4, MY + 3.4), (MX + 3.4, MY - 3.4)):
    lamp(lx, ly)
for f_, u_ in ((Face(CW, HY[0], CW, HY[1]), 2.35), (Face(CW, HY[1], CW, HY[2]), 2.95), (Face(-24.4, BF, -17.6, BF), 2.35)):
    wall_lantern(f_, u_, 4.6)
for a in (math.pi / 2, math.pi, 1.5 * math.pi):
    bench(MX + 4.2 * math.cos(a), MY + 4.2 * math.sin(a), a + math.pi)
bench(-18.2, -11.0, 0.0)
bench(-11.0, -18.2, math.pi / 2)


# ------------------------------------------------------------------ laurels in groups: trunks, boughs and grouped smooth crowns; tree pits
LEAF = [[], [], []]


def laurel(x, y, h, r, tone, pit=True):
    tube(nm('trunk'), M['trunk'], [PL.p(x, y, -0.05), PL.p(x + 0.12, y - 0.08, h * 0.35), PL.p(x + 0.25, y, h * 0.55)], 0.2 * S)
    for j in range(3):
        a = 2 * math.pi * j / 3 + rng.uniform(0, 1)
        tube(nm('bough'), M['trunk'], [PL.p(x + 0.2, y, h * 0.48), PL.p(x + r * 0.45 * math.cos(a), y + r * 0.45 * math.sin(a), h * 0.7)], 0.1 * S)
    for j in range(8):
        a, e = rng.uniform(0, 2 * math.pi), rng.uniform(0.15, 1.0)
        LEAF[tone].append((PL.p(x + r * 0.62 * e * math.cos(a), y + r * 0.62 * e * math.sin(a), h * 0.68 + rng.uniform(-0.3, 0.8)),
                           r * rng.uniform(0.52, 0.66) * S, 0.82))
    LEAF[tone].append((PL.p(x, y, h * 0.86), r * 0.62 * S, 0.8))
    if pit:
        n = 24
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            K.solid('stone', [(x + 0.85 * math.cos(a), y + 0.85 * math.sin(a)), (x + 1.08 * math.cos(a), y + 1.08 * math.sin(a)),
                              (x + 1.08 * math.cos(b), y + 1.08 * math.sin(b)), (x + 0.85 * math.cos(b), y + 0.85 * math.sin(b))], -0.04, 0.16)
        K.solid('soil', [(x + 0.87 * math.cos(2 * math.pi * k / n), y + 0.87 * math.sin(2 * math.pi * k / n)) for k in range(n)], -0.04, 0.09)


TREES = [(-19.4, -13.1, 4.0, 1.75, 0, True), (-20.95, -11.05, 3.7, 1.6, 1, True),          # the square's front corners, kept low
         (-13.1, -19.4, 4.0, 1.75, 2, True), (-11.05, -20.95, 3.7, 1.6, 0, True),
         (-21.6, 6.8, 7.5, 2.3, 1, False), (-20.0, 10.6, 8.0, 2.3, 0, False),               # behind the house on the left
         (15.2, -15.6, 7.4, 2.2, 2, False), (17.8, -12.4, 8.0, 2.3, 0, False),              # beyond the houses on the right
         (19.6, -6.0, 8.0, 2.6, 1, False), (21.0, -1.6, 7.2, 2.5, 2, False)]                # beyond the convent
for tx, ty, th, tr, tone, pit in TREES:
    laurel(tx, ty, th, tr, tone, pit)
for tone in range(3):
    blob_cloud(f'cgCrowns{tone}', CROWNS[tone], LEAF[tone], subdivisions=2)


# ------------------------------------------------------------------ people about the square, on the pavements, the atrium and in the gallery
SPOTS = [(-7.2, -4.0, 0.18), (-12.6, -4.0, 0.18), (0.9, -7.4, 0.24), (0.6, -9.6, 0.24), (CW - 1.0, -14.6, 0.2), (CW - 0.9, -21.4, 0.2),
         (-21.0, BF - 0.9, 0.2)]
for _ in range(3000):
    if len(SPOTS) >= 19:
        break
    x, y = rng.uniform(-22.0, -3.5), rng.uniform(-22.0, -4.8)
    if PL.r(x, y) > REACH - 3.0:
        continue
    if math.hypot(x - MX, y - MY) < 3.2 or any(math.hypot(x - jx, y - jy) < jr + 0.9 for jx, jy, jr in JARS):
        continue
    if any(math.hypot(x - t[0], y - t[1]) < 1.6 for t in TREES):
        continue
    if any(math.hypot(x - p, y - q) < 2.2 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.0))
K.people(SPOTS, PL.people_scale(1.5), seed=2913)

# ================================================================== build, turn the scene on the tile, render
K.build(ROLES)
R = Matrix.Rotation(TURN, 4, 'Z')
for ob in bpy.data.objects:
    if ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = R @ ob.matrix_world
render('historic-centre-of-camaguey')
