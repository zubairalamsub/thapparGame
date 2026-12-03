/* Guide reader: fetches the kit's markdown and renders it. */

const DOCS = [
  { file: "README.md",           title: "Start here",  blurb: "The redesign, structure, scoring" },
  { file: "01-test-format.md",   title: "Task types",  blurb: "All ten, one by one" },
  { file: "02-reading.md",       title: "Reading",     blurb: "Strategy and the C-test drill" },
  { file: "03-listening.md",     title: "Listening",   blurb: "Notes, accents, four task types" },
  { file: "04-speaking.md",      title: "Speaking",    blurb: "Shadowing and the interview" },
  { file: "05-writing.md",       title: "Writing",     blurb: "Templates and model answers" },
  { file: "06-vocabulary.md",    title: "Vocabulary",  blurb: "Word families and collocation" },
  { file: "07-study-plan.md",    title: "Study plan",  blurb: "8 weeks, or 4 compressed" },
  { file: "08-resources.md",     title: "Resources",   blurb: "What to use, what to avoid" },
];

const slugOf = (file) => file.replace(/\.md$/, "").toLowerCase();

const tocEl = document.getElementById("toc");
const docEl = document.getElementById("doc");
const sidebar = document.getElementById("sidebar");
const menuToggle = document.getElementById("menu-toggle");

/* ---------- theme ---------- */
const THEME_KEY = "toefl.theme";
try {
  const saved = localStorage.getItem(THEME_KEY);
  if (saved) document.documentElement.dataset.theme = saved;
} catch { /* storage may be unavailable */ }

document.getElementById("theme-toggle").addEventListener("click", () => {
  const root = document.documentElement;
  const dark = root.dataset.theme
    ? root.dataset.theme === "dark"
    : matchMedia("(prefers-color-scheme: dark)").matches;
  root.dataset.theme = dark ? "light" : "dark";
  try { localStorage.setItem(THEME_KEY, root.dataset.theme); } catch { /* ignore */ }
});

/* ---------- table of contents ---------- */
for (const doc of DOCS) {
  const li = document.createElement("li");
  const a = document.createElement("a");
  a.href = "#" + slugOf(doc.file);
  a.dataset.slug = slugOf(doc.file);
  a.innerHTML = `${doc.title}<small>${doc.blurb}</small>`;
  li.appendChild(a);
  tocEl.appendChild(li);
}

/* ---------- mobile contents toggle ---------- */
const isNarrow = () => matchMedia("(max-width: 860px)").matches;
if (isNarrow()) sidebar.hidden = true;

menuToggle.addEventListener("click", () => {
  sidebar.hidden = !sidebar.hidden;
  menuToggle.setAttribute("aria-expanded", String(!sidebar.hidden));
});

/* ---------- rendering ---------- */
const cache = new Map();

if (window.marked?.setOptions) {
  marked.setOptions({ gfm: true, breaks: false, headerIds: true, mangle: false });
}

function renderMarkdown(src) {
  if (window.marked) {
    return typeof marked.parse === "function" ? marked.parse(src) : marked(src);
  }
  // marked did not load (offline, blocked CDN): show the source rather than nothing.
  const pre = document.createElement("pre");
  pre.textContent = src;
  return pre.outerHTML;
}

async function show(slug) {
  const doc = DOCS.find((d) => slugOf(d.file) === slug) || DOCS[0];

  for (const a of tocEl.querySelectorAll("a")) {
    a.classList.toggle("active", a.dataset.slug === slugOf(doc.file));
  }

  let src = cache.get(doc.file);
  if (src === undefined) {
    docEl.innerHTML = '<p style="color:var(--muted)">Loading&hellip;</p>';
    try {
      const res = await fetch(doc.file, { cache: "no-cache" });
      if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
      src = await res.text();
      cache.set(doc.file, src);
    } catch (err) {
      docEl.innerHTML =
        `<h1>Could not load ${doc.file}</h1>
         <p>${String(err)}</p>
         <p>If you opened this page directly from the filesystem, browsers block
         <code>fetch</code> on <code>file://</code> URLs. Serve the folder over HTTP
         instead &mdash; for example <code>python -m http.server</code> &mdash; or deploy it.</p>`;
      return;
    }
  }

  docEl.innerHTML = renderMarkdown(src);

  // Rewrite in-kit .md links so they navigate the reader instead of downloading.
  for (const a of docEl.querySelectorAll('a[href$=".md"]')) {
    const href = a.getAttribute("href");
    if (/^https?:/i.test(href)) continue;
    const file = href.split("/").pop();
    if (DOCS.some((d) => d.file === file)) a.setAttribute("href", "#" + slugOf(file));
  }

  // The guides cite each other as `02-reading.md` code spans; make those clickable.
  for (const code of docEl.querySelectorAll("code")) {
    if (code.closest("pre, a")) continue;
    const name = code.textContent.trim();
    const target = DOCS.find((d) => d.file === name);
    if (target) {
      const a = document.createElement("a");
      a.href = "#" + slugOf(target.file);
      a.title = target.title;
      code.replaceWith(a);
      a.appendChild(code);
    }
  }

  docEl.scrollIntoView({ block: "start" });
  window.scrollTo({ top: 0 });
  if (isNarrow()) {
    sidebar.hidden = true;
    menuToggle.setAttribute("aria-expanded", "false");
  }
}

function route() {
  show((location.hash || "").replace(/^#/, "") || slugOf(DOCS[0].file));
}

window.addEventListener("hashchange", route);
route();
