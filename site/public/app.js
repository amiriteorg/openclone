// The chart, search and filter. Without this script the page is the same list, opened by hand.
const $ = (selector, inside = document) => inside.querySelector(selector);
const form = $("form");
const search = $("#search");
const chart = $(".chart");
const buttons = [...chart.querySelectorAll("button")];
const system = $("select", chart);
const canvas = $("canvas");
const found = $(".found");
const pick = $(".pick");
const list = $(".groups");
const note = $(".filters p");
const dots = note.textContent;
const suggest = $(".suggest");
const suggestUrl = suggest.href;
const explain = found.textContent;
const still = matchMedia("(prefers-reduced-motion: reduce)");

// Inside a stack, what's covered is at the bottom and what's missing is on top.
const FORMS = ["covered", "almost", "missing"];
const groups = [...document.querySelectorAll("details")].map((element) => {
  const group = { element, title: $("h2", element).textContent, short: element.dataset.short };
  group.tools = [...element.querySelectorAll("li")].map((row) => ({
    row,
    group,
    state: row.dataset.state,
    on: row.dataset.on.split(" "), // where what earned that state runs
    name: $("h3", row).textContent,
    said: $(".state", row).textContent,
    text: ` ${row.textContent.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ")}`,
    match: true,
  })).sort((a, b) => FORMS.indexOf(a.state) - FORMS.indexOf(b.state));
  return group;
});
const tools = groups.flatMap((group) => group.tools);
let state = "";
let narrowed = false;
let matches = tools; // in the order the arrow buttons step through
let picked = tools.find((tool) => tool.name === $("h2", pick).textContent) ?? tools[0];

/* The chart: one dot for each tool. A dot that isn't asked for comes loose and turns to dust. */
const css = getComputedStyle(document.documentElement);
const [PAGE, LINE, INK, QUIET, LAMP] = ["page", "line", "ink", "quiet", "lamp"].map((name) => css.getPropertyValue(`--${name}`).trim());
const pen = canvas.getContext("2d");
let width = 0;
let height = 0;
let pitch = 0;
let across = 4; // dots side by side in one stack
let bands = [];
let lampX = 0;
let swept = Infinity; // while the page opens: how far the lamp has come
let last = 0;
let drawing = false;

let seed = 7;
const chance = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
for (const tool of tools) {
  const angle = chance() * Math.PI * 2;
  tool.away = [Math.cos(angle) * (0.5 + chance()), Math.sin(angle) * (0.5 + chance())];
  tool.pace = 0.6 + chance() * 0.9;
  tool.loose = still.matches ? 0 : 1;
}

function layout() {
  width = canvas.clientWidth;
  const count = width < 1000 ? 3 : 2; // rows of stacks
  const each = Math.ceil(groups.length / count);
  across = width < 600 ? 3 : 4;
  pitch = Math.min(13, width / (each * (across + 1) - 1));
  const gap = (width - pitch * across * each) / (each - 1);
  const slot = pitch * across + gap;
  const names = slot > 50 ? Math.min(11.5, slot * 0.195) : 0; // their size, or none where they would touch
  bands = [];
  let top = 24; // of the lamp, with the tool's name above it
  for (let start = 0; start < groups.length; start += each) {
    const inside = groups.slice(start, start + each);
    const base = top + 10 + Math.ceil(Math.max(...inside.map((group) => group.tools.length)) / across) * pitch + 6;
    inside.forEach((group, column) => {
      group.x = column * slot;
      group.base = base;
      group.tools.forEach((tool, place) => {
        tool.x = group.x + ((place % across) + 0.5) * pitch;
        tool.y = base - (Math.floor(place / across) + 0.5) * pitch - 5;
      });
    });
    bands.push({ top, base, names });
    height = Math.ceil(base + (names ? 30 : 12));
    top = height + 26;
  }
  const sharp = devicePixelRatio || 1;
  canvas.style.height = `${height}px`;
  canvas.width = Math.round(width * sharp);
  canvas.height = Math.round(height * sharp);
  pen.setTransform(sharp, 0, 0, sharp, 0, 0);
  lampX = picked.x;
  wake();
}

