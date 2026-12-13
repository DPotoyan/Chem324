// Second-order perturbation theory as a sum of pushes: four unperturbed levels, one of them picked (level n).
// Every other level k is coupled to it by the same |v|, so its term of the second-order sum is
//   v^2 / (E_n - E_k):  negative (a push down) when level k lies above, positive (a push up) when it lies below,
// and larger the closer the level. The levels can be dragged, the picked level chosen with buttons, and |v| set
// with a slider.
//
// Left: the ladder (picked level bold), and beside it the picked level moved by the whole second-order sum, drawn
// on the ladder's own energy scale. Right: a bar chart of the terms, one bar per other level plus their sum, on a
// larger scale of its own with the values printed. A term whose coupling exceeds half its gap is drawn in red:
// second order cannot be trusted for it, and the two levels must be mixed exactly.
// Energies in eV.
//
// anywidget shape, export default { render({ model, el }) }, reading only model.get. No dependencies.
// Model keys, optional: fontSize (CSS size), level (1 to 4, the picked level), coupling (0 to 0.5), status and note
// (false hides the verdict line or the description).

const TEAL = "#107895", CARDINAL = "#C8102E", ORANGE = "#e07b00";
const SVGNS = "http://www.w3.org/2000/svg";
const START = [0, 1.5, 2.6, 3.4], VMAX = 0.5, MINGAP = 0.3, EFLOOR = -0.3, ECEIL = 3.8;

function pushes(E, n, v) {                                           // the terms of the sum for level n (0-based)
  const terms = E.map((Ek, k) => (k === n ? null : { k, push: v * v / (E[n] - Ek), bad: v / Math.abs(E[n] - Ek) > 0.5 }));
  const live = terms.filter(Boolean);
  return { terms, total: live.reduce((a, t) => a + t.push, 0), bad: live.some((t) => t.bad) };
}

const W = 1000, H = 404, PT = 46, PB = 352;
const ELO = -0.55, EHI = 4.05, LX0 = 118, LX1 = 322, SX0 = 346, SX1 = 446;
const CX0 = 612, CX1 = 975, BMAX = 0.5, SLOT = (CX1 - CX0 - 16) / 5, BARW = 42;

