// The chart, search and filter. Without this script the page is the same list, opened by hand.
import { find, plain, prepare } from "./find.js";

const $ = (selector, inside = document) => inside.querySelector(selector);
const form = $("form");
const search = $("#search");
const chart = $(".chart");
const buttons = [...chart.querySelectorAll("[data-state]")];
const system = $("[name=on]", chart);
const field = $("[name=field]", chart);
const clear = $(".clear", chart);
const offers = $("#offers");
const canvas = $("canvas");
const found = $(".found");
const back = $(".tally button");
const helpers = $(".tally a"); // to the list for AI agents
const pick = $(".pick");
const list = $(".groups");
const note = $(".filters p");
const dots = note.textContent;
const suggest = $(".suggest");
const suggestUrl = suggest.href;
const explain = found.textContent;
const still = matchMedia("(prefers-reduced-motion: reduce)");
const touch = matchMedia("(pointer: coarse)");

// Inside a stack, what's covered is at the bottom and what's missing is on top.
const FORMS = ["covered", "almost", "missing"];
const groups = [...document.querySelectorAll("details")].map((element) => {
  const group = { element, key: element.dataset.field, title: $("h2", element).textContent, short: element.dataset.short };
  group.tools = [...element.querySelectorAll("li")].map((row) => ({
    row,
    group,
    state: row.dataset.state,
    on: row.dataset.on.split(" "), // where what earned that state runs
    name: $("h3", row).firstChild.textContent.trim(),
    is: $("small", row).textContent,
    said: $(".state", row).textContent,
    open: [...row.querySelectorAll("a[data-on]")].map((link) => link.textContent),
    match: true,
  })).sort((a, b) => FORMS.indexOf(a.state) - FORMS.indexOf(b.state));
  return group;
});
const tools = groups.flatMap((group) => group.tools);
const known = tools.map(({ name, is, open, row }) => prepare({
  name, open, text: row.textContent, pain: Number(row.dataset.pain),
  words: [is, ...(row.dataset.words?.split("|") ?? [])], like: row.dataset.like?.split("|") ?? [],
}));
const order = groups.map(({ element }) => ({ element, rows: [...element.querySelectorAll("li")] })); // before a search sorts them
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
      pen.fillStyle = lit && group === picked.group ? LAMP : QUIET;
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
  $(".is", pick).textContent = tool.is;
  $(".about > div", pick).replaceWith($("div", tool.row).cloneNode(true));
  wake();
}

// The best matches first, in the list as well. Without a search everything goes back to its place.
function sort(fits) {
  if (!fits.length) {
    for (const { element, rows } of order) {
      $("ul", element).append(...rows);
      suggest.before(element);
    }
    return;
  }
  for (const fit of fits) $("ul", tools[fit.at].group.element).append(tools[fit.at].row);
  suggest.before(...new Set(fits.map((fit) => tools[fit.at].group.element)));
}

function count(some) {
  return `${some} ${some === 1 ? "tool" : "tools"}`;
}

