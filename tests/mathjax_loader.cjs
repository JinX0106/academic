/* Exercise loader behavior without claiming browser typography verification. */
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const code = fs.readFileSync(process.argv[2], "utf8");

async function scenario(kind) {
  const elements = [];
  const timers = new Map();
  let timerId = 0;
  function node(tag = "span") {
    const classes = new Set();
    return {tag, children: [], textContent: "", rendered: false,
      classList: {add: c => classes.add(c), remove: c => classes.delete(c), contains: c => classes.has(c)},
      setAttribute() {}, addEventListener() {},
      appendChild(child) {this.children.push(child);},
      insertBefore(child) {this.children.unshift(child);},
      remove() {this.removed = true;},
      querySelector() {return this.rendered ? {} : null;}, querySelectorAll() {return [];}};
  }
  const targets = kind === "empty" ? [] : [node(), node()];
  targets[0] && (targets[0].textContent = "\\(\\dot{x}\\)");
  const body = node("body");
  const window = {location: {reload() {}}};
  const document = {
    documentElement: {lang: "en"}, body,
    querySelectorAll() {return targets;}, querySelector() {return body;},
    createElement(tag) {const element = node(tag);elements.push(element);return element;},
    head: {appendChild(script) {
      if (kind === "failure") {script.onerror();return;}
      assert.equal(window.MathJax.startup.typeset, false);
      assert.equal(window.MathJax.svg.fontCache, "local");
      window.MathJax = {
        startup: {promise: Promise.resolve()}, version: "3.2.2",
        async typesetPromise(received) {
          assert.equal(received.length, targets.length);
          assert.ok(received.every((element, index) => element === targets[index]));
          targets.forEach(element => {element.rendered = true;});
        }
      };
      script.onload();
    }}
  };
  vm.runInNewContext(code, {document, window, Promise, Error,
    setTimeout(callback) {const id = ++timerId;timers.set(id, callback);return id;},
    clearTimeout(id) {timers.delete(id);}});
  if (kind === "empty") {
    assert.equal(elements.length, 0);
    assert.equal(window.MathJax, undefined);
    assert.equal(window.AcademicMath, undefined);
    return;
  }
  const loaded = await window.AcademicMath.promise;
  assert.equal(loaded, kind === "success", window.AcademicMath.error);
  assert.equal(window.AcademicMath.status, kind === "success" ? "ready" : "error");
  assert.ok(targets.every(element => !element.classList.contains("math-pending")));
  assert.equal(timers.size, 0);
  if (kind === "failure") {
    assert.equal(targets[0].textContent, "\\(\\dot{x}\\)");
    assert.ok(body.children.some(element => element.textContent.includes("could not be typeset")));
  }
}

(async () => {
  await scenario("empty");await scenario("success");await scenario("failure");
  console.log("PASS: no-formula pages skip downloads; success renders scoped math; failures reveal original TeX.");
})().catch(error => {console.error(error);process.exitCode = 1;});
