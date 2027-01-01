# Historic Centre of Olinda (Brazil) in the high-quality look (hq.py, parts.py), laid out in metres: the old town
# climbing its hill in terraces. On the top, the Alto da Se, the white cathedral (Igreja da Se) on its paved square:
# its baroque front in two orders of stone pilasters with their bases, capitals and entablatures, the portal in its
# arched orders between pilasters under a broken pediment with scrolls and a cartouche, recessed choir windows in
# stone frames with ears, hoods and a balcony, the main cornice, and the curved gable with real volutes, its coping,
# the oculus and urns and the cross; the two towers with stone piers, their belfries open on every side with arched
# openings, balustrades and bells, under bell-shaped caps laid in tile courses with hip rolls, urns at the corners,
# finials and crosses; the nave and chancel under ribbed tile roofs. A broad stair runs down from the square.
# Round the hill the town's terraced rows of houses packed close along cobbled streets, with steep cobbled
# ladeiras running down between them: every house painted its own strong colour, white corner pilasters, plinth,
# string course and eave cornice; every window and door a real recess in the wall with its frame, sill and hood,
# shutters, glazing bars, panelled doors with fanlights set back in it; wooden balconies on brackets with their
# balusters; roofs of channel tiles (capa e canal) with ridges and eaves. Mango trees as grouped crowns, coconut and
# imperial palms, people. The ground is one piece with the base (ground_tile), coming down to the turf at the rim.
# Run: blender -b --factory-startup -P historic-centre-of-olinda.py -- historic-centre-of-olinda-1024.png 1024 historic-centre-of-olinda.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
S = 1.494 / 46.0                                      # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
REACH = PL.reach
TURN = math.radians(-12.0)                            # the scene turned on the tile at the end
_ca = math.atan2(-math.cos(math.radians(32.0)), -math.sin(math.radians(32.0))) - TURN
CAMX, CAMY = math.cos(_ca), math.sin(_ca)             # towards the camera, in the plan
EL = math.radians(24.0)
rng = random.Random(2411)


def seen(nx, ny):
    return nx * CAMX + ny * CAMY > 0.06


def scr(x, y, z):
    """A point's place in the picture (across, up) and its nearness to the camera."""
    f = x * CAMX + y * CAMY
    return x * -CAMY + y * CAMX, z * math.cos(EL) - f * math.sin(EL), f * math.cos(EL) + z * math.sin(EL)


# ------------------------------------------------------------------ materials
def lime(name, base, vary):
    return cavity(material(name, base, 0.88, vary=vary, vary_scale=1.0 / (2.5 * S), bump=0.1, bump_scale=1.0 / (0.25 * S)), 0.01, 0.55)


def stone(name, base, vary, rough=0.8, bump=0.18):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (1.5 * S), bump=bump, bump_scale=1.0 / (0.2 * S)), 0.01, 0.5)


def tiles(name, base, vary):
    m = material(name, base, 0.74, vary=vary, vary_scale=1.0 / (2.0 * S), bump=0.12, bump_scale=1.0 / (0.2 * S))
    return cavity(banded(m, 'Z', 0.314 / (0.2 * S), strength=0.3), 0.008, 0.6)


def louvred(name, base, vary):
    return cavity(banded(material(name, base, 0.62, vary=vary, vary_scale=1.0 / (2.0 * S)), 'Z', 0.314 / (0.09 * S), strength=0.4), 0.006, 0.6)


def wood(name, base, vary):
    return cavity(material(name, base, 0.62, vary=vary, vary_scale=1.0 / (0.8 * S), bump=0.08, bump_scale=1.0 / (0.1 * S)), 0.006, 0.6)


WALLS = [('#f1c24f', '#e6b544'), ('#ea8c3c', '#de8033'), ('#5a96cf', '#4e8ac3'), ('#72b380', '#66a774'), ('#e78ea3', '#db8297'),
         ('#a88bca', '#9c7fbe'), ('#4cb2a8', '#42a69c'), ('#f4f0e5', '#e9e4d7'), ('#9fd0ea', '#93c4de'), ('#d9a95d', '#cd9d52'),
         ('#e9d36a', '#ddc65e')]
WHITE_WALL = 7
SHUTS = [('#2f6a4f', '#295f46'), ('#2f5f96', '#29558a'), ('#6e4a2c', '#634127'), ('#2d7d78', '#27716c')]
DOORS = [('#5e3b22', '#51321d'), ('#2d5d44', '#27523c'), ('#2e5585', '#284b76')]
BALCS = [('#6a4529', '#5d3c23'), ('#2e5e44', '#28533c'), ('#f1eee6', '#e6e2d8')]
ROOFS = [('#b8613d', '#a85738'), ('#a95a3c', '#9a5036'), ('#c2724a', '#b26642'), ('#9e5236', '#8f4a31'), ('#b56b45', '#a6603e')]
MATS = {
    'trim': lime('olTrim', '#f8f6f0', '#eeebe3'),
    'trimB': lime('olTrimB', '#3d70ad', '#3667a0'),
    'trimY': lime('olTrimY', '#e0ae45', '#d4a23b'),
    'glass': material('olGlass', '#3c4d5b', 0.4, vary='#46596a', vary_scale=1.0 / (1.5 * S)),
    'sash': material('olSash', '#f2efe8', 0.6),
    'step': stone('olStep', '#b9b2a3', '#aaa293'),
    'cWhite': lime('olChurch', '#f4f1e9', '#e9e5db'),
    'cStone': stone('olChurchStone', '#bab19d', '#aaa18c'),
    'cTile': tiles('olChurchTile', '#ad5c3b', '#9d5335'),
    'cap': tiles('olCap', '#b4643f', '#a35a39'),
    'cDoor': wood('olChurchDoor', '#5b3a22', '#4b301c'),
    'iron': material('olIron', '#3f3a35', 0.5, metallic=0.45),
    'frond': material('olFrond', '#4f8a35', 0.75, vary='#3f7a2c', vary_scale=1.0 / (1.0 * S)),
    'frondI': material('olFrondI', '#46813a', 0.75, vary='#3a7030', vary_scale=1.0 / (1.0 * S)),
    'coco': material('olCoco', '#8b7a3a', 0.7),
}
for k, (c, v) in enumerate(WALLS):
    MATS[f'w{k}'] = lime(f'olWall{k}', c, v)
for k, (c, v) in enumerate(SHUTS):
    MATS[f'shut{k}'] = louvred(f'olShutter{k}', c, v)
for k, (c, v) in enumerate(DOORS):
    MATS[f'door{k}'] = wood(f'olDoor{k}', c, v)
for k, (c, v) in enumerate(BALCS):
    MATS[f'balc{k}'] = wood(f'olBalcony{k}', c, v)
for k, (c, v) in enumerate(ROOFS):
    MATS[f'tile{k}'] = tiles(f'olTiles{k}', c, v)
PALM_TRUNK = cavity(banded(material('olPalmTrunk', '#8c7d66', 0.85, vary='#7a6c57', vary_scale=1.0 / (0.8 * S)), 'Z', 0.314 / (0.35 * S), strength=0.3), 0.01, 0.6)
IMP_TRUNK = material('olImperialTrunk', '#bdb7a8', 0.75, vary='#aea899', vary_scale=1.0 / (1.0 * S))
SHAFT = material('olCrownshaft', '#7fa24f', 0.6)
LEAVES = [material(f'olMango{k}', c, 0.85, vary=v, vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.3 * S))
          for k, (c, v) in enumerate((('#2f6b33', '#285d2c'), ('#3a7a3a', '#316c32'), ('#467f36', '#3d712f')))]
GM = [material('olGarden', '#6f9b45', 0.92, vary='#628f3c', vary_scale=1.0 / (4.0 * S), bump=0.3, bump_scale=1.0 / (0.4 * S)),
      cavity(material('olCobble', '#a2998a', 0.9, vary='#8c8373', vary_scale=1.0 / (0.5 * S), bump=0.55, bump_scale=1.0 / (0.13 * S)), 0.01, 0.6),
      cavity(material('olRetaining', '#b3a58c', 0.9, vary='#9a8c74', vary_scale=1.0 / (0.7 * S), bump=0.6, bump_scale=1.0 / (0.25 * S)), 0.015, 0.55),
      material('olSquare', '#d6cdbb', 0.8, vary='#c9bfac', vary_scale=1.0 / (1.2 * S), bump=0.2, bump_scale=1.0 / (0.3 * S))]
GARDEN, COBBLE, WALLST, PAVE = range(4)

# ------------------------------------------------------------------ the hill: an octagon of terraces round the Alto da Se
C = (0.0, 15.0)
SIDE_A = [-90.0, -45.0, 0.0, 45.0, 90.0, 135.0, 180.0, 225.0]
SIDE_E = [0.0, 0.0, 0.0, 3.0, 3.0, 3.0, 0.0, 0.0]       # the plateau reaches further back
SIDE_N = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in SIDE_A]
HOUSE_J = (0, 1, 6, 7)                                # the sides lined with houses
R0, D, ST = 16.0, 7.6, 2.9                            # the plateau's reach, a house's depth, a street's width
P = D + ST
ROWS = [R0 + k * P for k in range(4)]                 # each row of houses' back line
LEV = [15.1, 11.4, 7.7, 4.0, 0.3]                      # the plateau, then each row and the street in front of it
LADEIRAS = [-22.5, -67.5, -112.5, -157.5]
LAD_U = [(math.cos(math.radians(b)), math.sin(math.radians(b))) for b in LADEIRAS]
WL = 4.0
T225, C225 = math.tan(math.radians(22.5)), math.cos(math.radians(22.5))
RAMP = [(R0, LEV[0])] + [(ROWS[k] + D + ST / 2, LEV[k + 1]) for k in range(4)]
Z = LEV[0]


def rho_of(x, y):
    dx, dy = x - C[0], y - C[1]
    best, bj = -1e9, 0
    for j in range(8):
        v = dx * SIDE_N[j][0] + dy * SIDE_N[j][1] - SIDE_E[j]
        if v > best:
            best, bj = v, j
    return best, bj


def terrace(r):
    z = LEV[0]
    for k in range(4):
        z += (LEV[k + 1] - LEV[k]) * sst(ROWS[k] + 0.3, ROWS[k] + 1.1, r)
    return z


def ramp(r):
    if r <= RAMP[0][0]:
        return RAMP[0][1]
    for (a, za), (b, zb) in zip(RAMP, RAMP[1:]):
        if r <= b:
            return za + (zb - za) * (r - a) / (b - a)
    return RAMP[-1][1]


