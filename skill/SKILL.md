---
name: web-agency
description: Agência de sites completa — briefing, direção de arte única com fundo, composição e assinatura próprios, copy com SEO, front-end, movimento opcional, 3D cinematográfico com scroll, performance com orçamento de dados, QA e publicação grátis no GitHub Pages.
version: 2.3.0
license: MIT
metadata:
  hermes:
    tags: [web, sites, design, frontend, animacoes, seo, performance, github-pages, agencia]
    related_skills: [css-builder, popular-web-designs, claude-design, github]
---

# Web Agency

Fluxo de uma agência digital real para criar sites **com identidade própria**, rápidos, acessíveis, encontráveis no Google e publicados de graça no GitHub Pages. Funciona de dois modos: **time de 6 bots** (o Diretor delega via Kanban e não executa as etapas dos especialistas) ou **agente solo** (quando o time não está instalado, você faz todas as etapas).

## When to Use

- O usuário pede um site, landing page, portfólio, página de vendas, site institucional ou redesign.
- O usuário quer publicar um site grátis, com repositório público e link no GitHub Pages.
- O usuário pede para "ficar igual" a um site bonito, com animações ou com cara de agência.
- O usuário reclama que os sites estão parecidos, sem personalidade, sem SEO ou pesados.
- Não use para aplicativo com login, banco de dados, pagamento ou backend: GitHub Pages é só estático. Nesse caso, explique e proponha outra hospedagem.

## Quick Reference

