# {{PROJECT_NAME}}

Site estático criado pela Hermes Web Agency.

## Como ver

Abra `index.html` no navegador ou rode um servidor local:

```bash
python -m http.server 8000
```

Acesse `http://localhost:8000/`.

## Estrutura

- `index.html` — conteúdo e metadados
- `styles.css` — tokens, layout, componentes e movimento
- `script.js` — reveal, progresso de rolagem e botão magnético
- `assets/` — favicon e imagem de compartilhamento
- `.nojekyll` — necessário para o GitHub Pages

## Personalizar

1. Troque o nome, os textos e os links de contato no `index.html`.
2. Ajuste as cores em `:root` no `styles.css` (tokens `--accent`, `--coral`, `--bg`).
3. Troque as fontes no `<link>` do Google Fonts e em `--font-display` / `--font-sans`.
4. Substitua `assets/og.svg` por uma imagem 1200×630 (PNG/JPG) quando possível.
5. Rode a auditoria e as capturas antes de publicar.

## Verificar

```bash
python ../skill/scripts/audit_site.py .
python ../skill/scripts/screenshot.py index.html --widths 375 768 1280 --both
```

## Publicar

```bash
python ../skill/scripts/publish_pages.py --site . --repo {{PROJECT_SLUG}}
```

O script cria o repositório público, faz push e ativa o GitHub Pages.
