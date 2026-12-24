# The Bahrain Pearling Trail (Pearling, Testimony of an Island Economy) in the high-quality look (hq.py,
# parts.py, scenery.py), laid out in metres: old Muharraq's pearl merchants' quarter on its sea front. The
# merchants' houses of coral stone under lime plaster in three sandy tones, set askew along lanes of every
# width as an old town grows: most two storeys round their courts, a few tall block houses, their flat
# roofs edged with pointed crenellations, some with a small upper room, all crowned by wind towers open on
# all four sides in tall slots; teak doors in white gypsum arches, the upper rooms' tall arched windows
# behind dark wooden screens; the Siyadi house the largest; the Siyadi mosque beside a small palm square,
# white, with its shaded arcade, its small dome and its round minaret with a balcony; date palms in the
# courts and along the lanes of packed sand. In front the stone sea wall and the shallow turquoise Gulf, a
# stone jetty with pearling dhows moored along it and more at anchor, their lateen yards lowered with the
# sails furled and lashed along them; and on the shore the small Bu Maher fort with its one round tower,
# where the trail begins; people.
# Liberties: the fort, 3.5 km from the Siyadi houses in life, drawn beside them on the same shore; the
# houses drawn closer together than Muharraq's lanes.
# Run: blender -b --factory-startup -P bahrain-pearling-trail.py -- out-1024.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise
import hq

setup(base=False)
rng = random.Random(1932)
PL = Plan(0.03, origin=(0.0, 6.0))
S = PL.S
LAND = 0.03                                     # the town's ground, tile units above G
SEA = -0.003                                    # the sea's surface, a hair under the turf's top
BED = -0.025                                    # the shallow sea floor
SHORE = -14.0                                   # the sea wall's line (metres)
R_EDGE = 1.495

M['bpPlaster'] = material('bpPlaster', '#e2d1ae', 0.9, vary='#d6c4a0', vary_scale=18, bump=0.15, bump_scale=200)
M['bpPlaster2'] = material('bpPlaster2', '#d8c29a', 0.9, vary='#ccb58d', vary_scale=18, bump=0.15, bump_scale=200)
M['bpPlaster3'] = material('bpPlaster3', '#cdb187', 0.9, vary='#c2a67c', vary_scale=18, bump=0.15, bump_scale=200)
M['bpWhite'] = material('bpWhite', '#f3eee2', 0.85, vary='#ebe5d7', vary_scale=18, bump=0.1, bump_scale=200)
M['bpTeak'] = material('bpTeak', '#6b4a2e', 0.6, vary='#5e4027', vary_scale=20)
M['bpScreen'] = material('bpScreen', '#3f2d20', 0.7)
M['bpDark'] = material('bpDark', '#2a2420', 0.9)
M['bpStone'] = material('bpStone', '#b8a685', 0.9, vary='#a99778', vary_scale=25, bump=0.4, bump_scale=150)
M['bpPave'] = material('bpPave', '#d8c8a6', 0.9, vary='#ccbb98', vary_scale=12, bump=0.2, bump_scale=300)
M['bpBed'] = material('bpBed', '#e2d4ae', 0.9, vary='#d6c7a0', vary_scale=20)
M['bpHull'] = material('bpHull', '#8a6440', 0.7, vary='#7a5636', vary_scale=20)
M['bpFurl'] = material('bpFurl', '#c9ad7e', 0.9, vary='#bb9f71', vary_scale=60, bump=0.5, bump_scale=400)
M['bpRope'] = material('bpRope', '#6e5638', 0.9)
M['bpPalm'] = material('bpPalm', '#56803a', 0.8, vary='#628c42', vary_scale=40)


