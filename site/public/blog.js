// Films, and pictures from before and after. Without this script the browser shows a film its own way, and the two pictures
// stand next to each other.

// Our host sends only whole files, and then nobody can jump to another place in a film in Chrome. So this gets the whole film
// and plays it from memory.
for (const film of document.querySelectorAll("video")) {
  const source = film.querySelector("source");
  const box = document.createElement("div");
  const button = document.createElement("button");
  box.className = "film";
  button.type = "button";
  button.textContent = "Play the film";
  film.replaceWith(box);
  box.append(film, button);
  source.remove();
  film.controls = false;
  film.style.background = `url("${film.poster}") center / cover`; // an iPhone hides the first picture while it waits
  film.load();
  button.addEventListener("click", async () => {
    if (button.ariaDisabled) return;
    button.ariaDisabled = "true"; // and not disabled, because then a keyboard loses its place
    button.textContent = "Loading";
    film.play().catch(() => {}); // a phone allows sound only for a film that was started by hand, and this is that moment
    try {
      film.src = URL.createObjectURL(await whole(source.src, (part) => { button.textContent = `Loading, ${part} %`; }));
    } catch {
      film.append(source); // the browser may still manage
      film.load();
    }
    film.controls = true;
    film.focus({ preventScroll: true });
    button.remove();
    film.play().catch(() => {}); // it stays there with its own button
  });
}

async function whole(address, tell) {
  const answer = await fetch(address);
  if (!answer.ok) throw new Error(`${address}: ${answer.status}`);
  const size = Number(answer.headers.get("content-length"));
  const parts = [];
  let got = 0;
  for (const reader = answer.body.getReader(); ;) {
    const { done, value } = await reader.read();
    if (done) return new Blob(parts, { type: "video/mp4" });
    parts.push(value);
    got += value.length;
    if (size) tell(Math.min(100, Math.round(100 * got / size)));
  }
}

for (const pair of document.querySelectorAll(".compare")) {
  const figure = document.createElement("figure");
  const box = document.createElement("div");
  const sides = document.createElement("figcaption");
  const line = document.createElement("input");
  const [before, after] = [...pair.querySelectorAll("figcaption")].map((caption) => caption.textContent);
  box.className = "wipe";
  sides.className = "sides";
  Object.assign(line, { type: "range", min: 0, max: 100, step: 1, value: 50, ariaLabel: `Compare. Left: ${before} Right: ${after}` });
  box.append(...pair.querySelectorAll("img"), line);
  for (const caption of pair.querySelectorAll("figcaption")) {
    const side = document.createElement("span");
    side.append(...caption.childNodes);
    sides.append(side);
  }
  figure.append(box, sides);
  pair.replaceChildren(figure);

  const show = () => {
    box.style.setProperty("--at", `${line.value}%`);
    line.ariaValueText = `${line.value} % before, ${100 - line.value} % after`;
  };
  const drag = (event) => {
    const { left, width } = box.getBoundingClientRect();
    line.value = 100 * (event.clientX - left) / width;
    show();
  };
  line.addEventListener("input", show);
  let kept;
  box.addEventListener("pointerdown", (event) => {
    if (event.button) return;
    kept = line.value;
    box.setPointerCapture(event.pointerId);
  });
  // The finger wanted to scroll the page, so the line goes back to where it was.
  box.addEventListener("pointercancel", () => { line.value = kept; show(); });
  box.addEventListener("pointermove", (event) => { if (box.hasPointerCapture(event.pointerId)) drag(event); });
  box.addEventListener("click", (event) => { if (event.target === box) drag(event); });
  show();
}
