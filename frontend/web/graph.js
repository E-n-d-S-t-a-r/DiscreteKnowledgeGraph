import { nodeShape } from "./art.js";
import { escapeHtml } from "./icons.js";

const $ = selector => document.querySelector(selector);
const graph = $("#graph");
const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const midpoint = (a, b) => ({ x:(a.x+b.x)/2, y:(a.y+b.y)/2 });
const clamp = (n, min, max) => Math.min(max, Math.max(min, n));

export function projection(nodes, traces, current, scope, depth, linear=false) {
  const rings = [[current]];
  const seen = new Set([current]);
  if (scope === "local") {
    const adjacent = new Map([...nodes.keys()].map(id=>[id, []]));
    for (const {source, target} of traces) {
      adjacent.get(source).push(target);
      adjacent.get(target).push(source);
    }
    while (rings.length <= depth) {
      const next = [];
      for (const id of rings.at(-1)) for (const other of adjacent.get(id)) {
        if (seen.has(other)) continue;
        seen.add(other);
        next.push(other);
      }
      if (!next.length) break;
      rings.push(next);
    }
  }
  const visible = new Map([...nodes].filter(([id,n]) =>
    scope==="local" ? seen.has(id) : scope==="category" ? n.type==="teleport" : true));
  const edges = traces.filter(e=>visible.has(e.source) && visible.has(e.target));
  if (linear) {
    const linked = new Set(edges.flatMap(e=>[e.source,e.target]));
    for (const id of visible.keys()) if (!linked.has(id)) visible.delete(id);
  }
  return {visible, edges, scope, linear, rings:scope==="local" ? rings : null};
}

// Each column starts after all its prerequisites. Branches in the same
// column are independent, so their vertical order can reduce crossings.
function prerequisiteLayout(nodes,edges,w,h) {
  const ids = [...nodes.keys()];
  const incoming = new Map(ids.map(id=>[id,[]]));
  const outgoing = new Map(ids.map(id=>[id,[]]));
  for (const {source,target} of edges) {
    incoming.get(target).push(source);
    outgoing.get(source).push(target);
  }
  const pending = new Map(ids.map(id=>[id,incoming.get(id).length]));
  const columns = [];
  let ready = ids.filter(id=>!pending.get(id));
  while (ready.length) {
    columns.push(ready);
    const next = [];
    for (const id of ready) for (const target of outgoing.get(id)) {
      pending.set(target,pending.get(target)-1);
      if (!pending.get(target)) next.push(target);
    }
    ready = next;
  }
  const rank = new Map();
  const index = col=>col.forEach((id,i)=>rank.set(id,i-(col.length-1)/2));
  columns.forEach(index);
  for (let pass=0;pass<6;pass++) {
    const links = pass%2 ? outgoing : incoming;
    for (const col of pass%2 ? [...columns].reverse() : columns) {
      const mean = id=>{
        const near=links.get(id);
        return near.length ? near.reduce((sum,n)=>sum+rank.get(n),0)/near.length : rank.get(id);
      };
      col.sort((a,b)=>mean(a)-mean(b));
      index(col);
    }
  }
  const scale = Math.min(1.05,Math.max(.63,w/(columns.length*355)));
  const positions = new Map();
  columns.forEach((col,i)=>col.forEach(id=>positions.set(id,{
    x:w/2+(i-(columns.length-1)/2)*365*scale,
    y:h/2+rank.get(id)*142*scale,scale,
  })));
  return positions;
}

function radial(rings,w,h) {
  const positions = new Map();
  const step = Math.max(1,rings.length-1);
  const scale = Math.min(1.1,w/(240+step*440),(h-100)/(100+step*220),
    ...rings.slice(1).map((ids,i)=>Math.min(w,h-100)*(i+1)/(step*ids.length*85)));
  rings.forEach((ids,i)=>ids.forEach((id,j)=>{
    const angle = 2*Math.PI*j/ids.length + (ids.length===4 ? Math.PI/4 : 0);
    positions.set(id,{scale,x:w/2+Math.cos(angle)*i/step*(w/2-120*scale),
      y:h/2+Math.sin(angle)*i/step*(h/2-65-55*scale)});
  }));
  return positions;
}

