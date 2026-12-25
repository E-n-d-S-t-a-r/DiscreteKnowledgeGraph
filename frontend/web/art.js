import { icon, escapeHtml } from "./icons.js";

const symbols = {JiHeLun: "sets", ShuLiLuoJi: "logic", HanShu: "func", TuLun: "network"};

export const levels = {course:"课程",chapter:"章节",section:"小节",concept:"知识点"};

export function appearance(node, root, chapters) {
  const course = node.id === root;
  const content = node.type === "content";
  const level = course ? "course" : content ? "concept" : chapters.has(node.id) ? "chapter" : "section";
  const chapter = symbols[node.id.split(".")[0]];
  const label = node.name.length > 9 ? node.name.slice(0,8)+"…" : node.name;
  const font = course ? 21 : 18;
  const width = Math.max(content ? 98 : 136, label.length * font + 84);
  return {
    symbol: course ? "sigma" : node.id === "TuLun.Shu" ? "tree" : content ? "book" : chapter || "node",
    level, typeName: levels[level],
    width, height:course ? 70 : content ? 50 : 60, label, font,
  };
}

export function nodeShape(node, root) {
  const {name, label, symbol, id, width, height, font} = node;
  const size = id === root ? 31 : 26;
  const start = -(label.length*font+size+11)/2;
  return `<g tabindex="0" role="button" aria-label="${escapeHtml(name)}" aria-description="${node.typeName}" class="node" data-level="${node.level}" data-id="${id}">
    <title>${node.typeName} · ${escapeHtml(name)}</title>
    <g class="shape">
      <rect class="outline" x="${-width/2-5}" y="${-height/2-5}" width="${width+10}" height="${height+10}" rx="17"/>
      <rect class="paper" x="${-width/2}" y="${-height/2}" width="${width}" height="${height}" rx="12"/>
      <g class="symbol" transform="translate(${start} ${-size/2})">${icon(symbol,size)}</g>
      <text x="${start+size+11}" y="${font*.355}" font-size="${font}" fill="currentColor">${escapeHtml(label)}</text>
    </g>
  </g>`;
}
