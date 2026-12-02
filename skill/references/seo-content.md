# SEO e conteúdo: ser encontrado e ser escolhido

SEO não é uma lista de meta tags no fim do projeto. É a combinação de **intenção de busca**, conteúdo real, estrutura técnica e velocidade. Este documento cobre o que a agência faz antes, durante e depois do build.

## 1. Princípios

- **Uma página, uma intenção.** Não tente rankear para tudo na mesma URL.
- **Conteúdo antes de keyword.** Primeiro resolva a dúvida do visitante; depois encaixe o termo.
- **Especificidade vence.** "Clínica odontológica em Boa Viagem" > "odontologia de excelência".
- **Nunca invente volume de busca, posição, prêmio ou avaliação.**
- **SEO técnico é higiene.** Se o site não carrega, não indexa, não converte.

## 2. Pesquisa de palavras-chave (30–60 min)

### 2.1 Sementes

Liste 5–10 termos que o cliente usaria para descrever o negócio. Exemplo para uma clínica:

- clínica odontológica
- dentista
- implante dentário
- clareamento dental
- ortodontia
- dor de dente
- Boa Viagem / Recife

### 2.2 Expansão gratuita

| Fonte | O que extrair |
|---|---|
| Google Autocomplete | sugestões reais de quem digita |
| "As pessoas também perguntam" | perguntas e objeções |
| Pesquisas relacionadas | termos adjacentes |
| Google Trends | sazonalidade e comparação |
| Bing Webmaster Tools | pesquisa de palavras-chave gratuita |
| Google Search Console | termos que já trazem impressões (se o cliente tiver) |
| Concorrentes | títulos, H2, páginas que rankeiam |
| Reddit / fóruns / comentários | linguagem real do público |
| YouTube autocomplete | dúvidas em formato de pergunta |

### 2.3 Classificação de intenção

| Intenção | Exemplo | Página |
|---|---|---|
| Informacional | "o que é implante dentário" | artigo/FAQ |
| Comercial | "melhor clínica odontológica em Boa Viagem" | home/serviço |
| Transacional | "agendar consulta dentista" | contato/agendamento |
| Navegacional | "Clínica Vida Recife" | home |
| Local | "dentista perto de mim" | home + Google Business Profile |

### 2.4 Long tail

Prefira 10 termos específicos a 1 termo genérico. Exemplos:

- "implante dentário unitário preço Recife"
- "clareamento dental a laser dói"
- "ortodontia invisível para adultos Recife"
- "dentista que atende convênio em Boa Viagem"

### 2.5 Concorrência

Abra os 3 primeiros resultados para o termo principal e responda:

- O que eles têm que o cliente não tem? (prova, preço, agenda, conteúdo)
- Qual é o formato? (página de serviço, lista, vídeo, mapa)
- O que está faltando? (transparência, FAQ, fotos reais, especialista)
- Dá para ser melhor em algo concreto? Se não, escolha outro termo.

## 3. Mapa de palavras-chave

Preencha em `copy.md` antes de escrever:

| Página | Intenção | Principal | Secundárias | Título (50–60) | H1 | CTA |
|---|---|---|---|---|---|---|
| Home | comercial/local | dentista em Boa Viagem | clínica odontológica Recife; implante; clareamento | Dentista em Boa Viagem \| Clínica Vida | Dentista em Boa Viagem para toda a família | Agendar avaliação |
| Implantes | transacional | implante dentário Recife | implante unitário; preço; recuperação | Implante Dentário no Recife \| Clínica Vida | Implante dentário com planejamento digital | Falar com especialista |
| Clareamento | comercial | clareamento dental Recife | a laser; caseiro; quanto custa | Clareamento Dental no Recife \| Clínica Vida | Clareamento dental seguro, sem exageros | Ver opções |

Regras:

- A principal aparece no `title`, no `H1`, na `description` e no primeiro parágrafo — sem repetir em cada frase.
- Secundárias aparecem em H2, FAQ, alt e links internos.
- Densidade natural: 0,5%–2% do texto. Acima de 3% cheira a spam.
- Não canibalize: cada página tem uma principal diferente.

## 4. On-page

### Título

- 50–60 caracteres.
- Fórmula: `principal + diferencial + marca`.
- Sem "bem-vindo", "home", "site oficial".
- Único por página.

### Meta description

- 140–160 caracteres.
- Promessa + prova + CTA.
- Não é fator de ranking direto, mas decide o clique.
- Única por página.

### Headings

- Um `<h1>` por página, com a principal.
- H2 para seções; H3 para detalhes.
- Não pule níveis.
- H2 pode ser pergunta real do público.

### Primeiro parágrafo

- Responda à intenção em 2–3 frases.
- Inclua a principal naturalmente.
- Não comece com "No mundo digital de hoje".

### Links internos

- Âncora descritiva: "veja como funciona o implante", não "clique aqui".
- 2–5 links internos por página.
- Aponte para a página de serviço, não só para a home.
- Links externos para fontes confiáveis quando citar dado.

### Imagens

- `alt` descritivo e específico; não repita keyword em todas.
- Nome do arquivo: `implante-dentario-recipe.jpg`, não `IMG_2034.jpg`.
- `width`/`height` para não quebrar o layout.
- WebP/AVIF e `srcset`.

### URL

- Curta, em minúsculas, com hífen: `/implante-dentario-recife/`.
- Sem `index.html` desnecessário.
- Sem parâmetros de sessão.

## 5. SEO local

Se o negócio atende uma cidade/região:

