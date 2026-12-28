// Click a picture to see it large, and switch between the programs without it moving.
const box = document.querySelector("dialog");
const large = new Image();
box.querySelector(".who").after(large);
let now = { job: null, who: "", view: "" };

const views = (job) => Object.entries(job.dataset).map(([key, value]) => {
  const [name, who] = value.split("|");
  return { key, name, who: who.split(" ") };
});
// When only one program was tried, each of its pictures has a place of its own, and there is nobody to switch to.
const alone = (job) => job.querySelector("ol").classList.contains("alone");
const people = (job) => alone(job) ? [] : [...job.querySelectorAll("li")].flatMap((li) => {
  const shot = li.querySelector(".shot");
  return shot ? [{ key: shot.dataset.who, name: li.querySelector("h3").textContent }] : [];
});
const calm = matchMedia("(prefers-reduced-motion: reduce)");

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
  const shot = job.querySelector(`.shot[data-who="${now.who}"][data-view="${now.view}"]`);
  large.src = calm.matches && shot?.dataset.still || `${job.id}-${now.view}-${now.who}.webp`;
  large.alt = [who.find((w) => w.key === now.who)?.name, all.find((v) => v.key === now.view).name].filter(Boolean).join(": ");
  buttons(box.querySelector(".who"), who, now.who, (key) => { now.who = key; });
  box.querySelector(".who").hidden = !who.length;
  buttons(box.querySelector(".view"), all.filter((v) => v.who.includes(now.who)), now.view, (key) => { now.view = key; });
}

document.querySelector("main").addEventListener("click", (event) => {
  const shot = event.target.closest(".shot");
  if (!shot || event.metaKey || event.ctrlKey || event.shiftKey) return;
  event.preventDefault();
  now = { job: shot.closest(".job"), who: shot.dataset.who, view: shot.dataset.view };
  show();
  box.showModal();
  box.querySelector('div:not([hidden]) [aria-pressed="true"]').focus();
});
box.querySelector(".close").addEventListener("click", () => box.close());
box.addEventListener("keydown", (event) => {
  const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
  if (!step) return;
  event.preventDefault();
  const what = alone(now.job) ? "view" : "who";
  const all = what === "who" ? people(now.job) : views(now.job);
  now[what] = all[(all.findIndex((one) => one.key === now[what]) + step + all.length) % all.length].key;
  show();
  box.querySelector('div:not([hidden]) [aria-pressed="true"]').focus();
});
