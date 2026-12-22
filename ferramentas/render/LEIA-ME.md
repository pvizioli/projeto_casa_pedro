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
| 7 | `exporta.py` | Grava `modelo/` para o navegador |
| 8 | `fotos.py 1440 900 40` | As 14 fotos de `modelo/fotos/` |
| 9 | `pranchas.py` e `aplica.py` | Redesenham F-02 a F-07, F-10, F-14 e F-15 com as mesmas medidas. `aplica.py` parte de `blueprints_v1.html`, a versão anterior do caderno (`git show 57b59da:blueprints.html`) |

`versos.py` confere faces invertidas depois de mexer em `casa.py`.
