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

# Tràng An (VN), UNESCO 1438 and Ninh Binh official tourism sources:
# submerged tower-karst valley, heavily forested limestone with near-vertical
# bedrock faces, foot-cave boat passage, waterside Vu Lâm-style wooden pavilion.
start(.0185)
leafmaterials()
material2('leaf','#617f3e','#7f9b57',.87,.12)
material2('leafDark','#3b603b','#577d4c',.87,.13)
material2('leafLight','#92ae61','#aec175',.87,.11)
material2('limestone2','#95978a','#c1bfae',.94,.40,155)
material2('rock','#82867c','#a9ad95',.94,.39,150)
material2('darkStone','#535953','#818478',.94,.24)
material2('greenWater','#659b82','#a0c1a5',.39,.10)
material2('stoneQuay','#acaaa0','#d0ccbb',.88,.23)
material2('redWood','#864b35','#b0754f',.75,.16)
material2('darkWood','#5b3e31','#805b41',.76,.16)
material2('roofTile','#626d68','#93938a',.88,.23,135)
material2('roofEdge','#96968a','#b9b7a8',.82,.16)
material2('goldTrim','#d2a75a','#e4c689',.75,.12)
material2('sampan','#8b6645','#bc9464',.77,.15)
material2('grass2','#89a469','#b0c186',.9,.24)
groundcolor(M['greenWater'])
# A few notable contiguous karst towers, vertical limestone faces, horizontal
# bedding and weathered joints. Land is concentrated at back; lake surrounds
# the temple and cave, rather than scenic generic full landscape.
def massif(name,cx,cy,rx,ry,H,seed,thin=0):
    rr=random.Random(seed);N=58;ph=[rr.uniform(0,math.tau) for i in range(5)]
    joint=[(rr.randrange(N),rr.uniform(.16,.31),rr.uniform(.75,1.7)) for i in range(10)]
    prof=[(0,1.07),(.055,1.02),(.13,.91),(.22,.93),(.31,.85),(.39,.88),(.48,.80),(.57,.83),(.66,.75),(.74,.77),(.82,.65),(.89,.53),(.95,.36),(1,.18)]
    if thin:prof=[(0,1.05),(.07,1.00),(.15,.94),(.22,.92),(.33,.88),(.44,.84),(.53,.82),(.65,.78),(.72,.72),(.83,.66),(.9,.51),(.97,.33),(1,.14)]
    vs=[];fs=[]
    for j,(t,r) in enumerate(prof):
        for k in range(N):
            a=k*math.tau/N
            cut=sum(dp*math.exp(-min(abs(k-jj),N-abs(k-jj))**2/w**2)*(.91+.09*math.sin(t*8+jj)) for jj,dp,w in joint)
            wav=.07*math.sin(a*3+ph[0]+t)+.045*math.sin(a*8+ph[1])+.027*math.sin(a*17+ph[2]+t)
            rad=r*(1+wav-cut)
            x=cx+rx*rad*math.cos(a)+1.6*t*math.sin(ph[2]);y=cy+ry*rad*math.sin(a)+1.8*t*math.cos(ph[1])
            z=H*t+1.6*r*math.sin(a*5+ph[3]+t*2)+.65*math.sin(a*13)*r
            if not j:z=-.35
            vs.append(tuple(PL.p(x,y,z)))
    for j in range(len(prof)-1):
        for k in range(N):
            m=(k+1)%N;fs.append((j*N+k,j*N+m,(j+1)*N+m,(j+1)*N+k))
    fs.extend([tuple(reversed(range(N))),tuple(range((len(prof)-1)*N,len(prof)*N))])
    ob=mesh_obj(name,vs,fs,[M['limestone2']],smooth=False)
    def tint(v):
        x=v.x/S-cx;y=v.y/S-cy;z=(v.z-G)/S;a=math.atan2(y/ry,x/rx)
        rock=mixcol('#626960','#c0c1ac',.64+.13*math.sin(z*.44+a*4)+.10*math.sin(z*.14+a*8)-.28*max(0,math.cos(a*9+seed))**7)
        green=mixcol('#506d43','#94ab6a',.65+.15*math.sin(a*4+z*.33))
        f=max(0,min(1,(z/H-.59)*2.45+.23*math.sin(a*6+z*.08)))
        return mixcol(rock,green,f)
    terrain_tint(ob,M['limestone2'],tint)
    return ob,cx,cy,rx,ry,H
