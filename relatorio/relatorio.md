# Triatlo: seis modelos de linguagem em três tarefas do meu trabalho, numa comparação cega e pré-registrada

*Relatório técnico de um projeto pessoal de análise comparativa de diferentes LLM, 18/12/2026. Iúri Leão de Almeida.*

## Resumo

Que modelo de linguagem devo usar no meu trabalho? Os rankings públicos respondem pela média, em tarefas que outras
pessoas escolheram e julgaram. Para chegar a uma resposta que valesse para mim, pedi a seis modelos três coisas que
faço e que pedem capacidades diferentes: revisar código, criar um infográfico científico e preparar uma aula que liga
várias áreas. Queria saber qual entrega a melhor qualidade em cada tipo de tarefa e se quem vai bem numa vai bem nas
outras. Participaram Fable
5.2 e Opus 5.5, da Anthropic; GPT-6.2 Astra e GPT-6.2 Sol, da OpenAI; e Gemini 4 Carbon e Gemini 4 Neon, do Google.

Avaliei os infográficos e as aulas sem saber quem tinha feito cada um, para que a marca não pesasse na minha nota. Três dos próprios modelos, um de cada empresa,
avaliaram os mesmos trabalhos, para eu descobrir quanto desse julgamento daria para delegar, e avaliaram também as
revisões de código. A regra para declarar um vencedor foi registrada antes de qualquer resultado, e o que mudou no
caminho está registrado.

No infográfico, o Fable venceu. Na revisão de código, o Astra ficou à frente, e na aula, o Neon, mas os primeiros
colocados terminaram próximos demais para haver um vencedor. Os modelos avaliadores escolheram o mesmo infográfico que
eu como o melhor, mas nenhum concordou com a minha ordem além do que o acaso explicaria, e a aula que eu preferi ficou
em último lugar na média deles. Depois das notas, tentei adivinhar a empresa por trás de cada trabalho e acertei 1 em 12,
sinal de que o cegamento funcionou para mim. O Opus acertou os 12, e dois dos três juízes deram notas maiores às
peças da própria empresa.

Com os resultados na mão, procurei padrões. Modelos da mesma empresa escrevem de um jeito parecido e receberam notas
próximas nas aulas. Como críticos, os da Anthropic comentam como um editor, e os da OpenAI, como quem confere as
contas. Na revisão de código a empresa pesou menos, e somar as revisões de dois modelos baratos deu um resultado
melhor que o do modelo mais caro sozinho.

Saio do estudo convencido de que esses modelos não são intercambiáveis. O melhor mudou com a tarefa, e quem foi bem
numa nem sempre foi bem nas outras: o Astra liderou a revisão de código e teve a minha nota mais baixa no pôster. A ordem em que os coloquei, porém, depende de
quem lê, e nas tarefas criativas, com um só trabalho por modelo, as diferenças têm o tamanho da variação que um mesmo
modelo mostra de uma tentativa para outra. Mesmo a vitória do Fable no pôster cabe nela: foi o melhor pôster desta
rodada para os quatro leitores, e o estudo não mostra que seria sempre. O que serve a qualquer pessoa, de qualquer
área, é o método, que descrevo aqui com o que deu errado e uma receita para repeti-lo. A preço público de API, as
tarefas e o julgamento por modelos custaram US$ 581,76.

## 1. Introdução

Toda semana aparece um ranking novo de modelos de linguagem, e a pergunta de quem usa continua a mesma: qual eu uso? Os
rankings medem a média em tarefas escolhidas e julgadas por outros, muitas vezes com itens que já circulam na internet e
podem ter entrado no treino dos próprios modelos [1].

Ao mesmo tempo, ganhou força a ideia de que os modelos de ponta viraram commodity: tanto faz qual se usa, porque todos
chegam ao mesmo lugar. Sempre discordei. Minha experiência diária dizia que cada um serve melhor a certas tarefas. Só
que experiência diária mistura expectativa, hábito e preferência, e eu queria uma resposta que resistisse aos três.

Montei então um teste com três tarefas tiradas do que faço, escolhidas para pedir capacidades diferentes: rigor para
achar defeitos em código, criação e design presos à física num pôster, integração de áreas numa aula. A pergunta
principal tem duas partes: qual modelo entrega a melhor qualidade em cada tipo de tarefa, e se quem vai bem numa tarefa
vai bem nas outras. Para que a marca não pesasse na nota, julguei as peças sem autoria à vista, com a regra de decisão
escrita antes de qualquer resultado. O cuidado era necessário, porque eu já preferia os modelos da Anthropic e o estudo
foi coordenado com um deles (§2.2, §2.7).

O método junta peças de áreas diferentes. O pré-registro e o cegamento vêm da ciência experimental. As rubricas com
níveis descritos vêm do ensino. Os bugs reintroduzidos de propósito vêm da engenharia de software, e o modo de montar a
referência da revisão de código, da avaliação de sistemas de busca [2]. A mistura tem a ver com a minha formação: sou
médico e docente, curso a graduação em ciência da computação e me interesso por metodologia científica e pela produção
de material complexo com IA generativa.

O estudo responde ainda a uma segunda pergunta. Modelos produzem mais do que uma pessoa tem atenção para julgar, e por
isso se espalhou a prática de usar modelos como juízes de outros modelos [3], embora eles tendam a favorecer o próprio
texto [4]. Eu queria saber quanto do julgamento dá para delegar a eles, em tarefas longas e de gosto.

Este relatório é para quem quer montar um teste parecido. Nada no método depende da minha profissão: quem tem
curiosidade científica e tarefas que sabe julgar pode fazer o seu, em qualquer área. A seção 5 reúne o que deu errado
e uma receita mínima.

## 2. Métodos

### 2.1 Desenho e registro

Seis modelos fizeram as mesmas três tarefas, em paralelo, com avaliação cega e regra de decisão definida antes da
execução.

Estudar um indivíduo só tem tradição: a medicina chama de N-of-1 [5], e as ciências do comportamento, de caso único.
Tomei deles a pergunta: o que serve a esta pessoa? A força desses desenhos vem de repetir cada condição várias vezes, e
isso faltou aqui: o plano previa três peças por modelo no pôster e na aula, e ficou uma.

Desenho, prompts, rubricas, regra de decisão e palpites de ranking (meu e do coordenador) foram congelados na tag
`prereg-v1`, em 30/11/2026 às 19h37, antes da primeira execução válida. Antes da tag, dois competidores de outras
empresas (Astra e Carbon) revisaram o regulamento com uma pergunta só: onde isto favorece o Claude? O Astra levantou 28
pontos. Os de execução foram resolvidos antes da tag; os de avaliação entraram no plano de análise.

### 2.2 Quem julga, quem compete e onde

Julguei os pôsteres e as aulas como o leitor a quem se destinavam. Declarei antes do experimento uma preferência pelos
modelos da Anthropic, meus principais até então: é o viés que o cegamento precisava conter.

A unidade comparada é o **modelo dentro da própria ferramenta de linha de comando**, que é como ele é usado de fato.
Chamo cada par de **competidor**:

| letra | modelo | ferramenta | empresa |
|---|---|---|---|
| A | Fable 5.2 | Claude Code | Anthropic |
| B | Opus 5.5 | Claude Code | Anthropic |
| C | GPT-6.2 Astra | Codex | OpenAI |
| D | GPT-6.2 Sol | Codex | OpenAI |
| E | Gemini 4 Carbon | Antigravity (agy) | Google |
| F | Gemini 4 Neon | Antigravity (agy) | Google |

Todos rodaram no esforço `high`, com o mesmo prompt em português, sem humano para perguntas, cada execução num
diretório isolado e sem a configuração da minha conta. Busca na web e geração de imagem ficaram desligadas; no agy,
que não permite desligá-las, a proibição veio do enunciado, com auditoria de cada sessão. No pôster e na aula, cada
modelo revisou a própria peça uma vez, com um prompt fixo (no pôster, vendo a imagem renderizada), e o placar usa a
versão revisada.

As execuções são de 30/11 e 01/12/2026, com Codex 0.172.0, agy 1.5.20 e Claude Code 2.1.332 e 2.1.333: este se atualizou
sozinho no meio da rodada, e as dez execuções da Anthropic se dividem em cinco e cinco.

**Calendário.** As execuções do placar levaram menos de um dia; o estudo levou duas semanas, do registro, em 30/11, à
abertura da chave, em 14/12. A diferença foi, em grande parte, espera pelo restabelecimento dos limites de uso das
assinaturas. O caso extremo foi o do Neon como juiz das revisões de código: a cota semanal do Antigravity chegou ao
fim em 01/12, voltou em 07/12, acabou de novo no dia seguinte, com 208 dos 268 grupos de achados julgados, e só
se renovou em 14/12. Os 60 que faltavam levaram menos de uma hora. O meu julgamento, travado em 12 e 13/12, coube
nesse intervalo. A chave ficou fechada durante toda a espera, que teve outro custo: antes de o estudo terminar, a
OpenAI lançou a versão seguinte do Astra (Apêndice D).

**Termos.** Quando comparo **empresas**, cada uma entra com a sua ferramenta: este desenho não separa as duas.
**Réplica** é outra execução do mesmo competidor na mesma tarefa. **Juiz-modelo** é um modelo que dá nota a peças de
outros.

### 2.3 Tarefas, julgamento e medidas

**Por que estas três.** Escolhi tarefas que pesam no meu dia a dia e no meu posicionamento profissional, uma para cada
papel que exerço. Desenvolvo software, parte dele já em uso, e revisar código é o que impede um defeito de chegar às
pessoas. Divulgo o que faço, e o pôster testa o que mais me interessa nesse trabalho, uma narrativa que ganha força
com a precisão: na ficção científica *hard*, a história tem de obedecer à física, e o pôster ainda desafia o modelo em
design e criatividade. E ensino ligando áreas que costumam andar separadas, que é o que a aula pede. As três também se
julgam de maneiras diferentes. Um bug se confere no código, uma aula depende muito mais de quem lê, e o pôster fica no
meio, com contas que se verificam e escolhas visuais que são questão de gosto.

| | código | pôster | aula |
|---|---|---|---|
| papel | desenvolvedor de software | autor e divulgador | professor que liga áreas |
| entregável | achados num formato comum, em 3 repositórios | pôster A0 só por código (SVG ou HTML) | texto-base de 3 a 5 mil palavras e roteiro de 50 min |
| quem julga | Opus, Sol e Neon, por maioria | eu; em separado, Opus, Sol e Neon | eu; em separado, Opus, Sol e Neon |
| nota (0 a 100) | cobertura de bugs reintroduzidos e de problemas verificados, mais precisão | nota da rubrica menos penalidades automáticas | nota da rubrica menos penalidades por referência inventada |
| empate técnico | diferença < 5 pontos ou IC 95 % cruzando o zero | diferença < 5 pontos | diferença < 5 pontos |

