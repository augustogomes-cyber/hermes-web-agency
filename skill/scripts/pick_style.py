#!/usr/bin/env python3
"""Gera uma direção de arte única e coerente para um projeto de site.

O objetivo é quebrar o "mesmo site de sempre": cada projeto recebe um arquétipo,
uma paleta, um par tipográfico, uma assinatura de layout e um tier de movimento
escolhidos de forma determinística a partir do slug (ou de uma seed).

Uso:
  python pick_style.py clinica-vida
  python pick_style.py clinica-vida --archetype editorial --motion 1
  python pick_style.py clinica-vida --vibe saude --budget leve --json
  python pick_style.py clinica-vida --write design-direction.md
  python pick_style.py --list

O resultado é um ponto de partida, não uma camisa de força. O designer pode
ajustar, desde que registre o motivo em design.md e mantenha a coerência.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

from backgrounds import ARCHETYPE_BACKGROUNDS, BACKGROUNDS
from compositions import ARCHETYPE_COMPOSITIONS, COMPOSITIONS, MOBILE_RESET
from signatures import ARCHETYPE_SIGNATURES, SIGNATURES

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

# ---------------------------------------------------------------------------
# Cor: OKLCH -> sRGB
# ---------------------------------------------------------------------------


def oklch_to_hex(lightness: float, chroma: float, hue: float) -> str:
    """Converte OKLCH (L 0..1, C, H em graus) para hex sRGB."""
    h = math.radians(hue)
    a = chroma * math.cos(h)
    b = chroma * math.sin(h)

    l_ = lightness + 0.3963377774 * a + 0.2158037573 * b
    m_ = lightness - 0.1055613458 * a - 0.0638541728 * b
    s_ = lightness - 0.0894841775 * a - 1.2914855480 * b

    l3, m3, s3 = l_**3, m_**3, s_**3
    r = 4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3
    g = -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3
    blue = -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3

    def gamma(value: float) -> float:
        value = max(0.0, min(1.0, value))
        return 12.92 * value if value <= 0.0031308 else 1.055 * (value ** (1 / 2.4)) - 0.055

    return "#{:02x}{:02x}{:02x}".format(
        round(gamma(r) * 255), round(gamma(g) * 255), round(gamma(blue) * 255)
    )


def _linear(channel: int) -> float:
    value = channel / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * _linear(r) + 0.7152 * _linear(g) + 0.0722 * _linear(b)


def contrast(color_a: str, color_b: str) -> float:
    la, lb = luminance(color_a), luminance(color_b)
    high, low = max(la, lb), min(la, lb)
    return (high + 0.05) / (low + 0.05)


def fit_contrast(color: tuple[float, float, float], against_hex: str, target: float) -> tuple[tuple[float, float, float], str]:
    """Ajusta só a luminosidade até atingir o contraste mínimo, preservando matiz."""
    lightness, chroma, hue = color
    for step in range(0, 101):
        for candidate in (lightness - step * 0.008, lightness + step * 0.008):
            if not 0.02 <= candidate <= 0.99:
                continue
            hex_color = oklch_to_hex(candidate, chroma, hue)
            if contrast(hex_color, against_hex) >= target:
                return (round(candidate, 3), chroma, hue), hex_color
    fallback = oklch_to_hex(lightness, chroma, hue)
    return color, fallback


def oklch_css(color: tuple[float, float, float]) -> str:
    lightness, chroma, hue = color
    return f"oklch({lightness * 100:.1f}% {chroma:.3f} {hue:.1f})"


# ---------------------------------------------------------------------------
# Paletas
# ---------------------------------------------------------------------------

PALETTES = {
    "paper-ink": {
        "name": "Papel & Tinta",
        "mode": "light",
        "bg": (0.965, 0.012, 85),
        "surface": (0.985, 0.006, 85),
        "text": (0.22, 0.02, 60),
        "muted": (0.48, 0.02, 60),
        "accent": (0.55, 0.16, 32),
        "support": (0.72, 0.08, 85),
        "border": (0.88, 0.012, 80),
    },
    "linen-olive": {
        "name": "Linho & Oliva",
        "mode": "light",
        "bg": (0.955, 0.015, 95),
        "surface": (0.975, 0.008, 95),
        "text": (0.23, 0.025, 100),
        "muted": (0.47, 0.025, 100),
        "accent": (0.52, 0.12, 120),
        "support": (0.75, 0.06, 95),
        "border": (0.86, 0.015, 95),
    },
    "ice-graphite": {
        "name": "Gelo & Grafite",
        "mode": "light",
        "bg": (0.97, 0.006, 240),
        "surface": (0.99, 0.003, 240),
        "text": (0.21, 0.02, 255),
        "muted": (0.46, 0.02, 255),
        "accent": (0.52, 0.16, 255),
        "support": (0.72, 0.05, 240),
        "border": (0.88, 0.008, 240),
    },
    "sand-clay": {
        "name": "Areia & Barro",
        "mode": "light",
        "bg": (0.95, 0.02, 70),
        "surface": (0.97, 0.012, 70),
        "text": (0.24, 0.03, 55),
        "muted": (0.48, 0.03, 55),
        "accent": (0.55, 0.14, 45),
        "support": (0.74, 0.07, 70),
        "border": (0.86, 0.02, 70),
    },
    "night-amber": {
        "name": "Noite & Âmbar",
        "mode": "dark",
        "bg": (0.17, 0.012, 60),
        "surface": (0.21, 0.015, 60),
        "text": (0.94, 0.008, 80),
        "muted": (0.72, 0.015, 80),
        "accent": (0.78, 0.15, 80),
        "support": (0.55, 0.06, 60),
        "border": (0.32, 0.015, 60),
    },
    "mist-moss": {
        "name": "Névoa & Musgo",
        "mode": "light",
        "bg": (0.94, 0.015, 150),
        "surface": (0.96, 0.01, 150),
        "text": (0.22, 0.025, 160),
        "muted": (0.46, 0.025, 160),
        "accent": (0.48, 0.11, 155),
        "support": (0.72, 0.05, 150),
        "border": (0.85, 0.015, 150),
    },
    "porcelain-wine": {
        "name": "Porcelana & Vinho",
        "mode": "light",
        "bg": (0.98, 0.008, 20),
        "surface": (0.995, 0.004, 20),
        "text": (0.22, 0.03, 15),
        "muted": (0.47, 0.03, 15),
        "accent": (0.42, 0.14, 10),
        "support": (0.75, 0.06, 20),
        "border": (0.9, 0.01, 20),
    },
    "concrete-signal": {
        "name": "Concreto & Sinal",
        "mode": "light",
        "bg": (0.9, 0.004, 250),
        "surface": (0.96, 0.003, 250),
        "text": (0.16, 0.01, 250),
        "muted": (0.4, 0.01, 250),
        "accent": (0.62, 0.2, 45),
        "support": (0.75, 0.02, 250),
        "border": (0.78, 0.006, 250),
    },
    "sky-copper": {
        "name": "Céu & Cobre",
        "mode": "light",
        "bg": (0.96, 0.015, 220),
        "surface": (0.98, 0.01, 220),
        "text": (0.22, 0.03, 230),
        "muted": (0.46, 0.03, 230),
        "accent": (0.58, 0.13, 55),
        "support": (0.75, 0.06, 220),
        "border": (0.87, 0.015, 220),
    },
    "cream-emerald": {
        "name": "Creme & Esmeralda",
        "mode": "light",
        "bg": (0.97, 0.02, 100),
        "surface": (0.99, 0.01, 100),
        "text": (0.22, 0.03, 160),
        "muted": (0.46, 0.03, 160),
        "accent": (0.5, 0.14, 160),
        "support": (0.76, 0.06, 100),
        "border": (0.88, 0.02, 100),
    },
    "charcoal-lime": {
        "name": "Carvão & Limão",
        "mode": "dark",
        "bg": (0.19, 0.008, 250),
        "surface": (0.24, 0.01, 250),
        "text": (0.96, 0.005, 90),
        "muted": (0.72, 0.01, 90),
        "accent": (0.85, 0.2, 120),
        "support": (0.5, 0.03, 250),
        "border": (0.34, 0.01, 250),
    },
    "lavender-slate": {
        "name": "Lavanda & Ardósia",
        "mode": "light",
        "bg": (0.96, 0.02, 290),
        "surface": (0.98, 0.012, 290),
        "text": (0.23, 0.03, 270),
        "muted": (0.47, 0.03, 270),
        "accent": (0.52, 0.15, 295),
        "support": (0.76, 0.06, 290),
        "border": (0.88, 0.02, 290),
    },
    "ivory-indigo": {
        "name": "Marfim & Índigo",
        "mode": "light",
        "bg": (0.97, 0.012, 80),
        "surface": (0.99, 0.006, 80),
        "text": (0.22, 0.03, 270),
        "muted": (0.46, 0.03, 270),
        "accent": (0.5, 0.16, 270),
        "support": (0.76, 0.06, 80),
        "border": (0.88, 0.012, 80),
    },
    "clay-cocoa": {
        "name": "Argila & Cacau",
        "mode": "light",
        "bg": (0.94, 0.025, 40),
        "surface": (0.96, 0.018, 40),
        "text": (0.25, 0.04, 30),
        "muted": (0.49, 0.04, 30),
        "accent": (0.48, 0.12, 25),
        "support": (0.72, 0.08, 40),
        "border": (0.84, 0.025, 40),
    },
    "silver-sapphire": {
        "name": "Prata & Safira",
        "mode": "light",
        "bg": (0.95, 0.006, 250),
        "surface": (0.98, 0.004, 250),
        "text": (0.2, 0.02, 260),
        "muted": (0.45, 0.02, 260),
        "accent": (0.45, 0.16, 260),
        "support": (0.72, 0.03, 250),
        "border": (0.86, 0.008, 250),
    },
    "sand-pool": {
        "name": "Areia & Piscina",
        "mode": "light",
        "bg": (0.96, 0.02, 85),
        "surface": (0.98, 0.012, 85),
        "text": (0.22, 0.03, 200),
        "muted": (0.46, 0.03, 200),
        "accent": (0.5, 0.12, 195),
        "support": (0.75, 0.07, 85),
        "border": (0.87, 0.02, 85),
    },
    "breu-brasa": {
        "name": "Breu & Brasa",
        "mode": "dark",
        "bg": (0.13, 0.01, 40),
        "surface": (0.18, 0.015, 40),
        "text": (0.95, 0.01, 80),
        "muted": (0.7, 0.02, 80),
        "accent": (0.7, 0.18, 45),
        "support": (0.45, 0.05, 40),
        "border": (0.3, 0.015, 40),
    },
    "midnight-ice": {
        "name": "Meia-noite & Gelo",
        "mode": "dark",
        "bg": (0.14, 0.02, 260),
        "surface": (0.19, 0.025, 260),
        "text": (0.94, 0.01, 220),
        "muted": (0.7, 0.02, 220),
        "accent": (0.78, 0.13, 200),
        "support": (0.45, 0.05, 260),
        "border": (0.3, 0.02, 260),
    },
}


def build_palette(key: str, hue_shift: float = 0) -> dict:
    p = PALETTES[key]
    bg_hex = oklch_to_hex(*p["bg"])
    surface_hex = oklch_to_hex(*p["surface"])
    border_hex = oklch_to_hex(*p["border"])

    text, text_hex = fit_contrast(p["text"], bg_hex, 7.0)
    muted, muted_hex = fit_contrast(p["muted"], bg_hex, 4.5)

    accent_src = (p["accent"][0], p["accent"][1], (p["accent"][2] + hue_shift) % 360)
    support_src = (p["support"][0], p["support"][1], (p["support"][2] + hue_shift) % 360)
    accent, accent_hex = fit_contrast(accent_src, bg_hex, 3.0)

    ink_candidates = [
        (0.16, 0.02, accent[2]),
        (0.98, 0.005, accent[2]),
        (0.1, 0.01, accent[2]),
        (0.99, 0.002, accent[2]),
    ]
    ink = max(ink_candidates, key=lambda c: contrast(oklch_to_hex(*c), accent_hex))
    ink, ink_hex = fit_contrast(ink, accent_hex, 4.5)

    return {
        "key": key,
        "name": p["name"],
        "mode": p["mode"],
        "bg": p["bg"],
        "surface": p["surface"],
        "text": text,
        "muted": muted,
        "accent": accent,
        "support": support_src,
        "border": p["border"],
        "bg_hex": bg_hex,
        "surface_hex": surface_hex,
        "text_hex": text_hex,
        "muted_hex": muted_hex,
        "accent_hex": accent_hex,
        "accent_ink": ink,
        "accent_ink_hex": ink_hex,
        "border_hex": border_hex,
        "support_hex": oklch_to_hex(*support_src),
        "contrast_text": round(contrast(text_hex, bg_hex), 2),
        "contrast_muted": round(contrast(muted_hex, bg_hex), 2),
        "contrast_accent": round(contrast(accent_hex, bg_hex), 2),
        "contrast_ink": round(contrast(ink_hex, accent_hex), 2),
        "hue_shift": hue_shift,
    }


# ---------------------------------------------------------------------------
# Tipografia
# ---------------------------------------------------------------------------

SERIF = 'Georgia, "Times New Roman", serif'
SANS = 'system-ui, -apple-system, "Segoe UI", sans-serif'
MONO = 'ui-monospace, "Cascadia Code", "SF Mono", monospace'


def T(name, display, body, google, display_stack, body_stack, weight="600", tracking="-0.03em", case="none", note=""):
    return {
        "name": name,
        "display": display,
        "body": body,
        "google": google,
        "display_stack": display_stack,
        "body_stack": body_stack,
        "display_weight": weight,
        "tracking": tracking,
        "case": case,
        "note": note,
    }


TYPES = {
    "fraunces-public": T("Fraunces + Public Sans", "Fraunces", "Public Sans",
        "Fraunces:wght@400;600&family=Public+Sans:wght@400;500;600",
        f'"Fraunces", {SERIF}', f'"Public Sans", {SANS}', "600", "-0.035em", "none",
        "serifa expressiva com sans neutra"),
    "newsreader-inter": T("Newsreader + Inter", "Newsreader", "Inter",
        "Newsreader:wght@400;600&family=Inter:wght@400;500;600",
        f'"Newsreader", {SERIF}', f'"Inter", {SANS}', "600", "-0.02em", "none",
        "leitura editorial e interface limpa"),
    "playfair-source": T("Playfair Display + Source Sans 3", "Playfair Display", "Source Sans 3",
        "Playfair+Display:wght@500;700&family=Source+Sans+3:wght@400;500;600",
        f'"Playfair Display", {SERIF}', f'"Source Sans 3", {SANS}', "700", "-0.025em", "none",
        "contraste clássico com texto funcional"),
    "archivo-inter": T("Archivo + Inter", "Archivo", "Inter",
        "Archivo:wght@400;500;600&family=Inter:wght@400;500;600",
        f'"Archivo", {SANS}', f'"Inter", {SANS}', "600", "-0.02em", "none",
        "grotesca sólida, tom institucional"),
    "space-ibm": T("Space Grotesk + IBM Plex Sans", "Space Grotesk", "IBM Plex Sans",
        "Space+Grotesk:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600",
        f'"Space Grotesk", {SANS}', f'"IBM Plex Sans", {SANS}', "600", "-0.03em", "none",
        "técnica sem parecer fria"),
    "sora-manrope": T("Sora + Manrope", "Sora", "Manrope",
        "Sora:wght@400;600&family=Manrope:wght@400;500;600",
        f'"Sora", {SANS}', f'"Manrope", {SANS}', "600", "-0.03em", "none",
        "geométrica contemporânea"),
    "archivo-black-mono": T("Archivo Black + Space Mono", "Archivo Black", "Space Mono",
        "Archivo+Black&family=Space+Mono:wght@400;700",
        f'"Archivo Black", {SANS}', f'"Space Mono", {MONO}', "400", "-0.04em", "none",
        "peso máximo com contraste mono"),
    "anton-mono": T("Anton + IBM Plex Mono", "Anton", "IBM Plex Mono",
        "Anton&family=IBM+Plex+Mono:wght@400;500",
        f'"Anton", {SANS}', f'"IBM Plex Mono", {MONO}', "400", "-0.01em", "uppercase",
        "cartaz, impacto, sem delicadeza"),
    "bricolage-jetbrains": T("Bricolage Grotesque + JetBrains Mono", "Bricolage Grotesque", "JetBrains Mono",
        "Bricolage+Grotesque:wght@400;600;800&family=JetBrains+Mono:wght@400;500",
        f'"Bricolage Grotesque", {SANS}', f'"JetBrains Mono", {MONO}', "800", "-0.04em", "none",
        "grotesca variável com detalhe técnico"),
    "lora-karla": T("Lora + Karla", "Lora", "Karla",
        "Lora:wght@400;500;600&family=Karla:wght@400;500;600",
        f'"Lora", {SERIF}', f'"Karla", {SANS}', "600", "-0.015em", "none",
        "serifa humana com sans funcional"),
    "fraunces-nunito": T("Fraunces + Nunito Sans", "Fraunces", "Nunito Sans",
        "Fraunces:wght@400;600&family=Nunito+Sans:wght@400;500;600",
        f'"Fraunces", {SERIF}', f'"Nunito Sans", {SANS}', "600", "-0.03em", "none",
        "calor editorial com leveza"),
    "crimson-work": T("Crimson Pro + Work Sans", "Crimson Pro", "Work Sans",
        "Crimson+Pro:wght@400;600&family=Work+Sans:wght@400;500;600",
        f'"Crimson Pro", {SERIF}', f'"Work Sans", {SANS}', "600", "-0.01em", "none",
        "serifa de leitura e sans neutra"),
    "bodoni-manrope": T("Bodoni Moda + Manrope", "Bodoni Moda", "Manrope",
        "Bodoni+Moda:wght@400;600&family=Manrope:wght@400;500;600",
        f'"Bodoni Moda", {SERIF}', f'"Manrope", {SANS}', "600", "-0.02em", "none",
        "alto contraste, ar de revista"),
    "cormorant-jost": T("Cormorant Garamond + Jost", "Cormorant Garamond", "Jost",
        "Cormorant+Garamond:wght@400;500;600&family=Jost:wght@400;500;600",
        f'"Cormorant Garamond", {SERIF}', f'"Jost", {SANS}', "500", "-0.01em", "none",
        "elegância leve e geométrica"),
    "caslon-inter": T("Libre Caslon Display + Inter", "Libre Caslon Display", "Inter",
        "Libre+Caslon+Display&family=Inter:wght@400;500;600",
        f'"Libre Caslon Display", {SERIF}', f'"Inter", {SANS}', "400", "-0.015em", "none",
        "clássico editorial com interface moderna"),
    "bebas-inter": T("Bebas Neue + Inter", "Bebas Neue", "Inter",
        "Bebas+Neue&family=Inter:wght@400;500;600",
        f'"Bebas Neue", {SANS}', f'"Inter", {SANS}', "400", "0.01em", "uppercase",
        "título de cartaz, corpo discreto"),
    "oswald-source": T("Oswald + Source Sans 3", "Oswald", "Source Sans 3",
        "Oswald:wght@400;500;600&family=Source+Sans+3:wght@400;500;600",
        f'"Oswald", {SANS}', f'"Source Sans 3", {SANS}', "600", "0.005em", "uppercase",
        "condensada com narrativa limpa"),
    "syne-dm": T("Syne + DM Sans", "Syne", "DM Sans",
        "Syne:wght@400;600;700&family=DM+Sans:wght@400;500;600",
        f'"Syne", {SANS}', f'"DM Sans", {SANS}', "700", "-0.03em", "none",
        "grotesca experimental com corpo neutro"),
    "bricolage-figtree": T("Bricolage Grotesque + Figtree", "Bricolage Grotesque", "Figtree",
        "Bricolage+Grotesque:wght@400;600;800&family=Figtree:wght@400;500;600",
        f'"Bricolage Grotesque", {SANS}', f'"Figtree", {SANS}', "800", "-0.035em", "none",
        "personalidade brincalhona sem infantilizar"),
    "baloo-nunito": T("Baloo 2 + Nunito Sans", "Baloo 2", "Nunito Sans",
        "Baloo+2:wght@400;600;700&family=Nunito+Sans:wght@400;500;600",
        f'"Baloo 2", {SANS}', f'"Nunito Sans", {SANS}', "700", "-0.02em", "none",
        "arredondada, próxima, otimista"),
    "fredoka-dm": T("Fredoka + DM Sans", "Fredoka", "DM Sans",
        "Fredoka:wght@400;500;600&family=DM+Sans:wght@400;500;600",
        f'"Fredoka", {SANS}', f'"DM Sans", {SANS}', "600", "-0.02em", "none",
        "geométrica amigável"),
    "space-jetbrains": T("Space Grotesk + JetBrains Mono", "Space Grotesk", "JetBrains Mono",
        "Space+Grotesk:wght@400;500;600&family=JetBrains+Mono:wght@400;500",
        f'"Space Grotesk", {SANS}', f'"JetBrains Mono", {MONO}', "600", "-0.03em", "none",
        "produto técnico com precisão"),
    "sora-plexmono": T("Sora + IBM Plex Mono", "Sora", "IBM Plex Mono",
        "Sora:wght@400;600&family=IBM+Plex+Mono:wght@400;500",
        f'"Sora", {SANS}', f'"IBM Plex Mono", {MONO}', "600", "-0.03em", "none",
        "startup técnica, tom calmo"),
    "chakra-inter": T("Chakra Petch + Inter", "Chakra Petch", "Inter",
        "Chakra+Petch:wght@400;500;600&family=Inter:wght@400;500;600",
        f'"Chakra Petch", {SANS}', f'"Inter", {SANS}', "600", "-0.02em", "none",
        "futurista contido"),
    "dm-serif-rubik": T("DM Serif Display + Rubik", "DM Serif Display", "Rubik",
        "DM+Serif+Display&family=Rubik:wght@400;500;600",
        f'"DM Serif Display", {SERIF}', f'"Rubik", {SANS}', "400", "-0.02em", "none",
        "revista retrô com corpo macio"),
    "abril-karla": T("Abril Fatface + Karla", "Abril Fatface", "Karla",
        "Abril+Fatface&family=Karla:wght@400;500;600",
        f'"Abril Fatface", {SERIF}', f'"Karla", {SANS}', "400", "-0.02em", "none",
        "display de cartaz com texto funcional"),
    "righteous-public": T("Righteous + Public Sans", "Righteous", "Public Sans",
        "Righteous&family=Public+Sans:wght@400;500;600",
        f'"Righteous", {SANS}', f'"Public Sans", {SANS}', "400", "-0.01em", "none",
        "retrô geométrico, otimista"),
    "instrument-inter": T("Instrument Serif + Inter", "Instrument Serif", "Inter",
        "Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600",
        f'"Instrument Serif", {SERIF}', f'"Inter", {SANS}', "400", "-0.02em", "none",
        "serifa enxuta com interface neutra"),
    "inter-single": T("Inter (uma família)", "Inter", "Inter",
        "Inter:wght@400;500;600;700",
        f'"Inter", {SANS}', f'"Inter", {SANS}', "700", "-0.035em", "none",
        "sistema de uma família, hierarquia por peso"),
    "manrope-single": T("Manrope (uma família)", "Manrope", "Manrope",
        "Manrope:wght@400;500;600;700",
        f'"Manrope", {SANS}', f'"Manrope", {SANS}', "700", "-0.03em", "none",
        "geométrica discreta e versátil"),
    "syne-karla": T("Syne + Karla", "Syne", "Karla",
        "Syne:wght@400;600;700&family=Karla:wght@400;500;600",
        f'"Syne", {SANS}', f'"Karla", {SANS}', "700", "-0.03em", "none",
        "experimental com texto quente"),
    "archivo-black-newsreader": T("Archivo Black + Newsreader", "Archivo Black", "Newsreader",
        "Archivo+Black&family=Newsreader:wght@400;600",
        f'"Archivo Black", {SANS}', f'"Newsreader", {SERIF}', "400", "-0.04em", "none",
        "choque de peso e leitura editorial"),
    "outfit-dm": T("Outfit + DM Sans", "Outfit", "DM Sans",
        "Outfit:wght@400;500;600&family=DM+Sans:wght@400;500;600",
        f'"Outfit", {SANS}', f'"DM Sans", {SANS}', "600", "-0.02em", "none",
        "geométrica suave, produto amigável"),
    "jakarta-inter": T("Plus Jakarta Sans + Inter", "Plus Jakarta Sans", "Inter",
        "Plus+Jakarta+Sans:wght@400;500;600&family=Inter:wght@400;500;600",
        f'"Plus Jakarta Sans", {SANS}', f'"Inter", {SANS}', "600", "-0.025em", "none",
        "contemporânea, tom de produto"),
    "quicksand-nunito": T("Quicksand + Nunito Sans", "Quicksand", "Nunito Sans",
        "Quicksand:wght@400;500;600&family=Nunito+Sans:wght@400;500;600",
        f'"Quicksand", {SANS}', f'"Nunito Sans", {SANS}', "600", "-0.01em", "none",
        "redonda e acolhedora"),
}


# ---------------------------------------------------------------------------
# Arquétipos
# ---------------------------------------------------------------------------

ARCHETYPES = {
    "editorial": {
        "name": "Editorial",
        "tags": ["editorial", "revista", "cultura", "arquitetura", "ateliê", "moda", "arte", "fotografia", "advocacia", "consultoria"],
        "concept": "uma página de revista: tipografia com voz, grid assimétrico, imagens tratadas e muito respiro",
        "palettes": ["paper-ink", "linen-olive", "porcelain-wine"],
        "types": ["fraunces-public", "newsreader-inter", "playfair-source"],
        "layouts": [
            "grid assimétrico 7/5 com réguas horizontais e títulos que invadem a coluna de texto",
            "coluna editorial central, margens largas e imagens sangrando de um dos lados",
        ],
        "shape": {"radius": ("0px", "2px", "4px"), "border": "1px", "shadow": "none"},
        "texture": "grão de papel leve",
        "image": "fotos com tratamento quente, contraste editorial e enquadramento autoral",
        "motion": {"tier": 1, "signature": "linhas mascaradas + fade lento", "allowed": ["@starting-style", "IntersectionObserver", "transições CSS"]},
        "budget": "padrao",
        "do": ["usar uma serifa com personalidade no H1", "criar ritmo com réguas e espaço negativo", "tratar todas as fotos com o mesmo calor"],
        "dont": ["centralizar tudo", "usar cartões arredondados em todas as seções", "encher a página de ícones"],
    },
    "swiss": {
        "name": "Suíço / Grid",
        "tags": ["saas", "b2b", "tecnologia", "consultoria", "financeiro", "juridico", "industrial", "logistica", "educacao"],
        "concept": "precisão de grid suíço: alinhamento estrito, tipografia grotesca, cor usada como sinal e zero ruído",
        "palettes": ["ice-graphite", "concrete-signal", "silver-sapphire"],
        "types": ["archivo-inter", "space-ibm", "sora-manrope"],
        "layouts": [
            "grid de 12 colunas estrito, alinhamento à esquerda e hierarquia por escala",
            "grid modular com blocos numerados, muito espaço negativo e linhas de 1 px",
        ],
        "shape": {"radius": ("0px", "0px", "0px"), "border": "1px", "shadow": "none"},
        "texture": "nenhuma textura; só grid, réguas e contraste",
        "image": "fotos em preto e branco ou produto recortado em fundo neutro",
        "motion": {"tier": 1, "signature": "wipe de régua + reveal instantâneo", "allowed": ["transições CSS", "IntersectionObserver"]},
        "budget": "leve",
        "do": ["alinhar tudo a uma borda mestre", "usar um único acento com função", "numerar seções e passos"],
        "dont": ["gradientes decorativos", "sombras difusas", "tipografia display sem função"],
    },
    "brutalist": {
        "name": "Brutalista",
        "tags": ["portfolio", "estudio", "criativo", "fotografia", "moda", "musica", "evento", "arquitetura"],
        "concept": "impacto sem verniz: bordas grossas, tipografia enorme, sombra deslocada e composição que assume o choque",
        "palettes": ["concrete-signal", "charcoal-lime", "ice-graphite"],
        "types": ["archivo-black-mono", "anton-mono", "bricolage-jetbrains"],
        "layouts": [
            "blocos com bordas grossas, sombra deslocada e etiquetas como se fossem adesivos",
            "grade quebrada com tipografia gigante, números e blocos de cor",
        ],
        "shape": {"radius": ("0px", "0px", "0px"), "border": "3px", "shadow": "6px 6px 0 var(--text)"},
        "texture": "halftone ou ruído alto em áreas pequenas",
        "image": "fotos duotone com contraste alto ou recortes sem tratamento suave",
        "motion": {"tier": 2, "signature": "corte seco + hover com deslocamento", "allowed": ["transições CSS", "IntersectionObserver", "uma lib leve opcional"]},
        "budget": "padrao",
        "do": ["assumir o grid quebrado", "usar uma cor de sinal", "repetir um motivo gráfico"],
        "dont": ["suavizar tudo com sombras", "usar mais de duas fontes", "esconder o conteúdo atrás de efeitos"],
    },
    "organic": {
        "name": "Orgânico",
        "tags": ["saude", "bem-estar", "clinica", "nutricao", "terapia", "yoga", "cosmeticos", "alimentacao", "sustentabilidade"],
        "concept": "calma com textura: formas fluidas, tons terrosos, luz natural e movimento lento",
        "palettes": ["linen-olive", "sand-clay", "mist-moss"],
        "types": ["lora-karla", "fraunces-nunito", "crimson-work"],
        "layouts": [
            "duas colunas fluidas com formas orgânicas e imagens amplas",
            "coluna única com respiro generoso e blocos que alternam texto e imagem",
        ],
        "shape": {"radius": ("12px", "24px", "36px"), "border": "1px", "shadow": "0 18px 50px -30px rgb(0 0 0 / 0.35)"},
        "texture": "grão orgânico e formas fluidas em SVG",
        "image": "luz natural, tons terrosos, closes de textura e pessoas reais",
        "motion": {"tier": 1, "signature": "fade suave + parallax leve", "allowed": ["transições CSS", "IntersectionObserver", "@starting-style"]},
        "budget": "leve",
        "do": ["usar curvas e formas irregulares com moderação", "manter contraste alto no texto", "preferir foto a ilustração genérica"],
        "dont": ["exagerar em verde e folhinhas", "usar gradientes coloridos sem relação com a marca", "arredondar tudo"],
    },
    "luxury": {
        "name": "Luxo",
        "tags": ["joalheria", "hotel", "imobiliario", "arquitetura", "moda", "vinho", "gastronomia", "estetica", "advocacia"],
        "concept": "silêncio caro: margens generosas, serifa de alto contraste, detalhe em vez de excesso",
        "palettes": ["night-amber", "porcelain-wine", "ivory-indigo"],
        "types": ["bodoni-manrope", "cormorant-jost", "caslon-inter"],
        "layouts": [
            "composição centrada com margens muito generosas e imagem full-height",
            "grid de duas colunas com detalhe tipográfico pequeno e muito espaço",
        ],
        "shape": {"radius": ("0px", "2px", "4px"), "border": "1px", "shadow": "0 30px 80px -50px rgb(0 0 0 / 0.5)"},
        "texture": "ruído sutil e brilho baixo",
        "image": "fotos escuras, sombras profundas, detalhe e textura",
        "motion": {"tier": 1, "signature": "fade longo + linha que se desenha", "allowed": ["transições CSS", "IntersectionObserver", "SVG path draw"]},
        "budget": "padrao",
        "do": ["usar uma serifa de alto contraste", "deixar o espaço fazer o trabalho", "repetir um detalhe fino (linha, ponto, monograma)"],
        "dont": ["dourado em tudo", "sombras exageradas", "muitos badges e selos"],
    },
    "cinematic": {
        "name": "Cinematográfico",
        "tags": ["evento", "filme", "musica", "fotografia", "estudio", "imobiliario", "turismo", "gastronomia"],
        "concept": "uma cena por seção: imagem ampla, luz baixa, tipografia grande e narrativa conduzida pelo scroll",
        "palettes": ["night-amber", "midnight-ice", "breu-brasa"],
        "types": ["bebas-inter", "oswald-source", "syne-dm"],
        "layouts": [
            "full-bleed com cenas empilhadas e uma seção pinada",
            "hero em tela cheia e seções em contraste claro/escuro",
        ],
        "shape": {"radius": ("0px", "0px", "0px"), "border": "0px", "shadow": "none"},
        "texture": "grão de filme e vinheta discreta",
        "image": "fotos amplas, baixa luz, cor cinematográfica e muito contraste",
        "motion": {"tier": 3, "signature": "cenas pinadas + scrub + parallax", "allowed": ["GSAP ScrollTrigger ou Three.js", "CSS scroll-driven", "IntersectionObserver"]},
        "budget": "rico",
        "do": ["tratar o hero como um frame", "usar no máximo uma cena pinada", "oferecer versão estática"],
        "dont": ["autoplay de vídeo pesado", "parallax em todo lugar", "sequestrar a rolagem"],
    },
    "playful": {
        "name": "Lúdico",
        "tags": ["infantil", "educacao", "jogos", "pet", "food", "evento", "crianca", "brinquedo", "academia"],
        "concept": "energia com controle: formas recortadas, cores saturadas, tipografia redonda e microinterações com mola",
        "palettes": ["cream-emerald", "lavender-slate", "clay-cocoa"],
        "types": ["bricolage-figtree", "baloo-nunito", "fredoka-dm"],
        "layouts": [
            "cards staggered com formas recortadas e rotações leves",
            "grade colorida com adesivos, setas e blocos que se sobrepõem",
        ],
        "shape": {"radius": ("16px", "28px", "40px"), "border": "2px", "shadow": "0 14px 0 -6px var(--text)"},
        "texture": "pontos, rabiscos e formas recortadas",
        "image": "fotos brilhantes, cores saturadas e fundo limpo",
        "motion": {"tier": 2, "signature": "spring pop + stagger", "allowed": ["Motion/Anime opcional", "transições CSS", "IntersectionObserver"]},
        "budget": "padrao",
        "do": ["escolher duas cores de energia e uma neutra", "usar formas com propósito", "manter o texto legível"],
        "dont": ["usar emoji como ícone de interface", "exagerar em rotações", "infantilizar um público adulto"],
    },
    "tech": {
        "name": "Técnico / Produto",
        "tags": ["saas", "startup", "api", "devtool", "fintech", "dados", "inteligencia-artificial", "software", "cyber"],
        "concept": "clareza de produto: grid preciso, mono como sotaque, diagramas e microinterações rápidas",
        "palettes": ["midnight-ice", "charcoal-lime", "ice-graphite"],
        "types": ["space-jetbrains", "sora-plexmono", "chakra-inter"],
        "layouts": [
            "dashboard em grid com bordas finas, métricas e diagramas",
            "coluna técnica com blocos de código, passos e prova de produto",
        ],
        "shape": {"radius": ("6px", "10px", "14px"), "border": "1px", "shadow": "0 20px 60px -40px rgb(0 0 0 / 0.5)"},
        "texture": "grid técnico e linhas de scan discretas",
        "image": "capturas de produto, diagramas e mockups reais",
        "motion": {"tier": 2, "signature": "microinterações rápidas + scan", "allowed": ["transições CSS", "IntersectionObserver", "uma lib leve opcional"]},
        "budget": "padrao",
        "do": ["mostrar o produto, não só prometer", "usar mono em dados e labels", "medir e exibir performance"],
        "dont": ["glow neon em tudo", "fundo de partículas pesado", "jargão sem explicação"],
    },
    "retro": {
        "name": "Retrô",
        "tags": ["food", "bar", "cafe", "musica", "moda", "vintage", "barbearia", "padaria", "cerveja"],
        "concept": "memória com textura: tipografia de cartaz, paleta quente, grão e um detalhe analógico",
        "palettes": ["sand-clay", "cream-emerald", "porcelain-wine"],
        "types": ["dm-serif-rubik", "abril-karla", "righteous-public"],
        "layouts": [
            "pôster com tipografia grande, faixas e etiquetas",
            "grade de cards com textura de papel e numeração",
        ],
        "shape": {"radius": ("4px", "8px", "12px"), "border": "2px", "shadow": "4px 4px 0 var(--text)"},
        "texture": "halftone, papel e etiquetas",
        "image": "fotos com grão e paleta quente",
        "motion": {"tier": 2, "signature": "marquee + typewriter", "allowed": ["CSS keyframes", "IntersectionObserver", "Anime opcional"]},
        "budget": "padrao",
        "do": ["escolher uma década e ser fiel", "usar textura em áreas pequenas", "combinar display forte com corpo legível"],
        "dont": ["misturar cinco referências", "usar textura em todo o fundo", "sacrificar contraste"],
    },
    "minimal": {
        "name": "Minimal",
        "tags": ["arquitetura", "design", "consultoria", "advocacia", "fotografia", "arte", "portfolio", "b2b"],
        "concept": "quase nada, muito preciso: uma família tipográfica, muito branco, linhas finas e um único gesto",
        "palettes": ["ice-graphite", "paper-ink", "linen-olive"],
        "types": ["instrument-inter", "inter-single", "manrope-single"],
        "layouts": [
            "coluna única com muito espaço negativo e detalhes alinhados à esquerda",
            "grid discreto com linhas finas, tipografia pequena e imagens espaçadas",
        ],
        "shape": {"radius": ("0px", "2px", "2px"), "border": "1px", "shadow": "none"},
        "texture": "nenhuma textura",
        "image": "uma imagem forte por seção, muito espaço ao redor",
        "motion": {"tier": 0, "signature": "sem animação de entrada; só foco e hover essenciais", "allowed": ["transições de cor/opacidade de 120–180 ms"]},
        "budget": "leve",
        "do": ["editar sem piedade", "usar escala e espaço como hierarquia", "manter uma única cor de acento"],
        "dont": ["adicionar decoração para preencher vazio", "usar três pesos sem necessidade", "animar tudo"],
    },
    "collage": {
        "name": "Colagem",
        "tags": ["cultura", "arte", "musica", "festival", "editorial", "moda", "teatro", "cinema", "independente"],
        "concept": "camadas com intenção: recortes, tipografia misturada, fita, rotação e uma composição que parece montada à mão",
        "palettes": ["concrete-signal", "ivory-indigo", "clay-cocoa"],
        "types": ["anton-mono", "syne-karla", "archivo-black-newsreader"],
        "layouts": [
            "camadas sobrepostas com recortes, fita e blocos de cor",
            "grade editorial com rotações leves e imagens em tamanhos diferentes",
        ],
        "shape": {"radius": ("0px", "0px", "0px"), "border": "2px", "shadow": "8px 8px 0 rgb(0 0 0 / 0.18)"},
        "texture": "papel rasgado, fita e recortes",
        "image": "recortes, texturas e imagens misturadas com tratamento coerente",
        "motion": {"tier": 2, "signature": "recortes que se montam + rotação", "allowed": ["transições CSS", "IntersectionObserver", "Anime opcional"]},
        "budget": "padrao",
        "do": ["limitar a paleta para a colagem não virar bagunça", "usar uma grade invisível por baixo", "repetir um elemento de fita ou recorte"],
        "dont": ["colar tudo sem hierarquia", "usar cinco texturas", "deixar o texto ilegível"],
    },
    "soft-ui": {
        "name": "Soft UI",
        "tags": ["app", "produto", "saude", "financas", "educacao", "servico", "assinatura", "bem-estar"],
        "concept": "produto acolhedor: formas arredondadas, camadas suaves, cor amigável e microinterações com mola",
        "palettes": ["lavender-slate", "sand-pool", "clay-cocoa"],
        "types": ["outfit-dm", "jakarta-inter", "quicksand-nunito"],
        "layouts": [
            "cards empilhados com sombras suaves e formas flutuantes",
            "grid arredondado com blocos de produto e prova social",
        ],
        "shape": {"radius": ("20px", "28px", "36px"), "border": "0px", "shadow": "0 24px 60px -32px rgb(0 0 0 / 0.28)"},
        "texture": "gradientes suaves e formas flutuantes",
        "image": "fotos claras, pessoas reais e fundo suave",
        "motion": {"tier": 2, "signature": "cards com spring + formas flutuantes", "allowed": ["Motion opcional", "transições CSS", "IntersectionObserver"]},
        "budget": "padrao",
        "do": ["usar sombras em camadas", "manter contraste alto no texto", "arredondar com sistema, não aleatoriamente"],
        "dont": ["exagerar em gradientes pastel", "usar sombra em tudo", "deixar o produto escondido"],
    },
}


TIER_SIGNATURES = {
    0: "sem animação de entrada; apenas foco e hover essenciais",
    1: "reveals curtos com fade/translate e stagger discreto",
    2: "reveals + uma microinteração de assinatura (marquee, tilt, contador ou wipe)",
    3: "cenas pinadas, scrub e parallax com fallback estático",
}

TIER_LABELS = {
    0: "0 — estático",
    1: "1 — sutil",
    2: "2 — expressivo",
    3: "3 — cinematográfico",
}

BUDGET_LABELS = {
    "leve": "leve (≤ 700 KB no total, ≤ 12 requisições)",
    "padrao": "padrão (≤ 1,8 MB no total, ≤ 25 requisições)",
    "rico": "rico (≤ 4 MB no total, ≤ 40 requisições)",
}

BUDGETS = {
    "leve": {"total_kb": 700, "js_kb": 60, "css_kb": 60, "images_kb": 500, "requests": 12},
    "padrao": {"total_kb": 1800, "js_kb": 150, "css_kb": 120, "images_kb": 1400, "requests": 25},
    "rico": {"total_kb": 4000, "js_kb": 400, "css_kb": 200, "images_kb": 3200, "requests": 40},
}

MOTIFS = [
    "linha horizontal fina",
    "círculo vazado",
    "grade de pontos",
    "arco recortado",
    "asterisco de 6 pontas",
    "colchete grande",
    "número de seção gigante",
    "fita adesiva",
    "recorte diagonal",
    "moldura dupla",
    "sublinhado grosso",
    "selo circular",
]

# Heurística para o projeto não nascer com uma direção sem relação com o negócio.
SLUG_HINTS = [
    (("clinica", "saude", "terapia", "nutri", "fisio", "odonto", "medico", "dental", "bem-estar", "estetica"),
     ["organic", "soft-ui", "minimal"]),
    (("advocacia", "juridico", "advogado", "contabil", "consultoria", "financeiro", "fintech"),
     ["swiss", "editorial", "minimal", "tech"]),
    (("cafe", "bar", "restaurante", "padaria", "confeitaria", "food", "gastronomia", "cerveja", "pizza"),
     ["retro", "editorial", "organic"]),
    (("moda", "atelier", "fotografia", "fotografo", "estudio", "portfolio", "arte", "galeria"),
     ["editorial", "collage", "minimal", "luxury"]),
    (("academia", "pet", "infantil", "escola", "curso", "educacao", "brinquedo", "jogos"),
     ["playful", "soft-ui", "organic"]),
    (("saas", "tech", "startup", "api", "software", "dev", "dados", "ia", "inteligencia", "cyber", "oficina", "mecanica"),
     ["tech", "swiss", "soft-ui"]),
    (("imobiliaria", "hotel", "arquitetura", "luxo", "joalheria", "imovel", "resort", "vinho"),
     ["luxury", "minimal", "editorial"]),
    (("evento", "festival", "musica", "cinema", "filme", "teatro", "show"),
     ["cinematic", "collage", "brutalist"]),
    (("loja", "ecommerce", "produto", "assinatura", "app", "servico"),
     ["soft-ui", "tech", "swiss"]),
    (("barbearia", "barbeiro", "cabelo", "beleza", "salao"),
     ["retro", "brutalist", "minimal"]),
]


def _matches(text: str, word: str) -> bool:
    """Casa palavra inteira (ou prefixo de palavra longa), sem 'ia' em 'advocacia'."""
    word = _normalize(word)
    if not word:
        return False
    if " " in word:
        return word in text
    tokens = text.split()
    if len(word) <= 3:
        return word in tokens
    return any(token == word or token.startswith(word) for token in tokens)


def infer_archetypes(slug: str) -> list[str]:
    text = _normalize(slug)
    hints: list[str] = []
    for words, archetypes in SLUG_HINTS:
        if any(_matches(text, word) for word in words):
            for archetype in archetypes:
                if archetype not in hints:
                    hints.append(archetype)
    return hints



# ---------------------------------------------------------------------------
# Seleção determinística
# ---------------------------------------------------------------------------


def _seed_int(*parts: str) -> int:
    return int(hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest(), 16)


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


# ---------------------------------------------------------------------------
# Fundo, composição, assinatura e variedade
# ---------------------------------------------------------------------------

BUDGET_RANK = {"leve": 0, "padrao": 1, "rico": 2}

VARIETY_KEYS = (
    "archetype",
    "palette",
    "typography",
    "layout",
    "background",
    "composition",
    "signature",
    "motion",
)

_TABLE_LABELS = {
    "Arquétipo": "archetype",
    "Paleta": "palette",
    "Tipografia": "typography",
    "Layout": "layout",
    "Fundo": "background",
    "Composição": "composition",
    "Assinatura": "signature",
    "Movimento": "motion",
}


def _id_for(catalog: dict, value: str | None) -> str | None:
    """Aceita id ou nome legível e devolve o id do catálogo."""
    needle = _normalize(str(value or ""))
    if not needle:
        return None
    for item_id, data in catalog.items():
        if _normalize(item_id) == needle or _normalize(data.get("name", "")) == needle:
            return item_id
    return None


def _choose_background(key: str, archetype: str, tier: int, budget: str, avoid_names: set[str]) -> str:
    allowed = [
        item_id
        for item_id, data in BACKGROUNDS.items()
        if tier >= data["tier_min"] and BUDGET_RANK[budget] >= BUDGET_RANK[data["budget"]]
    ]
    preferred = [item_id for item_id in ARCHETYPE_BACKGROUNDS.get(archetype, []) if item_id in allowed]
    candidates = preferred or allowed
    filtered = [item_id for item_id in candidates if item_id not in avoid_names]
    if filtered:
        candidates = filtered
    return candidates[_seed_int(key, archetype, "background") % len(candidates)]


def _choose_composition(key: str, archetype: str, avoid_names: set[str]) -> str:
    candidates = list(ARCHETYPE_COMPOSITIONS.get(archetype, list(COMPOSITIONS)))
    filtered = [item_id for item_id in candidates if item_id not in avoid_names]
    if filtered:
        candidates = filtered
    return candidates[_seed_int(key, archetype, "composition") % len(candidates)]


def _choose_signature(key: str, archetype: str, tier: int, avoid_names: set[str]) -> str:
    if tier == 0:
        return "none"
    allowed = [item_id for item_id, data in SIGNATURES.items() if tier >= data["tier_min"]]
    preferred = [item_id for item_id in ARCHETYPE_SIGNATURES.get(archetype, []) if item_id in allowed]
    candidates = preferred or allowed
    filtered = [item_id for item_id in candidates if item_id not in avoid_names]
    if filtered:
        candidates = filtered
    return candidates[_seed_int(key, archetype, "signature") % len(candidates)]


def _parse_design_direction(text: str) -> dict[str, str]:
    data = {key: "" for key in VARIETY_KEYS}
    for line in text.splitlines():
        match = re.match(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$", line)
        if not match:
            continue
        label = match.group(1).strip()
        if label in _TABLE_LABELS:
            data[_TABLE_LABELS[label]] = match.group(2).strip()
    return data


def load_recent_styles(projects_dir: str | Path, limit: int = 3) -> list[dict[str, str]]:
    """Lê os últimos projetos para o motor de variedade.

    Prefere `.style.json` (gerado pelo new_site.py); cai para o
    `design-direction.md` dos projetos antigos.
    """
    root = Path(projects_dir).expanduser()
    if not root.is_dir():
        return []
    items: list[tuple[float, dict[str, str]]] = []
    for project in root.iterdir():
        if not project.is_dir():
            continue
        data: dict[str, str] | None = None
        stamp = project.stat().st_mtime
        style_json = project / ".style.json"
        if style_json.is_file():
            try:
                raw = json.loads(style_json.read_text(encoding="utf-8"))
                data = {key: str(raw.get(key, "")) for key in VARIETY_KEYS}
                stamp = style_json.stat().st_mtime
            except (OSError, ValueError):
                data = None
        if data is None:
            md = project / "design-direction.md"
            if md.is_file():
                try:
                    data = _parse_design_direction(md.read_text(encoding="utf-8"))
                    stamp = md.stat().st_mtime
                except OSError:
                    data = None
        if data and any(data.values()):
            items.append((stamp, data))
    items.sort(key=lambda item: item[0], reverse=True)
    return [data for _, data in items[:limit]]


def _axis(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip().lower()


def _variety_score(style: dict, other: dict[str, str]) -> int:
    axes = style.get("variety_axes", {})
    return sum(1 for key in VARIETY_KEYS if _axis(axes.get(key)) != _axis(other.get(key)))


def _pick_once(
    slug: str = "projeto",
    archetype: str | None = None,
    vibe: str | None = None,
    motion: int | None = None,
    budget: str | None = None,
    seed: str | None = None,
    background: str | None = None,
    composition: str | None = None,
    signature_id: str | None = None,
    avoid: list[dict[str, str]] | None = None,
) -> dict:
    key = seed or slug
    avoid = avoid or []
    avoid_backgrounds = {
        item_id
        for item_id in (_id_for(BACKGROUNDS, recent.get("background")) for recent in avoid)
        if item_id
    }
    avoid_compositions = {
        item_id
        for item_id in (_id_for(COMPOSITIONS, recent.get("composition")) for recent in avoid)
        if item_id
    }
    avoid_signatures = {
        item_id
        for item_id in (_id_for(SIGNATURES, recent.get("signature")) for recent in avoid)
        if item_id
    }
    if archetype:
        if archetype not in ARCHETYPES:
            raise ValueError(f"arquétipo desconhecido: {archetype}")
        archetype_id = archetype
    else:
        candidates = list(ARCHETYPES)
        if vibe:
            needle = _normalize(vibe)
            filtered = [
                name for name, data in ARCHETYPES.items()
                if any(needle in _normalize(tag) or _normalize(tag) in needle for tag in data["tags"])
            ]
            if filtered:
                candidates = filtered
        else:
            hinted = infer_archetypes(slug)
            if hinted:
                candidates = hinted[:2] if len(hinted) > 1 else hinted
        archetype_id = candidates[_seed_int(key, "archetype") % len(candidates)]

    data = ARCHETYPES[archetype_id]
    palette_key = data["palettes"][_seed_int(key, archetype_id, "palette") % len(data["palettes"])]
    type_key = data["types"][_seed_int(key, archetype_id, "type") % len(data["types"])]
    layout = data["layouts"][_seed_int(key, archetype_id, "layout") % len(data["layouts"])]
    motif = MOTIFS[_seed_int(key, archetype_id, "motif") % len(MOTIFS)]
    hue_shift = ((_seed_int(key, archetype_id, "hue") % 9) - 4) * 3.0

    palette = build_palette(palette_key, hue_shift=hue_shift)
    typography = TYPES[type_key]

    tier = data["motion"]["tier"] if motion is None else int(motion)
    if tier not in (0, 1, 2, 3):
        raise ValueError("motion deve ser 0, 1, 2 ou 3")
    signature = data["motion"]["signature"] if tier == data["motion"]["tier"] else TIER_SIGNATURES[tier]

    budget_name = budget or data["budget"]
    if budget_name not in BUDGETS:
        raise ValueError("budget deve ser leve, padrao ou rico")

    if background:
        if background not in BACKGROUNDS:
            raise ValueError(f"fundo desconhecido: {background}")
        background_data = BACKGROUNDS[background]
        if tier < background_data["tier_min"]:
            raise ValueError(f"o fundo '{background}' exige tier {background_data['tier_min']}+")
        if BUDGET_RANK[budget_name] < BUDGET_RANK[background_data["budget"]]:
            raise ValueError(f"o fundo '{background}' exige budget {background_data['budget']}+")
    else:
        background = _choose_background(key, archetype_id, tier, budget_name, avoid_backgrounds)
    background_data = BACKGROUNDS[background]

    if composition:
        if composition not in COMPOSITIONS:
            raise ValueError(f"composição desconhecida: {composition}")
    else:
        composition = _choose_composition(key, archetype_id, avoid_compositions)
    composition_data = COMPOSITIONS[composition]

    if signature_id:
        if signature_id not in SIGNATURES:
            raise ValueError(f"assinatura desconhecida: {signature_id}")
        if tier < SIGNATURES[signature_id]["tier_min"]:
            raise ValueError(f"a assinatura '{signature_id}' exige tier {SIGNATURES[signature_id]['tier_min']}+")
    else:
        signature_id = _choose_signature(key, archetype_id, tier, avoid_signatures)
    signature_data = SIGNATURES[signature_id]

    shape = data["shape"]
    css = f"""/* @tokens:start */
