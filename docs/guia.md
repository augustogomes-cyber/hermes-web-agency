# Guia de uso

Como pedir um site para a agência e o que esperar em cada etapa.

## 1. Antes de começar

Você precisa de:

- Hermes instalado e funcionando.
- Os 9 perfis (6 de site + 3 de vídeo) com a skill `web-agency` instalada.
- `git` disponível.
- GitHub CLI autenticado: `gh auth login --web`.

Para instalar o `gh` sem admin:

```bash
python skill/scripts/install_gh.py
"%LOCALAPPDATA%\hermes\tools\gh\bin\gh.exe" auth login --web
"%LOCALAPPDATA%\hermes\tools\gh\bin\gh.exe" auth setup-git
```

## 2. O pedido

Abra o chat com o **Diretor de Projeto** e descreva o site em linguagem normal. Exemplo:

> Quero um site para a minha clínica de fisioterapia em Recife. Preciso de uma página com serviços, sobre, depoimentos e um botão de WhatsApp. O tom deve ser calmo e profissional. Não quero animação exagerada.

O Diretor vai fazer **uma rodada** de perguntas:

- público, oferta, prazo e referências;
- **movimento:** tier 0 (estático), 1 (sutil), 2 (expressivo) ou 3 (cinematográfico);
- **dados:** budget leve, padrão ou rico;
- **SEO:** palavra-chave principal, cidade/região e termos de busca;
- **identidade:** 3 adjetivos, nível de ousadia e o que **não** quer parecer.

Se você não souber algo, ele propõe opções.

## 3. O que acontece depois

| Etapa | Quem | Você vê |
|---|---|---|
| Briefing | Diretor | `brief.md` |
| Direção de arte | Diretor + `pick_style.py` | `design-direction.md` |
| Plano e keywords | Diretor + Estrategista | `plano.md` |
| Copy e schema | Estrategista | `copy.md` |
| Design | Designer | `design.md` |
| Build | Dev | `site/` |
| QA | QA Web | `qa-report.md` |
| Publicação | Publicador | `publish.json` + URL |

Cada etapa termina com um handoff. Você pode pedir para ver qualquer arquivo a qualquer momento.

## 4. Aprovações

Existem três pontos de aprovação:

1. **Plano e direção** — antes do design. Confirme escopo, prazo, arquétipo, paleta e tier de movimento.
2. **Design** — antes do build. Confirme tipografia, layout, componentes e budget de dados.
3. **Publicação** — depois do QA. Confirme que o conteúdo pode ficar público.

## 5. Movimento: escolha uma opção

| Tier | O que é | Quando faz sentido |
|---|---|---|
| **0** | Sem animação de entrada; só foco e hover | institucional, jurídico, público conservador, 3G |
| **1** | Fade/translate curto, stagger discreto, CSS puro | maioria dos negócios; padrão seguro |
| **2** | Scroll-driven, marquee, tilt, contador, uma lib leve | produto, cultura, food, portfólio |
| **3** | Cenas pinadas, scrub, parallax, GSAP/Three | lançamento, festival, moda, experiência |

Você pode mudar de ideia antes do design. Depois do build, mudar o tier é retrabalho.

## 6. Orçamento de dados

| Budget | Total | Quando usar |
|---|---|---|
| Leve | ≤700 KB | 3G, público amplo, institucional, minimal |
| Padrão | ≤1,8 MB | maioria dos sites |
| Rico | ≤4 MB | campanha, portfólio visual, tier 3 |

O budget é medido no QA. Se estourar, o Dev otimiza imagens, fontes ou JS antes de publicar.

## 7. Publicação

O Publicador:

1. Confere o QA aprovado.
2. Injeta `canonical` e `og:url` absolutos em cada página.
3. Gera `robots.txt` e `sitemap.xml` com a URL final.
4. Cria o repositório público `<usuario>/<repo>`.
5. Faz o push de `site/`.
6. Ativa o GitHub Pages no branch `main`.
7. Espera o build e testa a home, o `robots.txt` e o `sitemap.xml`.
8. Grava `publish.json`:

```json
{
  "repo": "usuario/meu-site",
  "repo_url": "https://github.com/usuario/meu-site",
  "pages_url": "https://usuario.github.io/meu-site/",
  "status": "published",
  "verified_http_200": true,
  "verified": {
    "home": true,
    "robots": true,
    "sitemap": true
  },
  "seo": {
    "base_url": "https://usuario.github.io/meu-site/",
    "pages_indexable": 4,
    "robots": "https://usuario.github.io/meu-site/robots.txt",
    "sitemap": "https://usuario.github.io/meu-site/sitemap.xml"
  }
}
```

## 8. Depois da entrega

Para editar o site:

```bash
git clone https://github.com/<usuario>/<repo>.git
# edite index.html / styles.css
git commit -am "ajuste"
git push
```

O GitHub Pages republica sozinho em ~1 minuto.

Para medir SEO:

1. Abra o [Google Search Console](https://search.google.com/search-console).
2. Adicione a propriedade pelo prefixo da URL ou por DNS.
3. Envie `https://<usuario>.github.io/<repo>/sitemap.xml`.
4. Acompanhe impressões, cliques, CTR e posição média.

## 9. Problemas comuns

**"O site abriu sem CSS."**
Os caminhos precisam ser relativos (`./styles.css`), não absolutos (`/styles.css`), quando o site está em subpasta.

**"A página ficou em branco."**
Confira o console do navegador. Quase sempre é um erro de JavaScript ou um `defer` faltando.

**"O Pages não ativou."**
O repositório precisa ser público. Verifique em *Settings → Pages* se o branch é `main` e a pasta é `/ (root)`.

**"O link dá 404."**
O primeiro build leva de 30 s a 2 min. Se persistir, confira se existe `index.html` na raiz do branch publicado.

**"O canonical está apontando para o lugar errado."**
Se você usa domínio próprio, publique com `--base-url https://seudominio.com/`.

**"O site ficou parecido com o anterior."**
O QA deve reprovar. Rode o `pick_style.py` com outro arquétipo/seed e refaça a direção antes do build.

**"Ficou pesado no celular."**
Veja o budget no `qa-report.md`. O primeiro suspeito é imagem de hero, fonte com muitos pesos ou lib de animação desnecessária.
