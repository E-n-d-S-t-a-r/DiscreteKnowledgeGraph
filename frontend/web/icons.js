const paths = {
  graph: '<circle cx="12" cy="5" r="3"/><circle cx="5" cy="18" r="3"/><circle cx="19" cy="18" r="3"/><path d="m10.5 7.6-4 7.8m7-7.8 4 7.8M8 18h8"/>',
  route: '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><path d="M9 6h8a3 3 0 0 1 0 6H7a3 3 0 1 0 0 6h8"/>',
  bookmark: '<path d="M5 5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-7-4.5L5 21z"/>',
  search: '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5"/>',
  help: '<circle cx="12" cy="12" r="9.5"/><path d="M9.3 9a2.75 2.75 0 1 1 4.4 2.15c-1.4 1-1.7 1.4-1.7 2.25m0 3.3v.1"/>',
  list: '<path d="M9 6h12M9 12h12M9 18h12M3 6h.5M3 12h.5M3 18h.5"/>',
  filter: '<path d="M3 7h4m4 0h10M3 17h10m4 0h4"/><circle cx="9" cy="7" r="2.3"/><circle cx="15" cy="17" r="2.3"/>',
  down: '<path d="m6 9 6 6 6-6"/>',
  right: '<path d="m9 6 6 6-6 6"/>',
  back: '<path d="M20 12H4m7-7-7 7 7 7"/>',
  expand: '<path d="M8 4H4v4m12-4h4v4M4 16v4h4m12-4v4h-4"/>',
  shrink: '<path d="M4 8h4V4m8 0v4h4M4 16h4v4m8 0v-4h4"/>',
  fit: '<path d="M8 3H5a2 2 0 0 0-2 2v3m13-5h3a2 2 0 0 1 2 2v3M3 16v3a2 2 0 0 0 2 2h3m13-5v3a2 2 0 0 1-2 2h-3"/><circle cx="12" cy="12" r="3.5"/>',
  minus: '<path d="M5 12h14"/>',
  plus: '<path d="M5 12h14M12 5v14"/>',
  panel: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M15 4v16"/>',
  close: '<path d="m6 6 12 12M6 18 18 6"/>',
  check: '<path d="m4 13 5 5L20 6"/>',
  node: '<path d="m12 2 9 5v10l-9 5-9-5V7z"/><circle cx="12" cy="12" r="3"/>',
  link: '<path d="m10 14 4-4m-5-1 4.5-4.5a4.25 4.25 0 0 1 6 6L16 14m-1 1-4.5 4.5a4.25 4.25 0 0 1-6-6L8 10"/>',
  swap: '<path d="m3 8 4-4 4 4M7 4v16m6-4 4 4 4-4m-4 4V4"/>',
  book: '<path d="M12 6C9 4 6 4 2 5v14c4-1 7-1 10 1 3-2 6-2 10-1V5c-4-1-7-1-10 1v14"/>',
  home: '<path d="m3 11 9-8 9 8v9H3zM9 20v-7h6v7"/>',
  sets: '<circle cx="9" cy="12" r="6.8"/><circle cx="15" cy="12" r="6.8"/>',
  logic: '<path d="M3 17 8 7l5 10m-2-10 5 10 5-10"/>',
  tree: '<circle cx="12" cy="4" r="2.3"/><circle cx="5" cy="18" r="2.3"/><circle cx="12" cy="18" r="2.3"/><circle cx="19" cy="18" r="2.3"/><path d="M12 6.3v9.4m-7 0V11h14v4.7"/>',
  network: '<path d="m6 7 6 4.5M6 7l12-2-6 6.5L5 18m7-6.5 7 6.5-1-13M5 18h14"/><g fill="currentColor"><circle cx="6" cy="7" r="2.1"/><circle cx="18" cy="5" r="2.1"/><circle cx="12" cy="11.5" r="2.3"/><circle cx="5" cy="18" r="2.1"/><circle cx="19" cy="18" r="2.1"/></g>',
  sigma: '<path stroke="none" fill="currentColor" d="M4 2.6h15.4l.45 4.9h-1.1c-.7-2.8-1.1-3.4-4-3.4H8.4l6.15 7.2-6.95 8h7.9c2.55 0 3.25-.9 4-3.5h1.2l-1.25 5.6H3.3v-1L11 11.65 4 3.5z"/>',
  func: '<text x="11.6" y="16.4" text-anchor="middle" stroke="none" fill="currentColor" font-family="Georgia,serif" font-weight="500" font-size="14" font-style="italic">f(x)</text>',
};

export function icon(name, size = 19) {
  return `<svg class="glyph ${name}-icon" width="${size}" height="${size}" viewBox="0 0 24 24"
    fill="none" stroke="currentColor" stroke-width="${name === 'network' ? 1.2 : 1.8}"
    stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name]}</svg>`;
}

export const escapeHtml = value => String(value).replaceAll("&", "&amp;")
  .replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