def nz(x, y, s):
    return noise.noise(Vector((x, y, s)))


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def base(x, y):
    """The ground (tile units): the town level behind the sea wall; in front the shallow sea floor, rising
    to just under the water by the wall and at the tile's edge."""
    mx, my = to_m(x, y)
    if my >= SHORE:
        return LAND
    inner = 1.0 - smooth((math.hypot(x, y) - (PLINTH_R - 0.1)) / 0.09)
    depth = (SEA - 0.005 - BED) * smooth((SHORE - my) / 1.5) * inner
    return SEA - 0.005 - depth + 0.002 * nz(x * 6.0, y * 6.0, 2.0) * inner


# ------------------------------------------------------------------ the water: clear and turquoise over the sand, cut flat and matte at the edge
def water():
    mat = material('bpWater', '#d2eef2', 0.06, bump=0.06, bump_scale=60.0, transmission=1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf, out = n['Principled BSDF'], n['Material Output']
    bsdf.inputs['IOR'].default_value = 1.12
    clear = n.new('ShaderNodeBsdfTransparent')
    mix = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], mix.inputs['Fac'])
    l.new(bsdf.outputs['BSDF'], mix.inputs[1])
    l.new(clear.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    vol = n.new('ShaderNodeVolumeAbsorption')
    vol.inputs['Color'].default_value = lin('#2fb8c8')
    vol.inputs['Density'].default_value = 20.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The sea in section at the tile's edge: one matte turquoise; from within, the water going on; no shadow."""
    mat = material('bpWaterCut', '#2a8f9e', 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#25808d')
    face = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'], face.inputs[0])
    l.new(bsdf.outputs[0], face.inputs[1])
    l.new(beyond.outputs[0], face.inputs[2])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(face.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


M['bpWater'] = water()
M['bpWaterCut'] = water_cut()

# ------------------------------------------------------------------ the quarter's plan: each house (centre, width, depth, turn, height, plaster, court,
# wind towers as corners of the court's ring or as spots on a block's roof, an upper room on a wing or a spot)
HOUSES = [((-33.0, -2.5), 14.0, 14.0, 5.0, 7.4, 'plaster', True, ['rf'], 'f'),
          ((-16.0, -1.5), 15.0, 16.0, -3.0, 8.4, 'plaster2', True, ['rf', 'lb'], None),
          ((0.5, -3.0), 11.0, 11.0, 7.0, 9.4, 'plaster3', False, [(2.6, 2.6)], (-2.0, -1.2)),
          ((17.5, -1.5), 15.0, 14.0, -6.0, 7.6, 'plaster', True, ['lf'], 'b'),
          ((34.5, -3.5), 12.0, 13.0, 4.0, 8.0, 'plaster3', True, ['rb'], None),
          ((-31.0, 17.5), 13.0, 15.0, -5.0, 8.0, 'plaster2', True, ['rf'], 'l'),
          ((-10.5, 19.5), 19.0, 18.0, 2.0, 9.6, 'plaster', True, ['lf', 'rb'], 'f'),          # the Siyadi house
          ((9.5, 15.5), 12.0, 11.0, -8.0, 7.2, 'plaster3', True, ['rf'], None),
          ((-20.0, 37.5), 13.0, 12.0, 6.0, 7.6, 'plaster3', True, ['rf'], None),
          ((-1.5, 37.5), 14.0, 13.0, -4.0, 8.6, 'plaster2', True, ['lb'], 'f'),
          ((15.5, 33.5), 13.0, 12.0, 9.0, 7.0, 'plaster', True, ['rb'], None),
          ((31.5, 31.0), 9.0, 9.0, -7.0, 6.6, 'plaster2', False, [(1.8, 1.8)], (-1.8, -1.6))]
MOSQUE = (25.0, 11.0, 39.0, 23.0)
SQUARE = (16.6, 8.0, 24.5, 24.0)


def wing_of(w, d):
    return min(4.5, (min(w, d) - 4.0) / 2)


def in_court(mx, my):
    for (cx, cy), w, d, a, H, role, court, towers, room in HOUSES:
        if court:
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            u, v = (mx - cx) * ca + (my - cy) * sa, -(mx - cx) * sa + (my - cy) * ca
            wg = wing_of(w, d)
            if abs(u) < w / 2 - wg and abs(v) < d / 2 - wg:
                return True
    return False


class Ground(Land):
    def pick(self, z, nzv, x, y):
        if z < SEA - 0.001:
            return self.i['bed']
        mx, my = to_m(x, y)
        if math.hypot(x, y) < PLINTH_R - 0.03 and (in_court(mx, my) or (SQUARE[0] < mx < SQUARE[2] and SQUARE[1] < my < SQUARE[3])):
            return self.i['pave']
        return 0

    def build(self, rings=340, segs=1100):
        self.ob = ground_tile(self.z, self.mats, self.pick, rings=rings, segs=segs, side_as={self.i['bed']: self.i['cut']})
        return self.ob


land = Ground(base=base, grass=('#c4ad86', '#c9b28b'), earth='#bfa67f')
land.i = {k: land.mat(M[m]) for k, m in (('bed', 'bpBed'), ('pave', 'bpPave'), ('cut', 'bpWaterCut'))}
land.build()


# ------------------------------------------------------------------ the sea's surface, level to the tile's edge and cut clean there
def sea():
    ns = 720
    bm = bmesh.new()
    out = []
    for k in range(ns):
        t = 2 * math.pi * k / ns
        wet = base((PLINTH_R - 0.012) * math.cos(t), (PLINTH_R - 0.012) * math.sin(t)) < SEA - 0.001
        out.append(R_EDGE if wet else PLINTH_R - 0.04)
    rings = [[bm.verts.new((f * out[k] * math.cos(2 * math.pi * k / ns), f * out[k] * math.sin(2 * math.pi * k / ns), G + SEA)) for k in range(ns)]
             for f in (0.25, 0.5, 0.75, 1.0)]
    centre = bm.verts.new((0.0, 0.0, G + SEA))
    for k in range(ns):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % ns]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(ns):
            bm.faces.new((a[k], b[k], b[(k + 1) % ns], a[(k + 1) % ns]))
    edge = rings[-1]
    foot = [bm.verts.new((out[k] * math.cos(2 * math.pi * k / ns), out[k] * math.sin(2 * math.pi * k / ns), G - hq.TURF)) for k in range(ns)]
    for k in range(ns):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % ns], edge[(k + 1) % ns])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('sea', bm, [M['bpWater'], M['bpWaterCut']], smooth=False)


