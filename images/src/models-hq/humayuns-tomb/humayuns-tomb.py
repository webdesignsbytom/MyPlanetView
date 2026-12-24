# Humayun's Tomb (Delhi) in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the Mughal
# garden tomb on its high red sandstone platform, its arcade of deep arched cells all round with white-lined
# frames and a stair climbing into the middle of every side; the tomb in red sandstone with its chamfered
# corners: on each face the great iwan, a deep pointed arch in its tall pishtaq framed in white marble inlay,
# its back wall with a door and a marble lattice; two storeys of deep arched alcoves either side and on the
# chamfers, every frame, arch and spandrel roundel in marble standing in relief; slender shafts at the
# corners with marble buds; the parapet; the drum with its sixteen blind arches, the white marble double dome
# with its lotus crown and brass finial; the eight chhatris round it on their columns under their chajjas
# and little marble domes; the charbagh round the platform: raised stone walkways along the axes with their
# water channels between kerbs, ending in square pools with fountains, the lawns in quarters and the trees
# in groups; visitors.
# Laid out with x across the picture and y away from it, then turned to the camera.
# Run: blender -b --factory-startup -P humayuns-tomb.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from hq import window_outline

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.025, origin=(0.0, 0.0))
S = PL.S
M['htRed'] = cavity(ashlar('htRed', '#b45a3f', '#a65038', '#aa533a', 1.4, 0.6, S), 0.02, 0.5)
M['htRedDark'] = cavity(material('htRedDark', '#9a4834', 0.85, vary='#8f4230', vary_scale=20, bump=0.1, bump_scale=220), 0.02, 0.5)
M['htBuff'] = cavity(material('htBuff', '#dcc19a', 0.8, vary='#d1b58e', vary_scale=20, bump=0.08, bump_scale=220), 0.02, 0.5)
M['htMarble'] = cavity(material('htMarble', '#f2eee5', 0.45, vary='#e7e2d8', vary_scale=18, bump=0.03, bump_scale=300), 0.02, 0.55)
M['htDome'] = material('htDome', '#f4f1ea', 0.4, vary='#e8e4db', vary_scale=5, bump=0.02, bump_scale=300)
M['htPave'] = ashlar('htPave', '#d9c4a0', '#c8b18c', '#cfb995', 1.2, 1.2, S)
M['htBrass'] = material('htBrass', '#c9a24a', 0.3, metallic=0.85)
M['htWater'] = material('htWater', '#4a8aa0', 0.06, vary='#3f7d93', vary_scale=8)
for _m in ('htRed', 'htPave'):
    for _n in M[_m].node_tree.nodes:
        if _n.bl_idname == 'ShaderNodeBump' and abs(_n.inputs['Distance'].default_value - 0.0015) < 1e-6:
            _n.inputs['Strength'].default_value = 0.28


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the garden's ground: lawns, the paving round the platform
class Garden(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) < RIM_IN:
            xm, ym = to_m(x, y)
            if max(abs(xm), abs(ym)) < 40.0:
                return IPAVE
        return Land.pick(self, z, nzv, x, y)


land = Garden(base=lambda x, y: 0.0, grass=('#6e9f43', '#77a84a'), earth='#7a5f42', cut='#5f4a35')
IPAVE = land.mat(M['htPave'])
land.build()
K = Kit(PL)

PH = 6.5                      # the platform's top
AXES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))


def frame_outline(w_out, h_out, s_out, w_in, h_in, s_in):
    """A band of wall round an opening, as (u, z) points, open at the foot."""
    outer = window_outline(w_out, h_out, s_out)
    inner = window_outline(w_in, h_in, s_in)
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


def at(cx, cy, nx, ny, u):
    """The point u metres along a face from (cx, cy), the face turned to (nx, ny)."""
    return cx - ny * u, cy + nx * u


def rel(role, cx, cy, nx, ny, u, d0, d1, prof):
    x, y = at(cx, cy, nx, ny, u)
    K.relief(role, x, y, nx, ny, d0, d1, prof)


