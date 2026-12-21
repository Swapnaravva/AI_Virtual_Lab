let allLabs = [];
let activeYear = 1;
let activeSem = "ALL";
let activeBranch = "ALL";
let searchQuery = "";
let activePage = "home";
let activeLab = null;
let activeExp = null;
let activeCodeCfg = null;
let currentInputs = {};
let currentStep = 1;
let lastPlotData = null;
let lastUniversalState = null;
let pendingExpId = null;

const YEAR_META = {
  1: { html: "1st Year <em>Engineering</em> Labs", sub: "Common foundations · Click any lab card to launch the CAD Workbench" },
  2: { html: "2nd Year <em>Core</em> Labs", sub: "Branch core foundations · Live coding & real-time circuit/system simulations" },
  3: { html: "3rd Year <em>Applied &amp; AI/ML</em> Labs", sub: "Systems, networks, security & machine learning experiments" },
  4: { html: "4th Year <em>Specialization</em> Labs", sub: "Advanced electives & full-stack / prompt engineering labs" },
};

function navigateTo(page) {
  activePage = page;
  window.activePage = page;
  document.body.classList.remove("cad-mode");
  document.getElementById("workbenchScreen").classList.add("hidden");
  document.getElementById("portalScreen").classList.remove("hidden");

  document.querySelectorAll(".portal-page").forEach((el) => {
    el.classList.add("hidden");
    el.classList.remove("active");
  });
  const target = document.getElementById(`page-${page}`);
  if (target) {
    target.classList.remove("hidden");
    target.classList.add("active");
  }

  document.querySelectorAll(".nav-link").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.nav === page);
  });

  if (page === "dashboard" && window.simuAuth) {
    window.simuAuth.renderDashboard();
  }

  window.scrollTo({ top: 0, behavior: "smooth" });
}
window.navigateTo = navigateTo;

function openLabBySlug(labSlug, expId = null) {
  const lab = allLabs.find((l) => l.slug === labSlug);
  if (!lab) return;
  pendingExpId = expId;
  openLab(lab);
}
window.openLabBySlug = openLabBySlug;

function getAuthHeaders(extra = {}) {
  return window.simuAuth ? window.simuAuth.authHeaders(extra) : { ...extra };
}

function saveCurrentProgress(overrideStatus = null, immediate = false) {
  if (!window.simuAuth || !window.simuAuth.isLoggedIn() || !activeLab || !activeExp) return;
  const steps = getActiveSteps();
  const totalSteps = Math.max(1, steps.length || 3);
  const codeEl = document.getElementById("codeEditor");
  const savedCode = activeCodeCfg && codeEl ? codeEl.value : null;

  let status = overrideStatus;
  if (!status && currentStep > totalSteps) status = "completed";

  window.simuAuth.saveProgress(
    {
      lab_slug: activeLab.slug,
      experiment_id: activeExp.id,
      current_step: currentStep,
      total_steps: totalSteps,
      status,
      saved_inputs: currentInputs,
      saved_code: savedCode,
      last_outputs: lastUniversalState?.outputs || {},
    },
    immediate
  );
}

function getLabTheme(lab, codeCfg) {
  const t = `${lab.title} ${lab.discipline} ${lab.slug}`.toLowerCase();
  if (/(chem|phys|titrat|optic|lens|material)/.test(t)) return { key: "chem", icon: "/static/assets/chem.png", label: "Science" };
  if (/(dbms|sql|database|data warehouse|big data|analytics)/.test(t)) return { key: "dbms", icon: "/static/assets/dbms.png", label: "Data / SQL" };
  if (/(ai|ml|machine|deep|neural|crypto|security|stat|r programming|prompt|nlp)/.test(t)) return { key: "aiml", icon: "/static/assets/aiml.png", label: "AI / Analytics" };
  if (/(network|comm|signal|antenna|rf|analog comm|digital comm|image processing)/.test(t)) return { key: "comms", icon: "/static/assets/comms.png", label: "Comms / DSP" };
  if (/(circuit|electric|electronic|edc|vlsi|micro|workshop|power|machine|control|logic|switching|ic|linear)/.test(t)) return { key: "circuits", icon: "/static/assets/circuits.png", label: "Hardware" };
  if (codeCfg) return { key: "code", icon: "/static/assets/code.png", label: codeCfg.label };
  return { key: "code", icon: "/static/assets/code.png", label: "Computing" };
}

