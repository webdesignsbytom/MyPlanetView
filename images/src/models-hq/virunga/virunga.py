# My Planet View HQ mini-diorama, metre-based original geometry.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
def blendcol(a,b,t):
    a=lin(a) if isinstance(a,str) else a;b=lin(b) if isinstance(b,str) else b
    t=min(1,max(0,t));return tuple(a[i]*(1-t)+b[i]*t for i in range(4))

def color_terrain(ob, mat, colorfn):
    """Interpolated point colour mixed with the physically based surface's noise texture.
    This keeps geology and vegetation transitions organic, avoiding material-index stripes."""
    mat=mat.copy()
    me=ob.data
    attr=me.color_attributes.new(name='Landform colour',type='FLOAT_COLOR',domain='POINT')
    for i,v in enumerate(me.vertices):
        attr.data[i].color=colorfn(v.co)
    me.materials.clear();me.materials.append(mat)
    for p in me.polygons:p.material_index=0
    nt=mat.node_tree;n,l=nt.nodes,nt.links
    node=next((q for q in n if q.label=='Continuous landform tint'),None)
    if node is None:
        b=n['Principled BSDF'];color=b.inputs['Base Color'];source=color.links[0].from_socket if color.is_linked else None
        va=n.new('ShaderNodeVertexColor');va.layer_name='Landform colour';va.label='Continuous landform tint'
        mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.32
        l.new(va.outputs['Color'],mix.inputs[1])
        if source:l.new(source,mix.inputs[2])
        else:mix.inputs[2].default_value=(.75,.75,.75,1)
        l.new(mix.outputs['Color'],color)

def forest(pl,spots,seed=11,tree_h=5,radius=2,colors=('leaf','leafDark'),trunks=True,surface=True):
    """Bunched smooth crowns; all positions are in metres and may be draped over the landform."""
    rng=random.Random(seed);blobs={c:[] for c in colors};bpy.context.view_layer.update()
    for i,spot in enumerate(spots):
        x,y=spot[:2];r=spot[2] if len(spot)>2 else radius
        if pl.r(x,y)+r*1.2>pl.reach-1:continue
        z=surface_z(pl,x,y) if surface else 0
        if z is None:continue
        h=tree_h*(r/radius)*rng.uniform(.76,1.18);c=rng.choice(colors)
        if trunks:cylinder('Tree trunk',M['trunk'],r*.11*pl.S,h*.7*pl.S,pl.p(x,y,z-.1),segs=8,r2=r*.07*pl.S)
        for k in range(6):
            a=k*math.tau/6+rng.uniform(-.25,.25);rad=r*rng.uniform(.44,.68)
            ctr=pl.p(x+r*.42*math.cos(a),y+r*.42*math.sin(a),z+h*.60+rng.uniform(-.04,.22)*h)
            blobs[c].append((ctr,rad*pl.S,rng.uniform(.86,1.13)))
        blobs[c].append((pl.p(x,y,z+h*.85),r*.56*pl.S,1.12))
    for c,bl in blobs.items():
        if bl:blob_cloud('Canopy '+c,M[c],bl,subdivisions=3)