def rect_frame(role, cx, cy, nx, ny, u, d0, d1, w, z0, z1, t):
    """A closed rectangular band of inlay, w wide from z0 to z1, t thick."""
    hw = w / 2
    for prof in ([(-hw, z0), (hw, z0), (hw, z0 + t), (-hw, z0 + t)], [(-hw, z1 - t), (hw, z1 - t), (hw, z1), (-hw, z1)],
                 [(-hw, z0 + t), (-hw + t, z0 + t), (-hw + t, z1 - t), (-hw, z1 - t)], [(hw - t, z0 + t), (hw, z0 + t), (hw, z1 - t), (hw - t, z1 - t)]):
        rel(role, cx, cy, nx, ny, u, d0, d1, prof)


def star(role, cx, cy, nx, ny, u, z, r, d0, d1):
    """An eight-pointed star roundel of inlay."""
    pts = [((r if k % 2 == 0 else r * 0.62) * math.cos(math.pi * k / 8), (r if k % 2 == 0 else r * 0.62) * math.sin(math.pi * k / 8)) for k in range(16)]
    rel(role, cx, cy, nx, ny, u, d0, d1, [(a, z + b) for a, b in pts])


def jali(cx, cy, nx, ny, u, z0, w, h, d=0.0):
    """A marble lattice in its frame, dark behind, on a wall at depth d from (cx, cy)."""
    x, y = at(cx + nx * d, cy + ny * d, nx, ny, u)
    K.opening('dark', x, y, z0, w, h, nx, ny, 'rect', 0.06)
    rect_frame('marble', cx + nx * d, cy + ny * d, nx, ny, u, -0.05, 0.16, w + 0.5, z0 - 0.25, z0 + h + 0.25, 0.25)
    nv, nh = max(2, int(w / 0.42)), max(2, int(h / 0.42))
    for k in range(1, nv):
        uu = -w / 2 + w * k / nv
        rel('marble', cx + nx * d, cy + ny * d, nx, ny, u, -0.05, 0.09, [(uu - 0.04, z0), (uu + 0.04, z0), (uu + 0.04, z0 + h), (uu - 0.04, z0 + h)])
    for k in range(1, nh):
        zz = z0 + h * k / nh
        rel('marble', cx + nx * d, cy + ny * d, nx, ny, u, -0.05, 0.11, [(-w / 2, zz - 0.04), (w / 2, zz - 0.04), (w / 2, zz + 0.04), (-w / 2, zz + 0.04)])


def shaft(name, x, y, z0, h, r):
    """A slender corner shaft with marble rings and a marble bud on top."""
    lathe(name, M['htRed'], [(0.0, 0.0), ((r + 0.15) * S, 0.0), ((r + 0.15) * S, 0.5 * S), (r * S, 0.62 * S), (r * S, h * S), (0.0, h * S)], PL.p(x, y, z0), segs=12)
    for t in (0.33, 0.66, 0.98):
        lathe(f'{name}Ring{t}', M['htMarble'], [(0.0, 0.0), ((r + 0.09) * S, 0.0), ((r + 0.09) * S, 0.25 * S), (0.0, 0.25 * S)], PL.p(x, y, z0 + h * t - 0.12), segs=12)
    lathe(f'{name}Bud', M['htMarble'], [(0.0, 0.0), ((r + 0.25) * S, 0.0), ((r + 0.32) * S, 0.35 * S), ((r + 0.12) * S, 0.95 * S), (0.1 * S, 1.45 * S), (0.0, 1.65 * S)],
          PL.p(x, y, z0 + h), segs=12, smooth=True)


# ------------------------------------------------------------------ the platform: deep arched cells round a notched core, the four stairs
PW, PC, NH, ND = 36.0, 34.2, 3.5, 26.4           # its outer face, its cells' backs, the stair notch's half-width and inner end


def notched(h):
    pts = []
    for nx, ny in AXES:                          # each side from its left end, round the notch in its middle
        tx, ty = -ny, nx
        for u, d in ((-h, h), (-NH, h), (-NH, ND), (NH, ND), (NH, h)):
            pts.append((nx * d + tx * u, ny * d + ty * u))
    return pts