async function initWorkbench() {
  if (window.simuAuth) {
    await window.simuAuth.init();
  }

  const res = await fetch("/api/labs");
  allLabs = await res.json();

  const totalExps = allLabs.reduce((acc, l) => acc + (l.experiments || []).length, 0);
  document.getElementById("statLabs").textContent = `${allLabs.length} Labs`;
  document.getElementById("statExps").textContent = `${totalExps} Experiments`;

  // Portal SPA navigation
  document.querySelectorAll("[data-nav]").forEach((btn) => {
    btn.addEventListener("click", () => navigateTo(btn.dataset.nav));
  });

  // Hero command bar -> searches Labs directly
  document.getElementById("heroSearchForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const q = document.getElementById("heroSearchInput").value.trim().toLowerCase();
    searchQuery = q;
    document.getElementById("hubSearch").value = q;
    renderHubCards();
    navigateTo("labs");
  });

  // Hero quick-jump domain pills
  document.querySelectorAll("[data-jump-query]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const q = btn.dataset.jumpQuery.toLowerCase();
      searchQuery = q;
      document.getElementById("hubSearch").value = q;
      document.getElementById("heroSearchInput").value = q;
      renderHubCards();
      navigateTo("labs");
    });
  });

  // Year tabs
  document.querySelectorAll(".year-card").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".year-card").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeYear = parseInt(btn.dataset.year, 10);
      activeSem = "ALL";
      searchQuery = "";
      document.getElementById("hubSearch").value = "";
      const meta = YEAR_META[activeYear] || YEAR_META[1];
      document.getElementById("hubSectionTitle").innerHTML = meta.html;
      document.getElementById("hubSectionSub").textContent = meta.sub;
      renderSemChips();
      renderHubCards();
    });
  });

  // Branch chips
  document.querySelectorAll("#branchChips .chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#branchChips .chip").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeBranch = btn.dataset.branch;
      renderHubCards();
    });
  });

  // Live search + Ctrl+K shortcut
  const searchInput = document.getElementById("hubSearch");
  searchInput.addEventListener("input", (e) => {
    searchQuery = e.target.value.trim().toLowerCase();
    renderHubCards();
  });
  window.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (!document.getElementById("workbenchScreen").classList.contains("hidden")) return;
      navigateTo("labs");
      setTimeout(() => searchInput.focus(), 60);
    }
  });

  // Back from CAD Workbench -> Labs page
  document.getElementById("backToHubBtn").addEventListener("click", () => {
    navigateTo("labs");
  });

  // Toggle JSON debug drawer
  document.getElementById("toggleJsonBtn").addEventListener("click", (e) => {
    document.getElementById("jsonDrawer").classList.toggle("hidden");
    e.currentTarget.classList.toggle("active");
  });

  // Toggle right AI Tutor panel
  document.getElementById("toggleTutorBtn").addEventListener("click", (e) => {
    document.getElementById("tutorPanel").classList.toggle("hidden");
    document.getElementById("workbenchGrid").classList.toggle("tutor-collapsed");
    e.currentTarget.classList.toggle("active");
    if (lastPlotData) {
      renderSimulationCanvas(document.getElementById("simCanvas"), lastPlotData);
    }
  });

  // Code vs Simulation toggle
  document.getElementById("showCodeBtn").addEventListener("click", () => setCenterView("code"));
  document.getElementById("showSimBtn").addEventListener("click", () => setCenterView("sim"));

  // Auto-save code editor changes (debounced)
  document.getElementById("codeEditor").addEventListener("input", () => {
    saveCurrentProgress(null, false);
  });

  // Code toolbar buttons
  document.getElementById("runCodeBtn").addEventListener("click", runCode);
  document.getElementById("resetCodeBtn").addEventListener("click", () => {
    if (activeCodeCfg) {
      document.getElementById("codeEditor").value = activeCodeCfg.starter;
      document.getElementById("codeOutput").textContent = 'Reset to starter code. Click "Run Code".';
      document.getElementById("codeOutput").classList.remove("error");
      document.getElementById("sqlTableWrap").classList.add("hidden");
      if (activeCodeCfg.language === "html") {
        renderHtmlPreview(activeCodeCfg.starter);
      }
      saveCurrentProgress(null, false);
    }
  });
  document.getElementById("aiReviewCodeBtn").addEventListener("click", reviewCodeWithAI);

  window.addEventListener("resize", () => {
    if (lastPlotData && !document.getElementById("simView").classList.contains("hidden")) {
      renderSimulationCanvas(document.getElementById("simCanvas"), lastPlotData);
    }
  });

  renderSemChips();
  renderHubCards();
}

