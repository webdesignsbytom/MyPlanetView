# The Stelae of Aksum in the high-quality look (hq.py, parts.py), laid out in metres: the Northern Stelae
# Park. In the middle King Ezana's Stele and the Obelisk of Aksum, back from Rome, stand on their stepped
# stone platforms with the offering plates before them: each a single block of grey stone carved as a
# tower of many storeys, a false door with its lock at the foot, then storey on storey of timber courses
# with their round "monkey head" beam ends and windows on every face, under a rounded head with a disc.
# Across the front the Great Stele lies where it fell, broken in big carved pieces, its head crashed onto
# the cracked capstone of the Nefas Mawcha. Round them the park's many smaller stelae, rough and dressed,
# of every size, some leaning; the stair down into the Tomb of the False Door; a low terrace wall along
# the front with steps through it, earth paths, dry grass in drifts on the earth. Behind, at one side, the
# Church of St Mary of Zion: the old church of Fasilides with its battlements and arched porch, and the
# new church's dome and bell tower, in their walled churchyard with jacarandas; eucalyptus in a grove on
# the other side, flat-topped acacias in groups. Visitors with their guide, and priests in white.
# Run: blender -b --factory-startup -P aksum.py -- aksum-1024.png 1024 aksum.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(2437)
PL = Plan(0.037, origin=(0.0, 0.0))
S = PL.S


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def st(x, y):
    """Across the picture (s) and back from the camera (d)."""
    return x * 0.848 - y * 0.53, x * 0.53 + y * 0.848


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


def tile_angle(ds, dd):
    """A direction given across and back, as an angle on the tile."""
    x, y = xy(ds, dd)
    return math.atan2(y, x)


