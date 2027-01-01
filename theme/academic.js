/* Progressive enhancement: all content/downloads are present without JavaScript. */
document.documentElement.classList.add("js");
for (const container of document.querySelectorAll("[data-list]")) {
  const records = [...container.querySelectorAll("[data-item]")].map(node => ({
    node, data: JSON.parse(node.dataset.item)
  }));
  const pickers = [...container.querySelectorAll("[data-filter]")];
  const search = container.querySelector("[data-search]");
  const status = container.querySelector("[data-status]");
  const reset = container.querySelector("[data-reset]");
  const empty = container.querySelector("[data-empty]");
  const params = new URLSearchParams(location.search);
  const names = ["type", "tag", "section", "material", "format", "series", "lang", "year", "month"];
  for (const input of pickers) {
    const value = params.get(input.dataset.filter) || "";
    if ([...input.options].some(option => option.value === value)) input.value = value;
  }
  if (search) search.value = params.get("q") || "";
  function filter(updateUrl = true) {
    const state = Object.fromEntries(pickers.map(input => [input.dataset.filter, input.value]));
    const q = search?.value.trim().toLocaleLowerCase() || "";
    let hits = 0;
    for (const {node, data} of records) {
      const pass = (!q || data.search.toLocaleLowerCase().includes(q)) &&
        (!state.type || data.type === state.type) &&
        (!state.tag || data.tags.includes(state.tag)) &&
        (!state.section || data.sections.includes(state.section)) &&
        (!state.series || data.series.includes(state.series)) &&
        (!state.lang || data.lang === state.lang) &&
        (!state.year || (data.date ? data.date.slice(0, 4) : "undated") === state.year) &&
        (!state.month || (data.date || "").slice(5, 7) === state.month) &&
        (!(state.material || state.format) || data.files.some(file =>
          (!state.material || file.role === state.material) &&
          (!state.format || file.format === state.format)));
      node.hidden = !pass;
      if (pass) hits++;
      for (const file of node.querySelectorAll("[data-file-role]")) {
        file.hidden = Boolean((state.material && file.dataset.fileRole !== state.material) ||
          (state.format && file.dataset.fileFormat !== state.format));
      }
    }
    for (const group of container.querySelectorAll(".record-group")) {
      group.hidden = ![...group.querySelectorAll("[data-item]")].some(node => !node.hidden);
    }
    if (status) status.textContent = hits + (hits === 1 ? " entry" : " entries");
    if (empty) empty.hidden = hits > 0;
    if (updateUrl && location.protocol !== "file:") {
      const url = new URL(location.href);
      for (const name of [...names, "q"]) url.searchParams.delete(name);
      for (const [key, value] of Object.entries(state)) if (value) url.searchParams.set(key, value);
      if (q) url.searchParams.set("q", search.value.trim());
      history.replaceState(null, "", url);
    }
  }
  for (const input of pickers) input.addEventListener("change", () => filter());
  search?.addEventListener("input", () => filter());
  reset?.addEventListener("click", () => {
    for (const input of pickers) input.value = "";
    if (search) search.value = "";
    filter();
  });
  filter(false);
}
