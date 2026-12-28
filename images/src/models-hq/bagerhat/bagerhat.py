# The Sixty Dome Mosque (Shait Gumbad) of Bagerhat in the high-quality look (hq.py, parts.py), laid out in metres with
# its east front to the viewer and drawn big to fill the tile: Khan Jahan's great mosque of the fifteenth century, 49 by
# 33 metres of red brick. Its walls of coursed brick on a stepped plinth; the eleven doorways of its front (the middle one
# wider and taller, over the wide nave) and seven down its side, each a pointed arch in two orders cut deep through the
# thick wall, dark within, a roll moulding round it, a raised rectangular frame round that and terracotta rosettes in its
# spandrels; a string course, framed panels over the middle doors, a frieze of little blind arches and the curved Bengali
# cornice in corbelled courses, dipping to the corners as a thatched eave does. The roof: seventy low domes on short drums
# with their mouldings and finials, eleven across and seven deep, and down the middle over the nave the seven chauchala
# vaults, curved hut roofs with their ridges, hips and drooping eaves. The four round corner towers, battered and
# tapering, ringed by moulded bands, the stair's little arched lights sunk into them, a cornice at the walls' top, an
# upper stage with deep arched openings and a small dome with its finial. The brick apron round it, the brick path to the
# middle door, the tank before it with its brick kerb and steps down, groups of coconut palms and leafy trees behind and
# beside it, people.
# Run: blender -b --factory-startup -P bagerhat.py -- bagerhat-1024.png 1024 bagerhat.blend [samples]
import math, os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
S = 0.0436
PL = Plan(S, origin=(0.0, 0.0))
K = Kit(PL)


def brick(name, base, mortar, vary, w, h, joint):
    """Coursed brick: ashlar's courses laid on every face, with thin joints."""
    mat = ashlar(name, base, mortar, vary, w, h, S)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.inputs['Mortar Size'].default_value = joint * S
            node.inputs['Color2'].default_value = (0.87, 0.85, 0.83, 1.0)
    return mat


BRICK = cavity(brick('bgBrick', '#b95c3e', '#caa58c', '#a84f35', 0.8, 0.3, 0.06), 0.02, 0.45)
TERRA = cavity(material('bgTerra', '#c56b4b', 0.8, vary='#b5603f', vary_scale=40, bump=0.25, bump_scale=320), 0.015, 0.5)
DOME = cavity(material('bgDome', '#b46b50', 0.85, vary='#a25e46', vary_scale=24, bump=0.25, bump_scale=260), 0.02, 0.5)
ROOF = cavity(material('bgRoof', '#a8937c', 0.9, vary='#9a8570', vary_scale=18, bump=0.2, bump_scale=240), 0.02, 0.55)
SHADE = material('bgShade', '#4f362c', 0.95)
PAVE = brick('bgPave', '#b8735a', '#d3c2ae', '#a9654f', 0.5, 0.25, 0.05)
PALM = material('bgPalm', '#4f8f36', 0.7, vary='#3e7a2b', vary_scale=60, bump=0.25, bump_scale=300)
NUT = material('bgNut', '#7d6b30', 0.7)
LEAVES = [material(f'bgLeaf{k}', c, 0.85, vary=v, vary_scale=40, bump=0.35, bump_scale=120)
          for k, (c, v) in enumerate((('#4a8634', '#3f772c'), ('#57943b', '#4b8533'), ('#3f7a2e', '#356b27')))]
ROLES = {'brick': BRICK, 'terra': TERRA, 'roof': ROOF, 'domeFlat': DOME, 'shade': SHADE, 'pave': PAVE, 'nut': NUT}

# ------------------------------------------------------------------ the plan, in metres (x along the front, y back from it)
HX, HY, WT = 24.4, 16.45, 2.4                    # the walls' half length and half depth outside, their thickness
ZW, DROP = 8.0, 0.75                             # the cornice's top in the middle of a side, and how far it dips to the corners
ZR, Z0 = 6.7, 0.5                                # the flat roof's top; the floor and the doorways' sills
NX, NY, WC = 11, 7, 4.8                          # the bays across and deep; the nave's width
WS = (2 * (HX - WT) - WC) / (NX - 1)
XS, XW = [], []
_x = -(HX - WT)
for _i in range(NX):
    _w = WC if _i == NX // 2 else WS
    XS.append(_x + _w / 2)
    XW.append(_w)
    _x += _w