sea()
ZL = LAND / S                                   # the town's ground in metres
K = Kit(PL)


# ------------------------------------------------------------------ the merchants' houses, their wind towers and upper rooms
def frame(cx, cy, a):
    """A house's own (u across its front, v into it) to the plan's metres."""
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + u * ca - v * sa, cy + u * sa + v * ca)


def rect(F, u0, v0, u1, v1):
    return [F(u0, v0), F(u1, v0), F(u1, v1), F(u0, v1)]


def facade(x, y, nx, ny, L):
    """A street front of length L about (x, y) facing (nx, ny): the door in its gypsum arch, small barred
    windows below, the upper floor's tall arched windows behind dark screens, gypsum panels between."""
    n = max(2, int(L / 3.0))
    for k in range(n):
        u = -L / 2 + (k + 0.5) * L / n
        px, py = x - ny * u, y + nx * u
        if k == n // 2:
            K.opening('white', px, py, ZL, 2.0, 3.1, nx, ny, 'round', 0.2)
            K.opening('teak', px, py, ZL, 1.4, 2.6, nx, ny, 'round', 0.28)
        else:
            K.opening('screen', px, py, ZL + 1.1, 0.8, 1.0, nx, ny, 'rect', 0.22)
        K.opening('white', px, py, ZL + 4.2, 1.6, 2.6, nx, ny, 'round', 0.2)
        K.opening('screen', px, py, ZL + 4.4, 1.1, 2.1, nx, ny, 'round', 0.28)
        K.opening('white', px, py, ZL + 3.4, 1.4, 0.55, nx, ny, 'rect', 0.2)