:root {{
  color-scheme: {palette['mode']};
  --bg: {palette['bg_hex']};
  --bg: {oklch_css(palette['bg'])};
  --surface: {palette['surface_hex']};
  --surface: {oklch_css(palette['surface'])};
  --text: {palette['text_hex']};
  --text: {oklch_css(palette['text'])};
  --muted: {palette['muted_hex']};
  --muted: {oklch_css(palette['muted'])};
  --accent: {palette['accent_hex']};
  --accent: {oklch_css(palette['accent'])};
  --accent-ink: {palette['accent_ink_hex']};
  --accent-ink: {oklch_css(palette['accent_ink'])};
  --support: {palette['support_hex']};
  --support: {oklch_css(palette['support'])};
  --border: {palette['border_hex']};
  --border: {oklch_css(palette['border'])};

  --font-display: {typography['display_stack']};
  --font-body: {typography['body_stack']};
  --display-weight: {typography['display_weight']};
  --tracking-display: {typography['tracking']};
  --display-case: {typography['case']};

  --radius-sm: {shape['radius'][0]};
  --radius-md: {shape['radius'][1]};
  --radius-lg: {shape['radius'][2]};
  --border-width: {shape['border']};
  --shadow: {shape['shadow']};
  --image-filter: none;
  --grain-opacity: {0.035 if data['texture'] not in ('nenhuma textura', 'nenhuma textura; só grid, réguas e contraste') else 0};
  --grid-opacity: {0.06 if 'grid' in data['texture'].lower() else 0};

  --dur-fast: 140ms;
  --dur-base: 420ms;
  --dur-slow: 760ms;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);
  --motion-tier: {tier};
}}
/* @tokens:end */"""

    fonts_url = "https://fonts.googleapis.com/css2?family=" + typography["google"] + "&display=swap"
    fonts_html = f"""<!-- @fonts:start -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="{fonts_url.replace('&', '&amp;')}" rel="stylesheet">
    <!-- @fonts:end -->"""

    result = {
        "slug": slug,
        "seed": key,
        "archetype": archetype_id,
        "archetype_name": data["name"],
        "concept": data["concept"],
        "tags": data["tags"],
        "palette": palette,
        "typography": typography,
        "layout": layout,
        "motif": motif,
        "texture": data["texture"],
        "image": data["image"],
        "motion": {
            "tier": tier,
            "label": TIER_LABELS[tier],
            "signature": signature,
            "allowed": data["motion"]["allowed"],
            "reduced_motion": "obrigatório: desligar entrada, parallax e marquee; manter foco e feedback",
            "reduced_data": "obrigatório em tier 3: não carregar lib de animação nem vídeo; servir poster/estático",
        },
        "budget": {
            "name": budget_name,
            "label": BUDGET_LABELS[budget_name],
            **BUDGETS[budget_name],
        },
        "do": data["do"],
        "dont": data["dont"],
        "background": {
            "id": background,
            "name": background_data["name"],
            "description": background_data["description"],
            "tier_min": background_data["tier_min"],
            "budget": background_data["budget"],
            "html": background_data["html"],
            "css": background_data["css"],
            "js": background_data["js"],
        },
        "composition": {
            "id": composition,
            "name": composition_data["name"],
            "description": composition_data["description"],
            "css": composition_data["css"] + "\n" + MOBILE_RESET,
        },
        "signature": {
            "id": signature_id,
            "name": signature_data["name"],
            "description": signature_data["description"],
            "tier_min": signature_data["tier_min"],
            "html": signature_data["html"],
            "css": signature_data["css"],
            "js": signature_data["js"],
        },
        "css_tokens": css,
        "fonts_url": fonts_url,
        "fonts_html": fonts_html,
        "identity_axes": {
            "arquétipo": data["name"],
            "paleta": palette["name"],
            "tipografia": typography["name"],
            "layout": layout,
            "textura": data["texture"],
            "motivo": motif,
            "fundo": background_data["name"],
            "composição": composition_data["name"],
            "assinatura": signature_data["name"],
            "movimento": TIER_LABELS[tier],
        },
        "variety_axes": {
            "archetype": data["name"],
            "palette": palette["name"],
            "typography": typography["name"],
            "layout": layout,
            "background": background_data["name"],
            "composition": composition_data["name"],
            "signature": signature_data["name"],
            "motion": TIER_LABELS[tier],
        },
    }
    return result


def pick(
    slug: str = "projeto",
    archetype: str | None = None,
    vibe: str | None = None,
    motion: int | None = None,
    budget: str | None = None,
    seed: str | None = None,
    background: str | None = None,
    composition: str | None = None,
    signature: str | None = None,
    avoid: list[dict[str, str]] | None = None,
) -> dict:
    """Escolhe uma direção e, se houver histórico, garante variedade.

    Tenta até 24 seeds. Aceita a primeira combinação com pelo menos 4 eixos
    diferentes de **cada** um dos últimos projetos; se não conseguir, devolve a
    mais diferente encontrada.
    """
    base_seed = seed or slug
    if not avoid:
        return _pick_once(
            slug=slug,
            archetype=archetype,
            vibe=vibe,
            motion=motion,
            budget=budget,
            seed=base_seed,
            background=background,
            composition=composition,
            signature_id=signature,
        )

    best: dict | None = None
    best_score = -1
    for attempt in range(24):
        candidate_seed = base_seed if attempt == 0 else f"{base_seed}|v{attempt}"
        result = _pick_once(
            slug=slug,
            archetype=archetype,
            vibe=vibe,
            motion=motion,
            budget=budget,
            seed=candidate_seed,
            background=background,
            composition=composition,
            signature_id=signature,
            avoid=avoid,
        )
        score = min(_variety_score(result, recent) for recent in avoid)
        if score > best_score:
            best = result
            best_score = score
        if score >= 4:
            return result
    return best or _pick_once(
        slug=slug,
        archetype=archetype,
        vibe=vibe,
        motion=motion,
        budget=budget,
        seed=base_seed,
        background=background,
        composition=composition,
        signature_id=signature,
    )


# ---------------------------------------------------------------------------
# Markdown e CLI
# ---------------------------------------------------------------------------


def design_direction_md(style: dict) -> str:
    p = style["palette"]
    t = style["typography"]
    m = style["motion"]
    b = style["budget"]
    rows = [
        ("Arquétipo", style["archetype_name"]),
        ("Conceito", style["concept"]),
        ("Paleta", p["name"]),
        ("Tipografia", t["name"]),
        ("Layout", style["layout"]),
        ("Fundo", f'{style["background"]["name"]} — {style["background"]["description"]}'),
        ("Composição", f'{style["composition"]["name"]} — {style["composition"]["description"]}'),
        ("Assinatura", f'{style["signature"]["name"]} — {style["signature"]["description"]}'),
        ("Motivo gráfico", style["motif"]),
        ("Textura", style["texture"]),
        ("Imagem", style["image"]),
        ("Movimento", f"tier {m['tier']} — {m['signature']}"),
        ("Orçamento de dados", b["label"]),
    ]
    axes = "\n".join(f"| {k} | {v} |" for k, v in rows)
    palette_rows = "\n".join(
        f"| `--{name}` | `{oklch_css(value)}` | `{hexv}` | {use} |"
        for name, value, hexv, use in [
            ("bg", p["bg"], p["bg_hex"], "fundo"),
            ("surface", p["surface"], p["surface_hex"], "superfícies"),
            ("text", p["text"], p["text_hex"], "texto"),
            ("muted", p["muted"], p["muted_hex"], "texto secundário"),
            ("accent", p["accent"], p["accent_hex"], "ação/destaque"),
            ("accent-ink", p["accent_ink"], p["accent_ink_hex"], "texto sobre acento"),
            ("border", p["border"], p["border_hex"], "bordas"),
        ]
    )
    do_list = "\n".join(f"- {item}" for item in style["do"])
    dont_list = "\n".join(f"- {item}" for item in style["dont"])
    return f"""# Direção de arte — {style['slug']}

