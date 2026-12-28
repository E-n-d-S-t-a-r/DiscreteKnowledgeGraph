import {icon,escapeHtml as esc} from "./icons.js";
import {appearance,levels} from "./art.js";
import {createMap, projection} from "./graph.js";
import {bindEditor, loadDraft} from "./editor.js";

const $ = s => document.querySelector(s);
const relations = {"":"全部关系",contains:"包含",prerequisite:"前置",related:"关联"};
const compact = matchMedia("(max-width: 820px)");
const button = (id, shape, title) => `<button class="icon" id="${id}" title="${title}" aria-label="${title}">${icon(shape)}</button>`;
document.querySelectorAll("[data-icon]").forEach(el=>el.outerHTML = icon(el.dataset.icon));

let draft;
async function api(url, params={}, snapshot=draft) {
  const options = snapshot ? {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(snapshot)} : {};
  const response = await fetch("/api/"+url+"?"+new URLSearchParams(params),options);
  const data = await response.json();
  if (!response.ok) throw Error(data.error);
  return data;
}

let nodes, traces, root, current, map, page="graph", relation="", list=false;
const history = [];
const saved = new Set();
const savedKey = "discrete.saved";
let source, target, request = 0;
const showPanel = () => document.body.classList.remove("closed");
const hidePanel = () => document.body.classList.add("closed");

function setPage(next) {
  page = next;
  request++;
  document.querySelectorAll("nav button").forEach(el=>el.setAttribute("aria-pressed",el.dataset.page===page));
  showPanel();
  draw();
  if (page==="graph") details();
  else if (page==="saved") favorites();
  else paths();
}

function heading(title,shape) {
  $("#panel-head").innerHTML = `${icon(shape)}<b>${title}</b>${button("hide","panel","收起面板")}`;
  $("#hide").onclick = hidePanel;
  $("#panel-foot").innerHTML = "";
  $("#panel").scrollTop = 0;
}

function favorites() {
  heading("我的收藏","bookmark");
  $("#panel").innerHTML = [...saved].map(id=>row(id)).join("") ||
    '<p class="empty">暂无收藏。在节点详情中点击书签，即可将它保存在这台设备上。</p>';
}

function favoriteButton() {
  const el = $("#save");
  el.title = saved.has(current) ? "取消收藏" : "收藏节点";
  el.setAttribute("aria-label",el.title);
  el.setAttribute("aria-pressed",saved.has(current));
  el.onclick = () => {
    if (saved.has(current)) saved.delete(current);
    else saved.add(current);
    try { localStorage.setItem(savedKey,JSON.stringify([...saved])); }
    catch { el.title = "当前浏览器限制存储，收藏仅在本次浏览中有效"; }
    favoriteButton();
  };
}

function paths() {
  heading("路径探索","route");
  const options = value => [...nodes.values()].map(n =>
    `<option value="${n.id}" ${n.id===value?"selected":""}>${esc(n.name)} · ${n.id}</option>`).join("");
  $("#panel").innerHTML = `<div class="fields">
    <label>起点<select id="from">${options(source)}</select></label>
    ${button("swap","swap","交换起点和终点")}
    <label>终点<select id="to">${options(target)}</select></label>
    <label>关系<select id="kind">${Object.entries(relations).map(([k,v])=>
      `<option value="${k}" ${relation===k?"selected":""}>${v}</option>`).join("")}</select></label>
    <button class="primary" id="find">${icon("route")}查找最短路径</button></div>
    <div id="path-result" aria-live="polite"></div>`;
  $("#swap").onclick = () => {
    [source,target]=[target,source];
    paths();
  };
  $("#kind").onchange = event => filter(event.target.value);
  $("#from").onchange = $("#to").onchange = () => {
    source = $("#from").value;
    target = $("#to").value;
    request++;
    $("#path-result").replaceChildren();
    view(false);
    draw();
    map.focusPath();
  };
  $("#find").onclick = async () => {
    const version = ++request;
    view(false);
    draw();
    const result = $("#path-result");
    result.textContent = "正在查询…";
    try {
      const {path} = await api("path",{source,target,relation});
      if (version!==request) return;
      if (path?.some(id=>!nodes.has(id))) throw Error("数据已变更，请刷新页面");
      draw(path);
      map.focusPath();
      result.innerHTML = path ? `<h3>最短路径<small>${path.length-1} 次跳转</small><button id="locate-path" title="定位整条路径" aria-label="定位整条路径">${icon("fit",17)}定位</button></h3>
        ${path.map((id,i)=>`<div class="station">${row(id,"第 "+(i+1)+" 站")}
          <button type="button" class="icon" data-station="${id}" title="放大此站" aria-label="放大第 ${i+1} 站">${icon("search",16)}</button>
        </div>`).join("")}` :
        '<p class="empty">当前关系下没有从起点通往终点的有向路径。请尝试交换起终点或更改关系。</p>';
      if (path) {
        $("#locate-path").onclick=()=>{view(false);map.focusPath();};
        for (const el of result.querySelectorAll("[data-station]")) {
          el.onclick=()=>{view(false);map.focus(el.dataset.station,true,true);};
        }
      }
    } catch(error) { if (version===request) result.textContent=error.message; }
  };
  $("#find").click();
}

