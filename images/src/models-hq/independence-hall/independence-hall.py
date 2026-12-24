# Independence Hall in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen
# from Independence Square, the tower in front: the State House of red Flemish-bond brick, its glazed
# headers darker, on a stone base course; its tall sash windows set back in white frames with their
# glazing bars, sills and marble flat arches with keystones; the stone belt course, the white cornice
# on its modillions; the roof in coursed slate up to the railed deck, the end walls carried up over it
# with their paired chimneys and the screen wall between them. The tower: its arched doorway with the
# fanlight between pilasters under an entablature, the Palladian window, the arched window over it, the
# cornice and balustrade with urns; then the white wooden steeple in its tiers, the square clock stage
# with a dial on each face, the octagonal belfry with its louvred arches between pilasters, the smaller
# octagon, the bell-shaped cap, the spire, the ball and the vane. The arcades to the two wings, brick
# arches on piers with white imposts and keystones; the wings with their windows and gabled end walls.
# Independence Square: the brick forecourt and walks with raised edges, lawns, grouped trees, benches,
# lamps and people.
# Run: blender -b --factory-startup -P independence-hall.py -- independence-hall-1024.png 1024 independence-hall.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise
import numpy as np

setup(base=False)
rng = random.Random(1776)


class HPlan(Plan):
    """A Plan in metres; set() puts a frame (origin in tile metres, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = HPlan(0.036)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.29):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.radians(32.0)                                  # the frame whose x runs straight across the picture
BA = TA + math.radians(12.0)                              # turned so the camera stands a little to the west
CB, SB = math.cos(BA), math.sin(BA)
YC = 2.0                                                  # the frame's y at the tile's centre


def T(x, y):
    """The plan's frame (metres) to tile units."""
    return (x * CB - (y - YC) * SB) * S, (x * SB + (y - YC) * CB) * S


def F(x, y):
    """Tile units to the plan's frame (metres)."""
    X, Y = x / S, y / S
    return X * CB + Y * SB, -X * SB + Y * CB + YC


# ------------------------------------------------------------------ the plan (frame metres, -y to the south, toward the camera)
MX, MY0, MY1 = 16.3, 0.0, 13.7                            # the State House: half-length, south and north fronts
Z1, ZE, ZD = 6.0, 12.0, 17.0                              # its belt course, eaves and roof deck
TX, TY0, TY1, ZT = 4.8, -7.4, 0.4, 22.0                   # the tower: half-width, south front, back, brick top
YT = (TY0 + 0.0) / 2                                      # the steeple's axis
AX0, AX1, AY0, AY1, ZA = 16.3, 25.3, 5.0, 11.0, 5.2       # the arcades (each side)
WX0, WX1, WY0, WY1, ZW = 25.3, 37.3, 3.7, 13.7, 10.8      # the wings (each side)
FOOT = []


def in_foot(x, y, m):
    return any(x0 - m < x < x1 + m and y0 - m < y < y1 + m for x0, y0, x1, y1 in FOOT)


land = Land(base=lambda x, y: 0.0005 * nz(x, y, 1.3) + 0.0002 * nz(x, y, 6.0), grass=('#6f9a45', '#79a34c'), earth='#6f9a45', cut='#6f9a45')
land.build()
ZC = land.z(0.0, 0.0) / S
PL.set(YC * SB, -YC * CB, BA, ZC)


def gz(fx, fy):
    return land.z(*T(fx, fy)) / S - ZC


# ------------------------------------------------------------------ materials
def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def flemish(n=512, courses=20):
    """Flemish bond: each course stretcher, header, stretcher, the next set over by half a brick; the
    headers glazed darker, every brick its own shade, pale lime joints. Returns the colours and the
    height (the joints pressed in)."""
    U, V = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
    c = np.floor(V * courses)
    t = U * 24.0 + (c % 2) * 1.5
    k = np.floor(t / 3.0)
    f = t - k * 3.0
    header = f >= 2.0
    fu = np.where(header, f - 2.0, f / 2.0)
    fv = V * courses - c
    h = (np.sin((k * 2 + header) * 12.9898 + c * 78.233) * 43758.5453) % 1.0
    img = np.empty((n, n, 3))
    img[:] = rgb('#9a3f2e')
    img *= (0.88 + 0.2 * h)[..., None]
    img[header] = rgb('#5e2f28') * (0.85 + 0.3 * h[header])[..., None]
    joint = (fu < 0.045) | (fu > 0.955) | (fv < 0.08) | (fv > 0.92)
    img[joint] = rgb('#bcad96')
    height = np.where(joint, 0.0, 0.85 + 0.15 * h)
    return img, np.repeat(height[..., None], 3, axis=2)


