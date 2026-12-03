# Playbook de animações para sites (grátis)

> Este é um **catálogo**, não uma checklist. O tier de movimento escolhido no briefing define o que entra: 0 (sem), 1 (sutil), 2 (expressivo), 3 (cinematográfico). Veja `motion-tiers.md`. Não repita a mesma assinatura em todos os projetos.

Regra número um: **movimento serve à compreensão**. Se a animação não guia, confirma ou dá ritmo, remova.

## 1. Fundamentos

| Item | Valor |
|---|---|
| Feedback (hover, clique) | 120–220 ms |
| Entrada de elemento | 400–700 ms |
| Transição de página | 400–800 ms |
| Ambientação (loop) | 4–20 s |
| Stagger entre itens | 40–80 ms |
| Easing de entrada | `cubic-bezier(0.2, 0.7, 0.2, 1)` |
| Easing de saída | `cubic-bezier(0.4, 0, 1, 1)` |
| Propriedades seguras | `transform`, `opacity`, `filter`, `clip-path` |

Nunca anime `width`, `height`, `top`, `left`, `margin` em loop: força layout. Prefira `transform`.

Sempre:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

## 2. CSS nativo (sem biblioteca)

### Transição de entrada com `@starting-style`

```css
.card {
  opacity: 1;
  translate: 0 0;
  transition: opacity 0.6s ease-out, translate 0.6s ease-out;
}
@starting-style {
  .card { opacity: 0; translate: 0 24px; }
}
```

### Scroll-driven animation (Chrome/Edge; melhora progressiva)

```css
@supports (animation-timeline: view()) {
  .reveal {
    animation: reveal linear both;
    animation-timeline: view();
    animation-range: entry 10% cover 30%;
  }
  @keyframes reveal {
    from { opacity: 0; translate: 0 40px; }
    to   { opacity: 1; translate: 0 0; }
  }
}
```

Fallback para navegadores sem suporte: use `IntersectionObserver` adicionando `.is-visible`.

### View Transitions entre páginas (MPA)

```css
@view-transition { navigation: auto; }

::view-transition-old(root) { animation: fade-out 0.3s ease-in; }
::view-transition-new(root) { animation: fade-in 0.4s ease-out; }
```

Para elementos que "voam" entre páginas:

```css
.hero-image { view-transition-name: hero; }
```

### Stagger com variáveis

```css
.item { transition-delay: calc(var(--i) * 60ms); }
```

```html
<li class="item" style="--i:0">…</li>
<li class="item" style="--i:1">…</li>
```

### Marquee infinito

```css
.marquee { overflow: hidden; }
.marquee__track {
  display: flex;
  gap: 2rem;
  width: max-content;
  animation: marquee 24s linear infinite;
}
@keyframes marquee { to { transform: translateX(-50%); } }
.marquee:hover .marquee__track { animation-play-state: paused; }
```

Duplique a lista no HTML para o loop ficar contínuo.

### Botão magnético (JS mínimo)

```js
const btn = document.querySelector(".magnetic");
btn.addEventListener("pointermove", (e) => {
  const r = btn.getBoundingClientRect();
  const x = (e.clientX - r.left - r.width / 2) * 0.25;
  const y = (e.clientY - r.top - r.height / 2) * 0.25;
  btn.style.transform = `translate(${x}px, ${y}px)`;
});
btn.addEventListener("pointerleave", () => { btn.style.transform = ""; });
```

### Cursor personalizado

```css
.cursor {
  position: fixed; inset: 0 auto auto 0;
  width: 12px; height: 12px; border-radius: 50%;
  background: var(--accent); pointer-events: none;
  translate: -50% -50%;
  transition: scale 0.2s ease-out;
}
```

```js
const cursor = document.querySelector(".cursor");
addEventListener("pointermove", (e) => {
  cursor.style.left = e.clientX + "px";
  cursor.style.top = e.clientY + "px";
});
```

Desligue em telas de toque e com movimento reduzido.

## 3. Bibliotecas gratuitas

| Lib | Licença | Melhor para | CDN |
|---|---|---|---|
| **Motion** | MIT | HTML/SVG/WebGL, springs, scroll | `https://cdn.jsdelivr.net/npm/motion@12/+esm` |
| **Anime.js** | MIT | timelines, SVG, texto, stagger | `https://cdn.jsdelivr.net/npm/animejs@5/+esm` |
| **GSAP + ScrollTrigger** | licença padrão sem cobrança | sequências complexas, pin, scrub | `https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js` |
| **Lenis** | MIT | scroll suave | `https://cdn.jsdelivr.net/npm/lenis@1/+esm` |
| **Three.js** | MIT | 3D/WebGL | `https://cdn.jsdelivr.net/npm/three@0.187/build/three.module.js` |

Sempre fixe a versão. `@latest` pode quebrar o site no futuro.

### Motion: reveal no scroll

```html
<script type="module">
  import { animate, inView, stagger } from "https://cdn.jsdelivr.net/npm/motion@12/+esm";
  inView(".reveal", (el) => {
    animate(el, { opacity: [0, 1], y: [32, 0] }, { duration: 0.7, ease: "ease-out" });
  });
  animate(".hero > *", { opacity: [0, 1], y: [24, 0] }, { delay: stagger(0.08) });
</script>
```

### GSAP: pin + scrub

