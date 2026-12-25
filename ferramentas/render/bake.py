import bpy,numpy as np,time,sys,math,cena
from cena import *
RES=int(sys.argv[1]); SPP=int(sys.argv[2]); quais=sys.argv[3].split(',')
bpy.ops.wm.open_mainfile(filepath='/home/claude/render/base.blend'); sc=bpy.context.scene
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=SPP; c.use_adaptive_sampling=False; c.max_bounces=8; c.diffuse_bounces=7; c.transparent_max_bounces=16; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=True; c.use_denoising=False
L=bpy.data.objects['L']; V=bpy.data.objects['V']; W=bpy.data.objects['W']; L.data.uv_layers.active=L.data.uv_layers['uv1']
img=bpy.data.images.new('lm',RES,RES,float_buffer=True,alpha=True); img.colorspace_settings.name='Non-Color'
for m in L.data.materials:
    n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=img; m.node_tree.nodes.active=n
for o in(V,W): att=o.data.color_attributes.new('luz','FLOAT_COLOR','CORNER'); o.data.color_attributes.active_color=att
P=dict(manha_ceu=('manha',0,1,None,{'DIRECT','INDIRECT'}),manha_sol=('manha',1,0,None,{'INDIRECT'}),tarde_ceu=('tarde',0,1,None,{'DIRECT','INDIRECT'}),tarde_sol=('tarde',1,0,None,{'INDIRECT'}),
  noite_ceu=('noite',0,1,False,{'DIRECT','INDIRECT'}),lamp=('noite',0,0,True,{'DIRECT','INDIRECT'}))
for q in quais:
    a=P[q]; luz(sc,a[0],bool(a[1]),bool(a[2]),a[3]); t=time.time()
    for ob,alvo in((L,'IMAGE_TEXTURES'),(V,'VERTEX_COLORS'),(W,'VERTEX_COLORS')):
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
        bpy.ops.object.bake(type='DIFFUSE',pass_filter=a[4],target=alvo,margin=0,use_clear=True)
        if ob is L: x=np.empty(RES*RES*4,np.float32); img.pixels.foreach_get(x); np.save(f'lm_{q}.npy',x.reshape(RES,RES,4))
        else: x=np.empty(len(ob.data.loops)*4,np.float32); ob.data.color_attributes['luz'].data.foreach_get('color',x); np.save(f'{"vc" if ob is V else "vw"}_{q}.npy',x.reshape(-1,4)[:,:3])
        print(q,alvo,round(time.time()-t),flush=True)