mountains=[
 massif('Western forested tower-karst',-39,25,25,23,52,41),
 massif('Tall limestone tower',-8,40,20,21,67,43,1),
 massif('East limestone cone',28,33,23,23,49,45),
 massif('Cave shoulder karst',43,10,14,15,33,47,1)
]
# Actual navigable foot-cave opening between limestone buttresses.
# Irregular natural stone arch's cross-sections create a broad low cave
# opening; crest and tail fuse into the neighbouring hill faces.
sections=[(2.0,3.0,-.4,7.0),(5.0,12.0,-.2,7.6),(10.0,17.7,3.1,8.3),(14.0,18.5,7.2,8.5),(20.0,18.2,8.0,8.0),(26.0,15.9,5.0,8.0),(31.0,10.7,-.3,7.4),(35.0,3.0,-.4,7.1)]
vs=[];fs=[];rng=random.Random(77)
for i,(x,t,b,w) in enumerate(sections):
    yy=15+1.4*math.sin(i*.7)
    for u,v in [(-.88,.04),(-1,.28),(-.94,.72),(-.62,1),(.63,1),(.92,.68),(1,.27),(.75,0)]:
        vs.append(tuple(PL.p(x+rng.uniform(-.5,.5),yy+u*w,b+(t-b)*v+rng.uniform(-.28,.31))))
for i in range(len(sections)-1):
 for k in range(8):j=(k+1)%8;fs.append((i*8+k,i*8+j,(i+1)*8+j,(i+1)*8+k))
fs.extend([tuple(reversed(range(8))),tuple(range((len(sections)-1)*8,len(sections)*8))])
cave=mesh_obj('Natural limestone cave passage',vs,fs,[M['limestone2']])
# Forest grows in actual clusters on rock tops and ledges; low shrubs in
# fissures, larger crowns on summit. Raycast each tree contact point.
from mathutils.bvhtree import BVHTree
spots=[]
for ob,cx,cy,rx,ry,H in mountains:
    bm=bmesh.new();bm.from_mesh(ob.data);bv=BVHTree.FromBMesh(bm);used=[]
    for j in range(400):
        x=cx+rng.uniform(-rx*.94,rx*.94);y=cy+rng.uniform(-ry*.96,ry*.96)
        if PL.r(x,y)>PL.reach-2:continue
        hit=bv.ray_cast(PL.p(x,y,160),Vector((0,0,-1)),5)
        if hit[0] is None:continue
        z=(hit[0].z-G)/S
        if z<H*.18 or (z<H*.57 and rng.random()<.48) or hit[1].z<.30:continue
        r=rng.uniform(1.35,3.05)*(1.0 if z>H*.55 else .72)
        if any(math.hypot(x-a,y-b)<(r+c)*.57 and abs(z-d)<3.1 for a,b,c,d in used):continue
        used.append((x,y,r,z));spots.append((x,y,z-.12,r*rng.uniform(1.35,1.96),r))
    bm.free()
foliage_patch('Rainforest clinging to limestone ledges',spots,61)
# Compact Vu Lâm-style water temple. A single pavilion with turned roof
# corners, a tiled 2-tier silhouette, red lacquer timber, stone quay.
temple_before={o.name for o in bpy.context.scene.objects}
cx,cy=-13,-24
K.box('stoneQuay',cx-11.0,cy-6.5,cx+11.0,cy+8.0,.05,.87)
K.box('stoneQuay',cx-10.1,cy-5.85,cx+10.1,cy+7.3,.83,1.41)
K.box('redWood',cx-7.5,cy-3.6,cx+7.5,cy+5.15,1.40,5.25)
K.box('darkWood',cx-7.52,cy-3.65,cx+7.52,cy-3.45,1.42,5.12)
# Doorway and open front colonnade with slim red structural posts.
for j in range(3):
    xx=cx-4.8+j*4.8
    K.opening('darkWood',xx,cy-3.64,1.68,3.1,3.23,0,-1,depth=.24)
    K.relief('goldTrim',xx,cy-3.66,0,-1,-.02,.16,[(-1.59,4.70),(1.59,4.70),(1.59,4.96),(-1.59,4.96)])
