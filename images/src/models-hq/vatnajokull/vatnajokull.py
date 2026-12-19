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

def role_materials(K,extra=None):
    out={'stone':M['limestone'],'trim':M['whiteStone'],'shade':M['travertineDark'],'roof':M['slate'],'glass':M['window'],'door':M['door'],'dark':M['shadow'],'recess':M['shadow'],'palm':M['leaf'],'iron':M['iron'],'lampGlass':M['white'],'brick':M['brick'],'white':M['white'],'wood':M['wood'],'gold':M['gold'],'green':M['leaf'],'steel':M['steel']}
    out.update(extra or {});return out

# Vatnajökull's Breiðamerkurjökull outlet glacier and Jökulsárlón ice lagoon;
# icebergs, black basalt beach and ocean on the same round miniature.
def rock(pl,name,x,y,z,rx,ry,h,mats,seed=1,smooth=True,ice=False):
    lr=random.Random(seed)
    prof=[(1,0),(1.03,h*.13),(.76,h*.55),(.84,h*.7),(.50,h*.91),(.24,h)]
    if ice:prof=[(.83,0),(1,h*.12),(.91,h*.37),(.68,h*.72),(.45,h*.81),(.25,h)]
    return landform(pl,name,x,y,rx,ry,prof,mats,lambda i,a,r,zz:0 if len(mats)==1 else (i+int(a*2)+seed)%len(mats),seed,12,rough=.18,base=z,smooth=smooth)

setup('water')
if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
    bpy.context.scene.cycles.use_denoising=False
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 48)
    bpy.context.scene.render.threads_mode='FIXED'
    bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
S=.0075;PL=Plan(S);K=Kit(PL)
M['lagoon']=material('Glacial turquoise lagoon','#398fa9',.23,vary='#73b7c4',vary_scale=9,bump=.10,bump_scale=35,coat=.32)
M['sea']=material('Atlantic water','#32778d',.22,vary='#5599a9',vary_scale=6,bump=.12,bump_scale=27,coat=.25)
M['beach']=material('Fine dark basalt beach','#484b49',.89,vary='#737773',vary_scale=15,bump=.31,bump_scale=150)
M['moraine']=material('Weathered volcanic basalt','#49504e',.94,vary='#727974',vary_scale=9,bump=.47,bump_scale=105)
M['snow']=material('Fresh glacier snow','#eff6f7',.61,vary='#cfdee1',vary_scale=15,bump=.23,bump_scale=135,sss=.04)
M['ice']=material('Blue glacial ice','#9ccedb',.29,vary='#d7edf0',vary_scale=17,bump=.17,bump_scale=100,coat=.22,sss=.045)
M['iceBlue']=material('Deep blue crevasse ice','#55a4c0',.37,vary='#9ecedd',vary_scale=14,bump=.12,bump_scale=120,coat=.18)
M['foam']=material('Delicate surf','#e2f0ee',.68)
bpy.data.objects['turf'].data.materials[0]=M['lagoon']
def shore(x):return -115+11*math.sin(x/49)+5*math.cos(x/28)
def shape_poly(name,mat,pts,z):
    return slab(name,mat,[PL.xy(x,y) for x,y in pts],G-.006,G+z*S,margin=.009,ground=True)
xs=[-210+i*5 for i in range(85)]
shape_poly('Ocean at front',M['sea'],[(x,shore(x)-18) for x in xs]+[(210,-220),(-210,-220)],.045)
shape_poly('Continuous black sand bar',M['beach'],[(x,shore(x)+12) for x in xs]+[(x,shore(x)-18) for x in reversed(xs)],.33)
# Narrow glacier outflow channel cuts through the beach at the east side.
shape_poly('Lagoon outlet',M['lagoon'],[(89,shore(89)+12),(106,shore(106)+12),(116,shore(116)-25),(99,shore(99)-25)],.50)
# Wide irregular snowy convex glacier tongue, smooth continuous top, crevasse relief across flow.
N=112;ROWS=85;vs=[];fs=[]
def form(u,t):
    y=6+149*t+2.2*math.sin(u*7)*((1-t)**2)
    w=102-23*t
    x=w*u+6*math.sin(3*t)
    height=(19+30*t**.90)*(1-.16*abs(u)**8)
    ridges=1.7*math.sin(21*u+5*t)+.9*math.sin(48*u-7*t)+.8*math.sin(39*t+11*u)
    crev=-5.9*max(0,math.cos(28*u+9*t))**16*(1-.43*t)-3.6*max(0,math.cos(48*t+u*4+1.6*math.sin(u*12)))**18
    return x,y,height+ridges+crev
