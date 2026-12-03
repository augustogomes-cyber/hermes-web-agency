# Princípios de design que fazem um site parecer caro

Não é sobre "muitos efeitos". É sobre decisão, ritmo e detalhe. Use este documento antes de abrir o editor.

> **Antes deste documento:** escolha a direção de arte em `art-direction.md` e o tier de movimento em `motion-tiers.md`. Sem isso, você vai cair no default bonitinho que todo mundo faz.

## 1. O conceito vem primeiro

Antes de cor, fonte ou layout, responda em uma frase:

> "Este site é sobre ______, para ______, e a ideia visual que traduz isso é ______."

Exemplos de conceito:
- Estúdio de arquitetura: grid exposto, tipografia grande, fotos sangrando na borda, quase sem cor.
- Marca de café: papel, grão, calor, serifa editorial, fotos macro, movimento lento.
- SaaS técnico: precisão, mono, contraste alto, diagramas, microinterações rápidas.
- Clínica: calma, azul dessaturado, formas arredondadas, respiro, prova social.

Sem conceito, o resultado vira "mais um gradiente roxo com cartões arredondados".

## 2. Tipografia

- **Duas fontes no máximo.** Uma display com personalidade + uma de texto neutra. Ou uma só, bem usada.
- **Escala modular.** Ex.: 1.25 (minor third) ou 1.333 (perfect fourth). Base 16–18 px.
- **Títulos grandes de verdade.** Hero entre `clamp(2.5rem, 6vw, 6rem)`. Não tenha medo do tamanho.
- **Medida de leitura:** 60–75 caracteres por linha (`max-inline-size: 65ch`).
- **Line-height:** 1.05–1.2 em títulos, 1.5–1.7 em texto.
- **Letter-spacing:** negativo (-0.02em a -0.04em) em títulos grandes; positivo em caixa alta pequena.
- **Peso como hierarquia:** use 400/500/600/700 com intenção, não todos ao mesmo tempo.
- **Variable fonts** economizam requisições e permitem ajuste fino.

## 3. Espaçamento e ritmo

- Use uma escala: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128 px (ou rem equivalente).
- **Espaço entre seções:** 80–160 px no desktop; 48–80 px no mobile.
- **Espaço dentro de componentes:** menor que o espaço entre componentes. Proximidade comunica grupo.
- **Alinhamento:** escolha uma borda mestre e alinhe quase tudo nela. Quebre a regra de propósito, uma vez.
- **Assimetria controlada:** 60/40 ou 70/30 parece mais editorial que 50/50.
- **Whitespace é conteúdo.** Se estiver apertado, o site parece barato.

## 4. Cor

- **Paleta:** 1 cor de marca, 1 neutra escura, 1 neutra clara, 1 acento, 1 cor de suporte. Só.
- **60-30-10:** 60% neutro, 30% secundário, 10% acento. O acento só aparece onde importa.
- **OKLCH** para previsibilidade: `oklch(62% 0.18 250)`. Ajuste luminosidade sem perder o matiz.
- **Contraste:** texto normal 4,5:1; texto grande 3:1; bordas de campo 3:1. Confira nos dois temas.
- **Dark mode não é inverter.** Reduza saturação, use superfícies em vez de preto puro, cuide de sombras e imagens.
- **Evite:** gradiente arco-íris sem conceito, roxo/preto genérico de IA, texto cinza claro em fundo branco.
- **Profundidade:** o fundo pode ter 2–4 camadas (gradiente, grão, forma, luz), mas o texto continua sendo o foco.
- **Gradiente com textura** parece caro; gradiente liso em tela cheia parece template.
- **Uma superfície animada por site.** Fundo, hero ou assinatura — não os três competindo.

## 5. Layout

- **Mobile-first.** Comece em 375 px e cresça.
- **Grid de 12 colunas** no desktop, com gutter consistente. Ou grid assimétrico de 2 colunas.
- **Container:** `min(100% - 2rem, 72rem)`; leitura confortável e margem garantida.
- **Hierarquia visual:** o olho deve saber onde olhar em 0,5 s. Um H1, um CTA primário, uma imagem.
- **Above the fold:** promessa clara + prova + ação. Não esconda o valor atrás de animação.
- **Seções:** cada uma responde uma pergunta. Não empilhe blocos sem narrativa.
- **Bordas e raios:** escolha um sistema (ex.: 4/8/16 px) e mantenha. Não misture cápsula com quadrado sem razão.
- **Composição é estrutura, não cor.** Varie o hero e os cards: `split`, `centered`, `asymmetric`, `poster`, `bento` ou `editorial`. A ordem do DOM continua a mesma.
- **Ritmo:** alterne seções cheias e vazias, claras e escuras, largas e estreitas. Um site com seis blocos idênticos parece template mesmo com boa tipografia.
- **Grid quebrado com intenção:** um elemento pode invadir a coluna ao lado, mas o texto nunca perde a linha de leitura.

## 6. Imagem e ícone

