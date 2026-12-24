// Search and filter the list. Without this script the page is the same list, opened by hand.
const form = document.querySelector("form");
const search = document.querySelector("#search");
const filters = document.querySelector(".filters");
const buttons = [...filters.querySelectorAll("button")];
const found = document.querySelector(".found");
const nothing = document.querySelector(".nothing");
const suggest = nothing.querySelector("a");
const suggestUrl = suggest.href;
const groups = [...document.querySelectorAll("details")].map((element) => ({
  element,
  rows: [...element.querySelectorAll("li")].map((row) => ({
    row,
    state: row.dataset.state,
    text: ` ${row.textContent.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ")}`,
  })),
}));
let state = "";

function update() {
  const typed = search.value.trim();
  const words = typed.toLowerCase().split(/[^\p{L}\p{N}]+/u).filter(Boolean);
  const narrowed = words.length > 0 || state !== "";
  let total = 0;
  for (const { element, rows } of groups) {
    let shown = 0;
    for (const item of rows) {
      // Match from the start of a word, so "word" doesn't find "password".
      const match = (!state || item.state === state) && words.every((word) => item.text.includes(` ${word}`));
      item.row.hidden = !match;
      shown += match;
    }
    element.hidden = shown === 0;
    element.open = narrowed;
    total += shown;
  }
  found.textContent = narrowed && total ? `${total} ${total === 1 ? "tool" : "tools"} shown` : "";
  nothing.hidden = total > 0;
  nothing.querySelector("span").textContent = typed ? `“${typed}” isn't on the list.` : "";
  suggest.href = typed ? `${suggestUrl}?title=${encodeURIComponent(`Add ${typed}`)}` : suggestUrl;
}

search.addEventListener("input", update);
form.addEventListener("submit", (event) => {
  event.preventDefault();
  document.querySelector(".list").scrollIntoView();
});
filters.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  state = button.dataset.state;
  for (const other of buttons) other.setAttribute("aria-pressed", String(other === button));
  update();
});
form.hidden = false;
filters.hidden = false;
if (search.value) update();