def lad(x, y):
    """The nearest ladeira: the distance from its middle line, and how far down it the point lies (as a terrace reach)."""
    dx, dy = x - C[0], y - C[1]
    best, rs = 1e9, 0.0
    for cb, sb in LAD_U:
        s = dx * cb + dy * sb
        if s * C225 < R0 - 0.6:
            continue
        d = abs(-dx * sb + dy * cb)
        if d < best:
            best, rs = d, s * C225
    return best, rs


def hm(x, y):
    """The ground in metres above the turf."""
    r = math.hypot(x, y)
    rho, j = rho_of(x, y)
    z = ramp(rho) if (j == 0 and rho < ROWS[0] + D + ST / 2) else terrace(rho)
    dl, rs = lad(x, y)
    if dl < WL / 2 + 0.7:
        z += (ramp(rs) - z) * (1.0 - sst(WL / 2, WL / 2 + 0.7, dl))
    w = 2.6 + 0.75 * z                                 # higher ground comes down over a wider band inside the rim
    return z * (1.0 - sst(REACH - 1.2 - w, REACH - 1.2, r))


def H(x, y):
    return hm(x / S, y / S) * S


def pick(z, nzl, x, y):
    mx, my = x / S, y / S
    if math.hypot(mx, my) > REACH - 1.6:
        return GARDEN
    if nzl < 0.72:
        return WALLST
    rho, j = rho_of(mx, my)
    if rho < R0 + 0.25:
        return PAVE
    if lad(mx, my)[0] < WL / 2 + 0.3:
        return COBBLE
    if j == 0 and rho < ROWS[0] + D + ST / 2 and abs(mx - C[0]) < 4.4:
        return COBBLE
    if street_band(mx, my, rho, j, -0.2, 0.25):
        return COBBLE
    return GARDEN


def street_band(x, y, rho, j, a, b):
    """Whether a point lies on the street in front of a run of houses (a row with no houses has none)."""
    if j not in HOUSE_J:
        return False
    u = (x - C[0]) * -SIDE_N[j][1] + (y - C[1]) * SIDE_N[j][0]
    for k in range(4):
        if ROWS[k] + D + a < rho < ROWS[k] + P + b:
            run = RUNS.get((j, k))
            if run and run[0] < u < run[1]:
                return True
    return False