def wind_tower(F, a, u, v, h, top, role):
    """A wind tower, h metres from its middle to each face: its square shaft open on all four sides in
    tall slots, its crenellated head."""
    K.turned_box(role, *F(u, v), 2 * h, 2 * h, top - 6.6, top, a)
    ca, sa = math.cos(a), math.sin(a)
    for lu, lv in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
        nx, ny = lu * ca - lv * sa, lu * sa + lv * ca
        fx, fy = F(u + lu * h, v + lv * h)
        for s in (-0.4 * h, 0.4 * h):
            K.opening('dark', fx - ny * s, fy + nx * s, top - 4.4, 0.47 * h, 3.6, nx, ny, 'rect', 0.3)
    K.band(role, rect(F, u - h, v - h, u + h, v + h), top - 0.5, top, 0.2)
    K.merlons(rect(F, u - h + 0.05, v - h + 0.05, u + h - 0.05, v + h - 0.05), top, closed=True, w=0.4, h=0.35, step=0.8, depth=0.25, role=role,
              caps=role)


def upper_room(F, a, u, v, lu, lv, top, role):
    """A small room on the roof, lu by lv metres, its door to the front."""
    K.turned_box(role, *F(u, v), lu, lv, top - 0.3, top + 2.6, a)
    K.band(role, rect(F, u - lu / 2, v - lv / 2, u + lu / 2, v + lv / 2), top + 2.6, top + 3.1, -0.2)
    dx, dy = F(u, v - lv / 2)
    K.opening('white', dx, dy, top, 1.0, 1.9, math.sin(a), -math.cos(a), 'round', 0.2)
    K.opening('teak', dx, dy, top, 0.7, 1.6, math.sin(a), -math.cos(a), 'round', 0.26)


CORNERS = {'lf': (-1, -1), 'rf': (1, -1), 'lb': (-1, 1), 'rb': (1, 1)}
WINGS = {'f': (0, -1), 'b': (0, 1), 'l': (-1, 0), 'r': (1, 0)}


def house(cxy, w, d, a_deg, H, role, court, towers, room):
    a = math.radians(a_deg)
    F = frame(*cxy, a)
    top = ZL + H
    if court:
        wg = wing_of(w, d)
        K.turned_box(role, *F(0, -d / 2 + wg / 2), w, wg, ZL - 0.5, top, a)                  # the four wings round the court
        K.turned_box(role, *F(0, d / 2 - wg / 2), w, wg, ZL - 0.5, top, a)
        K.turned_box(role, *F(-w / 2 + wg / 2, 0), wg, d - 2 * wg, ZL - 0.5, top, a)
        K.turned_box(role, *F(w / 2 - wg / 2, 0), wg, d - 2 * wg, ZL - 0.5, top, a)
        K.band(role, rect(F, -w / 2 + wg, -d / 2 + wg, w / 2 - wg, d / 2 - wg), top, top + 0.9, 0.3)
        K.palm(*F(0.8, -0.6), rng.uniform(7.0, 9.0), z=ZL, name=f'courtPalm{cxy[0]:.0f}{cxy[1]:.0f}')
        for c in towers:
            su, sv = CORNERS[c]
            wind_tower(F, a, su * (w / 2 - wg / 2), sv * (d / 2 - wg / 2), min(1.6, wg / 2 - 0.45), top + 5.2 + rng.uniform(0.0, 1.4), role)
        if room:
            su, sv = WINGS[room]
            lu, lv = (4.0, 2.8) if sv else (2.8, 4.0)
            upper_room(F, a, su * (w / 2 - wg / 2), sv * (d / 2 - wg / 2), lu, lv, top, role)
    else:
        K.turned_box(role, *cxy, w, d, ZL - 0.5, top, a)
        for u, v in towers:
            wind_tower(F, a, u, v, 1.6, top + 5.2 + rng.uniform(0.0, 1.4), role)
        if room:
            upper_room(F, a, room[0], room[1], 4.0, 2.8, top, role)
    K.band(role, rect(F, -w / 2, -d / 2, w / 2, d / 2), top, top + 0.9, -0.3)           # the parapet, inward from the edge
    K.merlons(rect(F, -w / 2 + 0.15, -d / 2 + 0.15, w / 2 - 0.15, d / 2 - 0.15), top + 0.9, closed=True, w=0.5, h=0.45, step=1.1, depth=0.3,
              role=role, caps=role)
    K.band('white', rect(F, -w / 2, -d / 2, w / 2, d / 2), ZL + 3.0, ZL + 3.25, 0.12)  # the floor's string course
    facade(*F(0, -d / 2), math.sin(a), -math.cos(a), w)
    facade(*F(-w / 2, 0), -math.cos(a), -math.sin(a), d)