> Gerado por `pick_style.py`. Use como ponto de partida; ajustes precisam ser registrados em `design.md`.

## 1. Identidade em uma frase

**{style['concept']}**

| Eixo | Escolha |
|---|---|
{axes}

## 2. Paleta

| Token | OKLCH | Hex | Uso |
|---|---|---|---|
{palette_rows}

Contraste conferido: texto/fundo **{p['contrast_text']}:1**; muted/fundo **{p['contrast_muted']}:1**; acento/fundo **{p['contrast_accent']}:1**; texto/acento **{p['contrast_ink']}:1**.

## 3. Tipografia

- Display: **{t['display']}** (peso {t['display_weight']}, tracking {t['tracking']}, caixa {t['case']})
- Texto: **{t['body']}**
- Google Fonts: `{style['fonts_url']}`
- Máximo de 2 famílias e 3–4 pesos. `font-display: swap`.

## 4. Layout e forma

- {style['layout']}
- Motivo gráfico de assinatura: **{style['motif']}** (repita em 2–3 lugares, não em todos).
- Textura: {style['texture']}
- Imagem: {style['image']}

## 5. Fundo, composição e assinatura

- **Fundo — {style['background']['name']}:** {style['background']['description']}
  - Tier mínimo {style['background']['tier_min']}; orçamento {style['background']['budget']}.
  - Uma única superfície animada. O resto da página fica quieto.
