# circuitos.html: pontos e plantas de fundo saem de pontos.py e casa.py, as mesmas fontes das pranchas F-15 a F-21
import re, json, subprocess, sys, os
from base import *
from sistemas import V_TER, V_SUP
from plantas import vidros_planta, escada_planta
import pontos as PT
from papel import ESCURO, CLARO
RAIZ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'); ZF=18.25     # daqui para o fundo a planta não mostra: o ponto vai para a borda
COM=dict(t=[('GARAGEM',1,4.4,0),('ENTRADA',4.6,2.0,0),('SALA',5.6,5.9,0),('LAVABO',.75,6.75,0),('COZINHA',4.6,9.3,0),('DESPENSA',.95,8.5,-90),('BANHO',.75,11.85,0),('LAVAND.',7.72,12.6,0),('JARDIM',7.9,3.05,-90),('VARAL',7.9,6.95,-90),('VARANDA',3.4,15.1,0),('GRAMADO',3.4,17.2,0)],
 s=[('MEZANINO',1.0,1.6,0),('FAIXA',5.6,3.2,0),('LAVABO',.62,3.35,0),('BANHO',-.75,5.05,0),('QUARTO',1.25,7.4,0),('COPA',4.4,9.2,0),('SUÍTE',2.2,12.4,0),('CLOSET',5.2,11.9,-90),('BANHO',6.55,11.0,-90),('CORREDOR',3.35,6.6,-90),('SACADA',3.6,14.8,0),('TÉCNICA',7.95,11.4,-90),('VÃO DUPLO',5.5,5.6,0)])
def planta(a):
    F=Folha('pl'+a,'','',''); V=Vista(F,0,0,50); cam,nv=(('terreo',),1.2) if a=='t' else (('superior',),P2+1.2); R=V_TER() if a=='t' else V_SUP()
    zmax=15.75; S=lambda k:[s for s in R[k] if max(s[1],s[3])<zmax and min(s[1],s[3])>-2.2]
    V.lote(S('media'),'K',.22); V.lote(S('forte'),'K',.3); V.lote([(-1.66,-4,-1.66,18.6),(8.6,-4,8.6,18.6)],'M',.4); paredes_planta(V,cam,nv,cor='D'); vidros_planta(V,cam,nv); escada_planta(V,9 if a=='s' else 1.2,numeros=False,c='D')
    if a=='t':
        q=casa.CIS['potavel']; V.re(q[0],q[2],q[1],q[3],'C',.3,None,'2 1')
    g=re.sub(r'^<svg[^>]*>|</svg>$','',F.svg()); q=PT.QDC if a=='t' else PT.QDCA
    t=''.join(f'<text x="{PT.PX(x)}" y="{PT.PY(z)}" class="room" text-anchor="middle"'+(f' transform="rotate({r} {PT.PX(x)} {PT.PY(z)})"' if r else '')+f'>{n}</text>' for n,x,z,r in COM[a])
    return f'<g transform="translate(269 290) scale(2.3)" fill="none" stroke-linecap="round">{g}</g>{t}<rect x="{PT.PX(q[0])-13}" y="{PT.PY(q[1])-8}" width="26" height="16" class="quadro"/><text x="{PT.PX(q[0])-16}" y="{PT.PY(q[1])+3}" class="quadrolbl" text-anchor="end">{"QDC" if a=="t" else "QDCA"}</text>'
def ponto(p):
    z=p['z']; l=p['l']
    if z>ZF: l=(l+' ' if l else '')+'(no fundo)'; z=ZF
    d=dict(f=p['f'],x=PT.PX(p['x']),y=PT.PY(z),s=p['s'])
    if l: d['l']=l
    return d
def lista(L):
    O=[]
    for c in L:
        d={k:c[k] for k in('id','q','nome')}; d.update(disj=c['disj'] or '—',cabo=c['cabo'] or '—',dr=c['dr'],v=c['v'] or '—',novo=c['novo'],pts=[ponto(p) for p in c['pts'] if p['s']!='qd'])
        if c['rts']: d['rts']=[dict(f=r['f'],d='M'+' '.join(f"{PT.PX(x)},{PT.PY(min(z,ZF))}" for x,z in r['p'])) for r in c['rts']]
        O.append(' '+json.dumps(d,ensure_ascii=False,separators=(',',':')))
    return '[\n'+',\n'.join(O)+'\n]'
if __name__=='__main__':
    s=subprocess.check_output(['git','-C',RAIZ,'show','4e56a7d:circuitos.html']).decode()
    def r(a,b,n=None):
        global s; k=s.count(a); assert k and (n is None or k==n),(k,a[:60]); s=s.replace(a,b)
    i=s.index('const CIRC = ['); j=s.index('function sym(p){')
    s=s[:i]+'/* gerado por ferramentas/pranchas/circuitos.py a partir de pontos.py e casa.py: não editar aqui */\nconst CIRC = '+lista(PT.ELE)+';\nconst CIRC_HID = '+lista(sorted(PT.HID,key=lambda h:h['id']))+';\nconst BASE_T = `'+planta('t')+'`, BASE_S = `'+planta('s')+'`;\nfunction baseT(){return BASE_T}\nfunction baseS(){return BASE_S}\n'+s[j:]
    v=lambda P:' '.join(f'--{k}:{c};' for k,c in P.items())
    r('    --sym:#DCEBFF;\n','    --sym:#DCEBFF;\n    '+v(ESCURO)+'\n',1); s=re.sub(r'(--bp-cyan:#2E5E96; --sym:#0E3A6B;)',lambda m:m[1]+' '+v(CLARO),s)
    r("DEZ/2026 · R01","25/12/2026 · R02"); r("const VB  = '170 215 520 800';","const VB  = {t:'170 95 520 1062',s:'170 215 520 800'};",1); r('viewBox="${VB}"','viewBox="${VB[pav]}"',1)
    r("  case 'mnf': return","  case 'cx':  return `<rect x=\"${p.x-6}\" y=\"${p.y-6}\" width=\"12\" height=\"12\" fill=\"var(--bp-blue)\" stroke=\"${c}\" stroke-width=\"1.7\"/><rect x=\"${p.x-3}\" y=\"${p.y-3}\" width=\"6\" height=\"6\" fill=\"none\" stroke=\"${c}\" stroke-width=\"1.1\"/>`;\n  case 'mnf': return",1)
    r('<b>${c.id} · ${c.nome}</b>','<b>${c.id} · ${c.nome}</b>${c.novo?`<small class="nv">${c.novo}</small>`:""}',1); r("  .circ .flag { color:var(--bp-amber); }","  .circ .flag { color:var(--bp-amber); }\n  .circ small.nv { color:var(--N); }",1)
    r('<a class="btn-home" href="blueprints.html" style="top:56px">Blueprints</a>','<a class="btn-home" href="blueprints.html" style="top:56px">Caderno F-00 a F-23</a>',1)
    open(RAIZ+'/circuitos.html','w').write(s); print('circuitos.html',len(s))