for i in range(ROWS):
    t=i/(ROWS-1)
    for j in range(N+1):
        u=j/N*2-1;vs.append(tuple(PL.p(*form(u,t))))
for i in range(ROWS-1):
    for j in range(N):
        a=i*(N+1)+j;fs.append((a,a+1,a+N+2,a+N+1))
top=mesh_obj('Glacier flowing snow surface',vs,fs,[M['snow']],smooth=True)
def tint(v):
    u=v.x/(S*104);t=max(0,min(1,(v.y/S-6)/149))
    f=max(0,math.cos(28*u+9*t))**12
    crev=max(0,math.cos(48*t+u*4+1.6*math.sin(u*12)))**14
    ash=max(math.exp(-((u-.28-.035*math.sin(t*7))/.028)**2),math.exp(-((u+.49-.035*math.sin(t*6))/.036)**2))
    return blendcol(blendcol('#ebf4f5','#468da9',max(f,crev)*.86),'#343a3c',ash*.90)
color_terrain(top,M['snow'],tint)
M['ashGlacier']=material('Dirty volcanic ash bands on glacier','#555e63',.9,vary='#889498',vary_scale=20,bump=.29)
for i,uu in enumerate([-.49,.28]):
    vv=[];ff=[]
    for j in range(100):
        t=j/99;u=uu+.025*math.sin(t*8+i)+.018*math.sin(t*16+i)
        for sg in (-1,1):
            x,y,z=form(u+sg*(.017+.006*math.sin(t*10+i)),t)
            vv.append(tuple(PL.p(x,y,z+.24)))
    for j in range(99):k=j*2;ff.append((k,k+1,k+3,k+2))
    mesh_obj('Exposed dark volcanic ash stripe',vv,ff,[M['ashGlacier']],smooth=True)
# Sheer, scalloped calving face: closely spaced blue striations, irregular chasms.
for side in ('front','west','east','back'):
    vv=[];ff=[]
    count=N+1 if side in ('front','back') else ROWS
    for i in range(count):
        if side in ('front','back'):u=2*i/N-1;t=0 if side=='front' else 1
        else:u=-1 if side=='west' else 1;t=i/(ROWS-1)
        x,y,z=form(u,t)
        for k in range(9):
            f=k/8;wav=math.sin(i*.87+k*.78)*1.4+math.sin(i*2.06+k*.7)*.8
            if side in ('front','back'):xx=x;yy=y+(1-f)*wav
            else:xx=x+(1-f)*wav;yy=y
            vv.append(tuple(PL.p(xx,yy,-.6+(z+.6)*f)))
    for i in range(count-1):
        for k in range(8):a=i*9+k;ff.append((a,a+9,a+10,a+1))
    ob=mesh_obj('Glacial blue '+side+' ice face',vv,ff,[M['ice']],smooth=True)
    color_terrain(ob,M['ice'],lambda v:blendcol('#5eafce','#d2e9ea',.53+.36*math.sin(v.x/S*1.2+v.y/S*.3)+.1*math.sin(v.z/S*.81)))
# Sharp fractured seracs near the front edge, not separate smooth snow lumps.
rng=random.Random(31)
for i in range(30):
    x=-94+i*6.45+rng.uniform(-1.3,1.3);y=rng.uniform(2,9);hh=rng.uniform(12,24);r=rng.uniform(2.3,4.7)
    prof=[(1,-.1),(1.03,hh*.19),(.89,hh*.46),(.75,hh*.74),(.57,hh*.91),(.15,hh)]
    landform(PL,'Calving ice blade',x,y,r,r*rng.uniform(1.25,1.85),prof,[M['ice'],M['iceBlue']],lambda j,a,rr,z:1 if math.sin(a*3+i)<-.71 else 0,seed=50+i,segs=10,rough=.24,smooth=False)