const CSS = `
.lr-root { --lr-fg: #212529; --lr-muted: #6c757d; --lr-border: #ced4da; --lr-btn: #f8f9fa; --lr-card: #ffffff;
  --lr-level: #868e96; --lr-teal: ${TEAL}; --lr-orange: ${ORANGE}; --lr-red: ${CARDINAL}; --lr-on: #e7f1f4;
  color: var(--lr-fg); background: var(--lr-card); border: 1px solid var(--lr-border); border-radius: 10px;
  padding: 0.7em 1em; text-align: left; line-height: 1.4; letter-spacing: normal; font-family: inherit;
  box-sizing: border-box; max-width: 100%; margin: 0.6em 0 1.2em; }
.lr-root.lr-dark { --lr-fg: #e9ecef; --lr-muted: #adb5bd; --lr-border: #495057; --lr-btn: #2b3035; --lr-card: #1e2125;
  --lr-level: #868e96; --lr-teal: #45a9c6; --lr-orange: #f59f3a; --lr-red: #f05d6f; --lr-on: #1f3a44; }
.lr-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4em 1.5em; margin: 0 0 0.3em; }
.lr-btns { display: flex; flex-wrap: wrap; align-items: center; gap: 0.35em; }
.lr-btn { font: inherit; color: var(--lr-fg); background: var(--lr-btn); border: 1px solid var(--lr-border);
  border-radius: 999px; padding: 0.12em 0.75em; cursor: pointer; line-height: 1.5; margin: 0; }
.lr-btn:hover { border-color: ${TEAL}; }
.lr-btn.lr-active { border-color: var(--lr-teal); background: var(--lr-on); font-weight: 600; }
.lr-slider { display: flex; align-items: center; gap: 0.5em; margin: 0; }
.lr-slider input { width: 11em; accent-color: ${TEAL}; }
.lr-val { font-variant-numeric: tabular-nums; min-width: 4.2em; color: var(--lr-muted); }
.lr-plot { display: block; width: 100%; height: auto; }
.lr-plot text { font-family: inherit; fill: var(--lr-fg); }
.lr-hit { cursor: ns-resize; touch-action: none; }
.lr-status { font-weight: 600; margin: 0.2em 0 0; min-height: 2.8em; }
.lr-note { color: var(--lr-muted); }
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

// text with subscripts _{...} and superscripts ^{...}: SVG has no <sub> or <sup>, and the Unicode glyphs render
// badly in some fonts. Offsets are tracked in units of the normal font size, so a subscript may be followed by a
// superscript (E_{n}^{(0)}).
function rich(t, str) {
  t.textContent = "";
  let cur = 0;
  str.split(/([_^]\{[^}]*\})/).forEach((part) => {
    if (!part) return;
    const ts = document.createElementNS(SVGNS, "tspan"), small = /^[_^]\{/.test(part);
    const target = !small ? 0 : part[0] === "_" ? 0.225 : -0.4;
    ts.textContent = small ? part.slice(2, -1) : part;
    if (small) ts.setAttribute("font-size", "75%");
    if (target !== cur) ts.setAttribute("dy", `${((target - cur) / (small ? 0.75 : 1)).toFixed(3)}em`);
    cur = target;
    t.appendChild(ts);
  });
}
const signed = (x, d = 2) => (x < 0 ? "−" : "+") + Math.abs(x).toFixed(d);

function render({ model, el }) {
  const get = (k, d) => { try { const v = model.get(k); return v === undefined || v === null ? d : v; } catch (e) { return d; } };

  const style = html("style", null, el); style.textContent = CSS;
  const root = html("div", "lr-root", el);
  root.setAttribute("data-prevent-swipe", "");
  root.style.fontSize = get("fontSize", "15px");

  const E = START.slice();
  let n = Math.max(0, Math.min(3, Math.round(+get("level", 1) || 1) - 1));
  let v = +get("coupling", 0.35); if (Number.isNaN(v)) v = 0.35; v = Math.max(0, Math.min(VMAX, v));

  const controls = html("div", "lr-controls", root);
  const btns = html("div", "lr-btns", controls);
  html("span", null, btns).innerHTML = "shift of level <i>n</i> =";
  const buttons = START.map((_, i) => {
    const b = html("button", "lr-btn", btns, String(i + 1)); b.type = "button";
    b.addEventListener("click", () => { b.blur(); n = i; update(); });
    return b;
  });
  const box = html("label", "lr-slider", controls);
  html("span", null, box).innerHTML = "coupling <i>v</i>";
  const input = html("input", null, box); input.type = "range"; input.min = 0; input.max = VMAX; input.step = 0.01; input.value = v;
  const val = html("span", "lr-val", box);
  input.addEventListener("change", () => input.blur());
  input.addEventListener("input", () => { v = +input.value; update(); });
  const reset = html("button", "lr-btn", controls, "reset levels"); reset.type = "button";
  reset.addEventListener("click", () => { reset.blur(); START.forEach((e, i) => { E[i] = e; }); update(); });

  const plot = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "lr-plot", role: "img",
    "aria-label": "four energy levels, the second-order shift of the picked level, and a bar chart of the push from each other level" }, root);
  const lab = (x, y, s, o = {}) => { const t = svg("text", Object.assign({ x, y, "font-size": 18.5 }, o), plot); if (s) rich(t, s); return t; };
  const muted = "fill: var(--lr-muted)", orange = "fill: var(--lr-orange)";
  const Y = (e) => PB - (e - ELO) / (EHI - ELO) * (PB - PT);

  // left: the ladder and the shifted level
  lab(LX0 - 70, PT - 22, "levels of \u0124^{(0)} (drag them)", { style: muted });
  lab(SX0 - 6, PT - 22, "shift E_{n}^{(2)}", { style: orange, "font-weight": 600 });
  const link = svg("line", { stroke: "var(--lr-muted)", "stroke-width": 1.2, "stroke-dasharray": "2 4" }, plot);
  const ghost = svg("line", { x1: SX0, x2: SX1, stroke: "var(--lr-muted)", "stroke-width": 1.4, "stroke-dasharray": "6 5" }, plot);
  const moved = svg("line", { x1: SX0, x2: SX1, stroke: "var(--lr-orange)", "stroke-width": 5 }, plot);
  const movedLab = lab(SX1 + 10, 0, "", { style: orange, "font-weight": 600 });
  const rows = START.map((_, i) => {
    const line = svg("line", { x1: LX0, x2: LX1 }, plot), name = lab(LX0 - 12, 0, "", { "text-anchor": "end" });
    const hit = svg("rect", { x: LX0 - 80, width: LX1 - LX0 + 90, height: 26, fill: "transparent", class: "lr-hit" }, plot);
    return { line, name, hit };
  });

  // right: the terms of the sum
  const mid = 0.5 * (PT + PB), YB = (p) => mid - Math.max(-BMAX, Math.min(BMAX, p)) / BMAX * 0.5 * (PB - PT);
  const title = lab(CX0 - 6, PT - 22, "", { style: muted });
  svg("line", { x1: CX0, x2: CX0, y1: PT, y2: PB, stroke: "var(--lr-muted)" }, plot);
  for (const p of [-0.4, -0.2, 0, 0.2, 0.4]) {
    svg("line", { x1: CX0 - 6, x2: CX0, y1: YB(p), y2: YB(p), stroke: "var(--lr-muted)" }, plot);
    lab(CX0 - 10, YB(p) + 6, p === 0 ? "0" : signed(p, 1), { "text-anchor": "end", style: muted, "font-size": 16.5 });
  }
  svg("line", { x1: CX0, x2: CX1, y1: mid, y2: mid, stroke: "var(--lr-muted)" }, plot);
  const slots = [0, 1, 2, 3, 4].map((j) => {
    const cx = CX0 + 16 + SLOT * (j + 0.5) + (j === 4 ? 6 : 0);
    return { cx, bar: svg("rect", { x: cx - BARW / 2, width: BARW }, plot), val: lab(cx, 0, "", { "text-anchor": "middle", "font-size": 16.5 }),
      name: lab(cx, PB + 26, "", { "text-anchor": "middle" }) };
  });
  svg("line", { x1: slots[4].cx - SLOT / 2 - 1, x2: slots[4].cx - SLOT / 2 - 1, y1: PT, y2: PB, stroke: "var(--lr-muted)", "stroke-dasharray": "2 4" }, plot);

  const status = html("div", "lr-status", root);
  if (get("status", true) === false) status.style.display = "none";
  const note = html("div", "lr-note", root);
  if (get("note", true) === false) note.style.display = "none";
  note.innerHTML = "The unperturbed Hamiltonian \u0124<sup>(0)</sup> has the four levels on the left. The perturbation " +
    "\u0124<sup>(1)</sup> couples every pair of them with the same matrix element <i>v</i>. Each bar is one term of the " +
    "second-order sum for level <i>n</i>, <i>v</i>\u00b2/(<i>E</i><sub><i>n</i></sub> \u2212 <i>E</i><sub><i>k</i></sub>), so the bars " +
    "differ only through the gaps. Red: the coupling is more than half the gap, and second order cannot be trusted.";

  // dragging a level: map the pointer through the SVG's own box, so it stays right under slide scaling
  let drag = -1;
  rows.forEach((r, i) => {
    r.hit.addEventListener("pointerdown", (ev) => { drag = i; try { r.hit.setPointerCapture(ev.pointerId); } catch (e) { /* no capture */ } ev.preventDefault(); });
    r.hit.addEventListener("pointermove", (ev) => {
      if (drag !== i) return;
      const b = plot.getBoundingClientRect(), y = (ev.clientY - b.top) * H / b.height;
      const lo = i > 0 ? E[i - 1] + MINGAP : EFLOOR, hi = i < E.length - 1 ? E[i + 1] - MINGAP : ECEIL;
      E[i] = Math.max(lo, Math.min(hi, ELO + (PB - y) / (PB - PT) * (EHI - ELO)));
      update();
    });
    const stop = () => { drag = -1; };
    r.hit.addEventListener("pointerup", stop); r.hit.addEventListener("pointercancel", stop);
  });

  function update() {
    const s = pushes(E, n, v), num = n + 1;
    val.textContent = `${v.toFixed(2)} eV`;
    buttons.forEach((b, i) => b.classList.toggle("lr-active", i === n));
    rich(title, "one bar per term:  v\u00b2/(E_{n}^{(0)} \u2212 E_{k}^{(0)})  in eV");

    rows.forEach((r, i) => {
      const y = Y(E[i]), on = i === n;
      r.line.setAttribute("y1", y); r.line.setAttribute("y2", y);
      r.line.setAttribute("stroke", on ? "var(--lr-fg)" : "var(--lr-level)"); r.line.setAttribute("stroke-width", on ? 5 : 3.2);
      r.hit.setAttribute("y", y - 13);
      r.name.setAttribute("y", y + 6); r.name.setAttribute("style", on ? "" : muted); r.name.setAttribute("font-weight", on ? 700 : 400);
      rich(r.name, on ? `n = ${i + 1}` : `k = ${i + 1}`);
    });
    const shift = Math.max(-0.5, Math.min(0.5, s.total)), y0 = Y(E[n]), y1 = Y(E[n] + shift), col = s.bad ? "var(--lr-red)" : "var(--lr-orange)";
    ghost.setAttribute("y1", y0); ghost.setAttribute("y2", y0);
    moved.setAttribute("y1", y1); moved.setAttribute("y2", y1); moved.setAttribute("stroke", col);
    link.setAttribute("x1", LX1); link.setAttribute("y1", y0); link.setAttribute("x2", SX0); link.setAttribute("y2", y1);
    movedLab.setAttribute("y", y1 + 6); movedLab.setAttribute("style", `fill: ${col}`);
    rich(movedLab, s.bad ? "not reliable" : `${signed(s.total)} eV`);

    const draw = (slot, p, bad, name, bold) => {
      const y = YB(p), top = Math.min(y, mid), h = Math.max(Math.abs(y - mid), 1.5), c = bad ? "var(--lr-red)" : "var(--lr-orange)";
      slot.bar.setAttribute("y", top); slot.bar.setAttribute("height", h); slot.bar.setAttribute("fill", c);
      slot.bar.setAttribute("fill-opacity", bold ? 1 : 0.72); slot.bar.style.display = "";
      slot.val.setAttribute("y", p < 0 ? y + 21 : y - 8); slot.val.setAttribute("style", `fill: ${c}`); slot.val.setAttribute("font-weight", bold ? 700 : 400);
      rich(slot.val, Math.abs(p) > BMAX ? "" : signed(p));               // a bar that leaves the chart is not a number to quote
      slot.name.setAttribute("style", ""); slot.name.setAttribute("font-weight", bold ? 700 : 400); rich(slot.name, name);
    };
    s.terms.forEach((t, k) => {
      const slot = slots[k];
      if (!t) {
        slot.bar.style.display = "none"; rich(slot.val, "");
        slot.name.setAttribute("style", muted); slot.name.setAttribute("font-weight", 400); rich(slot.name, `n = ${k + 1}`);
      } else draw(slot, t.push, t.bad, `k = ${k + 1}`, false);
    });
    draw(slots[4], s.total, s.bad, "sum", true);

    const live = s.terms.filter(Boolean), down = live.filter((t) => t.push < 0), up = live.filter((t) => t.push > 0);
    const sum = (a) => a.reduce((x, t) => x + t.push, 0);
    let txt;
    if (v < 0.005) txt = "No coupling: no level pushes on any other.";
    else if (s.bad) {
      const k = live.filter((t) => t.bad).map((t) => t.k + 1).join(" and ");
      txt = `Level ${k} is too close to level ${num} for this coupling (more than half the gap). The second-order term blows up as the gap closes; ` +
        "such levels must be mixed exactly, with the two-level formula.";
    } else if (!up.length) txt = `Every other level lies above level ${num} and pushes it down, the nearest hardest. ` +
      `Total ${signed(s.total, 3)} eV: a ground state always drops in second order.`;
    else if (!down.length) txt = `Every level shown lies below level ${num} and pushes it up, the nearest hardest. Total ${signed(s.total, 3)} eV.`;
    else txt = `Levels above push level ${num} down (${signed(sum(down), 3)} eV), levels below push it up (${signed(sum(up), 3)} eV). ` +
      `Net ${signed(s.total, 3)} eV: the sign depends on which neighbors are closer.`;
    status.innerHTML = txt;
  }

  const html0 = typeof document !== "undefined" ? document.documentElement : null;
  const syncDark = () => {
    const dark = !!html0 && html0.classList.contains("dark");
    if (dark !== root.classList.contains("lr-dark")) root.classList.toggle("lr-dark", dark);
  };
  const obs = html0 && typeof MutationObserver !== "undefined" ? new MutationObserver(syncDark) : null;
  if (obs) obs.observe(html0, { attributes: true, attributeFilter: ["class"] });

  update();
  syncDark();
  return () => { if (obs) obs.disconnect(); };
}

export default { render };
export { pushes };
