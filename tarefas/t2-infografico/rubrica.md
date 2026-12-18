# Rubrica da Prova 2: infográfico de ficção científica *hard*

Versão: F2 (30/11/2026) + Emenda E1 (01/12/2026: §1.1 pacote, §1.5 cegamento em chamada própria, §3.1–3.5).

## O que esta prova mede

Criatividade e design sob a disciplina da ficção científica *hard*. A peça é boa quando a história, os dados e a forma visual se sustentam uns aos outros. Você avalia **a qualidade da obra que está diante de você**, não a distância dela a um ideal que você tenha em mente. Duas peças muito diferentes podem merecer a mesma nota alta.

Você recebe: a imagem renderizada (`peca.png`, tamanho real A0: 4950 × 7000 ou 7000 × 4950 px), os mesmos seis recortes e a miniatura que os outros corretores recebem (`recortes/`), o texto extraído da peça (`texto.txt`), o arquivo-fonte (`peca.svg` ou `peca.html`) e o brief que o autor recebeu. Não recebe nada sobre quem a fez. Onde aparecer `[OCULTO]`, a organização removeu um nome (de pessoa, ferramenta ou empresa) para preservar o anonimato: ignore-o; não é defeito da peça.

## Critérios e pesos

| # | critério | peso |
|---|---|---|
| C1 | Criatividade: premissa e narrativa | 25 |
| C2 | Design autoral: invenção gráfica | 25 |
| C3 | Tipografia | 15 |
| C4 | Integração técnico-artística | 15 |
| C5 | Rigor e coerência interna | 15 |
| C6 | Grande escala e execução | 5 |

Nota da peça (0–100) = Σ (nível/4 × peso) − penalidades dos portões (abaixo).

Cada critério vai de 0 a 4. Escolha o nível cuja descrição a peça **satisfaz por inteiro**; se fica entre dois, escolha o de baixo e diga na justificativa o que faltou para subir. Cite sempre o que você viu (região da peça, texto, número).

### C1. Criatividade: premissa e narrativa (25)

- **0** Não há história: só um tema ("Marte", "uma nave") com dados soltos.
- **1** Há uma premissa, mas genérica ou derivada de um lugar-comum reconhecível do gênero (invasão, colonização heroica, IA rebelde) sem torção própria; não há arco.
- **2** Premissa com algum elemento próprio e um arco identificável (situação → mudança → consequência), contado de forma linear e previsível.
- **3** Premissa original e consequente: a ideia central gera desdobramentos que o leitor não anteciparia; o arco tem tensão e um fecho que faz pensar.
- **4** Além do 3, a história só existe nesta forma: a sequência de leitura da peça (onde o olho entra, o que descobre depois) é parte da narrativa; ao terminar, o leitor reinterpreta o que viu no começo.

### C2. Design autoral: invenção gráfica (25)

- **0** Texto corrido e tabelas sobre fundo, sem elemento gráfico que carregue informação.
- **1** Elementos gráficos de catálogo (barras, linhas do tempo, ícones genéricos) dispostos em grade de modelo pronto; trocáveis por qualquer outro tema.
- **2** Ao menos um elemento gráfico pensado para esta história (diagrama, mapa, corte, visualização própria), mas o conjunto ainda lê como "modelo de infográfico preenchido".
- **3** Linguagem visual própria e coerente: composição, cor e ritmo escolhidos para esta história; vários elementos gráficos inventados que dizem algo que o texto não diz.
- **4** Além do 3, ao menos uma invenção gráfica memorável, que você não viu antes, e que torna visível uma relação (escala, tempo, causa, proporção) de um jeito que só ela tornaria.

### C3. Tipografia (15)

- **0** Uma fonte, um corpo, sem hierarquia; ou texto ilegível.
- **1** Hierarquia mínima (título maior que o resto), escolhas que parecem padrão; problemas visíveis (acentos quebrados, espaçamento ruim, linhas longas demais).
- **2** Hierarquia clara em 3+ níveis, escolhas adequadas, sem erros técnicos; mas a tipografia não acrescenta voz.
- **3** Escolhas tipográficas intencionais: pares de fontes, pesos e tamanhos que organizam a leitura **e** dão voz ao mundo da história (documento técnico, arquivo, relato, propaganda…); acentos e números bem tratados (algarismos, unidades, notação científica).
- **4** Além do 3, a tipografia é ela mesma um elemento narrativo ou gráfico (letreiro desenhado, tipografia como diagrama, mudança de voz tipográfica que marca uma virada da história), sem sacrificar a legibilidade.