function dot(tool, near) {
  const loose = tool.loose * tool.loose * (3 - 2 * tool.loose);
  const spread = pitch * 1.7;
  const x = tool.x + tool.away[0] * spread * loose;
  const y = tool.y + tool.away[1] * spread * loose;
  const size = pitch * 0.33;
  const lit = tool === picked || (narrowed && tool.match);
  pen.globalAlpha = (1 - 0.66 * loose) * (lit ? 1 : 0.8 + 0.2 * near);
  pen.fillStyle = lit && loose < 0.5 ? LAMP : INK;
  pen.strokeStyle = lit ? LAMP : near > 0.3 ? "#b9b9be" : "#77777e";
  pen.lineWidth = Math.max(0.9, pitch * 0.085);
  pen.beginPath();
  if (loose > 0.5) {
    pen.fillStyle = "#77777e";
    pen.arc(x, y, Math.max(0.7, size * 0.3), 0, 7);
    pen.fill();
    return;
  }
  const radius = size * (1 - loose * 0.7);
  if (tool.state === "covered") pen.arc(x, y, radius, 0, 7);
  if (tool.state === "almost") pen.arc(x, y, radius, Math.PI / 2, Math.PI * 1.5);
  pen.fill();
  if (tool.state !== "covered") {
    pen.beginPath();
    pen.arc(x, y, radius * 0.9, 0, 7);
    pen.stroke();
  }
  if (tool === picked) {
    pen.beginPath();
    pen.arc(x, y, size * 1.75, 0, 7);
    pen.lineWidth = 1.2;
    pen.stroke();
  }
}

function draw() {
  pen.clearRect(0, 0, width, height);
  const opening = swept !== Infinity;
  const lit = opening || matches.length > 0; // a search that finds nothing puts the lamp out
  const x = opening ? swept : lampX;
  // The lamp: a thin line, and the light it throws.
  const base = opening ? bands.at(-1).base : picked.group.base;
  const { top } = opening ? bands[0] : bands.find((band) => band.base === base);
  const tall = base - top;
  if (lit) {
    const light = pen.createRadialGradient(0, 0, 0, 0, 0, 1);
    light.addColorStop(0, `${LAMP}38`);
    light.addColorStop(0.45, `${LAMP}14`);
    light.addColorStop(1, `${LAMP}00`);
    pen.save();
    pen.beginPath();
    pen.rect(x - 90, top, 180, tall);
    pen.clip();
    pen.translate(x, base);
    pen.scale(90, tall);
    pen.globalAlpha = 1;
    pen.fillStyle = light;
    pen.fillRect(-1, -1, 2, 1);
    pen.restore();
    pen.fillStyle = LAMP;
    pen.globalAlpha = 0.85;
    pen.fillRect(Math.round(x) - 0.5, top, 1, opening ? tall : Math.max(0, picked.y - pitch * 0.6 - top));
  }

  for (const { base: ground, names } of bands) {
    pen.globalAlpha = 1;
    pen.fillStyle = LINE;
    pen.fillRect(0, ground, width, 1);
    if (!names) continue;
    pen.font = `500 ${names}px "Geist Mono", monospace`;
    pen.textAlign = "center";
    for (const group of groups) {
      if (group.base !== ground) continue;
      pen.fillStyle = lit && group === picked.group ? LAMP : "#85858c";
      const half = pen.measureText(group.short).width / 2;
      pen.fillText(group.short, Math.min(width - half, Math.max(half, group.x + (pitch * across) / 2)), ground + 20);
    }
  }
  for (const tool of tools) {
    const inLight = lit && (opening || tool.group.base === base); // the other rows of stacks stay dark
    dot(tool, inLight ? Math.max(0, 1 - Math.abs(tool.x - x) / 70) : 0);
  }

  if (opening || !lit) return;
  pen.globalAlpha = 1;
  pen.font = '15px "Host Grotesk", sans-serif';
  const said = picked.said.split(":")[0];
  const rest = 8 + pen.measureText(said).width;
  pen.font = '600 15px "Host Grotesk", sans-serif';
  let shown = picked.name; // the full name is under the chart, so a phone may shorten it here
  for (let cut = shown.length; pen.measureText(shown).width + rest > width && cut > 1; cut--) {
    shown = picked.name.slice(0, cut).trimEnd() + "…";
  }
  const name = pen.measureText(shown).width;
  const whole = name + rest;
  const from = Math.min(Math.max(0, x - whole / 2), width - whole);
  pen.textAlign = "left";
  pen.fillStyle = PAGE;
  pen.fillRect(from - 6, top - 24, whole + 12, 22);
  pen.fillStyle = INK;
  pen.fillText(shown, from, top - 8);
  pen.font = '15px "Host Grotesk", sans-serif';
  pen.fillStyle = QUIET;
  pen.fillText(said, from + name + 8, top - 8);
}