# ------------------------------------------------------------------ walls with real openings
def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def head_pts(uc, w, h1, shape, n=10):
    """An opening's head from its left spring (uc - w/2, h1) over to its right."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'round':
        return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    rise = 0.22 * w                                   # a segmental arch
    rr = (hw * hw + rise * rise) / (2 * rise)
    a0 = math.asin(hw / rr)
    return [(uc + rr * math.sin(-a0 + 2 * a0 * k / n), h1 + rise - rr + rr * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]


def lines(o):
    uc, w, h0, h1, shape = o[:5]
    return [(uc - w / 2, h0), (uc + w / 2, h0)], head_pts(uc, w, h1, shape)


def top_of(o):
    return max(z for _, z in lines(o)[1])


def outline(o, grow=0.0):
    uc, w, h0, h1, shape = o[:5]
    lo, up = lines((uc, w + 2 * grow, h0 - grow, h1 + (grow if shape == 'rect' else 0.0), shape))
    return tidy(lo + up[::-1])


def band_shape(uc, wo, wi, z0, h1, shape, up_o=0.0, up_i=0.0):
    """The U-shaped band between two openings of one shape (a frame, an arch's order), open at its foot."""
    outer = head_pts(uc, wo, h1 + up_o, shape)
    inner = head_pts(uc, wi, h1 + up_i, shape)
    return tidy([(uc - wo / 2, z0)] + outer + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + inner[::-1] + [(uc - wi / 2, z0)])


def oval(uc, zc, ru, rz, n=20):
    return [(uc + ru * math.cos(2 * math.pi * k / n), zc + rz * math.sin(2 * math.pi * k / n)) for k in range(n)]


def frame(x, y, nx, ny, o, bw, proud, role, sill=True, zbot=None):
    """An opening's surround standing proud of the wall, its inner edge a hair outside the reveal, and its sill."""
    uc, w, h0, h1, shape = o[:5]
    z0 = h0 if zbot is None else zbot
    up = {'rect': bw, 'round': 0.0}.get(shape, bw * 0.6)
    K.relief(role, x, y, nx, ny, -0.05, proud, band_shape(uc, w + 2 * bw, w + 0.02, z0, h1, shape, up, 0.01 if shape == 'rect' else 0.0))
    if sill:
        K.relief(role, x, y, nx, ny, -0.05, proud + 0.12, rect(uc - w / 2 - bw - 0.08, h0 - 0.15, uc + w / 2 + bw + 0.08, h0 + 0.02))


def spiral(role, x, y, nx, ny, uc, zc, r0, turns, width, d0, d1, a0=0.0, sense=1.0):
    """A volute: a band rolled up in a spiral, standing out from the wall, its eye in the middle."""
    n = int(22 * turns)
    out, inn = [], []
    for i in range(n + 1):
        f = i / n
        a = a0 + sense * 2 * math.pi * turns * f
        rr = r0 * (1.0 - 0.7 * f)
        ww = width * (1.0 - 0.45 * f)
        out.append((uc + rr * math.cos(a), zc + rr * math.sin(a)))
        inn.append((uc + (rr - ww) * math.cos(a), zc + (rr - ww) * math.sin(a)))
    for i in range(n):
        K.relief(role, x, y, nx, ny, d0, d1, [out[i], out[i + 1], inn[i + 1], inn[i]])
    K.relief(role, x, y, nx, ny, d0, d1 + 0.07, oval(uc, zc, r0 * 0.2, r0 * 0.2, 12))


def glazing(R, bk, a, b, h0, h1, uc, half, sh):
    """Glazing bars in a window (one leaf of it shuttered when half)."""
    aa = a
    if half:
        R(sh, bk - 0.02, bk + 0.1, rect(a - 0.02, h0 - 0.02, uc - 0.03, h1))
        aa = uc
    m = (aa + b) / 2
    R('sash', bk - 0.01, bk + 0.08, rect(m - 0.035, h0 - 0.02, m + 0.035, h1 + 0.02))
    for f in (1.0 / 3.0, 2.0 / 3.0):
        zz = h0 + (h1 - h0) * f
        R('sash', bk - 0.01, bk + 0.065, rect(aa - 0.02, zz - 0.03, b + 0.02, zz + 0.03))


def hood(R, fr, uc, w, top, proud):
    R(fr, -0.05, proud + 0.22, rect(uc - w / 2 - 0.36, top + 0.2, uc + w / 2 + 0.36, top + 0.38))
    R(fr, -0.05, proud + 0.1, rect(uc - w / 2 - 0.22, top + 0.1, uc + w / 2 + 0.22, top + 0.22))


def balcony(x, y, nx, ny, ua, ub, zf, role, dp=0.72):
    """A wooden balcony: its floor on carved brackets, a handrail and bottom rail with balusters, returning to the wall."""
    R = lambda d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    R(-0.05, dp + 0.04, rect(ua - 0.04, zf - 0.17, ub + 0.04, zf - 0.03))
    bra = [ua + 0.18, ub - 0.18] + ([(ua + ub) / 2] if ub - ua > 2.4 else [])
    for uu in bra:
        K.side_prism(role, *at(x, y, nx, ny, uu), nx, ny, 0.12, [(-0.05, zf - 0.15), (dp - 0.06, zf - 0.15), (dp - 0.16, zf - 0.32),
                                                                  (0.3, zf - 0.47), (-0.05, zf - 0.58)])
    lo_u, hi_u = ua + 0.03, ub - 0.03
    R(dp - 0.07, dp + 0.02, rect(lo_u, zf + 0.86, hi_u, zf + 0.97))
    R(dp - 0.05, dp, rect(lo_u, zf - 0.05, hi_u, zf + 0.06))
    n = max(2, int((hi_u - lo_u) / 0.15))
    for k in range(1, n):
        uu = lo_u + (hi_u - lo_u) * k / n
        R(dp - 0.045, dp - 0.005, rect(uu - 0.022, zf + 0.04, uu + 0.022, zf + 0.9))
    for uu in (lo_u, hi_u):
        R(dp - 0.08, dp + 0.03, rect(uu - 0.05, zf - 0.05, uu + 0.05, zf + 1.02))
        K.side_prism(role, *at(x, y, nx, ny, uu), nx, ny, 0.07, [(0.0, zf + 0.87), (dp - 0.06, zf + 0.87), (dp - 0.06, zf + 0.96), (0.0, zf + 0.96)])
        for dd in (0.17, 0.34, 0.51):
            R(dd - 0.02, dd + 0.02, rect(uu - 0.022, zf - 0.04, uu + 0.022, zf + 0.9))


def fill(x, y, nx, ny, t, o):
    """What stands in an opening, set back in it, and its surround on the wall."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    a, b = uc - w / 2, uc + w / 2
    bk = -t
    top = top_of(o)
    fr = opt.get('frame', 'trim')
    sh = opt.get('shutter', 'shut0')
    if kind in ('shut', 'win', 'half'):
        frame(x, y, nx, ny, o, 0.16, 0.08, fr, sill=True)
        R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        if kind == 'shut':
            R(sh, bk - 0.02, bk + 0.1, rect(a - 0.02, h0 - 0.02, uc - 0.03, h1))
            R(sh, bk - 0.02, bk + 0.1, rect(uc + 0.03, h0 - 0.02, b + 0.02, h1))
        else:
            glazing(R, bk, a, b, h0, h1, uc, kind == 'half', sh)
        if kind == 'win':                             # inner shutters folded back into the reveal
            R(sh, bk + 0.04, -0.12, rect(a - 0.02, h0 + 0.03, a + 0.05, h1 - 0.03))
            R(sh, bk + 0.04, -0.12, rect(b - 0.05, h0 + 0.03, b + 0.02, h1 - 0.03))
        if shape != 'rect':
            R('sash', bk - 0.02, bk + 0.08, rect(a - 0.02, h1 - 0.04, b + 0.02, h1 + 0.04))
        if opt.get('hood'):
            hood(R, fr, uc, w + 0.32, top + (0.16 if shape == 'rect' else 0.1), 0.08)
    elif kind == 'balc':
        frame(x, y, nx, ny, o, 0.15, 0.08, fr, sill=False)
        R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        if opt.get('louvred'):
            R(sh, bk - 0.02, bk + 0.1, rect(a - 0.02, h0 - 0.02, uc - 0.03, h1))
            R(sh, bk - 0.02, bk + 0.1, rect(uc + 0.03, h0 - 0.02, b + 0.02, h1))
        else:
            R(sh, bk - 0.02, bk + 0.1, rect(a - 0.02, h0 - 0.02, b + 0.02, h0 + 0.95))
            R('sash', bk - 0.01, bk + 0.12, rect(uc - 0.04, h0 + 0.9, uc + 0.04, h1 + 0.02))
            R('sash', bk - 0.01, bk + 0.075, rect(a - 0.02, (h0 + h1) / 2 + 0.45, b + 0.02, (h0 + h1) / 2 + 0.51))
        if shape != 'rect':
            R('sash', bk - 0.02, bk + 0.08, rect(a - 0.02, h1 - 0.04, b + 0.02, h1 + 0.04))
        if opt.get('hood'):
            hood(R, fr, uc, w + 0.3, top + 0.1, 0.08)
        if opt.get('bal'):
            balcony(x, y, nx, ny, opt['bal'][0], opt['bal'][1], h0, opt.get('wood', 'balc0'))
    elif kind == 'door':
        frame(x, y, nx, ny, o, 0.2, 0.1, fr, sill=False, zbot=h0 - 0.1)
        dm = opt.get('door', 'door0')
        R(dm, bk - 0.03, bk + 0.05, outline(o, 0.02))
        hh = h1 - h0
        for s in (-1, 1):
            u0_, u1_ = sorted((uc + s * 0.08, uc + s * (w / 2 - 0.1)))
            R(dm, bk - 0.02, bk + 0.11, rect(u0_, h0 + 0.18, u1_, h0 + 0.42 * hh))
            R(dm, bk - 0.02, bk + 0.11, rect(u0_, h0 + 0.52 * hh, u1_, h1 - 0.16))
        if shape != 'rect':                           # a fanlight in the head
            fan = [(a + 0.02, h1)] + head_pts(uc, w - 0.04, h1, shape)[1:-1] + [(b - 0.02, h1)]
            R('glass', bk + 0.04, bk + 0.07, fan)
            R('sash', bk + 0.03, bk + 0.1, rect(uc - 0.03, h1, uc + 0.03, top + 0.02))
            R(dm, bk - 0.02, bk + 0.12, rect(a - 0.02, h1 - 0.08, b + 0.02, h1 + 0.03))
        R('step', bk - 0.05, 0.32, rect(a - 0.14, h0 - 0.3, b + 0.14, h0 + 0.03))
    elif kind == 'cwin':
        fr = opt.get('frame', 'cStone')
        bal = opt.get('balcony')
        frame(x, y, nx, ny, o, 0.26, 0.16, fr, sill=not bal)
        for s in (-1, 1):                             # the frame's ears
            e0, e1 = sorted((uc + s * (w / 2 + 0.2), uc + s * (w / 2 + 0.42)))
            R(fr, -0.05, 0.14, rect(e0, h1 - 0.32, e1, h1 + 0.06))
        R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        glazing(R, bk, a, b, h0, h1, uc, False, 'cDoor')
        if shape != 'rect':
            R('sash', bk - 0.02, bk + 0.08, rect(a - 0.02, h1 - 0.04, b + 0.02, h1 + 0.04))
        if opt.get('hood'):
            hood(R, fr, uc, w + 0.5, top + 0.18, 0.16)
        if bal:
            R(fr, -0.05, 0.66, rect(a - 0.55, h0 - 0.3, b + 0.55, h0 - 0.04))
            R(fr, -0.05, 0.5, rect(a - 0.45, h0 - 0.5, b + 0.45, h0 - 0.28))
            R('iron', 0.54, 0.6, rect(a - 0.5, h0 + 0.84, b + 0.5, h0 + 0.92))
            n = int((w + 1.0) / 0.2)
            for k in range(n + 1):
                uu = a - 0.48 + (w + 0.96) * k / n
                R('iron', 0.55, 0.59, rect(uu - 0.02, h0 - 0.06, uu + 0.02, h0 + 0.88))
            for uu in (a - 0.48, b + 0.48):
                K.side_prism('iron', *at(x, y, nx, ny, uu), nx, ny, 0.05, [(0.0, h0 + 0.83), (0.58, h0 + 0.83), (0.58, h0 + 0.91), (0.0, h0 + 0.91)])
    elif kind == 'cdoor':
        frame(x, y, nx, ny, o, 0.3, 0.16, 'cStone', sill=False, zbot=h0 - 0.1)
        R('cDoor', bk - 0.03, bk + 0.05, outline(o, 0.02))
        for s in (-1, 1):
            u0_, u1_ = sorted((uc + s * 0.1, uc + s * (w / 2 - 0.12)))
            R('cDoor', bk - 0.02, bk + 0.12, rect(u0_, h0 + 0.25, u1_, h0 + 1.3))
            R('cDoor', bk - 0.02, bk + 0.12, rect(u0_, h0 + 1.5, u1_, h1 - 0.15))
        R('cStone', -0.05, 0.4, rect(uc - w / 2 - 0.4, top + 0.25, uc + w / 2 + 0.4, top + 0.5))
        R('step', bk - 0.05, 0.4, rect(a - 0.2, h0 - 0.3, b + 0.2, h0 + 0.03))
    elif kind == 'bell':
        frame(x, y, nx, ny, o, 0.24, 0.14, 'cStone', sill=True)
        for u_ in (a, b):                             # imposts at the springing
            R('cStone', -t - 0.03, 0.2, rect(u_ - 0.3, h1 - 0.24, u_ + 0.3, h1 + 0.02))
        R('cStone', bk + 0.1, -0.06, rect(a - 0.02, h0 + 0.74, b + 0.02, h0 + 0.88))
        n = 6
        for k in range(n):
            uu = a + w * (k + 0.5) / n
            R('cStone', bk + 0.14, -0.1, rect(uu - 0.06, h0 + 0.02, uu + 0.06, h0 + 0.76))
    elif kind == 'portal':
        portal(x, y, nx, ny, t, o)


def portal(x, y, nx, ny, t, o):
    """The cathedral's doorway: panelled doors under an arch in two orders, a keystone, pilasters on pedestals,
    the entablature, a broken pediment with its scrolls, and a cartouche with a cross."""
    uc, w, h0, h1, shape = o[:5]
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    bk = -t
    a, b = uc - w / 2, uc + w / 2
    top = top_of(o)
    R('cDoor', bk - 0.03, bk + 0.05, outline(o, 0.02))
    for s in (-1, 1):
        u0_, u1_ = sorted((uc + s * 0.1, uc + s * (w / 2 - 0.15)))
        for z0_, z1_ in ((h0 + 0.25, h0 + 1.45), (h0 + 1.65, h0 + 2.75), (h0 + 2.95, h1 - 0.2)):
            R('cDoor', bk - 0.02, bk + 0.13, rect(u0_, z0_, u1_, z1_))
    R('cStone', bk - 0.03, bk + 0.16, rect(a - 0.02, h1 - 0.12, b + 0.02, h1 + 0.06))
    for k in range(5):                                # the fanlight's radiating bars
        ang = math.pi * (k + 1) / 6
        ca, sa = math.cos(ang), math.sin(ang)
        r0, r1 = 0.2, w / 2 - 0.05
        R('cStone', bk + 0.04, bk + 0.12, [(uc + r0 * ca - 0.03 * sa, h1 + 0.06 + r0 * sa + 0.03 * ca), (uc + r1 * ca - 0.03 * sa, h1 + r1 * sa + 0.03 * ca),
                                           (uc + r1 * ca + 0.03 * sa, h1 + r1 * sa - 0.03 * ca), (uc + r0 * ca + 0.03 * sa, h1 + 0.06 + r0 * sa - 0.03 * ca)])
    R('cStone', -0.05, 0.24, band_shape(uc, w + 0.7, w + 0.02, h0 - 0.1, h1, shape))
    R('cStone', -0.05, 0.12, band_shape(uc, w + 1.2, w + 0.64, h0 - 0.1, h1, shape))
    R('cStone', -0.05, 0.36, [(uc - 0.22, top - 0.05), (uc + 0.22, top - 0.05), (uc + 0.3, top + 0.55), (uc - 0.3, top + 0.55)])
    for s in (-1, 1):
        u = uc + s * (w / 2 + 1.0)
        R('cStone', -0.05, 0.3, rect(u - 0.26, h0 + 0.6, u + 0.26, top + 0.2))
        R('cStone', -0.05, 0.38, rect(u - 0.34, h0 - 0.3, u + 0.34, h0 + 0.7))
        R('cStone', -0.05, 0.4, rect(u - 0.36, top, u + 0.36, top + 0.32))
    e0 = top + 0.32
    R('cStone', -0.05, 0.36, rect(uc - w / 2 - 1.36, e0 - 0.02, uc + w / 2 + 1.36, e0 + 0.3))
    R('cStone', -0.05, 0.55, rect(uc - w / 2 - 1.48, e0 + 0.3, uc + w / 2 + 1.48, e0 + 0.5))
    for s in (-1, 1):
        uo, ui = uc + s * (w / 2 + 1.42), uc + s * 0.8
        R('cStone', -0.05, 0.42, [(uo, e0 + 0.48), (ui, e0 + 0.48), (ui, e0 + 1.0), (uo, e0 + 0.7)])
        spiral('cStone', x, y, nx, ny, ui + s * 0.05, e0 + 1.02, 0.3, 1.2, 0.12, -0.05, 0.5, a0=math.pi / 2 + (0.6 if s < 0 else -0.6),
               sense=-s)
    R('cStone', -0.05, 0.3, oval(uc, e0 + 0.98, 0.5, 0.52))
    R('cStone', -0.05, 0.4, rect(uc - 0.06, e0 + 0.65, uc + 0.06, e0 + 1.32))
    R('cStone', -0.05, 0.4, rect(uc - 0.24, e0 + 1.04, uc + 0.24, e0 + 1.14))
    R('cStone', bk - 0.05, 0.62, rect(a - 0.4, h0 - 0.32, b + 0.4, h0 + 0.03))


def wall(role, x, y, nx, ny, lo, hi, zb, zt, t, ops):
    """A wall's face from u = lo to hi and zb to zt, a skin t thick in front of the wall's core, pierced right
    through by its openings, stacked in columns: the core shows at the back of each, the reveals between."""
    d0 = -t - 0.05

    def piece(poly):
        poly = tidy(poly)
        if len(poly) >= 3 and abs(area(poly)) > 1e-4:
            K.relief(role, x, y, nx, ny, d0, 0.0, poly)
    cols = {}
    for o in ops:
        cols.setdefault(round(o[0], 2), []).append(o)
    cur = lo
    for uc in sorted(cols):
        col = sorted(cols[uc], key=lambda o: o[2])
        hw = max(o[1] for o in col) / 2 + 0.03
        A, B = max(uc - hw, lo), min(uc + hw, hi)
        if A > cur + 1e-4:
            piece(rect(cur, zb, A, zt))
        prev = [(A, zb), (B, zb)]
        for o in col:
            lower, upper = lines(o)
            piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, lower[-1][1])] + lower[::-1] + [(A, lower[0][1])])
            if lower[0][0] > A + 1e-4:
                piece(rect(A, lower[0][1], lower[0][0], upper[0][1]))
            if lower[-1][0] < B - 1e-4:
                piece(rect(lower[-1][0], lower[-1][1], B, upper[-1][1]))
            prev = upper
        piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, zt), (A, zt)])
        cur = B
    if hi > cur + 1e-4:
        piece(rect(cur, zb, hi, zt))
    for o in ops:
        fill(x, y, nx, ny, t, o)


def face_of(x0, y0, x1, y1, side):
    return {'S': ((x0 + x1) / 2, y0, 0.0, -1.0, x1 - x0), 'N': ((x0 + x1) / 2, y1, 0.0, 1.0, x1 - x0),
            'W': (x0, (y0 + y1) / 2, -1.0, 0.0, y1 - y0), 'E': (x1, (y0 + y1) / 2, 1.0, 0.0, y1 - y0)}[side]


def skin_range(side, L, skinned, t):
    lo, hi = -L / 2, L / 2
    if side == 'W':
        if 'S' in skinned:
            hi -= t + 0.05
        if 'N' in skinned:
            lo += t + 0.05
    elif side == 'E':
        if 'S' in skinned:
            lo += t + 0.05
        if 'N' in skinned:
            hi -= t + 0.05
    return lo, hi


def block(role, x0, y0, x1, y1, zb, zt, t, sides, ranges=None, core=True):
    """A block of masonry whose skinned sides ({side: openings}) are real walls t thick, pierced by their openings."""
    ins = {s: (t if s in sides else 0.003) for s in 'SWNE'}
    if core:
        K.box(role, x0 + ins['W'], y0 + ins['S'], x1 - ins['E'], y1 - ins['N'], zb, zt - 0.03)
    for s, ops in sides.items():
        fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, s)
        lo, hi = (ranges or {}).get(s, skin_range(s, L, sides, t))
        wall(role, fx, fy, nx, ny, lo, hi, zb, zt, t, ops)


# ------------------------------------------------------------------ solids in a turned frame, roofs of channel tiles
def lp(F, u, v, z):
    ox, oy, tx, ty, nx, ny = F
    return PL.p(ox + u * tx + v * nx, oy + u * ty + v * ny, z)


def solid_local(role, F, a_pts, b_pts):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(lp(F, *p)) for p in a_pts], [bm.verts.new(lp(F, *p)) for p in b_pts])


def loft(role, rings):
    """Closed rings of (x, y, z) points joined into one solid, capped at both ends."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(rings[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def beam(role, a, b, w, h):
    """A bar of w x h from a to b (plan metres with z), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    v = B - A
    side = v.cross(Vector((0, 0, 1)))
    if side.length < 1e-9:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(v).normalized()
    sw, sh = side * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(A + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)], [bm.verts.new(B + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)])


RIB = [(0.11, -0.05)] + [(0.11 * math.cos(math.pi * k / 6), 0.11 * math.sin(math.pi * k / 6)) for k in range(7)] + [(-0.11, -0.05)]


def gable_roof(F, u0, u1, hd, ze, pitch, role, wall_role, ovf=0.55, ovb=0.45, ovg0=0.15, ovg1=0.15, th=0.2):
    """A pitched roof over a wall line hd either side of the frame's middle, its ridge along u: two slabs of tiles
    with the channel tiles' rolls (capa e canal) running down each seen slope, their ends over the eaves, a ridge of
    round tiles, and the gable ends' walls under it. Returns the ridge's height."""
    tp = math.tan(math.radians(pitch))
    sp, cp = math.sin(math.radians(pitch)), math.cos(math.radians(pitch))
    zr = ze + hd * tp
    ua, ub = u0 - ovg0, u1 + ovg1
    ox, oy, tx, ty, nx, ny = F
    for sgn, ov in ((1.0, ovf), (-1.0, ovb)):
        ve = sgn * (hd + ov)
        zee = zr - (hd + ov) * tp
        top = [(ua, 0.0, zr), (ub, 0.0, zr), (ub, ve, zee), (ua, ve, zee)]
        solid_local(role, F, top, [(u, v, z - th) for u, v, z in top])
        if sgn * sp * (nx * CAMX + ny * CAMY) * math.cos(EL) + cp * math.sin(EL) < 0.02:
            continue                                  # a slope the camera never sees gets no rolls
        nr = max(2, int((ub - ua - 0.16) / 0.42))
        for i in range(nr):
            uu = ua + 0.08 + (ub - ua - 0.16) * (i + 0.5) / nr
            ends = []
            for vv in (ve + sgn * 0.06, sgn * 0.12):
                zz = zr - abs(vv) * tp
                ends.append([(uu + du, vv + sgn * h * sp, zz + h * cp) for du, h in RIB])
            solid_local(role, F, ends[0], ends[1])
    prof = [(0.24, zr - 0.08)] + [(0.2 * math.cos(math.pi * k / 8), zr + 0.03 + 0.2 * math.sin(math.pi * k / 8)) for k in range(9)] + [(-0.24, zr - 0.08)]
    solid_local(role, F, [(ua - 0.04, v, z) for v, z in prof], [(ub + 0.04, v, z) for v, z in prof])
    tri = [(-hd, ze - 0.12), (hd, ze - 0.12), (0.0, zr - 0.04)]
    solid_local(wall_role, F, [(u0 + 0.02, v, z) for v, z in tri], [(u0 + 0.3, v, z) for v, z in tri])
    solid_local(wall_role, F, [(u1 - 0.3, v, z) for v, z in tri], [(u1 - 0.02, v, z) for v, z in tri])
    return zr


# ------------------------------------------------------------------ the cathedral on the Alto da Se
YF = 5.5                                              # the frontispiece's face
FX = 6.8
TY0, TY1 = 6.0, 11.75                                 # the towers
URNS = []


def urn(x, y, z, s=1.0):
    K.box('cStone', x - 0.42 * s, y - 0.42 * s, x + 0.42 * s, y + 0.42 * s, z - 0.05, z + 0.36 * s)
    prof = [(0.36, 0.0), (0.36, 0.18), (0.24, 0.26), (0.18, 0.4), (0.32, 0.62), (0.36, 0.82), (0.27, 1.02), (0.12, 1.12), (0.15, 1.22),
            (0.09, 1.38), (0.0, 1.55)]
    lathe(f'urn{len(URNS)}', MATS['cStone'], [(a * s * S, b * s * S) for a, b in prof], PL.p(x, y, z + 0.36 * s), segs=20, smooth=True)
    URNS.append((x, y))


def bell(x, y, z, r):
    prof = [(0.0, 1.05), (0.4, 1.0), (0.55, 0.75), (0.62, 0.3), (0.95, 0.0), (0.9, -0.05), (0.0, -0.05)]
    lathe(f'bell{len(URNS)}_{x:.1f}', M['bronze'], [(a * r * S, b * r * S) for a, b in prof], PL.p(x, y, z), segs=18, smooth=True)


def pilaster(x, y, nx, ny, u, w, z0, z1, proud=0.3, role='cStone'):
    """A flat pilaster with its base and capital."""
    R = lambda d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    R(-0.05, proud, rect(u - w / 2, z0 + 0.3, u + w / 2, z1 - 0.3))
    R(-0.05, proud + 0.1, rect(u - w / 2 - 0.1, z0, u + w / 2 + 0.1, z0 + 0.42))
    R(-0.05, proud + 0.12, rect(u - w / 2 - 0.12, z1 - 0.4, u + w / 2 + 0.12, z1))


def corner_pier(cx, cy, sx, sy, z0, z1, role='cStone'):
    """A square pier wrapped round a tower's corner, standing out on both faces, with its base and capital."""
    x0, x1 = sorted((cx - sx * 0.7, cx + sx * 0.3))
    y0, y1 = sorted((cy - sy * 0.7, cy + sy * 0.3))
    K.box(role, x0, y0, x1, y1, z0 + 0.2, z1 - 0.2)
    K.box(role, x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, z0 - 0.05, z0 + 0.42)
    K.box(role, x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, z1 - 0.4, z1)


def entab(x, y, nx, ny, lo, hi, z, role='cStone', big=False):
    """An entablature across a face: architrave, frieze and cornice stepping out."""
    R = lambda d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    if big:
        R(-0.05, 0.42, rect(lo, z, hi, z + 0.35))
        R(-0.05, 0.62, rect(lo - 0.1, z + 0.35, hi + 0.1, z + 0.7))
        R(-0.05, 0.85, rect(lo - 0.2, z + 0.7, hi + 0.2, z + 1.0))
    else:
        R(-0.05, 0.36, rect(lo, z, hi, z + 0.34))
        R(-0.05, 0.3, rect(lo, z + 0.34, hi, z + 0.6))
        R(-0.05, 0.55, rect(lo - 0.1, z + 0.6, hi + 0.1, z + 0.92))


# the frontispiece: its face pierced by the portal and the windows, two orders of pilasters, the gable with volutes
FRONT_OPS = [(0.0, 2.6, Z + 0.32, Z + 4.32, 'round', 'portal'),
             (0.0, 1.6, Z + 8.95, Z + 10.95, 'seg', 'cwin', {'hood': True, 'balcony': True}),
             (-4.85, 1.2, Z + 2.3, Z + 4.2, 'seg', 'cwin'), (4.85, 1.2, Z + 2.3, Z + 4.2, 'seg', 'cwin'),
             (-4.85, 1.3, Z + 8.95, Z + 10.95, 'seg', 'cwin', {'hood': True}), (4.85, 1.3, Z + 8.95, Z + 10.95, 'seg', 'cwin', {'hood': True})]
K.box('cWhite', -FX, YF + 0.7, FX, 7.2, Z - 0.6, Z + 13.37)
wall('cWhite', 0.0, YF, 0.0, -1.0, -FX, FX, Z - 0.6, Z + 13.4, 0.7, FRONT_OPS)
for lo_, hi_ in ((-FX, -1.95), (1.95, FX)):
    K.relief('cStone', 0.0, YF, 0.0, -1.0, -0.05, 0.22, rect(lo_, Z - 0.6, hi_, Z + 0.85))
for u, w in ((-6.35, 0.8), (-3.2, 0.7), (3.2, 0.7), (6.35, 0.8)):
    pilaster(0.0, YF, 0.0, -1.0, u, w, Z + 0.85, Z + 7.4)
    pilaster(0.0, YF, 0.0, -1.0, u, w, Z + 8.28, Z + 12.42)
entab(0.0, YF, 0.0, -1.0, -6.9, 6.9, Z + 7.38)
entab(0.0, YF, 0.0, -1.0, -7.0, 7.0, Z + 12.4, big=True)
ZC = Z + 13.4                                         # the gable's foot


def gable_half():
    """The right half of the gable's outline from its outer foot up to the top in the middle, (u, z above ZC)."""
    pts = [(4.7 + 1.8 * math.cos(math.pi / 2 * i / 8), 1.9 * math.sin(math.pi / 2 * i / 8)) for i in range(9)]
    pts += [(4.7 - 2.0 * math.sin(math.pi / 2 * i / 8), 4.5 - 2.6 * math.cos(math.pi / 2 * i / 8)) for i in range(1, 9)]
    pts += [(2.7, 4.95), (2.95, 4.95), (2.95, 5.25), (2.4, 5.25)]
    pts += [(2.4 * math.cos(math.pi / 2 * i / 8), 5.25 + 0.85 * math.sin(math.pi / 2 * i / 8)) for i in range(1, 9)]
    return pts


GH = gable_half()
OC_Z, OC_R = 3.0, 0.78                                # the oculus
for s in (-1, 1):
    half = [(s * u, ZC + z) for u, z in GH]
    notch = [(s * OC_R * math.sin(math.pi * i / 14), ZC + OC_Z + OC_R * math.cos(math.pi * i / 14)) for i in range(15)]
    poly = [(0.0, ZC - 0.05), (s * 6.5, ZC - 0.05)] + half + notch
    K.relief('cWhite', 0.0, YF, 0.0, -1.0, -0.4, 0.0, tidy(poly))
K.relief('cWhite', 0.0, YF, 0.0, -1.0, -1.0, -0.38, tidy([(-6.5, ZC - 0.05), (6.5, ZC - 0.05)] + [(u, ZC + z) for u, z in GH] +
                                                       [(-u, ZC + z) for u, z in reversed(GH)]))
for s in (-1, 1):                                     # the coping along the outline, and a moulding inside it
    pts = [(s * u, ZC + z) for u, z in GH]
    nrm = []
    for i in range(len(pts)):
        p0, p1 = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        du, dz = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(du, dz)
        nrm.append((s * dz / L, -s * du / L))
    for i in range(len(pts) - 1):
        (a0, b0), (a1, b1) = pts[i], pts[i + 1]
        (n0u, n0z), (n1u, n1z) = nrm[i], nrm[i + 1]
        K.relief('cStone', 0.0, YF, 0.0, -1.0, -1.05, 0.3, [(a0 - n0u * 0.05, b0 - n0z * 0.05), (a1 - n1u * 0.05, b1 - n1z * 0.05),
                                                            (a1 + n1u * 0.34, b1 + n1z * 0.34), (a0 + n0u * 0.34, b0 + n0z * 0.34)])
        if b0 > ZC + 0.9 and b1 > ZC + 0.9:
            K.relief('cStone', 0.0, YF, 0.0, -1.0, -0.05, 0.12, [(a0 - n0u * 0.5, b0 - n0z * 0.5), (a1 - n1u * 0.5, b1 - n1z * 0.5),
                                                                 (a1 - n1u * 0.64, b1 - n1z * 0.64), (a0 - n0u * 0.64, b0 - n0z * 0.64)])
    spiral('cStone', 0.0, YF, 0.0, -1.0, s * 5.45, ZC + 0.95, 0.92, 1.3, 0.3, -0.05, 0.5, a0=(-0.3 if s > 0 else math.pi + 0.3), sense=s)
    spiral('cStone', 0.0, YF, 0.0, -1.0, s * 3.0, ZC + 4.62, 0.42, 1.2, 0.15, -0.05, 0.45, a0=(0.2 if s > 0 else math.pi - 0.2), sense=s)
for k in range(28):                                   # the oculus: its stone ring, glass and bars
    a0, a1 = 2 * math.pi * k / 28, 2 * math.pi * (k + 1) / 28
    for r0, r1, d0, d1 in ((OC_R + 0.02, OC_R + 0.3, -0.05, 0.22), (OC_R - 0.12, OC_R + 0.03, -0.4, -0.05)):
        K.relief('cStone', 0.0, YF, 0.0, -1.0, d0, d1, [(r1 * math.cos(a0), ZC + OC_Z + r1 * math.sin(a0)), (r1 * math.cos(a1), ZC + OC_Z + r1 * math.sin(a1)),
                                                        (r0 * math.cos(a1), ZC + OC_Z + r0 * math.sin(a1)), (r0 * math.cos(a0), ZC + OC_Z + r0 * math.sin(a0))])
K.relief('glass', 0.0, YF, 0.0, -1.0, -0.42, -0.36, oval(0.0, ZC + OC_Z, OC_R + 0.02, OC_R + 0.02, 24))
for ang in (0.0, math.pi / 4, math.pi / 2, 3 * math.pi / 4):
    ca, sa = math.cos(ang), math.sin(ang)
    K.relief('cStone', 0.0, YF, 0.0, -1.0, -0.37, -0.3, [(-OC_R * ca - 0.04 * sa, ZC + OC_Z - OC_R * sa + 0.04 * ca), (OC_R * ca - 0.04 * sa, ZC + OC_Z + OC_R * sa + 0.04 * ca),
                                                         (OC_R * ca + 0.04 * sa, ZC + OC_Z + OC_R * sa - 0.04 * ca), (-OC_R * ca + 0.04 * sa, ZC + OC_Z - OC_R * sa - 0.04 * ca)])
ztop = ZC + 6.1                                       # the cross on the gable
K.box('cStone', -0.45, YF - 0.2, 0.45, YF + 0.6, ztop - 0.1, ztop + 0.45)
K.box('cStone', -0.09, YF + 0.11, 0.09, YF + 0.29, ztop + 0.4, ztop + 2.2)
K.box('cStone', -0.55, YF + 0.11, 0.55, YF + 0.29, ztop + 1.45, ztop + 1.63)
for s in (-1, 1):
    urn(s * 6.35, YF - 0.2, ZC, 1.1)
    urn(s * 2.68, YF - 0.05, ZC + 5.25, 0.7)

# the towers: a solid shaft in two orders, the belfry open on every side with its bells, the bell-shaped cap

for s in (-1, 1):
    tx0, tx1 = sorted((s * 6.86, s * 12.6))
    tcx, tcy = (tx0 + tx1) / 2, (TY0 + TY1) / 2
    hw = (tx1 - tx0) / 2

    lower = [(0.0, 1.2, Z + 2.3, Z + 4.2, 'seg', 'cwin'), (0.0, 1.1, Z + 9.0, Z + 10.9, 'seg', 'cwin', {'hood': True})]
    sides = {'S': lower}
    if s < 0:
        sides['W'] = [(0.0, 1.2, Z + 2.3, Z + 4.2, 'seg', 'cwin'), (0.0, 1.1, Z + 9.0, Z + 10.9, 'seg', 'cwin', {'hood': True})]
    block('cWhite', tx0, TY0, tx1, TY1, Z - 0.6, Z + 13.4, 0.6, sides)
    ox = tx0 if s < 0 else tx1
    ol = [(tx0, TY0), (tx1, TY0), (tx1, TY1), (tx0, TY1)]
    for cy_, sy in ((TY0, -1), (TY1, 1)):
        corner_pier(ox, cy_, s, sy, Z - 0.6, Z + 7.42)
        corner_pier(ox, cy_, s, sy, Z + 8.26, Z + 12.4)
        corner_pier(ox, cy_, s, sy, Z + 13.3, Z + 18.62)
    K.band('cStone', ol, Z + 7.36, Z + 7.7, 0.34)
    K.band('cStone', ol, Z + 7.68, Z + 7.96, 0.28)
    K.band('cStone', ol, Z + 7.94, Z + 8.28, 0.52)
    K.band('cStone', ol, Z + 12.35, Z + 12.72, 0.4)
    K.band('cStone', ol, Z + 12.7, Z + 13.06, 0.6)
    K.band('cStone', ol, Z + 13.04, Z + 13.33, 0.8)
    bops = [(0.0, 2.0, Z + 14.1, Z + 17.1, 'round', 'bell')]
    for side in 'SWNE':
        fx, fy, nx, ny, L = face_of(tx0, TY0, tx1, TY1, side)
        lo, hi = skin_range(side, L, 'SWNE', 0.55)
        wall('cWhite', fx, fy, nx, ny, lo, hi, Z + 13.3, Z + 18.6, 0.55, bops)
    K.box('iron', tx0 + 0.5, tcy - 0.09, tx1 - 0.5, tcy + 0.09, Z + 16.85, Z + 17.05)
    bell(tcx, tcy, Z + 16.85 - 0.78 * 1.05, 0.78)
    K.band('cStone', ol, Z + 18.58, Z + 18.9, 0.35)
    K.band('cStone', ol, Z + 18.88, Z + 19.16, 0.55)
    K.band('cStone', ol, Z + 19.14, Z + 19.4, 0.72)
    for cx_, cy_ in ((tx0 - 0.15, TY0 - 0.15), (tx1 + 0.15, TY0 - 0.15), (tx1 + 0.15, TY1 + 0.15), (tx0 - 0.15, TY1 + 0.15)):
        urn(cx_, cy_, Z + 19.4, 0.85)
    # the bell-shaped cap in courses of tiles, rolls up its hips
    G_ = [(0.0, 1.0), (0.08, 0.86), (0.18, 0.76), (0.32, 0.68), (0.47, 0.6), (0.61, 0.5), (0.74, 0.38), (0.85, 0.26), (0.93, 0.15), (1.0, 0.07)]
    hs0, HC, z0c = hw + 0.1, 4.6, Z + 19.38

    def ringq(h_, z_):
        return [(tcx - h_, tcy - h_, z_), (tcx + h_, tcy - h_, z_), (tcx + h_, tcy + h_, z_), (tcx - h_, tcy + h_, z_)]
    zs = [z0c + HC * f for f, _ in G_]
    hs = [hs0 * g for _, g in G_]
    for k in range(len(G_) - 1):
        loft('cap', [ringq(hs[k], zs[k] - 0.04), ringq(hs[k], zs[k] + 0.12), ringq(hs[k + 1], zs[k + 1])])
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts = [(tcx + sx * (hs[k] + 0.05), tcy + sy * (hs[k] + 0.05), zs[k] + 0.16) for k in range(len(G_))]
        for p, q in zip(pts, pts[1:]):
            beam('cap', p, q, 0.24, 0.18)
    zt_ = zs[-1]
    lathe(f'finial{s}', MATS['cStone'], [(a * S, b * S) for a, b in ((0.42, 0.0), (0.42, 0.2), (0.2, 0.32), (0.2, 0.5), (0.38, 0.62), (0.42, 0.85),
                                                                       (0.34, 1.05), (0.12, 1.18), (0.0, 1.22))],
          PL.p(tcx, tcy, zt_ - 0.08), segs=20, smooth=True)
    K.box('iron', tcx - 0.06, tcy - 0.06, tcx + 0.06, tcy + 0.06, zt_ + 1.1, zt_ + 2.6)
    K.box('iron', tcx - 0.4, tcy - 0.05, tcx + 0.4, tcy + 0.05, zt_ + 2.0, zt_ + 2.11)

# the nave, the chancel and their roofs; the stone platform before the front
NAVE = (-6.6, 7.0, 6.6, 26.0)
nave_w = [(2.6, 1.3, Z + 6.4, Z + 8.8, 'round', 'cwin', {'hood': True}), (-1.9, 1.3, Z + 6.4, Z + 8.8, 'round', 'cwin', {'hood': True}),
          (-1.9, 1.7, Z + 0.32, Z + 3.4, 'seg', 'cdoor'), (-6.4, 1.3, Z + 6.4, Z + 8.8, 'round', 'cwin', {'hood': True})]
block('cWhite', *NAVE, Z - 0.6, Z + 11.0, 0.6, {'W': nave_w}, ranges={'W': (-9.5, 4.6)})
wx, wy = face_of(*NAVE, 'W')[:2]
K.relief('cStone', wx, wy, -1.0, 0.0, -0.05, 0.22, rect(-9.5, Z - 0.6, -2.95, Z + 0.85))
K.relief('cStone', wx, wy, -1.0, 0.0, -0.05, 0.22, rect(-0.85, Z - 0.6, 4.6, Z + 0.85))
for u in (4.3, 0.35, -4.15, -9.2):
    pilaster(wx, wy, -1.0, 0.0, u, 0.6, Z + 0.85, Z + 10.2, proud=0.24)
for z0_, z1_, d in ((Z + 10.15, Z + 10.45, 0.3), (Z + 10.43, Z + 10.72, 0.48), (Z + 10.7, Z + 11.0, 0.66)):
    K.relief('cStone', wx, wy, -1.0, 0.0, -0.05, d, rect(-9.7, z0_, 4.6, z1_))
gable_roof((0.0, 16.5, 0.0, 1.0, 1.0, 0.0), -9.9, 9.5, 6.6, Z + 11.0, 32.0, 'cTile', 'cWhite', ovf=0.75, ovb=0.75, ovg0=0.0, ovg1=0.3)
CH = (-5.0, 25.95, 5.0, 32.0)
block('cWhite', *CH, Z - 0.6, Z + 9.6, 0.6, {'W': [(0.0, 1.1, Z + 5.0, Z + 7.2, 'round', 'cwin')]})
cx_, cy_ = face_of(*CH, 'W')[:2]
for z0_, z1_, d in ((Z + 8.85, Z + 9.15, 0.28), (Z + 9.13, Z + 9.4, 0.44), (Z + 9.38, Z + 9.6, 0.6)):
    K.relief('cStone', cx_, cy_, -1.0, 0.0, -0.05, d, rect(-3.3, z0_, 3.3, z1_))
gable_roof((0.0, 28.975, 0.0, 1.0, 1.0, 0.0), -3.0, 3.025, 5.0, Z + 9.6, 32.0, 'cTile', 'cWhite', ovf=0.6, ovb=0.6, ovg0=0.0, ovg1=0.3)
K.solid('cStone', [(-13.3, 3.2), (13.3, 3.2), (13.3, 6.02), (FX, 6.02), (FX, 5.52), (-FX, 5.52), (-FX, 6.02), (-13.3, 6.02)], Z - 0.4, Z + 0.3)
K.box('step', -4.0, 2.7, 4.0, 3.25, Z - 0.3, Z + 0.15)

# ------------------------------------------------------------------ the stair down from the square
TR = (ROWS[0] + D + ST / 2 - R0) / 16
SW = 7.0
for k in range(16):
    ra, rb = R0 + k * TR, R0 + (k + 1) * TR
    zt_ = ramp(ra) + 0.02
    K.box('step', -SW / 2, C[1] - rb, SW / 2, C[1] - ra + 0.02, ramp(rb) - 0.35, zt_)
y_top, y_bot = C[1] - R0 + 0.1, C[1] - (ROWS[0] + D + ST / 2)
for s in (-1, 1):
    x0, x1 = sorted((s * SW / 2, s * (SW / 2 + 0.45)))
    K.prism_x('cWhite', x0, x1, [(y_top, LEV[1] - 0.4), (y_top, Z + 0.85), (y_bot, LEV[1] + 0.85), (y_bot, LEV[1] - 0.4)])
    K.prism_x('cStone', x0 - 0.06, x1 + 0.06, [(y_top + 0.06, Z + 0.82), (y_top + 0.06, Z + 1.0), (y_bot - 0.06, LEV[1] + 1.0), (y_bot - 0.06, LEV[1] + 0.82)])
    xm = (x0 + x1) / 2
    K.box('cStone', xm - 0.35, y_bot - 0.5, xm + 0.35, y_bot + 0.2, LEV[1] - 0.3, LEV[1] + 1.25)
    urn(xm, y_bot - 0.15, LEV[1] + 1.25, 0.6)

# ------------------------------------------------------------------ the houses, packed close in their terraced rows
EAVE_GF, EAVE_UF = 3.7, 3.3


def side_frame(j, rho):
    n = SIDE_N[j]
    t = (-n[1], n[0])
    return (C[0] + rho * n[0], C[1] + rho * n[1], t[0], t[1], n[0], n[1])


def in_houses(x, y, m=0.0):
    for h in HOUSES:
        ox, oy, tx, ty, nx, ny = h['F']
        u = (x - ox) * tx + (y - oy) * ty
        v = (x - ox) * nx + (y - oy) * ny
        if h['u0'] - m < u < h['u1'] + m and -D / 2 - m < v < D / 2 + m:
            return True
    return False


CHURCH_BASE = [(x_, YF, Z + 0.5) for x_ in [-12.6 + 1.26 * i for i in range(21)]] + [(-12.6, y_, Z + 0.5) for y_ in (7.0, 9.0, 11.0)] + \
              [(-6.6, y_, Z + 0.5) for y_ in (13.0, 16.0, 19.0, 22.0, 25.0)]
CB_S = [scr(*p) for p in CHURCH_BASE]


def hides_church(F, u0, u1, z0, z1):
    """Whether a house's box would stand in front of the cathedral's foot in the picture."""
    pts = [scr(*lp_m(F, u, v), z) for u in (u0, u1) for v in (-D / 2, D / 2) for z in (z0, z1)]
    sx0, sx1 = min(p[0] for p in pts), max(p[0] for p in pts)
    sy1 = max(p[1] for p in pts)
    dmin = min(p[2] for p in pts)
    return any(sx0 < cx_ < sx1 and sy1 > cy_ + 0.3 and dmin > cd_ for cx_, cy_, cd_ in CB_S)


def lp_m(F, u, v):
    ox, oy, tx, ty, nx, ny = F
    return ox + u * tx + v * nx, oy + u * ty + v * ny


def fits(F, u0, u1, zf):
    """Whether a house stands clear of the rim, its front and its street still on its own terrace."""
    for uu in (u0, u1):
        for vv in (-D / 2, D / 2):
            if math.hypot(*lp_m(F, uu, vv)) > REACH - 2.9:
                return False
        if hm(*lp_m(F, uu, D / 2)) < zf - 0.2 or hm(*lp_m(F, uu, D / 2 + 1.5)) < zf - 0.6:
            return False
    return True


HOUSES = []
hr = random.Random(77)
for k in range(4):
    R_ = ROWS[k]
    for j in HOUSE_J:
        if k == 0 and j == 0:
            continue
        F = side_frame(j, R_ + D / 2)
        ulim = T225 * (R_ + 0.35 * D) - (WL / 2 + 0.45) / C225
        u = -ulim
        prev = None
        while u < ulim - 3.6:
            W = hr.choice((4.6, 5.2, 5.8, 6.4, 7.0))
            if ulim - (u + W) < 3.6:
                W = ulim - u
            if W > 8.2:
                W = 6.0
            u0, u1 = u + 0.02, u + W - 0.02
            u += W
            zf = LEV[k + 1]
            while u1 - u0 >= 3.6 and not fits(F, u0, u1, zf):
                if u0 + u1 < 0:                       # narrower, from the end nearer the rim
                    u0 += 0.4
                else:
                    u1 -= 0.4
            if u1 - u0 < 3.6:
                prev = None
                continue
            W = u1 - u0
            ns = hr.choice(((1, 2, 2), (1, 2, 2, 2), (1, 1, 2, 2, 3), (1, 2, 2))[k])
            if W < 5.0 and ns == 3:
                ns = 2
            while True:
                zt = zf + (3.75 if ns == 1 else EAVE_GF + EAVE_UF * (ns - 1)) + hr.uniform(0.0, 0.35)
                if prev and abs(zt - prev['zt']) < 0.28:
                    zt += 0.32
                zr = zt + (D / 2) * math.tan(math.radians(27.0)) + 0.25
                if ns > 1 and hides_church(F, u0, u1, zf, zr):
                    ns -= 1
                    continue
                break
            tone = hr.randrange(len(WALLS))
            while prev and tone == prev['tone']:
                tone = hr.randrange(len(WALLS))
            h = {'j': j, 'k': k, 'F': F, 'u0': u0, 'u1': u1, 'zf': zf, 'zt': zt, 'ns': ns, 'tone': tone, 'seed': len(HOUSES) * 31 + 5}
            HOUSES.append(h)
            prev = h

RUNS = {(0, 0): (-1e9, 1e9)}                          # the street across the stair's foot
for k in range(4):
    for j in HOUSE_J:
        us = [(h['u0'], h['u1']) for h in HOUSES if h['j'] == j and h['k'] == k]
        if us:
            ulim = T225 * (ROWS[k] + 0.35 * D) - (WL / 2 + 0.45) / C225
            lo_, hi_ = min(a for a, _ in us), max(b for _, b in us)
            RUNS[(j, k)] = (-1e9 if lo_ < -ulim + 0.6 else lo_ - 1.5, 1e9 if hi_ > ulim - 0.6 else hi_ + 1.5)
land = ground_tile(H, GM, pick, rings=380, segs=1200)


def front_ops(h, lo, hi, hr_):
    """A house's front: its door and windows on the ground floor, windows or balconied doors above."""
    W = hi - lo
    ns, zf = h['ns'], h['zf']
    nb = max(1, int((W - 0.4) / 1.85))
    ucs = [lo + 0.5 + (W - 1.0) * (i + 0.5) / nb for i in range(nb)]
    door_i = hr_.randrange(nb)
    shape = 'seg' if hr_.random() < 0.7 else 'rect'
    style = h['style']
    gk = hr_.choice(('shut', 'shut', 'win', 'half'))
    ops = []
    for i, uc in enumerate(ucs):
        if ns == 1:
            if i == door_i:
                ops.append((uc, 1.15, zf + 0.04, zf + 2.7, shape, 'door', h['opt']))
            else:
                ops.append((uc, 1.05, zf + 1.0, zf + 2.55, shape, gk, h['opt']))
            continue
        if i == door_i:
            ops.append((uc, 1.1, zf + 0.04, zf + 2.55, shape, 'door', h['opt']))
        else:
            ops.append((uc, 1.0, zf + 0.95, zf + 2.35, shape, gk, h['opt']))
        for f in range(1, ns):
            zu = zf + EAVE_GF + EAVE_UF * (f - 1)
            opt = dict(h['opt'])
            if style == 'each' or (style == 'mid' and i == nb // 2) or style == 'long':
                if style != 'long':
                    opt['bal'] = (uc - 0.85, uc + 0.85)
                elif i == 0:
                    opt['bal'] = (ucs[0] - 0.85, ucs[-1] + 0.85)
                opt['louvred'] = hr_.random() < 0.35
                ops.append((uc, 1.0, zu + 0.08, zu + 2.3, shape, 'balc', opt))
            else:
                opt['hood'] = hr_.random() < 0.5
                ops.append((uc, 1.0, zu + 0.85, zu + 2.3, shape, hr_.choice(('shut', 'win', 'half')), opt))
    return ops


def end_ops(h, fx, fy, nx, ny, lo, hi, front_at_hi, hr_):
    """Windows on a house's end wall where the ground lets them in, nearest the front."""
    ns, zf = h['ns'], h['zf']
    ucs = [hi - 1.35, hi - 3.6, hi - 5.85] if front_at_hi else [lo + 1.35, lo + 3.6, lo + 5.85]
    ops = []
    for uc in ucs:
        g = max(hm(*at(fx, fy, nx, ny, uc + du, 0.35)) for du in (-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5))
        rows = [(zf + 1.0, zf + 2.45)] + [(zf + EAVE_GF + EAVE_UF * (f - 1) + 0.85, zf + EAVE_GF + EAVE_UF * (f - 1) + 2.3) for f in range(1, ns)]
        for z0_, z1_ in rows:
            if z0_ > g + 0.8 and z1_ < h['zt'] - 0.75:
                ops.append((uc, 0.95, z0_, z1_, 'seg', hr_.choice(('shut', 'win')), h['opt']))
    return ops


def plinth_steps(ex, ey, enx, eny, lo, hi, zb, zf):
    """A stone base stepping up the street along an end wall, so the rising ground meets a built course, not a cut."""
    n = max(3, int(round((hi - lo) / 1.4)))
    for i in range(n):
        a, b = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
        g = max(hm(*at(ex, ey, enx, eny, u_, 0.35)) for u_ in (a, (a + b) / 2, b))
        top = max(zf + 0.55, g + 0.5)
        K.relief('cStone', ex, ey, enx, eny, -0.05, 0.13, rect(a, zb + 0.02, b, top - 0.1))
        K.relief('cStone', ex, ey, enx, eny, -0.05, 0.19, rect(a, top - 0.1, b, top + 0.02))


def build_house(h):
    hr_ = random.Random(h['seed'])
    F, u0, u1, zf, zt, ns = h['F'], h['u0'], h['u1'], h['zf'], h['zt'], h['ns']
    ox, oy, tx, ty, nx, ny = F
    hd = D / 2
    role = f"w{h['tone']}"
    trim = 'trim' if h['tone'] != WHITE_WALL else hr_.choice(('trimB', 'trimY'))
    h['style'] = hr_.choice(('each', 'each', 'long', 'mid', 'none')) if ns > 1 else 'none'
    wood_ = hr_.choice(('balc0', 'balc0', 'balc1', 'balc2' if h['tone'] != WHITE_WALL else 'balc0'))
    h['opt'] = {'frame': trim, 'shutter': f'shut{hr_.randrange(len(SHUTS))}', 'door': f'door{hr_.randrange(len(DOORS))}', 'wood': wood_}
    tw = 0.45
    left_open = h.get('left_open') and seen(-tx, -ty)
    right_open = h.get('right_open') and seen(tx, ty)
    zb = min(zf, min(hm(*lp_m(F, uu, vv)) for uu in (u0, u1) for vv in (-hd, hd))) - 0.6
    il, ir = (tw if left_open else 0.003), (tw if right_open else 0.003)
    K.solid(role, [lp_m(F, u0 + il, -hd + 0.003), lp_m(F, u1 - ir, -hd + 0.003), lp_m(F, u1 - ir, hd - tw), lp_m(F, u0 + il, hd - tw)], zb, zt - 0.03)
    um = (u0 + u1) / 2
    fx, fy = lp_m(F, um, hd)
    lo, hi = u0 - um, u1 - um
    ops = front_ops(h, lo, hi, hr_)
    wall(role, fx, fy, nx, ny, lo, hi, zb, zt, tw, ops)
    Rf = lambda r, d0, d1, prof: K.relief(r, fx, fy, nx, ny, d0, d1, prof)
    cuts = sorted((o[0] - o[1] / 2 - 0.22, o[0] + o[1] / 2 + 0.22) for o in ops if o[5] == 'door')
    cur = lo
    for c0, c1 in cuts + [(hi, hi)]:
        if c0 > cur + 0.05:
            Rf(trim, -0.05, 0.06, rect(cur, zb + 0.02, c0, zf + 0.55))
        cur = c1
    for uu in (lo + 0.19, hi - 0.19):
        Rf(trim, -0.05, 0.09, rect(uu - 0.19, zb + 0.02, uu + 0.19, zt - 0.45))
    if ns > 1:
        for f in range(1, ns):
            zu = zf + EAVE_GF + EAVE_UF * (f - 1)
            Rf(trim, -0.05, 0.1, rect(lo + 0.38, zu - 0.2, hi - 0.38, zu + 0.02))
    ext0, ext1 = (0.36 if left_open else 0.0), (0.36 if right_open else 0.0)
    for z0_, z1_, d in ((zt - 0.45, zt - 0.3, 0.12), (zt - 0.3, zt - 0.15, 0.24), (zt - 0.15, zt, 0.36)):
        Rf(trim, -0.05, d, rect(lo - min(ext0, d), z0_, hi + min(ext1, d), z1_))
    for side_open, sgn in ((left_open, -1.0), (right_open, 1.0)):
        if not side_open:
            continue
        enx, eny = sgn * tx, sgn * ty
        ex, ey = lp_m(F, u0 if sgn < 0 else u1, 0.0)
        if sgn < 0:                                   # the left end: its u runs to the front
            elo, ehi = -hd, hd - tw - 0.05
            front_at_hi = True
        else:
            elo, ehi = -hd + tw + 0.05, hd
            front_at_hi = False
        eops = end_ops(h, ex, ey, enx, eny, elo, ehi, front_at_hi, hr_)
        wall(role, ex, ey, enx, eny, elo, ehi, zb, zt, tw, eops)
        uu = (hd - 0.19) if front_at_hi else (-hd + 0.19)
        for u_ in (uu, -uu):                          # pilasters at both corners of the gable end
            K.relief(trim, ex, ey, enx, eny, -0.05, 0.09, rect(u_ - 0.19, zb + 0.02, u_ + 0.19, zt - 0.47))
        K.relief(trim, ex, ey, enx, eny, -0.05, 0.12, rect(-hd + 0.38, zt - 0.32, hd - 0.38, zt - 0.02))
        plinth_steps(ex, ey, enx, eny, -hd + 0.38, hd - 0.38, zb, zf)
    gable_roof(F, u0, u1, hd, zt, 27.0, f'tile{hr_.randrange(len(ROOFS))}', role, ovf=0.55, ovb=0.45,
               ovg0=0.28 if h.get('left_open') else 0.1, ovg1=0.28 if h.get('right_open') else 0.1)


for h in HOUSES:                                      # an end is open where no neighbour stands against it
    h['left_open'] = not any(g is not h and g['j'] == h['j'] and g['k'] == h['k'] and abs(g['u1'] - h['u0']) < 0.1 for g in HOUSES)
    h['right_open'] = not any(g is not h and g['j'] == h['j'] and g['k'] == h['k'] and abs(g['u0'] - h['u1']) < 0.1 for g in HOUSES)
for h in HOUSES:
    build_house(h)

# ------------------------------------------------------------------ trees: mango crowns in groups, coconut and imperial palms
OCC = []                                              # what a tree must not stand in front of: (x0, x1, y0, y1, depth, strict)


def add_occ(pts, strict):
    sp = [scr(*p) for p in pts]
    OCC.append((min(p[0] for p in sp), max(p[0] for p in sp), min(p[1] for p in sp), max(p[1] for p in sp),
                min(p[2] for p in sp) if strict else max(p[2] for p in sp) - 1.5, strict))


add_occ([(x_, y_, z_) for x_ in (-13.3, 13.3) for y_ in (YF - 0.8, TY1) for z_ in (Z, Z + 25.0)], True)
add_occ([(x_, y_, z_) for x_ in (-7.4, 7.4) for y_ in (7.0, 26.3) for z_ in (Z, Z + 15.2)], True)
for h in HOUSES:
    add_occ([(*lp_m(h['F'], u, v), z) for u in (h['u0'], h['u1']) for v in (-D / 2, D / 2) for z in (h['zf'], h['zt'] + 1.5)], False)


def blocks_view(x, y, zc, r):
    sx, sy, d = scr(x, y, zc)
    for x0, x1, y0, y1, dd, strict in OCC:
        ovx = min(sx + r, x1) - max(sx - r, x0)
        if ovx > (0.4 if strict else 1.2) and sy + r > y0 and sy - r < y1 and d > dd:
            return True
    return False


BL = [[] for _ in LEAVES]
TREES = []
tr = random.Random(5150)


def mango(x, y, z, r):
    ci = tr.randrange(len(LEAVES))
    hc = r * 1.55 + tr.uniform(0.6, 1.4)
    BL[ci].append((PL.p(x, y, z + hc), r * S, 0.8))
    for _ in range(5):
        a, o = tr.uniform(0, 2 * math.pi), tr.uniform(0.45, 0.75) * r
        BL[ci].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), z + hc + tr.uniform(-0.45, 0.25) * r), r * tr.uniform(0.55, 0.72) * S, 0.85))
    tube(f'mangoTrunk{len(TREES)}', M['trunk'], [PL.p(x, y, z - 0.3), PL.p(x + 0.2, y + 0.1, z + hc * 0.45), PL.p(x, y, z + hc - r * 0.4)], 0.3 * S)
    TREES.append((x, y, r))


