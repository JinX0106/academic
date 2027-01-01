/* Responsive placement and reading position; outline links exist without JS. */
(() => {
  "use strict";
  const layouts = [...document.querySelectorAll(".article-layout")];
  if (!layouts.length) return;
  const breakpoint = window.matchMedia("(min-width:1200px)");

  for (const layout of layouts) {
    const article = layout.querySelector("article.paper");
    const prose = article && article.querySelector(":scope > .prose");
    const aside = layout.querySelector("[data-article-toc]");
    if (!prose || !aside) continue;
    const disclosure = aside.querySelector("details");
    const entries = [...aside.querySelectorAll('nav a[href^="#"]')].map(link => {
      let heading;
      try {heading = document.getElementById(decodeURIComponent(link.getAttribute("href").slice(1)));}
      catch (_) {return null;}
      return heading && prose.contains(heading) ? {link, heading} : null;
    }).filter(Boolean);
    if (!entries.length) continue;
    let queued = false;
    let current = null;

    function markPosition() {
      queued = false;
      const visible = entries.filter(({heading}) => heading.getClientRects().length);
      let active = visible[0];
      for (const entry of visible) {
        if (entry.heading.getBoundingClientRect().top <= 120) active = entry;
      }
      if (active === current) return;
      if (current) current.link.removeAttribute("aria-current");
      current = active;
      if (current) current.link.setAttribute("aria-current", "location");
    }

    function schedule() {
      if (queued) return;
      queued = true;
      requestAnimationFrame(markPosition);
    }

    function place() {
      if (breakpoint.matches) layout.appendChild(aside);
      else article.insertBefore(aside, prose);
      layout.classList.toggle("toc-sidebar", breakpoint.matches);
      disclosure.open = breakpoint.matches;
      schedule();
    }

    function reveal(heading) {
      let node = heading.parentElement;
      while (node && node !== prose) {
        if (node.tagName === "DETAILS") node.open = true;
        node = node.parentElement;
      }
    }

    function followHash() {
      let target;
      try {target = decodeURIComponent(window.location.hash.slice(1));}
      catch (_) {return;}
      const entry = entries.find(({link}) => decodeURIComponent(link.getAttribute("href").slice(1)) === target);
      if (!entry) return;
      reveal(entry.heading);
      entry.heading.scrollIntoView({block:"start"});
      schedule();
    }

    for (const entry of entries) entry.link.addEventListener("click", () => {
      reveal(entry.heading);
      // Keep native fragment URLs, keyboard navigation and browser history.
      schedule();
    });
    window.addEventListener("scroll", schedule, {passive:true});
    window.addEventListener("resize", schedule);
    window.addEventListener("hashchange", followHash);
    document.addEventListener("toggle", schedule, true);
    if (breakpoint.addEventListener) breakpoint.addEventListener("change", place);
    else breakpoint.addListener(place);
    if (typeof ResizeObserver !== "undefined") new ResizeObserver(schedule).observe(prose);
    place();

    // Deferred MathJax setup runs after this script. Wait until it has installed
    // its promise before correcting an initial fragment's position.
    function afterScripts() {
      const promise = window.AcademicMath && window.AcademicMath.promise;
      if (promise) promise.then(followHash, followHash);
      else followHash();
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(schedule);
    }
    if (document.readyState !== "complete") document.addEventListener("DOMContentLoaded", afterScripts, {once:true});
    else afterScripts();
  }
})();
