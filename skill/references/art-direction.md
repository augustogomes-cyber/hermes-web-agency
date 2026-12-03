# Direção de arte: como não entregar o mesmo site sempre

O problema mais comum de site gerado por IA não é falta de efeito. É **falta de identidade**: o mesmo gradiente roxo, a mesma Inter, o mesmo herói centralizado, os mesmos cartões arredondados. Este documento existe para impedir isso.

## 1. Por que a identidade converge

- O starter é confundido com o design final.
- A paleta padrão é usada sem relação com a marca.
- A fonte padrão vira "a fonte do site".
- O layout padrão (hero centralizado + 3 cards + CTA) é repetido.
- O bot tem medo de ousar e escolhe o caminho seguro.

**Regra:** o starter é andaime, não identidade. A direção de arte é uma decisão explícita, registrada em `design.md`, com justificativa.

## 2. Os eixos da identidade

Toda identidade visual distinta combina estes eixos. O motor de variedade compara **oito**: arquétipo, paleta, tipografia, layout, fundo, composição, assinatura e movimento. Mude pelo menos **quatro** deles em relação a cada um dos últimos três projetos.

| # | Eixo | Exemplos |
|---|---|---|
| 1 | **Arquétipo** | editorial, suíço, brutalista, orgânico, luxo, cinematográfico, lúdico, técnico, retrô, minimal, colagem, soft UI |
| 2 | **Paleta** | papel & tinta, gelo & grafite, areia & barro, noite & âmbar, carvão & limão… |
| 3 | **Tipografia** | serifa expressiva + sans neutra; grotesca + mono; uma família só; display de cartaz |
| 4 | **Layout** | grid assimétrico, coluna editorial, full-bleed, dashboard, pôster, colagem, cards empilhados |
| 5 | **Forma** | raio 0, raio 24 px, borda 3 px, sombra deslocada, sombra difusa, moldura |
| 6 | **Textura / motivo** | grão, halftone, grid, arco, círculo vazado, fita, número gigante |
| 7 | **Movimento** | tier 0 a 3 + uma assinatura própria (ver `motion-tiers.md`) |
| 8 | **Fundo** | papel, grão & brilho, aurora, mesh, orbital, holofote, ondas, grid, tipo cinético, partículas, feixe, topografia |
| 9 | **Composição** | split, centrado, assimétrico, pôster, bento, editorial |
| 10 | **Assinatura** | nenhuma, título revelado, botões magnéticos, tilt, parallax, faixa em movimento |

## 3. Use o gerador antes de desenhar

```bash
python scripts/pick_style.py <slug>
python scripts/pick_style.py <slug> --vibe saude
python scripts/pick_style.py <slug> --archetype editorial --motion 1
python scripts/pick_style.py <slug> --budget leve --json
python scripts/pick_style.py <slug> --avoid-recent <pasta-de-projetos> --write design-direction.md
python scripts/pick_style.py <slug> --background aurora --composition poster --signature text-reveal
```

O gerador escolhe de forma determinística:

- um arquétipo compatível com o tipo de negócio (heurística por slug + `--vibe`);
- uma paleta com contraste AA conferido;
- um par tipográfico do Google Fonts;
- um layout, um motivo gráfico e uma textura;
- um **fundo** compatível com arquétipo, tier e budget;
- uma **composição** estrutural (hero, cards e ritmo);
- uma **assinatura** de interação (ou `none`);
- um tier de movimento e um orçamento de dados.

Com `--avoid-recent`, ele lê os últimos três projetos (`.style.json` ou `design-direction.md`) e tenta até 24 seeds para garantir quatro eixos diferentes de cada um. O `new_site.py` já faz essa comparação automaticamente.

Ele também varia o matiz do acento por projeto, então dois projetos com a mesma paleta base não ficam idênticos.

**Não aceite a primeira direção sem olhar.** Gere duas ou três com seeds/arquétipos diferentes, descreva cada uma em uma frase e escolha com o cliente:

```bash
python scripts/pick_style.py clinica-vida --archetype organic --seed a
python scripts/pick_style.py clinica-vida --archetype swiss --seed b
python scripts/pick_style.py clinica-vida --archetype editorial --seed c
```

## 4. Catálogo de arquétipos

| Arquétipo | Assinatura visual | Melhor para | Movimento padrão |
|---|---|---|---|
| **Editorial** | serifa com voz, grid assimétrico, réguas, fotos tratadas | cultura, arquitetura, moda, advocacia, consultoria | 1 |
| **Suíço / Grid** | 12 colunas, grotesca, acento como sinal, zero ruído | SaaS, B2B, indústria, finanças | 1 |
| **Brutalista** | borda grossa, tipografia enorme, sombra deslocada | portfólio, estúdio, evento, música | 2 |
| **Orgânico** | formas fluidas, terra, luz natural, ritmo lento | saúde, bem-estar, comida, sustentabilidade | 1 |
| **Luxo** | margem generosa, serifa de alto contraste, detalhe fino | hotel, joalheria, imobiliário, moda | 1 |
| **Cinematográfico** | full-bleed, luz baixa, cena pinada, scroll narrativo | evento, filme, turismo, gastronomia | 3 |
| **Lúdico** | cor saturada, forma recortada, mola, stagger | infantil, educação, pet, food | 2 |
| **Técnico / Produto** | grid, mono, diagrama, microinteração rápida | SaaS, API, devtool, fintech | 2 |
| **Retrô** | cartaz, textura, paleta quente, marquee | bar, café, barbearia, música | 2 |
| **Minimal** | uma família, muito branco, linha fina, um gesto | arquitetura, portfólio, consultoria | 0 |
| **Colagem** | camadas, recorte, fita, rotação, tipografia mista | cultura, festival, editorial independente | 2 |
| **Soft UI** | raio alto, sombra suave, cor amigável, spring | app, produto, serviço por assinatura | 2 |

