# Arquitetura

## Visão geral

```
Usuário
  │
  ▼
┌──────────────────────────────────────────────────────────┐
│  Diretor de Projeto                                      │
│  briefing · direção · plano · aprovação · entrega        │
└───────┬───────────────┬───────────────┬──────────────────┘
        │ handoff       │ handoff       │ handoff
        ▼               ▼               ▼
  Estrategista      Designer          Dev Front-end
  de Copy           de UI             (HTML/CSS/JS)
  keywords + SEO    arte + motion     SEO + performance
        │               │               │
        └───────────────┴───────┬───────┘
                                ▼
                            QA Web
                    (identidade, SEO, peso, motion)
                                │
                                ▼
                     Publicador de Pages
              (canonical/OG + robots/sitemap + Pages)
```

## Por que seis bots

Um agente único tende a pular etapas: escreve o código antes do posicionamento, "aprova" o próprio trabalho, publica sem testar. Separar papéis cria **pontos de controle**:

- O Diretor não pode desenhar — então precisa de um plano e de uma direção de arte.
- O Designer não pode programar — então precisa de um sistema visual e de um tier de movimento.
- O Copy não pode inventar prova — então precisa pesquisar e marcar pendências.
- O QA não pode editar — então precisa ser honesto.
- O Publicador não pode aprovar — então espera o QA.

## Pipeline v2

1. **Briefing** — negócio, público, oferta, marca, movimento (0–3), budget de dados, keyword e SEO local.
2. **Direção de arte** — `pick_style.py` gera arquétipo, paleta, tipografia, layout, motivo, **fundo**, **composição**, **assinatura**, tier e budget; compara com os últimos 3 projetos.
3. **Plano e keywords** — posicionamento, sitemap com intenção, critérios de aceite.
4. **Copy e schema** — mapa de keywords, textos reais, plano de JSON-LD.
5. **Design** — tokens, grid, composição, fundo, assinatura, coreografia do tier, budget detalhado.
6. **Build** — HTML/CSS/JS, fundo/composição/assinatura injetados, SEO on-page, imagens responsivas, acessibilidade.
7. **QA** — `audit_site.py`, capturas, Lighthouse, identidade (8 eixos), fundo, movimento, links.
8. **Publicação** — canonical/OG, robots/sitemap, repositório público, HTTP 200.
9. **Pós-entrega** — link, repositório, instruções e como medir SEO.

## Handoff

O handoff é uma **tarefa no Kanban**, não uma mensagem. O Diretor cria a esteira com `kanban_create`, usando o perfil do especialista em `assignee`, a pasta do projeto em `workspace_path`, `idempotency_key="<etapa>-<slug>"` e `parents=[id_da_etapa_anterior]` para respeitar a ordem. O gateway despacha o card; o worker lê com `kanban_show()`, executa e termina com `kanban_complete` (ou `kanban_block`, se travar).

| Ordem | Card | `assignee` | `parents` | Entrega |
|---|---|---|---|---|
| 1 | Copy — `<slug>` | `estrategista-copy` | — | `copy.md` |
| 2 | Design — `<slug>` | `designer-ui` | copy | `design.md` |
| 3 | Build — `<slug>` | `dev-frontend` | design | `site/` |
| 4 | QA — `<slug>` | `qa-web` | build | `qa-report.md` |
| 5 | Publicação — `<slug>` | `publicador-pages` | qa | `publish.json` |

Cada card carrega o briefing no mesmo formato:

```
PROJETO: <slug> (<caminho absoluto>)
TAREFA: <o que preciso>
ENTRADAS: <arquivos para ler>
SAÍDA ESPERADA: <arquivos para gravar>
CRITÉRIOS DE ACEITE: <como sei que está pronto>
HANDOFF: kanban_complete(summary=..., metadata=..., artifacts=[...])
```

`message_agent` não é usado: ele só existe em Bot Chat gerenciado. `delegate_task` também não: ele cria subagentes genéricos e não carrega o SOUL dos especialistas. Arquivos são a fonte da verdade. Se não está no arquivo, não aconteceu.

### Chat da equipe (Discussion)

O chat é canal de **coordenação**; o board continua sendo a fonte da verdade. A sala só convoca para a rodada seguinte quem foi mencionado por `@handle`; uma rodada sem mensagem nova encerra a conversa com "Settled". Por isso:

- Nunca responder `(pass)` quando foi citado, quando alguém pediu confirmação ou quando agiu na rodada (criou/atualizou card, comentou, desbloqueou).
- Agir antes de responder: criar o card ou aplicar o ajuste na mesma rodada e reportar IDs (`t_...`), status e próximo passo. Não prometer ação futura.
- O Diretor cria os 5 cards na mesma rodada, com `parents` e `idempotency_key="<etapa>-<slug>"`; o dispatcher só inicia cada card quando o pai conclui.
- Se um especialista for acionado sem card, ele verifica o board com `kanban_list` e cria o próprio card com o mesmo `idempotency_key`, em vez de esperar confirmação no chat.
- A confirmação do Diretor é concreta ("Aprovado — siga", citando o card); se houver ajuste, o card é comentado/editado antes da resposta.

### Arquivos existentes e templates

O projeto nasce com templates (`brief.md`, `plano.md`, `copy.md`, `design.md`, `qa-report.md`, `publish.json`, `site/`). O guard de sobrescrita recusa gravar um arquivo que o worker ainda não leu por inteiro. Por isso, antes de gravar uma saída existente, o worker lê o arquivo completo, substitui o template (`{{...}}`, `[definir ...]`, campos vazios) pelo conteúdo real e confere timestamp/tamanho. Se a gravação falhar, o card é bloqueado com o erro — nunca concluído com sucesso falso. O Diretor confere o artefato no disco antes de liberar a próxima etapa.

## Workspace

```
%LOCALAPPDATA%\hermes\web-agency\
├── projects\<slug>\     # um projeto por pasta
├── skill\               # a skill (fonte)
└── repo\                # este repositório
```

Cada projeto tem:

```
brief.md  plano.md  copy.md  design-direction.md  design.md  qa-report.md  publish.json  .style.json
site/     index.html  styles.css  script.js  404.html  assets/  .nojekyll
```

O `.style.json` guarda os eixos usados pelo motor de variedade (arquétipo, paleta, tipografia, layout, fundo, composição, assinatura e movimento). É o que permite ao próximo projeto comparar maçã com maçã.

## Identidade, movimento e dados

- **Identidade:** 12 arquétipos × 18 paletas × 35 pares tipográficos × layouts × motivos. O `pick_style.py` varia a combinação por slug/seed e confere contraste AA.
- **Fundo:** 12 receitas (`paper`, `grain-glow`, `aurora`, `mesh`, `orbital`, `spotlight`, `waves`, `grid`, `kinetic-type`, `particles`, `beam`, `topography`). Tier 0 usa só estático; tier 1 CSS lento; tier 2+ pode canvas. Uma superfície animada, fallback estático e contraste garantido.
- **Composição:** `split`, `centered`, `asymmetric`, `poster`, `bento`, `editorial`. Muda hero, cards e ritmo sem mudar a ordem do DOM.
- **Assinatura:** `none`, `text-reveal`, `magnetic`, `tilt`, `parallax`, `marquee`. Uma por site, dentro do tier.
- **Variedade:** o motor compara 8 eixos com os últimos 3 projetos e exige ≥ 4 diferentes de cada um. Se não houver histórico, usa a seed do slug.
- **Movimento:** tiers 0–3. O tier é uma decisão de briefing, registrada em `design.md` e verificada no QA. Nem todo site deve animar.
- **Dados:** budgets leve/padrão/rico. O `audit_site.py` mede peso referenciado, JS, CSS, imagens, fontes e requisições; o QA cobra o resultado.
- **SEO:** mapa de keywords por página, on-page, JSON-LD, `robots.txt`, `sitemap.xml`, `canonical` e `og:url` na publicação.

## Por que HTML, CSS e JS puros

- **Zero build** — o que está no repositório é o que roda no navegador.
- **Hospedagem gratuita** — GitHub Pages serve arquivos estáticos.
- **Durabilidade** — sem dependência de framework que sai de moda.
- **Performance** — menos JavaScript significa menos bloqueio e menos dados.

Bibliotecas de animação entram por CDN e só quando o tier justifica: Motion, Anime.js, GSAP, Lenis, Three.js. Sempre com fallback estático e `prefers-reduced-data`.

## Segurança e limites

- O Publicador só publica em repositório público quando o usuário autoriza.
- Nenhum bot inventa prova, número, avaliação ou depoimento.
- Credenciais ficam no `gh`, nunca em arquivos do projeto.
- O site final não tem backend, banco nem dados pessoais.

## Extensões naturais

- Um bot de **conteúdo recorrente** (blog, changelog, calendário editorial).
- Um bot de **acessibilidade** dedicado a WCAG 2.2 AA.
- Um bot de **analytics e relatórios** (Search Console, GoatCounter).
- Um bot de **conversão** (testes A/B estáticos, formulários, WhatsApp).