async function article(n) {
  const container = $("#body");
  try {
    const {renderMarkdown} = await import("./markdown.min.js");
    container.innerHTML = `<article>${renderMarkdown(n.content)}</article><section></section>`;
    const {prerequisites,order} = await api("study",{id:n.id});
    container.querySelector("section").innerHTML = `<h3>前置知识</h3>
      ${prerequisites.map(id=>row(id)).join("") || "暂未记录前置知识"}
      <h3>学习顺序</h3>${order.map((id,i)=>row(id,"第 "+(i+1)+" 步")).join("")}`;
  } catch(error) { container.append("加载失败，"+error.message); }
}
const filtered = () => traces.filter(edge=>!relation || edge.relation===relation);
// Derive navigation from every module. Only containment controls visibility.
const children = new Map(), parents = new Map(), folded = new Set(), leavesHidden = new Set();
function buildHierarchy() {
  for (const {source,target,relation} of traces) {
    if (relation!=="contains") continue;
    if (!children.has(source)) children.set(source,[]);
    if (!parents.has(target)) parents.set(target,[]);
    children.get(source).push(target);
    parents.get(target).push(source);
  }
  for (const id of children.keys()) if (id!==root) folded.add(id);
}
function reachable() {
  // Shared descendants remain visible while at least one parent is open.
  const seen = new Set([...nodes.keys()].filter(id=>!parents.has(id)));
  for (const id of seen) {
    if (folded.has(id)) continue;
    for (const child of children.get(id) || []) {
      if (leavesHidden.has(id) && nodes.get(child).type==="content") continue;
      seen.add(child);
    }
  }
  return seen;
}
function reveal(id) {
  const seen = reachable();
  while (!seen.has(id) && parents.has(id)) {
    const group = parents.get(id);
    id = group.find(parent=>seen.has(parent)) || group[0];
    folded.delete(id);
    leavesHidden.delete(id);
  }
}
const closed = id=>folded.has(id) || leavesHidden.has(id);
function changeBranches(action,id=root) {
  const previous = map.capture();
  if (action==="toggle") {
    if (closed(id)) {
      folded.delete(id);
      leavesHidden.delete(id);
    } else folded.add(id);
  } else {
    folded.clear();
    leavesHidden.clear();
    for (const [key,group] of children) {
      if (action==="close-all") folded.add(key);
      if (action==="hide-leaves" && group.some(child=>nodes.get(child).type==="content"))
        leavesHidden.add(key);
    }
  }
  $("#scope").value="global";
  if (relation==="prerequisite") setRelation("");
  const visible = reachable();
  if (!visible.has(current)) {
    history.push(current);
    current=visible.has(id)?id:root;
  }
  draw();
  if (page==="graph") details();
  map.transition(previous,parents);
}
let displayed, route = null;
function draw(path=null) {
  route = path;
  const scope = page==="path" ? "global" : $("#scope").value;
  const focus = page==="path" ? source : current;
  const tree = page!=="path" && scope==="global" && relation!=="prerequisite";
  const seen = tree ? reachable() : null;
  const subset = tree ? new Map([...nodes].filter(([key])=>seen.has(key))) : nodes;
  const links = filtered().filter(e=>!tree || e.relation!=="contains" ||
    (!folded.has(e.source) && !(leavesHidden.has(e.source) && nodes.get(e.target).type==="content")));
  displayed = projection(subset,links,focus,scope,Number($("#depth").value),relation==="prerequisite");
  displayed.branches = tree ? new Map([...children.keys()].map(key=>[key,!closed(key)])) : null;
  $("#branches").hidden = page==="path" || list;
  // Endpoints must remain locatable even when a prerequisite query has no path.
  const pair = page==="path" ? [source,target] : null;
  if (pair) for (const id of pair) displayed.visible.set(id,nodes.get(id));
  $("#settings span").textContent = {global:"全局",category:"结构",local:$("#depth").value+" 跳"}[scope];
  $("#counts").innerHTML = icon("node",17)+" "+displayed.visible.size+" 个节点 <span></span> "+icon("link",17)+" "+displayed.edges.length+" 条关系";
  $("#notice").hidden = displayed.visible.size>0;
  $("#notice").textContent = displayed.linear ? "当前范围没有前置关系，请切换到全局图谱或选择其他知识点。" : "暂无课程或章节等导航节点";
  map.update(focus,displayed,path,$("#labels").value,$("#edge-labels").checked,pair);
  if (list) view(true);
}

