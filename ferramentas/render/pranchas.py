# Gera F-02..F-07, F-10, F-14 e F-15 a partir de casa.py (mesma fonte do 3D) e grava em blueprints.html
import casa, math, re, html
L,D,A,G,C,V,B='#DCEBFF','#8FC1EE','#FFD166','#7FD4A6','#7FD4FF','#BFEBD2','#0E3A6B'
f2=lambda v:f'{v:.2f}'.replace('.',',')
P2,GES,GB,FC=casa.P2,casa.GES,casa.GB,casa.FC
ySO,yNE,topo=casa.ySO,casa.yNE,casa.topo
class S:
    def __init__(s,fx,fy): s.o=[]; s.fx=fx; s.fy=fy
    def ln(s,x1,y1,x2,y2,c=L,w=1,dash=None,op=None): s.o.append(f'<line x1="{s.fx(x1):.1f}" y1="{s.fy(y1):.1f}" x2="{s.fx(x2):.1f}" y2="{s.fy(y2):.1f}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+(f' opacity="{op}"' if op else '')+'/>')
    def re(s,x1,y1,x2,y2,c=L,w=1,fill='none',dash=None,op=None):
        a,b=sorted((s.fx(x1),s.fx(x2))); p,q=sorted((s.fy(y1),s.fy(y2))); s.o.append(f'<rect x="{a:.1f}" y="{p:.1f}" width="{b-a:.1f}" height="{q-p:.1f}" fill="{fill}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+(f' opacity="{op}"' if op else '')+'/>')
    def po(s,pts,c=L,w=1,fill='none',dash=None,fecha=True): s.o.append(f'<{"polygon" if fecha else "polyline"} points="'+' '.join(f'{s.fx(x):.1f},{s.fy(y):.1f}' for x,y in pts)+f'" fill="{fill}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def ci(s,x,y,r,c=L,w=1,fill='none'): s.o.append(f'<circle cx="{s.fx(x):.1f}" cy="{s.fy(y):.1f}" r="{r}" fill="{fill}" stroke="{c}" stroke-width="{w}"/>')
    def tx(s,x,y,t,fs=6.2,c=L,anc='middle',rot=0,b=0,cls=None,ls=None,px=False):
        X,Y=(x,y) if px else (s.fx(x),s.fy(y))
        s.o.append(f'<text x="{X:.1f}" y="{Y:.1f}" font-size="{fs}" fill="{c}" text-anchor="{anc}"'+(f' transform="rotate({rot} {X:.1f} {Y:.1f})"' if rot else '')+(' font-weight="600"' if b else '')+(f' class="{cls}"' if cls else '')+(f' letter-spacing="{ls}"' if ls else '')+f'>{html.escape(t)}</text>')
    def no(s,x,y,n,c=A): s.ci(x,y,6.5,c,1.1,'rgba(9,41,71,0.85)'); s.tx(s.fx(x),s.fy(y)+2.6,str(n),7,c,b=1,px=True)
    def cota(s,x1,y1,x2,y2,t=None,off=0,c=D,fs=6.2,lado=1):
        """cota reta em unidades reais; off em px para fora"""
        X1,Y1,X2,Y2=s.fx(x1),s.fy(y1),s.fx(x2),s.fy(y2); hz=abs(Y1-Y2)<.5
        if hz: Y1=Y2=Y1+off
        else: X1=X2=X1+off
        s.o.append(f'<line x1="{X1:.1f}" y1="{Y1:.1f}" x2="{X2:.1f}" y2="{Y2:.1f}" stroke="{c}" stroke-width="0.7"/>')
        for X,Y in((X1,Y1),(X2,Y2)): s.o.append(f'<line x1="{X-2.2:.1f}" y1="{Y+2.2:.1f}" x2="{X+2.2:.1f}" y2="{Y-2.2:.1f}" stroke="{c}" stroke-width="1"/>')
        t=t or f2(math.hypot(x2-x1,y2-y1))
        if hz: s.tx((X1+X2)/2,Y1-2.6,t,fs,c,px=True)
        else: s.tx(X1-2.8*lado if lado>0 else X1+7,(Y1+Y2)/2,t,fs,c,rot=-90,px=True)
def svg(o,h=700,defs=''): return f'<svg viewBox="0 0 560 {h}" preserveAspectRatio="xMidYMid meet">\n<defs>{defs}</defs>\n'+'\n'.join(o)+'\n</svg>'
HAT=lambda i,c,op=.5,sp=8:f'<pattern id="{i}" width="{sp}" height="{sp}" patternTransform="rotate(45)" patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="{sp}" stroke="{c}" stroke-width="0.8" opacity="{op}"/></pattern>'
DEFS=lambda n:HAT(f'hv{n}',G,.45)+HAT(f'ha{n}',A,.45,11)+HAT(f'hd{n}',D,.4)+HAT(f'hc{n}',L,.6,4)

# ------------------------------------------------ PLANTAS
def planta(andar,n):
    K=33; s=S(lambda x:168+K*x,lambda z:92+K*z); nv=0 if andar=='t' else P2
    H=lambda k:f'url(#{k}{n})'
    if andar=='t':
        s.re(3.45,-1.6,8.5,-1.06,G,.5,H('hv')); s.re(7.375,.875,8.54,4.83,G,.5,H('hv')); s.re(-1.5,5.575,-.075,15.5,D,0,'rgba(220,235,255,0.05)')
        s.re(-.075,13.075,7.375,15.5,D,1,H('hd'),'6 4'); s.re(7.375,9.075,8.38,12.93,D,0,H('hd'))
    else:
        s.re(3.62,.075,7.225,7.69,A,0,H('ha')); s.re(7.375,9.0,8.38,12.93,D,0,H('hd')); s.re(7.375,.8,8.5,9.0,G,0,H('hv'))
    # escada
    zp,zt=casa.ZP,casa.ZT
    for i in range(18):
        z=zp-i*casa.run; alto=(i+1)*casa.dh; s.ln(3.62,z,4.52,z,L,.9,None if (andar=='s' or alto<1.6) else '2.5 1.5')
    s.re(3.62,zt,4.52,zp,L,.9); s.re(3.59,casa.ZL,4.52,zt,L,.9)
    s.ln(4.07,zp-.1,4.07,zt+.12,A,1.1); s.po([(3.97,zt+.32),(4.07,zt+.1),(4.17,zt+.32)],A,1.1,fecha=False); s.tx(4.07,zp+.24,'SOBE' if andar=='t' else 'DESCE',5.8,A,b=1)
    if andar=='t': s.po([(3.55,4.72),(3.95,4.60),(4.15,4.80),(4.6,4.66)],L,1,fecha=False)
    # paredes
    for w in casa.MAPA['paredes']:
        if w['a'] not in(andar,'x'): continue
        Lg=math.hypot(w['x2']-w['x1'],w['z2']-w['z1']); ux,uz=(w['x2']-w['x1'])/Lg,(w['z2']-w['z1'])/Lg; t=w['t']; cor=V if abs(t-.09)<.001 else L
        def seg(a,b,m,c,ww): s.ln(w['x1']+ux*a-uz*m,w['z1']+uz*a+ux*m,w['x1']+ux*b-uz*m,w['z1']+uz*b+ux*m,c,ww)
        if w['a']=='x':
            if abs(ux)<.01: s.ln(w['x1'],-1.75,w['x1'],15.95,A,2)
            continue
        if w.get('vidro'): seg(0,Lg,0,C,1.6); continue
        ex=t/2 if t>.1 else 0; k=-ex
        for v in sorted(w['vaos'],key=lambda v:v['a']):
            if v['y1']<nv+.3 or v['y0']>nv+2.6: continue
            a,b=v['a'],v['b']; seg(k,a,0,cor,K*t); k=b
            if v['v']:
                alto=v['y0']>nv+1.4
                for m in(-t/2+.012,t/2-.012): s.ln(w['x1']+ux*a-uz*m,w['z1']+uz*a+ux*m,w['x1']+ux*b-uz*m,w['z1']+uz*b+ux*m,L,.7)
                if v['co']:
                    N=max(2,round((b-a)/.9)); 
                    for i in range(N): seg(a+(b-a)*i/N,a+(b-a)*(i+1)/N,.02*(1 if i%2 else -1),C,1.5)
                else: s.ln(w['x1']+ux*a,w['z1']+uz*a,w['x1']+ux*b,w['z1']+uz*b,C,1.8,'3 1.8' if alto else None)
            elif not v['p']:
                p=b if v['pv'] else a; q=a if v['pv'] else b; r=b-a; l=v['l']; nx,nz=uz*1,-ux*1
                hx,hz=w['x1']+ux*p,w['z1']+uz*p; ox,oz=w['x1']+ux*q,w['z1']+uz*q; ex_,ez_=hx+nx*l*r,hz+nz*l*r
                if (w['x1'],w['z1'],v['a'])==(3.5,0,1.0): ex_,ez_=hx+r,hz    # porta de entrada abre para a sala
                if (w['x1'],w['z1'])==(3.5,5.5): ex_,ez_=hx,hz+r
                s.ln(hx,hz,ex_,ez_,A,1.3); sw=1 if ((s.fx(ex_)-s.fx(hx))*(s.fy(oz)-s.fy(hz))-(s.fy(ez_)-s.fy(hz))*(s.fx(ox)-s.fx(hx)))>0 else 0
                s.o.append(f'<path d="M{s.fx(ex_):.1f},{s.fy(ez_):.1f} A{K*r:.1f},{K*r:.1f} 0 0 {sw} {s.fx(ox):.1f},{s.fy(oz):.1f}" fill="none" stroke="{A}" stroke-width="0.7"/>')
        seg(k,Lg+ex,0,cor,K*t)
    F=lambda *r,c=D,w=.9,d=None: s.re(r[0],r[2],r[1],r[3],c,w,'none',d)
    vaso=lambda x,z,dx,dz:(s.re(x,z-.18 if dx else z,x+dx*.16 if dx else x+.18,z+.18 if dx else z+dz*.16,D,.8) if dx else s.re(x-.18,z,x+.18,z+dz*.16,D,.8), s.o.append(f'<ellipse cx="{s.fx(x+dx*.34):.1f}" cy="{s.fy(z+dz*.34):.1f}" rx="{K*(.22 if dx else .17):.1f}" ry="{K*(.17 if dx else .22):.1f}" fill="none" stroke="{D}" stroke-width="0.8"/>'))
    def amb(x,z,nome,*lin,fs=9,c=L,rot=0,cor2=D):
        X,Y=s.fx(x),s.fy(z)
        if rot: 
            s.tx(X,Y,nome,fs,c,rot=rot,b=1,cls='ttl',px=True); [s.tx(X+8+7*i,Y,t,5.8,cor2,rot=rot,px=True) for i,t in enumerate(lin)]
        else: s.tx(X,Y,nome,fs,c,b=1,cls='ttl',px=True); [s.tx(X,Y+9+7.6*i,t,6,cor2,px=True) for i,t in enumerate(lin)]
    if andar=='t':
        s.ln(-1.42,0,3.42,0,A,2.4,'7 4'); s.ln(-.075,7.72,7.225,7.72,D,1,'6 4')
        s.ln(3.5,-1,8.5,-1,G,4.5,'3 2.4')
        F(1.98,4.82,10,11.3,c=L,w=1.2); F(2.35,3.15,10.38,10.88); [s.ci(x,z,3,D,.7) for x in(3.75,4.33) for z in(10.43,10.87)]
        F(6.62,7.225,8.0,11.15); F(6.5,7.22,12.15,12.92,d='3 2'); s.tx(6.86,12.58,'GEL.',5.6,D); F(.077,.677,7.05,10.45,c=V,w=1.4); [s.ln(.077,7.05+i*3.4/7,.677,7.05+i*3.4/7,V,.6) for i in range(1,7)]
        s.tx(.40,8.75,'DESPENSA · ARMÁRIO 3,40 × 0,60',5.4,V,rot=-90)
        vaso(.95,5.575,0,1); F(.075,.50,6.02,6.92); s.ci(.29,6.5,5,D,.8); vaso(1.455,12.55,-1,0); F(.075,.55,11.45,12.35); s.ci(.31,11.9,5.5,D,.8); s.ln(.1,11.24,1.42,11.24,D,1.4); s.ci(.6,10.9,4,D,.7)
        F(5.52,7.22,13.08,13.70); s.ci(5.97,13.38,4,D,.7); [s.ci(x,z,2,D,.7) for x in(6.68,6.92) for z in(13.28,13.48)]
        F(7.42,8.42,14.3,15.3,c=A,w=1.4); s.ci(7.98,14.8,5,A,1); s.tx(7.92,15.62,'CHURRASQ.',5.4,A)
        F(7.62,8.22,12.3,12.92,c=C); s.tx(7.92,12.7,'MÁQ',5,C); F(7.86,8.37,10.5,11.3); [s.ci(-1.05,z,13,D,.8) for z in(14.1,15.35)]; s.tx(-1.0,16.05,'cisternas',5.4,D)
        amb(.9,2.6,'GARAGEM','4,85 × 5,35 livres','pé-direito 3,00',fs=10); amb(5.95,2.3,'SALA','pé-direito duplo','2,70 livres ao','lado da escada',fs=10); amb(2.55,6.35,'FLEX','2,0 × 2,2',fs=7.5)
        amb(5.95,6.3,'JANTAR',fs=9); amb(4.3,8.9,'COZINHA','pé-direito 2,72',fs=10); s.tx(3.4,11.62,'ILHA 2,80 × 1,30',5.8,D); amb(.80,7.0-.35,'',fs=5); s.tx(1.12,6.62,'LAVABO',5.4,L,b=1); s.tx(.98,12.05,'BANHO',5.4,L,b=1)
        amb(3.3,14.3,'VARANDA GOURMET','sob o balanço de 2,50 · sem pilares',fs=9); amb(7.9,2.9,'JARDIM DE INVERNO','1,20 × 4,10 · descoberto',fs=6.2,rot=-90,c=G); amb(7.9,6.9,'LUZ 2 · VARAL','1,20 × 4,10 · descoberto',fs=6.2,rot=-90,c=G); amb(7.72,10.0,'LAVAND.',fs=5.6,rot=-90)
        amb(-.72,9.6,'ACESSO LATERAL 1,50',fs=6.2,rot=-90,c=D); s.tx(1.0,-.32,'VÃO LIVRE 5,00 · VIGA METÁLICA',6,A); s.tx(6.0,-1.28,'COBOGÓ h=3,00',6,G)
        s.tx(3.2,1.48,'ENTRADA',6,A,anc='end',b=1)
        for x,z,i,c in((5.4,.42,1,C),(-.9,.42,2,A),(5.0,4.0,3,A),(2.15,1.45+.55,4,A),(6.95,3.7,5,C),(1.02,9.6,9,V),(5.35,11.9,10,L),(7.0,14.75,13,A),(2.0,-.0+4.95,17,V),(7.9,1.25,6,G),(3.05,5.0,7,D),(6.2,7.45,8,A),(1.25,11.0,12,D),(7.92,13.35,14,C),(.6,15.1,15,D),(1.45,13.75,16,A)): s.no(x,z,i,c)
    else:
        [s.ln(*q,C,1.8) for q in((0,13.08,0,15.5),(7.3,13.08,7.3,15.5),(0,15.5,7.3,15.5))]
        F(-1.425,-.95,3.10,4.35); s.ci(-1.19,3.72,5.5,D,.8); vaso(-1.425,2.58,1,0); s.ln(-1.4,4.575,-.07,4.575,D,1.4); s.ci(-.75,5.05,4,D,.7)
        F(6.8,7.225,10.95,12.75); [s.ci(7.0,z,5.5,D,.8) for z in(11.4,12.3)]; vaso(7.225,9.10,-1,0); s.ln(5.96,8.765,7.22,8.765,D,1.4); s.ci(6.6,8.15,4,D,.7)
        F(5.225,5.855,7.785,9.455,c=V); s.ci(5.55,8.55,5,D,.8); s.tx(5.55,9.22,'FRIG.',5,D)
        F(4.55,5.15,10.6,12.98,c=V,d='3 2'); [s.ln(4.55,10.6+i*.476,5.15,10.6+i*.476,V,.5) for i in range(1,5)]
        F(2.4,4.44,10.75,12.35,c=D,d='3 2'); s.tx(3.35,11.6,'cama 1,60',5.6,D)
        s.ln(4.0,.1,4.0,7.7,C,.8,'5 3'); s.tx(4.72,6.7,'projeção do lanternim',5.6,C,rot=-90)
        s.ln(0,13,7.3,13,A,1,'8 3 2 3'); s.tx(2.1,12.9,'TR4 (oculta no forro)',5.6,A); s.ln(5.95,9.5,7.22,9.5,A,1,'8 3 2 3'); s.tx(6.58,9.42,'TR3',5.2,A)
        F(7.45,8.32,11.95,12.75,c=C); s.ci(7.95,10.55,9.5,C,.8); s.tx(7.9,12.45,'B. CALOR',5,C)
        amb(1.0,1.15,'MEZANINO','14,6 m² · janela alta 4,00 × 0,60',fs=10); s.tx(-.36,3.45,'BANHO',6,L,b=1); s.tx(-.36,3.67,'4,5 m²',5.6,D); amb(1.25,6.6,'QUARTO','2,41 × 5,91','14,2 m²',fs=10); amb(3.04,6.5,'CORREDOR 1,05',fs=6,rot=-90)
        amb(5.95,4.4,'VAZIO','pé-direito duplo',fs=10); amb(4.42,8.35,'COPA','3,8 m²',fs=8); amb(1.2,10.7,'SUÍTE',fs=11); s.tx(1.2,11.0,'32,5 m² com a sacada',6,D); s.tx(1.2,11.25,'pé-direito 2,70',6,D)
        s.tx(5.62,11.9,'CLOSET 1,31 × 3,46',5.8,L,rot=-90,b=1); s.tx(6.32,11.4,'BANHO 6,6 m²',5.8,L,rot=-90,b=1)
        amb(3.4,14.35,'SACADA INTEGRADA','7,15 × 2,43 · mureta 1,00 + vidro com película até o forro',fs=9); s.tx(7.62,10.2,'TÉCNICA',5.4,L,rot=-90,b=1); amb(7.9,5.0,'FAIXA DE LUZ — SEM TELHADO',fs=5.8,rot=-90,c=G)
        for x,z,i,c in((5.4,.42,1,C),(5.0,2.6,2,A),(2.9,.42,3,C),(6.95,3.0,4,C),(.55,8.7,7,C),(3.95,9.15,8,V),(3.0,9.98,9,A),(6.2,12.7,12,C),(6.9,8.35,11,C),(.6,14.95,14,C),(6.6,6.9,5,A),(.55,5.0,6,L),(-.35,2.45,10,L),(6.6,14.95,13,C)): s.no(x,z,i,c)
    s.tx(280,12,'FRENTE (NOROESTE / RUA)' ,8,G,ls=3,px=True); s.tx(66,s.fy(8.5),'DIVISA — VIELA (SUDOESTE)',7,G,rot=-90,px=True); s.tx(526,s.fy(8.5),'DIVISA — VIZINHO (NORDESTE)',7,D,rot=-90,px=True)
    s.o.append(f'<g transform="translate(52,62)"><circle r="14" fill="none" stroke="{L}" stroke-width="1"/><path d="M8,-8 L-7,1 L-1,1 L-1,7 Z" fill="{L}"/><text x="12" y="-12" font-size="8" font-weight="600" fill="{L}">N</text></g>')
    # cotas externas
    yb=16.1; zs=[0,5.5,13,15.5] if andar=='t' else [0,2.1,5.5,9.5,13,15.5]
    for a,b in zip([-1.5,0,7.3],[0,7.3,8.5]): s.cota(a,yb,b,yb,off=14)
    if andar=='t':
        for a,b in((-1.5,3.5),(3.5,7.3)): s.cota(a,-1.75,b,-1.75,off=-6)
        for a,b in((0,1),(1,1.9),(1.9,6.66)): s.cota(8.9,a,8.9,b,off=2,lado=1,c=A)
        s.tx(s.fx(8.9)+12,s.fy(1.45),'porta',5.2,A,rot=-90,px=True); s.tx(s.fx(8.9)+12,s.fy(4.3),'escada: 17 pisos de 0,28',5.2,A,rot=-90,px=True)
    else:
        for a,b in((-1.5,2.5),(2.5,3.59),(3.59,7.3)): s.cota(a,-.55,b,-.55,off=-4)
        for a,b in((0,4.5),(4.5,5.9),(5.9,7.3)): s.cota(a,yb,b,yb,off=0)
    for a,b in zip(zs,zs[1:]): s.cota(-1.95,a,-1.95,b,off=-4)
    return svg(s.o,680,DEFS(n))

# ------------------------------------------------ CORTES
def telha(s,x0,x1,passos=2,c=L): 
    for a,b in((x0,4.0),(4.0,x1)):
        if b<=a: continue
        f=ySO if b<=4 else yNE; s.po([(a,f(a)),(b,f(b)),(b,f(b)+.09),(a,f(a)+.09)],c,1.2,'rgba(220,235,255,0.25)')
def trel(s,sub=.145,dash=None,c=A,w=1.2):
    for xa,xb,f,n in((.09,3.93,ySO,5),(4.12,7.21,yNE,4)):
        for o in(0,-.4): s.ln(xa,f(xa)-sub+o,xb,f(xb)-sub+o,c,w+.8,dash)
        for i in range(n):
            a,b=xa+(xb-xa)*i/n,xa+(xb-xa)*(i+1)/n; q=(0,-.4) if i%2 else (-.4,0); s.ln(a,f(a)-sub+q[0],b,f(b)-sub+q[1],c,w*.7,dash); s.ln(a,f(a)-sub,a,f(a)-sub-.4,c,w*.6,dash)
    for a,b in((0,0),(-.4,-.4),(-.4,0)): s.ln(3.93,ySO(3.93)-sub+a,4.12,yNE(4.12)-sub+b,c,w,dash)
def cortes(n):
    K=35; o=[]
    # AA — z=1,45, visto da rua (NE à esquerda)
    s=S(lambda x:392-K*x-20,lambda y:322-K*y)
    s.tx(280,20,'CORTE AA — PELA ENTRADA E PELO PATAMAR DA ESCADA · VISTO DA RUA',8,L,ls=1.5,px=True)
    R=lambda x1,y1,x2,y2,c=L:s.re(x1,y1,x2,y2,c,1,f'url(#hc{n})')
    s.ln(-2.3,0,9.2,0,L,2); s.re(-1.6,-.18,7.4,0,L,.8,f'url(#hc{n})')
    R(-1.575,0,-1.425,ySO(-1.5)+.13); R(3.425,2.1,3.575,3.0); R(7.225,0,7.375,.15); R(7.225,5.0,7.375,yNE(7.3)); s.re(7.28,.15,7.32,5.0,C,1.2); R(8.54,0,8.66,2.97)
    R(-1.425,3.0,3.59,3.15); s.re(3.59,3.105,4.52,3.15,A,1,A); [s.ln(4.52,3.15,4.52,4.21,L,.9)]
    for i in range(17): s.ln(3.62,(i+1)*casa.dh,4.52,(i+1)*casa.dh,D,.7)
    s.ln(3.64,0,3.64,3.05,D,.8); s.ln(4.5,0,4.5,3.05,D,.8)
    s.ln(3.5,0,3.5,2.1,A,1.2,'3 2'); telha(s,-1.2,7.72); s.re(4.0-.02,yNE(4)+.1,4.02,ySO(4),C,1,'rgba(127,212,255,0.35)')
    s.re(-1.425,ySO(-1.2)-.17,-1.2,ySO(-1.2),A,1.3); trel(s,dash='4 2')
    s.po([(-1.425,casa.wood(-1.425)),(3.05,casa.wood(3.05)),(3.05,ySO(3.05))],A,1.2,dash='5 3',fecha=False); s.po([(4.1,yNE(4.1)),(4.1,casa.wood(4.1)),(7.225,casa.wood(7.225))],A,1.2,dash='5 3',fecha=False)
    s.re(-1.0,5.0,3.0,5.6,C,.8,dash='4 2'); s.tx(1.0,5.24,'janela alta 4,00 × 0,60 (fachada, atrás)',5.6,C)
    s.tx(1.0,1.5,'GARAGEM',10,b=1,cls='ttl'); s.tx(1.0,4.3,'MEZANINO',10,b=1,cls='ttl'); s.tx(5.9,2.6,'SALA',10,b=1,cls='ttl'); s.tx(5.9,2.3,'pé-direito duplo',6,D); s.tx(8.0,1.7,'JARDIM',5.6,G,rot=-90)
    s.cota(-1.95,0,-1.95,3.0,off=8,lado=-1); s.cota(-1.95,3.15,-1.95,ySO(-1.5)+.13,off=8,lado=-1); s.cota(9.0,0,9.0,ySO(4)+.09,off=-6); s.cota(4.85,0,4.85,3.1,off=0,c=A); s.cota(-1.5,-.0,3.5,0,'5,00 garagem',off=22); s.cota(3.5,0,7.3,0,'3,80 sala',off=22); s.cota(4.0,yNE(4)+.0,4.0,ySO(4),'0,90',off=-14,c=C)
    s.cota(3.05,ySO(3.05)+.35,4.1,ySO(3.05)+.35,'poço de luz 1,05',off=-14,c=A,fs=5.6)
    for x,y,i,c in((4.45,7.55,1,C),(.6,7.05,2,L),(1.8,5.95,4,A),(-.6,3.36,5,L),(-1.1,6.62,6,A)): s.no(x,y,i,c)
    # BB — z=11
    b=S(lambda x:392-K*x-20,lambda y:652-K*y); R=lambda x1,y1,x2,y2,c=L:b.re(x1,y1,x2,y2,c,1,f'url(#hc{n})')
    b.tx(280,366,'CORTE BB — PELA SUÍTE, CLOSET E BANHEIRO · ALTURAS LIVRES SOB A TRELIÇA',8,L,ls=1.5,px=True)
    b.ln(-2.3,0,9.2,0,L,2); b.re(-.075,-.18,8.5,0,L,.8,f'url(#hc{n})')
    R(-.075,0,.075,3.15); R(-.075,3.15,.075,ySO(0)); R(7.225,0,7.375,3.15); R(7.225,3.15,7.375,yNE(7.3)); R(8.38,0,8.5,yNE(8.44)); R(1.455,0,1.545,FC); R(4.455,3.15,4.545,GES); R(5.855,3.15,5.945,GB); b.re(-1.72,0,-1.6,2.97,A,1.2)
    R(-.075,3.0,7.3,3.15); R(7.375,3.0,8.44,3.15); b.ln(.075,FC,7.225,FC,D,1,'5 3')
    for a,c_,y in((.075,4.455,GES),(4.545,5.855,GB),(5.945,7.225,GB)): b.ln(a,y,c_,y,D,1.4)
    b.re(1.98,0,4.82,.93,D,1); b.re(6.62,0,7.225,.93,D,1); telha(b,-.45,8.6); trel(b); b.re(3.98,yNE(4)+.1,4.02,ySO(4),C,1,'rgba(127,212,255,0.35)')
    old=lambda x:6.38-.18*(x-4); b.ln(4,old(4),7.72,old(7.72),G,1.1,'3 3'); b.ln(4.12,old(4.12)-.545,7.21,old(7.21)-.545,G,1.1,'3 3');
    b.tx(2.2,4.4,'SUÍTE',10,b=1,cls='ttl'); b.tx(5.35,4.05,'CLOSET',6.4,b=1); b.tx(6.45,4.05,'BANHO',6.4,b=1); b.tx(.77,1.3,'BANHO',6.4,b=1); b.tx(4.2,1.75,'COZINHA',10,b=1,cls='ttl'); b.tx(7.9,1.4,'LAVAND.',5.6); b.tx(7.9,4.3,'TÉCNICA',5.6); b.tx(3.4,.5,'ilha',5.6,D)
    b.cota(.9,3.15,.9,GES,'2,70',off=0,c=A); b.cota(5.45,3.15,5.45,GB,'2,50',off=9,c=A); b.cota(6.95,3.15,6.95,GB,'2,50',off=-3,c=A); b.cota(6.0,0,6.0,FC,'2,72',off=0); b.cota(9.0,0,9.0,ySO(4)+.09,off=-6)
    for a,c_ in((0,4.5),(4.5,5.9),(5.9,7.3)): b.cota(a,0,c_,0,off=22)
    b.no(2.0,6.35,3,A); b.tx(280,686,'Verde tracejado: telhado e banzo antes da revisão. O banzo passava a 2,08 m do piso no banheiro, abaixo do forro de 2,60.',5.8,G,px=True)
    return svg(s.o+b.o,690,DEFS(n))
def corte_long(n):
    K=25.5; s=S(lambda z:82+K*z,lambda y:300-K*y); R=lambda z1,y1,z2,y2,c=L:s.re(z1,y1,z2,y2,c,1,f'url(#hc{n})'); xs=4.07
    s.tx(280,24,'CORTE CC — LONGITUDINAL PELA ESCADA · OLHANDO PARA A GARAGEM',8,L,ls=1.5,px=True)
    s.ln(-2.6,0,17.2,0,L,2); s.re(-.075,-.18,15.5,0,L,.8,f'url(#hc{n})')
    R(-.075,0,.075,1.0); s.re(-.02,1.0,.02,5.7,C,1.2); R(-.075,5.7,.075,yNE(xs)); s.re(-1.06,0,-.94,3.0,G,1,f'url(#hv{n})')
    s.re(1.0,0,1.9,2.1,A,1.2); s.tx(1.45,1.0,'PORTA DE',5.4,A); s.tx(1.45,.75,'ENTRADA',5.4,A); s.ln(5.5,0,5.5,3.0,D,.8)
    s.re(.075,3.0,7.7,3.15,D,.8); [s.re(a,3.15,b_,4.22,C,.9) for a,b_ in((.09,.98),(1.92,7.66))]
    # escada
    p=[(casa.ZP,0)]
    for i in range(17): z=casa.ZP-i*casa.run; p+=[(z,(i+1)*casa.dh),(z-casa.run,(i+1)*casa.dh)]
    p+=[(casa.ZT,3.15),(casa.ZL,3.15)]; s.po(p,A,1.8,fecha=False); s.ln(casa.ZP+.1,-.0,casa.ZT,2.85,L,2.2); s.re(casa.ZL,2.9,casa.ZT,3.1,L,1)
    s.ln(casa.ZP,1.1,casa.ZT,4.2,L,1.2); s.ln(casa.ZT,4.21,casa.ZL,4.21,L,1.2)
    R(7.7,2.72,7.785,yNE(xs)); R(7.785,3.0,15.42,3.15); s.ln(7.785,FC,12.925,FC,D,1,'5 3'); s.re(10,0,11.3,.93,D,1); R(12.925,2.5,13.075,3.0); s.re(12.98,0,13.02,2.5,C,1.2)
    R(9.455,3.15,9.545,GES); s.ln(7.785,GB,9.455,GB,D,1.4); s.ln(9.545,GES,15.42,GES,D,1.4); R(15.425,2.98,15.575,4.15); s.re(15.48,4.17,15.52,GES,C,1.2); R(15.425,GES,15.575,yNE(xs)); s.re(13.075,2.76,15.42,3.0,L,1)
    s.re(-.35,yNE(xs),15.85,yNE(xs)+.09,L,1.2,'rgba(220,235,255,0.25)'); s.re(-.35,yNE(xs)+.1,15.85,ySO(4),C,.8); [s.ln(-.3+i*1.3,yNE(xs)+.1,-.3+i*1.3,ySO(4),C,.8) for i in range(13)]; s.re(-.35,ySO(4),15.85,ySO(4)+.09,L,1)
    for i,z in enumerate((3.25,6.5,9.5,13.0),1): s.re(z-.04,yNE(xs)-.57,z+.04,yNE(xs)-.12,A,1.3,A); s.tx(z,yNE(xs)+1.25,f'TR{i}',7,A,b=1); s.ln(z,yNE(xs)+1.15,z,yNE(xs)-.1,A,.5,'2 2')
    s.re(15.34,GES+.05,15.42,GES+.21,A,1.2,A); s.re(14.3,0,15.3,2.95,D,.8,dash='3 2'); s.re(14.65,2.95,14.95,7.85,D,.8,dash='3 2'); s.tx(14.8,8.0,'chaminé externa',5.6,D)
    for x,y,t,fs in((6.7,3.6,'',6),(3.9,.55,'área livre sob a escada',5.6),(4.6,3.55,'corredor (atrás do vidro)',5.6),(8.75,4.2,'COPA',7),(11.6,4.4,'SUÍTE + SACADA',8),(9.0,1.6,'COZINHA',8),(14.2,1.3,'GOURMET',7),(6.95,5.0,'',6)):
        if t: s.tx(x,y,t,fs,L if fs>6 else D,b=fs>6)
    s.cota(casa.ZT,0,casa.ZP,0,'4,76 (17 pisos de 0,28)',off=16,c=A); s.cota(casa.ZL,0,casa.ZT,0,'0,90',off=16,c=A); s.cota(0,0,casa.ZL,0,'1,00',off=16)
    for a,b_ in((0,3.25),(3.25,6.5),(6.5,9.5),(9.5,13),(13,15.5)): s.cota(a,0,b_,0,off=34)
    s.cota(-1.8,0,-1.8,3.15,off=0); s.cota(-1.8,3.15,-1.8,ySO(4)+.09,off=0); s.cota(13.9,3.15,13.9,GES,'2,70',c=A); s.cota(8.12,3.15,8.12,GB,'2,50',c=A,fs=5.6); s.cota(2.35,2.62,2.35,0,'2,62',c=A,fs=5.6)
    s.tx(280,362,'A tracejado: elementos fora do plano do corte. Lanternim visto ao fundo.',5.8,D,px=True)
    # detalhe do degrau
    d=S(lambda z:70+170*z,lambda y:560-170*y); d.tx(60,396,'DETALHE — DEGRAU (1:20 ref.)',7.5,C,anc='start',ls=1.5,px=True)
    q=[(0,0)]; 
    for i in range(3): q+=[(i*.28,(i+1)*.175),((i+1)*.28,(i+1)*.175)]
    for i in range(3): d.re(i*.28-.02,(i+1)*.175-.045,(i+1)*.28+.0,(i+1)*.175,L,1,f'url(#hc{n})')
    d.cota(.56,.35,.56,.525,'0,175',off=14,c=A); d.cota(.28,.35,.56,.35,'piso 0,28',off=-12,c=A); d.tx(60,575,'Degrau em madeira de 4,5 cm sobre duas longarinas metálicas.',5.8,D,anc='start',px=True)
    t=[('ESCADA — ANTES E DEPOIS',L),('',L),('                      antes      agora     regra',D),('piso do degrau        0,20       0,28',L),('espelho               0,175      0,175',L),('2e + p                0,55       0,63      0,60 a 0,65 (art. 37)',A),('saída no pé           0,17       livre',L),('chegada no topo       direto     patamar 0,90 × 0,92',L),('largura               0,90       0,90      0,90 (art. 66)',L),('altura na porta       —          2,90 livres',L)]
    for i,(x,c) in enumerate(t): d.o.append(f'<text x="252" y="{398+i*11}" font-size="6.6" fill="{c}" xml:space="preserve"'+(' font-weight="600"' if i==0 else '')+f'>{html.escape(x)}</text>')
    d.tx(252,520,'Artigos do Código Sanitário Estadual (Decreto 12.342/78).',5.8,D,anc='start',px=True); d.tx(252,529,'Confirmar o código de obras do município antes do projeto legal.',5.8,D,anc='start',px=True)
    return svg(s.o+d.o,590,DEFS(n))

# ------------------------------------------------ ELEVAÇÕES
def elev_no(n):
    K=40; s=S(lambda x:408-K*x,lambda y:372-K*y); R=lambda x1,y1,x2,y2,c=L,w=1.4,f='none',d=None:s.re(x1,y1,x2,y2,c,w,f,d)
    s.tx(280,30,'ELEVAÇÃO NOROESTE — VISTA DA RUA',9,L,ls=3,px=True); s.tx(60,50,'◂ NORDESTE (vizinho)',7,D,anc='start',px=True); s.tx(505,50,'SUDOESTE (viela) ▸',7,G,anc='end',px=True)
    s.ln(-2.5,0,9.2,0,L,2); 
    tp=ySO(-1.5)+.14; s.po([(-1.575,0),(-1.575,tp),(-1.2,ySO(-1.2)+.09),(4,ySO(4)+.09),(4,yNE(4)+.09),(7.72,yNE(7.72)+.09),(7.72,yNE(7.72)),(7.375,yNE(7.375)),(7.375,0)],L,1.6,fecha=False)
    s.ln(-1.2,ySO(-1.2),4,ySO(4),L,.9); s.ln(4,yNE(4),7.72,yNE(7.72),L,.9); s.ln(4,yNE(4)+.09,4,ySO(4),C,4); R(7.70,yNE(7.72)-.08,7.85,yNE(7.72)+.03,A,1); R(7.7,2.97,8.6,3.0,L,.1)
    R(3.8,1.0,7.0,5.7,C,1.4); [s.ln(3.8+i*3.2/3,1.0,3.8+i*3.2/3,5.7,C,1) for i in(1,2)]; s.ln(3.8,3.15,7.0,3.15,C,1.4); s.re(3.8,3.15,7.0,5.7,C,.2,f'url(#hd{n})'); s.tx(5.4,4.9,'película espelhada',6,C)
    R(-1.0,5.0,3.0,5.6,C,1.4); [s.ln(-1+i,5.0,-1+i,5.6,C,1) for i in(1,2,3)]; [s.po([(a+.05,5.03),(a+.5,5.56),(a+.95,5.03)],C,.6,fecha=False,dash='3 2') for a in(0,2)]
    R(-1.425,0,3.425,2.70,L,1.2,'rgba(9,41,71,0.6)'); R(-1.42,2.70,3.42,3.0,A,1.2,'rgba(255,209,102,0.35)'); s.re(3.45,0,3.48,2.1,A,.8); s.tx(1.0,1.45,'GARAGEM',11,b=1,cls='ttl'); s.tx(1.0,1.2,'vão livre 4,85 × 2,70 · sem portão',6.2,D)
    # cobogó como será construído: 2 painéis de 8 x 9 peças
    s.re(3.5,0,8.5,3.0,G,1.4,'rgba(14,58,107,0.9)'); s.ln(3.5,.15,8.5,.15,G,.8); s.ln(3.5,2.85,8.5,2.85,G,.8)
    pil=[3.58,6.02,8.42]; [s.re(p-.08,0,p+.08,3.0,G,.9,f'url(#hv{n})') for p in pil]
    for a,b in((3.66,5.94),(6.10,8.34)):
        nc=round((b-a)/.3); w=(b-a)/nc
        for c in range(nc):
            for l in range(9): x=a+(c+.5)*w; y=.15+(l+.5)*.3; s.o.append(f'<rect x="{s.fx(x)-4.3:.1f}" y="{s.fy(y)-4.3:.1f}" width="8.6" height="8.6" rx="2.2" fill="none" stroke="{G}" stroke-width="0.8"/>')
    R(8.54,0,8.69,3.0,A,1); R(-1.72,0,-1.6,2.97,A,1); s.re(7.83,3.0,8.13,7.85,D,.8,dash='4 3'); s.tx(7.6,6.9,'chaminé ao fundo',5.6,D,rot=-90)
    s.cota(9.0,0,9.0,ySO(4)+.09,off=-4); s.cota(9.0,0,9.0,3.0,off=12,c=G); s.cota(-2.0,0,-2.0,tp,off=6,lado=-1); s.cota(-1.5,0,3.5,0,'5,00',off=20); s.cota(3.5,0,7.3,0,'3,80',off=20); s.cota(3.5,0,8.5,0,'5,00 cobogó',off=36,c=G); s.cota(3.45,5.0,3.45,5.6,'0,60',c=C); s.cota(-1.0,5.75,3.0,5.75,'4,00',c=C,off=-2)
    for x,y,i,c in((4.45,7.75,1,C),(1.0,7.25,2,L),(6.2,4.3,3,C),(8.05,5.3,4,A),(-1.2,4.2,5,L),(-.7,3.4,6,A),(-.6,5.95,8,C),(-1.1,6.62,7,A)): s.no(x,y,i,c)
    s.tx(280,440,'O 3D e esta folha usam a mesma geometria. Cobogó: 2 painéis de 8 × 9 peças de 30 cm, pilaretes de 16 cm e cinta de topo.',5.8,D,px=True)
    return svg(s.o,460,DEFS(n))
def elev_se(n):
    K=40; s=S(lambda x:148+K*x,lambda y:372-K*y); R=lambda x1,y1,x2,y2,c=L,w=1.4,f='none',d=None:s.re(x1,y1,x2,y2,c,w,f,d)
    s.tx(280,30,'ELEVAÇÃO SUDESTE — VISTA DO QUINTAL',9,L,ls=3,px=True); s.tx(60,50,'◂ SUDOESTE (viela)',7,G,anc='start',px=True); s.tx(505,50,'NORDESTE (vizinho) ▸',7,D,anc='end',px=True)
    s.ln(-2.5,0,9.2,0,L,2)
    s.po([(-.45,ySO(-.45)),(4,ySO(4)),(4,ySO(4)+.09),(-.45,ySO(-.45)+.09)],L,1.4); s.po([(4,yNE(4)),(7.72,yNE(7.72)),(7.72,yNE(7.72)+.09),(4,yNE(4)+.09)],L,1.4); s.ln(4,yNE(4)+.09,4,ySO(4),C,4); s.ln(-1.575,3.0,-1.575,ySO(-1.5)+.14,D,1); s.ln(-1.575,ySO(-1.5)+.14,-.45,ySO(-.45)+.05,D,1)
    R(-.075,2.98,7.375,4.15,L,1.6,'rgba(220,235,255,0.12)'); s.tx(3.65,3.5,'MURETA h=1,00',6.6,D); R(0,4.17,7.3,GES,C,1.4,f'url(#hd{n})'); [s.ln(i*1.46,4.17,i*1.46,GES,C,1.2) for i in range(1,5)]; s.tx(3.65,5.05,'VIDRO COM PELÍCULA ATÉ O FORRO',6.6,C)
    s.ln(-.075,GES,-.075,ySO(0),L,1.4); s.ln(7.375,GES,7.375,yNE(7.3),L,1.4)
    [R(x-.05,2.76,x+.05,2.98,A,1,A) for x in(.9,2.73,4.57,6.4)]; s.ln(-.075,0,-.075,2.98,L,1.4); s.ln(7.375,0,7.375,2.98,L,1.4)
    R(.35,0,1.15,2.1,A,1.2); s.tx(.75,1.1,'banho',5.8,A); R(1.9,0,5.4,2.5,C,1.4); [s.ln(1.9+i*.875,0,1.9+i*.875,2.5,C,1) for i in(1,2,3)]; s.tx(3.65,1.3,'PORTA-BALCÃO 3,50 × 2,50',6.2,C); R(5.52,0,7.22,.95,D,1.1); s.tx(6.37,.45,'bancada',5.8,D)
    s.po([(7.375,3.15),(7.375,yNE(7.4)),(8.5,yNE(8.5)),(8.5,0)],L,1.2,fecha=False); R(7.60,1.2,8.20,2.0,C,1.2); R(7.42,4.0,8.32,5.0,D,1.1); [s.ln(7.42,4+i*.1,8.32,4+i*.1,D,.6) for i in range(1,10)]; s.tx(8.02,5.45,'venez.',5.2,D)
    R(7.42,0,8.42,.95,A,1.3,'rgba(14,58,107,0.95)'); R(7.42,.95,8.42,1.75,A,1.3,f'url(#ha{n})'); s.po([(7.42,1.75),(8.42,1.75),(8.42,2.18),(8.18,2.95),(7.78,2.95),(7.42,2.18)],A,1.3,'rgba(14,58,107,0.95)'); R(7.83,2.95,8.13,7.85,A,1.3); R(7.74,7.86,8.22,7.95,A,1.3); s.tx(7.92,.45,'CHURRASQ.',5.6,A)
    [R(x-.42,0,x+.42,1.62,D,.9,d='4 2') for x in(-1.05,)]; s.tx(-1.05,.8,'cisternas',5.6,D); R(-1.72,0,-1.6,2.97,A,1); R(8.54,0,8.69,2.97,A,1)
    s.re(-.22,0,-.12,ySO(-.45)-.5,D,.8); s.re(7.42,0,7.52,yNE(7.7)-.45,D,.8)
    s.cota(-2.0,0,-2.0,3.0,off=-4); s.cota(-2.0,3.15,-2.0,GES,'2,70',off=-4,c=A); s.cota(9.0,0,9.0,ySO(4)+.09,off=6,lado=-1); s.cota(0,0,7.3,0,off=20); s.cota(7.3,0,8.5,0,off=20); s.cota(-1.5,0,0,0,off=20)
    for x,y,i,c in((1.0,5.45,1,C),(1.6,2.62,2,A),(8.4,6.6,3,A)): s.no(x,y,i,c)
    s.tx(280,440,'A chaminé sobe por fora, na faixa NE descoberta: não fura laje, suíte nem telhado.',5.8,D,px=True)
    return svg(s.o,460,DEFS(n))

# ------------------------------------------------ ESTRUTURA DO TELHADO
def telhado(n):
    K=30; s=S(lambda x:168+K*x,lambda z:62+K*z)
    s.tx(280,24,'PLANTA DA COBERTURA — 4 TRELIÇAS GALVANIZADAS + QUADRO DE TOPO DO ENVIDRAÇAMENTO',7.6,L,ls=1,px=True)
    s.re(-1.2,-.35,4,5.55,L,1.2,'rgba(220,235,255,0.05)'); s.re(-.45,5.55,4,15.85,L,1.2,'rgba(220,235,255,0.05)'); s.re(4,-.35,7.72,15.85,L,1.2,'rgba(143,193,238,0.08)'); s.re(7.72,8.92,8.62,13.35,L,1.2,f'url(#hd{n})'); s.re(7.72,-.35,8.5,8.92,G,.8,f'url(#hv{n})',dash='4 3')
    s.tx(8.1,4.3,'FAIXA DE LUZ — SEM TELHADO',6,G,rot=-90)
    s.re(-1.5,0,-1.2,5.42,A,1.6,f'url(#ha{n})'); s.tx(-1.72,2.7,'CALHA EMBUTIDA',5.6,A,rot=-90); [s.re(a,z1,a+.15,z2,A,.9) for a,z1,z2 in((-.6,5.55,15.85),(7.72,-.35,8.9),(7.72,13.35,15.85),(8.62,8.92,13.35))]
    s.ln(4,-.35,4,15.85,C,3.5); s.tx(4.32,7.9,'LANTERNIM 0,90 (abre p/ NE)',6,C,rot=-90)
    for x in(1.33,2.66,3.93,5.0,6.0): s.ln(x,0,x,15.45,D,1,'6 2')
    for i,z in enumerate((3.25,6.5,9.5,13.0),1): s.ln(0,z,7.3,z,A,3); s.tx(110,s.fy(z)+2.5,f'TR{i}',8,A,b=1,px=True)
    s.ln(0,15.45,7.3,15.45,A,2.2,'8 3'); s.tx(110,s.fy(15.45)+2.5,'QT',8,A,b=1,px=True); s.ln(-1.5,0,7.3,0,L,4)
    for a,b_ in((0,3.25),(9.5,13)):
        for x1,x2 in((0,4),(4,7.3)): s.ln(x1,a,x2,b_,G,1.1,'6 4'); s.ln(x2,a,x1,b_,G,1.1,'6 4')
    [s.re(x-.06,15.38,x+.06,15.5,C,1.2,C) for x in(.03,1.46,2.92,4.38,5.84,7.27)]
    for a,b_ in((0,3.25),(3.25,6.5),(6.5,9.5),(9.5,13),(13,15.5)): s.cota(9.0,a,9.0,b_,off=14)
    s.cota(0,16.2,7.3,16.2,off=8); s.cota(-1.5,16.2,0,16.2,off=8); s.cota(7.3,16.2,8.5,16.2,off=8)
    for x,z,i,c in((4.6,1.0,1,C),(2.0,1.55,2,G),(6.6,6.5,3,A),(8.1,1.2,4,G),(-.5,6.4,5,L),(8.2,11,6,D),(1.0,15.05,9,A),(-1.0,.6,10,A)): s.no(x,z,i,c)
    T=['COBERTURA REAL: 145 m² de telha (com beirais e extensão). A planilha tinha 100 m².',
       'INCLINAÇÃO: água SO 22% · água NE 8% (era 18%). Mínimo dos fabricantes de telha trapezoidal: 5%.',
       'TR4 substitui o apoio que a parede entre suíte e sacada dava. Largura de influência 3,00 m, dentro da verificação de 3,25 da F-09.',
       'QT (quadro de topo, Z=15,45): viga sobre 6 montantes metálicos do envidraçamento. Descarrega na ponta do balanço de 2,50: DIMENSIONAR.',
       'TERÇA Ue 100 no maior vão novo (3,50): M=112 kgf·m · σ≈71 MPa (28% de fy) · flecha 9,0 mm = L/388 (limite L/180).',
       'CARGAS: telha 15 + estrutura 14 + forro 12 + sobrecarga 25 kgf/m² · sucção até ~90 kgf/m². Dimensionamento final: projeto estrutural.']
    for i,t in enumerate(T): s.tx(46,596+i*11,t,6.2,A if i in(0,3) else D,anc='start',px=True)
    return svg(s.o,670,DEFS(n))

# ------------------------------------------------ NOTAS
NOTAS=[('F-01 — IMPLANTAÇÃO',['Vão de acesso com viga, sem portão','Garagem 5,00 × 5,50, laje até a divisa','Jardim de inverno e parede verde','Entrada da casa pela lateral da garagem, a 1,00 m da frente','Só aqui o telhado cobre até a divisa','Suíte integrada à sacada, balanço 2,50 com vigas metálicas']),
('F-02 — TÉRREO',['Janelão 3,20 × 4,70, peitoril 1,00. Película só no trecho do superior. Livre da escada','Viga na testada da laje, vão livre 4,85 × 2,70','ESCADA metálica junto à parede da garagem: 18 espelhos de 17,5 cm e 17 pisos de 28 cm, largura 0,90','ENTRADA reposicionada para 1,00 a 1,90 m da frente, sob o patamar (2,90 livres)','Janelão 3,50 da sala para o jardim de inverno','Parede verde na divisa, com impermeabilização e irrigação','Mezanino empilhado acima da garagem','Viga metálica na testada da laje: vão 7,30 sem pilar','DESPENSA em marcenaria corrida 3,40 × 0,60. Parede removida. 2 gavetas resfriadas com grelha de ventilação','Cozinha com cerca de 30 m²','Laje é o piso da suíte','Banheiro 1,50 × 2,50 sem box, janela 1,00 × 0,60 (era 0,80)','CHURRASQUEIRA fora da projeção da suíte, na faixa NE. Chaminé externa','Janela da lavanderia','Balanço 2,50 com vigas metálicas','Porta do banheiro para o gourmet','Divisórias em Lightwall (verde) e paredes Monolev (claro). Janela do lavabo 1,00 × 0,60']),
('F-03 — SUPERIOR',['Janelão da fachada, com película espelhada','Chegada da escada em patamar 0,90 × 0,92, direto no mezanino','JANELA ALTA 4,00 × 0,60 com 2 básculas, peitoril 1,85. Lavabo do mezanino removido','Janelão do jardim de inverno','Pé-direito duplo, lanternim acima','Quarto 14,2 m² (era 11,1): absorveu a copa','Janela da viela 1,80 × 1,20 (era 1,20) para manter 1/8 da área','COPA do outro lado do corredor: 2,31 × 1,76, na parede hidráulica do banheiro','Porta da suíte de frente para o corredor','Banheiro do quarto 4,5 m² (era 2,6): absorveu o lavabo','Banho da suíte: janela alta 1,00 × 0,85 para a faixa de luz, única ventilação direta','PAREDE DE VIDRO no banheiro da suíte e closet aberto para a sacada','Suíte sem parede para a sacada: ambiente único de 32,5 m²','Envidraçamento com película espelhada. À noite, com luz acesa, ela inverte: prever cortina rolô']),
('F-04 — CORTES AA E BB',['Lanternim 0,90 em vidro laminado com básculas','Telhado subiu 15 cm e a água NE passou de 18% para 8%','Treliça livre acima de todos os forros','Forro de madeira. Para a 1,05 m do lanternim e abre um poço de luz','Laje vigotas + EPS','Calha embutida sobre a parede da viela']),
('F-05 — ELEVAÇÃO NO',['Lanternim, abre para nordeste','Água sudoeste mais alta','Película só no trecho superior','Telhado termina na parede NE','Parede no prumo da divisa, sem beiral sobre a viela','Viga metálica da garagem','Rufo-chapéu e calha embutida','Janela alta do mezanino com 2 básculas']),
('F-06 — ELEVAÇÃO SE',['Forro a 2,70 e vidro até ele','Vigas metálicas em balanço 2,50, sem pilares','Chaminé externa, 0,40 acima da cumeeira. Confirmar com o condomínio']),
('F-07 — ESTRUTURA DO TELHADO',['Montantes do lanternim a cada 1,30','Contraventamento Ø12 com esticador','TRELIÇAS TR1 a TR4 em 3,25 · 6,50 · 9,50 · 13,00','Recorte da faixa de luz (8,20 m)','Parede SO: apoio com cinta de coroamento','Cobre até a divisa só na lavanderia e técnica','Vigotas Ue 150 entre a parede NE e a divisa','Densificar fixações nas bordas','QUADRO DE TOPO na ponta do balanço','Calha embutida com extravasor para fora']),
('F-08 — TERÇAS',['Aço ZAR-250, fy 250 MPa, galvanização Z275','3,0 kg/m, 5 linhas','Vãos de 3,25 · 3,25 · 3,00 · 3,50 · 2,50','15,50 m por linha (a folha antiga parava em 13,00)','Zinco de fábrica','Terças apoiadas nas treliças','Telha sanduíche EPS','Banzo superior 50 × 50','Parafusos: 500 mm no campo e 250 mm nas bordas','Emenda de terça sobre a treliça','Forro de madeira pendurado']),
('F-09 — TRELIÇAS',['Degrau triangulado do lanternim','Banzos 50 × 50 × 2 e diagonais 30 × 30 × 2','Plenum de 0,40 para instalações','Forro no banzo inferior','Apoio e ancoragem','Degrau do lanternim','Rufo de base','Painel triangulado dispensa nó rígido','Oitão NO apoia na parede. No fundo, TR4 e quadro de topo','Amarração entre treliças','Contraventamento em X nos vãos TR0–TR1 e TR3–TR4','Terças contínuas sobre 5 vãos','4 treliças em 15,50 m']),
('F-14 — CORTE CC',['Folha nova: escada, patamar, copa e suíte no mesmo plano'])]
def notas():
    o=[f'<text x="280" y="28" font-size="8" text-anchor="middle" letter-spacing="2" fill="{D}">OS NÚMEROS CIRCULADOS NAS FOLHAS REMETEM A ESTA LISTA · REVISÃO 01, DEZ/2026</text>']
    lin=[]
    for t,l in NOTAS:
        b=[('t',t)]
        for i,x in enumerate(l,1):
            w=[]; c=''
            for p in x.split():
                if len(c)+len(p)+1>60: w.append(c); c=p
                else: c=(c+' '+p).strip()
            w.append(c); b+= [('n',i,w[0])]+[('c',y) for y in w[1:]]
        lin.append(b)
    tot=sum(len(b)*7.3+9 for b in lin); y=[46,46]; col=0; X=[40,288]
    for b in lin:
        if col==0 and y[0]>46+tot/2-14: col=1
        for k in b:
            x=X[col]
            if k[0]=='t': o.append(f'<text x="{x}" y="{y[col]+2:.1f}" font-size="7" font-weight="600" letter-spacing="1" fill="{C}">{html.escape(k[1])}</text>'); y[col]+=2
            elif k[0]=='n': o.append(f'<text x="{x+12}" y="{y[col]:.1f}" font-size="5.9" font-weight="600" text-anchor="end" fill="{A}">{k[1]}</text><text x="{x+16}" y="{y[col]:.1f}" font-size="5.9" fill="{L}">{html.escape(k[2])}</text>')
            else: o.append(f'<text x="{x+16}" y="{y[col]:.1f}" font-size="5.9" fill="{L}">{html.escape(k[1])}</text>')
            y[col]+=7.3
        y[col]+=7
    o.append(f'<line x1="280" y1="38" x2="280" y2="{max(y):.0f}" stroke="{D}" stroke-width="0.4"/>'); return svg(o,int(max(y)+6))
if __name__=='__main__':
    import sys
    T={'02':planta('t','02'),'03':planta('s','03'),'04':cortes('04'),'05':elev_no('05'),'06':elev_se('06'),'07':telhado('07'),'10':notas(),'14':corte_long('14')}
    st=re.search(r'<style>.*?</style>',open('/home/claude/projeto_casa_pedro/blueprints.html').read(),re.S).group(0)
    open('previa.html','w').write('<html><head><meta charset="utf-8">'+st+'</head><body>'+''.join(f'<section class="sheet" id="s{k}"><div class="frame"></div><header class="head"><div><h1>F-{k}</h1></div></header><div class="drawing">{v}</div></section>' for k,v in T.items())+'</body></html>')
