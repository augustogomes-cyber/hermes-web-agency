# Plano — {{NOME_DO_PROJETO}}

## 1. Posicionamento

**Para** [público] **que** [dor], **o** [marca] **é** [categoria] **que** [benefício principal], **porque** [prova/diferencial].

## 2. Promessa principal (H1)

> [Frase curta, específica, com benefício ou tensão.]

## 3. Sitemap e intenção de busca

| Página | Objetivo | Intenção | Palavra-chave principal | CTA | Prioridade |
|---|---|---|---|---|---|
| Home | Explicar oferta e converter | comercial/local | {{KEYWORD}} | WhatsApp/Orçamento | P0 |
| Sobre | Gerar confiança | navegacional |  | Conhecer serviços | P1 |
| Serviços | Detalhar oferta | comercial |  | Pedir proposta | P0 |
| Contato | Facilitar contato | transacional |  | Enviar mensagem | P0 |

## 4. Narrativa da home

1. Hero: promessa + prova + CTA.
2. Problema: o que dói hoje.
3. Solução: como a marca resolve.
4. Como funciona: 3 passos.
5. Provas: números, depoimentos, logos.
6. Oferta: o que está incluído.
7. Objeções: FAQ.
8. CTA final.

> Adapte a ordem ao negócio. Nem todo site precisa começar pelo problema.

## 5. Direção de arte

- Arquétipo: {{SUGGESTED_ARCHETYPE}}
- Conceito: {{CONCEPT}}
- Paleta: {{PALETTE_NAME}}
- Tipografia: {{TYPE_PAIR}}
- Movimento: tier {{MOTION_TIER}} — {{MOTION_SIGNATURE}}
- Budget de dados: {{DATA_BUDGET}}
- Referência completa: `design-direction.md`

## 6. Escopo

### Inclui

- [ ] Design e desenvolvimento das páginas acima
- [ ] Identidade visual própria (não template)
- [ ] Responsivo (320–1440 px)
- [ ] Acessibilidade AA
- [ ] SEO on-page: title, description, canonical, OG, headings, links internos
- [ ] JSON-LD quando aplicável
- [ ] `robots.txt` e `sitemap.xml` na publicação
- [ ] Movimento tier {{MOTION_TIER}} com `prefers-reduced-motion`
- [ ] Budget de dados {{DATA_BUDGET}}
- [ ] Publicação no GitHub Pages
- [ ] 1 rodada de ajustes

### Não inclui

- Conteúdo fotográfico profissional
- Copy além do escopo
- Integrações pagas
- Manutenção contínua
- Garantia de posição no Google

## 7. Cronograma

| Etapa | Responsável | Prazo |
|---|---|---|
| Briefing | diretor-projeto | D0 |
| Pesquisa + copy | estrategista-copy | D1 |
| Direção de arte | designer-ui | D2 |
| Build | dev-frontend | D3–D4 |
| QA | qa-web | D5 |
| Publicação | publicador-pages | D5 |

## 8. Riscos

| Risco | Impacto | Mitigação |
|---|---|---|
| Conteúdo atrasado | Atraso no build | Usar copy provisória aprovada |
| Referência irrealista | Retrabalho | Alinhar conceito antes do design |
| Fotos ruins | Visual fraco | Banco de imagens com licença |
| Budget estourado | Site lento | Definir budget antes do build e medir |
| SEO genérico | Pouco tráfego | Mapa de keywords por intenção |
| Movimento excessivo | Performance/acessibilidade | Tier definido no briefing |

## 9. Critérios de aceite

- [ ] Briefing e plano aprovados pelo cliente.
- [ ] Copy revisada, com mapa de keywords.
- [ ] Direção de arte única e registrada.
- [ ] Design aprovado.
- [ ] QA sem P0/P1.
- [ ] `audit_site.py` aprovado com `--keyword`, `--budget` e `--motion`.
- [ ] Lighthouse mobile ≥ 90 em Performance, Acessibilidade e SEO.
- [ ] Publicado e verificado (HTTP 200, robots e sitemap).
- [ ] Link e instruções entregues.