function bindPreferences() {
  const dialog = $("#preferences");
  $("#settings").onclick = () => {
    preferred=scope.value;
    $("#scope").disabled = page==="path";
    $("#radius").hidden = page==="path" || $("#scope").value!=="local";
    $("#scope").options[0].textContent = page==="path" ? "路径探索期间显示全图" : "全局知识图谱";
    if (page==="path") $("#scope").value="global";
    dialog.showModal();
  };
  $("#done").onclick = ()=>dialog.close();
  const scope = $("#scope");
  let preferred = scope.value;
  dialog.onclose = ()=>{scope.value=preferred;};
  dialog.oninput = event => {
    if (page!=="path") preferred=scope.value;
    $("#radius").hidden = scope.value!=="local";
    const fixed = $("#fixed").checked;
    const height = $("#height").value+"px";
    $("#height").hidden = !fixed;
    $("#pixels").textContent = fixed ? height : "自适应";
    document.body.classList.toggle("fixed-height",fixed);
    document.body.style.setProperty("--canvas-height",height);
    if (scope.value==="global") reveal(current);
    draw(route);
    if (["scope","depth"].includes(event.target.id)) map.overview();
  };
}

function row(id, note="") {
  const n = nodes.get(id);
  return `<button class="row" data-go="${id}">
    <span class="tile" data-level="${n.level}" title="${n.typeName}">${icon(n.symbol,21)}</span><b>${esc(n.name)}</b>
    <small>${esc(note)}</small>${icon("right",16)}</button>`;
}

function sourceInfo(metadata) {
  const ref = metadata?.source_ref;
  if (typeof ref !== "string" || !ref.trim()) return "";
  // Split textbook citations only. Keep free-form sources such as 课程大纲 intact.
  const match = ref.trim().match(/^(.+?》(?:第\s*\d+\s*版)?)[，,]\s*(第.+)$/);
  const title = match ? match[1].replace(/第(\d+)版$/, "第 $1 版") : ref.trim();
  const location = match?.[2].replace(/[，,]\s*/g, " · ")
    .replace(/第([\d.、–—-]+)(章|节|页)/g, "第 $1 $2");
  return `<section class="source" aria-label="知识来源">
    <h3>${icon("book",16)}知识来源</h3>
    <div>${esc(title)}</div>
    ${location ? `<div class="citation">${esc(location)}</div>` : ""}
  </section>`;
}

function details() {
  const n = nodes.get(current);
  const out = filtered().filter(e=>e.source===current);
  const parent = traces.find(e=>e.target===current && e.relation==="contains");
  $("#panel-head").innerHTML = `${history.length ? button("back","back","返回上一节点") : icon("node")}<b>节点详情</b>
    <button id="manage">${draft?"本地草稿":"管理"}</button>
    ${button("save","bookmark","收藏节点")}${button("hide","panel","收起面板")}`;
  $("#panel").innerHTML = `
    <div class="title">
      <span class="tag" data-level="${n.level}">${n.typeName}${current===root?"入口":""}</span>
      <h1>${esc(n.name)}</h1>
    </div>
    ${current===root?'<p class="intro">离散数学研究离散对象的结构及其关系，是计算机科学的重要数学基础。</p>':""}
    <div id="body"></div>
    ${out.length ? `<h3>${current===root?"课程章节":out.every(e=>e.relation==="contains")?"下级节点":"相邻节点"}<small>${out.length}</small></h3>
      ${out.map(e=>row(e.target,e.relation==="contains"?"":relations[e.relation])).join("")}`:""}
    ${parent?`<h3>所属节点</h3>${row(parent.source)}`:""}
    ${!out.length && !n.content ? '<p class="empty">当前筛选下暂无下级或关联节点。</p>' : ""}
    ${sourceInfo(n.metadata)}`;
  $("#panel-foot").innerHTML = `<button class="primary" id="explore">${icon("route")}从这里查找路径</button>`;
  $("#panel").scrollTop = 0;
  favoriteButton();
  $("#hide").onclick = hidePanel;
  if (current!==root) {
    const focus = document.createElement("button");
    focus.id="focus";
    focus.innerHTML=icon("fit",16)+" 放大查看";
    focus.onclick=()=>select(current,false);
    $("#panel .title").append(focus);
  }
  $("#explore").onclick = startPaths;
  if (children.has(current)) {
    const toggle = document.createElement("button");
    toggle.id="toggle-branch";
    toggle.setAttribute("aria-expanded",String(!closed(current)));
    toggle.innerHTML=closed(current)?icon("plus",15)+"展开下级":icon("minus",15)+"收起下级";
    toggle.onclick=()=>{reveal(current);changeBranches("toggle",current);};
    $("#panel .title").append(toggle);
  }
  $("#manage").onclick = () => editor(n);
  if ($("#back")) $("#back").onclick = () => select(history.pop(),false);
  if (n.content) article(n);
}

