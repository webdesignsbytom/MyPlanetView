# Zhangjiajie: Bailong Elevator’s exposed triple lift shaft beside a compact quartz-sandstone pillar cliff, with dark vertical cleavage grooves, vegetated ledges and the elevated summit bridge.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
setup(top='grass')
# Local preview/render only: the repository normally retains its HQ denoiser.
if os.environ.get('MPV_LOCAL_NO_DENOISE') == '1':
    bpy.context.scene.cycles.use_denoising = False
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 48)
    bpy.context.scene.render.threads_mode = 'FIXED'
    bpy.context.scene.render.threads = int(os.environ.get('MPV_RENDER_THREADS', '4'))
S = 0.015
PL = Plan(S, (0, 0))
K = Kit(PL)
def roles(extra):
    result={key:M[mat] for key,mat in {'stone':'limestone','trim':'whiteStone','shade':'travertineDark','roof':'slate','glass':'window','door':'door','dark':'shadow','iron':'iron','gold':'gold','white':'white','wood':'wood','palm':'leaf','lampGlass':'white','bronze':'bronze'}.items()}
    result.update(extra)
    return result


def ground(name,mat,poly,level=.025):
    return slab(name,mat,[PL.xy(x,y) for x,y in poly],G-.003,G+level*S,margin=.006,ground=False)


def ground_all(mat):
    bpy.data.objects['turf'].data.materials[0]=mat


def leafy_tree(name,x,y,h,r,z=0,seed=1,kind='leaf'):
    # Branched trunk, broad many-lobed crown, all blobs subdivision 3.
    rng=random.Random(seed)
    p=PL.p(x,y,z)
    tube(name+' trunk',M['trunk'],[p,PL.p(x+.07*h,y,z+h*.43),PL.p(x+.025*h,y+.06*h,z+h*.76)],h*.032*S,2)
    groups=[[],[],[]]
    for j in range(7):
        a=j*math.tau/7+rng.uniform(-.18,.18);d=r*rng.uniform(.40,.70)
        cx=x+d*math.cos(a);cy=y+d*math.sin(a);cz=z+h*rng.uniform(.65,.85)
        tube(name+' branch',M['trunk'],[PL.p(x+.07*h,y,z+h*.40),PL.p(cx*.5+x*.5,cy*.5+y*.5,z+h*.61),PL.p(cx,cy,cz)],h*.014*S,1)
        for k in range(10):
            b=rng.uniform(0,math.tau);dr=r*rng.uniform(.04,.32)
            groups[(j+k)%3].append((PL.p(cx+dr*math.cos(b),cy+dr*math.sin(b),cz+r*rng.uniform(-.15,.25)),r*rng.uniform(.19,.30)*S,rng.uniform(.79,1.13)))
    for j in range(10):
        a=rng.uniform(0,math.tau);d=rng.uniform(0,r*.3)
        groups[j%3].append((PL.p(x+d*math.cos(a),y+d*math.sin(a),z+h+rng.uniform(-.15,.12)*r),r*rng.uniform(.22,.31)*S,.85))
    for i,cl in enumerate(groups):
        key=kind if i==0 else ('leafDark' if i==1 else 'leafLight')
        blob_cloud(name+' foliage '+str(i),M.get(key,M['leaf']),cl,subdivisions=3)


def palm(name,x,y,h,r,z=0,seed=1):
    # Ringed tapered leaning trunk, curved feather fronds and narrow leaflets.
    rng=random.Random(seed)
    def pt(t):return PL.p(x+h*.10*t*t,y+h*.045*t,z+h*t)
    tube(name+' trunk',M['trunk'],[pt(j/16) for j in range(17)],h*.035*S,3)
    for j in range(1,max(10,int(h/.27))):
        t=j/max(10,int(h/.27));c=pt(t)
        cylinder(name+' trunk ring',M['trunk'],h*.038*S*(1-.20*t),h*.015*S,c,segs=20)
    top=pt(1)
    colors=[bmesh.new(),bmesh.new(),bmesh.new()]
    for j in range(11):
        a=j*math.tau/11+rng.uniform(-.14,.14);length=r*rng.uniform(.78,1.12)
        ux,uy=math.cos(a),math.sin(a);vx,vy=-uy,ux
        def rachis(t):
            return top+Vector((ux*length*t*S,uy*length*t*S,(r*(.40*math.sin(math.pi*t)-.43*t*t)+r*.035*(j%3))*S))
        tube(name+' curved frond stem',M['leafDark'],[rachis(i/18) for i in range(19)],r*.014*S,1)
        for k in range(2,17):
            t=k/18;c=rachis(t)
            L=length*.26*math.sin(math.pi*t)**.7
            for sg in (-1,1):
                # A curved leaflet, central ridge and tapered tip.
                b=colors[(j+k)%3]
                tip=c+Vector(((ux*.22+vx*sg)*L*S,(uy*.22+vy*sg)*L*S,-L*.38*S))
                mid=c+(tip-c)*.52+Vector((0,0,L*.13*S));wd=L*.12*S
                left=mid+Vector((ux*wd,uy*wd,0));right=mid-Vector((ux*wd,uy*wd,0))
                v=[b.verts.new(q) for q in (c,left,mid,right,tip)]
                b.faces.new((v[0],v[1],v[2]));b.faces.new((v[1],v[4],v[2]));b.faces.new((v[0],v[2],v[3]));b.faces.new((v[2],v[4],v[3]))
    for i,bm in enumerate(colors):
        ob=finish(name+' compound fronds',bm,M[('leaf','leafDark','leafLight')[i]],smooth_all=True)
        sol=ob.modifiers.new('Leaf thickness','SOLIDIFY');sol.thickness=.0009


