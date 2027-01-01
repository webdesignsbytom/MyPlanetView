# Ayutthaya in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and drawn big.
# Wat Phra Si Sanphet's three great chedis in their row, in weathered grey stucco with the brick showing through
# in patches: each on its square base of three redented tiers laid in brick courses, with its mouldings; on each
# side a portico (mondop) on its own podium, its pointed doorway cut deep into its face in layered arched frames,
# a crowned pediment over it, stepped cornices and a little chedi on its roof; steep stairs between sloping cheek
# walls up to the porticoes; the upper terrace, three round ringed mouldings, the bell in its courses, the square
# throne with its blind panels and cornices, the ring of little columns, the stack of rings and the bulb, bands,
# bud and needle of the tip. Brick blocks link the porticoes between the chedis; smaller chedis stand behind.
# To the left the Viharn Phra Mongkhon Bophit on its two-tiered plinth: white walls with pilasters, tall windows
# cut through them with their shutters set back, gilt frames, sills and crowned pediments; the porch of square
# columns with lotus capitals, three doorways with lacquered doors deep in the front wall under crowned frames,
# the stair between naga balustrades; its tiered roofs of real tile courses, orange with green borders, the
# lower skirts on gilt brackets, the ridges with their chofa finials, gilt bargeboards with fins and hang hong
# curls, and carved gilt gable boards. In front the ruins of the great viharn: its laterite and brick platform,
# rows of brick columns broken off at different heights, walls of brick courses fallen to ragged tops with slit
# windows, and its great seated Buddha on a lotus pedestal; a gallery of seated Buddhas on a brick plinth before
# a broken wall, some headless, some in saffron sashes; and the Buddha head held in the roots of a bodhi tree
# (from Wat Mahathat). Ruined chedis, the laterite walk, packed earth, a little lawn, rain trees, visitors.
# Sourced stand-in: every Buddha is a CC0 scan of a seated Burmese Buddha (_sources/artsmia-buddha/), in weathered
# stucco; the headless ones, the sashes and the head in the roots are cut from it.
# The ground is one piece with the base (scenery.Land / ground_tile).
# Run: blender -b --factory-startup -P ayutthaya.py -- ayutthaya-1024.png 1024 ayutthaya.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import Land

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.027)
S = PL.S
K = Kit(PL)
rng = random.Random(1491)
TURN = math.radians(-14.0)               # the set turned so the chedis' row runs across the picture, the viharn's front to the camera


# ------------------------------------------------------------------ small helpers
def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def d_rect(x, y, r):
    return math.hypot(max(r[0] - x, 0.0, x - r[2]), max(r[1] - y, 0.0, y - r[3]))


def redent(cx, cy, h, c, n=2, hy=None):
    """A square (a rectangle with hy) of half-width h, each corner indented n times by c: the Thai redented plan."""
    hy = h if hy is None else hy
    seq = [(h, hy - n * c)]
    for i in range(1, n + 1):
        seq += [(h - i * c, hy - (n - i + 1) * c), (h - i * c, hy - (n - i) * c)]
    rev = list(reversed(seq))
    return ([(cx + x, cy + y) for x, y in seq] + [(cx - x, cy + y) for x, y in rev] +
            [(cx - x, cy - y) for x, y in seq] + [(cx + x, cy - y) for x, y in rev])


def L(cx, cy, nx, ny, u, d):
    """A point d out from (cx, cy) along the normal (nx, ny) and u along the side (the normal turned a quarter left)."""
    return (cx + nx * d - ny * u, cy + ny * d + nx * u)


def lbox(role, cx, cy, nx, ny, u0, u1, d0, d1, z0, z1):
    K.solid(role, [L(cx, cy, nx, ny, u0, d0), L(cx, cy, nx, ny, u1, d0), L(cx, cy, nx, ny, u1, d1), L(cx, cy, nx, ny, u0, d1)], z0, z1)


def cyl(role, x, y, z0, z1, r0, r1=None, segs=12):
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, cap_tris=False, segments=segs, radius1=r0 * S, radius2=(r0 if r1 is None else r1) * S,
                          depth=(z1 - z0) * S, matrix=Matrix.Translation(PL.p(x, y, (z0 + z1) / 2)))


ROUND = {}


def turn(role, x, y, z0, prof, segs=32, mode='sides'):
    """A solid of revolution from (radius, height) pairs into one mesh per role and shading ('sides': its upright
    faces smooth, its flat ones sharp; 'all': all smooth)."""
    bm = ROUND.setdefault((role, mode), bmesh.new())
    rings = []
    for r, dz in prof:
        if r < 1e-4:
            rings.append([bm.verts.new(PL.p(x, y, z0 + dz))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z0 + dz)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for k in range(segs):
            if len(a) == 1:
                bm.faces.new((a[0], b[(k + 1) % segs], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[(k + 1) % segs], b[0]))
            else:
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])


def coursed(role, outline, z0, z1, pitch=0.5, joint=0.1, out=0.12, core=None):
    """Brickwork in courses: a core in the joints' colour, each course a ring standing proud of it, a recessed
    joint under each, the top capped flush with the last course."""
    K.solid(core or role + 'j', outline, z0, z1 - joint - 0.03)
    n = max(1, round((z1 - z0) / pitch))
    p = (z1 - z0) / n
    for i in range(n):
        K.band(role, outline, z0 + p * i, z0 + p * (i + 1) - joint, out)
    K.solid(role, outline, z1 - joint - 0.08, z1 - joint)


# ------------------------------------------------------------------ materials
def mt(name, c, rough, v, m, bump=0.0, bm=0.1, metallic=0.0):
    return material(name, c, rough, vary=v, vary_scale=1.0 / (m * S), bump=bump, bump_scale=1.0 / (bm * S), metallic=metallic)


def weathered(name, stucco, stucco2, brick, brick2, mortar, patch, show):
    """Brick under a weathered stucco skin: grey stucco, streaked down the faces, fallen away in patches where the
    brick courses show through."""
    mat = ashlar(name, brick, mortar, brick2, 0.8, 0.27, S)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    brick_col = bsdf.inputs['Base Color'].links[0].from_socket
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 0.22)
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    sn = n.new('ShaderNodeTexNoise')
    sn.inputs['Scale'].default_value = 1.0 / (1.6 * S)
    sn.inputs['Detail'].default_value = 5.0
    l.new(mp.outputs['Vector'], sn.inputs['Vector'])
    sr = n.new('ShaderNodeValToRGB')
    sr.color_ramp.elements[0].position = 0.36
    sr.color_ramp.elements[0].color = lin(stucco)
    sr.color_ramp.elements[1].position = 0.7
    sr.color_ramp.elements[1].color = lin(stucco2)
    l.new(sn.outputs['Fac'], sr.inputs['Fac'])
    mn = n.new('ShaderNodeTexNoise')
    mn.inputs['Scale'].default_value = 1.0 / (patch * S)
    mn.inputs['Detail'].default_value = 6.0
    mn.inputs['Roughness'].default_value = 0.62
    l.new(coord.outputs['Object'], mn.inputs['Vector'])
    mr = n.new('ShaderNodeValToRGB')
    mr.color_ramp.elements[0].position = show - 0.04
    mr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    mr.color_ramp.elements[1].position = show + 0.04
    mr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    l.new(mn.outputs['Fac'], mr.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(mr.outputs['Color'], mix.inputs[0])
    l.new(brick_col, mix.inputs[6])
    l.new(sr.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])
    return mat


