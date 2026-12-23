# Battir: Land of Olives and Vines, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres:
# the old stone village stacked up its hillside, flat-roofed limestone houses with their small white roof
# domes, arched windows and blue doors, the mosque with its dome and slim minaret, the Roman spring pool on
# its terrace; below the village the dry-stone terraces curving round the hill, olive trees in groups and
# rows of vines on them; the valley floor with its irrigated gardens and the old Jaffa-Jerusalem railway
# running along it; people in the lanes and on the terraces.
# Run: blender -b --factory-startup -P battir-land-of-olives-and-vines.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, scenery_rock, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1873)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
REACH_M = PL.reach
M['btStone'] = cavity(material('btStone', '#d9cfba', 0.9, vary='#cec3ab', vary_scale=12, bump=0.3, bump_scale=170), 0.04, 0.5)
M['btStone2'] = cavity(material('btStone2', '#cdbfa3', 0.9, vary='#c2b397', vary_scale=12, bump=0.3, bump_scale=170), 0.04, 0.5)
M['btStone3'] = cavity(material('btStone3', '#e4ddcd', 0.9, vary='#d9d1bf', vary_scale=12, bump=0.3, bump_scale=170), 0.04, 0.5)
M['btTrim'] = cavity(material('btTrim', '#c4b79c', 0.9, vary='#b9ab8f', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['btLime'] = cavity(material('btLime', '#ece7dc', 0.85, vary='#e2dccf', vary_scale=10), 0.03, 0.5)
M['btDark'] = material('btDark', '#2c2722', 0.95)
M['btDoor'] = material('btDoor', '#3e6a86', 0.6)
M['btDry'] = scenery_rock('btDry', '#b5a990')
M['btPave'] = material('btPave', '#cbc0a8', 0.95, vary='#c0b59c', vary_scale=60, bump=0.25, bump_scale=600)
M['btOlive'] = material('btOlive', '#7d8d59', 0.85, vary='#6f7e4e', vary_scale=30, bump=0.35, bump_scale=120)
M['btVine'] = material('btVine', '#62783e', 0.85, vary='#566b37', vary_scale=30, bump=0.3, bump_scale=120)
M['btWater'] = material('btWater', '#5a9ea6', 0.1)
M['btBallast'] = material('btBallast', '#8e887d', 0.95, vary='#847e73', vary_scale=200, bump=0.4, bump_scale=900)
M['btSleeper'] = material('btSleeper', '#5a4634', 0.85)
M['btRail'] = material('btRail', '#55534f', 0.45, metallic=0.6)

HC = (10.0, 140.0)                                    # the hill's centre, far behind: the terraces curve round it
U0, TW, RH = 168.0, 9.0, 1.2                          # where the valley floor ends, a terrace's width, a riser's height
VT = 2.8                                              # the village starts this many terraces up
YRAIL = -38.0                                         # the railway along the valley floor


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def terr(xm, ym):
    """How many terraces up from the valley floor this spot is (fractional)."""
    u = math.hypot(xm - HC[0], ym - HC[1]) + 2.2 * mnoise.noise(Vector((xm * 0.045, ym * 0.045, 0.7)))
    return (U0 - u) / TW


def rim_blend(xm, ym):
    """0 inside, 1 at the rim: the terraces melt into a smooth slope there."""
    return sst(REACH_M - 7.0, REACH_M - 2.5, math.hypot(xm - PL.ox, ym - PL.oy))


def height_m(xm, ym):
    t = terr(xm, ym)
    if t <= 0.0:
        return 0.0
    n = math.floor(t)
    stepped = RH * (n + sst(0.0, 0.08, t - n))
    smooth = RH * (t + 0.5 * min(1.0, t))             # the terraces' mean slope, from 0 at the valley floor
    b = rim_blend(xm, ym)
    return stepped * (1.0 - b) + smooth * b


# ------------------------------------------------------------------ the ground: terraces, risers of dry stone, lanes, the valley
class Hill(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            t = terr(xm, ym)
            if t > 0.0 and (t - math.floor(t)) < 0.1 and rim_blend(xm, ym) < 0.5:
                return IDRY
            if t >= VT:
                return IPAVE
        return Land.pick(self, z, nzv, x, y)


land = Hill(base=lambda x, y: height_m(*to_m(x, y)) * S, grass=('#a39c60', '#b0a86d'), earth='#9b7b58', cut='#80684c')
IDRY = land.mat(M['btDry'])
IPAVE = land.mat(M['btPave'])
land.build()
K = Kit(PL)


def hz(xm, ym):
    """The finished ground's height in metres."""
    return land.z(*PL.xy(xm, ym)) / S


def downslope(xm, ym):
    a = math.atan2(ym - HC[1], xm - HC[0])
    return math.cos(a), math.sin(a)


def on_terrace(n, xm, f=0.55):
    """The point on terrace n's middle (fraction f across it) at x = xm, ignoring the wobble."""
    u = U0 - (n + f) * TW
    return xm, HC[1] - math.sqrt(max(0.0, u * u - (xm - HC[0]) ** 2))


# ------------------------------------------------------------------ the village houses
def house(cx, cy, w, d, h, role, dome, seed):
    hr = random.Random(seed)
    nx, ny = downslope(cx, cy)
    tx, ty = -ny, nx
    out = [(cx + sx * tx * w / 2 + sy * nx * d / 2, cy + sx * ty * w / 2 + sy * ny * d / 2) for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    zs = [hz(px, py) for px, py in out] + [hz(cx, cy)]
    z0, z1 = min(zs) - 0.4, max(zs) + h
    K.solid(role, out, z0, z1)
    K.band('trim', out, z1 - 0.3, z1 + 0.3, 0.15)
    fx, fy = cx + nx * d / 2, cy + ny * d / 2           # the front, facing down the hill
    zf = hz(fx + nx * 0.6, fy + ny * 0.6)
    floors = max(1, int((z1 - zf) / 3.3))
    shape = hr.choice(('pointed', 'round', 'round'))
    for fl in range(floors):
        zw = zf + 0.9 + 3.3 * fl
        for u in ((-w * 0.3, 0.0, w * 0.3) if w > 7.5 else (-w * 0.22, w * 0.22)):
            if fl == 0 and abs(u) < 0.1:
                continue
            K.opening('dark', fx + tx * u, fy + ty * u, zw, 0.9, 1.5, nx, ny, shape, 0.25)
    K.opening('door', fx, fy, zf, 1.2, 2.3, nx, ny, 'round', 0.25)
    for sx in (-1, 1):                                # a window in each side wall
        sxp, syp = cx + sx * tx * w / 2, cy + sx * ty * w / 2
        K.opening('dark', sxp, syp, max(zs) + 0.9, 0.8, 1.3, sx * tx, sx * ty, shape, 0.25)
    if dome:
        r = min(w, d) * 0.3
        lathe(f'btDome{seed}', M['btLime'], [(r * math.cos(math.radians(a)) * S, (z1 + 0.25 + 0.72 * r * math.sin(math.radians(a))) * S) for a in range(0, 91, 10)] + [(0.0, (z1 + 0.25 + 0.72 * r) * S)],
              PL.p(cx - nx * d * 0.1, cy - ny * d * 0.1, 0.0), segs=32, smooth=True)
    return z0, z1


# the mosque at the top of the village: its hall, dome and minaret
QX, QY = 6.0, 33.0
qn = downslope(QX, QY)
qz0, qz1 = house(QX, QY, 12.0, 9.0, 6.0, 'stone3', False, 900)
K.dome(QX - qn[0] * 0.5, QY - qn[1] * 0.5, qz1 - 0.1, 3.6, 3.4, M['btLime'], drum=0.9, drum_mat=M['btStone3'], cornice_mat=M['btTrim'], name='btMosqueDome')
MNX, MNY = QX + 7.4, QY + 3.0
mz = hz(MNX, MNY) - 0.4
lathe('btMinaret', M['btStone3'], [(1.25 * S, mz * S), (1.1 * S, (mz + 13.5) * S), (0.0, (mz + 13.5) * S)], PL.p(MNX, MNY, 0.0), segs=28)
lathe('btBalcony', M['btTrim'], [(1.75 * S, (mz + 13.1) * S), (1.75 * S, (mz + 13.7) * S), (0.0, (mz + 13.7) * S)], PL.p(MNX, MNY, 0.0), segs=28)
lathe('btMinaretTop', M['btStone3'], [(0.85 * S, (mz + 13.7) * S), (0.85 * S, (mz + 16.0) * S), (0.0, (mz + 16.0) * S)], PL.p(MNX, MNY, 0.0), segs=24)
lathe('btMinaretCap', M['btLime'], [(0.95 * S * math.cos(math.radians(a)), (mz + 16.0 + 1.1 * math.sin(math.radians(a))) * S) for a in range(0, 91, 15)] + [(0.0, (mz + 17.1) * S)],
      PL.p(MNX, MNY, 0.0), segs=24, smooth=True)
K.box('trim', MNX - 0.06, MNY - 0.06, MNX + 0.06, MNY + 0.06, mz + 17.0, mz + 18.0)
K.blob('trim', MNX, MNY, mz + 17.7, 0.2)

# the Roman spring pool on its terrace, the spring house behind it
PX0, PY0 = on_terrace(2, -9.0, 0.55)
pn = downslope(PX0, PY0)
pt = (-pn[1], pn[0])
PW, PD = 9.0, 4.6
pool = [(PX0 + sx * pt[0] * PW / 2 + sy * pn[0] * PD / 2, PY0 + sx * pt[1] * PW / 2 + sy * pn[1] * PD / 2) for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
pz = hz(PX0, PY0)
K.band('trim', pool, pz - 0.5, pz + 0.55, 0.55)
K.solid('water', pool, pz - 0.5, pz + 0.3)
SHX, SHY = PX0 - pn[0] * 5.0, PY0 - pn[1] * 5.0
house(SHX, SHY, 4.0, 3.0, 2.6, 'stone2', True, 901)

# the village: houses stacked up the hill, faced down it
HOUSES = []
for j in range(-1, 9):
    for i in range(-7, 8):
        cx = i * 8.2 + (j % 2) * 4.1 + rng.uniform(-1.3, 1.3)
        cy = j * 7.4 + rng.uniform(-1.2, 1.2)
        w, d = rng.uniform(7.0, 10.5), rng.uniform(6.0, 8.5)
        if terr(cx, cy) < VT + 0.15 or PL.r(cx, cy) + 0.62 * math.hypot(w, d) > REACH_M - 1.2:
            continue
        if math.hypot(cx - QX, cy - QY) < 11.5 or math.hypot(cx - MNX, cy - MNY) < 5.5 or math.hypot(cx - SHX, cy - SHY) < 7.0:
            continue
        if any(math.hypot(cx - hx, cy - hy) < 0.42 * (math.hypot(w, d) + hs) + 0.4 for hx, hy, hs in HOUSES):
            continue
        role = rng.choice(('stone', 'stone', 'stone2', 'stone3'))
        h = rng.choice((3.6, 6.6, 6.6, 4.2))
        house(cx, cy, w, d, h, role, rng.random() < 0.55, 100 + len(HOUSES))
        HOUSES.append((cx, cy, math.hypot(w, d)))

# ------------------------------------------------------------------ olives in groups and rows of vines on the terraces
VINES = ((1, -52.0, -12.0), (0, 14.0, 52.0))         # (terrace, from x, to x) planted with vines


def terrace_ok(x, y, edge=0.15):
    t = terr(x, y)
    return 0.0 < t < VT - 0.1 and edge < t - math.floor(t) < 0.93 and math.hypot(x - PX0, y - PY0) > 7.5 and rim_blend(x, y) < 0.2


def olive(x, y, k):
    z = hz(x, y)
    h = rng.uniform(3.0, 4.0)
    tube(f'btOliveTrunk{k}', M['trunk'], [PL.p(x, y, z - 0.2), PL.p(x + 0.3, y, z + h * 0.45), PL.p(x - 0.1, y + 0.2, z + h * 0.7)], 0.22 * S)
    for q in range(3):
        a = rng.uniform(0.0, 2 * math.pi)
        K.blob('olive', x + 0.8 * math.cos(a), y + 0.8 * math.sin(a), z + h * 0.8 + rng.uniform(-0.2, 0.3), rng.uniform(1.4, 1.8), 0.75)


k = 0
for n in range(0, 3):                                 # olives in clumps along each terrace, vines in short patches
    x = -54.0 + rng.uniform(0.0, 6.0)
    while x < 54.0:
        vine = any(n == vn and a < x < b for vn, a, b in VINES)
        if vine:
            for f in (0.3, 0.5, 0.7):
                for dx in (0.0, 2.9):
                    px, py = on_terrace(n, x + dx, f)
                    if terrace_ok(px, py) and PL.r(px, py) < REACH_M - 3.0:
                        ang = math.atan2(*reversed(downslope(px, py))) + math.pi / 2
                        z = hz(px, py)
                        K.turned_box('vine', px, py, 2.5, 0.7, z - 0.2, z + 0.95, ang)
            x += rng.uniform(10.0, 14.0)
            continue
        cnt = rng.randint(4, 7)
        for q in range(cnt):
            px, py = on_terrace(n, x + rng.uniform(-3.2, 3.2), rng.uniform(0.3, 0.75))
            if terrace_ok(px, py, 0.2) and PL.r(px, py) < REACH_M - 3.5:
                olive(px, py, k)
                k += 1
        x += rng.uniform(11.0, 16.0)

# ------------------------------------------------------------------ the valley: the railway, gardens, fig groups
K.railway(-70.0, YRAIL, 70.0, YRAIL, M['btBallast'], sleeper='sleeper', rail='rail', gauge=1.8)


def off_rail(x, y, r):
    xm, ym = to_m(x, y)
    return abs(ym - YRAIL) < 4.0 + r / S or terr(xm, ym) > -0.05


for (gx, gy, gr), seed in (((-22.0, -31.0, 4.5), 71), ((24.0, -30.0, 4.0), 72)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.045, density=1.6, cap=24, seed=seed, gaps=0.08, edge=0.12,
         colours=('#5f8238', '#6d8f40', '#557533'), avoid=off_rail)


def garden(x, y):
    xm, ym = to_m(x, y)
    return 1.0 if terr(xm, ym) < -0.08 and abs(ym - YRAIL) > 3.6 else -1.0


grass_drifts(land, area=garden, size=0.02, density=2.4, cap=520, seed=73, colours=('#6a8a3a', '#7a9844', '#5d7a34'))


def dry_clear(x, y, r):
    xm, ym = to_m(x, y)
    t = terr(xm, ym)
    return t < 0.0 or t > VT - 0.1 or (t - math.floor(t)) < 0.14 or math.hypot(xm - PX0, ym - PY0) < 7.0


grass_drifts(land, area=None, size=0.02, density=1.6, cap=620, seed=74, colours=('#9b9658', '#aca465', '#8a874e'), avoid=dry_clear)

# ------------------------------------------------------------------ people in the lanes, at the pool, on the terraces
spots = []
for x, y in ((PX0 + pn[0] * 3.6, PY0 + pn[1] * 3.6), on_terrace(0, -20.0, 0.5), on_terrace(1, 22.0, 0.5), on_terrace(0, 4.0, 0.5)):
    spots.append((x, y, hz(x, y)))
srng = random.Random(5)
tries = 0
while len(spots) < 9 and tries < 400:
    tries += 1
    x, y = srng.uniform(-35.0, 35.0), srng.uniform(-2.0, 40.0)
    t = terr(x, y)
    if t < VT + 0.1 or (t - math.floor(t)) < 0.15 or PL.r(x, y) > REACH_M - 4.0:
        continue
    if any(math.hypot(x - hx, y - hy) < 0.55 * hs + 0.8 for hx, hy, hs in HOUSES) or math.hypot(x - QX, y - QY) < 9.0:
        continue
    spots.append((x, y, hz(x, y)))
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1873)

K.build({'stone': M['btStone'], 'stone2': M['btStone2'], 'stone3': M['btStone3'], 'trim': M['btTrim'], 'dark': M['btDark'], 'door': M['btDoor'],
         'water': M['btWater'], 'olive': M['btOlive'], 'vine': M['btVine'], 'sleeper': M['btSleeper'], 'rail': M['btRail']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('battir-land-of-olives-and-vines')
