# Richmond Bridge, Tasmania, in the high-quality look (hq.py, parts.py, scenery.py): the convict-built sandstone
# bridge of 1823 over the Coal River, the oldest bridge in Australia still in use. Four round arches on three piers,
# each ring of voussoirs standing proud of the coursed spandrels, long and short stones in turn; pointed cutwaters on
# both faces of the piers, coursed and battered, under sloped caps; a string course, parapets with saddleback coping
# splaying out at the ends into wing walls with terminal piers, quoins at the abutments, and the road over it between
# its kerbs. The river winds under it between grassy banks, willows at the water and gums on the slopes, ducks on
# the water; on the rise beyond the far bank St John's Church (1836), its buttressed nave with lancets and coped
# gable, the chancel, and the west tower with its belfry, pinnacles and spire; people on the bridge and the paths.
# The ground is one piece with the base.
# Run: blender -b --factory-startup -P richmond-bridge.py -- richmond-bridge-1024.png 1024 richmond-bridge.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.046
PK = Plan(S)
TH = math.radians(-16.0)                      # the bridge's line, its downstream face turned to the camera
CT, ST = math.cos(TH), math.sin(TH)
rng = random.Random(1823)

SPRING = 0.9                                  # the arches spring this high (metres above the base's top)
R = 3.9                                       # the arches' radius
RING = 0.65                                   # the long voussoirs' depth
CENTRES = [-14.7, -4.9, 4.9, 14.7]
PIERS = [-9.8, 0.0, 9.8]
PIER_W = 2.0
END = 21.0                                    # the bridge's body ends here; the wing walls run on to WING
WING = 25.5
HALF_W = 3.6                                  # half the bridge's width
PAR_IN, PAR_OUT = 3.0, 3.57                   # the parapet's inner and outer faces
TERRACE = 2.6                                 # the banks' tops
ROAD_HW = 2.75


