# The Passadiço da Glória in Diamantina, Brazil, in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres and turned three-quarters to the camera: the closed blue wooden bridge of 1876 across the Rua da Glória at
# the height of the upper floor, its lapped boards, sill beam, corner posts and wall plate, its white-framed sash
# windows of small panes, and its roof of curved clay tiles; the two whitewashed sobrados it joins, on their footings
# of grey quartzite, with blue corner pilasters and their capitals, doors, windows and door-windows in frames of blue
# boards under segmental heads, the panelled leaves under glazed fanlights, the sliding sashes of small panes, the
# door-windows out on iron balconies on stone slabs, the stone steps up to the doors, the moulded eaves on their
# row of rafter ends, and the hipped roofs laid in courses of curved clay tiles over their channels, kicking out at
# the eaves, the hips and ridges rolled; iron lanterns on brackets at the corners; the short climbing street
# under the bridge and the one across in front, paved in rounded river stones (pé-de-moleque) along a spine of
# big flat slabs (the capistrana); trees behind, the grass, people.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P historic-centre-of-diamantina.py -- historic-centre-of-diamantina-1024.png 1024 historic-centre-of-diamantina.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise

setup(base=False)
BEFORE = set(bpy.data.objects)


def ccw(poly):
    """The outline turned anticlockwise."""
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return poly if a > 0 else poly[::-1]


def sst(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


PL = Plan(1.494 / 12.0)
S = PL.S
K = Kit(PL)
SW = 3.2                                                   # the Rua da Glória's half-width
F = 0.55                                                   # the sobrados' ground floor
H = 8.4                                                    # their walls' top over it
L_BOX = (-8.6, -5.0, -SW, 4.4)                             # the Casa da Glória, west of the street
R_BOX = (SW, -4.6, 8.4, 4.4)                               # the house across the street
PY0, PY1 = -4.5, -1.1                                      # the bridge's two long faces
PZ0 = F + 4.1                                              # its floor
PZ1 = PZ0 + 2.7                                            # its wall plate
YL0 = -8.4                                                 # the cross street's far kerb, in front
KICK, PK, PM = 1.3, 0.3, 0.62                              # a roof's eaves: the kick's run and pitch, then the main pitch
OVER, TROOF = 0.9, 0.2                                     # the eaves' overhang and the roof's thickness
FR = 0.15                                                  # a door or window frame's width


# ------------------------------------------------------------------ the ground, climbing gently up the street
def paved(X, Y):
    """On the streets' paving (metres), under the houses too."""
    return Y > YL0 and (abs(X) < SW + 0.05 or Y < -4.6) and math.hypot(X, Y) < PL.reach - 1.6


def base(x, y):
    X, Y = x / S, y / S
    return (0.04 * Y * (1.0 - sst(PL.reach - 7.0, PL.reach - 0.5, math.hypot(X, Y))) + 0.05 * noise.noise(Vector((X / 4.0, Y / 4.0, 2.3)))) * S


class Town(Land):
    """The Land with the streets' bed of earth under their stones."""

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) < RIM_IN and paved(x / S, y / S):
            return 1
        return super().pick(z, nzv, x, y)


land = Town(base=base, grass=('#6f8f45', '#7b9a4f'), earth='#6d675c', cut='#688842')
land.build()


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(x * S, y * S) / S


# ------------------------------------------------------------------ materials
def mat(name, c, v, rough=0.85, scale=1.0, bump=0.3, bscale=0.05, hollow=False):
    m = material(name, c, rough, vary=v, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (bscale * S))
    return cavity(m, 0.03, 0.7) if hollow else m


