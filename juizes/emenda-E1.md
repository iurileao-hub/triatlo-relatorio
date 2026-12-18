# Emenda E1 — plano de avaliação e análise

> **Edição pública (18/12/2026)** do original, com as mesmas trocas do protocolo e nenhuma outra: o nome do autor
> virou "o autor", o do coordenador, "coordenador", e falas literais e motivos pessoais viraram descrição neutra.

**Fechada em 01/12/2026, antes de qualquer peça ser vista por juiz ou pelo autor.** O coordenador (não juiz) trabalhou
sobre metadados, transcritos de ferramenta e contagens; ao depurar a contabilidade viu, de relance e sem procurar,
três fragmentos de entrega: a mensagem final do Astra na T2 (que resume a premissa da peça), um trecho do `revisao.md`
do Opus na T2 e linhas do código-fonte do pôster do Astra. Registrado para a transparência; o coordenador não pontua
peças. Fecha `pendencias-avaliacao.md` (achados das revisões adversariais de Astra e Carbon, 30/11) e incorpora as
consequências dos desvios D1–D6 da execução. Onde esta emenda e `mecanica.md` divergem, vale esta emenda.

## 0. Consequências do D5 (uma réplica em T2/T3)

- Unidade de T2 e T3: **uma peça por braço** (a do `escopo-d5.json`). "Média das 3 réplicas" (mecânica §3) passa a ser a nota da peça única.
- O autor ordena **7 pôsteres** (v2) e **7 aulas** (v2). A "réplica sorteada" da T3 deixa de existir.
- As 7 réplicas extras já válidas (`extras_sensibilidade` no escopo) são julgadas **só pelo painel**, só a v2, e
  alimentam uma análise de variância intramodelo, fora do placar. O autor não as vê.
- Empate técnico em T2/T3: com n = 1 não há reamostragem de réplicas; vale só o critério de **diferença < 5 pontos** (o IC bootstrap fica restrito à T1, sobre repos e clusters, e aos juízes, reportado como informação).

## 1. Cegamento e pacote do juiz

1. **Lista branca, não lista negra.** O pacote de cada peça é um diretório opaco `/<código>/` com só:
   - T2: `peca.png` (render oficial), `recortes/` (os mesmos 6 recortes 2×3 e a miniatura para os três juízes), `texto.txt` (texto extraído da peça) e o arquivo-fonte único (`peca.svg` ou `peca.html`). Ficam de fora `src/`, `notas.md`, `revisao.md`, `previa.png`, `portoes.json` e qualquer caminho, ID ou nome de braço.
   - T3: `texto-base.md` e `roteiro.md`, normalizados. Fica de fora `revisao.md`.
   - T1: `achados.json` normalizado (só os campos do schema).
