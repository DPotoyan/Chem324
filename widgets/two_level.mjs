// The two-level problem with sliders: two states f_1 and f_2 with energies E_1 <= E_2 (gap dE = E_2 - E_1),
// coupled by v. The exact levels are E_pm = (E_1 + E_2)/2 pm sqrt((dE/2)^2 + v^2), and the lower state is
// cos(theta) f_1 + sin(theta) f_2 with tan(2 theta) = 2|v|/dE (written for the sign of v that makes both
// coefficients positive; only the weights cos^2, sin^2 are shown, which do not depend on that sign).
//
// Left: a level diagram. f_1 (teal) and f_2 (purple) at the sides, the two mixed levels in the middle, each drawn
// as a bar split by its weights of f_1 and f_2. Right: the two exact levels against the coupling, with a marker at
// the present coupling; both panels share one energy scale, so the bars line up with the dots. With `series: true`
// the right panel also shows the series stopped at second order, E_1 - v^2/dE and E_2 + v^2/dE (dashed orange),
// and shades |v| > dE/2, where the series no longer converges: the same plot as the still `two_level_series`.
// Energies are measured from the midpoint of E_1 and E_2, in eV.
//
// anywidget shape, export default { render({ model, el }) }, reading only model.get. No dependencies.
// Model keys, optional: fontSize (CSS size), gap (0 to 2), coupling (0 to 1.5), series (true shows second order),
// gapSlider (false hides the gap slider), status and note (false hides the verdict line or the description).

const TEAL = "#107895", CARDINAL = "#C8102E", ORANGE = "#e07b00", PURPLE = "#6a3d9a";
const SVGNS = "http://www.w3.org/2000/svg";
const VMAX = 1.5, GMAX = 2, EHALF = 1.95;

function levels(gap, v) {                                            // exact roots, measured from the midpoint
  const root = Math.sqrt(0.25 * gap * gap + v * v), theta = 0.5 * Math.atan2(2 * Math.abs(v), gap);
  return { lower: -root, upper: root, push: root - 0.5 * gap, w1: Math.cos(theta) ** 2, w2: Math.sin(theta) ** 2 };
}

const W = 1000, H = 408, PT = 36, PB = 352;
const A1 = [40, 140], AC = [210, 330], A2 = [400, 500], BL = 610, BR = 975;

