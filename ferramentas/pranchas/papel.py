# Papel: primitivas de desenho em milímetros reais. A mesma folha sai em SVG (site) e em PDF vetorial A2 (reportlab).
import math, html, os
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import Color, HexColor
W,H=420,594                                       # A2 retrato
FONTES=os.environ.get('FONTES','/home/claude/render/fontes')
FN={'m':'IBMPlexMono-400','mm':'IBMPlexMono-500','mb':'IBMPlexMono-600','a':'Archivo-600','ab':'Archivo-700','ar':'Archivo-400'}
for k,v in FN.items(): pdfmetrics.registerFont(TTFont(k,f'{FONTES}/{v}.ttf'))
CSS={'m':"400 %s 'IBM Plex Mono'",'mm':"500 %s 'IBM Plex Mono'",'mb':"600 %s 'IBM Plex Mono'",'a':"600 %s Archivo",'ab':"700 %s Archivo",'ar':"400 %s Archivo"}
# paleta: L linha, D cota, A atenção/estrutura, G área verde, C vidro e água, V divisória leve, R esgoto/quente, N (violeta) novo na R02, P papel, K cinza claro, F preenchimento leve
CLARO=dict(L='#0E3A6B',D='#4E7299',A='#A35F00',G='#1E7A4B',C='#0077AD',V='#3C8068',R='#A33B2A',N='#7B2D8E',P='#FFFFFF',K='#B9C6D4',F='#EAF0F6',T='#0E3A6B',E='#6F7F90',M='#8A9AAB',S='#FBF3E2',B='#E1F0F8',Q='#E6F2EA')
ESCURO=dict(L='#DCEBFF',D='#8FC1EE',A='#FFD166',G='#7FD4A6',C='#7FD4FF',V='#BFEBD2',R='#FF9E8A',N='#E3A8F5',P='#0E3A6B',K='#3A6494',F='#164675',T='#DCEBFF',E='#A9C4E0',M='#7F9CBB',S='#244A6B',B='#1A5080',Q='#1C5470')
def fm(v):
    """2 casas; 3 quando a medida tem meio centímetro, para a soma impressa fechar"""
    t=f'{round(v+1e-9,3):.3f}'; return (t[:-1] if t.endswith('0') else t).replace('.',',')