- **Uma imagem forte vale mais que dez genéricas.** Prefira foto autoral, macro, textura ou ilustração consistente.
- **Tratamento consistente:** mesmo contraste, mesma temperatura, mesmo enquadramento.
- **Ícones:** um conjunto só (Lucide, Phosphor, Heroicons). Mesmo traço, mesmo tamanho óptico.
- **Nunca use emoji como ícone de interface** em site profissional.
- **Otimize:** WebP/AVIF, `srcset`, `width`/`height`, `loading="lazy"` fora do hero.

## 7. Movimento

> O tier é decidido no briefing: 0 (sem), 1 (sutil), 2 (expressivo), 3 (cinematográfico). Veja `motion-tiers.md`. Nem todo projeto deve ter animação.

- Movimento é **hierarquia**: guia o olho, confirma ação, cria ritmo.
- **Duração:** 150–250 ms para feedback; 400–800 ms para entrada de seção; 1–2 s para ambientação.
- **Easing:** `ease-out` para entrar, `ease-in` para sair, `cubic-bezier(0.2, 0.7, 0.2, 1)` como padrão.
- **Stagger:** 40–80 ms entre itens de uma lista. Mais que isso parece lento.
- **Uma animação principal por seção.** O resto é suporte.
- **Nunca anime `width`, `height`, `top`, `left`.** Anime `transform`, `opacity`, `filter`.
- **Respeite `prefers-reduced-motion`.** Sem exceção.

## 8. Copy e conteúdo

- **Fale do cliente, não de você.** "Você economiza X" > "Somos especialistas em Y".
- **Especificidade vende.** Números, prazos, nomes, provas. "3.412 clientes" > "milhares de clientes".
- **Um CTA por tela.** Repita o mesmo verbo; não ofereça cinco caminhos.
- **Títulos escaneáveis.** O usuário lê H2s; o parágrafo é suporte.
- **Prova:** depoimento com nome/foto, logos, cases, métricas, garantia.
- **Objeções:** responda preço, prazo, risco e "funciona para mim?".
- **Sem clichê de IA:** "eleve sua experiência", "soluções inovadoras", "no mundo digital de hoje".

## 9. Acessibilidade (não negociável)

- `lang="pt-BR"` no `<html>`.
- Um `<h1>` por página; hierarquia de headings sem pular níveis.
- `alt` descritivo em imagens de conteúdo; `alt=""` em decorativas.
- Foco visível (`:focus-visible`) e ordem de Tab lógica.
- Contraste AA nos dois temas.
- Formulários com `<label>` associado, `autocomplete`, mensagens de erro claras.
- `prefers-reduced-motion` e zoom até 200% sem quebra.
- Skip link para o conteúdo.

## 10. Performance como design

> Budgets, imagens, fontes e economia de dados em `performance-data.md`.

- **LCP < 2,5 s** no mobile. Herói leve: texto + SVG/gradiente ou imagem comprimida.
- **CLS < 0,1.** Sempre defina `width`/`height` ou `aspect-ratio`.
- **INP < 200 ms.** JS mínimo, sem listener pesado no scroll.
- **Orçamento:** HTML+CSS < 100 KB, JS < 100 KB, imagens do hero < 250 KB.
- **Fontes:** no máximo 2 famílias e 3–4 pesos; `font-display: swap`; preload só do essencial.
- **Terceiros:** cada script externo é uma dívida. Prefira CSS nativo.

## 11. O checklist do "parece caro"

- [ ] Dá para explicar o conceito em uma frase?
- [ ] O H1 é grande, específico e legível em 2 s?
- [ ] A paleta tem no máximo 5 cores e um acento?
- [ ] A tipografia tem contraste real entre display e texto?
- [ ] Há respiro suficiente entre seções?
- [ ] Uma imagem/ilustração forte conduz a narrativa?
- [ ] O fundo tem profundidade sem competir com o texto?
- [ ] A composição do hero e dos cards é diferente da do último projeto?
- [ ] A assinatura é uma só (ou `none`) e respeita o tier?
- [ ] O movimento tem propósito e não atrapalha a leitura?
- [ ] O mobile foi desenhado, não só encolhido?
- [ ] O conteúdo tem prova real (número, nome, case)?
- [ ] Não há placeholder, link quebrado ou botão sem ação?

## 12. Anti-padrões de site gerado por IA

- O mesmo starter/identidade em todos os projetos.
- O mesmo esqueleto de hero e cards com outra paleta.
- Fundo animado atrás de texto sem contraste.
- Gradiente roxo/azul sem relação com a marca.
- Inter + verde-limão como default.
- Tudo centralizado, tudo com o mesmo peso.
- Cartões arredondados com sombra em todas as seções.
- Ícones emoji, emojis no título, excesso de "✨".
- Headline genérica e subtítulo que repete a headline.
- Muitos badges, muitos CTAs, muitas cores.
- Texto cinza claro em fundo branco.
- Animações em tudo, sem hierarquia.
- Fotos de banco de imagens sem tratamento.
- Site que só existe no desktop.
