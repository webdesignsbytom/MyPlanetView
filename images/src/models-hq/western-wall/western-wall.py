# The Western Wall in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the great
# wall facing the plaza, block by block in warm Jerusalem limestone: seven courses of huge Herodian
# ashlars with their drafted margins and raised bosses, four of the Early Islamic courses above, then the
# small Ottoman courses to the top; capers and hyssop growing from its joints. At its left end the great
# arch of Wilson's Arch under the buildings of the Chain Gate street and their square minaret; at its
# right the covered wooden ramp of the Mughrabi Bridge climbing on its trestles to the gate in the top of
# the wall, and the ruins of the archaeological park below. The plaza in pale stone before it: the prayer
# area by the wall behind its low fence, the partition, lamps, people. Above and behind the wall the
# Temple Mount: the Dome of the Rock on its raised platform behind its arcade, the octagon in white marble
# below and blue tiles above, the tiled drum and the gold dome; Al-Aqsa's portico and grey dome to the
# right; olive and cypress clumps. Stone houses of the Old City with their little domes round the sides;
# the paving fraying out before the rim.
# Liberties: the Mount drawn close behind the wall and the Dome of the Rock and Al-Aqsa much smaller than
# they are, so both show over the wall; the ramp shorter and steeper than it is.
# Run: blender -b --factory-startup -P western-wall.py -- western-wall-1024.png 1024 western-wall.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise
import hq

setup(base=False)
rng = random.Random(1967)
PL = Plan(0.033, origin=(2.0, 1.0))
S = PL.S
WY, WX0, WX1 = -4.0, -22.0, 38.0                  # the wall's face, its ends
LX = -24.0                                        # the Mount's west edge north of the wall
MT, UP = 16.5, 2.0                                # the Mount's level over the plaza, the Dome's platform over it
DX0, DY0, DX1, DY1 = -15.0, 8.0, 5.0, 30.0        # the Dome of the Rock's raised platform
DCX, DCY = -5.0, 19.5

M['wwJoint'] = material('wwJoint', '#8d7c60', 0.95)
for k, (c, v) in enumerate((('#e2cfa6', '#d9c49b'), ('#d6c196', '#ccb68b'), ('#e9dbb9', '#dfd0ad'), ('#e6d6b2', '#dccba6'))):
    M[f'wwAsh{k}'] = material(f'wwAsh{k}', c, 0.88, vary=v, vary_scale=30, bump=0.7, bump_scale=260)
M['wwStone'] = material('wwStone', '#e4d6b8', 0.88, vary='#d8c9a8', vary_scale=24, bump=0.3, bump_scale=240)
M['wwStone2'] = material('wwStone2', '#d8c7a4', 0.88, vary='#cdbb97', vary_scale=24, bump=0.3, bump_scale=240)
M['wwMarble'] = material('wwMarble', '#ece8df', 0.5, vary='#e2ddd2', vary_scale=40)
M['wwBlue'] = material('wwBlue', '#2f5f9e', 0.45, vary='#3c78a8', vary_scale=90, bump=0.25, bump_scale=600)
M['wwBlueTrim'] = material('wwBlueTrim', '#d8cfa8', 0.6)
M['wwGold'] = material('wwGold', '#d9a93a', 0.28, vary='#cf9d31', vary_scale=30, metallic=1.0)
M['wwLead'] = material('wwLead', '#8e959b', 0.45, vary='#868d93', vary_scale=30, metallic=0.4)
M['wwShade'] = material('wwShade', '#2f2a25', 0.9)
M['wwGlass'] = material('wwGlass', '#3b4450', 0.25)
M['wwWood'] = material('wwWood', '#7a5a3a', 0.7, vary='#6c4f33', vary_scale=30)
M['wwWoodDark'] = material('wwWoodDark', '#5b4029', 0.7)
M['wwRoof'] = material('wwRoof', '#9a8f80', 0.5, metallic=0.3)
M['wwIron'] = material('wwIron', '#3d3b39', 0.5, metallic=0.4)
M['wwScreen'] = material('wwScreen', '#e8e1d2', 0.8)
M['wwDoor'] = material('wwDoor', '#4f6b4a', 0.6)
M['wwCaper'] = material('wwCaper', '#5f7f3a', 0.8, vary='#6f8f46', vary_scale=60)
M['wwHyssop'] = material('wwHyssop', '#8a9a6a', 0.85, vary='#97a576', vary_scale=60)
M['wwLamp'] = material('wwLamp', '#f3e6b0', 0.4)
OLIVES = ('#76855f', '#86926f', '#6a7756')
CYPRESS = ('#2f4a2a', '#36522f', '#2a4226')


