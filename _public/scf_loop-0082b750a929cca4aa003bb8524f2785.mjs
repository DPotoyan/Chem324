// The self-consistent field loop, one cycle at a time: two electrons in one 1s orbital around a nucleus of charge Z
// (the hydride ion, helium, the lithium ion).
//
// Atomic units inside, electron volts on screen. The radial equation for u = r R is solved on the grid of the lecture
// page (dr = 0.01 a_0, 3000 points): lowest level by Sturm bisection, orbital by inverse iteration. One cycle:
//   1. the cloud that goes IN, a radial distribution P_in(r), gives the potential J(r) = (charge inside r)/r +
//      (potential of the shells outside r), with trapezoid end corrections;
//   2. the orbital is solved in -Z/r + J(r): the cloud that comes OUT, P_out(r) = u^2;
//   3. the next cycle uses P_out, or half P_in and half P_out when mixing is on.
// The energy shown is that of the atom with both electrons in the orbital that came out,
// E = 2 (eps - <J_in>) + <J_out>, an upper bound to the Hartree-Fock energy at every cycle.
// The loop is self-consistent when less than 0.02% of the cloud that came out lies somewhere else than the cloud that
// went in. For the hydride ion the plain loop never settles; with mixing it does.
//
// anywidget shape, export default { render({ model, el }) }, reading only model.get. No dependencies.
// Model keys, optional: fontSize (CSS size), ion ("H-", "He", "Li+"), mix (true or false), start ("none" or "wide"),
// status and note (false hides the verdict line or the description), extras (false hides the first-guess and mixing
// controls, for a slide; the hydride ion then mixes on its own, so that every ion settles).

const TEAL = "#107895", CARDINAL = "#C8102E", ORANGE = "#e07b00";
const SVGNS = "http://www.w3.org/2000/svg";
const N = 3000, DR = 0.01, EV = 27.2114, MAXCYC = 16, TOL = 0.0002;

const IONS = {
  "H-": { Z: 1, damp: true, label: "H<sup>−</sup>", name: "the hydride ion", exact: -14.36, rmax: 10, erange: [-14.8, -9.6], ticks: [-14, -13, -12, -11, -10] },
  "He": { Z: 2, label: "He", name: "helium", exact: -79.01, rmax: 4, erange: [-79.6, -74.2], ticks: [-79, -78, -77, -76, -75] },
  "Li+": { Z: 3, label: "Li<sup>+</sup>", name: "the lithium ion", exact: -198.09, rmax: 2.5, erange: [-198.7, -193.2], ticks: [-198, -197, -196, -195, -194] },
};
const STARTS = { none: "no cloud", wide: "a cloud too wide" };

const R = new Float64Array(N);
for (let i = 0; i < N; i++) R[i] = (i + 1) * DR;

// potential of a round cloud with radial distribution P(r)
function cloudPotential(P) {
  const J = new Float64Array(N);
  let inside = 0;
  for (let i = 0; i < N; i++) { inside += P[i]; J[i] = (inside - 0.5 * P[i]) * DR / R[i]; }
  let outside = 0;
  for (let i = N - 1; i >= 0; i--) { const q = P[i] / R[i]; outside += q; J[i] += (outside - 0.5 * q) * DR; }
  return J;
}

