# Gera o caderno inteiro: PDF A2 vetorial e blueprints.html. Uso: gera.py [saida.pdf] ; roda também a conferência
import sys, os, json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base, plantas, cortes, detalhes, sistemas, textos
from reportlab.pdfgen import canvas
ORDEM=[textos.f00,plantas.f01,plantas.f02,plantas.f03,plantas.f04,cortes.f05,cortes.f06,cortes.f07,cortes.f08,cortes.f09,detalhes.f10,detalhes.f11,detalhes.f12,detalhes.f13,detalhes.f14,sistemas.f15,sistemas.f16,sistemas.f17,sistemas.f18,sistemas.f19,sistemas.f20,sistemas.f21,textos.f22,textos.f23]
def folhas():
    base.TOTAL[0]=len(ORDEM); Q=[f() for f in ORDEM]; [base.carimbo(F) for F in Q]
    assert [F.cod for F in Q]==[i[0] for i in textos.INDICE]; return Q
def pdf(Q,out,tit):
    cv=canvas.Canvas(out,pageCompression=1); cv.setTitle(tit); cv.setAuthor('Estudo preliminar do proprietário'); cv.setSubject('Revisão 02, 25/12/2026. Sem cálculo e sem ART')
    for F in Q: F.pdf(cv)
    cv.save(); return round(os.path.getsize(out)/1e6,2)
def pagina(Q,raiz,pdfnome):
    """blueprints.html: escuro na tela, claro na impressão, uma folha A2 por página"""
    import html as H
    from papel import CLARO,ESCURO,CSS
    v=lambda P:''.join(f'--{k}:{c};' for k,c in P.items()); fam={'m':("'IBM Plex Mono'",400),'mm':("'IBM Plex Mono'",500),'mb':("'IBM Plex Mono'",600),'a':('Archivo',600),'ab':('Archivo',700),'ar':('Archivo',400)}
    cls=''.join(f'svg .{k}{{font-family:{f},{"monospace" if "Mono" in f else "sans-serif"};font-weight:{w}}}' for k,(f,w) in fam.items())
    nav=''.join(f'<a href="#{F.cod}"><b>{F.cod}</b> {H.escape(F.titulo)}</a>' for F in Q)
    corpo='\n'.join(f'<section class="folha" id="{F.cod}">{F.svg(lambda a:"img/pranchas/"+os.path.basename(a))}</section>' for F in Q)
    t=f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Residência Q22·L8 — Caderno de plantas, revisão 02</title><meta name="theme-color" content="#071f3b">
<!-- gerado por ferramentas/pranchas/gera.py: não editar aqui, mudar as medidas em ferramentas/render/casa.py -->
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
@page{{size:420mm 594mm;margin:0}}
:root{{{v(ESCURO)}--mesa:#05192f}} :root[data-papel="claro"]{{{v(CLARO)}--mesa:#D5DDE6}}
*{{box-sizing:border-box;margin:0}} html{{scroll-behavior:smooth;scroll-padding-top:12px}} body{{background:var(--mesa);color:var(--T);font-family:Archivo,sans-serif;display:grid;grid-template-columns:236px minmax(0,1fr)}}
nav{{position:sticky;top:0;height:100vh;overflow:auto;padding:16px 12px 24px;border-right:1px solid var(--K);display:flex;flex-direction:column;gap:1px}}
nav a,nav button{{color:var(--T);text-decoration:none;font:400 13px/1.3 Archivo,sans-serif;padding:6px 8px;border-radius:3px;background:none;border:0;text-align:left;cursor:pointer}} nav a b{{font:600 12px 'IBM Plex Mono',monospace;color:var(--A);margin-right:4px}} nav a:hover,nav button:hover{{background:var(--F)}} nav .topo{{font-weight:700;font-size:15px;padding:0 8px 8px}} nav hr{{border:0;border-top:1px solid var(--K);margin:8px 0}} :is(a,button):focus-visible{{outline:2px solid var(--A);outline-offset:1px}}
main{{padding:16px;display:grid;gap:20px;justify-items:center;min-width:0}} .folha{{width:min(100%,1180px);background:var(--P);box-shadow:0 6px 28px rgba(0,0,0,.35)}} .folha svg{{display:block;width:100%;height:auto}} {cls}
@media (max-width:860px){{body{{display:block}} nav{{position:static;height:auto;border-right:0;border-bottom:1px solid var(--K)}} main{{padding:8px}} .folha{{width:100%;overflow-x:auto}} .folha svg{{min-width:900px}}}}
@media print{{:root{{{v(CLARO)}}} html,body{{background:#fff;display:block;-webkit-print-color-adjust:exact;print-color-adjust:exact}} nav{{display:none}} main{{display:block;padding:0}} .folha{{width:420mm;height:594mm;box-shadow:none;break-after:page;break-inside:avoid;overflow:hidden}} .folha:last-child{{break-after:auto}} .folha svg{{width:420mm;height:594mm;min-width:0}}}}
</style></head><body>
<nav aria-label="Folhas do caderno"><span class="topo">Residência Q22 · L8<br>Revisão 02</span><a href="index.html">Painel de obra</a><a href="modelo-3d.html">Casa em 3D</a><a href="circuitos.html">Instalações</a><a href="{pdfnome}" download>Baixar PDF em A2</a><a href="blueprints-r01.html">Ver a revisão 01</a><button id="papel" type="button">Ver em papel claro</button><hr>{nav}</nav>
<main>{corpo}</main>
<script>const b=document.getElementById('papel');b.onclick=()=>{{const r=document.documentElement,c=r.dataset.papel==='claro';c?delete r.dataset.papel:r.dataset.papel='claro';b.textContent=c?'Ver em papel claro':'Ver em papel azul'}};</script>
</body></html>
"""
    open(raiz+'/blueprints.html','w').write(t); return round(len(t.encode())/1e6,2)
PDFN='caderno-q22-l8-r02.pdf'
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else '/tmp/caderno.pdf'; Q=folhas(); E=0
    for F in Q:
        e=F.confere(); E+=len(e); [print(F.cod,x) for x in e]
    print('folhas',len(Q),'conflitos de texto',E,'PDF MB',pdf(Q,out,'Residência Q22·L8, caderno R02'))
    if '--site' in sys.argv:          # versão pública: sem o nome do condomínio
        import shutil
        raiz=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')); base.LOCAL[0]=''; Q=folhas(); os.makedirs(raiz+'/img/pranchas',exist_ok=True)
        for F in Q:
            for o in F.o:
                if o[0]=='i': shutil.copy(o[5],raiz+'/img/pranchas/')
        print('site: html MB',pagina(Q,raiz,PDFN),'pdf MB',pdf(Q,raiz+'/'+PDFN,'Residência Q22·L8, caderno R02'))
