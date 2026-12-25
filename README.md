# Residência Q22·L8 — Painel de Obra

Site estático (GitHub Pages) para acompanhar a construção: avanço das 13 etapas,
registro de cotações de fornecedores e comparativo cotado × estimado.
Cada gravação feita pelo site vira um **commit** nos arquivos `dados/*.json`.

## Estrutura

```
projeto_casa_pedro/
├── index.html            → painel: régua de obra, etapas, cotações, comparativo
├── blueprints.html       → caderno R02, 24 folhas A2 (F-00 a F-23), gerado do 3D
├── blueprints-r01.html   → caderno da Revisão 01, guardado para comparação
├── caderno-q22-l8-r02.pdf → o mesmo caderno em PDF vetorial A2
├── img/pranchas/         → imagens do 3D usadas nas folhas
├── circuitos.html        → instalações: E-01 a E-03 (elétrica), H-01 a H-03 (hidráulica)
├── modelo-3d.html        → casa em 3D com luz calculada: caminhar, passeio, fotos
├── modelo-3d-mobiliado.html → abre o modelo 3D com a camada de móveis ligada
├── modelo/               → geometria, luz, texturas e fotos do 3D
├── ferramentas/render/   → gerador da casa em 3D (Python + Blender)
├── ferramentas/pranchas/ → gerador das folhas, das instalações e da conferência
├── css/estilo.css
├── js/
│   ├── github.js         → leitura/escrita via API do GitHub (pvizioli/projeto_casa_pedro)
│   ├── app.js            → painel
│   ├── casa3d.js         → geometria e interface do modelo 3D
│   └── vendor/three-bundle.min.js → three.js r186 local (sem CDN)
├── dados/
│   ├── etapas.json       → 13 etapas c/ faixa de custo, status, % e custo real
│   ├── itens.json        → catálogo de itens cotáveis (IT001…)
│   └── cotacoes.json     → cotações registradas pelo site
├── docs/                 → estudos e plano de negócio
└── scripts/              → geração da planilha (GitHub Actions)
```

## Modelo 3D

`modelo-3d.html` mostra a casa construída, com ou sem móveis, com luz calculada por traçado de raios
(Blender/Cycles) gravada na geometria e sol em tempo real por cima.

- **Por fora / Entrar / Passeio**: girar a casa, caminhar (paredes, portas e escada valem) ou passeio guiado de 1 minuto.
- **Manhã / Tarde / Noite**: sol de São Paulo em 21 de julho, e as lâmpadas do projeto.
- **Camadas**: pavimentos, estrutura, corte, telhado, cobogó, muro, vegetação, nomes, móveis e o que fica enterrado (tubo canadense e reservas).
- **Fotos**: 17 imagens finais em `modelo/fotos/`.

Tudo é local (three.js r186 em `js/vendor`), cerca de 7 MB na primeira abertura. Para mudar uma medida,
edite `ferramentas/render/casa.py` (o 3D e as pranchas saem dele) e siga o `LEIA-ME.md` da mesma pasta.

## Montagem — passo a passo

### 1. Criar o repositório
1. GitHub → **New repository** → nome `projeto_casa_pedro` → **Private** → Create.
2. Envie todos os arquivos desta pasta (arraste na página "uploading an existing file"
   ou via git: `git init && git add . && git commit -m "Painel inicial" && git push`).
3. **Renomeie seu arquivo de blueprints para `blueprints.html`** e suba junto.

### 2. Ajustar o site para o seu repositório
`js/github.js` já aponta para `pvizioli/projeto_casa_pedro`. Só mude se o
repositório trocar de dono ou de nome.

### 3. Ativar o GitHub Pages
Repo → **Settings → Pages** → Source: `Deploy from a branch` →
Branch: `main` / `/ (root)` → Save.
O site fica em `https://SEU_USUARIO.github.io/projeto_casa_pedro/`.

> Repositório privado: Pages exige plano Pro. Alternativas grátis: deixar o repo
> público (os valores das cotações ficam visíveis) ou abrir o `index.html`
> localmente no navegador — a API funciona do mesmo jeito.

### 4. Gerar o token (grava as cotações)
1. GitHub → foto de perfil → **Settings → Developer settings →
   Personal access tokens → Fine-grained tokens → Generate new token**.
2. Repository access: **Only select repositories** → `projeto_casa_pedro`.
3. Permissions → Repository permissions → **Contents: Read and write**. Só isso.
4. Expiração: 90 dias (renova depois). Gere e copie.
5. No site, clique **Token** e cole. Fica salvo apenas no seu navegador.
   **Nunca commite o token em nenhum arquivo.**

### 5. Usar
- **Etapas**: mude status/avanço/custo real → botão *Salvar avanço* (1 commit).
- **Cotações**: escolha categoria → item (quantidade já vem da planilha) →
  fornecedor e preço → *Salvar cotação* (1 commit). Com 2+ cotações do mesmo
  item, a mais barata fica verde.
- **Comparativo**: faixa estimada por etapa vs. custo real/cotado.

## Circuitos (elétrica + hidráulica)

`circuitos.html` — caderno de instalações em 6 folhas A4, no mesmo padrão das blueprints
(escuro na tela, claro no PDF): **E-01/E-02** plantas de pontos da elétrica (térreo e superior),
**E-03** quadro de circuitos, **H-01/H-02** plantas da hidráulica, **H-03** quadro hidráulico.
Cada folha de planta tem a lista de circuitos ao lado — clicar isola os pontos daquele circuito
na planta. O botão ⎙ gera o PDF A4 das 6 folhas em tema claro.

Para editar: os pontos ficam em `ferramentas/pranchas/pontos.py`, em metros. Rode `circuitos.py` para
regerar a página e `gera.py --site` para as folhas F-15 a F-21. Cada ponto é `{f:'t'|'s', x, y, s:símbolo, l:rótulo}`; `rts` são os trechos
de eletroduto/tubulação desenhados. Circuitos com `dr:true` aparecem marcados — na elétrica
como **DR 30 mA**, na hidráulica como **ponto sem retorno (radier)**.

## Planilha automática

`planilha-q22-l8.xlsx` é **gerada pelo GitHub Actions**, nunca à mão.

Fluxo: você lança uma cotação no site → o site commita `dados/cotacoes.json` →
o workflow `.github/workflows/planilha.yml` dispara → `scripts/build_planilha.py`
lê os JSONs, monta o .xlsx (Resumo, Etapas, Itens, Cotações, Comparativo, Revisões),
o LibreOffice recalcula as fórmulas e o bot commita o arquivo → o link
**⤓ Planilha .xlsx** no painel passa a servir a versão nova (~1 min).

Editar o .xlsx à mão é inútil: a próxima geração sobrescreve. A fonte é o site.

Se o workflow não aparecer em Actions, confira que o arquivo
`.github/workflows/planilha.yml` está no repositório (um token sem permissão de
*Workflows* não consegue enviá-lo — nesse caso, suba-o pela interface do GitHub).

## Observações
- Os dados continuam legíveis no repo (JSON) — dá para versionar, reverter e
  auditar qualquer cotação pelo histórico de commits.
- O celular funciona normalmente: mesmo site, mesmo token.
- Se duas pessoas gravarem ao mesmo tempo pode dar conflito de `sha`;
  basta recarregar a página e salvar de novo.
