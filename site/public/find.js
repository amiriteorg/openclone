// How well each tool fits what somebody typed. app.js shows the answer, and tests/find.mjs asks it without a page.
export const plain = (text) => text.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replace(/[^\p{L}\p{N}]+/gu, " ").trim();
const tight = (text) => text.replaceAll(" ", ""); // "chat gpt" is ChatGPT
const tails = (text) => text.split(" ").map((_, at, words) => words.slice(at).join("")); // "light room" is in "adobe lightroom"
const sound = (text) => text.replaceAll("ph", "f").replaceAll("ck", "k"); // "fotoshop"

// Once for each tool, so that a search only compares.
export function prepare({ name, words, like, open, text, pain }) {
  const whole = plain(name);
  const names = name.split(/, | and |[()]/).map(plain).filter(Boolean); // "Maya, 3ds Max and Cinema 4D" is three names
  const said = words.map(plain);
  const others = like.map((other) => ({ name: other, tails: tails(plain(other)) }));
  const parts = [...names, ...said].flatMap((text) => [...tails(text), ...text.split(" ")]);
  return {
    whole, names, words: said, like: others,
    tails: names.flatMap(tails),
    wordTails: said.flatMap(tails),
    spelled: [...new Set([...parts, ...others.map((other) => other.tails[0]), ...open.map(plain).map(tight)])].filter((text) => text.length > 3).map(sound),
    open: open.map(plain),
    text: plain(text),
    pain,
  };
}

// How many letters are wrong, missing, extra or swapped.
function slips(typed, name) {
  let before = [];
  let above = Array.from({ length: name.length + 1 }, (_, at) => at);
  for (let i = 1; i <= typed.length; i++) {
    const row = [i];
    for (let j = 1; j <= name.length; j++) {
      row[j] = Math.min(above[j] + 1, row[j - 1] + 1, above[j - 1] + (typed[i - 1] !== name[j - 1]));
      if (i > 1 && j > 1 && typed[i - 1] === name[j - 2] && typed[i - 2] === name[j - 1]) row[j] = Math.min(row[j], before[j - 2] + 1);
    }
    [before, above] = [above, row];
  }
  return above.at(-1);
}

const LIKE = 7; // the place in the ranks below of an unlisted tool that a listed one can stand in for
const LOOSE = 13; // from here on, a spelling mistake explains it better

// What people write around the thing they want: "free alternative to Photoshop", "best app for my notes".
const AROUND = ("a an the my to for of on in with like instead similar alternative alternatives replacement replace best good free open source "
  + "opensource local offline online private self hosted selfhosted app apps software program programs tool tools").split(" ");

// A system says where it has to run. The filter does that better, so these are left out when nothing fits with them.
const SYSTEMS = "mac macos macbook windows pc linux iphone ipad ios android phone".split(" ");

/* The tools that fit, best first: { at, rank, like, guess }. at is the tool's place in the list, like the unlisted tool that
   was meant, and guess is true when only a spelling mistake explains it. */
export function find(tools, typed) {
  const asked = plain(typed).split(" ").filter(Boolean);
  const core = asked.filter((word, at) => !AROUND.includes(word) || (word === "to" && asked[at + 1] === "do"));
  const ways = [asked, core];
  if (AROUND.some((word) => word.startsWith(core.at(-1)))) ways.push(core.slice(0, -1)); // still typing "alternative"
  ways.push(core.filter((word) => !SYSTEMS.includes(word)));
  let best = [];
  for (const words of ways) {
    const fits = words.length ? fitting(tools, words) : [];
    if (fits.some((fit) => fit.rank < LOOSE)) return fits;
    if (!best.length) best = fits;
  }
  return best;
}

function fitting(tools, words) {
  const asked = words.join(" ");
  const short = tight(asked);
  const starts = (text) => text.startsWith(asked) || tight(text).startsWith(short);
  const same = (text) => tight(text) === short;
  const exact = (text) => ` ${text} `.includes(` ${asked} `);
  const has = (text) => words.every((word) => ` ${text}`.includes(` ${word}`)); // from the start of a word: "word" isn't "password"
  const order = (a, b) => a.rank - b.rank || tools[b.at].pain - tools[a.at].pain || a.at - b.at; // the best known first
  const fits = [];
  tools.forEach((tool, at) => {
    const like = tool.like.find((other) => other.tails.some((text) => text.startsWith(short)));
    const rank = [
      same(tool.whole),
      tool.names.some(same),
      same(tool.words[0]), // what it is
      tool.words.some(same),
      exact(tool.whole), // "visio" is Microsoft Visio before it is visionOS
      tool.names.some(starts) || starts(tool.whole),
      has(tool.whole) || tool.tails.some((text) => text.startsWith(short)),
      like,
      starts(tool.words[0]),
      tool.open.some(same), // "firefox" is the browser before it is Firefox Relay
      tool.words.some(starts),
      tool.words.some(has) || tool.wordTails.some((text) => text.startsWith(short)),
      tool.open.some(exact),
      tool.open.some(starts) || tool.open.some(has),
      has([tool.whole, ...tool.words, ...tool.open].join(" ")),
    ].findIndex(Boolean);
    if (rank >= 0) fits.push({ at, rank, like: rank === LIKE ? like.name : "", guess: false });
  });
  if (short.length > 3 && fits.every((fit) => fit.rank >= LOOSE)) {
    const most = short.length > 8 ? 2 : 1; // more would turn Spotify into Shopify
    const said = sound(short);
    const near = tools.map((tool, at) => {
      const close = tool.spelled.filter((text) => text[0] === said[0] && Math.abs(text.length - said.length) <= most);
      return { at, rank: 15, like: "", guess: true, slips: Math.min(...close.map((text) => slips(said, text))) };
    });
    const fewest = Math.min(...near.map((fit) => fit.slips));
    if (fewest <= most) return near.filter((fit) => fit.slips === fewest).sort(order);
  }
  // Notes and places are read last, because nearly every one of them says "Mac".
  if (!fits.length) tools.forEach((tool, at) => has(tool.text) && fits.push({ at, rank: 16, like: "", guess: false }));
  return fits.sort(order);
}

/* The search on the page for AI agents, which lists.js shows. parts are { title, rows: [{ kind, text }] }, with the texts
   through words(). For each row of each part: does it fit? */
export const words = (text) => ` ${plain(text).replace(/\be ?mail/g, "mail")}`; // the same thing to most people
const ANY = "a an the my to for of on in with and mcp server servers skill skills agent agents ai use make write".split(" "); // true of everything there
export function fits(parts, typed, kind = "") {
  const asked = words(typed).split(" ").filter((word) => word && !ANY.includes(word));
  const said = (text) => asked.every((word) => text.includes(` ${word}`));
  const right = (row) => !kind || kind === row.kind;
  // A whole part fits by its title only when nothing says it better: "video" is in the title of maps and music too.
  const wide = !parts.some(({ rows }) => rows.some((row) => right(row) && said(row.text)));
  return parts.map(({ title, rows }) => rows.map((row) => right(row) && (said(row.text) || (wide && said(title)))));
}
