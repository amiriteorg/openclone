// Runs the script of an article, blog.js, on a page of plain objects with one film and one pair of pictures. test_blog.py
// says how the film arrives, as JSON: {"answer": 200, "parts": [3, 1], "size": 4}.
import { readFileSync } from "node:fs";

const { answer, parts, size } = JSON.parse(readFileSync(0, "utf8"));
class Element {
  constructor(tag, more = {}) { Object.assign(this, { tag, childNodes: [], heard: {}, style: { setProperty: (name, value) => { this.style[name] = value; } } }, more); }
  append(...nodes) { for (const node of nodes) { node.remove(); node.parent = this; this.childNodes.push(node); } }
  remove() { if (this.parent) this.parent.childNodes = this.parent.childNodes.filter((node) => node !== this); this.parent = null; }
  replaceWith(other) { const { parent } = this; parent.childNodes[parent.childNodes.indexOf(this)] = other; other.parent = parent; this.parent = null; }
  replaceChildren(...nodes) { this.childNodes = []; this.append(...nodes); }
  get textContent() { return this.text ?? this.childNodes.map((node) => node.textContent).join(""); }
  set textContent(text) { this.text = text; told.push(text); }
  querySelectorAll(tag) { return this.childNodes.flatMap((node) => [...(node.tag === tag ? [node] : []), ...node.querySelectorAll(tag)]); }
  querySelector(tag) { return this.querySelectorAll(tag)[0]; }
  addEventListener(what, act) { this.heard[what] = act; }
  tell(what, event = {}) { return this.heard[what]?.(event); }
  setPointerCapture(id) { this.held = id; }
  hasPointerCapture(id) { return this.held === id; }
  getBoundingClientRect() { return { left: 100, width: 200 }; }
  load() { did.push("load"); }
  play() { did.push(`play ${this.src ?? this.querySelector("source")?.src ?? "nothing"}`); return Promise.reject(new Error("not allowed")); }
  focus() { did.push("focus"); }
}
const told = [], did = [], asked = [];
const make = (tag, more, ...nodes) => { const made = new Element(tag, more); made.append(...nodes); return made; };
const film = make("video", { poster: "/a.webp", controls: true }, make("source", { src: "/a.mp4" }));
const shot = (words) => make("figure", {}, make("a", {}, make("img", { alt: words })), make("figcaption", {}, make("text", { text: words })));
const pair = make("div", {}, shot("A sketch."), shot("A badge."));
const page = make("main", {}, film, pair);
globalThis.document = { createElement: (tag) => new Element(tag), querySelectorAll: (selector) => (selector === "video" ? [film] : [pair]) };
globalThis.fetch = async (address) => {
  asked.push(address);
  const left = parts.map((length) => new Uint8Array(length));
  return { ok: answer === 200, status: answer, headers: new Map([["content-length", size]]),
    body: { getReader: () => ({ read: async () => (left.length ? { done: false, value: left.shift() } : { done: true }) }) } };
};
URL.createObjectURL = (blob) => `memory of ${blob.size}, ${blob.type}`;
await import("../site/public/blog.js");

const seen = () => ({ controls: film.controls, button: page.querySelector("button")?.textContent ?? null, film: film.src ?? film.querySelector("source")?.src ?? null });
const ready = seen(), button = page.querySelector("button");
did.length = told.length = 0;
await Promise.all([button.tell("click"), button.tell("click")]); // the second one comes while the film is loading

const box = pair.querySelector("div"), line = pair.querySelector("input");
const at = () => ({ line: box.style["--at"], value: Number(line.value), says: line.ariaValueText });
const middle = at();
line.value = 80;
line.tell("input");
const keys = at();
box.tell("pointermove", { pointerId: 1, clientX: 110 });
const over = at(); // a mouse that only passes
box.tell("pointerdown", { button: 0, pointerId: 1 });
box.tell("pointermove", { pointerId: 1, clientX: 150 });
const dragged = at();
box.tell("pointercancel");
const scrolled = at();
box.tell("click", { target: box, clientX: 300 });
console.log(JSON.stringify({
  ready, played: seen(), told, did, asked,
  pair: { middle, keys, over, dragged, scrolled, clicked: at(), named: line.ariaLabel, pictures: box.querySelectorAll("img").map(({ alt }) => alt),
    captions: pair.querySelectorAll("span").map((side) => side.textContent) },
}));