ROLES = {
    'ch': cavity(weathered('ayChedi', '#a09a90', '#706b64', '#8e5d49', '#7b4f3e', '#6a4c3e', 7.0, 0.37), 0.02, 0.55),
    'chj': material('ayChediJ', '#5e5149', 0.95),
    'brick': cavity(ashlar('ayBrick', '#9b5a3f', '#6a5044', '#894f39', 0.8, 0.27, S), 0.02, 0.6),
    'brickj': material('ayBrickJ', '#614a3e', 0.95),
    'lat': cavity(ashlar('ayLaterite', '#9a6342', '#6a4d3c', '#8a5739', 1.1, 0.45, S), 0.02, 0.6),
    'latj': material('ayLateriteJ', '#5d473a', 0.95),
    'floor': ashlar('ayFloor', '#a87656', '#7a5a46', '#9d6c4d', 1.0, 0.7, S),
    'white': cavity(mt('ayWhite', '#ede7db', 0.72, '#dfd8ca', 2.0, 0.06, 0.2), 0.025, 0.55),
    'trim': cavity(mt('ayTrim', '#d9d1c2', 0.72, '#cdc4b4', 1.2, 0.06, 0.2), 0.02, 0.55),
    'tile': cavity(ashlar('ayTile', '#d0602f', '#7d4a2b', '#c45629', 0.55, 0.36, S), 0.015, 0.6),
    'tileG': cavity(ashlar('ayTileG', '#3f7d56', '#2c4d3a', '#38704c', 0.55, 0.36, S), 0.015, 0.6),
    'ridge': material('ayRidge', '#3a7350', 0.55),
    'gilt': material('ayGilt', '#d3a84a', 0.32, metallic=0.7),
    'gable': mt('ayGable', '#8c3025', 0.6, '#7f2b21', 0.5),
    'lacq': mt('ayLacq', '#6e2a20', 0.45, '#62251c', 0.5),
    'shade': material('ayShade', '#44372e', 0.9),
    'buddha': cavity(mt('ayBuddha', '#b9b1a3', 0.8, '#8a8377', 0.35, 0.12, 0.05), 0.012, 0.5),
    'sash': mt('aySash', '#e2892a', 0.72, '#d27a22', 0.3, 0.1, 0.05),
    'bark': mt('ayBark', '#6a5a4b', 0.9, '#5b4c3f', 0.4, 0.4, 0.08),
    'root': mt('ayRoot', '#5f4f41', 0.9, '#6d5c4c', 0.3, 0.4, 0.06),
}
FOL = {k: mt(f'ayFol{k}', c, 0.85, v, 0.8, 0.35, 0.12) for k, (c, v) in enumerate(
    (('#4d7a35', '#43702e'), ('#5a8a3c', '#4f7d35'), ('#3f6a31', '#36602b'), ('#6b9442', '#5e873a')))}

# ------------------------------------------------------------------ the ground: one piece with the base
land = Land(base=lambda tx, ty: 0.0, grass=('#76a148', '#80ab50'), earth='#a5845f', cut='#86694c')
EARTH = land.mat(mt('ayEarth', '#b7976f', 0.95, '#aa8962', 2.5, 0.25, 0.08))
PAVE = land.mat(ashlar('ayWalk', '#b88159', '#80593f', '#ab744f', 1.1, 0.75, S))
COMPOUND = (-31.0, -12.0, 52.0, 38.0)
WALK = (-34.0, -19.5, 60.0, -13.0)
VIHARN_WALK = (-44.5, -25.0, -38.5, -19.5)
VIHARN_YARD = (-51.0, -19.0, -32.0, 18.5)
RUIN = (-1.0, -49.0, 21.0, -19.0)
GALLERY = (-36.5, -35.0, -10.0, -27.0)
HEAD = (21.0, -43.0, 37.0, -19.5)


class Site:
    """The packed earth of the chedis' court and round the ruins, the laterite walk, a little lawn between."""
    order = 0

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > PLINTH_R - 0.03:
            return None
        xm, ym = x / S, y / S
        if d_rect(xm, ym, WALK) < 0.01 or d_rect(xm, ym, VIHARN_WALK) < 0.01:
            return PAVE
        if d_rect(xm, ym, COMPOUND) < 1.0 + 1.5 * nzv:
            return EARTH
        for zone, m in ((RUIN, 2.5), (GALLERY, 2.5), (HEAD, 3.0), (VIHARN_YARD, 1.5)):
            if d_rect(xm, ym, zone) < m + 2.0 * nzv:
                return EARTH
        return 0

    def clear(self, x, y, r):
        return True

    def dress(self):
        """Nothing to lay: the earth and the walk are their colour."""


land.add(Site())
land.build()


# ------------------------------------------------------------------ the chedis: bell, throne, rings, tip
BELL = [(r, h * 1.1) for r, h in ((5.35, 0.0), (5.6, 0.5), (5.75, 1.4), (5.7, 2.6), (5.45, 3.9), (5.0, 5.2), (4.35, 6.5), (3.55, 7.7), (2.85, 8.7), (2.35, 9.45), (2.2, 9.7))]
BELL_H = BELL[-1][1]


def bell_r(h):
    for (r0, h0), (r1, h1) in zip(BELL, BELL[1:]):
        if h <= h1:
            return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
    return BELL[-1][0]


def bell_prof(sc, course=0.55, groove=0.09):
    """The bell's outline with a groove at every brick course, so it reads as laid brick under its stucco."""
    joints = [course * k for k in range(1, int(BELL_H / course) + 1) if course * k < BELL_H - 0.1]
    pts = [(BELL[0][0], 0.0), (BELL[-1][0], BELL_H)]
    pts += [(r, h) for r, h in BELL[1:-1] if all(abs(h - j) > 0.08 for j in joints)]
    for j in joints:
        for dh, dr in ((-0.06, 0.0), (-0.02, groove), (0.02, groove), (0.06, 0.0)):
            pts.append((bell_r(j + dh) - dr, j + dh))
    pts.sort(key=lambda p: p[1])
    return [(r * sc, h * sc) for r, h in pts]


def harmika(role, cx, cy, z, sc):
    """The square throne over the bell: its base, a body with a blind panel framed on each face, two cornices."""
    h, c = 2.5 * sc, 0.32 * sc
    K.solid(role, redent(cx, cy, h + 0.25 * sc, c, 1), z - 0.05, z + 0.35 * sc)
    K.solid(role, redent(cx, cy, h, c, 1), z + 0.3 * sc, z + 1.9 * sc)
    if sc > 0.5:
        for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            fx, fy = L(cx, cy, nx, ny, 0.0, h)
            K.relief(role, fx, fy, nx, ny, -0.05, 0.16 * sc, [(u, z + 0.55 * sc + v) for u, v in Kit.arch_band(2.6 * sc, 1.15 * sc, 1.9 * sc, 0.8 * sc, 'rect')])
            K.relief(role, fx, fy, nx, ny, -0.05, 0.16 * sc, quad(-1.3 * sc, z + 0.45 * sc, 1.3 * sc, z + 0.6 * sc))
    K.solid(role, redent(cx, cy, h + 0.2 * sc, c, 1), z + 1.85 * sc, z + 2.1 * sc)
    K.solid(role, redent(cx, cy, h + 0.42 * sc, c, 1), z + 2.05 * sc, z + 2.32 * sc)
    return z + 2.32 * sc


def spire(role, cx, cy, z, sc, rings=11):
    """Above the throne: the ring of little columns, the stack of rings, the bulb with its bands, the bud and the needle."""
    if sc > 0.5:
        turn(role, cx, cy, z - 0.03, [(1.4 * sc, 0.0), (1.4 * sc, 1.62 * sc)], 24)
        for k in range(12):
            a = 2 * math.pi * k / 12
            cyl(role, cx + 1.62 * sc * math.cos(a), cy + 1.62 * sc * math.sin(a), z - 0.02, z + 1.6 * sc, 0.17 * sc, segs=8)
    else:
        turn(role, cx, cy, z - 0.03, [(1.55 * sc, 0.0), (1.55 * sc, 0.75 * sc), (1.4 * sc, 0.8 * sc), (1.4 * sc, 1.6 * sc)], 16)
    turn(role, cx, cy, z + 1.55 * sc, [(1.95 * sc, 0.0), (1.95 * sc, 0.3 * sc), (1.7 * sc, 0.42 * sc)], 24)
    z += 1.95 * sc
    for k in range(rings):
        r, hh = (1.7 - 0.1 * k * 11 / rings) * sc, 0.74 * sc
        turn(role, cx, cy, z - 0.02 * sc, [(r * 0.8, 0.0), (r * 0.97, 0.18 * hh), (r, 0.4 * hh), (r * 0.97, 0.62 * hh), (r * 0.8, hh)], 20)
        z += hh - 0.02 * sc
    turn(role, cx, cy, z - 0.02 * sc, [(0.62 * sc, 0.0), (0.7 * sc, 0.4 * sc), (0.66 * sc, 0.9 * sc), (0.5 * sc, 1.6 * sc), (0.42 * sc, 2.0 * sc),
                                      (0.52 * sc, 2.05 * sc), (0.52 * sc, 2.25 * sc), (0.38 * sc, 2.32 * sc), (0.32 * sc, 3.0 * sc), (0.4 * sc, 3.08 * sc),
                                      (0.4 * sc, 3.22 * sc), (0.27 * sc, 3.3 * sc), (0.2 * sc, 3.9 * sc), (0.32 * sc, 4.1 * sc), (0.3 * sc, 4.35 * sc),
                                      (0.12 * sc, 4.6 * sc), (0.06 * sc, 5.4 * sc), (0.0, 5.6 * sc)], 16)
    return z + 5.6 * sc


