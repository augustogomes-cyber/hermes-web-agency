# Design — {{NOME_DO_PROJETO}}

## 1. Conceito

> Em uma frase: este site é sobre ______, para ______, e a ideia visual é ______.

- Três palavras de direção:
- Referências principais (links):
- O que **não** vamos fazer:

## 2. Paleta (OKLCH + hex)

| Token | OKLCH | Hex | Uso |
|---|---|---|---|
| `--bg` | `oklch(98% 0.004 250)` | `#f8f9fb` | Fundo |
| `--surface` | `oklch(100% 0 0)` | `#ffffff` | Cartões |
| `--text` | `oklch(20% 0.02 255)` | `#1b1f26` | Texto |
| `--muted` | `oklch(48% 0.02 255)` | `#6b7280` | Texto secundário |
| `--accent` | `oklch(65% 0.18 150)` | `#22c55e` | Ação/destaque |
| `--accent-ink` | `oklch(18% 0.03 150)` | `#052e16` | Texto sobre acento |

Contraste conferido: texto/fundo ___; acento/fundo ___; texto/acento ___.

## 3. Tipografia

- Display: [família], pesos [..], uso em H1/H2.
- Texto: [família], pesos [..], uso em corpo/UI.
- Escala: `--step-0` 1rem, `--step-1` 1.25rem, `--step-2` 1.563rem, `--step-3` 1.953rem, `--step-4` 2.441rem, `--step-5` 3.052rem.
- Line-height: títulos 1.1; corpo 1.6.
- Medida: 65ch.

## 4. Espaçamento e grid

- Escala: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128.
- Container: `min(100% - 2rem, 72rem)`.
- Grid desktop: 12 colunas, gutter 24 px.
- Seções: 96–160 px desktop; 48–80 px mobile.

## 5. Componentes

| Componente | Estados | Observação |
|---|---|---|
| Header | sticky, mobile menu | Fundo com blur leve |
| Botão primário | hover, focus, active, disabled | Contraste AA |
| Card | hover, focus-within | Sem sombra exagerada |
| Formulário | erro, sucesso, loading | Labels visíveis |
| Footer | links, legal | Contato claro |

## 6. Movimento (coreografia)

| Momento | Animação | Duração | Easing |
|---|---|---|---|
| Hero | título em máscara + stagger | 700 ms | ease-out |
| Seções | fade + translateY 32 px | 600 ms | ease-out |
| Cards | hover translateY -4 px | 200 ms | ease-out |
| CTA | magnetic 6 px | 150 ms | ease-out |
| Página | View Transition fade | 400 ms | ease-in-out |

- `prefers-reduced-motion`: desliga tudo acima, mantém só mudanças de opacidade instantâneas.
- Libs: [ ] CSS nativo [ ] Motion [ ] GSAP [ ] Anime [ ] Lenis [ ] Three

## 7. Responsivo

| Breakpoint | Mudança |
|---|---|
| < 480 | 1 coluna, menu hambúrguer, hero 2 linhas |
| 480–768 | 1 coluna, tipografia menor |
| 768–1024 | 2 colunas em features |
| > 1024 | grid 12 col, hero assimétrico |

## 8. Acessibilidade

- Contraste AA nos dois temas.
- Foco visível com `outline` de 3 px.
- `prefers-reduced-motion`.
- Imagens com `alt`.
- Formulário com label e erro.

## 9. Aprovação

- [ ] Conceito aprovado
- [ ] Paleta aprovada
- [ ] Tipografia aprovada
- [ ] Layout aprovado
- [ ] Movimento aprovado