def plantable(x, y, m):
    r = math.hypot(x, y)
    if r > REACH - 2.6 - m * 0.4:
        return False
    rho, j = rho_of(x, y)
    if rho < R0 + 0.4 and not (y > 27.0 and abs(x) > 6.0) and not x > 13.5:
        return False
    if lad(x, y)[0] < WL / 2 + 0.9 + m * 0.3:
        return False
    if j == 0 and rho < ROWS[0] + D + ST / 2 + 1.0 and abs(x - C[0]) < 6.0:
        return False
    if street_band(x, y, rho, j, -0.6, 0.4):
        return False
    if in_houses(x, y, 1.0 + m * 0.5):
        return False
    if -14.0 < x < 14.0 and 2.0 < y < 33.0:
        return False
    return True


for _ in range(20000):
    if len(TREES) >= 170:
        break
    x, y = tr.uniform(-REACH, REACH), tr.uniform(-REACH, REACH)
    r = tr.uniform(1.7, 2.6)
    if not plantable(x, y, r) or any(math.hypot(x - a, y - b) < (r + c) * 0.74 for a, b, c in TREES):
        continue
    z = hm(x, y)
    if blocks_view(x, y, z + r * 1.55 + 1.0, r * 1.2):
        continue
    mango(x, y, z, r)
