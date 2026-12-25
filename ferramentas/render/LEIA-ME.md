# Gerador da casa em 3D

Refaz a geometria, a luz e as fotos de `modelo-3d.html`. Precisa de Python com `bpy` (Blender 5.3), `numpy`, `scipy`, `opencv-python` e `oidn`.
Os scripts usam os caminhos `/home/claude/render` e `/home/claude/projeto_casa_pedro`; troque se rodar em outro lugar.

| Ordem | Arquivo | O que faz |
|---|---|---|
| 1 | `tex.py` | Texturas próprias (reboco, lambril, pedra resinada, concreto) |
| 2 | `casa.py` | **Medidas da casa.** É aqui que se muda parede, vão, forro ou telhado |
| 3 | `cena.py` | Materiais, sol de São Paulo em 21/07 (9h24 e 15h36, hora solar) e lâmpadas |
| 4 | `uv.py` | Remove faces ocultas e abre o mapa de luz |
| 5 | `bake.py 2048 28 tarde_ceu,tarde_sol,lamp,manha_ceu,manha_sol,noite_ceu` | Calcula a luz (cerca de 35 min em 2 núcleos) |
| 6 | `sondas.py` | Reflexos e exposição de cada ambiente |
| 7 | `exporta.py` | Grava `modelo/` para o navegador. Escada, lajes e pendentes do passeio saem daqui |
| 8 | `fotos.py 1440 900 26` | As 17 fotos de `modelo/fotos/` |

`moveis.py` guarda a mobília, que é uma camada separada e não faz sombra na luz calculada. `versos.py` confere faces invertidas depois de mexer em `casa.py`.

## Folhas, instalações e conferência (`ferramentas/pranchas/`)

| Arquivo | O que faz |
|---|---|
| `imagens.py pasta` | Imagens do 3D que entram nas folhas |
| `gera.py saida.pdf --site` | As 24 folhas A2 em PDF vetorial, `blueprints.html` e o PDF do site |
| `circuitos.py` | Refaz `circuitos.html` a partir de `pontos.py` |
| `confere.py` | Confere folhas, 3D, instalações e planilha contra `casa.py`. Falha se algo divergir |

Precisa de `reportlab` e das fontes Archivo e IBM Plex Mono em TTF (pasta na variável `FONTES`).
Todas as cotas são medidas no modelo; nenhuma é digitada. Os scripts `pranchas.py` e `aplica.py` são da Revisão 01 e ficam só como registro.
