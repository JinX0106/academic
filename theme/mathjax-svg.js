/* MathJax SVG: the same version, TeX font and SVG configuration as preview D. */
(() => {
  "use strict";
  const targets = [...document.querySelectorAll("span.math.inline, span.math.display")];
  if (!targets.length) return;

  const source = "https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg-full.js";
  const state = window.AcademicMath = {
    status: "loading", source, expected: targets.length, rendered: 0
  };
  const zh = document.documentElement.lang.toLowerCase().startsWith("zh");
  const words = zh ? {
    loading: "公式正在加载……",
    slow: "公式加载较慢，可以稍候或重新加载页面。",
    error: "公式暂未完成排版，请重新加载页面重试。",
    retry: "重新加载"
  } : {
    loading: "Loading formulas…",
    slow: "Formulas are taking longer to load. You can wait or reload this page.",
    error: "Formulas could not be typeset. Please reload this page to try again.",
    retry: "Reload"
  };
  let notice;
  function showNotice(text, retry = false) {
    if (!notice) {
      notice = document.createElement("p");
      notice.className = "math-render-status";
      notice.setAttribute("role", "status");
      const host = document.querySelector("main") || document.body;
      host.insertBefore(notice, host.firstChild);
    }
    notice.textContent = text;
    if (retry) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = words.retry;
      button.addEventListener("click", () => window.location.reload());
      notice.appendChild(button);
    }
  }
  const reveal = () => targets.forEach(node => node.classList.remove("math-pending"));
  targets.forEach(node => node.classList.add("math-pending"));
  const loadingTimer = setTimeout(() => {
    if (state.status === "loading") showNotice(words.loading);
  }, 1500);
  const slowTimer = setTimeout(() => {
    if (state.status === "loading") showNotice(words.slow, true);
  }, 25000);

  window.MathJax = {
    startup: {typeset: false},
    svg: {fontCache: "local"}
  };
  const script = document.createElement("script");
  script.id = "academic-mathjax-svg-loader";
  script.src = source;
  script.async = true;
  state.promise = new Promise((resolve, reject) => {
    script.onerror = () => reject(new Error("MathJax download failed"));
    script.onload = () => {
      Promise.resolve().then(() => {
        if (!window.MathJax.startup || !window.MathJax.startup.promise) {
          throw new Error("MathJax startup is unavailable");
        }
        return window.MathJax.startup.promise;
      }).then(() => window.MathJax.typesetPromise(targets)).then(resolve, reject);
    };
    document.head.appendChild(script);
  }).then(() => {
    state.rendered = targets.filter(node => node.querySelector('mjx-container[jax="SVG"] > svg')).length;
    state.errors = targets.reduce((total, node) => total +
      node.querySelectorAll('[data-mml-node="merror"], [data-mjx-error]').length, 0);
    if (state.rendered !== state.expected || state.errors) {
      throw new Error(`MathJax rendered ${state.rendered}/${state.expected} formulas; errors: ${state.errors}`);
    }
    state.status = "ready";
    state.version = window.MathJax.version;
    if (notice) notice.remove();
    return true;
  }).catch(error => {
    state.status = "error";
    state.error = String(error && error.message ? error.message : error);
    showNotice(words.error, true);
    return false;
  }).finally(() => {
    clearTimeout(loadingTimer);
    clearTimeout(slowTimer);
    // Keep the original TeX visible if the network or a formula fails.
    reveal();
  });
})();
