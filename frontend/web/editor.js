const $ = selector => document.querySelector(selector);
// Keep existing local edits accessible in the default JSON viewer.
const draftKey = source => source==="neo4j" ? "discrete.draft.v1.neo4j" : "discrete.draft.v1";

export function loadDraft(source) {
  try { return JSON.parse(localStorage.getItem(draftKey(source))); }
  catch { return null; }
}

export function bindEditor(data,root,source,isDraft,validate) {
  const key = draftKey(source);
  const dialog = $("#editor"), form = $("#edit-fields"), action = $("#action");
  const error = $("#edit-error");
  const chapters = data.anchors.filter(n=>n.type==="teleport");
  $("#parent").replaceChildren(...chapters.map(n=>new Option(n.name,n.id)));
  $("#restore").hidden = !isDraft;
  $("#restore").onclick = () => {
    if (!confirm("清除全部本地修改并重新读取正式图谱？")) return;
    localStorage.removeItem(key);
    location.reload();
  };
  let selected;
  function populate() {
    const n = action.value==="edit" ? selected : null;
    $("#identifier").readOnly = !!n;
    $("#identifier").value = n?.id || "";
    $("#title").value = n?.name || "";
    $("#reference").value = n?.metadata?.source_ref || "";
    $("#markdown").value = n?.content || "";
    $("#remove").hidden = !n;
    const incoming = data.traces.filter(e=>e.target===selected.id);
    $("#parent").value = selected.type==="teleport" ? selected.id :
      incoming.find(e=>e.relation==="contains")?.source || chapters[0]?.id;
    const group = $("#prereqs");
    group.replaceChildren(group.querySelector("legend"));
    for (const other of data.anchors) {
      if (other.type!=="content" || other.id===n?.id) continue;
      const label = document.createElement("label");
      label.className = "inline";
      const box = document.createElement("input");
      box.type = "checkbox";
      box.value = other.id;
      box.checked = !!n && incoming.some(e=>e.relation==="prerequisite" && e.source===other.id);
      label.append(box,other.name);
      group.append(label);
    }
    group.hidden = group.children.length===1;
    error.textContent = "";
  }
  action.onchange = populate;
  async function save(snapshot,id) {
    try {
      form.inert = true;
      await validate(snapshot);
      localStorage.setItem(key,JSON.stringify(snapshot));
      history.replaceState(null,"","#"+id);
      location.reload();
    } catch (err) {
      error.textContent = err.message;
      form.inert = false;
    }
  }
  $("#remove").onclick = ()=>{
    if (!confirm("从本地草稿删除“"+selected.name+"”及其所有关系？")) return;
    save({schema_version:"0.3",anchors:data.anchors.filter(n=>n.id!==selected.id),
      traces:data.traces.filter(e=>e.source!==selected.id && e.target!==selected.id)},root);
  };
  form.onsubmit = event=>{
    event.preventDefault();
    const id = $("#identifier").value.trim();
    if (!/^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)+$/.test(id)) {
      error.textContent = "编号请使用模块名.知识点名，每段以英文字母开头，可含数字和下划线。";
      return;
    }
    const snapshot = structuredClone({...data,schema_version:"0.3"});
    const editing = action.value==="edit";
    const node = editing ? snapshot.anchors.find(n=>n.id===id) : {id,type:"content"};
    if (!editing) snapshot.anchors.push(node);
    node.name = $("#title").value.trim();
    node.content = $("#markdown").value;
    node.metadata = {...node.metadata,source_ref:$("#reference").value.trim()};
    const wanted = new Set([...form.querySelectorAll("input:checked")].map(box=>box.value));
    const parent = $("#parent").value;
    const previous = snapshot.traces.find(e=>e.target===id && e.relation==="contains");
    snapshot.traces = snapshot.traces.filter(e=>{
      if (e.target!==id) return true;
      if (e.relation==="prerequisite") return wanted.delete(e.source);
      return e!==previous || previous.source===parent;
    });
    if (!snapshot.traces.some(e=>e.source===parent && e.target===id && e.relation==="contains"))
      snapshot.traces.push({source:parent,target:id,relation:"contains"});
    for (const source of wanted) snapshot.traces.push({source,target:id,relation:"prerequisite"});
    save(snapshot,id);
  };
  return n=>{
    selected=n;
    $("#node-data").open=false;
    $("#node-data pre").textContent=JSON.stringify({id:n.id,metadata:n.metadata || {}},null,2);
    action.options[1].disabled=n.type!=="content" || n.id===root;
    action.value=action.options[1].disabled ? "new" : "edit";
    populate();
    dialog.showModal();
  };
}
