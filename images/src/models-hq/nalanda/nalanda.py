# Nalanda Mahavihara in the high-quality look (hq.py, parts.py), laid out in metres: the ruins of the
# great Buddhist monastery-university in Bihar, all of warm orange-brown brick, its tone drifting
# darker and paler, damp at the foot of the walls, worn pale on top with patches of moss, on the
# green lawns that keep them. The great stepped stupa of Temple 3, built over seven times: its four
# tiers drawn in as they rise, each with its plinth and cornice, a string course and a run of
# pilasters along its faces; its four corner towers with their niches and stepped tops; the broad
# steep stair, its treads paler, climbing straight up its front between sloping parapet walls to the
# top, where the walls of the last shrine stand round their pedestal; the votive stupas on their
# square bases in the forecourt. Beside it two of the row of monasteries: the cells in rows round a courtyard, their doorways onto the raised
# veranda, the walls ruined lower on the side of the entrance, the porch with its pillar bases and
# steps, the shrine platform opposite with its pedestal, the well and the brick ovens in the
# courtyard; gravel paths, a few trees, and visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P nalanda.py -- nalanda-1024.png 1024 nalanda.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(0.0, 2.0))
S = PL.S
CX, CY = -7.5, 6.0                                     # Temple 3
TIERS = [(0.0, 3.0, 10.0), (3.0, 6.0, 8.2), (6.0, 9.0, 6.5), (9.0, 12.0, 4.8)]   # each tier: foot, top, half width
TOP = TIERS[-1][1]
SW = 2.4                                               # half the stair's width
Y_FOOT, Y_TOP = CY - 10.0 - 9.0, CY - 4.8               # where the stair starts and where it reaches the top
STEPS = round(TOP / 0.32)
RUN = (Y_TOP - Y_FOOT) / STEPS
rng = random.Random(4271)

M['nlBrick'] = cavity(material('nlBrick', '#b9794a', 0.95, vary='#ad6e42', vary_scale=9, bump=0.45, bump_scale=260), 0.04, 0.42)
M['nlBrickB'] = cavity(material('nlBrickB', '#a96b42', 0.95, vary='#9e633c', vary_scale=9, bump=0.45, bump_scale=260), 0.04, 0.42)
M['nlBrickC'] = cavity(material('nlBrickC', '#c58a5b', 0.95, vary='#ba8052', vary_scale=9, bump=0.45, bump_scale=260), 0.04, 0.42)
M['nlMould'] = cavity(material('nlMould', '#c68c5c', 0.95, vary='#bb8253', vary_scale=9, bump=0.35, bump_scale=260), 0.03, 0.48)
M['nlStair'] = cavity(material('nlStair', '#d6a678', 0.95, vary='#cc9c6e', vary_scale=9, bump=0.35, bump_scale=260), 0.03, 0.5)
M['nlFloor'] = cavity(material('nlFloor', '#c99a6d', 0.95, vary='#be8f63', vary_scale=14, bump=0.3, bump_scale=300), 0.03, 0.5)