K.solid('red', notched(PC), -0.2, PH)
K.band('redDark', notched(PW), PH - 0.45, PH, 0.35)                       # the platform's moulded edge
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.box('red', min(sx * PC, sx * PW), min(sy * PC, sy * PW), max(sx * PC, sx * PW), max(sy * PC, sy * PW), -0.2, PH)
CELLS = 6
cw = (PC - NH) / CELLS
for nx, ny in AXES:
    cx, cy = nx * PC, ny * PC
    for side in (-1.0, 1.0):
        for k in range(CELLS):
            u = side * (NH + cw * (k + 0.5))
            rel('red', cx, cy, nx, ny, u, 0.0, PW - PC, frame_outline(cw, PH, 'rect', 3.3, 4.6, 'pointed'))
            rel('buff', cx, cy, nx, ny, u, PW - PC - 0.05, PW - PC + 0.1, frame_outline(4.6, 5.75, 'rect', 4.2, 5.35, 'rect'))
            rel('buff', cx, cy, nx, ny, u, PW - PC - 0.05, PW - PC + 0.12, Kit.arch_band(3.7, 4.85, 3.3, 4.6, 'pointed'))
            rel('buff', cx, cy, nx, ny, u, -0.05, 0.12, frame_outline(1.9, 3.0, 'rect', 1.3, 2.6, 'rect'))
            x, y = at(cx, cy, nx, ny, u)
            K.opening('dark', x, y, 0.0, 1.3, 2.6, nx, ny, 'rect', 0.08)
    steps = 12                                                            # the stair up through the notch
    for k in range(steps):
        r0, r1 = PW - 0.8 * k, (PW - 0.8 * (k + 1)) if k < steps - 1 else ND
        top = 0.6 + (PH - 0.6) * (k + 1) / steps
        xa, ya = nx * r0 + (-ny) * -NH, ny * r0 + nx * -NH
        xb, yb = nx * r1 + (-ny) * NH, ny * r1 + nx * NH
        K.box('pave', min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb), -0.2, top)

# ------------------------------------------------------------------ the tomb: core, iwans in their pishtaqs, two storeys of alcoves, chamfers
W, C, T = 23.5, 7.5, 3.0                         # its faces' half-width, the chamfer, the alcoves' depth
TOP = PH + 19.0
PT = PH + 20.6                                   # the pishtaqs' tops
OUT = [(W - C, -W), (W, -W + C), (W, W - C), (W - C, W), (-W + C, W), (-W, W - C), (-W, -W + C), (-W + C, -W)]
CORE = offset_outline(OUT, -T)
K.solid('red', CORE, PH - 0.1, TOP)
LOW, UP = (PH, PH + 9.4, 4.6, 7.6), (PH + 9.4, TOP - 0.02, 4.6, 7.2)    # the storeys: bottom, top, arch width, arch height


def bay(cx, cy, nx, ny, u, bw, z0, z1, aw, ah, lower, top_cut=0.0):
    """An alcove bay: wall round a deep pointed recess, its marble frame, arch line and roundels, a lattice (and a door) at its back."""
    z1 = z1 - top_cut
    rel('red', cx, cy, nx, ny, u, 0.0, T, [(a, z0 + b) for a, b in frame_outline(bw, z1 - z0, 'rect', aw, ah, 'pointed')])
    rel('marble', cx, cy, nx, ny, u, T - 0.05, T + 0.12, [(a, z0 + b) for a, b in frame_outline(bw - 0.7, z1 - z0 - 0.45, 'rect', bw - 1.2, z1 - z0 - 0.95, 'rect')])
    rel('marble', cx, cy, nx, ny, u, T - 0.05, T + 0.14, [(a, z0 + b) for a, b in Kit.arch_band(aw + 0.6, ah + 0.35, aw, ah, 'pointed')])
    for s in (-1.0, 1.0):
        star('marble', cx, cy, nx, ny, u + s * (aw / 2 + (bw - 1.2 - aw) / 4 + 0.15), z0 + ah - 0.9, 0.55, T - 0.05, T + 0.12)
    if lower:
        x, y = at(cx, cy, nx, ny, u)
        K.opening('dark', x, y, z0, 1.6, 2.8, nx, ny, 'rect', 0.08)
        rel('marble', cx, cy, nx, ny, u, -0.05, 0.16, frame_outline(2.2, 3.1, 'rect', 1.6, 2.8, 'rect'))
        jali(cx, cy, nx, ny, u, z0 + 3.5, 2.2, 2.0)
    else:
        jali(cx, cy, nx, ny, u, z0 + 1.2, 2.4, 3.4)