BUSHES = []
for _ in range(8000):                                 # shrubs in the yards and along the foot of the town
    if len(BUSHES) >= 140:
        break
    x, y = tr.uniform(-REACH, REACH), tr.uniform(-REACH, REACH)
    r = tr.uniform(0.9, 1.4)
    if not plantable(x, y, 0.2) or any(math.hypot(x - a, y - b) < r + c * 0.7 for a, b, c in TREES + BUSHES):
        continue
    z = hm(x, y)
    if blocks_view(x, y, z + r * 0.7, r * 0.8):
        continue
    ci = tr.randrange(len(LEAVES))
    BL[ci].append((PL.p(x, y, z + r * 0.55), r * S, 0.78))
    for _ in range(2):
        a = tr.uniform(0, 2 * math.pi)
        BL[ci].append((PL.p(x + 0.6 * r * math.cos(a), y + 0.6 * r * math.sin(a), z + r * 0.4), r * 0.7 * S, 0.8))
    BUSHES.append((x, y, r))
yr = random.Random(5150)
for h in HOUSES:                                      # shrubs in the yards left between a row's end and its ladeira
    ox, oy, tx, ty, nx, ny = h['F']
    for side_open, sgn, ue in ((h['left_open'], -1.0, h['u0']), (h['right_open'], 1.0, h['u1'])):
        if not side_open or lad(*lp_m(h['F'], ue + sgn * 1.2, D / 2 - 0.6))[0] > WL / 2 + 3.5:
            continue
        for vv in (D / 2 - 0.55, D / 2 - 1.6, D / 2 - 2.7, D / 2 - 3.8):
            for off in (0.75, 1.5, 2.3):
                r = yr.uniform(0.55, 0.75)
                x, y = lp_m(h['F'], ue + sgn * (0.2 + off), vv)
                if lad(x, y)[0] < WL / 2 + 0.3 + 0.35 * r or math.hypot(x, y) > REACH - 2.4 or in_houses(x, y, r * 0.55):
                    continue
                if any(math.hypot(x - a, y - b) < (r + c) * 0.62 for a, b, c in TREES + BUSHES):
                    continue
                z = hm(x, y)
                ci = yr.randrange(len(LEAVES))
                BL[ci].append((PL.p(x, y, z + r * 0.5), r * S, 0.8))
                BL[ci].append((PL.p(x + 0.3 * r * ny, y - 0.3 * r * nx, z + r * 0.35), r * 0.75 * S, 0.8))
                BUSHES.append((x, y, r))
