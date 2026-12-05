/*
 * SleepyDocs web app.
 *
 * A dependency-free single-page app. Routes live in the URL hash:
 *   #/            welcome screen
 *   #/doc/<path>  a document (path relative to the library root)
 *
 * The server renders every document (see sleepydocs/render.py); this file only
 * builds the file tree, searches it, and places the rendered payload on screen.
 * It polls /api/version so new, edited or deleted files show up on their own.
 */
"use strict";

const POLL_MS = 4000;
const MAX_RESULTS = 200;
const EXPANDED_KEY = "sleepydocs.expanded";
const KIND_LABELS = { md: "Markdown", txt: "Text", html: "HTML", pdf: "PDF", epub: "EPUB" };

const state = {
  title: "SleepyDocs",
  version: -1,
  documents: [],
  byPath: new Map(),
  tree: null,
  current: null,
  requestId: 0,
  query: "",
  results: [],
  selected: 0,
  expanded: new Set(JSON.parse(localStorage.getItem(EXPANDED_KEY) || "[]")),
};

const $ = (id) => document.getElementById(id);
const ui = {
  shell: $("shell"),
  tree: $("tree"),
  search: $("search"),
  count: $("doc-count"),
  brandName: $("brand-name"),
  header: $("doc-header"),
  crumbs: $("crumbs"),
  filename: $("filename"),
  kindPill: $("kind-pill"),
  metaText: $("meta-text"),
  rawLink: $("raw-link"),
  epubLink: $("epub-link"),
  viewer: $("viewer"),
};

/* ------------------------------------------------------------- helpers -- */

function el(tag, props = {}, children = []) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key === "class") node.className = value;
    else if (key === "text") node.textContent = value;
    else if (key === "html") node.innerHTML = value;
    else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  }
  for (const child of [].concat(children)) {
    if (child != null) node.append(child);
  }
  return node;
}

function svgIcon(pathData, className) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("class", className);
  svg.setAttribute("aria-hidden", "true");
  const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
  path.setAttribute("d", pathData);
  svg.append(path);
  return svg;
}

const ICON_CHEVRON = "m9 6 6 6-6 6";
const ICON_FOLDER = "M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z";

function encodePath(path) {
  return path.split("/").map(encodeURIComponent).join("/");
}

function splitName(name) {
  const dot = name.lastIndexOf(".");
  return dot > 0 ? [name.slice(0, dot), name.slice(dot)] : [name, ""];
}

function baseName(path) {
  return path.slice(path.lastIndexOf("/") + 1);
}

function folderOf(path) {
  const slash = path.lastIndexOf("/");
  return slash === -1 ? "" : path.slice(0, slash);
}

function humanSize(bytes) {
  const units = ["B", "KB", "MB", "GB"];
  let value = bytes;
  let unit = 0;
  while (value >= 1024 && unit < units.length - 1) {
    value /= 1024;
    unit += 1;
  }
  return unit === 0 ? `${value} B` : `${value.toFixed(1)} ${units[unit]}`;
}

const relativeFormat = new Intl.RelativeTimeFormat(undefined, { numeric: "auto" });
function relativeTime(seconds) {
  const delta = seconds - Date.now() / 1000;
  const steps = [
    [60, "second"], [60, "minute"], [24, "hour"], [7, "day"], [4.35, "week"], [12, "month"],
  ];
  let value = delta;
  for (const [size, unit] of steps) {
    if (Math.abs(value) < size) return relativeFormat.format(Math.round(value), unit);
    value /= size;
  }
  return relativeFormat.format(Math.round(value), "year");
}

function saveExpanded() {
  localStorage.setItem(EXPANDED_KEY, JSON.stringify([...state.expanded]));
}

/* ---------------------------------------------------------------- tree -- */