function renderSemChips() {
  const wrap = document.getElementById("semChips");
  const sems = [...new Set(allLabs.filter((l) => l.year === activeYear).map((l) => l.semester))];
  wrap.innerHTML = "";
  ["ALL", ...sems].forEach((s) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `chip ${activeSem === s ? "active" : ""}`;
    btn.textContent = s === "ALL" ? "All" : s;
    btn.addEventListener("click", () => {
      activeSem = s;
      wrap.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
      btn.classList.add("active");
      renderHubCards();
    });
    wrap.appendChild(btn);
  });
}

function renderHubCards() {
  const grid = document.getElementById("labCardsGrid");
  const matching = allLabs.filter((lab) => {
    if (!searchQuery) {
      if (lab.year !== activeYear) return false;
      if (activeSem !== "ALL" && lab.semester !== activeSem) return false;
    }
    if (activeBranch !== "ALL") {
      const br = lab.branches || ["ALL"];
      if (!br.includes("ALL") && !br.includes(activeBranch)) return false;
    }
    if (searchQuery) {
      const expText = (lab.experiments || []).map((e) => e.title).join(" ").toLowerCase();
      return (
        lab.title.toLowerCase().includes(searchQuery) ||
        lab.discipline.toLowerCase().includes(searchQuery) ||
        expText.includes(searchQuery)
      );
    }
    return true;
  });

  grid.innerHTML = "";
  if (matching.length === 0) {
    grid.innerHTML = `<p style="color:#94a3b8;grid-column:1/-1;text-align:center;padding:34px;">No labs match this filter. Try switching to "All" branches or clearing your search.</p>`;
    return;
  }

  matching.forEach((lab) => {
    const codeCfg = getCodingLabConfig(lab.slug);
    const theme = getLabTheme(lab, codeCfg);
    const expCount = (lab.experiments || []).length;
    const tagText = codeCfg ? codeCfg.label : (lab.category === "Workshop" ? "Workshop" : lab.lab_mode);

    const card = document.createElement("article");
    card.className = "lab-card-3d";
    card.dataset.theme = theme.key;
    card.innerHTML = `
      <div class="card-diorama">
        <span class="diorama-tag">${tagText}</span>
        <img class="iso-icon" src="${theme.icon}" alt="${theme.label} 3D icon" loading="lazy" />
      </div>
      <div class="card-body">
        <h4>${lab.title}</h4>
        <div class="card-meta-line">${expCount} Experiments · Sem ${lab.semester}</div>
      </div>
      <div class="card-foot">
        <span class="exp-status-dot">● ${theme.label}</span>
        <button class="btn-enter" type="button">Enter Lab →</button>
      </div>
    `;

    card.addEventListener("mousemove", (e) => {
      const r = card.getBoundingClientRect();
      const px = (e.clientX - r.left) / r.width;
      const py = (e.clientY - r.top) / r.height;
      card.style.setProperty("--ry", `${(px - 0.5) * 7}deg`);
      card.style.setProperty("--rx", `${(0.5 - py) * 7}deg`);
    });
    card.addEventListener("mouseleave", () => {
      card.style.setProperty("--rx", "0deg");
      card.style.setProperty("--ry", "0deg");
    });

    card.addEventListener("click", () => openLab(lab));
    grid.appendChild(card);
  });
}