MATS = {'white': mat('dmWhite', '#f1ece1', '#e6e0d3', 0.9, 2.0, 0.12, 0.05, True),
        'blue': mat('dmBlue', '#2c5fa8', '#2a5aa0', 0.6, 0.6, 0.15, 0.03),
        'blue2': mat('dmBlue2', '#3a6db5', '#3668ae', 0.6, 0.6, 0.15, 0.03),
        'blueD': mat('dmBlueD', '#234d8a', '#204883', 0.6, 0.6, 0.15, 0.03),
        'sash': mat('dmSash', '#f4f2ec', '#ebe8e0', 0.6, 1.0, 0.1, 0.03),
        'glass': material('dmGlass', '#2b3540', 0.25, coat=0.3),
        'shade': material('dmShade', '#231f1c', 0.9),
        'stone': mat('dmStone', '#b8b09f', '#aaa291', 0.88, 0.5, 0.4, 0.05, True),
        'iron': material('dmIron', '#2a2a2c', 0.5, metallic=0.6),
        'lampGlass': material('dmLampGlass', '#efe0ae', 0.3, coat=0.3),
        'rafter': mat('dmRafter', '#5b3f2a', '#4f3724', 0.75, 0.3, 0.2, 0.03),
        'roofB': mat('dmRoofBody', '#86432a', '#7b3e27', 0.85, 0.5, 0.3, 0.04),
        't0': mat('dmTile0', '#b85d37', '#ab5532', 0.7, 0.3, 0.25, 0.03),
        't1': mat('dmTile1', '#a9532f', '#9d4d2c', 0.7, 0.3, 0.25, 0.03),
        't2': mat('dmTile2', '#c66d43', '#b9663f', 0.7, 0.3, 0.25, 0.03),
        't3': mat('dmTile3', '#8c4b33', '#814530', 0.7, 0.3, 0.25, 0.03),
        'ridge': mat('dmRidge', '#a14e2d', '#964a2b', 0.7, 0.3, 0.25, 0.03),
        'c0': mat('dmCobble0', '#a59d8d', '#999181', 0.85, 0.15, 0.4, 0.03),
        'c1': mat('dmCobble1', '#958d7e', '#898273', 0.85, 0.15, 0.4, 0.03),
        'c2': mat('dmCobble2', '#b4ab99', '#a89f8e', 0.85, 0.15, 0.4, 0.03),
        'c3': mat('dmCobble3', '#a8968a', '#9c8a7f', 0.85, 0.15, 0.4, 0.03),
        'slab0': mat('dmSlab0', '#c1b9a7', '#b5ad9b', 0.88, 0.4, 0.35, 0.05),
        'slab1': mat('dmSlab1', '#b2aa98', '#a69e8c', 0.88, 0.4, 0.35, 0.05)}


# ------------------------------------------------------------------ roofs of curved clay tiles
def rise(d):
    """A roof's height over its eaves d metres in from them: the kick's low pitch, then the main one."""
    return PK * d if d < KICK else PK * KICK + PM * (d - KICK)


def ring(bm, px, py, lx, ly, z, w, h):
    """A curved tile's section about (px, py, z), w across the lateral (lx, ly) and h high."""
    pts = [(-w / 2, -0.03)] + [(-w / 2 * math.cos(math.pi * i / 6), h * math.sin(math.pi * i / 6)) for i in range(7)] + [(w / 2, -0.03)]
    return [bm.verts.new(PL.p(px + lx * a, py + ly * a, z + b)) for a, b in pts]


TILES = []


def tiles_on(origin, lat, inward, Le, hr, zE, hips, seed):
    """A roof face's cover tiles in columns from the eaves at origin + lat * u up the slope (inward) to the ridge hr in,
    or with hips to where the hip cuts them, each course's lower end lifted and lapping over the one below; the body's
    channels show between the columns."""
    rng = random.Random(seed)
    (ox, oy), (lx, ly), (ix, iy) = origin, lat, inward
    n = int(Le / 0.42)
    for c in range(n):
        u = (c + 0.5) * Le / n
        dmax = (min(hr, u, Le - u) if hips else hr) - 0.1
        if dmax < 0.25:
            continue
        k = min(KICK, dmax)
        n1 = max(1, round(k / 0.45))
        cuts = [k * j / n1 for j in range(n1 + 1)]
        if dmax > KICK + 0.1:
            n2 = max(1, round((dmax - KICK) / 0.45))
            cuts += [KICK + (dmax - KICK) * j / n2 for j in range(1, n2 + 1)]
        for da, db in zip(cuts, cuts[1:]):
            bm = K.bm(rng.choices(('t0', 't1', 't2', 't3'), (5, 3, 2, 1))[0])
            pa, pb = da - 0.04, db
            add_prism(bm, ring(bm, ox + lx * u + ix * pa, oy + ly * u + iy * pa, lx, ly, zE + rise(da) + 0.035, 0.3, 0.1),
                      ring(bm, ox + lx * u + ix * pb, oy + ly * u + iy * pb, lx, ly, zE + rise(db), 0.3, 0.1))
            TILES.append(u)