for nx, ny in AXES:
    cx, cy = nx * (W - T), ny * (W - T)
    # the pishtaq round the great iwan
    rel('red', cx, cy, nx, ny, 0.0, 0.0, T + 0.8, [(a, PH + b) for a, b in frame_outline(14.0, PT - PH, 'rect', 9.0, 16.2, 'pointed')])
    D = T + 0.8
    rel('marble', cx, cy, nx, ny, 0.0, D - 0.05, D + 0.12, [(a, PH + b) for a, b in frame_outline(13.2, PT - PH - 0.4, 'rect', 12.5, PT - PH - 1.1, 'rect')])
    rel('marble', cx, cy, nx, ny, 0.0, D - 0.05, D + 0.16, [(a, PH + b) for a, b in Kit.arch_band(9.9, 16.7, 9.0, 16.2, 'pointed')])
    rect_frame('marble', cx, cy, nx, ny, 0.0, D - 0.05, D + 0.12, 9.6, PH + 17.2, PH + 19.3, 0.3)          # the inscription panel
    for s in (-1.0, 1.0):
        star('marble', cx, cy, nx, ny, s * 4.75, PH + 14.6, 0.9, D - 0.05, D + 0.12)
    rel('marble', cx, cy, nx, ny, 0.0, D - 0.8, D + 0.18, [(-7.15, PT), (7.15, PT), (7.15, PT + 0.3), (-7.15, PT + 0.3)])   # its coping
    # the iwan's back: an arch line, a lattice over a door
    rel('marble', cx, cy, nx, ny, 0.0, -0.05, 0.15, [(a, PH + b) for a, b in Kit.arch_band(6.6, 12.3, 6.0, 12.0, 'pointed')])
    x, y = at(cx, cy, nx, ny, 0.0)
    K.opening('dark', x, y, PH, 2.6, 4.0, nx, ny, 'rect', 0.08)
    rel('marble', cx, cy, nx, ny, 0.0, -0.05, 0.16, frame_outline(3.2, 4.3, 'rect', 2.6, 4.0, 'rect'))
    jali(cx, cy, nx, ny, 0.0, PH + 4.8, 4.0, 4.6)
    # the two storeys of alcoves either side
    for s in (-1.0, 1.0):
        for z0, z1, aw, ah in (LOW, UP):
            bay(cx, cy, nx, ny, s * 11.5, 9.0, z0, z1, aw, ah, z0 == PH)
    # the slender shafts at the pishtaq's front corners
    for s in (-1.0, 1.0):
        x, y = at(cx + nx * D, cy + ny * D, nx, ny, s * 7.0)
        shaft(f'pishtaqShaft{nx:+.0f}{ny:+.0f}{s:+.0f}', x, y, PH, PT - PH + 1.4, 0.42)
for k in range(4):                                                        # the chamfers' alcoves
    a = math.pi / 4 - k * math.pi / 2
    nx, ny = math.cos(a), math.sin(a)
    dist = (W - C / 2) * math.sqrt(2.0) - T
    for z0, z1, aw, ah in (LOW, UP):
        bay(nx * dist, ny * dist, nx, ny, 0.0, C * math.sqrt(2.0), z0, z1, 4.4, ah, z0 == PH, top_cut=0.0 if z0 == PH else 0.02)
for k, (x, y) in enumerate(OUT):                                          # shafts on the corners
    shaft(f'cornerShaft{k}', x, y, PH, TOP - PH + 1.6, 0.5)