```html
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/ScrollTrigger.min.js"></script>
<script>
  gsap.registerPlugin(ScrollTrigger);
  gsap.to(".panel", {
    xPercent: -200,
    ease: "none",
    scrollTrigger: { trigger: ".panels", scrub: true, pin: true, end: "+=2000" }
  });
</script>
```

### Lenis: scroll suave

```html
<script type="module">
  import Lenis from "https://cdn.jsdelivr.net/npm/lenis@1/+esm";
  const lenis = new Lenis({ smoothWheel: true });
  function raf(t) { lenis.raf(t); requestAnimationFrame(raf); }
  requestAnimationFrame(raf);
</script>
```

Lenis pode piorar acessibilidade se usado sem cuidado. Respeite `prefers-reduced-motion` e nunca sequestre a barra de rolagem.

## 4. Padrões que funcionam

1. **Hero reveal:** título em 3 linhas com máscara, stagger de 80 ms, imagem com `scale(1.04) → 1`.
2. **Scroll reveal:** `opacity 0 → 1`, `translateY 40px → 0`, uma vez só, com `IntersectionObserver`.
3. **Sticky storytelling:** seção alta com conteúdo fixo e passos que trocam.
4. **Marquee de logos:** loop infinito, pausa no hover, velocidade lenta.
5. **Card tilt 3D:** `rotateX/rotateY` suave no ponteiro, volta ao sair.
6. **Text split:** quebre palavras em `<span>` e anime com stagger; cuidado com leitores de tela (use `aria-label`).
7. **Number counter:** conte de 0 ao número quando entrar na tela; `prefers-reduced-motion` mostra o valor final.
8. **SVG path draw:** `stroke-dasharray` + `stroke-dashoffset` animados.
9. **Page transition:** View Transitions para MPA; `startViewTransition` para SPA.
10. **Magnetic CTA:** deslocamento de 4–8 px no hover; nunca mais que isso.

## 5. Performance

- Anime no máximo 10–20 elementos simultâneos.
- Use `will-change: transform` só durante a animação; remova depois.
- `IntersectionObserver` é mais barato que listener de scroll.
- Evite biblioteca para uma animação que CSS resolve.
- Teste no celular real ou em CPU 4x mais lenta no DevTools.
- Meça com Lighthouse e Performance panel; mantenha 60 fps.
- Imagens e vídeos do hero: comprima, use `poster`, não autoplay com som.

## 6. Acessibilidade e movimento

- `prefers-reduced-motion: reduce` desliga parallax, marquee, autoplay e transições longas.
- `prefers-reduced-data: reduce` e `Save-Data` desligam lib de animação, vídeo e WebGL.
- No tier 0, não existe animação de entrada: só foco e hover essenciais.
- Não use piscar mais de 3 vezes por segundo.
- Não esconda conteúdo atrás de animação que só roda no hover.
- Se a animação durar mais de 5 s, ofereça pausa.
- Texto animado precisa continuar selecionável e legível.
- Foco de teclado nunca pode "voar" com a animação.

## 7. Erros comuns

| Erro | Correção |
|---|---|
| Animar tudo | Escolha 1 animação principal por seção |
| `transition: all` | Liste as propriedades |
| Duração de 2 s no hover | 120–220 ms |
| Scroll hijack | Não sequestre a roda; use Lenis com opção de desligar |
| Parallax no mobile | Desligue ou reduza |
| Lib para tudo | CSS nativo primeiro |
| Sem fallback | `@supports` + `IntersectionObserver` |
| Texto que some antes de carregar | Anime de `opacity: 1` com `@starting-style` ou `both` |

## 8. Fundos animados (camada de ambiente)

O fundo é a animação mais fácil de parecer premium e a mais fácil de estragar. O catálogo completo, com 12 receitas, está em `backgrounds.md`; aqui ficam as regras de uso.

- **Uma superfície animada.** Se o fundo se move, o conteúdo usa no máximo reveals curtos. Nada de fundo + parallax + marquee + tilt juntos.
- **Tier 0 não anima.** Use `paper` ou `grain-glow` estático.
- **CSS primeiro.** `transform` e `opacity`, 3–6 gradientes, loops de 18–44 s. Canvas só em tier 2+, com pausa e fallback.
- **Contraste acima de tudo.** Se o texto oscila sobre o ponto claro do gradiente, coloque um painel opaco ou um véu de leitura.
- **Mobile:** reduza camadas e desligue canvas; o estático continua bonito.
- **`prefers-reduced-motion`:** desligue a animação e mantenha o gradiente.
- **`prefers-reduced-data`:** esconda canvas, vídeo e camadas pesadas.

```css
.bg-art {
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  overflow: clip;
}

.bg-art--aurora::before {
  content: "";
  position: absolute;
  inset: -25%;
  background:
    radial-gradient(45% 35% at 30% 35%, color-mix(in oklab, var(--accent) 42%, transparent), transparent 70%),
    radial-gradient(40% 30% at 70% 60%, color-mix(in oklab, var(--support) 55%, transparent), transparent 70%);
  opacity: 0.55;
  animation: aurora 26s var(--ease-in-out) infinite alternate;
}

@keyframes aurora {
  from { transform: translate3d(-4%, -2%, 0) scale(1); }
  to   { transform: translate3d(4%, 3%, 0) scale(1.08); }
}

@media (prefers-reduced-motion: reduce) {
  .bg-art *,
  .bg-art *::before,
  .bg-art *::after { animation: none !important; }
}
```

O HTML do fundo é sempre decorativo:

```html
<div class="bg-art bg-art--aurora" aria-hidden="true"></div>
```
