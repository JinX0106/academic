const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const code = fs.readFileSync(process.argv[2], "utf8");

function equation(width, content, original = {}) {
  const attrs = new Map(Object.entries(original));
  const children = [];
  return {clientWidth: width, scrollWidth: content, children,
    getAttribute: key => attrs.has(key) ? attrs.get(key) : null,
    setAttribute: (key, value) => attrs.set(key, value),
    removeAttribute: key => attrs.delete(key),
    appendChild(child) {children.push(child);child.parent = this;}};
}

(async () => {
  const short = equation(600, 450);
  const long = equation(600, 1100, {role: "group", "aria-label": "Original label"});
  const hidden = equation(0, 0);
  const all = [short, long, hidden];
  const events = {};
  const observers = [];
  let ready;
  const promise = new Promise(resolve => {ready = resolve;});
  const document = {
    documentElement: {lang: "en"},
    querySelectorAll() {return all;},
    addEventListener(name, callback) {events[name] = callback;},
    createElement() {return {setAttribute() {}, remove() {
      const list = this.parent.children;list.splice(list.indexOf(this), 1);
    }};}
  };
  const window = {AcademicMath: {promise}, addEventListener(name, callback) {events[name] = callback;}};
  class Observer {constructor(callback) {this.callback = callback;observers.push(this);}observe() {this.callback();}}
  vm.runInNewContext(code, {document, window, ResizeObserver: Observer,
    requestAnimationFrame(callback) {callback();}});
  assert.equal(long.children.length, 0, "Wait for the renderer before measuring");
  ready();await promise;await Promise.resolve();
  assert.equal(short.children.length, 0);
  assert.equal(hidden.children.length, 0);
  assert.equal(long.children.length, 1);
  assert.equal(long.getAttribute("tabindex"), "0");
  events.resize();events.resize();
  assert.equal(long.children.length, 1, "No duplicate hints");
  long.clientWidth = 1200;events.resize();
  assert.equal(long.children.length, 0);
  assert.equal(long.getAttribute("tabindex"), null);
  assert.equal(long.getAttribute("role"), "group");
  assert.equal(long.getAttribute("aria-label"), "Original label");
  hidden.clientWidth = 400;hidden.scrollWidth = 900;events.toggle();
  assert.equal(hidden.children.length, 1, "Recheck expanded abstracts");
  hidden.scrollWidth = 300;observers[0].callback();
  assert.equal(hidden.children.length, 0);
  console.log("PASS: only wide formulas receive hints and focus; resize and expanded abstracts update correctly; original accessibility attributes are restored.");
})().catch(error => {console.error(error);process.exitCode = 1;});