// lowest state of -1/2 u'' + (-Z/r + J) u = eps u on the grid: { eps, P } with P = u^2 normalized
function solveOrbital(Z, J) {
  const d = new Float64Array(N), off = -0.5 / (DR * DR), e2 = off * off;
  for (let i = 0; i < N; i++) d[i] = 1 / (DR * DR) - Z / R[i] + J[i];
  const below = (lam) => {                                           // true if at least one level lies below lam
    let q = d[0] - lam;
    if (q < 0) return true;
    for (let i = 1; i < N; i++) { q = d[i] - lam - e2 / (q === 0 ? 1e-300 : q); if (q < 0) return true; }
    return false;
  };
  let a = -0.5 * Z * Z - 1, b = 1;
  for (let it = 0; it < 52; it++) { const m = 0.5 * (a + b); if (below(m)) b = m; else a = m; }
  const eps = 0.5 * (a + b), sig = eps - 1e-9, cp = new Float64Array(N), dp = new Float64Array(N);
  let y = new Float64Array(N).fill(1);
  for (let it = 0; it < 3; it++) {
    let m = d[0] - sig;
    cp[0] = off / m; dp[0] = y[0] / m;
    for (let i = 1; i < N; i++) { m = d[i] - sig - off * cp[i - 1]; cp[i] = off / m; dp[i] = (y[i] - off * dp[i - 1]) / m; }
    const z = new Float64Array(N);
    z[N - 1] = dp[N - 1];
    for (let i = N - 2; i >= 0; i--) z[i] = dp[i] - cp[i] * z[i + 1];
    let nrm = 0;
    for (let i = 0; i < N; i++) nrm += z[i] * z[i] * DR;
    nrm = Math.sqrt(nrm);
    for (let i = 0; i < N; i++) y[i] = Math.abs(z[i]) / nrm;
  }
  const P = new Float64Array(N);
  for (let i = 0; i < N; i++) P[i] = y[i] * y[i];
  return { eps, P };
}

function startCloud(Z, start) {                                      // "wide": an exponential with a third of the charge
  const P = new Float64Array(N);
  if (start !== "wide") return P;
  const z = Z / 3;
  for (let i = 0; i < N; i++) P[i] = 4 * z * z * z * R[i] * R[i] * Math.exp(-2 * z * R[i]);
  return P;
}

// one cycle: in goes the cloud Pin, out come the orbital energy, the cloud, the energy of the atom (hartree) and the
// fraction of the cloud that moved
function cycle(Z, Pin) {
  const Jin = cloudPotential(Pin), { eps, P } = solveOrbital(Z, Jin), Jout = cloudPotential(P);
  let jin = 0, jout = 0, moved = 0;
  for (let i = 0; i < N; i++) { jin += P[i] * Jin[i] * DR; jout += P[i] * Jout[i] * DR; moved += Math.abs(P[i] - Pin[i]) * DR; }
  return { eps, P, E: 2 * (eps - jin) + jout, moved: 0.5 * moved };
}

function runLoop(Z, { mix = false, start = "none", cycles = MAXCYC } = {}) {
  let Pin = startCloud(Z, start);
  const out = [];
  for (let k = 0; k < cycles; k++) {
    const c = cycle(Z, Pin);
    out.push(c);
    if (c.moved < TOL) break;
    const next = new Float64Array(N);
    for (let i = 0; i < N; i++) next[i] = mix ? 0.5 * (Pin[i] + c.P[i]) : c.P[i];
    Pin = next;
  }
  return out;
}

const W = 1000, H = 372, AL = 30, AR = 452, PT = 26, PB = 314, BL = 590, BR = 978;

const CSS = `
.sc-root { --sc-fg: #212529; --sc-muted: #6c757d; --sc-border: #ced4da; --sc-btn: #f8f9fa; --sc-card: #ffffff;
  --sc-teal: ${TEAL}; --sc-orange: ${ORANGE}; --sc-red: ${CARDINAL}; --sc-on: #e7f1f4;
  color: var(--sc-fg); background: var(--sc-card); border: 1px solid var(--sc-border); border-radius: 10px;
  padding: 0.7em 1em; text-align: left; line-height: 1.4; letter-spacing: normal; font-family: inherit;
  box-sizing: border-box; max-width: 100%; margin: 0.6em 0 1.2em; }
.sc-root.sc-dark { --sc-fg: #e9ecef; --sc-muted: #adb5bd; --sc-border: #495057; --sc-btn: #2b3035; --sc-card: #1e2125;
  --sc-teal: #45a9c6; --sc-orange: #f59f3a; --sc-red: #f05d6f; --sc-on: #1f3a44; }
.sc-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4em 1.3em; margin: 0 0 0.3em; }
.sc-group { display: flex; flex-wrap: wrap; align-items: center; gap: 0.35em; }
.sc-lab { color: var(--sc-muted); margin-right: 0.1em; }
.sc-btn { font: inherit; color: var(--sc-fg); background: var(--sc-btn); border: 1px solid var(--sc-border);
  border-radius: 999px; padding: 0.12em 0.75em; cursor: pointer; line-height: 1.5; margin: 0; }
.sc-btn:hover { border-color: ${TEAL}; }
.sc-btn:disabled { opacity: 0.45; cursor: default; }
.sc-btn.sc-active { border-color: var(--sc-teal); background: var(--sc-on); font-weight: 600; }
.sc-btn.sc-go { border-color: var(--sc-teal); font-weight: 600; }
.sc-plot { display: block; width: 100%; height: auto; }
.sc-plot text { font-family: inherit; fill: var(--sc-fg); }
.sc-status { font-weight: 600; margin: 0.2em 0 0; min-height: 2.8em; }
.sc-note { color: var(--sc-muted); }
`;