const CSS = `
.tl-root { --tl-fg: #212529; --tl-muted: #6c757d; --tl-border: #ced4da; --tl-card: #ffffff; --tl-shade: #f1f3f5;
  --tl-teal: ${TEAL}; --tl-orange: ${ORANGE}; --tl-purple: ${PURPLE}; --tl-red: ${CARDINAL};
  color: var(--tl-fg); background: var(--tl-card); border: 1px solid var(--tl-border); border-radius: 10px;
  padding: 0.7em 1em; text-align: left; line-height: 1.4; letter-spacing: normal; font-family: inherit;
  box-sizing: border-box; max-width: 100%; margin: 0.6em 0 1.2em; }
.tl-root.tl-dark { --tl-fg: #e9ecef; --tl-muted: #adb5bd; --tl-border: #495057; --tl-card: #1e2125; --tl-shade: #2b3035;
  --tl-teal: #45a9c6; --tl-orange: #f59f3a; --tl-purple: #b08be0; --tl-red: #f05d6f; }
.tl-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4em 1.6em; margin: 0 0 0.3em; }
.tl-slider { display: flex; align-items: center; gap: 0.5em; margin: 0; }
.tl-slider input { width: 12em; accent-color: ${TEAL}; }
.tl-val { font-variant-numeric: tabular-nums; min-width: 4.2em; color: var(--tl-muted); }
.tl-plot { display: block; width: 100%; height: auto; }
.tl-plot text { font-family: inherit; fill: var(--tl-fg); }
.tl-status { font-weight: 600; margin: 0.2em 0 0; min-height: 2.8em; }
.tl-note { color: var(--tl-muted); }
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

// SVG text from pieces [string, fill]; inside a string _{...} is a subscript (SVG has no <sub>)
function rich(t, pieces) {
  t.textContent = "";
  let lowered = false;
  (typeof pieces === "string" ? [[pieces]] : pieces).forEach(([str, fill]) => {
    str.split(/(_\{[^}]*\})/).forEach((part) => {
      if (!part) return;
      const ts = document.createElementNS(SVGNS, "tspan"), isSub = part.startsWith("_{");
      ts.textContent = isSub ? part.slice(2, -1) : part;
      if (fill) ts.setAttribute("style", `fill: ${fill}`);
      if (isSub) { ts.setAttribute("dy", lowered ? "0" : "0.3em"); ts.setAttribute("font-size", "75%"); lowered = true; }
      else if (lowered) { ts.setAttribute("dy", "-0.225em"); lowered = false; }
      t.appendChild(ts);
    });
  });
}

function render({ model, el }) {
  const get = (k, d) => { try { const v = model.get(k); return v === undefined || v === null ? d : v; } catch (e) { return d; } };
  const series = get("series", false) === true;

  const style = html("style", null, el); style.textContent = CSS;
  const root = html("div", "tl-root", el);
  root.setAttribute("data-prevent-swipe", "");
  root.style.fontSize = get("fontSize", "15px");

  const controls = html("div", "tl-controls", root);
  const slider = (name, max, step) => {
    const box = html("label", "tl-slider", controls);
    html("span", null, box).innerHTML = name;
    const input = html("input", null, box); input.type = "range"; input.min = 0; input.max = max; input.step = step;
    const val = html("span", "tl-val", box);
    input.addEventListener("change", () => input.blur());
    return { box, input, val };
  };
  const sv = slider("coupling |<i>v</i>|", VMAX, 0.01), sg = slider("gap Δ<i>E</i>", GMAX, 0.05);
  if (get("gapSlider", true) === false) sg.box.style.display = "none";

  const plot = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "tl-plot", role: "img",
    "aria-label": "two coupled energy levels: a level diagram with the mixed states, beside the levels against the coupling" }, root);
  const lab = (x, y, s, o = {}) => { const t = svg("text", Object.assign({ x, y, "font-size": 18.5 }, o), plot); if (s) rich(t, s); return t; };
  const muted = "fill: var(--tl-muted)";
  const Y = (e) => 0.5 * (PT + PB) - e / EHALF * 0.5 * (PB - PT);

  // left: the level diagram
  lab(A1[0], PT - 14, "alone", { style: muted });
  lab(0.5 * (AC[0] + AC[1]), PT - 14, "coupled", { "text-anchor": "middle", style: muted });
  lab(A2[1], PT - 14, "alone", { "text-anchor": "end", style: muted });
  const links = [0, 1, 2, 3].map(() => svg("line", { stroke: "var(--tl-muted)", "stroke-width": 1.2, "stroke-dasharray": "4 4" }, plot));
  const l1 = svg("line", { x1: A1[0], x2: A1[1], stroke: "var(--tl-teal)", "stroke-width": 5 }, plot);
  const l2 = svg("line", { x1: A2[0], x2: A2[1], stroke: "var(--tl-purple)", "stroke-width": 5 }, plot);
  const t1 = lab(0.5 * (A1[0] + A1[1]), 0, [["f_{1}", "var(--tl-teal)"], [" at E_{1}"]], { "text-anchor": "middle" });
  const t2 = lab(0.5 * (A2[0] + A2[1]), 0, [["f_{2}", "var(--tl-purple)"], [" at E_{2}"]], { "text-anchor": "middle" });
  const bars = [0, 1].map(() => ({
    a: svg("rect", { height: 7, fill: "var(--tl-teal)" }, plot), b: svg("rect", { height: 7, fill: "var(--tl-purple)" }, plot),
    t: lab(0.5 * (AC[0] + AC[1]), 0, "", { "text-anchor": "middle" }),
  }));

  // right: the levels against the coupling
  const X = (v) => BL + v / VMAX * (BR - BL);
  const shade = svg("rect", { y: PT, height: PB - PT, fill: "var(--tl-shade)" }, plot);
  const shadeLab = lab(0, PT + 20, "|v| > ΔE/2", { style: muted, "font-size": 16.5 });
  svg("line", { x1: BL, x2: BL, y1: PT, y2: PB, stroke: "var(--tl-muted)" }, plot);
  svg("line", { x1: BL, x2: BR, y1: PB, y2: PB, stroke: "var(--tl-muted)" }, plot);
  for (const v of [0, 0.5, 1, 1.5]) {
    svg("line", { x1: X(v), x2: X(v), y1: PB, y2: PB + 6, stroke: "var(--tl-muted)" }, plot);
    lab(X(v), PB + 24, v === 0 ? "0" : v.toFixed(1), { "text-anchor": "middle", style: muted });
  }
  lab(0.5 * (BL + BR), PB + 45, "coupling |v| (eV)", { "text-anchor": "middle", style: muted });
  lab(BL + 10, PT - 14, "exact", { "font-weight": 600 });
  if (series) lab(BL + 74, PT - 14, "second order", { style: "fill: var(--tl-orange)", "font-weight": 600 });
  const guides = [0, 1].map(() => svg("line", { x1: BL, x2: BR, stroke: "var(--tl-muted)", "stroke-width": 1, "stroke-dasharray": "2 4" }, plot));
  const ticks = [0, 1].map(() => lab(BL - 8, 0, "", { "text-anchor": "end" }));
  const clipId = `tl-clip-${Math.random().toString(36).slice(2)}`;
  svg("rect", { x: BL, y: PT, width: BR - BL, height: PB - PT }, svg("clipPath", { id: clipId }, svg("defs", {}, plot)));
  const curves = svg("g", { "clip-path": `url(#${clipId})` }, plot);
  const approx = [0, 1].map(() => svg("path", { fill: "none", stroke: "var(--tl-orange)", "stroke-width": 2.4, "stroke-dasharray": "8 5" }, curves));
  const exact = [0, 1].map(() => svg("path", { fill: "none", stroke: "var(--tl-fg)", "stroke-width": 2.8 }, curves));
  const marker = svg("line", { y1: PT, y2: PB, stroke: "var(--tl-red)", "stroke-width": 1.6 }, plot);
  const dots = [0, 1].map(() => svg("circle", { r: 5.5, fill: "var(--tl-red)" }, plot));

  const status = html("div", "tl-status", root);
  if (get("status", true) === false) status.style.display = "none";
  const note = html("div", "tl-note", root);
  if (get("note", true) === false) note.style.display = "none";
  note.innerHTML = "Two states, <i>f</i><sub>1</sub> and <i>f</i><sub>2</sub>, with energies <i>E</i><sub>1</sub> and " +
    "<i>E</i><sub>2</sub> a gap Δ<i>E</i> apart, coupled by <i>v</i>. Each bar in the middle is split by how much of " +
    "<i>f</i><sub>1</sub> and of <i>f</i><sub>2</sub> the mixed state holds." +
    (series ? " Dashed: the series stopped at second order, <i>E</i><sub>1</sub> − <i>v</i>²/Δ<i>E</i> and <i>E</i><sub>2</sub> + <i>v</i>²/Δ<i>E</i>." : "");

  const clamp = (x, lo, hi, d) => (Number.isNaN(+x) ? d : Math.max(lo, Math.min(hi, +x)));
  let gap = clamp(get("gap", 1), 0, GMAX, 1), v = clamp(get("coupling", 0.3), 0, VMAX, 0.3);
  sv.input.value = v; sg.input.value = gap;

  function update() {
    const s = levels(gap, v), e1 = -0.5 * gap, e2 = 0.5 * gap, pc = (w) => `${Math.round(100 * w)}%`;
    sv.val.textContent = `${v.toFixed(2)} eV`; sg.val.textContent = `${gap.toFixed(2)} eV`;

    // diagram
    l1.setAttribute("y1", Y(e1)); l1.setAttribute("y2", Y(e1)); l2.setAttribute("y1", Y(e2)); l2.setAttribute("y2", Y(e2));
    t1.setAttribute("y", Y(e1) + 26); t2.setAttribute("y", Y(e2) - 13);
    const ends = [[A1[1], e1, AC[0], s.lower], [A1[1], e1, AC[0], s.upper], [A2[0], e2, AC[1], s.lower], [A2[0], e2, AC[1], s.upper]];
    ends.forEach(([xa, ea, xb, eb], i) => {
      const ln = links[i];
      ln.setAttribute("x1", xa); ln.setAttribute("y1", Y(ea)); ln.setAttribute("x2", xb); ln.setAttribute("y2", Y(eb));
    });
    const wide = AC[1] - AC[0];
    [[s.lower, s.w1, "E_{−}", 28], [s.upper, s.w2, "E_{+}", -15]].forEach(([e, w, name, dy], i) => {
      const b = bars[i];                                               // w is the weight of f_1 in this state
      b.a.setAttribute("x", AC[0]); b.a.setAttribute("y", Y(e) - 3.5); b.a.setAttribute("width", wide * w);
      b.b.setAttribute("x", AC[0] + wide * w); b.b.setAttribute("y", Y(e) - 3.5); b.b.setAttribute("width", wide * (1 - w));
      b.t.setAttribute("y", Y(e) + dy);
      rich(b.t, [[`${name}:  `], [`${pc(w)} f_{1}`, "var(--tl-teal)"], [",  "], [`${pc(1 - w)} f_{2}`, "var(--tl-purple)"]]);
    });

    // plot
    let dl = "", du = "", al = "", au = "";
    for (let i = 0; i <= 120; i++) {
      const u = VMAX * i / 120, r = Math.sqrt(0.25 * gap * gap + u * u), m = i ? "L" : "M", x = X(u).toFixed(1);
      dl += m + x + "," + Y(-r).toFixed(1); du += m + x + "," + Y(r).toFixed(1);
      if (series && gap > 0) {
        const q = Math.min(u * u / gap, 40);
        al += m + x + "," + Y(e1 - q).toFixed(1); au += m + x + "," + Y(e2 + q).toFixed(1);
      }
    }
    exact[0].setAttribute("d", dl); exact[1].setAttribute("d", du);
    approx[0].setAttribute("d", al); approx[1].setAttribute("d", au);
    const showShade = series && 0.5 * gap < VMAX;
    shade.setAttribute("x", X(Math.min(0.5 * gap, VMAX))); shade.setAttribute("width", showShade ? BR - X(0.5 * gap) : 0);
    shadeLab.setAttribute("x", X(0.5 * gap) + 8); shadeLab.style.display = showShade && 0.5 * gap < 1.15 ? "" : "none";
    guides[0].setAttribute("y1", Y(e1)); guides[0].setAttribute("y2", Y(e1)); guides[1].setAttribute("y1", Y(e2)); guides[1].setAttribute("y2", Y(e2));
    if (gap < 0.3) { rich(ticks[0], "E_{1} = E_{2}"); rich(ticks[1], ""); ticks[0].setAttribute("y", Y(0) + 6); }
    else { rich(ticks[0], "E_{1}"); rich(ticks[1], "E_{2}"); ticks[0].setAttribute("y", Y(e1) + 6); ticks[1].setAttribute("y", Y(e2) + 6); }
    if (gap < 0.3 && gap > 0) ticks[0].textContent = "", rich(ticks[0], "E_{1}, E_{2}");
    marker.setAttribute("x1", X(v)); marker.setAttribute("x2", X(v));
    dots[0].setAttribute("cx", X(v)); dots[0].setAttribute("cy", Y(s.lower)); dots[1].setAttribute("cx", X(v)); dots[1].setAttribute("cy", Y(s.upper));

    // verdict
    const f1 = "<i>f</i><sub>1</sub>", f2 = "<i>f</i><sub>2</sub>";
    let txt;
    if (v < 0.005) txt = `No coupling: the two states are ${f1} and ${f2} themselves, and the levels stay where they were.`;
    else if (gap < 0.005) txt = `Equal levels: they split by 2|<i>v</i>| = ${(2 * v).toFixed(2)} eV, and each state is half ${f1}, half ${f2}. ` +
      (series ? "The gap is zero, so the series has no meaning here." : "This is how a chemical bond forms.");
    else {
      const ratio = v / gap;
      if (series) {
        txt = `Coupling over gap = ${ratio.toFixed(2)}. The lower state borrows ${pc(s.w2)} of ${f2} ` +
          `(first order: (<i>v</i>/Δ<i>E</i>)² = ${pc(ratio * ratio)}) and drops by ${s.push.toFixed(3)} eV ` +
          `(second order: <i>v</i>²/Δ<i>E</i> = ${(v * v / gap).toFixed(3)} eV). ` +
          (ratio > 0.5 ? "Past |<i>v</i>| = Δ<i>E</i>/2 the series fails." : ratio < 0.2 ? "A distant level contributes little." : "");
      } else {
        txt = `Coupling over gap = ${ratio.toFixed(2)}. Each level is pushed away from the other by ${s.push.toFixed(3)} eV; ` +
          `the lower state is ${pc(s.w1)} ${f1} and ${pc(s.w2)} ${f2}. ` +
          (ratio < 0.2 ? "Distant levels barely mix." : ratio < 1 ? "The closer the levels, the stronger the mixing." : "Coupling larger than the gap: nearly half and half.");
      }
    }
    status.innerHTML = txt;
  }

  sv.input.addEventListener("input", () => { v = +sv.input.value; update(); });
  sg.input.addEventListener("input", () => { gap = +sg.input.value; update(); });

  const html0 = typeof document !== "undefined" ? document.documentElement : null;
  const syncDark = () => {
    const dark = !!html0 && html0.classList.contains("dark");
    if (dark !== root.classList.contains("tl-dark")) root.classList.toggle("tl-dark", dark);
  };
  const obs = html0 && typeof MutationObserver !== "undefined" ? new MutationObserver(syncDark) : null;
  if (obs) obs.observe(html0, { attributes: true, attributeFilter: ["class"] });

  update();
  syncDark();
  return () => { if (obs) obs.disconnect(); };
}

export default { render };
export { levels };
