# Exemplos de projetos

Cada projeto gerado pela agência vive em uma pasta própria, com esta estrutura:

```
<slug>/
├── brief.md          # briefing aprovado
├── plano.md          # plano e critérios de aceite
├── copy.md           # textos e SEO
├── design-direction.md
├── design.md         # sistema visual
├── storyboard.md     # tier 3: 5 cenas, câmera, estados, fallbacks
├── prompt-3d.md      # tier 3: prompt detalhado do build
├── qa-report.md      # auditoria com veredito
├── publish.json      # repositório e URL publicada
├── site/
│   ├── index.html
│   ├── styles.css
│   ├── script.js
│   ├── scene.js      # tier 3 (opcional)
│   ├── 404.html
│   ├── .nojekyll
│   └── assets/
└── qa-scroll/        # tier 3: capturas 0/25/50/75/100 em 390/1280
```

Para criar um projeto novo:

```bash
python skill/scripts/new_site.py meu-site
```

O comando copia o `templates/site-starter/` e os templates de documento para a pasta do projeto.

> Os sites de clientes reais não são publicados neste repositório. Aqui ficam apenas o starter e exemplos genéricos.