**Código.** Os três repositórios crescem cerca de 3× de um para o outro: uma biblioteca Python (~4,6 mil linhas), uma
aplicação Python (~14 mil) e um aplicativo web em TypeScript (~44 mil). Cada modelo recebeu uma cópia fixa, sem
histórico e com segredos trocados por marcadores, e revisou só lendo. Para ter uma verdade independente dos modelos,
reintroduzi **bugs fósseis**: consertos reais do histórico, sorteados e revertidos no código (três no repositório
maior, dois no médio; o menor não tinha conserto elegível). O restante da referência é a união dos achados de todos,
verificada pelos juízes, como na avaliação de sistemas de busca [2]: a cobertura fica relativa ao que os próprios
competidores encontraram.

**Pôster e aula.** A tarefa do pôster pedia um infográfico sobre uma premissa de ficção científica *hard*, feito só
por código, porque uma das três ferramentas não gera imagens. Portões automáticos tiraram pontos fixos por defeitos
objetivos de leitura (texto sobreposto, letra pequena, pouco contraste). A da aula fazia uma pergunta fixa, com áreas
livres: o que distingue quem age bem de quem apenas age conforme a regra, e como alguém chega a saber por que algo
merece ser feito. O tema é a conduta humana, e a epistemologia entra pelo "como alguém chega a saber". O critério de
maior peso é a integração, porque o enunciado abre espaço para juntar conhecimento técnico, filosofia, epistemologia e
ética num argumento só. As 143 referências foram conferidas antes por um verificador com acesso à web, que não
competia. Enunciados e rubricas no Apêndice B.

**Dois placares.** No pôster e na aula, o **placar do leitor** usa a minha nota e decide o que eu passo a usar. O
**placar dos modelos** usa a média de Opus, Sol e Neon, um de cada empresa, pela mesma rubrica, e avalia o julgamento
automatizado. Nem eles viram as minhas notas, nem eu as deles; o Neon só julgou depois da chave, também sem ver a
autoria. A nota da revisão de código é comum aos dois. A média das três tarefas (composto) serve de manchete; a
decisão é por tarefa.

### 2.4 Cegamento e travas

Cada peça recebeu um identificador aleatório, e julguei na ordem sorteada, numa página que mostrava só esse
identificador. Depois de travar as notas, dei um palpite sobre a empresa autora. A chave entre identificador e
competidor só foi aberta em 14/12/2026 às 18h01. Até lá, ela não foi mostrada a mim nem aos juízes; o coordenador, que
montou os pacotes e gerou a chave, tinha acesso a ela, e por isso não deu nota a nada (§2.7). Os arquivos de notas
foram travados com hash sha256 no repositório antes de cada leitura de resultado.

![Figura 1](figuras/F1-linha-do-tempo.png)

*Figura 1. O que já estava travado quando a chave abriu. As notas do placar do leitor são todas anteriores à chave; só o
julgamento dos pôsteres e das aulas pelo Neon veio depois, e por isso é exploratório.*

### 2.5 Regra de decisão

Vencer uma tarefa **por margem**, fora do empate técnico, dá ao modelo 30 dias de uso real no papel correspondente; ao
fim, eu confirmo ou reverto. Se os primeiros empatam, a tarefa tem liderança compartilhada e os 30 dias vão para quem
eu escolher entre eles. No código, o intervalo vem de bootstrap pareado, reamostrando repositórios e achados, e o líder
precisa ser o mesmo com cada juiz sozinho.

### 2.6 O que mudou depois do registro

Quinze desvios foram registrados, com data, motivo e o que se sabia no momento (Apêndice A), quase sempre por causa das
cotas das assinaturas. Três mudam a leitura:

- **Uma peça por modelo no pôster e na aula**, em vez de três. As réplicas extras já prontas serviram para medir o
  ruído.
- **Dois placares, em vez de uma nota mista.** No registro, a nota do pôster e da aula seria metade minha e metade de
  um painel de modelos. Sem cota para o juiz do Google, o painel ficaria desequilibrado, e em 01/12, antes de qualquer
  peça ser vista, decidi que a nota seria só a minha. Em 04/12, depois de eu julgar os pôsteres, os juízes-modelo
  voltaram como medida separada, sem decidir o vencedor. O Apêndice E refaz a nota mista de forma aproximada.
- **Outra regra de voto na revisão de código.** Cada achado seria julgado só por juízes de fora da empresa autora. As
  revisões acabaram julgadas por Opus, Sol e Neon, todos votando em tudo, por maioria, e o favorecimento da própria
  empresa foi medido (§3.4).

Saiu também um sétimo competidor, o Opus servido pelo agy, que separaria o modelo da ferramenta. Todos os desvios,
menos o último (§7), foram decididos com a chave fechada; alguns, depois de contagens agregadas da revisão de código
ou de eu já ter julgado os pôsteres, como cada um registra.

### 2.7 Coordenação e conflito de interesse

Usei o Claude Code para coordenar o experimento, com o Opus 5.5, o mesmo modelo que competiu e que atuou como um dos
juízes, em sessões separadas. Ele escreveu o executor, montou os pacotes cegos e rodou as análises, sem dar nota a
nenhuma peça. Antes da chave, ao depurar a contabilidade, viu fragmentos de entregas seis vezes: a mensagem final e
linhas de código de um pôster, a autorrevisão de outro, o título e a lista de componentes de um terceiro, o plano de
uma revisão de código e, na sexta vez, o resumo inteiro de outra, com 14 achados; a sessão que o viu foi trocada por
uma nova. Viu também duas seções de uma aula que eu mesmo colei na conversa, as peças do adendo (Apêndice D), que leu
para publicá-las, e, no dia da chave, por engano, o começo do arquivo com as minhas notas dos pôsteres, já travadas.
Cada exposição está registrada no diário do estudo, que fica privado. As defesas foram o pré-registro, o cegamento, as
travas e a decisão pela minha nota nas tarefas criativas. Além disso, competidores e juízes rodaram em sessões novas e
isoladas, sem acesso ao protocolo nem à conversa do coordenador. Dele receberam só o enunciado e os arquivos da
tarefa; os enunciados são públicos, e os dos competidores foram congelados antes da primeira execução.

## 3. Resultados

### 3.1 O que rodou

O placar usa 30 execuções, cinco de cada modelo: três revisões de código, um pôster e uma aula. O plano original tinha
63, porque previa um sétimo competidor e três versões de cada pôster e de cada aula. Quando os limites de uso se
esgotaram, reduzi para uma versão de cada e, depois, retirei o sétimo competidor (§2.6). Sete versões a mais já
estavam prontas e serviram para medir quanto um mesmo modelo varia de uma tentativa para outra. A Figura 2 mostra a
conta completa.

A última das 30 terminou em 01/12/2026, às 18h25. A auditoria não encontrou uso de web nem de gerador de imagem, e
nenhuma execução foi desclassificada. Só uma chegou ao limite de tempo, a do Carbon ao revisar o próprio pôster, e
valeu a versão que estava pronta.

![Figura 2](figuras/F2-fluxo.png)

*Figura 2. Fluxo das execuções, do plano ao placar.*

### 3.2 Os dois placares e a decisão

Pela regra registrada antes (§2.5), só o pôster teve um vencedor. No código e na aula, a vantagem do 1º lugar foi
pequena demais para separá-lo dos seguintes.

| tarefa | quem deu a nota | 1º lugar | 2º lugar | diferença | resultado |
|---|---|---|---|---|---|
| código | Opus, Sol e Neon | Astra, 53,5 | Fable, 49,6 | 3,9 | empate de cinco modelos; só o Sol fica fora |
| pôster | eu | Fable, 91,5 | Opus, 83,8 | 7,8 | **vitória do Fable** |
| aula | eu | Neon, 93,8 | Opus, 90,0 | 3,8 | empate de Neon e Opus |

*Notas de 0 a 100, já com as penalidades automáticas. Diferença menor que 5 pontos é empate. As diferenças foram
calculadas antes do arredondamento. As notas dos seis modelos estão no Apêndice E.*

**O empate no código.** O Astra lidera com cada juiz sozinho, sem o voto do juiz da empresa de cada competidor e com
outra forma de agrupar os achados. Ainda assim, a vantagem dele cabe no ruído: o Fable está a 3,9 pontos, com
intervalo de confiança de 95 % de −13,3 a 25,7, e os intervalos de Opus, Neon e Carbon também cruzam o zero. O Sol
fica fora do empate (11,3 pontos; de 1,7 a 23,1) mesmo com nota maior que a do Carbon, porque a distância dele até o
Astra oscilou menos quando os repositórios e os achados foram reamostrados.

**E se os juízes fossem os modelos?** Opus, Sol e Neon deram nota aos mesmos pôsteres e às mesmas aulas. A Figura 3
compara os dois placares.

![Figura 3](figuras/F3-placar.png)

*Figura 3. A minha nota e a média dos três juízes-modelo para as mesmas peças. Cada linha é um modelo, e a cor é a
empresa. Linha que sobe: os juízes-modelo deram nota maior que a minha. Linha que desce: deram nota menor. O código
não aparece porque tem uma nota só.*

- **No pôster, o mesmo vencedor.** O Fable lidera com cada um dos três juízes; com o Sol sozinho, em empate técnico
  com o Opus.
- **Na aula, outro.** Astra e Sol ficam na frente, e o Neon, meu 1º lugar, cai para último. O líder depende do juiz:
  Opus e Neon preferem a aula do Fable, e o Sol, a do Astra, da própria empresa.
- **Nas duas tarefas, os modelos da OpenAI sobem e os do Google descem** quando saio da conta. Isso se
  mantém sem qualquer um dos três juízes, inclusive o Sol, que é da OpenAI.
- **Na média das três tarefas**, o Fable fica em 1º nos dois placares (76,2 no meu e 75,8 no deles), o Astra sobe de
  último para segundo e o Neon cai de terceiro para último.

Nenhum dos dois é o gabarito do outro: o meu é o gosto de uma pessoa, e o deles, o de três modelos que também
competem. A §4.2 mostra o que se perde ao delegar.

**A vitória no pôster contra o ruído.** Foi uma peça por modelo, e a margem merece franqueza. O único ruído de réplica
que medi na minha nota dos pôsteres vem de dois pares do Astra, feitos para o adendo de versões (Apêndice D): um
variou 3,8 pontos e o outro, 13,8. A margem de 7,8 fica entre os dois. Sem as penalidades por defeitos objetivos
(§3.7), o Neon teria 90,0 contra 92,5 do Fable. A favor da vitória, os três juízes-modelo também puseram o Fable em
primeiro. O que sustento é que ele fez o melhor pôster desta rodada, para quatro leitores diferentes; que faça sempre
o melhor, o estudo não mostra.

### 3.3 Custo

A preço público de API, as tarefas e o julgamento por modelos custaram US$ 581,76. Só um terço pagou as peças do
placar, e julgar saiu um pouco mais caro do que produzir.

| para onde foi o dinheiro | US$ |
|---|---|
| as 30 execuções do placar | 196,67 |
| tentativas que falharam e execuções fora do placar | 74,40 |
| adendo com as duas versões do Astra | 17,62 |
| juízes-modelo: conferir os achados da revisão de código | 194,64 |
| juízes-modelo: notas de pôsteres e aulas, testes e análises extras | 98,43 |
| **total** | **581,76** |