def rotate_and_render(name,turn=0):
    if turn:
        mat=Matrix.Rotation(math.radians(turn),4,'Z')
        for ob in bpy.context.scene.objects:
            if ob.type in ('MESH','CURVE','FONT') and ob.name not in ('plinth','turf'):
                ob.matrix_world=mat@ob.matrix_world
    render(name)


M['ground2']=material('Deep forest-floor meadow','#749c50',.88,vary='#91b35b',vary_scale=9,bump=.29,bump_scale=210)
ground_all(M['ground2'])
def add_strata(mat,scale,distortion,factor,colors):
    nt=mat.node_tree;n,l=nt.nodes,nt.links
    bsdf=n['Principled BSDF'];source=bsdf.inputs['Base Color'].links[0].from_socket
    coord=next(q for q in n if q.bl_idname=='ShaderNodeTexCoord')
    wave=n.new('ShaderNodeTexWave');wave.wave_type='BANDS';wave.bands_direction='Z'
    wave.inputs['Scale'].default_value=scale;wave.inputs['Distortion'].default_value=distortion;wave.inputs['Detail'].default_value=4
    l.new(coord.outputs['Object'],wave.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=lin(colors[0]);ramp.color_ramp.elements[1].color=lin(colors[1])
    l.new(wave.outputs['Fac'],ramp.inputs['Fac'])
    mix=n.new('ShaderNodeMixRGB');mix.inputs[0].default_value=factor;l.new(source,mix.inputs[1]);l.new(ramp.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],bsdf.inputs['Base Color'])
M['cliff']=material('Weathered quartz sandstone','#a3977d',.89,vary='#c3b59a',vary_scale=9,bump=.45,bump_scale=115)
M['rock2']=material('Grey brown sandstone ribs','#918777',.90,vary='#b9ab91',vary_scale=10,bump=.44,bump_scale=110)
for mat in (M['cliff'],M['rock2']):
    add_strata(mat,5.6,3.2,.20,('#988c76','#bdaf94'))
    nt=mat.node_tree;n,l=nt.nodes,nt.links;bsdf=n['Principled BSDF']
    coord=next(q for q in n if q.bl_idname=='ShaderNodeTexCoord')
    base=bsdf.inputs['Base Color'].links[0].from_socket
    stretch=n.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(5.5,5.5,.48);l.new(coord.outputs['Object'],stretch.inputs[0])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.75;noise.inputs['Detail'].default_value=4;l.new(stretch.outputs['Vector'],noise.inputs['Vector'])
    streak=n.new('ShaderNodeValToRGB');streak.color_ramp.elements[0].position=.36;streak.color_ramp.elements[0].color=lin('#454941');streak.color_ramp.elements[1].position=.60;streak.color_ramp.elements[1].color=lin('#cbbfa4');l.new(noise.outputs['Fac'],streak.inputs['Fac'])
    tint=n.new('ShaderNodeMixRGB');tint.inputs[0].default_value=.48;l.new(base,tint.inputs[1]);l.new(streak.outputs['Color'],tint.inputs[2]);l.new(tint.outputs[0],bsdf.inputs['Base Color'])
    cavity(mat,.065,.56)