function openLab(lab) {
  document.body.classList.add("cad-mode");
  document.getElementById("portalScreen").classList.add("hidden");
  document.getElementById("workbenchScreen").classList.remove("hidden");
  loadLab(lab);
}

function setCenterView(mode) {
  const codeView = document.getElementById("codeView");
  const simView = document.getElementById("simView");
  const codeBtn = document.getElementById("showCodeBtn");
  const simBtn = document.getElementById("showSimBtn");

  if (mode === "code" && activeCodeCfg) {
    codeView.classList.remove("hidden");
    simView.classList.add("hidden");
    codeBtn.classList.add("active");
    simBtn.classList.remove("active");
  } else {
    codeView.classList.add("hidden");
    simView.classList.remove("hidden");
    codeBtn.classList.remove("active");
    simBtn.classList.add("active");
    if (lastPlotData) {
      renderSimulationCanvas(document.getElementById("simCanvas"), lastPlotData);
    }
  }
}

function loadLab(lab) {
  activeLab = lab;
  activeCodeCfg = getCodingLabConfig(lab.slug);

  const meta = document.getElementById("labMeta");
  const modeClass = lab.lab_mode === "Hybrid Sim" ? "hybrid" : (lab.lab_mode === "AI Practice" ? "ai" : "");
  const catClass = lab.category === "Workshop" ? "workshop" : "";
  const branchText = (lab.branches || ["ALL"]).includes("ALL") ? "COMMON" : lab.branches.join(", ");
  meta.innerHTML = `
    <span class="pill ${catClass}">${lab.category}</span>
    <span class="pill">Y${lab.year} · ${lab.semester}</span>
    <span class="pill ${modeClass}">${lab.lab_mode}</span>
    ${activeCodeCfg ? `<span class="pill ai">${activeCodeCfg.label}</span>` : ""}
    <span class="pill">${branchText}</span>
  `;

  document.getElementById("labTitle").textContent = lab.title;

  const exps = lab.experiments || [];
  let initialIdx = 0;
  if (pendingExpId) {
    const foundIdx = exps.findIndex((e) => e.id === pendingExpId);
    if (foundIdx >= 0) initialIdx = foundIdx;
    pendingExpId = null;
  }

  document.getElementById("expCount").textContent = `${exps.length} TOTAL`;
  const expList = document.getElementById("expList");
  expList.innerHTML = "";
  exps.forEach((exp, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `exp-item ${idx === initialIdx ? "active" : ""}`;
    btn.innerHTML = `<span class="exp-idx">0${idx + 1}</span><span>${exp.title}</span>`;
    btn.addEventListener("click", () => {
      expList.querySelectorAll(".exp-item").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      loadExperiment(exp);
    });
    expList.appendChild(btn);
  });

  const toggleBar = document.getElementById("modeToggleBar");
  const sqlWrap = document.getElementById("sqlTableWrap");
  const htmlWrap = document.getElementById("htmlPreviewWrap");
  sqlWrap.classList.add("hidden");
  if (htmlWrap) htmlWrap.classList.add("hidden");

  if (activeCodeCfg) {
    toggleBar.classList.remove("hidden");
    document.getElementById("codeLangBadge").textContent = activeCodeCfg.label;
    document.getElementById("codeEditor").value = activeCodeCfg.starter;
    const outBox = document.getElementById("codeOutput");
    outBox.textContent = `Ready! Write ${activeCodeCfg.label} code above and click "Run Code".`;
    outBox.classList.remove("error");
    if (activeCodeCfg.language === "html") {
      renderHtmlPreview(activeCodeCfg.starter);
    }
    setCenterView("code");
  } else {
    toggleBar.classList.add("hidden");
    setCenterView("sim");
  }

  if (exps.length > 0) loadExperiment(exps[initialIdx]);
  loadChatHistory(lab.slug);
}