def chedi_top(role, cx, cy, z, sc, segs=48, rings=11):
    """From the upper terrace: three round ringed mouldings, a lotus ring, the bell in its courses, throne and spire."""
    for r, h in ((6.7, 0.9), (6.2, 0.8), (5.7, 0.7)):
        R, H = r * sc, h * sc
        turn(role, cx, cy, z - 0.03 * sc, [(R * 0.94, 0.0), (R, 0.28 * H), (R, 0.6 * H), (R * 0.95, H)], segs)
        z += H - 0.03 * sc
    if sc > 0.5:
        for k in range(36):
            a = 2 * math.pi * (k + 0.5) / 36
            K.blob(role, cx + 5.42 * sc * math.cos(a), cy + 5.42 * sc * math.sin(a), z + 0.22 * sc, 0.42 * sc, 0.8)
    turn(role, cx, cy, z - 0.02 * sc, bell_prof(sc, groove=0.09 if sc > 0.5 else 0.0), segs, 'all')
    z += BELL_H * sc
    z = harmika(role, cx, cy, z - 0.02 * sc, sc)
    return spire(role, cx, cy, z, sc, rings)


def stair(role, cx, cy, nx, ny, d_top, z_top, width=2.6, rise=0.3, tread=0.32, naga=False):
    """A steep flight from the ground up to z_top at d_top, between sloping cheek walls with their copings and newels."""
    n = max(2, round(z_top / rise))
    d_foot = d_top + tread * n
    for i in range(n):
        lbox(role, cx, cy, nx, ny, -width / 2, width / 2, d_top - 0.3, d_top + tread * (n - i), -0.3, z_top * (i + 1) / n - (0.012 if i == n - 1 else 0.0))
    for s in (-1, 1):
        uc = s * (width / 2 + 0.3)
        px, py = L(cx, cy, nx, ny, uc, 0.0)
        K.side_prism(role, px, py, nx, ny, 0.6, [(d_top - 0.3, -0.3), (d_foot + 0.3, -0.3), (d_foot + 0.3, 0.9), (d_top, z_top + 0.9), (d_top - 0.3, z_top + 0.9)])
        K.side_prism(role, px, py, nx, ny, 0.76, [(d_foot + 0.38, 0.82), (d_top - 0.3, z_top + 0.82), (d_top - 0.3, z_top + 1.04), (d_foot + 0.38, 1.04)])
        lbox(role, cx, cy, nx, ny, uc - 0.42, uc + 0.42, d_foot - 0.2, d_foot + 0.62, -0.3, 1.45)
        lbox(role, cx, cy, nx, ny, uc - 0.52, uc + 0.52, d_foot - 0.3, d_foot + 0.72, 1.4, 1.62)
        if naga:
            K.relief('gilt', *L(cx, cy, nx, ny, uc, d_foot + 0.3), nx, ny, -0.15, 0.15,
                     [(u * 0.85, 1.5 + v) for u, v in ((-0.55, 0.0), (0.55, 0.0), (0.7, 0.5), (0.85, 1.05), (0.55, 1.2), (0.6, 1.55), (0.3, 1.5),
                                                      (0.28, 1.85), (0.0, 2.05), (-0.28, 1.85), (-0.3, 1.5), (-0.6, 1.55), (-0.55, 1.2), (-0.85, 1.05), (-0.7, 0.5))])
    return d_foot


def portico(cx, cy, nx, ny, with_stair):
    """A porch on one side of a chedi: its podium out from the base, the chamber with its pointed doorway cut deep into
    its face in layered frames under a crowned pediment, pilasters, stepped cornices, a little chedi on top; the stair."""
    W, D0, D1, Z0, Z1, t = 2.7, 5.0, 11.0, 5.15, 10.2, 0.75
    po = [L(cx, cy, nx, ny, u, d) for u, d in ((-3.4, 6.0), (3.4, 6.0), (3.4, 11.6), (-3.4, 11.6))]
    coursed('ch', po, -0.3, 4.75)
    K.band('ch', po, 1.2, 1.48, 0.22)
    K.band('ch', po, 2.8, 3.08, 0.22)
    K.solid('ch', offset_outline(po, 0.28), 4.72, Z0)
    lbox('ch', cx, cy, nx, ny, -W, W, D0, D1 - t, Z0 - 0.05, Z1)
    fx, fy = L(cx, cy, nx, ny, 0.0, D1)
    w, h, zb = 1.7, 3.3, Z0 + 0.12
    K.relief('ch', fx, fy, nx, ny, -t, 0.0, quad(-W, Z0 - 0.05, -w / 2, Z1))
    K.relief('ch', fx, fy, nx, ny, -t, 0.0, quad(w / 2, Z0 - 0.05, W, Z1))
    K.relief('ch', fx, fy, nx, ny, -t, 0.0, [(u, zb + v) for u, v in window_outline(w, h, 'pointed')[2:]] + [(-w / 2, Z1), (w / 2, Z1)])
    K.relief('ch', fx, fy, nx, ny, -t, 0.05, quad(-w / 2 - 0.05, Z0 - 0.05, w / 2 + 0.05, zb))
    K.relief('shade', fx, fy, nx, ny, -t - 0.05, -t + 0.07, [(u, zb + v) for u, v in window_outline(w + 0.1, h + 0.05, 'pointed')])
    K.relief('ch', fx, fy, nx, ny, -0.06, 0.2, [(u, zb + v) for u, v in Kit.arch_band(w + 0.5, h + 0.3, w, h, 'pointed')])
    K.relief('ch', fx, fy, nx, ny, -0.06, 0.36, [(u, zb + v) for u, v in Kit.arch_band(w + 1.05, h + 0.62, w + 0.5, h + 0.3, 'pointed')])
    K.relief('ch', fx, fy, nx, ny, -0.06, 0.3, quad(-w / 2 - 0.65, zb - 0.16, w / 2 + 0.65, zb + 0.02))
    top = zb + h + 0.62
    K.relief('ch', fx, fy, nx, ny, -0.06, 0.26, [(-1.0, top - 0.3), (1.0, top - 0.3), (0.55, top + 0.35), (0.62, top + 0.42), (0.0, top + 1.05),
                                                  (-0.62, top + 0.42), (-0.55, top + 0.35)])
    for s in (-1, 1):
        u0, u1 = (-W - 0.12, -W + 0.45) if s < 0 else (W - 0.45, W + 0.12)
        K.relief('ch', fx, fy, nx, ny, -0.06, 0.22, quad(u0, Z0, u1, Z1 - 0.1))
        sx, sy = L(cx, cy, nx, ny, s * W, (D0 + D1) / 2 + 0.7)
        K.relief('ch', sx, sy, -ny * s, nx * s, -0.06, 0.14, [(u, Z0 + 1.0 + v) for u, v in Kit.arch_band(2.4, 2.9, 1.5, 2.45, 'pointed')])
    z = Z1 - 0.05
    for du, d0, d1, dz in ((0.28, D0 - 0.2, D1 + 0.3, 0.38), (-0.1, D0, D1 - 0.1, 0.4), (-0.55, D0 + 0.4, D1 - 0.55, 0.38), (-1.0, D0 + 0.85, D1 - 1.0, 0.38)):
        lbox('ch', cx, cy, nx, ny, -W - du, W + du, d0, d1, z, z + dz)
        z += dz - 0.03
    mx, my = L(cx, cy, nx, ny, 0.0, (D0 + 0.85 + D1 - 1.0) / 2)
    chedi_top('ch', mx, my, z, 0.24, segs=24, rings=7)
    if with_stair:
        stair('ch', cx, cy, nx, ny, 11.6, Z0, tread=0.26)


