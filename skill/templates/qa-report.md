# QA Report — {{NOME_DO_PROJETO}}

- Data:
- URL publicada:
- Repositório:
- Responsável:
- Veredito: **Aprovado / Aprovado com ressalvas / Reprovado**
- Tier de movimento: {{MOTION_TIER}}
- Budget de dados: {{DATA_BUDGET}}
- Palavra-chave principal: {{KEYWORD}}

## 1. Resumo

- P0 abertos:
- P1 abertos:
- P2 abertos:
- O que foi testado:
- O que não foi testado:

## 2. Métricas

| Métrica | Medido | Budget/meta | Status |
|---|---|---|---|
| Peso total (raw) |  | {{DATA_BUDGET}} |  |
| JS |  |  |  |
| CSS |  |  |  |
| Imagens |  |  |  |
| Requisições |  |  |  |
| LCP mobile |  | < 2,5 s |  |
| CLS |  | < 0,1 |  |
| INP |  | < 200 ms |  |
| Lighthouse Performance |  | ≥ 90 |  |
| Lighthouse Acessibilidade |  | ≥ 90 |  |
| Lighthouse SEO |  | ≥ 90 |  |

## 3. Evidências

| Item | Resultado | Evidência |
|---|---|---|
| Desktop 1280 |  | print |
| Mobile 375 |  | print |
| Dark mode |  | print |
| Teclado |  | descrição |
| Lighthouse mobile |  | JSON/print |
| Links |  | lista |
| `audit_site.py` |  | JSON |

## 4. SEO

- [ ] `title` único, 50–60 caracteres, com a principal.
- [ ] `description` única, 140–160, com promessa e CTA.
- [ ] Um `<h1>` com a principal; H2 com dúvidas reais.
- [ ] Principal no primeiro parágrafo, sem stuffing.
- [ ] `canonical` absoluto e autorreferente.
- [ ] OG (`title`, `description`, `image`, `url`, `type`) e Twitter Card.
- [ ] JSON-LD válido (Organization/LocalBusiness/Service/FAQPage quando aplicável).
- [ ] Sem `aggregateRating` inventado.
- [ ] `robots.txt` com `Allow` e `Sitemap:`.
- [ ] `sitemap.xml` com todas as páginas indexáveis.
- [ ] `404.html` personalizado.
- [ ] Links internos com âncora descritiva.
- [ ] `alt` específico; sem keyword stuffing em todas as imagens.
- [ ] SEO local (NAP, cidade, Google Business Profile) quando aplicável.

## 5. Performance e dados

- [ ] Peso dentro do budget.
- [ ] Hero ≤ 200 KB e com `fetchpriority="high"`.
- [ ] Imagens em AVIF/WebP com `srcset`/`sizes`.
- [ ] `loading="lazy"` fora do hero.
- [ ] Fontes com `swap`, no máximo 2 famílias.
- [ ] JS com `defer`/`module`; libs condicionais.
- [ ] Sem `@import` no CSS.
- [ ] Sem autoplay de vídeo com som.
- [ ] `prefers-reduced-data` / `Save-Data` tratados.
- [ ] Sem terceiro sem justificativa.
- [ ] Console sem erros.
- [ ] Testado em 4G e CPU 4×.

## 6. Movimento

- [ ] `data-motion` no `<html>` corresponde ao tier aprovado.
- [ ] Tier 0: sem animação de entrada, sem lib.
- [ ] Tier 1: só CSS/IntersectionObserver, sem lib.
- [ ] Tier 2: no máximo 1 lib leve, carregada com moderação.
- [ ] Tier 3: lib após LCP, fallback estático, `prefers-reduced-data`.
- [ ] `prefers-reduced-motion` desliga entrada, parallax e marquee.
- [ ] Sem scroll hijack, sem autoplay com som, sem animação de 2 s no hover.
- [ ] 60 fps no celular (ou justificativa).

## 7. Identidade

- [ ] Conceito identificável em 3 segundos.
- [ ] Arquétipo, paleta, tipografia, layout e motivo não repetem o último projeto.
- [ ] Paleta com no máximo 5 cores + acento.
- [ ] Tipografia com no máximo 2 famílias.
- [ ] Um motivo gráfico de assinatura repetido com moderação.
- [ ] Imagens com tratamento coerente.
- [ ] Nada de gradiente roxo genérico, Inter + verde default ou cartões iguais em tudo.
- [ ] O site não parece o mesmo template dos anteriores.

## 8. Problemas

| # | Severidade | Onde | Problema | Correção sugerida | Status |
|---|---|---|---|---|---|
| 1 | P0 |  |  |  | aberto |
| 2 | P1 |  |  |  | aberto |

## 9. Checklist rápido

- [ ] Conteúdo sem placeholder e sem prova inventada.
- [ ] Responsivo 320–1440.
- [ ] Acessibilidade AA.
- [ ] SEO on-page e técnico.
- [ ] Performance dentro do budget.
- [ ] Movimento no tier aprovado.
- [ ] Identidade própria.
- [ ] Links e formulário.
- [ ] `.nojekyll` e caminhos relativos.
- [ ] Publicado e HTTP 200; robots/sitemap 200.

## 10. Conclusão

[Uma frase com o veredito e o próximo passo.]
