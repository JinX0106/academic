/* One controller owns panel visibility; filter values stay in the existing state. */
(() => {
  "use strict";
  for (const container of document.querySelectorAll("[data-list]")) {
    const facets = [...container.querySelectorAll("[data-facet-fields]")].map(node => ({
      node, trigger: node.querySelector("[data-open-facet]"), panel: node.querySelector(".facet-panel")
    })).filter(facet => facet.trigger && facet.panel);
    if (!facets.length || container.dataset.filterPanelsReady) continue;
    container.dataset.filterPanelsReady = "true";
    const states = new Map([...container.querySelectorAll("select[data-filter]")].map(node => [node.dataset.filter,node]));
    let active = null;
    function open(next, returnFocus = false) {
      const previous = active;
      active = next;
      for (const facet of facets) {
        const expanded = facet === active;
        facet.panel.hidden = !expanded;
        facet.trigger.setAttribute("aria-expanded", String(expanded));
        facet.node.classList.toggle("is-open", expanded);
      }
      if (returnFocus && previous) previous.trigger.focus({preventScroll: true});
    }
    function sync() {
      for (const {node: facet} of facets) {
        const values = facet.dataset.facetFields.split(" ").map(key => states.get(key)).filter(Boolean);
        const labels = values.filter(node => node.value).map(node => [...node.options].find(option => option.value === node.value)?.textContent || node.value);
        facet.querySelector("[data-facet-value]").textContent = labels.join(" · ");
        facet.classList.toggle("is-filtered", labels.length > 0);
        for (const button of facet.querySelectorAll("[data-filter-choice]")) {
          const active = states.get(button.dataset.filterChoice)?.value === button.dataset.value;
          button.setAttribute("aria-pressed", String(active));
        }
      }
    }
    for (const facet of facets) {
      facet.trigger.addEventListener("click", () => open(active === facet ? null : facet));
      facet.node.querySelector("[data-close-facet]").addEventListener("click", () => open(null, true));
      facet.node.addEventListener("keydown", event => {
        if (event.key === "Escape" && active === facet) {open(null, true);event.preventDefault();}
      });
      for (const button of facet.node.querySelectorAll("[data-filter-choice]")) {
        button.addEventListener("click", () => {
          const state = states.get(button.dataset.filterChoice);
          if (!state) return;
          state.value=button.dataset.value;
          state.dispatchEvent(new Event("change", {bubbles:true}));
          if (!facet.node.dataset.facetFields.includes(" ")) open(null, true);
        });
      }
    }
    for (const state of states.values()) state.addEventListener("change",sync);
    container.querySelector("[data-reset]")?.addEventListener("click", () => {open(null);sync();});
    const closeOutside = event => {
      if (active && !active.node.contains(event.target)) open(null);
    };
    document.addEventListener("pointerdown", closeOutside);
    document.addEventListener("focusin", closeOutside);
    open(null);
    sync();
  }
})();