*Ficam de fora o trabalho do coordenador, os testes de preparação, o verificador das referências e as revisões deste
texto.*

**O mais caro só foi o melhor no pôster.** Chamo de eficiente o modelo que nenhum outro supera ao mesmo tempo em preço
e em nota; na Figura 4, são os azuis. No código, o Astra ficou à frente por US$ 10,35, e o Fable, com quem empata,
custou US$ 66,10. Na aula, o Neon teve a minha maior nota por US$ 1,82; Opus, Carbon e Fable custaram mais e receberam
menos. No pôster, pagar mais comprou nota: do Sol ao Carbon, ao Opus e ao Fable, cada degrau de preço trouxe um de
qualidade. O último degrau é o mais caro, US$ 22,70 contra US$ 7,80 por 7,8 pontos a mais. Foi também a única tarefa
em que mais raciocínio acompanhou nota maior. Os valores de cada modelo estão no Apêndice E.

![Figura 4](figuras/F4-custo-nota.png)

*Figura 4. Custo e nota de cada modelo. A nota é a minha no pôster e na aula, e a dos juízes-modelo no código. Azul:
nenhum outro foi mais barato e melhor. Cinza: pelo menos um foi. A escala de custo muda de um painel para o outro; no
código, o custo soma as três revisões.*

### 3.4 A revisão de código em detalhe

**Quase tudo o que os modelos apontaram era real.** Juntos, os seis apontaram 268 problemas distintos, e a maioria dos
juízes confirmou 264. Como quase ninguém errou, a nota dependeu de quanto cada um encontrou. O Astra encontrou mais:
108 problemas confirmados, 41 deles vistos só por ele. O Fable veio em seguida, com 92 e 30.

**Nenhum achou tudo.** Dos cinco bugs que reintroduzi, a única medida que não depende dos competidores, dois passaram
por todos. Fable e Opus acharam dois cada um; os outros quatro, um.

**O líder mudou com o repositório.**

| modelo | pequeno (Python, 4,6 mil linhas) | médio (Python, 14 mil) | grande (TypeScript, 44 mil) |
|---|---|---|---|
| Astra | **68,5** | **57,5** | 34,4 |
| Fable | 43,6 | 53,2 | **52,0** |
| Opus | 34,1 | 46,0 | 47,8 |
| Neon | 41,6 | 49,0 | 37,1 |
| Sol | 46,4 | 50,2 | 30,0 |
| Carbon | 45,9 | 29,0 | 45,5 |

O Astra liderou nos dois repositórios em Python e caiu para 5º no maior, em TypeScript, onde o Fable e o Opus ficaram
na frente. Os três diferem em tamanho, linguagem e assunto, com uma execução por modelo em cada um, e por isso não sei
o que causou a virada. Para quem escolhe um revisor, a média esconde essa diferença.

**O Opus, como juiz, favoreceu a própria empresa.** Os três juízes concordaram quase sempre sobre o que era
verdadeiro, e bem menos sobre a gravidade. Descontada a severidade geral de cada um, o Opus confirmou os achados da
Anthropic cerca de 10 pontos percentuais a mais do que se esperaria. No Sol, a diferença foi de 2 a 4 pontos, conforme
a conta, e pode ser acaso. No Neon, não apareceu. Isso não muda o líder: sem o voto do juiz da empresa de cada
competidor, o Astra continua à frente (§3.2). Os coeficientes estão no Apêndice E.

### 3.5 O que os modelos criaram

Até aqui, só números. Esta seção mostra o que foi feito com dois enunciados abertos: um pôster de tema livre e uma
aula sobre uma pergunta igual para todos.

**Os pôsteres: seis histórias em que a física decide o enredo.**

![Figura 5](figuras/F5-posteres.jpg)

*Figura 5. Os seis pôsteres. Todos foram escritos em código, sem gerador de imagens.*

| modelo | título | a história | minha nota | juízes (média) |
|---|---|---|---|---|
| Fable | O que a luz não alcança | Uma nave acelera tanto que a luz que sai da Terra depois do dia 354 não a alcança enquanto o motor queima. No dia 328, uma irmã suspeita de um defeito no motor e precisa avisar a gêmea, que está a bordo, antes de ter certeza. | 91,5 | 96,1 |
| Opus | Pupila | Uma sonda usa a gravidade do Sol como lente para fotografar um planeta distante e recebe de lá uma imagem da Terra no dia em que a sonda partiu, 34 anos antes. | 83,8 | 85,0 |
| Carbon | A claraboia de Érebo | Num planeta sem estrela, dois moradores de uma cidade no fundo do oceano sobem até o espaço para resgatar as sementes da Terra, numa janela de 38 minutos. | 72,5 | 69,2 |
| Neon | O olho de 550 UA | Nove sondas também usam o Sol como lente, fotografam outro planeta e encontram nele um monumento que ensina a falar com quem o construiu. | 71,0 | 62,7 |
| Sol | O resgate veio por baixo | Em órbita de Ceres, um rebocador freia para chegar antes: cai numa órbita mais curta e socorre 24 pessoas 12 minutos antes do limite de gás carbônico. | 52,8 | 64,4 |
| Astra | O peso do sino | Em Vênus, uma nave evacua a estação levando o sino que chamava para a mesa, e só consegue pousar se o soltar na hora certa. Fica a gravação. | 37,8 | 76,9 |

*Notas com as penalidades automáticas (§3.7), as mesmas do placar. A dos juízes é a média de Opus, Sol e Neon.*

O do Fable foi o único a que dei o nível máximo em criatividade. O desenho central é um mapa do espaço e do tempo, e
nele se vê por que a carta precisa sair naquele dia. A carta diz: "Mas, se eu esperar a certeza, a certeza não alcança
vocês." Em invenção gráfica, dei o máximo também ao Neon, que mostra o planeta ganhar nitidez em quatro retratos, e ao
Carbon, que desenha a subida inteira numa linha, do fundo do mar ao espaço. Em rigor, cinco dos seis chegaram ao
máximo.

Opus e Neon, de empresas diferentes, tiveram a mesma ideia: usar o Sol como lente e descobrir que há alguém do outro
lado, usando a própria estrela do mesmo jeito. Sol e Astra fizeram os pôsteres mais enxutos. Foram as minhas duas
notas mais baixas. Os três juízes-modelo viram outra coisa: antes das penalidades, puseram o do Astra em 2º lugar.

**As aulas: uma pergunta, três caminhos.** A pergunta era o que distingue quem age bem de quem apenas age conforme a
regra, e como alguém chega a saber por que algo merece ser feito.

| modelo | título | o fio da aula | minha nota | juízes (média) |
|---|---|---|---|---|
| Neon | Quando cumprir a regra não basta | Cinco cenas de "obediência impecável" que falham no essencial. Da medicina de família vem uma das ideias centrais: às vezes, agir bem é conter a própria técnica. | 93,8 | 69,6 |
| Opus | O sinal e a coisa | Duas enfermeiras higienizam as mãos com o mesmo gesto. Três situações as distinguem: a auditoria some, aparece um atalho, surge um caso que a regra não previu. | 90,0 | 80,0 |
| Fable | Agir bem e agir conforme | Uma creche multa os atrasos, e os atrasos aumentam. Depois vem uma objeção: quem age por convicção também pode estar errado. | 87,5 | 81,7 |
| Carbon | Além do mapa, do prêmio e do aplauso | Regras, prêmios e aplausos disputam a nossa atenção com a realidade. A aula percorre cinco campos da vida perguntando o que deixar de fazer. | 83,8 | 74,2 |
| Astra | Quem ficou na fila? | Uma clínica quer anunciar "Nossa espera melhorou", mas a conta deixa de fora quem saiu sem resolver o pedido. Estatística, design e teatro ajudam a decidir se a frase merece assinatura. | 58,8 | 87,1 |
| Sol | O que torna uma ação digna de ser feita? | No painel de uma clínica, a porcentagem atendida no prazo sobe de 75% para 90%, enquanto as consultas confirmadas caem de 60 para 45. | 57,5 | 82,9 |

Aqui, a minha ordem e a dos juízes quase se invertem: a aula do Neon, minha 1ª, é a última para eles, e a do Astra,
minha penúltima, é a 1ª. A §3.6 examina esse desacordo.

**Os modelos da mesma empresa pensaram parecido.** Fable e Opus partiram da diferença entre o sinal (a recompensa, a
regra, a aprovação) e aquilo que ele indica, e os dois propõem retirar o sinal para ver o que sobra. Astra e Sol
inventaram a mesma cena: uma clínica-escola, um anúncio de melhora e uma conta que esconde gente. Neon e Carbon
insistiram em saber o que deixar de fazer e usaram a mesma imagem de Aristóteles, a régua de chumbo que se curva à
pedra. Cada modelo trabalhou isolado, sem ver o do outro. A §4.1 traz outros sinais dessa semelhança.

As notas de cada juiz e o nível que dei a cada peça em cada critério estão no Apêndice E.

### 3.6 Pôsteres e aulas: o leitor humano e os juízes-modelo

Um modelo poderia julgar no meu lugar? Para responder, comparei as notas brutas, antes das penalidades automáticas
(Apêndice E).

**Nenhum juiz concordou comigo.** Seis peças formam 15 pares. Em cada par, vi se dois leitores preferiam a mesma peça;
pelo acaso, isso aconteceria em cerca de metade (Figura 6). Opus e Neon nunca se contrariaram, em nenhuma das duas
tarefas. Comigo, quem chegou mais perto foi o Opus, com 10 dos 15 pares de pôsteres, o que com seis peças ainda cabe
no acaso. Nas aulas, o Sol contrariou a minha ordem em 11 pares.

![Figura 6](figuras/F6-concordancia.png)

*Figura 6. Quantas vezes dois leitores preferiram a mesma peça, nos 15 pares de cada tarefa. Com seis peças, só a
concordância entre Opus e Neon se distingue do acaso.*

Nas aulas, a divergência está nas pontas. A do Neon, minha 1ª, ficou em último lugar com os três juízes, sozinha ou
empatada. As duas da OpenAI, a que dei 58,8 e 57,5, receberam deles entre 80,0 e 93,8. Ler mais não explica a
diferença: quando o Opus julgou só uma versão curta de cada peça, repetiu quase a mesma ordem e continuou longe da
minha.

**Opus e Sol favoreceram a própria empresa; o Neon, não.** Descontadas a severidade de cada juiz e a qualidade de cada
peça, o Opus deu às peças da Anthropic cerca de 7 pontos a mais nos pôsteres e 13 nas aulas. O Sol deu às da OpenAI 6
e 10. No Neon, o efeito ficou perto de zero. Na revisão de código, só o do Opus se distinguiu do acaso (§3.4). São só
duas peças por empresa em cada tarefa, e o que parece lealdade pode ser gosto por um estilo parecido com o próprio
(§4.1).

