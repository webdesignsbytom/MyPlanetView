# The Cibeles Fountain in Madrid, in the high-quality look (hq.py, parts.py), laid out in metres (the sculpture drawn
# larger than life, the palace drawn lower and nearer than it stands): Ventura Rodriguez's fountain on its island in
# the middle of the Plaza de Cibeles. The goddess Cybele seated on her throne in her chariot, her mural crown on her
# head, her sceptre in one hand and the key in the other, the chariot with its great spoked wheels, its scrolled prow
# and carved panels, drawn by the two lions (Hippomenes and Atalanta) striding side by side under their yoke; the two
# putti behind with their amphora and shell; all of white marble on the rocky mound, on its oval stepped base in the
# round basin, the jets arching in from the basin's rim. Round it the island's lawn and flower beds and its granite
# kerb, the roundabout with its lanes, the avenues running off, zebra crossings, Madrid's lamp posts, a few cars and
# people; behind, the white Palacio de Cibeles: its arcaded centre, the clock tower with its corner turrets and slate
# spire, the wings and corner pavilions with their windows, balconies, pilasters, cornices, balustrades and pinnacles,
# and the slate roofs; plane trees at the sides.
# The figures are drawn in code (no open scan of the fountain exists): each is gathered from ellipsoids and tapering
# limbs, welded into one smooth surface by a voxel remesh and softened, so it reads as carved stone.
# Run: blender -b --factory-startup -P cibeles.py -- cibeles-1024.png 1024 cibeles.blend [samples]
import os, sys, random, itertools
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1782)
PL = Plan(0.09, origin=(0.0, 2.0))
S = PL.S
K = Kit(PL)
UID = itertools.count()


def nm(prefix):
    return f'{prefix}{next(UID)}'


# ------------------------------------------------------------------ materials
M['cbMarble'] = cavity(material('cbMarble', '#ece7db', 0.5, vary='#dfd8c8', vary_scale=9, bump=0.15, bump_scale=180, sss=0.03), 0.015, 0.5)
M['cbRock'] = cavity(material('cbRock', '#a9a192', 0.85, vary='#968e7f', vary_scale=6, bump=0.45, bump_scale=90), 0.02, 0.55)
M['cbGranite'] = cavity(material('cbGranite', '#b9b5ac', 0.7, vary='#a9a59b', vary_scale=40, bump=0.12, bump_scale=300), 0.02, 0.6)
M['cbWater'] = material('cbWater', '#3d8fb8', 0.06, vary='#4fa2c8', vary_scale=4, bump=0.05, bump_scale=40, coat=0.8)
M['cbSpray'] = material('cbSpray', '#eef5f8', 0.35, vary='#dcebf2', vary_scale=30, coat=0.3)
M['cbLawn'] = material('cbLawn', '#6aa646', 0.85, vary='#5d9a3e', vary_scale=10, bump=0.3, bump_scale=300)
M['cbHedge'] = material('cbHedge', '#3f7a3a', 0.85, vary='#4a8742', vary_scale=30, bump=0.4, bump_scale=300)
M['cbFlowerY'] = material('cbFlowerY', '#ecc53c', 0.7, vary='#f2d660', vary_scale=60, bump=0.4, bump_scale=400)
M['cbFlowerW'] = material('cbFlowerW', '#f3f1e8', 0.7, vary='#e6e2d4', vary_scale=60, bump=0.4, bump_scale=400)
M['cbFlowerV'] = material('cbFlowerV', '#8c74c4', 0.7, vary='#a08ad0', vary_scale=60, bump=0.4, bump_scale=400)
M['cbPave'] = ashlar('cbPave', '#c2bcb0', '#a39d92', '#b8b2a5', 1.2, 1.2, S)
M['cbAsphalt'] = material('cbAsphalt', '#5c5f63', 0.85, vary='#55585c', vary_scale=40, bump=0.15, bump_scale=500)
M['cbLine'] = material('cbLine', '#f1f0ea', 0.6)
M['cbKerb'] = cavity(material('cbKerb', '#c4c0b7', 0.7, vary='#b5b1a8', vary_scale=60), 0.01, 0.6)
# the palace
M['cpStone'] = cavity(ashlar('cpStone', '#f0ece3', '#d8d2c5', '#e9e4d9', 1.3, 0.55, S), 0.02, 0.5)
M['cpTrim'] = cavity(material('cpTrim', '#f7f4ec', 0.6, vary='#ede9df', vary_scale=16, bump=0.08, bump_scale=200), 0.02, 0.45)
M['cpRecess'] = material('cpRecess', '#b7b0a2', 0.85, vary='#aca596', vary_scale=20)
M['cpDark'] = material('cpDark', '#3b3d40', 0.8)
M['cpGlass'] = material('cpGlass', '#3a4855', 0.3, vary='#33414d', vary_scale=40)
M['cpSlate'] = cavity(banded(material('cpSlate', '#5b6571', 0.6, vary='#535d68', vary_scale=14, bump=0.1, bump_scale=220), 'Z', 0.314 / (0.35 * S), strength=0.3), 0.02, 0.6)
M['cpIron'] = material('cpIron', '#2e3236', 0.5, metallic=0.5)
M['cpDial'] = material('cpDial', '#f4f1e6', 0.5)
M['cpGold'] = material('cpGold', '#c9a548', 0.3, metallic=0.8)
M['cpLampGlass'] = material('cpLampGlass', '#f3e6c2', 0.3)
# the scenery
M['cbLeaf'] = material('cbLeaf', '#5e9c3f', 0.8, vary='#4f8c35', vary_scale=12, bump=0.35, bump_scale=110)
M['cbLeafDark'] = material('cbLeafDark', '#4c8a38', 0.8, vary='#417b30', vary_scale=12, bump=0.35, bump_scale=110)
M['cbBark'] = material('cbBark', '#7a6a58', 0.85, vary='#8c7c68', vary_scale=40, bump=0.3, bump_scale=200)
M['carWhite'] = material('carWhite', '#f0f0ee', 0.3, coat=0.5)
M['carBlue'] = material('carBlue', '#3a62a0', 0.3, coat=0.5)
M['carSilver'] = material('carSilver', '#aab0b6', 0.3, metallic=0.5, coat=0.5)
M['carGlass'] = material('carGlass', '#2c3640', 0.15, coat=0.6)
M['carTyre'] = material('carTyre', '#26272a', 0.8)

turf = bpy.data.objects['turf']
turf.data.materials[0] = M['cbPave']
# the base's rounded edge and side in the paving's own colour, plain, so no courses of blocks show there
M['cbPaveSide'] = material('cbPaveSide', '#bbb5a9', 0.7, vary='#b3ada1', vary_scale=14, bump=0.05, bump_scale=200)
turf.data.materials.append(M['cbPaveSide'])
for poly in turf.data.polygons:
    if math.hypot(poly.center.x, poly.center.y) > PLINTH_R - 0.012:
        poly.material_index = 1

# ------------------------------------------------------------------ the plan (metres; x east, y north, the fountain at the origin)
R_BASIN, R_WALL, R_LAWN, R_KERB, R_RING = 7.02, 7.8, 8.8, 9.1, 12.3
WATER = 0.6
HD = math.radians(-145.0)            # the way the lions stride: towards the near left
GS = 2.0                             # the sculpture drawn this much larger than life
ROCK = 2.3                           # the mound's top, where the chariot and the lions stand
ROADS = [(-1.0, 0.0), (1.0, 0.0)]                  # Calle de Alcala running off west and east
ROAD_W = 7.0


def in_road(x, y, m=0.0):
    """Whether a spot lies on one of the avenues (beyond the ring)."""
    for dx, dy in ROADS:
        along = x * dx + y * dy
        across = abs(-x * dy + y * dx)
        if along > R_RING - 1.0 and across < ROAD_W / 2 + m:
            return True
    return False


