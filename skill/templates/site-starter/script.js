/* Starter da Hermes Web Agency — comportamento por tier de movimento.
   O site funciona sem este arquivo; ele só adiciona conforto e navegação. */
(() => {
  const root = document.documentElement;
  root.classList.add("js");

  const tier = Number(root.dataset.motion || 1);
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const reducedData =
    window.matchMedia("(prefers-reduced-data: reduce)").matches ||
    navigator.connection?.saveData === true;

  /* ---------- menu mobile ---------- */
  const toggle = document.querySelector("[data-menu]");
  const nav = document.querySelector("[data-nav]");

  if (toggle && nav) {
    const setOpen = (open) => {
      nav.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", String(open));
    };

    toggle.addEventListener("click", () => {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });

    nav.addEventListener("click", (event) => {
      if (event.target.closest("a")) setOpen(false);
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") setOpen(false);
    });

    const desktop = window.matchMedia("(min-width: 44.01rem)");
    desktop.addEventListener("change", (event) => {
      if (event.matches) setOpen(false);
    });
  }

  /* ---------- ano no rodapé ---------- */
  const year = document.getElementById("ano");
  if (year) year.textContent = String(new Date().getFullYear());

  /* ---------- reveal por tier ---------- */
  const items = document.querySelectorAll(".reveal");

  if (tier >= 1 && !reducedMotion && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.12 }
    );
    items.forEach((item) => observer.observe(item));
  } else {
    items.forEach((item) => item.classList.add("is-visible"));
  }

  /* ---------- barra de progresso (fallback sem scroll-driven) ---------- */
  const progress = document.querySelector(".scroll-progress span");
  const supportsScrollTimeline = CSS.supports?.("animation-timeline: scroll()");

  if (tier >= 2 && progress && !reducedMotion && !supportsScrollTimeline) {
    let frame = 0;
    const update = () => {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const value = max > 0 ? window.scrollY / max : 0;
      progress.style.transform = `scaleX(${Math.min(1, Math.max(0, value))})`;
      frame = 0;
    };
    window.addEventListener(
      "scroll",
      () => {
        if (!frame) frame = requestAnimationFrame(update);
      },
      { passive: true }
    );
    update();
  }

  /* ---------- gancho para lib pesada (tier 2/3) ----------
     Só carregue depois do LCP, e nunca com reduced-motion ou reduced-data.
     Exemplo:
     if (tier >= 2 && !reducedMotion && !reducedData) {
       import("https://cdn.jsdelivr.net/npm/motion@12/+esm").then(({ animate }) => {
         // use a lib
       });
     }
  */
  /* ---------- fundo e assinatura (injetados por new_site.py) ---------- */
  /* @background-js:start */
  /* @background-js:end */

  /* @signature-js:start */
  /* @signature-js:end */
})();
