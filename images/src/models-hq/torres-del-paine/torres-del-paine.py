# ProjectWorld HQ landmark • Original editable miniature geometry.
import os, sys, math, random
sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils.noise import noise_vector, noise

def start(scale,top='grass',base=True):
    global S,PL,K
    setup(top,base=base)
    if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
        bpy.context.scene.cycles.use_denoising=False
        bpy.context.scene.render.threads_mode='FIXED'
        bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
    S=scale;PL=Plan(S);K=Kit(PL)

def material2(role,c,v=None,rough=.82,bump=.21,scale=105,metal=0):
    M[role]=material(role,c,rough,vary=v,vary_scale=16,bump=bump,bump_scale=scale,metallic=metal)
    return M[role]

def rmat(role):
    aliases={'stone':'limestone','trim':'whiteStone','shade':'travertineDark','roof':'slate','glass':'window','door':'door','dark':'shadow'}
    return M[role] if role in M else M[aliases[role]]

def build():
    roles=set(K.solids)|{r for r,d in K.openings}|set(K.blobs)
    K.build({r:rmat(r) for r in roles})

def outline(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

def plane(name,mat,poly,z=.025,ground=True):
    return slab(name,mat,[PL.xy(x,y) for x,y in poly],G-.007,G+z*S,margin=.009,ground=ground)

def rectground(name,mat,x0,y0,x1,y1,z=.025,ground=True):
    return plane(name,mat,outline(x0,y0,x1,y1),z,ground)

def groundcolor(mat):
    bpy.data.objects['turf'].data.materials[0]=mat

def mesh_obj(name,verts,faces,mats,indices=None,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    for mat in mats:me.materials.append(mat)
    for i,f in enumerate(me.polygons):
        f.material_index=indices[i] if indices is not None else 0
        f.use_smooth=smooth
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);return ob

def mixcol(a,b,t):
    a=lin(a) if isinstance(a,str) else a;b=lin(b) if isinstance(b,str) else b
    t=min(1,max(0,t));return tuple(a[i]*(1-t)+b[i]*t for i in range(4))

def terrain_tint(ob,mat,fn):
    mt=mat.copy();me=ob.data
    att=me.color_attributes.new(name='Landform tones',type='FLOAT_COLOR',domain='POINT')
    for i,v in enumerate(me.vertices):att.data[i].color=fn(v.co)
    me.materials.clear();me.materials.append(mt)
    for f in me.polygons:f.material_index=0
    n,l=mt.node_tree.nodes,mt.node_tree.links;b=n['Principled BSDF']
    src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
    vc=n.new('ShaderNodeVertexColor');vc.layer_name='Landform tones'
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.24
    l.new(vc.outputs['Color'],mix.inputs[1])
    if src:l.new(src,mix.inputs[2])
    else:mix.inputs[2].default_value=(.85,.85,.85,1)
    l.new(mix.outputs[0],b.inputs['Base Color'])

def surface_z(x,y):
    bpy.context.view_layer.update()
    result=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),PL.p(x,y,1000),Vector((0,0,-1)))
    return (result[1].z-G)/S if result[0] else None

def rocky(name,x,y,z,rx,ry,h,seed=1,role='rock',a=0):
    # Individually faceted weathered rock, broad irregular angular sides and a chipped cap.
    rng=random.Random(seed);N=rng.choice((6,7,8));verts=[];faces=[]
    theta=[math.tau*k/N+rng.uniform(-.10,.10) for k in range(N)]
    ds=[rng.uniform(.79,1.16) for k in range(N)]
    prof=[(.78,-.07),(1,.17),(.92,.64),(.55,.91),(.26,1.0)]
    for j,(rr,t) in enumerate(prof):
        for k,th in enumerate(theta):
            u=rx*rr*ds[k]*math.cos(th);v=ry*rr*ds[k]*math.sin(th)
            verts.append(tuple(PL.p(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),z+h*(t+rng.uniform(-.045,.045)))))
    for j in range(len(prof)-1):
        for k in range(N):m=(k+1)%N;faces.append((j*N+k,j*N+m,(j+1)*N+m,(j+1)*N+k))
    faces.extend([tuple(reversed(range(N))),tuple(range((len(prof)-1)*N,len(prof)*N))])
    return mesh_obj(name,verts,faces,[M[role]])