| Item | Padrão |
|---|---|
| Pasta de trabalho | `%LOCALAPPDATA%\hermes\web-agency\projects\<slug>\` |
| Criar projeto | `python ${HERMES_SKILL_DIR}/scripts/new_site.py --name <slug> --title "<Nome>" --keyword "<termo>"` — o script cria `<dest>/<slug>/`; `--dest` é a **pasta-pai** (padrão `...\projects`), nunca a pasta do projeto |
| Direção de arte | `python ${HERMES_SKILL_DIR}/scripts/pick_style.py <slug> --avoid-recent <projects> --write design-direction.md` |
| Auditar | `python ${HERMES_SKILL_DIR}/scripts/audit_site.py <site> --keyword "<termo>" --budget padrao --motion 1` |
| Capturas | `python ${HERMES_SKILL_DIR}/scripts/screenshot.py index.html --widths 375 768 1280 --both` |
| Checkpoints 3D | `python ${HERMES_SKILL_DIR}/scripts/scroll_checkpoints.py <site> --selector ".cinema" --widths 390 1280` |
| Storyboard 3D | `templates/storyboard.md` + `templates/prompt-3d.md` (tier 3) |
| Publicar | `python ${HERMES_SKILL_DIR}/scripts/publish_pages.py --site <pasta> --repo <nome>` |
| Delegar (time) | `kanban_create(title, assignee, parents, workspace_kind="dir", workspace_path=<projeto>, skills=["web-agency"], body=<briefing>)` |
| Stack | HTML + CSS + JavaScript puro, sem build; libs só via CDN quando o tier exigir |
| Movimento | Tier 0 (sem), 1 (sutil), 2 (expressivo) ou 3 (cinematográfico) — escolhido no briefing |
| 3D / scroll | Tier 3: uma cena, um canvas, scroll nativo, Three.js CDN ou CSS 3D, fallback obrigatório |
| Identidade | Arquétipo + paleta + tipografia + layout + motivo + movimento, gerados por `pick_style.py` |
| Fundo | Uma receita por site (12 opções, tier 0–2); estático ou animado, sempre com fallback |
| Composição | `split`, `centered`, `asymmetric`, `poster`, `bento` ou `editorial`; muda o esqueleto, não o DOM |
| Assinatura | Um gesto memorável (`text-reveal`, `magnetic`, `tilt`, `parallax`, `marquee`) ou `none` |
| Variedade | Compara 8 eixos com os últimos 3 projetos; exige ≥ 4 diferentes de cada um |
| SEO | Pesquisa de intenção, mapa de keywords, on-page, JSON-LD, sitemap/robots |
| Dados | Budget leve (≤700 KB), padrão (≤1,8 MB) ou rico (≤4 MB) |
| Conteúdo | Português do Brasil, copy específica, sem prova inventada |
| Publicação | Repositório público + GitHub Pages (branch `main`, pasta `/`) |

## O time (quando os 6 bots estão instalados)

| Bot | Papel | Entrega |
|---|---|---|
| `diretor-projeto` | Diretor de Projeto | `brief.md`, `plano.md`, sitemap, prazos, aprovação final |
| `estrategista-copy` | Estrategista + Copywriter | `copy.md` com posicionamento, mapa de keywords, SEO e textos (no tier 3, copy por cena) |
| `designer-ui` | Designer UI/UX + Motion | `design-direction.md` + `design.md`; no tier 3, também `storyboard.md` e `prompt-3d.md` |
| `dev-frontend` | Desenvolvedor Front-end | site em `site/` (HTML/CSS/JS) com SEO, performance e a cena 3D implementados |
| `qa-web` | QA + Acessibilidade + Performance | `qa-report.md` + `qa-scroll/` com veredito, métricas e checkpoints |
| `publicador-pages` | DevOps / Publicação | `publish.json` com repo, URL, SEO e HTTP 200 |

Sem os bots, siga o mesmo pipeline sozinho e escreva os arquivos na mesma ordem. **Se você é o Diretor e os 6 bots estão instalados, o modo solo não se aplica: delegue via Kanban.**

## Modo time: Kanban (obrigatório para o Diretor)

O handoff do time é uma **tarefa no Kanban**, não uma mensagem. O Diretor cria a esteira com `kanban_create`; o gateway do Hermes despacha cada card para o perfil indicado em `assignee`. O worker lê o card com `kanban_show()`, trabalha na pasta do projeto e termina com `kanban_complete(summary=..., metadata=..., artifacts=[...])`.

| Ordem | Card | `assignee` | `parents` | Entrega |
|---|---|---|---|---|
| 1 | Copy — `<slug>` | `estrategista-copy` | — | `copy.md` |
| 2 | Storyboard 3D — `<slug>` (só tier 3) | `designer-ui` | copy | `storyboard.md` + `prompt-3d.md` |
| 3 | Design — `<slug>` | `designer-ui` | storyboard (ou copy) | `design.md` |
| 4 | Build — `<slug>` | `dev-frontend` | design | `site/` |
| 5 | QA — `<slug>` | `qa-web` | build | `qa-report.md` + `qa-scroll/` |
| 6 | Publicação — `<slug>` | `publicador-pages` | qa | `publish.json` |

No tier 3, o Diretor cria **6 cards** na mesma rodada; o card de storyboard é obrigatório e usa `idempotency_key="storyboard-<slug>"`. Sem ele, o design e o build de uma cena 3D ficam sem contrato e o QA não tem checkpoints para validar.

Regras do modo time:

- O Diretor **não** escreve `copy.md`, `design.md`, `site/`, `qa-report.md` nem `publish.json`. Se estiver fazendo isso, pare e crie o card.
- Use o nome exato do perfil em `assignee`, sem `@`.
- `workspace_kind="dir"` e `workspace_path` absoluto da pasta do projeto em todos os cards.
- `skills=["web-agency"]` para carregar esta skill no worker.
- `idempotency_key="<etapa>-<slug>"` em todos os cards (ex.: `copy-clinica-vida`). Repetir a criação devolve o card existente em vez de duplicar.
- `parents=[id_da_etapa_anterior]` para a próxima etapa só começar quando a anterior terminar.
- Se o Diretor estiver rodando como worker do Kanban (`HERMES_KANBAN_TASK` definido), o primeiro card leva `parents=[sua tarefa]`; ao terminar de criar a esteira, ele conclui a própria tarefa com `kanban_complete`.
- **Não use `message_agent` para handoff.** Ele só é injetado em Bot Chat gerenciado e não é a fonte da verdade.
- **Não use `delegate_task` para a esteira.** Ele cria subagentes genéricos e não carrega o SOUL dos especialistas.
- Se o toolset `kanban` não estiver disponível, pare e avise o usuário; não faça o trabalho no lugar do especialista.
- Leia a saída existente antes de sobrescrever; template não é entrega. Se a gravação falhar, bloqueie o card — não conclua com sucesso falso.

### Chat da equipe (Discussion)

O chat serve para **coordenar**; o board é a fonte da verdade. A sala só convoca para a rodada seguinte quem foi mencionado por `@handle`, e uma rodada sem mensagem nova encerra a conversa ("Settled"). Regras:

- **Nunca use `(pass)`** quando foi mencionado, quando alguém pediu sua confirmação ou quando você fez qualquer ação na rodada (criou/atualizou card, comentou, desbloqueou).
- **Aja antes de responder.** Crie o card ou aplique o ajuste na mesma rodada e responda com o que foi feito, os IDs (`t_...`) e o próximo passo. Não prometa ação futura.
- **Esteira completa de uma vez.** O Diretor cria os 5 cards na mesma rodada, com `parents` e `idempotency_key="<etapa>-<slug>"`, e reporta os IDs. O dispatcher só inicia cada card quando o pai conclui.
- **Especialista acionado sem card:** verifique o board com `kanban_list`; se o card do projeto não existir, crie o seu com o mesmo `idempotency_key` e comece. Não espere confirmação no chat.
- **Confirmação do Diretor é concreta:** "Aprovado — siga" citando o card; se houver ajuste, comente/edite o card antes de responder.
- Se não houver nada novo e você não foi citado, `(pass)` é aceitável.

### Arquivos existentes e templates

O projeto nasce com templates (`brief.md`, `plano.md`, `copy.md`, `design.md`, `qa-report.md`, `publish.json`, `site/`). O guard de sobrescrita recusa gravar um arquivo que o worker ainda não leu por inteiro. Antes de gravar qualquer saída que já existe:

1. Leia o arquivo inteiro com `read_file` (ou `Get-Content -Raw`).
2. Se for template (`{{...}}`, `[definir ...]`, campos vazios) ou estiver desatualizado, sobrescreva com o conteúdo real.
3. Se a ferramenta ainda recusar, apague o arquivo com `terminal` e grave de novo. Para UTF-8 no Windows, use Python ou `write_file`; não use `Set-Content` do PowerShell 5.1.
4. Só conclua o card depois de conferir que o arquivo mudou (timestamp/tamanho) e não contém placeholders. Se a gravação falhar, use `kanban_block` com o erro — nunca reporte sucesso falso.

Exemplo mínimo de card:

```text
kanban_create(
  title="Copy — clinica-vida",
  assignee="estrategista-copy",
  workspace_kind="dir",
  workspace_path="C:\\Users\\estud\\AppData\\Local\\hermes\\web-agency\\projects\\clinica-vida",
  skills=["web-agency"],
  body="""PROJETO: clinica-vida
PASTA: C:\\...\\clinica-vida
ENTRADAS: brief.md, plano.md
TAREFA: pesquisar intenção, montar mapa de keywords e escrever copy.md
SAÍDA: copy.md
ACEITE: keyword principal no title, H1, description e primeiro parágrafo; JSON-LD planejado
HANDOFF: kanban_complete(summary=..., metadata={...}, artifacts=[...])"""
)
```

## Modo Cinematic 3D / scroll-driven

> Adaptação gratuita da lógica de **"3D websites with Claude and Scrolltide"**: prompt detalhado → scroll moment → storyboard → fundação estática → cena → checkpoints. Sem Next.js, Tailwind, Framer Motion, Node ou Vercel. O guia completo está em `references/cinematic-3d.md`; os templates são `templates/storyboard.md` e `templates/prompt-3d.md`.

### Quando usar

- O briefing aprovou **tier 3** ou o usuário pediu explicitamente um site 3D, scroll cinematográfico ou "igual ao vídeo".
- Existe uma história que o scroll precisa contar. Se o 3D for só decoração, use tier 2 ou uma imagem.
- O budget **rico** foi aprovado. Se o cliente não aceitar o peso, prefira CSS 3D/SVG (padrão) ou tier 2.

### O scroll moment

O site inteiro gira em torno de **uma transformação**:

> "Quando o visitante rola, **[elemento]** **[transformação]**, revelando **[mensagem]**."

Regras: uma cena principal; 2–4 alturas de viewport; texto legível em qualquer ponto; fallback estático completo; **nunca** sequestrar a rolagem.

### Esteira no Kanban (tier 3)

| Ordem | Card | `assignee` | `parents` | Entrega |
|---|---|---|---|---|
| 1 | Copy — `<slug>` | `estrategista-copy` | — | `copy.md` com copy por cena |
| 2 | Storyboard 3D — `<slug>` | `designer-ui` | copy | `storyboard.md` + `prompt-3d.md` |
| 3 | Design — `<slug>` | `designer-ui` | storyboard | `design.md` com câmera, estados e fallbacks |
| 4 | Build — `<slug>` | `dev-frontend` | design | `site/` com a cena implementada |
| 5 | QA — `<slug>` | `qa-web` | build | `qa-report.md` + `qa-scroll/` |
| 6 | Publicação — `<slug>` | `publicador-pages` | qa | `publish.json` |

O Diretor cria os **6 cards na mesma rodada**. O storyboard é pai do design; o design é pai do build. `idempotency_key="storyboard-<slug>"`.

### O que cada bot faz

- **Diretor:** escolhe tier 3 no briefing, cria os 6 cards e exige `storyboard.md` antes do design. Na aprovação, confere os checkpoints e o fallback, não só o print do topo.
- **Estrategista:** escreve a copy por cena (0–15%, 15–35%, 35–60%, 60–85%, 85–100%), uma ideia por cena, com CTA no fim. Sem prova inventada.
- **Designer:** preenche `storyboard.md` (scroll moment, 5 cenas, câmera, estados, fallbacks, budget) e `prompt-3d.md`. Define a receita (CSS 3D, SVG, Canvas 2D ou Three.js) e não programa o site final.
- **Dev:** implementa primeiro a **fundação estática** (sem 3D), depois o motor de scroll e a cena. Uma cena, um canvas, no máximo duas seções pinadas. Three.js via CDN com versão pinada e `import()` após o LCP, ou CSS 3D/SVG. Scroll nativo, `prefers-reduced-motion`, `prefers-reduced-data`, sem JS e sem WebGL. Roda `scroll_checkpoints.py`.
- **QA:** roda `scroll_checkpoints.py --selector ".cinema"` em 390 e 1280, analisa 0/25/50/75/100, console, FPS, overflow e fallbacks. Declara que FPS em headless/SwiftShader é piso, não medida de GPU real.
- **Publicador:** publica o site estático e verifica HTTP 200; não altera a cena.

### Receitas e limites

| Receita | Quando | Custo |
|---|---|---|
| CSS 3D | geometria, camadas, portal tipográfico | 0 KB de lib; 2–8 KB JS |
| SVG draw | linha, planta, mapa, assinatura | 0–2 KB JS |
| Canvas 2D | atmosfera, partículas leves | 2–5 KB JS |
| Scroll film | fotos/ilustrações em camadas | imagens + 1–3 KB JS |
| Three.js CDN | volume, luz, câmera atravessando | ~150 KB gzip + cena |

Limites do ambiente: sem Node/npm, sem Playwright no Python, sem hospedagem paga. O QA usa Chrome/Edge via CDP (`scripts/scroll_checkpoints.py`), com WebGL por SwiftShader no headless. Three.js só entra se o conceito justificar; o core basta, sem `examples/`, textura externa ou post-processing.

### Critérios de aceite do tier 3

- [ ] `storyboard.md` com scroll moment, 5 cenas, estados de câmera/objeto e fallbacks.
- [ ] `prompt-3d.md` preenchido e seguido pelo build.
- [ ] Fundação estática completa antes da cena.
- [ ] Uma cena, um canvas, no máximo duas seções pinadas.
- [ ] Scroll nativo; sem `wheel`/`touchmove` interceptado.
- [ ] `prefers-reduced-motion`, `prefers-reduced-data`, sem JS e sem WebGL testados.
- [ ] `scroll_checkpoints.py` em 390/1280 sem issues; checkpoints analisados.
- [ ] Console limpo; sem overflow horizontal; LCP fora do canvas.
- [ ] Peso dentro do budget rico; Three.js com versão pinada.
- [ ] Publicado no GitHub Pages com HTTP 200.

## Pipeline

> **Diretor com o time instalado:** as etapas 3–9 são executadas pelos especialistas via Kanban; o Diretor faz 1–2, cria os cards e acompanha.

1. **Briefing (5–10 min).** Descubra em uma rodada: negócio, público, oferta, tom, páginas, referências, marca, prazo e sucesso. Pergunte também: **nível de movimento** (0–3), **orçamento de dados** (leve/padrão/rico), **prioridade de SEO**, **palavra-chave principal** e **3 adjetivos da marca**. Se o usuário não souber, proponha defaults. Grave `brief.md`.
2. **Plano.** Posicionamento em uma frase, promessa, provas, objeções, CTA, sitemap, escopo, cronograma e critérios de aceite. Grave `plano.md`. Aprove antes de desenhar.
3. **Pesquisa e copy.** Expanda palavras-chave por intenção (informacional, comercial, transacional, local), monte o mapa de keywords por página, escreva o texto real e o plano de dados estruturados. Grave `copy.md`. Veja `references/seo-content.md`.
4. **Direção de arte.** Rode `pick_style.py` para gerar uma direção única (arquétipo, paleta, tipografia, layout, **fundo**, **composição**, **assinatura**, tier de movimento e budget). O script lê os últimos 3 projetos e tenta não repetir. Gere 2–3 opções quando o cliente estiver aberto; escolha uma e registre em `design-direction.md` + `design.md`. Veja `references/art-direction.md` e `references/backgrounds.md`. **Se o tier for 3**, preencha `storyboard.md` e `prompt-3d.md` antes de desenhar a cena.
5. **Design.** Refine a direção: tokens OKLCH, escala tipográfica, grid, componentes, estados, coreografia de movimento, fundo/composição/assinatura e orçamento de dados. Se o tier for 0, **não invente animação**: use um fundo estático e assinatura `none`. Grave `design.md`. No tier 3, defina câmera, estados 0/25/50/75/100, fallbacks e budget da cena.
6. **Build.** Implemente mobile-first, semântico e acessível. Use a skill `css-builder` para a base e `popular-web-designs` para vocabulário visual. O `new_site.py` já injeta fundo, composição e assinatura no starter; ajuste o HTML/CSS/JS e implemente o tier de movimento exato, SEO on-page, JSON-LD, imagens responsivas e fontes com `swap`. Grave o site em `site/`. **No tier 3, construa a fundação estática primeiro; a cena entra depois.** Rode `scroll_checkpoints.py --selector ".cinema"` e ajuste. **Em projeto que já existe, não passe a pasta do projeto como `--dest`:** o script cria `<dest>/<slug>/` e aninha tudo. Rode da pasta-pai ou copie `templates/site-starter/` para o `site/` existente.
7. **Hardening.** Rode `audit_site.py --keyword ... --budget ... --motion ...`. Corrija erros e avisos de SEO, performance, acessibilidade e movimento. Meça o peso real. Veja `references/performance-data.md`.
8. **QA.** Capturas em 375/768/1280 nos dois temas, teclado, contraste, links, formulário, Lighthouse mobile, redução de movimento e de dados. No tier 3, rode também `scroll_checkpoints.py` em 390/1280 e analise os checkpoints 0–100%, console, FPS e overflow. Grave `qa-report.md` com veredito e métricas.
9. **Publicação.** Rode `publish_pages.py`. Ele injeta `canonical`/`og:url`, gera `robots.txt` e `sitemap.xml` com a URL final, ativa o Pages, espera o build **do commit enviado** e confirma HTTP 200. Se o push falhar ou o Pages publicar outro commit, o script retorna erro — não declare sucesso sem essa checagem. Grave `publish.json`.
10. **Pós-entrega.** Entregue: link, repositório, o que foi verificado, o que não foi, como editar, como republicar e como medir SEO. Seja direto.

## Estrutura de um projeto

```
projects/<slug>/
  brief.md              # pedido, público, oferta, movimento, dados, SEO
  plano.md              # posicionamento, sitemap, escopo, critérios
  copy.md               # mapa de keywords + texto real + schema
  design-direction.md   # direção gerada (arquétipo, paleta, tipo, fundo, composição, assinatura, motion)
  design.md             # decisões refinadas, tokens, budget
  storyboard.md         # tier 3: scroll moment, 5 cenas, câmera, estados, fallbacks
  prompt-3d.md          # tier 3: prompt detalhado usado no build
  .style.json           # eixos usados pelo motor de variedade
  site/
    index.html
    styles.css
    script.js
    scene.js            # tier 3: cena Three.js/Canvas (opcional)
    assets/             # imagens otimizadas, fontes locais, ícones
    .nojekyll           # impede o Jekyll de ignorar arquivos com _
    404.html            # opcional, recomendado
  qa-scroll/            # tier 3: capturas 0/25/50/75/100 em 390/1280
  qa-report.md
  publish.json
