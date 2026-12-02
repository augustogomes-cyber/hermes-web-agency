# Performance e economia de dados

Um site bonito que baixa 8 MB no celular de alguém em 4G não é bonito: é caro. Performance é parte do design e do respeito pelo visitante.

## 1. Metas

| Métrica | Meta mobile | Como medir |
|---|---|---|
| **LCP** (maior elemento) | < 2,5 s | Lighthouse, PageSpeed, DevTools |
| **CLS** (layout shift) | < 0,1 | Lighthouse, DevTools |
| **INP** (interação) | < 200 ms | Lighthouse, DevTools |
| **TBT** | < 200 ms | Lighthouse |
| **Peso da primeira carga** | conforme budget | DevTools → Network |
| **Requisições** | conforme budget | DevTools → Network |

## 2. Orçamentos por tier de dados

| Budget | Total (raw) | JS | CSS | Imagens | Requisições | Quando usar |
|---|---|---|---|---|---|---|
| **Leve** | ≤ 700 KB | ≤ 60 KB | ≤ 60 KB | ≤ 500 KB | ≤ 12 | 3G, público amplo, minimal, institucional |
| **Padrão** | ≤ 1,8 MB | ≤ 150 KB | ≤ 120 KB | ≤ 1,4 MB | ≤ 25 | maioria dos sites |
| **Rico** | ≤ 4 MB | ≤ 400 KB | ≤ 200 KB | ≤ 3,2 MB | ≤ 40 | campanha, portfólio visual, tier 3 |

`raw` = soma dos arquivos no disco. Com gzip/brotli, texto costuma cair 60–80%; imagens já devem estar comprimidas. O `audit_site.py --budget` usa esses limites.

**Regra:** o hero não pode consumir mais que 40% do budget de imagens.

## 3. Fontes

- **Prefira a fonte do sistema** para o corpo quando a marca não exige outra: zero requisição, zero CLS.
- No máximo **2 famílias** e **3–4 pesos**.
- Prefira **variable fonts** para reduzir arquivos.
- Use `font-display: swap` (ou `optional` para evitar CLS).
- `preconnect` para `fonts.googleapis.com` e `fonts.gstatic.com` (com `crossorigin`).
- Preload só da fonte do LCP; não preload de todas.
- Se a fonte for pesada, considere **self-host** com subset `woff2`.
- Google Fonts aceita `text=` para subconjuntos pequenos (títulos).
- `size-adjust` / `ascent-override` em `@font-face` reduzem o salto do fallback.

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap" rel="stylesheet">
```

```css
@font-face {
  font-family: "Marca";
  src: url("./assets/marca.woff2") format("woff2");
  font-display: swap;
  size-adjust: 102%;
}
```

**Evite:** 5 pesos da mesma família, fonte display gigante para um título curto, `@import` no CSS.

## 4. Imagens

- **Formato:** AVIF > WebP > JPEG. PNG só para transparência real; SVG para ícones e logos.
- **Responsivo:** `<picture>` + `srcset` + `sizes`.
- **Dimensões:** sempre `width` e `height` (ou `aspect-ratio`) para evitar CLS.
- **Lazy:** `loading="lazy"` e `decoding="async"` fora do hero.
- **LCP:** a imagem do hero leva `fetchpriority="high"` e **não** leva `loading="lazy"`.
- **Compressão:** hero ≤ 200 KB; imagem de seção ≤ 120 KB; miniatura ≤ 40 KB.
- **Nunca** suba PNG de 3 MB direto do celular.
- **`content-visibility: auto`** em seções abaixo da dobra ajuda o navegador a adiar renderização.

```html
<picture>
  <source type="image/avif" srcset="./assets/hero-800.avif 800w, ./assets/hero-1600.avif 1600w" sizes="100vw">
  <source type="image/webp" srcset="./assets/hero-800.webp 800w, ./assets/hero-1600.webp 1600w" sizes="100vw">
  <img src="./assets/hero-1200.jpg" width="1200" height="800" alt="..." fetchpriority="high" decoding="async">
</picture>
```

Ferramentas gratuitas: Squoosh, `cwebp`, `avifenc`, ImageOptim, `sharp` (Node), Pillow (Python). O `screenshot.py` não comprime; a compressão é etapa do dev.

## 5. Vídeo

- **Nunca** autoplay de vídeo pesado no hero sem necessidade.
- Se usar: `muted`, `playsinline`, `preload="none"`, `poster`, sem som, com controle de pausa.
- Vídeo de fundo ≤ 3 MB e ≤ 10 s; ofereça versão estática.
- Carregue o vídeo só após interação ou quando entrar na viewport.
- `prefers-reduced-data` → poster, sem vídeo.
- Legenda queimada ou `<track>` para acessibilidade.

```html
<video controls preload="none" poster="./assets/poster.webp" width="1280" height="720">
  <source src="./assets/video.webm" type="video/webm">
  <source src="./assets/video.mp4" type="video/mp4">