function buildTree(documents) {
  const root = { name: "", path: "", folders: new Map(), files: [] };
  for (const doc of documents) {
    const parts = doc.path.split("/");
    let node = root;
    for (const part of parts.slice(0, -1)) {
      if (!node.folders.has(part)) {
        const path = node.path ? `${node.path}/${part}` : part;
        node.folders.set(part, { name: part, path, folders: new Map(), files: [] });
      }
      node = node.folders.get(part);
    }
    node.files.push(doc);
  }
  return root;
}

function fileRow(doc, extraClass = "") {
  const [stem, ext] = splitName(baseName(doc.path));
  const active = state.current === doc.path ? " active" : "";
  return el("a", {
    class: `tree-row kind-${doc.kind}${active}${extraClass}`,
    href: `#/doc/${encodePath(doc.path)}`,
    "data-path": doc.path,
    title: doc.path,
  }, [
    el("span", { class: "kind-dot" }),
    el("span", { class: "label" }, [stem, el("span", { class: "ext", text: ext })]),
  ]);
}

function folderNode(folder) {
  const open = state.expanded.has(folder.path);
  const children = el("div", { class: "children" });
  const wrapper = el("div", { class: `folder${open ? " open" : ""}`, "data-folder": folder.path });
  const row = el("button", {
    class: "tree-row",
    type: "button",
    title: folder.path,
    onclick: () => toggleFolder(wrapper, folder),
  }, [
    svgIcon(ICON_CHEVRON, "chevron"),
    svgIcon(ICON_FOLDER, "folder-icon"),
    el("span", { class: "label", text: folder.name }),
  ]);
  wrapper.append(row, children);
  if (open) fillFolder(children, folder);
  return wrapper;
}

function fillFolder(container, folder) {
  const byName = (a, b) => a.name.localeCompare(b.name, undefined, { sensitivity: "base", numeric: true });
  for (const sub of [...folder.folders.values()].sort(byName)) container.append(folderNode(sub));
  for (const doc of folder.files) container.append(fileRow(doc));
  container.dataset.filled = "1";
}

function toggleFolder(wrapper, folder) {
  const children = wrapper.querySelector(":scope > .children");
  const open = !wrapper.classList.contains("open");
  if (open && !children.dataset.filled) fillFolder(children, folder);
  wrapper.classList.toggle("open", open);
  if (open) state.expanded.add(folder.path);
  else state.expanded.delete(folder.path);
  saveExpanded();
}

function renderTree() {
  ui.tree.replaceChildren();
  if (state.query) return renderResults();
  if (!state.documents.length) {
    ui.tree.append(el("div", { class: "tree-empty", text: "The library is empty. Drop files into the library folder." }));
    return;
  }
  fillFolder(ui.tree, state.tree);
}

function revealInTree(path) {
  let changed = false;
  const parts = path.split("/").slice(0, -1);
  for (let i = 1; i <= parts.length; i += 1) {
    const folder = parts.slice(0, i).join("/");
    if (!state.expanded.has(folder)) {
      state.expanded.add(folder);
      changed = true;
    }
  }
  if (changed) {
    saveExpanded();
    if (!state.query) renderTree();
  }
  for (const row of ui.tree.querySelectorAll(".tree-row.active")) row.classList.remove("active");
  const row = ui.tree.querySelector(`[data-path="${CSS.escape(path)}"]`);
  if (row) {
    row.classList.add("active");
    row.scrollIntoView({ block: "nearest" });
  }
}

/* -------------------------------------------------------------- search -- */

function searchTerms(query) {
  return query.toLowerCase().split(/\s+/).filter(Boolean);
}

function search(query) {
  const terms = searchTerms(query);
  const scored = [];
  for (const doc of state.documents) {
    const haystack = doc.path.toLowerCase();
    if (!terms.every((term) => haystack.includes(term))) continue;
    const name = baseName(haystack);
    const score = terms.reduce((sum, term) => sum + (name.includes(term) ? 0 : 10), 0) + doc.path.length / 1000;
    scored.push([score, doc]);
  }
  scored.sort((a, b) => a[0] - b[0]);
  return scored.slice(0, MAX_RESULTS).map(([, doc]) => doc);
}

