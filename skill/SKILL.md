---
name: web-agency
description: Agência de sites completa — briefing, copy, design, front-end, QA e publicação grátis no GitHub Pages.
version: 1.0.0
license: MIT
metadata:
  hermes:
    tags: [web, sites, design, frontend, animacoes, github-pages, agencia]
    related_skills: [css-builder, popular-web-designs, claude-design, github]
---

# Web Agency

Fluxo de uma agência digital real para criar sites bonitos, rápidos e acessíveis e publicá-los de graça no GitHub Pages. Funciona com um agente só (você faz todas as etapas) ou com o time de 6 bots instalado no Hermes.

## When to Use

- O usuário pede um site, landing page, portfólio, página de vendas, site institucional ou redesign.
- O usuário quer publicar um site grátis, com repositório público e link no GitHub Pages.
- O usuário pede para "ficar igual" a um site bonito, com animações ou com cara de agência.
- Não use para aplicativo com login, banco de dados, pagamento ou backend: GitHub Pages é só estático. Nesse caso, explique e proponha outra hospedagem.

## Quick Reference

| Item | Padrão |
|---|---|
| Pasta de trabalho | `%LOCALAPPDATA%\hermes\web-agency\projects\<slug>\` |
| Criar projeto | `python ${HERMES_SKILL_DIR}/scripts/new_site.py --name <slug> --title "<Nome>"` |
| Auditar | `python ${HERMES_SKILL_DIR}/scripts/audit_site.py <pasta-do-site>` |
| Capturas | `python ${HERMES_SKILL_DIR}/scripts/screenshot.py index.html --widths 375 768 1280 --both` |
| Publicar | `python ${HERMES_SKILL_DIR}/scripts/publish_pages.py --site <pasta> --repo <nome>` |
| Stack | HTML + CSS + JavaScript puro, sem build; libs só via CDN quando necessário |
| Animações | CSS scroll-driven + View Transitions; Motion/GSAP/Anime/Lenis/Three via CDN |
| Conteúdo | Português do Brasil, copy específica, sem frase genérica de IA |
| Publicação | Repositório público + GitHub Pages (fonte: branch `main`, pasta `/`) |

## O time (quando os 6 bots estão instalados)

| Bot | Papel | Entrega |
|---|---|---|
| `diretor-projeto` | Diretor de Projeto | `brief.md`, `plano.md`, sitemap, prazos, aprovação final |
| `estrategista-copy` | Estrategista + Copywriter | `copy.md` com posicionamento, SEO e textos por página |
| `designer-ui` | Designer UI/UX + Motion | `design.md` com tokens, layout, componentes e coreografia |
| `dev-frontend` | Desenvolvedor Front-end | site em `site/` (HTML/CSS/JS) |
| `qa-web` | QA + Acessibilidade + Performance | `qa-report.md` com veredito |
| `publicador-pages` | DevOps / Publicação | `publish.json` com repo e URL ao vivo |

Sem os bots, siga o mesmo pipeline sozinho e escreva os arquivos na mesma ordem.

## Pipeline

1. **Briefing (5–10 min).** Descubra em uma rodada: negócio, público, oferta, tom, páginas, referências, cores/fontes da marca, prazo e o que conta como sucesso. Se o usuário não souber, proponha 2–3 direções e peça para escolher. Grave `brief.md`.
2. **Estratégia.** Defina posicionamento em uma frase, promessa principal, provas, objeções, CTA e sitemap. Grave `plano.md`. Aprove com o usuário antes de desenhar.
3. **Copy.** Escreva o texto real de cada seção antes do layout. Título, subtítulo, benefícios, provas, FAQ e CTA. Inclua `title`, `description`, OG e palavras-chave. Grave `copy.md`.
4. **Design.** Escolha um conceito (não um template). Defina paleta em OKLCH, escala tipográfica, espaçamento, grid, componentes e a coreografia de movimento. Grave `design.md` e os tokens.
5. **Build.** Implemente mobile-first, semântico e acessível. Use a skill `css-builder` para a base de CSS e `popular-web-designs` para vocabulário visual. Grave o site em `site/`.
6. **QA.** Rode `audit_site.py`, capture telas em 375/768/1280 nos dois temas, teste teclado, contraste, links e performance. Corrija e repita. Grave `qa-report.md`.
7. **Publicação.** Rode `publish_pages.py`. Confirme o HTTP 200 e o link ao vivo. Grave `publish.json`.
8. **Pós-entrega.** Entregue ao usuário: link, repositório, o que foi verificado, o que não foi, como editar e como republicar.

## Estrutura de um projeto

```
projects/<slug>/
  brief.md          # o pedido, público, oferta, restrições
  plano.md          # posicionamento, sitemap, escopo, critérios de aceite
  copy.md           # texto real de cada seção + SEO
  design.md         # conceito, tokens, componentes, movimento
  site/
    index.html
    styles.css
    script.js
    assets/         # imagens otimizadas, fontes locais, ícones
    .nojekyll       # impede o Jekyll de ignorar arquivos com _
  qa-report.md
  publish.json