M['steelG']=material('Painted pale sage-grey steel framing','#758a8d',.49,vary='#a6b0b1',vary_scale=15,metallic=.36)
M['trim2']=material('Pale painted station trim','#d6d8d0',.66,vary='#c2c7c0')
M['glassG']=material('Blue elevator glazing','#628fa6',.28,vary='#83b0c2',vary_scale=16,metallic=.17,coat=.38)
M['shaftGlass']=material('Deep blue-grey glazed shaft','#456779',.40,vary='#668592',vary_scale=15,metallic=.18,coat=.20)
M['path2']=material('Visitor paving','#b4b0a5',.84,vary='#c9c6b9',vary_scale=15,bump=.16,bump_scale=180)
M['leafLight']=material('Fresh forest foliage','#81ad58',.88,vary='#9fc873')
M['leaf']=material('Forest leaves','#5f963f',.86,vary='#78b34d')
M['leafDark']=material('Deep forest canopy','#386b38',.87,vary='#568e44')
# Five separate quartz sandstone towers. Squared fracture blocks, deep continuous
# vertical joints, interrupted horizontal bedding and projecting ledges.
def cliff(name,x,y,rx,ry,h,seed,mat):
    rr=random.Random(seed);N=64
    phases=[rr.uniform(0,math.tau) for _ in range(5)]
    joints=[(rr.randrange(3,61),rr.uniform(.16,.30)) for _ in range(7)]
    # irregular sediment bed heights and recesses, never evenly ribbed
    profile=[(0,1.06),(.024,1.01)];t=.035
    while t<.93:
        dt=rr.uniform(.043,.135)
        f=rr.uniform(.92,1.035)
        profile.extend([(t,f-.035),(t+.009,f+rr.uniform(.008,.026)),(min(.96,t+dt*.28),f),(min(.97,t+dt*.76),f-.028)])
        t+=dt
    profile.extend([(.968,.90),(.987,.84),(1,.68)])
    profile=sorted(set(profile))
    bm=bmesh.new();rings=[]
    for j,(t,f) in enumerate(profile):
        ring=[]
        for k in range(N):
            a=k*math.tau/N
            # squared cross-section with faceted joint faces
            cb=math.cos(a);sb=math.sin(a);square=(abs(cb)**4+abs(sb)**4)**-.25
            cut=0
            for jj,dep in joints:
                d=min(abs(k-jj),N-abs(k-jj))
                cut+=dep*math.exp(-d*d/.72)*(0.86+.14*math.sin(t*8+jj))
            wav=.055*math.sin(3*a+phases[0])+.045*math.sin(7*a+phases[1])+.020*math.sin(17*a+phases[2])
            rad=square*(f-cut+wav)*(1-.09*t)
            zz=h*t+min(1.5,h*.018)*math.sin(3*a+phases[3])*(.65+.35*math.sin(t*15))*(min(t*25,1))
            ring.append(bm.verts.new(PL.p(x+rx*rad*cb+1.35*math.sin(t*4+phases[0]),y+ry*rad*sb+1.1*math.sin(t*5+phases[1]),zz-.18)))
        rings.append(ring)
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for k in range(N):
            m=(k+1)%N;face=bm.faces.new((a[k],a[m],b[m],b[k]));face.smooth=False
    bm.faces.new(list(reversed(rings[0])));bm.faces.new(rings[-1])
    ob=finish(name,bm,mat,smooth_sides=False)
    # A local bevel softens only sharp erosion edges, not the pillar silhouette.
    mod=ob.modifiers.new('Weather-softened joint edges','BEVEL');mod.width=.0014;mod.segments=2;mod.limit_method='ANGLE'
    return ob
rocks=[]
for name,x,y,rx,ry,h,seed,mat in [
 ('Lift cliff quartz sandstone tower',0,7.5,22.0,21.7,130,11,M['cliff']),
 ('West slender sandstone spire',-47,-10,12.1,13.0,94,19,M['rock2']),
 ('Rear west high pinnacle',-48,44,12.0,13.5,148,23,M['cliff']),
 ('East separated tall tower',53,17,13.5,13.8,122,52,M['cliff'])]:
    rocks.append((cliff(name,x,y,rx,ry,h,seed,mat),x,y,rx,ry,h))
# The exposed lift structure hugs the cliff. The three tracks are glazed,
# with distinct front and rear members and diagonal steel cross bracing.
y=-24.4;xs=[-12.2,0,12.2];xframe=[-18.6,-6.1,6.1,18.6];front=y-5.6;back=y+5.5
# Deep glass backing, as well as individually modelled track bays.
for x in xs:
    K.box('shaft',x-5.88,back-1.4,x+5.88,back-.35,7.8,110.8)
    for z in range(11,111,5):
        K.box('steel',x-5.82,back-1.64,x+5.82,back-1.25,z-.36,z+.36)