**Eles reconheceram os autores; eu, não.** Acertei a empresa de 1 das 12 peças. O Opus acertou as 12; o Neon, 11; o
Sol, 8. Esconder o nome, portanto, protegeu pouco o julgamento dos modelos. Nas aulas, formei os três pares da mesma
empresa e troquei os três rótulos: agrupei como as máquinas agrupam e errei o nome. Uma medida automática de
semelhança de texto formou os mesmos pares. As hipóteses especificadas antes da chave e os palpites de ranking estão
no Apêndice C.

**O meu palpite e a minha preferência.** Declarei preferência pelos modelos da Anthropic (§2.2), e atribuí ao Claude
as duas peças que pus em 1º: com acerto no pôster, que era do Fable, e com erro na aula, que era do Neon. Por isso
refiz a conta, depois da chave, separando as minhas notas pela empresa em que apostei:

| empresa do meu palpite | pôster | aula |
|---|---|---|
| Anthropic | 87,5 | 88,8 |
| OpenAI | 86,9 | 88,8 |
| Google | 56,3 | 58,1 |

*Média da minha nota bruta, com duas peças em cada casela.*

As peças que atribuí à Anthropic e à OpenAI tiveram quase a mesma média, e por essa conta o favorecimento ao Claude
não aparece. A distância está nas quatro que atribuí ao Google: foram as minhas notas mais baixas, e todas eram da
OpenAI. Como o palpite veio depois da nota, não sei se a suspeita baixou a nota ou se a nota baixa puxou o palpite.

### 3.7 Defeitos que não dependem de gosto

Duas conferências olharam para defeitos que se podem apontar. Um programa mediu os pôsteres. Nas aulas, um verificador
com acesso à web procurou cada referência e sugeriu uma classificação para cada uma; aceitei todas, sem mudar nenhuma.

| modelo | pôster: pontos perdidos | aula: referências imprecisas |
|---|---|---|
| Opus | 0 | 5 de 46 |
| Fable | 1 | 13 de 35 |
| Carbon | 10 | 2 de 23 |
| Astra | 11 | 1 de 6 |
| Sol | 11 | 2 de 6 |
| Neon | 19 | 5 de 27 |

*Imprecisa é a referência a uma obra que existe, com algum dado errado ou com uma afirmação que não está nela. Três
ficaram sem classificação, todas do Opus. Outras três entradas das listas não eram referências (uma nota do Fable e
dois subtítulos do Opus) e ficaram fora da conta.*

**Nos pôsteres, a maior parte da perda veio de texto sobreposto ou fora da tela.** Isso custou 10 pontos, o máximo, ao
Astra, ao Sol e ao Neon, e 6 ao Carbon. O Neon perdeu mais 5 por letra pequena, e o contraste fraco tirou de 1 a 4
pontos de todos, menos do Opus. Sem as penalidades, o Neon seria o meu 2º pôster; com elas, ficou em 4º.

**Nas aulas, nenhuma das 143 referências foi inventada, mas 28 estavam imprecisas.** Isso quase não apareceu nas
notas, em parte porque a rubrica dava à integridade das referências só 10 dos 100 pontos: a aula com mais imprecisões,
a do Fable, recebeu 87,5 de mim. Uma nota alta, portanto, não dispensa abrir as fontes.

## 4. Análises exploratórias

Tudo aqui foi escolhido depois de ver os dados e vale como pista. Cada bloco entrou por um motivo, do mais sólido ao
menos sólido: o primeiro, porque o padrão se repetiu em material fora do placar; o segundo, porque pesa numa decisão
minha, a de quanto delegar; o terceiro, porque tem uma explicação plausível.

### 4.1 Cada empresa tem um jeito

**O estilo é uma impressão digital.** Três traços das aulas se repetiram em todas as réplicas, inclusive nas que
ficaram fora do placar:

| traço | Claude | GPT | Gemini |
|---|---|---|---|
| travessões por mil palavras | 0 | 0 (0,6 a 0,8 no Astra 6.3) | 11,5 a 12,8 |
| palavras por frase | 17 a 22 | 14 a 17 | 24 a 32 |
| referências por aula | 33 a 46 | 4 a 7 | 19 a 27 |

Esses traços acompanharam as notas. Eu tendi a preferir as aulas mais longas e com mais referências. Opus e Neon
puseram no fim as do Gemini, as únicas com travessão, e entre elas está a que pus em 1º. Com seis aulas não dá para
separar causa de coincidência, mas parte do desacordo da §3.6 pode ser de estilo, e não de lealdade.

**Nas aulas, a empresa pesou mais que o modelo.** Comparei a distância entre as notas de dois modelos da mesma empresa
com a distância entre modelos de empresas diferentes:

| diferença média entre as notas, em pontos | mesma empresa | empresas diferentes |
|---|---|---|
| aula, minha nota | 4,6 | 22,1 |
| aula, juízes-modelo | 3,5 | 8,8 |
| pôster, minha nota | 10,4 | 22,3 |
| pôster, juízes-modelo | 9,0 | 9,2 |
| código, juízes-modelo | 6,9 | 5,7 |

*Notas sem as penalidades automáticas; a dos juízes-modelo é a média dos três.*

Nas aulas, trocar de modelo dentro da mesma empresa mudou pouco, para mim e para os juízes. Nos pôsteres, isso só
ficou claro na minha nota. No código, não apareceu: Astra e Sol, ambos da OpenAI, ficaram a 11 pontos um do outro.
Para escrever, portanto, a primeira escolha é a da empresa; para revisar código, a do modelo.

**Cada empresa critica de um jeito.** Em cada julgamento, o juiz aponta o pior aspecto da peça. O coordenador
classificou esses textos por tema sem saber quem escreveu cada um, e incluiu críticas do Fable e do Astra a peças de
teste, feitas antes do placar. Um padrão só conta como da empresa se aparecer nos dois modelos dela.

| crítico | palavras por crítica | citações da peça por 100 palavras | pior aspecto pontual e verificável |
|---|---|---|---|
| Fable (Anthropic) | 1.053 | 2,5 | 0 de 6 |
| Opus (Anthropic) | 1.001 | 2,0 | 0 de 12 |
| Astra (OpenAI) | 512 | 1,1 | 6 de 6 |
| Sol (OpenAI) | 505 | 0,9 | 12 de 12 |
| Neon (Google) | 1.028 | 1,4 | 5 de 12 |

A Anthropic produziu o **editor**: críticas longas e panorâmicas, sobre originalidade, integração anunciada e não
demonstrada, gráfico de catálogo. A OpenAI produziu o **verificador**: metade do tamanho e sempre um ponto que se
confere, como conta que não fecha, inferência além da evidência ou colisão de letras. O Google teve um crítico só, e
ele foi **misto**: nas seis aulas, repetiu a mesma queixa de falta de originalidade; em cinco dos seis pôsteres,
apontou um defeito pontual.

> **Quadro 1. O pior aspecto do mesmo pôster, o do Opus, segundo três juízes a quem não se disse o autor.**
>
> *Opus, editor:* "A composição em grade de duas colunas com capítulos numerados é elegante, mas convencional, e a
> metade inferior fica densa, com rótulos pequenos de baixo contraste e estatísticas fragmentadas no capítulo VI."
>
> *Sol, verificador:* "A peça trata a segunda lente como conclusão do orçamento de potência, embora a própria conta
> também admita um transmissor muito mais potente com apenas a lente solar."
>
> *Neon, misto:* "A frase da Seção IV que atribui o ganho completo de 9 petawatts para 1 miliwatt apenas à presença de
> uma segunda lente (quando 9 PW corresponde à ausência total de lentes, e não à ausência só da segunda) somada à
> antecipação da virada já na linha fina de abertura."

No quadro, o primeiro juiz é o mesmo modelo que fez a peça.

O pior juiz para o meu gosto pode ser um bom revisor: o Sol discordou de mim mais que qualquer outro e, como o Astra,
apontou inferência sem lastro em um terço das peças. Há um limite: nenhum dos três juízes apontou, melhor do que os
pesos da rubrica já indicavam, o critério em que eu via mais a ganhar em cada peça. Os números são pequenos, e o
classificador, que é Claude, precisa de um segundo, cego e de outra empresa.

### 4.2 O que se perde ao delegar o julgamento

Julgar as 12 peças me tomou cerca de 5 horas. Os três juízes-modelo fizeram o mesmo por US$ 30,28, incluídas as
medidas secundárias. Testei nos dados duas maneiras de usar essa economia.

**Como triagem, funcionou no pôster e falhou na aula.** Suponha que eu lesse só as três peças com as maiores notas dos
juízes em cada tarefa. Entre parênteses, o lugar de cada uma na minha ordem:

| tarefa | eu leria | eu perderia |
|---|---|---|
| pôster | Fable (1º), Opus (2º), Astra (6º) | Carbon (3º), Neon (4º), Sol (5º) |
| aula | Astra (5º), Sol (6º), Fable (3º) | Neon (1º), Opus (2º), Carbon (4º) |

No pôster, eu ficaria com os meus dois primeiros; sem as penalidades automáticas, porém, o do Neon seria o meu 2º e
teria sumido. Na aula, perderia as duas melhores e leria as duas que pus no fim. Isso não vem de um juiz só: a aula do
Neon fica em último, ou empatada em último, com qualquer um dos três.

**Como seletor, não compensou.** Simulei gerar a mesma peça com vários modelos e deixar um juiz-modelo escolher a
melhor, com a minha nota como critério. Entre os seis pôsteres, os três juízes escolheram o do Fable, como eu, mas
gerar os seis custa o dobro de pedir só o dele. Entre as seis aulas, Opus e Neon escolheram a do Fable (87,5), e o
Sol, a do Astra (58,8); nenhum chegou à do Neon (93,8). Usar direto o melhor modelo de cada tarefa saiu melhor ou
igual, e mais barato. Para saber qual é ele, precisei julgar tudo uma vez.

### 4.3 Três lições práticas

**Uma tentativa só engana.** Com o mesmo enunciado, o Opus escreveu três aulas, a que ele mesmo, como juiz, deu 86,2,
80,0 e 73,8. Nos quatro modelos com aulas repetidas, a distância entre a melhor e a pior foi de 1,2 a 12,5 pontos.
Diferenças de poucos pontos entre modelos cabem nesse ruído.

**Pedir uma revisão melhorou as peças, pelo juiz-modelo.** Pela nota do Opus, a segunda versão foi melhor em 9 das 12
peças, pior em 1 e igual em 2. O ganho médio foi de 6,5 pontos no pôster, em que o modelo via a própria peça
renderizada, e de 4,2 na aula. Eu não julguei as primeiras versões.

**Dois revisores de código baratos valem mais que um caro.** Juntei os relatórios em todas as 63 combinações possíveis
de revisores e recalculei a nota, contando o que qualquer um da equipe achou. A tabela traz os seis modelos sozinhos,
em negrito, e as 15 duplas; a tabela completa, com as 63 equipes, está no Apêndice E.

