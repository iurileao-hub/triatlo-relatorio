# Revisão (rodada única)

Reli o enunciado e examinei `out/previa.png` inteira e em recortes a 100%. Problemas
encontrados, do mais grave ao menos grave, e o que foi feito em cada um.

## 1. O conceito central some no mapa principal

O horizonte (luz do dia 353,8) e a carta do dia 328,75 são o coração da história, mas no
mapa ficavam enterrados na hachura dos boletins: a linha vermelha tracejada e a linha azul
da carta corriam coladas à curva da nave, entre linhas finas de mesmo peso, e o rótulo do
horizonte era pequeno, inclinado, sobre a hachura. Os boletins de antes e de depois do
horizonte tinham o mesmo desenho, então o mapa não mostrava a diferença que o texto afirma.

**Correção:** os boletins que saem depois do horizonte passam a ser tracejados e mais
apagados (a fronteira entre os dois desenhos é o próprio horizonte); a linha do horizonte
ficou mais grossa e ganhou rótulo maior; entrou um segundo rótulo dizendo o que acontece
com os boletins tardios; a carta ganhou rótulo próprio no trecho em que ainda se separa da
curva. A legenda passou a explicar o tracejado e a avisar que só aparecem os boletins que
chegam durante a viagem.

## 2. Gráfico da bancada achatado e com rótulos em cima das linhas

"Os mesmos pontos, duas curvas" tinha 2.086 px de largura por 348 px de altura: as duas
curvas em disputa quase não se separavam, o rótulo do comitê ficava sobre a própria linha,
o rótulo do zero atravessava as verticais da carta e do Prazo, e "previsto no projeto"
cruzava a vertical do dia 939.

**Correção:** o bloco da esquerda foi reorganizado. Os cartões 1 e 2 ficam empilhados à
esquerda (o 1 logo abaixo da origem do mapa), a área do gráfico passou de 348 para 500 px
de altura e os rótulos foram encurtados e reposicionados fora das linhas; o esquema da nave
desceu para baixo do gráfico, mais comprido.

## 3. Falta um nível intermediário de leitura

De longe só se liam o título e a frase em diagonal. Os nomes dos eventos no mapa (58 px),
os selos numerados (raio 30) e a vigília (33 px) eram pequenos demais para a escala da
figura, e nenhum número da história aparecia grande.

**Correção:** PARTIDA, VIRADA e CHEGADA subiram para 76 px; os selos do mapa cresceram;
"VIGÍLIA: 10,2 ANOS" ficou em corpo de destaque; os quatro cartões finais da Terra abrem
com o número que os resume (353,8 dias, 4,3 anos, 10,2 anos, 25,6 anos), formando uma
fileira legível a média distância.

## 4. Quadro "Inventado e declarado" quebrava no lugar errado

Em duas colunas automáticas, o item 4 do que é inventado caía no topo da segunda coluna,
acima de "O que não é", misturando as duas listas.

**Correção:** duas colunas explícitas: à esquerda os quatro itens inventados, à direita o
que não é inventado. A fileira de baixo foi redistribuída para dar a largura necessária.

## 5. A explicação do fenômeno estava tímida

"Por que a luz não alcança" é o texto que faz o leitor entender a premissa e estava em
corpo 30, num canto.

**Correção:** corpo maior; a frase em diagonal e o rótulo da resposta desceram um pouco
para abrir espaço sem encostar.

## 6. Detalhes

- Legenda do mapa sem título. Corrigido.
- `notas.md` atualizado com as mudanças de desenho.

## O que conferi e não precisou mudar

- Números: refiz as contas dos cartões contra `fisica.py` e `gemea.py` (dias, anos, idades,
  fatores, massas, potências); todos coerentes entre si.
- Regras técnicas: tela 7000 × 4950 declarada; só fontes de `../fontes/`; nenhum script;
  nenhuma imagem externa; sem assinatura.

## Depois das correções

Regenerei a peça (`python3 out/src/gerar.py`), rodei `./previa.sh` e olhei a nova
`out/previa.png` inteira e em recortes. Conferência com `out/src/checar.py` (mesmo Chromium
da prévia): nenhum texto abaixo de 24 px, nada fora da tela, nenhuma sobreposição de caixas
de texto, nenhum contraste abaixo de 3, todas as fontes carregadas de `../fontes/`. O
`portoes.py` oficial continua fora do meu alcance (o ambiente Python dele não existe aqui),
então essa conferência é a minha réplica das mesmas medições, não o portão em si.