# ------------------------------------------------------------------ the figures: a frame to lay them out in, and the sculpting
class Frame:
    """A figure's own axes: u forward along `heading`, v to its left, w up, from (x, y, z) in the plan, in units
    of k metres."""

    def __init__(self, x, y, z, heading, k):
        self.x, self.y, self.z, self.h, self.k = x, y, z, heading, k
        self.fx, self.fy = math.cos(heading), math.sin(heading)

    def plan(self, u, v, w):
        k = self.k
        return (self.x + k * (u * self.fx - v * self.fy), self.y + k * (u * self.fy + v * self.fx), self.z + k * w)

    def p(self, u, v, w):
        return PL.p(*self.plan(u, v, w))

    def t(self, m):
        return m * self.k * S

    def rot(self):
        return Matrix.Rotation(self.h, 4, 'Z')

    def sub(self, u, v, w, k, turn=0.0):
        """A frame inside this one (a figure on the chariot), k times this one's units."""
        return Frame(*self.plan(u, v, w), self.h + turn, self.k * k)


class Sculpt:
    """An organic figure gathered from ellipsoids and tapering limbs in one mesh and welded into one smooth surface by
    a voxel remesh and a softening pass, so it reads as carved stone, not as beads."""

    def __init__(self, name, mat, voxel=0.0017, soften=4, relief=0.0):
        self.name, self.mat, self.voxel, self.soften, self.relief = name, mat, voxel, soften, relief
        self.bm = bmesh.new()

    def ell(self, f, u, v, w, a, b, c, pitch=0.0, yaw=0.0, roll=0.0, subdiv=3):
        """An ellipsoid at (u, v, w) in frame f, half-lengths a forward, b sideways, c up; its front pitched up by
        `pitch`, turned left by `yaw`, rolled by `roll`."""
        m = (Matrix.Translation(f.p(u, v, w)) @ f.rot() @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-pitch, 4, 'Y')
             @ Matrix.Rotation(roll, 4, 'X') @ Matrix.Diagonal((f.t(a), f.t(b), f.t(c), 1.0)))
        bmesh.ops.create_icosphere(self.bm, subdivisions=subdiv, radius=1.0, matrix=m)

    def limb(self, f, a, b, r0, r1):
        """A tapering limb from a to b ((u, v, w) in frame f), rounded at both ends."""
        p0, p1 = f.p(*a), f.p(*b)
        d = p1 - p0
        rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(self.bm, cap_ends=True, segments=16, radius1=f.t(r0), radius2=f.t(r1), depth=d.length,
                              matrix=Matrix.Translation((p0 + p1) / 2) @ rot)
        for p, r in ((p0, r0), (p1, r1)):
            bmesh.ops.create_icosphere(self.bm, subdivisions=2, radius=f.t(r), matrix=Matrix.Translation(p))

    def chain(self, f, pts, r0, r1):
        """Limbs through a run of points, tapering from r0 to r1 (a tail, a drape's fold)."""
        n = len(pts) - 1
        for i in range(n):
            self.limb(f, pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)

    def done(self):
        ob = finish(self.name, self.bm, self.mat, smooth_all=True)
        rm = ob.modifiers.new('weld', 'REMESH')
        rm.mode = 'VOXEL'
        rm.voxel_size = self.voxel
        rm.use_smooth_shade = True
        if self.relief:
            tex = bpy.data.textures.new(self.name + 'Relief', 'CLOUDS')
            tex.noise_scale = 0.035
            tex.noise_depth = 3
            dm = ob.modifiers.new('relief', 'DISPLACE')
            dm.texture = tex
            dm.texture_coords = 'GLOBAL'
            dm.strength = self.relief
            dm.mid_level = 0.5
        if self.soften:
            sm = ob.modifiers.new('soften', 'SMOOTH')
            sm.factor = 0.5
            sm.iterations = self.soften
        return ob


G0 = Frame(0.0, 0.0, ROCK, HD, GS)      # the group's frame: u towards the lions' heads, w up from the mound's top


# ------------------------------------------------------------------ the lions
def lion(sc, f, step, look):
    """A lion striding forward: haunch, lean body and deep chest, the mane in heavy locks round the head, the head
    raised with its brow, muzzle, nose and jaw, the ears; the legs in a walking step (`step` puts one forefoot ahead),
    the tail swinging down and round. `look` turns the head a little to one side."""
    E = lambda *a, **k: sc.ell(f, *a, **k)
    L = lambda *a: sc.limb(f, *a)
    E(-0.72, 0.0, 0.84, 0.36, 0.29, 0.34, pitch=-0.1)                   # the haunch
    E(-0.15, 0.0, 0.84, 0.68, 0.27, 0.28, pitch=0.06)                   # the body
    E(0.42, 0.0, 0.9, 0.36, 0.32, 0.4, pitch=0.25)                      # the chest
    E(0.58, 0.0, 1.2, 0.38, 0.38, 0.47, pitch=0.5)                      # the mane's mass
    lr = random.Random(int(f.x * 100) & 0xffff)
    for ring, (ur, rr, n, ln) in enumerate(((0.78, 0.31, 16, 0.2), (0.6, 0.38, 18, 0.24), (0.4, 0.36, 14, 0.24))):
        for j in range(n):                                              # its heavy locks, flowing back from the face and down the neck
            a = 2 * math.pi * (j + 0.5 * ring) / n + lr.uniform(-0.08, 0.08)
            if ring == 2 and math.sin(a) < -0.3:
                continue
            dv, dw = 0.5 * math.cos(a), 0.5 * math.sin(a) - 0.15
            yaw, pitch = math.atan2(dv, -0.75), math.asin(dw / math.sqrt(0.5625 + dv * dv + dw * dw))
            E(ur - 0.05, rr * math.cos(a), 1.3 + rr * 1.1 * math.sin(a), ln * lr.uniform(0.85, 1.15), 0.085, 0.065, yaw=yaw, pitch=pitch,
              roll=a)
    hy = look * 0.12
    E(0.98, hy, 1.38, 0.27, 0.22, 0.23, pitch=0.15, yaw=look)          # the head
    E(1.08, hy - 0.1, 1.47, 0.08, 0.07, 0.05)                           # the brows
    E(1.08, hy + 0.1, 1.47, 0.08, 0.07, 0.05)
    E(1.12, hy * 1.1, 1.43, 0.17, 0.08, 0.06, pitch=-0.35, yaw=look)   # the bridge of the nose
    E(1.24, hy * 1.2, 1.28, 0.2, 0.16, 0.13, pitch=-0.1, yaw=look)     # the muzzle
    E(1.4, hy * 1.3, 1.34, 0.07, 0.085, 0.055)                          # the nose
    E(1.18, hy * 1.2, 1.13, 0.15, 0.1, 0.07, pitch=0.1, yaw=look)      # the jaw
    for s in (-1, 1):
        E(0.84, hy + s * 0.18, 1.6, 0.06, 0.06, 0.08)                   # the ears
    for s in (-1, 1):                                                   # the forelegs, one a step ahead
        ahead = step * s * 0.14
        L((0.5, s * 0.17, 0.82), (0.58 + ahead, s * 0.17, 0.36), 0.15, 0.11)
        L((0.58 + ahead, s * 0.17, 0.36), (0.62 + ahead * 1.6, s * 0.17, 0.08), 0.11, 0.09)
        E(0.72 + ahead * 1.6, s * 0.17, 0.06, 0.15, 0.1, 0.07)
    for s in (-1, 1):                                                   # the hind legs: thigh, shin, hock, paw
        back = -step * s * 0.1
        E(-0.66, s * 0.19, 0.7, 0.32, 0.13, 0.3, pitch=0.35)
        L((-0.64, s * 0.2, 0.62), (-0.52 + back, s * 0.2, 0.42), 0.16, 0.12)
        L((-0.52 + back, s * 0.2, 0.42), (-0.8 + back, s * 0.2, 0.28), 0.11, 0.085)
        L((-0.8 + back, s * 0.2, 0.28), (-0.72 + back, s * 0.19, 0.07), 0.085, 0.08)
        E(-0.63 + back, s * 0.19, 0.06, 0.14, 0.09, 0.06)
    sc.chain(f, [(-1.02, 0.0, 0.92), (-1.25, 0.08, 0.68), (-1.33, 0.2, 0.38), (-1.22, 0.34, 0.14)], 0.075, 0.06)
    E(-1.16, 0.38, 0.12, 0.1, 0.08, 0.08)                               # its tuft