def chedi(cx, cy, stairs):
    for z0, z1, h, c in ((-0.3, 1.5, 9.3, 1.2), (1.45, 3.1, 8.4, 1.1), (3.05, 5.0, 7.5, 1.0)):
        o = redent(cx, cy, h, c, 2)
        coursed('ch', o, z0, z1 - 0.3)
        K.band('ch', o, z1 - 0.32, z1 - 0.12, 0.2)
        K.solid('ch', offset_outline(o, 0.32), z1 - 0.13, z1)
    o = redent(cx, cy, 6.9, 0.8, 2)
    K.solid('ch', o, 4.95, 5.6)
    K.band('ch', o, 5.35, 5.6, 0.15)
    for n in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        portico(cx, cy, n[0], n[1], n in stairs)
    chedi_top('ch', cx, cy, 5.6, 1.0, rings=12)


CH = [(-14.0, 8.0), (10.0, 8.0), (34.0, 8.0)]
for k, (cx, cy) in enumerate(CH):
    st = [(0, -1), (0, 1)] + ([(-1, 0)] if k == 0 else []) + ([(1, 0)] if k == 2 else [])
    chedi(cx, cy, st)
# the brick blocks linking the porticoes between the chedis, their tops broken
for (ax, ay), (bx, by) in zip(CH, CH[1:]):
    xa, xb = ax + 11.3, bx - 11.3
    coursed('brick', rect(xa, ay - 2.5, xb, ay + 2.5), -0.3, 3.2)
    coursed('brick', rect(xa + 0.2, ay - 2.5, xb - 0.2, ay - 0.4), 3.1, 4.1)
    coursed('ch', rect(ax + 10.6, ay - 2.0, bx - 10.6, ay + 2.0), 3.0, 9.3)        # a stucco wall set back between the porticoes
    K.solid('ch', rect(ax + 10.6, ay - 2.25, bx - 10.6, ay + 2.25), 9.25, 9.6)


# ------------------------------------------------------------------ smaller chedis and ruined ones
def small_chedi(cx, cy, sc, role='ch'):
    for z0, z1, h, c in ((-0.3, 1.5, 9.3, 1.2), (1.45, 3.1, 8.4, 1.1), (3.05, 5.0, 7.5, 1.0)):
        o = redent(cx, cy, h * sc, c * sc, 2)
        K.solid(role, o, z0 if z0 < 0 else z0 * sc, z1 * sc - 0.12)
        K.solid(role, offset_outline(o, 0.18), z1 * sc - 0.14, z1 * sc)
    chedi_top(role, cx, cy, 5.0 * sc, sc, segs=32, rings=9)


def ruined_chedi(cx, cy, sc, keep, seed):
    """A ruined chedi: its brick base tiers in courses, the stump of its bell broken off, the core showing, fallen bricks."""
    rr = random.Random(seed)
    z = 0.0
    for z0, z1, h, c in ((-0.3, 1.5, 9.3, 1.2), (1.45, 3.1, 8.4, 1.1), (3.05, 5.0, 7.5, 1.0)):
        o = redent(cx, cy, h * sc, c * sc, 2)
        coursed('brick', o, z0 if z0 < 0 else z0 * sc, z1 * sc, pitch=0.45)
        z = z1 * sc
    for r, hh in ((6.7, 0.9), (6.2, 0.8)):
        turn('brick', cx, cy, z - 0.03, [(r * sc * 0.94, 0.0), (r * sc, 0.3 * hh * sc), (r * sc, 0.62 * hh * sc), (r * sc * 0.95, hh * sc)], 28)
        z += hh * sc - 0.03
    top = keep * BELL_H
    prof = [(r, h) for r, h in bell_prof(sc, groove=0.07 / max(sc, 0.3)) if h < top * sc]
    rt = bell_r(top) * sc
    prof += [(rt, top * sc), (rt * 0.78, top * sc + 0.12), (rt * 0.55, top * sc + 0.45), (0.0, top * sc + 0.55)]
    turn('brick', cx, cy, z - 0.02, prof, 28, 'all')
    for k in range(5):
        a = rr.uniform(0, 2 * math.pi)
        rad = rr.uniform(0.3, 0.85) * rt
        K.turned_box('brick', cx + rad * math.cos(a), cy + rad * math.sin(a), rr.uniform(0.5, 0.9), rr.uniform(0.35, 0.6), z + top * sc - 0.2, z + top * sc + rr.uniform(0.35, 0.8), rr.uniform(0, 3))
    for k in range(6):
        a = rr.uniform(0, 2 * math.pi)
        rad = 9.8 * sc + rr.uniform(0.3, 1.6)
        K.turned_box('brick', cx + rad * math.cos(a), cy + rad * math.sin(a), rr.uniform(0.4, 0.8), rr.uniform(0.25, 0.45), -0.1, rr.uniform(0.12, 0.3), rr.uniform(0, 3))


for x, y in ((5.2, 30.5), (29.2, 30.5), (-21.0, 30.5)):
    small_chedi(x, y, 0.3)
ruined_chedi(42.0, -21.0, 0.34, 0.45, 11)
ruined_chedi(-24.5, -7.5, 0.26, 0.55, 12)


# ------------------------------------------------------------------ broken brick walls
def ruin_wall(ax, ay, bx, by, th, hmin, hmax, seed, gaps=(), z0=0.0, role='brick', seg=0.9, pitch=0.45, joint=0.08):
    """A broken brick wall along a->b standing on z0: courses of brick over a core in the joints' colour, its top
    (hmin to hmax above its foot) stepping up and down where it has fallen; gaps (u0, u1) for doorways, (u0, u1, sill)
    for slit windows."""
    rr = random.Random(seed)
    Lw = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / Lw, (by - ay) / Lw
    nx, ny = ty, -tx
    n = max(1, round(Lw / seg))
    h = rr.uniform(hmin, hmax)

    def piece(u0, u1, half, za, zb, r=role):
        K.solid(r, [(ax + tx * u0 + nx * half, ay + ty * u0 + ny * half), (ax + tx * u1 + nx * half, ay + ty * u1 + ny * half),
                    (ax + tx * u1 - nx * half, ay + ty * u1 - ny * half), (ax + tx * u0 - nx * half, ay + ty * u0 - ny * half)], za, zb)
    for k in range(n):
        u0, u1 = Lw * k / n, Lw * (k + 1) / n
        gap = [g for g in gaps if g[0] < (u0 + u1) / 2 < g[1]]
        h = min(hmax, max(hmin, h + rr.uniform(-0.7, 0.7)))
        top = h if not gap else (gap[0][2] if len(gap[0]) > 2 else 0.0)
        nc = round(top / pitch)
        if nc < 1:
            continue
        piece(u0, u1, th / 2 - 0.06, z0 - 0.3, z0 + (nc - 1) * pitch + 0.05, role + 'j')
        for c in range(nc):
            za = z0 + c * pitch
            j = rr.uniform(-0.03, 0.03)
            if c == nc - 1 and rr.random() < 0.6:
                cut = rr.uniform(0.3, 0.7)
                a, b = (u0, u0 + (u1 - u0) * cut) if rr.random() < 0.5 else (u0 + (u1 - u0) * cut, u1)
                piece(a, b, th / 2 + j, za, za + pitch - joint)
            else:
                piece(u0, u1, th / 2 + j, za - (0.3 if c == 0 else 0.0), za + pitch - joint)


# the great viharn's ruins in front of the chedis: platform, columns, walls, its seated Buddha
RX0, RY0, RX1, RY1 = 0.0, -46.0, 19.0, -21.0
coursed('lat', rect(RX0, RY0, RX1, RY1), -0.3, 0.6, pitch=0.45)
coursed('brick', rect(RX0 + 0.7, RY0 + 0.7, RX1 - 0.7, RY1 - 0.7), 0.55, 1.1, pitch=0.45)
K.solid('floor', rect(RX0 + 0.85, RY0 + 0.85, RX1 - 0.85, RY1 - 0.85), 1.0, 1.2)
stair('lat', (RX0 + RX1) / 2, RY0, 0, -1, 0.0, 1.2, width=3.4, rise=0.3, tread=0.42)
SLITS = [(u, u + 1.0, 1.0) for u in (2.2, 6.2, 10.2, 14.2, 18.2)]
for k, (xa, ya, xb, yb, th, h0, h1, gaps) in enumerate((
        (RX0 + 1.2, RY1 - 0.8, RX0 + 1.2, RY0 + 0.8, 0.9, 0.6, 3.0, SLITS),
        (RX1 - 1.2, RY0 + 0.8, RX1 - 1.2, RY1 - 0.8, 0.9, 0.8, 3.4, SLITS),
        (RX1 - 1.2, RY1 - 1.2, RX0 + 1.2, RY1 - 1.2, 1.0, 2.6, 5.2, []),
        (RX0 + 1.2, RY0 + 1.2, RX1 - 1.2, RY0 + 1.2, 0.9, 0.3, 1.5, [(7.0, 9.6)]))):
    ruin_wall(xa, ya, xb, yb, th, h0, h1, 40 + k, gaps=gaps, z0=1.1)