```

## Stack 100% grátis

- **Base:** HTML5, CSS moderno (`@layer`, `clamp`, grid, container queries) e JavaScript puro.
- **Animações:** CSS scroll-driven animations, View Transitions API, Motion (MIT), Anime.js (MIT), Lenis (MIT), Three.js (MIT), GSAP (licença padrão sem cobrança).
- **Fontes:** Google Fonts, Fontshare, fontes variáveis; sempre `font-display: swap`.
- **Imagens:** Unsplash, Pexels, Pixabay, Openverse; comprima com Squoosh.
- **Ícones:** Lucide, Phosphor, Heroicons, Tabler (todos livres).
- **Ilustrações:** unDraw, Storyset, Open Peeps, SVGRepo.
- **Cores:** Coolors, Realtime Colors, OKLCH; confira contraste no WebAIM.
- **Publicação:** GitHub Pages (repositório público).
- **Formulário:** Formspree/Web3Forms (free tier) ou `mailto:` como reserva.
- **Analytics:** GoatCounter, Umami ou Cloudflare Web Analytics.
- **Qualidade:** Lighthouse, PageSpeed Insights, WAVE, axe DevTools, Can I Use.

Detalhes e links em `references/free-resources.md`.

## Regras de ouro

- **Um conceito forte vale mais que dez efeitos.** Escolha uma ideia visual e execute com precisão.
- **Conteúdo antes de layout.** Sem copy real, o site vira template vazio.
- **Tipografia e espaço fazem 80% da beleza.** Invista na escala, no ritmo e no respiro.
- **Movimento com propósito.** Anime entrada, foco e feedback; nunca tudo ao mesmo tempo.
- **Acessibilidade não é opcional.** Contraste AA, foco visível, teclado, `alt`, `prefers-reduced-motion`.
- **Performance é design.** Imagem otimizada, fonte com `swap`, JS mínimo, LCP < 2,5 s.
- **Nada de placeholders na entrega.** Nada de "Lorem ipsum", link quebrado ou botão sem ação.
- **Nunca copie assets de outro site.** Inspire-se em princípios; escreva o seu código.

## Pitfalls

- **GitHub Pages ignora pastas com `_`.** Crie `.nojekyll` na raiz publicada.
- **Caminho absoluto quebra em project site.** Use caminhos relativos (`./assets/...`), porque o site fica em `/<repo>/`.
- **SPA sem `404.html`.** Rotas internas dão 404 no Pages; gere um `404.html` ou use e-mail/links reais.
- **Repositório privado não publica Pages no plano free.** O repositório precisa ser público.
- **Deploy não é instantâneo.** O primeiro build leva de segundos a poucos minutos; verifique com `GET /repos/{owner}/{repo}/pages`.
- **Fonte proprietária sem licença.** Use Google Fonts/Fontshare ou hospede a fonte com licença.
- **Animação que ignora `prefers-reduced-motion`.** Sempre ofereça a versão sem movimento.
- **Contraste "bonito" mas ilegível.** Texto normal precisa de 4,5:1; texto grande, 3:1.
- **Excesso de bibliotecas.** Cada CDN é uma dependência; prefira CSS nativo e uma lib no máximo.

## Verification

- [ ] `brief.md`, `plano.md`, `copy.md`, `design.md`, `site/` e `qa-report.md` existem
- [ ] `audit_site.py` sem erros; avisos corrigidos ou justificados
- [ ] Capturas em 375, 768 e 1280 px, claro e escuro, analisadas
- [ ] Teclado: Tab percorre tudo, foco visível, ordem lógica
- [ ] `prefers-reduced-motion` respeitado; sem rolagem horizontal
- [ ] Links internos e externos funcionando; formulário com ação real ou aviso claro
- [ ] `title`, `description`, OG, favicon e `lang="pt-BR"` presentes
- [ ] Lighthouse mobile: Performance e Acessibilidade ≥ 90 (ou justificativa)
- [ ] `publish_pages.py` retornou `pages_url` e a URL respondeu HTTP 200
- [ ] Usuário recebeu link do site, link do repositório e instruções de edição