LIONS = Sculpt('cbLions', M['cbMarble'])
lion(LIONS, G0.sub(1.55, 0.62, 0.0, 1.0, 0.04), 1.0, 0.25)
lion(LIONS, G0.sub(1.55, -0.62, 0.0, 1.0, -0.04), -1.0, -0.25)
LIONS.done()


# ------------------------------------------------------------------ the chariot
def side_solid(role, f, prof, v0, v1):
    """A shape seen from the side, as (u, w) points in frame f, standing from v0 to v1 across it."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(f.p(u, v0, w)) for u, w in prof], [bm.verts.new(f.p(u, v1, w)) for u, w in prof])


def wheel(name, f, u, v, w, r):
    """A great spoked wheel: its tyre and rim, sixteen spokes, the hub and its boss."""
    m = Matrix.Translation(f.p(u, v, w)) @ f.rot() @ Matrix.Rotation(math.pi / 2, 4, 'X')
    t = f.t(0.13)
    annulus(name + 'Tyre', M['cbMarble'], f.t(r), f.t(r - 0.09), -t / 2, t / 2, segs=48, matrix=m, bevel=f.t(0.015))
    annulus(name + 'Rim', M['cbMarble'], f.t(r - 0.07), f.t(r - 0.15), -t * 0.35, t * 0.35, segs=48, matrix=m)
    cylinder(name + 'Hub', M['cbMarble'], f.t(0.17), t * 1.9, (0, 0, -t * 0.95), segs=20, matrix=m, bevel=f.t(0.02))
    lathe(name + 'Boss', M['cbMarble'], [(f.t(0.12), 0.0), (f.t(0.1), f.t(0.07)), (0.0, f.t(0.1))], (0, 0, t * 0.95), segs=16, matrix=m, smooth=True)
    lathe(name + 'Boss2', M['cbMarble'], [(f.t(0.12), 0.0), (f.t(0.1), -f.t(0.07)), (0.0, -f.t(0.1))], (0, 0, -t * 0.95), segs=16, matrix=m, smooth=True)
    for k in range(16):
        a = 2 * math.pi * k / 16
        c, s_ = math.cos(a), math.sin(a)
        bar(f'{name}Spoke{k}', M['cbMarble'], m @ Vector((c * f.t(0.15), s_ * f.t(0.15), 0.0)), m @ Vector((c * f.t(r - 0.12), s_ * f.t(r - 0.12), 0.0)),
            f.t(0.05))


# the car: a carved tub lofted through its sections, bulging at its sides and sweeping up at the front into the prow,
# softened; a rolled rim round its top, scrolled volutes either side of the prow with a shell between them, and on each
# side a moulded panel with three rosettes and garlands swagged between them
CAR = [(-1.86, 0.8, 1.16, 0.56), (-1.76, 0.6, 1.15, 0.7), (-1.45, 0.5, 1.1, 0.77), (-0.9, 0.47, 1.06, 0.79), (-0.35, 0.48, 1.08, 0.79),
       (0.05, 0.53, 1.2, 0.75), (0.3, 0.62, 1.38, 0.65), (0.47, 0.78, 1.56, 0.5), (0.58, 0.98, 1.68, 0.34), (0.64, 1.2, 1.74, 0.18)]


def car_w(u, frac):
    """The tub's half-width at u, at `frac` of its height."""
    for (u0, _, _, w0), (u1, _, _, w1) in zip(CAR, CAR[1:]):
        if u0 <= u <= u1:
            w = w0 + (w1 - w0) * (u - u0) / (u1 - u0)
            return w * (0.9 + 0.1 * math.sin(math.pi * min(1.0, frac / 0.55) / 2)) if frac < 0.55 else w * (1.0 - 0.1 * (frac - 0.55) / 0.45)
    return CAR[-1][3]


def car_z(u, frac):
    for (u0, b0, t0, _), (u1, b1, t1, _) in zip(CAR, CAR[1:]):
        if u0 <= u <= u1:
            k = (u - u0) / (u1 - u0)
            return b0 + (b1 - b0) * k + ((t0 + (t1 - t0) * k) - (b0 + (b1 - b0) * k)) * frac
    return CAR[-1][2]


rings = []
for u, wb, wt, W in CAR:
    sec = [(W * 0.9, wt), (W, wb + (wt - wb) * 0.55), (W * 0.92, wb + (wt - wb) * 0.2), (W * 0.62, wb + 0.03), (0.0, wb),
           (-W * 0.62, wb + 0.03), (-W * 0.92, wb + (wt - wb) * 0.2), (-W, wb + (wt - wb) * 0.55), (-W * 0.9, wt), (0.0, wt - 0.05)]
    rings.append([G0.p(u, v, w) for v, w in sec])
subsurf(loft('cbCar', M['cbMarble'], rings), 2)
rim = [G0.p(u, s * W * 0.86, wt + 0.02) for s in (1, -1) for u, wb, wt, W in (CAR[1:] if s > 0 else list(reversed(CAR[1:])))]
tube('cbCarRim', M['cbMarble'], rim + [rim[0]], G0.t(0.055), resolution=3)
for s in (-1, 1):
    # the volute either side of the prow, and the moulded panel, rosettes and garlands on the side
    vol = []
    for i in range(30):
        th = 3.2 * math.pi * i / 29
        r = 0.2 * (1.0 - th / (3.7 * math.pi))
        vol.append(G0.p(0.5 + r * math.cos(th), s * 0.36, 1.46 + r * math.sin(th)))
    tube(nm('cbVolute'), M['cbMarble'], vol, G0.t(0.045), resolution=3)
    frame = []
    for u, fr in ((-1.45, 0.25), (-0.05, 0.25), (-0.05, 0.82), (-1.45, 0.82)):
        frame.append((u, fr))
    pts = []
    for (ua, fa), (ub, fb) in zip(frame, frame[1:] + frame[:1]):
        for j in range(8):
            t = j / 8
            u, fr = ua + (ub - ua) * t, fa + (fb - fa) * t
            pts.append(G0.p(u, s * (car_w(u, fr) + 0.012), car_z(u, fr)))
    tube(nm('cbPanel'), M['cbMarble'], pts + [pts[0]], G0.t(0.035), resolution=2)
    for k in range(3):
        u = -1.2 + 0.46 * k
        fr = 0.5
        c = G0.p(u, s * (car_w(u, fr) + 0.02), car_z(u, fr))
        rm = Matrix.Translation(c) @ G0.rot() @ Matrix.Rotation(-s * math.pi / 2, 4, 'X')
        cylinder(nm('cbRosette'), M['cbMarble'], G0.t(0.13), G0.t(0.05), (0, 0, 0), segs=20, matrix=rm, bevel=G0.t(0.012))
        lathe(nm('cbBoss'), M['cbMarble'], [(G0.t(0.07), 0.0), (G0.t(0.05), G0.t(0.05)), (0.0, G0.t(0.07))], (0, 0, G0.t(0.05)), segs=12, matrix=rm, smooth=True)
        bm = K.bm('marble')
        for j in range(8):
            a = 2 * math.pi * j / 8
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=rm @ Matrix.Translation((G0.t(0.12) * math.cos(a), G0.t(0.12) * math.sin(a), G0.t(0.04)))
                                       @ Matrix.Diagonal((G0.t(0.045), G0.t(0.045), G0.t(0.025), 1.0)))
        if k < 2:
            sw = []
            for j in range(9):
                t = j / 8
                uu = u + 0.46 * t
                ff = 0.72 - 0.28 * math.sin(math.pi * t)
                sw.append(G0.p(uu, s * (car_w(uu, ff) + 0.03), car_z(uu, ff)))
            tube(nm('cbGarland'), M['cbMarble'], sw, G0.t(0.04), resolution=2)
