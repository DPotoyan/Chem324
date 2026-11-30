// The linear variational method, live: pick a well, pick basis functions, and watch the matrices and the roots.
//
// Units: hbar = m = L = 1, so the box levels are n^2 pi^2 / 2 = 4.935, 19.74, ... Wells: a plain box, a box with a
// barrier of height V0 on its middle fifth (0.4 L to 0.6 L), and a box whose floor rises to the right, V = F x.
// Basis sets, each function NORMALIZED so that S has ones on its diagonal and H_nn is the energy of f_n alone:
//   "even"  f_k = [x (1 - x)]^k          symmetric polynomials (k = 1 is the parabola of the lecture example)
//   "poly"  f_k = x^k (1 - x)            polynomials of either symmetry
//   "sine"  f_n = sqrt(2) sin(n pi x)    the states of the empty box, orthonormal: S = 1
// H and S are built by Simpson quadrature on 2000 strips (the barrier's edges fall on grid points and get half
// weight). The generalized problem H c = E S c is solved by Cholesky reduction and Jacobi rotations. "Exact" is the
// same problem in 60 box states.
// Left: the well, the exact ground state (dashed), the basis functions (thin) and the best mixture (teal).
// Right: the matrices H and S (diagonal purple, off-diagonal orange, as in Lecture 3.5), then every root beside the
// exact level it bounds.
//
// anywidget shape, export default { render({ model, el }) }, reading only model.get. No dependencies.
// Model keys, optional: fontSize (CSS size), well ("box", "barrier" or "slope"), basis ("even", "poly" or "sine"),
// n (1 to 5), strength, status and note (false hides the verdict line or the description).

const TEAL = "#107895", CARDINAL = "#C8102E", ORANGE = "#e07b00", PURPLE = "#6a3d9a";
const SVGNS = "http://www.w3.org/2000/svg";
const PI = Math.PI, NQ = 2000, NMAX = 5, KX = 60;

const WELLS = {
  box: { name: "box", knob: null, max: 0, start: 0 },
  barrier: { name: "box + barrier", knob: "barrier height", max: 60, start: 20,
    V: (x) => (Math.abs(x - 0.5) < 0.1 - 1e-9 ? 1 : Math.abs(x - 0.5) < 0.1 + 1e-9 ? 0.5 : 0) },
  slope: { name: "box + slope", knob: "slope", max: 60, start: 25, V: (x) => x },
};
const BASES = {
  even: { name: "[x(L − x)]ᵏ", label: (k) => `[x(L − x)]${k > 1 ? `<sup>${k}</sup>` : ""}`,
    f: (k, x) => Math.pow(x * (1 - x), k), d: (k, x) => k * Math.pow(x * (1 - x), k - 1) * (1 - 2 * x) },
  poly: { name: "xᵏ(L − x)", label: (k) => `x${k > 1 ? `<sup>${k}</sup>` : ""}(L − x)`,
    f: (k, x) => Math.pow(x, k) * (1 - x), d: (k, x) => k * Math.pow(x, k - 1) * (1 - x) - Math.pow(x, k) },
  sine: { name: "box states", label: (k) => `sin(${k > 1 ? k : ""}πx/L)`,
    f: (k, x) => Math.SQRT2 * Math.sin(k * PI * x), d: (k, x) => Math.SQRT2 * k * PI * Math.cos(k * PI * x) },
};

// Simpson weights on NQ strips
const WQ = new Float64Array(NQ + 1);
for (let i = 0; i <= NQ; i++) WQ[i] = (i === 0 || i === NQ ? 1 : i % 2 ? 4 : 2) / (3 * NQ);

