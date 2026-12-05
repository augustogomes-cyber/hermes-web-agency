# Checklist de QA para sites

Use antes de publicar. Marque **P0** (bloqueia entrega), **P1** (corrige antes se possível) e **P2** (melhoria).

## 1. Conteúdo

- [ ] Não há "Lorem ipsum", "Texto de exemplo" ou placeholder.
- [ ] Títulos e textos falam do cliente, não de forma genérica.
- [ ] Nomes, números, datas, preços e links estão corretos.
- [ ] Um CTA principal por tela; o mesmo verbo em todos.
- [ ] Provas reais (depoimento, logo, case, métrica) quando aplicável.
- [ ] Nenhuma prova, avaliação ou número inventado.
- [ ] Ortografia e gramática em pt-BR revisadas.
- [ ] Tom de voz consistente.

## 2. Identidade e visual

- [ ] Conceito identificável em 3 segundos.
- [ ] Arquétipo, paleta, tipografia, layout, fundo, composição e assinatura não repetem o último projeto.
- [ ] Pelo menos 4 dos 8 eixos diferem de cada um dos últimos 3 projetos.
- [ ] A composição do hero e dos cards é diferente da do projeto anterior (não é o mesmo esqueleto com outra cor).
- [ ] O fundo combina com o arquétipo e não é o mesmo de todos os sites.
- [ ] A assinatura é uma só (ou `none`) e aparece com moderação.
- [ ] Dá para descrever a identidade em uma frase sem "moderno" ou "clean".
- [ ] Paleta com no máximo 5 cores + acento.
- [ ] Tipografia com no máximo 2 famílias e 3–4 pesos.
- [ ] Um motivo gráfico de assinatura repetido com moderação.
- [ ] Espaçamento consistente entre seções.
- [ ] Imagens tratadas (mesma temperatura/contraste).
- [ ] Ícones do mesmo conjunto; sem emoji na interface.
- [ ] Nada cortado, sobreposto ou desalinhado.
- [ ] Texto sobre fundo animado mantém contraste AA no ponto mais claro e no mais escuro.
- [ ] Dois prints de projetos diferentes lado a lado não parecem a mesma marca.

## 3. Responsivo

Teste em 320, 375, 768, 1024, 1280 e 1440 px.

- [ ] Sem rolagem horizontal.
- [ ] Texto legível sem zoom.
- [ ] Menu funciona no mobile (abre, fecha, acessível).
- [ ] Imagens não estouram.
- [ ] CTAs alcançáveis com o polegar.
- [ ] Tabelas e grids não quebram.
- [ ] `100dvh` em vez de `100vh` em telas cheias.

## 4. Acessibilidade

- [ ] `lang="pt-BR"` no `<html>`.
- [ ] Um `<h1>`; headings em ordem.
- [ ] `alt` descritivo em imagens de conteúdo; `alt=""` em decorativas.
- [ ] Contraste AA (4,5:1 texto; 3:1 grande/componentes) nos dois temas.
- [ ] Foco visível em todos os interativos.
- [ ] Tab percorre na ordem lógica; sem armadilha de foco.
- [ ] Formulários com `<label>`, `autocomplete`, erro claro.
- [ ] Botões com `type` correto e nome acessível.
- [ ] `prefers-reduced-motion` respeitado.
- [ ] `prefers-reduced-data` respeitado quando há vídeo/lib.
- [ ] Fundo decorativo é `aria-hidden="true"` e `pointer-events: none`.
- [ ] Canvas/vídeo do fundo some com `prefers-reduced-motion`/`reduced-data`.
- [ ] Zoom 200% sem perda de conteúdo.
- [ ] Skip link para o conteúdo.
- [ ] Vídeo/áudio com controles e sem autoplay com som.

## 5. Movimento

- [ ] `data-motion` no `<html>` corresponde ao tier aprovado.
- [ ] Tier 0: sem animação de entrada, sem lib.
- [ ] Tier 1: só CSS/IntersectionObserver, sem lib.
- [ ] Tier 2: no máximo 1 lib leve.
- [ ] Tier 3: lib após LCP, fallback estático, reduced-data.
- [ ] Tier 3: `storyboard.md` e `prompt-3d.md` existem e foram seguidos.
- [ ] Fundo compatível com o tier: estático em 0; CSS lento em 1; canvas/vídeo só em 2/3.
- [ ] Uma única superfície animada (fundo + assinatura não competem).
- [ ] Assinatura dentro do tier mínimo (`tilt`/`parallax` só em 2+).
- [ ] `prefers-reduced-motion` desliga entrada, parallax, marquee e fundo.
- [ ] Sem scroll hijack, sem autoplay com som, sem animação de 2 s no hover.
- [ ] 60 fps no celular (ou justificativa).

### 5.1 Tier 3 — Cinematic 3D / scroll-driven

