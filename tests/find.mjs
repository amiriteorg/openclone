// Asks the search of the front page. The tools and the questions come in as JSON, and what it finds goes out as JSON.
// test_find.py runs this.
import { readFileSync } from "node:fs";
import { find, prepare } from "../site/public/find.js";

const { tools, asked } = JSON.parse(readFileSync(0, "utf8"));
const known = tools.map(prepare);
console.log(JSON.stringify(asked.map((typed) => find(known, typed).map((fit) => ({ ...fit, name: tools[fit.at].name })))));
