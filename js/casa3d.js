/* Residência Q22·L8 — casa em 3D com luz calculada (Blender/Cycles) e sol em tempo real.
   Geometria e luz: modelo/ · geradas por ferramentas/render · three.js r186 local, sem CDN. */
(async function(){
'use strict';
const T=window.THREE3D, $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const MOVEL=matchMedia('(pointer: coarse)').matches||Math.min(innerWidth,innerHeight)<760;
const A=u=>(window.ARQ&&window.ARQ[u.split('?')[0]])||u;   // versão de arquivo único: os arquivos vêm embutidos na página
const BASE='modelo/', VER='?v=r03', P2=3.15, OLHO=1.62, Q=new URLSearchParams(location.search);
const prog=(t,f)=>{ $('#carregando b').textContent=t; $('#barra').style.width=Math.round(f*100)+'%'; };

/* ---------- dados ---------- */
async function baixar(u,cb){ const r=await fetch(A(u)); if(!r.ok) throw new Error('arquivo '+u+' não encontrado');
  if(!r.body||!cb) return r.arrayBuffer(); const n=+r.headers.get('content-length')||4e6, rd=r.body.getReader(), ps=[]; let k=0;
  for(;;){ const {done,value}=await rd.read(); if(done) break; ps.push(value); k+=value.length; cb(Math.min(1,k/n)); } return new Blob(ps).arrayBuffer(); }
prog('Trazendo a casa…',.03);
let bruto=await baixar(BASE+'casa.bin.gz'+VER,f=>prog('Trazendo a casa…',.03+f*.42));
if(new Uint8Array(bruto,0,2)[0]===0x1f){ if(!window.DecompressionStream) throw new Error('Atualize o navegador (iOS 16.4 ou mais novo).');
  bruto=await new Response(new Blob([bruto]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); }
const nh=new Uint32Array(bruto,0,1)[0], H=JSON.parse(new TextDecoder().decode(new Uint8Array(bruto,4,nh))), B0=4+nh;
const arr=(C,d)=>new C(bruto,B0+d[0],d[1]);
const SONDAS=await (await fetch(A(BASE+'sondas.json'+VER))).json();

/* ---------- renderizador: AgX com o mesmo contraste das imagens ---------- */
T.ShaderChunk.tonemapping_pars_fragment=T.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',`
vec3 CustomToneMapping( vec3 color ){
  color=AgXToneMapping(color);                              // sai em linear
  vec3 s=pow(max(color,0.),vec3(1./2.2)); s=mix(s,s*s*(3.-2.*s),.42);
  float l=dot(s,vec3(.2126,.7152,.0722)); s=mix(vec3(l),s,1.16); return pow(clamp(s,0.,1.),vec3(2.2)); }`);
const palco=$('#palco'), R=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
R.setPixelRatio(Math.min(devicePixelRatio||1,MOVEL?1.75:2)); R.toneMapping=T.CustomToneMapping;
R.shadowMap.enabled=true; R.shadowMap.type=T.PCFShadowMap; R.shadowMap.autoUpdate=false; palco.appendChild(R.domElement);
const cena=new T.Scene(), cam=new T.PerspectiveCamera(42,1,.06,420), ctl=new T.OrbitControls(cam,R.domElement);
ctl.enableDamping=true; ctl.dampingFactor=.08; ctl.maxPolarAngle=Math.PI*.497; ctl.minDistance=2.5; ctl.maxDistance=70; cena.fog=new T.FogExp2(0xffffff,.0035);
const sol=new T.DirectionalLight(0xffffff,4.2); sol.castShadow=true; sol.shadow.mapSize.setScalar(MOVEL?2048:4096); sol.shadow.bias=-.0004; sol.shadow.normalBias=MOVEL?.04:.022; sol.shadow.radius=1.6;
Object.assign(sol.shadow.camera,{left:-19,right:19,top:15,bottom:-15,near:1,far:90}); sol.target.position.set(3.5,1.5,9); cena.add(sol,sol.target);
let sujo=true, somb=true; const pedir=s=>{ sujo=true; if(s) somb=true; };

/* ---------- materiais ---------- */
const U={tDia:{value:null},tLamp:{value:null},kLamp:{value:0},uRef:{value:1},uSat:{value:1},uCeu:{value:0},uCorte:{value:0}};
const LOFX=`exp2(X*${H.fx.toFixed(2)}+(${H.lo.toFixed(2)}))`, dec=x=>LOFX.replace('X',x);
const texs={}, tl=new T.TextureLoader(); let pend=0;
function tex(n,srgb){ const k=n+srgb; if(texs[k]) return texs[k]; pend++; const t=tl.load(A(BASE+'tex/'+n+'.jpg'+VER),()=>{pend--;pedir();},undefined,()=>{pend--;}); t.wrapS=t.wrapT=T.RepeatWrapping; t.anisotropy=MOVEL?4:8; if(srgb) t.colorSpace=T.SRGBColorSpace; return texs[k]=t; }
/* o sol que atravessa a película espelhada do trecho superior do janelão chega atenuado (conta exata, sem ruído) */
const LFB=T.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );',`getDirectionalLightInfo( directionalLight, directLight );
  { vec3 dw=transformNormalByInverseViewMatrix( directLight.direction, viewMatrix ); if(vWp.z>0.&&dw.z<0.){ vec3 hp=vWp+dw*(-vWp.z/dw.z); if(hp.x>3.8&&hp.x<7.&&hp.y>3.15&&hp.y<5.6) directLight.color*=.33; }
    if(dw.x>0.&&vWp.x<7.29){ vec3 hp=vWp+dw*((7.3-vWp.x)/dw.x); if(hp.z>13.05&&hp.z<15.5&&hp.y>4.17&&hp.y<5.85) directLight.color*=.42; } if(dw.z>0.&&vWp.z<15.49){ vec3 hp=vWp+dw*((15.5-vWp.z)/dw.z); if(hp.x>0.&&hp.x<7.3&&hp.y>4.17&&hp.y<5.85) directLight.color*=.42; } }`);
const ESP=`
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
  radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness ) * OCC;
#endif`;
const mats=[];
function material(m,modo){
  const [cor,tx,esc,ro,me,fn]=H.mats[m], o={color:new T.Color('#'+cor),roughness:ro,metalness:me};
  if(tx){ o.map=tex(tx,true); if(fn){ o.normalMap=tex(tx+'_n',false); o.normalScale=new T.Vector2(fn,fn); } }
  const M=new T.MeshStandardMaterial(o); M.name=m; M.side=/^folha/.test(m)?T.DoubleSide:T.FrontSide; M.shadowSide=T.DoubleSide; mats.push(M);
  M.onBeforeCompile=s=>{ Object.assign(s.uniforms,U);
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;\n'+(modo==='L'?'attribute vec2 uvL; varying vec2 vLm;':'attribute vec3 lz; attribute vec3 lp; varying vec3 vE; uniform float kLamp;'))
      .replace('#include <begin_vertex>','#include <begin_vertex>\nvWp=(modelMatrix*vec4(position,1.)).xyz;\n'+(modo==='L'?'vLm=uvL;':`vE=${dec('lz')}+kLamp*${dec('lp')};`));
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWp; uniform sampler2D tDia,tLamp; uniform float kLamp,uRef,uCorte,uSat,uCeu;'+(modo==='L'?'varying vec2 vLm;':'varying vec3 vE;'))
      .replace('#include <lights_fragment_begin>',LFB).replace('#include <lights_fragment_maps>',(modo==='L'?`vec3 E=${dec('texture2D(tDia,vLm).rgb')}+kLamp*${dec('texture2D(tLamp,vLm).rgb')};`:'vec3 E=vE;')+`
        float LE=dot(E,vec3(.2126,.7152,.0722)); E=mix(vec3(LE),E,uSat); if(uCeu>0.){ float ny=transformNormalByInverseViewMatrix(normal,viewMatrix).y; E=max(E,uCeu*vec3(.95,1.,1.06)*(.55+.45*ny)); LE=max(LE,uCeu*.5); } irradiance+=E; float OCC=clamp(LE/uRef,.05,1.25);`+ESP)
      .replace('#include <opaque_fragment>','if(uCorte>.5&&!gl_FrontFacing) outgoingLight=vec3(.035,.04,.045)*uRef;\n#include <opaque_fragment>'); };
  M.customProgramCacheKey=()=>modo; return M;
}
function vidro(tipo){
  if(tipo==='vidroFosco'){ const m=new T.MeshStandardMaterial({color:0xE4ECEC,roughness:.7,transparent:true,opacity:.86,side:T.DoubleSide}); mats.push(m); return m; }
  const m=new T.MeshStandardMaterial({color:0,roughness:.02,metalness:0,transparent:true,side:T.DoubleSide,depthWrite:false}); mats.push(m);
  m.blending=T.CustomBlending; m.blendSrc=T.OneFactor; m.blendDst=T.OneMinusSrcAlphaFactor; m.blendEquation=T.AddEquation;
  const pel=tipo.startsWith('pelicula'), claro=tipo==='peliculaClara';
  m.onBeforeCompile=s=>{ s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_maps>','radiance+=getIBLRadiance(geometryViewDir,geometryNormal,.03); vec3 RF=radiance;')
    .replace('#include <opaque_fragment>',`float cs=abs(dot(normalize(vViewPosition),normal)); float F=${claro?'.36+.58':pel?'.46+.5':'.07+.88'}*pow(1.-cs,5.);
      outgoingLight=RF*F${pel?'*vec3(.80,.86,.92)':''}+reflectedLight.directSpecular*.4; diffuseColor.a=1.-(1.-F)*${claro?'.62':pel?'.33':'.93'};\n#include <opaque_fragment>`); };
  m.customProgramCacheKey=()=>'g'+tipo; return m;
}
/* peças enterradas: só aparecem com o terreno escondido, então recebem a luz direta */
function enterrado(m){ const M=new T.MeshStandardMaterial({color:new T.Color('#'+H.mats[m][0]),roughness:.55,side:T.DoubleSide}); mats.push(M); return M; }
/* ---------- malhas ---------- */
const G={}; for(const k of ['lote','terreo','superior','telhado','estrutura','forro','muro','cobogo','verde','moveis','moveis2','subsolo','rot','avatar']){ G[k]=new T.Group(); cena.add(G[k]); }
const malV=[], cacheM={}, piso=[]; const luzOn=new T.MeshBasicMaterial({color:0xffffff}), luzesM=[];
prog('Montando paredes e telhado…',.5); await new Promise(r=>setTimeout(r));
for(const d of H.malhas){
  const g=new T.BufferGeometry(), p=arr(Float32Array,d.p), n=arr(Int8Array,d.n), nv=p.length/3; g.setAttribute('position',new T.BufferAttribute(p,3)); g.setAttribute('normal',new T.BufferAttribute(n,4,true));
  g.setIndex(new T.BufferAttribute(arr(d.b===2?Uint16Array:Uint32Array,d.i),1));
  if(d.modo!=='G'){ const e=H.mats[d.m][2], uv=new Float32Array(nv*2);
    for(let i=0;i<nv;i++){ const a=Math.abs(n[i*4]),b=Math.abs(n[i*4+1]),c=Math.abs(n[i*4+2]),x=p[i*3],y=p[i*3+1],z=p[i*3+2]; const [u,v]=b>=Math.max(a,c)-1?[x,z]:a>c?[z,y]:[x,y]; uv[i*2]=u/e[0]; uv[i*2+1]=v/e[1]; }
    g.setAttribute('uv',new T.BufferAttribute(uv,2)); }
  if(d.u) g.setAttribute('uvL',new T.BufferAttribute(arr(Uint16Array,d.u),2,true));
  let m; const luz=d.m==='luz'||d.m==='luzOpala';
  if(d.modo==='V'&&d.l_lamp){ g.userData={}; for(const q of ['manha','tarde','noite','lamp']) if(d['l_'+q]) g.userData[q]=new T.BufferAttribute(arr(Uint8Array,d['l_'+q]),4,true); g.setAttribute('lp',g.userData.lamp); malV.push(g); }
  const k=d.m+d.modo+(d.c==='subsolo'?'s':''); m=cacheM[k]||(cacheM[k]=d.modo==='G'?vidro(d.m):d.c==='subsolo'?enterrado(d.m):material(d.m,d.modo));
  const o=new T.Mesh(g,m); o.matrixAutoUpdate=false; o.receiveShadow=d.modo!=='G'; o.castShadow=d.modo!=='G'&&!luz&&!(d.c==='lote'&&d.modo==='L')&&d.m!=='mata';
  if(d.modo==='G') o.renderOrder=d.m.startsWith('pelicula')?3:2; if(luz) luzesM.push([o,m]);
  if(d.modo==='L'&&(d.c==='terreo'||d.c==='superior'||d.c==='lote')) piso.push(o);
  o.userData=d; G[d.c].add(o);
}
/* vegetação instanciada */
const vegMats=[];
function matVerde(c){ const m=new T.MeshStandardMaterial({color:c,roughness:.6,side:T.DoubleSide,envMapIntensity:.7}); vegMats.push(m); mats.push(m);
  m.onBeforeCompile=s=>{ s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n normal=normalize(vNormal);').replace('#include <opaque_fragment>','outgoingLight+=reflectedLight.directDiffuse*vec3(.35,.4,.1);\n#include <opaque_fragment>'); }; return m; }
{ const mt=new T.Matrix4(), q=new T.Quaternion(), e=new T.Euler(), v=new T.Vector3(), s=new T.Vector3(), c=new T.Color(); let sd=5; const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
  const cores={arv1:0x5D7F3A,arv2:0x557A38,longe:0x55733A,longe2:0x55733A,buxo:0x41662E,capim:0x7F9A48,forra:0x5E8A3C};
  const lista={}; [...H.inst,...H.longe.filter(i=>!(i[3]<-3&&Math.abs(i[1]-3.5)<30)).slice(0,MOVEL?80:150).map((i,k)=>k<(MOVEL?14:36)?i:['longe2',...i.slice(1)])].forEach(i=>(lista[i[0]]=lista[i[0]]||[]).push(i));
  for(const n in lista){ const d=H.veg[n]; const g=new T.BufferGeometry(), p=arr(Float32Array,d.p); g.setAttribute('position',new T.BufferAttribute(p,3)); g.setIndex(new T.BufferAttribute(arr(Uint16Array,d.i),1));
    g.computeBoundingBox(); const bb=g.boundingBox, cy=n.startsWith('arv')||n.startsWith('longe')?(bb.min.y+bb.max.y)/2-.4:-.2, nn=new Float32Array(p.length); for(let i=0;i<p.length;i+=3){ v.set(p[i],p[i+1]-cy,p[i+2]).normalize(); v.x+=(rnd()-.5)*.7; v.y+=(rnd()-.5)*.7; v.z+=(rnd()-.5)*.7; v.normalize(); nn[i]=v.x;nn[i+1]=v.y;nn[i+2]=v.z; } g.setAttribute('normal',new T.BufferAttribute(nn,3));
    const par=[[g,matVerde(cores[n])]]; if(d.tp){ const t=new T.BufferGeometry(); t.setAttribute('position',new T.BufferAttribute(arr(Float32Array,d.tp),3)); t.setIndex(new T.BufferAttribute(arr(Uint16Array,d.ti),1)); t.computeVertexNormals(); const tm=new T.MeshStandardMaterial({color:0x6B5946,roughness:.95}); vegMats.push(tm); mats.push(tm); par.push([t,tm]); }
    par.forEach(([g,m],k)=>{ const I=new T.InstancedMesh(g,m,lista[n].length); lista[n].forEach((i,j)=>{ e.set(0,i[4],0); I.setMatrixAt(j,mt.compose(v.set(i[1],i[2],i[3]),q.setFromEuler(e),s.setScalar(i[5]))); if(!k) I.setColorAt(j,c.setHSL(0,0,.82+.18*rnd())); }); I.castShadow=!n.startsWith('longe'); I.receiveShadow=!n.startsWith('longe'); I.frustumCulled=false; G.verde.add(I); }); }
  /* lâminas de grama nos canteiros do lote */
  const dens=MOVEL?95:260, bl=[], bn=[]; for(let i=0;i<6;i++){ const a=rnd()*6.283,x=(rnd()-.5)*.07,z=(rnd()-.5)*.07,h=.035+rnd()*.035,w=.0045,t=.35+rnd()*.5; bl.push(x-Math.sin(a)*w,0,z+Math.cos(a)*w, x+Math.sin(a)*w,0,z-Math.cos(a)*w, x+Math.cos(a)*h*t,h,z+Math.sin(a)*h*t); bn.push(0,1,0,0,1,0,.2,1,.1); }
  const gg=new T.BufferGeometry(); gg.setAttribute('position',new T.Float32BufferAttribute(bl,3)); gg.setAttribute('normal',new T.Float32BufferAttribute(bn,3));
  const tot=H.grama.reduce((a,r)=>a+Math.floor((r[1]-r[0])*(r[3]-r[2])*dens),0), I=new T.InstancedMesh(gg,matVerde(0x7C9640),tot); let j=0;
  for(const r of H.grama) for(let k=Math.floor((r[1]-r[0])*(r[3]-r[2])*dens);k--;){ e.set(0,rnd()*6.283,0); I.setMatrixAt(j,mt.compose(v.set(r[0]+rnd()*(r[1]-r[0]),-.04,r[2]+rnd()*(r[3]-r[2])),q.setFromEuler(e),s.setScalar(.8+rnd()*.6))); I.setColorAt(j++,c.setRGB(.7+rnd()*.4,.75+rnd()*.3,.6+rnd()*.3)); }
  I.receiveShadow=true; I.frustumCulled=false; G.verde.add(I);
}
/* halo das luminárias à noite */
const halos=new T.Group(); G.forro.add(halos);
{ const c=document.createElement('canvas'); c.width=c.height=64; const g=c.getContext('2d'), r=g.createRadialGradient(32,32,2,32,32,32); r.addColorStop(0,'rgba(255,214,160,.55)'); r.addColorStop(.3,'rgba(255,200,140,.16)'); r.addColorStop(1,'rgba(255,190,120,0)'); g.fillStyle=r; g.fillRect(0,0,64,64);
  const t=new T.CanvasTexture(c); t.colorSpace=T.SRGBColorSpace; const m=new T.SpriteMaterial({map:t,blending:T.AdditiveBlending,depthWrite:false,transparent:true,toneMapped:false,fog:false});
  H.geo.pend.map(p=>[p[0],p[2],p[1]]).forEach(p=>{ const s=new T.Sprite(m); s.position.set(...p); s.scale.setScalar(1.5); halos.add(s); }); halos.visible=false; }

/* ---------- luz do momento ---------- */
const pm=new T.PMREMGenerator(R), cacheLuz={}, cacheAmb=new Map(), imgs={};
const imagem=u=>new Promise((ok,no)=>{ const i=new Image(); i.onload=()=>ok(i); i.onerror=()=>no(new Error('arquivo '+u+' não encontrado')); i.src=A(u); });
const LUT=new Float32Array(256).map((_,i)=>i?Math.pow(2,i/255*H.fx+H.lo):0);
function decodifica(img,y0,h){ const w=img.width,c=document.createElement('canvas'); c.width=w; c.height=h; const g=c.getContext('2d',{willReadFrequently:true}); g.drawImage(img,0,y0,w,h,0,0,w,h); const d=g.getImageData(0,0,w,h).data, o=new Uint16Array(w*h*4);
  for(let y=0;y<h;y++) for(let x=0;x<w;x++){ const a=(y*w+(x+(w>>2))%w)*4,b=((h-1-y)*w+x)*4; for(let k=0;k<3;k++) o[b+k]=T.DataUtils.toHalfFloat(LUT[d[a+k]]); o[b+3]=15360; }
  const t=new T.DataTexture(o,w,h,T.RGBAFormat,T.HalfFloatType); t.mapping=T.EquirectangularReflectionMapping; t.minFilter=t.magFilter=T.LinearFilter; t.wrapS=T.RepeatWrapping; t.needsUpdate=true; return t; }
function ambiente(q,i){ const k=q+i; if(cacheAmb.has(k)) return cacheAmb.get(k); const t=i===0?decodifica(imgs['rua'+q],0,imgs['rua'+q].height):decodifica(imgs[q],i*128,128), r=pm.fromEquirectangular(t); t.dispose(); cacheAmb.set(k,r.texture);
  if(cacheAmb.size>7){ for(const [k2,t2] of cacheAmb) if(k2!==k&&!/[a-z]0$/.test(k2)&&t2!==ambAtual){ t2.dispose(); cacheAmb.delete(k2); break; } } return r.texture; }
async function lm(q){ if(cacheLuz[q]) return cacheLuz[q]; const t=await tl.loadAsync(A(BASE+'luz-'+q+(MOVEL&&!window.ARQ&&Q.get('hd')!=='1'&&(navigator.deviceMemory||8)<4?'-m':'')+'.jpg'+VER)); t.anisotropy=2; return cacheLuz[q]=t; }
let momento=null, lampadas=false, ambAtual=null, zona=-1, expAlvo=1, expo=1; const CORSOL={manha:[1,.93,.82],tarde:[1,.87,.70]};
async function mudarMomento(q){
  const [d,l,s,c,ru,sn]=await Promise.all([lm(q),lm('lamp'),imgs[q]||imagem(BASE+'sondas-'+q+'.jpg'+VER),imagem(BASE+'ceu-'+q+'.jpg'+VER),imgs['rua'+q]||imagem(BASE+'rua-'+q+'.jpg'+VER),imgs.noite||imagem(BASE+'sondas-noite.jpg')]); imgs.noite=sn; imgs[q]=s; imgs['rua'+q]=ru; momento=q; if(q==='noite') document.body.dataset.noite=''; else delete document.body.dataset.noite;
  for(const k in cacheLuz) if(k!==q&&k!=='lamp'){ cacheLuz[k].dispose(); delete cacheLuz[k]; }
  U.tDia.value=d; U.tLamp.value=l; for(const g of malV) g.setAttribute('lz',g.userData[q]);
  if(cena.background&&cena.background.dispose) cena.background.dispose(); cena.background=decodifica(c,0,c.height);
  { const h=cena.background.image,w=h.width; let r=[0,0,0]; for(let x=0;x<w;x+=8) for(let k=0;k<3;k++) r[k]+=T.DataUtils.fromHalfFloat(h.data[(Math.floor(h.height*.515)*w+x)*4+k])/(w/8); cena.fog.color.setRGB(...r,T.LinearSRGBColorSpace); }
  const v=H.sol[q]; sol.visible=q!=='noite'; if(sol.visible){ sol.position.set(3.5+v[0]*42,1.5+v[1]*42,9+v[2]*42); sol.color.setRGB(...CORSOL[q],T.LinearSRGBColorSpace); }
  if(zona>=0) aplicar(); lampadas=q==='noite'; auto=false; acender(); zona=-1; ajustarZona(true); $$('[data-hora]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.hora===q))); pedir(true);
}
let auto=false; const acesas=()=>lampadas||auto;
function acender(){ U.kLamp.value=acesas()?1:0; halos.visible=acesas()&&momento==='noite'; for(const [o,m] of luzesM) o.material=acesas()?(o.userData.m==='luz'?luzOn:luzOn2):(o.userData.m==='luz'?luzOff:m); $('#luzes').setAttribute('aria-pressed',String(acesas())); pedir(); }
luzOn.color.setRGB(16,11.5,7.4); const luzOff=new T.MeshBasicMaterial(); const luzOn2=new T.MeshBasicMaterial(); luzOn2.color.setRGB(4.2,3.3,2.3);
/* cada ambiente tem o seu reflexo e a sua exposição, como o olho que se adapta */
const SP=SONDAS.pontos, REF={manha:SONDAS.lum.manha.rua,tarde:SONDAS.lum.tarde.rua};
const CAIXAS={entrada:[3.5,7.3,0,3.5,0],lavabo2:[0,1.6,2.1,3.5,1],banho2:[-1.5,0,2.1,5.5,1],sala:[3.5,7.3,0,7.7,0],cozinha:[1.5,7.3,7.7,13,0],lavabo:[0,1.5,5.5,7,0],banho0:[0,1.5,10.5,13,0],gourmet:[-.1,7.4,13,15.7,0],garagem:[-1.5,3.5,0,5.5,0],quarto:[0,2.5,3.5,9.5,1],mezanino:[-1.5,7.3,0,3.5,1],corredor:[2.5,3.59,3.5,9.5,1],copa:[3.59,5.9,7.7,9.5,1],suite:[0,4.5,9.5,15.5,1],closet:[4.5,5.9,9.5,15.5,1],banho1:[5.9,7.3,7.7,13,1],suite2:[5.9,7.3,13,15.5,1]};
function acharZona(){ const p=cam.position; if(modo==='maquete') return p.z>16?SP.length-1:0; const an=p.y>P2+.6?1:0;
  for(const k in CAIXAS){ const c=CAIXAS[k]; if(c[4]===an&&p.x>=c[0]&&p.x<=c[1]&&p.z>=c[2]&&p.z<=c[3]) return SP.findIndex(s=>s[0]===k.replace(/^suite2$/,'suite')); }
  if(p.x>3.5&&p.x<7.3&&p.z>0&&p.z<7.8) return 1; if(p.x>0&&p.x<3.5&&p.z>5.5&&p.z<10.5&&!an) return 2; return p.z>8?SP.length-1:0; }
function ajustarZona(ja){ if(!momento) return; const z=acharZona(); if(z!==zona){ zona=z;
    let L=SONDAS.lum[momento][SP[z][0]]; const E0=SONDAS.lum.lamp?.[SP[z][0]], esc=momento!=='noite'&&L<.0045&&modo!=='maquete';
    if(esc!==auto){ auto=esc; if(esc&&!lampadas) aviso('Sem claridade natural aqui: a luz acendeu'); acender(); } if(acesas()&&momento!=='noite'&&E0) L+=E0*.9; ambAtual=ambiente(auto||(lampadas&&z&&z<SP.length-1&&E0>L*.4)?'noite':momento,z); const fora=ambiente(momento,0); for(const m of mats) m.envMap=vegMats.includes(m)?fora:ambAtual;
    U.uRef.value=Math.max(.004,L*3.1416);
    expAlvo=momento==='noite'?Math.min(6.5,Math.max(.6,.80*Math.pow(.32/L,.55))):Math.min(22,Math.max(1.0,1.32*(z&&z<SP.length-1?1.45:1)*Math.pow(REF[momento]/L,z===SP.length-1?.42:.86))); U.uSat.value=!z||z===SP.length-1?1:.62; luzOff.color.setScalar(L*1.4); if(ja) expo=expAlvo; pedir(); } }

/* ---------- pessoa, escada e colisão ---------- */
const LAJES=H.geo.lajes, ESC=H.geo.esc;   // vêm de casa.py: a planta e o 3D usam a mesma escada
// lance 1 sobe para a frente (z diminui), patamar no canto, lance 2 vai para o mezanino (x diminui)
const av={x:5.4,y:0,z:7.2}; let yaw=0,pitch=.05,modo='maquete',andarMapa='t'; const andar=()=>av.y>1.6?'s':'t';
const naLaje=(x,z)=>LAJES.some(r=>x>=r[0]&&x<=r[1]&&z>=r[2]&&z<=r[3]), lim=(v,a,b)=>Math.max(a,Math.min(b,v)),
  naEsc=(x,z)=>(x>ESC.x0&&x<ESC.x1&&z>ESC.z0&&z<ESC.pe)||(x>ESC.ch&&x<=ESC.x0&&z>ESC.z0&&z<ESC.z1), hEsc=(x,z)=>x>ESC.x0?lim((ESC.pe-z)/(ESC.pe-ESC.z1),0,1)*ESC.yp:ESC.yp+lim((ESC.x0-x)/(ESC.x0-ESC.ch),0,1)*(P2-ESC.yp);
function parede(x,z,y){ const a=y>1.6?'s':'t', nv=a==='s'?P2:0, r=.2; for(const w of H.mapa.paredes){ if(w.a!==a&&w.a!=='x') continue; const L=Math.hypot(w.x2-w.x1,w.z2-w.z1),ux=(w.x2-w.x1)/L,uz=(w.z2-w.z1)/L,s=(x-w.x1)*ux+(z-w.z1)*uz,d=Math.abs((x-w.x1)*uz-(z-w.z1)*ux);
    if(d>r+w.t/2||s<-r||s>L+r) continue; if(w.vaos.some(v=>(!v.v||v.co||v.ps)&&s>v.a+.08&&s<v.b-.08&&v.y0<=nv+.2&&v.y1>=nv+1.8)) continue; return true; } return false; }
function tentar(x,z){ let y=av.y; const h=hEsc(x,z), vai=naEsc(x,z)&&!(y>P2-.1&&h<2.2&&naLaje(x,z)), dentro=naEsc(av.x,av.z)&&Math.abs(y-hEsc(av.x,av.z))<.3, sobe=vai&&Math.abs(h-y)<=.45;
  if(sobe){ if(!dentro&&!(av.z>=ESC.pe-.02&&y<.1)&&!(av.x<=ESC.ch+.02&&y>P2-.1)) return false; y=h; if(x>ESC.x0) x=z<ESC.z1?Math.min(ESC.x1-.2,x):lim(x,ESC.x0+.2,ESC.x1-.2); if(z<ESC.z1) z=lim(z,ESC.z0+.2,ESC.z1-(x<ESC.x0?.2:0)); }
  else if(vai){ if(y>.1||h<2.15) return false; }                                    // por baixo da escada, só onde a altura deixa
  else if(dentro){ if(z>=ESC.pe) y=0; else if(x<=ESC.ch) y=P2; else return false; }  // guarda-corpo dos dois lados
  if(!sobe&&y>1.6&&!naLaje(x,z)) return false;
  if(!sobe&&parede(x,z,y)) return false; av.x=x; av.z=z; av.y=y; return true; }
function passo(f,l=0){ const fx=-Math.sin(yaw),fz=-Math.cos(yaw),dx=fx*f-fz*l,dz=fz*f+fx*l; if(!tentar(av.x+dx,av.z+dz)) tentar(av.x+dx,av.z)||tentar(av.x,av.z+dz); posicionar(); }
function posicionar(){ G.avatar.position.set(av.x,av.y,av.z); G.avatar.rotation.y=yaw; if(modo!=='maquete'){ cam.position.set(av.x,av.y+OLHO,av.z); cam.rotation.set(pitch,yaw,0,'YXZ'); ajustarZona(); } if(andar()!==andarMapa&&modo!=='maquete') trocarMapa(andar()); marcar(); pedir(modo==='maquete'); }
{ const m=new T.MeshStandardMaterial({color:0xE09A32,roughness:.6}); mats.push(m); const p=(g,y,x=0)=>{ const o=new T.Mesh(g,m); o.position.set(x,y,0); o.castShadow=true; G.avatar.add(o); };   // figura de escala, 1,75 m
  p(new T.SphereGeometry(.105,20,14),1.64); p(new T.CapsuleGeometry(.15,.38,6,16),1.18); p(new T.CapsuleGeometry(.075,.72,6,12),.44,-.09); p(new T.CapsuleGeometry(.075,.72,6,12),.44,.09); p(new T.CapsuleGeometry(.045,.5,6,10),1.13,-.21); p(new T.CapsuleGeometry(.045,.5,6,10),1.13,.21); }

/* ---------- mapa ---------- */
const svg=$('#mapa'), U0=-2.9,U1=17,V0=-8.95,V1=1.95; svg.setAttribute('viewBox',`${U0} ${V0} ${U1-U0} ${V1-V0}`); const cv=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const el=(t,a,p=svg)=>{ const e=document.createElementNS('http://www.w3.org/2000/svg',t); for(const k in a) e.setAttribute(k,a[k]); p.appendChild(e); return e; };
const NOMES={t:[['Garagem',1,2.8],['Entrada',4.75,1.5],['Escada',6.77,1.9],['Sala',5.6,4.6],['Jantar',5.6,6.7],['Lavabo',.75,6.25],['Cozinha',5.6,9.1],['Ilha',3.74,10.65],['Despensa',.95,8.75],['Banho',.75,11.75],['Lavand.',7.9,11.1],['Jardim',7.9,2.85],['Varal',7.9,6.95],['Churrasq.',7.92,15.6],['Varanda gourmet',3.3,14.3]],
  s:[['Mezanino',1.0,1.1],['Mezanino, faixa',5.4,2.85],['Lavabo',.8,2.8],['Banho',-.75,3.8],['Quarto',1.25,6.6],['Copa',4.6,8.6],['Suíte',2.0,11.2],['Closet',5.2,11.4],['Banho',6.6,10.4],['Sacada',3.3,14.3],['Técnica',7.9,11],['Vão duplo',5.5,5.6]]}; let marc;
function desenhar(){ svg.replaceChildren(); const cor=cv('--m-parede'),vd=cv('--m-vidro'); const R_=(x1,x2,z1,z2)=>({x:z1,y:-x2,width:z2-z1,height:x2-x1}); el('rect',{...R_(-1.5,8.5,-2.9,17),fill:cv('--m-lote')});
  H.mapa.pisos.filter(p=>p.a===andarMapa).forEach(p=>el('rect',{...R_(p.x1,p.x2,p.z1,p.z2),fill:cv(/pedra/.test(p.m)?'--m-pedra':'--m-casa')}));
  if(andarMapa==='t') el('line',{x1:-1,y1:-3.5,x2:-1,y2:-8.5,stroke:cor,'stroke-width':.11,'stroke-dasharray':'.13 .1'}); const deg=(x1,z1,x2,z2)=>el('line',{x1:z1,y1:-x1,x2:z2,y2:-x2,stroke:cor,'stroke-width':.025,opacity:.6}); for(let i=0;i<ESC.n1;i++){ const z=ESC.pe-i*ESC.run; deg(ESC.x0,z,ESC.x1,z); } for(let i=0;i<ESC.n-ESC.n1;i++){ const x=ESC.x0-i*ESC.run; deg(x,ESC.z0,x,ESC.z1); } deg(ESC.x0,ESC.pe,ESC.x0,ESC.z1); deg(ESC.ch,ESC.z1,ESC.x0,ESC.z1);
  for(const w of H.mapa.paredes){ if(w.a!==andarMapa&&w.a!=='x') continue; const L=Math.hypot(w.x2-w.x1,w.z2-w.z1),ux=(w.x2-w.x1)/L,uz=(w.z2-w.z1)/L,nv=andarMapa==='s'?P2:0; const seg=(a,b,c,l,o=1)=>{ if(b-a>.01) el('line',{x1:w.z1+uz*a,y1:-(w.x1+ux*a),x2:w.z1+uz*b,y2:-(w.x1+ux*b),stroke:c,'stroke-width':l,opacity:o}); };
    if(w.a==='x'){ seg(0,L,cor,.1,.4); continue; } if(w.vidro){ seg(0,L,vd,.07); continue; } let k=-.05; [...w.vaos].sort((a,b)=>a.a-b.a).forEach(v=>{ if(v.y1<nv+.3||v.y0>nv+2.3) return; seg(k,v.a,cor,Math.max(.11,w.t)); if(v.v) seg(v.a,v.b,vd,.07); k=v.b; }); seg(k,L+.05,cor,Math.max(.11,w.t)); }
  for(const [t,x,z] of NOMES[andarMapa]) el('text',{x:z,y:-x,'font-size':.34,'text-anchor':'middle','dominant-baseline':'middle',fill:cor,'font-weight':600,opacity:.85}).textContent=t;
  marc=el('g',{}); el('path',{fill:cv('--ambar'),opacity:.3},marc); el('circle',{r:.24,fill:cv('--ambar'),stroke:cor,'stroke-width':.05},marc); marcar(); }
function marcar(){ if(!marc) return; marc.setAttribute('opacity',andar()===andarMapa?1:.35); const u=av.z,v=-av.x,L=2.6,d=a=>[u-Math.cos(yaw+a)*L,v+Math.sin(yaw+a)*L],a=d(.5),b=d(-.5); marc.children[0].setAttribute('d',`M${u} ${v}L${a}L${b}Z`); marc.children[1].setAttribute('cx',u); marc.children[1].setAttribute('cy',v); }
function trocarMapa(a){ andarMapa=a; $$('[data-andar]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.andar===a))); desenhar(); }
$$('[data-andar]').forEach(b=>b.onclick=()=>trocarMapa(b.dataset.andar));
const pt=e=>{ const p=svg.createSVGPoint(); p.x=e.clientX; p.y=e.clientY; const q=p.matrixTransform(svg.getScreenCTM().inverse()); return [-q.y,q.x]; }; let am=false;
svg.onpointerdown=e=>{ e.preventDefault(); svg.setPointerCapture(e.pointerId); am=true; pararPasseio(); let [x,z]=pt(e), a=andarMapa; if(a==='s'&&!naLaje(x,z)){ a='t'; aviso('Ali não há piso no superior: a pessoa foi para o térreo'); trocarMapa('t'); } av.x=x; av.z=z; av.y=a==='s'?P2:naEsc(x,z)&&hEsc(x,z)<2.15?hEsc(x,z):0; if(modo!=='andar') entrar(); else posicionar(); };
svg.onpointermove=e=>{ if(!am) return; const [x,z]=pt(e),dx=x-av.x,dz=z-av.z; if(Math.hypot(dx,dz)>.35){ yaw=Math.atan2(-dx,-dz); pitch=.02; posicionar(); } }; svg.onpointerup=svg.onpointercancel=()=>am=false;
let ta; function aviso(t){ const e=$('#toast'); e.textContent=t; e.classList.add('on'); clearTimeout(ta); ta=setTimeout(()=>e.classList.remove('on'),2600); }

/* ---------- modos ---------- */
const est={modoCasa:'casa',telhado:true,cobogo:true,muro:true,verde:true,rotulos:false,moveis:Q.get('moveis')==='1',subsolo:false}; let salvo=null;
function aplicar(){ const c=est.modoCasa, d=modo!=='maquete', sup=d||c!=='terreo', tel=d||(est.telhado&&c==='casa'); G.superior.visible=sup; G.telhado.visible=tel; G.forro.visible=tel; G.estrutura.visible=tel||c==='estrutura'; const sub=est.subsolo&&!d; G.cobogo.visible=est.cobogo; G.muro.visible=est.muro; G.verde.visible=est.verde&&!sub; G.lote.visible=!sub; G.subsolo.visible=sub; G.moveis.visible=est.moveis; G.moveis2.visible=est.moveis&&sup; G.rot.visible=est.rotulos&&!d; G.rot.children.forEach(s=>s.visible=s.userData.a==='x'||(s.userData.a==='r'&&tel)||(!tel&&s.userData.a!=='r'&&(s.userData.a==='t'?c==='terreo':c!=='terreo'))); G.avatar.visible=!d; U.uCeu.value=d||momento==='noite'?0:!tel?.95:U.uCorte.value?.45:0; pedir(true); }
function botaoModo(){ $$('[data-visao]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.visao===modo))); document.body.classList.toggle('dentro',modo!=='maquete'); document.body.classList.toggle('passeio',modo==='passeio'); }
function entrar(m='andar'){ if(modo==='maquete'){ salvo=[cam.position.clone(),ctl.target.clone()]; } modo=m; ctl.enabled=false; R.clippingPlanes=[]; U.uCorte.value=0; botaoModo(); aplicar(); tamanho(); zona=-1; posicionar(); }
function sair(){ pararPasseio(); modo='maquete'; ctl.enabled=true; if(salvo){ cam.position.copy(salvo[0]); ctl.target.copy(salvo[1]); } botaoModo(); aplicar(); tamanho(); cortar(); zona=-1; ajustarZona(); }
$$('[data-visao]').forEach(b=>b.onclick=()=>{ const v=b.dataset.visao; if(v==='maquete') sair(); else if(v==='andar'){ pararPasseio(); entrar(); } else passeio(); });
/* passeio guiado: x, y(piso), z, olhar x,y,z, segundos até aqui */
const ROTA=[[1.2,0,-9.5,3.4,3.0,1,0],[1.6,0,-3.2,4.6,2.6,1,4],[1.9,0,.3,3.6,1.5,1.45,3.2],[2.9,0,1.45,6,1.6,1.7,2.4],[4.2,0,1.5,7.2,1.7,2.4,2],[5.1,0,2.7,5.5,2.4,7,2.6],[5.4,0,5.0,4.6,2.9,9,2.6],[5.7,0,8.3,3.4,1.0,11,2.8],[5.4,0,9.0,.8,1.3,8.9,2.6],[5.3,0,7.5,5.4,2.7,0,3.4],[6.0,0,4.8,6.7,2.0,.4,2.6],[6.775,0,2.95,6.7,2.6,0,2.4],[6.775,1.4,.95,5.6,3.3,.3,2.8],[6.35,1.4,.55,3.6,4.2,.6,1.8],[3.8,3.15,.55,1.0,4.8,.9,3.4],[3.1,3.15,1.3,-.4,4.9,1.5,2.2],[3.0,3.15,2.6,6.9,4.3,3.3,2.8],[5.0,3.15,2.75,5.7,3.3,7.2,2.8],[3.6,3.15,2.8,2.6,4.6,6,2.6],[3.05,3.15,3.9,3.05,4.6,9,2.2],[3.05,3.15,7.6,5.4,4.3,8.8,3.2],[3.0,3.15,9.0,2.9,4.7,14,2],[3.0,3.15,10.3,2.2,4.6,15,2],[2.4,3.15,12.2,2.6,4.5,18,2.4],[3.6,3.15,14.2,5.3,4.5,11,2.6],[6.0,3.15,14.5,6.6,4.5,10,2.6],[4.4,3.15,14.4,1.4,4.6,11,2.6],[3.4,.0,19.5,3.6,3.0,13,0],[4.4,.0,23.0,3.4,3.1,13,4.5]];
let pas=null; const cr=(a,b,c,d,t)=>.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t);
function passeio(){ entrar('passeio'); $('#folha').classList.add('recolhida'); tamanho(); pas={i:0,t:0,ant:0}; aviso('Toque na tela para assumir o controle'); pedir(); }
function pararPasseio(){ if(!pas) return; pas=null; if(modo==='passeio'){ modo='andar'; const e=new T.Euler().setFromQuaternion(cam.quaternion,'YXZ'); yaw=e.y; pitch=e.x; if(av.y>.3&&av.y<P2-.3&&!naEsc(av.x,av.z)) av.y=0; botaoModo(); posicionar(); } }
function andarPasseio(ag){ if(!pas) return; const dt=Math.min(.06,(ag-(pas.ant||ag))/1000); pas.ant=ag; const n=ROTA.length; let b=ROTA[pas.i+1]; if(!b){ sair(); return; } if(b[6]===0){ pas.i++; pas.t=0; b=ROTA[pas.i+1]; } pas.t+=dt/b[6]; if(pas.t>=1){ pas.t-=1; pas.i++; if(pas.i>=n-1){ sair(); return; } b=ROTA[pas.i+1]; if(b[6]===0){ pas.i++; b=ROTA[pas.i+1]; } }
  const a=ROTA[pas.i], z=pas.i&&a[6]!==0?ROTA[pas.i-1]:a, c=ROTA[pas.i+2]&&ROTA[pas.i+2][6]!==0?ROTA[pas.i+2]:b, t=pas.t, f=k=>cr(z[k],a[k],b[k],c[k],t), li=k=>a[k]+(b[k]-a[k])*t;
  av.x=f(0); av.y=Math.max(0,Math.min(P2,li(1))); av.z=f(2); cam.position.set(av.x,av.y+OLHO,av.z); cam.up.set(0,1,0); cam.lookAt(f(3),f(4),f(5)); yaw=new T.Euler().setFromQuaternion(cam.quaternion,'YXZ').y; ajustarZona(); if(andar()!==andarMapa) trocarMapa(andar()); marcar(); pedir(); }
/* olhar arrastando, tocar no chão para ir */
let dedo=null, ida=null; const raio=new T.Raycaster(), cv3=R.domElement;
cv3.addEventListener('pointerdown',e=>{ if(modo==='maquete') return; if(pas) pararPasseio(); ida=null; dedo={x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,t:performance.now()}; cv3.setPointerCapture(e.pointerId); });
cv3.addEventListener('pointermove',e=>{ if(modo!=='andar'||!dedo) return; const k=cam.fov/innerHeight*Math.PI/180*1.15; yaw+=(e.clientX-dedo.x)*k; pitch=Math.max(-1.3,Math.min(1.35,pitch+(e.clientY-dedo.y)*k)); dedo.x=e.clientX; dedo.y=e.clientY; posicionar(); });
cv3.addEventListener('pointerup',e=>{ if(modo==='andar'&&dedo&&Math.hypot(e.clientX-dedo.x0,e.clientY-dedo.y0)<8&&performance.now()-dedo.t<350){ const r=cv3.getBoundingClientRect(); raio.setFromCamera(new T.Vector2((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2),cam); const h=raio.intersectObjects(piso,false)[0]; if(h&&h.face.normal.y>.7&&h.distance<14) ida={x:h.point.x,z:h.point.z,n:0}; } dedo=null; });
cv3.addEventListener('pointercancel',()=>dedo=null);
let rep=null; [['#ir',1],['#voltar',-1]].forEach(([s,d])=>{ const b=$(s), pr=()=>rep=null; b.onpointerdown=e=>{ e.preventDefault(); ida=null; rep=d; pedir(); }; b.onpointerup=b.onpointerleave=b.onpointercancel=pr; b.oncontextmenu=e=>e.preventDefault(); });
const tc={}; addEventListener('keydown',e=>{ tc[e.key.toLowerCase()]=1; if(modo==='andar') pedir(); }); addEventListener('keyup',e=>delete tc[e.key.toLowerCase()]);
function mover(dt){ if(modo!=='andar') return; const v=1.75*dt; let f=(rep||0)+((tc.w||tc.arrowup)?1:0)-((tc.s||tc.arrowdown)?1:0), l=(tc.d?1:0)-(tc.a?1:0); if(tc.arrowleft) yaw+=1.6*dt; if(tc.arrowright) yaw-=1.6*dt; if(f||l||tc.arrowleft||tc.arrowright){ passo(f*v,l*v); return; }
  if(ida){ const dx=ida.x-av.x,dz=ida.z-av.z,d=Math.hypot(dx,dz); if(d<.12||ida.n++>400){ ida=null; return; } const s=Math.min(d,2.6*dt), x=av.x,z=av.z; if(!tentar(x+dx/d*s,z+dz/d*s)&&!tentar(x+dx/d*s,z)&&!tentar(x,z+dz/d*s)) ida=null; posicionar(); } }

/* ---------- camadas, corte, vistas ---------- */
const pc=$('#camadas'), bc=$('#btn-camadas'); bc.onclick=()=>{ pc.hidden=!pc.hidden; bc.setAttribute('aria-pressed',String(!pc.hidden)); bc.setAttribute('aria-expanded',String(!pc.hidden)); tamanho(); };
$$('[data-modo]').forEach(b=>b.onclick=()=>{ if(modo!=='maquete') sair(); est.modoCasa=b.dataset.modo; $$('[data-modo]').forEach(x=>x.setAttribute('aria-pressed',String(x===b))); aplicar(); voar(...encaixar(...(est.modoCasa==='casa'?VIS.persp:[[-7,19,-5],[3.5,est.modoCasa==='terreo'?.5:3.5,7]]))); });
$$('[data-camada]').forEach(b=>b.setAttribute('aria-pressed',String(!!est[b.dataset.camada]))); $$('[data-camada]').forEach(b=>b.onclick=()=>{ const k=b.dataset.camada; est[k]=!est[k]; b.setAttribute('aria-pressed',String(est[k])); aplicar(); });
const pl=new T.Plane(new T.Vector3(0,0,1),5), co=$('#corte'); function cortar(){ const z=+co.value, on=z>-4.9&&modo==='maquete'; R.clippingPlanes=on?[pl]:[]; pl.constant=-z; U.uCorte.value=on?1:0; aplicar(); const lado=on?T.DoubleSide:T.FrontSide; for(const m of mats) if(!m.transparent&&!vegMats.includes(m)&&m.name&&!/^folha/.test(m.name)&&m.side!==lado){ m.side=lado; m.needsUpdate=true; } $('#corte-val').textContent=on?`a ${z.toFixed(2).replace('.',',')} m da fachada`:'casa inteira'; pedir(true); } co.oninput=cortar;
const VIS={persp:[[-7.5,4.6,-14.5],[3.3,2.7,4]],frente:[[3.5,2.6,-19],[3.5,3.2,3]],fundo:[[3.7,9.5,31],[3.7,2.4,12]],topo:[[-11,20,-8],[3.6,1.5,8]]}; let voo=null;
function voar(p,t){ voo={p0:cam.position.clone(),t0:ctl.target.clone(),p:new T.Vector3(...p),t:new T.Vector3(...t),i:performance.now(),d:matchMedia('(prefers-reduced-motion: reduce)').matches?1:1100}; pedir(); }
$$('[data-vista]').forEach(b=>b.onclick=()=>{ if(modo!=='maquete') sair(); voar(...encaixar(...VIS[b.dataset.vista])); });
$$('[data-hora]').forEach(b=>b.onclick=async()=>{ if(b.dataset.hora===momento) return; document.body.classList.add('troca'); try{ await mudarMomento(b.dataset.hora); }catch(e){ aviso('Não consegui carregar essa luz. Verifique a conexão.'); } setTimeout(()=>document.body.classList.remove('troca'),120); });
$('#luzes').onclick=()=>{ lampadas=!acesas(); auto=false; acender(); zona=-1; ajustarZona(); };
const ret=()=>palco.clientWidth/palco.clientHeight<.8, livre=()=>Math.max(180,Math.min(palco.clientHeight,$('#folha').getBoundingClientRect().top));
function encaixar(p,t){ const w=palco.clientWidth,h=palco.clientHeight,tv=Math.tan((ret()?52:42)*Math.PI/360),me=Math.min(Math.atan(tv*w/h)*1.25,Math.atan(tv*livre()/h)*1.25),pr=(ret()?8.4:6.4)/Math.sin(me),P=new T.Vector3(...p),A=new T.Vector3(...t),d=P.clone().sub(A),L=d.length(); return [A.clone().add(d.multiplyScalar(Math.max(L,pr)/L)).toArray(),t]; }
function tamanho(){ const w=palco.clientWidth,h=palco.clientHeight,f=$('#folha').getBoundingClientRect(); R.setSize(w,h,false); cam.aspect=w/h; cam.fov=modo==='maquete'?(ret()?52:42):(ret()?84:70); cam.setViewOffset(w,h,0,(h-livre())/2,w,h); cam.updateProjectionMatrix(); $('#passos').style.bottom=(innerHeight-f.top+10)+'px'; if(!pc.hidden) pc.style.bottom=(innerHeight-f.top+8)+'px'; pedir(); }
addEventListener('resize',tamanho); window.__tam=tamanho;
$('#btn-mapa').onclick=e=>{ const r=$('#folha').classList.toggle('recolhida'); e.currentTarget.setAttribute('aria-pressed',String(!r)); tamanho(); };

/* ---------- nomes ---------- */
function rotulo(a,t,x,y,z){ const c=document.createElement('canvas'),g=c.getContext('2d'),F='600 40px Archivo, system-ui, sans-serif'; g.font=F; const w=Math.ceil(g.measureText(t).width)+36,h=66; c.width=w;c.height=h; g.font=F; g.fillStyle='rgba(24,29,33,.85)'; g.beginPath(); g.roundRect?g.roundRect(0,0,w,h,10):g.rect(0,0,w,h); g.fill(); g.fillStyle='#EEF0F1'; g.textBaseline='middle'; g.fillText(t,18,h/2+2); const m=new T.CanvasTexture(c); m.colorSpace=T.SRGBColorSpace; const s=new T.Sprite(new T.SpriteMaterial({map:m,depthTest:false,transparent:true,sizeAttenuation:false,toneMapped:false,fog:false})),k=MOVEL?.026:.019; s.scale.set(k*w/h,k,1); s.position.set(x,y,z); s.renderOrder=99; s.userData.a=a; G.rot.add(s); }
[...NOMES.t.map(n=>['t',n[0],n[1],1.4,n[2]]),...NOMES.s.map(n=>['s',n[0],n[1],P2+1.4,n[2]]),['x','Cobogó, 3,00 m',6,3.4,-1],['r','Lanternim',4,7.8,6.5],['x','Cisterna de chuva, enterrada',5.1,.9,24.4],['x','Reserva potável, enterrada',7.1,.9,-2.9],['x','Tubo canadense, enterrado',3.4,.9,17.4],['x','Captação de ar',2.2,2.0,24.0],['r','Chaminé',7.98,8.2,14.8]].forEach(r=>rotulo(...r));

/* ---------- fotos ---------- */
const FOT=window.FOTOS||[], gal=$('#galeria'), gi=$('#gal-img'); let fi=0;
function foto(i){ fi=(i+FOT.length)%FOT.length; const f=FOT[fi]; gi.src=A(BASE+'fotos/'+f.a+'.jpg'+VER); gi.alt=f.t; $('#gal-tit').textContent=f.t; $('#gal-txt').textContent=f.d; $('#gal-n').textContent=`${fi+1} de ${FOT.length}`; new Image().src=A(BASE+'fotos/'+FOT[(fi+1)%FOT.length].a+'.jpg'+VER); }
$('#btn-fotos').onclick=()=>{ pararPasseio(); foto(fi); gal.hidden=false; $('#gal-fecha').focus(); }; const fecha=()=>{ gal.hidden=true; pedir(); }; $('#gal-fecha').onclick=fecha; $('#gal-ant').onclick=()=>foto(fi-1); $('#gal-prox').onclick=()=>foto(fi+1);
$('#gal-ir').onclick=async()=>{ const f=FOT[fi]; fecha(); { const m=!!f.m; if(est.moveis!==m){ est.moveis=m; $$('[data-camada]').forEach(b=>b.setAttribute('aria-pressed',String(!!est[b.dataset.camada]))); } } if(f.h!==momento){ document.body.classList.add('troca'); await mudarMomento(f.h); document.body.classList.remove('troca'); } const [x,y,z]=f.p; av.x=x; av.z=z; av.y=y>P2?P2:0; const d=new T.Vector3(...f.o).sub(new T.Vector3(x,y,z)); yaw=Math.atan2(-d.x,-d.z); pitch=Math.atan2(d.y,Math.hypot(d.x,d.z)); entrar(); };
let gx=null; gal.addEventListener('pointerdown',e=>gx=e.clientX); gal.addEventListener('pointerup',e=>{ if(gx!==null&&Math.abs(e.clientX-gx)>45) foto(fi+(e.clientX<gx?1:-1)); gx=null; }); addEventListener('keydown',e=>{ if(gal.hidden) return; if(e.key==='Escape') fecha(); if(e.key==='ArrowRight') foto(fi+1); if(e.key==='ArrowLeft') foto(fi-1); });

/* ---------- partida ---------- */
prog('Acendendo a luz…',.62); desenhar(); botaoModo(); tamanho(); await mudarMomento(Q.get('hora')||(FOT.length?'tarde':'tarde')); prog('Últimos ajustes…',.85); aplicar(); posicionar();
{ const [p,t]=encaixar(...VIS.persp); cam.position.set(...p); ctl.target.set(...t); ctl.update(); } ctl.addEventListener('change',()=>pedir());
new MutationObserver(desenhar).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']}); matchMedia('(prefers-color-scheme: dark)').addEventListener('change',desenhar);
let ult=0, prim=true;
function quadro(ag){ const dt=Math.min(.05,(ag-ult)/1000); ult=ag;
  if(voo){ const k=Math.min(1,(ag-voo.i)/voo.d),e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2; cam.position.lerpVectors(voo.p0,voo.p,e); ctl.target.lerpVectors(voo.t0,voo.t,e); if(k>=1) voo=null; sujo=true; }
  andarPasseio(ag); mover(dt); if(modo==='maquete'&&ctl.update()) sujo=true; if(modo==='maquete'&&sujo) ajustarZona();
  if(Math.abs(expo-expAlvo)>.004*expAlvo){ expo+=(expAlvo-expo)*Math.min(1,dt*2.6); sujo=true; } else expo=expAlvo;
  if(!sujo) return; sujo=false; R.toneMappingExposure=expo; if(somb){ R.shadowMap.needsUpdate=true; somb=false; } R.render(cena,cam); if(prim&&!pend){ prim=false; $('#carregando').hidden=true; } else if(prim) sujo=true; }
if(!Q.has('manual')) R.setAnimationLoop(t=>{ if(!document.hidden) quadro(t); });
window.__q={R,cena,cam,ctl,G,av,U,quadro,mudarMomento,entrar,sair,posicionar,tentar,passeio,aplicar,est,ROTA,olhar:(y,p)=>{yaw=y;pitch=p;},exp:e=>{expo=expAlvo=e;},info:()=>({momento,zona:SP[zona]?.[0],expo,chamadas:R.info.render.calls,tri:R.info.render.triangles,pend}),pronto:()=>!pend,
  foto(px,py,pz,ox,oy,oz,fov){ if(modo==='maquete') entrar(); cam.position.set(px,py,pz); cam.lookAt(ox,oy,oz); if(fov){ cam.fov=fov; cam.updateProjectionMatrix(); } ajustarZona(true); expo=expAlvo; pedir(true); quadro(performance.now()); }};
})().catch(e=>{ const x=document.getElementById('erro'); x.textContent='Não foi possível abrir o modelo 3D. '+(e.message||e); x.hidden=false; document.getElementById('carregando').hidden=true; console.error(e); });
