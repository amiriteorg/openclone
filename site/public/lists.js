// The search on the page for AI agents. Without this script the page is the same list.
import { fits, words } from "./find.js";

const $ = (selector) => document.querySelector(selector);
const form = $("form");
const search = $("#search");
const bar = $(".find");
const buttons = [...bar.querySelectorAll("button")];
const found = $(".find p");
const parts = [...document.querySelectorAll(".part, #own")].map((part) => ({
  part,
  title: words(part.querySelector("h2").textContent),
  rows: [...part.querySelectorAll("tbody tr, li")].map((row) => ({
    row,
    kind: row.dataset.kind ?? "server", // the programs at the end have a server of their own
    text: words(`${row.textContent} ${row.dataset.words ?? ""}`),
  })),
}));
let kind = "";

function update() {
  let total = 0;
  fits(parts, search.value, kind).forEach((shown, at) => {
    shown.forEach((fit, place) => { parts[at].rows[place].row.hidden = !fit; });
    const some = shown.filter(Boolean).length;
    parts[at].part.hidden = !some;
    total += some;
  });
  const narrowed = kind !== "" || search.value.trim() !== "";
  $(".jump").hidden = narrowed;
  found.textContent = !narrowed ? "" : total ? `${total} found` : "Nothing found. Try another word.";
  for (const button of buttons) button.setAttribute("aria-pressed", String(button.dataset.kind === kind));
  const asked = new URLSearchParams(Object.entries({ q: search.value.trim(), kind }).filter(([, value]) => value));
  history.replaceState(null, "", asked.size ? `?${asked}` : location.pathname + location.hash);
}

search.addEventListener("input", update);
form.addEventListener("submit", (event) => {
  event.preventDefault();
  bar.scrollIntoView();
});
bar.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  kind = button.dataset.kind;
  update();
});

form.hidden = false;
bar.hidden = false;
const asked = new URLSearchParams(location.search);
search.value = asked.get("q") ?? "";
kind = buttons.find((button) => button.dataset.kind === asked.get("kind"))?.dataset.kind ?? "";
if (search.value || kind) update();
