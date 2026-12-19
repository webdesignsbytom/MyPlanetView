# Xixia imperial tombs, Ningxia: the great eroded tiered rammed-earth tomb tower and its low funerary enclosure, gate towers and attendant ruins on dry loess ground.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
setup(top='sand')
# Local preview/render only: the repository normally retains its HQ denoiser.
if os.environ.get('MPV_LOCAL_NO_DENOISE') == '1':
    bpy.context.scene.cycles.use_denoising = False
    bpy.context.scene.render.threads_mode = 'FIXED'
    bpy.context.scene.render.threads = int(os.environ.get('MPV_RENDER_THREADS', '4'))
S = 0.05
PL = Plan(S, (0, 0))
K = Kit(PL)
def outline(x0,y0,x1,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]


def roles(extra):
    result={key:M[mat] for key,mat in {'stone':'limestone','trim':'whiteStone','shade':'travertineDark','roof':'slate','glass':'window','door':'door','dark':'shadow','iron':'iron','gold':'gold','white':'white','wood':'wood','palm':'leaf','lampGlass':'white','bronze':'bronze'}.items()}
    result.update(extra)
    return result


def ground(name,mat,poly,level=.025):
    return slab(name,mat,[PL.xy(x,y) for x,y in poly],G-.003,G+level*S,margin=.006,ground=False)


def ground_all(mat):
    bpy.data.objects['turf'].data.materials[0]=mat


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


def dry_scrub(spots,seed=7):
    rr=random.Random(seed);bl=[]
    for x,y,r in spots:
        for j in range(9):
            a=rr.uniform(0,math.tau);d=rr.uniform(0,r*.55)
            bl.append((PL.p(x+d*math.cos(a),y+d*math.sin(a),r*.24),r*rr.uniform(.13,.23)*S,rr.uniform(.8,1.7)))
    if bl:blob_cloud('Low dry grasses and scrub',M['drygrass'],bl,subdivisions=3)


