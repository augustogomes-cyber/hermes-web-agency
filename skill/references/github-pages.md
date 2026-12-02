# GitHub Pages: publicação gratuita

## O que é

Hospedagem estática gratuita do GitHub para repositórios públicos. Serve HTML, CSS, JS e assets. Não roda backend, banco, login ou pagamento.

## Limites (conta free)

| Limite | Valor |
|---|---|
| Tamanho do repositório | ~1 GB recomendado |
| Tamanho do site publicado | 1 GB |
| Banda | ~100 GB/mês (soft) |
| Builds | 10/hora (soft) |
| Timeout de deploy | 10 minutos |
| Repositório | precisa ser público |
| Uso comercial transacional | não permitido como loja/SaaS |

Para sites institucionais, portfólios, landing pages e documentação, é adequado. Para e-commerce com pagamento, use outra hospedagem.

## Tipos de site

| Tipo | Repositório | URL |
|---|---|---|
| Usuário/organização | `<owner>.github.io` | `https://<owner>.github.io` |
| Projeto | qualquer nome | `https://<owner>.github.io/<repo>` |

O fluxo deste projeto usa **project site**: cada cliente vira um repositório e o site fica em `https://<owner>.github.io/<repo>/`.

## Publicação manual (interface)

1. Crie o repositório público.
2. Suba `index.html`, `styles.css`, `script.js`, `assets/` e `.nojekyll` na raiz.
3. Vá em **Settings → Pages**.
4. Em **Build and deployment → Source**, escolha **Deploy from a branch**.
5. Branch `main`, pasta `/ (root)`. Salve.
6. Espere o build e acesse a URL.

## Publicação por linha de comando (recomendada)

Com GitHub CLI autenticado (`gh auth login`):

```bash
cd site
git init -b main
git add .
git commit -m "site: primeira versão"
gh repo create <owner>/<repo> --public --source . --remote origin --push
gh api -X POST repos/<owner>/<repo>/pages \
  -f source[branch]=main -f source[path]=/
gh api repos/<owner>/<repo>/pages
```

Ou use o script deste projeto:

```bash
python scripts/publish_pages.py --site ./site --repo meu-site
```

O script:

1. valida a pasta e cria `.nojekyll`;
2. inicializa o git e faz commit;
3. cria o repositório público (se não existir);
4. faz push para `main`;
5. ativa o Pages via API (ou atualiza a fonte, se já existir);
6. espera o build e confirma HTTP 200;
7. grava `publish.json` com `repo_url`, `pages_url` e status.

## Publicação por API (sem gh)

```bash
curl -X POST https://api.github.com/user/repos \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -d '{"name":"meu-site","private":false,"auto_init":false}'

curl -X POST https://api.github.com/repos/<owner>/<repo>/pages \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -d '{"source":{"branch":"main","path":"/"}}'
```

Escopos do token: `repo` (classic) ou `Contents: read/write` + `Pages: read/write` + `Administration: read/write` (fine-grained).

## GitHub Actions (quando há build)

Se o site usa Vite, Astro, Next export etc., gere o build e publique o artefato:

```yaml
name: Deploy Pages
on:
  push:
    branches: [main]
permissions:
  contents: read
  pages: write
  id-token: write
jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
      - run: npm ci && npm run build
      - uses: actions/upload-pages-artifact@v3
        with:
          path: dist
      - id: deployment
        uses: actions/deploy-pages@v4
```

Para HTML/CSS/JS puro, **não precisa de Actions**: branch + pasta `/` é mais simples e rápido.

## `.nojekyll`

O Jekyll ignora arquivos e pastas que começam com `_` ou `.`. Se o site usa `_next`, `_astro` ou nomes assim, crie um arquivo vazio `.nojekyll` na raiz publicada. O script já faz isso.

## Caminhos relativos

O site de projeto fica em `https://<owner>.github.io/<repo>/`. Caminhos absolutos como `/styles.css` apontam para a raiz do domínio e quebram. Use:

```html
<link rel="stylesheet" href="./styles.css">
<img src="./assets/foto.webp" alt="...">
<a href="./sobre.html">Sobre</a>
```

## SPA e rotas

GitHub Pages não reescreve rotas. Para SPA:

- Gere `404.html` igual ao `index.html` (fallback).
- Ou use hash routing (`/#/sobre`).
- Ou prefira páginas estáticas separadas (`/sobre/index.html`).

## Domínio próprio

1. Em **Settings → Pages → Custom domain**, adicione `www.seudominio.com`.
2. No DNS, crie `CNAME www → <owner>.github.io`.
3. Para apex (`seudominio.com`), use os IPs A do GitHub Pages.
4. Ative **Enforce HTTPS** (certificado gratuito).

## Erros comuns

| Sintoma | Causa | Solução |
|---|---|---|
| 404 na URL do Pages | Pages não ativado | `POST /repos/{owner}/{repo}/pages` |
| 404 logo após o push | build ainda rodando | espere e consulte `GET /pages` |
| CSS/imagem não carrega | caminho absoluto | use `./` |
| Pastas com `_` somem | Jekyll | crie `.nojekyll` |
| Repo privado não publica | plano free | torne público |
| "Page build failed" | arquivo grande/inválido | veja o erro em Actions/Pages |
| Site antigo no ar | cache/CDN | aguarde ou force refresh |
| 404 em rota interna | SPA sem fallback | crie `404.html` |

## Segurança

- Nunca commite `.env`, tokens, chaves ou dados de cliente.
- Use `.gitignore` para `node_modules`, `.DS_Store`, `publish.json` local se contiver dados sensíveis.
- Não publique conteúdo de cliente sem autorização.
- Se o site coletar dados, inclua política de privacidade e consentimento.
