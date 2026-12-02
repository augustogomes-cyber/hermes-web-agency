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

> Quero um site para a minha clínica de fisioterapia em Recife. Preciso de uma página com serviços, sobre, depoimentos e um botão de WhatsApp. O tom deve ser calmo e profissional.

O Diretor vai fazer **uma rodada** de perguntas (público, oferta, prazo, referências). Se você não souber algo, ele propõe opções.

## 3. O que acontece depois

| Etapa | Quem | Você vê |
|---|---|---|
| Briefing | Diretor | `brief.md` |
| Plano | Diretor | `plano.md` |
| Copy | Estrategista | `copy.md` |
| Design | Designer | `design.md` |
| Build | Dev | `site/` |
| QA | QA Web | `qa-report.md` |
| Publicação | Publicador | `publish.json` + URL |

Cada etapa termina com um handoff. Você pode pedir para ver qualquer arquivo a qualquer momento.

## 4. Aprovações

Existem três pontos de aprovação:

1. **Plano** — antes do design. Confirme escopo e prazo.
2. **Design** — antes do build. Confirme paleta, tipografia e tom.
3. **Publicação** — depois do QA. Confirme que o conteúdo pode ficar público.

## 5. Publicação

O Publicador:

1. Cria o repositório público `<usuario>/<repo>`.
2. Faz o push de `site/`.
3. Ativa o GitHub Pages no branch `main`.
4. Espera o build e testa a URL.
5. Grava `publish.json`:

```json
{
  "repo": "usuario/meu-site",
  "pages_url": "https://usuario.github.io/meu-site/",
  "status": 200,
  "published_at": "2026-12-02T15:00:00Z"
}
```

## 6. Depois da entrega

Para editar o site:

```bash
git clone https://github.com/<usuario>/<repo>.git
# edite index.html / styles.css
git commit -am "ajuste"
git push
```

O GitHub Pages republica sozinho em ~1 minuto.

## 7. Problemas comuns

**"O site abriu sem CSS."**
Os caminhos precisam ser relativos (`./styles.css`), não absolutos (`/styles.css`), quando o site está em subpasta.

**"A página ficou em branco."**
Confira o console do navegador. Quase sempre é um erro de JavaScript ou um `defer` faltando.

**"O Pages não ativou."**
O repositório precisa ser público. Verifique em *Settings → Pages* se o branch é `main` e a pasta é `/ (root)`.

**"O link dá 404."**
O primeiro build leva de 30 s a 2 min. Se persistir, confira se existe `index.html` na raiz do branch publicado.