- [ ] Nome, endereço e telefone (NAP) idênticos no site, no Google Business Profile e nas redes.
- [ ] Cidade e bairro no `title`, no H1 e no rodapé.
- [ ] `LocalBusiness` em JSON-LD com endereço, telefone, horário e área atendida.
- [ ] Google Business Profile reivindicado e atualizado (fotos, horário, serviços).
- [ ] Mapa incorporado com `loading="lazy"` (não no hero).
- [ ] Página de cada serviço + cidade **só se houver conteúdo real**; não crie dezenas de páginas vazias.
- [ ] Depoimentos reais com nome (com autorização).
- [ ] Link para rota no Google Maps.

## 6. Dados estruturados (JSON-LD)

Sempre que fizer sentido. Nunca invente avaliações, preços ou disponibilidade.

### Organization

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Clínica Vida",
  "url": "https://exemplo.com/",
  "logo": "https://exemplo.com/assets/logo.png",
  "sameAs": ["https://instagram.com/...", "https://linkedin.com/..."]
}
</script>
```

### LocalBusiness

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Dentist",
  "name": "Clínica Vida",
  "url": "https://exemplo.com/",
  "telephone": "+55-81-99999-9999",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "Rua Exemplo, 123",
    "addressLocality": "Recife",
    "addressRegion": "PE",
    "postalCode": "51020-000",
    "addressCountry": "BR"
  },
  "areaServed": "Recife",
  "openingHoursSpecification": [{
    "@type": "OpeningHoursSpecification",
    "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
    "opens": "08:00",
    "closes": "18:00"
  }]
}
</script>
```

### Service

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Service",
  "name": "Implante dentário",
  "provider": { "@type": "Dentist", "name": "Clínica Vida" },
  "areaServed": "Recife",
  "description": "Implante com planejamento digital e acompanhamento."
}
</script>
```

### FAQPage

Use apenas perguntas e respostas que aparecem visivelmente na página.

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [{
    "@type": "Question",
    "name": "Implante dentário dói?",
    "acceptedAnswer": { "@type": "Answer", "text": "O procedimento é feito com anestesia local..." }
  }]
}
</script>
```

### BreadcrumbList

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Home", "item": "https://exemplo.com/" },
    { "@type": "ListItem", "position": 2, "name": "Implantes", "item": "https://exemplo.com/implantes/" }
  ]
}
</script>
```

### Article / Product

- `Article`: `headline`, `author`, `datePublished`, `dateModified`, `image`.
- `Product`: `name`, `image`, `description`, `offers` (preço real). **Não** inclua `aggregateRating` sem avaliações reais.

Valide em <https://validator.schema.org/> e <https://search.google.com/test/rich-results>.

## 7. SEO técnico

- [ ] `lang="pt-BR"` no `<html>`.
- [ ] `canonical` absoluto e autorreferente.
- [ ] `meta name="robots"` sem `noindex` em produção.
- [ ] `robots.txt` com `Allow: /` e `Sitemap:`.
- [ ] `sitemap.xml` com todas as páginas indexáveis.
- [ ] `404.html` personalizado.
- [ ] HTTPS (GitHub Pages já fornece).
- [ ] Mobile-first e sem rolagem horizontal.
- [ ] URLs limpas e links internos funcionando.
- [ ] Open Graph (`og:title`, `og:description`, `og:image`, `og:url`, `og:type`).
- [ ] Twitter Card (`summary_large_image`).
- [ ] Favicon e `apple-touch-icon`.
- [ ] `hreflang` se houver mais de um idioma.
- [ ] Página rápida: LCP < 2,5 s, CLS < 0,1, INP < 200 ms.

O `publish_pages.py` injeta `canonical`, `og:url` e gera `robots.txt`/`sitemap.xml` com a URL final. Ainda assim, confira.

## 8. Conteúdo que sustenta o ranking (E-E-A-T)

- **Experiência:** mostre bastidores, fotos reais, casos, antes/depois.
- **Especialidade:** nome e credencial de quem assina; explique o método.
- **Autoridade:** prêmios, certificações, parceiros, imprensa (só se verdadeiro).
- **Confiança:** endereço, telefone, política de privacidade, termos, prazos, garantia.
- **Atualização:** data de revisão em artigos; conteúdo velho perde espaço.
- **FAQ real:** perguntas de atendimento, não perguntas inventadas para keyword.

## 9. Medição

- **Google Search Console:** impressões, cliques, CTR, posição média, consultas.
- **Bing Webmaster Tools:** complementar.
- **Analytics leve:** GoatCounter, Umami ou Cloudflare Web Analytics.
- **Rank tracking:** opcional; não prometa posição.
- **Relatório mensal:** 5 métricas + 3 ações, não 30 gráficos.

Sem Search Console, o SEO fica cego. Peça acesso ou instale a verificação por DNS/HTML.

## 10. Checklist rápido

- [ ] Principal definida com intenção e volume qualitativo.
- [ ] Mapa de keywords por página.
- [ ] `title` e `description` únicos.
- [ ] H1 com a principal; H2 com dúvidas reais.
- [ ] Primeiro parágrafo responde à intenção.
- [ ] Links internos descritivos.
- [ ] `alt` específico.
- [ ] `canonical`, OG e Twitter Card.
- [ ] JSON-LD válido (quando aplicável).
- [ ] `robots.txt` e `sitemap.xml`.
- [ ] `404.html`.
- [ ] Local SEO (se aplicável).
- [ ] Search Console configurado.
- [ ] Sem keyword stuffing, prova inventada ou página vazia.

## 11. Anti-padrões

- Mesma `description` em todas as páginas.
- Título "Home | Empresa".
- Keyword repetida em cada frase.
- Página de cidade sem conteúdo local real.
- Avaliações inventadas no JSON-LD.
- Texto escondido para robôs.
- Conteúdo duplicado entre páginas.
- Dezenas de páginas finas para "rankear".
- Prometer 1º lugar no Google.
- Publicar e nunca medir.
