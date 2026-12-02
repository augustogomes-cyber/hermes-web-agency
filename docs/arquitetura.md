# Arquitetura

## Visão geral

```
Usuário
  │
  ▼
┌──────────────────────────────────────────────────────────┐
│  Diretor de Projeto                                      │
│  briefing · plano · aprovação · entrega                  │
└───────┬───────────────┬───────────────┬──────────────────┘
        │ handoff       │ handoff       │ handoff
        ▼               ▼               ▼
  Estrategista      Designer          Dev Front-end
  de Copy           de UI             (HTML/CSS/JS)
        │               │               │
        └───────────────┴───────┬───────┘
                                ▼
                            QA Web
                          (veredito)
                                │
                                ▼
                     Publicador de Pages
                  (repo público + GitHub Pages)
```

## Por que seis bots

Um agente único tende a pular etapas: escreve o código antes do posicionamento, "aprova" o próprio trabalho, publica sem testar. Separar papéis cria **pontos de controle**:

- O Diretor não pode desenhar — então precisa de um plano.
- O Designer não pode programar — então precisa de um sistema visual.
- O QA não pode editar — então precisa ser honesto.
- O Publicador não pode aprovar — então espera o QA.

## Handoff

Toda passagem usa `message_agent` com o mesmo formato:

```
PROJETO: <slug> (<caminho absoluto>)
TAREFA: <o que preciso>
ENTRADAS: <arquivos para ler>
SAÍDA ESPERADA: <arquivos para gravar>
CRITÉRIOS DE ACEITE: <como sei que está pronto>
```

Arquivos são a fonte da verdade. Se não está no arquivo, não aconteceu.

## Workspace

```
%LOCALAPPDATA%\hermes\web-agency\
├── projects\<slug>\     # um projeto por pasta
├── skill\               # a skill (fonte)
└── repo\                # este repositório
```

Cada projeto tem:

```
brief.md  plano.md  copy.md  design.md  qa-report.md  publish.json
site/     index.html  styles.css  script.js  assets/  .nojekyll
```

## Por que HTML, CSS e JS puros

- **Zero build** — o que está no repositório é o que roda no navegador.
- **Hospedagem gratuita** — GitHub Pages serve arquivos estáticos.
- **Durabilidade** — sem dependência de framework que sai de moda.
- **Performance** — menos JavaScript significa menos bloqueio.

Bibliotecas de animação entram por CDN e só quando necessário: Motion, GSAP, Anime.js, Lenis, Three.js.

## Segurança e limites

- O Publicador só publica em repositório público quando o usuário autoriza.
- Nenhum bot inventa prova, número ou depoimento.
- Credenciais ficam no `gh`, nunca em arquivos do projeto.
- O site final não tem backend, banco nem dados pessoais.

## Extensões naturais

- Um bot de **SEO técnico** (sitemap, schema.org, Core Web Vitals).
- Um bot de **conteúdo recorrente** (blog, changelog).
- Um bot de **acessibilidade** dedicado a WCAG 2.2 AA.
