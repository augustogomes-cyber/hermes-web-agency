#!/usr/bin/env python3
"""Catálogo de fundos animados e estáticos da Hermes Web Agency.

Cada receita devolve HTML, CSS e (quando necessário) JS prontos para o starter.
O CSS usa os tokens da paleta (--bg, --surface, --accent, --support, --text,
--border) e as durações/easings do sistema (--dur-*, --ease-*).

Regras:
- uma única superfície animada por site;
- nada de biblioteca externa;
- `prefers-reduced-motion` e `prefers-reduced-data` têm fallback;
- o fundo é sempre `aria-hidden="true"` e `pointer-events: none`.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Receitas
# ---------------------------------------------------------------------------

_NOISE = (
    "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' "
    "width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence "
    "type='fractalNoise' baseFrequency='0.85' numOctaves='2'/%3E%3C/filter%3E"
    "%3Crect width='140' height='140' filter='url(%23n)' opacity='0.55'/%3E%3C/svg%3E\")"
)

BACKGROUNDS = {
    "paper": {
        "name": "Papel",
        "description": "textura de papel, fibras finas e vinheta quente; profundidade sem movimento",
        "tier_min": 0,
        "budget": "leve",
        "html": '<div class="bg-art bg-art--paper" aria-hidden="true"></div>',
        "css": f"""
.bg-art--paper {{
  background:
    repeating-linear-gradient(0deg, color-mix(in oklab, var(--text) 3%, transparent) 0 1px, transparent 1px 4px),
    radial-gradient(80% 60% at 20% 10%, color-mix(in oklab, var(--support) 30%, transparent), transparent 70%),
    var(--bg);
}}
.bg-art--paper::before {{
  content: "";
  position: absolute;
  inset: 0;
  background-image: {_NOISE};
  opacity: 0.09;
  mix-blend-mode: multiply;
}}
.bg-art--paper::after {{
  content: "";
  position: absolute;
  inset: 0;
  box-shadow: inset 0 0 140px color-mix(in oklab, var(--text) 10%, transparent);
}}
""",
        "js": "",
    },
    "grain-glow": {
        "name": "Grão & brilho",
        "description": "gradiente suave com grão de filme e um brilho que respira devagar",
        "tier_min": 0,
        "budget": "leve",
        "html": '<div class="bg-art bg-art--grain-glow" aria-hidden="true"></div>',
        "css": f"""
.bg-art--grain-glow {{
  background:
    radial-gradient(60% 50% at 50% 0%, color-mix(in oklab, var(--accent) 14%, transparent), transparent 70%),
    var(--bg);
}}
.bg-art--grain-glow::before {{
  content: "";
  position: absolute;
  inset: 0;
  background-image: {_NOISE};
  opacity: 0.07;
  mix-blend-mode: multiply;
}}
.bg-art--grain-glow::after {{
  content: "";
  position: absolute;
  inset: -20%;
  background: radial-gradient(42% 42% at 72% 28%, color-mix(in oklab, var(--support) 22%, transparent), transparent 70%);
  opacity: 0.6;
  animation: bg-glow 22s var(--ease-in-out) infinite alternate;
  will-change: transform, opacity;
}}
@keyframes bg-glow {{
  to {{ opacity: 0.3; transform: scale(1.06); }}
}}
""",
        "js": "",
    },
    "aurora": {
        "name": "Aurora",
        "description": "duas camadas de luz colorida em movimento lento, como uma aurora boreal",
        "tier_min": 1,
        "budget": "leve",
        "html": '<div class="bg-art bg-art--aurora" aria-hidden="true"></div>',
        "css": """