function highlighted(text, terms) {
  const lower = text.toLowerCase();
  const marks = new Array(text.length).fill(false);
  for (const term of terms) {
    let index = lower.indexOf(term);
    while (index !== -1) {
      marks.fill(true, index, index + term.length);
      index = lower.indexOf(term, index + term.length);
    }
  }
  const fragment = document.createDocumentFragment();
  let start = 0;
  for (let i = 1; i <= text.length; i += 1) {
    if (i === text.length || marks[i] !== marks[start]) {
      const piece = text.slice(start, i);
      fragment.append(marks[start] ? el("mark", { text: piece }) : piece);
      start = i;
    }
  }
  return fragment;
}

function renderResults() {
  const terms = searchTerms(state.query);
  if (!state.results.length) {
    ui.tree.append(el("div", { class: "tree-empty", text: "No documents match." }));
    return;
  }
  state.results.forEach((doc, index) => {
    const row = fileRow(doc, index === state.selected ? " selected" : "");
    const label = row.querySelector(".label");
    label.replaceWith(el("span", { class: "result-text" }, [
      el("span", { class: "label" }, [highlighted(baseName(doc.path), terms)]),
      el("span", { class: "result-path" }, [highlighted(folderOf(doc.path) || "/", terms)]),
    ]));
    ui.tree.append(el("div", { class: "result" }, [row]));
  });
}

function onSearchInput() {
  state.query = ui.search.value.trim();
  state.results = state.query ? search(state.query) : [];
  state.selected = 0;
  renderTree();
  if (!state.query && state.current) revealInTree(state.current);
}

function moveSelection(step) {
  if (!state.results.length) return;
  state.selected = (state.selected + step + state.results.length) % state.results.length;
  const rows = ui.tree.querySelectorAll(".result .tree-row");
  rows.forEach((row, index) => row.classList.toggle("selected", index === state.selected));
  rows[state.selected].scrollIntoView({ block: "nearest" });
}

/* -------------------------------------------------------------- header -- */

function setHeader(doc) {
  ui.header.className = "doc-header";
  if (!doc) {
    ui.crumbs.replaceChildren(document.createTextNode("library"));
    ui.filename.replaceChildren(state.title);
    for (const node of [ui.kindPill, ui.metaText, ui.rawLink, ui.epubLink]) node.hidden = true;
    return;
  }
  const [stem, ext] = splitName(baseName(doc.path));
  ui.header.classList.add(`kind-${doc.kind}`);
  const crumbs = ["library", ...folderOf(doc.path).split("/").filter(Boolean)];
  ui.crumbs.replaceChildren(...crumbs.flatMap((part, index) => (
    index ? [el("span", { class: "sep", text: "/" }), part] : [part]
  )));
  ui.filename.replaceChildren(stem, el("span", { class: "ext", text: ext }));
  ui.filename.title = baseName(doc.path);
  ui.kindPill.textContent = KIND_LABELS[doc.kind] || doc.kind;
  ui.metaText.textContent = `${humanSize(doc.size)} · ${relativeTime(doc.mtime)}`;
  ui.rawLink.href = `/raw/${encodePath(doc.path)}`;
  ui.epubLink.href = `/epub/${encodePath(doc.path)}`;
  ui.epubLink.setAttribute("download", `${stem}.epub`);
  ui.epubLink.textContent = doc.kind === "epub" ? "Download" : "EPUB";
  ui.rawLink.hidden = doc.kind === "epub";
  for (const node of [ui.kindPill, ui.metaText, ui.epubLink]) node.hidden = false;
}

/* -------------------------------------------------------------- viewer -- */

function showState(kind, title, detail) {
  ui.viewer.className = "viewer";
  const children = kind === "loading" ? [el("div", { class: "spinner" })] : [];
  children.push(el("h2", { text: title }));
  if (detail) children.push(el("p", { text: detail }));
  ui.viewer.replaceChildren(el("div", { class: `state ${kind}` }, [el("div", {}, children)]));
}