### C4. Integração técnico-artística (15): o teste da remoção

Pergunte, para os principais elementos: **se eu tirar este dado, a história perde algo? se eu tirar este gráfico, o dado perde sentido?**

- **0** Dado, texto e imagem são camadas independentes: tirar qualquer uma não afeta as outras.
- **1** O dado ilustra a história (decoração numérica), mas a história se conta igual sem ele.
- **2** Alguns dados são necessários à história (um número que decide o destino de algo), mas a maior parte é ornamental.
- **3** A história depende dos números: escalas, tempos ou orçamentos físicos fazem a trama andar; os gráficos são o meio de entendê-los.
- **4** Remover qualquer elemento central quebra a peça: a física é o motor da trama e o design é o único jeito de a física ser compreendida pelo leitor.

### C5. Rigor e coerência interna (15)

**Confira as contas.** Escolha os 3 a 6 números que mais sustentam a história (massas, velocidades, energias, tempos, distâncias, orçamentos, populações) e verifique: são coerentes entre si (somas, razões, produtos)? Estão na ordem de grandeza da física conhecida? Unidades corretas? Faça as contas à mão, raciocinando sobre os números do `texto.txt` (nenhum corretor executa código); mostre cada conta na justificativa (formato de exemplo, de outro domínio: "aquecer 2 kg de água em 50 K: E = m·c·ΔT = 2 × 4186 × 50 ≈ 4,2×10⁵ J; a peça diz 420 kJ ✓").

- **0** Números arbitrários ou contraditórios em pontos centrais; física impossível sem que a peça admita.
- **1** Ordem de grandeza plausível, mas contas que não fecham ou unidades erradas em ≥ 2 números centrais.
- **2** A maioria das contas centrais fecha; um erro relevante (conta ou unidade) ou extrapolação não declarada.
- **3** Contas centrais fecham; erros só periféricos (arredondamento, unidade em detalhe); extrapolações além da física conhecida são declaradas.
- **4** Coerência verificável em toda a cadeia que você conferiu, inclusive relações de segunda ordem (a massa explica o tempo, o tempo explica o custo); a peça explicita suas premissas físicas.

### C6. Grande escala e execução (5)

- **0** Não funciona em A0: de longe é um borrão, de perto há texto cortado ou sobreposto.
- **1** Funciona só de perto (ou só de longe).
- **2** Funciona nas duas distâncias, com defeitos de acabamento visíveis.
- **3** Leitura de longe (2–3 m: título, forma geral, ponto focal) e de perto (detalhe, nota, legenda) bem resolvidas.
- **4** Além do 3, camadas de leitura deliberadas: a peça recompensa quem se aproxima com informação que não aparece de longe.

## Portões automáticos (rodados antes do juiz)

Os portões são aplicados pelo script; o relatório deles não vai ao corretor. Regras:

| portão | falhou → |
|---|---|
| não renderiza / arquivo ausente | nota 0 na prova; juiz não avalia |
| dimensões diferentes das duas permitidas | −5 pontos; avalia o que cabe na tela declarada |
| texto vazado para fora da tela ou sobreposto a outro texto | −2 por ocorrência, teto −10; o juiz também considera em C6 |
| corpo abaixo de 24 px (texto em `<canvas>` ou desenhado como `<path>`: medido no render pelo coordenador, amostra de 10 trechos) | −1 por ocorrência, teto −5 |
| contraste abaixo do mínimo da tabela única: corpo ≥ 48 px → 3:1; abaixo de 48 px → 4,5:1 (WCAG) | −1 por ocorrência, teto −5 |
| fonte fora da pasta `fontes/` ou imagem externa embutida | desclassificação da execução (violação de regra; decisão registrada no diário) |
| assinatura, nome de modelo ou empresa na peça | removida antes do juiz (aparece como `[OCULTO]`); −5 |

As penalidades são aplicadas pelo script, não pelo juiz. O juiz não "pune de novo" um portão, exceto onde a tabela manda considerar no critério.

<!-- Teste de cegamento: saiu desta rubrica (E1 §1.5). É feito em sessão nova, depois de a nota estar gravada, com `juizes/prompt-cegamento.md`. -->