BY = 2 * (HY - WT) / NY
YS = [-(HY - WT) + BY * (j + 0.5) for j in range(NY)]
SIDES = {'front': (0.0, -1.0, HY, HX), 'left': (-1.0, 0.0, HX, HY), 'back': (0.0, 1.0, HY, HX), 'right': (1.0, 0.0, HX, HY)}
DOOR_S = (2.0, 1.5, Z0 + 2.25)                   # a doorway's outer order, inner order and springing
DOOR_C = (2.8, 2.2, Z0 + 2.8)                    # the middle one's


def ztop(u, half):
    """The cornice's top along a side: highest in the middle, curving down to the corners."""
    return ZW - DROP * (u / half) ** 2


def rel(side, role, d0, d1, prof):
    """A shape on a side's face, (u along it from its middle, z) points, standing from d0 to d1 out of the face."""
    nx, ny, dist, half = SIDES[side]
    K.relief(role, nx * dist, ny * dist, nx, ny, d0, d1, prof)


def parch(w, zs, n=8):
    """A two-centred pointed arch w wide from its left springing at zs over the apex to its right springing."""
    rho, c, top = 0.8 * w, 0.3 * w, math.acos(-0.375)
    left = [(c + rho * math.cos(math.pi + (top - math.pi) * k / n), zs + rho * math.sin(math.pi + (top - math.pi) * k / n)) for k in range(n + 1)]
    return left + [(-u, z) for u, z in reversed(left[:-1])]


def arch_z(w, zs, u):
    """The pointed arch's height at u from its middle (far below when u is outside it)."""
    rho, c, a = 0.8 * w, 0.3 * w, abs(u)
    if a >= w / 2:
        return -1e9
    return zs + math.sqrt(max(0.0, rho * rho - (a + c) ** 2))


def apex(w, zs):
    return zs + 0.7416 * w


def shifted(pts, du, dz=0.0):
    return [(u + du, z + dz) for u, z in pts]