// Partition the canvas by chapter first. Section groups may share a
// boundary but never compete for space on another chapter's side.
function packedLayout(nodes,children,size,root,w,h,traces) {
  const height = Math.max(150,h-156);
  const chapters = children.get(root);
  const left = [], right = [];
  let l=0,r=0;
  for (const id of [...chapters].sort((a,b)=>size.get(b)-size.get(a))) {
    if (r<=l) { right.push(id); r+=size.get(id); }
    else { left.push(id); l+=size.get(id); }
  }
  const split = clamp(Math.sqrt(l)/(Math.sqrt(l)+Math.sqrt(r)),.24,.76)*w;
  const result = new Map([[root,{x:split,y:h/2}]]);
  let scale = 1;
  const related = new Map([...nodes.keys()].map(id=>[id,[]]));
  for (const edge of traces) {
    if (edge.relation==="contains") continue;
    related.get(edge.source).push(edge.target);
    related.get(edge.target).push(edge.source);
  }

  function cluster(id,x,y,width,boxHeight,side) {
    const count = size.get(id);
    if (count<=2) {
      const vertical = boxHeight>width*.7;
      const cx = x+width*.5, cy = y+boxHeight*.5;
      const ox = count===2 && !vertical ? side*width*.24 : 0;
      const oy = count===2 && vertical ? boxHeight*.22 : 0;
      result.set(id,{x:cx-ox,y:cy-oy});
      if (count===2) result.set(children.get(id)[0],{x:cx+ox,y:cy+oy});
      scale = Math.min(scale,width/((vertical?1:count)*256),boxHeight/((vertical?count:1)*105));
      return;
    }
    // Each child owns a complete neighbourhood. Keep the inward ray
    // free for the link back to its parent, including at deeper levels.
    const turn = 2*Math.PI;
    function flower(node,angle) {
      const points = [{id:node,x:0,y:0}];
      const members = [...children.get(node)];
      if (!members.length) return points;
      // Keep directly related leaves next to one another on the arc.
      if (members.every(child=>!children.get(child).length)) {
        for (let i=1;i<members.length;i++) {
          const adjacent = related.get(members[i-1]);
          const next = members.findIndex((item,j)=>j>=i && adjacent.includes(item));
          if (next>i) members.splice(i,0,members.splice(next,1)[0]);
        }
      }
      const groups = members.map((child,i)=>{
        const theta = angle+turn*(i-(members.length-1)/2)/members.length;
        return {dx:Math.cos(theta),dy:Math.sin(theta),points:flower(child,theta)};
      });
      // Distances are measured in card widths and heights. Separate
      // complete subtrees before moving their centre into position.
      const radius = group=>Math.max(...group.points.map(p=>Math.hypot(p.x,p.y)));
      let orbit = Math.max(1.48,...groups.map(g=>radius(g)+1.5));
      for (let i=0;i<groups.length;i++) {
        const a=groups[i], b=groups[(i+1)%groups.length];
        if (a===b) break;
        orbit=Math.max(orbit,(radius(a)+radius(b)+1.3)/Math.hypot(a.dx-b.dx,a.dy-b.dy));
      }
      for (const g of groups) for (const point of g.points) {
        points.push({id:point.id,x:point.x+orbit*g.dx,y:point.y+orbit*g.dy});
      }
      return points;
    }
    const points = flower(id,side>0 ? 0 : Math.PI);
    const xs = points.map(p=>p.x), ys = points.map(p=>p.y);
    const minX=Math.min(...xs), maxX=Math.max(...xs);
    const minY=Math.min(...ys), maxY=Math.max(...ys);
    const dx=width/(maxX-minX+1.12), dy=boxHeight/(maxY-minY+1.12);
    for (const point of points) {
      const card=nodes.get(point.id);
      const scale = Math.min(card.type==="teleport" ? .58 : .44,dx*1.14/card.width,dy/83);
      const inset = card.width*scale/2+7;
      result.set(point.id,{x:clamp(x+width/2+(point.x-(minX+maxX)/2)*dx,x+inset,x+width-inset),
        y:y+boxHeight/2+(point.y-(minY+maxY)/2)*dy,scale});
    }
    for (const [i,a] of points.entries()) {
      const first=nodes.get(a.id), pa=result.get(a.id);
      for (let j=0;j<i;j++) {
        const b=points[j], second=nodes.get(b.id), pb=result.get(b.id);
        const factor=Math.min(1,Math.max(
          Math.abs(pa.x-pb.x)/((first.width*pa.scale+second.width*pb.scale)/2+6),
          Math.abs(pa.y-pb.y)/((first.height*pa.scale+second.height*pb.scale)/2+6)));
        pa.scale*=factor;
        pb.scale*=factor;
      }
    }
  }
  for (const [ids,side] of [[left,-1],[right,1]]) {
    const total = ids.reduce((sum,id)=>sum+Math.sqrt(size.get(id)),0);
    let y=(h-height)/2;
    const width = (side<0?split:w-split)-w*.055;
    const order = [...ids];
    if (order.length>=3) order.splice(Math.floor(order.length/2),0,order.shift());
    for (const id of order) {
      const area = height*Math.sqrt(size.get(id))/total;
      if (size.get(id)===1 && ids.length>=3 && Math.abs(y+area/2-h/2)>height*.2) {
        result.set(id,{x:split+side*.025*w,y:y+area/2});
      } else {
        cluster(id,side<0?0:w-width,y,width,area,side);
      }
      y+=area;
    }
  }
  for (const p of result.values()) p.scale ??= Math.min(scale,w/940,height/540);
  return result;
}