// S, T and the well's matrix (for unit strength) in the first n functions of a basis, each function normalized
function matrices(basis, well, n) {
  const B = BASES[basis], F = [], D = [];
  for (let k = 1; k <= n; k++) {
    const f = new Float64Array(NQ + 1), d = new Float64Array(NQ + 1);
    let nrm = 0;
    for (let i = 0; i <= NQ; i++) { const x = i / NQ; f[i] = B.f(k, x); d[i] = B.d(k, x); nrm += WQ[i] * f[i] * f[i]; }
    nrm = Math.sqrt(nrm);
    for (let i = 0; i <= NQ; i++) { f[i] /= nrm; d[i] /= nrm; }
    F.push(f); D.push(d);
  }
  const prof = WELLS[well].V, v = new Float64Array(NQ + 1);
  if (prof) for (let i = 0; i <= NQ; i++) v[i] = prof(i / NQ);
  const S = [], T = [], U = [];
  for (let a = 0; a < n; a++) { S.push(new Float64Array(n)); T.push(new Float64Array(n)); U.push(new Float64Array(n)); }
  for (let a = 0; a < n; a++) for (let b = a; b < n; b++) {
    let s = 0, t = 0, u = 0;
    for (let i = 0; i <= NQ; i++) { const w = WQ[i]; s += w * F[a][i] * F[b][i]; t += w * D[a][i] * D[b][i]; u += w * v[i] * F[a][i] * F[b][i]; }
    S[a][b] = S[b][a] = s; T[a][b] = T[b][a] = 0.5 * t; U[a][b] = U[b][a] = u;
  }
  return { S, T, U, F };
}

// eigenvalues and eigenvectors of a symmetric matrix by cyclic Jacobi rotations, sorted from the lowest
function jacobi(A0) {
  const n = A0.length, A = A0.map((r) => Float64Array.from(r)), V = [];
  for (let i = 0; i < n; i++) { V.push(new Float64Array(n)); V[i][i] = 1; }
  for (let sweep = 0; sweep < 60; sweep++) {
    let off = 0;
    for (let p = 0; p < n; p++) for (let q = p + 1; q < n; q++) off += A[p][q] * A[p][q];
    if (off < 1e-22) break;
    for (let p = 0; p < n; p++) for (let q = p + 1; q < n; q++) {
      if (Math.abs(A[p][q]) < 1e-300) continue;
      const th = (A[q][q] - A[p][p]) / (2 * A[p][q]);
      const t = Math.sign(th || 1) / (Math.abs(th) + Math.sqrt(th * th + 1)), c = 1 / Math.sqrt(t * t + 1), s = t * c;
      for (let k = 0; k < n; k++) { const akp = A[k][p], akq = A[k][q]; A[k][p] = c * akp - s * akq; A[k][q] = s * akp + c * akq; }
      for (let k = 0; k < n; k++) { const apk = A[p][k], aqk = A[q][k]; A[p][k] = c * apk - s * aqk; A[q][k] = s * apk + c * aqk; }
      for (let k = 0; k < n; k++) { const vkp = V[k][p], vkq = V[k][q]; V[k][p] = c * vkp - s * vkq; V[k][q] = s * vkp + c * vkq; }
    }
  }
  const order = [...Array(n).keys()].sort((a, b) => A[a][a] - A[b][b]);
  return { E: order.map((i) => A[i][i]), C: order.map((i) => V.map((row) => row[i])) };
}