for spec in HOUSES:
    house(*spec)

# ------------------------------------------------------------------ the Siyadi mosque: its shaded arcade, its small dome, its round minaret
mx0, my0, mx1, my1 = MOSQUE
K.box('white', mx0, my0, mx1, my1, ZL - 0.5, ZL + 6.2)
K.band('white', [(mx0, my0), (mx1, my0), (mx1, my1), (mx0, my1)], ZL + 6.2, ZL + 7.0, -0.3)
K.merlons([(mx0 + 0.15, my0 + 0.15), (mx1 - 0.15, my0 + 0.15), (mx1 - 0.15, my1 - 0.15), (mx0 + 0.15, my1 - 0.15)], ZL + 7.0, closed=True,
          w=0.5, h=0.45, step=1.1, depth=0.3, role='white', caps='white')
for k in range(4):
    x = mx0 + 2.0 + k * 3.3
    if k in (1, 2):
        K.opening('teak', x, my0, ZL, 1.4, 2.7, 0.0, -1.0, 'round', 0.26)
    else:
        K.opening('screen', x, my0, ZL + 1.2, 1.4, 1.6, 0.0, -1.0, 'round', 0.26)
    K.opening('screen', x, my0, ZL + 3.9, 1.2, 1.4, 0.0, -1.0, 'round', 0.26)
for k in range(3):
    K.opening('screen', mx0, my0 + 2.5 + k * 3.5, ZL + 1.2, 1.4, 1.6, -1.0, 0.0, 'round', 0.26)
AY = my0 - 2.8                                                                        # the arcade along the front
BAYS = 6
pitch = (mx1 - mx0 - 0.6) / BAYS
for k in range(BAYS + 1):
    px = mx0 + 0.3 + k * pitch
    K.box('white', px - 0.3, AY, px + 0.3, AY + 0.6, ZL - 0.3, ZL + 3.4)
K.box('white', mx0 - 0.1, AY - 0.1, mx1 + 0.1, my0 + 0.2, ZL + 3.4, ZL + 4.1)
hw = (pitch - 0.6) / 2
for k in range(BAYS):
    xm = mx0 + 0.3 + (k + 0.5) * pitch
    arc = [(hw * math.cos(math.pi * (1 - j / 10)), ZL + 2.2 + hw * math.sin(math.pi * (1 - j / 10))) for j in range(11)]
    K.relief('white', xm, AY, 0.0, -1.0, -0.55, 0.0, [(-hw, ZL + 3.4)] + arc + [(hw, ZL + 3.4)])
DX, DY = mx0 + 6.0, my0 + 6.5
lathe('mosqueDrum', M['bpWhite'], [(2.7 * S, 0.0), (2.7 * S, 1.0 * S)], PL.p(DX, DY, ZL + 6.0), segs=32)
lathe('mosqueDome', M['bpWhite'], [(2.7 * math.cos(t * math.pi / 20) * S, 2.5 * math.sin(t * math.pi / 20) * S) for t in range(10)] + [(0.0, 2.5 * S)],
      PL.p(DX, DY, ZL + 6.95), segs=32, smooth=True)