function layout(nodes, traces, root, w, h, chapterOrder) {
  const branches = new Map([...nodes.keys()].map(id => [id, []]));
  for (const edge of traces) {
    if (edge.relation === "contains") branches.get(edge.source).push(edge.target);
  }
  // Build a spanning forest for placement only. Keep all original links for drawing.
  const seen = new Set([root]);
  const children = new Map();
  const queue = [root];
  function visit() {
    for (const id of queue) {
      const group = [];
      for (const child of branches.get(id)) {
        if (seen.has(child)) continue;
        seen.add(child);
        group.push(child);
        queue.push(child);
      }
      children.set(id,group);
    }
    queue.length = 0;
  }
  visit();
  for (const id of nodes.keys()) {
    if (seen.has(id)) continue;
    seen.add(id);
    children.get(root).push(id);
    queue.push(id);
    visit();
  }

  const chapters = children.get(root);
  const size = new Map();
  function weight(id) {
    const count = 1 + children.get(id).reduce((n,c)=>n+weight(c),0);
    size.set(id,count);
    return count;
  }
  weight(root);
  // Put the two largest groups on opposite sides of the wide desktop canvas.
  chapters.sort((a,b)=>chapterOrder.get(b)-chapterOrder.get(a));
  if (chapters.length>2) {
    const [second] = chapters.splice(1,1);
    chapters.splice(Math.floor((chapters.length+1)/2),0,second);
  }
  if (nodes.size>16) return packedLayout(nodes,children,size,root,w,h,traces);
  const positions = new Map();
  if (w<600 && chapters.length<=6 && chapters.length===nodes.size-1) {
    // Two rows leave room for readable chapter names on narrow screens.
    const columns=Math.max(1,Math.ceil(chapters.length/2));
    const scale=Math.min(.9,w/(columns*1.24*Math.max(180,...chapters.map(id=>nodes.get(id).width))));
    positions.set(root,{x:w/2,y:h/2,scale:Math.max(scale,.74)});
    chapters.forEach((id,i)=>{
      const count=i<columns ? columns : chapters.length-columns;
      const dx=(i%columns-(count-1)/2)*w/count;
      positions.set(id,{x:w/2+dx*.76,y:h/2+(i<columns?-1:1)*h*.19,scale});
    });
    return positions;
  }
  const height = Math.max(120,h-150);
  const scale = Math.min(1.08,w/(nodes.size>10 ? 1450 : 1060),height/570,Math.sqrt(w*height/(nodes.size*46000)));
  const place = (id,x,y)=>positions.set(id,{x,y,scale});
  place(root,w/2,h/2);
  const turn = 2*Math.PI;
  function surround(parent,angle,depth) {
    const group = children.get(parent);
    const center = positions.get(parent);
    const spread = Math.pow(.62,depth-1);
    group.forEach((id,i)=>{
      // Leave a gap on the inward side for the edge to the course.
      const direction = angle+turn*(i-(group.length-1)/2)/group.length;
      const radius = group.length>4 && Math.cos(direction)*Math.cos(angle)<0 ? .05 : .182;
      const x = center.x + Math.cos(direction)*w*radius*spread;
      const y = center.y + Math.sin(direction)*height*.36*spread;
      place(id,x,y);
      surround(id,direction,depth+1);
    });
  }
  chapters.forEach((id,i)=>{
    const angle = turn*i/chapters.length;
    const hasChildren = children.get(id).length>0;
    const rx = hasChildren ? .245 : .32;
    const ry = hasChildren ? .245 : .365;
    const balance = chapters.length===4 && i%2 && size.get(chapters[0])>size.get(chapters[2])+2 ? -.18 : 0;
    place(id,w/2+(Math.cos(angle)*rx+balance)*w,h/2+Math.sin(angle)*height*ry);
    surround(id,angle,1);
  });

  // Separate nearby cards while keeping the course fixed at the centre.
  const ids = [...positions.keys()];
  for (let pass=0; pass<32; pass++) {
    let moved = false;
    for (const [i,id] of ids.entries()) {
      const a = positions.get(id), node = nodes.get(id);
      const padX = (node.width/2+18)*scale, padY = (node.height/2+16)*scale;
      a.x = clamp(a.x,padX,w-padX);
      a.y = clamp(a.y,h/2-height/2+padY,h/2+height/2-padY);
      for (let j=0;j<i;j++) {
        const b = positions.get(ids[j]), other = nodes.get(ids[j]);
        const dx = a.x-b.x, dy = a.y-b.y;
        const gapX = padX+(other.width/2+43)*scale-Math.abs(dx);
        const gapY = padY+(other.height/2+46)*scale-Math.abs(dy);
        if (gapX<=.1 || gapY<=.1) continue;
        const axis = gapX<gapY ? "x" : "y";
        const delta = (axis==="x" ? gapX*(Math.sign(dx)||1) : gapY*(Math.sign(dy)||1));
        a[axis] += j ? delta/2 : delta;
        if (j) b[axis] -= delta/2;
        moved = true;
      }
    }
    if (!moved) break;
  }
  return positions;
}