function svg(tag, attrs, parent) {
  const e = document.createElementNS(SVGNS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
function html(tag, cls, parent, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
// text with subscripts written as _{...}: SVG has no <sub>
function rich(t, str) {
  t.textContent = "";
  str.split(/(_\{[^}]*\})/).forEach((part) => {
    if (!part) return;
    const ts = document.createElementNS(SVGNS, "tspan"), isSub = part.startsWith("_{");
    ts.textContent = isSub ? part.slice(2, -1) : part;
    if (isSub) { ts.setAttribute("dy", "0.3em"); ts.setAttribute("font-size", "75%"); }
    else if (t.lastChild && t.lastChild.getAttribute("dy") === "0.3em") ts.setAttribute("dy", "-0.225em");
    t.appendChild(ts);
  });
}
const num = (v, n = 2) => v.toFixed(n).replace("-", "−");

function render({ model, el }) {
  const get = (k, d) => { try { const v = model.get(k); return v === undefined || v === null ? d : v; } catch (e) { return d; } };

  const style = html("style", null, el); style.textContent = CSS;
  const root = html("div", "sc-root", el);
  root.setAttribute("data-prevent-swipe", "");
  root.style.fontSize = get("fontSize", "15px");

  let ion = IONS[get("ion", "He")] ? get("ion", "He") : "He";
  let start = STARTS[get("start", "none")] ? get("start", "none") : "none";
  let mix = get("mix", false) === true;
  const extras = get("extras", true) !== false;
  const mixing = () => (extras ? mix : IONS[ion].damp === true);
  let Pin = null, hist = [], timer = null;
  const limit = {};                                                  // converged energy of each ion on this grid, eV

  const controls = html("div", "sc-controls", root);
  const group = (label) => { const g = html("div", "sc-group", controls); if (label) html("span", "sc-lab", g, label); return g; };
  const button = (parent, label, fn, cls = "sc-btn") => {
    const b = html("button", cls, parent); b.type = "button"; b.innerHTML = label;
    b.addEventListener("click", () => { b.blur(); fn(); });
    return b;
  };
  const gIon = group(""), ionBtn = {};
  Object.keys(IONS).forEach((k) => { ionBtn[k] = button(gIon, IONS[k].label, () => { ion = k; reset(); }); });
  const gStart = group("first guess:"), startBtn = {};
  Object.keys(STARTS).forEach((k) => { startBtn[k] = button(gStart, STARTS[k], () => { start = k; reset(); }); });
  const gMix = group("");
  const mixBtn = button(gMix, "mix: half old cloud, half new", () => { mix = !mix; reset(); });
  if (!extras) { gStart.style.display = "none"; gMix.style.display = "none"; }
  const gGo = group("");
  const stepBtn = button(gGo, "+1 cycle", () => { stop(); step(); }, "sc-btn sc-go");
  const runBtn = button(gGo, "run", () => { if (timer) stop(); else run(); }, "sc-btn sc-go");
  button(gGo, "reset", () => reset());

  const plot = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "sc-plot", role: "img",
    "aria-label": "the cloud that goes into a cycle and the orbital that comes out, beside the energy of the atom after each cycle" }, root);
  const lab = (x, y, s, o = {}) => { const t = svg("text", Object.assign({ x, y, "font-size": 16.5 }, o), plot); rich(t, String(s)); return t; };
  const muted = "fill: var(--sc-muted)";

  // left: the two clouds
  svg("line", { x1: AL, x2: AR, y1: PB, y2: PB, stroke: "var(--sc-muted)" }, plot);
  const xTicks = svg("g", {}, plot);
  lab((AL + AR) / 2, PB + 42, "distance from the nucleus r (a_{0})", { "text-anchor": "middle", style: muted });
  const pOutFill = svg("path", { fill: "var(--sc-teal)", "fill-opacity": 0.16, stroke: "none" }, plot);
  const pIn = svg("path", { fill: "none", stroke: "var(--sc-orange)", "stroke-width": 2.6, "stroke-dasharray": "8 5" }, plot);
  const pOut = svg("path", { fill: "none", stroke: "var(--sc-teal)", "stroke-width": 3 }, plot);
  svg("line", { x1: AR - 318, x2: AR - 284, y1: PT + 10, y2: PT + 10, stroke: "var(--sc-orange)", "stroke-width": 2.6, "stroke-dasharray": "8 5" }, plot);
  lab(AR - 276, PT + 15.5, "in: the cloud that makes the field", { style: "fill: var(--sc-orange)", "font-weight": 600 });
  svg("line", { x1: AR - 318, x2: AR - 284, y1: PT + 36, y2: PT + 36, stroke: "var(--sc-teal)", "stroke-width": 3 }, plot);
  lab(AR - 276, PT + 41.5, "out: the orbital solved in it", { style: "fill: var(--sc-teal)", "font-weight": 600 });
  const cycleLab = lab(AR - 4, PT + 82, "", { "text-anchor": "end", "font-size": 21, "font-weight": 600 });
  const movedLab = lab(AR - 4, PT + 106, "", { "text-anchor": "end", style: muted });

  // right: the energy after each cycle
  svg("line", { x1: BL, x2: BL, y1: PT, y2: PB, stroke: "var(--sc-muted)" }, plot);
  svg("line", { x1: BL, x2: BR, y1: PB, y2: PB, stroke: "var(--sc-muted)" }, plot);
  lab((BL + BR) / 2, PB + 42, "cycle", { "text-anchor": "middle", style: muted });
  lab(BL + 8, PT - 8, "energy of the atom (eV)", { style: muted });
  const axes = svg("g", {}, plot), refs = svg("g", {}, plot);
  const trace = svg("path", { fill: "none", stroke: "var(--sc-teal)", "stroke-width": 1.8 }, plot);
  const dots = svg("g", {}, plot);

  const status = html("div", "sc-status", root);
  if (get("status", true) === false) status.style.display = "none";
  const note = html("div", "sc-note", root);
  if (get("note", true) === false) note.style.display = "none";
  note.textContent = "Two electrons in one 1s orbital. Each cycle builds the field from the cloud that went in, solves for the orbital " +
    "in that field, and hands the new cloud on. Solved on a radial grid.";

  function curve(P, rmax, ymax, close) {
    const X = (r) => AL + r / rmax * (AR - AL), Y = (p) => PB - Math.min(p / ymax, 1.05) * (PB - PT - 8);
    let d = `M${AL},${PB}`;
    const stepI = Math.max(1, Math.round(rmax / DR / 300));
    for (let i = stepI - 1; R[i] <= rmax && i < N; i += stepI) d += "L" + X(R[i]).toFixed(1) + "," + Y(P[i]).toFixed(1);
    return close ? d + `L${AR},${PB}Z` : d;
  }

  function draw() {
    const I = IONS[ion], last = hist[hist.length - 1];
    const ymax = 0.64 * I.Z;                                         // a 1s orbital of charge Z peaks at 0.54 Z
    const shownIn = last ? last.Pin : Pin;
    pIn.setAttribute("d", curve(shownIn, I.rmax, ymax, false));
    pOut.setAttribute("d", last ? curve(last.P, I.rmax, ymax, false) : "");
    pOutFill.setAttribute("d", last ? curve(last.P, I.rmax, ymax, true) : "");
    rich(cycleLab, last ? `cycle ${hist.length - 1}` : "ready");
    rich(movedLab, last ? (last.moved < TOL ? "out = in" : `${(100 * last.moved).toFixed(last.moved < 0.0995 ? 1 : 0)}% of the cloud moved`) : "");

    // energy trace
    const [e0, e1] = I.erange, nx = Math.max(8, hist.length - 1);
    const XB = (k) => BL + 22 + k / nx * (BR - BL - 205), YB = (e) => PB - (e - e0) / (e1 - e0) * (PB - PT);
    let d = "";
    dots.innerHTML = "";
    hist.forEach((h, k) => {
      const e = EV * h.E, off = e > e1, y = YB(Math.min(e, e1));
      d += (k ? "L" : "M") + XB(k).toFixed(1) + "," + y.toFixed(1);
      if (off) svg("path", { d: `M${XB(k) - 7},${y + 12}L${XB(k) + 7},${y + 12}L${XB(k)},${y}Z`, fill: "var(--sc-card)", stroke: "var(--sc-teal)", "stroke-width": 2 }, dots);
      else svg("circle", { cx: XB(k), cy: y, r: k === hist.length - 1 ? 7 : 5, fill: k === hist.length - 1 ? "var(--sc-red)" : "var(--sc-teal)" }, dots);
    });
    trace.setAttribute("d", d);
    axes.innerHTML = "";
    const add = (x, y, s, o) => { const t = svg("text", Object.assign({ x, y, "font-size": 16.5 }, o), axes); rich(t, String(s)); return t; };
    I.ticks.forEach((e) => {
      svg("line", { x1: BL - 6, x2: BL, y1: YB(e), y2: YB(e), stroke: "var(--sc-muted)" }, axes);
      add(BL - 10, YB(e) + 5.5, num(e, 0), { "text-anchor": "end", style: muted });
    });
    const every = nx <= 8 ? 1 : nx <= 16 ? 2 : 4;
    for (let k = 0; k <= nx; k += every) {
      svg("line", { x1: XB(k), x2: XB(k), y1: PB, y2: PB + 6, stroke: "var(--sc-muted)" }, axes);
      add(XB(k), PB + 22, k, { "text-anchor": "middle", style: muted });
    }
    xTicks.innerHTML = "";
    const dx = I.rmax > 5 ? 2 : I.rmax > 3 ? 1 : 0.5;
    for (let r = 0; r <= I.rmax + 1e-9; r += dx) {
      const x = AL + r / I.rmax * (AR - AL);
      svg("line", { x1: x, x2: x, y1: PB, y2: PB + 6, stroke: "var(--sc-muted)" }, xTicks);
      const t = svg("text", { x, y: PB + 22, "font-size": 16.5, "text-anchor": "middle", style: muted }, xTicks); t.textContent = dx < 1 ? r.toFixed(1) : r;
    }
    refs.innerHTML = "";
    const ref = (e, col, text, above) => {
      svg("line", { x1: BL, x2: BR, y1: YB(e), y2: YB(e), stroke: col, "stroke-width": 1.4, "stroke-dasharray": "7 5" }, refs);
      const t = svg("text", { x: BR - 2, y: YB(e) + (above ? -7 : 19), "font-size": 16.5, "text-anchor": "end", style: `fill: ${col}` }, refs);
      t.textContent = text;
    };
    ref(limit[ion], "var(--sc-orange)", `Hartree-Fock ${num(limit[ion])}`, true);
    if (ion === "H-") {
      svg("line", { x1: BL, x2: BR, y1: YB(-13.61), y2: YB(-13.61), stroke: "var(--sc-muted)", "stroke-width": 1.4, "stroke-dasharray": "2 4" }, refs);
      const t = svg("text", { x: BL + 8, y: YB(-13.61) + 19, "font-size": 16.5, style: muted }, refs); t.textContent = "H atom + free electron −13.61";
    }
    ref(I.exact, "var(--sc-fg)", `exact ${num(I.exact)}`, ion !== "H-");

    Object.keys(IONS).forEach((k) => ionBtn[k].classList.toggle("sc-active", k === ion));
    Object.keys(STARTS).forEach((k) => startBtn[k].classList.toggle("sc-active", k === start));
    mixBtn.classList.toggle("sc-active", mixing());
    const done = !!last && last.moved < TOL, full = hist.length >= MAXCYC;
    stepBtn.disabled = done || full;
    runBtn.disabled = done || full;
    runBtn.textContent = timer ? "pause" : "run";

    // verdict
    let txt;
    if (!last) {
      txt = `${I.name[0].toUpperCase()}${I.name.slice(1)}, nuclear charge ${I.Z}. ` + (start === "none"
        ? "First guess: no cloud at all, so the first orbital is that of one electron alone with the nucleus."
        : "First guess: a cloud spread too far out.");
    } else {
      const head = `Cycle ${hist.length - 1}: orbital energy ${num(EV * last.eps)} eV, atom ${num(EV * last.E)} eV. `;
      const n = hist.length, jumping = !mixing() && n >= 5 && last.moved > 0.2 && Math.abs(hist[n - 1].E - hist[n - 3].E) * EV < 0.3;
      if (done && ion === "H-") txt = head + "Self-consistent, but above a hydrogen atom plus a free electron (−13.61 eV): " +
        "Hartree-Fock says the ion should fall apart. Correlation holds it together (exact −14.36 eV).";
      else if (done) txt = head + `Self-consistent: the orbital that came out is the cloud that went in. The exact energy, ${num(I.exact)} eV, is lower still.`;
      else if (jumping) txt = head + "The loop jumps between a tight orbital and a spread-out one and never settles. Turn on mixing: half old cloud, half new.";
      else if (full) txt = head + "Not settled after 16 cycles.";
      else txt = head + `${(100 * last.moved).toFixed(last.moved < 0.0995 ? 1 : 0)}% of the cloud that came out lies elsewhere than the cloud that went in: go around again.`;
    }
    status.innerHTML = txt;
  }

  function step() {
    if (hist.length >= MAXCYC || (hist.length && hist[hist.length - 1].moved < TOL)) return false;
    const c = cycle(IONS[ion].Z, Pin);
    c.Pin = Pin;
    hist.push(c);
    const next = new Float64Array(N);
    const half = mixing();
    for (let i = 0; i < N; i++) next[i] = half ? 0.5 * (Pin[i] + c.P[i]) : c.P[i];
    Pin = next;
    draw();
    return c.moved >= TOL && hist.length < MAXCYC;
  }
  function stop() { if (timer) { clearTimeout(timer); timer = null; draw(); } }
  function run() {
    const tick = () => { timer = null; if (step()) { timer = setTimeout(tick, 520); draw(); } };
    timer = setTimeout(tick, 60);
    draw();
  }
  function reset() {
    if (timer) { clearTimeout(timer); timer = null; }
    if (limit[ion] === undefined) {                                  // the converged answer on this grid, for the reference line
      const all = runLoop(IONS[ion].Z, { mix: true, cycles: 60 });
      limit[ion] = EV * all[all.length - 1].E;
    }
    Pin = startCloud(IONS[ion].Z, start);
    hist = [];
    draw();
  }

  const html0 = typeof document !== "undefined" ? document.documentElement : null;
  const syncDark = () => {
    const dark = !!html0 && html0.classList.contains("dark");
    if (dark !== root.classList.contains("sc-dark")) root.classList.toggle("sc-dark", dark);
  };
  const obs = html0 && typeof MutationObserver !== "undefined" ? new MutationObserver(syncDark) : null;
  if (obs) obs.observe(html0, { attributes: true, attributeFilter: ["class"] });

  reset();
  syncDark();
  if (get("autoplay", false) === true) run();
  return () => { if (obs) obs.disconnect(); if (timer) clearTimeout(timer); };
}

export default { render };
export { cloudPotential, solveOrbital, cycle, runLoop, IONS };