function step(now) {
  const time = Math.min(50, now - last);
  last = now;
  let moving = false;
  if (swept !== Infinity) {
    swept += (width / 1100) * time;
    if (swept > width + 80) swept = Infinity;
    moving = true;
  }
  for (const tool of tools) {
    const goal = tool.x > swept || (narrowed && !tool.match) ? 1 : 0;
    if (tool.loose === goal) continue;
    tool.loose += (goal - tool.loose) * (still.matches ? 1 : 1 - Math.exp((-time * tool.pace) / 110));
    if (Math.abs(goal - tool.loose) < 0.01) tool.loose = goal;
    moving = true;
  }
  if (lampX !== picked.x) {
    lampX += (picked.x - lampX) * (still.matches ? 1 : 1 - Math.exp(-time / 45));
    if (Math.abs(picked.x - lampX) < 0.3) lampX = picked.x;
    moving = true;
  }
  draw();
  drawing = moving;
  if (moving) requestAnimationFrame(step);
}

function wake() {
  if (drawing) return;
  drawing = true;
  last = performance.now();
  requestAnimationFrame(step);
}

/* The pictures: the lamp runs along one again, as far as its category is covered. */
function scan(svg) {
  const sheet = $("svg", svg);
  const edge = Number(svg.dataset.edge);
  const run = (svg.run = (svg.run ?? 0) + 1);
  const set = (x) => {
    sheet.setAttribute("width", x);
    sheet.setAttribute("viewBox", `0 0 ${x} 140`);
    $(".lamp", svg).setAttribute("d", `M${x} 4V136`);
  };
  if (still.matches) return set(edge);
  const start = performance.now();
  const go = (now) => {
    if (svg.run !== run) return;
    const part = Math.min(1, Math.max(0, now - start) / 700);
    set(Math.max(1, edge * (1 - (1 - part) ** 3)));
    if (part < 1) requestAnimationFrame(go);
  };
  requestAnimationFrame(go);
}

function choose(tool) {
  if (tool === picked) return;
  const moved = tool.group !== picked.group;
  picked = tool;
  if (moved) {
    const picture = $(".drawing", tool.group.element).cloneNode(true);
    $(".figure").replaceChildren(picture);
    scan(picture);
  }
  const where = $(".where", pick);
  where.replaceChildren($(".mark", tool.row).cloneNode(true), `${tool.said} `, Object.assign(document.createElement("span"), { textContent: tool.group.title }));
  $("h2", pick).textContent = tool.name;
  $(".about > div", pick).replaceWith($("div", tool.row).cloneNode(true));
  wake();
}

