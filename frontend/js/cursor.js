/* =====================================================================
   AI-Assisted Interactive Engineering Simulation and Virtual Laboratory Platform — Interactive Mini-Bot Cursor
   - Smooth trailing drone/bot head with velocity tilt
   - Context-aware modes: idle, pointer/card, button, CAD crosshair, text
   - Click pulse ripple & live X/Y coordinates on simulation scope
   - Automatically disabled on touch devices
   ===================================================================== */

(function () {
  const isTouch = window.matchMedia("(pointer: coarse)").matches;
  if (isTouch) return;

  document.body.classList.add("bot-cursor-enabled");

  // Main bot cursor container
  const cursor = document.createElement("div");
  cursor.className = "bot-cursor";
  cursor.setAttribute("aria-hidden", "true");
  cursor.innerHTML = `
    <div class="bot-ring"></div>
    <div class="bot-avatar">
      <svg viewBox="0 0 32 32" width="24" height="24" fill="none">
        <!-- Antenna -->
        <line x1="16" y1="3" x2="16" y2="8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        <circle class="bot-antenna-tip" cx="16" cy="2.6" r="2" fill="currentColor"/>
        <!-- Head shell -->
        <rect x="6" y="8.5" width="20" height="15" rx="5" fill="#0d1b2a" stroke="currentColor" stroke-width="2"/>
        <!-- Side ears -->
        <rect x="3" y="13" width="2.5" height="6" rx="1.2" fill="currentColor"/>
        <rect x="26.5" y="13" width="2.5" height="6" rx="1.2" fill="currentColor"/>
        <!-- Glowing visor eyes -->
        <circle class="bot-eye left" cx="12.2" cy="15.8" r="2.1" fill="currentColor"/>
        <circle class="bot-eye right" cx="19.8" cy="15.8" r="2.1" fill="currentColor"/>
        <!-- Tiny status smile/bar -->
        <line class="bot-mouth" x1="12.5" y1="20" x2="19.5" y2="20" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
      </svg>
    </div>
    <span class="bot-badge"></span>
  `;

  // Crisp inner pointer dot for exact pixel precision
  const dot = document.createElement("div");
  dot.className = "bot-dot";
  dot.setAttribute("aria-hidden", "true");

  document.body.appendChild(dot);
  document.body.appendChild(cursor);

  const badge = cursor.querySelector(".bot-badge");

  let mx = window.innerWidth / 2;
  let my = window.innerHeight / 2;
  let bx = mx;
  let by = my;
  let visible = false;
  let lastMoveTime = Date.now();
  let mode = "idle";

  // Periodically blink bot eyes subtly when idle
  setInterval(() => {
    if (!visible || mode === "text") return;
    cursor.classList.add("blink");
    setTimeout(() => cursor.classList.remove("blink"), 150);
  }, 3600);

  function setMode(newMode, label = "") {
    if (mode !== newMode) {
      cursor.classList.remove("is-hover", "is-card", "is-canvas", "is-text", "is-run");
      if (newMode === "hover") cursor.classList.add("is-hover");
      if (newMode === "card") cursor.classList.add("is-card");
      if (newMode === "canvas") cursor.classList.add("is-canvas");
      if (newMode === "text") cursor.classList.add("is-text");
      if (newMode === "run") cursor.classList.add("is-run");
      mode = newMode;
    }
    if (label) {
      badge.textContent = label;
      badge.classList.add("show");
    } else {
      badge.textContent = "";
      badge.classList.remove("show");
    }
  }

  function inspectTarget(el, clientX, clientY) {
    if (!el) return setMode("idle");

    if (el.closest("#codeEditor, input[type='text'], textarea, .json-box")) {
      return setMode("text");
    }

    const canvas = el.closest("#simCanvas");
    if (canvas) {
      const r = canvas.getBoundingClientRect();
      const px = Math.round(((clientX - r.left) / r.width) * 100);
      const py = Math.round(((clientY - r.top) / r.height) * 100);
      return setMode("canvas", `X:${px}% Y:${py}%`);
    }

    if (el.closest("#runCodeBtn")) {
      return setMode("run", "RUN");
    }

    if (el.closest("#aiReviewCodeBtn, #toggleTutorBtn, #chatSendBtn")) {
      return setMode("hover", "AI");
    }

    const card = el.closest(".lab-card-3d");
    if (card) {
      return setMode("card", "OPEN");
    }

    if (el.closest("button, a, .chip, .year-card, .exp-item, .toggle-btn, input[type='range']")) {
      return setMode("hover");
    }

    return setMode("idle");
  }

  window.addEventListener("mousemove", (e) => {
    mx = e.clientX;
    my = e.clientY;
    lastMoveTime = Date.now();

    if (!visible) {
      visible = true;
      cursor.classList.add("visible");
      dot.classList.add("visible");
      bx = mx;
      by = my;
    }

    dot.style.transform = `translate3d(${mx}px, ${my}px, 0)`;
    inspectTarget(e.target, mx, my);
  });

  window.addEventListener("mouseleave", () => {
    visible = false;
    cursor.classList.remove("visible");
    dot.classList.remove("visible");
  });

  window.addEventListener("mousedown", (e) => {
    cursor.classList.add("is-down");
    const ripple = document.createElement("div");
    ripple.className = "bot-ripple";
    ripple.style.left = `${e.clientX}px`;
    ripple.style.top = `${e.clientY}px`;
    document.body.appendChild(ripple);
    setTimeout(() => ripple.remove(), 480);
  });

  window.addEventListener("mouseup", () => {
    cursor.classList.remove("is-down");
  });

  function animate() {
    // Smooth trailing spring follow
    const dx = mx - bx;
    const dy = my - by;
    bx += dx * 0.22;
    by += dy * 0.22;

    // Gentle tilt into horizontal movement
    const tilt = Math.max(-18, Math.min(18, dx * 0.65));
    const offsetX = mode === "canvas" ? 0 : 18;
    const offsetY = mode === "canvas" ? 0 : 18;

    cursor.style.transform = `translate3d(${bx + offsetX}px, ${by + offsetY}px, 0)`;
    const avatar = cursor.querySelector(".bot-avatar");
    if (avatar) {
      avatar.style.transform = `rotate(${tilt}deg)`;
    }

    requestAnimationFrame(animate);
  }
  requestAnimationFrame(animate);
})();