def landform(pl,name,cx,cy,rx,ry,profile,mats,pick,seed=1,segs=80,rough=.06,base=0,smooth=True):
    """Closed irregular ring mesh from a profile of fractional radius and height in metres.
    Radius goes from outside at bottom to inside at top, including stepped/indented crater rims."""
    lr=random.Random(seed);vs=[];fs=[];mi=[];ph=[lr.uniform(0,math.tau) for _ in range(4)]
    for i,(r,z) in enumerate(profile):
        for k in range(segs):
            a=k*math.tau/segs;wav=.55*math.sin(5*a+ph[0])+.27*math.sin(9*a+ph[1])+.18*math.sin(17*a+ph[2]);dr=1+rough*wav*(.4+.6*r)
            dz=rough*.35*(profile[-1][1]-profile[0][1])*math.sin(7*a+ph[3])*r*min(1,i*.5)
            vs.append(tuple(pl.p(cx+rx*r*dr*math.cos(a),cy+ry*r*dr*math.sin(a),base+z+dz)))
    for i in range(len(profile)-1):
        for k in range(segs):
            j=(k+1)%segs;fs.append((i*segs+k,i*segs+j,(i+1)*segs+j,(i+1)*segs+k));mi.append(pick(i,(k+.5)*math.tau/segs,(profile[i][0]+profile[i+1][0])/2,(profile[i][1]+profile[i+1][1])/2))
    fs.append(tuple(reversed(range(segs))));mi.append(pick(0,0,1,0))
    fs.append(tuple(range((len(profile)-1)*segs,len(profile)*segs)));mi.append(pick(len(profile)-1,0,profile[-1][0],profile[-1][1]))
    return mesh_obj(name,vs,fs,mats,mi,smooth)

def mesh_obj(name,verts,faces,mats,indices=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    for mat in mats:me.materials.append(mat)
    for i,f in enumerate(me.polygons):
        f.material_index=indices[i] if indices is not None else 0
        f.use_smooth=smooth
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    return ob

def random_spots(pl,n,area,keep,rmin,rmax,seed=5,min_dist=0):
    lr=random.Random(seed);out=[]
    for _ in range(n*25):
        x=lr.uniform(area[0],area[1]);y=lr.uniform(area[2],area[3]);r=lr.uniform(rmin,rmax)
        if pl.r(x,y)+r*1.15 >pl.reach-1 or not keep(x,y) or any((x-a)**2+(y-b)**2<(min_dist+(r+c)*.19)**2 for a,b,c in out):continue
        out.append((x,y,r))
        if len(out)==n:break
    return out

def rock(pl,name,x,y,z,rx,ry,h,mats,seed=1,smooth=True,ice=False):
    lr=random.Random(seed)
    prof=[(1,0),(1.03,h*.13),(.76,h*.55),(.84,h*.7),(.50,h*.91),(.24,h)]
    if ice:prof=[(.83,0),(1,h*.12),(.91,h*.37),(.68,h*.72),(.45,h*.81),(.25,h)]
    return landform(pl,name,x,y,rx,ry,prof,mats,lambda i,a,r,zz:0 if len(mats)==1 else (i+int(a*2)+seed)%len(mats),seed,12,rough=.18,base=z,smooth=smooth)

def role_materials(K,extra=None):
    out={'stone':M['limestone'],'trim':M['whiteStone'],'shade':M['travertineDark'],'roof':M['slate'],'glass':M['window'],'door':M['door'],'dark':M['shadow'],'recess':M['shadow'],'palm':M['leaf'],'iron':M['iron'],'lampGlass':M['white'],'brick':M['brick'],'white':M['white'],'wood':M['wood'],'gold':M['gold'],'green':M['leaf'],'steel':M['steel']}
    out.update(extra or {});return out

def surface_z(pl,x,y):
    sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    hit=sc.ray_cast(dg,pl.p(x,y,1000),Vector((0,0,-1)))
    return (hit[1].z-G)/pl.S if hit[0] else None

def terrain_tile(pl,height,pick,mats,radial=44,segs=160):
    """The tile top and rim are one terrain, with edge colours continuously down its side."""
    R=PLINTH_R-.008
    cylinder('plinth',M['wood'],PLINTH_R,.085,(0,0,G-.17),segs=160,bevel=.008)
    vs=[tuple(pl.p(pl.ox,pl.oy,height(pl.ox,pl.oy)))]
    for i in range(1,radial+1):
        r=R*i/radial
        for k in range(segs):
            a=k*math.tau/segs;x=pl.ox+r*math.cos(a)/pl.S;y=pl.oy+r*math.sin(a)/pl.S
            vs.append(tuple(pl.p(x,y,height(x,y))))
    fs=[];mi=[]
    def face(ids):
        fs.append(ids);x=sum(vs[i][0] for i in ids)/len(ids)/pl.S+pl.ox;y=sum(vs[i][1] for i in ids)/len(ids)/pl.S+pl.oy
        mi.append(pick(x,y))
    for k in range(segs):face((0,1+k,1+(k+1)%segs))
    for i in range(radial-1):
        a=1+i*segs;b=a+segs
        for k in range(segs):
            j=(k+1)%segs;face((a+k,b+k,b+j,a+j))
    topcount=len(fs);edge=1+(radial-1)*segs;low=len(vs)
    for k in range(segs):
        a=math.tau*k/segs;vs.append((PLINTH_R*math.cos(a),PLINTH_R*math.sin(a),G-.085))
    for k in range(segs):
        j=(k+1)%segs;face((edge+j,edge+k,low+k,low+j))
    fs.append(tuple(reversed(range(low,low+segs))));mi.append(0)
    ob=mesh_obj('turf',vs,fs,mats,mi,True)
    for p in ob.data.polygons:
        if p.index>=topcount:p.use_smooth=False
    return ob

# Virunga National Park: Nyiragongo's distinctive deep volcanic crater and historic lava lake,
# tropical slopes and dark basalt flow below. An iconic geological interpretation, not current volcanic conditions.
setup('grass',base=False)
if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
    bpy.context.scene.cycles.use_denoising=False
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 48)
    bpy.context.scene.render.threads_mode='FIXED'
    bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