function update() {
  const typed = search.value.trim();
  const words = typed.toLowerCase().split(/[^\p{L}\p{N}]+/u).filter(Boolean);
  const place = system.value;
  narrowed = words.length > 0 || state !== "" || place !== "";
  document.body.dataset.on = place; // the style sheet dims the projects that don't run there
  let anywhere = 0;
  for (const { element, tools: inside } of groups) {
    let shown = 0;
    for (const tool of inside) {
      // Match from the start of a word, so "word" doesn't find "password".
      const said = words.every((word) => tool.text.includes(` ${word}`));
      tool.match = said && (!state || tool.state === state) && (!place || tool.on.includes(place));
      anywhere += said;
      tool.row.hidden = !tool.match;
      shown += tool.match;
    }
    element.hidden = shown === 0;
    element.open = narrowed;
  }
  matches = tools.filter((tool) => tool.match);
  // The panel already shows a single match in full.
  if (matches.length === 1) matches[0].group.element.hidden = true;
  list.classList.toggle("narrowed", narrowed);
  if (words.length) {
    // A paid tool with this name comes before one whose text mentions it.
    const rank = ({ name }) => {
      const plain = ` ${name.toLowerCase()}`;
      return plain.startsWith(` ${words[0]}`) ? 0 : plain.includes(` ${words[0]}`) ? 1 : 2;
    };
    matches.sort((a, b) => rank(a) - rank(b));
  }
  const total = matches.length;
  const { about } = buttons.find((button) => button.dataset.state === state).dataset;
  const where = system.selectedOptions[0].dataset.about;
  // Nothing does the whole job of a missing tool, so what runs there is something smaller.
  const which = where ? `${state === "missing" ? " with something smaller" : state ? "" : " with something open"} ${where}` : "";
  const other = ["mac", "windows", "linux", "ios", "android"].includes(place) ? ". What runs in a browser is under Web browser." : "";
  if (!narrowed) found.textContent = explain;
  else if (total === 1) found.textContent = `Only ${matches[0].name} matches.`;
  else if (total) found.textContent = `${total} tools${which}${about ? `: ${about}` : ""}${other}`;
  else if (anywhere) found.textContent = `Nothing for “${typed}” with these filters. ${anywhere === 1 ? "1 tool matches" : `${anywhere} tools match`} without them.`;
  else found.textContent = `“${typed}” isn't on the list.`;
  note.textContent = total ? dots : "Nothing matches";
  pick.hidden = !total; // it would show a tool nobody asked for
  suggest.href = typed && !anywhere ? `${suggestUrl}?title=${encodeURIComponent(`Add ${typed}`)}` : suggestUrl;
  if (narrowed && total && (words.length || !picked.match)) choose(matches[0]);
  wake();
}

function filter(next) {
  state = next;
  const there = tools.filter((tool) => !system.value || tool.on.includes(system.value));
  for (const button of buttons) button.setAttribute("aria-pressed", String(button.dataset.state === state));
  for (const button of buttons) $("span", button).textContent = there.filter((tool) => !button.dataset.state || tool.state === button.dataset.state).length;
  update();
}

// A link to a tool has to open its group, and undo a search that hides it.
function show() {
  const tool = tools.find(({ row }) => row.id && row.id === decodeURIComponent(location.hash.slice(1)));
  if (!tool) return;
  if (tool.row.hidden || tool.group.element.hidden) {
    search.value = "";
    system.value = "";
    filter("");
  }
  tool.group.element.open = true;
  choose(tool);
  tool.row.scrollIntoView();
}

search.addEventListener("input", update);
form.addEventListener("submit", (event) => {
  event.preventDefault();
  (matches.length === 1 ? pick : $(".list")).scrollIntoView();
});
chart.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (button) filter(button.dataset.state);
});
system.addEventListener("change", () => filter(state));
function point(event) {
  const box = canvas.getBoundingClientRect();
  const x = event.clientX - box.left;
  const y = event.clientY - box.top;
  let best = picked;
  let distance = Infinity;
  for (const tool of matches) {
    const far = (tool.x - x) ** 2 * 3 + (tool.y - y) ** 2;
    if (far < distance) [best, distance] = [tool, far];
  }
  if (swept === Infinity) choose(best);
}
canvas.addEventListener("pointermove", point);
canvas.addEventListener("pointerdown", point);
$(".step").addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button || !matches.length) return;
  const by = button === button.parentElement.firstElementChild ? -1 : 1;
  choose(matches[(Math.max(0, matches.indexOf(picked)) + by + matches.length) % matches.length]);
});
for (const { element } of groups) {
  $("summary", element).addEventListener("pointerenter", (event) => {
    if (event.pointerType === "mouse") scan($(".drawing", element));
  });
  element.addEventListener("toggle", () => {
    if (element.open && !narrowed) element.scrollIntoView({ block: "nearest" });
  });
}
addEventListener("hashchange", show);

form.hidden = false;
chart.hidden = false;
$(".step").hidden = false;
layout();
if (!still.matches) swept = -60;
new ResizeObserver(() => {
  if (canvas.clientWidth !== width) layout();
}).observe(canvas);
document.fonts.ready.then(wake);
if (search.value || system.value) filter(state); // a browser may keep both when the page is loaded again
show();