cylinder('mosqueFinial', M['bpTeak'], 0.08 * S, 1.2 * S, PL.p(DX, DY, ZL + 9.4), segs=6)
MNX, MNY = mx1 - 2.6, my0 + 2.6
MZ = ZL + 6.0
lathe('minaret', M['bpWhite'], [(1.7 * S, 0.0), (1.45 * S, 9.0 * S), (2.15 * S, 9.0 * S), (2.15 * S, 9.6 * S), (1.0 * S, 9.6 * S), (0.95 * S, 13.2 * S),
                               (1.25 * S, 13.2 * S), (1.25 * S, 13.6 * S), (0.0, 13.6 * S)], PL.p(MNX, MNY, MZ), segs=24)
lathe('minaretRail', M['bpWhite'], [(2.15 * S, 0.0), (2.15 * S, 1.0 * S), (1.95 * S, 1.0 * S), (1.95 * S, 0.0)], PL.p(MNX, MNY, MZ + 9.6), segs=24)
lathe('minaretCap', M['bpWhite'], [(1.1 * S, 0.0), (1.0 * S, 0.6 * S), (0.6 * S, 1.3 * S), (0.0, 1.6 * S)], PL.p(MNX, MNY, MZ + 13.6), segs=24, smooth=True)
cylinder('minaretFinial', M['bpTeak'], 0.08 * S, 1.4 * S, PL.p(MNX, MNY, MZ + 15.1), segs=6)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.opening('dark', MNX + 0.98 * math.cos(a), MNY + 0.98 * math.sin(a), MZ + 10.6, 0.35, 1.5, math.cos(a), math.sin(a), 'round', 0.3)

# ------------------------------------------------------------------ the sea wall, the jetty and the dhows
WALL = math.sqrt((PL.reach - 1.2) ** 2 - (SHORE - 0.8 - PL.oy) ** 2) - 0.6
K.box('stone', -WALL, SHORE - 0.7, WALL, SHORE + 0.3, -1.4, ZL + 0.1)
K.box('stone', -WALL, SHORE - 0.8, WALL, SHORE + 0.3, ZL + 0.05, ZL + 0.55)
JX = 9.0
K.box('stone', JX - 1.6, SHORE - 20.0, JX + 1.6, SHORE - 0.5, -1.4, ZL - 0.2)
for k in range(5):
    K.box('stone', JX - 1.9, SHORE - 20.0 + k * 4.6 - 0.25, JX + 1.9, SHORE - 20.0 + k * 4.6 + 0.25, -1.4, ZL - 0.1)


