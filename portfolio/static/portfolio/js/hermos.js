// Hermos page: tabs, screenshot switcher, system map, step tracks, flip cards.
(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = (t) => t.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
  const STATUS = {
    live: '<span class="status st-live">Live</span>',
    building: '<span class="status st-building">Building</span>',
    planned: '<span class="status st-planned">Designing</span>',
  };

  // ---------- tabs (kept in the URL hash so links and Back work) ----------
  const tabs = $$(".tabs [data-tab]");
  function openTab(name) {
    if (!$("#tab-" + name)) name = "app";
    tabs.forEach((b) => { const on = b.dataset.tab === name; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
    $$(".tab-panel").forEach((p) => p.classList.toggle("on", p.id === "tab-" + name));
    if (name === "map") requestAnimationFrame(drawMap);
  }
  tabs.forEach((b) => b.addEventListener("click", () => { history.replaceState(null, "", "#" + b.dataset.tab); openTab(b.dataset.tab); }));
  window.addEventListener("hashchange", () => openTab(location.hash.slice(1)));

  // ---------- screenshots ----------
  const img = $("#shot-img"), cap = $("#shot-cap");
  $$("#shots [data-src]").forEach((b) =>
    b.addEventListener("click", () => {
      $$("#shots [data-src]").forEach((x) => x.classList.toggle("on", x === b));
      img.style.opacity = 0;
      setTimeout(() => { img.src = b.dataset.src; img.alt = "Hermos: " + b.dataset.cap; cap.textContent = b.dataset.cap; img.style.opacity = 1; }, 140);
    })
  );

  // ---------- system map ----------
  const NODES = {
    app: { status: "live", title: "Hermos app", text: "A signed Mac app on each partner's laptop. It holds no server passwords. Everything goes through one API." },
    access: { status: "live", title: "Sign-in", text: "Cloudflare Access with our Google Workspace accounts. The server checks your signed token before it does anything." },
    qs: { status: "live", title: "Quality Server", text: "The only way in to our data. The app has no database access of its own, and every request gets checked against your current role." },
    pg: { status: "live", title: "Postgres", text: "Projects, tasks, canvas, conversations and who can see what. The access rules live in the database, so every route follows them." },
    library: { status: "planned", title: "Library", text: "Keyword plus meaning search over what we save. It checks permission on every result before a model or a screen sees it." },
    worker: { status: "live", title: "Worker", text: "Runs AI jobs in a locked-down container with no network and no admin rights. It checks its sources before it saves." },
    server: { status: "live", title: "Linux server", text: "For anything that shouldn't depend on my laptop being open: queues, scheduled automations and backups." },
    gpu: { status: "live", title: "GPU desktop", text: "Runs local models so private work never leaves the building. It also runs our test suites." },
    google: { status: "live", title: "Google", text: "Gmail, Calendar and Drive. Read-only where Google allows it." },
    models: { status: "building", title: "AI models", text: "Anthropic, OpenAI and local models behind one switch. If the route changes, you can see it." },
    github: { status: "live", title: "GitHub", text: "Code, pull requests and required checks. The Dev view shows them inside the app." },
  };
  const EDGES = [
    ["app", "access"], ["access", "qs"], ["qs", "pg"], ["qs", "library", "planned"],
    ["qs", "worker"], ["qs", "server"], ["worker", "gpu"], ["library", "gpu", "planned"],
    ["qs", "google"], ["qs", "models"], ["worker", "models"], ["qs", "github"],
  ];
  const map = $("#sysmap"), svg = $("#wires"), detail = $("#map-detail");
  const nodeEl = (id) => $(`.node[data-id="${id}"]`, map);
  function drawMap() {
    if (!map || !map.offsetParent) return;
    const box = map.getBoundingClientRect();
    svg.setAttribute("viewBox", `0 0 ${box.width} ${box.height}`);
    svg.innerHTML = EDGES.map(([a, b, kind]) => {
      const A = nodeEl(a).getBoundingClientRect(), B = nodeEl(b).getBoundingClientRect();
      const cls = `class="${kind || ""}" data-a="${a}" data-b="${b}"`;
      if (Math.abs(A.left - B.left) < 8) {
        const x = A.left + A.width / 2 - box.left;
        return `<path ${cls} d="M${x},${A.bottom - box.top} L${x},${B.top - box.top}"/>`;
      }
      const x1 = A.right - box.left, y1 = A.top + A.height / 2 - box.top;
      const x2 = B.left - box.left, y2 = B.top + B.height / 2 - box.top;
      const dx = Math.max(20, (x2 - x1) / 2);
      return `<path ${cls} d="M${x1},${y1} C${x1 + dx},${y1} ${x2 - dx},${y2} ${x2},${y2}"/>`;
    }).join("");
    const on = $(".node.on", map);
    if (on) highlight(on.dataset.id);
  }
  function highlight(id) {
    $$("path", svg).forEach((p) => p.classList.toggle("hot", p.dataset.a === id || p.dataset.b === id));
  }
  if (map) {
    $$(".node", map).forEach((n) => (n.dataset.status = NODES[n.dataset.id].status));
    $$(".node", map).forEach((el) => el.addEventListener("click", () => {
      const id = el.dataset.id, n = NODES[id];
      const near = new Set(EDGES.filter((e) => e[0] === id || e[1] === id).flat());
      $$(".node", map).forEach((x) => { x.classList.toggle("on", x.dataset.id === id); x.classList.toggle("near", near.has(x.dataset.id)); });
      map.classList.add("focus");
      highlight(id);
      detail.innerHTML = `<div class="mb-2">${STATUS[n.status]}</div><h3>${esc(n.title)}</h3><p class="muted mb-0">${esc(n.text)}</p>`;
    }));
    window.addEventListener("resize", drawMap);
    document.fonts && document.fonts.ready.then(drawMap);
  }

  // ---------- step tracks ----------
  function track(rootSel, outSel, steps, opts = {}) {
    const root = $(rootSel), out = $(outSel);
    if (!root) return;
    root.innerHTML = steps.map((s, i) =>
      `<button class="step${s.gate ? " gate" : ""}" type="button" data-i="${i}"><span class="n">${s.gate ? "GATE" : String(i + 1).padStart(2, "0")}</span>${esc(s.title)}</button>`
    ).join("");
    let cur = 0, timer;
    const show = (i) => {
      cur = (i + steps.length) % steps.length;
      $$(".step", root).forEach((el, j) => { el.classList.toggle("on", j === cur); el.classList.toggle("done", j < cur); });
      const s = steps[cur];
      out.innerHTML = `<h3>${esc(s.title)} ${s.status ? STATUS[s.status] : ""}</h3><p>${esc(s.text)}</p>`;
    };
    $$(".step", root).forEach((el) => el.addEventListener("click", () => { clearInterval(timer); show(+el.dataset.i); }));
    opts.prev && $(opts.prev).addEventListener("click", () => { clearInterval(timer); show(cur - 1); });
    opts.next && $(opts.next).addEventListener("click", () => { clearInterval(timer); show(cur + 1); });
    opts.play && $(opts.play).addEventListener("click", () => {
      clearInterval(timer); show(0);
      timer = setInterval(() => (cur + 1 >= steps.length ? clearInterval(timer) : show(cur + 1)), 1600);
    });
    show(0);
  }

  track("#run-track", "#run-detail", [
    { title: "Privacy check", status: "planned", text: "Is this sensitive client data? If someone flagged it, it stays on local models, and if none are free, it waits." },
    { title: "Load context", status: "building", text: "Our firm rules, this project's notes and where we left off, plus how this person likes answers. It records exactly what it loaded." },
    { title: "Search", status: "planned", text: "Look through the Library, limited to projects this person can open." },
    { title: "Use tools", status: "building", text: "Read tasks, the canvas and the calendar with this person's own access. Changes wait for approval. Anything risky always asks." },
    { title: "Review", status: "planned", text: "A second pass checks the plan and the answer. The project owner signs off on anything going to a client." },
    { title: "Save", status: "planned", text: "Both options get saved with their sources, plus a record of the rules, model and tools it used." },
  ], { prev: "#run-prev", next: "#run-next", play: "#run-play" });

  track("#rag-track", "#rag-detail", [
    { title: "Index", text: "Save a doc, send a message or close a task and it's searchable within minutes. Delete it and it's gone within a minute." },
    { title: "Route", text: "Flagged private content only goes to local models. Then it picks one index: Work, Personal or Dev." },
    { title: "Find", text: "Meaning search plus exact-word search, merged. 'Login problems' finds 'access token expired', and 'PR #158' finds PR #158." },
    { title: "Permission check", gate: true, text: "Every result gets re-checked against what you can open right now. Anything that fails gets dropped." },
    { title: "Answer", text: "Every claim links to its source. If the sources don't support an answer, it says so." },
  ]);

  track("#build-track", "#build-detail", [
    { title: "Plan", text: "Every task starts as a short written brief with an owner and a test that proves it's done." },
    { title: "Challenge", text: "A second agent pokes holes in the plan before any code gets written." },
    { title: "Build", text: "The agent works in its own copy of the code, never the shared one." },
    { title: "Break it", text: "A different agent tries to break the change. Claude reviews Codex, Codex reviews Claude." },
    { title: "Tests", text: "Required checks run on our own machines, including the full database suites." },
    { title: "My sign-off", gate: true, text: "Agents never approve their own work. I approve every merge." },
    { title: "Release", text: "Signed and staged. I use it myself before the partners get it." },
  ]);

  // ---------- Claude Code vs Hermos ----------
  const FEEL = [
    ["Knows my project", "Loads project notes and memory when a session starts", "Loads firm rules, the project brief and your preferences on every run"],
    ["Talks my way", "A hook applies my working-style rules", "Working-style presets for each person"],
    ["Checks, doesn't guess", "Real tools: terminal, git, logs", "Tools for tasks, canvas, Drive, Gmail, Calendar and the Library"],
    ["Runs things in parallel", "Background agents with briefs", "Worker teams that ping you when they're done"],
    ["Catches mistakes", "A separate reviewer before merge", "A review step, with a person as the final OK"],
    ["Safe to trust", "Standing approvals, asks before risky moves", "Ask, standing approval per project, or always confirm"],
  ];
  const feel = $("#feel");
  if (feel) {
    feel.innerHTML = FEEL.map((f, i) => `<button class="btn btn-chip" type="button" data-i="${i}">${esc(f[0])}</button>`).join("");
    const pick = (i) => {
      $$(".btn-chip", feel).forEach((b, j) => b.classList.toggle("on", j === i));
      $("#feel-cc").textContent = FEEL[i][1];
      $("#feel-h").textContent = FEEL[i][2];
    };
    $$(".btn-chip", feel).forEach((b) => b.addEventListener("click", () => pick(+b.dataset.i)));
    pick(0);
  }

  // ---------- lessons ----------
  $$(".flip").forEach((c) => c.addEventListener("click", () => c.classList.toggle("open")));

  openTab(location.hash.slice(1) || "app");
})();
