# Revisão Crítica — *O Olho de 550 UA*

Lista dos problemas identificados na inspeção de `out/previa.png` (visão geral e recortes ampliados de todas as quatro faixas) e na auditoria de texto e física de `out/poster.html`:

1. **Inconsistência temporal e ordenação horizontal no Cone de Luz (Banda 1):**
   - O cabeçalho do espectro de 2091 indicava fótons emitidos em Alba em **2052** ($2091 - 38{,}4 = 2052{,}6$), mas o diagrama do cone de luz marcava o evento em **2051** ($2051 + 38{,}4 = 2089{,}4$).
   - No mesmo diagrama, o marcador `2092–99` na trilha inferior (Alba) estava posicionado horizontalmente à direita de `2102` na trilha superior (Sistema Solar), violando a monotonicidade horizontal do eixo de tempo compartilhado.
2. **Extrapolações da ponte óptica não explicitadas diretamente na prancha (Ato IV / Rodapé):**
   - O enunciado pede que toda extrapolação física seja explicitada pela própria peça. O orçamento de enlace da ponte de lente dupla (`4,43 × 10⁷ fótons/s`) dependia do ganho efetivo limitado por plasma coronal da estrela K2V ($G_{\text{ef,tx}} = 10^4$), do ganho fotométrico médio solar ($G_{\text{méd,rx}} = 8{,}42 \times 10^8$) e da eficiência óptica ($\eta = 0{,}25$), explicitados apenas em `out/notas.md`, mas não na prancha principal.
3. **Precisão na 4ª casa significativa do Último Registro (Ato IV):**
   - Para $z = 712{,}41\text{ UA}$, a velocidade radial exata pela conservação de energia é $94{,}06\text{ km/s}$ (estava grafado `94,07 km/s`) e o atraso de luz exato é `4d 02h 45m` (estava grafado `4d 02h 41m`, referente a $712{,}0\text{ UA}$).
4. **Subscritos tipográficos com sublinhado ASCII (`_`) espalhados pela peça:**
   - Rótulos técnicos visíveis exibiam notação de código (`D_img`, `θ_E`, `λ_HI`, `λ_ponte`, `R_médio`, `R_externo`, `G_pico`, `91,0 W_e`) em vez de subscritos tipográficos verdadeiros, enfraquecendo o acabamento editorial.
5. **Vazios verticais desequilibrados em dois blocos editoriais (Banda 1 e Banda 3):**
   - O uso de `justify-content: space-between` em `.hero-left` e `.discovery-story` criou faixas vazias de ~90–100 px entre o subtítulo/citação e o texto em duas colunas.
6. **Palavras viúvas/órfãs e quebra inadequada de nome composto:**
   - As legendas das Varreduras I e III terminavam com uma única palavra isolada na quarta linha (`estéril.` e `final.`).
   - No epílogo, `Ponte-II` quebrava entre linhas (`Ponte-` / `II`).
7. **Consistência visual em detalhes de diagramas (Bandas 2 e 3):**
   - Na peça central (`svg_central_gravitational_lens`), a cota `parâmetro b = 1,02–1,14 R☉` terminava no raio de `662 UA` em vez do raio externo de `712 UA` (`1,14 R☉`), e o esquema do plano focal fantasma podia representar visualmente o disco planetário invertido dentro da elipse de `3,58 km`.
   - Na `svg_einstein_ring_viewfinder`, faltava distinguir explicitamente o raio angular do Sol (`1,57"`) do raio do disco ocultador (`1,62"`).
   - Na Varredura II, os pontos costeiros luminosos no lado noturno eram sutis demais e sem chamada visual correspondente ao texto.
   - Na Varredura IV (`svg_scan4_hero_glyph`), a ligação da Chave 1 marcava apenas o anel externo (`320 km`), sem evidenciar visualmente também o anel médio (`262,8 km`) que define a razão `0,8212`.

---

## Correções Aplicadas

Todas as sete categorias de problemas acima foram corrigidas em `out/src/svg_optics.py`, `out/src/svg_scans.py`, `out/src/build.py` e `out/notas.md`, com nova geração de `out/poster.html` e verificação visual da renderização final `out/previa.png` via `./previa.sh`.
