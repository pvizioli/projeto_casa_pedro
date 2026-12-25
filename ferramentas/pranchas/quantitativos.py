# Quantidades medidas em casa.py (as mesmas medidas das pranchas e do 3D). Uso: quantitativos.py
import sys,os,math,json; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../render'))
import casa as c
def area_liq(w):
    """área de uma face da parede, sem os vãos (topo pode acompanhar o telhado)"""
    n=max(40,int(w['L']*40)); A=0; ds=(w['s1']-w['s0'])/n; ux=(w['x2']-w['x1'])/w['L']
    for i in range(n):
        s=w['s0']+(i+.5)*ds; t=w['yb'](w['x1']+ux*s); y=max(0,t-w['ya'])
        for v in w['vaos']:
            if v['a']<=s<=v['b']: y-=max(0,min(t,v['y1'])-max(w['ya'],v['y0']))
        A+=max(0,y)*ds
    return A
def medir():
    Q={}; so=lambda f:sum(area_liq(w) for w in c.PAR if f(w))
    ext=lambda w:w['t']>=.12; Q['monolev']=so(ext); Q['lightwall']=so(lambda w:w['t']<.12)
    Q['lightwall_terreo']=so(lambda w:w['t']<.12 and w['c']=='terreo'); Q['faixa_liq']=sum((b-a)*(q-r) for a,b,r,q in c.FAIXA)
    Q['guarda_mez']=sum(math.hypot(w['x2']-w['x1'],w['z2']-w['z1']) for w in c.MAPA['paredes'] if w.get('vidro'))
    V={}
    vistos=set()
    for w in c.PAR:
        ux,uz=(w['x2']-w['x1'])/w['L'],(w['z2']-w['z1'])/w['L']
        for v in w['vaos']:
            k=(v.get('id'),round(w['x1']+ux*v['a'],2),round(w['z1']+uz*v['a'],2),v['y0']); 
            k2=(v.get('id'),round(w['x1']+ux*(v['a']+v['b'])/2,2),round(w['z1']+uz*(v['a']+v['b'])/2,2),round(v['y0'],2))
            if k2 in vistos: continue
            vistos.add(k2); d=V.setdefault(v.get('id'),[0,0]); d[0]+=1; d[1]+=(v['b']-v['a'])*(v['y1']-v['y0'])
    Q['vaos']={k:(n,round(a,2)) for k,(n,a) in sorted(V.items())}
    T=c.TB; Q['tubo_enterrado']=T['n']*(T['xc']-T['xm'] if False else T['xc']-T['xm'])
    return Q
if __name__=='__main__':
    print(json.dumps(medir(),indent=1,ensure_ascii=False,default=float))