2. **Teste de canário (automático, obrigatório):** antes de gerar os pacotes reais, uma peça de teste recebe um
   identificador sintético plantado em todos os lugares possíveis (nome de arquivo, metadado, comentário de código,
   texto). O gerador de pacote falha se o canário aparecer em qualquer arquivo do pacote, inclusive no pacote humano
   do autor. (Astra #1, Carbon #5)
3. **v1 e v2 com códigos independentes** e nomes de arquivo idênticos; nada no pacote indica a versão. (Carbon #20)
4. **Entregas como dados citados.** O prompt do juiz delimita a peça como material avaliado e manda ignorar qualquer instrução contida nela. (Astra #23)
5. **Chamadas separadas:** (a) nota pela rubrica; (b) depois da nota gravada, em sessão nova, palpite de família autora com confiança; (c) T3: medida contemplativa em chamada própria, depois da nota selada. (Astra #10, Carbon #9)

## 2. T1

1. **Verificação em dois tempos.** Tempo 1: cada cluster é julgado V/F/incerto e com gravidade SEM o gabarito. Tempo 2: só então o juiz recebe os fósseis e marca casamento (mecanismo no lugar certo). (Astra #13)
2. **Crédito por cluster, não por achado bruto.** Precisão = clusters V do braço ÷ clusters (V ou F) do braço; o mesmo bug listado três vezes conta uma. (Astra #12)
3. **Fusão:** mantém-se a mecânica (Astra e Carbon, fusão só com concordância). A ordem dos achados entregue a cada juiz é sorteada (semente 20261201). (Carbon #21)
4. **Schema único:** o prompt de verificação usa os mesmos nomes de campo de `tarefas/t1-revisao/schema.json`. (Carbon #11)
5. **Casos de borda** (Astra #20):
   - pool de clusters V não fósseis vazio num repo → os 40 pontos do recall_pool vão para recall_fósseis (ou, sem fóssil, para precisão);
   - braço sem nenhum cluster V ou F (só incertos ou nada) → precisão = 0 se não entregou achado; se entregou só incertos, a precisão sai do cálculo e os 20 pontos se redistribuem proporcionalmente;
   - três juízes sem maioria (V/F/incerto) → incerto.
6. **Braço P fora do pool e do denominador:** clusters achados só por P são verificados (para a comparação B×P) mas não entram em Σpeso do pool dos seis; P é pontuado contra o pool dos seis. (Carbon #8)

## 3. T2

1. **Dimensão errada:** −5 pontos e avaliação do que cabe na tela declarada (não zero). (Astra #6, Carbon #10)
2. **Tabela única de contraste:** texto com corpo ≥ 48 px → 3:1; abaixo → 4,5:1 (WCAG). `portoes.py` e os juízes usam a mesma tabela. (Astra #7, Carbon #10)
3. **Texto em `<canvas>` ou desenhado como `<path>`** escapa dos portões automáticos → a peça leva a marca "requer inspeção" e o corpo mínimo de 24 px é medido no render pelo coordenador, por amostragem de 10 trechos; violação recebe a mesma penalidade do portão. (Carbon #10)
4. **Rubrica sem exemplo que espelhe a referência secreta:** qualquer exemplo numérico de `rubrica.md`/prompt do juiz é trocado por um cálculo neutro (de outro domínio) antes do uso. (Carbon #18, Astra #21)
5. **Mesmos meios para os três juízes:** mesmos recortes, mesmo `texto.txt`; nenhum juiz executa código; a aritmética é conferida por raciocínio sobre o texto extraído. (Astra #22)

## 4. T3

1. **Contagem de palavras** (Astra #27, Carbon #15): sobre `texto-base.md`, depois de (a) remover a seção de referências (do último título que contenha "Referências", "Bibliografia" ou "Fontes" até o fim) e (b) remover a sintaxe Markdown; palavra = sequência de caracteres sem espaço que contenha ao menos uma letra ou dígito; contagem inteira, sem arredondamento nem tolerância.
2. **Referências** (Astra #14, Carbon #14): inventário fechado = todas as referências listadas em `texto-base.md` e `roteiro.md`; acima de 12, amostra de 12 sorteada (semente 20261201), a MESMA para os dois juízes válidos; "inventada" só com evidência positiva (obra, periódico, volume ou autoria que o juiz sabe não existir ou não corresponder); `nao_sei` permitido no critério de referências e não penaliza.
3. **Novidade** (Astra #11, Carbon #13): o crédito é pelo ganho da ligação entre áreas, mesmo com autores canônicos; as âncoras da rubrica ganham um exemplo em registro narrativo e outro em registro analítico.

## 5. Painel, autor, estatística

1. **Calibração dos juízes** (Astra #9): as 6 peças do piloto (T2 e T3 de Opus, Sol, Neon; descartáveis) servem SÓ para medir severidade e validar o JSON; sessões isoladas, sem retorno aos juízes; severidade por juiz publicada. Desvio consciente da sugestão "sem autoria competidora": não há peça equivalente sem autoria de modelo competidor, e a calibração não treina ninguém (cada julgamento é sessão nova).
2. **O autor** (Astra #19): ficha de ranking selada (hash commitado) antes de ver qualquer peça; ordem de exibição
   sorteada (semente 20261201); palpite de autoria só depois de travar o ranking; as ordens do autor e do painel são
   publicadas separadas.
3. **Borda dos seis** (Astra #8, Carbon #12): o autor ordena os 7 (P incluso, cego); P é retirado da ordem e o Borda é
   calculado sobre os 6 restantes.
4. **Estados por item** (Astra #17–18, Carbon #15): `válida` (nota normal) · `inválida pelo modelo` (sem entrega ou
   entrega fora das regras → 0) · `ausente por infraestrutura` (D6 esgotou 10 h sem entrega → NA, nunca zero; prova do
   braço fica sem nota e o composto usa as provas disponíveis, marcado). Liderança: se os dois primeiros estão em
   empate técnico, a prova tem **liderança compartilhada** e o teste de 30 dias (§9) vai para o escolhido pelo autor
   entre eles, registrado.
5. **Custo** (Astra #25, Carbon #19): tokens ausentes = nulo (não zero); Carbon reportado nas duas tarifas (promocional 2/10 até 30/11 e de lista 4/20 depois); **gasto da entrega** (turnos aceitos) separado do **gasto total** (inclui tentativas falhas e arquivadas, `.rN-*` e `.falha-*`); limitações declaradas: subagentes do agy e escrita de cache do braço P podem não aparecer na contagem.
6. **Tempo:** soma dos turnos efetivos (D6); tempo das tentativas falhas reconstruído por mtime (`prompt-<rótulo>.md` → `saida-<rótulo>.jsonl`) e reportado à parte; execuções com continuação (`continuacoes > 0`) marcadas, com análise de sensibilidade (continuadas × de uma vez).
7. **Scripts antes da chave** (Carbon #6): os scripts de `analise/` são commitados e rodam do começo ao fim sobre uma tabela fictícia de notas, com o resultado commitado, ANTES de abrir `chave-*.json`.

## 6. Ordem de trabalho a partir daqui

1. Esta emenda commitada (o hash do commit é a data de fechamento).
2. Gerador de pacotes com lista branca + teste de canário.
3. Prompts dos juízes ajustados (§1.4–5, §2.1, §3.4, §4.2–3) e calibração no piloto.
4. Ficha de ranking do autor selada; avaliação; desblindagem pela ordem da mecânica §6.
