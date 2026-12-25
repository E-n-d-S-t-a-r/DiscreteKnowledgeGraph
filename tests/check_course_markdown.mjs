// Run with Node.js. Use the shipped browser bundle, without installing npm packages.
import { readFileSync } from "node:fs";

const data = new URL("../data/", import.meta.url);
const read = file => readFileSync(new URL(file, data), "utf8");
const bundle = readFileSync(new URL("../frontend/web/markdown.min.js", import.meta.url));
const { renderMarkdown } = await import("data:text/javascript;base64," + bundle.toString("base64"));

let documents = 0;
let formulas = 0;
for (const file of JSON.parse(read("manifest.json")).modules) {
  for (const node of JSON.parse(read(file)).anchors) {
    if (node.type !== "content") continue;
    const source = read(node.content_file);
    const html = renderMarkdown(source);
    const actual = (html.match(/<math\b/g) || []).length;
    const expected = (source.match(/\$\$?/g) || []).length / 2;
    if (actual !== expected || /katex-error|<merror|\$/.test(html)) {
      console.error(node.content_file, { actual, expected });
      process.exitCode = 1;
    }
    documents++;
    formulas += actual;
  }
}
console.log({ documents, formulas });
