# Checklist de QA para sites

Use antes de publicar. Marque **P0** (bloqueia entrega), **P1** (corrige antes se possível) e **P2** (melhoria).

## 1. Conteúdo

- [ ] Não há "Lorem ipsum", "Texto de exemplo" ou placeholder.
- [ ] Títulos e textos falam do cliente, não de forma genérica.
- [ ] Nomes, números, datas, preços e links estão corretos.
- [ ] Um CTA principal por tela; o mesmo verbo em todos.
- [ ] Provas reais (depoimento, logo, case, métrica) quando aplicável.
- [ ] Ortografia e gramática em pt-BR revisadas.
- [ ] Tom de voz consistente.

## 2. Visual

- [ ] Conceito identificável em 3 segundos.
- [ ] Hierarquia clara: H1 > subtítulo > CTA.
- [ ] Paleta com no máximo 5 cores + acento.
- [ ] Tipografia com no máximo 2 famílias.
- [ ] Espaçamento consistente entre seções.
- [ ] Imagens tratadas (mesma temperatura/contraste).
- [ ] Ícones do mesmo conjunto.
- [ ] Nada cortado, sobreposto ou desalinhado.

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
- [ ] Zoom 200% sem perda de conteúdo.
- [ ] Skip link para o conteúdo.
- [ ] Vídeo/áudio com controles e sem autoplay com som.

## 5. Performance

- [ ] LCP < 2,5 s no mobile.
- [ ] CLS < 0,1 (width/height ou aspect-ratio em mídia).
- [ ] INP < 200 ms.
- [ ] Imagens em WebP/AVIF, comprimidas, `srcset`.
- [ ] Hero sem imagem gigante; considere SVG/gradiente.
- [ ] Fontes com `font-display: swap`; no máximo 2 famílias.
- [ ] JS mínimo; sem biblioteca para o que CSS resolve.
- [ ] Sem console errors.
- [ ] Lighthouse mobile: Performance ≥ 90 (ou justificar).

## 6. SEO e metadados

- [ ] `<title>` único e descritivo (50–60 caracteres).
- [ ] `meta description` (140–160 caracteres).
- [ ] Open Graph (`og:title`, `og:description`, `og:image`, `og:url`).
- [ ] Twitter Card.
- [ ] `canonical`.
- [ ] `favicon` e `apple-touch-icon`.
- [ ] `robots.txt` e `sitemap.xml` quando fizer sentido.
- [ ] JSON-LD (`Organization`, `LocalBusiness`, `Product` etc.) quando aplicável.
- [ ] URLs amigáveis e sem `index.html` desnecessário.

## 7. Links e formulários

- [ ] Todos os links internos abrem a página certa.
- [ ] Links externos abrem em nova aba com `rel="noopener noreferrer"` quando necessário.
- [ ] Nenhum link `href="#"` sem ação.
- [ ] Formulário com ação real (Formspree/Web3Forms) ou aviso claro.
- [ ] Estado de sucesso e erro visível e acessível.
- [ ] `404.html` personalizado.

## 8. Técnico

- [ ] HTML válido (sem tags abertas).
- [ ] CSS sem erros no console.
- [ ] JS sem erros no console.
- [ ] Sem `console.log` de debug.
- [ ] Sem dependências quebradas/CDN fora do ar.
- [ ] `.nojekyll` presente.
- [ ] Caminhos relativos (`./`).
- [ ] `robots`/`noindex` correto se for staging.

## 9. Conteúdo legal

- [ ] Política de privacidade se coleta dados.
- [ ] Aviso de cookies se usa cookies não essenciais.
- [ ] Termos de uso se vende algo.
- [ ] Créditos de fontes/imagens quando a licença exige.
- [ ] CNPJ/endereço/contato se o negócio exige.

## 10. Publicação

- [ ] Repositório público.
- [ ] Branch `main`, pasta `/`.
- [ ] Pages ativado.
- [ ] URL responde HTTP 200.
- [ ] CSS, JS e imagens carregam na URL publicada.
- [ ] Teste em janela anônima (sem cache).
- [ ] `publish.json` atualizado.
- [ ] Link enviado ao usuário com instruções.

## Veredito

- **Aprovado:** nenhum P0/P1 aberto.
- **Aprovado com ressalvas:** só P2 aberto, listado no relatório.
- **Reprovado:** qualquer P0 ou P1; devolver ao responsável com evidência (print, URL, seletor, passos).