def circle(u, z, r, n=14):
    return [(u + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def ring_frame(side, u0, z0, u1, z1, b, d1, role='terra'):
    """A rectangular frame b wide standing d1 proud, as two L shapes that meet without overlapping."""
    rel(side, role, -0.1, d1, [(u0, z0), (u1, z0), (u1, z0 + b), (u0 + b, z0 + b), (u0 + b, z1), (u0, z1)])
    rel(side, role, -0.1, d1, [(u1, z0 + b), (u1, z1), (u0 + b, z1), (u0 + b, z1 - b), (u1 - b, z1 - b), (u1 - b, z0 + b)])


def rosette(side, u, z, r):
    """A terracotta rosette: its disc and the boss at its heart."""
    rel(side, 'terra', -0.05, 0.12, circle(u, z, r))
    rel(side, 'terra', -0.05, 0.21, circle(u, z, r * 0.42, 10))


# ------------------------------------------------------------------ the walls: coursed brick, each doorway cut through it
def wall(side, doors, u0, u1):
    """A side's wall from u0 to u1: its foot under the sills, then a piece of wall about each doorway with the
    doorway's outer arch cut through it, its top following the curved cornice."""
    nx, ny, dist, half = SIDES[side]
    rel(side, 'brick', -WT, 0.0, quad(u0, -0.2, u1, Z0))
    cuts = [u0] + [(a[0] + b[0]) / 2 for a, b in zip(doors, doors[1:])] + [u1]
    zb = Z0 - 0.05
    for k in range(max(1, len(doors))):
        ua, ub = cuts[k], cuts[k + 1]
        pts = [(ua, zb)]
        if doors:
            uc, wo, wi, zs = doors[k]
            pts += [(uc - wo / 2, zb)] + shifted(parch(wo, zs), uc) + [(uc + wo / 2, zb)]
        pts.append((ub, zb))
        n = max(2, int(math.ceil((ub - ua) / 0.7)) + 1)
        for i in range(n):
            u = ub + (ua - ub) * i / (n - 1)
            pts.append((u, ztop(u, half) - 0.05))
        rel(side, 'brick', -WT, 0.0, pts)


def doorway(side, uc, wo, wi, zs):
    """A doorway in depth: the inner order set back in the outer arch and running on through the wall, the dark
    within; a roll moulding round the arch, the raised frame round it all and a rosette in each spandrel."""
    zb = Z0 - 0.05
    wa = wo + 0.04
    rel(side, 'brick', -WT - 0.02, -0.4, [(uc - wa / 2, zb)] + shifted(parch(wa, zs), uc) + [(uc + wa / 2, zb), (uc + wi / 2, zb)]
        + shifted(list(reversed(parch(wi, zs))), uc) + [(uc - wi / 2, zb)])
    rel(side, 'shade', -WT + 0.1, -WT + 0.35, [(uc - wi / 2 - 0.06, zb)] + shifted(parch(wi + 0.12, zs), uc) + [(uc + wi / 2 + 0.06, zb)])
    wr, wb = wo + 0.34, wo + 0.04                                                    # the roll round the outer arch
    rel(side, 'terra', -0.1, 0.11, [(uc - wr / 2, zb)] + shifted(parch(wr, zs), uc) + [(uc + wr / 2, zb), (uc + wb / 2, zb)]
        + shifted(list(reversed(parch(wb, zs))), uc) + [(uc - wb / 2, zb)])
    fh, zf, b, e = wo / 2 + 0.6, apex(wo, zs) + 0.75, 0.3, 0.12                    # the frame: its border, the bead inside it
    rel(side, 'terra', -0.1, 0.16, [(uc - fh, zb), (uc - fh + b, zb), (uc - fh + b, zf - b), (uc + fh - b, zf - b), (uc + fh - b, zb), (uc + fh, zb),
                                     (uc + fh, zf), (uc - fh, zf)])
    fi, zi = fh - b + 0.02, zf - b + 0.02
    rel(side, 'terra', -0.1, 0.27, [(uc - fi, zb), (uc - fi + e, zb), (uc - fi + e, zi - e), (uc + fi - e, zi - e), (uc + fi - e, zb), (uc + fi, zb),
                                     (uc + fi, zi), (uc - fi, zi)])
    r = 0.34
    while r > 0.12:                                                                  # the largest rosette clear of the roll
        cu, cz = fi - e - 0.06 - r, zi - e - 0.06 - r
        if all(pz - arch_z(wr, zs, pu) > 0.06 for pu, pz in circle(cu, cz, r, 16)):
            break
        r -= 0.02
    for s_ in (-1.0, 1.0):
        rosette(side, uc + s_ * cu, cz, r)
    return fh, zf


def curved(side, role, lo, hi, d0, d1, u0, u1, step=0.7):
    """A course following the curved cornice from u0 to u1, lo to hi below or above its top line."""
    nx, ny, dist, half = SIDES[side]
    n = max(2, int(math.ceil((u1 - u0) / step)) + 1)
    us = [u0 + (u1 - u0) * i / (n - 1) for i in range(n)]
    rel(side, role, d0, d1, [(u, ztop(u, half) + lo) for u in us] + [(u, ztop(u, half) + hi) for u in reversed(us)])


def upper(side, u0, u1, gaps=()):
    """A side's string course (broken by a tall frame: gaps) and under the cornice its frieze of little blind pointed
    arches, each sunk into the terracotta course between a sill course and a course over it."""
    nx, ny, dist, half = SIDES[side]
    cuts = [u0] + [g for gap in gaps for g in gap] + [u1]
    for ua, ub in zip(cuts[::2], cuts[1::2]):
        rel(side, 'terra', -0.1, 0.1, quad(ua, 5.12, ub, 5.42))
        rel(side, 'terra', -0.1, 0.22, quad(ua, 5.19, ub, 5.35))
    curved(side, 'terra', -1.62, -1.5, -0.1, 0.22, u0, u1)
    curved(side, 'terra', -1.06, -0.98, -0.1, 0.2, u0, u1)

    def lo(u):
        return ztop(u, half) - 1.52

    n = int((u1 - u0) / 0.62)
    step = (u1 - u0) / n
    for k in range(n):
        ua, ub = u0 + k * step, u0 + (k + 1) * step
        u = (ua + ub) / 2
        zb = lo(u)
        rel(side, 'terra', -0.1, 0.17, [(ua, lo(ua)), (u - 0.16, zb)] + shifted(parch(0.32, zb + 0.12), u) +
            [(u + 0.16, zb), (ub, lo(ub)), (ub, lo(ub) + 0.48), (ua, lo(ua) + 0.48)])


def panels(side, doors):
    """A framed terracotta panel over each doorway where the wall rises high enough under the cornice."""
    nx, ny, dist, half = SIDES[side]
    for uc, wo, wi, zs in doors:
        hw = 1.1 if wo < 2.5 else 1.5
        z1 = ztop(uc, half) - 1.74
        z0 = z1 - 0.56
        if z0 < 5.52:
            continue
        ring_frame(side, uc - hw, z0, uc + hw, z1, 0.14, 0.14)
        rel(side, 'terra', -0.05, 0.16, [(uc, z0 + 0.12), (uc + 0.32, (z0 + z1) / 2), (uc, z1 - 0.12), (uc - 0.32, (z0 + z1) / 2)])
        for s_ in (-1.0, 1.0):
            rel(side, 'terra', -0.05, 0.15, circle(uc + s_ * (hw - 0.42), (z0 + z1) / 2, 0.13, 10))


def cornice(side):
    """The curved Bengali cornice in four courses, each corbelled out over the one below."""
    nx, ny, dist, half = SIDES[side]
    for lo, hi, d0, d1 in ((-1.02, -0.74, -0.25, 0.27), (-0.75, -0.45, -0.25, 0.39), (-0.46, -0.13, -0.25, 0.52), (-0.14, 0.03, -0.55, 0.6)):
        curved(side, 'terra', lo, hi, d0, d1, -half - 0.3, half + 0.3)


FRONT_DOORS = [(XS[i],) + (DOOR_C if i == NX // 2 else DOOR_S) for i in range(NX)]
LEFT_DOORS = sorted((-y,) + DOOR_S for y in YS)
wall('front', FRONT_DOORS, -HX, HX)
wall('back', [], -HX, HX)
wall('left', LEFT_DOORS, -(HY - WT), HY - WT)
wall('right', [], -(HY - WT), HY - WT)
gap = None
for d in FRONT_DOORS:
    fh, zf = doorway('front', *d)
    if zf > 5.1:
        gap = (d[0] - fh + 0.1, d[0] + fh - 0.1)
for d in LEFT_DOORS:
    doorway('left', *d)
upper('front', -HX + 0.5, HX - 0.5, gaps=(gap,) if gap else ())
upper('left', -HY + 0.5, HY - 0.5)
panels('front', FRONT_DOORS)
panels('left', LEFT_DOORS)
for side in SIDES:
    cornice(side)
for side in ('back', 'right'):
    nx, ny, dist, half = SIDES[side]
    rel(side, 'terra', -0.1, 0.1, quad(-half, 5.12, half, 5.42))
RECT = [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]
K.band('brick', RECT, -0.2, 0.18, 0.5)                                            # the stepped plinth
K.band('brick', RECT, 0.17, 0.36, 0.36)
K.band('terra', RECT, 0.35, 0.53, 0.22)
K.box('roof', -HX + WT - 0.05, -HY + WT - 0.05, HX - WT + 0.05, HY - WT + 0.05, ZR - 0.5, ZR)


# ------------------------------------------------------------------ the roof: seventy domes on their drums, the chauchala vaults down the nave
def revolve(bm, x, y, z, prof, segs, a0=0.0):
    """A solid turned about (x, y) from (r, z) points in metres, closed where r is 0."""
    rings = []
    for r, zz in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(PL.p(x, y, z + zz))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(a0 + 2 * math.pi * k / segs), y + r * math.sin(a0 + 2 * math.pi * k / segs), z + zz))
                          for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(segs):
                bm.faces.new((a[0], b[(k + 1) % segs], b[k]))
        elif len(b) == 1:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[0]))
        else:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))