ruin_wall(-27.0, 36.0, 33.0, 36.0, 0.9, 1.2, 3.2, 61)                 # the gallery's broken wall behind the chedis


def brick_column(x, y, z0, h, r, rr):
    """A round brick column broken off: its square foot, drums of brick over a core in the joints' colour, a broken top."""
    K.box('lat', x - r * 1.3, y - r * 1.3, x + r * 1.3, y + r * 1.3, z0 - 0.15, z0 + 0.32)
    z = z0 + 0.3
    while z + 0.42 < z0 + h:
        cyl('brick', x, y, z, z + 0.34, r * rr.uniform(0.98, 1.03), segs=14)
        z += 0.42
    cyl('brickj', x, y, z0 + 0.25, z - 0.12, r - 0.09, segs=14)
    a = rr.uniform(0, 2 * math.pi)
    cyl('brick', x + 0.2 * r * math.cos(a), y + 0.2 * r * math.sin(a), z - 0.1, z + 0.28, r * 0.72, segs=10)
    if rr.random() < 0.5:
        cyl('brick', x - 0.3 * r * math.cos(a), y - 0.3 * r * math.sin(a), z + 0.2, z + 0.48, r * 0.4, segs=8)


for x in (2.8, 6.0, 13.0, 16.2):
    for j in range(7):
        y = -42.5 + j * 3.0
        inner = x in (6.0, 13.0)
        if inner and y > -29.0:
            continue
        brick_column(x, y, 1.15, rng.uniform(3.0, 6.8) if inner else rng.uniform(1.4, 3.8), 0.72 if inner else 0.55, rng)
# the great seated Buddha on its lotus pedestal at the head of the hall
BX, BY = (RX0 + RX1) / 2, -24.8
coursed('brick', rect(BX - 3.4, BY - 2.2, BX + 3.4, BY + 1.8), 1.1, 2.3, pitch=0.4)
K.solid('buddha', rect(BX - 3.7, BY - 2.5, BX + 3.7, BY + 2.1), 2.25, 2.5)
K.solid('buddha', rect(BX - 3.1, BY - 1.9, BX + 3.1, BY + 1.5), 2.45, 3.0)
for k in range(15):
    u = -2.8 + 5.6 * k / 14
    K.blob('buddha', BX + u, BY - 1.95, 3.05, 0.34, 1.25)
K.solid('buddha', rect(BX - 3.4, BY - 2.2, BX + 3.4, BY + 1.8), 3.05, 3.3)

# the gallery of seated Buddhas before a broken wall, front left
GX0, GX1, GY = -34.5, -12.0, -31.5
coursed('lat', rect(GX0, GY - 1.9, GX1, GY + 2.0), -0.3, 0.9, pitch=0.45)
K.solid('lat', rect(GX0 - 0.15, GY - 2.05, GX1 + 0.15, GY + 2.15), 0.85, 1.05)
ruin_wall(GX0 - 0.5, GY + 2.9, GX1 + 0.5, GY + 2.9, 0.85, 1.6, 3.8, 51)
ruin_wall(GX0 - 0.5, GY - 1.4, GX0 - 0.5, GY + 2.9, 0.85, 0.8, 2.6, 52)
GB = [(GX0 + 2.0 + 3.1 * k, GY) for k in range(7)]
for x, y in GB:
    turn('buddha', x, y, 1.0, [(1.25, 0.0), (1.32, 0.2), (1.12, 0.36), (1.18, 0.56), (1.28, 0.7)], 20)
    for j in range(12):
        a = 2 * math.pi * (j + 0.5) / 12
        K.blob('buddha', x + 1.13 * math.cos(a), y + 1.13 * math.sin(a), 1.6, 0.28, 0.9)


# ------------------------------------------------------------------ the Viharn Phra Mongkhon Bophit
VX = -41.5
XW0, XW1, YF, YB = -47.75, -35.25, -12.0, 14.0
TH, FL = 0.9, 1.5
P1 = rect(-50.0, -18.0, -33.0, 17.4)
P2 = rect(-49.0, -17.2, -34.0, 16.6)
K.solid('white', P1, -0.3, 0.78)
K.band('trim', P1, -0.3, 0.28, 0.22)
K.band('trim', P1, 0.55, 0.8, 0.16)
K.solid('white', P2, 0.75, FL - 0.18)
K.band('trim', P2, 0.75, 0.95, 0.14)
K.band('gilt', P2, 1.12, 1.2, 0.05)
K.solid('trim', offset_outline(P2, 0.2), FL - 0.2, FL)


def wall(ax, ay, bx, by, th, z0, z1, holes, role='white'):
    """A wall along a->b (its middle line), th thick, its outer face to the right of a->b, cut right through by
    openings (u along it from a, width, foot, head): the pieces round each one, so its reveals show their depth."""
    Lw = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / Lw, (by - ay) / Lw
    nx, ny = ty, -tx

    def piece(u0, u1, za, zb):
        K.solid(role, [(ax + tx * u0 + nx * th / 2, ay + ty * u0 + ny * th / 2), (ax + tx * u1 + nx * th / 2, ay + ty * u1 + ny * th / 2),
                       (ax + tx * u1 - nx * th / 2, ay + ty * u1 - ny * th / 2), (ax + tx * u0 - nx * th / 2, ay + ty * u0 - ny * th / 2)], za, zb)
    u = 0.0
    for uc, w, zb, zt in sorted(holes):
        piece(u, uc - w / 2, z0, z1)
        if zb > z0 + 0.01:
            piece(uc - w / 2, uc + w / 2, z0, zb)
        piece(uc - w / 2, uc + w / 2, zt, z1)
        u = uc + w / 2
    piece(u, Lw, z0, z1)
    return (tx, ty, nx, ny)


def crown(fx, fy, nx, ny, w, zt, big=1.0):
    """The crowned pediment (sum) over a window or door: its lintel, a pointed crown in white edged with a gilt one inside."""
    hw = w / 2 + 0.55 * big
    K.relief('trim', fx, fy, nx, ny, -0.05, 0.34, quad(-hw - 0.15, zt + 0.2, hw + 0.15, zt + 0.52))
    K.relief('gilt', fx, fy, nx, ny, -0.05, 0.38, quad(-hw - 0.05, zt + 0.3, hw + 0.05, zt + 0.42))
    outline = lambda s, lift: [(-hw * s, zt + 0.5), (hw * s, zt + 0.5), (hw * s * 0.62, zt + 0.5 + 0.55 * big * s), (hw * s * 0.72, zt + 0.5 + 0.62 * big * s),
                               (hw * s * 0.24, zt + 0.5 + 1.45 * big * s + lift), (0.0, zt + 0.5 + 1.95 * big * s + lift),
                               (-hw * s * 0.24, zt + 0.5 + 1.45 * big * s + lift), (-hw * s * 0.72, zt + 0.5 + 0.62 * big * s), (-hw * s * 0.62, zt + 0.5 + 0.55 * big * s)]
    K.relief('trim', fx, fy, nx, ny, -0.05, 0.24, outline(1.0, 0.0))
    K.relief('gilt', fx, fy, nx, ny, -0.05, 0.3, outline(0.72, -0.1))
    K.relief('gilt', fx, fy, nx, ny, -0.05, 0.2, quad(-0.06, zt + 0.5 + 1.9 * big, 0.06, zt + 0.5 + 2.45 * big))