let typed = "";
let fits = []; // what fits the words, before the filters
function update() {
  if (search.value.trim() !== typed) {
    typed = search.value.trim();
    fits = find(known, typed);
    sort(fits);
  }
  const looking = plain(typed) !== "";
  const place = system.value;
  narrowed = looking || state !== "" || place !== "" || field.value !== "";
  document.body.dataset.on = place; // the style sheet dims the projects that don't run there
  const fitting = new Map(fits.map((fit) => [tools[fit.at], fit]));
  for (const { element, tools: inside } of groups) {
    let shown = 0;
    for (const tool of inside) {
      tool.match = (!looking || fitting.has(tool)) && (!state || tool.state === state) && (!place || tool.on.includes(place)) && (!field.value || tool.group.key === field.value);
      tool.row.hidden = !tool.match;
      shown += tool.match;
    }
    element.hidden = shown === 0;
    element.open = narrowed;
  }
  matches = (looking ? [...fitting.keys()] : tools).filter((tool) => tool.match);
  // The panel already shows a single match in full.
  if (matches.length === 1) matches[0].group.element.hidden = true;
  list.parentElement.classList.toggle("narrowed", narrowed);
  const total = matches.length;
  const { about } = buttons.find((button) => button.dataset.state === state).dataset;
  const where = system.selectedOptions[0].dataset.about;
  // Nothing does the whole job of a missing tool, so what runs there is something smaller.
  const which = where ? `${state === "missing" ? " with something smaller" : state ? "" : " with something open"} ${where}` : "";
  const inside = field.value ? ` in “${field.selectedOptions[0].textContent}”` : "";
  const other = ["mac", "windows", "linux", "ios", "android"].includes(place) ? ". What runs in a browser is under Web browser." : "";
  const best = total ? fitting.get(matches[0]) : undefined;
  const several = total && / and |, /.test(matches[0].name); // one entry can name two tools
  if (!narrowed) found.textContent = explain;
  else if (!total && fits.length) found.textContent = `Nothing for “${typed}” with these filters. ${count(fits.length)} ${fits.length === 1 ? "matches" : "match"} without them.`;
  else if (!total && looking) found.textContent = `“${typed}” isn't on the list.`;
  else if (!total) found.textContent = "Nothing matches these filters.";
  else if (best?.guess) found.textContent = `“${typed}” isn't on the list. ${total === 1 ? `${matches[0].name} ${several ? "come" : "comes"} closest.` : "These come closest."}`;
  else if (best?.like) found.textContent = `${best.like} isn't on the list. ${total === 1 ? `${matches[0].name} ${several ? "do" : "does"}` : "These do"} the same kind of work.`;
  else if (total === 1) found.textContent = `Only ${matches[0].name} matches.`;
  else found.textContent = `${count(total)}${looking ? ` for “${typed}”` : ""}${inside}${which}${about ? `: ${about}` : ""}${other}`;
  note.textContent = total ? dots : "Nothing matches";
  pick.hidden = !total; // it would show a tool nobody asked for
  clear.hidden = back.hidden = !narrowed;
  helpers.hidden = !/\b(mcp|skills?|agents?)\b/.test(plain(typed));
  helpers.href = `/agents/?q=${encodeURIComponent(typed)}`;
  suggest.href = looking && !fits.length ? `${suggestUrl}?title=${encodeURIComponent(`Add ${typed}`)}` : suggestUrl;
  if (narrowed && total && (looking || !picked.match)) choose(matches[0]);
  keep();
  wake();
}

/* The address remembers the search, so it can be shared, and Back returns to it. */
let waiting;
function keep() {
  clearTimeout(waiting);
  waiting = setTimeout(() => {
    const asked = new URLSearchParams(Object.entries({ q: typed, show: state, on: system.value, field: field.value }).filter(([, value]) => value));
    history.replaceState(null, "", narrowed ? `?${asked}` : location.pathname + location.hash);
  }, 300); // a browser refuses too many changes in a row
}

/* The best matches right under the search box: arrow keys or a click choose one. */
const MOST = 6;
let at = -1;
function offer() {
  const some = plain(typed) ? matches.slice(0, MOST) : [];
  at = -1;
  offers.replaceChildren(...some.map((tool, place) => {
    const row = document.createElement("li");
    const name = document.createElement("span");
    const use = document.createElement("span");
    const { like } = fits.find((fit) => tools[fit.at] === tool);
    name.append(tool.name, Object.assign(document.createElement("small"), { textContent: like ? `${tool.is}, like ${like}` : tool.is }));
    use.className = "use";
    use.textContent = !tool.open.length ? "Nothing open yet" : `${tool.state === "missing" ? "Closest:" : "Try"} ${tool.open[0]}`;
    row.append($(".mark", tool.row).cloneNode(true), name, use);
    row.tool = tool;
    row.id = `offer-${place}`;
    return row;
  }));
  if (matches.length > MOST && some.length) offers.append(Object.assign(document.createElement("li"), { id: "offer-all", textContent: `See all ${matches.length}` }));
  for (const row of offers.children) row.setAttribute("role", "option");
  point(-1);
  offers.hidden = !some.length;
  search.setAttribute("aria-expanded", String(some.length > 0));
}