larg=lambda t,fs,f='m': pdfmetrics.stringWidth(t,f,fs)
class Folha:
    def __init__(s,cod,titulo,conteudo,escala,sub=''): s.cod,s.titulo,s.conteudo,s.escala,s.sub=cod,titulo,conteudo,escala,sub; s.o=[]; s.txt=[]; s.imgs=[]
    def ln(s,x1,y1,x2,y2,c='L',w=.18,d=None,op=None): s.o.append(('l',x1,y1,x2,y2,c,w,d,op))
    def lote(s,segs,c='L',w=.13,d=None): s.o.append(('m',list(segs),c,w,d))                # muitos segmentos num caminho só
    def po(s,pts,c='L',w=.18,fill=None,d=None,fecha=True,op=None): s.o.append(('p',list(pts),c,w,fill,d,fecha,op))
    def re(s,x1,y1,x2,y2,c='L',w=.18,fill=None,d=None,op=None):
        x1,x2=sorted((x1,x2)); y1,y2=sorted((y1,y2)); s.po([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],c,w,fill,d,True,op)
    def ci(s,x,y,r,c='L',w=.18,fill=None,d=None): s.o.append(('c',x,y,r,c,w,fill,d))
    def arco(s,x,y,r,a0,a1,c='L',w=.18,d=None):
        n=max(6,int(abs(a1-a0)/8)); s.po([(x+r*math.cos(math.radians(a0+(a1-a0)*i/n)),y+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)],c,w,None,d,False)
    def hach(s,pts,c='D',ang=45,esp=2.0,w=.09,op=None):
        """hachura recortada por polígono (convexo ou não), calculada segmento a segmento"""
        a=math.radians(ang); ux,uy=math.cos(a),math.sin(a); nx,ny=-uy,ux; q=[(x*ux+y*uy,x*nx+y*ny) for x,y in pts]; v0,v1=min(p[1] for p in q),max(p[1] for p in q); S=[]; v=math.ceil(v0/esp)*esp
        while v<v1:
            X=[]
            for (ua,va),(ub,vb) in zip(q,q[1:]+q[:1]):
                if (va<=v)!=(vb<=v): X.append(ua+(ub-ua)*(v-va)/(vb-va))
            X.sort()
            for i in range(0,len(X)-1,2): S.append((X[i]*ux+v*nx,X[i]*uy+v*ny,X[i+1]*ux+v*nx,X[i+1]*uy+v*ny))
            v+=esp
        if S: s.lote(S,c,w)
    def tx(s,x,y,t,fs=2.5,c='T',anc='s',rot=0,f='m',fundo=False,livre=False):
        """anc: s início, m meio, e fim. y é a linha de base."""
        t=str(t); w=larg(t,fs,f); x0=x-(w/2 if anc=='m' else w if anc=='e' else 0); a=math.radians(rot)
        cs=[(x0-x,-fs*.74),(x0-x+w,-fs*.74),(x0-x+w,fs*.20),(x0-x,fs*.20)]; cs=[(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in cs]
        if fundo: s.po([(cs[0][0],cs[0][1]),cs[1],cs[2],cs[3]],None,0,'P')
        s.o.append(('t',x,y,t,fs,c,anc,rot,f)); s.txt.append((cs,t,livre)); return w
    def par(s,x,y,t,larg_,fs=2.5,c='T',f='m',ent=1.42,rec=0):
        """parágrafo com quebra; devolve o y seguinte"""
        L=[]; cur=''
        for p in t.split():
            q=(cur+' '+p).strip()
            if larg(q,fs,f)>larg_-(rec if L else 0) and cur: L.append(cur); cur=p
            else: cur=q
        L.append(cur)
        for i,l in enumerate(L): s.tx(x+(rec if i else 0),y,l,fs,c,f=f); y+=fs*ent
        return y
    def recorta(s,x1,y1,x2,y2): s.o.append(('g',x1,y1,x2,y2))
    def solta(s): s.o.append(('/g',))
    def img(s,x,y,w,h,arq): s.o.append(('i',x,y,w,h,arq))
    def no(s,x,y,n,c='A',r=2.5): s.ci(x,y,r,c,.25,'P'); s.tx(x,y+.95,str(n),2.6,c,'m',f='mb',livre=True)
    # ---------- saídas
    def svg(s,emb=None):
        P=[]; col=lambda c:'none' if c is None else f'var(--{c})'; n=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.')
        dd=lambda d:f' stroke-dasharray="{d}"' if d else ''; oo=lambda o:f' opacity="{o}"' if o else ''; nc=0
        for e in s.o:
            k=e[0]
            if k=='g': nc+=1; P.append(f'<clipPath id="{s.cod}c{nc}"><rect x="{n(e[1])}" y="{n(e[2])}" width="{n(e[3]-e[1])}" height="{n(e[4]-e[2])}"/></clipPath><g clip-path="url(#{s.cod}c{nc})">')
            elif k=='/g': P.append('</g>')
            elif k=='l': P.append(f'<path d="M{n(e[1])} {n(e[2])}L{n(e[3])} {n(e[4])}" stroke="{col(e[5])}" stroke-width="{e[6]}"{dd(e[7])}{oo(e[8])}/>')
            elif k=='m': P.append('<path d="'+''.join(f'M{n(a)} {n(b)}L{n(c)} {n(d)}' for a,b,c,d in e[1])+f'" stroke="{col(e[2])}" stroke-width="{e[3]}"{dd(e[4])}/>')
            elif k=='p': P.append(f'<path d="M'+'L'.join(f'{n(x)} {n(y)}' for x,y in e[1])+('Z' if e[6] else '')+f'" fill="{col(e[4])}" stroke="{col(e[2])}" stroke-width="{e[3]}"{dd(e[5])}{oo(e[7])}/>')
            elif k=='c': P.append(f'<circle cx="{n(e[1])}" cy="{n(e[2])}" r="{n(e[3])}" fill="{col(e[6])}" stroke="{col(e[4])}" stroke-width="{e[5]}"{dd(e[7])}/>')
            elif k=='t': P.append(f'<text x="{n(e[1])}" y="{n(e[2])}" fill="{col(e[5])}" class="{e[8]}" font-size="{n(e[4])}"'+({'m':' text-anchor="middle"','e':' text-anchor="end"'}.get(e[6],''))+(f' transform="rotate({n(e[7])} {n(e[1])} {n(e[2])})"' if e[7] else '')+f'>{html.escape(e[3])}</text>')
            elif k=='i': P.append(f'<image x="{n(e[1])}" y="{n(e[2])}" width="{n(e[3])}" height="{n(e[4])}" preserveAspectRatio="xMidYMid slice" href="{emb(e[5]) if emb else e[5]}"/>')
        return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Folha {s.cod}: {html.escape(s.titulo)}" fill="none" stroke-linecap="round" stroke-linejoin="round">'+'\n'.join(P)+'</svg>'
    def pdf(s,cv,pal=CLARO):
        mm=72/25.4; cv.setPageSize((W*mm,H*mm)); cv.saveState(); cv.scale(mm,mm); cv.setLineCap(1); cv.setLineJoin(1); Y=lambda y:H-y
        col=lambda c:HexColor(pal[c])
        def est(c,w,d,op=None): cv.setStrokeColor(col(c)); cv.setLineWidth(w); cv.setDash([float(q) for q in d.split()] if d else []); cv.setStrokeAlpha(op or 1)
        for e in s.o:
            k=e[0]
            if k=='g': cv.saveState(); p=cv.beginPath(); p.rect(e[1],Y(e[4]),e[3]-e[1],e[4]-e[2]); cv.clipPath(p,stroke=0)
            elif k=='/g': cv.restoreState()
            elif k=='l': est(e[5],e[6],e[7],e[8]); cv.line(e[1],Y(e[2]),e[3],Y(e[4]))
            elif k=='m':
                est(e[2],e[3],e[4]); p=cv.beginPath()
                for a,b,c,d in e[1]: p.moveTo(a,Y(b)); p.lineTo(c,Y(d))
                cv.drawPath(p,stroke=1,fill=0)
            elif k in 'pc':
                if k=='p': pts,c,w,fill,d,fe,op=e[1:]
                else: c,w,fill,d,op=e[4],e[5],e[6],e[7],None
                if fill: cv.setFillColor(col(fill)); cv.setFillAlpha(op or 1)
                if c and w: est(c,w,d,op)
                if k=='p':
                    p=cv.beginPath(); p.moveTo(pts[0][0],Y(pts[0][1])); [p.lineTo(x,Y(y)) for x,y in pts[1:]]; (p.close() if fe else None); cv.drawPath(p,stroke=1 if c and w else 0,fill=1 if fill else 0)
                else: cv.circle(e[1],Y(e[2]),e[3],stroke=1 if c and w else 0,fill=1 if fill else 0)
                cv.setFillAlpha(1)
            elif k=='t':
                cv.saveState(); cv.translate(e[1],Y(e[2])); (cv.rotate(-e[7]) if e[7] else None); cv.setFillColor(col(e[5])); cv.setFont(e[8],e[4]); {'s':cv.drawString,'m':cv.drawCentredString,'e':cv.drawRightString}[e[6]](0,0,e[3]); cv.restoreState()
            elif k=='i':
                from PIL import Image
                im=Image.open(e[5]); iw,ih=im.size; r=max(e[3]/iw,e[4]/ih); cv.saveState(); p=cv.beginPath(); p.rect(e[1],Y(e[2]+e[4]),e[3],e[4]); cv.clipPath(p,stroke=0); cv.drawImage(e[5],e[1]+(e[3]-iw*r)/2,Y(e[2]+e[4])+(e[4]-ih*r)/2,iw*r,ih*r); cv.restoreState()
        cv.restoreState(); cv.bookmarkPage(s.cod); cv.addOutlineEntry(f'{s.cod} · {s.titulo}',s.cod,0); cv.showPage()
    # ---------- conferência automática de textos
    def confere(s):
        E=[]; B=[]
        for cs,t,livre in s.txt:
            if not t.strip(): continue
            xs=[p[0] for p in cs]; ys=[p[1] for p in cs]
            if min(xs)<8 or max(xs)>W-8 or min(ys)<8 or max(ys)>H-6: E.append(('fora da folha',t))
            B.append((min(xs),min(ys),max(xs),max(ys),t,livre,cs))
        def sep(a,b):      # eixos separadores entre retângulos girados
            for q in(a,b):
                for i in(0,1):
                    ax=(q[i+1][0]-q[i][0],q[i+1][1]-q[i][1]); l=math.hypot(*ax) or 1; pa=[(p[0]*ax[0]+p[1]*ax[1])/l for p in a]; pb=[(p[0]*ax[0]+p[1]*ax[1])/l for p in b]
                    if max(pa)<min(pb)+.25 or max(pb)<min(pa)+.25: return True
            return False
        B.sort()
        for i,a in enumerate(B):
            for b in B[i+1:]:
                if b[0]>a[2]: break
                if a[1]<b[3]-.25 and b[1]<a[3]-.25 and not(a[5] and b[5]) and not sep(a[6],b[6]): E.append(('texto sobre texto',a[4],b[4]))
        return E
class Vista:
    """leva metros do modelo ao papel: (u,v) -> mm"""
    def __init__(s,F,ox,oy,esc,su=1,sv=1): s.F,s.ox,s.oy,s.e,s.su,s.sv=F,ox,oy,1000/esc,su,sv; s.esc=esc
    def p(s,u,v): return (s.ox+s.su*u*s.e,s.oy+s.sv*v*s.e)
    def ln(s,u1,v1,u2,v2,c='L',w=.18,d=None,op=None): s.F.ln(*s.p(u1,v1),*s.p(u2,v2),c,w,d,op)
    def lote(s,S,c='L',w=.13,d=None): s.F.lote([(*s.p(a,b),*s.p(c_,d_)) for a,b,c_,d_ in S],c,w,d)
    def po(s,pts,*a,**k): s.F.po([s.p(*q) for q in pts],*a,**k)
    def re(s,u1,v1,u2,v2,*a,**k): s.F.re(*s.p(u1,v1),*s.p(u2,v2),*a,**k)
    def ci(s,u,v,r,*a,**k): s.F.ci(*s.p(u,v),r*s.e,*a,**k)
    def hach(s,pts,*a,**k): s.F.hach([s.p(*q) for q in pts],*a,**k)
    def hre(s,u1,v1,u2,v2,*a,**k): s.hach([(u1,v1),(u2,v1),(u2,v2),(u1,v2)],*a,**k)
    def tx(s,u,v,t,*a,dx=0,dy=0,**k): x,y=s.p(u,v); return s.F.tx(x+dx,y+dy,t,*a,**k)
    def no(s,u,v,n,c='A'): s.F.no(*s.p(u,v),n,c)
    def cota(s,u1,v1,u2,v2,off=0,t=None,c='D',fs=2.3,ext=0,fundo=None):
        """cota alinhada a um eixo; off em mm para fora; o número é medido no modelo, nunca digitado (t só acrescenta texto)"""
        x1,y1=s.p(u1,v1); x2,y2=s.p(u2,v2); F=s.F; val=math.hypot(u2-u1,v2-v1); num=fm(val); hz=abs(y1-y2)<1e-6
        assert hz or abs(x1-x2)<1e-6,'cota inclinada'
        if t: num=t.replace('#',num)
        if hz: ya=y1; y1=y2=y1+off
        else: xa=x1; x1=x2=x1+off
        F.ln(x1,y1,x2,y2,c,.13)
        for x,y in((x1,y1),(x2,y2)):
            F.ln(x-.75,y+.75,x+.75,y-.75,c,.25)
            if abs(off)>1.5: (F.ln(x,ya+math.copysign(1,off),x,y+math.copysign(.9,off),c,.07) if hz else F.ln(xa+math.copysign(1,off),y,x+math.copysign(.9,off),y,c,.07))
        w=larg(num,fs); fu=(abs(off)<1.5) if fundo is None else fundo
        if hz:
            cabe=abs(x2-x1)>w+.6; F.tx((x1+x2)/2 if cabe or not ext else (x1+x2)/2+ext,y1-.8 if cabe else (y1-.8 if ext else y1+2.6),num,fs,c,'m',fundo=fu)
        else:
            cabe=abs(y2-y1)>w+.6; F.tx(x1-.8,(y1+y2)/2+(ext if not cabe else 0),num,fs,c,'m',rot=-90,fundo=fu)
        return val
    def cadeia(s,us,v,off=0,vert=False,**k):
        """cadeia de cotas: soma conferida contra o total"""
        tot=0
        for a,b in zip(us,us[1:]): tot+=s.cota(v,a,v,b,off,**k) if vert else s.cota(a,v,b,v,off,**k)
        assert abs(tot-abs(us[-1]-us[0]))<1e-6; return tot
    def nivel(s,u,v,t,lado=1,c='A',fs=2.4):
        x,y=s.p(u,v); s.F.po([(x,y),(x-1.3,y-2.1),(x+1.3,y-2.1)],c,.2,c); s.F.ln(x-(2 if lado>0 else 12),y,x+(12 if lado>0 else 2),y,c,.13); s.F.tx(x+1.9*lado,y-.7,t,fs,c,'s' if lado>0 else 'e',f='mm')