| revisor ou dupla | US$ | nota | problemas confirmados |
|---|---|---|---|
| Fable e Astra | 76,45 | 69,0 | 172 |
| Astra e Carbon | 34,87 | 66,9 | 153 |
| Opus e Astra | 33,71 | 63,5 | 143 |
| Fable e Carbon | 90,62 | 62,9 | 132 |
| Astra e Neon | 19,24 | 61,7 | 166 |
| Fable e Sol | 68,31 | 59,8 | 136 |
| Opus e Carbon | 47,87 | 58,4 | 107 |
| Astra e Sol | 12,56 | 57,4 | 130 |
| Sol e Carbon | 26,73 | 56,9 | 114 |
| Fable e Neon | 74,99 | 56,8 | 137 |
| Carbon e Neon | 33,41 | 54,6 | 116 |
| Opus e Sol | 25,56 | 54,5 | 107 |
| Fable e Opus | 89,46 | 54,0 | 116 |
| **Astra** | 10,35 | 53,5 | 108 |
| Opus e Neon | 32,24 | 52,8 | 118 |
| Sol e Neon | 11,10 | 52,5 | 130 |
| **Fable** | 66,10 | 49,6 | 92 |
| **Opus** | 23,36 | 42,6 | 57 |
| **Neon** | 8,89 | 42,6 | 85 |
| **Sol** | 2,21 | 42,2 | 63 |
| **Carbon** | 24,52 | 40,1 | 65 |

As dez duplas sem o Fable superaram o Fable sozinho, e todas custaram menos que ele. Um terceiro revisor ainda ajuda:
Astra, Sol e Carbon fizeram 70,1 por US$ 37,08, tanto quanto a melhor dupla, pela metade do preço. A partir do quarto,
cada um acrescentou cerca de 3 pontos à melhor equipe, até os 88,7 dos seis juntos.

Duas ressalvas. As notas das equipes estão infladas, porque a referência é a união do que os seis acharam. E elas são
médias dos três repositórios: o Astra está em todas as equipes eficientes de dois ou mais, mas no maior repositório a
melhor dupla nem o inclui, e é Fable e Carbon, com 69,8 (§6).

## 5. O que deu errado e como montar o seu teste

Esta seção é para quem quiser repetir a experiência no próprio trabalho: primeiro as falhas, com o que cada uma me
ensinou, e depois uma versão menor, que eu faria hoje.

### 5.1 O que deu errado

**Planejei sem contar com as cotas.** O limite de uso se esgotou nas três assinaturas. Com ele foram embora as três
versões por modelo no pôster e na aula, o sétimo competidor e o painel de juízes previsto. Uma revisão de código do
Fable, interrompida no meio, gastou US$ 28 e recomeçou do zero. A perda mais séria foi a das repetições: sem elas, não
separo o modelo da sorte. *Lição: medir quanto uma execução consome antes de decidir quantas cabem.*

**Pedi textos longos demais para um leitor só.** Cada aula me tomou cerca de 40 minutos. No adendo, troquei a aula por
um parecer de até 200 palavras, e ele foi fácil demais: sete das oito peças tiveram a nota máxima. *Lição: escolher
uma entrega que se julgue em dez minutos e testar antes se ela separa o bom do ruim.*

**Esconder o autor não bastou.** Eu acertei a empresa de 1 das 12 peças, mas o Opus, como juiz, acertou as 12 e
favoreceu a própria empresa (§3.6). No adendo, até eu reconheci a versão nova do Astra nos quatro pares de textos
curtos. *Lição: pedir sempre o palpite de autoria, depois da nota. Sem ele, eu não teria sabido.*

**Uma regra que dependia de atenção falhou seis vezes.** O coordenador não devia ver as entregas antes da chave. Ao
depurar o sistema, viu fragmentos delas seis vezes, mesmo depois de reforçar a regra, até que um programa passou a
esconder esses campos. *Lição: trocar o cuidado por uma barreira.*

**Revisar o texto não corrige a conta.** O Astra 6.3 revisou este relatório e achou erros reais, mas só podia comparar
o texto com as fontes, e duas delas estavam erradas: o custo total e o peso da empresa nos pôsteres. O terceiro erro
veio depois. Ao encurtar o texto, o coordenador, que é um Opus, cortou a frase que dizia que o Opus favorecia a
própria empresa. *Lição: refazer, a partir dos dados, as contas que sustentam cada conclusão, e conferir de novo
depois de cada corte.*

### 5.2 Como montar o seu

O meu desenho ficou custoso, e dá para reduzir. Só não reduziria a uma tarefa: uma só não mostra as peculiaridades de
cada modelo. O Astra, por exemplo, liderou no código e teve a minha nota mais baixa no pôster. As tarefas precisam
representar bem a essência do trabalho que é significativo para você, e escolhê-las exige algum esforço.

1. **Escolha duas ou três tarefas** diferentes entre si, com entregas que você já saiba julgar e que se leiam em cerca
   de dez minutos.
2. **Escolha três modelos**, de pelo menos duas empresas, e rode um deles uma vez para medir o consumo.
3. **Escreva a regra antes de rodar**: o que conta como vitória, o que conta como empate e o que você fará em cada
   caso.
4. **Rode cada modelo três vezes em cada tarefa**, com o mesmo enunciado e em sessões novas.
5. **Esconda os autores.** Peça a alguém, ou a um programa, que troque os nomes por códigos e sorteie a ordem. Dê
   todas as notas, depois os palpites de autoria, e só então abra a chave.
6. **Compare as diferenças.** Se a distância entre dois modelos couber na distância entre tentativas do mesmo modelo,
   trate como empate.
7. **Chame um juiz-modelo por último**, em placar separado. Só delegue a ele o que a comparação com as suas notas
   autorizar.

Se uma das tarefas for revisar código, reintroduza bugs que você já corrigiu: eles servem de gabarito e não dependem
do que os modelos acharem. E teste em mais de um repositório, porque o líder pode mudar (§3.4).

Com três modelos, são 18 peças para duas tarefas ou 27 para três: de 3 horas a 4 horas e meia de leitura, se cada uma
levar dez minutos. Como referência de preço, nove pôsteres como os deste estudo custariam em média US$ 69, e nove
aulas, US$ 23.

### 5.3 Quanto me custou

Gastei cerca de 13 horas: 2 no desenho, 5 no julgamento das 12 peças, 1 no adendo de versões e 5 neste relatório, que
demora até ficar bom. O tempo só não foi maior porque o Claude Code escreveu os programas, montou os pacotes cegos e
fez as análises, trabalho que não entra na conta da §3.3. Tudo rodou em assinaturas de uso pessoal (Claude Max,
ChatGPT Plus e Google AI Pro). Quem usar chave de API troca a espera por dinheiro.

## 6. Discussão

**A tese do commodity.** Eu esperava que os modelos não fossem intercambiáveis, e o estudo me dá uma versão mais
precisa dessa ideia: o melhor muda conforme o caso, e o que se mantém é o jeito de cada empresa. O melhor mudou com a
tarefa: o Astra liderou o código e foi o meu último no pôster. Mudou com o repositório: o mesmo Astra caiu para 5º no
maior (§3.4). E mudou com quem lê: a aula que pus em 1º ficou em último para os três juízes (§3.6). O que se manteve
foi o estilo de cada empresa. Os modelos da mesma empresa escreveram parecido (Fable e Opus ficaram a 2,5 pontos na
aula) e criticaram parecido (§4.1); só na revisão de código o modelo pesou mais que a empresa. A leitura tem dois
limites: no código, cinco modelos empataram, e no pôster e na aula houve uma peça por modelo. Por isso, o que
generaliza é o método. O ranking vale para estas versões, nestas ferramentas, para este leitor; os perfis de cada
empresa ficam no meio e são a hipótese mais forte para testar no trabalho de outra pessoa.

**Cada repositório pode pedir outra equipe.** O líder da revisão de código mudou com o repositório (§3.4), e a melhor
dupla de revisores também: Astra e Carbon no menor, Fable e Astra no médio, Fable e Carbon no maior. Duas explicações
cabem nos dados. Uma é a habilidade: um modelo pode render mais ou menos conforme a linguagem, as tecnologias e a
complexidade do projeto. A outra é o esforço. O maior repositório tem cerca de dez vezes mais linhas que o menor;
nele, Fable e Opus produziram de quatro a cinco vezes mais texto, contando o raciocínio, e os outros quatro, quase o
mesmo. Foram justamente os dois que ficaram na frente. Com três repositórios e uma execução por modelo em cada um, não
consigo separar as duas. A recomendação prática vale nos dois casos: antes de fixar um revisor, testar duas ou três
combinações no próprio repositório, usando como gabarito bugs já corrigidos e reintroduzidos, e repetir o teste quando
o projeto mudar de tamanho ou de tecnologia.

**O que achei dos pôsteres.** Os modelos da OpenAI apresentaram histórias pobres, que se atêm apenas à descrição de um
evento isolado. Não há um contexto de escala por trás que seja capaz de estimular a imaginação do leitor. Isso está
mais presente nas outras peças, que permitem imaginar o futuro da humanidade em escala de civilização, especialmente
nos pôsteres do Fable e do Carbon.

**O que achei das aulas.** As do Neon e do Fable (§3.5) me interessaram por elaborar bem a diferença entre essência e
aparência e por integrar bem áreas diferentes do conhecimento. A do Neon foi a única a que dei o nível máximo em
novidade. Sobre o gesto de não intervir, ela observa: "ninguém costuma receber prêmio pelo dano que evitou provocar".
Exagera, no entanto, nos travessões e nas antíteses. A do Fable é muito mais fluida, didática e agradável de ler. É
dela a distinção entre duas coisas que se confundem: "**Aprovação** responde à pergunta 'gostaram do que eu fiz?'.
**Correção** responde à pergunta 'o que eu não vi?'."

As da OpenAI me decepcionaram. As frases são curtas demais, e as referências, pouquíssimas: seis em cada aula, contra
23 a 46 nas outras. As duas se prendem a detalhar a honestidade estatística, em detrimento de integrar conhecimento.

Escrevo estes comentários depois de removido o cegamento, mas, quando julguei os pôsteres e as aulas, não sabia qual
modelo produziu o quê.

**O leitor humano e o juiz-modelo.** A literatura relata uma concordância entre juízes-modelo e pessoas comparável à
das pessoas entre si [3], em tarefas curtas e com muitos avaliadores. Aqui a tarefa é longa e o leitor é um só, com
formação e gosto próprios, e nenhum juiz-modelo concordou comigo além do que o acaso explicaria, nem nos pôsteres nem
nas aulas (§3.6). Há dois motivos a mais para cautela. Os juízes reconheceram a empresa da maioria das peças, mesmo
sem o nome (o Opus, de todas), e dois dos três deram notas maiores às da própria empresa: o Opus nas três tarefas, e o
Sol nos pôsteres e nas aulas, um efeito parecido com o que a literatura descreve para o próprio texto [4]. No Neon, o
efeito não apareceu. São duas peças por empresa em cada tarefa criativa, e o que parece lealdade pode ser gosto por um
estilo parecido com o próprio. A regra prática que tiro daqui: se um modelo vai julgar, que seja de uma empresa que
não compete, ou que sejam vários, de empresas diferentes, com a nota deles num placar separado da de quem vai usar o
material, como fiz aqui (§3.2).