def image(name, img):
    hgt, wid, _ = img.shape
    im = bpy.data.images.new(name, wid, hgt, alpha=False)
    px = np.ones((hgt, wid, 4), np.float32)
    px[..., :3] = np.clip(img, 0.0, 1.0)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def brickwork(name, sx, sz):
    """The brick picture wrapped round the walls (sx metres across, sz high), its joints pressed in by a bump."""
    col, hgt = flemish()
    mat = material(name, '#ffffff', 0.82)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (sx * S), 1.0 / (sx * S), 1.0 / (sz * S))
    l.new(obj, mp.inputs['Vector'])
    texs = []
    for img, nm in ((col, name + 'Col'), (hgt, name + 'Hgt')):
        tx = n.new('ShaderNodeTexImage')
        tx.image, tx.projection, tx.projection_blend, tx.extension = image(nm, img), 'BOX', 0.2, 'REPEAT'
        if nm.endswith('Hgt'):
            tx.image.colorspace_settings.name = 'Non-Color'
        l.new(mp.outputs['Vector'], tx.inputs['Vector'])
        texs.append(tx)
    bsdf = n['Principled BSDF']
    l.new(texs[0].outputs['Color'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.8
    bump.inputs['Distance'].default_value = 0.0003
    l.new(texs[1].outputs['Color'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


MATS = {'brick': brickwork('ihBrick', 6.0, 3.0),
        'trim': cavity(material('ihTrim', '#f3f0e8', 0.55, vary='#ebe7dd', vary_scale=14.0), 0.02, 0.5),
        'stone': cavity(material('ihMarble', '#e4e0d6', 0.6, vary='#d9d4c9', vary_scale=30.0, bump=0.1, bump_scale=400.0), 0.02, 0.5),
        'slate': cavity(material('ihSlate', '#4f555d', 0.55, vary='#474c54', vary_scale=14.0, bump=0.12, bump_scale=220.0), 0.02, 0.55),
        'glass': material('ihGlass', '#36424c', 0.25),
        'shade': material('ihShade', '#2a2622', 0.9),
        'door': material('ihDoor', '#3f3328', 0.7),
        'dial': material('ihDial', '#f6f2e6', 0.5),
        'black': material('ihBlack', '#222326', 0.5),
        'gold': material('ihGold', '#d6aa45', 0.3, metallic=0.85),
        'walk': cavity(ashlar('ihWalk', '#a7644b', '#c4ae95', '#9a5a43', 0.4, 0.2, S), 0.01, 0.6),
        'iron': material('ihIron', '#2d2f31', 0.5, metallic=0.5),
        'wood': material('ihBench', '#7a5a3a', 0.7),
        'lampGlass': material('ihLampGlass', '#f3ead0', 0.4)}


# ------------------------------------------------------------------ the details, all standing proud or set back
def rel(role, x, y, nx, ny, d0, d1, pts):
    K.relief(role, x, y, nx, ny, d0, d1, pts)


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def arch_pts(u, w, z_spring, n=10, r_extra=0.0):
    """The top of an arch of width w round its centre u, from its springing, as (u, z) points left to right."""
    r = w / 2 + r_extra
    return [(u - r * math.cos(math.pi * j / n), z_spring + r * math.sin(math.pi * j / n)) for j in range(n + 1)]


def sash(x, y, z, w, h, nx, ny, cols=3, rows=4, key=True, arched=False):
    """A tall sash window: the glass set back in its white frame, the glazing bars, the sill, the marble flat
    arch with its keystone (or a round head with its own keystone)."""
    fw = 0.24
    top = z + h
    if arched:
        spring = z + h - w / 2
        glass = [(-w / 2, z), (w / 2, z)] + list(reversed(arch_pts(0.0, w, spring)))
        rel('glass', x, y, nx, ny, -0.1, 0.05, glass)
        ring = [(-w / 2 - fw, z), (-w / 2, z)] + arch_pts(0.0, w, spring) + [(w / 2, z), (w / 2 + fw, z)] + list(reversed(arch_pts(0.0, w, spring, r_extra=fw)))
        rel('trim', x, y, nx, ny, -0.1, 0.26, ring)
        top = spring + w / 2 + fw
    else:
        rel('glass', x, y, nx, ny, -0.1, 0.05, rect(-w / 2, z, w / 2, top))
        rel('trim', x, y, nx, ny, -0.1, 0.26, rect(-w / 2 - fw, z, -w / 2, top + fw))
        rel('trim', x, y, nx, ny, -0.1, 0.26, rect(w / 2, z, w / 2 + fw, top + fw))
        rel('trim', x, y, nx, ny, -0.1, 0.26, rect(-w / 2, top, w / 2, top + fw))
    for i in range(1, cols):
        u = -w / 2 + w * i / cols
        rel('trim', x, y, nx, ny, -0.1, 0.12, rect(u - 0.035, z, u + 0.035, (spring if arched else top) + (w / 2 * 0.9 if arched else 0.0)))
    hb = (spring - z) if arched else h
    for j in range(1, rows * 2):
        zz = z + hb * j / (rows * 2)
        t = 0.06 if j == rows else 0.035
        rel('trim', x, y, nx, ny, -0.1, 0.12 if j != rows else 0.16, rect(-w / 2, zz - t, w / 2, zz + t))
    rel('stone', x, y, nx, ny, -0.1, 0.36, rect(-w / 2 - 0.36, z - 0.24, w / 2 + 0.36, z))     # the sill
    if not key:
        return
    if arched:
        rel('stone', x, y, nx, ny, -0.1, 0.38, [(-0.26, top - 0.35), (0.26, top - 0.35), (0.34, top + 0.35), (-0.34, top + 0.35)])
    else:
        a = top + fw
        rel('stone', x, y, nx, ny, -0.1, 0.3, [(-w / 2 - 0.5, a), (w / 2 + 0.5, a), (w / 2 + 0.75, a + 0.65), (-w / 2 - 0.75, a + 0.65)])   # the flat arch
        rel('stone', x, y, nx, ny, -0.1, 0.4, [(-0.24, a - 0.05), (0.24, a - 0.05), (0.32, a + 0.85), (-0.32, a + 0.85)])                # its keystone


def face_windows(x0, y0, x1, y1, bays, skip=(), z_lo=1.3, z_hi=7.0, h_lo=3.4, h_hi=3.1, w=1.45):
    """Two storeys of sash windows along a face from (x0, y0) to (x1, y1), its outside to the right of that line."""
    L = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = ty, -tx
    for i in range(bays):
        if i in skip:
            continue
        t = (i + 0.5) / bays
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        sash(x, y, z_lo, w, h_lo, nx, ny)
        sash(x, y, z_hi, w, h_hi, nx, ny)


def modillions(x0, y0, x1, y1, z, out, step=0.75):
    """The little brackets under a cornice's soffit along a face, its outside to the right of the line."""
    L = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = ty, -tx
    for k in range(int(L / step)):
        u = (k + 0.5) * L / int(L / step)
        x, y = x0 + tx * u, y0 + ty * u
        rel('trim', x, y, nx, ny, 0.0, out * 0.8, rect(-0.13, z - 0.3, 0.13, z))


def dressings(ol, ze, belt=True):
    """The stone base course, the belt course and the white cornice."""
    K.band('stone', ol, -0.3, 0.9, 0.16)
    if belt:
        K.string_course('stone', ol, Z1, out=0.18, h=0.45)
    K.cornice('trim', ol, ze, out=0.75, h=1.0)


def flat_top(a0, a1, z0, d0, d1, z1, courses, lip=0.13):
    """A roof's profile (across, z) rising in coursed slate from eaves at a0 and a1 to a flat deck from d0 to d1."""
    def slope(a, d):
        pts = [(a, z0)]
        for i in range(courses):
            t0, t1 = i / courses, (i + 1) / courses
            pts.append((a + (d - a) * t0, z0 + (z1 - z0) * t0 + lip))
            pts.append((a + (d - a) * t1, z0 + (z1 - z0) * t1))
        return pts
    return slope(a0, d0) + list(reversed(slope(a1, d1)))


def lift(prof, dz):
    return [(a, z + dz) for a, z in prof]


def coping(prof, z_add=0.35, h=0.3):
    """The stone coping along a parapeted end wall's top (the roof's outline raised), as one strip."""
    top = [prof[0]] + [p for i, p in enumerate(prof[1:-1]) if i % 2 == 1] + [prof[-1]]
    return [(a, z + z_add) for a, z in top] + [(a, z + z_add + h) for a, z in reversed(top)]


def stack(x, y, z0, z1, w=1.9, d=1.1):
    K.box('brick', x - w / 2, y - d / 2, x + w / 2, y + d / 2, z0, z1)
    K.box('stone', x - w / 2 - 0.18, y - d / 2 - 0.18, x + w / 2 + 0.18, y + d / 2 + 0.18, z1, z1 + 0.35)
    K.box('stone', x - w / 2 - 0.1, y - d / 2 - 0.1, x + w / 2 + 0.1, y + d / 2 + 0.1, z1 - 1.0, z1 - 0.75)


# ------------------------------------------------------------------ the State House
ol = [(-MX, MY0), (MX, MY0), (MX, MY1), (-MX, MY1)]
K.box('brick', -MX, MY0, MX, MY1, -0.3, ZE)
dressings(ol, ZE)
face_windows(-MX, MY0, MX, MY0, 9, skip=(3, 4, 5))
face_windows(-MX, MY1, -MX, MY0, 4, skip=(0, 1))          # the west end's southern bays, the arcade hides the rest
modillions(-MX, MY0, MX, MY0, ZE - 1.0, 0.75)
modillions(-MX, MY1, -MX, MY0, ZE - 1.0, 0.75)
ROOF = flat_top(MY0 - 0.6, MY1 + 0.6, ZE - 0.05, 4.6, 9.1, ZD, 9)
K.prism_x('slate', -MX + 0.6, MX - 0.6, ROOF)
for sx in (-1.0, 1.0):                                     # the end walls carried up over the roof, the paired chimneys and the screen between
    xa, xb = sorted((sx * (MX - 0.7), sx * MX))
    K.prism_x('brick', xa, xb, lift(ROOF, 0.35))
    K.prism_x('stone', xa - 0.12, xb + 0.12, coping(ROOF))
    for yc in (3.4, 10.3):
        stack(sx * (MX - 0.95), yc, ZE, 21.0)
    K.box('brick', sx * (MX - 0.95) - 0.35, 3.4, sx * (MX - 0.95) + 0.35, 10.3, ZD, 19.6)
    K.box('stone', sx * (MX - 0.95) - 0.5, 3.4, sx * (MX - 0.95) + 0.5, 10.3, 19.6, 19.9)
K.parapet([(-12.5, 4.9), (12.5, 4.9), (12.5, 8.8), (-12.5, 8.8)], ZD + 0.05, closed=True, h=1.15, spacing=0.36, role='trim')   # the deck's railing
FOOT.append((-MX - 1.0, MY0 - 1.0, MX + 1.0, MY1 + 1.0))

# ------------------------------------------------------------------ the tower: doorway, Palladian window, arched window, cornice and balustrade
tol = [(-TX, TY0), (TX, TY0), (TX, TY1), (-TX, TY1)]
K.box('brick', -TX, TY0, TX, TY1, -0.3, ZT)
K.band('stone', tol, -0.3, 0.9, 0.16)
K.string_course('stone', tol, Z1, out=0.18, h=0.45)
K.string_course('stone', tol, 15.0, out=0.16, h=0.4)
K.cornice('trim', tol, ZT, out=0.7, h=1.0)
modillions(-TX, TY0, TX, TY0, ZT - 1.0, 0.7)
modillions(-TX, TY1, -TX, TY0, ZT - 1.0, 0.7)
modillions(TX, TY0, TX, TY1, ZT - 1.0, 0.7)
y = TY0
rel('door', 0.0, y, 0.0, -1.0, -0.1, 0.06, rect(-1.0, 0.0, 1.0, 3.3))                    # the doorway: its doors set back,
rel('black', 0.0, y, 0.0, -1.0, -0.1, 0.1, rect(-0.03, 0.0, 0.03, 3.3))
for u in (-0.5, 0.5):
    rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.1, rect(u - 0.34, 0.5, u + 0.34, 1.6))           # raised panels on them
    rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.1, rect(u - 0.34, 2.0, u + 0.34, 3.0))
rel('glass', 0.0, y, 0.0, -1.0, -0.1, 0.06, [(-1.0, 3.4), (1.0, 3.4)] + list(reversed(arch_pts(0.0, 2.0, 3.4))))   # the fanlight
for j in range(1, 6):
    a = math.pi * j / 6
    rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.1, [(0.0, 3.42), (0.98 * math.cos(a) - 0.04, 3.4 + 0.98 * math.sin(a)), (0.98 * math.cos(a) + 0.04, 3.4 + 0.98 * math.sin(a))])
rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.12, rect(-1.0, 3.3, 1.0, 3.42))
rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.3, [(-1.3, 0.0), (-1.0, 0.0)] + arch_pts(0.0, 2.0, 3.4) + [(1.0, 0.0), (1.3, 0.0)] + list(reversed(arch_pts(0.0, 2.0, 3.4, r_extra=0.3))))
for u in (-1.75, 1.75):                                    # the pilasters and entablature round it
    rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.34, rect(u - 0.3, 0.0, u + 0.3, 4.6))
    rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.44, rect(u - 0.38, 4.4, u + 0.38, 4.75))
rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.5, rect(-2.35, 4.75, 2.35, 5.4))
rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.62, rect(-2.5, 5.4, 2.5, 5.65))
ZP = 8.2                                                   # the Palladian window
sash(0.0, y, ZP, 1.7, 4.4, 0.0, -1.0, cols=3, rows=4, arched=True)
for u in (-1.95, 1.95):
    sash(u, y, ZP, 0.9, 3.0, 0.0, -1.0, cols=2, rows=3, key=False)
for u in (-1.2, 1.2, -2.7, 2.7):
    rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.32, rect(u - 0.17, ZP - 0.1, u + 0.17, ZP + 3.3))
for u0, u1 in ((-2.9, -1.0), (1.0, 2.9)):
    rel('trim', 0.0, y, 0.0, -1.0, -0.1, 0.38, rect(u0, ZP + 3.3, u1, ZP + 3.6))
sash(0.0, y, 16.2, 1.5, 3.3, 0.0, -1.0, cols=3, rows=3, arched=True)
for x_, y_, nx_, ny_ in ((-TX, -3.7, -1.0, 0.0), (TX, -3.7, 1.0, 0.0)):
    sash(x_, y_, 9.0, 1.4, 3.0, nx_, ny_)
    sash(x_, y_, 16.2, 1.3, 3.0, nx_, ny_, arched=True)