- **Composição — {style['composition']['name']}:** {style['composition']['description']}
  - Muda o hero, o ritmo das seções e a grade de cards; a ordem do DOM não muda.
- **Assinatura — {style['signature']['name']}:** {style['signature']['description']}
  - `none` é válido: sites silenciosos também têm personalidade.

Regras: o fundo é `aria-hidden="true"`, `pointer-events: none` e tem fallback estático. `prefers-reduced-motion` desliga o movimento; `prefers-reduced-data` esconde canvas/vídeo. Não empilhe fundo animado com parallax, marquee e tilt no mesmo site.

## 6. Movimento

- **Tier {m['tier']} — {m['signature']}**
- Técnicas permitidas: {', '.join(m['allowed'])}.
- `prefers-reduced-motion`: {m['reduced_motion']}
- `prefers-reduced-data`: {m['reduced_data']}

## 7. Orçamento de dados

- **{b['label']}**
- JS ≤ {b['js_kb']} KB · CSS ≤ {b['css_kb']} KB · imagens ≤ {b['images_kb']} KB · requisições ≤ {b['requests']}.
- Meça o total transferido, não só o que está no HTML.

## 8. Faça

{do_list}

## 9. Evite

{dont_list}

## 10. Variedade

Este projeto precisa ser reconhecível como diferente dos últimos três. Confira os oito eixos:

| Eixo | Este projeto |
|---|---|
| Arquétipo | {style['variety_axes']['archetype']} |
| Paleta | {style['variety_axes']['palette']} |
| Tipografia | {style['variety_axes']['typography']} |
| Layout | {style['variety_axes']['layout']} |
| Fundo | {style['variety_axes']['background']} |
| Composição | {style['variety_axes']['composition']} |
| Assinatura | {style['variety_axes']['signature']} |
| Movimento | {style['variety_axes']['motion']} |

Se **4 ou mais** eixos repetirem o mesmo projeto recente, troque antes de codar. O `new_site.py` já tenta evitar repetição; o designer tem a palavra final e registra a decisão em `design.md`.

## 11. Como aplicar

1. Cole o bloco `@tokens` em `site/styles.css`.
2. Cole o bloco `@fonts` no `<head>` de `site/index.html`.
3. Ajuste `data-archetype`, `data-motion`, `data-budget`, `data-background`, `data-composition` e `data-signature` no `<html>`.
4. Injete o HTML do fundo, o HTML da assinatura e os blocos de CSS/JS nos marcadores `@background`, `@composition` e `@signature` do starter. O `new_site.py` faz isso automaticamente.
5. Se mudar paleta, tipografia, fundo, composição ou layout, registre o motivo em `design.md` e confira contraste e movimento reduzido.
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gera uma direção de arte única para um site")
    ap.add_argument("slug", nargs="?", default="projeto", help="slug do projeto")
    ap.add_argument("--archetype", choices=sorted(ARCHETYPES), help="força um arquétipo")
    ap.add_argument("--vibe", help="filtra arquétipos por palavra-chave (ex.: saude, tech, luxo)")
    ap.add_argument("--motion", type=int, choices=[0, 1, 2, 3], help="tier de movimento")
    ap.add_argument("--budget", choices=["leve", "padrao", "rico"], help="orçamento de dados")
    ap.add_argument("--seed", help="seed alternativa para variar a escolha")
    ap.add_argument("--background", choices=sorted(BACKGROUNDS), help="força um fundo")
    ap.add_argument("--composition", choices=sorted(COMPOSITIONS), help="força uma composição")
    ap.add_argument("--signature", choices=sorted(SIGNATURES), help="força uma assinatura")
    ap.add_argument("--avoid-recent", help="pasta de projetos: evita repetir os últimos 3")
    ap.add_argument("--json", action="store_true", help="imprime JSON")
    ap.add_argument("--style-json", help="grava o JSON completo do estilo (para o new_site)")
    ap.add_argument("--write", help="grava um markdown com a direção")
    ap.add_argument("--list", action="store_true", help="lista os arquétipos")
    args = ap.parse_args(argv)

    if args.list:
        print("Arquétipos disponíveis:\n")
        for name, data in ARCHETYPES.items():
            print(f"  {name:14} {data['name']:18} tier {data['motion']['tier']} · {data['budget']}")
            print(f"  {'':14} {data['concept']}")
            print(f"  {'':14} tags: {', '.join(data['tags'][:6])}\n")
        return 0

    try:
        avoid = load_recent_styles(args.avoid_recent) if args.avoid_recent else []
        style = pick(
            slug=args.slug,
            archetype=args.archetype,
            vibe=args.vibe,
            motion=args.motion,
            budget=args.budget,
            seed=args.seed,
            background=args.background,
            composition=args.composition,
            signature=args.signature,
            avoid=avoid,
        )
    except ValueError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1

    wrote = False
    if args.write:
        path = Path(args.write).expanduser().resolve()
        path.write_text(design_direction_md(style), encoding="utf-8", newline="\n")
        print(f"Direção gravada em {path}")
        wrote = True

    if args.style_json:
        path = Path(args.style_json).expanduser().resolve()
        path.write_text(json.dumps(style, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
        print(f"Estilo gravado em {path}")
        wrote = True

    if wrote:
        return 0

    if args.json:
        print(json.dumps(style, ensure_ascii=False, indent=2))
        return 0

    p = style["palette"]
    t = style["typography"]
    m = style["motion"]
    b = style["budget"]
    print(f"\nDireção de arte — {style['slug']}\n")
    print(f"Arquétipo:   {style['archetype_name']} ({style['archetype']})")
    print(f"Conceito:    {style['concept']}")
    print(f"Paleta:      {p['name']} · fundo {p['bg_hex']} · acento {p['accent_hex']}")
    print(f"Tipografia:  {t['name']}")
    print(f"Layout:      {style['layout']}")
    print(f"Fundo:       {style['background']['name']} — {style['background']['description']}")
    print(f"Composição:  {style['composition']['name']} — {style['composition']['description']}")
    print(f"Assinatura:  {style['signature']['name']} — {style['signature']['description']}")
    print(f"Motivo:      {style['motif']}")
    print(f"Movimento:   tier {m['tier']} — {m['signature']}")
    print(f"Dados:       {b['label']}")
    print(f"\nContraste:   texto {p['contrast_text']}:1 · muted {p['contrast_muted']}:1 · acento {p['contrast_accent']}:1")
    print("\nFaça:")
    for item in style["do"]:
        print(f"  + {item}")
    print("Evite:")
    for item in style["dont"]:
        print(f"  - {item}")
    print("\nPara gravar: python pick_style.py {slug} --write design-direction.md".format(slug=style["slug"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