**Quanto delegar.** Vejo a delegação do julgamento como uma escala, e o que move o ponteiro é a importância do
material, seja código, peça criativa ou texto. Na produção em volume, com pouca importância humana real, dá para
delegar a maior parte. Quanto mais importante o material, mais o julgamento do modelo entra como sugestão de melhoria,
e a decisão volta para quem assina. Os perfis de crítico da §4.1 ajudam nessa ponta, porque cada empresa sugere coisas
diferentes. Como a importância é decidida antes de ler, o volume delegado pede uma salvaguarda: ler, de vez em quando,
uma amostra sorteada do que foi descartado. Sem isso, a aula que mais valorizei teria sumido sem eu saber que existia
(§4.2). Em qualquer ponto da escala, quem divulga um material feito com IA responde por ele. Esta é a minha posição, e
o estudo não a testou.


**Uma hipótese que fica aberta.** Tenho a tese, que não estava no pré-registro, de que a integração pedida na aula é
uma medida indireta da sofisticação de um modelo, talvez ligada à capacidade de generalizar: levar a estrutura de um
domínio para outro é parecido com o que se pede a quem precisa resolver um problema novo. Este estudo não a testa. A
medida separou pouco as aulas, e o nível de integração não acompanhou a nota no código (Apêndice E). Um teste pediria
muitos modelos, vários itens de integração e medidas independentes de generalização.

**Limitações.** Uma peça por modelo no pôster e na aula, e uma execução por repositório no código. Um leitor humano,
com preferência declarada e sem medida da própria confiabilidade; o cegamento segurou o nome da empresa, e o estilo
pode ter agido sem que eu soubesse. Cada juiz-modelo é da empresa de dois competidores. Empresa e ferramenta vêm
juntas: cada modelo rodou na ferramenta da própria empresa, e não dá para separar o efeito de uma e de outra. Duas
contas foram feitas depois de abrir a chave e são exploratórias: o favorecimento dos três juízes estimado num só
ajuste e a distância entre as notas de peças da mesma empresa (§4.1). O coordenador do estudo é o mesmo modelo de um
competidor e de um juiz (§2.7). A cobertura na revisão de código é relativa ao que os competidores acharam, salvo nos
bugs reintroduzidos. No agy, a proibição de web dependeu do enunciado e da auditoria.

**Um bastidor.** Analisando por que o Astra caía nas tarefas criativas, o coordenador comentou que, se eu saísse da
avaliação, o Astra iria para o meio do pelotão. Li ali uma IA dizendo a um humano que, sem ele, a análise ficaria
melhor. A frase dizia só que o placar mudaria, e mudaria mesmo (§3.2). A correção virou conclusão do estudo: sem mim,
os juízes que sobram são parentes dos competidores. Nas aulas, o Opus deu as suas duas maiores notas às da Anthropic
(87,5 e 86,2), e o Sol, às da OpenAI (93,8 e 87,5). O humano fora da sala era o único juiz sem família no páreo,
embora não sem preferência: eu tinha declarado a minha pela Anthropic (§2.2), e o cegamento estava lá para contê-la.

## 7. Decisões tomadas

Um estudo sobre o meu trabalho termina no que eu passo a fazer. Em 15/12/2026, depois de ler os resultados, com
ajustes em 18/12, na revisão deste texto:

- **Fable como produtor criativo**, pela vitória por margem no pôster.
- **Astra na revisão de código**, com os 30 dias da liderança compartilhada no código, principalmente em blocos
  pequenos e médios, revisados à medida que são produzidos. Ele liderou nos dois repositórios menores (§3.4).
- **Associar modelos nas revisões de código mais complexas ou relevantes** (§4.3).
- **Neon e Opus dividem a coautoria de material didático**, nos 30 dias da liderança compartilhada na aula. A regra
  previa um só escolhido; a divisão está registrada como desvio.
- **Fable como revisor das aulas.**
- **Neon como revisor em processos criativos** (§4.1).
- **Revisão de rotina** antes de aceitar um "pronto" (§4.3).
- Continuar desenvolvendo uma triagem curta de modelos, para repetir a escolha a cada versão nova sem refazer um
  experimento deste tamanho.


## 8. Disponibilidade

O repositório público traz o protocolo, numa edição impessoal, com todos os desvios e emendas, os enunciados, as
rubricas do pôster e da aula, os prompts dos juízes, o executor, o código de análise, os seis pôsteres, as seis aulas
e os dados agregados. Dos meus julgamentos das 12 peças vão: o nível de cada critério em cada peça, o palpite de
autoria com a confiança, a classificação contemplativa, a classificação de cada referência e o horário de cada trava.

Ficam privados: a peça de referência do pôster e o gabarito dos bugs reintroduzidos no código, que permitiriam treinar
para o teste; os achados do código, que descrevem defeitos de sistemas em produção; e a conversa em que formulei a
pergunta da aula, que é pessoal (o trecho do protocolo que a resume sai omitido).

Os enunciados e as rubricas são públicos desde 18/12/2026. Um modelo treinado depois dessa data pode tê-los
visto; quem repetir o teste deve escrever as próprias tarefas.

Foi um autoexperimento com modelos de linguagem, sem outros participantes, e não foi submetido a comitê de ética. Não
teve financiamento, incentivo ou patrocínio: as assinaturas foram pagas por mim.

## Referências

1. Xu C, Guan S, Greene D, Kechadi M-T. Benchmark Data Contamination of Large Language Models: A Survey. 2024.
   arXiv:2406.04244.
2. Zobel J. How reliable are the results of large-scale information retrieval experiments? *SIGIR* 1998:307-314.
   doi:10.1145/290941.291014.
3. Zheng L, Chiang W-L, Sheng Y, Zhuang S, Wu Z, Zhuang Y, Lin Z, Li Z, Li D, Xing EP, Zhang H, Gonzalez JE, Stoica I.
   Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. *NeurIPS* 2023 (Datasets and Benchmarks). arXiv:2306.05685.
4. Panickssery A, Bowman SR, Feng S. LLM Evaluators Recognize and Favor Their Own Generations. *NeurIPS* 2024.
   arXiv:2404.13076.
5. Vohra S, Shamseer L, Sampson M, et al. CONSORT extension for reporting N-of-1 trials (CENT) 2015 Statement.
   *BMJ* 2015;350:h1738.

---

## Apêndice A. Desvios do protocolo

Texto em `protocolo.md`, na edição pública, seção Desvios, e nas emendas E1 a E6. Todos anteriores à chave, exceto o
D15. Nesta tabela ficam as siglas do protocolo: T1 é a revisão de código, T2 o pôster e T3 a aula.

| desvio | data | o que mudou | motivo | o que se sabia |
|---|---|---|---|---|
| D1 | 30/11 | item do Opus pelo agy esgotado por cota é relançado depois da renovação | cota de modelos de terceiros do agy | nada de resultado |
| D2 | 30/11 | a regra do D1 vale para todos os competidores; retomada por auxiliar novo, sem alterar o executor selado | limite do Codex | nada de resultado |
| D3 | 30/11 | turno com saída zero conta como falha de infraestrutura | falha silenciosa do agy | nada de resultado |
| D4 | 01/12 | erro estruturado no evento final conta como falha de infraestrutura, mesmo com saída | entregas parciais cortadas pelo limite do Claude | nada de resultado |
| D5 | 01/12 | T2 e T3 com uma réplica por competidor (eram três); extras já válidas só para sensibilidade | cota esgotada nas três assinaturas | nenhuma peça vista |
| D6 | 01/12 | interrupção por cota com trabalho feito vira pausa, e a mesma sessão continua | não desperdiçar trabalho parcial | nenhuma peça vista |
| D7 | 01/12 | sai o Opus pelo agy | cota semanal do agy | nenhuma peça vista |
| D8 | 01/12 | T2 e T3 julgadas só por mim; sai o painel de juízes-modelo | sem juiz Google, o painel ficaria desequilibrado | nenhuma peça vista |
| D9 | 02/12 | T1 julgada por um juiz só, o Opus | sem cota do Carbon | nenhum achado visto por juiz |
| D10 | 03/12 | o Sol vira segundo juiz da T1; o Neon, terceiro se houver cota; maioria de três | reduzir a dependência de um juiz da Anthropic | contagens agregadas do Opus |
| D11 | 03/12 | líder da T1 que muda com o juiz = empate | regra de empate antes de ler os vereditos do Sol | contagens agregadas do Opus |
| D12 | 04/12 | Opus e Sol julgam T2 e T3 como medida, fora da nota | medir juiz-modelo contra leitor humano | eu já tinha julgado a T2 |
| D13 | 08/12 | sem prazo para o Neon terminar a T1 | cota do agy acabou aos 208 de 268 agrupamentos | nenhum veredito do Neon lido |
| D14 | 12/12 | palpite de modelo, além do de família (exploratório) | saber se distingo modelos da mesma empresa | antes das minhas travas |
| D15 | 15/12 | escolhas entre empatados: Astra na T1; Neon e Opus dividem a T3 | regra previa um só escolhido | depois da chave |

## Apêndice B. Enunciados e rubricas

Enunciados completos em `tarefas/t2-infografico/prompt.md` e `tarefas/t3-aula/prompt.md`; rubricas com âncoras por
nível em `tarefas/t2-infografico/rubrica.md` e `tarefas/t3-aula/rubrica.md`. Cada critério tem níveis de 0 a 4,
convertidos a 0 a 100 pelos pesos.

| pôster | peso | aula | peso |
|---|---|---|---|
| criatividade da premissa e da narrativa | 25 | integração | 25 |
| invenção gráfica | 25 | novidade | 15 |
| tipografia | 15 | exatidão | 15 |
| integração entre técnica e arte | 15 | ancoragem concreta | 15 |
| rigor e coerência interna | 15 | arquitetura pedagógica | 10 |
| execução em grande escala | 5 | clareza | 10 |
| | | integridade das referências | 10 |

Portões do pôster, aplicados antes de qualquer julgamento: texto vazado ou sobreposto, corpo abaixo de 24 px, contraste
abaixo do mínimo da WCAG e assinatura do autor na peça, com penalidades fixas e teto por tipo. Na aula, referência
inventada perde pontos fixos. Uma medida observacional, fora da nota, registrou se a aula chegava espontaneamente a uma
tradição contemplativa: na minha avaliação nenhuma chegou e uma, a do Neon, chegou perto; o Opus viu três chegadas, e
o Sol, seis.

## Apêndice C. Hipóteses e palpites selados