BAL = [(-TX + 0.35, TY0 + 0.35), (TX - 0.35, TY0 + 0.35), (TX - 0.35, TY1 - 0.6), (-TX + 0.35, TY1 - 0.6)]
K.parapet(BAL, ZT + 0.02, closed=True, h=1.1, spacing=0.34, role='trim')


def urn(x, y, z, s=1.0):
    pts = [(0.0, 0.0), (0.32, 0.0), (0.32, 0.18), (0.16, 0.3), (0.42, 0.75), (0.36, 1.05), (0.12, 1.2), (0.14, 1.4), (0.0, 1.55)]
    q = PL.p(x, y, z)
    lathe(f'urn{len(URNS)}', MATS['trim'], [(r * s * S, h * s * S) for r, h in pts], q, segs=16, smooth=True)
    URNS.append(q)


URNS = []
for x_, y_ in BAL:
    K.box('trim', x_ - 0.35, y_ - 0.35, x_ + 0.35, y_ + 0.35, ZT, ZT + 1.3)
    urn(x_, y_, ZT + 1.3)
FOOT.append((-TX - 1.0, TY0 - 1.0, TX + 1.0, TY1))

# ------------------------------------------------------------------ the steeple, white wood, in its tiers
Z_1 = ZT + 0.3                                            # the clock stage
H1 = 3.4
s1 = [(-H1, YT - H1), (H1, YT - H1), (H1, YT + H1), (-H1, YT + H1)]
K.solid('trim', s1, ZT - 0.5, Z_1 + 6.0)
K.band('trim', s1, Z_1, Z_1 + 0.6, 0.18)
K.cornice('trim', s1, Z_1 + 6.6, out=0.55, h=0.8)
ZK = Z_1 + 3.3
for (cx, cy, nx_, ny_) in ((0.0, YT - H1, 0.0, -1.0), (-H1, YT, -1.0, 0.0), (H1, YT, 1.0, 0.0), (0.0, YT + H1, 0.0, 1.0)):
    for u in (-H1 + 0.35, H1 - 0.35):                     # the corner pilasters
        rel('trim', cx, cy, nx_, ny_, -0.1, 0.3, rect(u - 0.32, Z_1 + 0.6, u + 0.32, Z_1 + 5.8))
    rel('trim', cx, cy, nx_, ny_, -0.1, 0.16, rect(-2.5, ZK - 2.5, 2.5, ZK + 2.5))             # the dial's square frame
    ring = [(2.05 * math.cos(2 * math.pi * k / 40), ZK + 2.05 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    rel('black', cx, cy, nx_, ny_, -0.1, 0.24, ring)
    rel('dial', cx, cy, nx_, ny_, -0.1, 0.3, [(1.8 * math.cos(2 * math.pi * k / 40), ZK + 1.8 * math.sin(2 * math.pi * k / 40)) for k in range(40)])
    for k in range(12):
        a = 2 * math.pi * k / 12
        c_, s_ = math.cos(a), math.sin(a)
        rel('black', cx, cy, nx_, ny_, -0.1, 0.36, [(1.45 * c_ - 0.07 * s_, ZK + 1.45 * s_ + 0.07 * c_), (1.72 * c_ - 0.07 * s_, ZK + 1.72 * s_ + 0.07 * c_),
                                                    (1.72 * c_ + 0.07 * s_, ZK + 1.72 * s_ - 0.07 * c_), (1.45 * c_ + 0.07 * s_, ZK + 1.45 * s_ - 0.07 * c_)])
    rel('black', cx, cy, nx_, ny_, -0.1, 0.4, [(-0.08, ZK - 0.1), (0.08, ZK - 0.1), (0.05, ZK + 1.4), (-0.05, ZK + 1.4)])                # the hands
    rel('black', cx, cy, nx_, ny_, -0.1, 0.42, [(-0.05, ZK - 0.1), (0.05, ZK + 0.1), (0.95, ZK - 0.42), (0.9, ZK - 0.52)])


def octagon(R, a0=math.pi / 8):
    return [(R * math.cos(a0 + k * math.pi / 4), YT + R * math.sin(a0 + k * math.pi / 4)) for k in range(8)]


def tier(R, z0, h, name, arch_w, arch_h, louvres):
    """An octagonal stage: its faces each with an arched opening (louvred, or glazed) in a white frame between
    pilasters at the corners, a band at its foot, a cornice on top."""
    ol8 = octagon(R)
    K.solid('trim', ol8, z0 - 0.4, z0 + h)
    K.band('trim', ol8, z0, z0 + 0.5, 0.2)
    K.cornice('trim', ol8, z0 + h + 0.6, out=0.5, h=0.7)
    ap = R * math.cos(math.pi / 8)
    for k in range(8):
        a = k * math.pi / 4
        nx_, ny_ = math.cos(a), math.sin(a)
        cx, cy = ap * nx_, YT + ap * ny_
        zs = z0 + 0.9 + arch_h - arch_w / 2
        hole = [(-arch_w / 2, z0 + 0.9), (arch_w / 2, z0 + 0.9)] + list(reversed(arch_pts(0.0, arch_w, zs)))
        rel('shade' if louvres else 'glass', cx, cy, nx_, ny_, -0.1, 0.03, hole)
        if louvres:
            for j in range(1, louvres + 1):
                zz = z0 + 0.9 + (zs - z0 - 0.9) * j / (louvres + 1)
                rel('trim', cx, cy, nx_, ny_, -0.1, 0.1, rect(-arch_w / 2, zz - 0.07, arch_w / 2, zz + 0.07))
        rel('trim', cx, cy, nx_, ny_, -0.1, 0.24, [(-arch_w / 2 - 0.22, z0 + 0.9), (-arch_w / 2, z0 + 0.9)] + arch_pts(0.0, arch_w, zs) +
            [(arch_w / 2, z0 + 0.9), (arch_w / 2 + 0.22, z0 + 0.9)] + list(reversed(arch_pts(0.0, arch_w, zs, r_extra=0.22))))
        rel('trim', cx, cy, nx_, ny_, -0.1, 0.3, rect(-arch_w / 2 - 0.3, z0 + 0.6, arch_w / 2 + 0.3, z0 + 0.9))       # the opening's sill
    for k in range(8):                                     # the corner pilasters
        a = math.pi / 8 + k * math.pi / 4
        px, py = (R - 0.12) * math.cos(a), YT + (R - 0.12) * math.sin(a)
        K.turned_box('trim', px, py, 0.55, 0.55, z0 + 0.5, z0 + h - 0.1, a)


Z_2 = Z_1 + 6.6                                           # the belfry
tier(3.2, Z_2, 5.4, 'belfry', 1.45, 3.6, 6)
Z_3 = Z_2 + 6.0                                           # the smaller octagon
tier(2.35, Z_3, 3.6, 'lantern', 0.95, 2.2, 0)
Z_4 = Z_3 + 4.2                                           # the bell-shaped cap, the spire, the ball and the vane
cap = [(2.45, 0.0), (2.4, 0.25), (2.1, 0.7), (1.55, 1.25), (1.05, 1.7), (0.75, 2.2), (0.7, 2.5), (0.95, 2.65), (0.95, 2.85), (0.55, 3.0), (0.0, 3.05)]
lathe('ihCap', MATS['trim'], [(r * S, h * S) for r, h in cap], (0, 0, 0), segs=8, matrix=Matrix.Translation(PL.p(0.0, YT, Z_4)) @ Matrix.Rotation(BA + math.pi / 8, 4, 'Z'))
spire = [(0.62, 0.0), (0.5, 2.0), (0.32, 5.5), (0.12, 8.6), (0.0, 9.2)]
lathe('ihSpire', MATS['trim'], [(r * S, h * S) for r, h in spire], (0, 0, 0), segs=8, matrix=Matrix.Translation(PL.p(0.0, YT, Z_4 + 2.95)) @ Matrix.Rotation(BA + math.pi / 8, 4, 'Z'))
ZS = Z_4 + 2.95 + 8.4
K.blob('gold', 0.0, YT, ZS + 0.2, 0.42, 1.0)
K.box('gold', -0.05, YT - 0.05, 0.05, YT + 0.05, ZS + 0.4, ZS + 2.2)
K.box('gold', -0.05, YT - 0.9, 0.05, YT + 0.9, ZS + 1.6, ZS + 1.72)
K.prism_y('gold', YT + 0.2, YT + 1.1, [(-0.04, ZS + 1.75), (0.04, ZS + 1.75), (0.04, ZS + 2.25), (-0.04, ZS + 2.0)])

# ------------------------------------------------------------------ the arcades and the wings
for sx in (-1.0, 1.0):
    xa, xb = sorted((sx * AX0, sx * AX1))
    K.box('brick', xa, AY0 + 3.2, xb, AY1, -0.3, ZA)                       # the back wall
    K.box('stone', xa, AY0 - 0.3, xb, AY0 + 3.3, -0.3, 0.12)               # the arcade's floor
    K.box('brick', xa, AY0, xb, AY0 + 3.4, 4.3, ZA)                        # its ceiling and the wall over the arches
    n = 4
    piers = [xa + (xb - xa) * k / n for k in range(n + 1)]
    for k, xp in enumerate(piers):
        x0_, x1_ = xp - 0.42, xp + 0.42
        if k == 0:
            x0_ = xp
        if k == n:
            x1_ = xp
        K.box('brick', x0_, AY0, x1_, AY0 + 0.75, 0.12, 4.4)
        rel('stone', (x0_ + x1_) / 2, AY0, 0.0, -1.0, -0.1, 0.12, rect(-(x1_ - x0_) / 2 - 0.08, 2.7, (x1_ - x0_) / 2 + 0.08, 2.95))   # the imposts
    for k in range(n):
        xc, w = (piers[k] + piers[k + 1]) / 2, piers[k + 1] - piers[k] - 0.84
        sp = [(xc - w / 2 - 0.01, 2.95)] + arch_pts(xc, w, 2.95) + [(xc + w / 2 + 0.01, 2.95), (xc + w / 2 + 0.01, 4.4), (xc - w / 2 - 0.01, 4.4)]
        rel('brick', 0.0, AY0, 0.0, -1.0, 0.0, 0.75, sp)                    # the wall over each arch
        rel('stone', xc, AY0, 0.0, -1.0, -0.05, 0.14, [(-0.22, 2.95 + w / 2 - 0.25), (0.22, 2.95 + w / 2 - 0.25), (0.3, 2.95 + w / 2 + 0.45), (-0.3, 2.95 + w / 2 + 0.45)])
    aol = [(xa, AY0), (xb, AY0), (xb, AY1), (xa, AY1)]
    K.cornice('trim', aol, ZA, out=0.55, h=0.7)
    K.prism_x('slate', xa, xb, coursed_profile(AY0 - 0.5, AY1 + 0.5, ZA - 0.05, (AY0 + AY1) / 2, ZA + 2.6, 5, lip=0.12))
    FOOT.append((xa, AY0 - 1.0, xb, AY1 + 1.0))
    # the wing
    xa, xb = sorted((sx * WX0, sx * WX1))
    wol = [(xa, WY0), (xb, WY0), (xb, WY1), (xa, WY1)]
    K.box('brick', xa, WY0, xb, WY1, -0.3, ZW)
    K.band('stone', wol, -0.3, 0.9, 0.16)
    K.string_course('stone', wol, 5.6, out=0.18, h=0.4)
    K.cornice('trim', wol, ZW, out=0.7, h=0.9)
    face_windows(xa, WY0, xb, WY0, 4, z_lo=1.3, z_hi=6.5, h_lo=3.0, h_hi=2.9, w=1.35)
    modillions(xa, WY0, xb, WY0, ZW - 0.9, 0.7)
    if sx < 0:
        face_windows(xa, WY1, xa, WY0, 3, z_lo=1.3, z_hi=6.5, h_lo=3.0, h_hi=2.9, w=1.35)
        modillions(xa, WY1, xa, WY0, ZW - 0.9, 0.7)
    rf = coursed_profile(WY0 - 0.6, WY1 + 0.6, ZW - 0.05, (WY0 + WY1) / 2, ZW + 5.2, 7, lip=0.13)
    xo = xa if sx < 0 else xb
    K.prism_x('slate', min(xo + sx * -0.6, sx * WX0), max(xo + sx * -0.6, sx * WX0), rf)
    ga, gb = sorted((xo, xo - sx * 0.7))
    K.prism_x('brick', ga, gb, lift(rf, 0.35))                             # the gabled end wall over the roof
    K.prism_x('stone', ga - 0.12, gb + 0.12, coping(rf))
    stack(xo - sx * 0.6, (WY0 + WY1) / 2, ZW + 3.0, ZW + 7.6)
    FOOT.append((xa - 1.0, WY0 - 1.0, xb + 1.0, WY1 + 1.0))

# ------------------------------------------------------------------ Independence Square: the forecourt and walks, benches, lamps
WALKS = [((-12.0, -10.5), (12.0, -10.5), (12.0, -0.2), (-12.0, -0.2), 0.08),        # the forecourt before the tower
         ((-2.3, -10.6), (2.3, -10.6), (2.3, -40.0), (-2.3, -40.0), 0.085),           # the central walk
         ((-29.0, -25.6), (29.0, -25.6), (29.0, -22.4), (-29.0, -22.4), 0.09),        # the cross walk
         ((-12.0, -10.5), (-9.9, -9.5), (-28.0, -25.0), (-30.1, -24.0), 0.095),       # the diagonals
         ((12.0, -10.5), (9.9, -9.5), (28.0, -25.0), (30.1, -24.0), 0.1),
         ((-MX, -3.0), (MX, -3.0), (MX, -0.2), (-MX, -0.2), 0.082)]                    # along the front


def clip(pts):
    out = []
    for x, y in pts:
        X, Y = T(x, y)
        r = math.hypot(X, Y)
        lim = PLINTH_R - 0.07
        if r > lim:
            k = lim / r
            x, y = F(X * k, Y * k)
        out.append((x, y))
    return out


for *pts, top in WALKS:
    q = clip(pts)
    if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) < 0:
        q = list(reversed(q))
    K.solid('walk', q, -0.25, top)


def on_walk(x, y, m=0.0):
    """Whether (x, y) is on a walk, at least m inside its edge (m below 0: within -m of it)."""
    for *pts, top in WALKS:
        q = clip(pts)
        if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) < 0:
            q = list(reversed(q))
        if all(((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / math.hypot(bx - ax, by - ay) > m
               for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1])):
            return True
    return False