// H c = E S c: Cholesky S = L L^T, then the ordinary problem for L^-1 H L^-T; vectors come back S-normalized
function solve(Hm, S) {
  const n = Hm.length, L = [];
  for (let i = 0; i < n; i++) L.push(new Float64Array(n));
  for (let i = 0; i < n; i++) for (let j = 0; j <= i; j++) {
    let s = S[i][j];
    for (let k = 0; k < j; k++) s -= L[i][k] * L[j][k];
    L[i][j] = i === j ? Math.sqrt(Math.max(s, 1e-14)) : s / L[j][j];
  }
  const Li = [];
  for (let i = 0; i < n; i++) Li.push(new Float64Array(n));
  for (let j = 0; j < n; j++) for (let i = j; i < n; i++) {
    let s = i === j ? 1 : 0;
    for (let k = j; k < i; k++) s -= L[i][k] * Li[k][j];
    Li[i][j] = s / L[i][i];
  }
  const A = [];
  for (let i = 0; i < n; i++) { A.push(new Float64Array(n)); }
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    let s = 0;
    for (let a = 0; a <= i; a++) for (let b = 0; b <= j; b++) s += Li[i][a] * Hm[a][b] * Li[j][b];
    A[i][j] = s;
  }
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) A[i][j] = A[j][i] = 0.5 * (A[i][j] + A[j][i]);
  const { E, C } = jacobi(A);
  const Cb = C.map((y) => { const c = new Float64Array(n); for (let a = 0; a < n; a++) for (let i = a; i < n; i++) c[a] += Li[i][a] * y[i]; return c; });
  return { E, C: Cb };
}

const W = 440, H = 300, XL = 34, XR = 414, YT = 12, YB = 266, EMAX = 66;