function startPaths() {
  source = current;
  target = [...nodes.values()].find(n=>n.type==="content" && n.id!==source)?.id ||
    traces.find(e=>e.source===source)?.target || root;
  view(false);
  setPage("path");
}

function setRelation(kind) {
  relation = kind;
  $("#filter span").textContent=relations[kind];
  $("#options").hidden=true;
  $("#filter").setAttribute("aria-expanded",false);
  document.querySelectorAll("#options button").forEach(el =>
    el.setAttribute("aria-pressed",el.dataset.kind===kind));
}
function filter(kind) {
  setRelation(kind);
  draw();
  if (page==="path") paths();
  else if (!list) map.overview();
  if (page==="graph") details();
}

function view(isList) {
  list = isList;
  $("#map").hidden = list;
  $("#list").hidden = !list;
  $(".zoom").hidden = list;
  $("#branches").hidden = list || page==="path";
  $("#show-map").setAttribute("aria-pressed", !list);
  $("#show-list").setAttribute("aria-pressed", list);
  if (!list) return;
  $("#list").innerHTML = `<h2>当前范围的节点</h2><div class="cards">${[...displayed.visible.values()].map(n=>row(n.id,n.typeName)).join("")}</div>
    <h2>关系明细</h2>${displayed.edges.map(e=>
    `<div class="trace"><button data-go="${e.source}">${esc(nodes.get(e.source).name)}</button>
    <span>${relations[e.relation]} →</span><button data-go="${e.target}">${esc(nodes.get(e.target).name)}</button>
    ${Object.keys(e.metadata || {}).length?`<pre>${esc(JSON.stringify(e.metadata))}</pre>`:""}</div>`).join("") ||
    '<p class="empty">没有符合筛选条件的关系。</p>'}`;
}