def furled(name, p0, p1, rmax):
    """A lateen yard lowered with its sail furled on it: the spar, the canvas bundled thick in the middle
    and thinning to the ends, lashed round in three places."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    bar(name + 'Spar', M['bpTeak'], p0 - d * 0.08, p1 + d * 0.06, 0.14 * S)
    m = Matrix.Translation(p0) @ d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    prof = [(0.25, 0.0), (0.7, 0.1), (1.0, 0.35), (0.95, 0.6), (0.6, 0.88), (0.2, 1.0)]
    lathe(name, M['bpFurl'], [(f * rmax, t * L) for f, t in prof], (0.0, 0.0, 0.0), segs=10, matrix=m, smooth=True)
    for t in (0.22, 0.5, 0.75):
        f = next(f0 + (f1 - f0) * (t - t0) / (t1 - t0) for (f0, t0), (f1, t1) in zip(prof, prof[1:]) if t0 <= t <= t1)
        lathe(f'{name}Lash{t:.2f}', M['bpRope'], [(f * rmax * 1.1, t * L - 0.1 * S), (f * rmax * 1.1, t * L + 0.1 * S)], (0.0, 0.0, 0.0), segs=10, matrix=m)


def dhow(cx, cy, length, a, side):
    """A pearling dhow, its bow toward angle a: the hull with its raked stem and high transom stern, the
    poop deck's rail, the mast and its lowered lateen yard with the sail furled along it."""
    ca, sa = math.cos(a), math.sin(a)
    beam = length * 0.27

    def P(u, v, z):
        return PL.p(cx + ca * u - sa * v, cy + sa * u + ca * v, z)

    bm = K.bm('hull')
    rings = []
    for k in range(15):
        t = k / 14
        u = -length / 2 + t * length
        w = beam / 2 * ((0.78 + 0.22 * smooth(t / 0.5)) if t < 0.5 else max(0.05, 1.0 - ((t - 0.5) / 0.5) ** 1.8) ** 0.5)
        top = 1.4 + 0.9 * smooth((0.22 - t) / 0.22) + 0.9 * smooth((t - 0.78) / 0.22)
        keel = -0.6 + 1.5 * smooth((t - 0.85) / 0.15)
        rings.append([bm.verts.new(P(u, v, z)) for v, z in ((-w, top), (-0.85 * w, 0.15), (0.0, keel), (0.85 * w, 0.15), (w, top))])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(5):
            bm.faces.new((r0[j], r0[(j + 1) % 5], r1[(j + 1) % 5], r1[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    K.turned_box('teak', cx - ca * length * 0.36, cy - sa * length * 0.36, length * 0.2, beam * 0.7, 2.0, 2.6, a)
    mx, my = cx + ca * length * 0.08, cy + sa * length * 0.08
    K.turned_box('teak', mx, my, 0.3, 0.3, 0.8, 9.5, a)
    ox, oy = -sa * side * 0.4, ca * side * 0.4
    furled(f'yard{cx:.0f}{cy:.0f}', PL.p(cx + ca * length * 0.42 + ox, cy + sa * length * 0.42 + oy, 2.1),
           PL.p(cx - ca * length * 0.38 + ox, cy - sa * length * 0.38 + oy, 7.2), 0.36 * S)


DHOWS = [(JX + 4.2, SHORE - 11.0, 14.0, -math.pi / 2, 1.0), (JX - 4.2, SHORE - 13.5, 15.0, -math.pi / 2, -1.0),
         (JX + 9.4, SHORE - 15.0, 12.0, -math.pi / 2, 1.0), (-4.0, SHORE - 21.0, 12.5, math.radians(-120), 1.0),
         (26.0, SHORE - 10.0, 13.0, math.radians(-60), -1.0)]
for cx, cy, L, a, side in DHOWS:
    dhow(cx, cy, L, a, side)

# ------------------------------------------------------------------ the Bu Maher fort, small, its one round tower to the sea
FX0, FY0, FX1, FY1 = -28.0, -28.0, -13.0, SHORE - 0.8
K.box('stone', FX0 - 1.2, FY0 - 1.2, FX1 + 1.2, FY1 + 0.5, -1.4, ZL + 0.2)
FZ = ZL + 0.2
for wx0, wy0, wx1, wy1 in ((FX0, FY0, FX1, FY0 + 1.3), (FX0, FY1 - 1.3, FX1, FY1), (FX0, FY0 + 1.3, FX0 + 1.3, FY1 - 1.3), (FX1 - 1.3, FY0 + 1.3, FX1, FY1 - 1.3)):
    K.box('plaster2', wx0, wy0, wx1, wy1, FZ - 0.1, FZ + 5.6)
K.merlons([(FX0 + 0.65, FY0 + 0.65), (FX1 - 0.65, FY0 + 0.65), (FX1 - 0.65, FY1 - 0.65), (FX0 + 0.65, FY1 - 0.65)], FZ + 5.6, closed=True, w=0.7, h=0.7,
          step=1.4, depth=0.6, role='plaster2', caps='plaster2')
for k in range(4):
    K.opening('dark', FX0 + 5.5 + k * 2.4, FY0, FZ + 2.8, 0.3, 1.2, 0.0, -1.0, 'rect', 0.3)
    K.opening('dark', FX0, FY0 + 5.5 + k * 2.0, FZ + 2.8, 0.3, 1.2, -1.0, 0.0, 'rect', 0.3)
K.opening('white', FX1, (FY0 + FY1) / 2, FZ, 2.8, 3.6, 1.0, 0.0, 'round', 0.2)
K.opening('teak', FX1, (FY0 + FY1) / 2, FZ, 2.0, 3.0, 1.0, 0.0, 'round', 0.28)
TRX, TRY, TR = FX0 + 0.8, FY0 + 0.8, 3.9
cylinder('fortTower', M['bpPlaster2'], TR * S, (FZ + 8.4 + 1.4) * S, PL.p(TRX, TRY, -1.4), segs=32)
lathe('fortTowerTop', M['bpPlaster2'], [(TR * S, 0.0), ((TR + 0.25) * S, 0.0), ((TR + 0.25) * S, 0.5 * S), ((TR - 0.5) * S, 0.5 * S),
                                        ((TR - 0.5) * S, 0.2 * S), (0.0, 0.2 * S)], PL.p(TRX, TRY, FZ + 8.4), segs=32)
for k in range(14):
    a = 2 * math.pi * k / 14
    K.turned_box('plaster2', TRX + (TR - 0.2) * math.cos(a), TRY + (TR - 0.2) * math.sin(a), 0.8, 0.5, FZ + 8.8, FZ + 9.6, a + math.pi / 2)
for k in range(5):
    a = math.radians(150 + k * 30)
    K.opening('dark', TRX + TR * math.cos(a), TRY + TR * math.sin(a), FZ + 5.2, 0.3, 1.3, math.cos(a), math.sin(a), 'rect', 0.3)
K.palm(-18.0, -22.5, 8.0, z=FZ, name='fortPalm')

# ------------------------------------------------------------------ date palms in the square and along the lanes, people
PALMS = [(-33.0, 33.0), (-30.0, 36.5), (-35.5, 29.5), (-29.0, 29.5), (43.5, -4.0), (44.0, 2.5), (42.0, 7.5), (43.0, 14.0), (40.5, 25.0),
         (39.0, 29.0), (-43.5, -4.0), (-44.0, 4.0), (-42.0, 11.0), (19.5, 13.0), (21.5, 19.5), (19.0, 22.5)]
for k, (x, y) in enumerate(PALMS):
    K.palm(x, y, rng.uniform(7.5, 10.0), z=ZL, name=f'lanePalm{k}')

PEOPLE = [(-30.0, -12.0), (-10.0, -12.5), (4.0, -12.0), (24.0, -11.8), (JX, SHORE - 8.0, ZL - 0.2), (JX + 0.5, SHORE - 15.0, ZL - 0.2),
          (-2.0, 8.0), (-18.0, 8.5), (21.5, 16.0), (30.0, 24.5), (-6.0, 30.0), (-20.5, -20.0, FZ), (14.0, 24.5), (-28.0, 7.5), (42.0, -9.0),
          (19.0, 17.0), (22.5, 11.5)]
K.people([(p[0], p[1], p[2] if len(p) > 2 else ZL) for p in PEOPLE], PL.people_scale(1.5), seed=1932)
K.build({'plaster': M['bpPlaster'], 'plaster2': M['bpPlaster2'], 'plaster3': M['bpPlaster3'], 'white': M['bpWhite'], 'teak': M['bpTeak'],
         'screen': M['bpScreen'], 'dark': M['bpDark'], 'stone': M['bpStone'], 'hull': M['bpHull'], 'palm': M['bpPalm']}, name='muharraq')
render('bahrain-pearling-trail')
