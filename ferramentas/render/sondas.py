# panoramas de reflexo e exposição por ambiente -> modelo/sondas-*.jpg
import cena,bpy,numpy as np,cv2,json,math,sys,time
from cena import *
OUT='/home/claude/projeto_casa_pedro/modelo'
S=[('rua',3.5,3.0,-7.5),('sala',5.6,1.7,5.0),('cozinha',4.6,1.6,9.0),('lavabo',.8,1.6,6.3),('banho0',.8,1.6,11.6),('gourmet',3.6,1.6,14.4),('garagem',1,1.6,2.7),('mezanino',2.4,4.75,1.4),('corredor',3.0,4.75,6.2),('quarto',1.2,4.75,6.6),('suite',2.0,4.75,12.0),('closet',5.2,4.75,11.0),('banho1',6.4,4.75,10.6),('copa',4.5,4.75,8.6),('banho2',-.6,4.75,3.6),('lavabo2',.8,4.75,2.8),('entrada',4.9,1.6,1.7),('quintal',3.5,1.6,20.0)]
sc,obs,mt=montar(); W,HH=256,128; LO,FX=-9.,12.5; tab={}
for q in('tarde','manha','noite','lamp'):
    luz(sc,q,satcam=0) if q!='lamp' else luz(sc,'noite',ceu_on=False)
    if q=='lamp': pass
    for (n,x,y,z) in S+[('ceu',3.5,60,8),('RUA',3.5,3.0,-7.5)]:
        c=bpy.data.cameras.new('p'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; o=bpy.data.objects.new('p',c); sc.collection.objects.link(o); o.location=B((x,y,z)); o.rotation_euler=(math.pi/2,0,0); c.clip_start=.02; sc.camera=o
        w,h=(1024,512) if n in('ceu','RUA') else (W,HH)
        for ob in sc.objects:
            if n=='ceu' and ob.type=='MESH': ob.hide_render=True
        cycles(sc,w,h,8 if n=='ceu' else (48 if q!='lamp' else 12)); sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.view_settings.exposure=0
        sc.render.image_settings.file_format='OPEN_EXR' ; sc.render.filepath='/home/claude/render/_p.exr'; bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load('/home/claude/render/_p.exr'); im.colorspace_settings.name='Linear Rec.709'; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3].copy(); bpy.data.images.remove(im)
        lum=a@np.array([.2126,.7152,.0722]); pes=np.cos((np.arange(h)+.5)/h*math.pi-math.pi/2)[:,None]*np.ones((1,w)); f=(np.arange(h)>h*.2)&(np.arange(h)<h*.85)
        tab.setdefault(q,{})[n]=float(np.exp((np.log(np.maximum(lum,1e-4))*pes)[f].sum()/pes[f].sum())); np.save(f'_s_{q}_{n}.npy',a); (None if n!='RUA' else tab[q].pop('RUA')) if False else None; print(q,n,round(tab[q][n],4),flush=True)
        for ob in sc.objects: ob.hide_render=False
    e=lambda a:(np.clip((np.log2(np.maximum(a,1e-6))-LO)/FX,0,1)*255).astype(np.uint8)[:,:,::-1]
    if q=='lamp': break
    cv2.imwrite(f'{OUT}/rua-{q}.jpg',e(np.load(f'_s_{q}_RUA.npy')),[cv2.IMWRITE_JPEG_QUALITY,88])
    cv2.imwrite(f'{OUT}/sondas-{q}.jpg',e(np.concatenate([np.load(f'_s_{q}_{n[0]}.npy') for n in S])),[cv2.IMWRITE_JPEG_QUALITY,92]); cv2.imwrite(f'{OUT}/ceu-{q}.jpg',e(np.load(f'_s_{q}_ceu.npy')),[cv2.IMWRITE_JPEG_QUALITY,92])
json.dump(dict(pontos=[list(s) for s in S],lum=tab),open(f'{OUT}/sondas.json','w'))
