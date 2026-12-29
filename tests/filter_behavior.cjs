// Exercise the shipped frontend against a minimal DOM contract.
// This checks behavior, not browser layout; the latter needs a real browser.
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const items = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const source = fs.readFileSync(process.argv[2], "utf8");
function element(props = {}) {
  return Object.assign({
    value: "", hidden: false, dataset: {}, options: [], events: {},
    addEventListener(name, handler) { this.events[name] = handler; }
  }, props);
}
function start(searchString = "") {
  const fields = ["type", "tag", "section", "material", "format", "series", "lang"];
  const values = {
    type: ["note", "lecture"], tag: ["decision-theory", "information-economics"],
    section: ["resources", "writings"], material: ["slides", "dataset"],
    format: ["PDF", "CSV"], series: [], lang: ["en"]
  };
  const pickers = fields.map(name => element({
    dataset: {filter: name}, options: ["", ...values[name]].map(value => ({value}))
  }));
  const cards = items.map(item => element({
    dataset: {item: JSON.stringify(item)},
    files: item.files.map(file => element({dataset: {fileRole: file.role, fileFormat: file.format}})),
    querySelectorAll(selector) { return selector === "[data-file-role]" ? this.files : []; }
  }));
  const search = element(), reset = element(), status = element(), empty = element();
  const group = element({querySelectorAll() { return cards; }});
  const container = {
    querySelectorAll(selector) {
      return selector === "[data-item]" ? cards : selector === "[data-filter]" ? pickers :
        selector === ".record-group" ? [group] : [];
    },
    querySelector(selector) {
      return {"[data-search]": search, "[data-reset]": reset, "[data-status]": status, "[data-empty]": empty}[selector];
    }
  };
  const location = {
    href: "https://jinx0106.github.io/academic/resources/" + searchString,
    search: searchString, protocol: "https:"
  };
  const context = {
    document: {documentElement: {classList: {add() {}}}, querySelectorAll() { return [container]; }},
    location, URL, URLSearchParams,
    history: {replaceState(_state, _title, url) { location.href = String(url); location.search = new URL(url).search; }}
  };
  vm.runInNewContext(source, context);
  return {
    cards, search, reset, status, empty, location,
    visible() { return cards.filter(card => !card.hidden); },
    choose(name, value) {
      const input = pickers.find(p => p.dataset.filter === name);
      input.value = value; input.events.change();
    }
  };
}
let app = start();
assert.equal(app.visible().length, 2);
app.choose("material", "dataset");
app.choose("format", "PDF");
assert.equal(app.visible().length, 0, "Material and format must match one file, not two separate files");
assert.equal(app.empty.hidden, false);
app.choose("format", "CSV");
assert.equal(app.visible().length, 1);
assert.equal(app.visible()[0].files.filter(file => !file.hidden).length, 1);
app.reset.events.click();
assert.equal(app.visible().length, 2);
app.choose("type", "note");
app.choose("tag", "decision-theory");
assert.equal(app.visible().length, 1);
assert.ok(app.location.search.includes("type=note"));
assert.ok(app.location.search.includes("tag=decision-theory"));
const restored = start(app.location.search);
assert.equal(restored.visible().length, 1, "Shared filter URL must restore selections");
restored.search.value = "no-such-title";
restored.search.events.input();
assert.equal(restored.visible().length, 0);
restored.reset.events.click();
assert.equal(restored.visible().length, 2);
assert.equal(restored.location.search, "");
console.log("Frontend combinations, same-file facets, reset and URL restoration passed.");