K.band('marble', OUT, PH - 0.05, PH + 0.45, 0.3)                          # the plinth's marble band
K.band('buff', OUT, PH, PH + 0.06, 1.5)                                   # the paving round the tomb, the platform's border
K.band('buff', offset_outline(notched(PW), -1.4), PH, PH + 0.06, 1.4)
K.band('marble', OUT, TOP - 0.55, TOP - 0.1, 0.25)                        # the cornice's
K.band('red', offset_outline(OUT, -0.9), TOP - 0.04, TOP + 1.1, 0.9)      # the parapet
K.band('marble', offset_outline(OUT, -0.95), TOP + 1.1, TOP + 1.3, 1.03)

# ------------------------------------------------------------------ the drum, the double dome, the finial
DR = 12.0
lathe('drumCore', M['htRed'], [(0.0, 0.0), (DR * S, 0.0), (DR * S, 6.6 * S), (0.0, 6.6 * S)], PL.p(0.0, 0.0, TOP), segs=48)
bw = 2 * 13.0 * math.tan(math.pi / 16)
for k in range(16):
    a = 2 * math.pi * k / 16
    nx, ny = math.cos(a), math.sin(a)
    K.relief('red', nx * DR, ny * DR, nx, ny, 0.0, 1.0, [(u, TOP + 0.5 + z) for u, z in frame_outline(bw, 5.5, 'rect', 2.4, 4.2, 'pointed')])
    K.relief('marble', nx * DR, ny * DR, nx, ny, 0.95, 1.1, [(u, TOP + 0.5 + z) for u, z in Kit.arch_band(2.9, 4.5, 2.4, 4.2, 'pointed')])