```

## Stack 100% grátis

- **Base:** HTML5, CSS moderno (`@layer`, `clamp`, grid, container queries) e JavaScript puro.
- **Animações:** CSS transitions/scroll-driven, View Transitions; Motion/Anime/GSAP/Lenis/Three via CDN só no tier que justificar.
- **3D:** CSS 3D, SVG, Canvas 2D ou Three.js via CDN; uma cena, um canvas, sem textura externa e com fallback estático.
- **Fontes:** Google Fonts, Fontshare, fontes variáveis; sempre `font-display: swap`, no máximo 2 famílias.
- **Imagens:** Unsplash, Pexels, Pixabay, Openverse; comprima com Squoosh/cwebp/avifenc.
- **Ícones:** Lucide, Phosphor, Heroicons, Tabler (todos livres).
- **Ilustrações:** unDraw, Storyset, Open Peeps, SVGRepo.
- **Cores:** Coolors, Realtime Colors, OKLCH; contraste no WebAIM.
- **Publicação:** GitHub Pages (repositório público).
- **Formulário:** Formspree/Web3Forms (free tier) ou `mailto:` como reserva.
- **Analytics:** GoatCounter, Umami ou Cloudflare Web Analytics.
- **SEO:** Google Search Console, Bing Webmaster Tools, Schema Markup Validator, Rich Results Test.
- **Qualidade:** Lighthouse, PageSpeed Insights, WAVE, axe DevTools, Can I Use.

Detalhes e links em `references/free-resources.md`.

## Referências

| Arquivo | Use para |
|---|---|
| `references/art-direction.md` | Não repetir identidade; 12 arquétipos; eixos de personalização |
| `references/backgrounds.md` | Catálogo de 12 fundos, receitas CSS/JS, acessibilidade e performance |
| `references/motion-tiers.md` | Escolher e implementar tier 0–3; reduced-motion/data |
| `references/cinematic-3d.md` | Modo Cinematic 3D: scroll moment, storyboard, prompt, receitas, checkpoints |
| `templates/storyboard.md` | Contrato da cena: 5 cenas, câmera, estados, fallbacks |
| `templates/prompt-3d.md` | Prompt detalhado estilo Scrolltide adaptado à stack estática |
| `scripts/scroll_checkpoints.py` | Checkpoints 0–100% em 390/1280 com Chrome CDP, console e FPS |
| `references/seo-content.md` | Pesquisa de keywords, on-page, JSON-LD, SEO local |
| `references/performance-data.md` | Budgets, imagens, fontes, JS, economia de dados |
| `references/design-principles.md` | Hierarquia, tipografia, cor, espaço |
| `references/animation-playbook.md` | Receitas de animação |
| `references/inspiration-and-trends.md` | Vocabulário visual |
| `references/free-resources.md` | Links e licenças |
| `references/github-pages.md` | Limites, caminhos, domínio |
| `references/qa-checklist.md` | Checklist P0/P1/P2 |

## Regras de ouro

- **Identidade é decisão, não default.** O starter é andaime. Rode `pick_style.py` e registre a direção.
- **Estrutura também é identidade.** Fundo, composição e assinatura mudam o esqueleto; não entregue o mesmo hero com outra cor.
- **Não repita o último site.** Compare com os 3 projetos anteriores; mude pelo menos 4 dos 8 eixos.
- **Fundo não é papel de parede.** Uma superfície animada, contraste garantido, fallback estático e `aria-hidden="true"`.
- **Movimento é opção.** Tier 0 é uma escolha válida e muitas vezes a melhor. Nunca anime por hábito.
- **3D é narrativa, não decoração.** Uma cena que conta a história; se não conta, use tier 2 ou uma imagem.
- **Uma cena, um canvas, fallback sempre.** Sem WebGL, sem JS ou com movimento reduzido, o conteúdo e o CTA continuam.
- **Conteúdo antes de layout.** Sem copy real, o site vira template vazio.
- **SEO começa na intenção.** Uma página, uma intenção; keyword no título, H1 e primeiro parágrafo, sem stuffing.
- **Performance é design.** Budget definido antes do build; imagem, fonte e JS pesam.
- **Acessibilidade não é opcional.** Contraste AA, foco visível, teclado, `alt`, `prefers-reduced-motion`, `prefers-reduced-data`.
- **Nada de placeholders na entrega.** Nada de "Lorem ipsum", link quebrado, botão sem ação ou prova inventada.
- **Nunca copie assets de outro site.** Inspire-se em princípios; escreva o seu código.
- **Meça.** Sem Lighthouse, audit e HTTP 200, não está pronto.

## Pitfalls

- **GitHub Pages ignora pastas com `_`.** Crie `.nojekyll` na raiz publicada.
- **Caminho absoluto quebra em project site.** Use caminhos relativos (`./assets/...`), porque o site fica em `/<repo>/`.
- **SPA sem `404.html`.** Rotas internas dão 404 no Pages; gere um `404.html` ou use e-mail/links reais.
- **Repositório privado não publica Pages no plano free.** O repositório precisa ser público.
- **Deploy não é instantâneo.** O primeiro build leva de segundos a poucos minutos; verifique com `GET /repos/{owner}/{repo}/pages`.
- **Fonte proprietária sem licença.** Use Google Fonts/Fontshare ou hospede a fonte com licença.
- **Animação que ignora `prefers-reduced-motion`.** Sempre ofereça a versão sem movimento.
- **Fundo animado em todo lugar.** Uma superfície animada; o resto fica quieto. Texto nunca sobre o ponto mais claro do gradiente sem painel.
- **Mesmo esqueleto em todos os sites.** Se o hero, os cards e o ritmo são iguais, trocar a paleta não resolve; mude a composição.
- **Assinatura em excesso.** Uma por site. `none` é melhor que cinco microinterações competindo.
- **Vídeo/WebGL que ignora `prefers-reduced-data`.** Ofereça poster/estático.
- **Contraste "bonito" mas ilegível.** Texto normal precisa de 4,5:1; texto grande, 3:1.
- **Excesso de bibliotecas.** Cada CDN é uma dependência; prefira CSS nativo e uma lib no máximo.
- **Título e description iguais em todas as páginas.** Cada página tem sua intenção.
- **JSON-LD com avaliação inventada.** Não invente `aggregateRating`.
- **Budget estourado no hero.** O hero não pode consumir mais de 40% das imagens.
- **Fonte com 6 pesos.** No máximo 2 famílias e 3–4 pesos.
- **Scroll hijack.** Nunca intercepte `wheel`/`touchmove`; use scroll nativo + `position: sticky`.
- **Dez seções pinadas.** Uma cena principal; o resto é conteúdo. Mais que duas seções pinadas vira parque de diversões.
- **Textura 4K, HDRI ou post-processing.** Three.js core, geometria procedural e luz simples bastam.
- **Canvas atrás do LCP.** O hero é texto/imagem; a cena carrega depois do LCP.
- **Cena sem fallback.** Sem WebGL, sem JS ou com `prefers-reduced-data`, a página precisa continuar completa.
- **FPS de headless como verdade absoluta.** SwiftShader é um piso; declare a ressalva no QA.

## Verification

- [ ] `brief.md`, `plano.md`, `copy.md`, `design-direction.md`, `design.md`, `site/` e `qa-report.md` existem
- [ ] Direção de arte única: arquétipo, paleta, tipografia, layout, fundo, composição e assinatura não repetem o último projeto
- [ ] Pelo menos 4 dos 8 eixos diferentes de cada um dos últimos 3 projetos
- [ ] `<html>` declara `data-background`, `data-composition` e `data-signature`; os blocos `@background`, `@composition` e `@signature` foram preenchidos
- [ ] Fundo tem fallback estático e não prejudica o contraste; uma única superfície animada
- [ ] Tier de movimento declarado no `<html data-motion="...">` e implementado exatamente
- [ ] Tier 3: `storyboard.md` e `prompt-3d.md` existem, com scroll moment, 5 cenas e fallbacks
- [ ] Tier 3: uma cena/canvas, scroll nativo, sem hijack; fundação estática funciona sem JS
- [ ] Tier 3: `scroll_checkpoints.py --selector ...` sem issues em 390/1280; 0–100% analisados
- [ ] Tier 3: sem WebGL, reduced motion e reduced data mantêm conteúdo e CTA completos
- [ ] Tier 3: LCP fora do canvas; FPS medido (headless/SwiftShader é piso, não GPU real)
- [ ] `audit_site.py --keyword ... --budget ... --motion ...` sem erros; avisos corrigidos ou justificados
- [ ] Capturas em 375, 768 e 1280 px, claro e escuro, analisadas
- [ ] Teclado: Tab percorre tudo, foco visível, ordem lógica
- [ ] `prefers-reduced-motion` e `prefers-reduced-data` respeitados; sem rolagem horizontal
- [ ] Links internos e externos funcionando; formulário com ação real ou aviso claro
- [ ] `title`, `description`, `canonical`, OG, Twitter Card, favicon e `lang="pt-BR"` presentes
- [ ] Mapa de keywords aplicado; sem stuffing; JSON-LD válido quando aplicável
- [ ] `robots.txt` e `sitemap.xml` publicados com a URL final
- [ ] Peso dentro do budget; LCP < 2,5 s; CLS < 0,1; INP < 200 ms
- [ ] Lighthouse mobile: Performance, Acessibilidade, SEO ≥ 90 (ou justificativa)
- [ ] `publish_pages.py` retornou `pages_url` e a URL respondeu HTTP 200
- [ ] Usuário recebeu link do site, link do repositório e instruções de edição
