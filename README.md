# Triatlo

Seis modelos de linguagem em três tarefas do meu trabalho (revisão de código, pôster de ficção científica feito por
código e aula integradora), numa comparação cega e pré-registrada, para um leitor só. Os modelos: Fable 5.2 e Opus 5.5
(Anthropic, no Claude Code), GPT-6.2 Astra e Sol (OpenAI, no Codex), Gemini 4 Carbon e Neon (Google, no agy). Os
resultados valem para estas versões.

As três tarefas pedem capacidades diferentes. A pergunta: qual modelo entrega a melhor qualidade em cada tipo de
tarefa, e se quem vai bem numa tarefa vai bem nas outras. O cegamento serve para que a marca não pese na nota.

O relatório está em [`relatorio/relatorio.md`](relatorio/relatorio.md) e em PDF em
[`relatorio/relatorio.pdf`](relatorio/relatorio.pdf).

## O que há aqui

| pasta | conteúdo |
|---|---|
| `protocolo.md` | o pré-registro em edição pública impessoal, com os desvios D1 a D15 |
| `juizes/` | as emendas E1 a E6, a mecânica de julgamento, os prompts dos juízes-modelo e o código que os chamou |
| `tarefas/` | os enunciados das três tarefas, as rubricas do pôster e da aula e os portões automáticos do pôster |
| `runner/` | o executor, o isolamento (`bwrap`) e o programa que gera e confere o manifesto de integridade (`manifesto.json`, na raiz) |
| `analise/` | o código de análise, os dados de apoio e os hashes de cada trava (`analise/travas/`) |
| `palpites/` | os palpites de ranking selados antes da primeira execução, o meu e o do coordenador |
| `adendo/` | só o protocolo do adendo com duas versões do Astra (Apêndice D do relatório); os programas e as peças dele ficam fora |
| `pecas/` | os seis pôsteres e as seis aulas que entraram no placar, na versão revista (v2), com o nome do modelo |
| `resultados/` | o placar, as análises pós-chave, os custos e os meus julgamentos (`julgamentos-iuri.json`) |

Em `resultados/julgamentos-iuri.json` estão o nível que dei a cada critério de cada peça, a nota bruta da rubrica
(arredondada a uma casa, como a página de julgamento mostrava, e antes das penalidades automáticas; a nota final está
em `resultados/placar.md`), a minha ordem (anterior às penalidades), o palpite de autoria com a confiança, a
classificação contemplativa, a classificação de cada referência das aulas e o horário de cada trava. As referências
foram classificadas pelo verificador, e eu aceitei as classificações dele sem mudar nenhuma; três entradas das listas
não eram referências (uma nota e dois subtítulos) e ficaram como "não sei".

O código cego de cada peça também está no arquivo, para conferir com os hashes das travas (`iuri-t2.sha256` e
`iuri-t3.sha256` em `analise/travas/`). Cada hash é o sha256 do JSON (chaves ordenadas) com os campos `notas`
(`{código: {"n": níveis, "obs": {}}}`), `refs` (vazio), `canvas` (vazio), `ranking` (códigos), `trava` (`{"em":
horário}`) e `notas_final` (`{código: nota}`), como em `hash_trava` de `analise/desblindar.py`. O palpite de autoria e
a classificação contemplativa vieram depois da trava; a classificação das referências foi gravada na trava, mas fica
fora do hash.

Cada pôster está em duas formas: o arquivo-fonte que o modelo entregou e `poster-julgado.jpg`, a imagem que julguei,
reduzida. O arquivo-fonte usa fontes tipográficas livres que não vão aqui; `tarefas/t2-infografico/baixa_fontes.py`
baixa as mesmas famílias, na versão atual do Google Fonts, que pode diferir da usada.

## O que ficou de fora

A peça de referência do pôster e o gabarito dos bugs reintroduzidos no código, que permitiriam treinar para o teste;
os achados da revisão de código, que descrevem defeitos de sistemas em produção; e a conversa em que formulei a
pergunta da aula, que é pessoal.

O protocolo publicado é uma edição pública do pré-registro: o texto original com trocas explícitas, listadas no topo
dele (nomes, informações pessoais, nomes dos repositórios e a linha com a origem da pergunta da aula). O original e o
histórico de trabalho ficam no repositório privado. O pré-registro foi congelado na tag `prereg-v1`, commit
`d38fdbd503f56fd2a47e006824eb3beea5ad3e4d`, em 30/11/2026 às 19h37 (horário de Brasília). Onde uma emenda diverge do
protocolo, vale a emenda, e os desvios dizem o que mudou e quando.

Nas cópias públicas, os três repositórios da revisão de código se chamam `repo-grande`, `repo-medio` e `repo-pequeno`
(prefixos `RG`, `RM` e `RP`), e o coordenador aparece como coordenador. Os documentos citam o diário de bordo do
estudo, que fica privado. As mudanças de regra formalmente registradas estão nos desvios e nas emendas; decisões
operacionais menores (ordem de execução, retomadas, renderização) estão nos comentários do código.

O código está como rodou, salvo essas trocas de nomes e a retirada de falas e comentários pessoais; nos dois arquivos
do manifesto que mudaram (`runner/run.py` e `runner/sandbox.py`), o `manifesto.json` traz o hash da cópia pública, e o
do original fica no repositório privado. Ele aponta para pastas da máquina onde o estudo correu e depende do material
privado acima (cópias de trabalho dos repositórios, pacotes cegos, registros de execução, julgamentos completos dos
juízes e um módulo local de embeddings), então não roda sozinho; serve para ler como cada número foi produzido.

## Licença

O código (`runner/`, `juizes/`, `analise/` e os scripts de `tarefas/`) está sob a licença MIT (`LICENSE`). O texto,
os dados, as figuras e as peças estão sob a Creative Commons Atribuição 4.0 Internacional (`LICENSE-CC-BY-4.0.txt`):
pode reusar e adaptar, citando a fonte. As fontes tipográficas que as peças referenciam têm licença própria e não
estão incluídas.