def rotate_and_render(name,turn=0):
    if turn:
        mat=Matrix.Rotation(math.radians(turn),4,'Z')
        for ob in bpy.context.scene.objects:
            if ob.type in ('MESH','CURVE','FONT') and ob.name not in ('plinth','turf'):
                ob.matrix_world=mat@ob.matrix_world
    render(name)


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
M['earth2']=material('Variegated golden rammed loess','#ad8249',.91,vary='#d0a56a',vary_scale=16,bump=.38,bump_scale=135)
add_strata(M['earth2'],41.0,.40,.34,('#ac824b','#d1ad75'))
M['earth2']=cavity(M['earth2'],.058,.61)
M['wall2']=cavity(material('Eroded loess wall cores','#bb9259',.91,vary='#d2aa6e',vary_scale=14,bump=.33,bump_scale=135),.045,.66)
M['cap2']=material('Weathered exposed earth courses','#caab74',.93,vary='#a9824d',vary_scale=16,bump=.34,bump_scale=170)
M['ground2']=material('Dry dusty loess and sand','#cbb183',.94,vary='#bba071',vary_scale=11,bump=.31,bump_scale=260)
ground_all(M['ground2'])
M['path2']=material('Compacted processional approach','#bda273',.90,vary='#d3b98d',vary_scale=14,bump=.25)
M['drygrass']=material('Tawny steppe scrub','#9f8d57',.90,vary='#bca46c')
# Seven actual octagonal levels, with broad wall faces and worn horizontal ledges.
# The beam sockets are recessed geometric pockets, not decals floating on the walls.
M['socket']=material('Deep shaded earthen beam socket','#62482d',.97,vary='#815b39',bump=.3)
def mound(name,x,y,r,h,seed):
    rng=random.Random(seed);phase=math.pi/8
    nslots=11
    for tier in range(7):
        f=1-tier*.105; r0=r*f; z0=h*tier/7-.035
        H=h/7
        # shoulder, flat ledge, soft edge, sloping wall; all eight sides remain identifiable
        levels=[(0,1.00),(.07,1.012),(.17,.981),(.27,.944),(.40,.929),(.47,.924),(.69,.907),(.77,.901),(.91,.894),(1,.873)]
        # Side vertices from matching octagon corners; subtle continuous rain channels.
        verts=[];faces=[];mats=[]
        def face(ids,mat=0):faces.append(ids);mats.append(mat)
        def p(side,j,lev):
            t=j/nslots;zz,rf=levels[lev]
            a=phase+side*math.tau/8;bb=phase+(side+1)*math.tau/8
            xx=(1-t)*math.cos(a)+t*math.cos(bb);yy=(1-t)*math.sin(a)+t*math.sin(bb)
            # Small local gullies cut into the face, but never distort the polygon into a cone.
            channel=(.018*math.exp(-((t-.30)/.075)**2)+.024*math.exp(-((t-.73)/.095)**2))*math.sin(math.pi*t)
            rad=r0*(rf-channel*(.8+.2*math.sin(tier*1.6+side)))
            dz=H*.018*math.sin(side*1.7+t*5.0+tier*.6)*math.sin(math.pi*t)
            return PL.p(x+rad*xx,y+rad*yy,z0+H*zz+dz)
        rings=[]
        for k in range(len(levels)):
            ring=[]
            for side in range(8):
                for j in range(nslots):
                    ring.append(len(verts));verts.append(tuple(p(side,j,k)))
            rings.append(ring)
        N=8*nslots
        for k in range(len(levels)-1):
            for j in range(N):
                jj=(j+1)%N;side=j//nslots;sub=j%nslots
                ids=(rings[k][j],rings[k][jj],rings[k+1][jj],rings[k+1][j])
                if k==5 and sub in (1,3,5,7,9):
                    # Pocket occupies the middle of this wall cell. The frame is earthen,
                    # back is dark and set inward, so the sides catch real shadows.
                    P=[Vector(verts[i]) for i in ids];C=sum(P,Vector())/4
                    alpha=.58 if tier<4 else .68
                    Q=[C+(v-C)*alpha for v in P]
                    inner=[];back=[]
                    direction=Vector((math.cos(phase+(side+.5)*math.tau/8),math.sin(phase+(side+.5)*math.tau/8),0))
                    for q in Q:
                        inner.append(len(verts));verts.append(tuple(q))
                        back.append(len(verts));verts.append(tuple(q-direction*(r0*.035*S)))
                    for m in range(4):
                        nn=(m+1)%4
                        face((ids[m],ids[nn],inner[nn],inner[m]))
                        face((inner[m],inner[nn],back[nn],back[m]))
                    face(tuple(back),1)
                else:face(ids)
        face(tuple(reversed(rings[0])));face(tuple(rings[-1]))
        me=bpy.data.meshes.new(name+' tier '+str(tier+1));me.from_pydata(verts,[],faces);me.update()
        ob=bpy.data.objects.new(me.name,me);bpy.context.scene.collection.objects.link(ob)
        me.materials.append(M['earth2']);me.materials.append(M['socket'])
        for poly,mi in zip(me.polygons,mats):
            poly.material_index=mi
            # Keep corner edges and the pocket outlines clear, texture softens the clay.
            poly.use_smooth=False
        mod=ob.modifiers.new('Soft wind-worn edges','BEVEL');mod.width=.012*S*r;mod.segments=2;mod.limit_method='ANGLE'
    # Eroded rubble only on the periphery.
    for j in range(20):
        a=rng.uniform(0,math.tau);d=rng.uniform(r*.92,r*1.12);w=rng.uniform(.35,.72)
        if PL.r(x+d*math.cos(a),y+d*math.sin(a))+w<PL.reach-.1:
            K.turned_box('cap',x+d*math.cos(a),y+d*math.sin(a),w,w*.65,-.10,rng.uniform(.12,.36),a)
