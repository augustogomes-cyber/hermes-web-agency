#!/usr/bin/env python3
"""Assinaturas de interação — o detalhe memorável de cada site.

A assinatura é menor que o fundo e maior que um hover: um gesto que o visitante
lembra depois de sair. Só entra uma por site, e só se o tier de movimento
permitir. `none` é uma escolha válida: sites silenciosos também têm personalidade.

O HTML/CSS/JS é injetado no starter por `new_site.py`.
"""

from __future__ import annotations

SIGNATURES = {
    "none": {
        "name": "Nenhuma",
        "description": "sem assinatura extra; o fundo e a tipografia fazem o trabalho",
        "tier_min": 0,
        "html": "",
        "css": "",
        "js": "",
    },
    "text-reveal": {
        "name": "Título revelado",
        "description": "o H1 aparece com um corte de cortina, como uma capa de revista",
        "tier_min": 1,
        "html": "",
        "css": """
[data-signature="text-reveal"] .hero h1 {
  animation: signature-headline 900ms var(--ease-out) both;
}
@keyframes signature-headline {
  from { clip-path: inset(0 0 100% 0); transform: translateY(0.18em); }
  to   { clip-path: inset(0); transform: none; }
}
""",
        "js": "",
    },
    "magnetic": {
        "name": "Botões magnéticos",
        "description": "os botões se inclinam alguns pixels na direção do ponteiro",
        "tier_min": 1,
        "html": "",
        "css": """
[data-signature="magnetic"] .btn {
  transition: transform var(--dur-fast) var(--ease-out),
    background-color var(--dur-fast) var(--ease-out),
    color var(--dur-fast) var(--ease-out),
    border-color var(--dur-fast) var(--ease-out);
}
""",
        "js": """
/* botões magnéticos: só com mouse, sem reduced-motion */
(() => {
  if (reducedMotion || !matchMedia("(pointer: fine)").matches) return;
  document.querySelectorAll(".btn").forEach((btn) => {
    let raf = 0;
    let tx = 0;
    let ty = 0;
    const paint = () => {
      btn.style.transform = `translate(${tx}px, ${ty}px)`;
      raf = 0;
    };
    const reset = () => {
      tx = 0;
      ty = 0;
      if (!raf) raf = requestAnimationFrame(paint);
    };
    btn.addEventListener("pointermove", (event) => {
      const rect = btn.getBoundingClientRect();
      tx = ((event.clientX - rect.left) / rect.width - 0.5) * 10;
      ty = ((event.clientY - rect.top) / rect.height - 0.5) * 8;
      if (!raf) raf = requestAnimationFrame(paint);
    }, { passive: true });
    btn.addEventListener("pointerleave", reset);
    btn.addEventListener("blur", reset);
  });
})();
""",
    },
    "tilt": {
        "name": "Cards com tilt",
        "description": "os cards inclinam levemente em 3D ao passar o mouse",
        "tier_min": 2,
        "html": "",
        "css": """
[data-signature="tilt"] .card {
  transform: perspective(900px)
    rotateX(var(--tilt-x, 0deg))
    rotateY(var(--tilt-y, 0deg));
  transition: transform var(--dur-base) var(--ease-out),
    border-color var(--dur-base) var(--ease-out);
}
[data-signature="tilt"] .card:hover {
  transform: translateY(-3px)
    perspective(900px)
    rotateX(var(--tilt-x, 0deg))
    rotateY(var(--tilt-y, 0deg));
}
""",
        "js": """
/* tilt: 3D suave, desligado em toque e reduced-motion */
(() => {
  if (reducedMotion || !matchMedia("(pointer: fine)").matches) return;
  document.querySelectorAll(".card").forEach((card) => {
    let raf = 0;
    let rx = 0;
    let ry = 0;
    const paint = () => {
      card.style.setProperty("--tilt-x", rx.toFixed(2) + "deg");
      card.style.setProperty("--tilt-y", ry.toFixed(2) + "deg");
      raf = 0;
    };
    const reset = () => {
      rx = 0;
      ry = 0;
      if (!raf) raf = requestAnimationFrame(paint);
    };
    card.addEventListener("pointermove", (event) => {
      const rect = card.getBoundingClientRect();
      rx = ((event.clientY - rect.top) / rect.height - 0.5) * -6;
      ry = ((event.clientX - rect.left) / rect.width - 0.5) * 6;
      if (!raf) raf = requestAnimationFrame(paint);
    }, { passive: true });
    card.addEventListener("pointerleave", reset);
  });
})();
""",
    },
    "parallax": {
        "name": "Parallax leve",
        "description": "a arte do hero se desloca alguns pixels com a rolagem, criando profundidade",
        "tier_min": 2,
        "html": "",
        "css": """
[data-signature="parallax"] .hero__art {
  transform: translate3d(0, calc(var(--parallax, 0) * 1px), 0);
  will-change: transform;
}
""",
        "js": """
/* parallax leve: no máximo 60 px, com rAF e sem reduced-motion */
(() => {
  if (reducedMotion) return;
  const art = document.querySelector(".hero__art");
  if (!art) return;
  let raf = 0;
  const update = () => {
    const value = Math.min(60, Math.max(-20, scrollY * 0.06));
    art.style.setProperty("--parallax", value.toFixed(1));
    raf = 0;
  };
  addEventListener("scroll", () => {
    if (!raf) raf = requestAnimationFrame(update);
  }, { passive: true });
  update();
})();
""",
    },
    "marquee": {
        "name": "Faixa em movimento",
        "description": "uma faixa tipográfica atravessa a página entre o hero e os serviços",
        "tier_min": 2,
        "html": """
<div class="signature signature--marquee" aria-hidden="true">
  <div class="signature__track">
    <span>{{PROJECT_NAME}} · {{KEYWORD}} ·</span>
    <span>{{PROJECT_NAME}} · {{KEYWORD}} ·</span>
  </div>
</div>
""",
        "css": """
.signature--marquee {
  overflow: clip;
  border-block: var(--border-width) solid var(--border);
  background: var(--surface);
}
.signature__track {
  display: flex;
  gap: 2rem;
  inline-size: max-content;
  padding-block: 0.9rem;
  font-family: var(--font-display);
  font-size: var(--step-1);
  font-weight: var(--display-weight);
  letter-spacing: var(--tracking-display);
  text-transform: uppercase;
  color: var(--muted);
  animation: signature-marquee 26s linear infinite;
  will-change: transform;
}
.signature__track span { white-space: nowrap; }
@keyframes signature-marquee {
  to { transform: translate3d(calc(-50% - 1rem), 0, 0); }
}
""",
        "js": "",
    },
}

# Preferência por arquétipo: assinatura combina com o tom do negócio.
ARCHETYPE_SIGNATURES = {
    "editorial": ["text-reveal", "parallax", "none"],
    "swiss": ["magnetic", "none", "text-reveal"],
    "brutalist": ["marquee", "tilt", "magnetic"],
    "organic": ["parallax", "text-reveal", "none"],
    "luxury": ["text-reveal", "parallax", "none"],
    "cinematic": ["parallax", "marquee", "text-reveal"],
    "playful": ["magnetic", "tilt", "marquee"],
    "tech": ["magnetic", "tilt", "none"],
    "retro": ["marquee", "magnetic", "none"],
    "minimal": ["text-reveal", "none", "magnetic"],
    "collage": ["marquee", "tilt", "text-reveal"],
    "soft-ui": ["magnetic", "tilt", "parallax"],
}