# Lateral moraine ridge geometry, weathered and finely irregular rather than faceted boulders.
for i,(x,y,rx,ry,hh) in enumerate([(-122,27,22,28,31),(-127,66,25,29,44),(-110,110,24,32,56),(119,47,25,32,37),(117,91,24,29,49)]):
    prof=[(1,0),(1.02,3),(.93,hh*.18),(.85,hh*.36),(.74,hh*.54),(.63,hh*.74),(.42,hh*.9),(.22,hh),(.05,hh*.99)]
    landform(PL,'Natural moraine ridge',x,y,rx,ry,prof,[M['moraine']],lambda *a:0,seed=91+i,segs=16,rough=.32,smooth=False)
# Angular scree at moraine toes, larger sharp boulders amongst small debris.
for i in range(46):
    x=rng.choice([-1,1])*rng.uniform(114,154);y=rng.uniform(-16,100);r=rng.uniform(1.0,4.9)
    if PL.r(x,y)+r<PL.reach-3:
        rock(PL,'Basalt angular scree',x,y,-.1,r,r*.8,r*.84,[M['moraine'],M['beach']],seed=i+101,smooth=False)
M['iceAsh']=material('Glacier ash bands','#67777d',.8,vary='#8d989a',bump=.23)
# Irregular angular floating ice chunks, contrasting white tops and icy-blue fractured walls.
def berg(i,x,y,rx,ry,h,z=-.40):
    rng=random.Random(200+i);N=9+rng.randrange(4);angles=[j*math.tau/N+rng.uniform(-.15,.15) for j in range(N)];rad=[rng.uniform(.8,1.14) for _ in angles]
    prof=[(1,-.2),(1.04,.15),(.88,h*.59),(.61,h*.89),(.29,h)]
    vv=[];ff=[];mi=[]
    for j,(r,zz) in enumerate(prof):
        for k,a in enumerate(angles):
            peak=rng.uniform(-.12,.12)*h if j>1 else 0
            vv.append(tuple(PL.p(x+rx*r*rad[k]*math.cos(a)+.18*rx*j/4,y+ry*r*rad[k]*math.sin(a)-.12*ry*j/4,z+zz+peak)))
    for j in range(4):
        for k in range(N):
            n=(k+1)%N;ff.append((j*N+k,j*N+n,(j+1)*N+n,(j+1)*N+k));mi.append(3 if i%3==0 and j==1 and k%3!=0 else (2 if j>=2 else (1 if (k+i)%4==0 else 0)))
    ff.append(tuple(range(4*N,5*N)));mi.append(2)
    mesh_obj('Iceberg or stranded glacier ice',vv,ff,[M['ice'],M['iceBlue'],M['snow'],M['iceAsh']],mi,False)
for i,(x,y,rx,ry,hh) in enumerate([(-78,-41,19,11,14),(-23,-48,15,9,21),(30,-27,24,10,13),(77,-43,15,10,18),(-105,-69,9,8,10),(4,-77,11,7,9),(57,-83,10,6,7),(-52,-83,7,5,8),(104,-12,9,6,9)]):berg(i,x,y,rx,ry,hh)
for i in range(38):
    x=rng.uniform(-150,150);y=shore(x)+rng.uniform(-11,3);r=rng.uniform(1.2,4.3)
    if PL.r(x,y)+r<PL.reach-3 and not 83<x<118:berg(100+i,x,y,r,r*.65,r*1.3,z=.45)
# Fine discontinuous white sea foam on the beach's seaward edge.
for i in range(38):
    x=-140+i*7.3;y=shore(x)-18.4
    if PL.r(x,y)<PL.reach-9 and not 83<x<118:
        tube('Breaking wave foam',M['foam'],[PL.p(x+j*1.35,shore(x+j*1.35)-18.5+math.sin(j*.9)*.75,.27) for j in range(5)],.22*S,1)
K.people([(-62,shore(-62)-5,.34),(-54,shore(-54)-5,.34)],PL.people_scale(2.4))
K.build(role_materials(K));render('vatnajokull')