.bg-art--aurora {
  background:
    radial-gradient(120% 90% at 50% 0%, color-mix(in oklab, var(--accent) 10%, transparent), transparent 60%),
    var(--bg);
}
.bg-art--aurora::before,
.bg-art--aurora::after {
  content: "";
  position: absolute;
  inset: -25%;
  background:
    radial-gradient(45% 35% at 30% 35%, color-mix(in oklab, var(--accent) 42%, transparent), transparent 70%),
    radial-gradient(40% 30% at 70% 60%, color-mix(in oklab, var(--support) 55%, transparent), transparent 70%);
  opacity: 0.55;
  animation: bg-aurora 26s var(--ease-in-out) infinite alternate;
  will-change: transform;
}
.bg-art--aurora::after {
  background:
    radial-gradient(50% 40% at 60% 30%, color-mix(in oklab, var(--support) 45%, transparent), transparent 70%),
    radial-gradient(40% 50% at 25% 70%, color-mix(in oklab, var(--accent) 30%, transparent), transparent 70%);
  opacity: 0.4;
  animation-duration: 34s;
  animation-direction: alternate-reverse;
}
@keyframes bg-aurora {
  from { transform: translate3d(-4%, -2%, 0) scale(1); }
  to   { transform: translate3d(4%, 3%, 0) scale(1.08); }
}
""",
        "js": "",
    },
    "mesh": {
        "name": "Mesh",
        "description": "quatro gradientes grandes que deslizam como tinta diluída, com granulação fina",
        "tier_min": 1,
        "budget": "leve",
        "html": '<div class="bg-art bg-art--mesh" aria-hidden="true"></div>',
        "css": f"""
.bg-art--mesh {{ background: var(--bg); }}
.bg-art--mesh::before {{
  content: "";
  position: absolute;
  inset: -15%;
  background:
    radial-gradient(38% 42% at 18% 22%, color-mix(in oklab, var(--accent) 30%, transparent), transparent 72%),
    radial-gradient(42% 38% at 82% 18%, color-mix(in oklab, var(--support) 40%, transparent), transparent 72%),
    radial-gradient(40% 44% at 70% 78%, color-mix(in oklab, var(--accent) 20%, transparent), transparent 72%),
    radial-gradient(45% 40% at 30% 80%, color-mix(in oklab, var(--support) 30%, transparent), transparent 72%);
  animation: bg-mesh 32s ease-in-out infinite alternate;
  will-change: transform;
}}
.bg-art--mesh::after {{
  content: "";
  position: absolute;
  inset: 0;
  background-image: {_NOISE};
  opacity: 0.06;
  mix-blend-mode: multiply;
}}
@keyframes bg-mesh {{
  from {{ transform: translate3d(-3%, -2%, 0) scale(1.02) rotate(-1deg); }}
  to   {{ transform: translate3d(3%, 2%, 0) scale(1.08) rotate(1deg); }}
}}
""",
        "js": "",
    },
    "orbital": {
        "name": "Orbital",
        "description": "três esferas de luz flutuando em órbitas lentas, com profundidade",
        "tier_min": 1,
        "budget": "leve",
        "html": (
            '<div class="bg-art bg-art--orbital" aria-hidden="true">'
            '<span class="bg-art__orb bg-art__orb--a"></span>'
            '<span class="bg-art__orb bg-art__orb--b"></span>'
            '<span class="bg-art__orb bg-art__orb--c"></span>'
            "</div>"
        ),
        "css": """
.bg-art--orbital {
  background:
    radial-gradient(60% 60% at 50% 40%, color-mix(in oklab, var(--accent) 8%, transparent), transparent 70%),
    var(--bg);
}
.bg-art__orb {
  position: absolute;
  border-radius: 50%;
  opacity: 0.55;
  animation: bg-orb 24s var(--ease-in-out) infinite alternate;
  will-change: transform;
}
.bg-art__orb--a {
  inline-size: 42vmax;
  aspect-ratio: 1;
  inset-block-start: -12vmax;
  inset-inline-start: -8vmax;
  background: radial-gradient(circle at 35% 35%, color-mix(in oklab, var(--accent) 42%, transparent), transparent 68%);
}
.bg-art__orb--b {
  inline-size: 34vmax;
  aspect-ratio: 1;
  inset-block-end: -10vmax;
  inset-inline-end: -6vmax;
  background: radial-gradient(circle at 40% 40%, color-mix(in oklab, var(--support) 50%, transparent), transparent 68%);
  animation-duration: 30s;
  animation-direction: alternate-reverse;
}
.bg-art__orb--c {
  inline-size: 20vmax;
  aspect-ratio: 1;
  inset-block-start: 42%;
  inset-inline-start: 58%;
  background: radial-gradient(circle at 40% 40%, color-mix(in oklab, var(--accent) 24%, transparent), transparent 70%);
  animation-duration: 36s;
}
@keyframes bg-orb {
  from { transform: translate3d(0, 0, 0) scale(1); }
  to   { transform: translate3d(6vmax, 4vmax, 0) scale(1.12); }
}
""",
        "js": "",
    },
    "spotlight": {
        "name": "Holofote",
        "description": "um facho de luz segue o ponteiro e revela a cor de acento",
        "tier_min": 1,
        "budget": "leve",
        "html": '<div class="bg-art bg-art--spotlight" aria-hidden="true"></div>',
        "css": """