def finial(z, k=1.0):
    """A dome's finial as (r, z) points from where it rises out of the dome: a collar, a neck, a ball, a spike."""
    return [(0.2 * k, z), (0.1 * k, z + 0.07 * k), (0.07 * k, z + 0.17 * k), (0.13 * k, z + 0.24 * k), (0.15 * k, z + 0.32 * k),
            (0.12 * k, z + 0.41 * k), (0.05 * k, z + 0.46 * k), (0.045 * k, z + 0.6 * k), (0.0, z + 0.76 * k)]


def dome_prof(r, rise, z, k=1.0):
    """A low dome from its springing at z up to its finial."""
    pts = [(0.0, z)]
    for i in range(13):
        t = math.radians(82.0 * i / 12)
        pts.append((r * math.cos(t), z + rise * math.sin(t)))
    return pts + finial(z + rise * math.sin(math.radians(82.0)) + 0.02, k)


RINGS, DOMES, CHALA = bmesh.new(), bmesh.new(), bmesh.new()
for i in range(NX):
    for j in range(NY):
        if i == NX // 2:
            continue
        x, y = XS[i], YS[j]
        revolve(RINGS, x, y, ZR, [(0.0, -0.05), (1.74, -0.05), (1.74, 0.42), (1.83, 0.46), (1.83, 0.56), (1.66, 0.6), (0.0, 0.6)], 28)
        revolve(DOMES, x, y, ZR, dome_prof(1.62, 1.42, 0.58, 1.45), 28)