# ------------------------------------------------------------------ materials
M['akEarth'] = material('akEarth', '#ad8b5f', 0.95, vary='#9e7d53', vary_scale=1.0 / (3.0 * S), bump=0.5, bump_scale=1.0 / (0.3 * S))
M['akGrass'] = material('akGrass', '#bca874', 0.95, vary='#ae9a68', vary_scale=1.0 / (0.6 * S), bump=0.7, bump_scale=1.0 / (0.12 * S))
M['akGrass2'] = material('akGrass2', '#aca06a', 0.95, vary='#9d9160', vary_scale=1.0 / (0.6 * S), bump=0.7, bump_scale=1.0 / (0.12 * S))
M['akPath'] = material('akPath', '#cdb996', 0.95, vary='#c0ab86', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['akPaving'] = ashlar('akPaving', '#b4aa94', '#8f8674', '#a89e88', 1.4, 0.9, S)
M['akPit'] = material('akPit', '#8b8070', 0.9, vary='#7e7465', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.2 * S))
M['akCutSoil'] = material('akCutSoil', '#7b6448', 0.95, vary='#6d583e', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['akCutRock'] = material('akCutRock', '#8c8475', 0.9, vary='#7e7769', vary_scale=1.0 / (2.0 * S), bump=0.5, bump_scale=1.0 / (0.4 * S))
M['akGranite'] = material('akGranite', '#9b9385', 0.75, vary='#8a8275', vary_scale=1.0 / (2.5 * S), bump=0.35, bump_scale=1.0 / (0.25 * S))
M['akCarve'] = material('akCarve', '#aaa293', 0.75, vary='#9c9485', vary_scale=1.0 / (2.5 * S), bump=0.3, bump_scale=1.0 / (0.25 * S))
M['akDoor'] = material('akDoor', '#7f776b', 0.8, vary='#746c61', vary_scale=1.0 / (1.5 * S))
M['akDark'] = material('akDark', '#3f3a34', 0.9)
M['akPlatform'] = ashlar('akPlatform', '#a69e8b', '#857e6d', '#9a927f', 1.9, 0.6, S)
M['akRough'] = material('akRough', '#7d766a', 0.85, vary='#686256', vary_scale=1.0 / (1.2 * S), bump=0.7, bump_scale=1.0 / (0.3 * S))
M['akDressed'] = material('akDressed', '#a09888', 0.8, vary='#8f8779', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.25 * S))
M['akWall'] = rubble('akWall', '#9c917e', '#6f675a', 0.55, 0.28, S)
M['akChurch'] = rubble('akChurch', '#a2967f', '#746b5e', 0.6, 0.32, S, vary='#8f8470')
M['akTrim'] = material('akTrim', '#c9c0ad', 0.8, vary='#bdb39f', vary_scale=1.0 / (2.0 * S))
M['akNew'] = material('akNew', '#ddd5c4', 0.8, vary='#d2c9b6', vary_scale=1.0 / (3.0 * S))
M['akDome'] = material('akDome', '#7d8e92', 0.5, vary='#6f8084', vary_scale=1.0 / (3.0 * S), metallic=0.3)
M['akGlass'] = material('akGlass', '#4a4f52', 0.3, coat=0.4)
M['akTrunk'] = material('akTrunk', '#6c5946', 0.9)
M['akEucTrunk'] = material('akEucTrunk', '#b8a88e', 0.8, vary='#a6967c', vary_scale=1.0 / (0.8 * S))
M['akAcacia'] = material('akAcacia', '#6f8641', 0.85, vary='#5f7537', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['akEuc'] = material('akEuc', '#6f8466', 0.85, vary='#5f7458', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['akJac'] = material('akJac', '#8c78c2', 0.8, vary='#7764ad', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['akJacLeaf'] = material('akJacLeaf', '#6b8546', 0.85, vary='#5c753c', vary_scale=1.0 / (1.5 * S))
M['akRobe'] = material('akRobe', '#f4f2ec', 0.85)
M['akTuft'] = material('akTuft', '#c8b478', 0.9, vary='#b9a46a', vary_scale=1.0 / (0.5 * S))
M['akTuft2'] = material('akTuft2', '#a4a062', 0.9, vary='#96925a', vary_scale=1.0 / (0.5 * S))


# ------------------------------------------------------------------ the layout (s across the picture, d back from the camera)
OBELISK = (-2.0, 3.0)
EZANA = (10.0, 6.0)
GREAT_BASE, GREAT_DIR = (26.0, -6.0), math.atan2(-0.42, -1.0)          # where the Great Stele stood, the way it fell
TOMB = (24.0, 13.0)                                                    # the Tomb of the False Door's stair pit (s, d), its size
TOMB_W, TOMB_L = 5.0, 10.0
NEW_CHURCH = (-29.0, 8.0)
TOWER = (-20.5, 10.5)
OLD_CHURCH = (-14.0, 25.5)
PATHS = [[(24.0, -42.0), (25.5, -32.0), (26.0, -24.0), (29.5, -15.0), (32.0, -5.0), (24.0, 0.0), (16.0, -1.0), (8.0, -2.0), (-2.0, -3.0), (-9.0, -4.0)],
         [(24.0, 0.0), (24.0, 8.0)],
         [(-9.0, -4.0), (-15.0, -2.0), (-20.0, 2.5), (-16.0, 9.0), (-14.0, 15.5)],
         [(-20.0, 2.5), (-25.5, 1.0)]]
YARD = [(-46.0, -5.0), (-36.0, -3.0), (-24.0, -1.0), (-8.0, 16.0), (-3.0, 20.0), (-1.5, 44.0)]   # the churchyard wall


def front_line(s):
    """Where the front terrace wall runs: the park on its terrace behind it, the ground a step lower in front."""
    return -27.0 + 0.1 * s + 1.2 * nz(s * 0.05, 0.5, 1.0)


def seg_dist(s, d, a, b):
    abs_, abd = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((s - a[0]) * abs_ + (d - a[1]) * abd) / (abs_ * abs_ + abd * abd)))
    return math.hypot(s - a[0] - t * abs_, d - a[1] - t * abd)


def path_dist(s, d):
    return min(seg_dist(s, d, p[i], p[i + 1]) for p in PATHS for i in range(len(p) - 1))


def in_tomb(s, d, grow=0.0):
    return abs(s - TOMB[0]) < TOMB_W / 2 + grow and abs(d - TOMB[1]) < TOMB_L / 2 + grow


def H(s, d):
    r = math.hypot(*xy(s, d))
    z = 0.25 * nz(s * 0.05, d * 0.05, 1.5) + 0.1 * nz(s * 0.2, d * 0.2, 1.7)
    z -= 0.8 * (1.0 - smooth((d - front_line(s) + 0.4) / 0.5))         # the step down in front of the terrace wall
    if in_tomb(s, d):                                                  # the stair pit, its floor 3 m down, the stair rising to the front
        u = (TOMB[1] + TOMB_L / 2 - d) / TOMB_L
        return -3.0 + 3.0 * min(1.0, max(0.0, (u - 0.45) / 0.55))
    return z * (1.0 - smooth((r - (PL.reach - 3.0)) / 2.5))


def g(x, y):
    return H(*st(x, y))


KINDS = ['earth', 'grass', 'grass2', 'path', 'paving', 'pit', 'cutSoil', 'cutRock']
MATS = [M['akEarth'], M['akGrass'], M['akGrass2'], M['akPath'], M['akPaving'], M['akPit'], M['akCutSoil'], M['akCutRock']]
PAVED = [(OBELISK, 6.0, 4.8), (EZANA, 6.0, 4.8)]                       # flagstones round the two platforms (centre, half sizes)


def drift(s, d):
    """Where the dry grass lies thick: drifts with broken edges."""
    return nz(s * 0.07, d * 0.07, 3.0) + 0.4 * nz(s * 0.25, d * 0.25, 3.2) + 0.25 * nz(s * 0.8, d * 0.8, 3.4)


def pick(z, nzv, x, y):
    s, d = st(x / S, y / S)
    if in_tomb(s, d, 0.3):
        return KINDS.index('pit')
    if any(abs(s - c[0]) < hw and abs(d - c[1] + 1.0) < hd for c, hw, hd in PAVED):
        return KINDS.index('paving')
    if path_dist(s, d) < 1.4 + 0.3 * nz(s * 0.3, d * 0.3, 2.0):
        return KINDS.index('path')
    if drift(s, d) > 0.05:
        return KINDS.index('grass' if nz(s * 0.04, d * 0.04, 3.5) > -0.1 else 'grass2')
    return KINDS.index('earth')


def rim_side(z, x, y):
    return KINDS.index('cutSoil' if g(x / S, y / S) - z / S < 1.0 else 'cutRock')


ground_tile(lambda x, y: g(x / S, y / S) * S, MATS, pick, rings=330, segs=1100, side=rim_side, side_rows=6)
K = Kit(PL)


def merge(role, bm, matrix):
    """Adds a piece built in its own metres to a role's mesh, turned and placed by matrix."""
    bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    me = bpy.data.meshes.new('tmp')
    bm.to_mesh(me)
    bm.free()
    K.bm(role).from_mesh(me)
    bpy.data.meshes.remove(me)


def placed(s, d, z, yaw, roll=0.0, pitch=0.0):
    """The matrix that stands a piece built in metres at (s, d, z), turned by yaw on the tile, tipped by roll and pitch."""
    return (Matrix.Translation(PL.p(*xy(s, d), z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y')
            @ Matrix.Rotation(roll, 4, 'X') @ Matrix.Scale(S, 4))


def lbox(bm, u0, u1, v0, v1, z0, z1):
    add_prism(bm, [bm.verts.new((u, v, z0)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))],
              [bm.verts.new((u, v, z1)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])


def ldisc(bm, u, v, z0, z1, r, n=10):
    """A round boss in local metres, its axis up."""
    add_prism(bm, [bm.verts.new((u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n), z0)) for k in range(n)],
              [bm.verts.new((u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n), z1)) for k in range(n)])


# ------------------------------------------------------------------ a carved stele: a tower of storeys in one stone
def stele(cs, cd, turn, wb, db, h, storeys):
    """A carved stele standing at (cs, cd), its front turned `turn` from the camera: a tapering shaft, the
    false door at its foot, its storeys up every face (timber courses with round beam ends, windows with
    stone crosses), a band and a rounded head with a disc. Built in its own metres (u across the front,
    v back through it, z up) and stood on its platform."""
    granite, carve, door, dark = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    hs = h - wb * 0.45

    def half(z):
        return wb / 2 * (1.0 - 0.16 * z / hs), db / 2 * (1.0 - 0.16 * z / hs)

    w0, d0 = half(-0.4)
    w1, d1 = half(hs)
    add_prism(granite, [granite.verts.new((i * w0, j * d0, -0.4)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              [granite.verts.new((i * w1, j * d1, hs)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    arc = [(w1 * math.cos(math.pi * k / 20), hs + 0.98 * w1 * math.sin(math.pi * k / 20)) for k in range(21)]
    add_prism(granite, [granite.verts.new((u, -d1, z)) for u, z in arc], [granite.verts.new((u, d1, z)) for u, z in arc])
    lbox(carve, -w1 - 0.08, w1 + 0.08, -d1 - 0.08, d1 + 0.08, hs - 0.55, hs - 0.05)              # the band under the head
    disc = [(0.42 * w1 * math.cos(2 * math.pi * k / 20), hs + 0.5 * w1 + 0.42 * w1 * math.sin(2 * math.pi * k / 20)) for k in range(20)]
    add_prism(carve, [carve.verts.new((u, -d1 - 0.1, z)) for u, z in disc], [carve.verts.new((u, -d1 + 0.05, z)) for u, z in disc])

    def on_face(face, u, out, z):
        """A point on a face at height z: across it by u, out from it by `out`."""
        w, d = half(z)
        if face == 0:
            return u, -d - out
        if face == 1:
            return w + out, u
        if face == 2:
            return -u, d + out
        return -w - out, -u

    def plate(bm, face, u0, u1, z0, z1, out0, out1):
        """A slab on a face, from u0 to u1 across it and z0 to z1 up it, standing from out0 to out1."""
        pts = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
        add_prism(bm, [bm.verts.new((*on_face(face, u, out0, z), z)) for u, z in pts], [bm.verts.new((*on_face(face, u, out1, z), z)) for u, z in pts])

    def boss(bm, face, u, z, r, out):
        pts = [(u + r * math.cos(2 * math.pi * k / 10), z + r * math.sin(2 * math.pi * k / 10)) for k in range(10)]
        add_prism(bm, [bm.verts.new((*on_face(face, uu, -0.05, zz), zz)) for uu, zz in pts], [bm.verts.new((*on_face(face, uu, out, zz), zz)) for uu, zz in pts])

    zd = 3.3                                                            # the false door's height
    hw0 = half(0.0)[0]
    plate(carve, 0, -0.62 * hw0, -0.44 * hw0, 0.0, zd, -0.05, 0.16)                             # its jambs and lintel
    plate(carve, 0, 0.44 * hw0, 0.62 * hw0, 0.0, zd, -0.05, 0.16)
    plate(carve, 0, -0.7 * hw0, 0.7 * hw0, zd - 0.05, zd + 0.4, -0.05, 0.2)
    plate(door, 0, -0.44 * hw0, 0.44 * hw0, 0.05, zd - 0.05, -0.05, 0.05)                        # the door, a shade darker
    boss(carve, 0, 0.2 * hw0, 1.4, 0.12, 0.16)                                                   # its lock
    for k in range(5):
        boss(carve, 0, -0.56 * hw0 + k * 0.28 * hw0, zd + 0.17, 0.1, 0.32)
    z0 = zd + 0.9
    step = (hs - 0.8 - z0) / storeys
    for i in range(storeys + 1):
        z = z0 + i * step
        for face in range(4):
            hw = half(z)[0] if face in (0, 2) else half(z)[1]
            plate(carve, face, -hw - 0.07, hw + 0.07, z - 0.2, z + 0.2, -0.05, 0.11)                # the timber course
            n = max(2, int(round(2 * hw / 0.42)))
            for k in range(n):
                boss(carve, face, -hw + (k + 0.5) * 2 * hw / n, z, 0.12, 0.26)                     # its beam ends, the monkey heads
            if i == storeys:
                continue
            hwin = step * 0.5
            zw = z + 0.2 + (step - 0.4 - hwin) * 0.5
            cols = (-0.5 * hw, 0.5 * hw) if face in (0, 2) else (0.0,)
            ww = 0.28 * hw if face in (0, 2) else 0.42 * hw
            for c in cols:
                plate(carve, face, c - ww - 0.1, c + ww + 0.1, zw - 0.1, zw + hwin + 0.1, -0.05, 0.05)   # the window's frame
                plate(dark, face, c - ww, c + ww, zw, zw + hwin, -0.05, 0.08)                         # its dark lights
                plate(carve, face, c - 0.05, c + 0.05, zw, zw + hwin, -0.05, 0.12)                    # and its stone cross
                plate(carve, face, c - ww, c + ww, zw + 0.55 * hwin - 0.05, zw + 0.55 * hwin + 0.05, -0.05, 0.12)
    yaw = tile_angle(math.cos(turn), math.sin(turn))
    for role, bm in (('granite', granite), ('carve', carve), ('door', door), ('dark', dark)):
        merge(role, bm, placed(cs, cd, H(cs, cd) + 1.25, yaw))
    platform(cs, cd, turn, wb)


def platform(cs, cd, turn, wb):
    """The stepped platform a stele stands on, of big dressed blocks, and the offering plates before it,
    each with its cups."""
    yaw = tile_angle(math.cos(turn), math.sin(turn))
    for w, dp, z0, z1 in ((wb + 5.4, wb + 3.6, -0.8, 0.45), (wb + 3.2, wb + 1.8, 0.4, 0.85), (wb + 1.4, wb + 0.4, 0.8, 1.27)):
        bm = bmesh.new()
        lbox(bm, -w / 2, w / 2, -dp / 2, dp / 2, z0, z1)
        merge('platform', bm, placed(cs, cd, H(cs, cd), yaw))
    ca, sa = math.cos(turn), math.sin(turn)
    out = (wb + 3.6) / 2 + 1.3
    for k in range(4):
        u = -2.7 + 1.8 * k
        ps, pd = cs + u * ca + out * sa, cd + u * sa - out * ca
        bm, cups = bmesh.new(), bmesh.new()
        lbox(bm, -0.75, 0.75, -0.55, 0.55, -0.2, 0.32)
        for j in range(3):
            ldisc(cups, -0.45 + 0.45 * j, 0.0, 0.28, 0.34, 0.16)
        tilt = rng.uniform(-0.05, 0.05)
        merge('plate', bm, placed(ps, pd, H(ps, pd), yaw + rng.uniform(-0.12, 0.12), tilt))
        merge('dark', cups, placed(ps, pd, H(ps, pd), yaw, tilt))


stele(OBELISK[0], OBELISK[1], 0.18, 2.35, 1.15, 24.0, 10)              # the Obelisk of Aksum, home from Rome
stele(EZANA[0], EZANA[1], -0.12, 2.65, 1.2, 20.6, 9)                    # King Ezana's Stele


# ------------------------------------------------------------------ the Great Stele, fallen and broken across the front, its head on the Nefas Mawcha
def capstone():
    """The Nefas Mawcha's great capstone, cracked across where the stele's head came down on it, propped on its piers."""
    ca, cd = math.cos(GREAT_DIR), math.sin(GREAT_DIR)
    mid = 31.0
    cs0, cd0 = GREAT_BASE[0] + ca * mid, GREAT_BASE[1] + cd * mid
    yaw = tile_angle(ca, cd)
    for k, (u0, u1, roll) in enumerate(((-8.0, -0.3, 0.04), (0.3, 8.0, -0.06))):
        bm = bmesh.new()
        lbox(bm, u0, u1, -3.4, 3.4, -0.6, 0.6)
        merge('capstone', bm, placed(cs0, cd0, H(cs0, cd0) + 0.7 + 0.15 * k, yaw, roll))
    for u in (-6.5, -2.0, 2.5, 6.5):
        for v in (-2.6, 2.6):
            bm = bmesh.new()
            lbox(bm, -0.5, 0.5, -0.5, 0.5, -0.4, 0.8)
            merge('platform', bm, placed(cs0 + u * ca - v * cd, cd0 + u * cd + v * ca, H(cs0, cd0), yaw))
    return H(cs0, cd0) + 1.45


CAP_TOP = capstone()
PIECES = [(0.0, 8.2, 0.08, 0.5, 0.0, -0.03), (9.4, 15.8, -0.22, -1.2, 0.06, 0.04), (17.0, 23.2, 0.18, 1.3, -0.05, -0.05),
          (24.6, 29.0, -0.3, 0.2, 0.1, 0.03), (29.8, 37.0, 0.12, 1.4, 0.0, 0.0)]   # (from, to along it, twist, shifted aside, roll, pitch)
LGREAT, WG, DG = 33.0, 3.8, 2.3
for k, (u0, u1, twist, side, roll, pitch) in enumerate(PIECES):
    ca, sa = math.cos(GREAT_DIR), math.sin(GREAT_DIR)
    mid = (u0 + u1) / 2
    ps, pd = GREAT_BASE[0] + ca * mid - sa * side, GREAT_BASE[1] + sa * mid + ca * side
    half = (u1 - u0) / 2
    tap = 1.0 - 0.16 * mid / LGREAT
    w, t = WG * tap / 2, DG * tap
    granite, carve, dark = bmesh.new(), bmesh.new(), bmesh.new()
    prof = [(-w, 0.0), (-w / 3, 0.0), (w / 3, 0.0), (w, 0.0), (w, t / 2), (w, t), (w / 3, t), (-w / 3, t), (-w, t), (-w, t / 2)]
    ends = []
    for end in (-1, 1):                                                # broken ends, jagged where it snapped
        whole = end == 1 and k == len(PIECES) - 1
        ends.append([granite.verts.new((end * half + (0.0 if whole else end * rng.uniform(-0.25, 0.45)), v, zz)) for v, zz in prof])
    add_prism(granite, ends[0], ends[1])
    if k == len(PIECES) - 1:                                           # the rounded head, at the far end
        arc = [(half + w * math.sin(math.pi * q / 20), -w * math.cos(math.pi * q / 20)) for q in range(21)]
        add_prism(granite, [granite.verts.new((u, v, 0.0)) for u, v in arc], [granite.verts.new((u, v, t)) for u, v in arc])
    nst = max(2, int((u1 - u0) / 2.6))
    for i in range(nst + 1):                                           # its storeys lie along it, turned to the sky
        u = -half + 0.6 + i * (2 * half - 1.2) / nst
        lbox(carve, u - 0.2, u + 0.2, -w - 0.06, w + 0.06, t - 0.05, t + 0.12)
        for j in range(int(2 * w / 0.42)):
            ldisc(carve, u, -w + (j + 0.5) * 0.42, t + 0.1, t + 0.26, 0.12, 8)
        if i < nst:
            uc = u + (2 * half - 1.2) / nst / 2
            for vc in (-0.5 * w, 0.5 * w):
                lbox(carve, uc - 0.6, uc + 0.6, vc - 0.38 * w, vc + 0.38 * w, t - 0.05, t + 0.04)
                lbox(dark, uc - 0.5, uc + 0.5, vc - 0.28 * w, vc + 0.28 * w, t - 0.05, t + 0.07)
                lbox(carve, uc - 0.05, uc + 0.05, vc - 0.28 * w, vc + 0.28 * w, t - 0.05, t + 0.1)
    z = (CAP_TOP if k == len(PIECES) - 1 else min(H(ps + dx, pd + dy) for dx in (-3.0, 3.0) for dy in (-2.0, 2.0)) - 0.4)
    yaw = tile_angle(ca, sa) + twist
    for role, bm in (('granite', granite), ('carve', carve), ('dark', dark)):
        merge(role, bm, placed(ps, pd, z, yaw, roll, pitch))
for _ in range(14):                                                    # chips broken off where it smashed
    u = rng.choice((8.9, 16.5, 23.9, 29.4)) + rng.uniform(-1.5, 1.5)
    v = rng.uniform(-4.0, 4.0)
    ps, pd = GREAT_BASE[0] + math.cos(GREAT_DIR) * u - math.sin(GREAT_DIR) * v, GREAT_BASE[1] + math.sin(GREAT_DIR) * u + math.cos(GREAT_DIR) * v
    bm = bmesh.new()
    e = rng.uniform(0.35, 0.8)
    lbox(bm, -e, e, -e * 0.7, e * 0.7, -0.2, e)
    merge('granite', bm, placed(ps, pd, H(ps, pd), rng.uniform(0.0, math.pi), rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)))
bm = bmesh.new()                                                       # the stump of its foot, still in the ground
lbox(bm, -1.0, 1.0, -1.9, 1.9, -0.3, 0.9)
merge('granite', bm, placed(GREAT_BASE[0] - 0.8 * math.cos(GREAT_DIR), GREAT_BASE[1] - 0.8 * math.sin(GREAT_DIR), H(*GREAT_BASE), tile_angle(math.cos(GREAT_DIR), math.sin(GREAT_DIR))))


# ------------------------------------------------------------------ the Tomb of the False Door: its stair down, stone-lined, the false door carved at the foot
def tomb():
    ts, td = TOMB
    yaw = tile_angle(1.0, 0.0)
    walls = bmesh.new()
    for u0, u1, v0, v1 in ((-TOMB_W / 2 - 0.6, -TOMB_W / 2, -TOMB_L / 2 - 0.6, TOMB_L / 2 + 0.6), (TOMB_W / 2, TOMB_W / 2 + 0.6, -TOMB_L / 2 - 0.6, TOMB_L / 2 + 0.6),
                           (-TOMB_W / 2, TOMB_W / 2, TOMB_L / 2, TOMB_L / 2 + 0.6)):
        lbox(walls, u0, u1, v0, v1, -3.2, 0.45)
    merge('wall', walls, placed(ts, td, 0.0, yaw))
    steps = bmesh.new()
    n = 10
    for k in range(n):                                                 # the stair, down from the front edge
        v0 = -TOMB_L / 2 + k * 0.55 * TOMB_L / n
        lbox(steps, -TOMB_W / 2, TOMB_W / 2, v0, v0 + 0.55 * TOMB_L / n + 0.05, -3.2, -0.3 * k - 0.02)
    merge('platform', steps, placed(ts, td, 0.0, yaw))
    carve, door = bmesh.new(), bmesh.new()                             # the false door on the back wall, facing up the stair
    v = TOMB_L / 2 - 0.02
    lbox(carve, -1.5, -1.1, v - 0.25, v, -3.0, -0.3)
    lbox(carve, 1.1, 1.5, v - 0.25, v, -3.0, -0.3)
    lbox(carve, -1.7, 1.7, v - 0.3, v, -0.6, -0.1)
    lbox(door, -1.1, 1.1, v - 0.1, v, -2.95, -0.6)
    for k in range(5):                                                 # the beam ends over it
        u = -1.2 + 0.6 * k
        add_prism(carve, [carve.verts.new((u + 0.1 * math.cos(2 * math.pi * q / 8), v - 0.25, -0.35 + 0.1 * math.sin(2 * math.pi * q / 8))) for q in range(8)],
                  [carve.verts.new((u + 0.1 * math.cos(2 * math.pi * q / 8), v - 0.45, -0.35 + 0.1 * math.sin(2 * math.pi * q / 8))) for q in range(8)])
    merge('carve', carve, placed(ts, td, 0.0, yaw))
    merge('door', door, placed(ts, td, 0.0, yaw))


tomb()


# ------------------------------------------------------------------ the smaller stelae of the park, rough and dressed, of every size, some leaning
def clear_of_all(s, d, r):
    if math.hypot(*xy(s, d)) > PL.reach - 2.0 - r or path_dist(s, d) < 1.8 + r or in_tomb(s, d, 1.5 + r):
        return False
    if any(abs(s - c[0]) < 7.0 + r and abs(d - c[1]) < 6.5 + r for c in (OBELISK, EZANA)):
        return False
    ca, sa = math.cos(GREAT_DIR), math.sin(GREAT_DIR)
    u = (s - GREAT_BASE[0]) * ca + (d - GREAT_BASE[1]) * sa
    v = -(s - GREAT_BASE[0]) * sa + (d - GREAT_BASE[1]) * ca
    if -2.0 < u < 40.0 and abs(v) < 5.5 + r:
        return False
    if math.hypot(s - NEW_CHURCH[0], d - NEW_CHURCH[1]) < 9.0 + r or math.hypot(s - TOWER[0], d - TOWER[1]) < 3.5 + r:
        return False
    if abs(s - OLD_CHURCH[0]) < 10.5 + r and abs(d - OLD_CHURCH[1]) < 8.0 + r:
        return False
    return not (yard(s, d) > -1.0 - r)


def yard(s, d):
    """How far inside the churchyard's wall (negative outside): behind its line and left of its far side."""
    for (as_, ad), (bs, bd) in zip(YARD[:-2], YARD[1:-1]):
        if as_ <= s <= bs:
            return min(d - (ad + (bd - ad) * (s - as_) / (bs - as_)), YARD[-2][0] - s)
    return YARD[-2][0] - s if s > YARD[-2][0] else d - YARD[0][1]


SMALL = []
for _ in range(4000):
    if len(SMALL) >= 54:
        break
    s, d = rng.uniform(-40.0, 40.0), rng.uniform(-40.0, 30.0)
    hgt = rng.choice((1.2, 1.6, 2.0, 2.4, 2.8, 3.4, 4.2, 5.0, 6.5, 8.0)) * rng.uniform(0.85, 1.15)
    wid = 0.5 + 0.13 * hgt * rng.uniform(0.8, 1.25)
    if nz(s * 0.06, d * 0.06, 9.0) < 0.0 or not clear_of_all(s, d, wid) or any(math.hypot(s - p[0], d - p[1]) < 2.2 + 0.4 * (wid + p[3]) for p in SMALL):
        continue
    SMALL.append((s, d, hgt, wid))
for k, (s, d, hgt, wid) in enumerate(SMALL):
    dep = 0.3 + 0.05 * hgt
    bm = bmesh.new()
    if k % 5 == 0:                                                     # a dressed one: squared, its head rounded
        hs = hgt - wid * 0.5
        lbox(bm, -wid / 2, wid / 2, -dep / 2, dep / 2, -0.4, hs)
        arc = [(wid / 2 * math.cos(math.pi * q / 12), hs + wid / 2 * math.sin(math.pi * q / 12)) for q in range(13)]
        add_prism(bm, [bm.verts.new((u, -dep / 2, z)) for u, z in arc], [bm.verts.new((u, dep / 2, z)) for u, z in arc])
        role = 'dressed'
    else:                                                              # a rough one: a slab as it was split, its top broken
        rings, phi = [], rng.uniform(0.0, 2 * math.pi)
        corners = [2 * math.pi * j / 6 + rng.uniform(-0.25, 0.25) for j in range(6)]
        for t in (0.0, 0.25, 0.55, 0.8, 1.0):
            sh = 1.0 - 0.35 * t
            ring = []
            for th in corners:
                zz = -0.4 + (hgt + 0.4) * t
                if t == 1.0:                                           # the top broken off on a slant
                    zz -= (0.5 + 0.5 * math.cos(th - phi)) * 0.45 * wid
                ring.append((math.cos(th) * wid / 2 * sh * rng.uniform(0.88, 1.1), math.sin(th) * dep / 2 * sh * rng.uniform(0.85, 1.15), zz))
            rings.append(ring)
        vs = [[bm.verts.new(p) for p in ring] for ring in rings]
        for a, b in zip(vs, vs[1:]):
            for j in range(6):
                bm.faces.new((a[j], a[(j + 1) % 6], b[(j + 1) % 6], b[j]))
        bm.faces.new(list(reversed(vs[0])))
        bm.faces.new(vs[-1])
        role = 'rough'
    if role == 'rough' and k % 5 == 2 and hgt < 5.5 and path_dist(s, d) > hgt + 1.5 and math.hypot(*xy(s, d)) < PL.reach - hgt - 1.0:
        merge(role, bm, placed(s, d, H(s, d) + dep / 2 - 0.12, tile_angle(1.0, 0.0) + rng.uniform(-1.2, 1.2), 1.5 + rng.uniform(-0.06, 0.06)))
        continue                                                       # one fallen, lying on its face
    lean = rng.uniform(-0.12, 0.12) if rng.random() < 0.45 else rng.uniform(-0.03, 0.03)
    merge(role, bm, placed(s, d, H(s, d), tile_angle(1.0, 0.0) + rng.uniform(-0.35, 0.35), lean, rng.uniform(-0.04, 0.04)))


# ------------------------------------------------------------------ dry grass in tussocks: thick in the drifts, thin on the bare earth
def bare(s, d):
    """Ground the tussocks keep off: paths, flagstones, the tomb, the churches and the stelae's feet."""
    if path_dist(s, d) < 1.9 or in_tomb(s, d, 1.0) or math.hypot(*xy(s, d)) > PL.reach - 1.0:
        return True
    if any(abs(s - c[0]) < hw + 0.5 and abs(d - c[1] + 1.0) < hd + 0.5 for c, hw, hd in PAVED):
        return True
    if math.hypot(s - NEW_CHURCH[0], d - NEW_CHURCH[1]) < 7.5 or math.hypot(s - TOWER[0], d - TOWER[1]) < 2.8:
        return True
    if abs(s - OLD_CHURCH[0]) < 10.0 and abs(d - OLD_CHURCH[1]) < 8.0:
        return True
    return any(math.hypot(s - p[0], d - p[1]) < 0.6 + p[3] for p in SMALL)


def tuft(bm, s, d, h):
    """A tussock: a fountain of narrow blades from one root, arching out."""
    x, y = xy(s, d)
    z = H(s, d) - 0.05
    for j in range(10):
        a = 2.0 * math.pi * j / 10 + rng.uniform(-0.3, 0.3)
        lean, length = rng.uniform(0.15, 0.55), h * rng.uniform(0.7, 1.1)
        ca, sa = math.cos(a), math.sin(a)
        mo, mu = 0.06 + 0.55 * length * math.sin(0.7 * lean), 0.55 * length * math.cos(0.7 * lean)
        to, tu = mo + 0.45 * length * math.sin(1.7 * lean), mu + 0.45 * length * math.cos(1.7 * lean)
        base = [bm.verts.new(PL.p(x + 0.06 * ca - q * 0.06 * sa, y + 0.06 * sa + q * 0.06 * ca, z)) for q in (-1, 1)]
        mid = [bm.verts.new(PL.p(x + mo * ca - q * 0.04 * sa, y + mo * sa + q * 0.04 * ca, z + mu)) for q in (-1, 1)]
        tip = bm.verts.new(PL.p(x + to * ca, y + to * sa, z + tu))
        bm.faces.new((base[0], base[1], mid[1], mid[0]))
        bm.faces.new((mid[0], mid[1], tip))


TUFTS = [bmesh.new(), bmesh.new()]
tufted = 0
for _ in range(70000):
    if tufted >= 3200:
        break
    s, d = rng.uniform(-41.0, 41.0), rng.uniform(-41.0, 41.0)
    if rng.random() > 0.01 + 0.9 * smooth((drift(s, d) + 0.05) / 0.45) or bare(s, d):
        continue
    tufted += 1
    tuft(TUFTS[int(rng.random() < 0.3)], s, d, rng.uniform(0.55, 1.0))
for n, (mat_, bm_t) in enumerate(zip((M['akTuft'], M['akTuft2']), TUFTS)):
    finish(f'akTufts{n}', bm_t, mat_, smooth_all=True)


# ------------------------------------------------------------------ the low stone walls: the front terrace wall with its steps, the churchyard's wall
def wall(points, h, w, gap=None):
    """A dry-stone wall along points (s, d), its top following the ground, broken by a gap."""
    for (as_, ad), (bs, bd) in zip(points, points[1:]):
        n = max(1, int(math.hypot(bs - as_, bd - ad) / 2.0))
        for k in range(n):
            s0, d0 = as_ + (bs - as_) * k / n, ad + (bd - ad) * k / n
            s1, d1 = as_ + (bs - as_) * (k + 1) / n, ad + (bd - ad) * (k + 1) / n
            sm, dm = (s0 + s1) / 2, (d0 + d1) / 2
            if gap and math.hypot(sm - gap[0], dm - gap[1]) < gap[2] or math.hypot(*xy(sm, dm)) > PL.reach - 2.5:
                continue
            zt = max(H(s0, d0 + 0.6), H(s1, d1 + 0.6))
            K.turned_box('wall', *xy(sm, dm), math.hypot(s1 - s0, d1 - d0) + 0.05, w, min(H(s0, d0 - 0.6), H(s1, d1 - 0.6)) - 0.3, zt + h, tile_angle(s1 - s0, d1 - d0))


wall([(s, front_line(s)) for s in range(-40, 41, 2)], 0.5, 0.7, gap=(26.0, front_line(26.0), 2.0))
for k in range(4):                                                     # the steps up through it
    ds = front_line(26.0) - 2.2 + 0.55 * k
    K.turned_box('platform', *xy(26.0, ds), 3.4, 0.6, -0.9, -0.8 + 0.22 * (k + 1), tile_angle(1.0, 0.1))
wall(YARD, 1.3, 0.6, gap=(-20.0, 2.5, 1.8))


# ------------------------------------------------------------------ the Church of St Mary of Zion: the old church of Fasilides, the new church and its bell tower
def old_church():
    cs, cd = OLD_CHURCH
    a = tile_angle(1.0, 0.0)
    L, W, Hw = 18.0, 9.0, 6.5

    def at(u, v):
        return xy(cs + u, cd + v)

    z0 = H(cs, cd - W / 2)
    K.solid('church', [at(u, v) for u, v in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2))], z0 - 0.4, z0 + Hw)
    K.solid('church', [at(u, v) for u, v in ((-L / 2 + 3.0, -W / 2 + 2.0), (L / 2 - 3.0, -W / 2 + 2.0), (L / 2 - 3.0, W / 2 - 2.0), (-L / 2 + 3.0, W / 2 - 2.0))],
            z0 + Hw - 0.1, z0 + Hw + 3.2)
    K.turned_box('trim', *at(0.0, 0.0), L + 0.5, W + 0.5, z0 - 0.4, z0 + 0.5, a)                       # its plinth
    K.turned_box('trim', *at(0.0, 0.0), L + 0.4, W + 0.4, z0 + Hw - 0.5, z0 + Hw - 0.1, a)                # the cornice under the battlements
    K.merlons([at(u, v) for u, v in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2))], z0 + Hw, w=0.8, h=1.0, step=1.6, depth=0.5, role='church')
    K.merlons([at(u, v) for u, v in ((-L / 2 + 3.0, -W / 2 + 2.0), (L / 2 - 3.0, -W / 2 + 2.0), (L / 2 - 3.0, W / 2 - 2.0), (-L / 2 + 3.0, W / 2 - 2.0))],
              z0 + Hw + 3.2, w=0.7, h=0.9, step=1.5, depth=0.45, role='church')
    nx, ny = xy(0.0, -1.0)
    for u in (-7.0, -4.6, 4.6, 7.0):                                   # arched windows down the front, upper ones in the clerestory
        K.window(*at(u, -W / 2), z0 + 2.6, 1.0, 2.0, nx, ny, shape='round', frame='trim', glass='dark', bars=False)
    for u in (-4.0, -1.4, 1.4, 4.0):
        K.window(*at(u, -W / 2 + 2.0), z0 + Hw + 0.6, 0.8, 1.6, nx, ny, shape='round', frame='trim', glass='dark', bars=False, sill=False)
    pw, pd = 7.0, 3.0                                                  # the porch, three arches on piers, battlements on it
    K.solid('church', [at(u, v) for u, v in ((-pw / 2, -W / 2 - pd), (pw / 2, -W / 2 - pd), (pw / 2, -W / 2 + 0.1), (-pw / 2, -W / 2 + 0.1))], z0 - 0.4, z0 + 5.2)
    K.row('dark', *at(-pw / 2, -W / 2 - pd), *at(pw / 2, -W / 2 - pd), 3, z0, 1.6, 3.4, shape='round', depth=0.3)
    K.row('trim', *at(-pw / 2, -W / 2 - pd), *at(pw / 2, -W / 2 - pd), 3, z0 - 0.15, 2.1, 3.85, shape='round', depth=0.2)
    K.merlons([at(u, v) for u, v in ((-pw / 2, -W / 2 - pd), (pw / 2, -W / 2 - pd))], z0 + 5.2, closed=False, w=0.7, h=0.9, step=1.4, depth=0.45, role='church')
    for k in range(3):
        K.turned_box('platform', *at(0.0, -W / 2 - pd - 0.5 - 0.5 * k), pw + 1.0 - 0.6 * k, 1.0, z0 - 0.5, z0 - 0.05 - 0.15 * k, a)
    K.spire(*at(0.0, 0.0), z0 + Hw + 3.2, 0.05, 2.0, M['gold'], sides=6, finial='cross', name='oldCross')


def new_church():
    cs, cd = NEW_CHURCH
    z0 = H(cs, cd)
    x, y = xy(cs, cd)
    lathe('newPlinth', M['akTrim'], [(6.6 * S, -0.4 * S), (6.6 * S, 0.8 * S), (0.0, 0.8 * S)], PL.p(x, y, z0), segs=48)
    K.dome(x, y, z0 + 0.8, 6.0, 5.2, M['akDome'], ribs=12, rib_mat=M['akTrim'], drum=6.5, drum_mat=M['akNew'], cornice_mat=M['akTrim'], drum_windows=10,
           frame='trim', glass='glass', lantern_mat=M['akTrim'], finial='cross', finial_mat=M['gold'], name='newDome')
    ts, td = TOWER
    tz = H(ts, td)
    K.turned_box('new', *xy(ts, td), 3.0, 3.0, tz - 0.4, tz + 17.0, tile_angle(1.0, 0.0))
    for z in (5.5, 11.0, 16.6):
        K.turned_box('trim', *xy(ts, td), 3.4, 3.4, tz + z, tz + z + 0.45, tile_angle(1.0, 0.0))
    for ns, nd in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
        nx, ny = xy(ns, nd)
        K.window(*xy(ts + 1.5 * ns, td + 1.5 * nd), tz + 12.6, 1.0, 2.6, nx, ny, shape='round', frame='trim', glass='dark', bars=False, sill=False)
    bm = bmesh.new()
    arc = [(1.6 * math.cos(math.pi * q / 16), 1.6 * math.sin(math.pi * q / 16)) for q in range(17)]
    add_prism(bm, [bm.verts.new((u, -1.6, z)) for u, z in arc], [bm.verts.new((u, 1.6, z)) for u, z in arc])
    merge('new', bm, placed(ts, td, tz + 17.0, tile_angle(1.0, 0.0)))
    K.spire(*xy(ts, td), tz + 18.5, 0.05, 1.5, M['gold'], sides=6, finial='cross', name='towerCross')


old_church()
new_church()


# ------------------------------------------------------------------ trees in groups: flat-topped acacias, a eucalyptus grove, jacarandas in the churchyard
CROWNS = {'akAcacia': [], 'akEuc': [], 'akJac': [], 'akJacLeaf': []}


def limb(name, mat, p0, p1, r0, r1):
    a, b = PL.p(*xy(p0[0], p0[1]), p0[2]), PL.p(*xy(p1[0], p1[1]), p1[2])
    dv = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r0 * S, radius2=r1 * S, depth=dv.length,
                          matrix=Matrix.Translation((a + b) / 2) @ dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())
    finish(name, bm, mat)


