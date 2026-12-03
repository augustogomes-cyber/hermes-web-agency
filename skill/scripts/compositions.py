#!/usr/bin/env python3
"""Variações estruturais de composição para o starter da agência.

O mesmo HTML pode virar seis sites visualmente diferentes. A composição muda
o hero, o ritmo das seções e a grade de cards sem quebrar a ordem de leitura:
o conteúdo continua no DOM na ordem correta; só a apresentação muda.

Tudo é CSS puro, injetado fora das @layer do starter para vencer a cascata.
"""

from __future__ import annotations

COMPOSITIONS = {
    "split": {
        "name": "Split",
        "description": "hero em duas colunas equilibradas, cards em três colunas e ritmo clássico",
        "css": """
/* composição split: o padrão do starter, sem overrides */
""",
    },
    "centered": {
        "name": "Centrado",
        "description": "hero centralizado com a arte em faixa larga acima do texto; leitura calma e simétrica",
        "css": """
[data-composition="centered"] .hero { text-align: center; }
[data-composition="centered"] .hero__grid {
  grid-template-columns: 1fr;
  justify-items: center;
  gap: var(--space-7);
}
[data-composition="centered"] .hero__copy {
  justify-items: center;
  max-inline-size: 54rem;
}
[data-composition="centered"] .hero__art {
  order: -1;
  inline-size: min(100%, 64rem);
  aspect-ratio: 16 / 6;
  min-block-size: 16rem;
}
[data-composition="centered"] .hero__shape--a {
  inline-size: 34%;
  inset-block-start: 10%;
  inset-inline-start: 18%;
}
[data-composition="centered"] .hero__shape--b {
  inline-size: 28%;
  inset-block-end: 8%;
  inset-inline-end: 16%;
}
[data-composition="centered"] .hero__shape--c {
  inline-size: 16%;
  inset-block-start: 40%;
  inset-inline-start: 44%;
}
[data-composition="centered"] .section-head {
  margin-inline: auto;
  text-align: center;
  justify-items: center;
}
[data-composition="centered"] .cards { grid-template-columns: repeat(3, minmax(0, 1fr)); }
""",
    },
    "asymmetric": {
        "name": "Assimétrico",
        "description": "hero 7/5 com arte deslocada e cards em alturas diferentes; tensão controlada",
        "css": """
[data-composition="asymmetric"] .hero__grid {
  grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.65fr);
  align-items: end;
}
[data-composition="asymmetric"] .hero__copy { padding-block-end: 3rem; }
[data-composition="asymmetric"] .hero__art {
  aspect-ratio: 3 / 4;
  translate: 0 3rem;
}
[data-composition="asymmetric"] .cards {
  grid-template-columns: 1.2fr 0.9fr 1fr;
  align-items: start;
}
[data-composition="asymmetric"] .card:nth-child(2) { translate: 0 2.5rem; }
[data-composition="asymmetric"] .section-head { max-inline-size: 38rem; }
""",
    },
    "poster": {
        "name": "Pôster",
        "description": "hero em tela cheia com arte de fundo, título gigante e conteúdo por cima; impacto de cartaz",
        "css": """
[data-composition="poster"] .hero {
  min-block-size: 92svh;
  display: grid;
  align-items: end;
  padding-block: 0;
  isolation: isolate;
}
[data-composition="poster"] .hero__grid {
  grid-template-columns: 1fr;
  align-items: end;
}
[data-composition="poster"] .hero__art {
  position: absolute;
  inset: 0;
  z-index: -1;
  aspect-ratio: auto;
  min-block-size: 0;
  border: 0;
  border-radius: 0;
  box-shadow: none;
}
[data-composition="poster"] .hero__art::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(0deg,
    var(--bg) 4%,
    color-mix(in oklab, var(--bg) 55%, transparent) 35%,
    transparent 75%);
}
[data-composition="poster"] .hero__copy {
  position: relative;
  z-index: 1;
  padding-block: 24vh 4rem;
  max-inline-size: 62rem;
}
[data-composition="poster"] h1 {
  font-size: clamp(3rem, 9vw, 8rem);
  max-inline-size: 12ch;
}
[data-composition="poster"] .hero__shape--a {
  inline-size: 50%;
  inset-block-start: 6%;
  inset-inline-start: 8%;
  opacity: 0.9;
}
[data-composition="poster"] .hero__shape--b {
  inline-size: 38%;
  inset-block-end: 4%;
  inset-inline-end: 6%;
  opacity: 0.8;
}
[data-composition="poster"] .hero__shape--c {
  inline-size: 18%;
  inset-block-start: 30%;
  inset-inline-start: 60%;
  opacity: 0.7;
}
[data-composition="poster"] .section-head { max-inline-size: 54rem; }
[data-composition="poster"] .cards { grid-template-columns: repeat(3, minmax(0, 1fr)); }
""",
    },
    "bento": {
        "name": "Bento",
        "description": "hero com arte em blocos e cards em grade bento de spans variados; organizado e moderno",
        "css": """
[data-composition="bento"] .hero__grid {
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
}
[data-composition="bento"] .hero__art {
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
  gap: 0.75rem;
  padding: 0.75rem;
  aspect-ratio: auto;
  min-block-size: 24rem;
  background: transparent;
  border: 0;
  box-shadow: none;
}
[data-composition="bento"] .hero__shape {
  position: static;
  inline-size: auto;
  aspect-ratio: auto;
  border-radius: var(--radius-md);
}
[data-composition="bento"] .hero__shape--a {
  grid-column: span 2;
  background: var(--accent);
}
[data-composition="bento"] .hero__shape--b {
  background: var(--support);
  mix-blend-mode: normal;
}
[data-composition="bento"] .hero__shape--c { background: var(--text); }
[data-composition="bento"] .hero__motif { display: none; }
[data-composition="bento"] .cards { grid-template-columns: repeat(4, minmax(0, 1fr)); }
[data-composition="bento"] .card:first-child { grid-column: span 2; }
[data-composition="bento"] .card:nth-child(2) { grid-column: span 2; }
[data-composition="bento"] .card:nth-child(3) { grid-column: span 4; }
""",
    },
    "editorial": {
        "name": "Editorial",
        "description": "hero em duas páginas com régua central, arte sangrando e cards em revista",
        "css": """
[data-composition="editorial"] .hero__grid {
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 0;
  align-items: stretch;
}
[data-composition="editorial"] .hero__copy {
  padding-inline-end: clamp(var(--space-5), 4vw, var(--space-8));
  border-inline-end: 1px solid var(--border);
  align-content: center;
}
[data-composition="editorial"] .hero__art {
  border: 0;
  border-radius: 0;
  box-shadow: none;
  aspect-ratio: 3 / 4;
}
[data-composition="editorial"] .cards { grid-template-columns: 1fr 1fr; }
[data-composition="editorial"] .card:first-child { grid-column: span 2; }
[data-composition="editorial"] .section-head { max-inline-size: 60rem; }
[data-composition="editorial"] .steps { max-inline-size: 100%; }
[data-composition="editorial"] .step { grid-template-columns: 5rem 1fr; }
""",
    },
}

