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
PL = Plan(0.0235)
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
    joint under each."""
    K.solid(core or role + 'j', outline, z0, z1 - 0.06)
    n = max(1, round((z1 - z0) / pitch))
    p = (z1 - z0) / n
    for i in range(n):
        K.band(role, outline, z0 + p * i, z0 + p * (i + 1) - joint, out)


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
    mr.color_ramp.elements[0].position = show - 0.025
    mr.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    mr.color_ramp.elements[1].position = show + 0.025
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
    'ch': cavity(weathered('ayChedi', '#a9a398', '#837d74', '#a3593c', '#8d4b33', '#6d5a4f', 4.5, 0.42), 0.02, 0.55),
    'chj': material('ayChediJ', '#5e5149', 0.95),
    'brick': cavity(ashlar('ayBrick', '#a65b3d', '#6f5142', '#93503a', 0.8, 0.27, S), 0.02, 0.6),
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
    'root': mt('ayRoot', '#8a7d6e', 0.9, '#76695b', 0.3, 0.4, 0.06),
}
FOL = {k: mt(f'ayFol{k}', c, 0.85, v, 0.8, 0.35, 0.12) for k, (c, v) in enumerate(
    (('#4d7a35', '#43702e'), ('#5a8a3c', '#4f7d35'), ('#3f6a31', '#36602b'), ('#6b9442', '#5e873a')))}

# ------------------------------------------------------------------ the ground: one piece with the base
land = Land(base=lambda tx, ty: 0.0, grass=('#76a148', '#80ab50'), earth='#a5845f', cut='#86694c')
EARTH = land.mat(mt('ayEarth', '#b7976f', 0.95, '#aa8962', 2.5, 0.25, 0.08))
PAVE = land.mat(ashlar('ayWalk', '#b88159', '#80593f', '#ab744f', 1.1, 0.75, S))
COMPOUND = (-31.0, -13.0, 57.0, 27.0)
WALK = (-35.0, -23.0, 62.0, -15.5)
VIHARN_WALK = (-48.5, -27.0, -41.5, -22.0)
RUIN = (1.0, -54.0, 25.0, -21.5)
GALLERY = (-40.0, -39.0, -10.0, -31.0)
HEAD = (27.0, -46.0, 39.0, -36.0)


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
        for zone, m in ((RUIN, 2.0), (GALLERY, 2.0), (HEAD, 2.5)):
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
BELL = [(5.35, 0.0), (5.6, 0.5), (5.75, 1.4), (5.7, 2.6), (5.45, 3.9), (5.0, 5.2), (4.35, 6.5), (3.55, 7.7), (2.85, 8.7), (2.35, 9.45), (2.2, 9.7)]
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
    turn(role, cx, cy, z - 0.02 * sc, [(r * sc / sc * 0.0 + 0.62 * sc, 0.0), (0.7 * sc, 0.4 * sc), (0.66 * sc, 0.9 * sc), (0.5 * sc, 1.6 * sc), (0.42 * sc, 2.0 * sc),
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
    K.relief('ch', fx, fy, nx, ny, -t - 0.02, -t + 0.02, quad(-w / 2 - 0.05, Z0 - 0.05, w / 2 + 0.05, zb))
    K.relief('shade', fx, fy, nx, ny, -t - 0.05, -t + 0.07, [(u, zb + v) for u, v in window_outline(w + 0.1, h + 0.05, 'pointed')])
    K.relief('ch', fx, fy, nx, ny, -0.06, 0.2, [(u, zb + v) for u, v in Kit.arch_band(w + 0.5, h + 0.3, w, h, 'pointed')])
    K.relief('ch', fx, fy, nx, ny, -0.06, 0.36, [(u, zb + v) for u, v in Kit.arch_band(w + 1.05, h + 0.62, w + 0.5, h + 0.3, 'pointed')])
    K.relief('ch', fx, fy, nx, ny, -0.06, 0.3, quad(-w / 2 - 0.65, zb - 0.16, w / 2 + 0.65, zb + 0.02))
    top = zb + h + 0.62
    K.relief('ch', fx, fy, nx, ny, -0.06, 0.26, [(-1.0, top - 0.3), (1.0, top - 0.3), (0.55, top + 0.35), (0.62, top + 0.42), (0.0, top + 1.05),
                                                  (-0.62, top + 0.42), (-0.55, top + 0.35)])
    for s in (-1, 1):
        K.relief('ch', fx, fy, nx, ny, -0.06, 0.22, quad(s * W - 0.45, Z0, s * W + 0.12 * s + (0.0 if s > 0 else 0.0) - (0.0), Z1 - 0.1) if s < 0 else
                 quad(W - 0.12, Z0, W + 0.45, Z1 - 0.1))
        sx, sy = L(cx, cy, nx, ny, s * W, (D0 + D1) / 2 + 0.7)
        K.relief('ch', sx, sy, -ny * s, nx * s, -0.06, 0.14, [(u, Z0 + 1.0 + v) for u, v in Kit.arch_band(2.4, 2.9, 1.5, 2.45, 'pointed')])
    for k, (du, d0, d1, dz) in enumerate(((0.28, D0 - 0.2, D1 + 0.3, 0.38), (-0.1, D0, D1 - 0.1, 0.4), (-0.55, D0 + 0.4, D1 - 0.55, 0.38), (-1.0, D0 + 0.85, D1 - 1.0, 0.38))):
        z0 = Z1 - 0.05 + sum(q[3] for q in ((0, 0, 0, 0.38), (0, 0, 0, 0.4), (0, 0, 0, 0.38))[:k]) - 0.03 * k
        lbox('ch', cx, cy, nx, ny, -W - du, W + du, d0, d1, z0, z0 + dz)
    mx, my = L(cx, cy, nx, ny, 0.0, (D0 + D1) / 2 + 0.45)
    chedi_top('ch', mx, my, Z1 + 1.06, 0.24, segs=24, rings=7)
    if with_stair:
        stair('ch', cx, cy, nx, ny, 11.6, Z0)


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
    chedi_top('ch', cx, cy, 5.6, 1.0)


CH = [(-12.0, 6.0), (13.0, 6.0), (38.0, 6.0)]
for k, (cx, cy) in enumerate(CH):
    st = [(0, -1), (0, 1)] + ([(-1, 0)] if k == 0 else []) + ([(1, 0)] if k == 2 else [])
    chedi(cx, cy, st)
# the brick blocks linking the porticoes between the chedis, their tops broken
for (ax, ay), (bx, by) in zip(CH, CH[1:]):
    xa, xb = ax + 11.3, bx - 11.3
    coursed('brick', rect(xa, ay - 2.5, xb, ay + 2.5), -0.3, 3.2)
    coursed('brick', rect(xa + 0.2, ay - 2.5, xb - 0.2, ay - 0.4), 3.1, 4.1)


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


for x, y in ((7.6, 29.5), (32.6, 29.5), (-17.0, 30.5)):
    small_chedi(x, y, 0.3)
ruined_chedi(47.0, -24.0, 0.36, 0.45, 11)
ruined_chedi(-27.0, -12.5, 0.26, 0.55, 12)
ruined_chedi(52.5, 22.0, 0.3, 0.35, 13)


# ------------------------------------------------------------------ broken brick walls
def ruin_wall(ax, ay, bx, by, th, hmin, hmax, seed, gaps=(), z0=0.0, role='brick', seg=0.9, pitch=0.45, joint=0.08):
    """A broken brick wall along a->b: courses of brick over a core in the joints' colour, its top stepping up and down
    where it has fallen, gaps (u0, u1) for doorways and slit windows."""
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
        nc = max(1, round((top - z0) / pitch)) if top > z0 + 0.1 else 0
        if nc == 0:
            continue
        piece(u0, u1, th / 2 - 0.06, z0 - 0.3, z0 + nc * pitch - 0.2, role + 'j')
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
RX0, RY0, RX1, RY1 = 3.0, -50.0, 23.0, -23.5
coursed('lat', rect(RX0, RY0, RX1, RY1), -0.3, 0.6, pitch=0.45)
coursed('brick', rect(RX0 + 0.7, RY0 + 0.7, RX1 - 0.7, RY1 - 0.7), 0.55, 1.1, pitch=0.45)
K.solid('floor', rect(RX0 + 0.85, RY0 + 0.85, RX1 - 0.85, RY1 - 0.85), 1.0, 1.2)
stair('lat', (RX0 + RX1) / 2, RY0, 0, -1, 0.0, 1.2, width=3.4, rise=0.3, tread=0.42)
for k, (xa, ya, xb, yb, th, h0, h1, gaps) in enumerate((
        (RX0 + 1.2, RY1 - 0.8, RX0 + 1.2, RY0 + 0.8, 0.9, 0.6, 3.0, [(3.0, 3.6), (7.0, 7.6), (11.0, 11.6), (15.0, 15.6), (19.0, 19.6)]),
        (RX1 - 1.2, RY0 + 0.8, RX1 - 1.2, RY1 - 0.8, 0.9, 0.8, 3.4, [(5.0, 5.6), (9.0, 9.6), (13.0, 13.6), (17.0, 17.6)]),
        (RX1 - 1.2, RY1 - 1.2, RX0 + 1.2, RY1 - 1.2, 1.0, 2.6, 5.2, []),
        (RX0 + 1.2, RY0 + 1.2, RX1 - 1.2, RY0 + 1.2, 0.9, 0.3, 1.5, [(7.6, 10.2)]))):
    ruin_wall(xa, ya, xb, yb, th, h0, h1, 40 + k, gaps=gaps, z0=1.1)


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


for x in (6.0, 10.2, 15.8, 20.0):
    for j in range(7):
        y = -46.5 + j * 3.15
        inner = x in (10.2, 15.8)
        if inner and y > -31.0:
            continue
        brick_column(x, y, 1.15, rng.uniform(3.0, 6.8) if inner else rng.uniform(1.4, 3.8), 0.72 if inner else 0.55, rng)
# the great seated Buddha on its lotus pedestal at the head of the hall
BX, BY = (RX0 + RX1) / 2, -27.3
coursed('brick', rect(BX - 3.6, BY - 2.4, BX + 3.6, BY + 2.0), 1.1, 2.3, pitch=0.4)
K.solid('trim', rect(BX - 3.9, BY - 2.7, BX + 3.9, BY + 2.3), 2.25, 2.5)
K.solid('trim', rect(BX - 3.3, BY - 2.1, BX + 3.3, BY + 1.7), 2.45, 3.0)
for k in range(15):
    u = -3.0 + 6.0 * k / 14
    K.blob('trim', BX + u, BY - 2.15, 3.05, 0.34, 1.25)
K.solid('trim', rect(BX - 3.6, BY - 2.4, BX + 3.6, BY + 2.0), 3.05, 3.3)

# the gallery of seated Buddhas before a broken wall, front left
GX0, GX1, GY = -38.0, -12.0, -35.6
coursed('brick', rect(GX0, GY - 1.6, GX1, GY + 1.8), -0.3, 0.9, pitch=0.4)
K.solid('trim', rect(GX0 - 0.15, GY - 1.75, GX1 + 0.15, GY + 1.95), 0.85, 1.05)
ruin_wall(GX0 - 0.5, GY + 2.6, GX1 + 0.5, GY + 2.6, 0.85, 1.4, 3.6, 51)
ruin_wall(GX0 - 0.5, GY - 1.2, GX0 - 0.5, GY + 2.6, 0.85, 0.8, 2.6, 52)
GB = [(GX0 + 2.0 + 3.15 * k, GY) for k in range(8)]
for x, y in GB:
    turn('trim', x, y, 1.0, [(1.05, 0.0), (1.12, 0.18), (0.95, 0.32), (1.0, 0.5), (1.08, 0.62)], 20)
    for j in range(12):
        a = 2 * math.pi * (j + 0.5) / 12
        K.blob('trim', x + 0.95 * math.cos(a), y + 0.95 * math.sin(a), 1.52, 0.24, 0.9)


# ------------------------------------------------------------------ the Viharn Phra Mongkhon Bophit
VX = -45.0
XW0, XW1, YF, YB = -52.5, -37.5, -14.0, 18.0
TH, FL = 1.0, 1.7
P1 = rect(-55.0, -20.6, -35.0, 20.6)
P2 = rect(-53.9, -19.8, -36.1, 19.6)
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
    crown(fx, fy, nx, ny, w, zt, 1.35 if door else 1.0)


WIN = [(4.0 + 4.8 * k, 1.3, FL + 1.35, FL + 4.6) for k in range(6)]
FRONT_SEG = YF + 4.4                          # the side walls are lower under the front tier
for side in (-1, 1):
    xm = (XW0 + TH / 2) if side < 0 else (XW1 - TH / 2)
    if side < 0:
        a, b = (xm, YB), (xm, YF)
    else:
        a, b = (xm, YF), (xm, YB)
    holes = []
    for uc, w, zb, zt in WIN:
        holes.append((uc, w, zb, zt))
    length = YB - YF
    cut = (YB - FRONT_SEG) if side < 0 else (FRONT_SEG - YF)
    main_holes = [hh for hh in holes if (hh[0] < cut if side < 0 else hh[0] > cut)]
    front_holes = [hh for hh in holes if hh not in main_holes]
    if side < 0:
        wall(a[0], a[1], a[0], FRONT_SEG, TH, FL - 0.1, 13.7, main_holes)
        wall(a[0], FRONT_SEG, b[0], b[1], TH, FL - 0.1, 11.9, [(u - cut, w, zb, zt) for u, w, zb, zt in front_holes])
    else:
        wall(a[0], a[1], a[0], FRONT_SEG, TH, FL - 0.1, 11.9, front_holes)
        wall(a[0], FRONT_SEG, b[0], b[1], TH, FL - 0.1, 13.7, [(u - cut, w, zb, zt) for u, w, zb, zt in main_holes])
    fxn = side
    for uc, w, zb, zt in holes:
        y = (YB - uc) if side < 0 else (YF + uc)
        opening(xm + side * TH / 2, y, fxn, 0.0, w, zb, zt)
    # pilasters between the windows and at the corners, the wall's foot moulding, the gilt brackets under the skirt
    for k in range(7):
        y = YF + 1.6 + (YB - YF - 3.2) * k / 6
        if k in (0, 6):
            y = YF + 0.45 if k == 0 else YB - 0.45
        fx = xm + side * TH / 2
        K.relief('trim', fx, y, side, 0.0, -0.05, 0.24, quad(-0.42, FL, 0.42, 10.6))
        K.relief('gilt', fx, y, side, 0.0, -0.05, 0.3, quad(-0.5, 10.3, 0.5, 10.55))
        K.relief('gilt', fx, y, side, 0.0, -0.05, 0.3, quad(-0.5, FL + 0.55, 0.5, FL + 0.7))
        K.side_prism('gilt', fx, y, side, 0.0, 0.22, [(0.0, 8.3), (0.3, 8.3), (1.95, 10.0), (1.95, 10.3), (1.6, 10.3), (0.0, 8.95)])
    K.relief('trim', xm + side * TH / 2, (YF + YB) / 2, side, 0.0, -0.05, 0.16, quad(-(YB - YF) / 2, FL - 0.1, (YB - YF) / 2, FL + 0.45))
# the front wall: three doorways deep in it; the back wall plain
DOORS = [(2.3, 1.6, FL, FL + 4.4), (6.5, 2.2, FL, FL + 5.1), (10.7, 1.6, FL, FL + 4.4)]
wall(XW0 + TH, YF + TH / 2, XW1 - TH, YF + TH / 2, TH, FL - 0.1, 10.5, DOORS)
for uc, w, zb, zt in DOORS:
    opening(XW0 + TH + uc, YF, 0.0, -1.0, w, zb, zt, door=True)
wall(XW1 - TH, YB - TH / 2, XW0 + TH, YB - TH / 2, TH, FL - 0.1, 10.5, [])
K.relief('trim', VX, YF, 0.0, -1.0, -0.05, 0.16, quad(-7.5, FL - 0.1, -6.0, FL + 0.45))
K.relief('trim', VX, YF, 0.0, -1.0, -0.05, 0.16, quad(6.0, FL - 0.1, 7.5, FL + 0.45))
# the porch: square columns with lotus capitals, its beams
PY = -19.1
for x in (VX - 5.6, VX - 2.0, VX + 2.0, VX + 5.6):
    K.box('trim', x - 0.62, PY - 0.62, x + 0.62, PY + 0.62, FL - 0.05, FL + 0.55)
    K.box('white', x - 0.45, PY - 0.45, x + 0.45, PY + 0.45, FL + 0.5, 8.6)
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8
        K.blob('gilt', x + 0.52 * math.cos(a), PY + 0.52 * math.sin(a), 8.62, 0.3, 1.5)
    K.box('gilt', x - 0.62, PY - 0.62, x + 0.62, PY + 0.62, 8.55, 8.8)
    K.box('trim', x - 0.7, PY - 0.7, x + 0.7, PY + 0.7, 8.78, 9.05)
K.box('white', VX - 6.2, PY - 0.5, VX + 6.2, PY + 0.5, 9.0, 9.75)
K.box('gilt', VX - 6.25, PY - 0.56, VX + 6.25, PY - 0.45, 9.3, 9.42)
for s in (-1, 1):
    K.box('white', VX + s * 5.6 - 0.45, PY, VX + s * 5.6 + 0.45, YF + 0.2, 9.0, 10.6)
d_foot = stair('white', VX, -20.6, 0, -1, 0.0, FL, width=4.4, rise=0.28, tread=0.4, naga=True)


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
        K.relief('gilt', VX, yb, 0.0, ny, -0.32, 0.18, quad(-E - 0.1, base - 0.75, E + 0.1, base - 0.05))
        hgt = top - base
        fz = base + 0.55
        K.relief('gilt', VX, yb, 0.0, ny, -0.05, 0.2, [(0.0, fz), (0.55, fz + 0.3), (0.7, fz + hgt * 0.32), (0.45, fz + hgt * 0.45), (0.25, fz + hgt * 0.5),
                                                        (0.0, fz + hgt * 0.62), (-0.25, fz + hgt * 0.5), (-0.45, fz + hgt * 0.45), (-0.7, fz + hgt * 0.32), (-0.55, fz + 0.3)])
        for s in (-1, 1):                                                # the figure's spread wings
            K.relief('gilt', VX, yb, 0.0, ny, -0.05, 0.16, [(s * u, fz + v) for u, v in ((0.55, hgt * 0.2), (1.9, hgt * 0.24), (2.6, hgt * 0.3), (1.6, hgt * 0.33),
                                                                                         (2.2, hgt * 0.4), (0.7, hgt * 0.36))])
        rows = int((hgt - 0.6) / 0.95)
        for i in range(rows):                                            # rows of flame scrolls (kanok) round it
            zz = base + 0.65 + i * 0.95
            half = (top - zz - 0.55) / k - 0.35
            m = int(half / 0.85)
            for j in range(-m, m + 1):
                u = j * 0.85 + (0.42 if i % 2 else 0.0)
                if abs(u) > half or (abs(u) < 2.9 and zz < fz + hgt * 0.45 and abs(u) < 0.9 + 2.0 * (zz - fz) / max(hgt * 0.45, 0.1)):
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
        K.relief('gilt', VX, y0, 0.0, ny, -0.3, 0.12, pts + fins[1:] + [(s * (E + 0.12), e + 0.22)])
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


tier(-10.4, 18.9, 9.0, 12.8, 22.4, front=True, back=False)          # the main tier
tier(-15.0, -9.8, 9.0, 10.8, 20.4, back=False)                       # the front tier, stepping down
tier(-20.3, -14.4, 6.6, 9.6, 16.6, back=False)                       # the porch's
tier(18.3, 20.9, 9.0, 10.8, 20.4, front=False, back=True)            # the back tier
for s in (-1, 1):                                                    # the skirts along the sides, on their brackets
    for i, (a0, z0, a1, z1) in enumerate(((7.2, 10.95, 8.0, 10.42), (8.0, 10.42, 8.75, 9.93), (8.75, 9.93, 9.5, 9.45))):
        prof = [(VX + s * a0, z0 - 0.35), (VX + s * a0, z0 + 0.12), (VX + s * (a1 + 0.02), z1), (VX + s * (a1 + 0.02), z1 - 0.35)]
        K.prism_y('tileG' if i == 2 else 'tile', -14.8, 18.9, prof)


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
    COL.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Scale(h * S, 4)
    return ob


src.matrix_world = Matrix.Translation(PL.p(BX, BY - 0.2, 3.3)) @ Matrix.Scale(6.4 * S, 4)
for k, (x, y) in enumerate(GB):
    z = 1.0 + 0.62
    if k in (1, 4, 6):
        place(f'ayGalleryBuddha{k}', HEADLESS, x, y, z, 2.6, rot=rng.uniform(-4, 4))
    else:
        rot = rng.uniform(-4, 4)
        place(f'ayGalleryBuddha{k}', src.data, x, y, z, 2.6, rot=rot)
        if k in (0, 2, 5, 7):
            place(f'ayGallerySash{k}', SASH, x, y, z, 2.6, rot=rot)

# the Buddha head held in the roots of a bodhi tree
hb = [v.co for v in HEADONLY.vertices]
hcx = (min(c.x for c in hb) + max(c.x for c in hb)) / 2
hcy = (min(c.y for c in hb) + max(c.y for c in hb)) / 2
HEADONLY.transform(Matrix.Translation((-hcx, -hcy, -NECK)))
HX, HY = 31.5, -42.6
HEAD_H = 2.1 / (1.0 - NECK)
place('ayRootHead', HEADONLY, HX, HY, -0.15, HEAD_H, rot=-12.0, tilt=-6.0)
TX, TY = 33.0, -39.6                                                  # the bodhi tree's trunks behind it
ROOTS = []
rr = random.Random(77)
for k in range(16):
    a = math.pi * (0.05 + 0.9 * k / 15)                               # over the head, from one side to the other
    side = math.cos(a)
    pts = [(TX + side * 0.6, TY + 0.4, 2.6 + rr.uniform(-0.2, 0.3)),
           (HX + side * 0.9, HY + 0.7, 2.55 + 0.25 * math.sin(a)),
           (HX + side * 1.25, HY + 0.1, 1.9 * math.sin(a) + 0.4),
           (HX + side * 1.45, HY - 0.35 + rr.uniform(-0.2, 0.2), 0.7 * math.sin(a) + 0.1),
           (HX + side * (1.7 + rr.uniform(0.2, 1.0)), HY - 0.6 + rr.uniform(-0.6, 0.4), -0.1)]
    if abs(side) < 0.45:
        pts = pts[:2] + [(HX + side * 0.6, HY + 0.45, 2.75), (HX + side * 1.4, HY + 0.2, 2.2), (HX + side * 1.6, HY - 0.2, 0.9), (HX + side * 1.9, HY - 0.5, -0.1)]
    ROOTS.append((pts, rr.uniform(0.1, 0.18)))
for k in range(14):
    a = rr.uniform(0, 2 * math.pi)
    if math.sin(a) < -0.3:
        continue
    ln = rr.uniform(2.5, 5.0)
    ROOTS.append(([(TX + 0.5 * math.cos(a), TY + 0.5 * math.sin(a), 1.4), (TX + 1.4 * math.cos(a), TY + 1.4 * math.sin(a), 0.5),
                   (TX + ln * math.cos(a), TY + ln * math.sin(a), -0.05)], rr.uniform(0.12, 0.25)))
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


def rain_tree(x, y, h, seed, tone=0, spread=1.0):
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
for k, (x, y, h, tone) in enumerate(((-24.0, 42.0, 15.0, 0), (-4.0, 47.0, 14.0, 2), (19.0, 46.0, 15.5, 0), (40.0, 38.0, 14.0, 2), (-41.0, 34.0, 15.0, 1),
                                     (-31.0, -47.0, 10.0, 3), (-55.0, -26.0, 9.0, 0), (55.0, -13.0, 10.0, 1))):
    rain_tree(x, y, h, 100 + k, tone)
for tone, blobs in TREE_BLOBS.items():
    if blobs:
        blob_cloud(f'ayCrowns{tone}', FOL[tone], blobs, subdivisions=2)

# ------------------------------------------------------------------ visitors
SC = PL.people_scale(1.5)
SPOTS = [(-20.0, -19.0), (-6.0, -18.0), (2.0, -20.5), (9.0, -17.5), (24.0, -19.5), (30.0, -17.0), (44.0, -18.5), (-30.0, -18.0),
         (-44.0, -24.5), (-46.5, -25.5), (13.0, -13.5), (11.5, -12.2, 0.9), (-12.0, -12.0, 0.6), (-13.4, -14.5), (40.0, -14.0),
         (8.0, -40.0, 1.2), (17.0, -35.0, 1.2), (13.0, -31.0, 1.2), (12.0, -53.5), (-26.0, -40.0), (-19.0, -40.5), (28.5, -44.5),
         (26.0, -8.0), (0.5, -8.5), (50.0, 0.0), (-22.0, 10.0), (-32.0, 0.0)]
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
