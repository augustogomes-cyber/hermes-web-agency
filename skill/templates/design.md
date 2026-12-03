# Design — {{NOME_DO_PROJETO}}

## 0. Direção gerada (ponto de partida)

> Veja `design-direction.md` para a versão completa. Ajustes precisam de justificativa.

- Arquétipo: {{SUGGESTED_ARCHETYPE}}
- Conceito: {{CONCEPT}}
- Paleta: {{PALETTE_NAME}}
- Tipografia: {{TYPE_PAIR}}
- Layout: {{LAYOUT}}
- Fundo: {{BACKGROUND_NAME}}
- Composição: {{COMPOSITION_NAME}}
- Assinatura: {{SIGNATURE_NAME}}
- Motivo gráfico: {{MOTIF}}
- Movimento: tier {{MOTION_TIER}} — {{MOTION_SIGNATURE}}
- Budget de dados: {{DATA_BUDGET}}

**O que vamos manter:**

**O que vamos ajustar (e por quê):**

## 1. Conceito

> Em uma frase: este site é sobre ______, para ______, e a ideia visual é ______.

- Três palavras de direção:
- Referências principais (links):
- O que **não** vamos fazer:
- Como este site é diferente dos 3 últimos projetos:

| Eixo | Último projeto | Este projeto | Diferente? |
|---|---|---|---|
| Arquétipo |  |  |  |
| Paleta |  |  |  |
| Tipografia |  |  |  |
| Layout |  |  |  |
| Fundo |  |  |  |
| Composição |  |  |  |
| Assinatura |  |  |  |
| Motivo |  |  |  |
| Movimento |  |  |  |

## 2. Paleta (OKLCH + hex)

| Token | OKLCH | Hex | Uso |
|---|---|---|---|
| `--bg` |  |  | Fundo |
| `--surface` |  |  | Cartões |
| `--text` |  |  | Texto |
| `--muted` |  |  | Texto secundário |
| `--accent` |  |  | Ação/destaque |
| `--accent-ink` |  |  | Texto sobre acento |
| `--border` |  |  | Bordas |

Contraste conferido: texto/fundo ___; muted/fundo ___; acento/fundo ___; texto/acento ___.

## 3. Tipografia

- Display: [família], pesos [..], uso em H1/H2.
- Texto: [família], pesos [..], uso em corpo/UI.
- Escala: `--step-0` 1rem, `--step-1` 1.25rem, `--step-2` 1.563rem, `--step-3` 1.953rem, `--step-4` 2.441rem, `--step-5` 3.052rem.
- Line-height: títulos 1.05–1.2; corpo 1.5–1.7.
- Medida: 65ch.
- Tracking: títulos -0.02 a -0.04em; caixa alta +0.06em.
- Carregamento: no máximo 2 famílias, 3–4 pesos, `font-display: swap`, preconnect.

## 4. Espaçamento e grid

- Escala: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128.
- Container: `min(100% - 2rem, 72rem)`.
- Grid desktop: 12 colunas, gutter 24 px (ou grid assimétrico definido).
- Seções: 96–160 px desktop; 48–80 px mobile.
- Alinhamento mestre:
- Onde quebramos a regra de propósito:

## 5. Componentes

| Componente | Estados | Observação |
|---|---|---|
| Header | sticky, mobile menu | Fundo com blur leve |
| Botão primário | hover, focus, active, disabled | Contraste AA |
| Card | hover, focus-within | Sem sombra exagerada |
| Formulário | erro, sucesso, loading | Labels visíveis |
| Footer | links, legal | Contato claro |

## 6. Fundo, composição e assinatura

- **Fundo:** {{BACKGROUND_NAME}}
  - Por que combina com a marca:
  - Camadas/cores usadas:
  - Fallback estático (sem movimento):
- **Composição:** {{COMPOSITION_NAME}}
  - O que muda no hero:
  - O que muda nos cards e no ritmo das seções:
  - Ordem de leitura preservada? [ ] sim
- **Assinatura:** {{SIGNATURE_NAME}}
  - Onde aparece:
  - Uma só no site? [ ] sim

Regras: uma única superfície animada; texto em painel se o contraste oscilar; `prefers-reduced-motion` desliga o movimento; `prefers-reduced-data` esconde canvas/vídeo; o fundo é `aria-hidden="true"` e `pointer-events: none`.

## 7. Movimento (coreografia)

- **Tier escolhido:** {{MOTION_TIER}} — {{MOTION_SIGNATURE}}
- Técnicas permitidas:
- Libs: [ ] nenhuma [ ] Motion [ ] Anime [ ] GSAP [ ] Lenis [ ] Three
- Uma assinatura principal:
- Uma microinteração de suporte:

| Momento | Animação | Duração | Easing |
|---|---|---|---|
| Hero |  |  |  |
| Seções |  |  |  |
| Cards |  |  |  |
| CTA |  |  |  |
| Página |  |  |  |

- `prefers-reduced-motion`: desliga entrada, parallax e marquee; mantém foco e feedback.
- `prefers-reduced-data`: desliga lib, vídeo e textura pesada.
- Teste em CPU 4× e 4G.

## 8. Performance e dados

| Item | Budget | Como garantir |
|---|---|---|
| Total | {{DATA_BUDGET}} |  |
| JS |  |  |
| CSS |  |  |
| Imagens |  |  |
| Fontes |  |  |
| Requisições |  |  |
| LCP | < 2,5 s |  |
| CLS | < 0,1 |  |
| INP | < 200 ms |  |

- Hero: [ ] imagem [ ] SVG [ ] vídeo [ ] gradiente
- Formato das imagens:
- Estratégia de fonte:
- Terceiros justificados:

## 9. Responsivo

| Breakpoint | Mudança |
|---|---|
| < 480 | 1 coluna, menu hambúrguer, hero 2 linhas |
| 480–768 | 1 coluna, tipografia menor |
| 768–1024 | 2 colunas em features |
| > 1024 | grid 12 col, hero assimétrico |

## 10. Acessibilidade

- Contraste AA nos dois temas.
- Foco visível com `outline` de 3 px.
- `prefers-reduced-motion` e `prefers-reduced-data`.
- Imagens com `alt`.
- Formulário com label e erro.
- Skip link.

## 11. Aprovação

- [ ] Conceito aprovado
- [ ] Direção diferente dos últimos projetos
- [ ] Paleta aprovada
- [ ] Tipografia aprovada
- [ ] Layout aprovado
- [ ] Fundo aprovado
- [ ] Composição aprovada
- [ ] Assinatura aprovada
- [ ] Movimento (tier) aprovado
- [ ] Budget aprovado
