// Click a picture to see it large, and switch between the programs without it moving.
const box = document.querySelector("dialog");
const large = new Image();
box.querySelector(".who").after(large);
let now = { job: null, who: "", view: "" };

const views = (job) => Object.entries(job.dataset).map(([key, value]) => {
  const [name, who] = value.split("|");
  return { key, name, who: who.split(" ") };
});
const people = (job) => [...job.querySelectorAll("li")].flatMap((li) => {
  const shot = li.querySelector(".shot");
  return shot ? [{ key: shot.dataset.who, name: li.querySelector("h3").textContent }] : [];
});

function buttons(where, all, on, pick) {
  where.replaceChildren(...all.map(({ key, name }) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = name;
    button.setAttribute("aria-pressed", key === on);
    button.addEventListener("click", () => { pick(key); show(); where.querySelector('[aria-pressed="true"]').focus(); });
    return button;
  }));
}

function show() {
  const { job } = now;
  const all = views(job);
  // Not everybody has every picture. Keep the person, and fall back to the first picture there is.
  if (!all.find((v) => v.key === now.view)?.who.includes(now.who)) now.view = all.find((v) => v.who.includes(now.who)).key;
  const who = people(job);
  large.src = `${job.id}-${now.view}-${now.who}.webp`;
  large.alt = `${who.find((w) => w.key === now.who).name}: ${all.find((v) => v.key === now.view).name}`;
  buttons(box.querySelector(".who"), who, now.who, (key) => { now.who = key; });
  buttons(box.querySelector(".view"), all.filter((v) => v.who.includes(now.who)), now.view, (key) => { now.view = key; });
}

document.querySelector("main").addEventListener("click", (event) => {
  const shot = event.target.closest(".shot");
  if (!shot || event.metaKey || event.ctrlKey || event.shiftKey) return;
  event.preventDefault();
  now = { job: shot.closest(".job"), who: shot.dataset.who, view: shot.dataset.view };
  show();
  box.showModal();
  box.querySelector('.who [aria-pressed="true"]').focus();
});
box.querySelector(".close").addEventListener("click", () => box.close());
box.addEventListener("keydown", (event) => {
  const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
  if (!step) return;
  event.preventDefault();
  const who = people(now.job);
  now.who = who[(who.findIndex((w) => w.key === now.who) + step + who.length) % who.length].key;
  show();
  box.querySelector('.who [aria-pressed="true"]').focus();
});