def nz(x, y, s):
    return noise.noise(Vector((x, y, s)))


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: the plaza, the Mount raised behind the wall and falling away before the back rim
def mount(mx, my):
    """How far up the Mount a point stands, 0 on the plaza to 1 on the Mount."""
    return smooth((my - (WY + 0.6)) / 1.4) * smooth((mx - (LX - 0.5)) / 0.9)


def base(x, y):
    mx, my = to_m(x, y)
    fall = 1.0 - smooth((math.hypot(x, y) - 1.16) / 0.24)
    h = MT * mount(mx, my)
    h += UP * smooth((mx - DX0 + 0.5) / 0.4) * smooth((DX1 + 0.5 - mx) / 0.4) * smooth((my - DY0 + 0.5) / 0.4) * smooth((DY1 + 0.5 - my) / 0.4)
    return h * fall * S


PARK = (31.0, -26.0, 44.0, -4.6)
TREES = ((-18.5, 3.5, 3.5, 'broadleaf'), (12.0, 29.0, 4.0, 'broadleaf'), (24.0, 21.0, 3.6, 'broadleaf'), (-19.0, 24.0, 3.0, 'conifer'),
         (8.0, 4.5, 2.6, 'conifer'), (36.0, -16.0, 4.0, 'broadleaf'), (-13.0, -35.0, 3.4, 'broadleaf'), (13.0, -37.0, 2.8, 'conifer'),
         (32.0, 6.0, 2.4, 'conifer'), (-37.5, -11.5, 2.6, 'olive'))


class Ground(Land):
    def pick(self, z, nzv, x, y):
        mx, my = to_m(x, y)
        r = math.hypot(x, y)
        if mount(mx, my) > 0.5:
            if r > 1.15 or any(math.hypot(mx - cx, my - cy) < cr + 1.0 for cx, cy, cr, _ in TREES):
                return 0
            return self.i['mpave'] if nz(mx * 0.08, my * 0.08, 3.0) < 0.3 else 0
        if PARK[0] < mx < PARK[2] and PARK[1] < my < PARK[3]:
            return self.i['dirt'] if nzv < 0.55 else 0
        if any(math.hypot(mx - cx, my - cy) < cr + 0.8 for cx, cy, cr, _ in TREES):
            return 0
        t = r + 0.07 * nz(mx * 0.15, my * 0.15, 5.0)
        if t < 1.27:
            return self.i['pave']
        return self.i['dirt'] if t < 1.37 else 0


land = Ground(base=base, grass=('#8b9a55', '#93a05c'), earth='#b99c72')
land.i = {'pave': land.mat(banded(material('wwPave', '#e3d7bd', 0.9, vary='#d6c9ad', vary_scale=18, bump=0.3, bump_scale=300), 'X', 0.314 / (1.2 * S), 0.25)),
          'mpave': land.mat(material('wwMPave', '#ddd0b3', 0.9, vary='#d0c3a6', vary_scale=18, bump=0.3, bump_scale=300)),
          'dirt': land.mat(material('wwDirt', '#b99c72', 0.95, vary='#ad9068', vary_scale=30, bump=0.4, bump_scale=200))}
land.build()
K = Kit(PL)


