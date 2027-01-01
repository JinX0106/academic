/* Mark long display equations as keyboard-focusable scroll regions. */
(() => {
  "use strict";
  const blocks = [...document.querySelectorAll("span.math.display")];
  if (!blocks.length) return;
  const zh = document.documentElement.lang.toLowerCase().startsWith("zh");
  const hintText = zh ? "↔ 左右滚动查看完整公式" : "↔ Scroll to view the full formula";
  const label = zh ? "公式，可左右滚动查看完整内容" : "Mathematical expression, scroll horizontally to read in full";
  const entries = blocks.map(node => ({node, hint: null,
    original: Object.fromEntries(["tabindex", "role", "aria-label"].map(key => [key, node.getAttribute(key)]))
  }));
  let queued = false;
  const renderPromise = window.AcademicMath && window.AcademicMath.promise;
  let canMeasure = !renderPromise;

  function restoreAttributes(item) {
    for (const [key, value] of Object.entries(item.original)) {
      if (value === null) item.node.removeAttribute(key);
      else item.node.setAttribute(key, value);
    }
  }

  function update() {
    queued = false;
    for (const item of entries) {
      const node = item.node;
      const wide = node.clientWidth > 0 && node.scrollWidth > node.clientWidth + 2;
      if (wide) {
        node.setAttribute("tabindex", "0");
        node.setAttribute("role", "region");
        node.setAttribute("aria-label", label);
        if (!item.hint) {
          item.hint = document.createElement("small");
          item.hint.className = "equation-scroll-hint";
          item.hint.setAttribute("aria-hidden", "true");
          item.hint.textContent = hintText;
          node.appendChild(item.hint);
        }
      } else if (item.hint) {
        item.hint.remove();
        item.hint = null;
        restoreAttributes(item);
      }
    }
  }

  function schedule() {
    if (!canMeasure || queued) return;
    queued = true;
    requestAnimationFrame(update);
  }

  window.addEventListener("resize", schedule);
  // Closed Research abstracts have no width until they are expanded.
  document.addEventListener("toggle", schedule, true);
  if (typeof ResizeObserver !== "undefined") {
    const observer = new ResizeObserver(schedule);
    blocks.forEach(node => observer.observe(node));
  }
  if (renderPromise) {
    const finished = () => {canMeasure = true;schedule();};
    renderPromise.then(finished, finished);
  } else {
    schedule();
  }
})();