.bg-art--spotlight {
  background:
    radial-gradient(50% 50% at 50% 30%, color-mix(in oklab, var(--accent) 10%, transparent), transparent 70%),
    var(--bg);
}
.bg-art--spotlight::before {
  content: "";
  position: absolute;
  inset: 0;
  background: radial-gradient(600px circle at var(--spot-x, 50%) var(--spot-y, 30%),
    color-mix(in oklab, var(--accent) 26%, transparent), transparent 65%);
  opacity: 0.9;
}
""",
        "js": """
/* holofote: segue o ponteiro só em telas com mouse e sem reduced-motion */
(() => {
  const spot = document.querySelector(".bg-art--spotlight");
  if (!spot || reducedMotion || !matchMedia("(pointer: fine)").matches) return;
  let raf = 0;
  let x = 50;
  let y = 30;
  const paint = () => {
    spot.style.setProperty("--spot-x", x + "%");
    spot.style.setProperty("--spot-y", y + "%");
    raf = 0;
  };
  addEventListener("pointermove", (event) => {
    x = (event.clientX / innerWidth) * 100;
    y = (event.clientY / innerHeight) * 100;
    if (!raf) raf = requestAnimationFrame(paint);
  }, { passive: true });
})();
""",
    },
    "waves": {
        "name": "Ondas",
        "description": "linhas orgânicas em SVG que deslizam devagar, como correntes de ar",
        "tier_min": 1,
        "budget": "leve",
        "html": (
            '<div class="bg-art bg-art--waves" aria-hidden="true">'
            '<svg viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice" focusable="false">'
            '<path d="M-120 600 C 180 500, 360 700, 660 600 S 1140 500, 1560 620"></path>'
            '<path d="M-120 690 C 200 590, 400 790, 700 690 S 1180 590, 1560 710"></path>'
            '<path d="M-120 780 C 220 680, 440 880, 740 780 S 1200 680, 1560 800"></path>'
            "</svg></div>"
        ),
        "css": """
.bg-art--waves { background: var(--bg); }
.bg-art--waves svg {
  position: absolute;
  inset: -5%;
  inline-size: 110%;
  block-size: 110%;
  animation: bg-waves 28s var(--ease-in-out) infinite alternate;
  will-change: transform;
}
.bg-art--waves path {
  fill: none;
  stroke: color-mix(in oklab, var(--accent) 22%, transparent);
  stroke-width: 1.5;
  vector-effect: non-scaling-stroke;
}
.bg-art--waves path:nth-child(2) {
  stroke: color-mix(in oklab, var(--support) 38%, transparent);
}
.bg-art--waves path:nth-child(3) {
  stroke: color-mix(in oklab, var(--accent) 14%, transparent);
}
@keyframes bg-waves {
  from { transform: translate3d(-2%, 0, 0) scale(1.02); }
  to   { transform: translate3d(2%, 1%, 0) scale(1.06); }
}
""",
        "js": "",
    },
    "grid": {
        "name": "Grid técnico",
        "description": "malha precisa com máscara radial e deslocamento lento; cara de sistema",
        "tier_min": 1,
        "budget": "leve",
        "html": '<div class="bg-art bg-art--grid" aria-hidden="true"></div>',
        "css": """