def acacia(k, s, d, h, spread):
    """A flat-topped acacia: a short trunk forking into four limbs that spread to hold a wide flat crown,
    its top level and its edges soft."""
    z = H(s, d)
    fork = (s + rng.uniform(-0.5, 0.5), d + rng.uniform(-0.5, 0.5), z + h * 0.45)
    limb(f'acTrunk{k}', M['akTrunk'], (s, d, z - 0.3), fork, 0.35, 0.25)
    for j in range(4):
        a = 2 * math.pi * j / 4 + rng.uniform(-0.4, 0.4)
        end = (fork[0] + spread * 0.55 * math.cos(a), fork[1] + spread * 0.55 * math.sin(a), z + h * 0.88)
        limb(f'acLimb{k}{j}', M['akTrunk'], fork, end, 0.2, 0.1)
    for _ in range(11):
        a, rr = rng.uniform(0.0, 2 * math.pi), spread * 0.8 * math.sqrt(rng.random())
        CROWNS['akAcacia'].append((PL.p(*xy(fork[0] + rr * math.cos(a), fork[1] + rr * math.sin(a)), z + h + rng.uniform(-0.2, 0.2)),
                                   rng.uniform(1.7, 2.4) * S, 0.34))


def eucalyptus(k, s, d, h):
    """A blue gum: a tall trunk bare to half its height, then a tall narrow crown of soft hanging masses, uneven and open."""
    z = H(s, d)
    lean = (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6))
    limb(f'eucTrunk{k}', M['akEucTrunk'], (s, d, z - 0.3), (s + lean[0], d + lean[1], z + h * 0.85), 0.4, 0.14)
    for j in range(5):
        f = 0.55 + 0.085 * j + rng.uniform(-0.03, 0.03)
        a, off = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.2, 1.0) * (1.2 - 0.6 * (f - 0.5))
        CROWNS['akEuc'].append((PL.p(*xy(s + lean[0] * f + off * math.cos(a), d + lean[1] * f + off * math.sin(a)), z + h * f),
                                rng.uniform(1.8, 2.3) * (1.15 - 0.45 * (f - 0.5)) * S, 1.35))