def weather(mat, tops, moss):
    """Gives a brick material its life, no lines drawn: a broad drift of tone, some stretches darker
    and browner and some paler; the damp darkening the foot of the walls; the undersides of cornices
    and ledges darker; with `tops` the worn tops paler, and with `moss` patches of dark moss and
    lichen on them."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base = n['Principled BSDF'].inputs['Base Color']
    src = base.links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    pos = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], pos.inputs['Vector'])
    nor = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], nor.inputs['Vector'])

    def mix(kind, fac, a, b):
        m = n.new('ShaderNodeMix')
        m.data_type, m.blend_type = 'RGBA', kind
        if isinstance(fac, float):
            m.inputs['Factor'].default_value = fac
        else:
            l.new(fac, m.inputs['Factor'])
        for idx, v in ((6, a), (7, b)):
            if isinstance(v, tuple):
                m.inputs[idx].default_value = v
            else:
                l.new(v, m.inputs[idx])
        return m.outputs[2]

    def ranged(sock, a, b, lo, hi):
        r = n.new('ShaderNodeMapRange')
        r.clamp = True
        l.new(sock, r.inputs['Value'])
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = a, b
        r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = lo, hi
        return r.outputs['Result']

    def noise(metres):
        t = n.new('ShaderNodeTexNoise')
        l.new(geo.outputs['Position'], t.inputs['Vector'])
        t.inputs['Scale'].default_value = 1.0 / (metres * S)
        t.inputs['Detail'].default_value = 2.0
        return t.outputs['Fac']

    tone = mix('MIX', ranged(noise(6.0), 0.36, 0.64, 0.0, 1.0), mix('MULTIPLY', 1.0, src, (0.82, 0.77, 0.72, 1.0)), mix('MIX', 0.24, src, lin('#ecc8a0')))
    tone = mix('MULTIPLY', ranged(pos.outputs['Z'], G, G + 1.0 * S, 1.0, 0.0), tone, (0.6, 0.55, 0.52, 1.0))
    tone = mix('MULTIPLY', ranged(nor.outputs['Z'], -0.1, -0.8, 0.0, 1.0), tone, (0.66, 0.62, 0.58, 1.0))
    if tops:
        top = ranged(nor.outputs['Z'], 0.6, 0.95, 0.0, 1.0)
        tone = mix('MIX', ranged(nor.outputs['Z'], 0.6, 0.95, 0.0, 0.28), tone, lin('#e6c39c'))
        if moss:
            patch = n.new('ShaderNodeMath')
            patch.operation = 'MULTIPLY'
            l.new(ranged(noise(1.8), 0.58, 0.68, 0.0, 0.85), patch.inputs[0])
            l.new(top, patch.inputs[1])
            tone = mix('MIX', patch.outputs[0], tone, lin('#55603a'))
    l.new(tone, base)


for name in ('nlBrick', 'nlBrickB', 'nlBrickC', 'nlMould'):
    weather(M[name], True, True)
weather(M['nlStair'], True, False)
weather(M['nlFloor'], False, False)
M['nlShade'] = material('nlShade', '#3b2b21', 0.9)
M['nlLawn'] = material('nlLawn', '#7d9b4c', 0.92, vary='#8aa756', vary_scale=30, bump=0.3, bump_scale=500)
M['nlPath'] = material('nlPath', '#cdbf9f', 0.95, vary='#c3b493', vary_scale=40, bump=0.3, bump_scale=400)
M['nlLeaf'] = material('nlLeaf', '#5f8a3e', 0.8, vary='#6e9848', vary_scale=20)


# ------------------------------------------------------------------ the ground: the lawns, the gravel paths
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X - CX) < 3.6 and Y < Y_FOOT + 0.5:                              # the path up to the stair
        return 1
    if 2.4 < X < 5.0 and Y < 14.0:                                         # the path between the temple and the monasteries
        return 1
    if 4.6 < X < 19.6 and -2.6 < Y < -0.6:                                 # and between the monasteries
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['nlLawn'], M['nlPath']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ruined(x0, y0, x1, y1, lo, hi, piece=1.6):
    """A brick wall along x or along y, broken along its top into lengths of different heights."""
    along_x = (x1 - x0) >= (y1 - y0)
    length = (x1 - x0) if along_x else (y1 - y0)
    n = max(1, round(length / piece))
    for k in range(n):
        a, b = k / n, (k + 1) / n
        top = rng.uniform(lo, hi) + 0.02 * k
        role = rng.choice(('brick', 'brick', 'brickB', 'brickC'))           # its stretches a shade darker or paler
        if along_x:
            K.box(role, x0 + (x1 - x0) * a, y0 - 0.02 * (k % 2), x0 + (x1 - x0) * b, y1 + 0.02 * (k % 2), -0.3, top)
        else:
            K.box(role, x0 - 0.02 * (k % 2), y0 + (y1 - y0) * a, x1 + 0.02 * (k % 2), y0 + (y1 - y0) * b, -0.3, top)


# ------------------------------------------------------------------ Temple 3: the tiers, their pilasters, the corner towers, the stair, the shrine on top
for i, (z0, z1, h) in enumerate(TIERS):
    sq = [(CX - h, CY - h), (CX + h, CY - h), (CX + h, CY + h), (CX - h, CY + h)]
    K.box('brick', CX - h, CY - h, CX + h, CY + h, -0.3 if i == 0 else z0, z1)
    K.band('mould', sq, z0 if i == 0 else z0 - 0.02, z0 + 0.3, 0.13)            # the plinth
    K.band('mould', sq, z1 - 0.38, z1 - 0.04, 0.17)                          # the cornice
    K.band('mould', sq, (z0 + z1) / 2 - 0.1, (z0 + z1) / 2 + 0.1, 0.07)      # a string course
    n = int(2 * h / 1.6)
    for k in range(n + 1):                                                 # the pilasters
        u = -h + 2 * h * k / n
        for x, y, nx, ny in ((CX + u, CY - h, 0.0, -1.0), (CX - h, CY + u, -1.0, 0.0), (CX + u, CY + h, 0.0, 1.0), (CX + h, CY + u, 1.0, 0.0)):
            if ny < 0 and abs(u) < SW + 1.0:
                continue
            if abs(abs(u) - h) < 0.3:
                continue
            K.relief('brick', x, y, nx, ny, -0.05, 0.1, [(-0.22, z0 + 0.25), (0.22, z0 + 0.25), (0.22, z1 - 0.33), (-0.22, z1 - 0.33)])

for sx in (-1, 1):                                                         # the corner towers
    for sy in (-1, 1):
        tx, ty = CX + sx * 9.7, CY + sy * 9.7
        K.box('brick', tx - 1.9, ty - 1.9, tx + 1.9, ty + 1.9, -0.3, 6.0)
        sq = [(tx - 1.9, ty - 1.9), (tx + 1.9, ty - 1.9), (tx + 1.9, ty + 1.9), (tx - 1.9, ty + 1.9)]
        K.band('mould', sq, -0.3, 0.35, 0.14)
        K.band('mould', sq, 5.6, 5.95, 0.18)
        for k, (w, z0, z1) in enumerate(((1.6, 5.95, 6.7), (1.15, 6.7, 7.4), (0.72, 7.4, 8.0))):   # its stepped top
            K.box('mould' if k % 2 else 'brick', tx - w, ty - w, tx + w, ty + w, z0 - 0.02, z1)
        for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):     # the niches on its outer faces, the lower one and the upper one
            if nx * sx < 0 or ny * sy < 0:
                continue
            fx, fy = tx + nx * 1.9, ty + ny * 1.9
            for z, hh in ((0.9, 1.8), (3.3, 1.6)):
                K.opening('mould', fx, fy, z - 0.15, 1.35, hh + 0.3, nx, ny, 'round', 0.22)
                K.opening('shade', fx, fy, z, 0.95, hh, nx, ny, 'round', 0.3)

prof = [(Y_FOOT, -0.3)]
for k in range(STEPS):                                                     # the stair, straight up the front
    zt = TOP * (k + 1) / STEPS + 0.04
    prof += [(Y_FOOT + RUN * k, zt), (Y_FOOT + RUN * (k + 1), zt)]
prof += [(Y_TOP + 0.6, TOP + 0.04), (Y_TOP + 0.6, -0.3)]
K.prism_x('stair', CX - SW, CX + SW, prof)
for sd in (-1, 1):                                                         # its sloping parapet walls
    xa, xb = sorted((CX + sd * SW, CX + sd * (SW + 0.8)))
    K.prism_x('brick', xa, xb, [(Y_FOOT - 0.4, -0.3), (Y_FOOT - 0.4, 1.1), (Y_TOP, TOP + 1.0), (Y_TOP + 0.6, TOP + 1.0), (Y_TOP + 0.6, -0.3)])
    K.box('mould', xa - 0.1, Y_FOOT - 0.55, xb + 0.1, Y_FOOT + 0.35, -0.3, 1.35)  # the newel at its foot

h = 2.5                                                                    # the shrine's walls on the top, round its pedestal
ruined(CX - h, CY + h - 0.8, CX + h, CY + h, TOP + 1.4, TOP + 2.4, 1.2)
for sd in (-1, 1):
    xa, xb = sorted((CX + sd * h, CX + sd * (h - 0.8)))
    ruined(xa, CY - h, xb, CY + h - 0.8, TOP + 1.1, TOP + 2.2, 1.2)
    xa, xb = sorted((CX + sd * 0.8, CX + sd * (h - 0.8)))
    ruined(xa, CY - h, xb, CY - h + 0.8, TOP + 0.8, TOP + 1.6, 1.2)
K.box('mould', CX - 1.0, CY + 0.2, CX + 1.0, CY + 1.4, TOP - 0.1, TOP + 1.2)
K.box('brick', CX - 1.2, CY + 0.05, CX + 1.2, CY + 1.55, TOP - 0.1, TOP + 0.45)


# ------------------------------------------------------------------ the votive stupas in the forecourt
def votive(x, y, s):
    """A votive stupa: its square moulded base, the drum and the dome, the square harmika on top."""
    K.box('brick', x - 1.1 * s, y - 1.1 * s, x + 1.1 * s, y + 1.1 * s, -0.3, 0.9 * s)
    K.box('mould', x - 1.25 * s, y - 1.25 * s, x + 1.25 * s, y + 1.25 * s, -0.3, 0.25 * s)
    K.box('mould', x - 1.2 * s, y - 1.2 * s, x + 1.2 * s, y + 1.2 * s, 0.75 * s, 1.0 * s)
    prof = [(0.85, 0.0), (0.85, 0.55), (0.95, 0.6), (0.95, 0.7), (0.82, 0.75), (0.78, 1.0), (0.66, 1.3), (0.45, 1.52), (0.02, 1.62)]
    lathe('nlStupa', M['nlBrick'], [(r * s * S, z * s * S) for r, z in prof], PL.p(x, y, 0.98 * s), segs=28)
    K.box('mould', x - 0.28 * s, y - 0.28 * s, x + 0.28 * s, y + 0.28 * s, 2.5 * s, 2.85 * s)


for x, y, s in ((-16.0, -8.8, 1.2), (-13.6, -12.8, 1.0), (-20.2, -8.4, 0.9), (-1.8, -14.6, 1.0), (0.4, -10.8, 0.85)):
    votive(x, y, s)


# ------------------------------------------------------------------ the monasteries: cells round a courtyard
def monastery(x0, y0, x1, y1):
    """A monastery: the outer wall and the cells in rows on all four sides with a doorway each onto
    the raised veranda round the courtyard, the walls lower toward the entrance on the west; the
    porch there with its pillar bases and steps; the shrine platform opposite; the courtyard's
    paving, its well and ovens."""
    OW, CD, FW, VR = 0.8, 2.0, 0.5, 0.9                                     # outer wall, cell depth, cell-front wall, veranda
    inner = OW + CD + FW
    my = (y0 + y1) / 2
    K.band('floor', [(x0 + 0.06, y0 + 0.06), (x1 - 0.06, y0 + 0.06), (x1 - 0.06, y1 - 0.06), (x0 + 0.06, y1 - 0.06)], -0.3, 0.45,
           -(inner + VR - 0.06))                                         # the floor of cells and veranda, inside the outer wall
    K.box('floor', x0 + inner + VR, y0 + inner + VR, x1 - inner - VR, y1 - inner - VR, -0.3, 0.12)   # the courtyard
    heights = {'S': (1.0, 1.6), 'W': (0.8, 1.4), 'N': (2.2, 3.0), 'E': (2.6, 3.4)}
    ruined(x0, y0, x1, y0 + OW, *heights['S'])                             # the outer walls
    ruined(x0, y1 - OW, x1, y1, *heights['N'])
    ruined(x0, y0 + OW, x0 + OW, my - 1.1, *heights['W'])
    ruined(x0, my + 1.1, x0 + OW, y1 - OW, *heights['W'])
    ruined(x1 - OW, y0 + OW, x1, y1 - OW, *heights['E'])
    for side in ('S', 'N', 'W', 'E'):                                      # the rows of cells
        lo, hi = heights[side]
        if side in ('S', 'N'):
            a0, a1 = x0 + inner, x1 - inner
        else:
            a0, a1 = y0 + inner, y1 - inner
        n = max(1, round((a1 - a0) / 2.3))
        cw = (a1 - a0) / n
        for k in range(n):
            c0, c1 = a0 + cw * k, a0 + cw * (k + 1)
            mid = (c0 + c1) / 2
            if side == 'W' and abs(mid - my) < cw / 2:                     # the entrance passage
                continue
            shrine = side == 'E' and abs(mid - my) < cw / 2
            for d0, d1 in ((c0, mid - 0.45), (mid + 0.45, c1)):            # the cell's front wall either side of its door
                if side == 'S':
                    ruined(d0, y0 + OW + CD, d1, y0 + inner, lo, hi, 9.0)
                elif side == 'N':
                    ruined(d0, y1 - inner, d1, y1 - OW - CD, lo, hi, 9.0)
                elif side == 'W':
                    ruined(x0 + OW + CD, d0, x0 + inner, d1, lo, hi, 9.0)
                elif not shrine:
                    ruined(x1 - inner, d0, x1 - OW - CD, d1, lo, hi, 9.0)
            if k > 0:                                                      # the wall between it and the last
                p0, p1 = c0 - 0.22, c0 + 0.22
                if side == 'S':
                    ruined(p0, y0 + OW, p1, y0 + OW + CD, lo, hi, 9.0)
                elif side == 'N':
                    ruined(p0, y1 - OW - CD, p1, y1 - OW, lo, hi, 9.0)
                elif side == 'W':
                    ruined(x0 + OW, p0, x0 + OW + CD, p1, lo, hi, 9.0)
                else:
                    ruined(x1 - OW - CD, p0, x1 - OW, p1, lo, hi, 9.0)
    for qx, qy in ((x0 + OW + CD / 2 + 0.25, y0 + OW + CD / 2 + 0.25), (x1 - OW - CD / 2 - 0.25, y0 + OW + CD / 2 + 0.25),
                   (x0 + OW + CD / 2 + 0.25, y1 - OW - CD / 2 - 0.25), (x1 - OW - CD / 2 - 0.25, y1 - OW - CD / 2 - 0.25)):
        K.box('brick', qx - 1.5, qy - 1.5, qx + 1.5, qy + 1.5, -0.3, rng.uniform(1.6, 2.6))   # the solid corners
    for sd in (-1, 1):                                                     # the porch on the west: its pillar bases, its steps
        K.box('mould', x0 - 1.4, my + sd * 1.2 - 0.35, x0 - 0.7, my + sd * 1.2 + 0.35, -0.3, 0.95)
    K.box('floor', x0 - 1.8, my - 1.6, x0 + 0.05, my + 1.6, -0.3, 0.3)
    K.box('floor', x0 - 2.3, my - 1.2, x0 - 1.75, my + 1.2, -0.3, 0.15)
    px = x1 - inner                                                        # the shrine platform on the east, its steps and pedestal
    K.box('brick', px - 1.4, my - 1.6, px + 0.05, my + 1.6, -0.3, 1.5)
    K.band('mould', [(px - 1.4, my - 1.6), (px + 0.05, my - 1.6), (px + 0.05, my + 1.6), (px - 1.4, my + 1.6)], 1.2, 1.5, 0.1)
    K.prism_y('mould', my - 0.8, my + 0.8, [(px - 2.6, 0.12), (px - 2.6, 0.5), (px - 2.2, 0.5), (px - 2.2, 0.9), (px - 1.8, 0.9), (px - 1.8, 1.3),
                                            (px - 1.35, 1.3), (px - 1.35, 0.12)])
    K.box('mould', px - 0.9, my - 0.7, px + 0.05, my + 0.7, 1.45, 2.4)
    wx, wy = x0 + inner + VR + 1.2, y1 - inner - VR - 1.2                  # the well and the ovens in the courtyard
    lathe('nlWell', M['nlMould'], [(r * S, z * S) for r, z in ((0.85, 0.0), (0.85, 0.75), (0.62, 0.75), (0.62, 0.1), (0.02, 0.1))], PL.p(wx, wy, 0.0), segs=24)
    lathe('nlWellWater', M['nlShade'], [(0.6 * S, 0.0), (0.6 * S, 0.45 * S), (0.02 * S, 0.47 * S)], PL.p(wx, wy, 0.1), segs=24)
    for k in range(2):
        ox, oy = x0 + inner + VR + 0.9 + 1.5 * k, y0 + inner + VR + 0.8
        K.box('brick', ox - 0.55, oy - 0.45, ox + 0.55, oy + 0.45, -0.1, 0.62)
        K.box('shade', ox - 0.22, oy - 0.5, ox + 0.22, oy - 0.3, 0.12, 0.42)


monastery(4.8, -15.0, 17.6, -2.4)
monastery(5.6, -0.4, 18.6, 12.6)

# ------------------------------------------------------------------ trees, visitors
for k, (x, y, h) in enumerate(((-20.3, 6.0, 7.5), (-3.0, 18.6, 7.0), (8.6, 16.2, 7.5))):
    tree(f'nlTree{k}', *PL.xy(x, y), h * S, 2.3 * S, mat='nlLeaf')
K.people([(CX - 1.0, Y_FOOT - 2.0), (CX + 1.4, Y_FOOT - 3.4), (CX + 0.8, Y_FOOT + RUN * 10.5, TOP * 11 / STEPS + 0.04), (-11.6, -9.8), (3.2, -6.4),
          (3.7, 2.5), (11.2, -5.5)], PL.people_scale(), seed=4271)
K.build({'brick': M['nlBrick'], 'brickB': M['nlBrickB'], 'brickC': M['nlBrickC'], 'mould': M['nlMould'], 'stair': M['nlStair'],
         'floor': M['nlFloor'], 'shade': M['nlShade']})
render('nalanda')