# Single common mullion for each adjoining bay. Adjacent overlapping boxes would
# create coplanar exterior surfaces along the two shared vertical joints.
for x in xframe:
    K.box('steel',x-.53,back-1.60,x+.53,back-.14,8.0,111.25)
# Base station block and sheltered approach.
K.box('station',-23.0,-39.5,23.0,-10.0,-.10,7.8)
K.box('steel',-24.0,-40.3,24.0,-9.2,7.58,8.44)
K.box('trim',-23.09,-39.65,23.09,-37.9,.10,1.12)
for x in (-16.5,-8.3,0,8.3,16.5):
    K.window(x,-39.5,1.4,6.15,4.70,0,-1,frame='steel',glass='glass',depth=.65,sill=False,bars=True)
# Canopy and pillars at the entry.
K.box('trim',-23.2,-44.6,23.2,-39.22,6.57,7.12)
for x in (-20.8,-7.0,7.0,20.8):
    K.box('steel',x-.44,-44.0,x+.44,-43.15,.0,6.61)
# Tall steel derrick.
for x in xframe:
    for yy in (front,back):
        K.box('steel',x-.61,yy-.71,x+.61,yy+.71,7.9,112.4)
for z in range(12,111,7):
    for yy in (front,back):
        K.box('steel',-19.0,yy-.48,19.0,yy+.48,z-.48,z+.48)
    for x in xframe:
        bar('Derrick lateral cross-member',M['steelG'],PL.p(x,front,z+.05),PL.p(x,back,z+.05),.70*S)
    for i,(a,b) in enumerate(zip(xframe,xframe[1:])):
        if i!=1 or z%2:
            bar('Cross bracing front',M['steelG'],PL.p(a,front-.24,z),PL.p(b,front-.24,z+7),.52*S)
        else:bar('Cross bracing front',M['steelG'],PL.p(b,front-.24,z),PL.p(a,front-.24,z+7),.52*S)
        bar('Cross bracing rear',M['steelG'],PL.p(b,back+.24,z),PL.p(a,back+.24,z+7),.54*S)
    for x in (xframe[0],xframe[-1]):
        bar('Cross bracing alongside shaft',M['steelG'],PL.p(x,front,z),PL.p(x,back,z+7),.56*S)
# Three double-deck glass cabins, outlined against deep blue shaft glazing.
for i,(x,z) in enumerate(zip(xs,[43,67,91])):
    K.box('glass',x-5.35,front-2.30,x+5.35,front+5.75,z,z+11.15)
    for zz in (z-.25,z+5.20,z+11.02):
        K.box('trim',x-5.58,front-2.45,x+5.58,front+5.92,zz,zz+.49)
    for xx in (x-5.38,x-1.79,x+1.79,x+5.38):
        K.box('steel',xx-.22,front-2.48,xx+.22,front-2.14,z+.18,z+11.08)
    for xx in (x-5.37,x+5.37):
        for yy in (front+.35,front+3.10,front+5.72):
            K.box('steel',xx-.19,yy-.19,xx+.19,yy+.19,z+.20,z+11.06)
# Top glazed terminal, an actual elevated bridge into the rock and viewing deck.
K.box('station',-20.9,-35.3,20.9,-12.2,111.80,121.30)
K.box('trim',-22.1,-36.2,22.1,-11.30,121.03,122.05)
for x in (-15.3,-7.6,0,7.6,15.3):
    K.window(x,-35.3,113.40,5.5,5.50,0,-1,frame='steel',glass='glass',depth=.66,sill=False,bars=True)
for yy in (-29.6,-21.5):
    K.window(-20.9,yy,113.4,5.5,5.5,-1,0,frame='steel',glass='glass',depth=.65,bars=True,sill=False)
# Summit walkway crossing the last gap and entering the cliff face.
K.box('trim',-7.8,-12.34,7.8,12.3,117.10,118.08)
K.box('steel',-8.0,-12.45,8.0,12.4,117.07,117.42)
for x in (-7.8,7.8):
    for j in range(12):
        yy=-12.1+j*2.2
        K.box('steel',x-.15,yy-.14,x+.15,yy+.14,118.04,120.41)
    bar('Summit bridge handrail',M['steelG'],PL.p(x,-12.40,120.40),PL.p(x,12.36,120.40),.26*S)
    bar('Summit bridge midrail',M['steelG'],PL.p(x,-12.40,119.15),PL.p(x,12.36,119.15),.18*S)