function point(next) {
  at = next;
  [...offers.children].forEach((row, place) => row.setAttribute("aria-selected", String(place === at)));
  if (at < 0) return search.removeAttribute("aria-activedescendant");
  search.setAttribute("aria-activedescendant", offers.children[at].id);
  offers.children[at].scrollIntoView({ block: "nearest" });
}

function close() {
  offers.hidden = true;
  search.setAttribute("aria-expanded", "false");
  point(-1);
}

// To what was found, which starts below the chart. The keyboard and a screen reader go there too.
function go(tool) {
  close();
  if (tool) choose(tool);
  const alone = tool || matches.length === 1;
  (alone ? pick : list.parentElement).scrollIntoView();
  if (alone) $("h2", pick).focus({ preventScroll: true });
}

function filter(next) {
  state = next;
  const there = tools.filter((tool) => (!system.value || tool.on.includes(system.value)) && (!field.value || tool.group.key === field.value));
  for (const button of buttons) button.setAttribute("aria-pressed", String(button.dataset.state === state));
  for (const button of buttons) $("span", button).textContent = there.filter((tool) => !button.dataset.state || tool.state === button.dataset.state).length;
  update();
}

function reset() {
  search.value = system.value = field.value = "";
  filter("");
}

// A link to a tool has to open its group, and undo a search that hides it.
function show() {
  const tool = tools.find(({ row }) => row.id && row.id === decodeURIComponent(location.hash.slice(1)));
  if (!tool) return;
  if (tool.row.hidden || tool.group.element.hidden) {
    reset();
  }
  tool.group.element.open = true;
  choose(tool);
  tool.row.scrollIntoView();
}

search.addEventListener("input", () => {
  update();
  offer();
});
search.addEventListener("keydown", (event) => {
  const open = !offers.hidden;
  if (event.key === "Escape" && open) {
    event.preventDefault(); // the first press closes the matches, the second empties the box
    close();
  } else if ((event.key === "ArrowDown" || event.key === "ArrowUp") && typed) {
    event.preventDefault();
    if (!open) return offer();
    const size = offers.children.length + 1; // one place is the box itself
    point(((at + 1 + (event.key === "ArrowDown" ? 1 : -1) + size) % size) - 1);
  }
});
search.addEventListener("blur", close);
// A phone's keyboard would cover the matches, so the search box goes to the top when the keyboard opens.
visualViewport?.addEventListener("resize", () => {
  if (touch.matches && document.activeElement === search) form.scrollIntoView({ behavior: "instant" });
});
offers.addEventListener("pointerdown", (event) => event.preventDefault()); // keep the box active until the click
offers.addEventListener("click", (event) => {
  const row = event.target.closest("li");
  if (row) go(row.tool);
});
form.addEventListener("submit", (event) => {
  event.preventDefault();
  if (matches.length) go(offers.children[at]?.tool);
});
chart.addEventListener("click", (event) => {
  const button = event.target.closest("[data-state]");
  if (button) filter(button.dataset.state);
});
for (const menu of [system, field]) menu.addEventListener("change", () => filter(state));
clear.addEventListener("click", () => {
  reset();
  search.focus();
});
back.addEventListener("click", () => {
  search.focus({ preventScroll: true });
  scrollTo({ top: 0 });
});
function light(event) {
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
canvas.addEventListener("pointermove", light);
canvas.addEventListener("pointerdown", light);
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
const asked = new URLSearchParams(location.search);
if (asked.size) {
  search.value = asked.get("q") ?? "";
  for (const menu of [system, field]) menu.value = [...menu.options].some(({ value }) => value === asked.get(menu.name)) ? asked.get(menu.name) : "";
  state = buttons.find((button) => button.dataset.state === asked.get("show"))?.dataset.state ?? "";
}
if (search.value || system.value || field.value || state) filter(state); // a browser may keep them when the page is loaded again
show();