</video>
```

## 6. JavaScript

- **Sem framework** para site estático. HTML/CSS/JS puro resolve.
- `defer` ou `type="module"` para scripts; nada de script bloqueante no `<head>`.
- Uma lib no máximo; carregue via `import()` depois do LCP.
- Event delegation em vez de um listener por item.
- Listeners de scroll com `{ passive: true }`.
- `requestIdleCallback` para trabalho não crítico.
- Sem polyfill para navegador moderno.
- Sem `console.log` de debug.
- Cuidado com widgets de terceiros: chat, mapa, analytics, pixel. Cada um custa.

```js
const btn = document.querySelector("[data-menu]");
btn?.addEventListener("click", () => {
  document.body.classList.toggle("menu-aberto");
});
```

## 7. CSS

- Sem Bootstrap/Tailwind CDN em produção; escreva o CSS que precisa.
- `@layer` para organizar; sem `@import` (bloqueia).
- CSS crítico inline só se necessário; para site pequeno, um arquivo externo cacheável é melhor.
- `content-visibility: auto` em seções longas.
- `contain: layout paint` em componentes isolados.
- Evite seletores caros e `!important` em cascata.
- Minifique na publicação (o GitHub Pages não minifica).

## 8. Economia de dados

Implemente:

```css
@media (prefers-reduced-data: reduce) {
  .hero-video, .parallax, .heavy-texture { display: none !important; }
  .hero { background-image: none; }
}
```

```js
const saveData = navigator.connection?.saveData === true
  || matchMedia("(prefers-reduced-data: reduce)").matches;
if (saveData) {
  document.documentElement.dataset.data = "economia";
  // não carregue lib de animação, vídeo ou WebGL
}
```

Boas práticas:

- Poster em vez de vídeo.
- Imagem em `srcset` menor.
- Fonte do sistema.
- Sem lib de animação.
- Analytics leve (GoatCounter ~3 KB).
- Mapa só com clique.
- Nenhum autoplay.

## 9. Terceiros

| Terceiro | Custo típico | Alternativa |
|---|---|---|
| jQuery | 30 KB | JS puro |
| Bootstrap CSS | 25 KB | CSS próprio |
| Font Awesome | 70 KB+ | SVG inline/Lucide |
| Google Fonts (2 famílias) | 30–80 KB | sistema ou subset |
| Chat widget | 100–500 KB | link WhatsApp |
| Mapa embed | 300 KB+ | link + mapa sob clique |
| Analytics pesado | 30–100 KB | GoatCounter/Umami |

Cada terceiro é uma dependência, um risco de privacidade e um custo de dados. Justifique.

## 10. Como medir

### Lighthouse (CLI ou DevTools)

```bash
lighthouse "https://exemplo.com" --preset=desktop --output=json --output-path=./lh.json
lighthouse "https://exemplo.com" --form-factor=mobile --throttling-method=simulate --output=json
```

### DevTools

1. Network → Disable cache, throttling "Fast 4G".
2. Recarregue e veja **transferred** e **requests**.
3. Performance → 4× CPU slowdown → grave o scroll.
4. Coverage → veja CSS/JS não usados.
5. Lighthouse → mobile.

### O que olhar primeiro

1. Maior arquivo transferido (quase sempre imagem ou vídeo).
2. JS bloqueante.
3. Fontes.
4. Terceiros.
5. CSS não usado.

Corrija o topo da lista; não micro-otimize o que não pesa.

## 11. Checklist

- [ ] Budget definido no `design.md` e conferido no `audit_site.py --budget`.
- [ ] LCP < 2,5 s no mobile.
- [ ] CLS < 0,1; toda mídia com dimensões.
- [ ] INP < 200 ms.
- [ ] Hero ≤ 200 KB e com `fetchpriority="high"`.
- [ ] Imagens em AVIF/WebP com `srcset`.
- [ ] `loading="lazy"` fora do hero.
- [ ] Fontes com `swap`, no máximo 2 famílias.
- [ ] JS com `defer`/`module` e sem lib desnecessária.
- [ ] Sem `@import` no CSS.
- [ ] `prefers-reduced-data` e `Save-Data`.
- [ ] Sem autoplay de vídeo com som.
- [ ] Sem terceiro sem justificativa.
- [ ] Console sem erros.
- [ ] Testado em 4G e CPU 4×.

## 12. Anti-padrões

- Hero com vídeo de 10 MB.
- PNG de 4 MB.
- 6 pesos de fonte.
- 4 bibliotecas de animação.
- Mapa embed no topo.
- Chat widget que carrega antes do conteúdo.
- "Depois eu otimizo".
- Medir só no desktop com fibra.
- Achar que Lighthouse 100 no desktop significa mobile rápido.
