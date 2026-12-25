# Linhas visíveis e linhas de corte tiradas da própria malha do 3D (casa.py). Nenhuma vista é redesenhada à mão.
import sys, math, numpy as np
sys.path.insert(0,__file__.rsplit('/',2)[0]+'/render')
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import casa, moveis
IX={'x':(2,1,0),'z':(0,1,2),'y':(0,2,1)}           # eixo de visada -> (u,v,profundidade)
def malha(filtro,mv=False):
    V=[];F=[];M=[];o=0
    for (c,m,modo),b in [*casa.M.items(),*(casa.MV.items() if mv else ())]:
        if not filtro(c,m,modo): continue
        V+=b['v']; F+=[[i+o for i in f] for f in b['f']]; M+=[(c,m)]*len(b['f']); o+=len(b['v'])
    return np.array(V,float),F,M
def projeta(eixo,corte,sent,filtro,mv=False,ate=60,pred=None,passo=.05,salto=.012,ang=18,finos=()):
    """vista ortográfica a partir do plano `eixo`=corte, olhando no sentido `sent` (+1/-1). Devolve segmentos (u1,v1,u2,v2) por peso."""
    V,F,M=malha(filtro,mv); T=BVHTree.FromPolygons([tuple(v) for v in V],F,epsilon=0); U,W_,D=IX[eixo]; d=np.zeros(3); d[D]=sent; dv=Vector(d); cosA=math.cos(math.radians(ang))
    A=set()
    for f in F:
        for i,a in enumerate(f):
            b=f[(i+1)%len(f)]; pa,pb=V[a],V[b]
            if (pa[D]-corte)*sent<-1e-4 and (pb[D]-corte)*sent<-1e-4: continue
            if math.hypot(pa[U]-pb[U],pa[W_]-pb[W_])<.004: continue
            ka,kb=tuple(np.round(pa,3)),tuple(np.round(pb,3)); A.add((min(ka,kb),max(ka,kb)))
    cache={}
    def tiro(u,v):
        o=[0,0,0]; o[U]=u; o[W_]=v; o[D]=corte+sent*1e-4; h=T.ray_cast(Vector(o),dv,ate); return h
    out={'forte':[],'media':[],'fina':[]}; visto=set()
    for a,b in A:
        a=np.array(a);b=np.array(b); du,dv_=b[U]-a[U],b[W_]-a[W_]; L=math.hypot(du,dv_); n=max(1,math.ceil(L/passo)); px,py=-dv_/L*.0035,du/L*.0035; run=None
        def fecha(r,t1):
            if r: q=(a[U]+du*r[0],a[W_]+dv_*r[0],a[U]+du*t1,a[W_]+dv_*t1); out[r[1]].append(q)
        for k in range(n):
            t=(k+.5)/n; p=a+(b-a)*t; dep=(p[D]-corte)*sent; peso=None
            if 0<=dep<ate and (pred is None or pred(p)):
                h1=tiro(p[U]+px,p[W_]+py); h2=tiro(p[U]-px,p[W_]-py); d1=h1[3] if h1[0] else 99; d2=h2[3] if h2[0] else 99; dm=min(d1,d2)
                if abs(dep-dm)<.02 or (abs(dep-dm)<.05 and abs(d1-d2)>.05):
                    if abs(d1-d2)>.12: peso='forte'
                    elif abs(d1-d2)>salto: peso='media'
                    elif d1<98 and d2<98:
                        if abs(h1[1].dot(h2[1]))<cosA: peso='media'
                        elif M[h1[2]][1]!=M[h2[2]][1]: peso='fina'
                    if peso and (M[h1[2]][1] if d1<=d2 and h1[0] else M[h2[2]][1] if h2[0] else '') in finos: peso='fina'
            if peso:
                key=(round((a[U]+du*t)*250),round((a[W_]+dv_*t)*250),round(math.degrees(math.atan2(dv_,du))%180/4))
                if key in visto: peso=None
                else: visto.add(key)
            if peso!=(run[1] if run else None): fecha(run,k/n); run=(k/n,peso) if peso else None
        fecha(run,1)
    return {k:junta(v) for k,v in out.items()}
def junta(S,tol=.004):
    """emenda segmentos colineares e contíguos"""
    G={}
    for x1,y1,x2,y2 in S:
        a=math.atan2(y2-y1,x2-x1)%math.pi; a=0 if math.pi-a<1e-3 else a; r=-x1*math.sin(a)+y1*math.cos(a); G.setdefault((round(a*300),round(r/tol)),[]).append((a,x1,y1,x2,y2))
    O=[]
    for L in G.values():
        a=L[0][0]; c,s=math.cos(a),math.sin(a); r=-L[0][1]*s+L[0][2]*c; I=sorted(sorted((x1*c+y1*s,x2*c+y2*s)) for _,x1,y1,x2,y2 in L); cur=I[0][:]
        for i in I[1:]:
            if i[0]<=cur[1]+.012: cur[1]=max(cur[1],i[1])
            else: O.append((cur,r,c,s)); cur=i[:]
        O.append((cur,r,c,s))
    return [(p[0]*c-r*s,p[0]*s+r*c,p[1]*c-r*s,p[1]*s+r*c) for p,r,c,s in O]
def fatia(eixo,corte,filtro,mv=False):
    """segmentos em que o plano corta as malhas escolhidas"""
    V,F,M=malha(filtro,mv); U,W_,D=IX[eixo]; S=[]
    for f in F:
        q=[]; 
        for i,a in enumerate(f):
            p1,p2=V[a],V[f[(i+1)%len(f)]]; e1,e2=p1[D]-corte,p2[D]-corte
            if (e1<=0)!=(e2<=0): t=e1/(e1-e2); q.append(p1+(p2-p1)*t)
        if len(q)==2 and math.hypot(q[0][U]-q[1][U],q[0][W_]-q[1][W_])>.002: S.append((q[0][U],q[0][W_],q[1][U],q[1][W_]))
    return junta(S)
def paredes_corte(eixo,corte):
    """retângulos cheios de parede no plano: lista (u0,u1,y0,y1a,y1b,espessura,transversal?)"""
    O=[]
    for w in casa.PAR:
        ux,uz=(w['x2']-w['x1'])/w['L'],(w['z2']-w['z1'])/w['L']
        if eixo=='z':   p0,du,q0,dq=w['z1'],uz,w['x1'],ux
        else:           p0,du,q0,dq=w['x1'],ux,w['z1'],uz
        if abs(du)<1e-6:                                 # parede paralela ao plano
            if abs(p0-corte)<w['t']/2-1e-4: O.append(dict(par=w,paralela=True))
            continue
        s=(corte-p0)/du
        if not(w['s0']-1e-6<=s<=w['s1']+1e-6): continue
        X=w['x1']+ux*s; top=w['yb'](X); Y=[(w['ya'],top)]
        for v in w['vaos']:
            if v['a']-1e-6<s<v['b']+1e-6:
                N=[]
                for a,b in Y:
                    if v['y1']<=a or v['y0']>=b: N.append((a,b)); continue
                    if v['y0']>a: N.append((a,v['y0']))
                    if v['y1']<b: N.append((v['y1'],b))
                Y=N
        for a,b in Y:
            if b-a>.01: O.append(dict(u0=q0-w['t']/2,u1=q0+w['t']/2,y0=a,y1=b,t=w['t'],par=w,topo=abs(b-top)<1e-6))
    return O