for xx in (cx-7.4,cx-2.45,cx+2.45,cx+7.4):
    cylinder('Red lacquered pillar',M['redWood'],.27*S,4.63*S,PL.p(xx,cy-5.17,1.41),segs=16,r2=.25*S)
    cylinder('Pillar stone foot',M['stoneQuay'],.37*S,.32*S,PL.p(xx,cy-5.17,1.41),segs=16)
    cylinder('Gold pillar capital',M['goldTrim'],.37*S,.25*S,PL.p(xx,cy-5.17,5.78),segs=16)
    # angled dougong-like projecting timber support
    bar('Carved eave bracket',M['redWood'],PL.p(xx,cy-5.17,5.18),PL.p(xx,cy-6.0,6.07),.20*S)
# Two roofs built as four curved tiled slopes. Upturned corners from explicit
# heights and ridge caps, rather than generic European pitched roofing.
def vn_roof(cy,z,w,d,rise):
    a=cx-w/2;b=cx+w/2;c=cy-d/2;dd=cy+d/2;hip=d*.28
    rows=12;N=24;vs=[];fs=[]
    for j in range(rows+1):
        t=j/rows;zz=z+rise*(t*.64+.36*t*t)
        # rectangular hip sections converge to ridge. Four eaves lift at tips.
        xh=w*.5*(1-t);yh=d*.5-hip*t
        for k in range(N):
            u=k/(N/4);side=int(u);p=u-side
            if side==0:xx=-xh+2*xh*p;yy=-yh
            elif side==1:xx=xh;yy=-yh+2*yh*p
            elif side==2:xx=xh-2*xh*p;yy=yh
            else:xx=-xh;yy=yh-2*yh*p
            lift=.72*(1-t)**2*(max(0,abs(xx)/max(xh,.001)-.65)/.35)**2*(max(0,abs(yy)/max(yh,.001)-.65)/.35)**2
            vs.append(tuple(PL.p(cx+xx,cy+yy,zz+lift)))
    for j in range(rows):
        for k in range(N):m=(k+1)%N;fs.append((j*N+k,j*N+m,(j+1)*N+m,(j+1)*N+k))
    # terminal ridge uses very narrow ring, with noncoincident face edges
    ob=mesh_obj('Vietnamese curved tiled roof',vs,fs,[M['roofTile']],smooth=False)
    sol=ob.modifiers.new('Roof thickness','SOLIDIFY');sol.thickness=.075*S
    for j in range(1,rows):
        t=j/rows;zz=z+rise*(t*.64+.36*t*t)+.05;xh=w*.5*(1-t);yh=d*.5-hip*t
        for s in (-1,1):
            pts=[PL.p(cx+xh*(2*k/20-1),cy+s*yh,zz+.72*(1-t)**2*max(0,(abs(2*k/20-1)-.65)/.35)**2) for k in range(21)]
            tube('Visible parallel ceramic roof courses',M['roofTile'],pts,.076*S,1)
    tube('Thick decorative ridge cap',M['roofEdge'],[PL.p(cx,cy-d*.5+hip,z+rise+.09),PL.p(cx,cy+d*.5-hip,z+rise+.09)],.16*S,2)
    # Four curved hip edges and upward-tipped ornamental ends.
    for sx in (-1,1):
      for sy in (-1,1):
        tube('Curved roof hip ridge',M['roofEdge'],[PL.p(cx+sx*w*.5,cy+sy*d*.5,z+.92),PL.p(cx+sx*w*.33,cy+sy*d*.41,z+.38),PL.p(cx+sx*w*.14,cy+sy*d*.30,z+rise*.56),PL.p(cx,cy+sy*(d*.5-hip),z+rise)],.14*S,2)
        tube('Upturned roof corner finial',M['goldTrim'],[PL.p(cx+sx*w*.47,cy+sy*d*.47,z+.86),PL.p(cx+sx*w*.53,cy+sy*d*.50,z+1.19),PL.p(cx+sx*w*.55,cy+sy*d*.52,z+1.54)],.095*S,2)