function showWelcome() {
  state.current = null;
  setHeader(null);
  document.title = state.title;
  revealInTree("");
  ui.viewer.className = "viewer";

  const counts = {};
  for (const doc of state.documents) counts[doc.kind] = (counts[doc.kind] || 0) + 1;
  const stats = [el("div", { class: "stat" }, [
    el("div", { class: "value", text: String(state.documents.length) }),
    el("div", { class: "label", text: "documents" }),
  ])];
  for (const kind of Object.keys(KIND_LABELS)) {
    if (!counts[kind]) continue;
    stats.push(el("div", { class: `stat kind-${kind}` }, [
      el("div", { class: "value", style: "color: var(--kind)", text: String(counts[kind]) }),
      el("div", { class: "label", text: KIND_LABELS[kind] }),
    ]));
  }

  const recent = [...state.documents].sort((a, b) => b.mtime - a.mtime).slice(0, 8);
  const origin = window.location.origin;
  ui.viewer.replaceChildren(el("div", { class: "welcome" }, [
    el("h2", {}, ["Good to see you in ", el("span", { text: state.title })]),
    el("p", { class: "lede", text: "Everything in the library folder, rendered. Pick a document on the left or press / to search." }),
    el("div", { class: "stat-grid" }, stats),
    recent.length ? el("h3", { text: "Recently changed" }) : null,
    el("div", { class: "recent" }, recent.map((doc) => el("a", {
      href: `#/doc/${encodePath(doc.path)}`, class: `kind-${doc.kind}`,
    }, [
      el("span", { class: "kind-dot" }),
      el("span", { text: baseName(doc.path) }),
      el("span", { class: "where", text: folderOf(doc.path) }),
      el("span", { class: "when", text: relativeTime(doc.mtime) }),
    ]))),
    el("h3", { text: "On your Kobo" }),
    el("div", { class: "connect", html:
      `KOReader &rarr; OPDS catalog: <code>${origin}/opds</code><br>` +
      `Stock Kobo browser: <code>${origin}/kobo</code>` }),
  ]));
}

function renderPayload(payload, scrollTop) {
  switch (payload.mode) {
    case "html":
      ui.viewer.className = "viewer";
      ui.viewer.replaceChildren(el("article", { class: "prose", html: payload.html }));
      break;
    case "text":
      ui.viewer.className = "viewer";
      ui.viewer.replaceChildren(el("pre", { class: "plain-text", text: payload.text }));
      break;
    default: {
      ui.viewer.className = "viewer framed";
      const frame = el("iframe", { src: payload.src, title: payload.name });
      if (payload.kind === "html") {
        frame.className = "html-frame";
        frame.setAttribute("sandbox", "allow-scripts allow-popups allow-popups-to-escape-sandbox");
      }
      ui.viewer.replaceChildren(frame);
    }
  }
  ui.viewer.scrollTop = scrollTop;
}

async function openDocument(path, { preserveScroll = false } = {}) {
  const doc = state.byPath.get(path);
  const requestId = ++state.requestId;
  state.current = path;
  ui.shell.classList.remove("nav-open");
  if (!doc) {
    setHeader(null);
    showState("error", "Document not found", path);
    return;
  }
  setHeader(doc);
  document.title = `${baseName(doc.path)} · ${state.title}`;
  revealInTree(path);

  const scrollTop = preserveScroll ? ui.viewer.scrollTop : 0;
  const spinnerTimer = preserveScroll ? null : setTimeout(() => {
    if (requestId === state.requestId) {
      showState("loading", doc.kind === "epub" ? "Unpacking EPUB…" : "Rendering…");
    }
  }, 150);
  try {
    const response = await fetch(`/api/document/${encodePath(path)}`);
    const payload = await response.json();
    if (requestId !== state.requestId) return;
    if (!response.ok) throw new Error(payload.detail || response.statusText);
    renderPayload(payload, scrollTop);
  } catch (error) {
    if (requestId === state.requestId) showState("error", "Could not display this document", String(error.message || error));
  } finally {
    clearTimeout(spinnerTimer);
  }
}

