# Riga's Town Hall Square in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres (the
# buildings drawn a little nearer together, St Peter's tower a good deal shorter than its 123 m): the House of
# the Blackheads, red brick framed in white stone, its floors divided by pilasters, its tall windows in
# frames with reveals and hoods, four bronze figures in their niches, the baroque portal on its steps, and
# the great stepped gable climbing in five tiers, each step banded in white, scrolled, crowned with obelisks
# and gilded rosettes, the astronomical clock standing proud in its gold ring at its foot and a gilded saint
# on top; beside it the pink Schwab House under its curved baroque gable; behind them the brick tower of
# Saint Peter's, its blind pointed arcades, belfry louvres and clocks, and its green copper spire rising
# through its two galleries and three lanterns to the needle, the gold ball and the weathercock; merchants'
# houses round the cobbles with stepped, curved and pointed gables, finials, window reveals, cornices and
# shop fronts with their doors set in; the Roland statue on its plinth, market stalls under their canopies,
# lamps, lindens in groups, people. The figures stand in for the real statues: St Cyril (Roland), Nepomuk
# and St Cyril (the Blackheads' four), St Michael (St George on the gable) (_sources/st-cyril/,
# _sources/nepomuk/, _sources/st-michael/).
# Laid out with the square in front (y negative), the Blackheads' front along y = 0, then turned to the camera.
# Run: blender -b --factory-startup -P riga.py -- riga-1024.png 1024 riga.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, RIM_IN
from hq import window_outline, import_model, stand_sourced

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.040, origin=(0.0, -5.0))
S = PL.S
rng = random.Random(1207)


def soften(mat, k):
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeBump' and abs(nd.inputs['Distance'].default_value - 0.0015) < 1e-6:
            nd.inputs['Strength'].default_value = k
    return mat