function renderHtmlPreview(rawHtml) {
  const htmlWrap = document.getElementById("htmlPreviewWrap");
  const htmlPrev = document.getElementById("htmlPreview");
  const outBox = document.getElementById("codeOutput");
  if (!htmlWrap || !htmlPrev) return;

  htmlWrap.classList.remove("hidden");
  outBox.classList.remove("error");
  outBox.textContent = "Rendered live in Live Preview above. (console.log & errors appear here)";

  const bridge = `<script>
    (function(){
      const send = (type, args) => {
        try {
          parent.postMessage({ __simuLog: true, type, text: args.map(a => typeof a === "object" ? JSON.stringify(a) : String(a)).join(" ") }, "*");
        } catch(e){}
      };
      const origLog = console.log, origErr = console.error, origWarn = console.warn;
      console.log = (...a) => { send("log", a); origLog.apply(console, a); };
      console.warn = (...a) => { send("warn", a); origWarn.apply(console, a); };
      console.error = (...a) => { send("error", a); origErr.apply(console, a); };
      window.addEventListener("error", (e) => send("error", [e.message || "Runtime error"]));
    })();
  <\/script>`;

  const injected = /<head[^>]*>/i.test(rawHtml)
    ? rawHtml.replace(/<head[^>]*>/i, (m) => m + bridge)
    : bridge + rawHtml;

  htmlPrev.srcdoc = injected;
}

window.addEventListener("message", (ev) => {
  if (!ev.data || !ev.data.__simuLog) return;
  const outBox = document.getElementById("codeOutput");
  if (!outBox) return;
  if (outBox.textContent.startsWith("Rendered live in")) outBox.textContent = "";
  if (ev.data.type === "error") outBox.classList.add("error");
  const prefix = ev.data.type === "error" ? "[ERROR] " : (ev.data.type === "warn" ? "[WARN] " : "> ");
  outBox.textContent += (outBox.textContent ? "\n" : "") + prefix + ev.data.text;
});

async function runCode() {
  if (!activeCodeCfg) return;
  const code = document.getElementById("codeEditor").value;
  const outBox = document.getElementById("codeOutput");
  const sqlWrap = document.getElementById("sqlTableWrap");
  const runBtn = document.getElementById("runCodeBtn");

  sqlWrap.classList.add("hidden");
  outBox.classList.remove("error");

  if (activeCodeCfg.language === "html") {
    renderHtmlPreview(code);
    saveCurrentProgress(null, true);
    return;
  }

  runBtn.disabled = true;
  outBox.textContent = "Running...";
  try {
    const res = await fetch("/api/code/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ language: activeCodeCfg.language, code }),
    });
    const data = await res.json();

    if (data.table && data.table.columns) {
      const ths = data.table.columns.map((c) => `<th>${c}</th>`).join("");
      const trs = data.table.rows
        .map((r) => `<tr>${r.map((v) => `<td>${v}</td>`).join("")}</tr>`)
        .join("");
      sqlWrap.innerHTML = `<table class="sql-table"><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table>`;
      sqlWrap.classList.remove("hidden");
    }

    if (data.stderr) {
      outBox.classList.add("error");
      outBox.textContent = (data.stdout ? data.stdout + "\n" : "") + data.stderr;
    } else {
      outBox.textContent = data.stdout || "(No output printed)";
    }
    saveCurrentProgress(null, true);
  } catch {
    outBox.classList.add("error");
    outBox.textContent = "Could not reach /api/code/run. Is the FastAPI server running?";
  } finally {
    runBtn.disabled = false;
  }
}