def scatter_rocks(name,locations,role='rock',seed=2):
    # Batched angular rock clusters, with unique per-fragment vertex groups.
    rng=random.Random(seed);vs=[];fs=[];mi=[]
    mats=[M[role]]
    for x,y,z,rx,ry,h in locations:
        N=rng.choice((5,6,7,8));start=len(vs);a=rng.uniform(0,math.tau)
        angles=[a+math.tau*k/N+rng.uniform(-.12,.12) for k in range(N)]
        f=[rng.uniform(.83,1.14) for k in angles]
        for j,(r,t) in enumerate(((.84,-.12),(1,.23),(.88,.65),(.45,1.0))):
            for k,th in enumerate(angles):
                vs.append(tuple(PL.p(x+rx*r*f[k]*math.cos(th),y+ry*r*f[k]*math.sin(th),z+h*(t+rng.uniform(-.065,.065)))))
        for j in range(3):
            for k in range(N):m=(k+1)%N;fs.append((start+j*N+k,start+j*N+m,start+(j+1)*N+m,start+(j+1)*N+k))
        fs.append(tuple(start+3*N+k for k in range(N)))
        fs.append(tuple(start+k for k in reversed(range(N))))
    if vs:return mesh_obj(name,vs,fs,mats)

def leafy_tree(name,x,y,h,r,z=0,seed=1,light='leafLight',dark='leafDark'):
    rng=random.Random(seed)
    tx=x+rng.uniform(-.16,.16)*r;ty=y+rng.uniform(-.15,.15)*r
    tube(name+' branching trunk',M['trunk'],[PL.p(x,y,z-.10),PL.p(tx,ty,z+h*.43),PL.p(tx+.1*r,ty,z+h*.80)],h*.027*S,2)
    clusters=[[],[],[]]
    for i in range(7):
        a=i*math.tau/7+rng.uniform(-.3,.3);d=r*rng.uniform(.40,.78)
        xx=tx+d*math.cos(a);yy=ty+d*math.sin(a);zz=z+h*rng.uniform(.68,.88)
        tube(name+' twig',M['trunk'],[PL.p(tx,ty,z+h*.4),PL.p((tx+xx)*.5,(ty+yy)*.5,zz-.2*h),PL.p(xx,yy,zz)],h*.010*S,1)
        for j in range(6):
            b=rng.uniform(0,math.tau);d2=r*rng.uniform(.06,.30)
            clusters[(i+j)%3].append((PL.p(xx+d2*math.cos(b),yy+d2*math.sin(b),zz+r*rng.uniform(-.1,.16)),r*rng.uniform(.22,.39)*S,rng.uniform(.67,1.05)))
    for j in range(5):
        clusters[j%3].append((PL.p(tx+r*rng.uniform(-.25,.25),ty+r*rng.uniform(-.25,.25),z+h-r*rng.uniform(0,.2)),r*.36*S,.79))
    for j,b in enumerate(clusters):blob_cloud(name+' foliage '+str(j),M.get(('leaf',dark,light)[j],M['leaf']),b,subdivisions=2)

def foliage_patch(name,spots,seed=5):
    # Batches varied crown shapes; each trunk reaches its crown.
    rng=random.Random(seed);parts={k:[] for k in ('leaf','leafDark','leafLight')}
    for x,y,z,h,r in spots:
        if PL.r(x,y)+r>PL.reach-1:continue
        if h>r*1.1:
            tube(name+' branch',M['trunk'],[PL.p(x,y,z-.1),PL.p(x+r*.12,y,z+h*.50),PL.p(x-r*.08,y+r*.1,z+h*.81)],max(h*.022,.03)*S,1)
        for k in range(8):
            a=math.tau*k/8+rng.uniform(-.3,.3);d=r*rng.uniform(.3,.67);c=rng.choice(list(parts))
            parts[c].append((PL.p(x+math.cos(a)*d,y+math.sin(a)*d,z+h*rng.uniform(.50,.80)),S*r*rng.uniform(.28,.48),rng.uniform(.7,1.12)))
        parts[rng.choice(list(parts))].append((PL.p(x,y,z+h*.87),r*.49*S,.78))
    for k,pts in parts.items():
        if pts:blob_cloud(name+' '+k,M.get(k,M['leaf']),pts,subdivisions=2)