def opening(fx, fy, nx, ny, w, zb, zt, door=False):
    """What fills a hole cut through the wall: shutters or door leaves set back near its inner face, a gilt bead where
    they meet and gilt panels on them; round it a white frame with a gilt fillet, a sill, the crowned pediment."""
    back = -TH + 0.22
    K.relief('shade', fx, fy, nx, ny, -TH - 0.05, back - 0.1, quad(-w / 2 - 0.05, zb, w / 2 + 0.05, zt + 0.05))
    K.relief('lacq', fx, fy, nx, ny, back - 0.12, back, quad(-w / 2, zb, w / 2, zt))
    K.relief('gilt', fx, fy, nx, ny, back - 0.1, back + 0.06, quad(-0.05, zb, 0.05, zt))
    for s in (-1, 1):
        u0, u1 = sorted((s * 0.14, s * (w / 2 - 0.14)))
        if door:
            K.relief('gilt', fx, fy, nx, ny, back - 0.1, back + 0.05, quad(u0, zb + 0.35, u1, zb + (zt - zb) * 0.42))
            K.relief('gilt', fx, fy, nx, ny, back - 0.1, back + 0.05, quad(u0, zb + (zt - zb) * 0.5, u1, zt - 0.35))
            K.relief('lacq', fx, fy, nx, ny, back - 0.1, back + 0.08, quad(u0 + 0.12, zb + 0.5, u1 - 0.12, zb + (zt - zb) * 0.42 - 0.15))
            K.relief('lacq', fx, fy, nx, ny, back - 0.1, back + 0.08, quad(u0 + 0.12, zb + (zt - zb) * 0.5 + 0.15, u1 - 0.12, zt - 0.5))
        else:
            um, zm = (u0 + u1) / 2, (zb + zt) / 2
            hw = (u1 - u0) / 2
            K.relief('gilt', fx, fy, nx, ny, back - 0.1, back + 0.05, [(um, zm - hw * 1.6), (um + hw * 0.8, zm), (um, zm + hw * 1.6), (um - hw * 0.8, zm)])
    K.relief('trim', fx, fy, nx, ny, -0.05, 0.2, [(u, zb + v) for u, v in Kit.arch_band(w + 0.85, zt - zb + 0.45, w, zt - zb, 'rect')])
    K.relief('gilt', fx, fy, nx, ny, -0.05, 0.27, [(u, zb + v) for u, v in Kit.arch_band(w + 0.3, zt - zb + 0.15, w, zt - zb, 'rect')])
    if door:
        K.relief('trim', fx, fy, nx, ny, -0.05, 0.12, quad(-w / 2 - 0.3, zb - 0.02, w / 2 + 0.3, zb + 0.12))
    else:
        K.relief('trim', fx, fy, nx, ny, -0.05, 0.38, quad(-w / 2 - 0.6, zb - 0.32, w / 2 + 0.6, zb + 0.02))
        K.relief('gilt', fx, fy, nx, ny, -0.05, 0.3, quad(-w / 2 - 0.45, zb - 0.45, w / 2 + 0.45, zb - 0.32))
    crown(fx, fy, nx, ny, w, zt, 1.0 if door else 0.85)


WIN_Y = [YB - 3.0 - 4.2 * k for k in range(5)]
WW, WZ0, WZ1 = 1.2, FL + 1.2, FL + 4.1
FRONT_SEG = YF + 3.8                          # the side walls are lower under the front tier
for side in (-1, 1):
    xm = (XW0 + TH / 2) if side < 0 else (XW1 - TH / 2)
    fx = xm + side * TH / 2
    if side < 0:                              # runs from the back to the front, its outer face to -x
        wall(xm, YB, xm, FRONT_SEG, TH, FL - 0.1, 12.0, [(YB - y, WW, WZ0, WZ1) for y in WIN_Y])
        wall(xm, FRONT_SEG, xm, YF, TH, FL - 0.1, 10.4, [])
    else:
        wall(xm, YF, xm, FRONT_SEG, TH, FL - 0.1, 10.4, [])
        wall(xm, FRONT_SEG, xm, YB, TH, FL - 0.1, 12.0, [(y - FRONT_SEG, WW, WZ0, WZ1) for y in WIN_Y])
    for y in WIN_Y:
        opening(fx, y, side, 0.0, WW, WZ0, WZ1)
    # pilasters between the windows and at the corners, the gilt brackets under the skirt, the wall's foot moulding
    for y in [YB - 0.4] + [w_ - 2.1 for w_ in WIN_Y] + [YF + 0.4]:
        K.relief('trim', fx, y, side, 0.0, -0.05, 0.24, quad(-0.4, FL, 0.4, 9.2))
        K.relief('gilt', fx, y, side, 0.0, -0.05, 0.3, quad(-0.48, 8.9, 0.48, 9.15))
        K.relief('gilt', fx, y, side, 0.0, -0.05, 0.3, quad(-0.48, FL + 0.55, 0.48, FL + 0.7))
        K.side_prism('gilt', fx, y, side, 0.0, 0.22, [(0.0, 6.4), (0.28, 6.4), (1.6, 7.85), (1.6, 8.05), (1.32, 8.05), (0.0, 7.05)])
    K.relief('trim', fx, (YF + YB) / 2, side, 0.0, -0.05, 0.16, quad(-(YB - YF) / 2, FL - 0.1, (YB - YF) / 2, FL + 0.45))
# the front wall: three doorways deep in it; the back wall plain
DOORS = [(2.1, 1.4, FL, FL + 3.5), (5.35, 2.0, FL, FL + 4.0), (8.6, 1.4, FL, FL + 3.5)]
wall(XW0 + TH, YF + TH / 2, XW1 - TH, YF + TH / 2, TH, FL - 0.1, 9.0, DOORS)
for uc, w, zb, zt in DOORS:
    opening(XW0 + TH + uc, YF, 0.0, -1.0, w, zb, zt, door=True)
wall(XW1 - TH, YB - TH / 2, XW0 + TH, YB - TH / 2, TH, FL - 0.1, 9.0, [])
K.relief('trim', VX, YF, 0.0, -1.0, -0.05, 0.16, quad(-6.25, FL - 0.1, -5.35, FL + 0.45))
K.relief('trim', VX, YF, 0.0, -1.0, -0.05, 0.16, quad(5.35, FL - 0.1, 6.25, FL + 0.45))
# the porch: square columns with lotus capitals, its beams
PY = -16.0
for x in (VX - 4.7, VX - 1.75, VX + 1.75, VX + 4.7):
    K.box('trim', x - 0.6, PY - 0.6, x + 0.6, PY + 0.6, FL - 0.05, FL + 0.5)
    K.box('white', x - 0.42, PY - 0.42, x + 0.42, PY + 0.42, FL + 0.45, 7.0)
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8
        K.blob('gilt', x + 0.5 * math.cos(a), PY + 0.5 * math.sin(a), 7.0, 0.28, 1.5)
    K.box('gilt', x - 0.6, PY - 0.6, x + 0.6, PY + 0.6, 6.95, 7.2)
    K.box('trim', x - 0.68, PY - 0.68, x + 0.68, PY + 0.68, 7.18, 7.42)
K.box('white', VX - 5.25, PY - 0.5, VX + 5.25, PY + 0.5, 7.4, 8.0)
for s in (-1, 1):
    K.box('white', VX + s * 4.7 - 0.42, PY, VX + s * 4.7 + 0.42, YF + 0.2, 7.4, 8.9)
d_foot = stair('white', VX, -18.0, 0, -1, 0.0, FL, width=3.8, rise=0.3, tread=0.4, naga=True)


# ------------------------------------------------------------------ its tiered roofs
def slope_courses(s, y0, y1, E, e, r, th=0.42, course=0.8, border=2, edge=1.1, lip=0.13):
    """One slope of a tier, eave (VX+s*E, e) to ridge (VX, r), in courses of tiles each standing proud of the next up;
    its border (the eave courses and the strips along the gables) in green tiles, its field orange."""
    Ls = math.hypot(E, r - e)
    n = max(3, round(Ls / course))
    for i in range(n):
        t0, t1 = i / n, min(1.0, (i + 1) / n + 0.02 / Ls)
        x0, z0 = VX + s * E * (1 - t0), e + (r - e) * t0
        x1, z1 = VX + s * E * (1 - t1), e + (r - e) * t1
        prof = [(x0, z0 - th), (x0, z0 + lip), (x1, z1), (x1, z1 - th)]
        if i < border:
            K.prism_y('tileG', y0, y1, prof)
        else:
            K.prism_y('tileG', y0, y0 + edge, prof)
            K.prism_y('tile', y0 + edge, y1 - edge, prof)
            K.prism_y('tileG', y1 - edge, y1, prof)


def chofa(x, y, r, face):
    """The chofa on a ridge's end: a slender gilt horn rising and curling out like a bird's head."""
    K.relief('gilt', x, y, -1.0, 0.0, -0.15, 0.15, [(u * face, r + v) for u, v in ((-0.45, -0.1), (0.35, -0.1), (0.5, 0.7), (0.8, 1.45), (1.25, 2.05),
                                                                                   (1.45, 2.5), (1.2, 2.62), (0.95, 2.2), (0.6, 1.75), (0.2, 1.1), (-0.15, 0.6))])