# Preferência por arquétipo: a estrutura também carrega significado.
ARCHETYPE_COMPOSITIONS = {
    "editorial": ["editorial", "asymmetric", "split"],
    "swiss": ["split", "centered", "bento"],
    "brutalist": ["poster", "asymmetric", "bento"],
    "organic": ["centered", "split", "editorial"],
    "luxury": ["centered", "poster", "editorial"],
    "cinematic": ["poster", "split", "asymmetric"],
    "playful": ["bento", "asymmetric", "centered"],
    "tech": ["bento", "split", "centered"],
    "retro": ["poster", "asymmetric", "split"],
    "minimal": ["editorial", "centered", "split"],
    "collage": ["asymmetric", "poster", "bento"],
    "soft-ui": ["bento", "centered", "split"],
}

# Reset mobile: qualquer composição volta a uma coluna legível.
MOBILE_RESET = """
@media (max-width: 56rem) {
  [data-composition] .hero {
    min-block-size: auto;
    display: block;
    text-align: start;
    padding-block: var(--space-7) 0;
  }
  [data-composition] .hero__grid {
    grid-template-columns: minmax(0, 1fr);
    gap: var(--space-6);
    align-items: stretch;
  }
  [data-composition] .hero__copy {
    padding: 0;
    border: 0;
    text-align: start;
    justify-items: start;
    min-inline-size: 0;
  }
  [data-composition] .hero__art {
    position: relative;
    inset: auto;
    z-index: auto;
    order: 0;
    inline-size: 100%;
    min-inline-size: 0;
    aspect-ratio: 16 / 9;
    min-block-size: 14rem;
    translate: none;
    display: block;
    padding: 0;
    border: var(--border-width) solid var(--border);
    border-radius: var(--radius-lg);
    background: var(--surface);
    box-shadow: var(--shadow);
  }
  [data-composition] .hero__shape { position: absolute; }
  [data-composition="bento"] .hero__art { display: grid; }
  [data-composition="bento"] .hero__shape { position: static; }
  [data-composition] .cards { grid-template-columns: minmax(0, 1fr); }
  [data-composition] .card {
    grid-column: auto !important;
    translate: none !important;
  }
  [data-composition] .section-head {
    margin-inline: 0;
    text-align: start;
    justify-items: start;
  }
}
"""