def chauchala(cx, cy, W, D, R, H, z0, droop=0.45, rdroop=0.45, NT=12, NU=8):
    """A chauchala vault: four curved slopes bulging like a thatched hut's, its eaves drooping to the corners, the
    short ridge across the nave arching up in its middle; a roll along the ridge, down each hip and round the eaves."""
    def point(t, e, u):
        hx, hy = W / 2 - (W / 2 - R / 2) * t, max(0.06, D / 2 * (1 - t))
        x, y = ((u * hx, -hy), (hx, u * hy), (-u * hx, hy), (-hx, -u * hy))[e]
        z = z0 + H * (1 - (1 - t) ** 1.7) - droop * (1 - t) ** 1.5 * u * u - rdroop * t * t * min(1.0, (x / (R / 2)) ** 2)
        return x, y, z

    ts = [0.97 * i / NT for i in range(NT + 1)]
    rings = [[CHALA.verts.new(PL.p(cx + q[0], cy + q[1], q[2])) for q in (point(t, e, -1 + 2 * j / NU) for e in range(4) for j in range(NU))] for t in ts]
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            CHALA.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        for k in range(0, n, NU):                                                    # the hips stay crisp between the smooth slopes
            CHALA.edges.get((a[k], b[k])).smooth = False
    CHALA.faces.new(rings[-1])
    bm = K.bm('domeFlat')                                                            # the eave's thickness and its underside
    eave = [point(0.0, e, -1 + 2 * j / NU) for e in range(4) for j in range(NU)]
    top = [bm.verts.new(PL.p(cx + x, cy + y, z)) for x, y, z in eave]
    low = [bm.verts.new(PL.p(cx + x * 0.97, cy + y * 0.97, z - 0.2)) for x, y, z in eave]
    for k in range(n):
        bm.faces.new((top[(k + 1) % n], top[k], low[k], low[(k + 1) % n]))
    bm.faces.new(list(reversed(low)))
    K.box('domeFlat', cx - W / 2 + 0.35, cy - D / 2 + 0.35, cx + W / 2 - 0.35, cy + D / 2 - 0.35, ZR - 0.05, z0 + 0.05)
    tube(f'chalaRidge{cy:.0f}', DOME, [PL.p(cx + x, cy, z0 + H - rdroop * min(1.0, (x / (R / 2)) ** 2) + 0.05) for x in
                                     (R / 2 * (-1 + 2 * k / 8) for k in range(9))], 0.19 * S)
    for e in range(4):
        tube(f'chalaHip{cy:.0f}{e}', DOME, [PL.p(cx + q[0], cy + q[1], q[2] + 0.04) for q in (point(t, e, -1.0) for t in [k / 10 for k in range(11)])], 0.13 * S)
    tube(f'chalaEave{cy:.0f}', DOME, [PL.p(cx + x, cy + y, z) for x, y, z in eave + eave[:1]], 0.12 * S)