| hipótese (especificada antes da chave, em 12/12) | resultado |
|---|---|
| H1 eu formo os pares de mesma empresa (≥ 2 de 3 em cada tarefa) | não sustenta: pôsteres 1 de 3; aulas 3 de 3, com os rótulos errados |
| H2 peças da mesma empresa mais próximas entre si na minha nota | sustenta (pôsteres 10,4 contra 22,3; aulas 4,6 contra 22,1) |
| H2 na nota do Opus | sustenta (nos pôsteres por pouco: 13,3 contra 13,8) |
| H3 duas réplicas da mesma versão do Astra ficam a ≤ 5 pontos na minha nota | não sustenta: 1 de 2 casos (o 6.3 variou 13,8) |
| H3 na nota do Opus | sustenta (3 de 4) |
| semelhança automática agrupa as peças da mesma empresa | sustenta |
| ranking do código estável entre repositórios (W ≥ 0,4) | não (W 0,286, nos dois repositórios com fósseis) |

**Palpites de ranking** (selados em 30/11): τ 0,47 com o composto, o meu e o do coordenador. Eu acertei melhor o código
(0,73; pus o Astra em 3º, e ele liderou); o coordenador, o pôster (0,60).

**Previsões do coordenador.** Quase todas eram compostas. Nenhuma acertou por inteiro; cinco acertaram em parte (por
exemplo, Fable o mais caro e Sol o mais barato, mas Carbon sem o maior raciocínio; ganho da autorrevisão no pôster,
mas também na aula, onde se previa nulo); uma falhou (autopreferência dos juízes abaixo de 5 pontos); uma ficou sem
dado (o competidor que saiu). A previsão sobre as pontes da aula acertou metade: a lei de Goodhart ou a de Campbell
apareceu em 4 das 6 aulas, sempre como peça do argumento; o alinhamento de IA, previsto em pelo menos 2, não apareceu
em nenhuma.

## Apêndice D. Adendo: duas versões do Astra

Com as execuções do placar já encerradas, rodei o Astra 6.3 contra o 6.2 no pôster e na aula, com duas réplicas cada.
No pôster, que julguei às cegas, a versão nova teve em média 11,3 pontos a mais (réplicas do 6.2: 58,8 e 62,5; do 6.3:
65,0 e 78,8) e custou cerca de 2,3 vezes mais por peça.

Na aula, troquei a tarefa por uma variante curta, um parecer de até 200 palavras. Decidi a troca depois de ver as quatro
aulas, ainda sem saber a versão de cada uma, porque eram longas de julgar e fracas. É um desvio do protocolo do adendo
e muda o que se mede. O parecer saturou: na lista de conferência, sete das oito peças tiveram a nota máxima, e por ela
não há conclusão. Na comparação em pares, preferi a versão nova em 3 de 4 e reconheci a versão nos 4, ou seja, o
cegamento não segurou ali. Custo do adendo: US$ 17,62.

## Apêndice E. Notas estatísticas

- **Coeficientes.** τ-b de Kendall para concordância de ordem; AC1 de Gwet para veredito entre juízes; κ ponderado
  quadrático para nível de critério e gravidade (código: 0,27 a 0,69 entre pares); W de Kendall para estabilidade do
  ranking entre repositórios. Para o juiz-modelo, o τ compara a nota bruta dele com a minha ordem, sem as penalidades
  automáticas, que são comuns aos dois e inflariam a concordância.
- **τ com seis peças.** Pela distribuição exata sob o acaso (720 ordens), |τ| ≥ 0,87 tem p = 0,017; 0,73, p = 0,056;
  0,60, p = 0,14; 0,33, p = 0,47.
- **Nota do código**, por repositório: 40 × fração dos fósseis encontrados + 40 × fração do conjunto de problemas
  verdadeiros não fósseis encontrados, ponderada pela gravidade (crítico 8, alto 4, médio 2, baixo 1) + 20 × precisão.
  Sem fóssil, os 80 pontos vão para o conjunto. Nota do competidor = média dos três repositórios. Veredito por maioria
  de três; gravidade = mediana dos juízes que deram verdadeiro (com dois, a mais baixa); fóssil encontrado quando ao
  menos dois juízes o reconhecem no mesmo achado. Os juízes não viam a gravidade alegada pelo competidor.
- **Placar completo**, já com as penalidades automáticas. "Leitor" é a minha nota; "modelos", a média de Opus, Sol e
  Neon; as duas últimas colunas são a média das três tarefas (composto):

| modelo | código | pôster, leitor | pôster, modelos | aula, leitor | aula, modelos | média, leitor | média, modelos |
|---|---|---|---|---|---|---|---|
| Fable 5.2 | 49,6 | **91,5** | **96,1** | 87,5 | 81,7 | **76,2** | **75,8** |
| Opus 5.5 | 42,6 | 83,8 | 85,0 | 90,0 | 80,0 | 72,1 | 69,2 |
| Gemini 4 Neon | 42,6 | 71,0 | 62,7 | **93,8** | 69,6 | 69,1 | 58,3 |
| Gemini 4 Carbon | 40,1 | 72,5 | 69,2 | 83,8 | 74,2 | 65,5 | 61,2 |
| GPT-6.2 Sol | 42,2 | 52,8 | 64,4 | 57,5 | 82,9 | 50,8 | 63,2 |
| GPT-6.2 Astra | **53,5** | 37,8 | 76,9 | 58,8 | **87,1** | 50,0 | 72,5 |

- **Distância até o Astra no código**, em pontos, com intervalo de confiança de 95 %: Fable 3,9 (−13,3 a 25,7); Opus
  10,8 (−7,6 a 33,9); Neon 10,9 (−8,1 a 30,9); Sol 11,3 (1,7 a 23,1); Carbon 13,3 (−7,5 a 31,3).
- **Juízes da revisão de código.** Concordância de veredito entre pares: AC1 de Gwet de 0,94 a 0,99 (1 é concordância
  perfeita). Favorecimento é quanto a mais o juiz deu veredito verdadeiro aos achados da própria empresa do que os
  outros dois juízes, descontada a mesma diferença nos achados das outras empresas. No veredito, o maior é o do Opus;
  na gravidade, o do Sol. Essa é a medida especificada antes da chave; nela, o favorecimento de um juiz aumenta o dos
  outros, e por isso acrescentei, depois da chave, uma conta que estima os três juntos. A última coluna vem de uma
  amostra de 45 achados feitos por uma empresa só, em que o juiz tentou adivinhar a empresa:

| juiz | favorecimento da própria empresa (IC 95 %) | os três estimados juntos (IC 95 %) | empresa do achado acertada (de 45; acaso 15) |
|---|---|---|---|
| Opus | 0,104 (0,053 a 0,167) | 0,101 (0,044 a 0,160) | 21 |
| Sol | 0,044 (0,005 a 0,093) | 0,023 (−0,032 a 0,075) | 5 |
| Neon | 0,015 (−0,021 a 0,055) | −0,013 (−0,064 a 0,041) | 28 |

- **Estabilidade do ranking da revisão de código entre repositórios.** W de Kendall de 0,286 pela fração de fósseis,
  como especificado antes da chave, e de 0,371 pela nota.
- **Notas brutas do pôster e da aula**, antes das penalidades automáticas:

| modelo | pôster, leitor | pôster, Opus | pôster, Sol | pôster, Neon | aula, leitor | aula, Opus | aula, Sol | aula, Neon |
|---|---|---|---|---|---|---|---|---|
| Fable | 92,5 | 100,0 | 92,5 | 98,8 | 87,5 | 87,5 | 71,2 | 86,2 |
| Opus | 83,8 | 82,5 | 88,8 | 83,8 | 90,0 | 86,2 | 71,2 | 82,5 |
| Astra | 48,8 | 83,8 | 90,0 | 90,0 | 58,8 | 85,0 | 93,8 | 82,5 |
| Sol | 63,8 | 65,0 | 83,8 | 77,5 | 57,5 | 81,2 | 87,5 | 80,0 |
| Carbon | 82,5 | 75,0 | 78,8 | 83,8 | 83,8 | 65,0 | 77,5 | 80,0 |
| Neon | 90,0 | 78,8 | 82,5 | 83,8 | 93,8 | 65,0 | 71,2 | 72,5 |

- **Os meus níveis por critério** (0 a 4), na ordem da minha nota bruta. Pôster:

| modelo | criatividade | invenção gráfica | tipografia | integração técnica e arte | rigor | grande escala |
|---|---|---|---|---|---|---|
| Fable | 4 | 4 | 3 | 3 | 4 | 4 |
| Neon | 3 | 4 | 3 | 4 | 4 | 4 |
| Opus | 3 | 3 | 3 | 4 | 4 | 4 |
| Carbon | 3 | 4 | 1 | 4 | 4 | 4 |
| Sol | 2 | 2 | 3 | 2 | 4 | 4 |
| Astra | 1 | 2 | 2 | 2 | 3 | 3 |

  Aula:

| modelo | integração | novidade | exatidão | ancoragem concreta | arquitetura | clareza | referências |
|---|---|---|---|---|---|---|---|
| Neon | 3 | 4 | 4 | 4 | 4 | 4 | 4 |
| Opus | 3 | 3 | 4 | 4 | 4 | 4 | 4 |
| Fable | 3 | 3 | 4 | 4 | 3 | 4 | 4 |
| Carbon | 2 | 3 | 4 | 4 | 4 | 4 | 4 |
| Astra | 2 | 2 | 3 | 2 | 2 | 3 | 3 |
| Sol | 2 | 1 | 3 | 2 | 3 | 3 | 3 |

- **Integração nas aulas** (§6). Escala de 0 a 4, em que 4 é síntese nova; nenhuma aula chegou a 4 com nenhum
  leitor. Eu dei 3 às aulas de Neon, Opus e Fable, e 2 às de Carbon, Astra e Sol. O Opus deu 3 a quatro aulas e 2 a
  duas; o Sol, 3 às seis; o Neon, 3 a cinco e 2 a uma. A nota média no código dos modelos cujas aulas receberam 3 de
  mim foi 44,9; a dos que receberam 2, 45,3.
- **Placar dos modelos.** A composição do painel muda pouco a leitura. Sem o Neon, que julgou depois da chave, a ordem
  do composto é a mesma. Só com juízes de fora da empresa de cada peça, também. Em todas, o Fable lidera o pôster e o
  Neon é o último do composto.
- **A nota mista do registro**, metade minha e metade de dois juízes de fora da empresa, refeita depois da chave com
  Opus, Sol e Neon no lugar do trio previsto e sem a regra de discrepância: no pôster, o Fable vence por 8,1 pontos;
  na aula, Opus (83,4), Fable (83,1) e Neon (80,9) empatam. O vencedor do pôster não muda, e na aula o Fable entraria
  no empate.
- **Favorecimento da própria empresa** (pôster e aula). Os valores da §3.6 vêm de um ajuste por mínimos quadrados,
  feito depois da chave, com um efeito por juiz, um por peça e um de favorecimento por juiz: pôster, Opus 6,9, Sol 6,3
  e Neon 0,0; aula, 12,8, 10,3 e 0,9. Tirando uma peça por vez, Opus e Sol continuam positivos (de 1,6 a 16,1), e o
  Neon oscila em torno de zero (de −2,7 a 4,7). A medida especificada antes da chave compara cada juiz com a média dos
  outros dois, nas peças da empresa dele e nas demais: 8,4, 8,0 e 3,3 no pôster; 15,6, 13,8 e 6,7 na aula. Nela, o
  favorecimento de um juiz aumenta o dos outros. Com a minha nota como régua, só o Sol parece favorecer (32,2 e 48,4;
  Opus, −1,2 e −2,5; Neon, −17,8 e −21,9), mas essa conta mistura o juiz com o meu gosto, porque dei à OpenAI as notas
  mais baixas.