def bench(x, y, a):
    """A park bench: its slatted seat and back on iron ends."""
    c, s_ = math.cos(a), math.sin(a)                       # drawn half as big again, as the people are
    for u in (-1.5, 1.5):
        K.turned_box('iron', x + c * u, y + s_ * u, 0.18, 1.0, 0.0, 0.9, a)
    for k in range(3):
        d = -0.36 + k * 0.32
        K.turned_box('wood', x - s_ * d, y + c * d, 3.8, 0.24, 0.86, 0.98, a)
    for k in range(2):
        K.turned_box('wood', x - s_ * 0.52, y + c * 0.52, 3.8, 0.12, 1.25 + k * 0.4, 1.45 + k * 0.4, a)


for x, y, a in ((-4.2, -16.0, math.pi / 2), (4.2, -18.0, -math.pi / 2), (-4.2, -31.0, math.pi / 2), (4.2, -33.0, -math.pi / 2),
                (-16.0, -27.4, 0.0), (16.0, -27.4, 0.0), (-21.0, -20.6, math.pi), (21.0, -20.6, math.pi)):
    bench(x, y, a)
    FOOT.append((x - 1.6, y - 1.6, x + 1.6, y + 1.6))
for x, y in ((-3.4, -13.0), (3.4, -13.0), (-3.4, -21.0), (3.4, -21.0), (-3.4, -28.0), (3.4, -28.0), (-13.5, -11.5), (13.5, -11.5)):
    K.lamp(x, y, h=3.6)
    K.blob('iron', x, y, 3.65, 0.22, 0.5)
    FOOT.append((x - 0.8, y - 0.8, x + 0.8, y + 0.8))