function currentRoutePath() {
  const hash = window.location.hash;
  if (!hash.startsWith("#/doc/")) return null;
  try {
    return decodeURIComponent(hash.slice("#/doc/".length));
  } catch {
    return null;
  }
}

function route() {
  const path = currentRoutePath();
  if (path === null) {
    if (window.location.hash.startsWith("#/") || !window.location.hash) showWelcome();
    return;
  }
  openDocument(path);
}

/* ---------------------------------------------------------- live data -- */

async function loadLibrary() {
  const response = await fetch("/api/library");
  const data = await response.json();
  const previous = state.byPath;
  state.title = data.title;
  state.version = data.version;
  state.documents = data.documents;
  state.byPath = new Map(data.documents.map((doc) => [doc.path, doc]));
  state.tree = buildTree(data.documents);
  ui.brandName.textContent = data.title;
  ui.count.textContent = `${data.documents.length}`;
  if (state.query) state.results = search(state.query);
  renderTree();
  return previous;
}

async function poll() {
  if (document.hidden) return;
  try {
    const response = await fetch("/api/version");
    const { version } = await response.json();
    if (version === state.version) return;
    const previous = await loadLibrary();
    const path = state.current;
    if (path === null) {
      if (currentRoutePath() === null) showWelcome();
      return;
    }
    const before = previous.get(path);
    const after = state.byPath.get(path);
    if (!after) {
      setHeader(null);
      showState("error", "This document was removed", path);
    } else if (!before || before.mtime !== after.mtime || before.size !== after.size) {
      openDocument(path, { preserveScroll: true });
    } else {
      revealInTree(path);
    }
  } catch {
    /* Server briefly unreachable (e.g. restarting); try again next tick. */
  }
}

/* -------------------------------------------------------------- events -- */

ui.search.addEventListener("input", onSearchInput);
ui.search.addEventListener("keydown", (event) => {
  switch (event.key) {
    case "ArrowDown":
      event.preventDefault();
      moveSelection(1);
      break;
    case "ArrowUp":
      event.preventDefault();
      moveSelection(-1);
      break;
    case "Enter":
      if (state.results[state.selected]) {
        window.location.hash = `#/doc/${encodePath(state.results[state.selected].path)}`;
      }
      break;
    case "Escape":
      ui.search.value = "";
      onSearchInput();
      ui.search.blur();
      break;
    default:
  }
});

document.addEventListener("keydown", (event) => {
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || "");
  if (event.key === "/" && !typing && !event.metaKey && !event.ctrlKey) {
    event.preventDefault();
    ui.shell.classList.add("nav-open");
    ui.search.focus();
    ui.search.select();
  }
});

// In-document anchors (#section) scroll within the viewer instead of changing the route.
ui.viewer.addEventListener("click", (event) => {
  const link = event.target.closest("a[href^='#']");
  if (!link || link.getAttribute("href").startsWith("#/")) return;
  event.preventDefault();
  const id = decodeURIComponent(link.getAttribute("href").slice(1));
  const target = ui.viewer.querySelector(`[id="${CSS.escape(id)}"], [name="${CSS.escape(id)}"]`);
  if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
});

$("menu-button").addEventListener("click", () => ui.shell.classList.toggle("nav-open"));
$("scrim").addEventListener("click", () => ui.shell.classList.remove("nav-open"));
window.addEventListener("hashchange", route);
document.addEventListener("visibilitychange", poll);

loadLibrary()
  .then(route)
  .catch(() => showState("error", "Could not reach the server", "Is SleepyDocs running?"))
  .finally(() => setInterval(poll, POLL_MS));