function reviewCodeWithAI() {
  if (!activeCodeCfg || !activeLab) return;
  const panel = document.getElementById("tutorPanel");
  if (panel.classList.contains("hidden")) {
    document.getElementById("toggleTutorBtn").click();
  }
  const code = document.getElementById("codeEditor").value.trim();
  const prompt = `Please review my ${activeCodeCfg.label} code for "${activeLab.title}", explain its output step-by-step, and suggest any fixes or improvements:\n\n${code}`;
  document.getElementById("chatInput").value = prompt;
  document.getElementById("chatForm").dispatchEvent(new Event("submit"));
}

async function loadExperiment(exp) {
  activeExp = exp;
  currentStep = 1;
  currentInputs = {};

  document.getElementById("labTheory").textContent = exp.theory || activeLab.theory;

  let saved = null;
  if (window.simuAuth && window.simuAuth.isLoggedIn()) {
    saved = await window.simuAuth.getSavedProgress(activeLab.slug, exp.id);
  }

  if (saved) {
    if (saved.current_step >= 1) currentStep = saved.current_step;
    if (saved.saved_code && activeCodeCfg) {
      document.getElementById("codeEditor").value = saved.saved_code;
      if (activeCodeCfg.language === "html") {
        renderHtmlPreview(saved.saved_code);
      }
    }
  }

  const savedInputs = saved?.saved_inputs || {};
  const container = document.getElementById("controlsContainer");
  container.innerHTML = "";

  (exp.controls || []).forEach((ctrl) => {
    const startVal = savedInputs[ctrl.key] !== undefined ? savedInputs[ctrl.key] : ctrl.default;
    currentInputs[ctrl.key] = startVal;

    const group = document.createElement("div");
    group.className = "control-group";
    group.innerHTML = `
      <label>
        <span>${ctrl.label}</span>
        <strong id="val-${ctrl.key}">${startVal}</strong>
      </label>
      <input type="range" min="${ctrl.min}" max="${ctrl.max}" step="${ctrl.step}" value="${startVal}" />
    `;

    const slider = group.querySelector("input");
    slider.addEventListener("input", (e) => {
      const val = parseFloat(e.target.value);
      currentInputs[ctrl.key] = val;
      document.getElementById(`val-${ctrl.key}`).textContent = val;
      runSimulation(true);
    });

    container.appendChild(group);
  });

  renderStep();
  await runSimulation(false);
  if (!saved && window.simuAuth && window.simuAuth.isLoggedIn()) {
    saveCurrentProgress("in_progress", false);
  }
}

function getActiveSteps() {
  return activeExp?.steps || activeLab?.steps || [];
}

function renderStep() {
  const steps = getActiveSteps();
  const stepObj = steps.find((s) => s.step_number === currentStep);
  const stepCard = document.getElementById("stepCard");
  const hintText = document.getElementById("hintText");
  const stepStatus = document.getElementById("stepStatus");
  hintText.classList.add("hidden");
  stepStatus.classList.add("hidden");

  if (stepObj) {
    stepCard.innerHTML = `<strong>STEP ${stepObj.step_number} OF ${steps.length}</strong><br>${stepObj.instruction}`;
    hintText.textContent = `Hint: ${stepObj.hint}`;
  } else {
    stepCard.innerHTML = `<strong>Complete!</strong><br>Switch to the next experiment on the left or return to your Dashboard.`;
  }
}

