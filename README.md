# Hermes Web Agency

Uma agência de sites feita de **seis agentes de IA** que rodam dentro do [Hermes](https://github.com/NousResearch/hermes). Cada agente tem um papel, uma memória e uma pasta compartilhada. Juntos eles levam um pedido do briefing até um site **com identidade própria, encontrável no Google, rápido e publicado** no GitHub Pages.

> **Seis bots. Um site com identidade.**

- Site publicado: https://augustogomes-cyber.github.io/hermes-web-agency/
- Custo de hospedagem: **R$ 0**
- Stack: HTML, CSS e JavaScript puros — sem build, sem framework, sem servidor
- Idioma: português do Brasil

---

## O que mudou na v2

A v1 fazia sites bonitos, mas todos pareciam o mesmo template: mesma paleta, mesma fonte, mesmo herói, pouca personalização e nenhum processo de SEO ou performance. A v2 ataca isso na raiz:

- **Direção de arte única.** O `pick_style.py` escolhe, de forma determinística, um entre **12 arquétipos**, **18 paletas OKLCH**, **35 pares tipográficos**, layouts, motivos, **12 fundos**, **6 composições estruturais** e **6 assinaturas de interação**, além do tier de movimento e do orçamento de dados.
- **Variedade de verdade.** O motor compara **8 eixos** com os últimos 3 projetos e exige pelo menos 4 diferentes de cada um. Não é só trocar a cor: o esqueleto do hero e dos cards também muda.
- **Movimento é opção.** Quatro tiers: **0** estático, **1** sutil, **2** expressivo, **3** cinematográfico. O tier é decidido no briefing e o dev implementa exatamente ele. Alguns sites ganham fundo animado; outros ficam estáticos de propósito.
- **SEO de verdade.** Pesquisa de intenção, mapa de palavras-chave por página, title/description/H1 únicos, Open Graph, JSON-LD, links internos, `robots.txt`, `sitemap.xml` e `canonical` na publicação.
- **Economia de dados.** Budget **leve** (≤700 KB), **padrão** (≤1,8 MB) ou **rico** (≤4 MB), medido por `audit_site.py` e cobrado no QA.
- **Starter neutro.** O template não tem mais identidade fixa nem provas fictícias: ele recebe tokens e fontes da direção gerada.

## O time

| # | Bot | Perfil | Entrega |
|---|-----|--------|---------|
| 01 | **Diretor de Projeto** | `diretor-projeto` | `brief.md`, `plano.md`, `design-direction.md`, critérios de aceite |
| 02 | **Estrategista de Copy** | `estrategista-copy` | `copy.md`, mapa de keywords, plano de JSON-LD |
| 03 | **Designer de UI** | `designer-ui` | `design.md`, tokens, fundo, composição, assinatura, movimento, budget |
| 04 | **Dev Front-end** | `dev-frontend` | `site/` (HTML + CSS + JS) com fundo/composição/assinatura, SEO e performance |
| 05 | **QA Web** | `qa-web` | `qa-report.md` com veredito e métricas |
| 06 | **Publicador de Pages** | `publicador-pages` | `publish.json`, canonical/OG, robots/sitemap, URL com HTTP 200 |

Nenhum bot faz o trabalho do outro. O Diretor **não** desenha; o Designer **não** programa; o QA **não** edita; o Publicador **não** aprova.

## O fluxo

```
briefing → direção → plano + keywords → copy → design → build → QA → publicação
   DP         DP            DP/EC         EC      DU       DF     QW       PP
```

Cada passagem de bastão é um card no **Kanban**: o Diretor cria a tarefa com `assignee` e `parents`, o gateway despacha para o perfil certo e o especialista conclui com `kanban_complete`. O card aponta para arquivos no projeto — nunca para texto solto no chat. Se o QA reprova, o projeto volta ao Dev com o relatório e o prazo.

## Identidade, movimento e dados

### Direção de arte

```bash
python skill/scripts/pick_style.py clinica-vida --write design-direction.md
python skill/scripts/pick_style.py clinica-vida --vibe saude --motion 1 --budget leve
python skill/scripts/pick_style.py clinica-vida --archetype editorial --seed b
python skill/scripts/pick_style.py --list
```

O gerador escolhe arquétipo, paleta (com contraste AA conferido), tipografia, layout, motivo, textura, **fundo**, **composição**, **assinatura**, tier de movimento e budget. Dois projetos com a mesma paleta base ainda variam o matiz do acento.

### Fundo, composição e assinatura

Três camadas independentes impedem o "mesmo site com outra cor":

| Camada | Opções | O que muda |
|---|---|---|
| **Fundo** | `paper`, `grain-glow`, `aurora`, `mesh`, `orbital`, `spotlight`, `waves`, `grid`, `kinetic-type`, `particles`, `beam`, `topography` | profundidade, textura e movimento de ambiente |
| **Composição** | `split`, `centered`, `asymmetric`, `poster`, `bento`, `editorial` | hero, ritmo das seções e grade de cards |
| **Assinatura** | `none`, `text-reveal`, `magnetic`, `tilt`, `parallax`, `marquee` | um gesto memorável, ou nenhum |

O fundo é escolhido por arquétipo + tier + budget: tier 0 fica estático (`paper`/`grain-glow`), tier 1 usa CSS lento, tier 2+ pode usar canvas (`particles`/`beam`). Sempre com `aria-hidden="true"`, `pointer-events: none`, fallback estático e `prefers-reduced-motion`/`prefers-reduced-data`.

```bash
python skill/scripts/new_site.py --name estudio-forma --archetype editorial --motion 1 \
  --background kinetic-type --composition asymmetric --signature none

python skill/scripts/pick_style.py estudio-forma --avoid-recent projects/ \
  --write design-direction.md
```

O `new_site.py` já lê os últimos projetos e tenta até 24 seeds para garantir variedade. O designer pode forçar ou ajustar, registrando o motivo em `design.md`.

### Tiers de movimento

| Tier | Nome | O que entra |
|---|---|---|
| 0 | Estático | só `:hover`, `:focus-visible` e transições de 120–180 ms |
| 1 | Sutil | fade/translate, stagger, CSS + `IntersectionObserver` |
| 2 | Expressivo | scroll-driven, marquee, tilt, contador, no máximo 1 lib leve |
| 3 | Cinematográfico | cena pinada, scrub, parallax, lib após o LCP, fallback estático |

Todos respeitam `prefers-reduced-motion` e `prefers-reduced-data`/`Save-Data`.

**Fundo por tier:** 0 estático; 1 CSS lento; 2 canvas permitido; 3 vídeo/WebGL só com conceito e poster. Uma única superfície animada por site.

### Budget de dados

| Budget | Total | JS | CSS | Imagens | Requisições |
|---|---|---|---|---|---|
| Leve | ≤700 KB | ≤60 KB | ≤60 KB | ≤500 KB | ≤12 |
| Padrão | ≤1,8 MB | ≤150 KB | ≤120 KB | ≤1,4 MB | ≤25 |
| Rico | ≤4 MB | ≤400 KB | ≤200 KB | ≤3,2 MB | ≤40 |

## SEO

O pipeline cobre:

- pesquisa de intenção (informacional, comercial, transacional, local, navegacional);
- mapa de keywords por página, sem canibalização;
- `title` (50–60), `description` (140–160), um `<h1>`, headings em ordem;
- Open Graph + Twitter Card;
- JSON-LD (`Organization`, `LocalBusiness`, `Service`, `FAQPage`, `BreadcrumbList`, `Article`, `Product`) sem dados inventados;
- links internos com âncora descritiva, `alt` específico e `404.html`;
- `canonical`, `og:url`, `robots.txt` e `sitemap.xml` injetados na publicação com a URL final.

## A skill `web-agency`

O conhecimento do time fica versionado em [`skill/`](skill/):

```
skill/
├── SKILL.md                     # guia central v2.3.0
├── references/
│   ├── art-direction.md         # anti-repetição, 12 arquétipos, 8 eixos
│   ├── backgrounds.md           # 12 fundos, receitas, acessibilidade, performance
│   ├── motion-tiers.md          # tiers 0–3, fundo por tier, reduced-motion/data, QA
│   ├── cinematic-3d.md          # scroll moment, storyboard, prompt, receitas, checkpoints
│   ├── seo-content.md           # keywords, on-page, JSON-LD, SEO local
│   ├── performance-data.md      # budgets, imagens, fontes, JS, terceiros
│   ├── design-principles.md     # hierarquia, tipografia, cor, espaço
│   ├── animation-playbook.md    # receitas de animação
│   ├── inspiration-and-trends.md
│   ├── free-resources.md        # fontes, ícones, imagens, licenças
│   ├── github-pages.md          # limites, caminhos, domínio
│   └── qa-checklist.md          # identidade, SEO, performance, movimento
├── templates/
│   ├── brief.md  plano.md  copy.md  design.md  qa-report.md
│   ├── storyboard.md            # tier 3: 5 cenas, câmera, estados, fallbacks
│   ├── prompt-3d.md             # tier 3: prompt detalhado estilo Scrolltide
│   └── site-starter/            # base neutra com @tokens, @fonts, @background, @composition, @signature
└── scripts/
    ├── pick_style.py            # direção de arte única + motor de variedade
    ├── backgrounds.py           # catálogo de 12 fundos
    ├── compositions.py          # 6 composições estruturais
    ├── signatures.py            # 6 assinaturas de interação
    ├── new_site.py              # cria o projeto e injeta a direção
    ├── audit_site.py            # SEO, peso, budget, movimento, links
    ├── screenshot.py            # capturas desktop/mobile, claro/escuro
    ├── scroll_checkpoints.py    # checkpoints 0–100% em 390/1280 com CDP
    ├── publish_pages.py         # canonical/OG, robots/sitemap, Pages
    └── install_gh.py            # instala o GitHub CLI portátil
```

A demo pública do modo **Cinematic 3D** está em [`augustogomes-cyber.github.io/demo-cinematic-3d`](https://augustogomes-cyber.github.io/demo-cinematic-3d/), com código em [`demo-cinematic-3d`](https://github.com/augustogomes-cyber/demo-cinematic-3d).

## Começar

```bash
# 1. direção de arte única
python skill/scripts/pick_style.py meu-site --write design-direction.md

# 2. novo projeto com movimento, budget e direção estrutural
python skill/scripts/new_site.py --name meu-site --keyword "termo principal" --motion 1 --budget leve
python skill/scripts/new_site.py --name festival --archetype cinematic --motion 3 --budget rico \
  --background particles --composition poster --signature text-reveal

# 3. auditar SEO, peso e movimento
python skill/scripts/audit_site.py projects/meu-site/site --keyword "termo principal" --budget leve --motion 1

# 4. capturas
python skill/scripts/screenshot.py projects/meu-site/site/index.html --widths 375 768 1280 --both

# 5. publicar no GitHub Pages
python skill/scripts/publish_pages.py projects/meu-site/site --repo meu-site
```

Requisitos: Python 3.11+, `git` e o GitHub CLI autenticado (`gh auth login --web`).

## Como o site é publicado

1. O Publicador confere o QA aprovado.
2. Injeta `canonical` e `og:url` absolutos em cada página e converte `og:image` em absoluta.
3. Gera `robots.txt` e `sitemap.xml` com a URL final.
4. Cria um repositório **público** na sua conta, faz o push de `site/` e ativa o Pages no branch `main` (pasta `/`).
5. Aguarda o build e confirma **HTTP 200** na home, no `robots.txt` e no `sitemap.xml`.
6. Grava `publish.json` com `repo`, `pages_url`, `seo` e o status das verificações.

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
