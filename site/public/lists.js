// The search on the page for AI agents. Without this script the page is the same list.
import { plain } from "./find.js";

const $ = (selector) => document.querySelector(selector);
const form = $("form");
const search = $("#search");
const bar = $(".find");
const buttons = [...bar.querySelectorAll("button")];
const found = $(".find p");
const words = (text) => ` ${plain(text).replaceAll("email", "mail")}`; // the same thing to most people
const parts = [...document.querySelectorAll(".part, #own")].map((part) => ({
  part,
  title: words(part.querySelector("h2").textContent),
  rows: [...part.querySelectorAll("tbody tr, li")].map((row) => ({
    row,
    kind: row.dataset.kind ?? "server", // the programs at the end have a server of their own
    text: words(`${row.textContent} ${row.dataset.words ?? ""}`),
  })),
}));
// Said in many ways, and true of everything here.
const AROUND = "a an the my to for of on in with and mcp server servers skill skills agent agents ai use make write".split(" ");
let kind = "";

function update() {
  const typed = words(search.value).split(" ").filter((word) => word && !AROUND.includes(word));
  const said = (text) => typed.every((word) => text.includes(` ${word}`));
  // A whole part fits by its title only when nothing says it better: "video" is in the title of maps and music too.
  const wide = !parts.some(({ rows }) => rows.some(({ kind: is, text }) => (!kind || kind === is) && said(text)));
  let total = 0;
  for (const { part, title, rows } of parts) {
    let shown = 0;
    for (const { row, kind: is, text } of rows) {
      const fits = (!kind || kind === is) && (said(text) || (wide && said(title)));
      row.hidden = !fits;
      shown += fits;
    }
    part.hidden = !shown;
    total += shown;
  }
  const narrowed = kind !== "" || typed.length > 0;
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