def face(role, x, y, nx, ny, u0, u1, z0, z1, d):
    K.relief(role, x, y, nx, ny, -0.1, d, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def dome(name, mat, x, y, z, r, prof, segs=32):
    """A dome of profile prof ((radius, height) as fractions of r), its foot at z."""
    lathe(name, mat, [(a * r * S, b * r * S) for a, b in prof], PL.p(x, y, z), segs=segs, smooth=True)


HEMI = [(math.cos(t * math.pi / 16), math.sin(t * math.pi / 16)) for t in range(8)] + [(0.0, 1.0)]
POINTED = [(1.0, 0.0), (1.02, 0.18), (0.99, 0.4), (0.9, 0.62), (0.73, 0.83), (0.5, 1.0), (0.26, 1.1), (0.08, 1.15), (0.0, 1.16)]

# ------------------------------------------------------------------ the wall, block by block: Herodian, Early Islamic and Ottoman courses
COURSES = [(1.15, 2.6, 6.5, 'H')] * 7 + [(0.95, 1.4, 2.6, 'U')] * 4 + [(0.52, 0.7, 1.4, 'O')] * 14
WH = sum(c[0] for c in COURSES)
JOINTS = []


def ashlar(x0, x1, y, skip):
    """Lays the courses on a wall face at y facing -y from x0 to x1, leaving out blocks where skip(x, z)."""
    z = 0.0
    for h, l0, l1, kind in COURSES:
        x = x0 - rng.uniform(0.0, l0)
        g = {'H': 0.13, 'U': 0.11, 'O': 0.09}[kind]
        while x < x1:
            l = rng.uniform(l0, l1)
            a, b = max(x, x0), min(x + l, x1)
            if b - a > 0.3 and not skip((a + b) / 2, z + h / 2):
                role = rng.choice({'H': ('ash0', 'ash1', 'ash2'), 'U': ('ash1', 'ash3'), 'O': ('ash3', 'ash0', 'ash2')}[kind])
                out = {'H': 0.1, 'U': rng.uniform(0.1, 0.17), 'O': rng.uniform(0.08, 0.13)}[kind]
                K.box(role, a + g / 2, y - out, b - g / 2, y + 0.15, z + g / 2, z + h - g / 2)
                if kind == 'H':                                                      # the drafted margin round a raised boss
                    K.box(role, a + 0.2, y - out - 0.08, b - 0.2, y - out + 0.05, z + 0.2, z + h - 0.2)
                JOINTS.append((b, z + h, kind))
            x += l
        z += h


def wall_skip(x, z):
    return 26.6 < x < 29.9 and z > MT - 0.3


K.box('joint', WX0, WY, WX1, WY + 3.0, -0.3, WH - 0.05)
ashlar(WX0, WX1, WY, wall_skip)
K.box('ash3', WX0 - 0.1, WY - 0.2, WX1, WY + 3.1, WH - 0.05, WH + 0.25)         # the coping
K.opening('shade', 28.25, WY, MT - 0.1, 3.0, 2.7, 0.0, -1.0, 'rect', 0.05)        # the Mughrabi Gate, its little gatehouse over it
K.box('stone', 26.3, WY - 0.3, 30.2, WY + 2.6, WH + 0.25, WH + 2.4)
K.hip('lead', 26.3, WY - 0.3, 30.2, WY + 2.6, WH + 2.35, 1.0, 0.25)
K.window(28.25, WY - 0.3, WH + 0.8, 0.8, 1.0, 0.0, -1.0, 'round', frame='stone', glass='shade', sill=False, bars=False)

# capers in drooping clumps and hyssop tufts growing from the joints
spots = rng.sample(JOINTS, 120)
for k, (x, z, kind) in enumerate(spots):
    if wall_skip(x, z) or z > WH - 0.4:
        continue
    if k % 3 == 0 or kind == 'H':
        for _ in range(rng.randint(2, 4)):
            K.blob('hyssop', x + rng.uniform(-0.3, 0.3), WY - 0.25, z + rng.uniform(-0.1, 0.2), rng.uniform(0.16, 0.26), 1.2)
        continue
    n = rng.randint(4, 7)
    for j in range(n):
        dx, dz = rng.uniform(-0.6, 0.6), -abs(rng.gauss(0.0, 0.35))
        K.blob('caper', x + dx, WY - 0.35 - rng.uniform(0.0, 0.3), z + dz, rng.uniform(0.25, 0.45), 0.8)
    for j in range(2):
        a = rng.uniform(-0.8, 0.8)
        tube(f'caperStem{k}{j}', M['wwCaper'], [PL.p(x, WY - 0.3, z), PL.p(x + a * 0.6, WY - 0.6, z - 0.3), PL.p(x + a, WY - 0.55, z - 0.9)], 0.06 * S)

# ------------------------------------------------------------------ Wilson's Arch under the Chain Gate street's buildings, and their minaret
AX0, AX1, AY0, AY1, AH = -36.0, WX0 + 0.2, WY - 0.6, 4.0, WH + 0.6
ACX = (AX0 + AX1) / 2
K.box('joint', AX0, AY0, AX1, AY1, -0.3, AH)
K.opening('shade', ACX, AY0, 0.0, 10.0, 10.5, 0.0, -1.0, 'round', 0.05)


def arch_skip(x, z):
    return abs(x - ACX) < 6.1 and z < 5.6 + math.sqrt(max(0.0, 37.2 - (x - ACX) ** 2))


ashlar(AX0, AX1, AY0, arch_skip)
K.relief('ash1', ACX, AY0, 0.0, -1.0, -0.1, 0.35, K.arch_band(12.0, 11.6, 10.0, 10.5, 'round'))
K.box('stone', AX0 - 0.15, AY0 + 0.05, AX0 + 0.5, AY1, -0.3, WH)                     # its west side in plain stone
K.box('stone', AX0 - 0.35, AY0 - 0.3, AX1, AY1 + 0.2, WH - 0.05, AH + 0.4)
for y in (-1.0, 2.0):
    for z in (5.0, 11.0, 15.5):
        K.window(AX0 - 0.15, y, z, 0.9, 1.6, -1.0, 0.0, 'round', frame='stone', glass='glass', sill=False)
dome('archDome', M['wwStone'], -27.0, 0.5, AH + 0.3, 2.2, HEMI)
MX, MY = -33.5, 1.2
K.box('stone', MX - 1.8, MY - 1.8, MX + 1.8, MY + 1.8, AH, AH + 9.0)
K.band('stone', [(MX - 1.8, MY - 1.8), (MX + 1.8, MY - 1.8), (MX + 1.8, MY + 1.8), (MX - 1.8, MY + 1.8)], AH + 8.6, AH + 9.0, 0.6)
K.merlons([(MX - 2.3, MY - 2.3), (MX + 2.3, MY - 2.3), (MX + 2.3, MY + 2.3), (MX - 2.3, MY + 2.3)], AH + 9.0, w=0.45, h=0.7, step=0.9, depth=0.3, role='stone')
K.box('stone', MX - 1.2, MY - 1.2, MX + 1.2, MY + 1.2, AH + 9.0, AH + 12.0)
dome('minaretDome', M['wwLead'], MX, MY, AH + 12.0, 1.3, POINTED, 20)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
    for z in (AH + 2.0, AH + 5.6):
        K.window(MX + nx * 1.8, MY + ny * 1.8, z, 0.6, 1.5, nx, ny, 'round', frame='stone', glass='shade', sill=False, bars=False)
    K.window(MX + nx * 1.2, MY + ny * 1.2, AH + 9.7, 0.55, 1.3, nx, ny, 'round', frame='stone', glass='shade', sill=False, bars=False)
K.box('ash1', LX - 0.6, WY + 0.5, LX + 0.6, 24.0, -0.3, MT + 0.9)                  # the Mount's north-west retaining wall

# ------------------------------------------------------------------ the Mughrabi Bridge: a covered wooden ramp on trestles to the gate
RX0, RX1, RY0, RY1, RZ0 = 26.6, 29.9, -29.0, WY - 0.3, 2.2


def deck(y):
    return RZ0 + (MT - RZ0) * (y - RY0) / (RY1 - RY0)


K.prism_x('wood', RX0, RX1, [(RY0, RZ0 - 0.45), (RY1, MT - 0.45), (RY1, MT), (RY0, RZ0)])
for x0, x1 in ((RX0 - 0.15, RX0), (RX1, RX1 + 0.15)):
    K.prism_x('wood', x0, x1, [(RY0, RZ0), (RY1, MT), (RY1, MT + 2.3), (RY0, RZ0 + 2.3)])
K.prism_x('roof', RX0 - 0.45, RX1 + 0.45, [(RY0 - 0.4, RZ0 + 2.45), (RY1, MT + 2.45), (RY1, MT + 2.7), (RY0 - 0.4, RZ0 + 2.7)])
for k in range(9):                                                                    # rails along the screens, posts and braces under the deck
    y = RY0 + 0.6 + k * 2.9
    for x in (RX0 - 0.22, RX1 + 0.22):
        K.box('woodDark', x - 0.12, y - 0.12, x + 0.12, y + 0.12, -0.2, deck(y) + 2.4)
    if deck(y) > 1.5:
        bar(f'brace{k}', M['wwWoodDark'], PL.p(RX0 - 0.22, y, 0.3), PL.p(RX0 - 0.22, y + 2.7, deck(y + 2.7) - 0.5), 0.12 * S)
for z in (0.8, 1.6):
    for x in (RX0 - 0.2, RX1 + 0.2):
        bar(f'rail{x:.0f}{z:.0f}', M['wwWoodDark'], PL.p(x, RY0, RZ0 + z), PL.p(x, RY1, MT + z), 0.07 * S)
for k in range(4):                                                                    # the steps up to the ramp's foot
    K.box('stone', RX0 - 0.6, RY0 - 1.6 - k * 0.55, RX1 + 0.6, RY0 + 0.2, -0.2, RZ0 - 0.55 * k - 0.4)

# ------------------------------------------------------------------ the archaeological park's ruins below the ramp
for x0, y0, x1, y1, h in ((31.5, -8.0, 38.5, -7.2, 1.4), (33.0, -14.0, 33.8, -8.0, 1.1), (35.5, -22.0, 41.0, -21.2, 0.9), (38.0, -14.0, 38.8, -9.0, 1.6),
                          (31.5, -18.5, 35.0, -17.8, 0.7)):
    K.box('ash1', x0, y0, x1, y1, -0.2, h)
for k in range(9):
    x, y = rng.uniform(32.0, 40.0), rng.uniform(-20.0, -6.0)
    K.turned_box(rng.choice(('ash0', 'ash1', 'ash2')), x, y, rng.uniform(1.2, 2.6), 1.0, -0.2, rng.uniform(0.7, 1.1), rng.uniform(0, math.pi))

# ------------------------------------------------------------------ the plaza: the prayer area's fence, the partition, lamps, stands
for x0, x1 in ((-21.0, -2.0), (4.0, 27.0)):
    K.box('stone2', x0, -15.12, x1, -14.88, 0.0, 0.8)
    K.box('stone', x0, -15.25, x1, -14.75, -0.2, 0.35)
K.box('screen', 17.9, WY - 11.0, 18.1, WY - 0.4, 0.0, 2.3)
for y in (-14.5, -11.0, -7.5):
    K.box('iron', 17.8, y - 0.1, 18.2, y + 0.1, 0.0, 2.5)
for x in (-18.0, -8.0, 9.0, 23.0):
    K.lamp(x, -15.8, h=4.5)
for k in range(10):
    x = -19.0 + 3.6 * k if k < 9 else 22.0
    K.box('woodDark', x - 0.4, -9.6, x + 0.4, -8.8, 0.0, 0.95)

# ------------------------------------------------------------------ the Temple Mount: the Dome of the Rock
for k in range(6):                                                                    # the steps and the arcade at the head of the platform
    K.box('stone', DCX - 6.5, DY0 - 0.6 - 0.45 * (5 - k), DCX + 6.5, DY0 + 0.3, MT - 0.3, MT + UP * (k + 1) / 6 + 0.05)
for x0, y0, x1, y1 in ((DX0 - 0.6, DY0 - 0.6, DX0, DY1 + 0.6), (DX1, DY0 - 0.6, DX1 + 0.6, DY1 + 0.6), (DX0, DY1, DX1, DY1 + 0.6),
                       (DX0, DY0 - 0.6, DCX - 6.5, DY0), (DCX + 6.5, DY0 - 0.6, DX1, DY0)):        # its edge walls
    K.box('stone', x0, y0, x1, y1, MT - 0.3, MT + UP + 0.35)
AZ = MT + UP
for k in range(5):
    K.box('marble', DCX - 6.2 + k * 3.1 - 0.35, DY0 + 0.2, DCX - 6.2 + k * 3.1 + 0.35, DY0 + 0.9, AZ, AZ + 3.6)
for k in range(4):
    K.relief('marble', DCX - 4.65 + k * 3.1, DY0 + 0.2, 0.0, -1.0, -0.7, 0.0, [(u, AZ + 2.2 + v) for u, v in K.arch_band(3.1, 1.9, 2.4, 1.4, 'round')])
K.box('marble', DCX - 6.6, DY0 + 0.15, DCX + 6.6, DY0 + 0.95, AZ + 3.6, AZ + 4.3)

RO = 9.5
OCT = [(DCX + RO * math.cos(math.radians(22.5 + 45 * k)), DCY + RO * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
K.solid('marble', OCT, AZ - 0.2, AZ + 3.4)
K.solid('blue', OCT, AZ + 3.4, AZ + 7.3)
K.band('blueTrim', OCT, AZ + 3.3, AZ + 3.6, 0.15)
K.band('blueTrim', OCT, AZ + 7.0, AZ + 7.4, 0.2)
K.band('blue', OCT, AZ + 7.25, AZ + 8.0, -0.4)
AP = RO * math.cos(math.radians(22.5))
HS = RO * math.sin(math.radians(22.5))
for k in range(8):                                                                    # each face: blind arches below, tiled windows above
    a = math.radians(45 * k)
    nx, ny = math.cos(a), math.sin(a)
    fx, fy = DCX + AP * nx, DCY + AP * ny
    for j in range(5):
        u = (j - 2) * HS * 0.38
        K.window(fx - ny * u, fy + nx * u, AZ + 4.4, 0.75, 1.9, nx, ny, 'round', frame='blueTrim', glass='glass', sill=False, bars=False, depth=0.2)
        K.opening('marble', fx - ny * u, fy + nx * u, AZ + 0.6, 0.95, 2.3, nx, ny, 'round', 0.12)
    if k in (3, 4, 5, 6):
        K.portal(fx, fy, AZ - 0.1, 1.6, 2.6, nx, ny, orders=1, shape='round', frame='marble', inner='marble', door='woodDark')
lathe('domeRoof', M['wwLead'], [((AP - 0.1) * S, 0.0), (6.6 * S, 1.5 * S), (6.6 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(DCX, DCY, AZ + 7.3), segs=48)
RD = 6.0
lathe('drum', M['wwBlue'], [(RD * S, 0.0), (RD * S, 4.6 * S), (0.0, 4.6 * S)], PL.p(DCX, DCY, AZ + 8.6), segs=48)
lathe('drumBand', M['wwBlueTrim'], [((RD + 0.25) * S, 0.0), ((RD + 0.25) * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(DCX, DCY, AZ + 13.0), segs=48)
for k in range(16):
    a = 2 * math.pi * k / 16
    K.window(DCX + RD * math.cos(a), DCY + RD * math.sin(a), AZ + 10.0, 0.7, 1.7, math.cos(a), math.sin(a), 'round', frame='blueTrim', glass='glass',
             sill=False, bars=False, depth=0.2)
dome('goldDome', M['wwGold'], DCX, DCY, AZ + 13.4, 6.3, POINTED, 64)
cylinder('domeFinial', M['wwGold'], 0.12 * S, 2.2 * S, PL.p(DCX, DCY, AZ + 13.4 + 6.3 * 1.16), segs=8)
K.blob('gold', DCX, DCY, AZ + 13.4 + 6.3 * 1.16 + 1.0, 0.35, 1.0)

# ------------------------------------------------------------------ Al-Aqsa: its portico facing the Dome, the hall, the grey dome over the qibla end
QX0, QX1, QY0, QY1, QH = 15.0, 29.0, 3.0, 15.0, 8.0
K.box('stone', QX0, QY0, QX1, QY1, MT - 0.3, MT + QH)
K.band('stone2', [(QX0, QY0), (QX1, QY0), (QX1, QY1), (QX0, QY1)], MT + QH - 0.5, MT + QH, 0.3)
K.box('stone2', QX0 - 2.4, QY0 + 0.5, QX0 + 0.2, QY1 - 0.5, MT - 0.3, MT + 6.2)
K.box('stone', QX0 - 2.6, QY0 + 0.3, QX0 + 0.2, QY1 - 0.3, MT + 6.2, MT + 6.7)
for k in range(7):
    K.window(QX0 - 2.4, QY0 + 1.4 + k * 1.53, MT, 1.05, 4.3, -1.0, 0.0, 'round', frame='stone', glass='shade', sill=False, bars=False)
for k in range(5):
    K.window(QX0 + 1.5 + k * 2.6, QY0, MT + 4.5, 0.9, 2.0, 0.0, -1.0, 'round', frame='stone2', glass='glass', sill=False)
for y0, y1 in ((QY0, (QY0 + QY1) / 2), ((QY0 + QY1) / 2, QY1)):
    K.prism_x('lead', QX0 + 0.2, QX1 - 3.0, [(y0 - 0.2, MT + QH - 0.05), (y1 + 0.2, MT + QH - 0.05), ((y0 + y1) / 2, MT + QH + 1.6)])
QDX, QDY = QX1 - 3.6, (QY0 + QY1) / 2
lathe('aqsaDrum', M['wwStone'], [(4.0 * S, 0.0), (4.0 * S, 2.6 * S), (0.0, 2.6 * S)], PL.p(QDX, QDY, MT + QH - 0.1), segs=40)
for k in range(10):
    a = 2 * math.pi * k / 10
    K.window(QDX + 4.0 * math.cos(a), QDY + 4.0 * math.sin(a), MT + QH + 0.6, 0.55, 1.3, math.cos(a), math.sin(a), 'round', frame='stone2', glass='glass',
             sill=False, bars=False, depth=0.2)
dome('aqsaDome', M['wwLead'], QDX, QDY, MT + QH + 2.5, 4.3, POINTED, 48)
cylinder('aqsaFinial', M['wwGold'], 0.1 * S, 1.6 * S, PL.p(QDX, QDY, MT + QH + 2.5 + 4.3 * 1.16), segs=8)


# ------------------------------------------------------------------ the Old City round the sides: stone houses with flat roofs and little domes
def mashrabiya(x, y, nx, ny, z):
    """A wooden box window standing out from a wall, its lattice front and little roof."""
    K.relief('wood', x, y, nx, ny, -0.1, 0.7, [(-0.8, z - 0.3), (0.8, z - 0.3), (0.8, z + 1.9), (-0.8, z + 1.9)])
    K.relief('woodDark', x, y, nx, ny, -0.1, 0.85, [(-0.95, z + 1.9), (0.95, z + 1.9), (0.95, z + 2.1), (-0.95, z + 2.1)])
    K.relief('woodDark', x, y, nx, ny, -0.1, 0.8, [(-0.9, z - 0.5), (0.9, z - 0.5), (0.9, z - 0.3), (-0.9, z - 0.3)])
    fx, fy = x + nx * 0.7, y + ny * 0.7
    K.opening('shade', fx, fy, z + 0.2, 1.2, 1.3, nx, ny, 'rect', 0.04)
    for u in (-0.3, 0.3):
        K.opening('wood', fx - ny * u, fy + nx * u, z + 0.2, 0.08, 1.3, nx, ny, 'rect', 0.08)
    for dz in (0.63, 1.06):
        K.opening('wood', fx, fy, z + dz, 1.2, 0.08, nx, ny, 'rect', 0.08)


def shutters(x, y, nx, ny, z):
    for s in (-1, 1):
        u = s * 0.78
        K.opening('door', x - ny * u, y + nx * u, z - 0.05, 0.42, 1.7, nx, ny, 'rect', 0.22)


def town_house(x0, y0, x1, y1, h, role, domes=1, z=0.0):
    trim = 'stone2' if role == 'stone' else 'stone'
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(role, x0, y0, x1, y1, z - 0.3, z + h)
    K.band(trim, outline, z + h - 0.1, z + h + 0.7, -0.3)
    nfl, n, ns = max(1, int(h / 3.4)), max(1, int((x1 - x0) / 2.2)), max(1, int((y1 - y0) / 2.4))
    for f in range(1, nfl):
        K.string_course(trim, outline, z + f * 3.4 - 0.2, 0.15, 0.25)
    for f in range(nfl):
        zf = z + 1.0 + f * 3.4
        top = f == nfl - 1 and nfl > 1
        for j in range(n):
            x = x0 + (x1 - x0) * (j + 0.5) / n
            if f == 0 and j == n // 2:
                K.portal(x, y0, z, 1.2, 2.3, 0.0, -1.0, orders=1, shape='round', frame=trim, inner=trim, door='door')
            elif top and j == n // 2:
                mashrabiya(x, y0, 0.0, -1.0, zf)
            else:
                K.window(x, y0, zf, 0.9, 1.6, 0.0, -1.0, 'round' if top else 'rect', frame=trim, glass='glass', sill=False)
                if (j + f) % 3 == 1:
                    shutters(x, y0, 0.0, -1.0, zf)
        for j in range(ns):
            y = y0 + (y1 - y0) * (j + 0.5) / ns
            if top and j == ns // 2:
                mashrabiya(x0, y, -1.0, 0.0, zf)
            else:
                K.window(x0, y, zf, 0.9, 1.6, -1.0, 0.0, 'rect', frame=trim, glass='glass', sill=False)
                if (j + f) % 3 == 0:
                    shutters(x0, y, -1.0, 0.0, zf)
    for k in range(domes):
        cx = x0 + (x1 - x0) * (k + 1) / (domes + 1)
        r = min(x1 - x0, y1 - y0) * 0.22
        dome(f'houseDome{x0:.0f}{y0:.0f}{k}', M['wwStone'], cx, (y0 + y1) / 2, z + h - 0.05, r, HEMI, 24)


for x0, y0, x1, y1, h, role, domes in ((-41.0, -3.0, -36.4, 6.0, 12.0, 'stone', 1), (-39.5, 6.5, -36.0, 15.0, 15.0, 'stone2', 1),
                                       (-35.4, 4.6, -25.0, 14.0, 14.5, 'stone', 2), (-35.0, 15.0, -26.0, 23.0, 16.5, 'stone2', 1),
                                       (-33.0, -24.0, -26.5, -17.0, 6.5, 'stone', 1), (-26.0, -29.0, -19.5, -20.0, 8.5, 'stone2', 1)):
    town_house(x0, y0, x1, y1, h, role, domes)

# ------------------------------------------------------------------ olives and cypresses in clumps, on the Mount and round the plaza
for k, (cx, cy, r, kind) in enumerate(TREES):
    if kind == 'conifer':
        wood(land, (*PL.xy(cx, cy), r * S), kind='conifer', size=0.03, density=1.6, cap=9, seed=61 + k, colours=CYPRESS)
    elif kind == 'olive':
        wood(land, (*PL.xy(cx, cy), r * S), kind='broadleaf', size=0.026, density=1.5, cap=8, seed=61 + k, colours=OLIVES)
    else:
        wood(land, (*PL.xy(cx, cy), r * S), kind='broadleaf', size=0.034, density=1.5, cap=14, seed=61 + k, colours=OLIVES)

PEOPLE = [(-20.0 + 1.25 * k + rng.uniform(-0.3, 0.3), -5.6 - rng.uniform(0.0, 2.2)) for k in range(30)]
PEOPLE += [(19.0 + 1.1 * k + rng.uniform(-0.2, 0.2), -5.6 - rng.uniform(0.0, 2.0)) for k in range(7)]
PEOPLE += [(-12.0, -11.0), (-3.0, -12.5), (7.0, -10.5), (13.0, -12.0), (0.5, -17.0), (-9.0, -21.0), (6.0, -24.0), (15.0, -19.5), (-4.0, -29.0),
           (10.0, -31.0), (21.0, -25.0), (-15.0, -26.0), (1.0, -35.0), (-17.0, -17.5), (24.0, -18.0), (-32.0, -8.5), (-27.5, -10.5),
           (-23.5, -13.0), (-33.5, -14.5), (-16.5, -22.5), (-12.0, -25.5)]
K.people(PEOPLE, PL.people_scale(1.5), seed=1967)
K.build({'joint': M['wwJoint'], 'ash0': M['wwAsh0'], 'ash1': M['wwAsh1'], 'ash2': M['wwAsh2'], 'ash3': M['wwAsh3'], 'stone': M['wwStone'],
         'stone2': M['wwStone2'], 'marble': M['wwMarble'], 'blue': M['wwBlue'], 'blueTrim': M['wwBlueTrim'], 'gold': M['wwGold'], 'lead': M['wwLead'],
         'shade': M['wwShade'], 'glass': M['wwGlass'], 'wood': M['wwWood'], 'woodDark': M['wwWoodDark'], 'roof': M['wwRoof'], 'iron': M['wwIron'],
         'screen': M['wwScreen'], 'door': M['wwDoor'], 'caper': M['wwCaper'], 'hyssop': M['wwHyssop'], 'lampGlass': M['wwLamp']}, name='westernWall')
render('western-wall')