# ------------------------------------------------------------------ grouped trees round the square, people
PL.set()
CLUMPS = ((-24.0, -31.0, 6.5), (24.0, -32.0, 6.5), (-33.0, -14.0, 4.2), (33.5, -13.5, 4.2), (-14.0, -32.0, 3.6), (14.5, -33.5, 3.4))   # frame x, y, radius


def trees(x, y):
    fx, fy = F(x, y)
    return max((rc - math.hypot(fx - cx, fy - cy)) / 2.4 for cx, cy, rc in CLUMPS) + 0.4 * nz(x, y, 3.0, 6.3)


def keep_off(x, y, r):
    fx, fy = F(x, y)
    return in_foot(fx, fy, r / S + 0.6) or on_walk(fx, fy, -(r / S + 0.4))


wood(land, trees, kind='broadleaf', size=0.06, density=2.2, cap=160, seed=17, gaps=0.05, colours=('#3f6a2c', '#4b7532', '#5a8238'), avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = [(-1.0, -12.0), (1.2, -15.5), (-0.8, -20.0), (0.9, -27.0), (-1.1, -33.0), (6.0, -7.5), (-7.0, -6.0), (9.0, -2.0), (-10.5, -1.6),
         (-14.0, -24.0), (12.0, -23.5), (22.0, -24.5), (-20.0, -15.4), (18.0, -14.6), (-6.0, -10.0), (2.8, -9.4), (-25.0, -23.0), (0.5, -37.0)]
pts = []
for x, y in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.35:
        pts.append((X / S, Y / S, land.z(X, Y) / S + 0.09))
K.people(pts, SC, seed=23)
K.build(MATS)
render('independence-hall')
