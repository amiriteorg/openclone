// Search and filter the list and the board. Without this script the page is the same list, opened by hand.
const form = document.querySelector("form");
const search = document.querySelector("#search");
const filters = document.querySelector(".filters");
const buttons = [...filters.querySelectorAll("button")];
const found = document.querySelector(".found");
const nothing = document.querySelector(".nothing");
const suggest = nothing.querySelector("a");
const suggestUrl = suggest.href;
const board = document.querySelector(".board");
const caption = board.querySelector("p");
const about = caption.textContent;
const pegs = new Map([...board.querySelectorAll("a")].map((peg) => [peg.hash.slice(1), peg]));
const groups = [...document.querySelectorAll("details")].map((element) => ({
  element,
  rows: [...element.querySelectorAll("li")].map((row) => ({
    row,
    peg: pegs.get(row.id),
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
  let anywhere = 0;
  for (const { element, rows } of groups) {
    let shown = 0;
    for (const item of rows) {
      // Match from the start of a word, so "word" doesn't find "password".
      const said = words.every((word) => item.text.includes(` ${word}`));
      const match = said && (!state || item.state === state);
      anywhere += said;
      item.row.hidden = !match;
      item.peg.classList.toggle("off", !match);
      shown += match;
    }
    element.hidden = shown === 0;
    element.open = narrowed;
    total += shown;
  }
  document.body.classList.toggle("narrowed", narrowed);
  found.textContent = narrowed && total ? `${total} ${total === 1 ? "tool" : "tools"} shown` : "";
  nothing.hidden = total > 0;
  nothing.querySelector("span").textContent = anywhere
    ? `Nothing for “${typed}” in this state. ${anywhere === 1 ? "1 tool matches" : `${anywhere} tools match`} under All.`
    : `“${typed}” isn't on the list.`;
  suggest.hidden = anywhere > 0;
  suggest.href = typed ? `${suggestUrl}?title=${encodeURIComponent(`Add ${typed}`)}` : suggestUrl;
}

function choose(next) {
  state = next;
  for (const button of buttons) button.setAttribute("aria-pressed", String(button.dataset.state === state));
  update();
}

// A link to a tool has to open its group, and undo a search that hides it.
function show() {
  const row = document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (!row?.matches("details li")) return;
  if (row.hidden) {
    search.value = "";
    choose("");
  }
  row.closest("details").open = true;
  row.scrollIntoView();
}

search.addEventListener("input", update);
form.addEventListener("submit", (event) => {
  event.preventDefault();
  document.querySelector(".list").scrollIntoView();
});
filters.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (button) choose(button.dataset.state);
});
board.addEventListener("pointerover", (event) => {
  const peg = event.target.closest("a");
  caption.textContent = peg ? peg.dataset.name : about;
});
board.addEventListener("pointerleave", () => { caption.textContent = about; });
board.addEventListener("click", (event) => {
  if (event.target.closest("a")?.hash === location.hash) show();
});
addEventListener("hashchange", show);
form.hidden = false;
filters.hidden = false;
if (search.value) update();
show();
