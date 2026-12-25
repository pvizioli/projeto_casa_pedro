# base.blend + luz calculada -> modelo/casa.bin.gz, luz-*.jpg
import bpy,numpy as np,pickle,json,gzip,cv2,os,sys,random
import casa,cena
OUT='/home/claude/projeto_casa_pedro/modelo'; os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/home/claude/render/base.blend'); kl,kv,kw=pickle.load(open('grupos.pkl','rb'))
LO,FX=-9.,12.5
enc=lambda E:np.clip((np.log2(np.maximum(E,1e-6))-LO)/FX,0,1)
MOM={'manha':('manha_ceu','manha_sol'),'tarde':('tarde_ceu','tarde_sol'),'noite':('noite_ceu',),'lamp':('lamp',)}
import ctypes as C
import importlib.util as _u; _d=os.path.dirname(_u.find_spec('oidn').origin)+'/lib.linux.x64/'; C.CDLL(_d+'libtbb.so.12.5',mode=C.RTLD_GLOBAL); O=C.CDLL(_d+'libOpenImageDenoise.so.1.4.3')
for n,r,a_ in(('oidnSetFilter1i',None,[C.c_void_p,C.c_char_p,C.c_int]),('oidnReleaseFilter',None,[C.c_void_p]),('oidnReleaseDevice',None,[C.c_void_p]),('oidnNewDevice',C.c_void_p,[C.c_int]),('oidnCommitDevice',None,[C.c_void_p]),('oidnNewFilter',C.c_void_p,[C.c_void_p,C.c_char_p]),('oidnSetSharedFilterImage',None,[C.c_void_p,C.c_char_p,C.c_void_p,C.c_int]+[C.c_size_t]*5),('oidnSetFilter1b',None,[C.c_void_p,C.c_char_p,C.c_bool]),('oidnCommitFilter',None,[C.c_void_p]),('oidnExecuteFilter',None,[C.c_void_p]),('oidnGetDeviceError',C.c_int,[C.c_void_p,C.POINTER(C.c_char_p)])):
    f=getattr(O,n); f.restype=r; f.argtypes=a_
def denoise(a):
    a=np.ascontiguousarray(a.astype(np.float32)); r=np.zeros_like(a); d=O.oidnNewDevice(0); O.oidnCommitDevice(d); f=O.oidnNewFilter(d,b'RT'); h,w=a.shape[:2]
    O.oidnSetSharedFilterImage(f,b'color',a.ctypes.data,3,w,h,0,0,0); O.oidnSetSharedFilterImage(f,b'output',r.ctypes.data,3,w,h,0,0,0); O.oidnSetFilter1b(f,b'hdr',True); O.oidnSetFilter1i(f,b'maxMemoryMB',900); O.oidnCommitFilter(f); O.oidnExecuteFilter(f)
    m=C.c_char_p(); e=O.oidnGetDeviceError(d,C.byref(m)); print('oidn',e,m.value,float(r.mean()),float(a.mean())); O.oidnReleaseFilter(f); O.oidnReleaseDevice(d); return r
def dilata(rgb,m,it=0):
    """preenche fora das ilhas com médias suaves dos vizinhos válidos (escalas crescentes)"""
    out=rgb.copy(); falta=~m; mf=m.astype(np.float32); base=rgb*mf[...,None]
    for s in (1.6,4,10,30):
        w=cv2.GaussianBlur(mf,(0,0),s); v=cv2.GaussianBlur(base,(0,0),s); ok=falta&(w>.02); out[ok]=v[ok]/w[ok][:,None]; falta=falta&~ok
    out[falta]=float(np.median(rgb[m])); return out