SHELL = Sculpt('cbShell', M['cbMarble'], voxel=0.0013, soften=2)
for j in range(7):
    a = math.pi * (j + 0.5) / 7
    SHELL.limb(G0, (0.66, 0.0, 1.18), (0.66 + 0.04 * math.sin(a), 0.22 * math.cos(a), 1.18 + 0.24 * math.sin(a)), 0.03, 0.045)
SHELL.ell(G0, 0.64, 0.0, 1.2, 0.06, 0.16, 0.12)
SHELL.done()
# the throne in the car, its back rising behind the goddess with a moulded top
K_TH = [(-1.62, 1.0), (-0.62, 1.0), (-0.62, 1.48), (-1.62, 1.48)]
side_solid('marble', G0, K_TH, -0.5, 0.5)
side_solid('marble', G0, [(-0.66, 1.44), (-0.55, 1.5), (-0.6, 1.56), (-1.66, 1.56), (-1.66, 1.44)], -0.54, 0.54)
side_solid('marble', G0, [(-1.72, 1.0), (-1.42, 1.0), (-1.42, 2.3), (-1.5, 2.42), (-1.66, 2.46), (-1.76, 2.38), (-1.72, 2.25)], -0.46, 0.46)
side_solid('marble', G0, [(-1.8, 2.3), (-1.38, 2.3), (-1.38, 2.38), (-1.8, 2.38)], -0.52, 0.52)
crest = Matrix.Translation(G0.p(-1.6, 0.0, 2.45)) @ G0.rot() @ Matrix.Rotation(math.pi / 2, 4, 'X')
cylinder('cbCrest', M['cbMarble'], G0.t(0.1), G0.t(1.0), (0, 0, -G0.t(0.5)), segs=20, matrix=crest, bevel=G0.t(0.015))
for s in (-1, 1):                                   # the throne's arms, scrolled at their ends, on their supports
    arm = [G0.p(-1.5, s * 0.5, 1.82), G0.p(-1.1, s * 0.52, 1.8), G0.p(-0.8, s * 0.52, 1.78), G0.p(-0.66, s * 0.52, 1.72), G0.p(-0.66, s * 0.52, 1.62),
           G0.p(-0.75, s * 0.52, 1.6), G0.p(-0.76, s * 0.52, 1.68)]
    tube(nm('cbArm'), M['cbMarble'], arm, G0.t(0.065), resolution=3)
    bar(nm('cbArmPost'), M['cbMarble'], G0.p(-0.8, s * 0.52, 1.5), G0.p(-0.8, s * 0.52, 1.72), G0.t(0.08))
# the axle, the wheels, the pole running forward between the lions to the yoke on their necks
for s in (-1, 1):
    wheel(f'cbWheel{s}', G0, -0.86, s * 0.86, 0.7, 0.7)
bar('cbAxle', M['cbMarble'], G0.p(-0.86, -0.9, 0.7), G0.p(-0.86, 0.9, 0.7), G0.t(0.1))
POLE = Sculpt('cbPole', M['cbMarble'], soften=2)
POLE.chain(G0, [(0.5, 0.0, 0.75), (1.2, 0.0, 0.92), (1.9, 0.0, 1.12), (2.25, 0.0, 1.2)], 0.075, 0.06)
POLE.chain(G0, [(2.12, -0.95, 1.36), (2.18, -0.4, 1.3), (2.2, 0.0, 1.28), (2.18, 0.4, 1.3), (2.12, 0.95, 1.36)], 0.07, 0.07)
POLE.ell(G0, 2.28, 0.0, 1.24, 0.1, 0.1, 0.1)
POLE.done()


# ------------------------------------------------------------------ the goddess
def goddess(sc, f):
    """Cybele seated: her robed lap and knees, the drapery falling to her feet, the girded body and the mantle round
    her shoulders and down her back, the arms (the right holding out the key, the left raised to the sceptre),
    the neck and head with its hair gathered behind."""
    E = lambda *a, **k: sc.ell(f, *a, **k)
    L = lambda *a: sc.limb(f, *a)
    E(-0.02, 0.0, 0.12, 0.26, 0.26, 0.16)                               # the hips on the throne
    for s in (-1, 1):
        E(0.24, s * 0.13, 0.12, 0.29, 0.12, 0.11, pitch=0.05)          # the thighs to the knees
        L((0.5, s * 0.14, 0.08), (0.58, s * 0.15, -0.42), 0.1, 0.085)  # the shins
        E(0.68, s * 0.15, -0.47, 0.13, 0.055, 0.045)                    # the feet
    E(0.5, 0.0, -0.12, 0.1, 0.25, 0.26)                                 # the robe falling between the knees
    L((0.48, 0.0, 0.0), (0.6, 0.0, -0.44), 0.15, 0.22)
    for j in range(5):                                                  # its folds
        L((0.5, -0.2 + 0.1 * j, 0.06), (0.62 + 0.02 * (j % 2), -0.24 + 0.12 * j, -0.44), 0.035, 0.05)
    E(-0.02, 0.0, 0.42, 0.16, 0.2, 0.26)                                # the waist and body
    E(0.02, 0.0, 0.62, 0.16, 0.22, 0.17)                                # the chest
    for s in (-1, 1):
        E(0.11, s * 0.085, 0.6, 0.075, 0.08, 0.08)
    E(0.04, 0.0, 0.5, 0.13, 0.215, 0.035, pitch=0.1)                    # the girdle
    E(-0.03, 0.0, 0.76, 0.13, 0.27, 0.085)                              # the shoulders
    E(-0.13, 0.0, 0.5, 0.11, 0.25, 0.36)                                # the mantle down her back
    for s in (-1, 1):
        E(-0.03, s * 0.25, 0.62, 0.1, 0.1, 0.17, roll=s * 0.3)          # the mantle over her shoulders
    L((0.0, 0.0, 0.78), (0.02, 0.0, 0.9), 0.06, 0.055)                  # the neck
    E(0.03, 0.0, 0.99, 0.115, 0.09, 0.12, pitch=0.05)                   # the head
    E(0.1, 0.0, 0.94, 0.05, 0.06, 0.06)                                 # the chin and face
    E(-0.05, 0.0, 1.0, 0.09, 0.1, 0.1)                                  # the hair gathered behind
    for s in (-1, 1):
        E(0.0, s * 0.08, 0.95, 0.07, 0.04, 0.09)                        # the hair over the ears
    # the right arm holding out the key, the left raised to the sceptre
    L((-0.02, -0.26, 0.72), (0.08, -0.3, 0.48), 0.07, 0.055)
    L((0.08, -0.3, 0.48), (0.36, -0.27, 0.44), 0.05, 0.038)
    E(0.41, -0.27, 0.44, 0.055, 0.035, 0.04)
    L((-0.02, 0.26, 0.72), (0.05, 0.33, 0.5), 0.07, 0.055)
    L((0.05, 0.33, 0.5), (0.2, 0.34, 0.72), 0.05, 0.038)
    E(0.22, 0.34, 0.76, 0.04, 0.04, 0.055)
    for s in (-1, 1):                                                   # the sleeves' drapery
        E(0.02, s * 0.29, 0.6, 0.08, 0.07, 0.13, roll=s * 0.2)


