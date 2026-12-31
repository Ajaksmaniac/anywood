# blender -b locations/hallway_floor_3.blend -P scene_e01.py -- [test=1,2,3]
import bpy,math,random,os,sys,time
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(os.path.dirname(H)); A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
S=bpy.context.scene; FPS=24; LAST=540
with bpy.data.libraries.load(os.path.join(B,'characters','desanka','look.blend')) as (a,b): b.collections=['LIK_desanka']
S.collection.children.link(b.collections[0]); root=bpy.data.objects['FIGURA']; hd=bpy.data.objects['GLAVA']; co=S.camera
nm=bpy.data.materials.new('broj'); nb=next(x for x in nm.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); nb.inputs['Base Color'].default_value=(.85,.72,.42,1); nb.inputs['Roughness'].default_value=.45
for o in bpy.data.objects:
    if o.name.startswith('br1'): o.data.materials.clear(); o.data.materials.append(nm)
    if o.name.startswith('br1'): o.location.x=math.copysign(1.004,o.location.x)      # numbers in front of the door panel
LAMPS=[(bpy.data.lights['lampa%d'%i],bpy.data.materials['sijalica%d'%i],e) for i,e in enumerate((34,38,16))]
fd=bpy.data.lights['lice']; fd.animation_data_clear()
for d,m,e in LAMPS: d.animation_data_clear(); m.node_tree.animation_data_clear()
DARK=((240,252),(340,351),(425,434),(508,520))
def n(t,seed): return sum(math.sin(t*f*6.283+seed*p)/k for f,p,k in((.23,1.3,1),(.61,2.1,1.8),(1.37,3.7,3.6),(3.1,5.3,9)))
def ss(a,b,f): x=min(1,max(0,(f-a)/(b-a))); return x*x*(3-2*x)
mix=lambda a,b,k:a+(b-a)*k
def level(i,f):
    if i==2 and f>=234: return 0.0
    if i==0 and 425<=f<=520: return 0.0        # the front lamp dies: she stays a silhouette
    for a,b in DARK:
        if a<=f<=b: return .25 if f in(a+2,b-1) else 0.0
    r=random.Random(f*31+i*977).random()
    if f>520: return 1.5 if f%4<2 else .12
    v=1-(.08+.32*f/520)*r
    if i==1 and r<.05+.0003*f: v=.2
    if i==0 and (150<=f<=157 or 395<=f<=400): v=.15 if f%3 else .9
    return v
for f in range(1,LAST+1):
    t=f/FPS; p=ss(62,128,f); sh=1+.5*ss(240,480,f)+1.6*ss(505,540,f); walk=ss(115,150,f)*(1-ss(225,240,f)); back=ss(352,372,f)*(1-ss(490,508,f))
    y=mix(1.75,.75,p)+.95*ss(125,240,f)-.65*ss(352,508,f)
    co.location=(mix(.52,.05,p)+.016*sh*n(t,1),y,1.58+.011*sh*n(t,2)+.013*math.sin(t*2*math.pi*1.6)*walk+.010*math.sin(t*2*math.pi*2.1)*back)
    co.rotation_euler=(math.radians(mix(88.8,88.3,p)+.55*sh*n(t,3)),math.radians(.7*sh*n(t,4)),math.radians(mix(40-2.5*f/62,0,p)+.8*sh*n(t,5)))
    co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_euler',frame=f)
    for i,(d,m,e) in enumerate(LAMPS):
        v=level(i,f); d.energy=e*v; d.keyframe_insert('energy',frame=f)
        s=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Emission Strength']; s.default_value=.02+7*v; s.keyframe_insert('default_value',frame=f)
    if f<244: q=(0,-30,0)
    elif f<346: q=(.05,12.3,0)
    elif f<430: q=(-.08,6.2,0)
    elif f<515: q=(.10,4.25,0)
    else: q=(.0,y+.80-.012*max(0,f-516),-.27)
    root.location=q; root.keyframe_insert('location',frame=f)
    hd.rotation_euler.y=math.radians(24+(6*n(t*3,9) if f>=515 else 5*ss(455,500,f) if f>=430 else 0)); hd.keyframe_insert('rotation_euler',frame=f)
    fd.energy=(3.4 if f%4<2 else .7) if f>520 else 0; fd.keyframe_insert('energy',frame=f)
R=S.render; S.frame_start,S.frame_end=1,LAST; R.resolution_x,R.resolution_y,R.resolution_percentage=1080,1920,100
for a in A:
    if a.startswith('test='):
        F=list(map(int,a[5:].split(','))); I=[]; os.makedirs(H+'/test',exist_ok=True)
        for f in F:
            S.frame_set(f); R.filepath=H+'/test/%04d.png'%f; bpy.ops.render.render(write_still=True)
            i=bpy.data.images.load(R.filepath); i.scale(324,576); I.append(np.array(i.pixels[:]).reshape(576,324,-1)[:,:,:3])
        k=(len(I)+1)//2; I+=[I[0]*0]*(2*k-len(I)); s=np.concatenate([np.concatenate(I[k:],1),np.concatenate(I[:k],1)],0)
        q=np.ones((*s.shape[:2],4),np.float32); q[:,:,:3]=s; o=bpy.data.images.new('o',s.shape[1],s.shape[0]); o.pixels.foreach_set(q.ravel()); o.filepath_raw=H+'/test/preview.png'; o.file_format='PNG'; o.save()
bpy.ops.wm.save_as_mainfile(filepath=H+'/e01.blend'); print('SCENE OK')
