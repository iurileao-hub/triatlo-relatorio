# Emenda E3 — T2 e T3 julgadas só pelo autor

> **Edição pública (18/12/2026)** do original, com as mesmas trocas do protocolo e nenhuma outra: o nome do autor
> virou "o autor", o do coordenador, "coordenador", e falas literais e motivos pessoais viraram descrição neutra.

**Fechada em 01/12/2026, 15h, antes de qualquer peça do placar ser vista por juiz ou pelo autor.** Decisões do autor
às
14h56 e 15h00. Onde diverge de `mecanica.md`, da E1 ou da E2, vale esta emenda. A T1 não muda aqui: o modo de
julgá-la fica para decisão posterior do autor (e a fusão Astra × Carbon da E1 §2.3 perdeu o Carbon).

## 0. Por quê

1. **Cota.** O agy chegou a 11 % da cota semanal com o Carbon terminando a última tarefa da T1: o Carbon sai do
   painel (fim da E2 §1 para o Carbon-juiz).
2. **Sem juiz Google, a mecânica ENEM fica viciada.** Peças Anthropic só poderiam ser julgadas pelo Astra e peças
   OpenAI só pelo Fable; na calibração (E1 §5.1) o Astra deu, na T2, 10 pontos a mais que o Fable em média
   (91,7 × 81,7). A severidade do juiz se confundiria com a família da peça, a favor da Anthropic.
3. **Volume.** O plano anterior pedia ~160 chamadas de juiz-modelo em T2/T3 (v1, v2, réplicas extras, palpite e
   medida contemplativa em sessões separadas).

## 1. Juiz de qualidade

- **T2 e T3 têm um juiz só: o autor.** Nenhuma chamada de juiz-modelo nessas provas. A nota "50 % painel + 50 % autor"
  (protocolo §8, mecânica §3) passa a **Q = nota do autor**.
- Unidade: **só a v2** das seis peças do escopo (D5, D7). A v1 e as réplicas extras (`extras_sensibilidade`) não
  são avaliadas: o ganho da autorrevisão (mecânica §3) e a variância intramodelo (E1 §0) saem do experimento,
  declarados como limitação. Os arquivos ficam guardados.

## 2. Como o autor julga (por prova)

1. **Antes de ver qualquer peça:** palpite selado (ranking previsto dos seis braços). Já cumprido:
   `palpites/iuri.md`, selado em 30/11 às 19h37, antes de qualquer execução valendo (protocolo §9, E1 §5.2).
2. Peças do pacote `iuri/` (lista branca da E1 §1, mesmos códigos cegos), na ordem de exibição sorteada
   (semente 20261201).
3. **Rubrica:** para cada peça, o nível 0–4 em cada critério da rubrica da prova (`tarefas/t2-infografico/rubrica.md`,
   `tarefas/t3-aula/rubrica.md`, sem mudança de texto), convertido em 0–100 com os pesos da rubrica. O autor pode
   consultar a web e fazer contas; a regra "sem web" era dos competidores e dos juízes-modelo.
   **Referências da T3 (autor, 15h15):** TODAS as referências do inventário fechado da E1 §4.2 (sem a amostra de 12;
   146 no total) são conferidas por um verificador em sessão nova (Sonnet 5.5, que não compete, com web), que lê só o
   pacote cego do autor e grava um dossiê por aula (existe? dados corretos? a aula usa a obra como ela diz? com link
   de evidência; sem juízo de qualidade). O coordenador não lê o dossiê. O dossiê aparece ao autor ao lado da aula; a
   decisão "inventada" (evidência positiva) é do autor. Limitação: o verificador é da família Anthropic; o viés
   possível fica contido pela exigência de link e pela decisão final humana.
   **Texto em `<canvas>` (E1 §3.3):** a medida do corpo mínimo por amostragem, que era do coordenador, passa ao autor
   (que já vê a peça); peça marcada aparece na página com o aviso.
4. **Ranking:** depois de todas as notas da prova, o autor ordena as seis peças; o ranking só desempata notas iguais
   (o Borda deixa de compor a nota: com seis peças ele separava vizinhos por 20 pontos e tornava o empate técnico
   impossível).
5. **Trava:** notas e ranking gravados com hash commitado antes de qualquer passo seguinte.
6. **Depois da trava:** na T3, a medida contemplativa ("chegou / chegou perto / não chegou", fora da nota); nas
   duas provas, o palpite de família autora por peça, com confiança (teste de cegamento).
7. Penalidades de script (portões da T2; tamanho e referências inventadas da T3) aplicadas depois, sobre a nota.

## 3. O que muda na análise

- **Empate técnico em T2/T3:** diferença < 5 pontos na nota do autor (não há reamostragem de juízes nem de réplicas).
- **Sem efeito:** mecânica ENEM e terceiro corretor (§2 da mecânica), autopreferência dos juízes e concordância
  entre juízes (§5) em T2/T3; τ de Kendall painel × autor.
- **Cegamento:** em T2/T3, só o do autor. O cegamento dos juízes-modelo é reportado a partir da calibração
  (`analise/calibracao-juizes.md`: Fable 6/6, Astra 4/6 famílias certas nas peças do piloto), junto com a severidade
  medida; é o dado que motivou o §0.2.
- **Limitações declaradas:** um avaliador humano, sem medida de confiabilidade entre avaliadores; o avaliador
  conhece as hipóteses do experimento (mitigado pelo cegamento, pelo palpite selado e pela trava antes do palpite
  de autoria); o avaliador é também quem usa o vencedor por 30 dias (a regra de decisão do §9), o que alinha a nota
  ao uso real e não a um gosto médio.
- Ordem de desblindagem (mecânica §6) mantida: todas as notas gravadas e com hash antes de abrir a chave.