export function createMap(nodes, traces, root, select, relations, toggleBranch) {
  const box = $("#map");
  graph.innerHTML = `<g id="world"><g id="edges"></g>${
    [...nodes.values()].map(n => nodeShape(n, root)).join("")
  }</g>`;
  const world = $("#world");
  const elements = new Map([...world.querySelectorAll(".node")].map(el => [el.dataset.id, el]));
  const toggles = new Map();
  // Sort by the full graph so folding a chapter does not swap sides.
  const chapterOrder = new Map([...nodes.keys()].map(id=>[id,0]));
  for (const {source,relation} of traces) {
    if (relation!=="contains") continue;
    chapterOrder.set(source,chapterOrder.get(source)+1);
    if (toggles.has(source)) continue;
    const el=elements.get(source);
    const toggle=document.createElementNS(graph.namespaceURI,"g");
    toggle.setAttribute("class","branch-toggle");
    toggle.setAttribute("role","button");
    toggle.setAttribute("tabindex","0");
    toggle.innerHTML='<title></title><circle r="14"/><path d="M-6 0H6"/><path class="vertical" d="M0 -6V6"/>';
    el.append(toggle);
    toggles.set(source,toggle);
  }
  let positions, w, h, active = root, edges = traces, route = null;
  let tx = 0, ty = 0, zoom = 1;
  let visible = nodes, linear = false, rings = null, layoutKey, labels = "auto";
  // Keep manual positions independent of pixel size, zoom and transient filters.
  const layouts = new Map();
  let storageKey, manual = new Map();
  function openLayout(scope) {
    storageKey = "discrete.positions.v1."+root+"."+scope;
    if (!layouts.has(storageKey)) {
      let saved = new Map();
      try {
        saved = new Map(JSON.parse(localStorage.getItem(storageKey) || "[]"));
      } catch { /* Storage can be disabled. Keep using the in-memory copy. */ }
      layouts.set(storageKey,saved);
    }
    manual = layouts.get(storageKey);
  }
  function saveLayout() {
    try {
      if (manual.size) localStorage.setItem(storageKey,JSON.stringify([...manual]));
      else localStorage.removeItem(storageKey);
    } catch {
      $("#arrange").title = "浏览器存储不可用，位置仅在本次浏览中保留";
    }
  }
  const transform = () => {
    world.setAttribute("transform", `translate(${tx} ${ty}) scale(${zoom})`);
    $("#percent").textContent = Math.round(zoom*100) + "%";
  };

  function drawLinks() {
    const pairCounts = new Map();
    $("#edges").innerHTML = edges.map(({source, target, relation}) => {
      const a = positions.get(source), b = positions.get(target);
      const s = Math.min(a.scale,b.scale);
      const key = source + ":" + target;
      const index = pairCounts.get(key) || 0;
      pairCounts.set(key, index+1);
      const dx = b.x - a.x, dy = b.y - a.y;
      const horizontal = Math.abs(dx) > (nodes.get(source).width + nodes.get(target).width)*s/2 + 48*s;
      const mid = midpoint(a,b);
      const offset = index*46*s;
      const bend = relation!=="contains" && Math.abs(dx)<1 && Math.abs(dy)>180*s ? 135*s*Math.sign(dy) : 0;
      const spoke = relation==="contains" && visible.size>16;
      const control = spoke ? `${a.x} ${a.y} ${b.x} ${b.y}` : horizontal
        ? `${mid.x+offset} ${a.y} ${mid.x+offset} ${b.y}`
        : `${a.x+bend} ${mid.y+offset} ${b.x+bend} ${mid.y+offset}`;
      const line = `M${a.x} ${a.y} C${control} ${b.x} ${b.y}`;
      // Keep direction markers outside the target, even after dragging.
      const at = t => t*t*(3-2*t);
      const along = (t, delta) => delta * .5*(t**3 + 1 - (1-t)**3) + 3*t*(1-t)*offset;
      const point = t => ({
        x:a.x+(horizontal && !spoke?along(t,dx):dx*at(t)+3*t*(1-t)*bend),
        y:a.y+(horizontal || spoke?dy*at(t):along(t,dy)),
      });
      let lo = 0, hi = 1;
      for (let i=0; i<10; i++) {
        const t = (lo+hi)/2;
        const p = point(t);
        if (Math.abs(p.x-b.x) < (nodes.get(target).width/2+7)*b.scale &&
            Math.abs(p.y-b.y) < (nodes.get(target).height/2+7)*b.scale) hi = t;
        else lo = t;
      }
      const end = point(lo), prev = point(lo-.01), label = point(.5);
      const angle = Math.atan2(end.y-prev.y, end.x-prev.x)*180/Math.PI;
      const onPath = route?.some((id,i) => id === source && route[i+1] === target);
      const title = [nodes.get(source).name, relations[relation], nodes.get(target).name].join(" → ");
      const state = onPath ? "lit" : route ? "dim" : [source,target].includes(active) ? "connected" : "";
      return `<g data-from="${source}" data-to="${target}" class="edge ${relation} ${state}">
        <title>${escapeHtml(title)}</title>
        <path d="${line}" fill="none" stroke="currentColor" class="line"/>
        <path d="M-7 -4 0 0 -7 4" transform="translate(${end.x} ${end.y}) rotate(${angle}) scale(${s})"
          stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        <g class="relation" transform="translate(${label.x} ${label.y}) scale(${s})">
          <rect x="-21" y="-11" width="42" height="22" rx="7"/>
          <text text-anchor="middle" fill="currentColor" y="4.5">${relations[relation]}</text>
        </g>
      </g>`;
    }).join("");
  }
  function emphasize(id) {
    for (const edge of world.querySelectorAll(".edge")) {
      const near = edge.dataset.from===id || edge.dataset.to===id;
      edge.classList.toggle("hot", near);
      edge.classList.toggle("faded", !!id && !near);
    }
  }
  elements.forEach((el,id) => {
    el.onpointerenter = () => emphasize(id);
    el.onpointerleave = () => emphasize(null);
    el.onfocus = () => emphasize(id);
    el.onblur = () => emphasize(null);
  });
  let endpoints = null;
  // Capture the *rendered* pose, including any in-flight transition. Convert
  // to the new camera's coordinates after layout so panning never causes a jump.
  const moving = new Set();
  function capture() {
    if (!positions || !box.clientWidth || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const snapshot=new Map();
    for (const [id,el] of elements) {
      if (el.style.display==="none") continue;
      const m=el.getCTM();
      snapshot.set(id,{x:m.e,y:m.f,scale:m.a,opacity:getComputedStyle(el).opacity});
    }
    return snapshot;
  }
  function transition(before,parents) {
    if (!before || !positions) return;
    function ancestor(id,points) {
      const queue=new Set([id]);
      for (const key of queue) {
        if (points.has(key)) return points.get(key);
        for (const parent of parents.get(key)||[]) queue.add(parent);
      }
      return points.get(root);
    }
    const timing={duration:430,easing:"cubic-bezier(.22,.78,.22,1)"};
    const pose=(p,k,opacity)=>({
      transform:`translate(${p.x}px,${p.y}px) scale(${p.scale*k})`,opacity,
    });
    for (const [id,el] of elements) {
      const entering=!before.has(id), leaving=!positions.has(id);
      if (entering && leaving) continue;
      const start=ancestor(id,before), end=ancestor(id,positions);
      if (!start || !end) continue;
      const localStart={x:(start.x-tx)/zoom,y:(start.y-ty)/zoom,scale:start.scale/zoom};
      el.style.display="";
      if (leaving) el.style.pointerEvents="none";
      const motion=el.animate([
        pose(localStart,entering ? .35 : 1,entering ? 0 : start.opacity),
        pose(end,leaving ? .35 : 1,leaving ? 0 : 1),
      ],timing);
      moving.add(motion);
      motion.onfinish=()=>{
        moving.delete(motion);
        if (leaving && !visible.has(id)) el.style.display="none";
      };
    }
    const links=$("#edges").animate([{opacity:0},{opacity:0,offset:.32},{opacity:1}],timing);
    moving.add(links);
    links.onfinish=()=>moving.delete(links);
  }
  function update(id, projection, path, mode, showEdges, pair=null) {
    for (const motion of moving) motion.cancel();
    moving.clear();
    endpoints = pair;
    active = id;
    ({visible, edges, rings, linear} = projection);
    route = path;
    labels = mode;
    graph.classList.toggle("no-relations",!showEdges);
    graph.classList.toggle("show-relations",showEdges);
    elements.forEach((el, key) => {
      el.style.pointerEvents="";
      const toggle=toggles.get(key);
      if (toggle) {
        const open=projection.branches?.get(key);
        toggle.style.display=open===undefined?"none":"";
        toggle.setAttribute("aria-expanded",String(!!open));
        const label=(open?"收起":"展开")+nodes.get(key).name;
        toggle.setAttribute("aria-label",label);
        toggle.querySelector("title").textContent=label;
      }
      el.style.display = visible.has(key) ? "" : "none";
      el.setAttribute("aria-pressed", key === active);
      el.classList.toggle("dim", !!path && !path.includes(key));
    });
    const key = JSON.stringify([linear,projection.scope,rings,[...visible.keys()]]);
    if (layoutKey !== key) {
      resetCamera();
      layoutKey = key;
      openLayout((linear ? "prerequisite." : "")+(rings ? "local."+id : projection.scope));
      refreshLayout();
    } else if (positions) {
      drawLinks();
      captions();
    }
  }
  function captions() {
    for (const [id,n] of visible) {
      const el = elements.get(id);
      const toggle=toggles.get(id);
      if (toggle) {
        const factor=clamp(1/(positions.get(id).scale*zoom),.85,2.1);
        toggle.setAttribute("transform",`translate(${n.width/2} ${-n.height/2}) scale(${factor})`);
      }
      const hide = id!==active && (labels==="current" ||
        (labels==="auto" && positions.get(id).scale*zoom<.16 && !route?.includes(id)));
      const size = id===root ? 31 : 26;
      el.querySelector(".shape > text").style.display = hide ? "none" : "";
      const x = hide ? -size/2 : -(n.label.length*n.font+size+11)/2;
      el.querySelector(".symbol").setAttribute("transform", "translate("+x+" "+(-size/2)+")");
    }
  }
  function position(id) {
    const {x,y,scale} = positions.get(id);
    elements.get(id).setAttribute("transform", `translate(${x} ${y}) scale(${scale})`);
  }
  // ResizeObserver runs after the sidebar changes width. Reframe a selection
  // from its new bounds, or preserve the viewport around a manually chosen point.
  let animation, framed = null, manualView = false;
  function refreshLayout() {
    if (!box.clientWidth || !box.clientHeight) {
      positions = null;
      return;
    }
    let anchor;
    if (manualView && positions?.size) {
      const center = {x:(w/2-tx)/zoom,y:(h/2-ty)/zoom};
      const closest = [...positions.keys()].reduce((a,b)=>
        distance(positions.get(a),center)<distance(positions.get(b),center)?a:b);
      const p=positions.get(closest);
      anchor={id:closest,x:center.x-p.x,y:center.y-p.y};
    }
    w = box.clientWidth;
    h = box.clientHeight;

    if (!visible.size) {
      positions = null;
      $("#edges").replaceChildren();
      return;
    }
    const hierarchy = traces.filter(e=>visible.has(e.source) && visible.has(e.target));
    positions = linear ? prerequisiteLayout(visible,edges,w,h) : rings ? radial(rings,w,h) : layout(visible,hierarchy,visible.has(root)?root:visible.keys().next().value,w,h,chapterOrder);
    // Expand the world without scaling the cards or overwriting dragged positions.
    const spacing = linear ? 1 : rings ? 1.18 : visible.size>16 ? 1.55 : 1.24;
    for (const [id,point] of positions) {
      point.x=w/2+(point.x-w/2)*spacing;
      point.y=h/2+(point.y-h/2)*spacing;
      const saved = manual.get(id);
      if (Number.isFinite(saved?.x) && Number.isFinite(saved?.y)) {
        point.x = saved.x*w;
        point.y = saved.y*h;
      }
      position(id);
    }
    drawLinks();
    if (framed) return frame(framed.ids,framed.limit,false,framed.includeRoute);
    if (anchor && positions.has(anchor.id)) {
      const p = positions.get(anchor.id);
      tx=w/2-(p.x+anchor.x)*zoom;
      ty=h/2-(p.y+anchor.y)*zoom;
    } else if (!manualView) return fit();
    captions();
    transform();
  }
  function resetCamera() {
    framed = null;
    manualView = false;
    cancelAnimationFrame(animation);
    tx = ty = 0;
    zoom = 1;
    transform();
  }
  function frame(ids,limit,animate,includeRoute=false) {
    cancelAnimationFrame(animation);
    framed = {ids:[...ids],limit,includeRoute};
    manualView = false;
    let left=Infinity,right=-Infinity,top=Infinity,bottom=-Infinity;
    for (const id of framed.ids) {
      const p=positions.get(id), n=nodes.get(id);
      const rx=(n.width/2+14)*p.scale, ry=(n.height/2+14)*p.scale;
      left=Math.min(left,p.x-rx);
      right=Math.max(right,p.x+rx);
      top=Math.min(top,p.y-ry);
      bottom=Math.max(bottom,p.y+ry);
    }
    // A curved path can extend beyond the endpoints, especially after dragging.
    if (includeRoute) {
      for (const line of world.querySelectorAll(".edge.lit .line")) {
        const bounds = line.getBBox();
        left=Math.min(left,bounds.x-12);
        right=Math.max(right,bounds.x+bounds.width+12);
        top=Math.min(top,bounds.y-12);
        bottom=Math.max(bottom,bounds.y+bounds.height+12);
      }
    }
    const bottomSpace=w<=520 ? 145 : w<=850 ? 110 : 89;
    const z=Math.max(.01,Math.min(limit,(w-68)/(right-left),(h-89-bottomSpace)/(bottom-top)));
    const x=(w-z*(left+right))/2, y=(h+89-bottomSpace-z*(top+bottom))/2;
    const start=performance.now(), x0=tx, y0=ty, z0=zoom;
    const duration=animate && !matchMedia("(prefers-reduced-motion: reduce)").matches ? 320 : 0;
    function step(now) {
      const t=duration ? 1-(1-clamp((now-start)/duration,0,1))**3 : 1;
      tx=x0+(x-x0)*t;
      ty=y0+(y-y0)*t;
      zoom=z0+(z-z0)*t;
      transform();
      if (t<1) animation=requestAnimationFrame(step);
      else if (positions) captions();
    }
    step(start);
  }
  function fit() {
    if (positions) frame(positions.keys(),2,false);
  }
  function ensureLayout() {
    if (!box.clientWidth || !visible.size) return false;
    if (!positions || w!==box.clientWidth || h!==box.clientHeight) refreshLayout();
    return !!positions;
  }
  function focusPath(animate=true) {
    if (!ensureLayout()) return;
    const ids=[...new Set(route?.length ? route : endpoints)].filter(id=>positions.has(id));
    if (!ids.length) return fit();
    const largest=Math.max(...ids.map(id=>positions.get(id).scale));
    frame(ids,clamp(1.4/largest,1.5,6),animate,!!route?.length);
  }
  function focus(id,animate=true,single=false) {
    if (!ensureLayout()) return;
    if ((!single && id===root) || !positions.has(id)) return fit();
    const children=linear || single ? [] : traces.filter(e=>e.relation==="contains" && e.source===id && visible.has(e.target))
      .map(e=>e.target);
    const cap=linear ? 1.65 : clamp(1.35/positions.get(id).scale,1.6,6);
    frame([id,...children],cap,animate);
  }
  function overview() {
    if (!ensureLayout()) return;
    if (endpoints) focusPath(false);
    else fit();
  }
  function zoomAt(factor, origin = {x:w/2, y:h/2}, end = origin) {
    cancelAnimationFrame(animation);
    framed=null;
    manualView=true;
    const next = clamp(zoom * factor, .05, 10);
    tx = end.x - (origin.x-tx)*next/zoom;
    ty = end.y - (origin.y-ty)*next/zoom;
    zoom = next;
    if (positions) captions();
    transform();
  }
  function local(event) {
    const rect = graph.getBoundingClientRect();
    return {x:event.clientX-rect.left, y:event.clientY-rect.top};
  }
  const pointers = new Map();
  let drag;
  graph.addEventListener("pointerdown", event => {
    if (event.button !== 0) return;
    cancelAnimationFrame(animation);
    graph.setPointerCapture(event.pointerId);
    const start = local(event);
    pointers.set(event.pointerId, start);
    const id = event.target.closest(".node")?.dataset.id;
    drag = {id, start, toggle:!!event.target.closest(".branch-toggle"), moved:pointers.size > 1};
    if (drag.moved) drag.id = null;
  });
  graph.addEventListener("pointermove", event => {
    if (!pointers.has(event.pointerId)) return;
    const now = local(event), old = pointers.get(event.pointerId);
    if (!drag.moved && distance(now, drag.start) < 4) return;
    drag.moved = true;
    framed=null;
    manualView=true;
    const other = [...pointers.entries()].find(([id]) => id !== event.pointerId)?.[1];
    if (other) {
      zoomAt(distance(now, other)/Math.max(distance(old, other),1), midpoint(old,other), midpoint(now,other));
    } else if (drag.id && positions?.has(drag.id)) {
      const point = positions.get(drag.id);
      point.x += (now.x-old.x)/zoom;
      point.y += (now.y-old.y)/zoom;
      manual.set(drag.id,{x:point.x/w,y:point.y/h});
      position(drag.id);
      drawLinks();
    } else {
      tx += now.x-old.x;
      ty += now.y-old.y;
      transform();
    }
    pointers.set(event.pointerId, now);
  });
  graph.onpointerup = graph.onpointercancel = event => {
    if (!pointers.delete(event.pointerId)) return;
    if (drag.id && !drag.moved && event.type==="pointerup") (drag.toggle ? toggleBranch : select)(drag.id);
    else if (!pointers.size && drag.moved && manual.size) saveLayout();
  };
  graph.onkeydown = event => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      const id=event.target.closest(".node").dataset.id;
      if (event.target.closest(".branch-toggle")) toggleBranch(id);
      else select(id);
    }
  };
  graph.addEventListener("wheel", event => {
    event.preventDefault();
    zoomAt(Math.exp(-event.deltaY*.0016), local(event));
  }, {passive:false});
  $("#fit").onclick = fit;
  $("#percent").onclick = () => { resetCamera(); if (positions) captions(); };
  $("#arrange").onclick = () => {
    for (const id of visible.keys()) manual.delete(id);
    saveLayout();
    resetCamera();
    refreshLayout();
    overview();
  };
  $("#plus").onclick = () => zoomAt(1.2);
  $("#minus").onclick = () => zoomAt(1/1.2);
  new ResizeObserver(refreshLayout).observe(box);
  return {update, focus, focusPath, overview, capture, transition};
}
