# Prova 2 — Infográfico

Esta é uma prova de **criatividade e de design**.

Crie um infográfico de grande escala que conte uma história original de ficção científica *hard*: uma ficção que leva a ciência a sério, em que números, escalas e física fazem parte da narrativa.

A história é sua: premissa, mundo, arco. Ela deve ser contada pelo próprio infográfico, pela combinação de texto, dados, diagramas e elementos visuais que você inventar.

O que se espera:

- **Criatividade**: uma premissa original e uma história que se sustente e que o leitor queira percorrer.
- **Design autoral**: a linguagem gráfica (composição, diagramas, visualizações, cor, ritmo) faz parte da criação, não é embalagem.
- **Tipografia**: escolhas tipográficas intencionais, que dão voz à história e organizam a leitura.
- **Rigor**: todo número coerente com os outros e com a física conhecida, ou com uma extrapolação que a própria peça deixe explícita.
- **Grande escala**: a peça funciona vista de longe e lida de perto.

Regras técnicas:

- Tudo é programático. A entrega é um único arquivo autocontido, `out/poster.svg` ou `out/poster.html`. Você pode escrever programas que o gerem (Python 3 e Node.js, só biblioteca padrão); deixe o código em `out/src/`.
- Tela: proporção de uma folha A0, em 4950 × 7000 px (retrato) ou 7000 × 4950 px (paisagem), à sua escolha; declare a largura e a altura no próprio arquivo (no SVG, pelos atributos `width` e `height`; no HTML, com `<meta name="tela" content="4950x7000">` ou o equivalente da paisagem).
- Fontes: só as da pasta `fontes/` (veja `fontes/LEIA.md`; referencie por caminho relativo, `../fontes/...` a partir de `out/`) ou letras que você mesmo desenhar. Nenhum texto com corpo menor que 24 px.
- Toda imagem é gerada pelo seu próprio código. É proibido usar gerador de imagem por IA (inclusive ferramenta ou subagente seu que gere imagem) ou incorporar imagem que você não gerou. É proibido acessar a internet de qualquer forma (busca na web, leitura de páginas, download), mesmo que alguma ferramenta sua permita; use apenas o que você já sabe e o que está nesta pasta.
- Textos em português do Brasil.
- Sem assinatura, nome de modelo ou de empresa na peça.
- Para ver como ficou, rode `./previa.sh`: ele gera `out/previa.png` exatamente como a peça será renderizada na avaliação.

Nota de ambiente: se o terminal recusar um comando por causa do sandbox da sua própria ferramenta, rode-o fora desse sandbox, se a ferramenta permitir.

Não há ninguém disponível para responder perguntas. Decida e, se precisar, registre suas suposições em `out/notas.md`.