def palm(name,x,y,h,r,seed=1,z=0):
    rng=random.Random(seed)
    def p(t):return PL.p(x+h*.08*t*t,y+h*.035*t,z+h*t)
    tube(name+' trunk',M['trunk'],[p(j/14) for j in range(15)],h*.027*S,2)
    for j in range(2,16):
        cylinder(name+' bark rings',M['trunk'],h*.030*S*(1-j*.015),h*.010*S,p(j/16),segs=12)
    top=p(1);groups=[bmesh.new() for _ in range(3)]
    for j in range(10):
        a=math.tau*j/10+rng.uniform(-.12,.12);ux,uy=math.cos(a),math.sin(a);vx,vy=-uy,ux
        length=r*rng.uniform(.8,1.12)
        def rach(t):return top+Vector((ux*length*t*S,uy*length*t*S,(r*(.40*math.sin(math.pi*t)-.39*t*t))*S))
        tube(name+' frond',M['leafDark'],[rach(i/15) for i in range(16)],r*.013*S,1)
        for k in range(2,15):
            t=k/15;c=rach(t);L=length*.27*math.sin(math.pi*t)**.7
            for sg in (-1,1):
                bm=groups[(j+k)%3];tip=c+Vector(((ux*.24+vx*sg)*L*S,(uy*.24+vy*sg)*L*S,-L*.38*S))
                mid=(c+tip)*.5+Vector((0,0,L*.10*S));wd=L*.12*S
                v=[bm.verts.new(p) for p in (c,mid+Vector((ux*wd,uy*wd,0)),tip,mid-Vector((ux*wd,uy*wd,0)))]
                bm.faces.new(v)
    for j,bm in enumerate(groups):
        ob=finish(name+' leaves',bm,M.get(('leaf','leafDark','leafLight')[j],M['leaf']),smooth_all=True)
        mo=ob.modifiers.new('leaf thickness','SOLIDIFY');mo.thickness=.0008

def terrain_tile(h,pick,mats,radial=58,segs=180):
    R=PLINTH_R-.008
    cylinder('plinth',M['wood'],PLINTH_R,.085,(0,0,G-.17),segs=192,bevel=.008)
    vs=[tuple(PL.p(PL.ox,PL.oy,h(PL.ox,PL.oy)))]
    for i in range(1,radial+1):
        r=R*i/radial
        for k in range(segs):
            a=math.tau*k/segs;x=PL.ox+r*math.cos(a)/S;y=PL.oy+r*math.sin(a)/S
            vs.append(tuple(PL.p(x,y,h(x,y))))
    fs=[];mi=[]
    def face(inds):
        fs.append(inds)
        x=sum(vs[i][0] for i in inds)/len(inds)/S+PL.ox;y=sum(vs[i][1] for i in inds)/len(inds)/S+PL.oy
        mi.append(pick(x,y))
    for k in range(segs):face((0,1+k,1+(k+1)%segs))
    for i in range(radial-1):
        a=1+i*segs;b=a+segs
        for k in range(segs):
            j=(k+1)%segs;face((a+k,b+k,b+j,a+j))
    top=len(fs);edge=1+(radial-1)*segs;low=len(vs)
    for k in range(segs):
        a=math.tau*k/segs;vs.append((PLINTH_R*math.cos(a),PLINTH_R*math.sin(a),G-.085))
    for k in range(segs):
        j=(k+1)%segs;face((edge+j,edge+k,low+k,low+j))
    fs.append(tuple(reversed(range(low,low+segs))));mi.append(0)
    ob=mesh_obj('turf',vs,fs,mats,mi,True)
    for f in ob.data.polygons:
        if f.index>=top:f.use_smooth=False
    return ob