def gable_end(y0, E, e, r, th, face=-1.0, board=True):
    """A tier's end: the carved gable board set back under the slopes (its red ground, gilt frame, the central figure
    and rows of flame scrolls), the gilt bargeboards with their fins, the hang hong curls at their feet, the chofa."""
    ny = face
    yb = y0 - ny * 0.8                                                   # the board's face, set back into the roof
    top = r - th - 0.1
    base = e - th - 0.05
    k = (top - base) / E
    if board:
        tri = [(-E + 0.15, base), (E - 0.15, base), (0.0, top)]
        K.relief('gable', VX, yb, 0.0, ny, -0.3, 0.0, tri)
        for s in (-1, 1):
            K.relief('gilt', VX, yb, 0.0, ny, -0.05, 0.12, [(s * (E - 0.2), base), (s * (E - 0.85), base), (0.0, top - 0.65), (0.0, top)])
        K.relief('gilt', VX, yb, 0.0, ny, -0.05, 0.14, quad(-E + 0.2, base - 0.05, E - 0.2, base + 0.45))
        K.relief('gilt', VX, yb, 0.0, ny, -0.32, 0.18, quad(-E - 0.1, base - 0.4, E + 0.1, base - 0.05))
        hgt = top - base
        fz = base + 0.55
        K.relief('gilt', VX, yb, 0.0, ny, -0.05, 0.2, [(0.0, fz), (0.55, fz + 0.3), (0.7, fz + hgt * 0.32), (0.45, fz + hgt * 0.45), (0.25, fz + hgt * 0.5),
                                                        (0.0, fz + hgt * 0.62), (-0.25, fz + hgt * 0.5), (-0.45, fz + hgt * 0.45), (-0.7, fz + hgt * 0.32), (-0.55, fz + 0.3)])
        for s in (-1, 1):                                                # the figure's spread wings
            K.relief('gilt', VX, yb, 0.0, ny, -0.05, 0.16, [(s * u, fz + v) for u, v in ((0.55, hgt * 0.2), (1.9, hgt * 0.24), (2.6, hgt * 0.3), (1.6, hgt * 0.33),
                                                                                         (2.2, hgt * 0.4), (0.7, hgt * 0.36))])

        def in_figure(u, z):
            return (abs(u) < 1.0 and z < fz + hgt * 0.66) or (abs(u) < 2.9 and fz + hgt * 0.14 < z < fz + hgt * 0.46)
        rows = int((hgt - 0.6) / 0.95)
        for i in range(rows):                                            # rows of flame scrolls (kanok) round it
            zz = base + 0.65 + i * 0.95
            half = (top - zz - 0.55) / k - 0.35
            m = int(half / 0.85)
            for j in range(-m, m + 1):
                u = j * 0.85 + (0.42 if i % 2 else 0.0)
                if abs(u) > half or in_figure(u, zz) or in_figure(u, zz + 0.7):
                    continue
                lean = 0.12 if u >= 0 else -0.12
                K.relief('gilt', VX + u, yb, 0.0, ny, -0.05, 0.11, [(-0.28, zz), (0.28, zz), (0.3 + lean, zz + 0.25), (0.1 + lean * 2, zz + 0.55),
                                                                     (lean * 3, zz + 0.72), (-0.12 + lean, zz + 0.45)])
    for s in (-1, 1):                                                    # the bargeboards with their fins (bai raka)
        Ls = math.hypot(E, r - e)
        n = int(Ls / 0.62)
        pts = [(s * (E + 0.12), e - th - 0.12), (0.0, r - th - 0.12 + 0.05)]
        fins = []
        for i in range(n, -1, -1):
            t = i / n
            ux, uz = s * (E + 0.12) * (1 - t), e + (r - e) * t + 0.22
            fins.append((ux, uz))
            if 0 < i < n:
                fins.append((ux + s * 0.12 * E / Ls, uz + 0.42))
        K.relief('gilt', VX, y0, 0.0, ny, -0.3, 0.12, pts + fins)
        hx = s * (E + 0.12)                                              # the hang hong at its foot
        K.relief('gilt', VX + hx, y0, 0.0, ny, -0.3, 0.14, [(s * u, e - th - 0.12 + v) for u, v in ((-0.2, 0.0), (0.35, 0.0), (0.75, 0.35), (0.85, 0.9),
                                                                                                    (0.6, 1.3), (0.35, 1.15), (0.55, 0.85), (0.4, 0.45),
                                                                                                    (-0.2, 0.42))])
    chofa(VX, y0 - ny * 0.2, r + 0.45, -face)


def tier(y0, y1, E, e, r, front=True, back=True, th=0.42):
    for s in (-1, 1):
        slope_courses(s, y0, y1, E, e, r, th)
    K.box('ridge', VX - 0.38, y0 + 0.15, VX + 0.38, y1 - 0.15, r - 0.3, r + 0.5)
    K.box('gilt', VX - 0.42, y0 + 0.15, VX + 0.42, y1 - 0.15, r + 0.12, r + 0.22)
    if front:
        gable_end(y0, E, e, r, th, -1.0)
    if back:
        gable_end(y1, E, e, r, th, 1.0, board=False)
        K.relief('gable', VX, y1 - 0.8, 0.0, 1.0, -0.3, 0.0, [(-E + 0.15, e - th - 0.05), (E - 0.15, e - th - 0.05), (0.0, r - th - 0.1)])


tier(-8.4, 14.9, 7.6, 11.2, 19.6, front=True, back=False)           # the main tier
tier(-13.0, -7.8, 7.6, 9.4, 17.8, back=False)                        # the front tier, stepping down
tier(-17.2, -12.4, 5.6, 8.4, 14.4, back=False)                       # the porch's
tier(14.3, 16.9, 7.6, 9.4, 17.8, front=False, back=True)             # the back tier
for s in (-1, 1):                                                    # the skirts along the sides, on their brackets
    for i, (a0, z0, a1, z1) in enumerate(((6.0, 9.6, 6.7, 9.17), (6.7, 9.17, 7.4, 8.73), (7.4, 8.73, 8.1, 8.3))):
        prof = [(VX + s * a0, z0 - 0.35), (VX + s * a0, z0 + 0.12), (VX + s * (a1 + 0.02), z1), (VX + s * (a1 + 0.02), z1 - 0.35)]
        K.prism_y('tileG' if i == 2 else 'tile', -12.8, 14.9, prof)


# ------------------------------------------------------------------ the Buddhas (a CC0 scan, cut and stood)
src = import_model('artsmia-buddha', 'ayBuddhaSource')
stand_sourced(src, cut=0.06, turn=0.0, height=1.0, z=0.0, mat=ROLES['buddha'], report=False)


def cut_copy(name, planes, fill=True, mat=None):
    me = src.data.copy()
    me.name = name
    bm = bmesh.new()
    bm.from_mesh(me)
    for co, no in planes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    if fill:
        bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    bm.to_mesh(me)
    bm.free()
    if mat is not None:
        me.materials.clear()
        me.materials.append(mat)
    return me


NECK = 0.672
HEADLESS = cut_copy('ayHeadless', [((0, 0, NECK), (0, 0, 1))])
HEADONLY = cut_copy('ayHeadOnly', [((0, 0, NECK), (0, 0, -1))])
nv = Vector((0.647, 0.0, -0.762))
SASH = cut_copy('aySash', [(Vector((0.0, 0.0, 0.5)) + nv * 0.075, nv), (Vector((0.0, 0.0, 0.5)) - nv * 0.075, -nv)], fill=False, mat=ROLES['sash'])
SASH.transform(Matrix.Translation((0.0, 0.09, 0.5)) @ Matrix.Scale(1.03, 4) @ Matrix.Translation((0.0, -0.09, -0.5)))


def place(name, me, x, y, z, h, rot=0.0, tilt=0.0):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Scale(h * S, 4)
    return ob