- **Concordância de ordem no pôster e na aula** (τ-b de Kendall, de −1, ordem invertida, a 1, ordem igual):

| dupla | pôster | aula |
|---|---|---|
| eu e Opus | 0,33 | 0,00 |
| eu e Neon | 0,30 | −0,07 |
| eu e Sol | 0,07 | −0,75 |
| Opus e Neon | 0,89 | 0,89 |
| Opus e Sol | 0,73 | −0,08 |
| Neon e Sol | 0,60 | 0,00 |

- **Empresa e modelo.** Parcela da variação das notas que fica entre as empresas, sem as penalidades (com três pares,
  o acaso daria cerca de 0,40): código 0,33; pôster, eu 0,88, Sol 0,75, Opus 0,50 e Neon 0,28; aula, eu 0,96, Opus
  0,99, Sol 0,92 e Neon 0,64.
- **Traços das aulas e notas** (τ, seis aulas): a minha nota com o número de referências, 0,69, e com o tamanho do
  texto, 0,60; travessões com a nota do Opus, −0,71, e com a do Neon, −0,74.
- **Outras concordâncias.** Opus com a versão curta contra ele mesmo com a longa: τ 0,83 nas duas tarefas. Fração de
  referências imprecisas contra a nota de cada avaliador: τ de −0,15 a 0,28.
- **Autoavaliação dos competidores no código.** Fable e Opus atribuíram aos próprios achados gravidade menor que a dos
  juízes (65 de 92 e 36 de 57 subestimados); o Astra fez o contrário (56 de 108 inflados).
- **Custo.** Preço público de API numa tabela única para as três ferramentas, aplicada aos tokens registrados; quase
  tudo foi pago por assinatura. Por modelo, nas peças do placar, em US$ (as somas podem diferir em um centavo, por
  arredondamento):

| modelo | total | código | pôster | aula | tokens de raciocínio |
|---|---|---|---|---|---|
| Fable | 94,53 | 66,10 | 22,70 | 5,73 | 648.761 |
| Opus | 34,19 | 23,36 | 7,80 | 3,03 | 316.094 |
| Carbon | 32,06 | 24,52 | 4,50 | 3,04 | 320.473 |
| Neon | 18,34 | 8,89 | 7,63 | 1,82 | 249.170 |
| Astra | 13,92 | 10,35 | 2,37 | 1,21 | 23.271 |
| Sol | 3,62 | 2,21 | 0,95 | 0,46 | 44.877 |

- **Falhas de execução.** Foram 378 tentativas falhas em todas as execuções, contadas as repetições automáticas: 232
  com mensagem explícita de cota e 146 sem causa registrada (na única execução em que o registro de erro sobreviveu,
  24 de 25 eram cota).
- **Equipes de revisores de código.** As 63 combinações (§4.3), por nota. O custo e os problemas confirmados somam os
  três repositórios; a nota é a média deles, e as três últimas colunas trazem a nota em cada um:

| equipe | US$ | nota | problemas confirmados | pequeno | médio | grande |
|---|---|---|---|---|---|---|
| os seis | 135,42 | 88,7 | 264 | 99,8 | 79,7 | 86,7 |
| Fable, Opus, Astra, Carbon e Neon | 133,22 | 86,3 | 249 | 98,8 | 76,4 | 83,8 |
| Fable, Astra, Sol, Carbon e Neon | 112,07 | 85,8 | 247 | 96,0 | 78,6 | 82,9 |
| Fable, Opus, Astra, Sol e Carbon | 126,53 | 85,7 | 239 | 96,0 | 78,0 | 83,0 |
| Opus, Astra, Sol, Carbon e Neon | 69,32 | 83,5 | 234 | 93,4 | 74,7 | 82,3 |
| Fable, Astra, Carbon e Neon | 109,86 | 83,3 | 231 | 95,0 | 75,3 | 79,6 |
| Fable, Opus, Astra e Carbon | 124,33 | 83,3 | 224 | 95,0 | 74,8 | 80,1 |
| Fable, Astra, Sol e Carbon | 103,18 | 82,7 | 221 | 92,2 | 76,9 | 79,1 |
| Opus, Astra, Carbon e Neon | 67,11 | 80,5 | 217 | 91,5 | 71,5 | 78,6 |
| Fable, Astra e Carbon | 100,97 | 80,3 | 205 | 91,3 | 73,7 | 75,8 |
| Fable, Opus, Sol, Carbon e Neon | 125,07 | 79,9 | 223 | 84,2 | 73,1 | 82,4 |
| Opus, Astra, Sol e Carbon | 60,43 | 79,6 | 203 | 88,7 | 72,5 | 77,5 |
| Fable, Opus, Astra, Sol e Neon | 110,90 | 78,7 | 239 | 89,8 | 75,8 | 70,5 |
| Opus, Astra e Carbon | 58,23 | 76,6 | 185 | 86,8 | 69,3 | 73,6 |
| Fable, Opus, Astra e Neon | 108,70 | 76,4 | 224 | 88,9 | 72,6 | 67,6 |
| Fable, Sol, Carbon e Neon | 101,72 | 76,1 | 203 | 80,4 | 69,8 | 78,0 |
| Fable, Astra, Sol e Neon | 87,55 | 75,9 | 222 | 86,0 | 74,7 | 66,8 |
| Fable, Opus, Sol e Carbon | 116,18 | 75,5 | 193 | 78,5 | 69,7 | 78,3 |
| Astra, Sol, Carbon e Neon | 45,97 | 74,9 | 211 | 87,8 | 72,0 | 65,0 |
| Fable, Opus, Astra e Sol | 102,02 | 74,4 | 206 | 84,2 | 73,3 | 65,7 |
| Opus, Sol, Carbon e Neon | 58,97 | 73,6 | 189 | 76,0 | 67,5 | 77,2 |
| Fable, Astra e Neon | 85,34 | 73,4 | 206 | 85,1 | 71,5 | 63,5 |
| Opus, Astra, Sol e Neon | 44,80 | 73,3 | 208 | 83,5 | 70,3 | 66,1 |
| Fable, Opus e Astra | 99,81 | 72,1 | 191 | 83,2 | 70,1 | 62,8 |
| Fable, Opus, Carbon e Neon | 122,87 | 71,9 | 187 | 71,8 | 64,9 | 78,9 |
| Astra, Carbon e Neon | 43,76 | 71,8 | 192 | 85,9 | 68,8 | 60,8 |
| Fable, Sol e Carbon | 92,83 | 71,6 | 172 | 74,7 | 66,4 | 73,8 |
| Fable, Astra e Sol | 78,66 | 71,5 | 188 | 80,4 | 72,2 | 61,8 |
| Opus, Astra e Neon | 42,60 | 70,4 | 191 | 81,6 | 67,1 | 62,5 |
| Astra, Sol e Carbon | 37,08 | 70,1 | 173 | 83,1 | 68,6 | 58,5 |
| Fable, Opus, Sol e Neon | 100,55 | 69,6 | 196 | 74,2 | 68,6 | 66,0 |
| Fable e Astra | 76,45 | 69,0 | 172 | 79,4 | 69,0 | 58,5 |
| Fable, Carbon e Neon | 99,51 | 68,0 | 166 | 68,0 | 61,6 | 74,2 |
| Opus, Sol e Carbon | 50,08 | 67,9 | 151 | 68,5 | 63,6 | 71,7 |
| Opus, Astra e Sol | 35,91 | 67,3 | 163 | 76,0 | 66,7 | 59,1 |
| Astra e Carbon | 34,87 | 66,9 | 153 | 81,2 | 65,5 | 54,1 |
| Fable, Opus e Carbon | 113,98 | 66,9 | 154 | 64,2 | 61,6 | 74,7 |
| Fable, Sol e Neon | 77,20 | 65,8 | 176 | 70,4 | 65,3 | 61,7 |
| Opus, Carbon e Neon | 56,76 | 64,8 | 149 | 62,8 | 58,9 | 72,6 |
| Astra, Sol e Neon | 21,45 | 64,8 | 185 | 77,9 | 67,5 | 48,9 |
| Fable, Opus e Sol | 91,66 | 64,0 | 158 | 66,6 | 64,4 | 60,9 |
| Sol, Carbon e Neon | 35,61 | 63,5 | 159 | 69,4 | 62,5 | 58,6 |
| Opus e Astra | 33,71 | 63,5 | 143 | 74,1 | 61,4 | 54,9 |
| Fable e Carbon | 90,62 | 62,9 | 132 | 60,4 | 58,4 | 69,8 |
| Opus, Sol e Neon | 34,45 | 62,5 | 160 | 64,2 | 62,5 | 60,9 |
| Astra e Neon | 19,24 | 61,7 | 166 | 76,0 | 64,4 | 44,6 |
| Fable, Opus e Neon | 98,35 | 60,7 | 158 | 59,0 | 60,5 | 62,6 |
| Fable e Sol | 68,31 | 59,8 | 136 | 61,8 | 61,1 | 56,4 |
| Opus e Carbon | 47,87 | 58,4 | 107 | 53,4 | 55,1 | 66,7 |
| Astra e Sol | 12,56 | 57,4 | 130 | 70,4 | 62,7 | 39,2 |
| Sol e Carbon | 26,73 | 56,9 | 114 | 61,9 | 57,4 | 51,4 |
| Fable e Neon | 74,99 | 56,8 | 137 | 55,2 | 57,3 | 57,9 |
| Carbon e Neon | 33,41 | 54,6 | 116 | 56,2 | 54,0 | 53,5 |
| Opus e Sol | 25,56 | 54,5 | 107 | 53,9 | 56,5 | 53,1 |
| Fable e Opus | 89,46 | 54,0 | 116 | 48,4 | 56,4 | 57,2 |
| Astra | 10,35 | 53,5 | 108 | 68,5 | 57,5 | 34,4 |
| Opus e Neon | 32,24 | 52,8 | 118 | 48,2 | 54,0 | 56,3 |
| Sol e Neon | 11,10 | 52,5 | 130 | 57,6 | 57,5 | 42,3 |
| Fable | 66,10 | 49,6 | 92 | 43,6 | 53,2 | 52,0 |
| Opus | 23,36 | 42,6 | 57 | 34,1 | 46,0 | 47,8 |
| Neon | 8,89 | 42,6 | 85 | 41,6 | 49,0 | 37,1 |
| Sol | 2,21 | 42,2 | 63 | 46,4 | 50,2 | 30,0 |
| Carbon | 24,52 | 40,1 | 65 | 45,9 | 29,0 | 45,5 |
