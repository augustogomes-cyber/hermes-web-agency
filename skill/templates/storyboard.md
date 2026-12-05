# Storyboard — {{PROJETO}}

> Preencha antes de implementar. O storyboard é a fonte da verdade da cena; o `design.md` decide a identidade e o `prompt-3d.md` vira o pedido de build.

## 1. Conceito

**Scroll moment em uma frase:**
> Quando o visitante rola, **{{elemento}}** **{{transformação}}**, revelando **{{mensagem}}**.

**Emoção desejada:** {{3 adjetivos}}
**Oferta conectada:** {{por que essa cena vende o produto}}
**Duração da cena:** {{2–4}} alturas de viewport
**Receita escolhida:** {{CSS 3D | Three.js procedural | scroll film | SVG draw | tipo como arquitetura | canvas 2D}}
**Por que essa receita:** {{justificativa em 1–2 frases}}

## 2. Cenas

| # | Scroll | Cena | Câmera / objeto | Copy principal | Fallback estático | Checkpoint |
|---|---|---|---|---|---|---|
| 1 | 0–15% | Hero | {{objeto entra ou está em repouso}} | {{H1 + CTA}} | {{pôster/gradiente}} | 0% |
| 2 | 15–35% | Tensão | {{movimento inicial}} | {{H2 + 1 frase}} | {{frame estático}} | 25% |
| 3 | 35–60% | Transformação | {{scroll moment}} | {{frase da virada}} | {{frame do meio}} | 50% |
| 4 | 60–85% | Prova | {{câmera recua ou estabiliza}} | {{prova real ou processo}} | {{frame estático}} | 75% |
| 5 | 85–100% | CTA | {{cena resolve}} | {{CTA final}} | {{pôster final}} | 100% |

## 3. Estados da cena

| Propriedade | 0% | 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|
| Câmera (x, y, z) | | | | | |
| Rotação do objeto | | | | | |
| Escala | | | | | |
| Opacidade / luz | | | | | |
| Texto visível | | | | | |

## 4. Camadas e z-index

| Camada | Conteúdo | z-index | `aria-hidden` |
|---|---|---|---|
| Fundo | {{gradiente/CSS}} | 0 | sim |
| Cena 3D | {{canvas}} | 1 | sim |
| Conteúdo | {{texto/CTA}} | 2 | não |
| Grão/overlay | {{textura}} | 3 | sim |

## 5. Câmera e scroll

- **Eixo principal:** {{vertical / profundidade / lateral}}
- **Suavização:** {{nenhuma / lerp 0.08 / CSS ease}}
- **Ponto de ancoragem:** {{centro / esquerda / direita}}
- **O que nunca sai do quadro:** {{produto / rosto / título}}
- **O que pode sair:** {{partículas / fundo}}

## 6. Fallbacks

| Cenário | O que acontece |
|---|---|
| `prefers-reduced-motion: reduce` | {{cena estática no checkpoint 50; sem loop}} |
| `prefers-reduced-data` / Save-Data | {{sem Three.js; pôster CSS}} |
| Sem JS | {{conteúdo completo; cena vira imagem/gradiente}} |
| Sem WebGL | {{esconde canvas; mostra pôster}} |
| Mobile ≤ 480 px | {{menos partículas; câmera mais aberta; sem parallax}} |
| 4× CPU lenta | {{reduz DPR; desliga idle; mantém a cena}} |

## 7. Orçamento

| Item | Limite |
|---|---|
| JS da cena | {{≤ 8 KB CSS 3D / ≤ 190 KB Three.js}} |
| Canvas | {{1}} |
| Partículas | {{≤ 2000 desktop / ≤ 800 mobile}} |
| Triângulos | {{≤ 50 mil}} |
| Texturas externas | {{0}} |
| Seções pinadas | {{1}} |
| Peso total | {{dentro do budget rico/padrão}} |

## 8. Checkpoints de QA

- [ ] 0% — hero legível, CTA visível, cena em repouso.
- [ ] 25% — movimento começa; texto sem sobreposição.
- [ ] 50% — scroll moment reconhecível em 3 segundos.
- [ ] 75% — prova legível; cena não rouba a atenção.
- [ ] 100% — cena resolve; CTA final visível.
- [ ] 390 px sem corte nem rolagem horizontal.
- [ ] Reduced motion e sem JS completos.
- [ ] Console limpo e FPS dentro da meta.

## 9. O que não vamos fazer

- {{anti-padrão 1}}
- {{anti-padrão 2}}
- {{anti-padrão 3}}

## 10. Aprovação

| Papel | Nome | Data | OK |
|---|---|---|---|
| Diretor | | | |
| Designer | | | |
| Dev | | | |
| QA | | | |