GF = G0.sub(-1.08, 0.0, 1.5, 1.32)                                     # the goddess sits on the throne, drawn large
CYB = Sculpt('cbGoddess', M['cbMarble'], voxel=0.0013)
goddess(CYB, GF)
CYB.done()
# her mural crown: a ring of wall with its towers and merlons
cz = GF.plan(0.02, 0.0, 1.08)
lathe('cbCrown', M['cbMarble'], [(GF.t(0.1), 0.0), (GF.t(0.11), GF.t(0.1)), (GF.t(0.08), GF.t(0.1)), (GF.t(0.08), GF.t(0.04)), (0.0, GF.t(0.04))],
      PL.p(*cz), segs=24)
for k in range(8):
    a = 2 * math.pi * k / 8
    x, y = cz[0] + GF.k * 0.105 * math.cos(a), cz[1] + GF.k * 0.105 * math.sin(a)
    K.turned_box('marble', x, y, GF.k * 0.045, GF.k * 0.035, cz[2] + GF.k * 0.06, cz[2] + GF.k * (0.15 if k % 2 == 0 else 0.13), a)
# the sceptre in her left hand and the key in her right
bar('cbSceptre', M['cbMarble'], GF.p(0.25, 0.34, -0.2), GF.p(0.2, 0.34, 1.32), GF.t(0.03))
lathe('cbSceptreTop', M['cbMarble'], [(0.0, 0.0), (GF.t(0.05), GF.t(0.04)), (GF.t(0.045), GF.t(0.1)), (0.0, GF.t(0.15))], GF.p(0.2, 0.34, 1.3), segs=12, smooth=True)
bar('cbKey', M['cbMarble'], GF.p(0.36, -0.28, 0.44), GF.p(0.62, -0.25, 0.47), GF.t(0.035))
bar('cbKeyBit', M['cbMarble'], GF.p(0.58, -0.25, 0.47), GF.p(0.58, -0.25, 0.37), GF.t(0.05))
lathe('cbKeyBow', M['cbMarble'], [(GF.t(0.05), 0.0), (GF.t(0.05), GF.t(0.025)), (0.0, GF.t(0.025))], GF.p(0.36, -0.29, 0.43), segs=12)


# ------------------------------------------------------------------ the putti behind the chariot
def putto(sc, f, vessel):
    """A plump child standing on the rocks: legs, round belly, chest, arms raised to the vessel, big head with curls."""
    E = lambda *a, **k: sc.ell(f, *a, **k)
    L = lambda *a: sc.limb(f, *a)
    for s in (-1, 1):
        L((0.0, s * 0.09, 0.35), (0.02, s * 0.1, 0.04), 0.085, 0.06)
        E(0.06, s * 0.1, 0.03, 0.09, 0.05, 0.035)
    E(0.0, 0.0, 0.45, 0.15, 0.17, 0.17)                                 # the belly
    E(0.0, 0.0, 0.64, 0.13, 0.16, 0.13)                                 # the chest
    E(0.0, 0.0, 0.88, 0.13, 0.13, 0.14)                                 # the head
    for j in range(8):
        a = 2 * math.pi * j / 8
        E(-0.02 + 0.06 * math.cos(a), 0.1 * math.sin(a), 0.96 + 0.03 * math.cos(a), 0.05, 0.05, 0.05)
    for s in (-1, 1):
        L((0.0, s * 0.15, 0.7), (0.12, s * 0.17, 0.82), 0.05, 0.04)
    if vessel == 'amphora':
        E(0.18, 0.0, 0.86, 0.1, 0.13, 0.08, pitch=-0.6)
    else:
        E(0.16, 0.0, 0.9, 0.12, 0.09, 0.07, pitch=0.5)
        E(0.26, 0.0, 0.97, 0.06, 0.05, 0.05)


PUTTI = Sculpt('cbPutti', M['cbMarble'], voxel=0.0013)
putto(PUTTI, G0.sub(-2.2, 0.42, -0.05, 1.0, math.pi * 0.85), 'amphora')
putto(PUTTI, G0.sub(-2.25, -0.42, -0.05, 1.0, -math.pi * 0.85), 'shell')
PUTTI.done()


# ------------------------------------------------------------------ the rocky mound and its stepped base in the basin
MOUND = Sculpt('cbMound', M['cbRock'], voxel=0.003, soften=2, relief=0.012)
for i in range(44):
    t = i / 44
    u = rng.uniform(-2.0, 2.2)
    v = rng.uniform(-1.25, 1.25) * math.sqrt(max(0.0, 1.0 - (u / 2.95) ** 2))
    r = rng.uniform(0.3, 0.5)
    MOUND.ell(G0, u, v, rng.uniform(-0.5, -0.3), r, r * rng.uniform(0.7, 1.0), r * 0.55, yaw=rng.uniform(0, math.pi))
for u, v, w in ((-0.86, 0.86, -0.25), (-0.86, -0.86, -0.25), (2.2, 0.75, -0.2), (2.2, -0.75, -0.2), (1.05, 0.0, -0.2), (-2.2, 0.0, -0.2)):
    MOUND.ell(G0, u, v, w, 0.45, 0.4, 0.26)
MOUND.ell(G0, 0.1, 0.0, -0.35, 2.7, 1.2, 0.4)
MOUND.done()

STEPS = [(5.6, 0.42, 1.0), (5.0, 1.0, 1.38), (4.4, 1.38, 1.76)]
ASPECT = 0.68
prof = []
for k, (a, z0, z1) in enumerate(STEPS):
    prof += [(a, z1)] if k else [(a, z0), (a, z1)]
    if k + 1 < len(STEPS):
        prof.append((STEPS[k + 1][0], z1))
prof.append((0.0, STEPS[-1][2]))
lathe('cbSteps', M['cbGranite'], [(r * S, z * S) for r, z in prof], (0, 0, 0), segs=128, sx=1.0, sy=ASPECT,
      matrix=Matrix.Translation(PL.p(0, 0, 0)) @ Matrix.Rotation(HD, 4, 'Z'), bevel=0.05 * S)
# the basin: its wall with the moulded coping, the water
lathe('cbBasin', M['cbGranite'], [(r * S, z * S) for r, z in
      ((7.8, 0.2), (7.8, 0.72), (7.96, 0.82), (7.96, 1.0), (7.84, 1.1), (7.12, 1.1), (7.02, 1.02), (7.02, 0.3))],
      PL.p(0, 0, 0), segs=160, bevel=0.03 * S)
cylinder('cbWater', M['cbWater'], 7.08 * S, 0.25 * S, PL.p(0, 0, WATER - 0.25), segs=160)


# the jets arching in from the rim, and the foam where they fall
def jet(name, a):
    c, s_ = math.cos(a), math.sin(a)
    r0, r1, z0, z1, peak = 6.95, 5.05, 1.12, WATER, 1.05
    rings = []
    n = 14
    for i in range(n + 1):
        t = i / n
        r = r0 + (r1 - r0) * t
        z = z0 + (z1 - z0) * t + 4 * peak * t * (1 - t)
        dz = (z1 - z0) + 4 * peak * (1 - 2 * t)
        dr = r1 - r0
        tang = Vector((c * dr, s_ * dr, dz)).normalized()
        side = Vector((-s_, c, 0.0))
        up = tang.cross(side).normalized()
        rad = 0.05 + 0.07 * t * t
        rings.append([PL.p(r * c, r * s_, z) + (side * math.cos(2 * math.pi * k / 10) + up * math.sin(2 * math.pi * k / 10)) * rad * S for k in range(10)])
    loft(name, M['cbSpray'], rings)
    lathe(name + 'Foam', M['cbSpray'], [(0.42 * S, 0.0), (0.36 * S, 0.08 * S), (0.18 * S, 0.16 * S), (0.0, 0.18 * S)], PL.p(r1 * c, r1 * s_, WATER - 0.04),
          segs=16, smooth=True)