VL={}; VW={}
# texel embutido em outra parede não recebe luz nenhuma em nenhum momento: vira buraco e é preenchido pelos vizinhos
_s=sum(np.load(f'lm_{p}.npy')[...,:3].sum(2) for ps in MOM.values() for p in ps if os.path.exists(f'lm_{p}.npy'))*np.pi; VIS=_s>.012; print('visiveis',VIS.mean())
for q,ps in MOM.items():
    if not all(os.path.exists(f'lm_{p}.npy') for p in ps): print('falta',q); continue
    A=sum(np.load(f'lm_{p}.npy')[...,:3] for p in ps)*np.pi; M=np.load(f'lm_{ps[0]}.npy')[...,3]>.5
    A=np.nan_to_num(A); A=np.minimum(A,40); M=M&VIS; A=dilata(A,M,30); A=np.maximum(denoise(A),0); A=dilata(A,M)
    r=np.random.default_rng(1); e=enc(A); e=np.clip(e*255+r.random(e.shape)-.5,0,255).astype(np.uint8)[::-1,:,::-1]
    for n,s in(('',2048),('-m',1024)):
        im=e if s==e.shape[0] else cv2.resize(e,(s,s),interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'{OUT}/luz-{q}{n}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,90,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    VL[q]=sum(np.load(f'vc_{p}.npy') for p in ps)*np.pi; VW[q]=sum(np.load(f'vw_{p}.npy') for p in ps)*np.pi
buf=bytearray(); H=dict(malhas=[],mapa=casa.MAPA,veg={},inst=[],grama=casa.GRAMA,mats={k:v for k,v in cena.MATS.items()},lo=LO,fx=FX,sol={k:cena.sol(h)[0] for k,h in cena.CENAS.items()})
H['mapa']={k:v for k,v in casa.MAPA.items() if k!='luzes'}
H['geo']=dict(lajes=[[-1.5,0,0,5.5],[0,3.6,0,9.5],*[list(q) for q in casa.FAIXA],[3.59,7.3,7.74,9.5],[0,7.3,9.5,13],[0,7.3,13,15.5]],pend=[list(p) for p in casa.PEND],
  esc=dict(x0=casa.EX1,x1=casa.EX2,z0=casa.EZ1,z1=casa.EZ2,pe=casa.ZPE,ch=casa.XCH,yp=casa.YPAT,n=casa.N1+casa.N2,n1=casa.N1,run=casa.RUN))   # escada e lajes: o passeio usa as mesmas medidas
def longe(c):
    c=c.copy(); m=np.abs(c[:,1])<.3
    for k in(0,2): v=c[:,k]; v[m&(v>=79)]=128; v[m&(v<=-79)]=-128
    return c
def put(a):
    while len(buf)%4: buf.append(0)
    o=len(buf); buf.extend(a.tobytes()); return [o,a.size]
def grava(ob,chaves,modo,VL=None,nome=None):
    VL=VL if VL is not None else globals()['VL']
    me=ob.data; me.calc_loop_triangles(); nl=len(me.loops); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3)
    tp=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('polygon_index',tp); g=np.empty(len(me.polygons),np.int32); me.attributes['grupo'].data.foreach_get('value',g); tg=g[tp]
    vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]; co=np.stack([co[:,0],co[:,2],-co[:,1]],1)
    no=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); no=np.stack([no[:,0],no[:,2],-no[:,1]],1); n8=np.round(no*127).astype(np.int8)
    # faces coplanares ao forro e ao piso do superior: 4 a 5 mm de folga para o navegador não piscar
    if modo=='L':
        x,y,z=co.T; b=(no[:,1]<-.9)&(np.abs(y-casa.GB)<1e-3)&(((np.abs(x-3.59)<.0465)&(z>3.4)&(z<9.51))|((np.abs(z-9.5)<.0465)&(x>5.9))|((np.abs(z-13)<.0465)&(x>4.4)))
        c3=b[T].all(1); co[T[c3].ravel(),1]+=.004; print('folga forro',c3.sum())
    elif modo=='V': b=(co[:,1]>casa.P2+.0005)&(co[:,1]<casa.P2+.0045); co[b,1]+=.005; print('folga ralos',b.sum())
    if modo=='L': uv=np.empty(nl*2,np.float32); me.uv_layers['uv1'].data.foreach_get('uv',uv); uv=np.round(uv.reshape(-1,2)*65535).astype(np.uint16)
    LV=[(i,c,m,None) for i,(c,m,_) in enumerate(chaves) if c!='subsolo'] if modo!='W' else [(i,c if a==0 else 'moveis2',m,a) for i,(c,m,_) in enumerate(chaves) if c=='moveis' for a in(0,1)]   # móveis do superior em camada própria
    alto=co[T][:,:,1].mean(1)>casa.P2-.02
    for i,c,m,a in LV:
        t=T[(tg==i)&((alto==bool(a)) if a is not None else True)]
        if not len(t): continue
        md='V' if modo=='W' else modo; ls,inv=np.unique(t.ravel(),return_inverse=True)
        key=[np.round(co[ls]*5000).astype(np.int64),n8[ls].astype(np.int64)]+([uv[ls].astype(np.int64)] if modo=='L' else [])
        _,ix,iv=np.unique(np.concatenate(key,1),axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); ls2=ls[ix]; idx=iv[inv]
        d=dict(c=c,m=m,modo=md,p=put(longe(co[ls2]).astype(np.float32)),n=put(np.concatenate([n8[ls2],np.zeros((len(ls2),1),np.int8)],1)),i=put(idx.astype(np.uint16 if len(ls2)<65536 else np.uint32)),b=2 if len(ls2)<65536 else 4)
        if modo=='L': d['u']=put(uv[ls2])
        if md=='V':
            for q,E in VL.items():
                w=np.bincount(iv,minlength=len(ls2)); e=np.stack([np.bincount(iv,E[ls][:,k],len(ls2))/w for k in range(3)],1); d['l_'+q]=put(np.concatenate([np.round(enc(e)*255).astype(np.uint8),np.zeros((len(ls2),1),np.uint8)],1))
        H['malhas'].append(d)
