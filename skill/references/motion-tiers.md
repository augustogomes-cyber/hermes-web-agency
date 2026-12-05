# Tiers de movimento: animação é opção, não default

Nem todo site deve ter animação. Um site de advocacia pode ser mais forte sem nenhum reveal; um festival pode pedir uma cena pinada. O erro é aplicar o mesmo pacote de efeitos em todos os projetos.

**Regra:** o tier de movimento é decidido no briefing, registrado no `design.md` e verificado no QA. O dev implementa **exatamente** o tier aprovado.

## 1. Os quatro tiers

| Tier | Nome | Para quem | Técnicas permitidas | JS de animação | Dados |
|---|---|---|---|---|---|
| **0** | Estático | minimal, advocacia, arquitetura, público conservador, 3G | só `:hover`, `:focus-visible` e transições de cor/opacidade de 120–180 ms | 0 KB | leve |
| **1** | Sutil | maioria dos negócios, clínicas, consultorias, editorial | CSS transitions, `@starting-style`, `IntersectionObserver`, stagger de 40 ms, translate de 8–24 px | 0–3 KB | leve/padrão |
| **2** | Expressivo | produto, cultura, food, portfólio, evento | tier 1 + scroll-driven CSS, View Transitions, marquee, tilt, contador, uma lib leve | 15–35 KB | padrão |
| **3** | Cinematográfico | lançamento, festival, moda, turismo, marca de experiência | GSAP ScrollTrigger ou Three.js, pin/scrub, parallax, WebGL | 40–120 KB, lazy | rico |

**Nunca** use tier 3 porque "fica bonito". Use porque a narrativa precisa de cena, e o orçamento de dados foi aprovado.

**Fundo por tier:**

| Tier | Fundos permitidos | Regra |
|---|---|---|
| 0 | `paper`, `grain-glow` (estático) | nenhum `@keyframes` de fundo |
| 1 | `aurora`, `mesh`, `orbital`, `spotlight`, `waves`, `grid`, `kinetic-type`, `topography` | uma superfície lenta em CSS |
| 2 | tier 1 + `particles`, `beam` | canvas só com pausa e fallback |
| 3 | tier 2 | vídeo/WebGL só se o conceito exigir, com poster |

**Composição e assinatura também respeitam o tier:** `tilt` e `parallax` exigem tier 2; `text-reveal` e `magnetic`, tier 1; tier 0 fica com assinatura `none`. Nunca empilhe fundo animado + parallax + marquee + tilt no mesmo site.

## 2. Como escolher o tier

Pergunte no briefing:

1. Qual é a emoção que o site deve transmitir? (calma, energia, precisão, desejo, confiança)
2. Quem é o público e em que dispositivo ele chega? (3G? celular antigo? desktop?)
3. O conteúdo é visual ou textual? (fotos/vídeo vs texto/prova)
4. Existe uma história que o scroll precisa contar?
5. O cliente aceita pagar o custo de dados e o risco de performance?

| Resposta | Tier sugerido |
|---|---|
| "Só quero que funcione e passe confiança" | 0 ou 1 |
| "Quero bonito, mas leve" | 1 |
| "Quero que impressione, tenho fotos/vídeos" | 2 |
| "O site é a experiência" | 3, com fallback estático |
| "Não sei" | 1 (padrão seguro) |

## 3. Tier 0 — estático

**O que existe:**

- `:hover` e `:focus-visible` com mudança de cor, sublinhado ou borda.
- Transições de 120–180 ms em `color`, `background-color`, `border-color`, `opacity`.
- Nenhum reveal de entrada, nenhum parallax, nenhum marquee, nenhuma lib.

**O que não existe:**

- `@keyframes` decorativo.
- `IntersectionObserver` para animar.
- `scroll-behavior: smooth` forçado.
- Contador animado.

**Por que escolher:** carrega rápido, funciona em qualquer dispositivo, é acessível por padrão e transmite sobriedade. Não é "site sem design"; é design sem movimento.

```css
.btn { transition: background-color 160ms ease-out, color 160ms ease-out; }
.btn:hover { background: var(--accent); color: var(--accent-ink); }
```