for j in range(NY):
    chauchala(XS[NX // 2], YS[j], XW[NX // 2] - 0.55, BY - 0.6, 1.5, 2.1, ZR + 0.62)


# ------------------------------------------------------------------ the corner towers
def tr(z):
    """The tower's battered shaft: its radius at height z."""
    return 2.5 - 0.04 * z


def tband(zb, big):
    r = tr(zb)
    if big:
        return [(r, zb - 0.36), (r + 0.11, zb - 0.36), (r + 0.11, zb - 0.24), (r + 0.24, zb - 0.2), (r + 0.24, zb - 0.02), (r + 0.13, zb + 0.02),
                (r + 0.13, zb + 0.14), (r + 0.26, zb + 0.18), (r + 0.26, zb + 0.34), (r, zb + 0.38)]
    return [(r, zb - 0.15), (r + 0.1, zb - 0.15), (r + 0.1, zb - 0.06), (r + 0.19, zb - 0.02), (r + 0.19, zb + 0.08), (r + 0.1, zb + 0.15), (r, zb + 0.15)]


r6 = tr(6.0)
TOWER = [(0.0, -0.2), (2.78, -0.2), (2.78, 0.2), (2.66, 0.22), (2.66, 0.53), (tr(0.53), 0.53)]
TOWER += tband(1.75, False) + tband(3.1, True) + tband(4.5, False)
TOWER += [(r6, 6.0), (r6 + 0.14, 6.0), (r6 + 0.14, 6.28), (r6 + 0.3, 6.32), (r6 + 0.3, 6.6), (r6 + 0.46, 6.64), (r6 + 0.46, 6.95), (r6 + 0.6, 7.0),
          (r6 + 0.6, 7.3), (2.12, 7.3), (2.03, 9.55), (2.17, 9.55), (2.17, 9.72), (2.31, 9.76), (2.31, 9.96), (2.43, 10.0), (2.43, 10.16), (0.0, 10.16)]
DRUM = [(0.0, 10.1), (1.84, 10.1), (1.84, 10.38), (1.92, 10.42), (1.92, 10.52), (0.0, 10.52)]
TOWERS, CUPOLAS, CUT = bmesh.new(), bmesh.new(), bmesh.new()


def light(cx, cy, a, r, z0, w, zs, top, half, depth, sill=False):
    """An arched opening sunk `depth` into a tower at bearing a (the pocket cut from the tower below), the dark at its
    back, a raised frame round it (and a sill)."""
    x, y, c, s_ = cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a)
    w2 = w + 0.08
    hole = [(-w2 / 2, z0 - 0.02)] + parch(w2, zs) + [(w2 / 2, z0 - 0.02)]
    add_prism(CUT, [CUT.verts.new(PL.p(x - s_ * u + c * 0.8, y + c * u + s_ * 0.8, z)) for u, z in hole],
              [CUT.verts.new(PL.p(x - s_ * u - c * depth, y + c * u - s_ * depth, z)) for u, z in hole])
    K.relief('shade', x, y, c, s_, -depth - 0.12, -depth + 0.05, [(-w2 / 2 - 0.04, z0 - 0.06)] + parch(w2 + 0.08, zs) + [(w2 / 2 + 0.04, z0 - 0.06)])
    K.relief('terra', x, y, c, s_, -0.18, 0.13, [(-half, z0), (-w / 2, z0)] + parch(w, zs) + [(w / 2, z0), (half, z0), (half, top), (-half, top)])
    if sill:
        K.relief('terra', x, y, c, s_, -0.2, 0.22, quad(-half - 0.06, z0 - 0.12, half + 0.06, z0 + 0.04))


for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy, diag = sx * HX, sy * HY, math.atan2(sy, sx)
        revolve(TOWERS, cx, cy, 0.0, TOWER, 48)
        revolve(TOWERS, cx, cy, 0.0, DRUM, 40)
        revolve(CUPOLAS, cx, cy, 0.0, dome_prof(1.78, 1.5, 10.5, 1.6), 40)
        for k in range(4):                                                           # the upper stage's openings
            light(cx, cy, diag + k * math.pi / 2, 2.07, 7.62, 0.72, 8.55, 9.42, 0.56, 0.75, sill=True)
        for da, z0, zs in ((-0.6, 2.0, 2.2), (0.55, 3.58, 3.78), (0.0, 4.9, 5.1)):  # the stair's lights up the shaft
            light(cx, cy, diag + da, tr(zs), z0, 0.4, zs, zs + 0.44, 0.33, 0.5)

# ------------------------------------------------------------------ the brick apron, the path, the tank
AP = 2.6
for poly in ([(-HX - AP, -HY - AP), (HX + AP, -HY - AP), (HX + AP, -HY + 0.2), (-HX - AP, -HY + 0.2)],
             [(-HX - AP, HY - 0.2), (HX + AP, HY - 0.2), (HX + AP, HY + AP), (-HX - AP, HY + AP)],
             [(-HX - AP, -HY + 0.2), (-HX + 0.2, -HY + 0.2), (-HX + 0.2, HY - 0.2), (-HX - AP, HY - 0.2)],
             [(HX - 0.2, -HY + 0.2), (HX + AP, -HY + 0.2), (HX + AP, HY - 0.2), (HX - 0.2, HY - 0.2)]):
    slab('apron', PAVE, [PL.xy(x, y) for x, y in poly], G - 0.003, G + 0.0008, margin=0.006, ground=False)
slab('path', PAVE, [PL.xy(x, y) for x, y in ((-1.9, -40.0), (1.9, -40.0), (1.9, -HY - AP), (-1.9, -HY - AP))], G - 0.003, G + 0.0008,
     margin=0.006, ground=False)
TX0, TY0, TX1, TY1 = -15.0, -27.6, -5.6, -21.4
slab('tank', M['water'], [PL.xy(x, y) for x, y in ((TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1))], G - 0.003, G + 0.0015, margin=0.006, ground=False)
for (x0, y0, x1, y1) in ((TX0 - 0.7, TY0 - 0.7, TX1 + 0.7, TY0), (TX0 - 0.7, TY1, TX1 + 0.7, TY1 + 0.7), (TX0 - 0.7, TY0, TX0, TY1), (TX1, TY0, TX1 + 0.7, TY1)):
    K.box('brick', x0, y0, x1, y1, -0.1, 0.45)
for (x0, y0, x1, y1) in ((TX0 - 0.78, TY0 - 0.78, TX1 + 0.78, TY0 - 0.5), (TX0 - 0.78, TY1 + 0.5, TX1 + 0.78, TY1 + 0.78)):
    K.box('terra', x0, y0, x1, y1, 0.3, 0.55)                                       # the kerb's coping
for j in range(4):                                                                  # the ghat: steps down into the water from the path's side
    K.box('pave', TX1 - (j + 1) * 0.65, -25.9, TX1 + 0.05 - j * 0.65, -23.1, -0.1, 0.38 - j * 0.09)


# ------------------------------------------------------------------ coconut palms and leafy trees in groups, behind and beside the mosque
PALMS = bmesh.new()
CROWNS = [[] for _ in LEAVES]


def frond(tx, ty, tz, a, e0, length, ns=12):
    """A palm frond: a folded ribbon arching out and drooping, its edges notched into leaflets."""
    ca, sa = math.cos(a), math.sin(a)
    lat = Vector((-sa, ca, 0.0))
    p = Vector((tx, ty, tz))
    rows = []
    for i in range(ns + 1):
        s = i / ns
        el = e0 - (e0 + math.radians(58.0)) * s ** 1.4
        d = Vector((ca * math.cos(el), sa * math.cos(el), math.sin(el)))
        up = d.cross(lat)
        w = 0.05 + 0.85 * math.sin(math.pi * min(1.0, s * 1.06)) ** 0.8 * (1.0 if i % 2 == 0 else 0.74)
        rows.append([PALMS.verts.new(PL.p(*(p + lat * w / 2 - up * 0.22 * w))), PALMS.verts.new(PL.p(*(p + up * 0.05))),
                     PALMS.verts.new(PL.p(*(p - lat * w / 2 - up * 0.22 * w)))])
        p = p + d * (length / ns)
    for r0, r1 in zip(rows, rows[1:]):
        PALMS.faces.new((r0[0], r0[1], r1[1], r1[0]))
        PALMS.faces.new((r0[1], r0[2], r1[2], r1[1]))


def coconut(x, y, h, lean_a, seed, lean=0.07):
    """A coconut palm: its slender trunk curving up as it leans, a crown of arching fronds, a bunch of nuts."""
    lr = random.Random(seed)
    pts = []
    for k in range(9):
        t = k / 8
        off = lean * h * t ** 1.6
        pts.append((x + off * math.cos(lean_a), y + off * math.sin(lean_a), h * t))
    tube(f'palmTrunk{seed}', M['trunk'], [PL.p(*q) for q in pts], 0.22 * S)
    tx, ty, tz = pts[-1]
    for k in range(13):
        a = 2 * math.pi * k / 13 + lr.uniform(-0.15, 0.15)
        e0 = math.radians(lr.uniform(38.0, 62.0) if k % 2 == 0 else lr.uniform(4.0, 24.0))
        frond(tx, ty, tz + 0.1, a, e0, lr.uniform(3.4, 4.1))
    frond(tx, ty, tz + 0.1, lr.uniform(0.0, 6.28), math.radians(80.0), 1.6, ns=6)
    for k in range(5):
        b = 2 * math.pi * k / 5 + lr.uniform(-0.3, 0.3)
        K.blob('nut', tx + 0.32 * math.cos(b), ty + 0.32 * math.sin(b), tz - 0.32, 0.17)


def leafy(x, y, h, r, seed):
    """A leafy tree (a mango, a jackfruit): its trunk and a lumpy crown of soft blobs."""
    lr = random.Random(seed)
    tube(f'treeTrunk{seed}', M['trunk'], [PL.p(x, y, 0.0), PL.p(x + 0.15, y, h * 0.35), PL.p(x + 0.1, y + 0.1, h * 0.6)], 0.28 * S)
    tone = lr.randrange(3)
    CROWNS[tone].append((PL.p(x, y, h - r * 0.85), r * 0.9 * S, 0.8))
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.4, 0.4)
        o = lr.uniform(0.45, 0.7) * r
        CROWNS[(tone + k % 2) % 3].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), h - r * lr.uniform(1.05, 1.4)), r * lr.uniform(0.5, 0.68) * S,
                                           lr.uniform(0.7, 0.85)))