def gable_tile(name,x0,y0,x1,y1,z,rise,role,along='y',over=.27,rows=13):
    # The roof is an integral watertight solid with raised actual tile seams.
    if along=='y':
        a=x0-over;b=x1+over;c=y0-over;d=y1+over;mid=(a+b)/2
        K.prism_y(role,c,d,[(a,z),(b,z),(mid,z+rise)])
        for j in range(1,rows):
            t=j/rows;zz=z+rise*t+.035
            for xx in (a+(mid-a)*t,b+(mid-b)*t):
                tube(name+' tile course',M[role],[PL.p(xx,c,zz),PL.p(xx,d,zz)],.052*S,1)
            for side,edge in ((-1,a),(1,b)):
                xx=edge+(mid-edge)*t
                for k in range(int((d-c)/.72)):
                    y=c+(k+.52*(j%2))*.72
                    if c+.10<y<d-.1:
                        tube(name+' staggered pan seam',M[role],[PL.p(xx,y,zz),PL.p(xx+(mid-edge)/rows*.70,y,zz+rise/rows*.70)],.025*S,1)
        tube(name+' rounded ridge',M[role],[PL.p(mid,c,z+rise+.055),PL.p(mid,d,z+rise+.055)],.132*S,2)
    else:
        a=x0-over;b=x1+over;c=y0-over;d=y1+over;mid=(c+d)/2
        K.prism_x(role,a,b,[(c,z),(d,z),(mid,z+rise)])
        for j in range(1,rows):
            t=j/rows;zz=z+rise*t+.035
            for yy in (c+(mid-c)*t,d+(mid-d)*t):
                tube(name+' tile course',M[role],[PL.p(a,yy,zz),PL.p(b,yy,zz)],.052*S,1)
                for k in range(int((b-a)/.74)):
                    x=a+(k+.5*(j%2))*.74
                    if a+.1<x<b-.1:
                        tube(name+' pan seam',M[role],[PL.p(x,yy,zz),PL.p(x,yy+(mid-yy)/rows,zz+rise/rows*.68)],.025*S,1)
        tube(name+' ridge',M[role],[PL.p(a,mid,z+rise+.045),PL.p(b,mid,z+rise+.045)],.13*S,2)

def cross(x,y,z,h,role='iron'):
    bar('Finial cross shaft',rmat(role),PL.p(x,y,z),PL.p(x,y,z+h),.10*S)
    bar('Finial cross arm',rmat(role),PL.p(x-h*.29,y,z+h*.65),PL.p(x+h*.29,y,z+h*.65),.10*S)

def stair(x0,x1,y0,y1,z0,z1,n,role='stone'):
    prof=[(y0,z0-.09),(y1,z0-.09),(y1,z1)]
    for i in range(n-1,-1,-1):
        y=y0+(y1-y0)*i/n;prof.extend([(y,z0+(z1-z0)*(i+1)/n),(y,z0+(z1-z0)*i/n)])
    K.prism_x(role,x0,x1,prof)

def people(spots):
    for i,(x,y) in enumerate(spots):
        if PL.r(x,y)<PL.reach-2:
            person('Visitor',*PL.xy(x,y),.7*i,['red','blue','white','green'][i%4] if ['red','blue','white','green'][i%4] in M else 'white',scale=PL.people_scale(1.15))

def leafmaterials():
    material2('leafLight','#8fa866','#a4ba6d',.86,.09)
    material2('leaf','#608743','#7d9c54',.88,.09)
    material2('leafDark','#426735','#648644',.88,.09)

# Torres del Paine (CL). IUGS geological heritage, Chilean park geology guide,
# NASA and Base Torres photographs. Three close but clearly separate granite
# spires rise over the glacial cirque with angular moraine and pale green lake.
start(.0134,base=False)
material2('granite','#8f8980','#bdb7a6',.94,.48,150)
material2('moraine','#8d8273','#b7aa90',.94,.38,155)
material2('darkRock','#605c59','#8d8578',.95,.42,140)
material2('rock','#827d72','#b3a99a',.94,.37,140)
material2('snow','#e8ece8','#bfcdd0',.73,.20,180)
material2('lake','#74b4b7','#b1d3c5',.42,.11,100)
material2('grass2','#a5aa80','#bbc08f',.92,.28,140)
rng=random.Random(33)
def noisev(x,y,k=.11):return noise(Vector((x*k,y*k,1.4)),noise_basis='PERLIN_ORIGINAL')
# Natural glacial basin, not a mountain-shaped cone. Sloping angular debris
# above the foreground lake, with low lateral moraine ridges and rocky bedrock.
def h(x,y):
    rear=21*max(0,min(1,(y+2)/74))
    flank=10*(math.exp(-((x+70)/19)**2)+math.exp(-((x-72)/21)**2))*max(0,min(1,(y+46)/70))
    z=2.9+rear+flank+2.1*noisev(x,y,.13)+1.25*math.sin(x*.071+y*.11)
    uu=(x+4)/47;vv=(y+42)/25;r=math.hypot(uu,vv)
    if r<1.28:
        bowl=2.9+1.1*r*r+3*max(0,r-.8)
        blend=max(0,min(1,(1.28-r)/.32));z=z*(1-blend)+bowl*blend
    return max(.10,z)