def jacaranda(k, s, d, h):
    """A jacaranda: a short trunk forking low and a broad rounded crown of violet-blue flower, green beneath."""
    z = H(s, d)
    fork = (s, d, z + h * 0.4)
    limb(f'jacTrunk{k}', M['akTrunk'], (s, d, z - 0.3), fork, 0.35, 0.25)
    for j in range(3):
        a = 2 * math.pi * j / 3 + rng.uniform(-0.4, 0.4)
        limb(f'jacLimb{k}{j}', M['akTrunk'], fork, (s + 2.2 * math.cos(a), d + 2.2 * math.sin(a), z + h * 0.7), 0.18, 0.1)
    for j in range(6):
        a, rr = 2 * math.pi * j / 6 + rng.uniform(-0.3, 0.3), rng.uniform(1.4, 2.0)
        CROWNS['akJac'].append((PL.p(*xy(s + rr * math.cos(a), d + rr * math.sin(a)), z + h * 0.78 + rng.uniform(-0.4, 0.4)), rng.uniform(1.6, 1.9) * S, 0.65))
    CROWNS['akJac'].append((PL.p(*xy(s, d), z + h * 0.9), 2.2 * S, 0.7))
    for _ in range(3):
        a, rr = rng.uniform(0.0, 2 * math.pi), rng.uniform(1.2, 2.0)
        CROWNS['akJacLeaf'].append((PL.p(*xy(s + rr * math.cos(a), d + rr * math.sin(a)), z + h * 0.66), 1.5 * S, 0.5))


