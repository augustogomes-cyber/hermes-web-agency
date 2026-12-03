# Catálogo de fundos — a camada que dá profundidade e marca

O fundo não é papel de parede. Ele define temperatura, profundidade e movimento antes de o visitante ler a primeira palavra. A regra da agência: **um fundo por site, uma única superfície animada, sempre com fallback estático**.

## Como escolher

- **Tier 0:** só fundos estáticos (`paper`, `grain-glow`). Nada anima.
- **Tier 1:** um fundo lento em CSS (`aurora`, `orbital`, `topography`, `mesh`, `grid`, `spotlight`, `waves`, `kinetic-type`).
- **Tier 2/3:** os anteriores + `particles` e `beam`, com orçamento padrão/rico.
- **Contraste:** texto nunca fica diretamente sobre o ponto mais claro/escuro do gradiente. Use painel opaco, `color-mix` ou véu de leitura.
- **Mobile:** reduza camadas e desligue canvas; o fundo estático continua bonito.
- **Performance:** no máximo 3–6 gradientes, uma superfície animada, `transform`/`opacity` quando possível, loops de 18–40 s. Nada de WebGL por padrão.

## Catálogo

| id | Nome | Tier mínimo | Custo | Melhor para | Movimento |
|---|---|---|---|---|---|
| `paper` | Papel | 0 | leve | editorial, luxo, retrô, minimal | estático |
| `grain-glow` | Grão & brilho | 0 | leve | minimal, editorial, luxo | brilho lento opcional |
| `aurora` | Aurora | 1 | leve | orgânico, luxo, soft-ui, cinema | duas camadas de gradiente em transform |
| `mesh` | Mesh | 1 | leve | tech, soft-ui, orgânico | gradiente grande em transform |
| `orbital` | Orbital | 1 | leve | lúdico, soft-ui, orgânico | orbes em transform |
| `topography` | Topografia | 1 | leve | orgânico, luxo, colagem | curvas em transform |
| `grid` | Grid técnico | 1 | leve | suíço, tech, brutalista | grid em transform |
| `spotlight` | Holofote | 1 | leve | tech, produto, portfólio | segue o ponteiro (CSS vars) |
| `waves` | Ondas | 1 | leve | orgânico, cinema, lúdico | SVG em transform |
| `kinetic-type` | Tipo cinético | 1 | leve | editorial, brutalista, retrô | marquee tipográfico |
| `particles` | Partículas | 2 | padrão | tech, cinema, produto | canvas com constelação |
| `beam` | Feixe | 2 | padrão | cinema, tech, luxo | cone de luz em rotação |

## Receitas que funcionam

### Aurora (CSS puro)

```css
.bg-art--aurora::before,
.bg-art--aurora::after {
  content: "";
  position: absolute;
  inset: -25%;
  background:
    radial-gradient(45% 35% at 30% 35%, color-mix(in oklab, var(--accent) 42%, transparent), transparent 70%),
    radial-gradient(40% 30% at 70% 60%, color-mix(in oklab, var(--support) 55%, transparent), transparent 70%);
  opacity: .55;
  animation: aurora 26s var(--ease-in-out) infinite alternate;
  will-change: transform;
}
@keyframes aurora {
  from { transform: translate3d(-4%, -2%, 0) scale(1); }
  to   { transform: translate3d(4%, 3%, 0) scale(1.08); }
}
```

### Mesh (transform, não background-position)

```css
.bg-art--mesh::before {
  content: "";
  position: absolute;
  inset: -15%;
  background:
    radial-gradient(38% 42% at 18% 22%, color-mix(in oklab, var(--accent) 30%, transparent), transparent 72%),
    radial-gradient(42% 38% at 82% 18%, color-mix(in oklab, var(--support) 40%, transparent), transparent 72%),
    radial-gradient(40% 44% at 70% 78%, color-mix(in oklab, var(--accent) 20%, transparent), transparent 72%),
    radial-gradient(45% 40% at 30% 80%, color-mix(in oklab, var(--support) 30%, transparent), transparent 72%);
  animation: mesh 32s ease-in-out infinite alternate;
}
@keyframes mesh {
  from { transform: translate3d(-3%, -2%, 0) scale(1.02) rotate(-1deg); }
  to   { transform: translate3d(3%, 2%, 0) scale(1.08) rotate(1deg); }
}
```

### Holofote (ponteiro)

```css
.bg-art--spotlight::before {
  content: "";
  position: absolute;
  inset: 0;
  background: radial-gradient(600px circle at var(--spot-x, 50%) var(--spot-y, 30%),
    color-mix(in oklab, var(--accent) 26%, transparent), transparent 65%);
}
```

```js
const spot = document.querySelector(".bg-art--spotlight");
if (spot && !reducedMotion && matchMedia("(pointer: fine)").matches) {
  let raf = 0, x = 50, y = 30;
  const paint = () => {
    spot.style.setProperty("--spot-x", x + "%");
    spot.style.setProperty("--spot-y", y + "%");
    raf = 0;
  };
  addEventListener("pointermove", (event) => {
    x = (event.clientX / innerWidth) * 100;
    y = (event.clientY / innerHeight) * 100;
    if (!raf) raf = requestAnimationFrame(paint);
  }, { passive: true });
}
```

### Partículas (canvas com limites)

- Máximo 70 partículas, DPR limitado a 1.5.
- Pausa quando `document.hidden`.
- Não carrega se `prefers-reduced-motion` ou `prefers-reduced-data`.
- O gradiente estático fica atrás; o canvas é um enhancement.
- Sem biblioteca, sem WebGL.

### Tipo cinético

```css
.bg-art__marquee {
  display: flex;
  gap: 3rem;
  inline-size: max-content;
  font-family: var(--font-display);
  font-size: clamp(4rem, 14vw, 14rem);
  line-height: .85;
  color: transparent;
  -webkit-text-stroke: 1px color-mix(in oklab, var(--text) 18%, transparent);
  animation: marquee 40s linear infinite;
}
@keyframes marquee { to { transform: translate3d(-50%, 0, 0); } }
```

## Regras de acessibilidade e performance

1. **Uma superfície animada.** Se o fundo anima, o resto da página usa no máximo reveals curtos.
2. **`prefers-reduced-motion`:** desligue animações do fundo; mantenha o gradiente/estático.
3. **`prefers-reduced-data`:** esconda canvas, vídeo e camadas pesadas.
4. **Contraste:** teste o texto sobre o ponto mais claro e o mais escuro do fundo. Se oscilar, coloque o texto em painel.
5. **Mobile:** remova uma ou duas camadas e reduza a duração; não anime canvas em telas pequenas.
6. **Sem layout shift:** o fundo é `position: fixed`/`absolute`, `pointer-events: none`, `aria-hidden="true"`.
7. **Sem sequestrar a rolagem:** fundo não reage ao scroll além de parallax leve (≤ 60 px).
8. **Medir:** o fundo deve caber em ≤ 6 KB de CSS e ≤ 4 KB de JS; canvas não conta imagem.

## Anti-padrões

- Gradiente arco-íris em todas as seções.
- `filter: blur(100px)` em elementos grandes (custo alto).
- `background-position` animado em várias superfícies ao mesmo tempo.
- Canvas sem fallback e sem pausa.
- Texto branco sobre aurora clara.
- Fundo animado em tier 0.
- O mesmo fundo em todos os projetos da agência.