def roll(ax, ay, az, bx, by, bz):
    """Ridge tiles laid along a hip or a ridge from (ax, ay, az) to (bx, by, bz), each lapping the next."""
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    n = max(1, round(L / 0.42))
    bm = K.bm('ridge')
    for j in range(n):
        f0, f1 = j / n, (j + 1) / n
        add_prism(bm, ring(bm, ax + (bx - ax) * f0 - tx * 0.04, ay + (by - ay) * f0 - ty * 0.04, -ty, tx, az + (bz - az) * f0 + 0.04, 0.36, 0.16),
                  ring(bm, ax + (bx - ax) * f1, ay + (by - ay) * f1, -ty, tx, az + (bz - az) * f1, 0.36, 0.16))


def hip_roof(x0, y0, x1, y1, seed):
    """A hipped roof over the walls x0..x1, y0..y1: its body in planes kicking out at the eaves, the tiles on its four
    faces, the hips and the ridge rolled."""
    zE = F + H - 0.08
    xa, ya, xb, yb = x0 - OVER, y0 - OVER, x1 + OVER, y1 + OVER
    hr = min(xb - xa, yb - ya) / 2
    k = min(KICK, hr - 0.05)
    xc, yc = (xa + xb) / 2, (ya + yb) / 2
    E = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
    KP = [(xa + k, ya + k), (xb - k, ya + k), (xb - k, yb - k), (xa + k, yb - k)]
    if xb - xa <= yb - ya:                                 # the ridge along y
        R = [(xc, ya + hr), (xc, yb - hr)]
        upper, ends = ((0, 1, 0), (1, 2, 1, 0), (2, 3, 1), (3, 0, 0, 1)), (0, 0, 1, 1)
    else:
        R = [(xa + hr, yc), (xb - hr, yc)]
        upper, ends = ((0, 1, 1, 0), (1, 2, 1), (2, 3, 0, 1), (3, 0, 0)), (0, 1, 1, 0)
    bm = K.bm('roofB')
    rims = []
    for dz in (0.0, -TROOF):
        e = [bm.verts.new(PL.p(x, y, zE + dz)) for x, y in E]
        kk = [bm.verts.new(PL.p(x, y, zE + rise(k) + dz)) for x, y in KP]
        rr = [bm.verts.new(PL.p(x, y, zE + rise(hr) + dz)) for x, y in R]
        faces = [[e[i], e[(i + 1) % 4], kk[(i + 1) % 4], kk[i]] for i in range(4)]
        faces += [[kk[f[0]], kk[f[1]]] + [rr[j] for j in f[2:]] for f in upper]
        for f in faces:
            bm.faces.new(f if dz == 0.0 else f[::-1])
        rims.append(e)
    top, bot = rims
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([top[j], top[i], bot[i], bot[j]])
    for q, ((ox, oy), lat, inward, Le) in enumerate((((xa, ya), (1, 0), (0, 1), xb - xa), ((xb, ya), (0, 1), (-1, 0), yb - ya),
                                                     ((xb, yb), (-1, 0), (0, -1), xb - xa), ((xa, yb), (0, -1), (1, 0), yb - ya))):
        tiles_on((ox, oy), lat, inward, Le, hr, zE, True, seed + q)
    for (cx, cy), (kx, ky), r in zip(E, KP, ends):
        roll(cx, cy, zE, kx, ky, zE + rise(k))
        roll(kx, ky, zE + rise(k), R[r][0], R[r][1], zE + rise(hr))
    roll(R[0][0], R[0][1], zE + rise(hr), R[1][0], R[1][1], zE + rise(hr))