vn_roof(cy,6.1,18.9,15.6,3.21)
# Small raised upper clerestory and second roof.
K.box('redWood',cx-4.85,cy-2.5,cx+4.85,cy+2.54,8.52,9.74)
vn_roof(cy,9.72,12.4,9.4,2.20)
stair(cx-3.2,cx+3.2,cy-9.4,cy-6.52,.03,.89,4,'stoneQuay')
# Low stone retaining steps at landing + small grove, not island full of houses.
for xx,yy in [(cx-9.1,cy+5.9),(cx+9.4,cy+5.7)]:
    leafy_tree('Temple planted tree',xx,yy,3.9,2.0,1.42,seed=int(xx*xx))
# Magnify pavilion as the central cultural landmark; retain exact relative geometry.
build()
pivot=PL.p(cx,cy,0)
mat=Matrix.Translation(pivot)@Matrix.Scale(1.62,4)@Matrix.Translation(-pivot)
for ob in bpy.context.scene.objects:
    if ob.name not in temple_before and ob.type in ('MESH','CURVE'):
        ob.matrix_world=mat@ob.matrix_world
K=Kit(PL)
# Narrow flat-bottomed traditional rowboats; visible hull rims and benches.
def boat(x,y,a,l=6.9):
    w=l*.32;zz=.22
    def p(u,v,z):
        return PL.p(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),z)
    outer=[(-w*.34,-l*.5),(-w*.54,-l*.34),(-w*.54,l*.34),(-w*.29,l*.5),(w*.29,l*.5),(w*.54,l*.34),(w*.54,-l*.34),(w*.34,-l*.5)]
    inn=[(u*.81,v*.88) for u,v in outer]
    vs=[tuple(p(u,v,zz-.12)) for u,v in outer]+[tuple(p(u,v,zz+.95)) for u,v in outer]+[tuple(p(u,v,zz+.82)) for u,v in inn]+[tuple(p(u*.85,v*.91,zz+.24)) for u,v in inn]
    fs=[]
    for j in range(3):
        for k in range(8):m=(k+1)%8;fs.append((j*8+k,j*8+m,(j+1)*8+m,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple(range(24,32))])
    mesh_obj('Small wooden Tràng An sampan',vs,fs,[M['sampan']])
    for v in (-l*.26,l*.02,l*.27):
        bar('Sampan wooden bench',M['darkWood'],p(-w*.42,v,zz+.62),p(w*.42,v,zz+.62),.20*S)
    for sign in (-1,1):
        bar('Long oar',M['sampan'],p(sign*.31,-l*.27,zz+1.02),p(sign*w*1.45,-l*.40,zz+.04),.11*S)
    # seated passengers as restrained, readable silhouettes
    for j,v in enumerate((-l*.24,.0,l*.23)):
        q=p(0,v,zz+.68);cylinder('Seated boat passenger torso',M['white'] if j==0 else M['redWood'],.24*S,.63*S,q,segs=12)
        blob_cloud('Traveller head',M['skin'],[(q+Vector((0,0,.78*S)),.22*S,1)],subdivisions=2)
boat(17,-19,.40);boat(29,-11,-.16,6.1);boat(-32,-39,.75,6.7)
# Detached limestone boulders at the feet, not evenly spaced grassy dots.
rocks=[]
for i in range(52):
    x=rng.uniform(-63,61);y=rng.uniform(0,56)
    if PL.r(x,y)>PL.reach-3:continue
    r=rng.uniform(.5,1.7)
    if any(.83<math.hypot((x-cx)/rx,(y-cy)/ry)<1.15 for ob,cx,cy,rx,ry,H in mountains):rocks.append((x,y,0,r,r*.72,r*.74))
scatter_rocks('Limestone shore debris',rocks,'rock',47)
build()
render('trang-an')