for k, (s, d, h, sp) in enumerate(((-28.0, -8.5, 6.0, 3.6), (-23.5, -14.0, 5.2, 3.0), (-31.0, -16.0, 4.8, 2.8),
                                    (33.0, 5.0, 5.6, 3.4), (30.5, 12.5, 5.0, 2.8))):
    acacia(k, s, d, h, sp)
for k, (s, d, h) in enumerate(((6.5, 27.5, 20.0), (11.0, 23.5, 17.0), (15.5, 28.0, 22.0), (19.5, 23.0, 18.5), (25.0, 21.0, 16.0), (10.5, 31.5, 21.0))):
    eucalyptus(k, s, d, h)
for k, (s, d) in enumerate(((-23.0, 16.5), (2.5, 23.0))):
    jacaranda(k, s, d, 7.0)
for name, blobs in CROWNS.items():
    blob_cloud(name + 'Crowns', M[name], blobs, subdivisions=2)


# ------------------------------------------------------------------ the visitors with their guide, and priests in white by the churches
VISITORS = [(26.0, -26.5), (27.6, -18.0), (31.0, -9.0), (27.0, -1.5), (20.0, -0.5), (12.0, -1.5), (5.0, -2.3), (1.0, -2.6), (-3.0, -3.2),
            (-6.0, -3.6), (-13.0, -2.5), (-18.5, 1.0), (23.0, 5.0), (4.0, -9.0), (-3.0, -11.5)]