- [ ] Scroll moment definido em uma frase e reconhecível no checkpoint 50% em 3 segundos.
- [ ] Storyboard de 5 cenas com câmera, estados, copy e fallback por checkpoint.
- [ ] Fundação estática completa antes da cena; o site funciona sem JS.
- [ ] Uma cena, um canvas, no máximo duas seções pinadas.
- [ ] Scroll nativo; nenhum listener de `wheel`/`touchmove`; sem Lenis obrigatório.
- [ ] Three.js com versão pinada, só o core, sem textura externa/post-processing; ou CSS 3D/SVG/Canvas 2D.
- [ ] `scroll_checkpoints.py --selector ".cinema" --widths 390 1280` sem issues.
- [ ] Checkpoints 0/25/50/75/100 capturados e analisados; sem corte, sobreposição ou overflow horizontal.
- [ ] Texto legível em todos os checkpoints; véu/painel garante contraste.
- [ ] Console limpo; sem 404 de CDN; sem erro de WebGL.
- [ ] FPS medido; se headless/SwiftShader, registrar que é piso e não GPU real.
- [ ] Sem WebGL: pôster CSS e conteúdo completo.
- [ ] `prefers-reduced-motion`: cena estática, sem canvas/pin, copy em fluxo.
- [ ] `prefers-reduced-data`/Save-Data: sem Three.js/vídeo; pôster.
- [ ] LCP fora do canvas; a cena carrega depois do hero.
- [ ] Peso dentro do budget rico; Three.js core ≤ ~190 KB gzip.

## 6. Performance e dados

- [ ] Budget definido e peso dentro dele.
- [ ] LCP < 2,5 s no mobile.
- [ ] CLS < 0,1 (width/height ou aspect-ratio em mídia).
- [ ] INP < 200 ms.
- [ ] Hero ≤ 200 KB e com `fetchpriority="high"`.
- [ ] Imagens em WebP/AVIF, comprimidas, `srcset`.
- [ ] `loading="lazy"` fora do hero.
- [ ] Fontes com `font-display: swap`; no máximo 2 famílias.
- [ ] JS mínimo; sem biblioteca para o que CSS resolve.
- [ ] Sem `@import` no CSS.
- [ ] Sem autoplay de vídeo com som.
- [ ] Fundo ≤ 6 KB de CSS e ≤ 4 KB de JS; canvas pausa em `document.hidden`.
- [ ] `prefers-reduced-data` / `Save-Data` tratados.
- [ ] Sem console errors.
- [ ] Lighthouse mobile: Performance ≥ 90 (ou justificar).
- [ ] Testado em 4G e CPU 4×.

## 7. SEO e metadados

- [ ] `<title>` único e descritivo (50–60 caracteres), com a principal.
- [ ] `meta description` única (140–160 caracteres).
- [ ] Um `<h1>` com a principal; H2 com dúvidas reais.
- [ ] Principal no primeiro parágrafo, sem stuffing (0,5%–2%).
- [ ] `canonical` absoluto e autorreferente.
- [ ] Open Graph (`og:title`, `og:description`, `og:image`, `og:url`, `og:type`).
- [ ] Twitter Card.
- [ ] `favicon` e `apple-touch-icon`.
- [ ] `robots.txt` com `Allow` e `Sitemap:`.
- [ ] `sitemap.xml` com todas as páginas indexáveis.
- [ ] JSON-LD (`Organization`, `LocalBusiness`, `Service`, `FAQPage` etc.) válido.
- [ ] Sem `aggregateRating` inventado.
- [ ] URLs amigáveis e sem `index.html` desnecessário.
- [ ] Links internos com âncora descritiva.
- [ ] `alt` específico, sem keyword stuffing.
- [ ] SEO local (NAP, cidade, Google Business Profile) quando aplicável.
- [ ] Search Console configurado (se o cliente tiver acesso).

## 8. Links e formulários

- [ ] Todos os links internos abrem a página certa.
- [ ] Links externos abrem em nova aba com `rel="noopener noreferrer"` quando necessário.
- [ ] Nenhum link `href="#"` sem ação.
- [ ] Formulário com ação real (Formspree/Web3Forms) ou aviso claro.
- [ ] Estado de sucesso e erro visível e acessível.
- [ ] `404.html` personalizado.

## 9. Técnico

- [ ] HTML válido (sem tags abertas).
- [ ] CSS sem erros no console.
- [ ] JS sem erros no console.
- [ ] Sem `console.log` de debug.
- [ ] Sem dependências quebradas/CDN fora do ar.
- [ ] `.nojekyll` presente.
- [ ] Caminhos relativos (`./`).
- [ ] `robots`/`noindex` correto se for staging.

## 10. Conteúdo legal

- [ ] Política de privacidade se coleta dados.
- [ ] Aviso de cookies se usa cookies não essenciais.
- [ ] Termos de uso se vende algo.
- [ ] Créditos de fontes/imagens quando a licença exige.
- [ ] CNPJ/endereço/contato se o negócio exige.

## 11. Publicação

- [ ] Repositório público.
- [ ] Branch `main`, pasta `/`.
- [ ] Pages ativado.
- [ ] URL responde HTTP 200.
- [ ] CSS, JS, imagens, fontes, `robots.txt` e `sitemap.xml` carregam na URL publicada.
- [ ] `canonical` e `og:url` apontam para a URL final.
- [ ] Sem `noindex` em produção.
- [ ] Teste em janela anônima (sem cache).
- [ ] `publish.json` atualizado.
- [ ] Link enviado ao usuário com instruções.

## Veredito

- **Aprovado:** nenhum P0/P1 aberto.
- **Aprovado com ressalvas:** só P2 aberto, listado no relatório.
- **Reprovado:** qualquer P0 ou P1; devolver ao responsável com evidência (print, URL, seletor, passos).