for k, (x, y, h, la) in enumerate(((-14.5, 22.6, 11.6, 2.0), (-12.0, 24.8, 12.8, 1.4), (-9.6, 22.2, 10.6, 0.6), (-11.8, 21.0, 9.6, -2.6),
                                   (6.0, 23.2, 12.2, 1.9), (8.6, 25.4, 11.2, 1.0), (11.2, 22.6, 12.6, 0.2), (8.2, 21.1, 10.0, -1.4),
                                   (28.6, -3.6, 10.8, -0.3), (29.2, 1.0, 12.2, 0.4), (27.9, 5.2, 10.2, 0.9))):
    coconut(x, y, h, la, 1459 + k)
for k, (x, y, h, r) in enumerate(((-3.0, 24.6, 10.2, 3.2), (-20.0, 20.8, 9.4, 3.0), (17.0, 22.4, 9.8, 3.2), (1.2, 28.2, 9.0, 2.8),
                                  (-6.2, 28.4, 8.6, 2.6), (27.2, 10.6, 8.4, 2.6))):
    leafy(x, y, h, r, 3100 + k)
SHRUBS = ((-29.6, -8.0), (-30.4, -4.6), (-29.0, 6.5), (-28.2, 10.0), (-19.5, -23.6), (-22.0, -20.6),
          (12.0, -27.6), (14.4, -25.8), (17.0, -25.0), (20.4, -22.4), (8.6, -29.0))
