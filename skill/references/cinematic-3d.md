# Modo Cinematic 3D / scroll-driven

> Adaptação gratuita da lógica de "3D websites with Claude and Scrolltide" para a stack da agência: **HTML/CSS/JS puro, Three.js via CDN quando necessário, scroll nativo e GitHub Pages**. Sem Next.js, Tailwind, Framer Motion, Node, npm ou Vercel.

O vídeo não ensina um efeito mágico. Ensina um **processo**: partir de um prompt de design muito detalhado, definir um momento de scroll inesquecível, montar uma fundação e iterar em linguagem natural até a cena parecer cinematográfica. É esse processo que entra nos bots.

## 1. O que fica e o que muda

| No vídeo (Scrolltide + Claude Code) | Na nossa stack |
|---|---|
| Next.js + React | HTML semântico + CSS + JS puro |
| Tailwind CSS | CSS em camadas com tokens |
| Framer Motion / GSAP | CSS scroll-driven, `IntersectionObserver`, rAF e no máximo uma lib |
| Three.js / WebGL | Three.js por CDN ou CSS 3D, só quando o conceito exigir |
| Vercel | GitHub Pages |
| Prompt de template pago | Prompt próprio, gratuito, escrito no `prompt-3d.md` |
| Iteração no editor | Iteração por arquivo + checkpoints de scroll no Chrome |
| Build/deploy automático | `publish_pages.py` com verificação de commit e HTTP 200 |

**O que mantemos:** o "scroll moment", o storyboard, o prompt detalhado, a fundação estática, a iteração em uma variável por vez e o acabamento cinematográfico.

**O que descartamos:** dependência de framework, build, hospedagem paga, template copiado e efeito sem narrativa.

## 2. O "scroll moment"

O site inteiro gira em torno de **uma transformação** que só acontece com a rolagem. Não é "várias animações"; é uma cena com começo, meio e fim.

Fórmula em uma frase:

> "Quando o visitante rola, **[elemento]** **[transformação]**, revelando **[mensagem]**."

Exemplos:

| Conceito | Scroll moment | Mensagem |
|---|---|---|
| Estúdio de experiências | Um cubo de partículas se abre em portal e a câmera atravessa | "Entramos no seu produto" |
| Marca de café | Grãos giram e viram uma xícara em wireframe | "Do grão à xícara" |
| Arquitetura | Planta 2D se ergue em volumes 3D | "Do desenho ao espaço" |
| Curso/ebook | Páginas viram degraus de uma escada | "Cada capítulo te leva mais alto" |
| SaaS | Dashboard plano se dobra em camadas 3D | "Profundidade sem complexidade" |
| Turismo | Mapa se transforma em paisagem em camadas | "O destino é a experiência" |

Regras:

- **Uma cena principal por página.** No máximo duas se o projeto for curto.
- **A cena serve à oferta.** Se o produto não tem relação com 3D, o momento pode ser tipográfico ou fotográfico.
- **Texto legível em qualquer ponto.** A cena nunca cobre a copy; ela acompanha.
- **Funciona sem movimento.** Sem JS/WebGL, o visitante vê um pôster estático e todo o conteúdo.
- **Duração:** 2–4 alturas de viewport. Mais que isso vira sequestro de rolagem.
- **Sem scroll hijack.** O scroll é nativo; a cena reage a ele.

## 3. Storyboard antes de código

Preencha `templates/storyboard.md` antes de pedir qualquer implementação. O storyboard é a diferença entre "site com 3D" e "site com uma ideia".

Estrutura mínima de 5 cenas:

| Faixa | Cena | Trabalho |
|---|---|---|
| 0–15% | Hero | Promessa, CTA e primeiro vislumbre da cena |
| 15–35% | Tensão | O problema/oportunidade; a cena começa a se mover |
| 35–60% | Transformação | O scroll moment; a cena muda de estado |
| 60–85% | Prova | O que sustenta a promessa (processo, números reais, bastidor) |
| 85–100% | CTA | A cena se resolve; próximo passo claro |

Para cada cena, registre: **progresso de scroll, o que a câmera/objeto faz, o que a copy diz, o fallback estático e o checkpoint de QA**.