# ------------------------------------------------------------------ doors and windows
def rect(role, x, y, nx, ny, d0, d1, u0, u1, z0, z1):
    K.relief(role, x, y, nx, ny, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def arc(w, zt, rise_, n=10):
    """A segmental head's curve across an opening w wide springing at zt, from its right end to its left."""
    return [(w / 2 - w * i / n, zt + rise_ * (1.0 - (1.0 - 2.0 * i / n) ** 2)) for i in range(n + 1)]


def head(role, x, y, nx, ny, d0, d1, w, zt, rise_, m):
    """The head over an opening w wide, m deep, its underside and its top both following the segmental curve."""
    W = w + 2 * m
    K.relief(role, x, y, nx, ny, d0, d1, ccw([(-W / 2, zt)] + arc(w, zt, rise_)[::-1] + [(W / 2, zt)] + arc(W, zt + m, rise_)))


def light(w, z0, zt, rise_):
    return [(-w / 2, z0), (w / 2, z0)] + arc(w, zt, rise_)


def opening(x, y, nx, ny, z0, w, h, kind, frame='blue', rise_=None):
    """A door or window on the wall facing (nx, ny) at (x, y): its frame of boards standing out round a segmental head,
    and set back inside it the panelled leaves under a glazed fanlight ('door'), or sashes of small panes ('window'),
    a door-window's ('sacada') over a panelled foot and out on its iron balcony."""
    zt = z0 + h
    rs = 0.12 * w if rise_ is None else rise_
    rect(frame, x, y, nx, ny, -0.05, 0.16, -w / 2 - FR, -w / 2, z0, zt)
    rect(frame, x, y, nx, ny, -0.05, 0.16, w / 2, w / 2 + FR, z0, zt)
    head(frame, x, y, nx, ny, -0.05, 0.16, w, zt, rs, FR)
    if kind == 'door':
        rect('stone', x, y, nx, ny, -0.05, 0.22, -w / 2 - FR - 0.06, w / 2 + FR + 0.06, z0 - 0.1, z0 + 0.03)
        K.relief('shade', x, y, nx, ny, -0.05, -0.01, light(w, z0, zt, rs))
        zl = zt - 0.1                                      # the leaves' top, under the fanlight's transom
        hp = (zl - z0 - 0.3) / 3
        for u0, u1 in ((-w / 2, -0.02), (0.02, w / 2)):
            rect('blue', x, y, nx, ny, -0.05, 0.05, u0, u1, z0 + 0.03, zl)
            for k in range(3):
                za = z0 + 0.2 + k * hp
                rect('blue2', x, y, nx, ny, 0.05, 0.085, u0 + 0.1, u1 - 0.1, za + 0.05, za + hp - 0.05)
        rect('blue', x, y, nx, ny, -0.05, 0.07, -w / 2, w / 2, zl, zt)
        K.relief('glass', x, y, nx, ny, -0.05, 0.02, [(-w / 2, zt), (w / 2, zt)] + arc(w, zt, rs)[1:-1])
        rect('sash', x, y, nx, ny, -0.05, 0.06, -0.025, 0.025, zt, zt + rs)
        return
    zp = z0
    if kind == 'sacada':
        zp = z0 + 0.85
        for u0, u1 in ((-w / 2, -0.02), (0.02, w / 2)):
            rect('sash', x, y, nx, ny, -0.05, 0.05, u0, u1, z0, zp)
            rect('sash', x, y, nx, ny, 0.05, 0.08, u0 + 0.08, u1 - 0.08, z0 + 0.12, zp - 0.1)
        K.balcony(x, y, z0, w + 0.8, nx, ny, depth=0.6, slab='stone', rail='iron')
    else:
        rect(frame, x, y, nx, ny, -0.05, 0.26, -w / 2 - FR - 0.08, w / 2 + FR + 0.08, z0 - 0.14, z0)     # the sill
    K.relief('glass', x, y, nx, ny, -0.05, 0.02, light(w, zp, zt, rs))
    st = 0.07                                              # the sashes' stiles and rails
    rect('sash', x, y, nx, ny, 0.0, 0.07, -w / 2, -w / 2 + st, zp, zt)
    rect('sash', x, y, nx, ny, 0.0, 0.07, w / 2 - st, w / 2, zp, zt)
    rect('sash', x, y, nx, ny, 0.0, 0.07, -w / 2, w / 2, zp, zp + st)
    head('sash', x, y, nx, ny, 0.0, 0.07, w - 2 * st, zt - st, rs, st)
    if kind == 'sacada':
        rect('sash', x, y, nx, ny, 0.0, 0.075, -0.035, 0.035, zp, zt)
        cols, rows = (-w / 4, w / 4), (zp + (zt - zp) * 0.5,)
    else:
        zm = zp + (zt - zp) * 0.5
        rect('sash', x, y, nx, ny, 0.0, 0.08, -w / 2, w / 2, zm - 0.04, zm + 0.04)        # the sliding sashes' meeting rail
        cols, rows = (-w / 6, w / 6), (zp + (zt - zp) * 0.25, zp + (zt - zp) * 0.75)
    for u in cols:                                         # the glazing bars
        rect('sash', x, y, nx, ny, 0.0, 0.055, u - 0.018, u + 0.018, zp, zt)
    for zr in rows:
        rect('sash', x, y, nx, ny, 0.0, 0.055, -w / 2, w / 2, zr - 0.018, zr + 0.018)


def steps(x, y, nx, ny, w):
    """Stone steps up from the street to a door at (x, y) on the wall facing (nx, ny)."""
    g = gz(x + nx * 0.6, y + ny * 0.6)
    n = math.ceil((F - 0.03 - g) / 0.19)
    hw = w / 2 + FR + 0.3
    for i in range(n):
        top = g + (F - 0.03 - g) * (i + 1) / n
        out = 0.32 * (n - i)
        K.box('stone', x + ny * hw - nx * 0.05, y - nx * hw - ny * 0.05, x - ny * hw + nx * out, y + nx * hw + ny * out, g - 0.3, top)


def lantern(x, y, nx, ny, z):
    """A street lantern hung from its iron bracket out from a wall."""
    K.side_prism('iron', x, y, nx, ny, 0.06, [(-0.05, z - 0.03), (0.75, z - 0.03), (0.75, z + 0.03), (-0.05, z + 0.03)])
    K.side_prism('iron', x, y, nx, ny, 0.05, [(-0.05, z - 0.5), (0.05, z - 0.5), (0.45, z - 0.03), (0.33, z - 0.03)])
    lx, ly = x + nx * 0.7, y + ny * 0.7
    K.box('iron', lx - 0.16, ly - 0.16, lx + 0.16, ly + 0.16, z - 0.14, z - 0.1)
    K.box('lampGlass', lx - 0.13, ly - 0.13, lx + 0.13, ly + 0.13, z - 0.5, z - 0.14)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('iron', lx + sx * 0.115, ly + sy * 0.115, lx + sx * 0.145, ly + sy * 0.145, z - 0.5, z - 0.14)
    K.box('iron', lx - 0.1, ly - 0.1, lx + 0.1, ly + 0.1, z - 0.56, z - 0.5)
    K.hip('iron', lx - 0.17, ly - 0.17, lx + 0.17, ly + 0.17, z - 0.1, 0.2, over=0.0)


# ------------------------------------------------------------------ the two sobrados
def sobrado(box, fronts, seed):
    """A whitewashed two-storey house on its quartzite footing, its blue corner pilasters and their capitals, the
    moulded eaves on their rafter ends, the tiled hipped roof, and its fronts' openings: fronts [((x, y) of the face's
    centre line, normal, [(position along the face, ground floor's kind, upper floor's kind)])]."""
    x0, y0, x1, y1 = box
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    g = min(gz(x, y) for x in (x0, x1) for y in (y0, y1)) - 0.6
    K.box('white', x0, y0, x1, y1, g, F + H)
    K.band('stone', out, g, F, 0.08)
    for cx, sx in ((x0, 1.0), (x1, -1.0)):                 # the corner pilasters, their bases and capitals
        for cy, sy in ((y0, 1.0), (y1, -1.0)):
            K.box('blue', cx - sx * 0.1, cy - sy * 0.1, cx + sx * 0.5, cy + sy * 0.5, F, F + H - 0.8)
            K.box('blueD', cx - sx * 0.15, cy - sy * 0.15, cx + sx * 0.55, cy + sy * 0.55, F, F + 0.3)
            K.box('blueD', cx - sx * 0.17, cy - sy * 0.17, cx + sx * 0.57, cy + sy * 0.57, F + H - 0.8, F + H - 0.52)
    K.band('white', out, F + H - 0.5, F + H - 0.32, 0.14)     # the eaves' moulding
    K.band('white', out, F + H - 0.32, F + H - 0.18, 0.24)
    zE = F + H - 0.08

    def under(dd):
        return zE + PK * (OVER - dd) - TROOF - 0.01
    prof = [(-0.05, under(-0.05) - 0.16), (OVER - 0.08, under(OVER - 0.08) - 0.1), (OVER - 0.08, under(OVER - 0.08)), (-0.05, under(-0.05))]
    for (ax, ay), (bx, by), (nx, ny) in (((x0, y0), (x1, y0), (0.0, -1.0)), ((x1, y0), (x1, y1), (1.0, 0.0)),
                                         ((x1, y1), (x0, y1), (0.0, 1.0)), ((x0, y1), (x0, y0), (-1.0, 0.0))):
        L = math.hypot(bx - ax, by - ay)
        n = int((L - 1.0) / 0.6)
        for i in range(n + 1):                             # the rafter ends under the eaves
            t = (0.5 + (L - 1.0) * i / n) / L
            K.side_prism('rafter', ax + (bx - ax) * t, ay + (by - ay) * t, nx, ny, 0.12, prof)
    hip_roof(x0, y0, x1, y1, seed)
    for (fx, fy), (nx, ny), plan in fronts:
        for p, low, up in plan:
            x, y = (p, fy) if ny else (fx, p)
            if low == 'door':
                opening(x, y, nx, ny, F, 1.25, 2.55, 'door')
                steps(x, y, nx, ny, 1.25)
            elif low:
                opening(x, y, nx, ny, F + 1.05, 1.0, 1.4, 'window')
            if up == 'sacada':
                opening(x, y, nx, ny, F + 4.45, 1.1, 2.3, 'sacada')
            elif up:
                opening(x, y, nx, ny, F + 5.0, 1.0, 1.45, 'window')


sobrado(L_BOX, (((0.0, L_BOX[1]), (0.0, -1.0), ((-7.0, 'window', 'sacada'), (-4.8, 'door', 'window'))),
                ((-SW, 0.0), (1.0, 0.0), ((-3.9, 'door', None), (-1.7, 'window', None), (0.5, 'door', 'sacada'), (2.7, 'window', 'window')))), 11)
sobrado(R_BOX, (((0.0, R_BOX[1]), (0.0, -1.0), ((4.75, 'door', 'sacada'), (6.85, 'window', 'window'))),
                ((R_BOX[2], 0.0), (1.0, 0.0), ((-2.6, 'window', 'window'), (0.0, 'door', 'window'), (2.6, 'window', 'window')))), 23)
lantern(-3.95, L_BOX[1], 0.0, -1.0, F + 3.4)
lantern(3.95, R_BOX[1], 0.0, -1.0, F + 3.4)

# ------------------------------------------------------------------ the Passadiço da Glória
PW, PH, PZW = 1.1, 1.25, PZ0 + 0.75                       # its windows: width, height, sill
WINS = (-1.9, 0.0, 1.9)
K.box('blue', -SW - 0.1, PY0, SW + 0.1, PY1, PZ0, PZ1)
K.box('blueD', -SW, PY0 - 0.1, SW, PY1 + 0.1, PZ0 - 0.35, PZ0)          # the sill beam it stands on
K.box('blueD', -SW, PY0 - 0.08, SW, PY1 + 0.08, PZ1 - 0.22, PZ1)        # the wall plate under its eaves
for s in (-1, 1):                                          # its corner posts against the walls
    K.box('blueD', s * (SW - 0.22), PY0 - 0.08, s * SW, PY1 + 0.08, PZ0, PZ1 - 0.22)
for ny in (-1.0, 1.0):
    yf = PY0 if ny < 0 else PY1
    for x in WINS:
        opening(x, yf, 0.0, ny, PZW, PW, PH, 'window', frame='sash', rise_=0.0)
    zb = PZ0
    while zb < PZ1 - 0.3:                                  # the lapped boards between and round the windows
        zb1 = min(zb + 0.24, PZ1 - 0.22)
        cuts = [-SW + 0.22]
        if zb1 > PZW - 0.16 and zb < PZW + PH + FR:
            for x in WINS:
                cuts += [x - PW / 2 - FR - 0.02, x + PW / 2 + FR + 0.02]
        cuts.append(SW - 0.22)
        for ua, ub in zip(cuts[::2], cuts[1::2]):
            K.side_prism('blue', (ua + ub) / 2, yf, 0.0, ny, ub - ua, [(-0.02, zb), (0.05, zb), (0.05, zb + 0.03), (0.0, zb1)])
        zb = zb1
zEp = PZ1 + 0.02
YA, YB = PY0 - 0.45, PY1 + 0.45
HP = (YB - YA) / 2
YC = (YA + YB) / 2
ptop = [(YA, zEp), (YA + KICK, zEp + rise(KICK)), (YC, zEp + rise(HP)), (YB - KICK, zEp + rise(KICK)), (YB, zEp)]
K.prism_x('roofB', -SW - 0.05, SW + 0.05, ccw(ptop + [(y, z - TROOF) for y, z in ptop[::-1]]))
tiles_on((-SW, YA), (1, 0), (0, 1), 2 * SW, HP, zEp, False, 61)
tiles_on((SW, YB), (-1, 0), (0, -1), 2 * SW, HP, zEp, False, 62)
roll(-SW, YC, zEp + rise(HP), SW, YC, zEp + rise(HP))
print('TILES', len(TILES))


# ------------------------------------------------------------------ the streets: river stones along the capistrana's slabs
def on_street(X, Y):
    if Y < YL0 or math.hypot(X, Y) > PL.reach - 1.7:
        return False
    return abs(X) < SW - 0.05 or Y < (L_BOX[1] if X < 0 else R_BOX[1]) - 0.12


def on_spine(X, Y):
    """On the capistrana: a line of slabs up the middle of the street, and one along the street across."""
    return abs(X) < 0.62 or abs(Y + 6.6) < 0.62


sr = random.Random(5)
for along, fixed in ((True, 0.0), (False, -6.6)):         # the capistrana's slabs
    t = -PL.reach
    while t < PL.reach:
        ln = sr.uniform(0.75, 1.2)
        a, b = t + 0.03, t + ln - 0.03
        t += ln
        if not along and a < 0.65 and b > -0.65:          # the line across stops either side of the one up the street
            a, b = (0.65, b) if a + b > 0 else (a, -0.65)
        if b - a < 0.3 or not all(on_street(*q) for q in (((fixed - 0.6, a), (fixed + 0.6, b)) if along else ((a, fixed - 0.6), (b, fixed + 0.6)))):
            continue
        mx, my = (fixed, (a + b) / 2) if along else ((a + b) / 2, fixed)
        g = gz(mx, my)
        top = g + sr.uniform(0.04, 0.07)
        if along:
            K.box(sr.choice(('slab0', 'slab1')), fixed - 0.58, a, fixed + 0.58, b, g - 0.3, top)
        else:
            K.box(sr.choice(('slab0', 'slab1')), a, fixed - 0.58, b, fixed + 0.58, g - 0.3, top)
COBBLES = 0
y = YL0 + 0.17
while y < PL.reach:
    x = -PL.reach + sr.uniform(0.0, 0.3)
    while x < PL.reach:
        px, py = x + sr.uniform(-0.06, 0.06), y + sr.uniform(-0.06, 0.06)
        x += 0.34
        if not on_street(px, py) or on_spine(px, py):
            continue
        fray = max(0.0, math.hypot(px, py) - (PL.reach - 3.4)) * 0.45 + max(0.0, YL0 + 0.5 - py) * 0.6
        if sr.random() < fray:
            continue
        K.blob(sr.choice(('c0', 'c0', 'c1', 'c2', 'c3')), px, py, gz(px, py), sr.uniform(0.13, 0.18), 0.42)
        COBBLES += 1
    y += 0.34
print('COBBLES', COBBLES)
K.build(MATS, 'dm')


# ------------------------------------------------------------------ trees behind, the grass
def open_ground(x, y):
    """Above 0 on open grass, clear of the streets and the houses (tile units in)."""
    X, Y = x / S, y / S
    if paved(X, Y) or any(x0 - 1.2 < X < x1 + 1.2 and y0 - 1.2 < Y < y1 + 1.2 for x0, y0, x1, y1 in (L_BOX, R_BOX)):
        return -1.0
    return (PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02


TREES = []
for k, (cx, cy, r) in enumerate(((7.8, 7.0, 2.4), (-5.0, 8.6, 2.2))):
    TREES += wood(land, lambda x, y, cx=cx, cy=cy, r=r: min(1.0 - math.hypot(x - cx * S, y - cy * S) / (r * S), open_ground(x, y)), kind='broadleaf',
                  size=0.17, density=2.0, cap=7, gaps=0.05, edge=0.15, seed=240 + k, colours=('#6f9a48', '#628c40', '#7aa552'))
print('WOODS', len(TREES))
grass_drifts(land, open_ground, size=0.016, density=2.0, cap=800, seed=31, colours=('#62833d', '#71904a', '#5a7a38'))

# ------------------------------------------------------------------ people in the streets
SPOTS = [(x, y, gz(x, y)) for x, y in ((0.8, -7.0), (2.2, -7.4), (1.3, 5.5), (-5.6, -6.6), (5.2, -6.2))]
K.people(SPOTS, PL.people_scale(1.5), seed=1876)
R_TURN = Matrix.Rotation(math.radians(-50.0), 4, 'Z')   # the bridge's face down the street and the Casa da Glória's street front to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('historic-centre-of-diamantina')