lathe('drumBase', M['htMarble'], [(0.0, 0.0), (13.3 * S, 0.0), (13.3 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(0.0, 0.0, TOP), segs=64)
lathe('drumTop', M['htMarble'], [(0.0, 0.0), (13.35 * S, 0.0), (13.35 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(0.0, 0.0, TOP + 6.0), segs=64)
DZ = TOP + 6.6
prof = [(12.6, 0.0), (13.1, 1.2), (13.3, 3.2), (12.9, 6.0), (11.3, 9.0), (8.4, 11.4), (4.6, 13.0), (1.6, 13.7), (0.0, 13.8)]
lathe('dome', M['htDome'], [(u * S, v * S) for u, v in prof], PL.p(0.0, 0.0, DZ), segs=96, smooth=True)
for k in range(16):                                                       # the lotus crown
    a = 2 * math.pi * k / 16
    K.blob('marble', 1.25 * math.cos(a), 1.25 * math.sin(a), DZ + 13.8, 0.5, 0.6)
lathe('domeNeck', M['htMarble'], [(0.0, 0.0), (0.95 * S, 0.0), (0.8 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(0.0, 0.0, DZ + 13.6), segs=24)
lathe('finial', M['htBrass'], [(0.0, 0.0), (0.6 * S, 0.0), (0.75 * S, 0.4 * S), (0.35 * S, 0.9 * S), (0.7 * S, 1.4 * S), (0.6 * S, 1.8 * S), (0.25 * S, 2.2 * S),
                               (0.5 * S, 2.7 * S), (0.15 * S, 3.4 * S), (0.08 * S, 4.6 * S), (0.0, 4.8 * S)], PL.p(0.0, 0.0, DZ + 14.2), segs=16, smooth=True)


# ------------------------------------------------------------------ the chhatris round the dome
def chhatri(name, x, y, z0, rc, hc):
    """A chhatri: its plinth, eight columns, a chajja, a frieze, its little marble dome and finial."""
    lathe(f'{name}Plinth', M['htRed'], [(0.0, 0.0), ((rc + 0.35) * S, 0.0), ((rc + 0.35) * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(x, y, z0), segs=8)
    lathe(f'{name}Floor', M['htMarble'], [(0.0, 0.0), ((rc + 0.45) * S, 0.0), ((rc + 0.45) * S, 0.15 * S), (0.0, 0.15 * S)], PL.p(x, y, z0 + 0.9), segs=8)
    zc = z0 + 1.05
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        lathe(f'{name}Col{k}', M['htRed'], [(0.0, 0.0), (0.3 * S, 0.0), (0.3 * S, 0.25 * S), (0.17 * S, 0.36 * S), (0.17 * S, (hc - 0.36) * S), (0.3 * S, (hc - 0.25) * S),
                                             (0.3 * S, hc * S), (0.0, hc * S)], PL.p(x + rc * 0.82 * math.cos(a), y + rc * 0.82 * math.sin(a), zc), segs=8)
    zl = zc + hc
    lathe(f'{name}Lintel', M['htRed'], [(0.0, 0.0), (rc * 0.95 * S, 0.0), (rc * 0.95 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(x, y, zl), segs=8)
    lathe(f'{name}Chajja', M['htRedDark'], [(0.0, 0.25 * S), (rc * 0.9 * S, 0.25 * S), ((rc + 0.8) * S, -0.2 * S), ((rc + 0.8) * S, -0.36 * S), (rc * 0.9 * S, 0.0), (0.0, 0.0)],
          PL.p(x, y, zl + 0.45), segs=8)
    lathe(f'{name}Frieze', M['htRed'], [(0.0, 0.0), (rc * 0.85 * S, 0.0), (rc * 0.85 * S, 0.55 * S), (0.0, 0.55 * S)], PL.p(x, y, zl + 0.7), segs=8)
    lathe(f'{name}Band', M['htMarble'], [(0.0, 0.0), (rc * 0.9 * S, 0.0), (rc * 0.9 * S, 0.18 * S), (0.0, 0.18 * S)], PL.p(x, y, zl + 1.25), segs=16)
    zd = zl + 1.43
    lathe(f'{name}Dome', M['htDome'], [(rc * 0.83 * S, 0.0), (rc * 0.88 * S, rc * 0.3 * S), (rc * 0.76 * S, rc * 0.75 * S), (rc * 0.45 * S, rc * 1.05 * S),
                                       (rc * 0.15 * S, rc * 1.2 * S), (0.0, rc * 1.24 * S)], PL.p(x, y, zd), segs=24, smooth=True)
    lathe(f'{name}Finial', M['htBrass'], [(0.0, 0.0), (0.22 * S, 0.0), (0.3 * S, 0.3 * S), (0.12 * S, 0.6 * S), (0.05 * S, 1.3 * S), (0.0, 1.4 * S)],
          PL.p(x, y, zd + rc * 1.2), segs=10, smooth=True)


for k in range(8):
    a = k * math.pi / 4
    if k % 2:
        chhatri(f'chhatri{k}', 21.0 * math.cos(a), 21.0 * math.sin(a), TOP, 2.4, 2.6)
    else:
        chhatri(f'chhatri{k}', 17.4 * math.cos(a), 17.4 * math.sin(a), TOP, 1.8, 2.2)


# ------------------------------------------------------------------ the charbagh: raised walkways with their channels between kerbs, the pools at their ends
def wbox(role, nx, ny, u0, u1, r0, r1, z0, z1):
    xa, ya = nx * r0 - ny * u0, ny * r0 + nx * u0
    xb, yb = nx * r1 - ny * u1, ny * r1 + nx * u1
    K.box(role, min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb), z0, z1)


WE, PE = 46.0, 53.0                              # where the walkways end, and their pools' platforms
for nx, ny in AXES:
    for s in (-1.0, 1.0):
        wbox('pave', nx, ny, s * 1.1, s * 4.6, PW, WE, -0.3, 0.6)
        wbox('redDark', nx, ny, s * 4.6, s * 5.0, PW, WE, -0.3, 0.75)                # the kerbs
        wbox('redDark', nx, ny, s * 0.8, s * 1.1, PW + 1.0, WE, -0.3, 0.7)           # the channel's edges
    wbox('redDark', nx, ny, -1.1, 1.1, PW, PW + 1.0, -0.3, 0.7)
    wbox('water', nx, ny, -0.8, 0.8, PW + 1.0, WE, -0.3, 0.38)
    for u0, u1, r0, r1 in ((-5.0, 5.0, WE, WE + 1.5), (-5.0, 5.0, PE - 1.5, PE), (-5.0, -3.0, WE + 1.5, PE - 1.5), (3.0, 5.0, WE + 1.5, PE - 1.5)):
        wbox('pave', nx, ny, u0, u1, r0, r1, -0.3, 0.6)
    for u0, u1, r0, r1 in ((-3.3, 3.3, WE + 1.2, WE + 1.5), (-3.3, 3.3, PE - 1.5, PE - 1.2), (-3.3, -3.0, WE + 1.5, PE - 1.5), (3.0, 3.3, WE + 1.5, PE - 1.5)):
        wbox('redDark', nx, ny, u0, u1, r0, r1, 0.6, 0.9)                            # the pool's kerb
    wbox('water', nx, ny, -3.0, 3.0, WE + 1.5, PE - 1.5, -0.3, 0.35)
    fx, fy = nx * (WE + PE) / 2, ny * (WE + PE) / 2
    lathe(f'fountain{nx:+.0f}{ny:+.0f}', M['htMarble'], [(0.0, 0.0), (0.5 * S, 0.0), (0.3 * S, 0.5 * S), (0.9 * S, 0.9 * S), (0.9 * S, 1.05 * S), (0.2 * S, 1.0 * S),
                                                          (0.15 * S, 1.5 * S), (0.0, 1.55 * S)], PL.p(fx, fy, 0.3), segs=20)

# ------------------------------------------------------------------ the trees in groups in the garden's quarters, the lawns' grass
def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 1.2
    if max(abs(xm), abs(ym)) < 40.0 + m:
        return True
    return (abs(xm) < 5.5 + m and abs(ym) > 34.0) or (abs(ym) < 5.5 + m and abs(xm) > 34.0)


GREEN = ('#3d6b30', '#4a7a37', '#345e2a')
for (gx, gy, gr), seed, size in (((-20.0, 48.0, 7.0), 61, 0.08), ((20.0, 48.0, 6.5), 62, 0.075), ((-48.0, 20.0, 6.5), 63, 0.08), ((-48.0, -20.0, 6.0), 64, 0.075),
                                 ((48.0, 20.0, 6.0), 65, 0.07), ((-40.0, 40.0, 5.0), 66, 0.08), ((40.0, 40.0, 5.0), 67, 0.07), ((-40.0, -40.0, 5.0), 68, 0.07),
                                 ((20.0, -48.0, 5.0), 69, 0.06), ((48.0, -20.0, 5.0), 70, 0.06), ((40.0, -40.0, 4.0), 71, 0.055)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=size, density=2.2, cap=40, seed=seed, gaps=0.08, edge=0.15, colours=GREEN, avoid=keep_clear)
grass_drifts(land, area=None, size=0.02, density=1.2, cap=500, seed=81, colours=('#6c9a40', '#7aa648', '#5f8d38'), avoid=keep_clear)

# ------------------------------------------------------------------ visitors
spots = [(0.0, -39.0, 0.6), (2.2, -42.5, 0.6), (-2.4, -45.0, 0.6), (40.0, 2.4, 0.6), (44.0, -2.6, 0.6), (-9.0, -28.5, PH), (12.0, -27.5, PH), (28.5, 8.0, PH),
         (28.0, -14.0, PH), (29.0, 18.0, PH), (-27.0, -27.0, PH), (0.4, -31.0, 0.6 + (PH - 0.6) * 7 / 12), (3.0, -25.6, PH), (26.0, -6.0, PH), (-4.2, -50.0, 0.6)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1572)

K.build({'red': M['htRed'], 'redDark': M['htRedDark'], 'buff': M['htBuff'], 'marble': M['htMarble'], 'pave': M['htPave'], 'dark': M['shadow'],
         'water': M['htWater']})

R = Matrix.Rotation(math.radians(-56.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('humayuns-tomb')
