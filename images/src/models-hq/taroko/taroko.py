# Taroko Gorge in the high-quality look (hq.py, parts.py), laid out in metres, cut like a museum model:
# a narrow, deep gorge of grey-white marble runs diagonally across the tile with the milky turquoise-grey
# Liwu River at its bottom, between narrow banks of gravel and polished white boulders with foam heaped
# round them. Its far wall, water-polished below, fluted and overhanging above, with ledges and plants in
# its joints, carries the old road in one long notch under an overhanging rock roof, open along the
# gorge, with a low parapet and visitors in helmets (the Tunnel of Nine Turns). A side gorge splits the
# wall, its stepped stream falling into the river as the Eternal Spring Shrine's waterfall; a footbridge
# over the fall and a flight of steps lead to the shrine on its terrace, and a grey suspension footbridge
# spans the side gorge high up. The near wall stands tall at the back in broken ledges and falls at the
# front to a dome of polished slabs, so the river shows. Dense subtropical forest crowns every top, hangs
# over the rims and trails creepers down the walls; at the front right and the back left the ground falls
# to the rim in rough forested slopes with marble crags, so the walls end in broken rock.
# Run: blender -b --factory-startup -P taroko.py -- taroko-1024.png 1024 taroko.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(1914)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S


def marble(name, base, mottle, band, vein, rough):
    """Taroko's marble: grey-white, softly mottled, with a few faint grey bands along its gently folded
    foliation that fade in and out, sparse thin pale-grey veins and light rain staining down it; its
    hollows a little darker. No dark cracks."""
    mat = material(name, base, rough, vary=mottle, vary_scale=0.3 / S, bump=0.25, bump_scale=1.0 / (0.3 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    white, black = (1.0, 1.0, 1.0, 1.0), (0.0, 0.0, 0.0, 1.0)

    def mapped(scale, rot=(0.0, 0.0, 0.0)):
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = scale
        mp.inputs['Rotation'].default_value = rot
        l.new(coord.outputs['Object'], mp.inputs['Vector'])
        return mp.outputs['Vector']

    def ramp(fac, stops):
        rp = n.new('ShaderNodeValToRGB')
        els = rp.color_ramp.elements
        els[0].position, els[0].color = stops[0]
        els[1].position, els[1].color = stops[-1]
        for pos, col in stops[1:-1]:
            els.new(pos).color = col
        l.new(fac, rp.inputs['Fac'])
        return rp.outputs['Color']

    def mix(fac, a, b, blend='MIX'):
        mx = n.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = blend
        if isinstance(fac, float):
            mx.inputs['Factor'].default_value = fac
        else:
            l.new(fac, mx.inputs['Factor'])
        for sock, v in ((mx.inputs['A'], a), (mx.inputs['B'], b)):
            if isinstance(v, tuple):
                sock.default_value = v
            else:
                l.new(v, sock)
        return mx.outputs['Result']

    def grain(scale, vec, detail=3.0):
        tx = n.new('ShaderNodeTexNoise')
        tx.inputs['Scale'].default_value = scale
        tx.inputs['Detail'].default_value = detail
        l.new(vec, tx.inputs['Vector'])
        return tx.outputs['Fac']

    colour = bsdf.inputs['Base Color'].links[0].from_socket
    bands = n.new('ShaderNodeTexWave')
    bands.wave_type = 'BANDS'
    bands.bands_direction = 'Z'
    bands.inputs['Scale'].default_value = 0.314 / (3.0 * S)
    bands.inputs['Distortion'].default_value = 1.2
    bands.inputs['Detail'].default_value = 3.0
    l.new(mapped((1.0, 1.0, 1.0), (0.35, 0.15, 0.5)), bands.inputs['Vector'])
    banded = mix(1.0, colour, ramp(bands.outputs['Fac'], [(0.0, white), (0.4, white), (0.5, lin(band)), (0.6, white), (1.0, white)]), 'MULTIPLY')
    colour = mix(ramp(grain(1.0 / (7.0 * S), coord.outputs['Object']), [(0.52, black), (0.66, white)]), colour, banded)
    veins = n.new('ShaderNodeTexWave')
    veins.wave_type = 'BANDS'
    veins.bands_direction = 'X'
    veins.inputs['Scale'].default_value = 0.314 / (4.5 * S)
    veins.inputs['Distortion'].default_value = 6.0
    veins.inputs['Detail'].default_value = 4.0
    l.new(coord.outputs['Object'], veins.inputs['Vector'])
    thin = ramp(veins.outputs['Fac'], [(0.485, black), (0.5, white), (0.515, black)])
    sparse = ramp(grain(1.0 / (5.0 * S), mapped((1.3, 1.3, 1.3))), [(0.55, black), (0.7, white)])
    colour = mix(mix(1.0, thin, sparse, 'MULTIPLY'), colour, lin(vein))
    rain = ramp(grain(1.0 / (0.8 * S), mapped((1.0, 1.0, 0.15)), 4.0), [(0.3, lin('#d5cfc3')), (0.65, white)])
    l.new(mix(1.0, colour, rain, 'MULTIPLY'), bsdf.inputs['Base Color'])
    return cavity(mat, 0.08, 0.6)


def leafy(name, base, light, cell):
    """Dense leaves: small clusters (Voronoi cells, cell metres wide) lit at their centres and darker
    between, over a finer leafy roughness."""
    mat = material(name, base, 0.8, vary=light, vary_scale=0.4 / S, bump=0.6, bump_scale=1.0 / (0.05 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    fine = [x for x in n if x.bl_idname == 'ShaderNodeBump'][0]
    bsdf = n['Principled BSDF']
    vor = n.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 1.0 / (cell * S)
    l.new(coord.outputs['Object'], vor.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    ramp.color_ramp.elements[1].color = (0.62, 0.64, 0.6, 1.0)
    l.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs['A'])
    l.new(ramp.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.9
    bump.inputs['Distance'].default_value = 0.003
    l.new(vor.outputs['Distance'], bump.inputs['Height'])
    l.new(fine.outputs['Normal'], bump.inputs['Normal'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def strata(name, colours, period):
    """Rock in section: gently tilted beds of uneven thickness in warm greys, mottled and grainy, each
    bed's edge standing out a little where the softer one under it has weathered back."""
    mat = material(name, colours[0], 0.9, bump=0.5, bump_scale=1.0 / (0.25 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    bsdf = n['Principled BSDF']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.05, 0.05, 1.0)
    mp.inputs['Rotation'].default_value = (0.09, -0.06, 0.0)
    l.new(coord.outputs['Object'], mp.inputs['Vector'])
    beds = n.new('ShaderNodeTexNoise')
    beds.inputs['Scale'].default_value = 1.0 / (period * S)
    beds.inputs['Detail'].default_value = 4.0
    l.new(mp.outputs['Vector'], beds.inputs['Vector'])
    rp = n.new('ShaderNodeValToRGB')
    rp.color_ramp.interpolation = 'CONSTANT'
    els = rp.color_ramp.elements
    marks = [0.0, 0.41, 0.46, 0.5, 0.55, 0.6]
    els[0].position, els[0].color = marks[0], lin(colours[0])
    els[1].position, els[1].color = marks[1], lin(colours[1])
    for pos, col in zip(marks[2:], colours[2:]):
        els.new(pos).color = lin(col)
    l.new(beds.outputs['Fac'], rp.inputs['Fac'])
    grain = n.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 1.0 / (0.12 * S)
    l.new(coord.outputs['Object'], grain.inputs['Vector'])
    gr = n.new('ShaderNodeValToRGB')
    gr.color_ramp.elements[0].position, gr.color_ramp.elements[0].color = 0.3, lin('#dcdcdc')
    gr.color_ramp.elements[1].position = 0.7
    l.new(grain.outputs['Fac'], gr.inputs['Fac'])
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    l.new(rp.outputs['Color'], mx.inputs['A'])
    l.new(gr.outputs['Color'], mx.inputs['B'])
    blotch = n.new('ShaderNodeTexNoise')                               # broad weathering
    blotch.inputs['Scale'].default_value = 1.0 / (1.6 * S)
    blotch.inputs['Detail'].default_value = 3.0
    l.new(coord.outputs['Object'], blotch.inputs['Vector'])
    bl = n.new('ShaderNodeValToRGB')
    bl.color_ramp.elements[0].position, bl.color_ramp.elements[0].color = 0.35, lin('#cdc6b9')
    bl.color_ramp.elements[1].position = 0.65
    l.new(blotch.outputs['Fac'], bl.inputs['Fac'])
    mx2 = n.new('ShaderNodeMix')
    mx2.data_type = 'RGBA'
    mx2.blend_type = 'MULTIPLY'
    mx2.inputs['Factor'].default_value = 1.0
    l.new(mx.outputs['Result'], mx2.inputs['A'])
    l.new(bl.outputs['Color'], mx2.inputs['B'])
    l.new(mx2.outputs['Result'], bsdf.inputs['Base Color'])
    fine = [x for x in n if x.bl_idname == 'ShaderNodeBump'][0]
    ledge = n.new('ShaderNodeBump')                                    # the beds' edges in relief
    ledge.inputs['Strength'].default_value = 0.7
    ledge.inputs['Distance'].default_value = 0.004
    l.new(rp.outputs['Color'], ledge.inputs['Height'])
    l.new(fine.outputs['Normal'], ledge.inputs['Normal'])
    l.new(ledge.outputs['Normal'], bsdf.inputs['Normal'])
    return cavity(mat, 0.05, 0.7)


M['tkMarble'] = marble('tkMarble', '#ddd8cd', '#cdc7ba', '#bcb5a7', '#c8c2b5', 0.5)
M['tkSlab'] = marble('tkSlab', '#e3ded3', '#d5cfc3', '#c6bfb1', '#cdc7bb', 0.32)       # water-polished bedrock
M['tkBoulder'] = marble('tkBoulder', '#dbd5c9', '#ccc6b9', '#bdb6a8', '#e3ded4', 0.28)
M['tkRock'] = cavity(material('tkRock', '#a8a192', 0.85, vary='#958e7f', vary_scale=0.5 / S, bump=0.5, bump_scale=1.0 / (0.15 * S)), 0.05, 0.75)   # weathered rock in the side gorge
M['tkCut'] = strata('tkCut', ['#b0a796', '#9d9483', '#bfb5a3', '#8e8575', '#a89e8d', '#bab09e'], 6.0)   # the cut: strata
M['tkRiverCut'] = material('tkRiverCut', '#4f8f93', 0.3, vary='#5c999b', vary_scale=0.5 / S)
M['tkSoil'] = material('tkSoil', '#6f5b43', 0.95, vary='#7d6a50', vary_scale=0.5 / S, bump=0.4, bump_scale=300)
M['tkTop'] = material('tkTop', '#4b6a33', 0.95, vary='#628140', vary_scale=0.4 / S, bump=0.4, bump_scale=300)   # forest floor
M['tkGrass'] = material('tkGrass', '#718a43', 0.95, vary='#7f964c', vary_scale=0.4 / S, bump=0.4, bump_scale=300)
M['tkMoss'] = material('tkMoss', '#68823f', 0.9, vary='#7a9149', vary_scale=0.5 / S, bump=0.4, bump_scale=300)
M['tkBank'] = cavity(material('tkBank', '#c4bfb3', 0.85, vary='#aca79b', vary_scale=1.0 / (0.25 * S), bump=0.6, bump_scale=1.0 / (0.08 * S)), 0.04, 0.8)
M['tkRiver'] = material('tkRiver', '#74aeae', 0.1, vary='#80b8b6', vary_scale=0.4 / S, bump=0.12, bump_scale=1.0 / (0.5 * S), coat=0.6)
M['tkStream'] = material('tkStream', '#8cc4c2', 0.12, vary='#a1cfcc', vary_scale=0.3 / S, bump=0.15, bump_scale=1.0 / (0.3 * S), coat=0.5)
M['tkFall'] = thatch('tkFall', '#f7fcfc', '#cbe9e6', scale=1.0 / (0.08 * S), streak=12.0, rough=0.3, bump=0.3)
M['tkFoam'] = material('tkFoam', '#f4f8f7', 0.45, vary='#e4efed', vary_scale=1.0 / (0.15 * S), bump=0.4, bump_scale=1.0 / (0.05 * S))
M['tkRoad'] = material('tkRoad', '#8d8b85', 0.85, vary='#827f79', vary_scale=0.6 / S, bump=0.2, bump_scale=200)
M['tkPave'] = cavity(masonry('tkPave', '#d2cdc0', '#e6e2d8', scale=1.0 / (0.8 * S), rough=0.8, vary='#c8c3b6'), 0.04, 0.8)
M['tkConcrete'] = material('tkConcrete', '#cfcdc6', 0.8, vary='#c4c2bb', vary_scale=0.5 / S)
M['tkSteel'] = material('tkSteel', '#7c8389', 0.4, metallic=0.6)
M['tkDeck'] = material('tkDeck', '#9b7a54', 0.8, vary='#8a6b48', vary_scale=14)
M['tkWall'] = material('tkWall', '#efe9dc', 0.8)
M['tkPillar'] = material('tkPillar', '#e3d9c3', 0.7)
M['tkTrim'] = material('tkTrim', '#5f8070', 0.7)
M['tkDoor'] = material('tkDoor', '#6c5139', 0.8)
M['tkRoof'] = material('tkRoof', '#d89a2c', 0.55, vary='#c98a26', vary_scale=0.5 / S, coat=0.3)   # golden glazed tiles
M['tkBark'] = material('tkBark', '#857b6e', 0.85, vary='#918677', vary_scale=10)
M['tkLeafA'] = leafy('tkLeafA', '#3f6b2f', '#4a7836', 0.25)
M['tkLeafB'] = leafy('tkLeafB', '#4f7d35', '#5a883c', 0.25)
M['tkLeafC'] = leafy('tkLeafC', '#5a8438', '#668f40', 0.25)
M['tkLeafD'] = leafy('tkLeafD', '#3b6634', '#46723d', 0.3)
M['tkLeafE'] = leafy('tkLeafE', '#66903b', '#74a045', 0.3)
M['tkShrub'] = leafy('tkShrub', '#58803a', '#648b42', 0.15)
M['tkHelmY'] = material('tkHelmY', '#efc232', 0.35, coat=0.5)
M['tkHelmW'] = material('tkHelmW', '#f1f1ec', 0.35, coat=0.5)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, f):
    return a + (b - a) * f


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


# ------------------------------------------------------------------ the layout
# Measured along the gorge (t, to the upper left on the tile, upstream) and across it (s, away from the camera).
NX, NY = math.cos(math.radians(8.0)), math.sin(math.radians(8.0))
TX, TY = -NY, NX
H = 18.0                                                               # the far wall's top
ZR, ZL, ZF = 7.0, 8.6, 4.4                                             # the old road, the shrine's terrace, the side gorge's floor at its mouth
SG0, SG1 = -10.0, -3.5                                                 # the side gorge's mouth: its right and left walls
BACK = 4.6                                                             # how deep the far wall's carved face reaches into the rock


def frame(x, y):
    return x * TX + y * TY, x * NX + y * NY


def at(t, s):
    return t * TX + s * NX, t * TY + s * NY


def sc(t):
    """The river's middle."""
    return -13.0 + 1.6 * math.sin(t / 9.0 + 0.4)


def wr(t):
    """Half the river's width."""
    return 2.7 + 0.35 * math.sin(t / 4.3 + 1.0) + 0.2 * nz(t * 0.3, 1.0, 1.0)


def zw(t):
    """The water's level, falling downstream."""
    return 0.5 + 0.015 * t


def bf(t):
    return 0.5 + 0.8 * smooth((nz(t * 0.25, 2.0, 1.0) + 0.1) / 0.5)


def bn(t):
    return 0.8 + 0.7 * smooth((nz(t * 0.25, 3.0, 1.0) + 0.1) / 0.5)


def sf(t):
    """The far wall's foot."""
    return sc(t) + wr(t) + bf(t)


def sn(t):
    """The near wall's foot."""
    return sc(t) - wr(t) - bn(t)


def top(t, o):
    """The far top, o metres back from the far wall's foot: a level strip along the rim, then falling
    steeply away behind."""
    return H + 0.7 * nz(t * 0.15, o * 0.15, 6.0) + 0.3 * nz(t * 0.5, o * 0.5, 6.5) - 15.0 * smooth((o - 7.0) / 26.0)


def sides(o):
    """The side gorge's walls (t of its right and left sides), o metres back from the far wall's foot."""
    if o <= 4.4:
        return SG0, SG1
    k = o - 4.4
    c = (SG0 + SG1) / 2 + (1.1 * k - 1.5) * smooth(k / 3.0) + 0.6 * math.sin(0.3 * k)   # turned to run straight away from the camera
    h = max(0.0, 2.95 - 0.12 * k)
    return c - h + 0.25 * nz(k * 0.5, 0.0, 9.0), c + h + 0.25 * nz(k * 0.5, 1.0, 9.0)


def ledges(d, t, s, steps, run):
    """0 to 1 up broken ledges over d metres: rounded risers taking half of each step, their lines
    warped this way and that."""
    k = max(0.0, d + 1.1 * nz(t * 0.3, s * 0.3, 41.0) + 0.4 * nz(t * 0.9, s * 0.9, 41.5)) / run
    i = math.floor(k)
    if i >= steps:
        return 1.0
    return (i + smooth((k - i) / 0.55)) / steps


def rim_cap(x, y):
    """How high the ground may stand near the rim: at the front right and the back left it falls to the
    edge in rough slopes, so the walls end in broken rock and the cut stays low there."""
    d = PL.reach - math.hypot(x, y)
    a = math.degrees(math.atan2(y, x)) % 360.0
    front = smooth((a - 208.0) / 14.0) * smooth((352.0 - a) / 14.0)
    back = smooth((a - 88.0) / 10.0) * smooth((186.0 - a) / 10.0)
    return 40.0 - 38.0 * front - 32.0 * back + 1.5 * d + 1.8 * nz(x * 0.12, y * 0.12, 31.0) + 0.8 * nz(x * 0.4, y * 0.4, 32.0) + 0.45 * nz(x * 0.9, y * 0.9, 33.0)


def floor_cap(x, y, t):
    """The rim's limit, never closer than 1.4 m to the water."""
    return max(rim_cap(x, y), zw(t) + 1.4)


def ul_edge(s, e):
    """Where the near wall rises tall at the back (upstream of this t)."""
    return 14.0 + 1.5 * nz(s * 0.25, 0.0, 4.0) + 0.6 * nz(s * 0.7, 0.0, 4.5) + 0.35 * e


def lr_edge(s, e):
    """And at the front (downstream of this t)."""
    return -21.0 + 0.8 * nz(s * 0.2, 1.0, 4.0) - 0.3 * e


IN_RIVER, ON_BANK = [], []                                             # boulders (t, s, r)
for _ in range(3000):
    if len(IN_RIVER) >= 11:
        break
    t = rng.uniform(-30.0, 30.0)
    s, r = sc(t) + rng.uniform(-0.75, 0.75) * wr(t), rng.uniform(0.5, 1.25)
    if PL.r(*at(t, s)) > PL.reach - 2.0 or SG0 - 1.5 < t < SG1 + 1.5 or any(math.hypot(t - bt, s - bs) < r + br + 1.6 for bt, bs, br in IN_RIVER):
        continue
    IN_RIVER.append((t, s, r))
for _ in range(3000):
    if len(ON_BANK) >= 9:
        break
    t = rng.uniform(-30.0, 30.0)
    s = sc(t) + wr(t) + 0.4 * bf(t) if rng.random() < 0.5 else sc(t) - wr(t) - 0.5 * bn(t)
    r = rng.uniform(0.4, 0.85)
    if PL.r(*at(t, s)) > PL.reach - 2.0 or SG0 - 1.0 < t < SG1 + 1.0 or any(math.hypot(t - bt, s - bs) < r + br + 1.2 for bt, bs, br in IN_RIVER + ON_BANK):
        continue
    ON_BANK.append((t, s, r))


def wave(t, s):
    """The river's surface: a little rippled, heaped against each boulder's upstream face and in
    standing waves below it."""
    z = 0.04 * nz(t * 0.7, s * 1.3, 13.0) + 0.03 * math.sin(1.9 * t + 0.6 * s)
    for bt, bs, br in IN_RIVER:
        dt, ds = t - bt, s - bs
        if abs(dt) > 5.0 or abs(ds) > 2.5 * br:
            continue
        z += 0.16 * math.exp(-((dt - 0.9 * br) / (0.5 * br)) ** 2 - (ds / (0.9 * br)) ** 2)
        if dt < 0:
            z += 0.08 * math.sin(3.2 * dt) * math.exp(dt / 2.5) * math.exp(-(ds / (1.1 * br)) ** 2)
    return z


def slabs(t, e):
    """The near side between the walls, e metres from its foot: polished slabs stepping up from the
    bank, then a low bare top."""
    lo = zw(t) + 0.4
    c = 3.0 + 0.4 * nz(t * 0.2, 0.0, 5.0)
    if e >= 3.4:
        return c + 0.07 * (e - 3.4) + 0.25 * nz(t * 0.3, e * 0.3, 2.0) * smooth((e - 3.4) / 1.5)
    u = e / 3.4
    return lo + (c - lo) * (0.45 * smooth(u / 0.35) + 0.55 * smooth((u - 0.6) / 0.4)) + 0.06 * nz(t * 0.7, e * 0.7, 3.0)


def near_kind(t, s):
    """The near side's ledges and tops: forest floor and moss, bare polished rock here and there."""
    v = nz(t * 0.5, s * 0.5, 14.0)
    return 'top' if v > 0.1 else 'moss' if v > -0.3 else 'slab'


def top_kind(t, o):
    """The forest floor under the canopy, mossier in patches."""
    return 'moss' if nz(t * 0.3, o * 0.3, 12.0) > 0.3 else 'top'


def wall_line(t):
    """Where the plain far wall stands beyond the carved one: wavering and fluted."""
    fade = smooth((T_ENDS[0] - 0.3 - t) / 2.0) + smooth((t - T_ENDS[1] - 0.3) / 2.0)
    w = -0.35 + 0.5 * nz(t * 0.45, 0.0, 21.0) + 0.28 * math.sin(2 * math.pi * t / 1.7 + 1.5 * nz(t * 0.2, 0.0, 22.0))
    return max(0.3 - bf(t), w * fade)


def stream_mid(o):
    """The side gorge's stream: by the mouth's left wall, where the camera sees it, then up the middle."""
    r_, l_ = sides(o)
    return lerp(-5.2, (r_ + l_) / 2 + 0.35 * math.sin(0.5 * o), smooth((o - 3.0) / 3.0))


def cascade(t, o):
    """The side gorge's mouth: its stream tumbling down four steps into the pool, rock either side."""
    u = (o + 0.6) / 0.9
    j = min(3, math.floor(u))
    z = lerp(zw(t) + 0.1, ZF, (j + smooth((u - j - 0.82) / 0.18)) / 4)
    w = abs(t - stream_mid(o))
    if w < 1.2:
        return z, 'stream'
    return z + 0.35 * smooth((w - 1.2) / 0.8), 'moss' if nz(t * 0.8, o * 0.8, 5.0) > 0.1 else 'rock'


def gorge_floor(t, o):
    """The side gorge's floor: its stream in steps and pools, rising inland."""
    w = abs(t - stream_mid(o))
    k = max(0.0, o - 3.0)
    n = math.floor(k / 1.6)
    half = 0.45 + 0.75 * smooth(1.0 - k / 2.5)
    z = min(ZF + 0.48 * (n + smooth((k / 1.6 - n - 0.8) / 0.2)), top(t, o) - 1.5)
    if w < half:
        return z, 'stream'
    return z + 0.6 * smooth((w - half) / 1.4), 'moss' if nz(t * 0.8, o * 0.8, 5.0) > 0.0 else 'rock'


def cell(t, s):
    """The ground's height at (t, s) and what it is, brought down near the rim at the front right and the
    back left."""
    z, kind = ground(t, s)
    if kind in ('river', 'bank', 'stream'):
        return z, kind
    cap = floor_cap(*at(t, s), t)
    if kind == 'hidden':
        return min(z, cap - 1.0), kind
    if z > cap:
        return cap, kind if kind in ('slab', 'moss') else 'slope'
    return z, kind


def ground(t, s):
    c, w = sc(t), wr(t)
    o = s - (c + w + bf(t))
    lvl = zw(t)
    if s > c + w:
        mouth = SG0 - 0.15 < t < SG1 + 0.15                            # (reaching just inside the carved walls' ends)
        if mouth and o < -0.6:                                         # the pool under the cascade
            return lvl + wave(t, s), 'river'
        ow = wall_line(t)
        if o < ow and not mouth:                                       # the far bank
            return lvl + 0.05 + 0.4 * smooth((s - c - w) / bf(t)), 'bank'
        if o <= 4.4:
            if mouth:
                return cascade(t, o) if o < 3.0 else gorge_floor(t, o)
            if T_ENDS[0] + 0.1 <= t <= T_ENDS[1] - 0.1:
                return (lvl + 0.45 if o < 1.0 else ZF - 0.1), 'hidden'     # inside the carved far wall
        r_, l_ = sides(o)
        if r_ < t < l_:
            return gorge_floor(t, o)
        crumble = 1.3 * (1.0 - smooth((o - ow) / 1.6)) * (0.55 + 0.45 * nz(t * 0.6, 0.0, 23.0))   # the plain wall's rim, broken
        return top(t, o) - crumble, top_kind(t, o)
    if s >= c - w:
        return lvl + wave(t, s), 'river'
    e = c - w - bn(t) - s
    if e < 0.0:                                                        # the near bank
        return lvl + 0.05 + 0.4 * smooth((c - w - s) / bn(t)), 'bank'
    base = slabs(t, e)
    if e > 0.2 + 0.45 * (0.5 + 0.5 * nz(t * 1.1, 7.0, 1.0)):
        if t > ul_edge(s, e):                                          # the near wall at the back, rising in broken ledges
            f = ledges(t - ul_edge(s, e), t, s, 3, 2.1)
            lump = (0.7 * nz(t * 0.45, s * 0.45, 42.0) + 0.3 * nz(t * 1.2, s * 1.2, 42.5)) * (0.4 + 0.6 * f)
            return lerp(base, 13.0 - 0.12 * e + 0.6 * nz(t * 0.15, s * 0.15, 8.0), f) + lump, near_kind(t, s)
        dd = lr_edge(s, e) - t + 1.2 * nz(t * 0.3, s * 0.3, 43.0)
        if dd > 0.0:                                                   # and at the front, a dome of polished slabs with moss in its hollows
            hump = 0.55 * nz(t * 0.45, s * 0.45, 44.0) + 0.25 * nz(t * 1.1, s * 1.1, 45.0)
            z = lerp(base, 6.0 - 0.06 * e + 0.5 * nz(t * 0.15, s * 0.15, 8.0), smooth(dd / 4.5)) + hump * smooth(dd / 1.5)
            return z, 'moss' if hump < -0.12 else 'slab'
    return base, 'slab' if e < 3.4 else near_kind(t, s)


def g(x, y):
    return cell(*frame(x, y))[0]


KINDS = ['top', 'grass', 'moss', 'rock', 'marble', 'slab', 'bank', 'river', 'stream', 'fall', 'cut', 'riverCut', 'soil']
MATS = ['tkTop', 'tkGrass', 'tkMoss', 'tkRock', 'tkMarble', 'tkSlab', 'tkBank', 'tkRiver', 'tkStream', 'tkFall', 'tkCut', 'tkRiverCut', 'tkSoil']


def pick(_z, nzv, x, y):
    t, s = frame(x / S, y / S)
    kind = cell(t, s)[1]
    if kind == 'slope':                                                # the rough slopes down to the rim: forest floor, weathered rock only where sheer
        return KINDS.index('rock' if nzv < 0.15 else 'top')
    if nzv < 0.5:
        if kind == 'stream':
            return KINDS.index('fall')
        if kind not in ('slab', 'river', 'bank'):
            return KINDS.index('marble')
    return KINDS.index('marble' if kind == 'hidden' else kind)


def rim_side(z, x, y):
    """The tile's side: the river in section where it is cut, soil under the green, strata below."""
    t, s = frame(x / S, y / S)
    zm = z / S
    if abs(s - sc(t)) < wr(t) and zm > zw(t) - 1.4:
        return KINDS.index('riverCut')
    h, kind = cell(t, s)
    if h - zm < 0.5 and kind in ('top', 'grass', 'moss', 'slope'):
        return KINDS.index('soil')
    return KINDS.index('cut')




# ------------------------------------------------------------------ the far wall's carved face: the road's notch, the shrine's terrace
LOW = [0.35, 0.75, 0.7, 0.25, -0.1, -0.2, 0.0, -0.15, -0.05]          # the water-polished face below: an undercut hollow, a bulge
UPPER = 10                                                             # points up the face above the notch
DT = 0.2


def shelf(t):
    """A ledge part-way up the upper face, here and there."""
    return 0.9 * smooth((nz(t * 0.15, 0.0, 11.0) - 0.05) / 0.3)


def left_spec(t):
    return ZR, 3.4, 0.4, 1.0, shelf(t)                                 # the road's notch: its floor, depth, lip, roof, the ledge above


def right_spec(t):
    w = smooth((t + 19.0) / 1.5)                                       # the terrace, fading out beyond t = -17.5
    return ZR + (ZL - ZR) * min(1.0, max(0.0, (-10.8 - t) / 2.0)), 2.8 * w, 0.3 + 1.7 * w, 1.0 - w, shelf(t)


def far_profile(t, zn, d, lip, roof, ledge):
    """The far wall's profile at t, as (o, z, zone) from below the bank to its top: the face below, the
    notch's lip, floor (zn high, d deep), back and roof, the face above with a ledge, its brow."""
    lo = zw(t) + 0.45
    pts = [(0.7, zw(t) - 0.7, 'low')]
    for k, o in enumerate(LOW):
        f = k / (len(LOW) - 1)
        pts.append((o - (lip - 0.4) * smooth((f - 0.45) / 0.55), lerp(lo - 0.1, zn - 0.5, f), 'low'))
    pts += [(-lip + 0.05, zn - 0.4, 'lip'), (-lip, zn - 0.12, 'lip')]
    pts += [(lerp(-lip + 0.04, d, k / 4), zn, 'floor') for k in range(5)]
    pts += [(d + 0.15, zn + 1.1, 'back'), (d - 0.05, zn + 2.4, 'back')]
    pts += [(d - 0.8 * roof, zn + 3.3, 'roof'), (lerp(d - 0.1, -0.15, roof), zn + 3.8, 'roof'), (lerp(d - 0.2, -0.7, roof), zn + 4.35, 'roof')]
    za, zb = zn + 4.35, top(t, 0.0) - 0.2
    for k in range(1, UPPER + 1):
        f = k / UPPER
        z = lerp(za, zb, f)
        o = -0.45 - 0.6 * f + d * (1.0 - roof) * (1.0 - smooth((z - za) / 3.0))
        if k > 5:
            o += ledge
        pts.append((o, z, 'brow' if k == UPPER else 'up'))
        if k == 5:
            pts.append((o + ledge, z + 0.06, 'ledge'))
    return pts


def carve(t, o, z, zone):
    """Its relief: water-polished curves below, flutes, bulges and recesses above."""
    if zone == 'low':
        return o + 0.3 * nz(t * 0.3, z * 0.6, 1.0) + 0.12 * nz(t * 1.0, z * 1.3, 2.0), z + 0.08 * nz(t * 0.5, z * 0.5, 3.0)
    if zone == 'lip':
        return o + 0.12 * nz(t * 0.6, 0.0, 4.0), z
    if zone == 'back':
        return o + 0.12 * nz(t * 0.5, z * 0.5, 5.0), z
    if zone == 'roof':
        return o + 0.25 * nz(t * 0.4, z * 0.3, 6.0), z + 0.06 * nz(t * 0.8, z, 6.5)
    if zone in ('up', 'ledge', 'brow'):
        broad = 0.75 * nz(t * 0.12, z * 0.12, 9.0)
        if zone == 'ledge':
            return o + broad, z + 0.12 * nz(t * 0.4, z * 0.2, 10.0)
        flute = 0.28 * math.sin(2 * math.pi * t / 1.6 + 1.8 * nz(t * 0.2, z * 0.08, 7.0)) * (0.6 + 0.4 * nz(t * 0.3, 0.0, 8.0))
        return o + broad + flute, z + (0.12 * nz(t * 0.4, z * 0.2, 10.0) if zone == 'up' else -0.05)
    return o, z


def column(t, spec):
    zn, d, lip, roof, ledge = spec(t)
    out = [(*carve(t, o, z, zone), zone) for o, z, zone in far_profile(t, zn, d, lip, roof, ledge)]
    o_brow = out[-1][0]
    out += [(o, top(t, o) + 0.03, 'cap') for o in (o_brow + 0.35, 1.3, 2.6, 3.9, BACK)]
    base, lo, hi = sf(t), zw(t) - 0.7, top(t, 0.0)
    pts = []
    for o, z, zone in out:                                             # the face squeezed down where the rim brings the ground down, its top following it
        x, y = at(t, base + o)
        cap = floor_cap(x, y, t)
        pts.append((x, y, min(z, cap + 0.03) if zone == 'cap' else lo + (z - lo) * min(1.0, (cap - lo) / (hi - lo)), zone))
    return pts


FACES = {}                                                             # the carved faces' points, for the plants clinging to them


def reach_of(t0, step, spec):
    """The columns' t from t0 towards the rim, stopping short of it, where the plain wall takes over."""
    ts, t = [], t0
    while max(PL.r(x, y) for x, y, _, _ in column(t, spec)) < PL.reach - 1.6:
        ts.append(t)
        t += step
    return ts


def curtain(name, ts, spec, floor_mat):
    """The far wall's carved face along ts, from the side gorge towards the rim, closed at both ends."""
    cols = [column(t, spec) for t in ts]
    FACES[name] = cols
    bm = bmesh.new()
    V = [[bm.verts.new(PL.p(x, y, z)) for x, y, z, _ in col] for col in cols]
    zones = [zone for _, _, _, zone in cols[0]]
    for i, (A, B) in enumerate(zip(V, V[1:])):
        _, deep, _, _, ledge = spec((ts[i] + ts[i + 1]) / 2)
        for j in range(len(A) - 1):
            f = bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
            pair = (zones[j], zones[j + 1])
            if pair == ('floor', 'floor') and deep > 0.5:              # the road, the terrace
                f.material_index = 1
            elif pair == ('cap', 'cap'):
                f.material_index = 2
            elif pair[1] == 'ledge' and ledge > 0.3:
                f.material_index = 3
            else:
                f.material_index = 0
    for ring, col in ((V[0], cols[0]), (V[-1], cols[-1])):
        x, y = col[-1][0], col[-1][1]
        foot = bm.verts.new(PL.p(x, y, zw(frame(x, y)[0]) - 0.7))
        end = bm.faces.new(ring + [foot])
        end.material_index = 0
        bmesh.ops.triangulate(bm, faces=[end])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(math.pi) > math.radians(50.0):
            e.smooth = False
    multi(name, bm, [M['tkMarble'], floor_mat, M['tkTop'], M['tkMoss']], smooth=True)


TS_LEFT, TS_RIGHT = reach_of(SG1, DT, left_spec), reach_of(SG0, -DT, right_spec)
T_ENDS = (TS_RIGHT[-1], TS_LEFT[-1])
T_LEFT = TS_LEFT[-1]
ground_tile(lambda x, y: g(x / S, y / S) * S, [M[n] for n in MATS], pick, rings=320, segs=940, side=rim_side, side_rows=24)
K = Kit(PL)
curtain('farWallLeft', TS_LEFT, left_spec, M['tkRoad'])
curtain('farWallRight', TS_RIGHT, right_spec, M['tkPave'])


def surface(x, y):
    """The ground's height, the carved wall's top included."""
    t, s = frame(x, y)
    o = s - sf(t)
    if 0.0 <= o < BACK and not SG0 < t < SG1 and T_ENDS[0] <= t <= T_ENDS[1]:
        return min(top(t, o), floor_cap(x, y, t))
    return g(x, y)


# ------------------------------------------------------------------ the road's parapet, the footbridge over the fall, the steps and terrace
def parapet(t0, t1, o, z_of, h=0.75):
    n = max(1, int(abs(t1 - t0) / 0.6))
    for k in range(n):
        ta, tb = t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n
        a, b = at(ta, sf(ta) + o), at(tb, sf(tb) + o)
        zb = z_of((ta + tb) / 2)
        K.turned_box('concrete', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.hypot(b[0] - a[0], b[1] - a[1]) + 0.04, 0.22, zb - 0.05, zb + h,
                     math.atan2(b[1] - a[1], b[0] - a[0]))


parapet(SG1, T_LEFT - 0.6, -0.17, lambda t: ZR)
parapet(SG0, -17.6, -1.8, lambda t: right_spec(t)[0])
P1, P2 = at(SG1 + 0.4, sf(SG1 + 0.4) + 1.2), at(SG0 - 0.4, sf(SG0 - 0.4) + 1.2)
LF = math.hypot(P2[0] - P1[0], P2[1] - P1[1])
AF = math.atan2(P2[1] - P1[1], P2[0] - P1[0])
MX, MY = (P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2
K.turned_box('concrete', MX, MY, LF, 1.9, ZR - 0.55, ZR + 0.03, AF)
for side in (-0.85, 0.85):
    K.turned_box('concrete', MX - math.sin(AF) * side, MY + math.cos(AF) * side, LF, 0.2, ZR, ZR + 0.8, AF)
for k in range(8):                                                     # the steps up to the terrace
    tm = -10.8 - 0.25 * (k + 0.5)
    cx, cy = at(tm, sf(tm) + 0.35)
    K.turned_box('step', cx, cy, 0.27, 3.7, ZR + 0.2 * k - 0.3, ZR + 0.2 * (k + 1), math.atan2(TY, TX))

# ------------------------------------------------------------------ the Eternal Spring Shrine on its terrace, facing the gorge
before = set(bpy.data.objects)
SX, SY = at(-15.3, sf(-15.3) + 0.9)
KS = Kit(PL)
KS.box('plinth', SX - 1.8, SY - 1.8, SX + 1.8, SY + 1.8, ZL - 0.3, ZL + 0.3)
KS.box('wall', SX - 1.38, SY - 1.38, SX + 1.38, SY + 1.38, ZL + 0.3, ZL + 2.7)
for k in range(3):                                                     # doors across its front
    KS.box('door', SX - 1.44, SY - 0.85 + 0.85 * k - 0.26, SX - 1.38, SY - 0.85 + 0.85 * k + 0.26, ZL + 0.3, ZL + 2.0)
for px, py in [(px, py) for px in (-1.6, -0.53, 0.53, 1.6) for py in (-1.6, 1.6)] + [(px, py) for px in (-1.6, 1.6) for py in (-0.53, 0.53)]:
    KS.box('pillar', SX + px - 0.11, SY + py - 0.11, SX + px + 0.11, SY + py + 0.11, ZL + 0.3, ZL + 2.8)
KS.box('trim', SX - 1.72, SY - 1.72, SX + 1.72, SY + 1.72, ZL + 2.7, ZL + 2.92)
KS.build({'plinth': M['tkConcrete'], 'wall': M['tkWall'], 'door': M['tkDoor'], 'pillar': M['tkPillar'], 'trim': M['tkTrim']}, name='shrine')
KS.east_roof('shrineRoof', M['tkRoof'], SX, SY, ZL + 2.92, 4.4, 4.4, 0.0, 1.7, 0.45, ridge_h=0.25, roll_r=0.05, roll_step=0.4)
TURN = Matrix.Translation(PL.p(SX, SY, 0.0)) @ Matrix.Rotation(math.radians(8.0), 4, 'Z') @ Matrix.Translation(-PL.p(SX, SY, 0.0))
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = TURN @ ob.matrix_world

# ------------------------------------------------------------------ the suspension footbridge high across the side gorge
OB = 6.0                                                               # how far back from the far wall's foot it crosses
RB, LB_ = sides(OB)
A = (*at(RB - 1.8, sf(RB - 1.8) + OB), top(RB - 1.8, OB) + 0.35)
B = (*at(LB_ + 1.8, sf(LB_ + 1.8) + OB), top(LB_ + 1.8, OB) + 0.35)
LB = math.hypot(B[0] - A[0], B[1] - A[1])
UX, UY = (B[0] - A[0]) / LB, (B[1] - A[1]) / LB
ANG = math.atan2(UY, UX)
n = int(LB / 0.35)
for k in range(n):                                                     # the deck's planks
    q = (k + 0.5) / n
    K.turned_box('deck', A[0] + (B[0] - A[0]) * q, A[1] + (B[1] - A[1]) * q, LB / n - 0.05, 1.3, A[2] + (B[2] - A[2]) * q - 0.08,
                 A[2] + (B[2] - A[2]) * q, ANG)
TOWER = 2.4
for end in (A, B):                                                     # the towers: two posts and a beam at each end, on a concrete footing
    K.turned_box('concrete', end[0], end[1], 1.2, 2.4, surface(end[0], end[1]) - 0.3, end[2] - 0.08, ANG)
    for side in (-0.85, 0.85):
        K.turned_box('steel', end[0] - UY * side, end[1] + UX * side, 0.22, 0.22, end[2] - 0.4, end[2] + TOWER, ANG)
    K.turned_box('steel', end[0], end[1], 0.22, 1.92, end[2] + TOWER - 0.25, end[2] + TOWER, ANG)
for side in (-0.85, 0.85):
    cable, rail = [], []
    for k in range(21):
        q = k / 20
        x, y = A[0] + (B[0] - A[0]) * q - UY * side, A[1] + (B[1] - A[1]) * q + UX * side
        deck = A[2] + (B[2] - A[2]) * q
        zc = deck + TOWER - 0.1 - 1.4 * 4 * q * (1 - q)
        cable.append(PL.p(x, y, zc))
        rail.append(PL.p(x, y, deck + 1.0))
        if 0 < k < 20:
            tube(f'hanger{side:+.0f}{k}', M['tkSteel'], [PL.p(x, y, deck - 0.05), PL.p(x, y, zc)], 0.025 * S)
    tube(f'mainCable{side:+.0f}', M['tkSteel'], cable, 0.06 * S)
    tube(f'handCable{side:+.0f}', M['tkSteel'], rail, 0.035 * S)
    for end, sign in ((A, -1.0), (B, 1.0)):                            # the backstays down to their anchors
        bx, by = end[0] + sign * UX * 2.4 - UY * side, end[1] + sign * UY * 2.4 + UX * side
        tube(f'backstay{side:+.0f}{sign:+.0f}', M['tkSteel'], [cable[0] if sign < 0 else cable[-1], PL.p(bx, by, surface(bx, by))], 0.05 * S)

# ------------------------------------------------------------------ polished boulders, and the foam heaped round them
STONES = bmesh.new()
FOAM = []


def boulder(t, s, r, z):
    x, y = at(t, s)
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=1.0)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    for v in tmp.verts:
        d = v.co.normalized()
        p = d * (1.0 + 0.16 * noise.noise(d * 1.1 + off) + 0.04 * noise.noise(d * 3.0 + off))
        p.z = max(p.z, -0.5)
        v.co = p
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, z + 0.3 * r)) @ Matrix.Rotation(rng.uniform(0, math.pi), 4, 'Z')
                        @ Matrix.Diagonal((r * S, r * 0.8 * S, r * 0.65 * S, 1.0)), verts=tmp.verts)
    me = bpy.data.meshes.new('stoneTmp')
    tmp.to_mesh(me)
    tmp.free()
    STONES.from_mesh(me)
    bpy.data.meshes.remove(me)


def foam(t, s, r, z, squat=0.5):
    if PL.r(*at(t, s)) < PL.reach - 0.6:
        FOAM.append((PL.p(*at(t, s), z), r * S, squat))


for t, s, r in IN_RIVER:
    boulder(t, s, r, zw(t) - 0.3 * r)
    for _ in range(28):                                                # a frothy collar round its upstream face and sides
        a = rng.uniform(-2.1, 2.1)
        d = r * rng.uniform(0.8, 1.1) + rng.uniform(0.0, 0.3)
        foam(t + math.cos(a) * d, s + math.sin(a) * d * 0.82, rng.uniform(0.1, 0.26), zw(t) + 0.12 * max(0.0, math.cos(a)) + rng.uniform(-0.04, 0.06), 0.4)
    for _ in range(44):                                                # and a wake widening and thinning downstream
        u = 4.2 * rng.random() ** 1.6
        v = rng.uniform(-1.0, 1.0) * (0.55 * r + 0.22 * u)
        foam(t - 0.6 * r - u, s + v, rng.uniform(0.07, 0.2) * (1.0 - u / 5.5), zw(t) + wave(t - 0.6 * r - u, s + v) - 0.02, 0.35)
for t, s, r in ON_BANK:
    boulder(t, s, r, g(*at(t, s)) - 0.2)
OUTCROPS = []
CRAGS = bmesh.new()


def outcrop(x, y, r):
    """A weathered marble crag breaking through the forest floor: broad, low and knobbly."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=1.0)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50)))
    for v in tmp.verts:
        d = v.co.normalized()
        p = d * (1.0 + 0.3 * noise.noise(d * 1.3 + off) + 0.1 * noise.noise(d * 3.5 + off))
        p.z = max(p.z, -0.4)
        v.co = p
    bmesh.ops.transform(tmp, matrix=Matrix.Translation(PL.p(x, y, g(x, y) - 0.25 * r)) @ Matrix.Rotation(rng.uniform(0, math.pi), 4, 'Z')
                        @ Matrix.Diagonal((r * S, r * 0.75 * S, r * 0.55 * S, 1.0)), verts=tmp.verts)
    me = bpy.data.meshes.new('cragTmp')
    tmp.to_mesh(me)
    tmp.free()
    CRAGS.from_mesh(me)
    bpy.data.meshes.remove(me)


for _ in range(3000):                                                  # marble outcrops breaking through the forest on the slopes to the rim
    if len(OUTCROPS) >= 9:
        break
    x, y = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 0.0)
    t, s = frame(x, y)
    r = rng.uniform(1.0, 1.8)
    if cell(t, s)[1] != 'slope' or PL.r(x, y) + 1.4 * r > PL.reach - 0.2 or any(math.hypot(x - ox, y - oy) < 4.0 for ox, oy, _ in OUTCROPS):
        continue
    OUTCROPS.append((x, y, r))
    outcrop(x, y, r)
finish('crags', CRAGS, M['tkMarble'], smooth_all=True)
for _ in range(26):                                                    # the pool's foam under the cascade
    t = -5.2 + rng.uniform(-1.6, 1.6)
    o = rng.uniform(-1.6, -0.5) - 0.3 * abs(t + 5.2)
    foam(t, sf(t) + o, rng.uniform(0.2, 0.42), zw(t) + 0.08, 0.55)
for j in range(4):                                                     # at the foot of each of the cascade's steps
    o = -0.6 + 0.9 * (j + 1) - 0.32
    for _ in range(7):
        t = stream_mid(o) + rng.uniform(-1.0, 1.0)
        foam(t, sf(t) + o - rng.uniform(0.0, 0.3), rng.uniform(0.12, 0.24), cascade(t, o)[0] + 0.03, 0.55)
for k in range(1, 5):                                                  # and up the side gorge
    for _ in range(3):
        o = 3.0 + 1.6 * k - rng.uniform(0.0, 0.25)
        mid = stream_mid(o)
        foam(mid + rng.uniform(-0.3, 0.3), sf(mid) + o, rng.uniform(0.15, 0.25), gorge_floor(mid, o)[0] + 0.04, 0.6)
finish('boulders', STONES, M['tkBoulder'], smooth_all=True)
blob_cloud('foam', M['tkFoam'], FOAM, subdivisions=2)

# ------------------------------------------------------------------ subtropical trees and shrubs clinging to the rims and the walls
ROUND = {}
TREES = [(A[0], A[1], 2.0), (B[0], B[1], 2.0)]
LEAVES = ('leafA', 'leafD', 'leafB', 'leafC', 'leafE')


def round_blob(role, x, y, z, r, squat=1.0):
    ROUND.setdefault(role, []).append((PL.p(x, y, z), r * S, squat))


def tree(x, y, h, role, lean):
    """A small broad tree: a short trunk, leaning out where it clings to a rim, under a flattish crown
    of smooth clusters."""
    z0 = surface(x, y)
    r = 0.42 * h
    tx, ty = x + lean[0] * h * 0.35, y + lean[1] * h * 0.35
    tube(f'trunk{len(TREES)}', M['tkBark'], [PL.p(x, y, z0 - 0.2), PL.p(x + lean[0] * h * 0.12, y + lean[1] * h * 0.12, z0 + h * 0.35),
                                            PL.p(tx, ty, z0 + h * 0.62)], 0.045 * h * S).data.use_fill_caps = True
    round_blob(role, tx, ty, z0 + h * 0.74, r * 0.6, 0.6)
    for j in range(5):
        a = 2 * math.pi * j / 5 + rng.uniform(0.0, 0.6)
        round_blob(role, tx + r * 0.6 * math.cos(a), ty + r * 0.6 * math.sin(a), z0 + h * rng.uniform(0.62, 0.72), r * rng.uniform(0.4, 0.5), 0.62)
    round_blob(role, tx + rng.uniform(-0.2, 0.2) * r, ty + rng.uniform(-0.2, 0.2) * r, z0 + h * 0.86, r * 0.42, 0.7)


def plant(count, sample, heights):
    placed = 0
    for _ in range(4000):
        if placed >= count:
            break
        spot = sample()
        if spot is None:
            continue
        x, y, lean = spot
        h = rng.uniform(*heights)
        r = 0.42 * h
        if PL.r(x, y) + r > PL.reach - 0.4 or any(math.hypot(x - tx, y - ty) < 0.75 * (r + tr) for tx, ty, tr in TREES + OUTCROPS):
            continue
        tree(x, y, h, rng.choice(LEAVES), lean)
        TREES.append((x, y, r))
        placed += 1


def far_spot(o0, o1, lean):
    t, o = rng.uniform(-31.0, 31.0), rng.uniform(o0, o1)
    r_, l_ = sides(o)
    if r_ - 1.5 < t < l_ + 1.5 or (SG0 - 3.5 < t < SG1 + 3.5 and o < 10.0):
        return None
    return (*at(t, sf(t) + o), (-NX * lean, -NY * lean))


def near_spot(e0, e1, kinds, lean):
    t, e = rng.uniform(-31.0, 31.0), rng.uniform(e0, e1)
    s = sn(t) - e
    if cell(t, s)[1] not in kinds or lr_edge(s, e) - 1.2 <= t <= ul_edge(s, e) + 1.2:
        return None
    return (*at(t, s), (NX * lean, NY * lean))


plant(8, lambda: far_spot(0.6, 2.5, 0.5), (3.4, 4.6))                  # taller trees standing out of the canopy on the far rim, leaning out
plant(4, lambda: near_spot(0.9, 6.0, ('top', 'moss', 'slope'), 0.4), (3.0, 4.0))   # and on the near wall's ends
for name, cols in FACES.items():                                       # shrubs in the face's joints and on its ledges
    zones = [zone for _, _, _, zone in cols[0]]
    faces = [j for j, zone in enumerate(zones) if zone in ('up', 'low') and j > 3]
    for _ in range(11 if name == 'farWallLeft' else 8):
        col = rng.choice(cols[2:-2])
        x, y, z, _ = col[rng.choice(faces)]
        for _ in range(rng.randint(2, 3)):
            round_blob('shrub', x - NX * 0.1 + rng.uniform(-0.35, 0.35), y - NY * 0.1 + rng.uniform(-0.35, 0.35), z + rng.uniform(-0.3, 0.3), rng.uniform(0.18, 0.34), 0.75)
    j = zones.index('ledge')
    for col in cols[2:-2:5]:
        if frame(col[j][0], col[j][1])[1] - frame(col[j - 1][0], col[j - 1][1])[1] > 0.45:
            x, y, z, _ = col[j]
            round_blob('shrub', x - NX * 0.2, y - NY * 0.2, z + 0.15, rng.uniform(0.35, 0.55), 0.75)
VINES = ('shrub', 'leafC', 'leafE', 'leafB')
for name, cols in FACES.items():                                       # creepers hanging in ragged curtains from the brow down the upper face
    zones = [zone for _, _, _, zone in cols[0]]
    ups = [j for j, zone in enumerate(zones) if zone in ('up', 'brow')]
    for _ in range(14 if name == 'farWallLeft' else 8):
        c0 = rng.randrange(3, len(cols) - 14)
        role = rng.choice(VINES)
        for strand in range(rng.randint(2, 4)):
            col = cols[c0 + 3 * strand + rng.randint(0, 1)]
            if col[ups[-1]][2] < H - 3.0:                               # not where the wall is brought down at the rim
                break
            size = rng.uniform(0.26, 0.36)
            for k in range(rng.randint(2, 7)):
                x, y, z, _ = col[ups[-1 - k]]
                if z < 14.5 and -18.0 < frame(x, y)[0] < -12.5:         # clear of the shrine's roof
                    break
                round_blob(role, x - NX * 0.1 + rng.uniform(-0.15, 0.15), y - NY * 0.1 + rng.uniform(-0.15, 0.15), z + rng.uniform(-0.15, 0.15),
                           size * (1.0 - 0.07 * k) * rng.uniform(0.85, 1.15), 2.1)


def crown_room(x, y):
    """How big a crown may grow here (its radius), or 0 where none does: none by the bridge, in the
    side gorge or on bare rock; smaller on the near side towards the gorge, so the river shows over them."""
    t, s = frame(x, y)
    kind = cell(t, s)[1]
    if any(math.hypot(x - ex, y - ey) < 3.0 for ex, ey in ((A[0], A[1]), (B[0], B[1]))):
        return 0.0
    if s > sc(t):
        o = s - sf(t)
        r_, l_ = sides(o)
        if kind not in ('top', 'moss', 'hidden', 'slope') or o < 0.2 or r_ - 1.2 < t < l_ + 1.2 or (SG0 - 1.2 < t < SG1 + 1.2 and o < 5.0):
            return 0.0
        return 2.3
    e = sn(t) - s
    if kind not in ('top', 'moss', 'slope') or t < lr_edge(s, e) + 1.5:
        return 0.0
    if t > ul_edge(s, e):
        return min(2.2, 0.9 + 0.35 * e)
    return min(2.2, ((e + 1.0) / 1.45 - 3.0) / 1.1)


def crown(x, y, rc):
    """A broadleaf crown of smooth clusters; neighbours of one kind grow in patches."""
    v = nz(x * 0.07, y * 0.07, 50.0) + rng.uniform(-0.45, 0.45)
    role = LEAVES[min(4, max(0, int((v + 0.7) / 1.4 * 5)))]
    z0 = surface(x, y)
    round_blob(role, x, y, z0 + 0.42 * rc, 0.78 * rc, 0.72)              # sunk a little, so no dark crease under it
    for _ in range(rng.randint(2, 4)):
        a = rng.uniform(0.0, 2 * math.pi)
        bx, by = x + 0.55 * rc * math.cos(a), y + 0.55 * rc * math.sin(a)
        round_blob(role, bx, by, max(z0 - 0.4 * rc, surface(bx, by)) + 0.3 * rc, rng.uniform(0.5, 0.62) * rc, 0.7)


def grow(x, y):
    rc = min(crown_room(x, y), rng.uniform(1.4, 2.2), (PL.reach - 0.15 - PL.r(x, y)) / 1.25)   # smaller towards the rim
    if rc >= 0.6 and all(math.hypot(x - tx, y - ty) >= tr + 0.6 for tx, ty, tr in TREES) and all(math.hypot(x - ox, y - oy) >= 0.6 * cr + 0.6 for ox, oy, cr in OUTCROPS):
        crown(x, y, rc)


STEP = 2.2
for i in range(-16, 17):                                               # the dense subtropical canopy over the tops and slopes
    for j in range(-16, 17):
        grow((i + rng.uniform(-0.35, 0.35)) * STEP, (j + rng.uniform(-0.35, 0.35)) * STEP)
        x, y = (i + 0.5 + rng.uniform(-0.3, 0.3)) * STEP, (j + 0.5 + rng.uniform(-0.3, 0.3)) * STEP
        if rim_cap(x, y) < 18.5:                                       # twice as thick on the slopes facing the camera
            grow(x, y)
shrubs = 0
for _ in range(6000):                                                  # on the near lips, the slabs, the dome's hollows and in the side gorge
    if shrubs >= 70:
        break
    x, y = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
    t, s = frame(x, y)
    o, e = s - sf(t), sn(t) - s
    r = rng.uniform(0.35, 0.7)
    kind = cell(t, s)[1]
    near_lip = 0.5 < e < 2.5 and (t > ul_edge(s, e) or t < lr_edge(s, e))
    gorge = s > sc(t) and o > 3.0 and sides(o)[0] < t < sides(o)[1]
    ok = near_lip or kind == 'moss' and (gorge or s < sc(t) and crown_room(x, y) < 0.6) or kind == 'slab' and 1.2 < e < 2.0 and rng.random() < 0.3
    if not ok or PL.r(x, y) + r > PL.reach - 0.4 or any(math.hypot(x - tx, y - ty) < tr for tx, ty, tr in TREES):
        continue
    shrubs += 1
    round_blob('shrub', x, y, surface(x, y) + r * 0.3, r, 0.7)
for ox in (0.5, 2.5, 4.0):                                             # a few on the side gorge's cap walls
    for t_wall, sign in ((SG1, -1.0), (SG0, 1.0)):
        z = rng.uniform(ZF + 1.5, H - 3.0)
        x, y = at(t_wall + sign * 0.15, sf(t_wall) + ox)
        round_blob('shrub', x, y, z, rng.uniform(0.3, 0.45), 0.75)

# ------------------------------------------------------------------ visitors in helmets: along the road, over the fall, at the shrine, on the bridge
SPOTS = [(*at(t, sf(t) + 1.0 + 0.9 * (k % 2)), ZR) for k, t in enumerate((0.8, 4.6, 8.8, 13.2, 17.6))]
SPOTS += [(P1[0] + (P2[0] - P1[0]) * 0.45, P1[1] + (P2[1] - P1[1]) * 0.45, ZR + 0.03)]
SPOTS += [(*at(-11.925, sf(-11.925) + 0.9), ZR + 1.0), (*at(-13.0, sf(-13.0) - 1.2), ZL), (*at(-17.3, sf(-17.3) - 1.0), ZL)]
SPOTS += [(A[0] + (B[0] - A[0]) * q, A[1] + (B[1] - A[1]) * q, A[2] + (B[2] - A[2]) * q) for q in (0.35, 0.7)]
K.people(SPOTS, PL.people_scale(1.0), seed=1914)
K.build({'deck': M['tkDeck'], 'concrete': M['tkConcrete'], 'steel': M['tkSteel'], 'step': M['tkPave']})
for k, ob in enumerate([o for o in bpy.data.objects if o.name.startswith('person') and o.name.endswith('hair')]):
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    cx, cy = sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts)
    z0 = min(p.z for p in pts)
    hr = (max(p.x for p in pts) - min(p.x for p in pts)) / 2
    lathe(f'helmet{k}', M['tkHelmY'] if k % 3 else M['tkHelmW'], [(1.3 * hr, -0.25 * hr), (1.28 * hr, 0.25 * hr), (1.05 * hr, 0.75 * hr), (0.6 * hr, 1.1 * hr), (0.0, 1.22 * hr)],
          (cx, cy, z0), segs=14, smooth=True)
ROUND_MATS = {'leafA': M['tkLeafA'], 'leafB': M['tkLeafB'], 'leafC': M['tkLeafC'], 'leafD': M['tkLeafD'], 'leafE': M['tkLeafE'], 'shrub': M['tkShrub']}
for role, blobs in ROUND.items():
    blob_cloud(f'tk{role}Round', ROUND_MATS[role], blobs, subdivisions=3)
render('taroko')
