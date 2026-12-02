# Recursos gratuitos para sites (com licença)

Confira sempre a licença no momento do uso: termos mudam. Para uso comercial, prefira CC0, MIT, OFL ou licenças explícitas que permitam uso comercial.

## Fontes

| Fonte | Licença | Observação |
|---|---|---|
| [Google Fonts](https://fonts.google.com/) | OFL/Apache | Milhares de famílias; use `font-display: swap` |
| [Fontshare](https://www.fontshare.com/) | Free para uso pessoal e comercial | Fontes com personalidade |
| [Font Squirrel](https://www.fontsquirrel.com/) | Varia | Filtre por "100% free" |
| [Open Foundry](https://open-foundry.com/) | Varia | Curadoria de fontes abertas |
| [Velvetyne](https://velvetyne.fr/) | Varia | Experimentais |
| [The League of Moveable Type](https://www.theleagueofmoveabletype.com/) | OFL | Clássicas abertas |

Dica: duas famílias, no máximo 4 pesos. Variável > estática. Prefira self-host quando a licença permitir; Google Fonts via `<link>` é aceitável.

## Imagens

| Fonte | Licença | Observação |
|---|---|---|
| [Unsplash](https://unsplash.com/) | Unsplash License | Uso comercial permitido; não revenda como banco |
| [Pexels](https://www.pexels.com/) | Pexels License | Similar |
| [Pixabay](https://pixabay.com/) | Pixabay License | Similar |
| [Openverse](https://openverse.org/) | CC variada | Filtre por licença |
| [Wikimedia Commons](https://commons.wikimedia.org/) | CC variada | Verifique atribuição |
| [NASA Image Library](https://images.nasa.gov/) | Domínio público | Espaço, terra, ciência |

Sempre: baixe, comprima (Squoosh/TinyPNG), converta para WebP/AVIF, defina `width`/`height` e `alt`.

## Ícones

| Fonte | Licença |
|---|---|
| [Lucide](https://lucide.dev/) | ISC |
| [Phosphor](https://phosphoricons.com/) | MIT |
| [Heroicons](https://heroicons.com/) | MIT |
| [Tabler Icons](https://tabler.io/icons) | MIT |
| [Iconoir](https://iconoir.com/) | MIT |
| [Simple Icons](https://simpleicons.org/) | CC0 (marcas) |
| [Feather](https://feathericons.com/) | MIT |

Use um conjunto só. Exporte SVG inline para controlar cor e tamanho.

## Ilustrações

| Fonte | Licença |
|---|---|
| [unDraw](https://undraw.co/) | Uso livre, sem atribuição |
| [Storyset](https://storyset.com/) | Free com atribuição |
| [Open Peeps](https://www.openpeeps.com/) | CC0 |
| [Humaaans](https://www.humaaans.com/) | CC BY 4.0 |
| [SVGRepo](https://www.svgrepo.com/) | Varia |
| [Blush](https://blush.design/) | Free tier |

## Fundos, formas e texturas

- [Haikei](https://haikei.app/) — blobs, ondas, malhas, grain (SVG).
- [SVG Backgrounds](https://www.svgbackgrounds.com/) — padrões.
- [Hero Patterns](https://heropatterns.com/) — padrões SVG.
- [CSS Gradient](https://cssgradient.io/) — gradientes.
- [Mesh Gradient Generator](https://meshgradient.com/) — malhas.
- [Noise & gradient](https://grainy-gradients.vercel.app/) — grain.
- [Coolors](https://coolors.co/) — paletas.
- [Realtime Colors](https://realtimecolors.com/) — testar paleta em UI real.
- [OKLCH Color Picker](https://oklch.com/) — cor perceptualmente uniforme.
- [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/) — contraste.
- [APCA Contrast](https://www.myndex.com/APCA/) — contraste moderno.

## Ferramentas

| Ferramenta | Uso |
|---|---|
| [Figma](https://www.figma.com/) | Design (free tier) |
| [Penpot](https://penpot.app/) | Alternativa open source |
| [Excalidraw](https://excalidraw.com/) | Wireframes rápidos |
| [Squoosh](https://squoosh.app/) | Compressão de imagem |
| [TinyPNG](https://tinypng.com/) | Compressão |
| [SVGOMG](https://jakearchibald.github.io/svgomg/) | Otimizar SVG |
| [Can I Use](https://caniuse.com/) | Suporte de recursos |
| [Baseline](https://web-platform-dx.github.io/web-features/) | Status de recursos web |
| [Lighthouse](https://developer.chrome.com/docs/lighthouse/overview/) | Auditoria |
| [PageSpeed Insights](https://pagespeed.web.dev/) | Performance real |
| [WAVE](https://wave.webaim.org/) | Acessibilidade |
| [axe DevTools](https://www.deque.com/axe/devtools/) | Acessibilidade |
| [Responsively](https://responsively.app/) | Testar vários tamanhos |
| [Polypane](https://polypane.app/) | Navegador de desenvolvimento (free trial) |

## Hospedagem grátis

| Serviço | Free tier | Observação |
|---|---|---|
| **GitHub Pages** | Sim, repo público | 1 GB, 100 GB/mês, sem backend |
| Cloudflare Pages | Sim | Builds e funções no free tier |
| Netlify | Sim | Formulários e funções com limite |
| Vercel | Sim | Ótimo para Next.js |
| Surge | Sim | Deploy estático rápido |

Para o fluxo deste projeto, use **GitHub Pages**: é grátis, público, versionado e o bot consegue publicar sozinho.

## Formulários sem backend

| Serviço | Free tier |
|---|---|
| [Formspree](https://formspree.io/) | 50 envios/mês |
| [Web3Forms](https://web3forms.com/) | 250 envios/mês |
| [Basin](https://usebasin.com/) | 100 envios/mês |
| [Getform](https://getform.io/) | 50 envios/mês |

Alternativa: `mailto:` com aviso claro. Nunca finja que o formulário envia se não envia.

## Analytics sem cookie

- [GoatCounter](https://www.goatcounter.com/) — grátis para uso não comercial.
- [Umami](https://umami.is/) — open source, self-host grátis.
- [Plausible](https://plausible.io/) — pago, mas leve e privacy-first.
- [Cloudflare Web Analytics](https://www.cloudflare.com/web-analytics/) — grátis.

## CI e deploy

- GitHub Actions é grátis para repositórios públicos.
- Para Pages, o fluxo mais simples é branch `main` + pasta `/` (sem Actions).
- Se precisar de build (Vite, Astro, Next export), use o workflow oficial `actions/upload-pages-artifact` + `actions/deploy-pages`.

## Imagens e IA grátis

- Geração de imagem: free tiers de provedores (verifique licença de uso comercial).
- [Pollinations](https://pollinations.ai/) — geração aberta.
- [Hugging Face Spaces](https://huggingface.co/spaces) — demos e modelos.
- Para este projeto, prefira foto/ilustração com licença clara a imagem gerada sem certeza de licença.

## Checklist de licença

- [ ] A licença permite uso comercial?
- [ ] Precisa de atribuição? Se sim, onde?
- [ ] Posso modificar?
- [ ] Posso hospedar no meu domínio?
- [ ] A fonte/imagem está creditada no README ou no site?
- [ ] Guardei o link da licença e a data de download?
