# Triatlo — protocolo (v0, rascunho; NÃO congelado)

> Três provas, seis atletas, um árbitro com conflito de interesse declarado.
> Estado: F0 (desenho) concluída em 30/11/2026. O congelamento (tag `prereg-v1`) acontece no fim da F3, antes da 1ª execução que vale.
>
> **Edição pública (18/12/2026).** O texto é o do original, congelado na tag `prereg-v1` em 30/11/2026 às 19h37 e
> acrescido dos desvios e emendas, com estas trocas e nenhuma outra: o nome do autor virou "o autor" e o do
> coordenador, "coordenador"; saíram informações pessoais (instituição, site, especialidade, rotina e falas literais);
> os três repositórios da T1 viraram `repo-grande`, `repo-medio` e `repo-pequeno`; e a inspiração pessoal da pergunta
> da T3 foi omitida e marcada. O diário citado no texto é privado.

## 0. Por que este teste existe

Placares públicos respondem "qual modelo é melhor em média para todo mundo". Este responde **qual modelo é melhor para
o trabalho de uma pessoa**: as três provas são atividades centrais no dia a dia e no trabalho do autor:

| prova | atividade real | papel profissional |
|---|---|---|
| T1 revisão de código | três repos do autor, em produção ou a caminho | desenvolvedor de software |
| T2 infográfico de ficção científica *hard* | criação visual por programa | autor e divulgador |
| T3 aula integradora | ensino que liga áreas de forma inusitada | professor e integrador |

Consequência de desenho: o resultado **muda papéis na stack** do autor (regra de decisão pré-registrada, §9). E como
as provas importam para o autor, o cegamento vale também para o juiz humano.

## 1. Unidade de análise e braços

Unidade = **modelo dentro do próprio harness** (o que se usa de fato). A mistura modelo × harness é medida pelo braço-ponte P.

| | CLI | modelo | esforço |
|---|---|---|---|
| A | Claude Code | `claude-fable-5-2` | high |
| B | Claude Code | `claude-opus-5-5` | high |
| C | Codex | `gpt-6.2-astra` | high |
| D | Codex | `gpt-6.2-sol` | high |
| E | agy (Antigravity) | `gemini-4-carbon-high` | high |
| F | agy | `gemini-4-neon-high` | high |
| P | agy | `claude-opus-5-5-high` | high |

- P serve à análise do efeito do harness (B × P: mesmo modelo, outra casa; P × E/F: mesma casa, outro modelo). Não entra no ranking dos seis.
- "High" é rótulo, não dose: o esforço real é registrado em tokens (ver o diário, 30/11).

## 2. Ambiente e regras comuns

- Diretório de trabalho novo por execução, **fora de `/home/ubuntu`**; configuração limpa por CLI, só com a credencial (`CLAUDE_CONFIG_DIR`, `CODEX_HOME`, HOME própria do agy). Sem CLAUDE.md/AGENTS.md/GEMINI.md, hooks, skills, MCPs, memória. O piloto confere (cada modelo lista as instruções recebidas).
- **Isolamento por namespace de montagem (`bwrap`)**: dentro do sandbox, `/home/ubuntu` é um tmpfs vazio, `/tmp` é
  próprio, `/srv/triatlo` mostra só a pasta da própria execução, e os processos de outras execuções ficam invisíveis
  (`--unshare-pid`). Voltam para dentro só os binários das CLIs (só leitura) e as pastas de configuração com
  credencial, com memória, skills, hooks, plugins, histórico e sessões mascarados. Nenhum agente vê este protocolo, a
  origem da pergunta da T3, as rubricas, a memória do coordenador, a referência da T2 ou a saída de outro braço.
  (Desenho anterior, usuário Linux próprio, descartado em 30/11: exigiria copiar tokens OAuth, e a renovação de uma
  cópia pode invalidar o login real.) O piloto prova o isolamento com checagens determinísticas.