for ci, blobs in enumerate(BL):
    if blobs:
        blob_cloud(f'mangoCrowns{ci}', LEAVES[ci], blobs, subdivisions=2)

PALMS = []


def palm(x, y, z, h, imperial=False):
    pr = random.Random(int(x * 100) ^ int(y * 37))
    k = len(PALMS)
    lean = pr.uniform(0, 2 * math.pi)
    la = (0.02 if imperial else 0.11) * h
    pts = []
    for i in range(7):
        f = i / 6
        b = la * f ** 1.6
        pts.append(PL.p(x + b * math.cos(lean), y + b * math.sin(lean), z - 0.3 + (h + 0.3) * f))
    tube(f'palmTrunk{k}', IMP_TRUNK if imperial else PALM_TRUNK, pts, (0.3 if imperial else 0.2) * S)
    tx_, ty_ = x + la * math.cos(lean), y + la * math.sin(lean)
    ztop = z + h
    if imperial:
        lathe(f'crownshaft{k}', SHAFT, [(0.3 * S, 0.0), (0.33 * S, 0.9 * S), (0.27 * S, 1.8 * S), (0.0, 2.0 * S)], PL.p(tx_, ty_, ztop - 0.2), segs=14, smooth=True)
        ztop += 1.6
    bm = K.bm('frondI' if imperial else 'frond')
    nf = 14 if imperial else 12
    for f in range(nf):
        az = 2 * math.pi * f / nf + pr.uniform(-0.15, 0.15)
        up = pr.uniform(0.25, 0.75)
        Lf = (4.3 if imperial else 3.5) * pr.uniform(0.85, 1.1)
        ca, sa = math.cos(az), math.sin(az)
        rows = []
        for i in range(9):
            s_ = i / 8
            cx_, cy_, cz_ = tx_ + Lf * s_ * ca, ty_ + Lf * s_ * sa, ztop + Lf * (up * s_ - (up + 0.6) * s_ * s_)
            wd = 0.62 * math.sin(math.pi * min(1.0, 0.08 + s_ * 0.95)) ** 0.8
            rows.append([bm.verts.new(PL.p(cx_ - sa * wd, cy_ + ca * wd, cz_ - 0.16 * wd)), bm.verts.new(PL.p(cx_, cy_, cz_ + 0.04)),
                         bm.verts.new(PL.p(cx_ + sa * wd, cy_ - ca * wd, cz_ - 0.16 * wd))])
        for a_, b_ in zip(rows, rows[1:]):
            bm.faces.new((a_[0], a_[1], b_[1], b_[0]))
            bm.faces.new((a_[1], a_[2], b_[2], b_[1]))
    if not imperial:
        for i in range(4):
            a = 2 * math.pi * i / 4 + 0.4
            K.blob('coco', tx_ + 0.3 * math.cos(a), ty_ + 0.3 * math.sin(a), ztop - 0.35, 0.2)
    PALMS.append((x, y))


