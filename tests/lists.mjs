// Asks the search of the page for AI agents. test_agents.py runs this, with the parts and the questions as JSON.
import { readFileSync } from "node:fs";
import { fits, words } from "../site/public/find.js";

const { parts, asked } = JSON.parse(readFileSync(0, "utf8"));
const known = parts.map(({ title, rows }) => ({ title: words(title), rows: rows.map(({ kind, text }) => ({ kind, text: words(text) })) }));
console.log(JSON.stringify(asked.map(([typed, kind]) => fits(known, typed, kind))));