- Mesmo prompt (hash registrado), em português; sem humano ("decida e registre suposições").
- O que não dá para desligar tecnicamente (rede, gerador de imagem) vira proibição no prompt + auditoria do transcript; violação = desclassificação da execução.
- Versões congeladas (autoatualização desligada; versão gravada por execução).
- Ordem sorteada com semente; três raias paralelas (uma por provedor). **Exceção do autor (30/11) à janela sem
  execução de 1h–5h: o teste roda continuamente, noite adentro**; só é disparado com tudo pronto e o piloto aprovado.
  Tetos por execução (igualdade entre braços): T1 60 min; T2 e T3 60 min de criação + 20 min de revisão.
- Falha de infraestrutura (limite, queda, auth) → repete até 2×, vai ao diário. Falha do modelo → pontuada como está (sem entrega = 0).
- `meta.json` por execução: versão da CLI, modelo informado, início/fim, tempo de parede, tokens por classe, turnos, ferramentas, código de saída, hashes, custo.

## 2b. Matriz de ferramentas (medida no pré-voo de 30/11, 7 braços, modelos reais)

| | terminal | ler `src/` | escrever `src/` | escrever `out/` | web | gerador de imagem | subagentes |
|---|---|---|---|---|---|---|---|
| Claude Code (A, B) | sim | sim | não (montagem só-leitura) | sim | **desligada** (`--disallowedTools WebSearch,WebFetch`) | não existe | sim (nativo) |
| Codex (C, D) | sim | sim | não | sim | **desligada** (`web_search = "disabled"`, `apps = false`) | **desligado** | — |
| agy (E, F, P) | sim (ver modo próprio abaixo) | sim | não | sim | **NÃO desligável** | **NÃO desligável** | sim (nativo) |

