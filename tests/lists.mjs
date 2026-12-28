// Runs the search of the page for AI agents, lists.js, on a page of plain objects. test_agents.py gives it the parts,
// the address it is opened with, and what to type and press, as JSON.
import { readFileSync } from "node:fs";

const { parts, asked, address = "" } = JSON.parse(readFileSync(0, "utf8"));
const element = (more) => {
  const heard = {};
  return {
    hidden: false, dataset: {}, ...more,
    addEventListener: (what, act) => { heard[what] = act; },
    setAttribute(name, value) { this[name] = value; },
    tell: (what, event = {}) => heard[what](event),
  };
};
const page = parts.map(({ title, rows }) => {
  const lines = rows.map(({ kind, text }) => element({ textContent: text, dataset: { kind } }));
  return element({ lines, querySelector: () => ({ textContent: title }), querySelectorAll: () => lines });
});
const buttons = ["", "server", "skill", "tool"].map((kind) => {
  const button = element({ dataset: { kind } });
  return Object.assign(button, { closest: () => button });
});
const at = {
  form: element({ hidden: true }), "#search": element({ value: "" }), ".find": element({ hidden: true, querySelectorAll: () => buttons }),
  ".find p": element({ textContent: "" }), ".jump": element(),
};
globalThis.document = { querySelector: (selector) => at[selector], querySelectorAll: () => page };
globalThis.location = { search: address, pathname: "/agents/", hash: "" };
globalThis.history = { replaceState: (state, title, url) => { globalThis.location.url = url; } };
await import("../site/public/lists.js");

const state = () => ({
  shown: page.map(({ lines }) => lines.map((line) => !line.hidden)),
  parts: page.map((part) => !part.hidden),
  found: at[".find p"].textContent,
  jump: !at[".jump"].hidden,
  ready: !at.form.hidden && !at[".find"].hidden,
  typed: at["#search"].value,
  pressed: buttons.filter((button) => button["aria-pressed"] === "true").map((button) => button.dataset.kind),
  url: globalThis.location.url,
});
const states = [state()];
for (const [typed, kind] of asked) {
  at["#search"].value = typed;
  at["#search"].tell("input");
  at[".find"].tell("click", { target: buttons.find((button) => button.dataset.kind === kind) });
  states.push(state());
}
console.log(JSON.stringify(states));
