# Prompt 3D — {{PROJETO}}

> Prompt detalhado no espírito do Scrolltide, adaptado para a nossa stack. Preencha os blocos e entregue ao dev junto com `storyboard.md` e `design.md`. Não peça "um site 3D bonito"; peça uma cena específica com critérios verificáveis.

---

## 1. Papel

Você é **diretor de arte e engenheiro front-end**. Vai construir uma página estática, cinematográfica e dirigida pelo scroll, que funciona no GitHub Pages sem build, sem Node e sem framework. Priorize narrativa, legibilidade e performance; o 3D é meio, não fim.

## 2. Produto e público

- **Produto:** {{o que é, em uma frase}}
- **Público:** {{quem é, em que dispositivo chega, o que teme, o que deseja}}
- **Oferta:** {{o que o visitante ganha}}
- **Emoção:** {{3 adjetivos}}
- **O que não pode parecer:** {{clichês a evitar}}

## 3. Direção de arte

- **Paleta:** {{5 cores + acento, com hex/OKLCH; contraste AA}}
- **Tipografia:** {{2 famílias no máximo; display + texto; pesos}}
- **Luz:** {{dura/suave; direção; cor}}
- **Textura:** {{grão, linhas, vidro, metal, papel}}
- **Composição:** {{split, centered, asymmetric, poster, bento, editorial}}
- **Assinatura:** {{um gesto; dentro do tier}}
- **Referências de princípio:** {{3 referências e o porquê — sem copiar assets}}

## 4. Scroll moment

> Quando o visitante rola, **{{elemento}}** **{{transformação}}**, revelando **{{mensagem}}**.

- **Faixa:** {{35–60%}} do scroll da cena.
- **Duração:** {{2–4}} alturas de viewport.
- **O que o visitante deve sentir:** {{emoção}}.
- **Como saber que funcionou:** {{critério observável no checkpoint 50%}}.

## 5. Storyboard

| # | Scroll | Cena | Câmera/objeto | Copy | Fallback |
|---|---|---|---|---|---|
| 1 | 0–15% | {{hero}} | {{estado inicial}} | {{H1/CTA}} | {{pôster}} |
| 2 | 15–35% | {{tensão}} | {{movimento}} | {{H2}} | {{frame}} |
| 3 | 35–60% | {{transformação}} | {{scroll moment}} | {{frase}} | {{frame}} |
| 4 | 60–85% | {{prova}} | {{recuo}} | {{prova}} | {{frame}} |
| 5 | 85–100% | {{CTA}} | {{resolução}} | {{CTA}} | {{pôster}} |

## 6. Restrições técnicas

- HTML5 semântico, CSS em camadas e JavaScript puro. **Sem** Next.js, React, Tailwind, Framer Motion, Node, npm ou Vercel.
- Three.js **somente** se a receita exigir, via CDN com versão pinada e `import()` depois do LCP. Caso contrário, CSS 3D/SVG/canvas 2D.
- Scroll nativo. **Proibido** interceptar `wheel`/`touchmove`, usar scroll hijack ou Lenis sem opção de desligar.
- `position: sticky` para a cena; altura de 200–400vh; `100svh` no sticky.
- Animar apenas `transform`, `opacity`, `filter` e `clip-path`.
- Um canvas, uma cena, no máximo duas seções pinadas.
- Caminhos relativos (`./`), `.nojekyll`, `404.html`.
- Budget: {{leve/padrão/rico}} — JS da cena ≤ {{X}} KB, total ≤ {{Y}} MB.

## 7. Acessibilidade e fallbacks

- `prefers-reduced-motion: reduce`: cena estática no melhor frame; sem loop, sem parallax, sem pin.
- `prefers-reduced-data` / `Save-Data`: não carregar Three.js/vídeo; mostrar pôster CSS.
- Sem JS: todo o conteúdo, links e CTA continuam visíveis e bonitos.
- Sem WebGL: esconder o canvas e mostrar pôster; nada de tela preta.
- Texto sempre com contraste AA; a cena nunca é o único portador da mensagem.
- Teclado: Tab percorre tudo; foco visível; skip link.
- Mobile ≤ 480 px: menos partículas, câmera mais aberta, sem parallax pesado.

## 8. Conteúdo

Use a copy real de `copy.md`. Uma ideia por cena. Nada de "Lorem ipsum", número inventado, depoimento fictício ou promessa vazia. Se faltar prova, escreva `[PENDENTE: ...]`.

## 9. Critérios de aceite

- [ ] A fundação estática (sem 3D) já parece um site completo.
- [ ] O scroll moment é reconhecível no checkpoint 50% em 3 segundos.
- [ ] Checkpoints 0/25/50/75/100 em 390 e 1280 sem corte, sobreposição ou overflow horizontal.
- [ ] `scroll_checkpoints.py` sem erros de console; FPS ≥ 40 no desktop e ≥ 30 no mobile (ou justificativa).
- [ ] `audit_site.py --motion 3 --budget {{budget}}` sem erros.
- [ ] Reduced motion, reduced data e sem JS testados.
- [ ] Peso dentro do budget; LCP fora do canvas.
- [ ] Publicado no GitHub Pages com HTTP 200.

## 10. O que não fazer

- Não copiar assets, CSS ou a cena de outro site.
- Não usar 3D decorativo sem relação com a oferta.
- Não colocar texto sobre a área mais clara da cena sem painel.
- Não animar tudo; uma cena principal basta.
- Não usar textura 4K, HDRI, post-processing ou sombra dinâmica.
- Não entregar só desktop; mobile é requisito.
- Não declarar sucesso sem rodar os checkpoints.

---

**Entrega esperada:** `site/` com a fundação, a cena, os fallbacks e o README de edição; `storyboard.md` atualizado com os estados reais; `qa-scroll/` com as capturas.
