# Exemplos de projetos

Cada projeto gerado pela agência vive em uma pasta própria, com esta estrutura:

```
<slug>/
├── brief.md          # briefing aprovado
├── plano.md          # plano e critérios de aceite
├── copy.md           # textos e SEO
├── design.md         # sistema visual
├── qa-report.md      # auditoria com veredito
├── publish.json      # repositório e URL publicada
└── site/
    ├── index.html
    ├── styles.css
    ├── script.js
    ├── .nojekyll
    └── assets/
```

Para criar um projeto novo:

```bash
python skill/scripts/new_site.py meu-site
```

O comando copia o `templates/site-starter/` e os templates de documento para a pasta do projeto.

> Os sites de clientes reais não são publicados neste repositório. Aqui ficam apenas o starter e exemplos genéricos.