O storyboard também define o que **não** acontece: sem partículas em todo lugar, sem texto girando, sem vídeo com som.

## 4. Prompt detalhado (estilo Scrolltide)

O prompt de uma linha gera site genérico. O prompt que funciona tem 8 blocos:

1. **Papel e objetivo** — "Você é um diretor de arte e engenheiro front-end..."
2. **Produto e público** — o que vende, para quem, qual emoção.
3. **Direção de arte** — paleta, tipografia, luz, textura, referências de princípios (não de assets).
4. **Scroll moment** — a frase da transformação e em que faixa acontece.
5. **Storyboard** — as 5 cenas com copy e comportamento.
6. **Restrições técnicas** — HTML/CSS/JS puro, sem build, Three.js CDN opcional, GitHub Pages, budget.
7. **Acessibilidade e fallbacks** — reduced motion/data, sem JS, mobile, contraste.
8. **Critérios de aceite** — o que o QA vai medir.

Use `templates/prompt-3d.md`. O prompt deve caber em 1–2 páginas e ser específico o suficiente para o dev não inventar identidade.

**Regra de ouro:** peça a fundação estática primeiro; a cena 3D entra depois. Assim o site nunca depende de WebGL para existir.

## 5. Receitas gratuitas

### 5.1 CSS 3D — portal, corredor ou camadas

**Quando:** o conceito é geométrico, tipográfico ou de profundidade; o budget é padrão; não há necessidade de iluminação real.

**Custo:** 0 KB de lib, 2–8 KB de JS, GPU leve.

```css
.scene { perspective: 1000px; }
.tunnel { transform-style: preserve-3d; }
.ring {
  position: absolute; inset: 0;
  border: 1px solid var(--accent);
  transform: rotateX(70deg) translateZ(calc(var(--i) * -120px));
}
```

O progresso do scroll vira uma custom property (`--p`) e as camadas usam `translateZ`, `rotateY` e `scale`. É a receita mais barata e a que menos quebra.

**Cuidado:** `preserve-3d` + `overflow: hidden` em ancestrais cancela a perspectiva. Teste no Chrome e no Safari.

### 5.2 Three.js procedural — objeto ou campo de partículas

**Quando:** o conceito pede volume, luz, câmera atravessando ou partículas.

**Custo:** Three.js core ~150 KB gzip + 8–30 KB de cena; budget rico.

```js
import * as THREE from "three";

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 100);
const renderer = new THREE.WebGLRenderer({ antialias: false, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
renderer.setSize(innerWidth, innerHeight);

const geo = new THREE.IcosahedronGeometry(1.6, 2);
const mat = new THREE.MeshStandardMaterial({ color: 0x0f766e, wireframe: true });
const mesh = new THREE.Mesh(geo, mat);
scene.add(mesh);
scene.add(new THREE.AmbientLight(0xffffff, 1.2));
```

Regras: geometria low-poly, sem texturas externas, sem post-processing, uma cena, uma câmera, um canvas. A animação é dirigida por `scrollProgress` + um idle mínimo; não é um jogo.

### 5.3 Scroll film — camadas com parallax

**Quando:** há fotos/ilustrações boas e o conceito é "atravessar" um lugar.

**Custo:** só imagens (orçamento controlado) + 1–3 KB de JS.

```css
.layer { position: sticky; top: 0; height: 100svh; }
.layer__img { transform: translate3d(0, calc(var(--p) * -12%), 0) scale(1.08); }
```

Três a cinco camadas com velocidades diferentes criam profundidade sem WebGL. No mobile, reduza para duas camadas ou desligue o parallax.

### 5.4 SVG self-drawing / máscara

**Quando:** o conceito é linha, planta, mapa, assinatura ou diagrama.

**Custo:** 0 KB de lib; `stroke-dasharray` + `stroke-dashoffset` ou `clip-path`.

```css
.path { stroke-dasharray: var(--len); stroke-dashoffset: calc(var(--len) * (1 - var(--p))); }
```

Funciona muito bem com `animation-timeline: view()` e tem fallback natural: sem JS, o path aparece completo.