from scipy.spatial import cKDTree
def suaviza(nome,VL):
    """luz por vértice: média com os vizinhos de mesma orientação; vértice embutido (sem luz em momento nenhum) não entra na média e copia o iluminado mais próximo"""
    me=bpy.data.objects[nome].data; n=len(me.loops); vi=np.empty(n,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]; no=np.empty(n*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3)
    for q in VL: assert len(VL[q])==n,(nome,q,len(VL[q]),n)
    K=np.concatenate([co,no*.09],1); D_,I=cKDTree(K).query(K,k=14,distance_upper_bound=.11); w=np.where(np.isfinite(D_),np.exp(-(np.where(np.isfinite(D_),D_,9)/.05)**2),0); I=np.minimum(I,n-1)
    v=sum(E.sum(1) for E in VL.values())>.012; w=w*v[I]; t=w.sum(1); s=np.flatnonzero(v); z=t<1e-6; j=s[cKDTree(K[s]).query(K[z])[1]]; print(nome,'vértices embutidos',z.sum(),'de',n)
    for q in VL: b=(VL[q][I]*w[...,None]).sum(1)/np.maximum(t,1e-9)[:,None]; b[z]=VL[q][j]; VL[q]=b
suaviza('V',VL); suaviza('W',VW)
grava(bpy.data.objects['L'],kl,'L'); grava(bpy.data.objects['V'],kv,'V'); grava(bpy.data.objects['W'],kw,'W',VW)
for (c,m,modo),b in casa.M.items():          # peças enterradas: sem luz calculada, direto de casa.py
    if c!='subsolo': continue
    P=[];N=[];I=[]
    for f in b['f']:
        o=len(P); q=[b['v'][i] for i in f]; n=np.append(np.round(casa.nrm(q)*127),0); P+=q; N+=[n]*len(q)
        for k in range(1,len(q)-1): I+=[o,o+k,o+k+1]
    H['malhas'].append(dict(c=c,m=m,modo='V',p=put(np.array(P,np.float32)),n=put(np.array(N,np.int8)),i=put(np.array(I,np.uint32)),b=4))
for (c,m,modo),b in casa.M.items():
    if modo!='G': continue
    P=[];I=[]
    for f in b['f']: o=len(P); P+=[b['v'][i] for i in f]; I+=[o,o+1,o+2,o,o+2,o+3]
    P=np.array(P,np.float32); N=[]
    for k in range(0,len(P),4): n=casa.nrm(P[k:k+4]); N+=[np.append(np.round(n*127),0)]*4
    H['malhas'].append(dict(c=c,m=m,modo='G',p=put(P),n=put(np.array(N,np.int8)),i=put(np.array(I,np.uint16)),b=2))
# vegetação enxuta p/ o navegador
casa.VEG.clear()
casa.arvore('arv1',3,6.2,1.0,3600,.23); casa.arvore('arv2',11,5.4,.9,3000,.22); casa.arvore('longe',21,8.5,1.75,2400,.40); casa.arvore('longe2',21,8.5,1.75,650,.72)
casa.moita('buxo',31,420,.36,.62,.11); casa.moita('capim',32,90,0,0,.75,.02,True); casa.moita('forra',33,150,.30,.20,.13,.6)
for n,v in casa.VEG.items():
    V=v['v'].astype(np.float32); F=np.array(v['f'],np.uint16); d=dict(p=put(V),i=put(F))
    if v['tr']:
        for (p,q,r,r2) in v['tr']:
            if r>(.035 if n=='longe' or n=='longe2' else .012): casa.tubo('x','x',p,q,r,5,'V',r2,False)
        b=casa.M.pop(('x','x','V')); d['tp']=put(np.array(b['v'],np.float32)); d['ti']=put(np.array([t for f in b['f'] for t in((f[0],f[1],f[2]),(f[0],f[2],f[3]))],np.uint16))
    H['veg'][n]=d
lg=sorted(casa.LONGE,key=lambda i:np.hypot(i[1]-3.5,i[3]-8)); H['inst']=[list(i) for i in casa.INST]; H['longe']=[[round(x,2) if not isinstance(x,str) else x for x in i] for i in lg]
h=json.dumps(H,separators=(',',':')).encode(); h+=b' '*((4-len(h)%4)%4)
raw=np.array([len(h)],np.uint32).tobytes()+h+bytes(buf); open(f'{OUT}/casa.bin.gz','wb').write(gzip.compress(raw,9)); print('bin',len(raw)/1e6,os.path.getsize(f'{OUT}/casa.bin.gz')/1e6)
os.system(f'ls -la {OUT}')
