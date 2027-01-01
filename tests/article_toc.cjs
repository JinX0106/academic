const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const code = fs.readFileSync(process.argv[2], "utf8");

class Node {
  constructor(tag = "DIV", attrs = {}) {
    this.tagName = tag;this.attrs = new Map(Object.entries(attrs));
    this.children = [];this.events = {};this.classes = new Set();
    this.classList = {toggle: (key, value) => value ? this.classes.add(key) : this.classes.delete(key)};
  }
  appendChild(child) {return this.insertBefore(child, null);}
  insertBefore(child, before) {
    if (child.parentElement) {
      const siblings = child.parentElement.children;
      siblings.splice(siblings.indexOf(child), 1);
    }
    const index = before === null ? this.children.length : this.children.indexOf(before);
    assert.ok(index >= 0, "Insertion target must belong to this node");
    this.children.splice(index, 0, child);child.parentElement = this;return child;
  }
  contains(child) {return child === this || this.children.some(node => node.contains(child));}
  getAttribute(key) {return this.attrs.has(key) ? this.attrs.get(key) : null;}
  setAttribute(key, value) {this.attrs.set(key, value);}
  removeAttribute(key) {this.attrs.delete(key);}
  addEventListener(name, fn) {(this.events[name] ||= []).push(fn);}
  fire(name) {for (const fn of this.events[name] || []) fn({});}
}

(async () => {
  const layout = new Node(), article = new Node("ARTICLE"), prose = new Node();
  const aside = new Node("ASIDE"), disclosure = new Node("DETAILS");
  layout.appendChild(article);article.appendChild(aside);article.appendChild(prose);aside.appendChild(disclosure);
  const proof = new Node("DETAILS");proof.open = false;
  const first = new Node("H2"), second = new Node("H3");
  let firstTop = 300, secondTop = 900;
  first.getClientRects = () => [{}];second.getClientRects = () => proof.open ? [{}] : [];
  first.getBoundingClientRect = () => ({top:firstTop});second.getBoundingClientRect = () => ({top:secondTop});
  let jumps = 0;
  first.scrollIntoView = () => {jumps++;};second.scrollIntoView = () => {jumps++;};
  prose.appendChild(first);prose.appendChild(proof);proof.appendChild(second);
  const links = [new Node("A", {href:"#definition"}), new Node("A", {href:"#proof"})];
  layout.querySelector = selector => selector === "article.paper" ? article : aside;
  article.querySelector = () => prose;
  aside.querySelector = () => disclosure;
  aside.querySelectorAll = () => links;
  const breakpoint = {matches:true, addEventListener(name, fn) {this.change = fn;}};
  const document = new Node();document.readyState = "interactive";
  document.querySelectorAll = () => [layout];
  document.getElementById = id => ({definition:first, proof:second})[id];
  const window = new Node();window.location = {hash:"#proof"};window.matchMedia = () => breakpoint;
  vm.runInNewContext(code, {document, window, requestAnimationFrame:fn => fn()});
  assert.equal(aside.parentElement, layout);
  assert.equal(disclosure.open, true);
  assert.ok(layout.classes.has("toc-sidebar"));
  assert.equal(links[0].getAttribute("aria-current"), "location");
  disclosure.open = false;window.fire("resize");
  assert.equal(disclosure.open, false, "Resizing within a mode keeps manual disclosure choice");
  breakpoint.matches = false;breakpoint.change();
  assert.equal(aside.parentElement, article);
  assert.equal(article.children[0], aside);
  assert.equal(disclosure.open, false);
  assert.ok(!layout.classes.has("toc-sidebar"));
  assert.equal(links[1].getAttribute("href"), "#proof", "Keep native fragment links");
  links[1].fire("click");assert.equal(proof.open, true, "A heading link opens its containing proof");
  proof.open = false;
  let finishMath;
  window.AcademicMath = {promise:new Promise(resolve => {finishMath = resolve;})};
  document.fire("DOMContentLoaded");
  assert.equal(jumps, 0, "Initial fragment waits for math layout");
  finishMath();await window.AcademicMath.promise;await Promise.resolve();
  assert.equal(jumps, 1);assert.equal(proof.open, true);
  firstTop = -100;secondTop = 80;window.fire("scroll");
  assert.equal(links[0].getAttribute("aria-current"), null);
  assert.equal(links[1].getAttribute("aria-current"), "location");
  window.location.hash = "#definition";window.fire("hashchange");assert.equal(jumps, 2);
  breakpoint.matches = true;breakpoint.change();
  assert.equal(aside.parentElement, layout);assert.equal(disclosure.open, true);
  const emptyDocument = {querySelectorAll:() => []};
  vm.runInNewContext(code, {document:emptyDocument});
  console.log("PASS: responsive placement, manual disclosure, current heading, collapsed proofs, native fragments and post-math initial navigation.");
})().catch(error => {console.error(error);process.exitCode = 1;});