### 5.5 Tipo como arquitetura

**Quando:** a marca é editorial e o 3D seria decoração.

**Custo:** 0 KB de lib; CSS `clip-path`, `mix-blend-mode` e `transform`.

Uma palavra gigante que se abre em camadas ou um título que atravessa a cena pode ser mais memorável que um objeto 3D genérico.

### 5.6 Campo de partículas em Canvas 2D

**Quando:** o efeito é atmosfera, não objeto.

**Custo:** 2–4 KB de JS; ≤ 120 partículas; DPR ≤ 1.5; pausa em `document.hidden`.

Prefira Canvas 2D a WebGL quando não há volume real. É mais leve, mais estável e mais fácil de manter.

## 6. Motor de scroll

O motor é sempre o mesmo, independente da receita:

```html
<section class="scene" id="experiencia" style="--scene-height: 320vh">
  <div class="scene__sticky">
    <canvas class="scene__canvas" aria-hidden="true"></canvas>
    <div class="scene__copy">...</div>
  </div>
</section>
```

```css
.scene { height: var(--scene-height); position: relative; }
.scene__sticky { position: sticky; top: 0; height: 100svh; overflow: clip; }
```

```js
const clamp = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));
const scene = document.querySelector(".scene");
let progress = 0;
let ticking = false;

function measure() {
  const rect = scene.getBoundingClientRect();
  const total = scene.offsetHeight - innerHeight;
  progress = clamp(-rect.top / Math.max(total, 1));
  document.documentElement.style.setProperty("--p", progress.toFixed(4));
  ticking = false;
}

addEventListener("scroll", () => {
  if (!ticking) { ticking = true; requestAnimationFrame(measure); }
}, { passive: true });
```

Regras:

- **Nunca** `scroll-behavior: smooth` forçado nem `wheel`/`touchmove` interceptado.
- Anime só `transform`, `opacity`, `filter` e `clip-path`.
- Use `100svh`, não `100vh`, para o mobile não pular com a barra do navegador.
- `requestAnimationFrame` para o loop; `IntersectionObserver` para pausar fora da tela.
- Se usar CSS scroll-driven, ofereça fallback:
  ```css
  @supports (animation-timeline: scroll()) {
    .ring { animation: tunnel linear both; animation-timeline: scroll(root); }
  }
  ```
- O progresso também pode ser calculado por `animation-timeline` no CSS; o JS só entra para Three.js ou para publicar `--p`.

## 7. Three.js sem build (CDN)

Use import map e versão pinada:

```html
<script type="importmap">
  { "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js" } }
</script>
<script type="module">
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const saveData = navigator.connection?.saveData === true;
  if (!reduced && !saveData && document.querySelector("canvas")) {
    const THREE = await import("three");
    // cena
  }
</script>
```

Checklist Three.js:

- [ ] Versão pinada (nunca `@latest`).
- [ ] Só o core; sem `examples/`, loaders ou post-processing.
- [ ] `setPixelRatio(Math.min(devicePixelRatio, 1.5))`.
- [ ] `antialias: false` no mobile.
- [ ] Renderiza só quando a cena está visível e o progresso mudou.
- [ ] Pausa em `document.hidden` e em `IntersectionObserver`.
- [ ] `renderer.dispose()` e remoção de listeners no unload (quando houver navegação).
- [ ] Fallback CSS/pôster se WebGL falhar (`try/catch` no `WebGLRenderer`).
- [ ] Sem textura externa; cor, vertex color, wireframe e luz bastam.
- [ ] ≤ 50 mil triângulos e ≤ 2 mil partículas no mobile.

## 8. Performance e budget

| Receita | JS extra | Peso típico | Budget mínimo |
|---|---|---|---|
| CSS 3D | 2–8 KB | 10–40 KB | padrão |
| SVG draw | 0–2 KB | 5–20 KB | leve/padrão |
| Canvas 2D | 2–5 KB | 10–30 KB | padrão |
| Scroll film | 1–3 KB | imagens | padrão/rico |
| Three.js | 150–190 KB gzip | 200–400 KB | rico |

Regras de performance:

- O **LCP é texto ou imagem do hero**, nunca o canvas. A cena entra depois.
- Um canvas, uma cena, no máximo 2 seções pinadas.
- 60 fps é a meta; se cair para menos de 40 no mobile, simplifique a geometria ou desligue o 3D.
- Teste com 4× CPU throttle e 4G.
- Não use `will-change` permanente; aplique durante a cena e remova.
- Não carregue Three.js se `prefers-reduced-data` ou `Save-Data`.
- Se o peso passar do budget, prefira CSS 3D ou SVG.

## 9. Checkpoints de QA

O QA não olha "se está bonito" só no topo. Ele captura a cena em **0%, 25%, 50%, 75% e 100%** do scroll, em mobile (390 px) e desktop (1280 px).

```bash
python <skill>/scripts/scroll_checkpoints.py "<site>/index.html" \
  --widths 390 1280 --steps 0 25 50 75 100 --out qa-scroll
```

O script reporta:

- altura de scroll e se a página realmente rola;
- `scrollY` em cada checkpoint;
- overflow horizontal;
- erros de console e exceções;
- FPS aproximado;
- presença de canvas/WebGL;
- capturas `scroll-<largura>-<step>.png`.

Além do script, confira:

- [ ] Em 0%, o hero está legível e o CTA visível.
- [ ] Em 25–75%, o texto não fica sobre a parte mais clara da cena.
- [ ] Em 50%, o scroll moment é reconhecível em 3 segundos.
- [ ] Em 100%, a cena resolve e o CTA final aparece.
- [ ] Sem corte, sobreposição ou rolagem horizontal em 390 px.
- [ ] Com `prefers-reduced-motion: reduce`, a página continua completa e bonita.
- [ ] Com JS desligado, o conteúdo e o CTA continuam acessíveis.
- [ ] Console limpo; sem erro de WebGL; sem request 404.
- [ ] Peso e FPS dentro do budget.

## 10. Loop de iteração

1. **Fundação estática.** HTML/CSS com copy real, hero, seções e CTA. Sem 3D. Já deve parecer um site.
2. **Motor de scroll.** `sticky` + progresso + `--p`. Nada visual ainda.
3. **Cena.** Implemente a receita escolhida com um estado por checkpoint.
4. **Acabamento.** Ajuste câmera, luz, easing, contraste e transições de texto.
5. **Iteração cirúrgica.** Uma variável por vez: "aproxime a câmera 20% no checkpoint 50, mantenha o resto".
6. **QA em checkpoint.** Rode o script, compare os frames, corrija o que quebrou.
7. **Publicação.** Só depois de QA aprovado e budget medido.

Não peça "deixe mais bonito". Peça "no checkpoint 50%, o objeto está pequeno; aumente 30% e mantenha a câmera". Iteração boa é mensurável.

## 11. Anti-padrões

- Sequestrar a rolagem (`wheel`, `touchmove`, Lenis sem opção de desligar).
- Dez seções pinadas porque "fica imersivo".
- 3D decorativo que não comunica nada.
- Textura 4K, HDRI, post-processing e sombra dinâmica em site institucional.
- Texto sobre a parte mais clara do gradiente sem painel/contraste.
- Vídeo de fundo com autoplay e som.
- Cena que só existe no desktop; mobile recebe um corte ruim.
- Sem fallback: sem JS, a página fica em branco.
- Copiar a cena de um site admirado sem entender o porquê.
- Medir performance só no topo da página.

## 12. Checklist rápido

- [ ] Scroll moment em uma frase.
- [ ] Storyboard de 5 cenas com fallback e checkpoint.
- [ ] Prompt detalhado em `prompt-3d.md`.
- [ ] Fundação estática funciona sem JS.
- [ ] Uma cena, um canvas, no máximo duas seções pinadas.
- [ ] `prefers-reduced-motion` e `prefers-reduced-data` implementados.
- [ ] Checkpoints 0/25/50/75/100 em 390 e 1280 capturados e analisados.
- [ ] Console limpo, sem overflow horizontal.
- [ ] Budget medido; LCP fora do canvas.
- [ ] Publicado no GitHub Pages com HTTP 200.