## 5. Identidade vinda da marca (quando existe)

Se o cliente tem manual de marca, o manual manda. Extraia:

- cores oficiais (converta para OKLCH e confira contraste);
- fontes licenciadas ou substitutas livres com o mesmo caráter;
- logo, área de respiro, usos proibidos;
- fotografia (temperatura, enquadramento, assunto);
- tom de voz e vocabulário.

Se não existe manual, derive de **três adjetivos** e do público:

| Adjetivos | Direção provável |
|---|---|
| confiável, sóbrio, próximo | editorial ou suíço com paleta quente |
| ousado, jovem, urbano | brutalista ou colagem |
| calmo, natural, acolhedor | orgânico ou soft UI |
| preciso, técnico, rápido | técnico ou suíço |
| exclusivo, silencioso, caro | luxo ou minimal |
| divertido, acessível, familiar | lúdico ou retrô |

## 6. Personalização que vai além da cor

Identidade não é só paleta. Personalize também:

- **Voz da copy:** formal/próxima, técnica/humana, direta/poética.
- **Ordem das seções:** nem todo site precisa de "problema → solução → features". Um portfólio pode começar por um projeto; uma clínica pode começar por acolhimento.
- **Tipo de prova:** número, depoimento, logo, antes/depois, certificação, bastidor.
- **CTA:** botão, link de texto, WhatsApp, formulário curto, agenda.
- **Imagem:** foto autoral, macro, ilustração, diagrama, recorte, textura.
- **Microcopy:** labels, erros, sucesso, 404, rodapé.
- **Detalhe de assinatura:** um motivo repetido em 2–3 lugares (não em todos).
- **OG image:** uma peça desenhada para o projeto, não um screenshot genérico.

## 7. Regras de diversidade

Antes de aprovar o design, compare com os **três últimos projetos** da agência nos oito eixos do motor:

- [ ] O arquétipo é diferente ou, se for o mesmo, paleta e tipografia são diferentes.
- [ ] A combinação paleta + tipografia + layout não se repete.
- [ ] O **fundo** não é o mesmo (e não é o mesmo tipo de movimento).
- [ ] A **composição** do hero e dos cards não é a mesma.
- [ ] A **assinatura** é diferente (ou `none` quando o projeto pede silêncio).
- [ ] O tier de movimento foi escolhido para este projeto, não herdado.
- [ ] O motivo gráfico é próprio.
- [ ] Pelo menos 4 dos 8 eixos diferem de **cada** um dos últimos três projetos.
- [ ] Dá para descrever a identidade em uma frase sem citar "moderno" ou "clean".

**Teste do print:** se você mostrar dois sites da agência lado a lado e eles parecerem da mesma marca, a direção falhou. Trocar só a cor não conta.

## 8. Anti-padrões

- Gradiente roxo/azul sem relação com a marca.
- Inter + verde-limão como default.
- Hero centralizado com dois botões e três cards em todas as páginas.
- Cartão branco com sombra difusa em todas as seções.
- Ícones emoji na interface.
- Excesso de badges, selos e "✨".
- Foto de banco de imagens sem tratamento.
- Tipografia display genérica sem intenção.
- Animação em tudo para parecer "premium".
- Copiar a identidade de um site admirado em vez de extrair o princípio.

## 9. Como registrar em `design.md`

```markdown
## Direção de arte

- Arquétipo: orgânico
- Conceito: calma com textura; luz natural, formas fluidas e ritmo lento.
- Paleta: Linho & Oliva (contraste texto/fundo 14,8:1)
- Tipografia: Lora + Karla
- Layout: duas colunas fluidas, imagem ampla à direita, texto à esquerda
- Fundo: topografia — curvas de nível lentas, opacidade baixa, fallback estático
- Composição: assimétrica — hero 7/5, arte deslocada, cards em alturas diferentes
- Assinatura: parallax leve na arte do hero (máx. 60 px)
- Motivo: arco recortado repetido no hero, nos cards e no rodapé
- Textura: grão leve (opacity 0.035)
- Movimento: tier 1 — fade suave + parallax leve
- O que NÃO vamos fazer: verde em tudo, folhinhas, cartões arredondados
```

Se mudar qualquer eixo depois, registre **o que mudou e por quê**.