.bg-art--grid {
  background:
    radial-gradient(60% 50% at 50% 0%, color-mix(in oklab, var(--accent) 10%, transparent), transparent 70%),
    var(--bg);
}
.bg-art--grid::before {
  content: "";
  position: absolute;
  inset: -64px;
  background-image:
    linear-gradient(color-mix(in oklab, var(--text) 8%, transparent) 1px, transparent 1px),
    linear-gradient(90deg, color-mix(in oklab, var(--text) 8%, transparent) 1px, transparent 1px);
  background-size: 64px 64px;
  mask-image: radial-gradient(ellipse at 50% 30%, #000 20%, transparent 75%);
  animation: bg-grid 32s linear infinite;
  will-change: transform;
}
@keyframes bg-grid {
  to { transform: translate3d(64px, 64px, 0); }
}
""",
        "js": "",
    },
    "kinetic-type": {
        "name": "Tipo cinético",
        "description": "tipografia gigante em contorno deslizando atrás do conteúdo, como um letreiro",
        "tier_min": 1,
        "budget": "leve",
        "html": (
            '<div class="bg-art bg-art--kinetic" aria-hidden="true">'
            '<div class="bg-art__marquee">'
            "<span>{{PROJECT_NAME}} · {{KEYWORD}} ·</span>"
            "<span>{{PROJECT_NAME}} · {{KEYWORD}} ·</span>"
            "</div></div>"
        ),
        "css": """
.bg-art--kinetic { background: var(--bg); }
.bg-art__marquee {
  position: absolute;
  inset-block-start: 16%;
  inset-inline-start: 0;
  display: flex;
  gap: 3rem;
  inline-size: max-content;
  font-family: var(--font-display);
  font-size: clamp(4rem, 14vw, 14rem);
  font-weight: var(--display-weight);
  letter-spacing: var(--tracking-display);
  line-height: 0.85;
  color: transparent;
  -webkit-text-stroke: 1px color-mix(in oklab, var(--text) 18%, transparent);
  opacity: 0.32;
  mask-image: linear-gradient(to bottom, #000 0%, rgba(0, 0, 0, 0.55) 55%, transparent 92%);
  animation: bg-marquee 40s linear infinite;
  will-change: transform;
}
.bg-art__marquee span { white-space: nowrap; }
@keyframes bg-marquee {
  to { transform: translate3d(calc(-50% - 1.5rem), 0, 0); }
}
""",
        "js": "",
    },
    "particles": {
        "name": "Partículas",
        "description": "constelação leve em canvas, com linhas que conectam pontos próximos",
        "tier_min": 2,
        "budget": "padrao",
        "html": (
            '<div class="bg-art bg-art--particles" aria-hidden="true">'
            '<canvas class="bg-art__canvas" data-heavy></canvas>'
            "</div>"
        ),
        "css": """
.bg-art--particles {
  background:
    radial-gradient(60% 60% at 50% 20%, color-mix(in oklab, var(--accent) 14%, transparent), transparent 70%),
    var(--bg);
}
.bg-art__canvas {
  position: absolute;
  inset: 0;
  inline-size: 100%;
  block-size: 100%;
  opacity: 0.65;
}
@media (prefers-reduced-motion: reduce), (prefers-reduced-data: reduce) {
  .bg-art__canvas { display: none; }
}
""",
        "js": """
/* partículas: canvas leve, pausa quando a aba some e respeita preferências */
(() => {
  const canvas = document.querySelector(".bg-art--particles canvas");
  if (!canvas || reducedMotion || reducedData) return;
  const ctx = canvas.getContext("2d", { alpha: true });
  if (!ctx) return;

  let width = 0;
  let height = 0;
  let dpr = 1;
  let points = [];
  let raf = 0;
  const count = Math.min(64, Math.max(28, Math.round((innerWidth * innerHeight) / 32000)));
  const accent = getComputedStyle(document.documentElement).getPropertyValue("--accent").trim() || "#888";

  const resize = () => {
    dpr = Math.min(1.5, devicePixelRatio || 1);
    width = innerWidth;
    height = innerHeight;
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    points = Array.from({ length: count }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.18,
      vy: (Math.random() - 0.5) * 0.18,
      r: Math.random() * 1.5 + 0.4
    }));
  };

  const draw = () => {
    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = accent;
    ctx.globalAlpha = 0.55;
    for (const p of points) {
      p.x += p.vx;
      p.y += p.vy;
      if (p.x < 0 || p.x > width) p.vx *= -1;
      if (p.y < 0 || p.y > height) p.vy *= -1;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 0.12;
    ctx.strokeStyle = accent;
    ctx.lineWidth = 1;
    for (let i = 0; i < points.length; i++) {
      for (let j = i + 1; j < points.length; j++) {
        const a = points[i];
        const b = points[j];
        const dx = a.x - b.x;
        const dy = a.y - b.y;
        if (dx * dx + dy * dy < 110 * 110) {
          ctx.beginPath();
          ctx.moveTo(a.x, a.y);
          ctx.lineTo(b.x, b.y);
          ctx.stroke();
        }
      }
    }
    raf = requestAnimationFrame(draw);
  };

  const start = () => { if (!raf) draw(); };
  const stop = () => { if (raf) { cancelAnimationFrame(raf); raf = 0; } };

  resize();
  start();
  addEventListener("resize", () => { stop(); resize(); start(); }, { passive: true });
  document.addEventListener("visibilitychange", () => { document.hidden ? stop() : start(); });
})();
""",
    },
    "beam": {
        "name": "Feixe",
        "description": "um cone de luz atravessa o fundo em rotação muito lenta, como um spot de palco",
        "tier_min": 2,
        "budget": "padrao",
        "html": '<div class="bg-art bg-art--beam" aria-hidden="true"></div>',
        "css": """
.bg-art--beam {
  background:
    radial-gradient(50% 50% at 70% 20%, color-mix(in oklab, var(--accent) 16%, transparent), transparent 70%),
    var(--bg);
}
.bg-art--beam::before {
  content: "";
  position: absolute;
  inset: -40%;
  background: conic-gradient(from 210deg at 65% 35%,
    transparent 0 18%,
    color-mix(in oklab, var(--accent) 18%, transparent) 24%,
    transparent 32%,
    color-mix(in oklab, var(--support) 14%, transparent) 46%,
    transparent 58%);
  animation: bg-beam 44s linear infinite;
  will-change: transform;
}
@keyframes bg-beam {
  to { transform: rotate(1turn); }
}
""",
        "js": "",
    },
    "topography": {
        "name": "Topografia",
        "description": "curvas de nível concêntricas que lembram mapas, madeira e terreno",
        "tier_min": 1,
        "budget": "leve",
        "html": '<div class="bg-art bg-art--topography" aria-hidden="true"></div>',
        "css": """
.bg-art--topography { background: var(--bg); }
.bg-art--topography::before {
  content: "";
  position: absolute;
  inset: -10%;
  background:
    repeating-radial-gradient(ellipse 70% 55% at 28% 38%,
      transparent 0 28px,
      color-mix(in oklab, var(--accent) 14%, transparent) 29px 30px,
      transparent 31px 58px),
    repeating-radial-gradient(ellipse 65% 50% at 78% 70%,
      transparent 0 34px,
      color-mix(in oklab, var(--support) 28%, transparent) 35px 36px,
      transparent 37px 70px);
  animation: bg-topo 36s var(--ease-in-out) infinite alternate;
  will-change: transform;
}
@keyframes bg-topo {
  from { transform: translate3d(-1.5%, -1%, 0) scale(1.02); }
  to   { transform: translate3d(1.5%, 1%, 0) scale(1.06); }
}
""",
        "js": "",
    },
}

# Preferência por arquétipo: o fundo também conta a história da marca.
ARCHETYPE_BACKGROUNDS = {
    "editorial": ["paper", "grain-glow", "kinetic-type", "topography"],
    "swiss": ["grid", "grain-glow", "beam", "mesh"],
    "brutalist": ["kinetic-type", "grid", "beam", "paper"],
    "organic": ["topography", "aurora", "orbital", "paper"],
    "luxury": ["paper", "grain-glow", "aurora", "beam"],
    "cinematic": ["beam", "aurora", "particles", "waves"],
    "playful": ["orbital", "waves", "kinetic-type", "mesh"],
    "tech": ["grid", "mesh", "particles", "spotlight"],
    "retro": ["paper", "kinetic-type", "grain-glow", "topography"],
    "minimal": ["paper", "grain-glow", "grid", "topography"],
    "collage": ["paper", "kinetic-type", "topography", "waves"],
    "soft-ui": ["orbital", "mesh", "aurora", "waves"],
}
