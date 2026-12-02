# Hermes Web Agency

Uma agência de sites feita de **seis agentes de IA** que rodam dentro do [Hermes](https://github.com/NousResearch/hermes). Cada agente tem um papel, uma memória e uma pasta compartilhada. Juntos eles levam um pedido do briefing até um site **publicado e verificado** no GitHub Pages.

> **Seis bots. Um site publicado.**

- Site publicado: https://augustogomes-cyber.github.io/hermes-web-agency/
- Custo de hospedagem: **R$ 0**
- Stack: HTML, CSS e JavaScript puros — sem build, sem framework, sem servidor
- Idioma: português do Brasil

---

## O time

| # | Bot | Perfil | Entrega |
|---|-----|--------|---------|
| 01 | **Diretor de Projeto** | `diretor-projeto` | `brief.md`, `plano.md`, critérios de aceite |
| 02 | **Estrategista de Copy** | `estrategista-copy` | `copy.md`, sitemap, SEO |
| 03 | **Designer de UI** | `designer-ui` | `design.md`, tokens, movimento |
| 04 | **Dev Front-end** | `dev-frontend` | `site/` (HTML + CSS + JS) |
| 05 | **QA Web** | `qa-web` | `qa-report.md` com veredito |
| 06 | **Publicador de Pages** | `publicador-pages` | `publish.json`, URL com HTTP 200 |

Nenhum bot faz o trabalho do outro. O Diretor **não** desenha; o Designer **não** programa; o QA **não** edita; o Publicador **não** aprova.

## O fluxo

```
briefing → plano → copy → design → build → QA → publicação
   DP        DP      EC      DU      DF     QW      PP
```

Cada passagem de bastão usa `message_agent` e aponta para arquivos no projeto — nunca para texto solto no chat. Se o QA reprova, o projeto volta ao Dev com o relatório e o prazo.

## A skill `web-agency`

O conhecimento do time fica versionado em [`skill/`](skill/):

```
skill/
├── SKILL.md                     # o guia central
├── references/
│   ├── design-principles.md     # hierarquia, tipografia, cor, espaço
│   ├── animation-playbook.md    # scroll-driven, view transitions, motion
│   ├── inspiration-and-trends.md
│   ├── free-resources.md        # fontes, ícones, imagens, licenças
│   ├── github-pages.md          # limites, caminhos, domínio
│   └── qa-checklist.md
├── templates/
│   ├── brief.md  plano.md  copy.md  design.md  qa-report.md
│   └── site-starter/            # HTML + CSS + JS prontos e auditados
└── scripts/
    ├── new_site.py              # cria a pasta do projeto
    ├── audit_site.py            # audita HTML, links, alt, headings
    ├── screenshot.py            # capturas desktop/mobile, claro/escuro
    ├── publish_pages.py         # cria repo público, push, ativa Pages
    └── install_gh.py            # instala o GitHub CLI portátil
```

## Começar

```bash
# 1. novo projeto a partir do starter
python skill/scripts/new_site.py meu-site

# 2. auditar antes de publicar
python skill/scripts/audit_site.py projects/meu-site/site

# 3. publicar no GitHub Pages
python skill/scripts/publish_pages.py projects/meu-site/site --repo meu-site
```

Requisitos: Python 3.11+, `git` e o GitHub CLI autenticado (`gh auth login --web`).

## Como o site é publicado

1. O Publicador cria um repositório **público** na sua conta.
2. Faz o push do conteúdo de `site/`.
3. Ativa o GitHub Pages pelo branch `main` (pasta `/`).
4. Aguarda o build e confirma **HTTP 200** na URL.
5. Grava `publish.json` com `repo`, `pages_url` e o horário.

O site fica em `https://<usuario>.github.io/<repo>/`. Todos os caminhos são relativos, então funciona também em subpasta. Um arquivo `.nojekyll` desliga o Jekyll e preserva pastas com `_`.

## Os bots de vídeo

O mesmo workspace abriga a equipe de vídeo:

| Bot | Perfil | Papel |
|---|---|---|
| Coordenador de Edição | `coordenador-edicao` | briefing, plano, aprovação |
| Editor de Vídeo | `editor-video` | render, corte, narração, montagem |
| Verificador de QA | `verificador-qa` | auditoria e veredito |

Eles usam o workspace [`video-agency/`](video-agency/) e as skills `video-studio-3d2d` e `video-editing`. Veja [docs/video-agency.md](docs/video-agency.md).

## Estrutura do repositório

```
.
├── index.html          # este site (showcase da agência)
├── styles.css
├── script.js
├── assets/             # favicon e imagem Open Graph
├── .nojekyll
├── skill/              # a skill web-agency completa
├── bots/               # SOUL.md dos 9 agentes
├── video-agency/       # workspace da equipe de vídeo
├── docs/               # guia de uso, arquitetura e vídeo
└── projects/           # exemplos de projetos gerados
```

## Licença

MIT. Veja [LICENSE](LICENSE).