def cobbles(name, tones, joint, size):
    """Granite setts: each stone its own tone, domed, the joints dark between them."""
    mat = material(name, tones[0], 0.82)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    sc = n.new('ShaderNodeVectorMath')
    sc.operation = 'SCALE'
    sc.inputs['Scale'].default_value = 1.0 / (size * S)
    l.new(coord.outputs['Object'], sc.inputs[0])
    cell, edge = n.new('ShaderNodeTexVoronoi'), n.new('ShaderNodeTexVoronoi')
    edge.feature = 'DISTANCE_TO_EDGE'
    for v in (cell, edge):
        v.inputs['Scale'].default_value = 1.0
        v.inputs['Randomness'].default_value = 0.3
        l.new(sc.outputs['Vector'], v.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateColor')
    l.new(cell.outputs['Color'], sep.inputs['Color'])
    tone = n.new('ShaderNodeValToRGB')
    tone.color_ramp.interpolation = 'CONSTANT'
    els = tone.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin(tones[0])
    els[1].position, els[1].color = 1.0 / len(tones), lin(tones[1])
    for k in range(2, len(tones)):
        e = els.new(k / len(tones))
        e.color = lin(tones[k])
    l.new(sep.outputs['Red'], tone.inputs['Fac'])
    jr = n.new('ShaderNodeValToRGB')
    jr.color_ramp.elements[0].position, jr.color_ramp.elements[0].color = 0.0, lin(joint)
    jr.color_ramp.elements[1].position, jr.color_ramp.elements[1].color = 0.07, (1, 1, 1, 1)
    l.new(edge.outputs['Distance'], jr.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(tone.outputs['Color'], mix.inputs['A'])
    l.new(jr.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    dome = n.new('ShaderNodeMapRange')
    dome.interpolation_type = 'SMOOTHSTEP'
    dome.inputs['From Min'].default_value = 0.0
    dome.inputs['From Max'].default_value = 0.22
    l.new(edge.outputs['Distance'], dome.inputs['Value'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.75
    bump.inputs['Distance'].default_value = 0.12 * S
    l.new(dome.outputs['Result'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['rgBrick'] = cavity(soften(ashlar('rgBrick', '#a8472f', '#d6c8ae', '#9a3f29', 0.75, 0.32, S), 0.32), 0.02, 0.5)
M['rgBrickD'] = material('rgBrickD', '#8e3b27', 0.8, vary='#833523', vary_scale=14, bump=0.1, bump_scale=200)
M['rgTrim'] = cavity(material('rgTrim', '#f2ede1', 0.75, vary='#e8e2d4', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.45)
M['rgStone'] = cavity(soften(ashlar('rgStone', '#c9c1b1', '#aaa293', '#bfb7a6', 0.9, 0.45, S), 0.3), 0.02, 0.5)
M['rgRoof'] = material('rgRoof', '#a64a31', 0.8, vary='#97422b', vary_scale=10, bump=0.12, bump_scale=240)
M['rgRoofB'] = material('rgRoofB', '#8f402d', 0.8, vary='#843a28', vary_scale=10, bump=0.12, bump_scale=240)
M['rgCopper'] = material('rgCopper', '#5f9f87', 0.45, vary='#52907a', vary_scale=12, bump=0.05, bump_scale=200, metallic=0.3)
M['rgDial'] = material('rgDial', '#213e7a', 0.4)
M['rgGlass'] = material('rgGlass', '#34424f', 0.32, vary='#2d3945', vary_scale=40)
M['rgDoor'] = material('rgDoor', '#4a3426', 0.7, vary='#3f2c20', vary_scale=30)
M['rgShopG'] = material('rgShopG', '#3e5c4a', 0.6, vary='#375342', vary_scale=20)
M['rgShopN'] = material('rgShopN', '#33415e', 0.6, vary='#2d3a54', vary_scale=20)
M['rgWood'] = material('rgWood', '#8c5f3c', 0.8, vary='#7e5435', vary_scale=24, bump=0.15, bump_scale=200)
M['rgWoodD'] = material('rgWoodD', '#5e3e28', 0.8, vary='#553823', vary_scale=24, bump=0.15, bump_scale=200)
M['rgCanvasA'] = material('rgCanvasA', '#f1e9d5', 0.85)
M['rgCanvasB'] = material('rgCanvasB', '#3f6b51', 0.85)
M['rgCanvasC'] = material('rgCanvasC', '#cf9f45', 0.85)
M['rgGoodsA'] = material('rgGoodsA', '#d9a441', 0.7)
M['rgGoodsB'] = material('rgGoodsB', '#7f9b4c', 0.7)
M['rgGoodsC'] = material('rgGoodsC', '#e8dcc0', 0.7)
M['rgIron'] = material('rgIron', '#2f2d2b', 0.5, metallic=0.5)
M['rgLampGlass'] = material('rgLampGlass', '#f3e6c2', 0.3)
M['rgStatue'] = material('rgStatue', '#c6bfb0', 0.75, vary='#b9b2a3', vary_scale=20)
M['rgCobble'] = cobbles('rgCobble', ('#968d83', '#a0968a', '#8d857c', '#a69b8c', '#9a8f82', '#918a83'), '#5f5a54', 1.15)
M['rgFlag'] = soften(ashlar('rgFlag', '#bdb5a8', '#8f877b', '#b2aa9c', 1.4, 0.9, S), 0.3)
FRONTS = {'yellow': '#e5c66c', 'blue': '#a3c2d6', 'green': '#b8d2a6', 'pink': '#e8b9a6', 'cream': '#f0e2c0', 'ochre': '#dc9a62',
          'sky': '#aecbe0', 'schwab': '#e4b8a5'}
for key, col in FRONTS.items():
    M['rgF' + key] = cavity(material('rgF' + key, col, 0.85, vary=col, vary_scale=14, bump=0.1, bump_scale=160), 0.02, 0.45)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: setts out to the rim, flags along the fronts
FLAGS = [(-30.5, -2.3, 10.5, 0.0), (10.7, -26.0, 13.0, -0.5), (-6.8, -15.8, 0.8, -8.2)]


class Square(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) < RIM_IN:
            xm, ym = to_m(x, y)
            if any(a < xm < c and b < ym < d for a, b, c, d in FLAGS):
                return IFLAG
        return ICOB


land = Square(base=lambda x, y: 0.0)
ICOB = land.mat(M['rgCobble'])
IFLAG = land.mat(M['rgFlag'])
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ helpers on a wall: (x, y) a point on its face, (nx, ny) out of it, u along it
def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def slab(role, x, y, nx, ny, d0, d1, u0, z0, u1, z1):
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0, z0, u1, z1))


def frame_outline(w_out, h_out, s_out, w_in, h_in, s_in):
    """A band of wall round an opening, as (u, z) points, open at the foot."""
    outer = window_outline(w_out, h_out, s_out)
    inner = window_outline(w_in, h_in, s_in)
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


def win(x, y, nx, ny, z, w, h, shape='rect', frame='trim', pane='glass', band=0.17, proud=0.3, sill=True, hood=None, bars=True):
    """A window set back in its surround: the surround standing proud, the pane behind it with its glazing
    bars, a sill, and a hood: None, 'cornice' or 'pediment'."""
    K.relief(frame, x, y, nx, ny, 0.0, proud, [(u, z + v) for u, v in frame_outline(w + 2 * band, h + band, shape, w, h, shape)])
    K.opening(pane, x, y, z, w, h, nx, ny, shape, 0.08)
    if bars:
        K.relief(frame, x, y, nx, ny, 0.0, 0.12, rect(-0.05, z, 0.05, z + h - (w / 2 if shape == 'round' else 0.0)))
        if shape == 'rect':
            K.relief(frame, x, y, nx, ny, 0.0, 0.12, rect(-w / 2, z + h * 0.64, w / 2, z + h * 0.64 + 0.1))
    hw = w / 2 + band + 0.06
    if sill:
        K.relief(frame, x, y, nx, ny, 0.0, proud + 0.14, rect(-hw, z - 0.26, hw, z - 0.02))
    top = z + h + band + 0.03
    if hood == 'cornice':
        K.relief(frame, x, y, nx, ny, 0.0, proud + 0.12, rect(-hw, top, hw, top + 0.2))
        K.relief(frame, x, y, nx, ny, 0.0, proud + 0.26, rect(-hw - 0.1, top + 0.2, hw + 0.1, top + 0.36))
    elif hood == 'pediment':
        K.relief(frame, x, y, nx, ny, 0.0, proud + 0.12, rect(-hw, top, hw, top + 0.16))
        K.relief(frame, x, y, nx, ny, 0.0, proud + 0.2, [(-hw - 0.08, top + 0.16), (hw + 0.08, top + 0.16), (0.0, top + 0.16 + hw * 0.5)])


def cornice(role, x, y, nx, ny, u0, u1, z, out=0.6, h=0.75):
    """A cornice stepping out in three mouldings, its top at z."""
    for za, zb, o in ((z - h, z - h * 0.55, out * 0.35), (z - h * 0.55, z - h * 0.2, out * 0.7), (z - h * 0.2, z, out)):
        slab(role, x, y, nx, ny, 0.0, o, u0, za, u1, zb)


def strip(pts, inner, outer):
    """A band along an open (u, z) line, `outer` metres out from it (left of its travel) and `inner` in."""
    ns = []
    for a, b in zip(pts, pts[1:]):
        du, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(du, dz)
        ns.append((-dz / ln, du / ln))

    def off(k, o):
        if k == 0 or k == len(pts) - 1:
            nn = ns[0] if k == 0 else ns[-1]
            return pts[k][0] + nn[0] * o, pts[k][1] + nn[1] * o
        a, b = ns[k - 1], ns[k]
        dot = a[0] * b[0] + a[1] * b[1]
        return pts[k][0] + o * (a[0] + b[0]) / (1 + dot), pts[k][1] + o * (a[1] + b[1]) / (1 + dot)
    return [off(k, outer) for k in range(len(pts))] + [off(k, -inner) for k in reversed(range(len(pts)))]


def disc(name, mat, x, y, nx, ny, z, r, d0, d1, segs=32, r_in=None):
    """A disc (or a ring, given r_in) standing out of a wall from d0 to d1."""
    q = PL.p(x + nx * d0, y + ny * d0, z)
    m = Matrix.Translation(q) @ Matrix.Rotation(math.atan2(ny, nx), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    if r_in is None:
        cylinder(name, mat, r * S, (d1 - d0) * S, (0, 0, 0), segs=segs, matrix=m)
    else:
        annulus(name, mat, r * S, r_in * S, 0.0, (d1 - d0) * S, segs=segs, matrix=m)


def finial(name, x, y, z, h=1.0, mat=None, kind='ball'):
    """A finial on a gable: an obelisk with a ball, or a ball on a little stem."""
    if kind == 'obelisk':
        lathe(name, M['rgTrim'], [(0.26 * S, 0.0), (0.26 * S, 0.14 * S), (0.16 * S, 0.24 * S), (0.09 * S, 1.55 * h * S), (0.0, 1.72 * h * S)],
              PL.p(x, y, z), segs=4)
        lathe(name + 'Ball', mat or M['gold'], [(0.0, 0.0), (0.17 * S, 0.12 * S), (0.17 * S, 0.24 * S), (0.0, 0.36 * S)], PL.p(x, y, z + 1.62 * h), segs=10, smooth=True)
    else:
        lathe(name, mat or M['gold'], [(0.18 * S, 0.0), (0.1 * S, 0.12 * S), (0.08 * S, 0.3 * h * S), (0.24 * S, 0.45 * h * S), (0.24 * S, 0.62 * h * S),
                                      (0.06 * S, 0.8 * h * S), (0.0, 1.0 * h * S)], PL.p(x, y, z), segs=10, smooth=True)


NAMES = iter(range(100000))


def nm(prefix):
    return f'{prefix}{next(NAMES)}'


# ------------------------------------------------------------------ gables: each returns its outline and the ridge's height under it
def stepped_outline(hw, H, rise, steps):
    sw, sh = hw / (steps + 0.5), rise / (steps + 1)
    top = [(-hw, H)]
    for i in range(steps):
        top += [(-hw + i * sw, H + (i + 1) * sh), (-hw + (i + 1) * sw, H + (i + 1) * sh)]
    top += [(-sw * 0.5, H + rise), (sw * 0.5, H + rise)]
    for i in reversed(range(steps)):
        top += [(hw - (i + 1) * sw, H + (i + 1) * sh), (hw - i * sw, H + (i + 1) * sh)]
    top.append((hw, H))
    return top, sw, sh


def baroque_outline(hw, H, rise):
    nw = hw * 0.45
    left = [(-hw, H)]
    for k in range(1, 9):
        a = k / 8 * math.pi / 2
        left.append((-nw - (hw - nw) * math.cos(a), H + 0.5 * rise * math.sin(a)))
    left += [(-nw, H + 0.78 * rise), (-nw - 0.25, H + 0.78 * rise), (-nw - 0.25, H + 0.84 * rise)]
    for k in range(1, 8):
        t = k / 8 * math.pi / 2
        left.append((-(nw + 0.25) * math.cos(t), H + 0.84 * rise + 0.16 * rise * math.sin(t)))
    left.append((0.0, H + rise))
    return left + [(-u, z) for u, z in reversed(left[:-1])], nw


def gable(kind, x, y, nx, ny, hw, H, rise, wall, roof):
    """A gable to the street on the wall at (x, y), its foot at H: its wall, its coping standing proud, its
    finials and windows; then the roof behind it, laid in courses."""
    if kind == 'step':
        steps = 4 if hw > 3.2 else 3
        out, sw, sh = stepped_outline(hw, H, rise, steps)
        ridge = H + 0.8 * rise
    elif kind == 'baroque':
        out, nw = baroque_outline(hw, H, rise)
        ridge = H + 0.72 * rise
    else:
        out = [(-hw, H), (0.0, H + rise), (hw, H)]
        ridge = H + rise - 0.9
    K.relief(wall, x, y, nx, ny, -0.7, 0.0, out)
    K.relief('trim', x, y, nx, ny, -0.78, 0.14, strip(out, 0.06, 0.18))
    if kind == 'step':
        for i in range(steps):
            for s in (-1, 1):
                fx, fy = at(x, y, nx, ny, s * (hw - i * sw - 0.22), -0.35)
                finial(nm('stepFinial'), fx, fy, H + (i + 1) * sh + 0.17, 0.55, mat=M['rgTrim'])
        fx, fy = at(x, y, nx, ny, 0.0, -0.35)
        finial(nm('gableTop'), fx, fy, H + rise + 0.17, 0.9)
        win(*at(x, y, nx, ny, 0.0), nx, ny, H + 0.5, 0.9, 1.5, 'round', bars=False, hood=None, band=0.22, proud=0.22)
        if rise > 6.0:
            win(*at(x, y, nx, ny, 0.0), nx, ny, H + rise * 0.55, 0.6, 1.0, 'round', bars=False, sill=False, band=0.18, proud=0.2)
    elif kind == 'baroque':
        for s in (-1, 1):
            ex, ey = at(x, y, nx, ny, s * (hw - 0.55))
            disc(nm('volute'), M['rgTrim'], ex, ey, nx, ny, H + 0.55, 0.36, 0.0, 0.32, segs=20)
            disc(nm('voluteEye'), M['gold'], ex, ey, nx, ny, H + 0.55, 0.14, 0.3, 0.4, segs=12)
            fx, fy = at(x, y, nx, ny, s * (nw + 0.12), -0.35)
            finial(nm('ledgeUrn'), fx, fy, H + 0.84 * rise + 0.1, 0.7)
        fx, fy = at(x, y, nx, ny, 0.0, -0.35)
        finial(nm('baroqueTop'), fx, fy, H + rise + 0.15, 1.0)
        win(*at(x, y, nx, ny, 0.0), nx, ny, H + 0.45, 1.0, 1.7, 'round', bars=False, band=0.22, proud=0.22)
        disc(nm('oculus'), M['rgTrim'], *at(x, y, nx, ny, 0.0), nx, ny, H + 0.66 * rise, 0.52, 0.0, 0.24, segs=24, r_in=0.32)
        K.opening('dark', *at(x, y, nx, ny, 0.0), H + 0.66 * rise - 0.33, 0.66, 0.66, nx, ny, 'round', 0.1)
    else:
        fx, fy = at(x, y, nx, ny, 0.0, -0.35)
        finial(nm('pointTop'), fx, fy, H + rise + 0.1, 1.1)
        for s in (-1, 1):
            fx, fy = at(x, y, nx, ny, s * (hw - 0.3), -0.35)
            finial(nm('footBall'), fx, fy, H + 0.12, 0.6, mat=M['rgTrim'], kind='obelisk')
        win(*at(x, y, nx, ny, 0.0), nx, ny, H + 0.5, 1.0, 1.6, 'round', bars=False, band=0.22, proud=0.22)
        disc(nm('triOculus'), M['rgTrim'], *at(x, y, nx, ny, 0.0), nx, ny, H + rise * 0.66, 0.42, 0.0, 0.22, segs=20, r_in=0.25)
        K.opening('dark', *at(x, y, nx, ny, 0.0), H + rise * 0.66 - 0.26, 0.5, 0.5, nx, ny, 'round', 0.1)
    return ridge


def roof_behind(role, x, y, nx, ny, hw, H, ridge, depth, front=-0.6):
    courses = max(6, int((ridge - H) / 0.75))
    K.relief(role, x, y, nx, ny, -depth - 0.35, front, coursed_profile(-hw - 0.15, hw + 0.15, H - 0.4, 0.0, ridge, courses, 0.17))


def dormer(px, py, nx, ny, zb, w, h, back=2.0, roof='rgRoof'):
    """A dormer on a roof: (px, py) where its front meets the slope at zb."""
    K.side_prism('trim', px, py, nx, ny, w, [(-back, zb - 0.4), (0.0, zb - 0.4), (0.0, zb + h), (-back, zb + h)])
    K.relief(roof, px, py, nx, ny, -back - 0.2, 0.3, [(-w / 2 - 0.22, zb + h - 0.06), (w / 2 + 0.22, zb + h - 0.06), (0.0, zb + h + w * 0.5)])
    K.opening('glass', px, py, zb + 0.15, w * 0.55, h - 0.5, nx, ny, 'round', 0.08)
    K.relief('trim', px, py, nx, ny, 0.0, 0.14, [(u, zb + 0.15 + v) for u, v in frame_outline(w * 0.55 + 0.3, h - 0.35, 'round', w * 0.55, h - 0.5, 'round')])


# ------------------------------------------------------------------ the shop fronts and doors of the ground floors
def shopfront(x, y, nx, ny, w, h, paint, door_side):
    """A shop front on the wall: pilasters and a fascia standing proud, the glass and the door set in behind."""
    hw = w / 2
    for s in (-1, 1):
        slab(paint, x, y, nx, ny, 0.0, 0.34, s * hw - 0.22, 0.0, s * hw + 0.22, h)
        slab('trim', x, y, nx, ny, 0.0, 0.42, s * hw - 0.28, h - 0.3, s * hw + 0.28, h)
    slab(paint, x, y, nx, ny, 0.0, 0.3, -hw - 0.22, h, hw + 0.22, h + 0.7)
    slab('trim', x, y, nx, ny, 0.0, 0.46, -hw - 0.3, h + 0.7, hw + 0.3, h + 0.88)
    slab('gold', x, y, nx, ny, 0.0, 0.36, -hw * 0.55, h + 0.2, hw * 0.55, h + 0.5)
    du = door_side * (hw - 0.85)
    gw = w - 0.44 - 1.4
    gu = -door_side * 0.7
    slab(paint, x, y, nx, ny, 0.0, 0.2, gu - gw / 2, 0.0, gu + gw / 2, 0.75)
    gx, gy = at(x, y, nx, ny, gu)
    K.opening('glass', gx, gy, 0.75, gw, h - 0.95, nx, ny, 'rect', 0.08)
    for k in range(1, 3):
        uu = gu - gw / 2 + gw * k / 3
        slab(paint, x, y, nx, ny, 0.0, 0.16, uu - 0.05, 0.75, uu + 0.05, h - 0.2)
    slab(paint, x, y, nx, ny, 0.0, 0.16, gu - gw / 2, h - 0.75, gu + gw / 2, h - 0.65)
    dx, dy = at(x, y, nx, ny, du)
    K.opening('doorw', dx, dy, 0.0, 1.05, h - 0.4, nx, ny, 'rect', 0.08)
    slab(paint, x, y, nx, ny, 0.0, 0.34, du - 0.7, h - 0.4, du + 0.7, h - 0.2)


def portal(x, y, nx, ny, z, w, h, frame='trim', steps=2):
    """An arched doorway in a stone surround with its keystone, the door set back, steps before it."""
    K.relief(frame, x, y, nx, ny, 0.0, 0.34, [(u, z + v) for u, v in frame_outline(w + 0.7, h + 0.35, 'round', w, h, 'round')])
    K.relief(frame, x, y, nx, ny, 0.0, 0.46, rect(-0.2, z + h - 0.1, 0.2, z + h + 0.42))
    K.opening('doorw', x, y, z, w, h, nx, ny, 'round', 0.08)
    for k in range(steps):
        slab('stone', x, y, nx, ny, 0.0, 0.5 * (steps - k) + 0.1, -w / 2 - 0.45 + 0.12 * k, -0.2 + 0.17 * k, w / 2 + 0.45 - 0.12 * k, 0.17 * (k + 1) - 0.02)


def quoins(x, y, nx, ny, u, z0, z1, role='trim'):
    """Quoins up a corner, long and short blocks by turns."""
    k, z = 0, z0
    while z + 0.55 < z1:
        wd = 0.75 if k % 2 == 0 else 0.45
        u0, u1 = (u, u + wd) if u < 0 else (u - wd, u)
        slab(role, x, y, nx, ny, 0.0, 0.13, u0, z + 0.03, u1, z + 0.52)
        z += 0.55
        k += 1


# ------------------------------------------------------------------ a merchant's house round the square
def townhouse(x, y, nx, ny, w, depth, floors, wall, kind, rise, ground='shop', paint='shopG', door_side=1, side=None, roof='rgRoof', seed=0):
    r = random.Random(seed)
    hw = w / 2
    gh = 4.4
    H = gh + 3.4 * (floors - 1) + 0.6
    K.relief(wall, x, y, nx, ny, -depth, 0.0, rect(-hw, -0.2, hw, H))
    if ground == 'shop':
        shopfront(x, y, nx, ny, w - 1.3, 3.3, paint, door_side)
    else:
        slab('stone', x, y, nx, ny, 0.0, 0.16, -hw, -0.2, hw, 0.35)
        portal(*at(x, y, nx, ny, 0.0), nx, ny, 0.35, 1.3, 2.7)
        for s in (-1, 1):
            if hw > 2.6:
                win(*at(x, y, nx, ny, s * (hw - 1.25)), nx, ny, 1.2, 0.95, 2.0, 'rect', hood='cornice', band=0.15)
    for s in (-1, 1):
        quoins(x, y, nx, ny, s * hw, gh, H - 0.7)
    cornice('trim', x, y, nx, ny, -hw, hw, gh + 0.35, out=0.35, h=0.4)
    n = 2 if w < 5.6 else 3
    hoods = {1: r.choice(('cornice', 'pediment', 'cornice'))}
    for f in range(1, floors):
        z = gh + 3.4 * (f - 1) + 0.95
        for i in range(n):
            u = -hw + 0.6 + (w - 1.2) * (i + 0.5) / n
            win(*at(x, y, nx, ny, u), nx, ny, z, 0.9, 1.75, 'rect', hood=hoods.get(f), band=0.15)
        if 1 < f:
            slab('trim', x, y, nx, ny, 0.0, 0.16, -hw, z - 0.72, hw, z - 0.52)
    cornice('trim', x, y, nx, ny, -hw, hw, H, out=0.55, h=0.7)
    if side:
        s = -1 if side == 'left' else 1
        sx, sy = (-ny, nx) if s > 0 else (ny, -nx)
        for f in range(1, floors):
            z = gh + 3.4 * (f - 1) + 0.95
            for v in (-depth * 0.3, -depth * 0.7):
                px, py = at(x, y, nx, ny, s * hw, v)
                win(px, py, sx, sy, z, 0.85, 1.7, 'rect', band=0.15)
    if kind == 'eaves':
        K.side_prism(roof, x, y, nx, ny, w + 0.3, coursed_profile(0.6, -depth - 0.4, H - 0.3, -depth / 2, H + 0.5 * depth, max(6, int(depth / 0.9)), 0.17))
        slope = (0.5 * depth + 0.3) / (0.6 + depth / 2)
        for u in ((-hw / 2, hw / 2) if w > 5.0 else (0.0,)):
            zb = H + 0.9
            d = 0.6 - (zb - H + 0.3) / slope
            px, py = at(x, y, nx, ny, u, d + 0.05)
            dormer(px, py, nx, ny, zb, 1.5, 1.7, back=2.2, roof=roof)
        K.chimney(*at(x, y, nx, ny, hw * 0.45, -depth * 0.55), H + 0.5 * depth - 1.5, 2.6, role='brick', cap='trim')
        return
    ridge = gable(kind, x, y, nx, ny, hw, H, rise, wall, roof)
    roof_behind(roof, x, y, nx, ny, hw, H, ridge, depth)


# ------------------------------------------------------------------ the House of the Blackheads
BX, BY, BD = -3.0, 0.0, 16.0
H1, H2, HB = 5.2, 9.7, 15.2


def B(u, d=0.0):
    return at(BX, BY, 0.0, -1.0, u, d)


def bslab(role, d0, d1, u0, z0, u1, z1):
    slab(role, BX, BY, 0.0, -1.0, d0, d1, u0, z0, u1, z1)


K.relief('brick', BX, BY, 0.0, -1.0, -BD, 0.0, rect(-7.0, -0.2, 7.0, HB))
bslab('stone', 0.0, 0.2, -7.0, -0.2, 7.0, 0.5)
for s in (-1, 1):                                                       # corner pilasters, rusticated below
    for k in range(8):
        wd = 0.75 if k % 2 == 0 else 0.5
        u0, u1 = (-7.0, -7.0 + wd) if s < 0 else (7.0 - wd, 7.0)
        bslab('trim', 0.0, 0.2, u0, 0.5 + 0.58 * k + 0.03, u1, 0.5 + 0.58 * (k + 1))
    u0, u1 = (-7.0, -6.55) if s < 0 else (6.55, 7.0)
    bslab('trim', 0.0, 0.28, u0, H1 + 0.6, u1, HB - 1.0)
cornice('trim', BX, BY, 0.0, -1.0, -7.0, 7.0, H1 + 0.6, out=0.5, h=0.6)
bslab('trim', 0.0, 0.3, -7.0, H2 - 0.15, 7.0, H2 + 0.2)
cornice('trim', BX, BY, 0.0, -1.0, -7.0, 7.0, HB, out=0.8, h=1.0)
BAYS = (-5.6, -2.8, 0.0, 2.8, 5.6)
for u in (-4.2, -1.4, 1.4, 4.2):                                         # the pilasters between the bays
    for z0, z1 in ((H1 + 0.6, H2 - 0.15), (H2 + 0.2, HB - 1.0)):
        bslab('trim', 0.0, 0.22, u - 0.17, z0 + 0.3, u + 0.17, z1 - 0.3)
        bslab('trim', 0.0, 0.32, u - 0.26, z0, u + 0.26, z0 + 0.3)
        bslab('trim', 0.0, 0.34, u - 0.29, z1 - 0.3, u + 0.29, z1)
for u in BAYS:
    if u:
        win(*B(u), 0.0, -1.0, 1.3, 1.05, 2.7, 'rect', band=0.16)
    win(*B(u), 0.0, -1.0, H1 + 0.95, 1.05, 2.4, 'rect', hood='pediment', band=0.16)
    win(*B(u), 0.0, -1.0, H2 + 0.75, 1.0, 2.45, 'rect', hood='cornice', band=0.16)
# the portal: columns on pedestals, the entablature, a broken pediment with a gilded cartouche, steps
K.relief('trim', BX, BY, 0.0, -1.0, 0.0, 0.36, [(u, 0.5 + v) for u, v in frame_outline(2.5, 3.45, 'round', 1.7, 3.1, 'round')])
K.relief('trim', BX, BY, 0.0, -1.0, 0.0, 0.5, rect(-0.22, 3.45, 0.22, 4.0))
K.opening('doorw', *B(0.0), 0.5, 1.7, 3.1, 0.0, -1.0, 'round', 0.08)
for k in range(3):
    bslab('stone', 0.0, 1.6 - 0.5 * k, -2.3 + 0.15 * k, -0.2 + 0.18 * k, 2.3 - 0.15 * k, 0.16 + 0.18 * k)
for s in (-1, 1):
    bslab('trim', 0.0, 0.85, s * 1.45 - 0.3, 0.0, s * 1.45 + 0.3, 1.05)
    px, py = B(s * 1.45, 0.48)
    lathe(nm('portalColumn'), M['rgTrim'], [(0.3 * S, 0.0), (0.3 * S, 0.12 * S), (0.22 * S, 0.22 * S), (0.2 * S, 2.45 * S), (0.3 * S, 2.6 * S),
                                            (0.3 * S, 2.78 * S)], PL.p(px, py, 1.05), segs=14)
bslab('trim', 0.0, 0.8, -1.95, 3.83, 1.95, 4.25)
bslab('trim', 0.0, 0.95, -2.05, 4.25, 2.05, 4.45)
for s in (-1, 1):
    K.relief('trim', BX, BY, 0.0, -1.0, 0.0, 0.78, [(s * 2.05, 4.45), (s * 0.62, 4.45), (s * 0.62, 5.05)])
disc('cartouche', M['gold'], *B(0.0), 0.0, -1.0, 4.8, 0.34, 0.0, 0.7, segs=20)
# the four figures on consoles in their niches, between the second floor's windows
FIG = []


def statue(folder, cut, turn, height, mat, x, y, z):
    src = import_model(folder, nm(folder))
    if src is None:
        print('NO SCAN', folder)
        return
    stand_sourced(src, cut=cut, turn=turn, height=height * S, z=0.0, mat=mat, report=False)
    if len(src.data.polygons) > 40000:
        mod = src.modifiers.new('decimate', 'DECIMATE')
        mod.ratio = 40000.0 / len(src.data.polygons)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        src.modifiers.clear()
        src.data = me
    for p in src.data.polygons:
        p.use_smooth = True
    src.location = PL.p(x, y, z)


for k, u in enumerate((-4.2, -1.4, 1.4, 4.2)):
    K.relief('trim', BX, BY, 0.0, -1.0, 0.0, 0.5, [(u + a, H2 + 0.45 + b) for a, b in frame_outline(0.82, 3.0, 'round', 0.58, 2.85, 'round')])
    K.relief('rgShell', BX, BY, 0.0, -1.0, 0.0, 0.26, [(u + a, H2 + 0.45 + b) for a, b in window_outline(0.58, 2.85, 'round')])
    bslab('trim', 0.0, 0.75, u - 0.36, H2 + 0.3, u + 0.36, H2 + 0.6)
    sx, sy = B(u, 0.52)
    statue(('nepomuk', 'st-cyril')[k % 2], 0.2, (0.0, 180.0)[k % 2], 2.25, M['bronze'], sx, sy, H2 + 0.6)
# the stepped gable: five tiers, each banded in white with its scrolls, obelisks and gilded rosettes
TIERS = [(14.0, HB, 18.6), (11.0, 18.6, 21.8), (8.2, 21.8, 24.7), (5.4, 24.7, 27.3), (2.8, 27.3, 29.4)]
outline = []
for w, z0, z1 in TIERS:
    outline += [(-w / 2, z0), (-w / 2, z1)]
for w, z0, z1 in reversed(TIERS):
    outline += [(w / 2, z1), (w / 2, z0)]
K.relief('brick', BX, BY, 0.0, -1.0, -0.9, 0.0, outline)
for k, (w, z0, z1) in enumerate(TIERS):
    bslab('trim', -1.02, 0.34, -w / 2 - 0.12, z1 - 0.3, w / 2 + 0.12, z1 + 0.04)
    for s in (-1, 1):
        bslab('trim', 0.0, 0.22, s * (w / 2 - 0.5), z0 + 0.3, s * (w / 2 - 0.2), z1 - 0.3)
        px, py = B(s * (w / 2 - 0.36), -0.45)
        K.box('trim', px - 0.3, py - 0.3, px + 0.3, py + 0.3, z1 + 0.04, z1 + 0.56)
        finial(nm('obelisk'), px, py, z1 + 0.56, 1.0, kind='obelisk')
        if k + 1 < len(TIERS):
            wn, hn = TIERS[k + 1][0] / 2, TIERS[k + 1][2] - TIERS[k + 1][1]
            wo = w / 2 - 0.72
            curve = [(wn + (wo - wn) * math.sin(a), z1 + 0.04 + 0.72 * hn * math.cos(a)) for a in [i / 8 * math.pi / 2 for i in range(9)]]
            poly = [(wn - 0.03, z1 + 0.04), (wn - 0.03, z1 + 0.04 + 0.72 * hn)] + curve[1:]
            K.relief('trim', BX, BY, 0.0, -1.0, -0.8, 0.14, [(s * a, b) for a, b in poly] if s > 0 else [(s * a, b) for a, b in reversed(poly)])
            ex, ey = B(s * (wo - 0.12))
            disc(nm('scrollEye'), M['gold'], ex, ey, 0.0, -1.0, z1 + 0.42, 0.2, 0.1, 0.3, segs=12)
    n = max(1, int(w / 1.7))
    for i in range(n):
        u = -w / 2 + 0.5 + (w - 1.0) * (i + 0.5) / n
        disc(nm('rosette'), M['gold'], *B(u), 0.0, -1.0, z1 - 0.15, 0.13, 0.3, 0.42, segs=10)
for u in (-3.9, 3.9):
    win(*B(u), 0.0, -1.0, 15.9, 1.1, 1.9, 'round', bars=False, hood=None)
for u in (-2.9, 0.0, 2.9):
    win(*B(u), 0.0, -1.0, 19.2, 1.05, 1.9, 'round', bars=False)
for u in (-1.6, 1.6):
    win(*B(u), 0.0, -1.0, 22.35, 0.95, 1.75, 'round', bars=False)
win(*B(0.0), 0.0, -1.0, 25.3, 0.9, 1.4, 'round', bars=False)
K.relief('trim', BX, BY, 0.0, -1.0, 0.0, 0.24, [(a, 27.75 + b) for a, b in frame_outline(1.15, 1.45, 'round', 0.7, 1.25, 'round')])
K.relief('rgShell', BX, BY, 0.0, -1.0, 0.0, 0.08, [(a, 27.75 + b) for a, b in window_outline(0.7, 1.25, 'round')])
# the astronomical clock at the gable's foot, its gold ring and dark face standing proud of a stone plate
CZ = 16.95
bslab('trim', 0.0, 0.2, -1.65, 15.45, 1.65, 18.25)
disc('clockRing', M['gold'], *B(0.0), 0.0, -1.0, CZ, 1.34, 0.2, 0.55, segs=48, r_in=1.04)
disc('clockFace', M['rgDial'], *B(0.0), 0.0, -1.0, CZ, 1.06, 0.2, 0.42, segs=48)
for k in range(12):
    a = 2 * math.pi * k / 12
    u, z = 0.86 * math.cos(a), CZ + 0.86 * math.sin(a)
    K.relief('gold', BX, BY, 0.0, -1.0, 0.38, 0.5, rect(u - 0.07, z - 0.07, u + 0.07, z + 0.07))
for a, ln, wd, d0 in ((math.radians(62), 0.55, 0.09, 0.44), (math.radians(160), 0.82, 0.06, 0.5)):
    ca, sa = math.cos(a), math.sin(a)
    K.relief('gold', BX, BY, 0.0, -1.0, d0, d0 + 0.06, [(-sa * wd, CZ + ca * wd), (ca * ln, CZ + sa * ln), (sa * wd, CZ - ca * wd)])
disc('clockBoss', M['gold'], *B(0.0), 0.0, -1.0, CZ, 0.12, 0.4, 0.62, segs=12)
# the gable's crown: a pedestal, a gilded orb, and the saint slaying the dragon
px, py = B(0.0, -0.45)
K.box('trim', px - 0.65, py - 0.65, px + 0.65, py + 0.65, 29.44, 30.15)
lathe('crownOrb', M['gold'], [(0.0, 0.0), (0.22 * S, 0.06 * S), (0.42 * S, 0.35 * S), (0.42 * S, 0.55 * S), (0.2 * S, 0.85 * S), (0.0, 0.9 * S)],
      PL.p(px, py, 30.15), segs=16, smooth=True)
statue('st-michael', 0.02, 0.0, 2.3, M['gold'], px, py, 31.0)
roof_behind('rgRoof', BX, BY, 0.0, -1.0, 7.0, HB, 26.2, BD, front=-0.8)
for v in (-6.5, -11.5):                                                  # dormers on the roof's west slope
    zb = 17.3
    u = -7.15 * (1.0 - (zb - (HB - 0.4)) / (26.2 - HB + 0.4))
    px, py = B(u - 0.05, v)
    dormer(px, py, -1.0, 0.0, zb, 1.5, 1.7, back=2.2)

# ------------------------------------------------------------------ the Schwab House beside it
SXC, SH = 7.25, 14.6
SY = -0.25


def sw_(u, d=0.0):
    return at(SXC, SY, 0.0, -1.0, u, d)


K.relief('rgFschwab', SXC, SY, 0.0, -1.0, -11.0, 0.0, rect(-3.25, -0.2, 3.25, SH))
slab('stone', SXC, SY, 0.0, -1.0, 0.0, 0.18, -3.25, -0.2, 3.25, 0.45)
for s in (-1, 1):
    quoins(SXC, SY, 0.0, -1.0, s * 3.25, 0.45, SH - 0.8)
cornice('trim', SXC, SY, 0.0, -1.0, -3.25, 3.25, 4.95, out=0.4, h=0.45)
cornice('trim', SXC, SY, 0.0, -1.0, -3.25, 3.25, SH, out=0.6, h=0.75)
portal(*sw_(0.0), 0.0, -1.0, 0.45, 1.4, 2.9, steps=3)
for s in (-1, 1):
    win(*sw_(s * 2.0), 0.0, -1.0, 1.3, 0.95, 2.2, 'rect', hood='cornice', band=0.15)
for f, z in enumerate((5.6, 8.95, 12.1)):
    for u in (-2.0, 0.0, 2.0):
        win(*sw_(u), 0.0, -1.0, z, 0.95, 1.95 if f < 2 else 1.6, 'rect', hood=('pediment', 'cornice', None)[f], band=0.15)
    slab('trim', SXC, SY, 0.0, -1.0, 0.0, 0.16, -3.25, z - 0.72, 3.25, z - 0.52)
ridge = gable('baroque', SXC, SY, 0.0, -1.0, 3.25, SH, 8.2, 'rgFschwab', 'rgRoof')
roof_behind('rgRoof', SXC, SY, 0.0, -1.0, 3.25, SH, ridge, 11.0)

# ------------------------------------------------------------------ merchants' houses: north side to the west, and down the east side
townhouse(-13.6, 0.35, 0.0, -1.0, 7.2, 11.0, 4, 'rgFyellow', 'step', 7.6, ground='shop', paint='shopG', door_side=1, seed=1)
townhouse(-20.5, 0.1, 0.0, -1.0, 6.6, 10.5, 3, 'rgFsky', 'baroque', 7.0, ground='door', seed=2, roof='rgRoofB')
townhouse(-26.9, 0.5, 0.0, -1.0, 6.2, 10.0, 3, 'rgFgreen', 'eaves', 0.0, ground='shop', paint='shopN', door_side=-1, side='left', seed=3)
townhouse(13.0, -4.25, -1.0, 0.0, 6.5, 10.0, 4, 'rgFpink', 'point', 6.4, ground='shop', paint='shopN', door_side=1, seed=4)
townhouse(13.25, -10.5, -1.0, 0.0, 6.0, 10.0, 3, 'rgFcream', 'step', 6.8, ground='door', seed=5, roof='rgRoofB')
townhouse(12.9, -16.75, -1.0, 0.0, 6.5, 10.0, 4, 'rgFochre', 'baroque', 7.2, ground='shop', paint='shopG', door_side=-1, seed=6)
townhouse(13.2, -22.75, -1.0, 0.0, 5.5, 9.5, 3, 'rgFblue', 'eaves', 0.0, ground='shop', paint='shopN', door_side=1, side='right', seed=7)

# ------------------------------------------------------------------ St Peter's tower behind, its copper spire
TX, TY, TW, TH = 15.5, 17.5, 4.8, 27.0
x0, y0, x1, y1 = TX - TW, TY - TW, TX + TW, TY + TW
TOUT = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
K.box('brick', x0, y0, x1, y1, -0.2, TH)
K.band('brickD', TOUT, -0.2, 1.4, 0.3)
for z in (9.0, 17.6, 22.9):
    K.band('brickD', TOUT, z - 0.2, z + 0.2, 0.25)
K.cornice('trim', TOUT, TH, out=0.6, h=0.9)
for fx, fy, nx, ny in ((TX, y0, 0.0, -1.0), (x0, TY, -1.0, 0.0)):
    for u in (-2.2, 0.0, 2.2):                                           # blind pointed arcades
        px, py = at(fx, fy, nx, ny, u)
        K.relief('brickD', fx, fy, nx, ny, 0.0, 0.4, [(u + a, 9.6 + b) for a, b in frame_outline(2.0, 7.2, 'pointed', 1.35, 6.7, 'pointed')])
        K.opening('dark', px, py, 11.0, 0.55, 4.6, nx, ny, 'pointed', 0.1)
    for u in (-1.6, 1.6):                                                # the belfry, louvred
        px, py = at(fx, fy, nx, ny, u)
        K.relief('brickD', fx, fy, nx, ny, 0.0, 0.42, [(u + a, 18.1 + b) for a, b in frame_outline(2.2, 4.5, 'pointed', 1.5, 4.1, 'pointed')])
        K.opening('dark', px, py, 18.1, 1.5, 4.1, nx, ny, 'pointed', 0.1)
        for k in range(6):
            slab('woodD', fx, fy, nx, ny, 0.0, 0.16, u - 0.75, 18.4 + 0.5 * k, u + 0.75, 18.55 + 0.5 * k)
    for s in (-1, 1):
        bx, by = at(fx, fy, nx, ny, s * (TW - 0.9))
        K.buttress(bx, by, nx, ny, 1.2, 1.5, 16.5, steps=3, role='brick', z0=-0.2)
    cx_, cy_ = at(fx, fy, nx, ny, 0.0)
    slab('trim', fx, fy, nx, ny, 0.0, 0.2, -1.55, 23.35, 1.55, 25.95)
    disc(nm('towerClockRing'), M['gold'], cx_, cy_, nx, ny, 24.65, 1.25, 0.2, 0.5, segs=40, r_in=0.98)
    disc(nm('towerClockFace'), M['rgDial'], cx_, cy_, nx, ny, 24.65, 1.0, 0.2, 0.4, segs=40)
    for a, ln, d0 in ((math.radians(75), 0.5, 0.4), (math.radians(-20), 0.78, 0.46)):
        K.relief('gold', fx, fy, nx, ny, d0, d0 + 0.06, [(-math.sin(a) * 0.08, 24.65 + math.cos(a) * 0.08), (math.cos(a) * ln, 24.65 + math.sin(a) * ln),
                                                       (math.sin(a) * 0.08, 24.65 - math.cos(a) * 0.08)])
    for k in range(12):
        a = 2 * math.pi * k / 12
        u, z = 0.8 * math.cos(a), 24.65 + 0.8 * math.sin(a)
        K.relief('gold', fx, fy, nx, ny, 0.36, 0.46, rect(u - 0.06, z - 0.06, u + 0.06, z + 0.06))


def spire_ring_posts(r, z, h, n_per_side, post=0.12):
    """A gallery's balustrade on an octagon of radius r: posts along each side and a rail on top."""
    for k in range(8):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        for i in range(n_per_side):
            t = (i + 0.5) / n_per_side
            px = TX + r * ((1 - t) * math.cos(a0) + t * math.cos(a1))
            py = TY + r * ((1 - t) * math.sin(a0) + t * math.sin(a1))
            K.box('copper', px - post / 2, py - post / 2, px + post / 2, py + post / 2, z, z + h)
    c = PL.p(TX, TY)
    annulus(nm('galleryRail'), M['rgCopper'], (r + 0.1) * S, (r - 0.1) * S, G + (z + h) * S, G + (z + h + 0.14) * S, segs=8, center=(c.x, c.y))


def lantern_openings(r, z, w, h, frames=True):
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        nx, ny = math.cos(a), math.sin(a)
        d = r * math.cos(math.pi / 8)
        px, py = TX + d * nx, TY + d * ny
        K.opening('dark', px, py, z, w, h, nx, ny, 'round', 0.12)
        if frames:
            K.relief('copper', px, py, nx, ny, 0.0, 0.16, [(a_, z + b_) for a_, b_ in frame_outline(w + 0.36, h + 0.18, 'round', w, h, 'round')])


SPZ = TH
base = PL.p(TX, TY, SPZ)
lathe('spireBase', M['rgCopper'], [(4.3 * S, 0.0), (4.3 * S, 3.6 * S), (4.1 * S, 3.6 * S)], base, segs=8)
lantern_openings(4.3, SPZ + 0.7, 1.2, 2.2)
lathe('gallery1', M['rgCopper'], [(0.0, 3.6 * S), (5.2 * S, 3.6 * S), (5.2 * S, 3.95 * S), (0.0, 3.95 * S)], base, segs=8)
spire_ring_posts(5.0, SPZ + 3.95, 1.0, 5)
lathe('spireBell1', M['rgCopper'], [(4.2 * S, 3.95 * S), (4.25 * S, 4.4 * S), (3.85 * S, 5.6 * S), (2.9 * S, 7.0 * S), (2.1 * S, 8.0 * S), (1.95 * S, 8.4 * S)],
      base, segs=8, smooth=True)
lathe('lantern2', M['rgCopper'], [(1.95 * S, 8.4 * S), (1.95 * S, 11.4 * S)], base, segs=8)
lantern_openings(1.95, SPZ + 8.9, 0.85, 1.9)
lathe('gallery2', M['rgCopper'], [(0.0, 11.4 * S), (2.75 * S, 11.4 * S), (2.75 * S, 11.65 * S), (0.0, 11.65 * S)], base, segs=8)
spire_ring_posts(2.6, SPZ + 11.65, 0.85, 3, post=0.1)
lathe('spireBell2', M['rgCopper'], [(1.95 * S, 11.65 * S), (1.92 * S, 12.0 * S), (1.5 * S, 12.9 * S), (1.08 * S, 13.6 * S)], base, segs=8, smooth=True)
lathe('lantern3', M['rgCopper'], [(1.08 * S, 13.6 * S), (1.08 * S, 15.0 * S)], base, segs=8)
lantern_openings(1.08, SPZ + 13.85, 0.48, 0.95, frames=False)
lathe('spireNeedle', M['rgCopper'], [(1.18 * S, 15.0 * S), (1.18 * S, 15.25 * S), (0.78 * S, 15.5 * S), (0.86 * S, 16.2 * S), (0.5 * S, 17.5 * S),
                                    (0.12 * S, 23.3 * S), (0.0, 23.6 * S)], base, segs=8, smooth=True)
q = PL.p(TX, TY, SPZ + 23.4)
lathe('spireBall', M['gold'], [(0.0, 0.0), (0.3 * S, 0.08 * S), (0.5 * S, 0.45 * S), (0.3 * S, 0.82 * S), (0.0, 0.9 * S)], q, segs=16, smooth=True)
bar('spireRod', M['gold'], PL.p(TX, TY, SPZ + 24.2), PL.p(TX, TY, SPZ + 25.6), 0.14 * S)
COCK = [(-0.9, 0.0), (0.2, -0.1), (0.6, 0.3), (0.65, 0.9), (0.95, 1.0), (0.75, 1.25), (0.5, 1.15), (0.35, 0.6), (-0.3, 0.5), (-0.8, 1.2), (-1.05, 0.6)]
K.relief('gold', TX, TY, 0.0, -1.0, -0.15, 0.15, [(1.35 * u, SPZ + 25.4 + 1.35 * z) for u, z in COCK])

# ------------------------------------------------------------------ the square: Roland on his plinth, the market, lamps, lindens
RX, RY = -3.0, -12.0
K.box('stone', RX - 2.4, RY - 2.4, RX + 2.4, RY + 2.4, -0.2, 0.28)
K.box('stone', RX - 1.85, RY - 1.85, RX + 1.85, RY + 1.85, 0.28, 0.6)
POUT = [(RX - 1.0, RY - 1.0), (RX + 1.0, RY - 1.0), (RX + 1.0, RY + 1.0), (RX - 1.0, RY + 1.0)]
K.box('stone', RX - 1.0, RY - 1.0, RX + 1.0, RY + 1.0, 0.6, 3.6)
K.band('trim', POUT, 0.6, 1.05, 0.22)
K.band('trim', POUT, 1.05, 1.25, 0.1)
K.band('trim', POUT, 3.05, 3.35, 0.12)
K.band('trim', POUT, 3.35, 3.6, 0.26)
slab('gold', RX, RY - 1.0, 0.0, -1.0, 0.0, 0.08, -0.55, 1.75, 0.55, 2.45)
statue('st-cyril', 0.2, 180.0, 3.3, M['rgStatue'], RX, RY, 3.6)


def stall(cx, cy, w, d, canvas, seed):
    """A market stall facing -y: its floor, walls and counter in timber, a shingled roof and a striped canopy
    out over the counter with its scalloped valance; goods on the counter."""
    r = random.Random(seed)
    hw, hd = w / 2, d / 2
    K.box('wood', cx - hw, cy - hd, cx + hw, cy + hd, -0.1, 0.22)
    K.box('woodD', cx - hw, cy + hd - 0.15, cx + hw, cy + hd, 0.22, 2.4)
    for s in (-1, 1):
        K.box('woodD', cx + s * hw - (0.15 if s > 0 else 0.0), cy - hd, cx + s * hw + (0.0 if s > 0 else 0.15), cy + hd - 0.15, 0.22, 2.4)
    K.box('wood', cx - hw + 0.15, cy - hd, cx + hw - 0.15, cy - hd + 0.55, 0.22, 1.0)
    K.box('woodD', cx - hw + 0.1, cy - hd - 0.08, cx + hw - 0.1, cy - hd + 0.62, 1.0, 1.1)
    K.prism_x('roof' if seed % 2 else 'roofB', cx - hw - 0.3, cx + hw + 0.3, coursed_profile(cy - hd - 0.35, cy + hd + 0.35, 2.32, cy, 3.35, 4, 0.08))
    stripes = 6
    for k in range(stripes):
        u0, u1 = cx - hw - 0.15 + (w + 0.3) * k / stripes, cx - hw - 0.15 + (w + 0.3) * (k + 1) / stripes
        role = canvas if k % 2 == 0 else 'canvasA'
        K.prism_x(role, u0, u1, [(cy - hd - 0.3, 2.45), (cy - hd - 1.25, 2.0), (cy - hd - 1.25, 2.07), (cy - hd - 0.3, 2.52)])
        for j in range(2):
            a = u0 + (u1 - u0) * j / 2
            b = u0 + (u1 - u0) * (j + 1) / 2
            K.relief(role, (a + b) / 2, cy - hd - 1.25, 0.0, -1.0, -0.03, 0.03, [(a - (a + b) / 2, 2.0), (b - (a + b) / 2, 2.0), (0.0, 1.72)])
    for s in (-1, 1):
        K.box('woodD', cx + s * (hw + 0.05) - 0.07, cy - hd - 1.22, cx + s * (hw + 0.05) + 0.07, cy - hd - 1.08, -0.1, 2.02)
    for k in range(int(w / 0.55)):
        gx = cx - hw + 0.45 + k * 0.55
        gy = cy - hd + 0.2 + r.uniform(-0.05, 0.1)
        K.blob(r.choice(('goodsA', 'goodsB', 'goodsC')), gx, gy, 1.22, 0.24, 0.8)


STALLS = [(-20.0, -13.0, 'canvasB'), (-16.5, -17.8, 'canvasC'), (-12.0, -21.2, 'canvasB'), (-6.8, -23.2, 'canvasC'), (4.0, -25.0, 'canvasB')]
for k, (sx, sy, cv) in enumerate(STALLS):
    stall(sx, sy, 3.2, 2.2, cv, k)


def street_lamp(x, y, k):
    """A lamp: its moulded foot, a tapering post with a collar, the lantern with its corner posts, glass,
    cap and finial."""
    q = PL.p(x, y, 0.0)
    lathe(f'lampPost{k}', M['rgIron'], [(0.36 * S, 0.0), (0.36 * S, 0.3 * S), (0.24 * S, 0.45 * S), (0.2 * S, 0.62 * S), (0.24 * S, 0.7 * S),
                                         (0.15 * S, 0.8 * S), (0.12 * S, 3.55 * S), (0.22 * S, 3.62 * S), (0.22 * S, 3.75 * S), (0.3 * S, 3.85 * S),
                                         (0.0, 3.86 * S)], q, segs=10)
    for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        K.box('iron', x + dx * 0.3 - 0.05, y + dy * 0.3 - 0.05, x + dx * 0.3 + 0.05, y + dy * 0.3 + 0.05, 3.86, 4.72)
    K.box('lampGlass', x - 0.26, y - 0.26, x + 0.26, y + 0.26, 3.88, 4.7)
    lathe(f'lampCap{k}', M['rgIron'], [(0.46 * S, 0.0), (0.46 * S, 0.07 * S), (0.08 * S, 0.42 * S), (0.0, 0.44 * S)], PL.p(x, y, 4.72), segs=4,
          matrix=Matrix.Translation(PL.p(x, y, 0.0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z') @ Matrix.Translation(-PL.p(x, y, 0.0)))
    lathe(f'lampFinial{k}', M['rgIron'], [(0.0, 0.0), (0.1 * S, 0.06 * S), (0.1 * S, 0.16 * S), (0.0, 0.24 * S)], PL.p(x, y, 5.12), segs=8, smooth=True)


LAMPS = [(-9.0, -5.5), (4.8, -6.5), (-14.5, -9.5), (-1.5, -19.0), (9.0, -13.0), (-22.5, -20.0)]
for k, (lx, ly) in enumerate(LAMPS):
    street_lamp(lx, ly, k)

BUILT = [(-30.5, -0.2, 10.7, 16.5), (12.0, -26.0, 23.6, -0.5), (x0 - 1.6, y0 - 1.6, x1 + 0.6, y1 + 0.6)]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.8
    if any(p - m < xm < q_ + m and s_ - m < ym < t_ + m for p, s_, q_, t_ in BUILT):
        return True
    if any(math.hypot(xm - sx, ym - sy) < 3.2 + r / S for sx, sy, cv in STALLS):
        return True
    if math.hypot(xm - RX, ym - RY) < 4.5 + r / S or any(math.hypot(xm - lx, ym - ly) < 1.2 + r / S for lx, ly in LAMPS):
        return True
    return False


LINDEN = ('#4f7f37', '#5c8c3e', '#466f31')
for (gx, gy, gr), seed in (((-27.0, -11.5, 4.6), 61), ((-21.5, -27.0, 4.0), 62), ((15.5, -31.5, 3.4), 63)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.08, density=2.0, cap=14, seed=seed, gaps=0.05, edge=0.2, colours=LINDEN,
         avoid=keep_clear)

# ------------------------------------------------------------------ people
spots = [(-8.0, -4.5), (-5.5, -7.0), (-1.0, -6.0), (1.5, -3.5), (3.5, -9.5), (-10.5, -8.0), (-6.5, -16.5), (0.5, -14.5), (2.0, -18.0),
         (-9.5, -14.5), (-13.5, -14.0), (-17.5, -9.0), (-20.0, -5.0), (-15.0, -3.5), (7.5, -3.0), (9.5, -8.5), (8.5, -19.5), (6.5, -15.0),
         (-3.5, -26.5), (-9.0, -26.0), (-14.5, -24.5), (-18.0, -21.0), (1.0, -29.5), (6.0, -28.5), (10.5, -24.0), (-24.0, -16.0),
         (-1.5, -10.0), (-4.0, -2.4)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=207)

M['rgShell'] = material('rgShell', '#d9cfbd', 0.8)
K.build({'brick': M['rgBrick'], 'brickD': M['rgBrickD'], 'trim': M['rgTrim'], 'stone': M['rgStone'], 'rgRoof': M['rgRoof'],
         'rgRoofB': M['rgRoofB'], 'roof': M['rgRoof'], 'roofB': M['rgRoofB'], 'copper': M['rgCopper'], 'gold': M['gold'], 'glass': M['rgGlass'],
         'doorw': M['rgDoor'], 'dark': M['shadow'], 'shopG': M['rgShopG'], 'shopN': M['rgShopN'], 'wood': M['rgWood'], 'woodD': M['rgWoodD'],
         'canvasA': M['rgCanvasA'], 'canvasB': M['rgCanvasB'], 'canvasC': M['rgCanvasC'], 'goodsA': M['rgGoodsA'], 'goodsB': M['rgGoodsB'],
         'goodsC': M['rgGoodsC'], 'iron': M['rgIron'], 'lampGlass': M['rgLampGlass'], 'rgShell': M['rgShell'],
         **{'rgF' + key: M['rgF' + key] for key in FRONTS}})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('riga')
