/* Reveal folded auxiliary content before following a heading or block link. */
(() => {
  "use strict";
  if (!document.querySelector(".callout")) return;
  function reveal(fragment, scroll = true) {
    let target;
    try {target = document.getElementById(decodeURIComponent(fragment.replace(/^#/, "")));}
    catch (_) {return;}
    if (!target || !target.closest(".callout")) return;
    let node = target;
    while (node) {
      if (node.tagName === "DETAILS") node.open = true;
      node = node.parentElement;
    }
    if (scroll) requestAnimationFrame(() => target.scrollIntoView({block:"start"}));
  }
  const followHash = () => reveal(window.location.hash);
  document.addEventListener("click", event => {
    const link = event.target.closest && event.target.closest("a[href]");
    if (!link || event.defaultPrevented || event.button > 0 || event.metaKey || event.ctrlKey
        || event.shiftKey || event.altKey || link.target || link.hasAttribute("download")) return;
    let url;
    try {url = new URL(link.href, window.location.href);}
    catch (_) {return;}
    if (url.origin === window.location.origin && url.pathname === window.location.pathname
        && url.search === window.location.search && url.hash) reveal(url.hash);
  });
  window.addEventListener("hashchange", followHash);
  // Open an initial destination while MathJax is still loading, then correct
  // its scroll position once formula layout has settled.
  reveal(window.location.hash, false);
  function ready() {
    followHash();
    const promise = window.AcademicMath && window.AcademicMath.promise;
    if (promise) promise.then(followHash, followHash);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready, {once:true});
  else ready();
})();