def to_tile(u, v):
    return ((u * CT - v * ST) * S, (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = x / S, y / S
    return (u * CT + v * ST, -u * ST + v * CT)


def N(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


def deck(u):
    """The road's height: a gentle hump over the bridge, then down the approaches onto the banks."""
    a = abs(u)
    if a <= END:
        return 6.0 + 0.6 * (1.0 - (a / END) ** 2)
    return max(TERRACE + 0.05, 6.0 - 0.55 * (a - END))


def splay(u):
    """How far the parapets have turned out at u: the wing walls splay out to the terminal piers."""
    a = min(abs(u), WING)
    return 1.7 * ((a - END) / (WING - END)) ** 1.6 if a > END else 0.0


def fade(x, y):
    return 1.0 - sst(1.25, 1.45, math.hypot(x, y))


# ------------------------------------------------------------------ the ground: banks, the churchyard's rise, the road, the path
CHURCH = (5.6, 9.2, 24.4, 17.8)               # the churchyard (u0, v0, u1, v1)


def rect_d(u, v, box):
    u0, v0, u1, v1 = box
    return math.hypot(max(u0 - u, 0.0, u - u1), max(v0 - v, 0.0, v - v1))


def base(x, y):
    u, v = to_local(x, y)
    z = TERRACE + 0.35 * N(u * 0.06, v * 0.06, 2.0)
    z = max(z, 3.4 - 0.8 * sst(1.5, 9.0, rect_d(u, v, CHURCH)))
    return S * z * fade(x, y)


PATH = [(27.6, 2.6), (24.6, 8.4), (12.5, 9.3), (6.2, 13.7)]


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy)


def path_in(u, v):
    """How far inside the gravel path up to the church (metres): 1.1 m half-wide."""
    return 1.1 - min(seg_d(u, v, a, b) for a, b in zip(PATH, PATH[1:]))


class Site:
    """The approaches' embankments between the wing walls, the road and its verges, the church path."""
    order = 2

    def __init__(self, land):
        self.road = land.mat(material('rbRoadGround', '#7d786f', 0.9, vary='#736e66', vary_scale=1.0 / (0.8 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)))
        self.verge = land.mat(material('rbVerge', '#a89a7e', 0.95, vary='#9a8c70', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.05 * S)))
        self.gravel = land.mat(material('rbPath', '#b8a98b', 0.95, vary='#a99a7c', vary_scale=1.0 / (0.5 * S), bump=0.5, bump_scale=1.0 / (0.05 * S)))

    def shape(self, x, y, z):
        u, v = to_local(x, y)
        a = abs(u)
        if a < END - 0.6:
            return z
        road = S * (deck(u) - 0.04)
        if a <= WING and abs(v) < PAR_IN + splay(u) + 0.25:
            return max(z, road * fade(x, y))
        if a > WING:
            return max(z, (road - S * 0.6 * max(0.0, abs(v) - PAR_IN - 1.7)) * fade(x, y))
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if abs(u) > END - 0.6:
            if abs(v) < ROAD_HW:
                return self.road
            if abs(u) <= WING and abs(v) < PAR_IN + splay(u) + 0.25:
                return self.verge
        if path_in(u, v) > 0.0:
            return self.gravel
        if z > -0.006:
            return 0                                      # grassy banks down to the water's muddy edge
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S
        if abs(v) < HALF_W + 2.5 + m and abs(u) < WING + 1.5:
            return False                                  # the bridge and its wings
        if abs(v) < PAR_IN + 1.9 + m and abs(u) > WING:
            return False                                  # the road on the banks
        return path_in(u, v) < -(0.4 + m)

    def dress(self):
        pass


land = Land(base=base, grass=('#7f9a49', '#89a351'), earth='#7a6548')
river = meander_river(land, [to_tile(-31.0, 36.0), to_tile(-16.0, 19.0), to_tile(-3.5, 6.0), to_tile(0.5, -6.0), to_tile(5.0, -20.0), to_tile(9.5, -40.0)],
                      width=0.8, depth=0.03, level=-0.02, wiggle=0.15, seed=18, bar='pebble', reeds=50, riffles=0, colour='#57867b', reed_h=0.05)
site = land.add(Site(land))


def bank_clear(x, y, r):
    """Trees and grass may stand on the banks right down to the water: the willows lean out over it."""
    _, k, d = river.kd.find((x, y, 0.0))
    return d > max(river.hwIn[k] + river.barW[k], river.hwOut[k]) + 0.35 * r


river.clear = bank_clear
land.build(rings=340, segs=1100)


def zg(u, v):
    return land.z(*to_tile(u, v)) / S


# ------------------------------------------------------------------ materials
SAND = cavity(ashlar('rbSandstone', '#bf9f70', '#8a7256', '#ae8d61', 0.95, 0.42, S), 0.025, 0.55)
SAND2 = cavity(ashlar('rbCutwater', '#b99a6c', '#857055', '#a98a5f', 0.8, 0.5, S), 0.025, 0.55)
VOUSSOIRS = [cavity(material(f'rbVoussoir{k}', c, 0.85, vary=v, vary_scale=1.0 / (0.5 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)), 0.02, 0.55)
             for k, (c, v) in enumerate((('#c8a978', '#bea06f'), ('#b8986a', '#ad8e61'), ('#d0b488', '#c6aa7e')))]
COPING = cavity(material('rbCoping', '#cdb58a', 0.85, vary='#bfa67b', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)), 0.02, 0.55)
ROAD = material('rbRoad', '#7d786f', 0.9, vary='#736e66', vary_scale=1.0 / (0.8 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
CSTONE = cavity(rubble('rbChurchStone', '#c8ad80', '#8d7658', 0.8, 0.35, S, vary='#b99d70'), 0.025, 0.55)
CTRIM = cavity(material('rbChurchTrim', '#dcc9a2', 0.8, vary='#d0bc94', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)), 0.02, 0.5)
SLATE = cavity(rubble('rbSlate', '#6f737a', '#50535a', 0.9, 0.45, S, vary='#7d8188', joint=0.1), 0.02, 0.5)
GLASS = material('rbGlass', '#4a5662', 0.35)
SHADE = material('rbShade', '#4d4741', 0.9)
DOOR = cavity(material('rbDoor', '#6a4a32', 0.8, vary='#5e412c', vary_scale=1.0 / (0.4 * S)), 0.02, 0.5)
IRON = material('rbIron', '#56534e', 0.5, metallic=0.4)
MATS = {'sand': SAND, 'cut': SAND2, 'coping': COPING, 'road': ROAD, 'cstone': CSTONE, 'ctrim': CTRIM, 'slate': SLATE,
        'glass': GLASS, 'shade': SHADE, 'door': DOOR, 'iron': IRON}


def place(build, z=0.0):
    """Builds a piece in the bridge's own frame, turns it into the scene's and sets it z (tile units) up."""
    before = set(bpy.data.objects)
    build()
    mw = Matrix.Translation((0.0, 0.0, z)) @ Matrix.Rotation(TH, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


def quad_solid(bm, ring_a, ring_b):
    """A solid between two outlines of (x, y, z) metre points."""
    add_prism(bm, [bm.verts.new(PK.p(*q)) for q in ring_a], [bm.verts.new(PK.p(*q)) for q in ring_b])


def pyramid(bm, cx, cy, hw, a, z0, z1):
    """A square pyramid (a pier's cap) hw half-wide about (cx, cy), turned by a."""
    c, s_ = math.cos(a), math.sin(a)
    base_ = [bm.verts.new(PK.p(cx + c * du - s_ * dv, cy + s_ * du + c * dv, z0)) for du, dv in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
    tip = bm.verts.new(PK.p(cx, cy, z1))
    for k in range(4):
        bm.faces.new((base_[k], base_[(k + 1) % 4], tip))
    bm.faces.new(list(reversed(base_)))


# ------------------------------------------------------------------ the bridge
WALL_US = sorted(set([round(-WING + 0.25 * k, 3) for k in range(int(2 * WING / 0.25) + 1)] + [-END, END]))


def bridge():
    K = Kit(PK)
    # the body in elevation: the arches cut at their soffits, the piers and abutments running down into the bed
    outline = [(-END, -2.0)]
    for c in CENTRES:
        outline += [(c - R, -2.0), (c - R, SPRING)]
        outline += [(c - R * math.cos(math.pi * k / 40), SPRING + R * math.sin(math.pi * k / 40)) for k in range(1, 40)]
        outline += [(c + R, SPRING), (c + R, -2.0)]
    outline += [(END, -2.0)]
    us = [END - 0.5 * k for k in range(int(2 * END / 0.5) + 1)]
    outline += [(u, deck(u) - 0.3) for u in us]
    K.prism_y('sand', -HALF_W, HALF_W, outline)

    # the cutwaters on both faces of each pier: coursed, each course set in a little (battered), under a sloped cap
    zc = SPRING + 0.5
    courses = [-2.0, 0.1, 0.55, 1.0, zc]
    for pc in PIERS:
        for s in (-1.0, 1.0):
            for k in range(len(courses) - 1):
                inset = 0.06 * k
                hw, nose = PIER_W / 2 - inset, 1.8 - 1.6 * inset
                K.solid('cut', [(pc - hw, s * (HALF_W - 0.3)), (pc, s * (HALF_W + nose)), (pc + hw, s * (HALF_W - 0.3))],
                        courses[k] - (0.02 if k else 0.0), courses[k + 1])
            hw, nose = PIER_W / 2 - 0.12, 1.8 - 1.6 * 0.18 + 0.12
            K.solid('coping', [(pc - hw - 0.1, s * (HALF_W - 0.3)), (pc, s * (HALF_W + nose)), (pc + hw + 0.1, s * (HALF_W - 0.3))], zc - 0.02, zc + 0.16)
            bm = K.bm('coping')
            pts = [(pc, s * (HALF_W + nose - 0.05), zc + 0.15), (pc - hw, s * (HALF_W - 0.3), zc + 0.15), (pc + hw, s * (HALF_W - 0.3), zc + 0.15),
                   (pc, s * (HALF_W - 0.3), zc + 1.45)]
            vs = [bm.verts.new(PK.p(*q)) for q in pts]
            for f in ((0, 1, 3), (0, 3, 2), (0, 2, 1), (1, 2, 3)):
                bm.faces.new([vs[j] for j in f])

    # quoins up the abutments' ends: long and short stones in turn, standing proud
    for s in (-1.0, 1.0):
        for e in (-1.0, 1.0):
            z, k = 1.0, 0
            while z < deck(END) - 1.1:
                w = 1.0 if k % 2 else 0.6
                K.box('coping', e * (END - w), s * (HALF_W - 0.2), e * (END - 0.02), s * (HALF_W + 0.08), z, z + 0.44)
                z += 0.47
                k += 1
    K.build(MATS, name='rbBody')

    # the voussoirs of each ring, standing proud of both faces and a little below the soffit, three shades of stone
    rings = [bmesh.new(), bmesh.new(), bmesh.new()]
    n = 21
    for c in CENTRES:
        for i in range(n):
            a0, a1 = math.pi * (i + 0.04) / n, math.pi * (i + 0.96) / n
            ro = R + RING * (1.0 if i % 2 == 0 else 0.78)
            bm = rings[rng.randrange(3)]
            for v0, v1 in ((-HALF_W - 0.14, -HALF_W + 0.45), (HALF_W - 0.45, HALF_W + 0.14)):
                pts = [PK.p(c - rr * math.cos(a), vv, SPRING + rr * math.sin(a)) for vv in (v0, v1)
                       for a, rr in ((a0, R - 0.05), (a1, R - 0.05), (a1, ro), (a0, ro))]
                vs = [bm.verts.new(p) for p in pts]
                for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                    bm.faces.new([vs[j] for j in f])
    for k, bm in enumerate(rings):
        finish(f'rbRing{k}', bm, VOUSSOIRS[k], smooth_sides=False)

    # the string course along both faces, under the parapets
    for s in (-1.0, 1.0):
        loft(f'rbString{int(s)}', SAND2, [[(PK.p(u, s * vv, deck(u) + dz)) for vv, dz in
                                            ((HALF_W - 0.25, -0.66), (HALF_W + 0.13, -0.66), (HALF_W + 0.2, -0.56), (HALF_W + 0.2, -0.28), (HALF_W - 0.25, -0.28))]
                                           for u in us], cap=True, smooth=False)

    # the parapets running on into the splayed wing walls, the kerbs inside them, their coping in saddleback blocks
    for s in (-1.0, 1.0):
        rings_ = []
        for u in WALL_US:
            sp = splay(u)
            low = abs(u) > END - 0.4
            zb = min(deck(u) - 0.3, zg(u, s * (PAR_IN + sp)) - 1.0, zg(u, s * (PAR_OUT + sp)) - 1.0) if low else deck(u) - 0.3
            zt = deck(u) + 0.92
            rings_.append([PK.p(u, s * vv, zz) for vv, zz in ((PAR_IN + sp, zb), (PAR_OUT + sp, zb), (PAR_OUT + sp, zt), (PAR_IN + sp, zt))])
        loft(f'rbParapet{int(s)}', SAND, rings_, cap=True, smooth=False)
        loft(f'rbKerb{int(s)}', COPING, [[PK.p(u, s * vv, deck(u) + dz) for vv, dz in
                                          ((PAR_IN + splay(u) - 0.34, -0.12), (PAR_IN + splay(u) + 0.03, -0.12), (PAR_IN + splay(u) + 0.03, 0.17), (PAR_IN + splay(u) - 0.34, 0.17))]
                                         for u in WALL_US], cap=True, smooth=False)
    cop = bmesh.new()
    for s in (-1.0, 1.0):
        for ua, ub in ((-WING + 0.35, -END), (-END, END), (END, WING - 0.35)):
            nb = max(1, round((ub - ua) / 1.2))
            for j in range(nb):
                blocks = []
                for uu in (ua + (ub - ua) * j / nb + 0.025, ua + (ub - ua) * (j + 1) / nb - 0.025):
                    sp, zt = splay(uu), deck(uu) + 0.92
                    vi, vo = PAR_IN + sp - 0.07, PAR_OUT + sp + 0.07
                    blocks.append([(uu, s * vi, zt - 0.03), (uu, s * vo, zt - 0.03), (uu, s * vo, zt + 0.14), (uu, s * (vi + vo) / 2, zt + 0.26), (uu, s * vi, zt + 0.14)])
                quad_solid(cop, *blocks)
    finish('rbCoping', cop, COPING, smooth_sides=False)

    # the terminal piers at the wing walls' ends, under pyramid caps
    K2 = Kit(PK)
    for e in (-1.0, 1.0):
        for s in (-1.0, 1.0):
            u = e * (WING + 0.2)
            v = s * ((PAR_IN + PAR_OUT) / 2 + splay(WING))
            a = math.atan(1.7 * 1.6 / (WING - END)) * e * s
            zt = deck(WING) + 1.35
            K2.turned_box('sand', u, v, 1.05, 1.05, min(zg(u, v - 0.8), zg(u, v + 0.8)) - 0.8, zt, a)
            K2.turned_box('coping', u, v, 1.3, 1.3, zt - 0.02, zt + 0.2, a)
            pyramid(K2.bm('coping'), u, v, 0.6, a, zt + 0.18, zt + 0.85)
    # the road over the bridge, cambered
    K2.build(MATS, name='rbEnds')
    loft('rbRoad', ROAD, [[PK.p(u, vv, deck(u) + dz) for vv, dz in
                           ((-ROAD_HW, -0.35), (ROAD_HW, -0.35), (ROAD_HW, 0.0), (1.4, 0.05), (0.0, 0.07), (-1.4, 0.05), (-ROAD_HW, 0.0))]
                          for u in [END + 0.4 - 0.5 * k for k in range(int((2 * END + 0.8) / 0.5) + 1)]], cap=True, smooth=False)


place(bridge)


# ------------------------------------------------------------------ St John's Church on the rise beyond the far bank
TU0, TU1, TV0, TV1 = 7.2, 11.6, 11.5, 15.9                 # the tower
NU0, NU1, NV0, NV1 = 11.4, 21.2, 10.8, 16.6                # the nave
CU0, CU1, CV0, CV1 = 21.0, 23.8, 12.0, 15.4                # the chancel
VC = (NV0 + NV1) / 2


def church():
    K = Kit(PK)
    pts = [(u, v) for u in (TU0, NU0, (NU0 + NU1) / 2, NU1, CU1) for v in (NV0, VC, NV1)]
    grounds = [zg(u, v) for u, v in pts]
    floor = max(grounds) + 0.25
    z0 = min(grounds) - 0.8
    eave, ridge = floor + 4.9, floor + 8.1
    # the nave: walls and gables in one, its roof a slab of slate, the east gable coped and crossed
    K.prism_x('cstone', NU0, NU1, [(NV0, z0), (NV1, z0), (NV1, eave), (VC, ridge - 0.25), (NV0, eave)])
    K.band('ctrim', [(NU0, NV0), (NU1, NV0), (NU1, NV1), (NU0, NV1)], z0, floor + 0.2, 0.25)
    run = VC - NV0 + 0.45
    slope = (ridge - (eave - 0.35)) / run
    K.prism_x('slate', NU0 - 0.15, NU1 + 0.05, [(NV0 - 0.45, eave - 0.35), (VC, ridge), (NV1 + 0.45, eave - 0.35), (NV1 + 0.45, eave - 0.62),
                                             (VC, ridge - 0.3), (NV0 - 0.45, eave - 0.62)])
    out = [(dv, ridge - abs(dv) * slope) for dv in (-(run - 0.1), 0.0, run - 0.1)]
    K.relief('ctrim', NU1, VC, 1.0, 0.0, -0.3, 0.2, [(out[0][0], out[0][1] - 0.2), (0.0, ridge - 0.2), (out[2][0], out[2][1] - 0.2),
                                                     (out[2][0], out[2][1] + 0.3), (0.0, ridge + 0.3), (out[0][0], out[0][1] + 0.3)])
    K.box('ctrim', NU1 - 0.1, VC - 0.12, NU1 + 0.14, VC + 0.12, ridge + 0.2, ridge + 1.7)
    K.box('ctrim', NU1 - 0.1, VC - 0.55, NU1 + 0.14, VC + 0.55, ridge + 1.0, ridge + 1.25)
    # buttresses between the bays, lancets in the bays
    bays = [NU0 + 0.35 + (NU1 - NU0 - 0.7) * k / 4 for k in range(5)]
    for u in bays:
        for s, v in ((-1.0, NV0), (1.0, NV1)):
            K.buttress(u, v, 0.0, s, 0.65, 0.95, eave - 0.5, steps=2, role='ctrim', z0=z0)
    for k in range(4):
        u = (bays[k] + bays[k + 1]) / 2
        for s, v in ((-1.0, NV0), (1.0, NV1)):
            K.gothic_window(u, v, floor + 1.4, 0.9, 2.5, 0.0, s, lights=1, frame='ctrim', glass='glass', depth=0.4)
    # the chancel, lower, with its own roof and lancet
    ce, cr = floor + 3.9, floor + 6.1
    K.prism_x('cstone', CU0, CU1, [(CV0, z0), (CV1, z0), (CV1, ce), ((CV0 + CV1) / 2, cr - 0.2), (CV0, ce)])
    K.prism_x('slate', NU1 - 0.1, CU1 + 0.3, [(CV0 - 0.35, ce - 0.3), ((CV0 + CV1) / 2, cr), (CV1 + 0.35, ce - 0.3), (CV1 + 0.35, ce - 0.55),
                                             ((CV0 + CV1) / 2, cr - 0.27), (CV0 - 0.35, ce - 0.55)])
    K.gothic_window((CU0 + CU1) / 2 + 0.2, CV0, floor + 1.2, 0.8, 2.0, 0.0, -1.0, lights=1, frame='ctrim', glass='glass', depth=0.4)
    for s, v in ((-1.0, CV0), (1.0, CV1)):
        K.buttress(CU1 - 0.35, v, 0.0, s, 0.6, 0.8, ce - 0.4, steps=2, role='ctrim', z0=z0)
    K.buttress(CU1, CV0 + 0.4, 1.0, 0.0, 0.6, 0.8, ce - 0.4, steps=2, role='ctrim', z0=z0)
    K.buttress(CU1, CV1 - 0.4, 1.0, 0.0, 0.6, 0.8, ce - 0.4, steps=2, role='ctrim', z0=z0)
    # the west tower: angle buttresses, string courses, the door, a lancet, the belfry's louvred openings
    top = floor + 10.6
    K.box('cstone', TU0, TV0, TU1, TV1, z0, top)
    sq = [(TU0, TV0), (TU1, TV0), (TU1, TV1), (TU0, TV1)]
    K.band('ctrim', sq, z0, floor + 0.2, 0.25)
    for zz in (floor + 4.0, floor + 7.4):
        K.band('ctrim', sq, zz, zz + 0.3, 0.16)
    for cu, cv, su, sv in ((TU0, TV0, -1.0, -1.0), (TU1, TV0, 1.0, -1.0), (TU0, TV1, -1.0, 1.0)):
        K.buttress(cu - su * 0.5, cv, 0.0, sv, 0.7, 0.85, floor + 7.2, steps=3, role='ctrim', z0=z0)
        K.buttress(cu, cv - sv * 0.5, su, 0.0, 0.7, 0.85, floor + 7.2, steps=3, role='ctrim', z0=z0)
    tc = (TV0 + TV1) / 2
    K.portal(TU0, tc, floor, 1.4, 2.7, -1.0, 0.0, orders=2, shape='pointed', frame='ctrim', inner='cstone', door='door', step=0.3)
    K.gothic_window(TU0, tc, floor + 4.6, 0.8, 2.0, -1.0, 0.0, lights=1, frame='ctrim', glass='glass', depth=0.4)
    for nx, ny, x, y in ((-1.0, 0.0, TU0, tc), (0.0, -1.0, (TU0 + TU1) / 2, TV0), (1.0, 0.0, TU1, tc), (0.0, 1.0, (TU0 + TU1) / 2, TV1)):
        K.opening('ctrim', x, y, floor + 7.85, 1.4, 2.45, nx, ny, 'pointed', 0.55)
        K.opening('shade', x, y, floor + 8.0, 0.95, 2.05, nx, ny, 'pointed', 0.36)
        for j in range(4):
            K.opening('ctrim', x, y, floor + 8.2 + 0.34 * j, 0.95, 0.09, nx, ny, 'rect', 0.46)
    # the parapet, corner pinnacles and the spire with its cross
    K.band('ctrim', sq, top - 0.05, top + 0.35, 0.22)
    for x0, y0, x1, y1 in ((TU0, TV0, TU1, TV0 + 0.35), (TU0, TV1 - 0.35, TU1, TV1), (TU0, TV0 + 0.35, TU0 + 0.35, TV1 - 0.35), (TU1 - 0.35, TV0 + 0.35, TU1, TV1 - 0.35)):
        K.box('cstone', x0, y0, x1, y1, top + 0.3, top + 1.15)
    for cu, cv in sq:
        K.pinnacle(cu + (0.25 if cu == TU0 else -0.25), cv + (0.25 if cv == TV0 else -0.25), top + 0.3, 2.6, 0.6, shaft='ctrim', top='ctrim')
    K.spire((TU0 + TU1) / 2, tc, top + 0.1, 1.95, 9.5, SLATE, sides=8, finial='cross', finial_mat=IRON, name='rbSpire')
    K.build(MATS, name='rbChurch')
    return floor


CH_FLOOR = []
place(lambda: CH_FLOOR.append(church()))


# ------------------------------------------------------------------ gums on the slopes, willows at the water, grass
def groves(groups):
    pts = [(*to_tile(u, v), r * S) for u, v, r in groups]

    def mask(x, y):
        return max(1.0 - math.hypot(x - cx, y - cy) / r for cx, cy, r in pts) + 0.25 * N(x * 2.4, y * 2.4, 6.6)
    return mask


def keep_clear(x, y, r):
    """Off the church and its path, and nothing in front of the bridge that would stand over its arches."""
    u, v = to_local(x, y)
    m = r / S
    if rect_d(u, v, (TU0 - 1.0, NV0 - 1.5, CU1 + 1.0, NV1 + 1.0)) < m:
        return True
    if -13.0 - m < v < 0.0 and abs(u) < WING + 2.0:
        return True
    return path_in(u, v) > -(0.6 + m)


GUM = ('#6f805d', '#7d8c68', '#627350')
WILLOW = ('#95ad58', '#a3b964', '#86a04c')
GUMS = wood(land, groves([(-22.0, 9.0, 9.0), (-10.0, 25.0, 7.0), (5.0, 26.0, 7.0), (20.0, 21.0, 6.0), (22.0, -13.0, 7.0), (-23.0, -12.0, 7.0), (-9.0, 14.0, 4.0)]),
     kind='broadleaf', size=0.1, density=1.6, cap=110, seed=61, colours=GUM, gaps=0.05, edge=0.1, avoid=keep_clear)
WILLOWS = wood(land, groves([(-18.0, -20.0, 5.0), (-4.0, -27.0, 5.0), (16.0, -16.0, 5.0), (17.0, -25.0, 4.5), (-16.0, 6.0, 5.0), (-24.0, 19.0, 5.0), (3.0, 8.0, 3.5)]),
     kind='broadleaf', size=0.08, density=1.8, cap=80, seed=62, colours=WILLOW, gaps=0.0, edge=0.1, avoid=keep_clear)
print('BBDEBUG trees', len(GUMS), len(WILLOWS))
grass_drifts(land, None, size=0.018, density=1.6, cap=600, seed=33, colours=('#748f42', '#82994b', '#6b863d'), avoid=keep_clear)


# ------------------------------------------------------------------ ducks on the water: mallard drakes and hens
DUCK = {k: [] for k in ('grey', 'chest', 'green', 'brown', 'head', 'bill', 'tail')}
LEVEL = -0.02 / S


def duck(u, v, a, drake):
    x, y = to_tile(u, v)
    mx, my = x / S, y / S
    c, s_ = math.cos(a), math.sin(a)

    def at(f, h, r, squat, role):
        DUCK[role].append((PK.p(mx + c * f, my + s_ * f, LEVEL + h), r * S, squat))
    body = 'grey' if drake else 'brown'
    at(-0.2, 0.12, 0.45, 0.6, body)
    at(0.18, 0.12, 0.42, 0.62, 'chest' if drake else 'brown')
    at(-0.62, 0.26, 0.2, 0.7, 'tail' if drake else 'brown')
    at(0.4, 0.42, 0.17, 1.0, 'green' if drake else 'head')
    at(0.5, 0.62, 0.24, 0.95, 'green' if drake else 'head')
    at(0.78, 0.58, 0.12, 0.55, 'bill')


n_ducks, tries = 0, 0
while n_ducks < 9 and tries < 900:
    tries += 1
    u, v = rng.uniform(-6.0, 14.0), rng.uniform(-24.0, -7.0)
    x, y = to_tile(u, v)
    k, d, _ = river.local(x, y)
    if d < 0.6 * min(river.hwIn[k], river.hwOut[k]) and math.hypot(x, y) < 1.25:
        duck(u, v, rng.uniform(0.0, 2 * math.pi), n_ducks % 2 == 0)
        n_ducks += 1
DUCK_MATS = {'grey': material('rbDuckGrey', '#bdb7aa', 0.7), 'chest': material('rbDuckChest', '#7a5238', 0.7),
             'green': material('rbDuckGreen', '#2f6a45', 0.35), 'brown': material('rbDuckBrown', '#8d6c4b', 0.8, vary='#7c5d40', vary_scale=900.0),
             'head': material('rbDuckHead', '#7a5c40', 0.8), 'bill': material('rbDuckBill', '#d9a83a', 0.5), 'tail': material('rbDuckTail', '#57524c', 0.7)}
for role, blobs in DUCK.items():
    if blobs:
        blob_cloud(f'rbDucks{role}', DUCK_MATS[role], blobs, subdivisions=2)


# ------------------------------------------------------------------ people on the bridge, the banks and the church path
KP = Kit(PK)
spots = []
for u, v, on_deck in ((-6.5, -1.9, True), (-5.6, -1.4, True), (8.0, 1.9, True), (-15.5, 1.7, True), (14.0, 9.4, False), (19.5, 9.0, False),
                      (-12.0, -9.5, False), (-15.0, -12.0, False), (5.6, 13.0, False)):
    x, y = to_tile(u, v)
    z = deck(u) + 0.05 if on_deck else land.z(x, y) / S
    spots.append((x / S, y / S, z))
KP.people(spots, PK.people_scale(1.5), seed=1823)

render('richmond-bridge')