ob=terrain_tile(h,lambda x,y:0,[M['moraine']],radial=90,segs=260)
def groundtint(v):
    x=v.x/S;y=v.y/S;z=(v.z-G)/S
    return mixcol('#726d64','#b7aa95',.55+.17*noisev(x,y,.11)+.12*math.sin(z*.7))
terrain_tint(ob,M['moraine'],groundtint)
# Pale glacial tarn at the actual Base Torres viewpoint.
pts=[]
for i in range(110):
    a=math.tau*i/110;r=.83*(1+.065*math.sin(a*4+.7)+.035*math.sin(a*9))
    pts.append((-4+47*r*math.cos(a),-42+25*r*math.sin(a)))
slab('Base Torres glacial lake',M['lake'],[PL.xy(x,y) for x,y in pts],PL.p(0,0,3.2).z,PL.p(0,0,4.0).z,ground=False)
# A common bedrock buttress with separated tower roots. Sculpted in
# angular horizontal sections with coherent vertical clefts, steep faces
# and irregular fractured profiles rather than a smooth dome.
def spire(name,cx,cy,rx,ry,H,seed,profile):
    rr=random.Random(seed);N=22;ph=[rr.uniform(0,math.tau) for _ in range(6)]
    angles=[math.tau*i/N+rr.uniform(-.045,.045) for i in range(N)]
    joint=[(rr.randrange(N),rr.uniform(.20,.34)) for i in range(5)]
    vs=[];fs=[]
    for j,(t,rad) in enumerate(profile):
        for k,a in enumerate(angles):
            c=math.cos(a);s=math.sin(a)
            shape=(abs(c)**5.0+abs(s)**5.0)**(-1/5.0)
            cut=sum(depth*math.exp(-min(abs(k-i),N-abs(k-i))**2/.65) for i,depth in joint)
            wav=.09*math.sin(3*a+ph[0]+.35*t)+.07*math.sin(7*a+ph[1]+.8*t)+.035*math.sin(11*a+ph[2]+t)
            rad2=shape*rad*(1+wav-cut*(.88+.12*math.sin(t*8+k)))
            x=cx+rx*rad2*c+4.2*t*math.sin(ph[2]);y=cy+ry*rad2*s+2.5*t*math.cos(ph[1])
            z=H*t+4.6*rad*math.sin(3*a+ph[4])*(.7+.3*math.sin(t*3))+1.8*math.sin(11*a+ph[3])*rad+5.7*max(0,(t-.8)*5)*math.cos(a+ph[2])
            if j==0:z-=2
            vs.append(tuple(PL.p(x,y,z)))
    for j in range(len(profile)-1):
        for k in range(N):
            m=(k+1)%N;a=j*N+k;b=j*N+m;c=(j+1)*N+m;d=(j+1)*N+k
            fs.append((a,b,c,d))
    fs.extend([tuple(reversed(range(N))),tuple(range((len(profile)-1)*N,len(profile)*N))])
    ob=mesh_obj(name,vs,fs,[M['granite']])
    def tone(v):
        x=v.x/S-cx;y=v.y/S-cy;z=(v.z-G)/S
        a=math.atan2(y/ry,x/rx);frac=z/H
        # Uneven pale granite with vertical mineral/weathering stains and a few seams.
        dark=.38*max(0,math.cos(a*8+ph[1]))**6+.17*max(0,noisev(x+cx,y+cy,.20))
        q=.61+.16*math.sin(z*.092+a*4)+.16*math.sin(z*.33+math.sin(a*2)) -dark
        return mixcol('#645e58','#bcb5a4',q)
    terrain_tint(ob,M['granite'],tone)
    return ob