async function runSimulation(shouldSave = true) {
  const response = await fetch("/api/simulate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      lab_slug: activeLab.slug,
      experiment_id: activeExp?.id || null,
      inputs: currentInputs,
      current_step: currentStep,
    }),
  });

  const universalState = await response.json();
  lastUniversalState = universalState;

  lastPlotData = universalState.plot_data;
  if (typeof window.updateInteractiveLab3D === "function") {
    window.updateInteractiveLab3D(activeLab, activeExp, currentInputs, universalState);
  }
  if (!document.getElementById("simView").classList.contains("hidden")) {
    renderSimulationCanvas(document.getElementById("simCanvas"), lastPlotData);
  }

  const outputsGrid = document.getElementById("outputsGrid");
  outputsGrid.innerHTML = "";
  Object.entries(universalState.outputs).forEach(([key, val]) => {
    const card = document.createElement("div");
    card.className = "metric-card";
    card.innerHTML = `<small>${key.replaceAll("_", " ").toUpperCase()}</small><strong>${val}</strong>`;
    outputsGrid.appendChild(card);
  });

  const anomalyBox = document.getElementById("anomalyBox");
  if (universalState.anomalies.length > 0) {
    anomalyBox.textContent = "⚠ " + universalState.anomalies.join(" ");
    anomalyBox.classList.remove("hidden");
  } else {
    anomalyBox.classList.add("hidden");
  }

  const stepStatus = document.getElementById("stepStatus");
  if (universalState.step_completed) stepStatus.classList.remove("hidden");
  else stepStatus.classList.add("hidden");

  const displayState = {
    ...universalState,
    plot_data: universalState.plot_data?.chart_type
      ? `[${universalState.plot_data.chart_type} data]`
      : {},
  };
  document.getElementById("jsonViewer").textContent = JSON.stringify(displayState, null, 2);

  if (shouldSave) {
    saveCurrentProgress(null, false);
  }
}

function appendChatMessage(role, text) {
  const box = document.getElementById("chatMessages");
  const div = document.createElement("div");
  div.className = `chat-msg ${role}`;
  div.textContent = text;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

async function loadChatHistory(labSlug) {
  const box = document.getElementById("chatMessages");
  box.innerHTML = "";
  try {
    const res = await fetch(`/api/tutor/history/${labSlug}`, {
      headers: getAuthHeaders(),
    });
    const history = await res.json();
    if (history.length === 0) {
      appendChatMessage(
        "assistant",
        "Hi! I can see your active experiment, sliders, outputs, and warnings. Ask for a hint or click 'Review with AI' on any coding lab."
      );
      return;
    }
    history.forEach((m) => appendChatMessage(m.role, m.message));
  } catch {
    appendChatMessage("assistant", "Ask me anything about your current experiment readings.");
  }
}

document.getElementById("chatForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("chatInput");
  const sendBtn = document.getElementById("chatSendBtn");
  const badge = document.getElementById("tutorModeBadge");
  const message = input.value.trim();
  if (!message || !activeLab || !lastUniversalState) return;

  appendChatMessage("user", message);
  input.value = "";
  sendBtn.disabled = true;

  try {
    const res = await fetch("/api/tutor/chat", {
      method: "POST",
      headers: getAuthHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify({
        lab_slug: activeLab.slug,
        message,
        state: lastUniversalState,
      }),
    });
    const data = await res.json();
    appendChatMessage("assistant", data.reply);

    if (data.mode === "groq") {
      badge.textContent = "● GROQ AI";
    } else if (data.mode === "gemini") {
      badge.textContent = "● GEMINI AI";
    } else {
      badge.textContent = "● LOCAL GUIDE";
    }
  } catch {
    appendChatMessage("assistant", "Couldn't reach the tutor endpoint. Is the FastAPI server running?");
  } finally {
    sendBtn.disabled = false;
    input.focus();
  }
});

document.getElementById("hintBtn").addEventListener("click", () => {
  document.getElementById("hintText").classList.toggle("hidden");
});

document.getElementById("nextStepBtn").addEventListener("click", () => {
  const steps = getActiveSteps();
  if (currentStep <= steps.length) {
    currentStep++;
    renderStep();
    runSimulation(false);
    const done = currentStep > steps.length ? "completed" : "in_progress";
    saveCurrentProgress(done, true);
  }
});

initWorkbench();