function bindControls() {
  bindPreferences();
  for (const button of $("#branches").children) button.onclick=()=>changeBranches(button.id);
  $("#show-map").onclick = () => {
    if (!list) return;
    view(false);
    if (page==="path") map.focusPath();
    else map.focus(current);
  };
  $("#show-list").onclick = () => view(true);
  $("#reopen").onclick = showPanel;
  $("#options").innerHTML = Object.entries(relations).map(([kind,label]) =>
    `<button data-kind="${kind}">${label}${icon("check",16)}</button>`).join("");
  document.querySelectorAll("#options button").forEach(el=>el.onclick=()=>filter(el.dataset.kind));
  function toggleFilter(open) {
    $("#options").hidden=!open;
    $("#filter").setAttribute("aria-expanded",open);
  }
  $("#filter").onclick = () => toggleFilter($("#options").hidden);
  document.querySelectorAll("nav button").forEach(el=>el.onclick=()=>{
    if (el.dataset.page==="path") startPaths();
    else if (el.dataset.page==="graph") select(current,false);
    else setPage(el.dataset.page);
  });
  $(".brand").onclick = e => {
    e.preventDefault();
    window.history.replaceState(null,"",location.pathname+location.search);
    history.length = 0;
    view(false);
    setRelation("");
    $("#scope").value="global";
    select(root,false);
    if (compact.matches) hidePanel();
  };
  $("#expand").onclick = async () => {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if (document.fullscreenEnabled) await document.documentElement.requestFullscreen();
    else document.body.classList.toggle("wide");
    fullscreenIcon();
  };
  function fullscreenIcon() {
    const expanded = document.fullscreenElement || document.body.classList.contains("wide");
    $("#expand").innerHTML = icon(expanded?"shrink":"expand");
    $("#expand").title = expanded?"退出全屏":"全屏浏览";
    $("#expand").setAttribute("aria-label",$("#expand").title);
  }
  document.onfullscreenchange = fullscreenIcon;
  const search = $("#search"), input = $("#search input");
  input.oninput = () => {
    const query = input.value.trim().toLowerCase();
    const rank = n => {
      const name=n.name.toLowerCase(), id=n.id.toLowerCase();
      if (name===query || id===query) return 0;
      if (name.startsWith(query)) return 1;
      return name.includes(query) || id.includes(query) ? 2 : 3;
    };
    $("#results").innerHTML = [...nodes.values()].filter(n =>
      [n.name,n.id,n.content || ""].some(field=>field.toLowerCase().includes(query)))
      .sort((a,b)=>rank(a)-rank(b)).map(n=>row(n.id,n.typeName)).join("") || '<p class="empty">未找到匹配的节点。</p>';
  };
  $("#open-search").onclick = () => {
    input.value = "";
    input.oninput();
    search.showModal();
    input.focus();
  };
  input.onkeydown = e => {
    if (e.key==="Enter" || e.key==="ArrowDown") {
      e.preventDefault();
      if (e.key==="Enter") $("#results button")?.click();
      else $("#results button")?.focus();
    }
  };
  $("#guide").onclick=()=>$("#help").showModal();
  document.addEventListener("keydown",e=>{
    if (document.querySelector("dialog[open]")) return;
    if (e.key==="/") {e.preventDefault();$("#open-search").click();}
    if (e.key==="Escape") {
      toggleFilter(false);
      if (compact.matches) hidePanel();
    }
  });
  document.addEventListener("click", e=>{
    if (!e.target.closest(".filter")) toggleFilter(false);
    const dest = e.target.closest("[data-go]");
    if (dest) {
      if (search.open) search.close();
      select(dest.dataset.go);
    }
  });
  compact.addEventListener("change",()=>document.body.classList.toggle("closed",compact.matches));
}

function select(id,remember=true) {
  reveal(id);
  if (location.hash) window.history.replaceState(null,"",location.pathname+location.search);
  if ($("#scope").value==="category" && nodes.get(id).type==="content") $("#scope").value="global";
  if (remember && current!==id) history.push(current);
  current = id;
  if (list) view(false);
  if (relation==="prerequisite" && !traces.some(e=>e.relation===relation && (e.source===id || e.target===id))) {
    setRelation("");
  }
  setPage("graph");
  map.focus(id);
}
let editor;
async function init() {
  // Ask the running server first. A saved JSON draft must not hide Neo4j.
  const {data_source:sourceName, ...official} = await api("graph",{},null);
  const label = {json:"JSON", neo4j:"Neo4j"}[sourceName];
  draft = label ? loadDraft(sourceName) : null;
  $("#data-source").textContent = label ? label + (draft ? " 草稿" : "") : "旧服务";
  $("#data-source").title = label ? "当前数据源：" + label + (draft ? " 的浏览器本地草稿" : "")
    : "当前服务未标明数据源，请重启 python -m frontend";
  const data = draft ? await api("graph") : official;
  if (!data.anchors.length) throw Error("暂无知识节点");
  traces = data.traces;
  root = data.anchors.find(n=>n.id==="course.LiSanShuXue")?.id || data.anchors[0].id;
  // Derive levels before filtering so a section keeps its colour in every view.
  const chapters = new Set(traces.filter(e=>e.source===root && e.relation==="contains").map(e=>e.target));
  nodes = new Map(data.anchors.map(n=>[n.id, {...n,...appearance(n,root,chapters)}]));
  $("#legend").innerHTML = Object.entries(levels).map(([key,name])=>
    `<span data-level="${key}">${name}</span>`).join("");
  buildHierarchy();
  map = createMap(nodes,traces,root,select,relations,id=>changeBranches("toggle",id));
  $("#notice").hidden = true;
  current = nodes.has(location.hash.slice(1)) ? location.hash.slice(1) : root;
  reveal(current);
  if (current!==root) folded.delete(current);
  editor = bindEditor(data,root,sourceName,!!draft, snapshot=>api("graph",{},snapshot));
  try {
    for (const id of JSON.parse(localStorage.getItem(savedKey) || "[]")) {
      if (nodes.has(id)) saved.add(id);
    }
  } catch { /* Storage may be disabled. Keep bookmarks for this session. */ }
  bindControls();
  filter("");
  if (current!==root) map.focus(current,false);
  document.body.classList.toggle("closed",compact.matches);
}
init().catch(error => {$("#notice").hidden=false;$("#notice").textContent=error.message; console.error(error)});