for k in range(16):
    jet(f'cbJet{k}', 2 * math.pi * (k + 0.5) / 16)


# ------------------------------------------------------------------ the island: lawn, flower beds, the granite kerb
annulus('cbLawn', M['cbLawn'], R_LAWN * S, 7.75 * S, G - 0.002, PL.p(0, 0, 0.28).z, segs=160, center=PL.xy(0, 0))
annulus('cbIslandKerb', M['cbKerb'], R_KERB * S, (R_LAWN - 0.05) * S, G - 0.002, PL.p(0, 0, 0.36).z, segs=160, center=PL.xy(0, 0), bevel=0.02 * S)
FLOWERS = {'cbFlowerY': [], 'cbFlowerW': [], 'cbFlowerV': []}
for k in range(130):
    a = 2 * math.pi * k / 130
    for rr, key in ((8.1, ('cbFlowerY', 'cbFlowerW')[(k // 10) % 2]), (8.5, ('cbFlowerV', 'cbFlowerY')[(k // 10) % 2])):
        r = rr + rng.uniform(-0.08, 0.08)
        FLOWERS[key].append((PL.p(r * math.cos(a), r * math.sin(a), 0.32), rng.uniform(0.22, 0.3) * S, 0.7))
for key, blobs in FLOWERS.items():
    blob_cloud(key + 'Bed', M[key], blobs, subdivisions=2)


# ------------------------------------------------------------------ the roundabout, the avenues, kerbs, lanes, crossings
annulus('cbRing', M['cbAsphalt'], (R_RING + 0.05) * S, (R_KERB - 0.05) * S, G - 0.003, G + 0.0004, segs=192, center=PL.xy(0, 0))
for dx, dy in ROADS:
    K.road(dx * R_RING, dy * R_RING, dx * 40.0, dy * 40.0, ROAD_W, M['cbAsphalt'], marks='white', dash=3.0, gap=3.0)
    px, py = -dy, dx
    for s in (-1, 1):                                   # the kerbs along the avenue
        o = s * (ROAD_W / 2 + 0.15)
        a0, a1 = R_RING + 0.3, 40.0
        K.clipped('kerb', [(dx * a0 + px * (o - 0.15), dy * a0 + py * (o - 0.15)), (dx * a1 + px * (o - 0.15), dy * a1 + py * (o - 0.15)),
                           (dx * a1 + px * (o + 0.15), dy * a1 + py * (o + 0.15)), (dx * a0 + px * (o + 0.15), dy * a0 + py * (o + 0.15))], -0.05, 0.15)
    for k in range(6):                                  # the zebra crossing
        o = -ROAD_W / 2 + 0.85 + k * 1.06
        a0, a1 = R_RING + 1.0, R_RING + 3.2
        K.clipped('zebra', [(dx * a0 + px * (o - 0.27), dy * a0 + py * (o - 0.27)), (dx * a1 + px * (o - 0.27), dy * a1 + py * (o - 0.27)),
                            (dx * a1 + px * (o + 0.27), dy * a1 + py * (o + 0.27)), (dx * a0 + px * (o + 0.27), dy * a0 + py * (o + 0.27))], 0.0, 0.045)
N = 240
for k in range(N):                                      # the ring's outer kerb, broken where the avenues leave
    a0, a1 = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N
    am = (a0 + a1) / 2
    if in_road(R_RING * math.cos(am), R_RING * math.sin(am), 0.3):
        continue
    ri, ro = R_RING, R_RING + 0.32
    K.solid('kerb', [(ri * math.cos(a0), ri * math.sin(a0)), (ro * math.cos(a0), ro * math.sin(a0)), (ro * math.cos(a1), ro * math.sin(a1)),
                     (ri * math.cos(a1), ri * math.sin(a1))], -0.05, 0.15)
for k in range(36):                                     # the lanes round the ring
    if k % 2:
        continue
    for rr in (10.7,):
        a0, a1 = 2 * math.pi * k / 36, 2 * math.pi * (k + 0.55) / 36
        pts = []
        for j in range(5):
            a = a0 + (a1 - a0) * j / 4
            pts.append(((rr - 0.08) * math.cos(a), (rr - 0.08) * math.sin(a)))
        for j in range(4, -1, -1):
            a = a0 + (a1 - a0) * j / 4
            pts.append(((rr + 0.08) * math.cos(a), (rr + 0.08) * math.sin(a)))
        K.solid('white', pts, 0.0, 0.03)


# the cars going round
def car(name, x, y, a, paint):
    """A small car: its body with rounded edges, the glasshouse with its roof, the wheels, lights."""
    m = Matrix.Translation(PL.p(x, y, 0.0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(S, 4)
    box_m(name + 'Body', M[paint], m @ Matrix.Translation((0.0, 0.0, 0.68)), (4.2, 1.76, 0.66), bevel=0.14 * S)
    bm = bmesh.new()
    lo = [bm.verts.new(m @ Vector(p)) for p in ((-1.25, -0.8, 1.0), (1.05, -0.8, 1.0), (1.05, 0.8, 1.0), (-1.25, 0.8, 1.0))]
    hi = [bm.verts.new(m @ Vector(p)) for p in ((-0.95, -0.7, 1.5), (0.45, -0.7, 1.5), (0.45, 0.7, 1.5), (-0.95, 0.7, 1.5))]
    add_prism(bm, lo, hi)
    finish(name + 'Glass', bm, M['carGlass'], bevel=0.05 * S, smooth_sides=False)
    box_m(name + 'Roof', M[paint], m @ Matrix.Translation((-0.25, 0.0, 1.52)), (1.5, 1.44, 0.08), bevel=0.03 * S)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder(f'{name}Tyre{sx}{sy}', M['carTyre'], 0.34, 0.24, (0, 0, -0.12), segs=16,
                     matrix=m @ Matrix.Translation((sx * 1.35, sy * 0.8, 0.34)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    for sy in (-1, 1):
        box_m(name + f'Lamp{sy}', M['cpLampGlass'], m @ Matrix.Translation((2.1, sy * 0.6, 0.8)), (0.06, 0.34, 0.14))


for j, (rr, a, paint) in enumerate(((9.95, 205.0, 'carWhite'), (11.45, 285.0, 'carBlue'), (9.95, 335.0, 'carSilver'), (11.45, 40.0, 'carWhite'),
                                    (9.95, 125.0, 'carSilver'))):
    ar = math.radians(a)
    car(f'car{j}', rr * math.cos(ar), rr * math.sin(ar), ar + math.pi / 2, paint)


# ------------------------------------------------------------------ the Palacio de Cibeles
# laid out in its own metres on a plan under half the scale, so it stands behind the fountain without outgrowing it
PLP = Plan(S * 0.45, origin=(0.0, -7.07))
SP = PLP.S
KP = Kit(PLP)
XC, XW, XP = 6.0, 11.5, 15.0          # the centre's, the wings' and the pavilions' half-widths
YC, YF, YP, YB = 19.6, 20.8, 20.3, 24.4
Z1, Z2, ZW, ZC, ZP, ZT = 3.4, 6.0, 8.4, 9.0, 9.9, 13.2
OUT = [(-XP, YP), (-XW, YP), (-XW, YF), (-XC, YF), (-XC, YC), (XC, YC), (XC, YF), (XW, YF), (XW, YP), (XP, YP), (XP, YB), (-XP, YB)]
KP.solid('stone', OUT, -0.2, ZW - 0.75)
KP.plinth('trim', OUT, h=0.75, out=0.22)
KP.string_course('trim', OUT, Z1, out=0.22, h=0.3)
KP.string_course('trim', OUT, Z2, out=0.22, h=0.3)
KP.cornice('trim', OUT, ZW, out=0.55, h=0.75)
CENTRE = [(-XC, YC), (XC, YC), (XC, YB - 0.6), (-XC, YB - 0.6)]
KP.box('stone', -XC, YC, XC, YB - 0.6, ZW - 0.76, ZC - 0.7)
KP.cornice('trim', CENTRE, ZC, out=0.6, h=0.7)
for s in (-1, 1):
    x0, x1 = sorted((s * XW, s * XP))
    KP.box('stone', x0, YP, x1, YB, ZW - 0.76, ZP - 0.7)
    KP.cornice('trim', [(x0, YP), (x1, YP), (x1, YB), (x0, YB)], ZP, out=0.6, h=0.7)
    # the quoins up the pavilion's corners
    for qx, sx in ((s * XP, -s), (s * XW, s)):
        z, k = 0.75, 0
        while z + 0.5 < ZP - 0.8:
            a, b = (0.9, 0.55) if k % 2 == 0 else (0.55, 0.9)
            KP.box('trim', qx - sx * 0.12, YP - 0.12, qx + sx * a, YP + b, z, z + 0.48)
            z, k = z + 0.58, k + 1
# the front's windows: the wings (two bays a side), the pavilions, the centre's arcade and its windows above
for s in (-1, 1):
    for xb in (7.55, 9.75):
        x = s * xb
        KP.window(x, YF, 0.95, 1.0, 1.85, 0.0, -1.0, shape='round', frame='trim', glass='glass', hood=None)
        KP.window(x, YF, 3.95, 1.0, 1.5, 0.0, -1.0, frame='trim', glass='glass', hood='pediment')
        KP.balcony(x, YF, 3.75, 1.7, 0.0, -1.0, depth=0.55, slab='trim', rail='iron')
        KP.window(x, YF, 6.45, 0.9, 1.15, 0.0, -1.0, frame='trim', glass='glass', hood='cornice')
    xp = s * (XW + XP) / 2
    KP.window(xp, YP, 0.95, 1.1, 1.85, 0.0, -1.0, shape='round', frame='trim', glass='glass')
    KP.window(xp, YP, 3.95, 1.2, 1.5, 0.0, -1.0, frame='trim', glass='glass', hood='pediment')
    KP.balcony(xp, YP, 3.75, 2.0, 0.0, -1.0, depth=0.6, slab='trim', rail='iron')
    KP.window(xp, YP, 6.45, 1.1, 1.15, 0.0, -1.0, frame='trim', glass='glass', hood='cornice')
    KP.window(xp, YP, 8.55, 0.9, 0.75, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False)
    for yb in (21.6, 23.3):                              # the pavilions' ends
        xs = s * XP
        KP.window(xs, yb, 0.95, 0.9, 1.85, s, 0.0, shape='round', frame='trim', glass='glass')
        KP.window(xs, yb, 3.95, 0.9, 1.5, s, 0.0, frame='trim', glass='glass', hood='pediment')
        KP.window(xs, yb, 6.45, 0.8, 1.15, s, 0.0, frame='trim', glass='glass', hood='cornice')
        KP.window(xs, yb, 8.55, 0.8, 0.75, s, 0.0, shape='round', frame='trim', glass='glass', sill=False)
for x in (-4.0, 0.0, 4.0):
    KP.portal(x, YC, 0.45, 2.2, 2.2, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='recess', door='dark', step=0.3)
    KP.window(x, YC, 3.95, 1.3, 1.6, 0.0, -1.0, frame='trim', glass='glass', hood='pediment')
    KP.balcony(x, YC, 3.75, 2.2, 0.0, -1.0, depth=0.7, slab='trim', rail='iron')
    KP.window(x, YC, 6.45, 1.1, 1.25, 0.0, -1.0, shape='round', frame='trim', glass='glass', hood='cornice')
KP.pilasters(-XC, YC, XC, YC, 3, Z1 + 0.15, ZW - 0.8, w=0.7, out=0.25, role='trim')
for s in (-1, 1):
    KP.relief('trim', s * XC, YC, 0.0, -1.0, -0.2, 0.3, [(-0.5, 0.75), (0.5, 0.75), (0.5, Z1 - 0.15), (-0.5, Z1 - 0.15)])
# the steps up to the arcade
for k in range(3):
    KP.box('trim', -5.6, YC - 1.2 + 0.4 * k, 5.6, YC + 0.2, -0.2, 0.15 + 0.15 * k)
# the skyline: balustrades along the wings' and centre's fronts, pinnacles on their posts, the pavilions' crestings
for s in (-1, 1):
    xa, xb = sorted((s * (XC + 0.1), s * (XW - 0.1)))
    KP.parapet([(xa, YF - 0.25), (xb, YF - 0.25)], ZW, h=0.75, spacing=0.45, role='trim')
    for x in (xa + 0.2, (xa + xb) / 2, xb - 0.2):
        KP.pinnacle(x, YF - 0.25, ZW + 0.6, 1.6, 0.36, shaft='trim', top='trim', crockets='trim')
KP.parapet([(-XC + 0.2, YC - 0.25), (XC - 0.2, YC - 0.25)], ZC, h=0.75, spacing=0.45, role='trim')
for x in (-XC + 0.3, -2.0, 2.0, XC - 0.3):
    KP.pinnacle(x, YC - 0.25, ZC + 0.6, 1.9, 0.42, shaft='trim', top='trim', crockets='trim')
for s in (-1, 1):
    x0, x1 = sorted((s * XW, s * XP))
    for x, y in ((x0 + 0.3, YP + 0.3), (x1 - 0.3, YP + 0.3), (x1 - 0.3, YB - 0.3), (x0 + 0.3, YB - 0.3)):
        KP.pinnacle(x, y, ZP - 0.1, 2.0, 0.42, shaft='trim', top='trim', crockets='trim')
    # the pavilion's slate roof, its dormer and finial
    KP.hip('slate', x0 + 0.25, YP + 0.25, x1 - 0.25, YB - 0.25, ZP - 0.05, 3.4, over=0.1)
    KP.dormer((x0 + x1) / 2, YP + 1.3, ZP + 0.6, 0.9, 1.0, 0.0, -1.0, wall='trim', roof='slate', glass='glass', out=1.1)
    KP.spire((x0 + x1) / 2, (YP + YB) / 2, ZP + 3.2, 0.3, 1.6, M['cpIron'], sides=8, finial='ball', finial_mat=M['cpGold'], name=nm('cpPavFinial'))
# the low slate roofs behind the balustrades
KP.hip('slate', -XW + 0.1, YF + 0.4, XW - 0.1, YB - 0.4, ZW - 0.06, 1.5, over=0.0)
KP.hip('slate', -XC + 0.3, YC + 0.4, XC - 0.3, YB - 0.9, ZC - 0.06, 1.6, over=0.0)
# the clock tower: its body with pilasters, clock and windows, its cornice and corner turrets, the slate spire
TX, TY0, TY1 = 2.9, 20.4, 23.6
TOWER = [(-TX, TY0), (TX, TY0), (TX, TY1), (-TX, TY1)]
KP.box('stone', -TX, TY0, TX, TY1, ZC - 0.75, ZT - 0.6)
KP.string_course('trim', TOWER, ZC + 0.4, out=0.2, h=0.3)
KP.cornice('trim', TOWER, ZT, out=0.5, h=0.6)
KP.pilasters(-TX, TY0, TX, TY0, 1, ZC + 0.55, ZT - 0.6, w=0.6, out=0.2, role='trim')
KP.pilasters(-TX, TY1, -TX, TY0, 1, ZC + 0.55, ZT - 0.6, w=0.6, out=0.2, role='trim')
dial = PLP.p(0.0, TY0 - 0.02, 11.4)
dm = Matrix.Translation(dial) @ Matrix.Rotation(math.pi / 2, 4, 'X')
cylinder('cpDial', M['cpDial'], 0.95 * SP, 0.18 * SP, (0, 0, 0), segs=40, matrix=dm)
annulus('cpDialRing', M['cpTrim'], 1.2 * SP, 0.92 * SP, 0.0, 0.3 * SP, segs=40, matrix=dm)
for k in range(12):
    a = 2 * math.pi * k / 12
    box_m(f'cpHour{k}', M['cpIron'], dm @ Matrix.Translation((0.78 * SP * math.cos(a), 0.78 * SP * math.sin(a), 0.2 * SP)) @ Matrix.Rotation(a, 4, 'Z'),
          (0.18 * SP, 0.06 * SP, 0.04 * SP))
for a, ln in ((math.radians(65), 0.62), (math.radians(160), 0.45)):
    box_m(nm('cpHand'), M['cpIron'], dm @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((ln * SP / 2, 0.0, 0.24 * SP)), (ln * SP, 0.07 * SP, 0.04 * SP))
KP.window(-TX, 22.0, 10.4, 0.9, 1.4, -1.0, 0.0, shape='round', frame='trim', glass='glass', hood='cornice')
for x, y in ((-TX, TY0), (TX, TY0), (TX, TY1), (-TX, TY1)):
    lathe(nm('cpTurret'), M['cpTrim'], [(0.5 * SP, 0.0), (0.5 * SP, 1.9 * SP), (0.62 * SP, 1.9 * SP), (0.62 * SP, 2.15 * SP), (0.0, 2.15 * SP)], PLP.p(x, y, ZT - 1.2), segs=8)
    KP.spire(x, y, ZT + 0.95, 0.5, 2.0, M['cpSlate'], sides=8, crockets='trim', finial='ball', finial_mat=M['cpGold'], name=nm('cpTurretSpire'))
KP.hip('slate', -TX + 0.15, TY0 + 0.15, TX - 0.15, TY1 - 0.15, ZT - 0.05, 3.5, over=0.15)
for nx_, ny_, x, y in ((0.0, -1.0, 0.0, TY0 + 1.0), (-1.0, 0.0, -TX + 1.0, (TY0 + TY1) / 2)):
    KP.dormer(x, y, ZT + 0.4, 0.8, 0.9, nx_, ny_, wall='trim', roof='slate', glass='glass', out=0.9)
KP.spire(0.0, (TY0 + TY1) / 2, ZT + 3.3, 0.35, 2.2, M['cpIron'], sides=8, finial='ball', finial_mat=M['cpGold'], name='cpTowerFinial')


# ------------------------------------------------------------------ Madrid's lamp posts, the plane trees, people
def lamp(x, y):
    """A cast-iron lamp post: its fluted base, the column, the arms and three lanterns."""
    lathe(nm('cbLamp'), M['cpIron'], [(0.32 * S, 0.0), (0.3 * S, 0.5 * S), (0.16 * S, 0.8 * S), (0.1 * S, 1.0 * S), (0.08 * S, 3.6 * S), (0.13 * S, 3.75 * S),
                                      (0.0, 3.85 * S)], PL.p(x, y, 0.0), segs=12, smooth=True)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        c, s_ = math.cos(a), math.sin(a)
        bar(nm('cbLampArm'), M['cpIron'], PL.p(x, y, 3.7), PL.p(x + 0.55 * c, y + 0.55 * s_, 3.9), 0.06 * S)
        lathe(nm('cbLantern'), M['cpLampGlass'], [(0.1 * S, 0.0), (0.2 * S, 0.35 * S), (0.16 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(x + 0.55 * c, y + 0.55 * s_, 3.9), segs=6)
        lathe(nm('cbLanternCap'), M['cpIron'], [(0.22 * S, 0.0), (0.0, 0.22 * S)], PL.p(x + 0.55 * c, y + 0.55 * s_, 4.38), segs=6)
    lathe(nm('cbLantern'), M['cpLampGlass'], [(0.1 * S, 0.0), (0.22 * S, 0.4 * S), (0.17 * S, 0.56 * S), (0.0, 0.56 * S)], PL.p(x, y, 3.85), segs=6)
    lathe(nm('cbLanternCap'), M['cpIron'], [(0.25 * S, 0.0), (0.0, 0.3 * S)], PL.p(x, y, 4.4), segs=6)


for x, y in ((-9.8, -8.6), (9.8, -8.6), (-12.6, 4.4), (12.6, 4.4), (-4.5, 13.0), (4.5, 13.0), (-12.6, -4.4), (12.6, -4.4)):
    lamp(x, y)


def plane_tree(name, x, y, h, r):
    """A plane tree: its pale trunk forking into limbs, the crown a group of soft rounded masses."""
    tr = random.Random(sum(map(ord, name)))
    base = PL.p(x, y, 0.0)
    lathe(name + 'Trunk', M['cbBark'], [(0.45 * S, 0.0), (0.3 * S, 0.6 * S), (0.26 * S, h * 0.45 * S), (0.0, h * 0.5 * S)], base, segs=10, smooth=True)
    for k in range(3):
        a = 2 * math.pi * k / 3 + tr.random()
        bar(f'{name}Limb{k}', M['cbBark'], PL.p(x, y, h * 0.4), PL.p(x + r * 0.35 * math.cos(a), y + r * 0.35 * math.sin(a), h * 0.62), 0.22 * S)
    blobs = [(PL.p(x, y, h * 0.78), r * 0.72 * S, 0.85)]
    for k in range(7):
        a = 2 * math.pi * k / 7 + tr.random()
        rr = r * tr.uniform(0.45, 0.6)
        blobs.append((PL.p(x + math.cos(a) * r * 0.52, y + math.sin(a) * r * 0.52, h * tr.uniform(0.62, 0.78)), rr * S, 0.82))
    for k in range(3):
        a = 2 * math.pi * k / 3 + tr.random()
        blobs.append((PL.p(x + math.cos(a) * r * 0.25, y + math.sin(a) * r * 0.25, h * 0.95), r * 0.42 * S, 0.8))
    blob_cloud(name, M['cbLeaf' if tr.random() < 0.5 else 'cbLeafDark'], blobs, subdivisions=3)


for j, (x, y, h, r) in enumerate(((-11.6, 9.4, 6.5, 2.0), (-13.4, 5.8, 6.0, 1.8), (11.6, 9.4, 6.5, 2.0), (13.4, 5.8, 6.0, 1.8))):
    plane_tree(f'cbTree{j}', x, y, h, r)

K.people([(-10.6, -7.3), (-12.3, -5.6), (10.8, -7.0), (12.2, 5.6), (-9.2, 9.0), (9.2, 9.0), (-8.5, -9.6), (8.5, -9.6), (-3.2, 12.95),
          (3.6, 12.9)],
         PL.people_scale(1.5), seed=1782)

K.build({'marble': M['cbMarble'], 'kerb': M['cbKerb'], 'white': M['cbLine'], 'zebra': M['cbLine'], 'stone': M['cpStone'], 'trim': M['cpTrim'],
         'recess': M['cpRecess'], 'dark': M['cpDark'], 'glass': M['cpGlass'], 'slate': M['cpSlate'], 'iron': M['cpIron']})
KP.build({'stone': M['cpStone'], 'trim': M['cpTrim'], 'recess': M['cpRecess'], 'dark': M['cpDark'], 'glass': M['cpGlass'], 'slate': M['cpSlate'],
          'iron': M['cpIron'], 'marble': M['cbMarble']}, name='pal')
render('cibeles')
