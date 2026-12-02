# {{PROJECT_NAME}} — site

Este é o site do projeto **{{PROJECT_NAME}}**, criado com a skill `web-agency`.

## O que tem aqui

```
index.html      # página principal (HTML semântico + SEO)
styles.css      # tokens, layout, componentes e movimento por tier
script.js       # menu, reveal e progresso (tier-aware)
404.html        # página de erro (noindex)
assets/         # favicon, OG image e imagens do projeto
.nojekyll       # desliga o Jekyll no GitHub Pages
```

## Antes de publicar

1. Substitua os textos entre `[colchetes]` pela copy real de `copy.md`.
2. Rode a auditoria:

```bash
python <skill>/scripts/audit_site.py . --keyword "termo principal" --budget padrao --motion 1
```

3. Capture as telas:

```bash
python <skill>/scripts/screenshot.py index.html --widths 375 768 1280 --both
```

4. Publique:

```bash
python <skill>/scripts/publish_pages.py --site . --repo <nome-do-repo>
```

## Identidade

Os tokens de cor, tipografia, raio e movimento ficam no bloco `@tokens` de `styles.css`. As fontes ficam no bloco `@fonts` de `index.html`. A direção completa está em `../design-direction.md`.

**Não volte ao visual padrão do starter.** Se mudar a direção, registre o motivo em `../design.md`.

## Movimento

O tier está em `<html data-motion="...">`:

- `0` — sem animação de entrada; só foco e hover.
- `1` — fade/translate curto com IntersectionObserver.
- `2` — reveal + barra de progresso + uma microinteração.
- `3` — ambientação e espaço para uma cena mais elaborada.

`prefers-reduced-motion` e `prefers-reduced-data` são respeitados no CSS e no JS.

## Links

- Site: {{SITE_URL}}
- Repositório: {{REPO_URL}}