for k, (x, y) in enumerate(SHRUBS):                                                # low shrubs in groups, no higher than a person
    lr = random.Random(5200 + k)
    for m in range(3):
        CROWNS[(m + k) % 3].append((PL.p(x + lr.uniform(-0.9, 0.9), y + lr.uniform(-0.9, 0.9), 0.5), lr.uniform(0.55, 0.9) * S, 0.75))

# ------------------------------------------------------------------ people on the path, at the tank's steps, along the front and the side
K.people([(0.8, -22.0), (-0.7, -26.5), (0.6, -31.0), (-4.4, -23.6), (-4.0, -25.4), (-8.2, -18.0), (9.8, -18.2), (15.6, -17.9),
          (-25.9, -6.0), (-25.8, 3.5)], PL.people_scale(1.5), seed=1459)

K.build(ROLES, 'bg')
finish('bgDomeRings', RINGS, DOME, smooth_sides=True)
finish('bgDomes', DOMES, DOME, smooth_all=True)
finish('bgChala', CHALA, DOME, smooth_all=True)
towers = finish('bgTowers', TOWERS, BRICK, smooth_sides=True)
cutter = finish('bgCut', CUT, BRICK, smooth_sides=False)
cut = towers.modifiers.new('pockets', 'BOOLEAN')                                    # sink the towers' openings into them
cut.operation, cut.object = 'DIFFERENCE', cutter
bpy.context.view_layer.update()
cut_mesh = bpy.data.meshes.new_from_object(towers.evaluated_get(bpy.context.evaluated_depsgraph_get()))
towers.modifiers.remove(cut)
towers.data = cut_mesh
bpy.data.objects.remove(cutter)
finish('bgCupolas', CUPOLAS, DOME, smooth_all=True)
finish('bgPalms', PALMS, PALM, smooth_all=True)
for k, blobs in enumerate(CROWNS):
    if blobs:
        blob_cloud(f'bgCrowns{k}', LEAVES[k], blobs, subdivisions=2)
render('bagerhat')
