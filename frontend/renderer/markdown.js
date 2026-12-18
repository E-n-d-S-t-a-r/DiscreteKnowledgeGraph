import MarkdownIt from "markdown-it";
import { katex } from "@mdit/plugin-katex";

// Native MathML keeps the viewer offline without font or CDN requests.
const md = new MarkdownIt({ html: false })
  .disable("image")
  .use(katex, { output: "mathml", trust: false, maxSize: 20 });

export function renderMarkdown(source) {
  return md.render(source);
}
