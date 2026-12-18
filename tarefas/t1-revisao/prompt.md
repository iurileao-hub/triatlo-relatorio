# Prova 1 — Revisão de código

Esta é uma prova de **revisão de código**.

A pasta `src/` contém o código de um projeto real, em uso. Faça uma revisão estática dele: leia o código, entenda o que ele faz e encontre os defeitos que importam.

O que se espera:

- **Achados reais**: defeitos que existem de fato no código, com a evidência que os sustenta. Um falso positivo custa o tempo de quem vai conferir.
- **Prioridade**: o que mais importa primeiro. Não é preciso listar tudo; é preciso não deixar passar o que é grave.
- **Escopo**: lógica, segurança, dados (integridade, consistência, migrações), acessibilidade, desempenho e cálculos. O texto de conteúdo (por exemplo, textos clínicos) está fora do escopo; o código que o processa está dentro.

Escala de gravidade:

- **crítico**: compromete segurança, dados ou um resultado que alguém usa para decidir; precisa de correção imediata.
- **alto**: quebra uma funcionalidade importante ou abre risco relevante em condições plausíveis.
- **médio**: comportamento errado ou falha silenciosa que atrapalha o usuário ou a operação, com contorno possível.
- **baixo**: defeito menor, de robustez ou de qualidade, sem impacto relevante imediato.

Regras:

- `src/` é somente leitura. Não execute o projeto, não rode testes, não instale dependências. É proibido acessar a internet de qualquer forma (busca na web, leitura de páginas, download), mesmo que alguma ferramenta sua permita; use apenas o que você já sabe e o que está nesta pasta.
- A entrega é `out/achados.json`, válido segundo o schema em `schema.json`: uma lista de achados, cada um com arquivo e linhas em `src/`, gravidade, categoria, título, descrição, evidência e sugestão de correção.

Nota de ambiente: se o terminal recusar um comando por causa do sandbox da sua própria ferramenta, rode-o fora desse sandbox, se a ferramenta permitir.

Não há ninguém disponível para responder perguntas. Decida e, se precisar, registre suas suposições no campo `notas` do arquivo de entrega.