S=.0145;PL=Plan(S);K=Kit(PL)
M['grass2']=material('Deep volcanic grassland','#71984e',.88,vary='#91b060',vary_scale=9,bump=.30,bump_scale=150)
M['earth2']=material('Eroded volcanic ash','#82756c',.86,vary='#a09181',vary_scale=10,bump=.36,bump_scale=110)
M['basalt']=material('Dark volcanic basalt strata','#817870',.92,vary='#a49a8b',vary_scale=17,bump=.43,bump_scale=135)
M['ash']=material('Ash grey scoria','#665b52',.89,vary='#8d7f71',vary_scale=16,bump=.36,bump_scale=120)
M['inner']=layered('Rust and charcoal crater walls',['#524a43','#8f634a','#b18a71'],scale=14,distortion=3.8,rough=.92,bump=.35,bump_scale=110)
M['lava']=material('Molten glowing lava','#e46c25',.56,vary='#ffb948',vary_scale=23,bump=.21,bump_scale=90)
nt=M['lava'].node_tree;n,l=nt.nodes,nt.links;bs=n['Principled BSDF']
co=next(q for q in n if q.bl_idname=='ShaderNodeTexCoord')
vor=n.new('ShaderNodeTexVoronoi');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=19
l.new(co.outputs['Object'],vor.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.007;ramp.color_ramp.elements[0].color=lin('#ffbb39')
ramp.color_ramp.elements[1].position=.047;ramp.color_ramp.elements[1].color=lin('#241f1b')
ramp.color_ramp.elements.new(.018).color=lin('#f34c15');ramp.color_ramp.elements.new(.035).color=lin('#5e2a20')
l.new(vor.outputs['Distance'],ramp.inputs[0]);l.new(ramp.outputs[0],bs.inputs['Base Color'])
l.new(ramp.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.19
M['crust']=material('Cooled black lava crust','#39332e',.92,vary='#56463a',vary_scale=24,bump=.38,bump_scale=105)
M['leaf']=material('Virunga evergreen forest','#52823c',.9,vary='#78a14c')
M['leafDark']=material('Dense rainforest canopy','#315f36',.9,vary='#527941')
def kind(x,y):return 1 if abs(x-(-16+9*math.sin(y*.05)))<11 and y<-12 else 0
def h(x,y):return .6+1.6*math.sin(x*.035)**2*math.sin(y*.026)**2
terrain_tile(PL,h,kind,[M['grass2'],M['ash']],radial=100,segs=280)
# Continuous closed stratovolcano and inward-sloping crater. A lowered foreground rim
# provides a clear view of the cavity and the lava lake from the shared low isometric angle.
cx,cy=0,14;rx,ry=77,68;N=144
prof=[(1.012,-3),(1,1),(1.01,3),(.98,7),(.96,10),(.93,14),(.89,21),(.85,24),(.85,29),(.78,37),(.74,40),(.75,44),(.68,53),(.64,56),(.65,61),(.58,69),(.56,72),(.56,77),(.50,85),(.46,89),(.46,95),(.43,97),(.40,96),(.38,93),(.36,92),(.35,87),(.32,86),(.31,81),(.29,80),(.28,75),(.25,74),(.24,69),(.19,67),(.12,65),(.02,65)]
dense=[]
for (r,z),(r2,z2) in zip(prof,prof[1:]):
    for k in range(4):
        t=k/4;dense.append((r+(r2-r)*t,z+(z2-z)*t))
dense.append(prof[-1])
vs=[];fs=[];mi=[]
for j,(r,z) in enumerate(dense):
    for k in range(N):
        a=k*math.tau/N
        rr=r*(1+.085*math.sin(7*a+z*.028)+.040*math.sin(15*a+z*.048)+.035*math.sin(3*a+.3)-.13*max(0,math.cos(9*a+.014*z))**6+.026*math.sin(a*5+z*.23))
        # Lower the front (negative x, negative y) crater rim, preserving a high back lip.
        front=(1-math.cos(a-.95))/2
        rim=z-23*front*math.exp(-((z-92)/21)**2)
        zz=rim+2.8*math.sin(8*a+z*.06)*r+1.45*math.sin(17*a+z*.04)*r+.75*math.sin(13*a+z*.31)*r
        vs.append(tuple(PL.p(cx+rx*rr*math.cos(a),cy+ry*rr*math.sin(a),zz)))
for j in range(len(dense)-1):
    r,z=dense[j]
    for k in range(N):
        a=k*math.tau/N;m=(k+1)%N;fs.append((j*N+k,j*N+m,(j+1)*N+m,(j+1)*N+k))
        if j>46:ix=2 if math.sin(a*11+j*.15)>.1 else 1
        elif z<30:ix=3 if math.sin(a*6+z*.1)>-.2 else 1
        else:ix=0 if math.sin(a*7+z*.13)>-.35 else 1
        mi.append(ix)
fs.append(tuple(range((len(dense)-1)*N,len(dense)*N)));mi.append(2)
ob=mesh_obj('Nyiragongo stratovolcano with continuous crater bowl',vs,fs,[M['basalt']],None,False)
def tint(v):
    X=v.x/S-cx;Y=v.y/S-cy;z=(v.z-G)/S
    a=math.atan2(Y/ry,X/rx);r=math.hypot(X/rx,Y/ry)
    ash=blendcol('#353534','#827e76',.35+.17*math.sin(z*.79+a*9)+.13*math.sin(z*.19+7*a))
    grass=blendcol('#426d37','#8bab59',.55+.30*math.sin(a*7+z*.28))
    factor=max(0,min(1,(34-z)/13+.37*math.sin(a*7+z*.05)))
    if r<.44 and z>55:
        return blendcol('#4a4137','#9d785b',.45+.18*math.sin(z*.57+5*a)+.15*math.sin(a*17))
    return blendcol(ash,grass,factor)
color_terrain(ob,M['basalt'],tint)
# Raised inner pit terrace and lava pool, kept visibly below lip. Broken black rafted crust.
poolz=69.7
# Irregular almost-flat pool, inset into the crater walls instead of a floating disk.
pts=[(cx+26*(1+.07*math.sin(i*.8))*math.cos(i*math.tau/90),cy+22*(1+.055*math.sin(i*.5))*math.sin(i*math.tau/90)) for i in range(90)]
slab('Contained lava lake',M['lava'],[PL.xy(x,y) for x,y in pts],PL.p(0,0,poolz-.5).z,PL.p(0,0,poolz).z,ground=False)
rng=random.Random(8)
# Three tiny corrugated-metal shelter huts along the rear crater rim.
M['metalHut']=material('Trekkers corrugated metal shelter','#a5a8a4',.53,vary='#6d7678',metallic=.33)
for k,(x,y) in enumerate([(-9,43),(1,44),(11,43)]):
    zz=surface_z(PL,x,y)
    if zz is not None:
        K.box('metalHut',x-2,y-1.7,x+2,y+1.7,zz-.35,zz+2.6)
        K.prism_y('metalHut',y-1.9,y+1.9,[(x-2.15,zz+2.6),(x+2.15,zz+2.6),(x,zz+3.4)])
        K.opening('dark',x,y-1.72,zz,1.15,2.0,0,-1,depth=.14)
        for j in range(8):
            yy=y-1.6+j*.47
            for sg in (-1,1):
                tube('Corrugated shelter roof seam',M['metalHut'],[PL.p(x+sg*2.1,yy,zz+2.63),PL.p(x,yy,zz+3.43)],.075*S,1)
# Broad rough lava flow ribbon hugging actual flank, topped by irregular overlapping rope ridges.
pts=[];vv=[];ff=[]
for j in range(51):
    y=-6-j*1.62;centre=-15+7*math.sin(y*.04);width=5.8+1.45*math.sin(y*.10)
    for k in range(9):
        x=centre+(k-4)*width/4
        zz=surface_z(PL,x,y)
        vv.append(tuple(PL.p(x,y,(zz or h(x,y))+.48)))
for j in range(50):
    for k in range(8):i=j*9+k;ff.append((i,i+1,i+10,i+9))
mesh_obj('Continuous charcoal basalt lava flow',vv,ff,[M['crust']],smooth=False)
for k in range(13):
    pts=[]
    for j in range(35):
        y=-8-j*2.23;x=-15+7*math.sin(y*.04)+(k-6)*.83+1.1*math.sin(j*.48+k*.63)
        if PL.r(x,y)<97:
            zz=surface_z(PL,x,y)
            if zz is not None:pts.append(PL.p(x,y,zz+.15))
    if len(pts)>2:tube('Twisted overlapping basalt flow ropes',M['crust'],pts,rng.uniform(.38,.65)*S,2)
# Old rough lava flow down the mountain's foreground flank; small irregular basalt blocks.
for i in range(70):
    y=rng.uniform(-88,-21);x=-16+9*math.sin(y*.05)+rng.uniform(-12,12);r=rng.uniform(.9,3.6)
    if PL.r(x,y)+r<98:
        z=surface_z(PL,x,y) or h(x,y);rock(PL,'Dark weathered lava boulder',x,y,z-.15,r,r*.74,r*.69,[M['ash'],M['crust']],seed=330+i,smooth=False)
# Forest belt flanks the lava and wraps the base; lower slopes sparsely vegetated.
spots=random_spots(PL,240,(-96,96,-95,90),lambda x,y:math.hypot(x,(y-14)*1.12)>62 and (y>-16 or abs(x+16-9*math.sin(y*.05))>16),1.5,3.6,seed=9,min_dist=2.9)
forest(PL,spots,seed=20,tree_h=4.9,radius=2.4,colors=('leaf','leafDark'),trunks=True)
# Tiny hikers near edge of lower approach, not on the crater.
K.people([(18,-73),(22,-71),(27,-69)],PL.people_scale(2.3))
K.build(role_materials(K,{'metalHut':M['metalHut']}));render('virunga')