for xx in (-7.4,7.4):
    bar('Bridge support truss',M['steelG'],PL.p(xx,-11,117.13),PL.p(xx,7.4,113.6),.42*S)
# Paved visitor approach, compressed lower plaza and natural plantings.
ground('Lift visitor approach',M['path2'],[(-27,-74),(27,-74),(26,-41),(-26,-41)],.13)
# Twisted pines at actual summit/ledge contact points, sparse plants in fractures.
from mathutils.bvhtree import BVHTree
rng=random.Random(41)
groups=[[],[],[]]
def pine(x,y,z,h,r,seed):
    rr=random.Random(seed);vx=rr.uniform(-r*.5,r*.5);vy=rr.uniform(-r*.4,r*.4)
    tube('Twisted quartz-cliff pine trunk',M['trunk'],[PL.p(x,y,z),PL.p(x+vx*.5,y+vy*.2,z+h*.36),PL.p(x+vx,y+vy,z+h*.68),PL.p(x+vx*.8,y+vy*.8,z+h)],.22*S,2)
    for j in range(5):
        a=j*math.tau/5+rr.uniform(-.3,.3);d=r*rr.uniform(.43,.83);cx=x+vx*.6+d*math.cos(a);cy=y+vy*.6+d*math.sin(a);cz=z+h*rr.uniform(.58,.94)
        tube('Cliff pine branch',M['trunk'],[PL.p(x+vx*.55,y+vy*.5,z+h*.52),PL.p((x+cx)/2,(y+cy)/2,cz-.4),PL.p(cx,cy,cz)],.11*S,1)
        for k in range(7):
            aa=rr.uniform(0,math.tau);dr=r*rr.uniform(.03,.29)
            groups[k%3].append((PL.p(cx+dr*math.cos(aa),cy+dr*math.sin(aa),cz+rr.uniform(.1,.55)),rr.uniform(.72,1.35)*S,.57))
def bush(x,y,z,r):
    for k in range(7):
        a=rng.uniform(0,math.tau);dr=r*rng.uniform(.03,.6)
        groups[k%3].append((PL.p(x+dr*math.cos(a),y+dr*math.sin(a),z+r*.31),r*rng.uniform(.30,.44)*S,.75))
for ob,xx,yy,rx,ry,hh in rocks:
    bm=bmesh.new();bm.from_mesh(ob.data);bv=BVHTree.FromBMesh(bm);used=[]
    for k in range(160):
        x=xx+rng.uniform(-rx*.89,rx*.89);y=yy+rng.uniform(-ry*.89,ry*.89)
        hit=bv.ray_cast(PL.p(x,y,180),Vector((0,0,-1)),5)
        if hit[0] is None:continue
        z=(hit[0].z-G)/S
        if z<hh*.42 or hit[1].z<.33 or any(math.hypot(x-u,y-v)<5.0 for u,v in used):continue
        used.append((x,y))
        if z>hh*.86 and len(used)<7:pine(x,y,z, rng.uniform(5.4,8.0),rng.uniform(3.4,4.6),k+int(hh))
        else:bush(x,y,z,rng.uniform(.85,2.1))
        if len(used)>15:break
    bm.free()
    # Loose angular boulders at the toe, not evenly scattered dots on the cliff.
    for k in range(13):
        a=rng.uniform(0,math.tau);d=rng.uniform(.96,1.23);x=xx+rx*d*math.cos(a);y=yy+ry*d*math.sin(a)
        if PL.r(x,y)<PL.reach-4 and (abs(x)>24 or y>3):
            rr=rng.uniform(1.0,3.2);bm=bmesh.new()
            bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1,matrix=Matrix.Translation(PL.p(x,y,rr*.36))@Matrix.Diagonal((rr*S,rr*.78*S,rr*.65*S,1)))
            finish('Angular fractured scree',bm,M['rock2'],smooth_sides=False)
for i,g in enumerate(groups):
    if g:blob_cloud('Cliff pine / ledge leaf clusters',M[('leaf','leafDark','leafLight')[i]],g,subdivisions=2)
K.people([(-20,-55),(-4,-59),(8,-57),(20,-56)],PL.people_scale(2.6))
K.build(roles({'steel':M['steelG'],'trim':M['trim2'],'glass':M['glassG'],'shaft':M['shaftGlass'],'station':M['trim2']}))
rotate_and_render('zhangjiajie')