K.people([(*xy(s, d), H(s, d)) for s, d in VISITORS], PL.people_scale(1.5), seed=2437)


def priest(k, s, d):
    """A priest in white: the figure in a white shirt, a long white robe to the ground and a shawl."""
    sc = PL.people_scale(1.5)
    q = PL.p(*xy(s, d), H(s, d))
    person(f'priest{k}', q.x, q.y, rng.uniform(0.0, 2 * math.pi), 'white', scale=sc, z=q.z)
    cylinder(f'priestRobe{k}', M['akRobe'], 0.0125 * sc, 0.046 * sc, (q.x, q.y, q.z), segs=12, r2=0.0105 * sc)


for k, (s, d) in enumerate(((-12.5, 15.2), (-15.5, 15.8), (-24.5, 2.8))):
    priest(k, s, d)

K.build({'granite': M['akGranite'], 'carve': M['akCarve'], 'door': M['akDoor'], 'dark': M['akDark'], 'platform': M['akPlatform'], 'plate': M['akCarve'],
         'capstone': M['akGranite'], 'rough': M['akRough'], 'dressed': M['akDressed'], 'wall': M['akWall'], 'church': M['akChurch'], 'trim': M['akTrim'],
         'new': M['akNew'], 'glass': M['akGlass']})
render('aksum')