const CSS = `
.vm-root { --vm-fg: #212529; --vm-muted: #6c757d; --vm-border: #ced4da; --vm-btn: #f8f9fa; --vm-card: #ffffff;
  --vm-teal: ${TEAL}; --vm-orange: ${ORANGE}; --vm-purple: ${PURPLE}; --vm-red: ${CARDINAL}; --vm-on: #e7f1f4;
  color: var(--vm-fg); background: var(--vm-card); border: 1px solid var(--vm-border); border-radius: 10px;
  padding: 0.7em 1em; text-align: left; line-height: 1.4; letter-spacing: normal; font-family: inherit;
  box-sizing: border-box; max-width: 100%; margin: 0.6em 0 1.2em; }
.vm-root.vm-dark { --vm-fg: #e9ecef; --vm-muted: #adb5bd; --vm-border: #495057; --vm-btn: #2b3035; --vm-card: #1e2125;
  --vm-teal: #45a9c6; --vm-orange: #f59f3a; --vm-purple: #b08be0; --vm-red: #f05d6f; --vm-on: #1f3a44; }
.vm-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 0.35em 1.1em; margin: 0 0 0.35em; }
.vm-group { display: flex; flex-wrap: wrap; align-items: center; gap: 0.3em; }
.vm-cap { color: var(--vm-muted); margin-right: 0.15em; }
.vm-btn { font: inherit; color: var(--vm-fg); background: var(--vm-btn); border: 1px solid var(--vm-border);
  border-radius: 999px; padding: 0.1em 0.7em; cursor: pointer; line-height: 1.5; margin: 0; }
.vm-btn:hover { border-color: ${TEAL}; }
.vm-btn.vm-active { border-color: var(--vm-teal); background: var(--vm-on); font-weight: 600; }
.vm-slider { display: flex; align-items: center; gap: 0.45em; }
.vm-slider input { width: 9em; accent-color: ${TEAL}; }
.vm-val { font-variant-numeric: tabular-nums; min-width: 2.2em; color: var(--vm-muted); }
.vm-main { display: flex; flex-wrap: wrap; gap: 0.4em 1.4em; align-items: flex-start; }
.vm-left { flex: 1 1 19em; min-width: 15em; max-width: 30em; }
.vm-right { flex: 1.25 1 22em; min-width: 17em; }
.vm-plot { display: block; width: 100%; height: auto; }
.vm-plot text { font-family: inherit; fill: var(--vm-fg); }
.vm-mats { display: flex; flex-wrap: wrap; gap: 0.5em 1.3em; align-items: center; margin: 0.1em 0 0.5em; }
.vm-mat { display: flex; align-items: center; gap: 0.4em; }
.vm-mat b { font-weight: 700; }
.vm-grid { display: grid; gap: 0.05em 0.6em; padding: 0.15em 0.5em; border-left: 2px solid var(--vm-fg);
  border-right: 2px solid var(--vm-fg); border-radius: 0.5em; font-variant-numeric: tabular-nums; text-align: right;
  font-size: 1.08em; }
.vm-diag { color: var(--vm-purple); font-weight: 600; }
.vm-off { color: var(--vm-orange); }
.vm-zero { color: var(--vm-muted); }
.vm-root table.vm-roots { border-collapse: collapse; font-variant-numeric: tabular-nums; margin: 0.5em 0 0.3em; font-size: 1em !important;
  width: auto; border: none !important; }
.vm-root table.vm-roots td, .vm-root table.vm-roots th { padding: 0.08em 1em 0.08em 0 !important; text-align: right; font-weight: 400;
  border: none !important; background: none !important; font-size: 1em; color: var(--vm-fg); }
.vm-root table.vm-roots th { color: var(--vm-muted); text-align: left; }
.vm-root table.vm-roots .vm-low { color: var(--vm-teal); font-weight: 700; }
.vm-root table.vm-roots .vm-n { color: var(--vm-muted); }
.vm-status { font-weight: 600; margin: 0.25em 0 0; min-height: 2.8em; }
.vm-note { color: var(--vm-muted); }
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

function render({ model, el }) {
  const get = (k, d) => { try { const v = model.get(k); return v === undefined || v === null ? d : v; } catch (e) { return d; } };

  const style = html("style", null, el); style.textContent = CSS;
  const root = html("div", "vm-root", el);
  root.setAttribute("data-prevent-swipe", "");
  root.style.fontSize = get("fontSize", "15px");

  const state = {
    well: WELLS[get("well", "box")] ? get("well", "box") : "box",
    basis: BASES[get("basis", "even")] ? get("basis", "even") : "even",
    n: Math.max(1, Math.min(NMAX, Math.round(+get("n", 2)) || 2)),
  };
  const strength = { box: 0, barrier: WELLS.barrier.start, slope: WELLS.slope.start };
  const s0 = +get("strength", NaN);
  if (!Number.isNaN(s0) && state.well !== "box") strength[state.well] = Math.max(0, Math.min(WELLS[state.well].max, s0));

  const controls = html("div", "vm-controls", root);
  const group = (cap, keys, labelOf, pick) => {
    const g = html("div", "vm-group", controls), out = {};
    html("span", "vm-cap", g, cap);
    keys.forEach((key) => {
      const b = html("button", "vm-btn", g, labelOf(key)); b.type = "button";
      b.addEventListener("click", () => { b.blur(); pick(key); refresh(); });
      out[key] = b;
    });
    return out;
  };
  const wellBtns = group("well", Object.keys(WELLS), (k) => WELLS[k].name, (k) => { state.well = k; });
  const box = html("label", "vm-slider", controls);
  const knobName = html("span", "vm-cap", box);
  const input = html("input", null, box); input.type = "range"; input.min = 0; input.step = 1;
  const knobVal = html("span", "vm-val", box);
  input.addEventListener("input", () => { strength[state.well] = +input.value; update(); });
  input.addEventListener("change", () => input.blur());
  const basisBtns = group("basis", Object.keys(BASES), (k) => BASES[k].name, (k) => { state.basis = k; });
  const nBtns = group("functions", [1, 2, 3, 4, 5], (k) => String(k), (k) => { state.n = k; });

  const main = html("div", "vm-main", root);
  const left = html("div", "vm-left", main), right = html("div", "vm-right", main);
  const plot = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "vm-plot", role: "img",
    "aria-label": "the well, its exact ground state, the basis functions and the best mixture of them" }, left);
  const lab = (x, y, s, o = {}) => { const t = svg("text", Object.assign({ x, y, "font-size": 15 }, o), plot); t.textContent = s; return t; };
  const muted = "fill: var(--vm-muted)";
  const X = (x) => XL + x * (XR - XL), Y = (e) => YB - e / EMAX * (YB - YT), AMP = 20;   // functions: 20 energy units per unit
  const pertFill = svg("path", { fill: "var(--vm-muted)", "fill-opacity": 0.22, stroke: "none" }, plot);
  const clipId = `vm-clip-${Math.random().toString(36).slice(2)}`;
  svg("rect", { x: XL, y: YT - 10, width: XR - XL, height: YB - YT + 10 }, svg("clipPath", { id: clipId }, svg("defs", {}, plot)));
  const basisG = svg("g", { "clip-path": `url(#${clipId})` }, plot);
  const pEx = svg("path", { fill: "none", stroke: "var(--vm-muted)", "stroke-width": 2.2, "stroke-dasharray": "6 5" }, plot);
  const pFill = svg("path", { fill: "var(--vm-teal)", "fill-opacity": 0.2, stroke: "none" }, plot);
  const pTr = svg("path", { fill: "none", stroke: "var(--vm-teal)", "stroke-width": 2.8 }, plot);
  const lvl = svg("line", { x1: X(0), x2: X(1), stroke: "var(--vm-teal)", "stroke-width": 1.2 }, plot);
  const floor = svg("path", { fill: "none", stroke: "var(--vm-fg)", "stroke-width": 2.6, "stroke-linejoin": "round" }, plot);
  svg("line", { x1: X(0), x2: X(0), y1: YT, y2: YB, stroke: "var(--vm-fg)", "stroke-width": 2.6 }, plot);
  svg("line", { x1: X(1), x2: X(1), y1: YT, y2: YB, stroke: "var(--vm-fg)", "stroke-width": 2.6 }, plot);
  lab(X(0), YB + 20, "0", { "text-anchor": "middle", style: muted });
  lab(X(1), YB + 20, "L", { "text-anchor": "middle", style: muted });
  lab(X(0.5), YB + 22, "best mixture", { "text-anchor": "end", style: "fill: var(--vm-teal)", "font-weight": 600, dx: -8 });
  lab(X(0.5), YB + 22, "exact", { "text-anchor": "start", style: muted, dx: 8 });

  const mats = html("div", "vm-mats", right);
  const rootsTable = html("table", "vm-roots", right);
  const status = html("div", "vm-status", root);
  if (get("status", true) === false) status.style.display = "none";
  const note = html("div", "vm-note", root);
  if (get("note", true) === false) note.style.display = "none";
  note.innerHTML = "Units ħ = m = L = 1. Each basis function is normalized, so the diagonal of <b>S</b> is 1 and each diagonal " +
    "element of <b>H</b> is the energy of one function alone. Each root is shown beside the exact level its function resembles most. " +
    "Exact: the same problem in 60 box states.";

  const cache = {}, exactCache = {};
  const mat = (basis, well, n) => cache[`${basis}|${well}|${n}`] || (cache[`${basis}|${well}|${n}`] = matrices(basis, well, n));
  const exactOf = (well) => exactCache[well] || (exactCache[well] = matrices("sine", well, KX));

  function showMatrix(name, M, n) {
    const wrap = html("div", "vm-mat", mats);
    html("b", null, wrap, name); html("span", null, wrap, "=");
    const g = html("div", "vm-grid", wrap);
    g.style.gridTemplateColumns = `repeat(${n}, auto)`;
    if (n > 3) g.style.fontSize = n > 4 ? "0.8em" : "0.9em";
    const big = M.some((r) => r.some((v) => Math.abs(v) >= 99.95));
    for (let a = 0; a < n; a++) for (let b = 0; b < n; b++) {
      const v = M[a][b], zero = Math.abs(v) < 5e-4;
      html("span", zero ? "vm-zero" : a === b ? "vm-diag" : "vm-off", g, zero ? "0" : v.toFixed(big ? 1 : n > 3 ? 2 : 3));
    }
  }

  function update() {
    const { well, basis, n } = state, s = strength[well], m = mat(basis, well, n);
    knobVal.textContent = String(s);
    const Hm = m.T.map((row, a) => Float64Array.from(row, (t, b) => t + s * m.U[a][b]));
    const sol = solve(Hm, m.S);

    const ex = exactOf(well);
    const He = ex.T.map((row, a) => Float64Array.from(row, (t, b) => t + s * ex.U[a][b]));
    const exact = jacobi(He);

    // the well: floor and barrier or slope
    const prof = WELLS[well].V;
    if (well === "barrier") {
      const top = Math.max(Y(s), YT);
      floor.setAttribute("d", `M${X(0)},${Y(0)}L${X(0.4)},${Y(0)}L${X(0.4)},${top}L${X(0.6)},${top}L${X(0.6)},${Y(0)}L${X(1)},${Y(0)}`);
      pertFill.setAttribute("d", `M${X(0.4)},${Y(0)}L${X(0.4)},${top}L${X(0.6)},${top}L${X(0.6)},${Y(0)}Z`);
    } else if (well === "slope") {
      floor.setAttribute("d", `M${X(0)},${Y(0)}L${X(1)},${Y(s)}`);
      pertFill.setAttribute("d", `M${X(0)},${Y(0)}L${X(1)},${Y(s)}L${X(1)},${Y(0)}Z`);
    } else { floor.setAttribute("d", `M${X(0)},${Y(0)}L${X(1)},${Y(0)}`); pertFill.setAttribute("d", ""); }
    void prof;

    // curves: basis functions (thin), exact ground state (dashed), best mixture (teal), all on the lowest root's level
    const E0 = sol.E[0], base = Y(Math.min(E0, EMAX - 8)), step = 10;
    lvl.setAttribute("y1", base); lvl.setAttribute("y2", base);
    const pathOf = (vals) => { let d = ""; for (let i = 0; i <= NQ; i += step) d += (i ? "L" : "M") + X(i / NQ).toFixed(1) + "," + (base - AMP * (YB - YT) / EMAX * vals[i]).toFixed(1); return d; };
    basisG.innerHTML = "";
    for (let k = 0; k < n; k++) svg("path", { d: pathOf(m.F[k]), fill: "none", stroke: "var(--vm-teal)", "stroke-width": 1, "stroke-opacity": 0.45 }, basisG);
    const tr = new Float64Array(NQ + 1), c0 = sol.C[0];
    for (let k = 0; k < n; k++) for (let i = 0; i <= NQ; i++) tr[i] += c0[k] * m.F[k][i];
    const exg = new Float64Array(NQ + 1), ce = exact.C[0], EF = ex.F;
    for (let k = 0; k < KX; k++) if (Math.abs(ce[k]) > 1e-7) for (let i = 0; i <= NQ; i += step) exg[i] += ce[k] * EF[k][i];
    let sgn = 0, sgt = 0;
    for (let i = 0; i <= NQ; i += step) { sgn += exg[i]; sgt += tr[i]; }
    if (sgn < 0) for (let i = 0; i <= NQ; i += step) exg[i] = -exg[i];
    if (sgt < 0) for (let i = 0; i <= NQ; i++) tr[i] = -tr[i];
    const dt = pathOf(tr);
    pTr.setAttribute("d", dt); pFill.setAttribute("d", dt + `L${X(1)},${base}L${X(0)},${base}Z`); pEx.setAttribute("d", pathOf(exg));

    mats.innerHTML = "";
    showMatrix("H", Hm, n); showMatrix("S", m.S, n);

    // each root beside the exact level its function resembles most (largest overlap)
    const proj = [];                                                  // <box state j | basis function k>
    for (let k = 0; k < n; k++) {
      const row = new Float64Array(KX);
      for (let j = 0; j < KX; j++) { let a = 0; for (let i = 0; i <= NQ; i++) a += WQ[i] * EF[j][i] * m.F[k][i]; row[j] = a; }
      proj.push(row);
    }
    const fmt = (v) => v.toFixed(v < 100 ? 4 : 1);
    rootsTable.innerHTML = "";
    const r0 = html("tr", null, rootsTable), r1 = html("tr", null, rootsTable), r2 = html("tr", null, rootsTable), r3 = html("tr", null, rootsTable);
    html("th", null, r0, "level"); html("th", null, r1, "root E"); html("th", null, r2, "exact"); html("th", null, r3, "too high by");
    for (let k = 0; k < n; k++) {
      const inBox = new Float64Array(KX);
      for (let a = 0; a < n; a++) for (let j = 0; j < KX; j++) inBox[j] += sol.C[k][a] * proj[a][j];
      let best = 0, bestOv = -1;
      for (let lev = 0; lev < 12; lev++) { let ov = 0; for (let j = 0; j < KX; j++) ov += exact.C[lev][j] * inBox[j]; if (Math.abs(ov) > bestOv) { bestOv = Math.abs(ov); best = lev; } }
      const err = 100 * (sol.E[k] - exact.E[best]) / Math.abs(exact.E[best]);
      html("td", "vm-n", r0, `n = ${best + 1}`);
      html("td", k === 0 ? "vm-low" : null, r1, fmt(sol.E[k]));
      html("td", null, r2, fmt(exact.E[best]));
      html("td", k === 0 ? "vm-low" : null, r3, err < 0.00005 ? "0%" : err < 0.1 ? `${err.toFixed(4)}%` : `${err.toFixed(err < 10 ? 2 : 0)}%`);
    }

    const err0 = 100 * (sol.E[0] - exact.E[0]) / Math.abs(exact.E[0]);
    const errTxt = err0 < 0.00005 ? "on the exact value" : `${err0 < 0.1 ? err0.toFixed(4) : err0.toFixed(2)}% above the exact ${exact.E[0].toFixed(4)}`;
    let txt = `${n} function${n > 1 ? "s" : ""}: a ${n} × ${n} problem. Lowest root ${sol.E[0].toFixed(4)}, ${errTxt}. `;
    if (basis === "sine" && (well === "box" || s === 0)) txt += "The box states are the exact answer here: H is diagonal and nothing mixes.";
    else if (basis === "sine") txt += n === 1 ? "One box state cannot change shape. Add more." : "S = 1. The well couples the box states: the off-diagonal elements of H.";
    else if (basis === "even" && well === "slope" && s > 0) txt += "Every function here is symmetric, so the mixture cannot lean downhill. More of them will not fix that.";
    else if (basis === "poly" && well !== "slope" && n === 2) txt += "The second function only tilts the first: it does not help a symmetric ground state, but it gives a second root.";
    else if (n === 1) txt += "One function: nothing to mix, the root is its own energy H₁₁.";
    else txt += "Overlaps near 1 in S: these functions look alike, and the difference between them does the work.";
    status.textContent = txt;
  }

  function refresh() {
    Object.keys(WELLS).forEach((k) => wellBtns[k].classList.toggle("vm-active", k === state.well));
    Object.keys(BASES).forEach((k) => basisBtns[k].classList.toggle("vm-active", k === state.basis));
    [1, 2, 3, 4, 5].forEach((k) => nBtns[k].classList.toggle("vm-active", k === state.n));
    const w = WELLS[state.well];
    box.style.display = w.knob ? "flex" : "none";
    knobName.textContent = w.knob || "";
    input.max = w.max || 1; input.value = strength[state.well];
    update();
  }

  const html0 = typeof document !== "undefined" ? document.documentElement : null;
  const syncDark = () => {
    const dark = !!html0 && html0.classList.contains("dark");
    if (dark !== root.classList.contains("vm-dark")) root.classList.toggle("vm-dark", dark);
  };
  const obs = html0 && typeof MutationObserver !== "undefined" ? new MutationObserver(syncDark) : null;
  if (obs) obs.observe(html0, { attributes: true, attributeFilter: ["class"] });

  refresh();
  syncDark();
  return () => { if (obs) obs.disconnect(); };
}

export default { render };
export { matrices, solve, jacobi };