for x, y in ((14.4, 9.0), (14.4, 16.5), (14.4, 24.0), (-13.2, 28.0), (8.0, 30.8), (-8.5, 31.5)):
    palm(x, y, Z, tr.uniform(14.0, 16.0), imperial=True)
cands = []
for k in range(4):                                    # coconut palms in the yards beside the ladeiras, and on the flanks
    for j in HOUSE_J:
        F = side_frame(j, ROWS[k] + D - 1.8)
        ulim = T225 * (ROWS[k] + 0.35 * D) - (WL / 2 + 0.45) / C225
        for s in (-1, 1):
            cands.append(lp_m(F, s * (ulim + 1.0), 0.0))
cands += [(tr.uniform(-REACH, REACH), tr.uniform(-REACH, REACH)) for _ in range(400)]
for x, y in cands:
    if len(PALMS) >= 26:
        break
    if math.hypot(x, y) > REACH - 3.0 or in_houses(x, y, 0.8) or lad(x, y)[0] < WL / 2 + 0.6:
        continue
    if any(math.hypot(x - a, y - b) < 2.5 for a, b, _ in TREES) or any(math.hypot(x - a, y - b) < 4.0 for a, b in PALMS):
        continue
    rho, j = rho_of(x, y)
    if rho < R0 + 0.5 or (j == 0 and rho < ROWS[0] + D + ST / 2 + 0.6):
        continue
    if j in HOUSE_J and any(ROWS[k] + D - 0.3 < rho < ROWS[k] + P + 0.3 for k in range(4)):
        continue
    z = hm(x, y)
    h = tr.uniform(8.5, 12.0)
    if blocks_view(x, y, z + h, 2.6):
        continue
    palm(x, y, z, h)