mound('Imperial seven-tier octagonal mausoleum',0.1,4.5,12.5,23.1,12)
mound('Western attendant seven-tier tomb',-17.5,11.2,4.25,8.4,24)
mound('Eastern attendant seven-tier tomb',17.5,11.0,3.8,7.7,33)
# Rectangular low ruined enclosure and gate tower remnants, irregular mesh
# top surfaces display layers of rammed loess plus chips on the shoulders.
def ruined_wall(x0,y0,x1,y1,depth,height,seed):
    rng=random.Random(seed);dx=x1-x0;dy=y1-y0;L=math.hypot(dx,dy);nx,ny=dy/L,-dx/L;n=max(3,int(L/2.4))
    bm=bmesh.new();rings=[]
    for j in range(n+1):
        t=j/n;x=x0+dx*t;y=y0+dy*t;h=height*rng.uniform(.6,1.22)
        if j%5==2:h*=.62
        w=depth*rng.uniform(.80,1.04)/2
        rings.append([bm.verts.new(PL.p(x+nx*d,y+ny*d,z)) for d,z in [(-w,-.10),(w,-.10),(w*.73,h*.78),(w*.38,h),(-w*.41,h-.08),(-w*.76,h*.74)]])
    for a,b in zip(rings,rings[1:]):
        for j in range(6):
            k=(j+1)%6;bm.faces.new((a[j],a[k],b[k],b[j]))
    bm.faces.new(list(reversed(rings[0])));bm.faces.new(rings[-1]);finish('Eroded earthen precinct wall',bm,M['wall2'],smooth_sides=False)
for i,(x0,y0,x1,y1,h) in enumerate([(-22,-13.0,-22,15.0,1.45),(22,-13,22,15,1.42),(-22,15,22,15,1.23),(-22,-13,-5.5,-13,1.31),(5.5,-13,22,-13,1.31)]):
    ruined_wall(x0,y0,x1,y1,1.45,h,17+i)
# Four ruinous corner outworks, with weather-worn stepped shoulders.
for x in (-21.2,21.2):
    for y in (-12.5,14.1):
        for i in range(3):
            r=2.1-i*.48;z=i*.56
            K.box('wall',x-r,y-r,x+r,y+r,z-.08,z+.58)
# Main gate, two genuinely massive collapsed towers framing the entrance.
for sx in (-1,1):
    x=sx*6.5;y=-13.2
    K.box('wall',x-2.8,y-2.5,x+2.8,y+2.5,-.08,.75)
    for j in range(5):
        w=5.35-j*.65;d=4.72-j*.54;z=.72+j*.70
        K.box('wall',x-w/2+.06*j,y-d/2,x+w/2,y+d/2,z-.06,z+.72)
        if j<4:K.band('cap',outline(x-w/2+.06*j,y-d/2,x+w/2,y+d/2),z+.21,z+.40,.075)
    rng=random.Random(55+sx)
    for j in range(7):
        xx=x+rng.uniform(-.9,.9);yy=y+rng.uniform(-.7,.7)
        K.box('cap',xx-.30,yy-.25,xx+.30,yy+.25,4.17,4.25+rng.uniform(.18,.45))
# Secondary ruined pavilion foundations at the base of the processional way.
for x in (-13.8,13.8):
    K.box('wall',x-3,-7.4,x+3,-2.8,-.08,.60)
    K.box('wall',x-2.4,-6.9,x+2.4,-3.3,.55,1.08)
    for sg in (-1,1):K.box('cap',x+sg*1.9-.34,-6.65,x+sg*1.9+.34,-4.0,1.02,1.44)
ground('Dusty approach',M['path2'],[(-3.8,-40),(3.8,-40),(3.1,-13),(-3.1,-13)],.025)
ground('Inner ceremonial approach',M['path2'],[(-2.85,-12.96),(2.85,-12.96),(2.4,-8.9),(-2.4,-8.9)],.013)
rng=random.Random(6);spots=[]
for j in range(65):
    x,y=rng.uniform(-27.5,27.5),rng.uniform(-27,23)
    if PL.r(x,y)<28 and (x-.1)**2+(y-5.15)**2>14.3**2 and abs(x)>5.0:
        spots.append((x,y,rng.uniform(.35,.88)))
dry_scrub(spots)
K.people([(-2.8,-22),(1.6,-23),(5.1,-20),(-11,-8.7),(10,-9),(4.2,-10.6)],PL.people_scale(1.27))
K.build(roles({'wall':M['wall2'],'cap':M['cap2']}))
rotate_and_render('xixia-tombs')