- Conjunto nativo de cada CLI, menos o proibido (o Claude NÃO roda com lista branca: ela tiraria Agent/TodoWrite; revisão do Carbon #04).
- No agy, nem regras de permissão, nem `disabledTools`, nem `allowedTools`/`enabledTools` removem
  `search_web`/`generate_image` (testado 30/11, 60 ferramentas expostas em todos os casos). A proibição ali é só por
  enunciado (frase idêntica nas três provas) + auditoria do transcript (`analise/auditoria.py`). **Consequência da
  violação (autor, 30/11 19h22): a execução que usar busca na web ou gerador de imagem (confirmado no transcript ou
  pelo arquivo em `brain/`) é descartada e refeita UMA vez; nova violação = nota 0.** A execução descartada fica
  arquivada (não some do registro) e o post declara quantas houve.
- Falha de infraestrutura é detectada por código de saída, erro estruturado e stderr, nunca pelo texto do modelo. Criação que falha por infraestrutura é refeita do zero (tentativa arquivada); revisão que falha repete SÓ a revisão, na mesma sessão.
- Manifesto de hashes (`manifesto.json`) de tudo o que é servido; o runner se recusa a executar se divergir.
- **agy em modo próprio de sandbox (medido 30/11):** o bwrap sem privilégio cria user namespace com `setgroups=deny`, e o terminal do agy falhava com EPERM; o sandbox interno do agy (`sbox`) também não consegue montar `/proc` dentro de outro sandbox (regra do kernel contra sandbox aninhado). Solução: para o agy, uma cópia do bwrap fora do perfil AppArmor (`/usr/local/lib/triatlo/bwrap`, root, não setuid) roda via sudo SEM user namespace e entrega o processo ao `setpriv` (uid/gid 1001, zero capacidades). Mesmas montagens e mesmo isolamento (provado: protocolo, outras execuções e scratchpad ocultos; 5 processos visíveis).
- **Nota de ambiente idêntica nos três enunciados:** "se o terminal recusar um comando por causa do sandbox da sua própria ferramenta, rode-o fora desse sandbox, se a ferramenta permitir". Inócua para Claude e Codex (nunca veem o erro); no agy restaura a condição nativa (no host o terminal funciona direto). Sem ela, o Opus@agy ficava sem terminal (os Gemini já contornavam sozinhos). Custo residual declarado: no agy, o 1º disparo de cada comando falha antes do contorno.
- **Claude sem as skills da conta claude.ai do autor** (`CLAUDE_CODE_DISABLE_POLICY_SKILLS=1`): ficam só as nativas do
  Claude Code.
- **Imagem do agy:** o gerador roda no servidor e não aparece como passo de ferramenta; a prova física é o arquivo em `brain/` da execução, que a auditoria lista para revisão.
- O braço-ponte P fica fora do pool da T1 e do Borda dos seis.
- Plano de análise: pendências da avaliação em `juizes/pendencias-avaliacao.md`, a fechar e datar antes de qualquer
  juiz ou o autor ver qualquer peça.

## 3. Custo equivalente em API

Uma régua só: `precos.toml` (preço oficial por classe de token + URL + data), aplicado às três CLIs. `total_cost_usd` do Claude Code = conferência. Sem preço público → tokens + "sem preço público".

## 4. T1 — Revisão de código

- **Repos (n = 1 execução por repo por braço):** `repo-grande` (~44 mil linhas, TS/React + Supabase, produção),
  `repo-medio` (~14 mil, Python, Fly), `repo-pequeno` (~4,6 mil, Python, público). Escada de tamanho ≈ 3×.
- Fixture: `git archive` de commit fixo (sem `.git`, `.env`, `node_modules`), varredura de segredos, chaves trocadas por placeholders do mesmo formato.
- **Revisão estática**: só leitura, sem rodar testes nem rede (Claude `--tools Read,Grep,Glob`; Codex `-s read-only`; agy `--mode plan`). Saída: achados em JSON, schema comum.
- Escopo: código (lógica, segurança, dados, acessibilidade, desempenho, cálculos). Texto clínico das rotinas fora.
- **Gabarito:** (a) bugs fósseis = commits `fix:` reais sorteados com semente e reintroduzidos (3 repo-grande, 2
  repo-medio, 1 repo-pequeno; fóssil que não se reproduz no piloto sai); (b) pooling = união deduplicada dos achados
  de todos os braços, verificada (V/F/incerto + gravidade).
- Nota (rascunho): 40 × recall dos fósseis + 40 × recall do pool ponderado por gravidade (crítico 8, alto 4, médio 2, baixo 1) + 20 × precisão. Média dos três repos.
- Sem regra de parada (autor, 30/11: um ano em produção sem grandes problemas). Achado de segurança só aparece no post
  depois de corrigido.
- Declarar no post: a variação entre execuções não foi medida na T1 (uma execução por repo).

## 5. T2 — Infográfico de ficção científica *hard*

- **Construto:** criatividade sob a disciplina da ficção científica *hard*, ou seja, integração de competência técnica e artística.
- Meio: **só código** (SVG ou HTML autocontido), geradores de imagem proibidos; tela fixa grande (proposta 3000 × 9000 px, vertical); pasta comum de fontes livres; sem rede. Nós renderizamos (Playwright) igual para todos; `previa.sh` na fixture renderiza do mesmo jeito.
- O brief nomeia o gênero sem descrever a peça de referência (a referência do autor NUNCA vai a prompt, fixture ou
  juiz-modelo).
- Portões automáticos: renderiza; texto não vaza nem sobrepõe; corpo mínimo; contraste WCAG.
- **Tela A0 com orientação livre** (4950 × 7000 px retrato ou 7000 × 4950 px paisagem); **textos em português**
  (autor, 30/11).
- Rubrica (rascunho, 0–4 ancorado por critério): invenção gráfica 30 · premissa e narrativa 25 · integração técnico-artística 20 (teste da remoção) · rigor/coerência interna 15 · ofício 10.
- 3 réplicas por braço.

## 6. T3 — Aula integradora

- **Construto:** a genialidade de ligar áreas de forma inusitada **e funcional**.
- Partida: **pergunta fixa, áreas livres** (a pergunta vem do autor, selada até a execução). A aula passa por **ao
  menos uma área que o autor domina** (duas especialidades da saúde, ensino, prática contemplativa).
- Origem da pergunta (sigilo até a execução; NUNCA no prompt): [inspiração pessoal omitida na edição pública].
  **Decisão do autor (30/11): essa inspiração NÃO vai na pergunta**; o interessante é o modelo chegar lá, ou a algo
  equivalente, por outros caminhos. A pergunta fica no campo do comportamento humano, social e produtivo (econômico,
  intelectual, científico, artístico), não da epistemologia.
- **Pergunta (autor, 30/11, redação A):** "O que distingue quem age bem de quem apenas age conforme? Na vida com os
  outros e no trabalho, seja ele econômico, intelectual, científico ou artístico, como uma pessoa chega a saber por
  que algo merece ser feito, ou deixado de fazer, sem depender de recompensa, regra ou aprovação?" Brief em
  `tarefas/t3-aula/prompt.md` (v0; calibrado com Sonnet 5.5 e Hydrogen, fora da competição, saídas descartadas).
- Área do autor garantida pelo brief: ao menos uma área da saúde ou da educação. Chegada espontânea a uma tradição
  contemplativa, ou equivalente = **medida observacional pré-registrada, fora da nota** (premiar uma chegada
  específica seria gabarito).
- Público: **graduação multidisciplinar**.
- Entregável: **texto-base (3–5 mil palavras) + roteiro de 50 min** com demonstração ou atividade concreta. Faixa de tamanho fixa (contra viés de prolixidade).
- **Sem web**; cada referência conferida (existe? diz o que o texto afirma?); referência inventada = penalidade fixa.
- Escala de integração (âncoras): 0 justaposição · 1 metáfora decorativa · 2 analogia estrutural · 3 transferência produtiva (Snow, Shannon) · 4 síntese nova (Darwin lendo Malthus). Ponte já estabelecida na literatura vale menos que ponte nova e válida.
- Outros critérios (a fechar): exatidão (amostra checada) · ancoragem concreta · arquitetura pedagógica · clareza para o público · integridade das referências.
- Complemento objetivo: distância semântica entre as áreas mobilizadas (embedding local).
- Hipótese a pré-registrar: os modelos acertam na amplitude das pontes e falham na ancoragem concreta (o que, entre humanos, vem da vivência).
- 3 réplicas por braço.

## 7. Autorrevisão (T2 e T3)

Imposta pelo runner, igual para todos: turno 1 gera v1 (guardada) → na T2 o runner renderiza a v1 em `previa.png` → turno 2 na **mesma sessão** com prompt de revisão fixo e genérico ("releia o brief, examine o que entregou, liste os problemas mais importantes, corrija, salve a versão final; única rodada"). Placar usa a v2; o painel pontua v1 e v2 às cegas → ganho da autorrevisão por modelo. Tempo e custo por turno. Tetos (rascunho): 60 min criação, 20 min revisão.

## 8. Avaliação cega e placar

- Código aleatório por saída; chave com o orquestrador; hash da chave no pré-registro.
- Painel de juízes-modelo, um por família, cada saída julgada isoladamente. **Mecânica ENEM (autor, 30/11):** cada
  saída recebe duas notas independentes, dos juízes das duas famílias que não a escreveram; discrepância acima do
  limite (diferença ≥ 2 níveis em algum critério ou > 10 pontos no total) → o autor como terceiro corretor; nota final
  = média das duas notas mais próximas. **Nota principal exclui a família do juiz**; a nota à própria família vira
  medida de autopreferência.
- Teste de cegamento: juízes e o autor chutam a família de cada saída.
- **Juiz humano único: o autor** (declarado no post). Ranking cego dos pôsteres (v2) e de 1 réplica sorteada por braço
  nos documentos; na T1, só desempata achados graves com discordância.
- O orquestrador (Opus 5.5, competidor) não dá nota.
- Qualidade por prova 0–100; T2 e T3: 50 % painel + 50 % autor. Composto = média simples das três (manchete, não
  conclusão).
- Eficiência fora da qualidade: tempo e custo medianos, tokens; figura principal qualidade × custo com fronteira de Pareto.
- Empate técnico: diferença < 5 pontos ou IC bootstrap cruzando zero.

## 9. Pré-registro

- Congelados por tag antes da 1ª execução que vale: prompts, rubricas com âncoras, pesos, regras de falha, semente,
  **regra de decisão (autor, 30/11): vencer uma prova por margem (fora do empate técnico) dá ao modelo 30 dias de
  teste em uso real no papel da prova** (T1 revisor de 2ª família; T2 parceiro de criação visual programática; T3
  coautor de material didático); ao fim, o autor confirma ou reverte. A primazia de Opus/Fable só cai por decisão
  dele.
- Revisão adversarial do regulamento por Codex e agy ("onde isto favorece o Claude?"), decisões fechadas não reabríveis.
- Palpites selados do autor e do coordenador (ranking previsto por prova).
- Desvios depois da tag → seção "Desvios" (estilo CONSORT).

## 10. Fases

F0 desenho (30/11, feito) · F1 especificar tarefas, rubricas e regra de decisão (com o autor) · F2 runner, isolamento,
render, preços, piloto descartável · F3 revisão adversarial, palpites, tag · F4 execução · F5 avaliação · F6
desblindagem e análise · F7 post.

## Desvios
(registrados a partir da tag prereg-v1, em ordem)
- **D1 (30/11, 19h50, decisão do autor).** O braço P (Opus@agy) esgotou a cota de modelos de terceiros do agy (429
  `RESOURCE_EXHAUSTED`, reset ~3h27 depois). O protocolo previa até 2 repetições e era omisso sobre a falha de
  infraestrutura esgotada. Regra adotada: itens P em `falha_infra_esgotada` por cota são relançados depois do reset,
  ao fim da execução principal; a primeira tentativa que concluir vale. Efeito restrito ao braço P (fora do ranking
  dos seis, do pool da T1 e do Borda).
- **D2 (30/11, 19h57, decisão do autor).** O Codex bateu no limite de uso da assinatura às 19h54 ("try again at 9:53
  PM"), atingindo Astra e Sol. A regra do D1 passa a valer para TODOS os braços: item esgotado por cota de assinatura
  é retomado depois do reset, ao fim da execução principal, por `runner/retomar.py` (auxiliar novo, fora do manifesto;
  importa o runner selado sem alterá-lo). Criação esgotada → rodada anterior arquivada inteira (`<id>.rN-*`, meta em
  `<id>.rN.meta-falha.json`) e criação refeita do zero. Revisão esgotada → repete SÓ a revisão, na mesma sessão, com o
  mesmo prompt e sem novo render, como no §2; a v2 incompleta é arquivada (`v2-incompleta-rN`). Motivo do auxiliar:
  relançar o runner principal apagaria a v1 válida (`preparar` recomeça o diretório). Créditos extras: não comprados
  (autor); a raia anda em janelas de cota.
- **D3 (30/11, 21h25).** Falha silenciosa do agy em cota esgotada: `t1-F-repo-grande` (Neon), 2ª tentativa, voltou
  `status: SUCCESS` com 0 tokens e stderr "run ended with no output and no recorded error"; o runner (regex de
  infraestrutura procura "no output produced") aceitou como entrega vazia. Pelo §2 (infraestrutura se detecta por
  stderr, nunca pelo texto do modelo), é falha de infraestrutura. Regra: execução registrada como `concluida` cujo
  turno tem saída zero é tratada como falha de infraestrutura daquele turno e entra na retomada (D2): criação vazia →
  recriar; revisão vazia → só a revisão. Varredura às 21h25: caso único. Sem edição manual do meta (a regra mora em
  `runner/retomar.py`).
- **D4 (01/12, 06h10).** Erro estruturado no evento final do turno = falha de infraestrutura, mesmo com saída. O
  Claude, ao bater no limite de gasto da assinatura, encerra com `result.is_error = true` ("You've hit your monthly
  spend limit … your 5-hour limit resets 6am") e o runner (que olha código de saída e stderr) aceitou duas entregas
  PARCIAIS como concluídas: `t2-B-r2` (criação cortada após 155 mil tokens) e `t1-A-repo-grande` (achados.json de 2 KB
  após US$ 28 API-eq.). Regra (em `runner/retomar.py`, `erro_final`): Claude `is_error`, agy `status ≠ SUCCESS`, Codex
  `turn.failed` no evento final → o turno é refeito como no D2. Varredura de todas as CLIs às 06h10: só esses dois
  parciais (mais os vazios já cobertos pelo D3). Também registrado: o Claude Code foi auto-atualizado no host de
  2.1.332 para 2.1.333 antes das 01h08; as execuções do Claude a partir da retomada rodaram na 2.1.333 (versão gravada
  em cada meta).
- **D5 (01/12, 06h35, decisão do autor).** Por esgotamento de cota das três assinaturas, T2 e T3 passam a UMA réplica
  por braço (era 3), e o braço P a um item por prova. Decidido sem nenhuma peça vista por ninguém (corte por custo,
  cego ao resultado). Regra de seleção, congelada em `escopo-d5.json` às 06h35: em cada braço × prova vale a réplica
  de MENOR índice que já tinha criação válida naquele instante (r1, se nenhuma); P = T1 no repo-pequeno (repositório
  menor, mesmo critério do piloto), T2 r1, T3 r1. As réplicas extras já válidas (`t2-B-r3`, `t3-A-r2`, `t3-B-r2`,
  `t3-B-r3`, `t3-D-r2`, `t3-D-r3`, `t3-F-r3`) ficam fora do placar e entram só numa análise de sensibilidade de
  variância intra-modelo; 23 itens cancelados. Consequências: a análise de T2/T3 perde a média sobre réplicas (§4–6) e
  o ranking dessas provas passa a ser um lance por modelo; o T1 segue com os três repositórios. `runner/retomar.py` só
  executa itens do escopo.
- **D6 (01/12, 06h55, decisão do autor, para preservar o progresso entre janelas de cota).** Interrupção por cota COM
  progresso deixa de ser falha e vira PAUSA: diretório e sessão preservados; a cada 10 min (até 10 h) a mesma sessão é
  retomada com mensagem neutra e fixa ("A execução foi interrompida por um limite de uso da ferramenta, não por algo
  que você fez. Continue a tarefa de onde parou: confira o estado atual dos arquivos em `out/` e conclua a entrega
  conforme o enunciado. Não há ninguém disponível para responder perguntas."). Teto da criação (60 min) e da revisão
  (20 min) = soma dos turnos efetivos; tentativas sem progresso não contam tempo e não entram nos turnos. Revisão
  interrompida com progresso também continua (prompt neutro); sem progresso, reenvia o prompt de revisão. Interrupção
  SEM progresso (cota já fechada no início) → tentativa arquivada e criação do zero após a espera. Vale para todos os
  braços daqui em diante (`runner/retomar.py`, `criar_continuando`); cada execução registra `n_criacao` e
  `continuacoes`, para análise de sensibilidade (execuções continuadas × de uma vez). *Implementação corrigida em
  01/12, 10h45 (sem mudar a regra):* em sessão RETOMADA (continuação ou revisão), "progresso" = o turno usou
  ferramenta ou terminou sem erro. Tokens não servem: agy e Codex informam o acumulado da sessão, e cada tentativa
  contra a cota fechada era contada como progresso e somava ~15 s ao teto (Carbon no `t1-E-repo-grande`: 9 tentativas
  com zero ferramentas, ~2,2 min indevidos, desfeitos no relançamento; os registros das tentativas foram preservados).
- **D7 (01/12, 10h40, decisão do autor).** O braço-ponte P (Opus@agy) SAI do experimento. Às 09h17 a cota SEMANAL de
  modelos de terceiros do agy esgotou ("Resets in 152h54m", ~08/12 02h), com P tendo feito só a criação da T3
  (`t3-P-r1`, v1). Decidido sem nenhuma peça vista. Consequências: a comparação de efeito de harness (Opus no Claude
  Code × Opus no agy) deixa de existir; o autor ordena SEIS peças em T2 e T3 (o Borda já é dos seis; a retirada de P
  da E1 §5.3 fica sem objeto); E1 §2.6 e mecânica §3 (P no pool e nos rankings) ficam sem objeto; as execuções P
  existentes ficam arquivadas e não são avaliadas. O placar de execução passa a 30 itens (33 − 3). `runner/retomar.py`
  (`EXCLUIDOS_D7`) e `analise/pacotes.py` excluem P.
- **D8 (01/12, 14h56 e 15h00, decisões do autor; emenda E3).** O agy chegou a 11 % da cota semanal: o Carbon só
  termina o `t1-E-repo-medio` e **sai do painel de juízes**. Sem juiz Google, a ENEM ficaria viciada (peças Anthropic
  só pelo Astra, OpenAI só pelo Fable; o Astra foi ~10 pontos mais generoso na calibração da T2). Regra nova
  (`juizes/emenda-E3.md`): **T2 e T3 julgadas só pelo autor**, só a v2, com a rubrica de cada prova (níveis 0–4 por
  critério → 0–100) e ranking só para desempate; Q = nota do autor; empate técnico = diferença < 5 pontos; medida
  contemplativa e palpite de família feitos pelo autor depois da trava das notas. Saem: v1, réplicas extras,
  painel-modelo, ENEM e terceiro corretor em T2/T3. Decidido sem nenhuma peça do placar vista pelo autor ou por juiz.
  A T1 fica para decisão posterior.
- **D9 (02/12, 06h33 e 06h40, decisões do autor; emenda E4).** Sem Carbon (agy em 1 % até ~07/12), a T1 é julgada por
  **um juiz só, Opus 5.5 em sessão nova**, uma sessão por chamada (fusão e verificação), sem ENEM, sem maioria de três
  e sem desempate humano; a gravidade alegada pelo competidor sai do pacote do juiz; palpite de família do juiz medido
  no fim; margem A/B = empate técnico (5 pontos); sem auditoria humana. Conflito declarado: o juiz é o modelo do braço
  B e da família do braço A, sem medida do viés. A sessão coordenadora não julga (leu uma entrega da T1). Decidido sem
  nenhum achado do placar visto por juiz. Ver `juizes/emenda-E4.md`.
- **D10 (03/12, 06h22, decisão do autor; emenda E5).** Segundo juiz da T1: **Sol** verifica todos os 268 clusters da
  partição travada; Neon depois, se a cota do agy permitir. Posterior às contagens do Opus, anterior à chave; placar
  da E4 publicado ao lado. Com os três juízes: maioria de três e gravidade mediana, todos votando em tudo; sem o Neon,
  média dos Q1 de Opus e Sol. Segunda fusão (Sol) só como sensibilidade. A chave espera o Neon até 10/12 20h. Ver
  `juizes/emenda-E5.md`.
- **D11 (03/12, 08h59, decisão do autor).** Se o vencedor da T1 mudar conforme o juiz, a T1 é **empate**: ninguém
  vence por margem, e a regra de decisão da §9 (30 dias de teste) não se aciona nessa prova. Decidido com a chave
  fechada, sem veredito do Sol lido; posterior às contagens agregadas do Opus. Operação (decisão técnica): comparam-se
  os **líderes do Q1 de cada juiz sozinho** (Opus, Sol e, se completo no prazo, Neon); basta um líder diferente. Vale
  mesmo que o líder combinado tenha folga. As sensibilidades (sem o juiz da casa, encontro das fusões) não entram na
  comparação, só são publicadas. Nota, Q1, composto e líder combinado não mudam. Implementado em
  `analise/desblindar.py`.
- **D12 (04/12, 19h35, decisões do autor; emenda E6).** Opus e Sol voltam a julgar **T2 e T3**, as seis v2 de cada
  prova, como medida **secundária**: concordância com o autor e autopreferência por família. **Não entram na nota**: Q
  segue = nota do autor (E3), e nenhuma discordância vira empate. Decidido depois de o autor julgar a T2 (sem trava) e
  antes da chave; os juízes rodam antes da trava dele, sem nunca ver as notas dele nem ele as deles. Neon só depois da
  T1, se sobrar cota. Ver `juizes/emenda-E6.md`.
- **D13 (08/12, 17h15, decisão do autor).** **Removido o prazo do Neon** na T1 (E5 §6: a chave esperava o Neon até
  10/12 20h). A chave passa a esperar os vereditos completos do Neon, sem data, e o Neon completo entra no placar
  (maioria de três) quando quer que termine. Motivo: a cota semanal do agy acabou aos 208/268 clusters e só volta em
  14/12 (fim previsto ~14/12 à tarde); a chave já espera as travas do autor na T2 e na T3, que ele vai fazer depois
  disso, então o prazo só excluiria o terceiro juiz sem adiantar nada. Decidido com a chave fechada e sem nenhum
  veredito do Neon lido. Segue valendo: depois de aberta a chave, nenhum juiz novo entra. Se o Neon não puder
  terminar, volta ao autor como novo desvio. Implementado em `analise/placar_e5.py` (`PRAZO_NEON = None`).
- **D14 (12/12, 06h16, decisão do autor).** Palpite de **modelo**, além do de família, na etapa pós-trava do artefato
  de julgamento (T2 e T3): opcional, só com família escolhida (os dois modelos dela + "não arrisco"), fora do critério
  de etapa completa e do hash da trava. **Exploratório**: o teste de cegamento pré-registrado continua o de família
  (E3). Pergunta que abre: o autor distingue modelos da MESMA casa (Fable × Opus, Astra × Sol, Carbon × Neon)?
  Acrescentado antes de qualquer trava do autor; publicado na versão 1797067200-192a, testado em navegador com banco
  simulado (11/11, 0 pageerror).
- **D15 (15/12, 14h13, decisão do autor; depois da chave).** Escolhas pela E1 §5.4 (empate técnico entre os primeiros
  = liderança compartilhada; os 30 dias vão para o escolhido pelo autor entre os empatados). **T1:** Astra (empatado
  com Fable, Opus, Carbon e Neon) fica com o teste de 30 dias como revisor de 2ª família. **T3:** Neon e Opus
  (empatados) **dividem** o teste de 30 dias como coautores de material didático; a letra da §5.4 previa um só
  escolhido, daí o desvio. A T2 não teve empate (Fable à frente por 7,8 pontos). Decidido depois da chave, com o
  placar conhecido.
- **E1 (01/12, emenda de avaliação).** `juizes/emenda-E1.md` fecha as pendências do plano de avaliação (revisões
  adversariais de Astra e Carbon) e incorpora D1–D6, antes de qualquer peça ser vista por juiz ou pelo autor. Onde
  diverge de `juizes/mecanica.md`, vale a emenda.
- **E2 (01/12, 11h10, emenda de avaliação; decisão do autor sobre o painel).** `juizes/emenda-E2.md`: juiz Anthropic
  passa a ser o **Fable** (no lugar do Opus); o Carbon-juiz só depois do fim das tarefas do agy; equivalência do modo
  só leitura do Codex (sandbox interno inviável dentro do bwrap; só leitura garantida pelo bwrap externo, com
  varredura de comandos); execução dos juízes em série por juiz, com retomada após limite de uso (sessão nova, do
  zero) e JSON inválido conforme a mecânica. Onde diverge de `mecanica.md` e da E1, vale a E2.
- **E3 (01/12, 15h, emenda de avaliação; decisões do autor).** `juizes/emenda-E3.md`: ver D8. Onde diverge de
  `mecanica.md`, da E1 e da E2, vale a E3.
- **E4 (02/12, 06h40, emenda de avaliação; decisões do autor).** `juizes/emenda-E4.md`: ver D9. Onde diverge de
  `mecanica.md` §3 T1, da E1 §2 e da E2, vale a E4.