# ------------------------------------------------------------------ people in the square, on the stair and in the streets
SPOTS = []
pr = random.Random(2414)


def add_spot(x, y, z):
    if math.hypot(x, y) > REACH - 3.0 or in_houses(x, y, 0.4) or any(math.hypot(x - p, y - q) < 1.8 for p, q, _ in SPOTS):
        return
    if any(math.hypot(x - a, y - b) < c * 0.85 + 0.6 for a, b, c in TREES + BUSHES) or any(math.hypot(x - a, y - b) < 1.2 for a, b in PALMS):
        return                                        # nobody stands among the trunks
    rho, j = rho_of(x, y)
    if rho > R0 + 0.3 and not (street_band(x, y, rho, j, -0.2, 0.25) or lad(x, y)[0] < WL / 2 + 0.2 or (j == 0 and rho < ROWS[0] + D + ST / 2 and abs(x - C[0]) < 3.4)):
        return                                        # only on the square, the stair and the streets
    SPOTS.append((x, y, z))


for _ in range(10):
    add_spot(pr.uniform(-11.0, 11.0), pr.uniform(-0.3, 2.4), Z)
for _ in range(5):
    kk = pr.randrange(1, 15)
    add_spot(pr.uniform(-2.8, 2.8), C[1] - (R0 + (kk + 0.5) * TR), ramp(R0 + kk * TR) + 0.02)
for _ in range(60):
    k = pr.randrange(4)
    j = pr.choice(HOUSE_J)
    F = side_frame(j, ROWS[k] + D + ST / 2 + pr.uniform(-0.8, 0.8))
    x, y = lp_m(F, pr.uniform(-12.0, 12.0), 0.0)
    if lad(x, y)[0] > WL / 2 + 1.0 and rho_of(x, y)[1] == j:
        add_spot(x, y, hm(x, y))
for _ in range(12):
    cb, sb = pr.choice(LAD_U)
    s_ = pr.uniform(19.0, 48.0)
    x, y = C[0] + s_ * cb + pr.uniform(-1.2, 1.2) * -sb, C[1] + s_ * sb + pr.uniform(-1.2, 1.2) * cb
    add_spot(x, y, hm(x, y))
K.people(SPOTS, PL.people_scale(1.5), seed=2414)

K.build(MATS)
RZ = Matrix.Rotation(TURN, 4, 'Z')
for ob in bpy.data.objects:
    if ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = RZ @ ob.matrix_world
print('HOUSES', len(HOUSES), 'TREES', len(TREES), 'BUSHES', len(BUSHES), 'PALMS', len(PALMS), 'PEOPLE', len(SPOTS))
render('historic-centre-of-olinda')
