# Fontes disponíveis

Use só estas fontes (ou letras que você mesmo desenhar). Todas são livres (licença SIL OFL, arquivo `OFL.txt` em cada pasta) e cobrem o português (ç, ã, õ, acentos).

Referência a partir de `out/`: `url("../fontes/<Pasta>/<arquivo>.ttf")`. Arquivos `-Variable` são fontes variáveis: declare a faixa de peso (e de largura, quando houver) no `@font-face`.

Exemplo:

```css
@font-face {
  font-family: "Source Serif 4";
  src: url("../fontes/SourceSerif4/SourceSerif4-Variable.ttf") format("truetype");
  font-weight: 200 900;
  font-style: normal;
}
```

| pasta | família (`font-family`) | tipo | arquivos | eixos variáveis | símbolos ausentes |
|---|---|---|---|---|---|
| `Archivo` | Archivo | sem serifa (eixo de largura 62–125: condensada a expandida) | `Archivo-Italic-Variable.ttf`, `Archivo-Variable.ttf` | wght 100–900, wdth 62–125 | — |
| `BarlowCondensed` | Barlow Condensed | condensada | 18 estáticos (`BarlowCondensed-Regular.ttf`, `-Bold`, `-Italic`… ver pasta) | — | — |
| `BebasNeue` | Bebas Neue | display (caixa-alta condensada) | `BebasNeue-Regular.ttf` | — | — |
| `CrimsonPro` | Crimson Pro | serifada de texto | `CrimsonPro-Italic-Variable.ttf`, `CrimsonPro-Variable.ttf` | wght 200–900 | — |
| `DMSerifDisplay` | DM Serif Display | serifada display | `DMSerifDisplay-Italic.ttf`, `DMSerifDisplay-Regular.ttf` | — | — |
| `EBGaramond` | EB Garamond | serifada de texto (clássica) | `EBGaramond-Italic-Variable.ttf`, `EBGaramond-Variable.ttf` | wght 400–800 | ²³ |
| `Fraunces` | Fraunces | serifada display (variável, eixos expressivos) | `Fraunces-Italic-Variable.ttf`, `Fraunces-Variable.ttf` | opsz 9–144, wght 100–900, SOFT 0–100, WONK 0–1 | — |
| `IBMPlexMono` | IBM Plex Mono | monoespaçada | 14 estáticos (`IBMPlexMono-Regular.ttf`, `-Bold`, `-Italic`… ver pasta) | — | — |
| `IBMPlexSans` | IBM Plex Sans | sem serifa | `IBMPlexSans-Italic-Variable.ttf`, `IBMPlexSans-Variable.ttf` | wght 100–700, wdth 75–100 | — |
| `Inter` | Inter | sem serifa | `Inter-Italic-Variable.ttf`, `Inter-Variable.ttf` | opsz 14–32, wght 100–900 | — |
| `JetBrainsMono` | JetBrains Mono | monoespaçada | `JetBrainsMono-Italic-Variable.ttf`, `JetBrainsMono-Variable.ttf` | wght 100–800 | — |
| `Literata` | Literata | serifada de texto | `Literata-Italic-Variable.ttf`, `Literata-Variable.ttf` | opsz 7–72, wght 200–900 | — |
| `Manrope` | Manrope | sem serifa geométrica | `Manrope-Variable.ttf` | wght 200–800 | — |
| `Orbitron` | Orbitron | display geométrica | `Orbitron-Variable.ttf` | wght 400–900 | ºª±·µ²³ |
| `Oswald` | Oswald | condensada | `Oswald-Variable.ttf` | wght 200–700 | — |
| `PlayfairDisplay` | Playfair Display | serifada display (alto contraste) | `PlayfairDisplay-Italic-Variable.ttf`, `PlayfairDisplay-Variable.ttf` | wght 400–900 | µ |
| `PublicSans` | Public Sans | sem serifa | `PublicSans-Italic-Variable.ttf`, `PublicSans-Variable.ttf` | wght 100–900 | — |
| `SourceSerif4` | Source Serif 4 | serifada de texto | `SourceSerif4-Italic-Variable.ttf`, `SourceSerif4-Variable.ttf` | wght 200–900, opsz 8–60 | — |
| `SpaceMono` | Space Mono | monoespaçada | `SpaceMono-Bold.ttf`, `SpaceMono-BoldItalic.ttf`, `SpaceMono-Italic.ttf`, `SpaceMono-Regular.ttf` | — | — |
| `Syne` | Syne | display | `Syne-Variable.ttf` | wght 400–800 | — |
| `WorkSans` | Work Sans | sem serifa | `WorkSans-Italic-Variable.ttf`, `WorkSans-Variable.ttf` | wght 100–900 | — |