## 4. Tier 1 — sutil

**O que existe:**

- Reveal de entrada com `opacity 0 → 1` e `translateY 12–24px → 0`.
- Stagger de 40–60 ms entre itens de uma lista.
- `@starting-style` para entrada de elementos.
- `IntersectionObserver` como fallback do scroll-driven.
- Hover de card com `translateY(-2px)` ou borda.
- Uma única animação principal por seção.

**O que não existe:**

- Parallax.
- Pin/scrub.
- Marquee infinito.
- Biblioteca de animação.
- Texto que se divide em letras.

```css
@media (prefers-reduced-motion: no-preference) {
  .reveal {
    opacity: 0;
    translate: 0 20px;
    transition: opacity 600ms var(--ease-out), translate 600ms var(--ease-out);
  }
  .reveal.is-visible { opacity: 1; translate: 0 0; }
}
```

```js
const items = document.querySelectorAll(".reveal");
if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
  items.forEach((el) => el.classList.add("is-visible"));
} else {
  const io = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        io.unobserve(entry.target);
      }
    }
  }, { rootMargin: "0px 0px -10% 0px" });
  items.forEach((el) => io.observe(el));
}
```

## 5. Tier 2 — expressivo

**O que existe:**

- Tudo do tier 1.
- CSS scroll-driven (`animation-timeline: view()`) com fallback.
- View Transitions entre páginas.
- Marquee de logos, contador, tilt 3D suave, SVG path draw.
- **Uma** biblioteca leve: Motion (~20 KB) ou Anime.js, carregada com `defer`/`import()`.

**O que não existe:**

- GSAP + Three + Lenis juntos.
- Pin de seção longo.
- Autoplay de vídeo pesado.
- Efeito em cada elemento.

**Regra da assinatura:** escolha **uma** microinteração de assinatura (marquee, tilt, contador, wipe, typewriter) e repita-a com moderação. O resto é suporte.

```html
<script type="module">
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const saveData = navigator.connection?.saveData;
  if (!reduced && !saveData) {
    const { animate, inView, stagger } = await import("https://cdn.jsdelivr.net/npm/motion@12/+esm");
    inView(".reveal", (el) => animate(el, { opacity: [0, 1], y: [24, 0] }, { duration: 0.6 }));
  }
</script>
```

## 6. Tier 3 — cinematográfico

**O que existe:**

- Uma cena principal pinada (no máximo duas).
- Scrub de scroll com GSAP ScrollTrigger ou CSS scroll-driven.
- Parallax leve em imagens de fundo.
- WebGL/Three.js só se o conceito justificar.
- Vídeo de fundo **sem autoplay pesado**: poster + play sob demanda.

**Obrigatório:**

- Carregar a lib **depois** do LCP, via `import()` ou `defer`.
- Fallback estático completo: sem JS, o site continua legível e bonito.
- `prefers-reduced-motion`: desliga pin, scrub e parallax.
- `prefers-reduced-data` / `Save-Data`: não carrega lib, vídeo ou textura pesada.
- Teste em CPU 4× mais lenta e em 4G.
- Orçamento `rico` aprovado.

```js
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
const saveData = navigator.connection?.saveData;
if (!reduced && !saveData) {
  const { gsap } = await import("https://cdn.jsdelivr.net/npm/gsap@3/+esm");
  const { ScrollTrigger } = await import("https://cdn.jsdelivr.net/npm/gsap@3/ScrollTrigger.min.js");
  gsap.registerPlugin(ScrollTrigger);
  // uma cena, não dez
}
```

### Tier 3 na prática (adaptação gratuita do Scrolltide)

O vídeo "3D websites with Claude and Scrolltide" não ensina um efeito: ensina um processo. Na nossa stack, ele vira:

1. **Scroll moment em uma frase:** "Quando o visitante rola, [elemento] [transformação], revelando [mensagem]."
2. **Storyboard de 5 cenas** em `templates/storyboard.md`, com câmera, estados, copy e fallback por checkpoint.
3. **Prompt detalhado** em `templates/prompt-3d.md` (papel, produto, direção, cena, restrições, acessibilidade, aceite).
4. **Fundação estática primeiro:** o site já parece um site sem a cena.
5. **Receita mais barata que conta a história:** CSS 3D, SVG, Canvas 2D, scroll film ou Three.js CDN.
6. **Motor de scroll nativo:** `position: sticky` + progresso; nunca sequestrar a rolagem.
7. **QA por checkpoints:** `scripts/scroll_checkpoints.py --selector ".cinema"` em 390/1280, 0/25/50/75/100.

**Regras:** uma cena, um canvas, no máximo duas seções pinadas; Three.js core com versão pinada, sem textura externa/post-processing; `prefers-reduced-motion`, `prefers-reduced-data`, sem JS e sem WebGL com fallback completo; LCP fora do canvas. O guia completo está em `references/cinematic-3d.md`.

## 7. Movimento reduzido e economia de dados

Sempre:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
  .marquee__track, .parallax, .pin { animation: none !important; transform: none !important; }
}
```

E no JS:

```js
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
const reducedData = matchMedia("(prefers-reduced-data: reduce)").matches
  || navigator.connection?.saveData === true;
```

Se `reducedData`, sirva:

- poster em vez de vídeo;
- imagem em qualidade menor;
- nenhuma lib de animação;
- nenhum WebGL;
- fonte do sistema se a web font for pesada.

## 8. Performance de animação

- Anime só `transform`, `opacity`, `filter` e `clip-path`.
- Fundo animado usa `transform`/`opacity`, no máximo 3–6 gradientes e loops de 18–44 s.
- Não anime `background-position` em superfícies grandes; prefira `transform`.
- Canvas: no máximo ~70 partículas, DPR ≤ 1,5, pausa em `document.hidden`.
- Nunca anime `width`, `height`, `top`, `left`, `margin` em loop.
- `will-change: transform` só durante a animação; remova depois.
- `IntersectionObserver` é mais barato que listener de scroll.
- Máximo 10–20 elementos animados ao mesmo tempo.
- `requestAnimationFrame` para loops; nunca `setInterval`.
- Teste com 4× CPU throttle no DevTools.
- 60 fps é o alvo; se cair, simplifique.

## 9. QA por tier

| Verificação | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Sem animação de entrada | obrigatório | — | — | — |
| `prefers-reduced-motion` | obrigatório | obrigatório | obrigatório | obrigatório |
| `prefers-reduced-data` | recomendado | recomendado | recomendado | obrigatório |
| Nenhuma lib de animação | obrigatório | obrigatório | até 1 | até 2 |
| Lib carregada após LCP | — | — | recomendado | obrigatório |
| Fallback estático | — | — | recomendado | obrigatório |
| Fundo compatível com o tier | obrigatório | obrigatório | obrigatório | obrigatório |
| Uma única superfície animada | obrigatório | obrigatório | obrigatório | obrigatório |
| Assinatura dentro do tier | obrigatório | obrigatório | obrigatório | obrigatório |
| Sem scroll hijack | obrigatório | obrigatório | obrigatório | obrigatório |
| Sem autoplay com som | obrigatório | obrigatório | obrigatório | obrigatório |
| 60 fps no celular | — | recomendado | obrigatório | obrigatório |
| Peso de JS dentro do budget | obrigatório | obrigatório | obrigatório | obrigatório |

## 10. Anti-padrões

- "Vou colocar um reveal em tudo" — vira ruído.
- Fundo animado em tier 0 ou fundo atrás de texto sem contraste.
- Mais de uma superfície animada competindo (aurora + parallax + marquee + tilt).
- Mesmo marquee em todos os sites.
- Parallax no mobile.
- Lenis sem opção de desligar.
- Texto que só aparece depois de animar (e some sem JS).
- Animação de 2 s no hover.
- `transition: all`.
- Vídeo de fundo com autoplay e som.
- Three.js para um hero que poderia ser uma imagem.
- Copiar a animação de um site admirado sem entender o porquê.