src.matrix_world = Matrix.Translation(PL.p(BX, BY - 0.2, 3.3)) @ Matrix.Scale(6.4 * S, 4)
for k, (x, y) in enumerate(GB):
    z = 1.0 + 0.7
    if k in (1, 4):
        place(f'ayGalleryBuddha{k}', HEADLESS, x, y, z, 3.0, rot=rng.uniform(-4, 4))
    else:
        rot = rng.uniform(-4, 4)
        place(f'ayGalleryBuddha{k}', src.data, x, y, z, 3.0, rot=rot)
        if k in (0, 3, 6):
            place(f'ayGallerySash{k}', SASH, x, y, z, 3.0, rot=rot)

# the Buddha head held in the roots of a bodhi tree
hb = [v.co for v in HEADONLY.vertices]
hcx = (min(c.x for c in hb) + max(c.x for c in hb)) / 2
hcy = (min(c.y for c in hb) + max(c.y for c in hb)) / 2
HEADONLY.transform(Matrix.Translation((-hcx, -hcy, -NECK)))
HX, HY = 26.0, -38.6
HH, HW = 3.3, 1.2                                                     # the head's height and half width, metres
place('ayRootHead', HEADONLY, HX, HY, -0.12, HH / (1.0 - NECK), rot=-18.0, tilt=-5.0)
TX, TY = 28.0, -34.0                                                  # the bodhi tree's trunks behind it
ROOTS = []
rr = random.Random(77)
for k in range(18):                                                   # roots from the trunk over the crown and down either side
    sgn = -1.0 if k % 2 else 1.0
    s_ = sgn * (0.15 + 0.85 * (k // 2) / 8)
    wide = HW + 0.25 + 0.12 * (k // 2) + rr.uniform(0.0, 0.15)
    pts = [(TX + s_ * 1.0, TY - 0.4, 3.4 + rr.uniform(-0.3, 0.3)),
           (HX + s_ * 0.55 * HW, HY + 0.75, HH + 0.32 + rr.uniform(-0.05, 0.12)),
           (HX + sgn * (HW * 0.75 + 0.15 * abs(s_)), HY + 0.25, HH * 0.86),
           (HX + sgn * wide, HY - 0.2, HH * 0.45),
           (HX + sgn * (wide + 0.2), HY - 0.75 + rr.uniform(-0.2, 0.2), 0.4),
           (HX + sgn * (wide + 0.7 + rr.uniform(0.0, 1.0)), HY - 1.4 + rr.uniform(-0.6, 0.6), -0.1)]
    ROOTS.append((pts, rr.uniform(0.17, 0.27)))
for k in range(5):                                                    # a few low under the chin
    u = -1.6 + 0.8 * k
    ROOTS.append(([(HX + u - 0.6, HY + 0.2, 0.05), (HX + u * 0.6, HY - 0.95, 0.22), (HX + u + 0.4, HY - 1.6 - 0.3 * abs(u), -0.1)], rr.uniform(0.14, 0.22)))
for k in range(14):                                                   # and out over the ground all round the trunk
    a = rr.uniform(0, 2 * math.pi)
    ln = rr.uniform(2.5, 5.0)
    ROOTS.append(([(TX + 0.5 * math.cos(a), TY + 0.5 * math.sin(a), 1.4), (TX + 1.4 * math.cos(a), TY + 1.4 * math.sin(a), 0.5),
                   (TX + ln * math.cos(a), TY + ln * math.sin(a), -0.05)], rr.uniform(0.2, 0.34)))
for k, (pts, rad) in enumerate(ROOTS):
    tube(f'ayRoot{k}', ROLES['root'], [PL.p(*q) for q in pts], rad * S, resolution=1)
TREE_BLOBS = {k: [] for k in FOL}


def limb(pts, r0, r1, role='bark'):
    n = len(pts) - 1
    for i in range(n):
        a, b = PL.p(*pts[i]), PL.p(*pts[i + 1])
        ra, rb = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        dv = b - a
        if dv.length < 1e-7:
            continue
        rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(K.bm(role), cap_ends=True, cap_tris=False, segments=8, radius1=ra * S, radius2=rb * S, depth=dv.length,
                              matrix=Matrix.Translation((a + b) / 2) @ rot)
        if i:
            K.blob(role, *pts[i], ra * 1.02, 1.0)


def crown_group(tone, x, y, z, r, squat, n, spread, rr_):
    TREE_BLOBS[tone].append((PL.p(x, y, z), r * S, squat))
    for j in range(n):
        a = rr_.uniform(0.0, 2 * math.pi)
        o = rr_.uniform(0.45, 0.9) * spread
        TREE_BLOBS[tone].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), z + rr_.uniform(-0.3, 0.25) * r), r * S * rr_.uniform(0.55, 0.8), squat * rr_.uniform(0.9, 1.1)))


def rain_tree(x, y, h, seed, tone=0, spread=0.8):
    """A rain tree or tamarind: a short trunk forking into boughs, a broad crown of grouped blobs."""
    rr_ = random.Random(seed)
    fork = (x + rr_.uniform(-0.3, 0.3), y + rr_.uniform(-0.3, 0.3), h * 0.38)
    limb([(x, y, -0.3), (x, y, h * 0.2), fork], 0.05 * h, 0.035 * h)
    for k in range(5):
        a = 2 * math.pi * k / 5 + rr_.uniform(-0.3, 0.3)
        reach = h * rr_.uniform(0.2, 0.3) * spread
        px, py, pz = x + reach * math.cos(a), y + reach * math.sin(a), h * rr_.uniform(0.62, 0.72)
        limb([fork, (px, py, pz)], 0.022 * h, 0.012 * h)
        pr = h * rr_.uniform(0.14, 0.17) * spread
        crown_group(tone, px, py, pz + pr * 0.35, pr, 0.72, 4, pr * 1.2, rr_)
    pr = h * 0.18 * spread
    crown_group(tone, fork[0], fork[1], h * 0.86, pr, 0.7, 6, pr * 1.4, rr_)


# the bodhi: several trunks grown together behind the head, boughs, a broad crown
for k in range(4):
    a = 2 * math.pi * k / 4 + 0.4
    bx, by = TX + 0.7 * math.cos(a), TY + 0.55 + 0.6 * math.sin(a)
    limb([(bx, by, -0.3), (bx * 0.7 + TX * 0.3, by * 0.7 + (TY + 0.6) * 0.3, 3.5), (TX + 0.3 * math.cos(a), TY + 0.6 + 0.3 * math.sin(a), 6.0)], 0.75, 0.5)
rain_tree(TX, TY + 0.6, 13.0, 91, tone=1, spread=0.9)
for k, (x, y, h, tone) in enumerate(((-29.0, 37.0, 12.0, 0), (-6.0, 44.0, 13.0, 2), (18.0, 43.0, 13.0, 0), (35.0, 31.0, 11.0, 2), (-35.0, 27.0, 12.0, 1),
                                     (49.0, -12.0, 9.0, 1))):
    rain_tree(x, y, h, 100 + k, tone)
for tone, blobs in TREE_BLOBS.items():
    if blobs:
        blob_cloud(f'ayCrowns{tone}', FOL[tone], blobs, subdivisions=2)

# ------------------------------------------------------------------ visitors
SC = PL.people_scale(1.5)
SPOTS = [(-24.0, -16.0), (-8.0, -15.0), (0.0, -17.5), (6.0, -14.5), (20.0, -16.5), (27.0, -14.0), (40.0, -15.5), (-30.0, -15.0),
         (-40.0, -22.0), (-43.0, -23.0), (10.3, -5.5, 2.9), (-13.6, -7.0, 1.2), (10.0, -10.0), (-14.5, -11.0), (34.0, -10.5),
         (4.4, -38.0, 1.2), (14.6, -33.0, 1.2), (9.5, -28.5, 1.2), (9.5, -49.5), (-26.0, -36.0), (-18.0, -36.5), (22.0, -34.5),
         (-2.0, -4.0), (22.0, -4.0), (46.0, 2.0), (-27.0, 14.0), (-31.0, 0.0)]
K.people(SPOTS, SC, seed=1492)

K.build(ROLES, 'ay')
for (role, mode), bm in ROUND.items():
    finish(f'ay{role}Round{mode}', bm, ROLES[role], smooth_all=(mode == 'all'), smooth_sides=(mode == 'sides'))
for ob in list(set(bpy.data.objects) - BEFORE):
    if ob.parent is None:
        ob.matrix_world = Matrix.Rotation(TURN, 4, 'Z') @ ob.matrix_world
for ob in bpy.data.objects:
    if ob.type == 'CURVE':
        ob.data.use_fill_caps = True
render('ayutthaya')
