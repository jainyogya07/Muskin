"""smsheet.py OUT.jpg COLS MODULE names… : Cycles contact sheet of small things (every one framed by itself)"""
import sys, os, numpy as np; out,C,mod=sys.argv[1],int(sys.argv[2]),sys.argv[3]; N=sys.argv[4:]; sys.path.insert(0,'/home/user/Muskin/tools/art'); os.environ.setdefault('TEXDIR','/tmp/claude-0/s/544605272764/scratchpad/tex'); sys.argv=['x']
import importlib; m=importlib.import_module(mod); from room import weld
N=N or list(m.SHEET); G=[(n,m.SHEET[n]()) for n in N]; print({n:len(g.F) for n,g in G})
import bpy; T='/tmp/claude-0/s/544605272764/scratchpad/tex/'; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP',12)); sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS',4)); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
W=int(os.environ.get('W',300)); MT={}
import json as _j; DD={}; [DD.update(_j.load(open('/home/user/Muskin/src/data/mat/'+f))) for f in os.listdir('/home/user/Muskin/src/data/mat')]
def mat(n):
    if n in MT: return MT[n]
    n0=n; dd=DD.get(n,{}); n=dd.get('tex',n) if not os.path.exists(f'{T}{n}_a.png') else n; tint=dd.get('tint')
    M=bpy.data.materials.new(n0); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; MT[n0]=M
    if os.path.exists(f'{T}{n}_a.png'):
        def tex(k,cs): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{T}{n}_{k}.png',check_existing=True); t.image.colorspace_settings.name=cs; return t
        a=tex('a','sRGB'); (nt.links.new(a.outputs[0],b.inputs['Base Color']) if not tint else (lambda mx:(setattr(mx,'data_type','RGBA'),setattr(mx,'blend_type','MULTIPLY'),mx.inputs[0].__setattr__('default_value',1.),nt.links.new(a.outputs[0],mx.inputs[6]),mx.inputs[7].__setattr__('default_value',(*tint,1)),nt.links.new(mx.outputs[2],b.inputs['Base Color'])))(nt.nodes.new('ShaderNodeMix'))); has_alpha=a.image.channels==4 and a.image.depth in (32,64)
        if has_alpha: c_=nt.nodes.new('ShaderNodeMath'); c_.operation='GREATER_THAN'; c_.inputs[1].default_value=.42; nt.links.new(a.outputs[1],c_.inputs[0]); nt.links.new(c_.outputs[0],b.inputs['Alpha'])
        r=tex('r','Non-Color'); s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0],s.inputs[0]); nt.links.new(s.outputs[1],b.inputs['Roughness']); nt.links.new(s.outputs[2],b.inputs['Metallic']); q=tex('n','Non-Color'); nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(q.outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],b.inputs['Normal'])
    else:
        import json; j={}; [j.update(json.load(open('/home/user/Muskin/src/data/mat/'+f))) for f in os.listdir('/home/user/Muskin/src/data/mat')]; d=j.get(n,{}); c=d.get('color','#888888'); q=[(int(c[i:i+2],16)/255)**2.2 for i in (1,3,5)]; b.inputs['Base Color'].default_value=(*q,1); b.inputs['Roughness'].default_value=d.get('rough',.5); b.inputs['Metallic'].default_value=d.get('metal',0)
        if d.get('kind')=='glass': b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.02
    return M
S=[]
for i,(n,g) in enumerate(G):
    w=weld(g); names=sorted(set(g.M)); me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in w['P']],[],[tuple(map(int,f)) for f in w['F']]); uv=me.uv_layers.new(); uv.data.foreach_set('uv',w['UV'][w['F']].astype(np.float32).ravel()); [me.materials.append(mat(k)) for k in names]; me.polygons.foreach_set('material_index',np.array([names.index(k) for k in g.M],np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(g.F),bool)); me.normals_split_custom_set_from_vertices([tuple(map(float,v)) for v in w['N']]); o=bpy.data.objects.new(n,me); lo,hi=g.V.min(0),g.V.max(0); s=1/max(.02,np.linalg.norm(hi-lo)); o.scale=(s,)*3; c=(lo+hi)/2; X,Y=(i%C)*3.0,-(i//C)*3.0; o.location=(X-c[0]*s,Y-c[1]*s,-lo[2]*s); sc.collection.objects.link(o); S.append((X,Y,(hi[2]-lo[2])*s))
f=bpy.data.meshes.new('f'); f.from_pydata([(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[],[(0,1,2,3)]); fm=bpy.data.materials.new('f'); fm.use_nodes=True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.15,.14,1); f.materials.append(fm); sc.collection.objects.link(bpy.data.objects.new('f',f))
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.30,.34,.42,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.55
cam=bpy.data.cameras.new('c'); cam.angle=np.radians(26); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; l=bpy.data.lights.new('l','AREA'); l.energy=60; l.size=.8; l.color=(1,.86,.68); lo_=bpy.data.objects.new('l',l); sc.collection.objects.link(lo_); from mathutils import Vector
sc.render.resolution_x=sc.render.resolution_y=W; from PIL import Image, ImageDraw; R=(len(N)+C-1)//C; big=Image.new('RGB',(C*W,R*W)); tmp='/tmp/claude-0/s/544605272764/scratchpad/work/lead/pic/_sm%d.png'%os.getpid()
sc.render.use_persistent_data=True
for i,(n,_) in enumerate(G):
    X,Y,h=S[i]; t=Vector((X,Y,h*.48)); p=t+Vector((-.85,-2.0,1.05)); co.location=p; co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); lo_.location=(X-1.4,Y-1.0,1.9); lo_.rotation_euler=(t-lo_.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=tmp; bpy.ops.render.render(write_still=True); im=Image.open(tmp).convert('RGB'); ImageDraw.Draw(im).text((4,3),n,fill=(255,240,120)); big.paste(im,((i%C)*W,(i//C)*W))
big.save(out,quality=90); os.remove(tmp)