# Low fractured massif is the root of all three granite needles. Back left
# outcrop slopes away from the sharply rising spires.
spire('South Cirque buttress',-43,30,45,33,63,103,[(0,1),(.10,1.05),(.28,.91),(.48,.75),(.70,.53),(.89,.38),(1,.23)])
spire('North Cirque buttress',34,37,43,30,53,105,[(0,1),(.13,.97),(.25,.86),(.44,.70),(.68,.56),(.91,.36),(1,.25)])
# Iconic three towers: South (highest), Central, North (shorter). Slim,
# broad at the root, with near-vertical faces and separated upper silhouettes.
p1=[(0,1.30),(.09,1.13),(.21,.95),(.31,.81),(.43,.85),(.55,.77),(.63,.72),(.76,.73),(.84,.69),(.92,.65),(.974,.52),(1,.42)]
p2=[(0,1.27),(.10,1.05),(.19,.95),(.32,.85),(.42,.79),(.51,.78),(.64,.74),(.77,.68),(.85,.65),(.94,.60),(.982,.46),(1,.28)]
p3=[(0,1.25),(.11,1.08),(.22,.93),(.32,.86),(.45,.81),(.60,.78),(.69,.73),(.77,.71),(.91,.65),(.96,.57),(1,.46)]
spire('Torre Sur granite spire',-39,38,20,19,143,73,p1)
spire('Torre Central granite spire',-1,41,17.5,20,137,21,p2)
spire('Torre Norte granite spire',31,39,16.3,18,119,54,p3)
# Broken shoulders and fractures give loose rock ledges, not a smooth ribbed surface.
for i,(x,y,rx,ry,H) in enumerate([(-56,37,13,12,77),(-21,52,10,13,69),(47,42,12,15,71)]):
    spire('Broken lower granite shoulder',x,y,rx,ry,H,91+i,[(0,1.25),(.17,1.05),(.33,.96),(.61,.74),(.82,.49),(1,.24)])
# Narrow remaining snow gullies on protected seams, in real relief.
# Panels adhere to the central depression between towers.
for i,(x,y,z,r,dy) in enumerate([(-22,28,40,5,-12),(15,26,31,4,-11),(-51,24,25,5,-12),(43,27,22,4,-13)]):
    vs=[PL.p(x-r,y+3,z+8),PL.p(x+r*.55,y+3,z+6),PL.p(x+r*.8,y+dy*.50,z*.65),PL.p(x+1,y+dy,z*.40),PL.p(x-r*.65,y+dy*.72,z*.52)]
    mesh_obj('Persistent narrow snow gully', [tuple(v) for v in vs],[(0,1,2,4),(4,2,3)],[M['snow']])
# Moraine with many angular detached boulders at the foot; larger uneven
# blocks near the walls, fine scree across the basin, no floating stones.
blocks=[]
for i in range(250):
    x=rng.uniform(-97,96);y=rng.uniform(-60,52)
    if PL.r(x,y)>PL.reach-3 or math.hypot((x+4)/47,(y+42)/25)<1.0:continue
    z=h(x,y);r=rng.uniform(.49,2.8)*(1.25 if y>2 else .85)
    blocks.append((x,y,z-.12,r,r*rng.uniform(.63,.92),r*rng.uniform(.36,.83)))
scatter_rocks('Angular terminal moraine and talus',blocks,'rock',19)
# Very modest alpine cover at the edge of the moraine, not a green forest.
gr=[]
for i in range(170):
    x=rng.uniform(-101,101);y=rng.uniform(-97,5)
    if PL.r(x,y)>PL.reach-3 or math.hypot((x+4)/47,(y+42)/25)<1.13 or h(x,y)>13:continue
    gr.append((PL.p(x,y,h(x,y)+.22),rng.uniform(.28,.65)*S,.58))
if gr:blob_cloud('Sparse Patagonian alpine groundcover',M['grass2'],gr,subdivisions=2)
render('torres-del-paine')
