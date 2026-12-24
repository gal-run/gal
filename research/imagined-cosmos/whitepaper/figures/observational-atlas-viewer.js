const $ = (id) => document.getElementById(id);
const catalog = JSON.parse($("catalog").textContent);
const groups = catalog.groups,
  probe = $("probe"),
  rowSelect = $("row");
const format = (v) =>
  Number.isFinite(v)
    ? v === 0
      ? "0"
      : Math.abs(v) < 0.0001 || Math.abs(v) >= 1e5
        ? v.toExponential(4)
        : Number(v.toPrecision(6)).toString()
    : "";
const grouped = new Map();
for (const g of groups) {
  if (!grouped.has(g.family)) grouped.set(g.family, []);
  grouped.get(g.family).push(g);
}
for (const [family, items] of grouped) {
  const group = document.createElement("optgroup");
  group.label = family;
  for (const g of items) group.append(new Option(g.title, g.key));
  probe.append(group);
}
let current = groups.find((g) => g.key === "bao"),
  index = 1,
  filtered = [];
let scene = new ObservedScene($("orb"), $("labels"), catalog, (g, i) =>
  choose(g, i),
);
const checks = new Map();
for (const [family, tone] of Object.entries(colors)) {
  const label = document.createElement("div"),
    input = document.createElement("input"),
    name = document.createElement("button");
  label.className = "family";
  input.type = "checkbox";
  input.checked = true;
  input.value = family;
  input.setAttribute("aria-label", "Show " + family);
  name.type = "button";
  name.textContent = family;
  name.setAttribute("aria-label", "Inspect " + family);
  name.addEventListener("click", () => choose(grouped.get(family)[0], 0));
  label.style.setProperty("--tone", tone);
  label.append(input, name);
  $("legend").append(label);
  checks.set(family, input);
  input.addEventListener("change", () => {
    if (input.checked) scene.visible.add(family);
    else scene.visible.delete(family);
    scene.build();
    updateStatus();
  });
}
function rowName(r) {
  return (
    r.label +
    (Number.isFinite(r.z) ? " · z " + format(r.z) : "") +
    (Number.isFinite(r.theta) ? " · " + format(r.theta) + "′" : "")
  );
}
function choose(g, i) {
  current = g;
  index = i;
  probe.value = g.key;
  $("search").value = "";
  scene.inspectSky = false;
  $("skyread").textContent = "";
  if (g.family === "Supernovae") scene.sample = g.key;
  if (!scene.visible.has(g.family)) {
    scene.visible.add(g.family);
    checks.get(g.family).checked = true;
  }
  rebuildRows(i);
}
function rebuildRows(wanted) {
  const term = $("search").value.trim().toLowerCase();
  filtered = [];
  const opts = document.createDocumentFragment();
  current.rows.forEach((r, i) => {
    if (Number.isFinite(r.z) && !scene.hasZ(r.z)) return;
    if (term && !rowName(r).toLowerCase().includes(term)) return;
    filtered.push(i);
    opts.append(new Option(rowName(r), String(i)));
  });
  rowSelect.replaceChildren(opts);
  if (filtered.length) {
    index = filtered.includes(wanted) ? wanted : filtered[0];
    rowSelect.value = String(index);
  } else index = -1;
  show();
}
function updateStatus() {
  $("selectionCount").textContent =
    filtered.length.toLocaleString() +
    " of " +
    current.rows.length.toLocaleString() +
    " rows in this product. " +
    scene.hit.length.toLocaleString() +
    " located supernova entries visible.";
  $("geometry").textContent =
    (scene.scale === "near"
      ? "Expanded nearby distances"
      : "Linear comoving distance") + " · drag to orbit";
}
function link(parent, href, label) {
  const a = document.createElement("a");
  a.href = href;
  a.target = "_blank";
  a.rel = "noopener";
  a.textContent = label;
  parent.append(a);
}
function show() {
  const r = current.rows[index];
  $("use").textContent = current.use;
  $("title").textContent = current.title;
  $("notes").textContent = current.notes;
  $("source").replaceChildren();
  link(
    $("source"),
    current.source,
    current.family === "Predictions"
      ? "Method and numerical results"
      : "Paper or scientific source",
  );
  if (current.release) link($("source"), current.release, "Data release");
  if (r?.url) link($("source"), r.url, "Row source");
  $("cov").textContent = "";
  $("prev").disabled = filtered.indexOf(index) <= 0;
  $("next").disabled = filtered.indexOf(index) >= filtered.length - 1;
  if (!r) {
    $("rawrow").replaceChildren();
    $("value").textContent = "No matching entries";
    $("coord").textContent = "Adjust the redshift range or search.";
    scene.active = null;
    scene.marker = null;
    scene.build();
    drawChart();
    updateStatus();
    return;
  }
  const uncertainty = Number.isFinite(r.e)
    ? " ± " + format(r.e)
    : Number.isFinite(r.lo)
      ? " +" + format(r.hi) + " / −" + format(r.lo)
      : "";
  $("value").textContent =
    format(r.v) + uncertainty + (r.unit ? " " + r.unit : "");
  const info = [(current.quantity ? current.quantity + " · " : "") + r.label];
  if (Number.isFinite(r.z))
    info.push(
      "z " +
        format(r.z) +
        (Number.isFinite(r.zh) ? "   ·   heliocentric z " + format(r.zh) : "") +
        "   ·   fiducial χ " +
        format(chi(r.z) / 1000) +
        " Gpc",
    );
  if (Number.isFinite(r.ze))
    info.push("Hubble-diagram redshift uncertainty ±" + format(r.ze));
  if (r.label === "D_M / r_d")
    info.push("BAO angular ruler ≈ " + format(180 / Math.PI / r.v) + "°");
  if (r.label === "D_H / r_d")
    info.push("BAO redshift interval ≈ " + format(1 / r.v));
  if (r.tracer) info.push("Tracer · " + r.tracer);
  if (Number.isFinite(r.ra))
    info.push("RA " + format(r.ra) + "°   ·   Dec " + format(r.dec) + "°");
  if (r.survey !== undefined) info.push("Survey identifier " + r.survey);
  if (Number.isFinite(r.theta))
    info.push("Separation θ " + format(r.theta) + " arcmin");
  if (Number.isFinite(r.ell))
    info.push(
      "Multipole " +
        format(r.ell) +
        (Number.isFinite(r.lmin)
          ? "   ·   window " + r.lmin + "–" + r.lmax
          : ""),
    );
  if (current.geometry === "global")
    info.push("Global constraint · no individual sky coordinate");
  if (Number.isFinite(r.rho)) info.push("w₀, wₐ correlation " + format(r.rho));
  if (r.models)
    info.push(
      "Held-out redshift predictions · constant " +
        format(r.models.constant[0]) +
        " ± " +
        format(r.models.constant[1]) +
        " · octic " +
        format(r.models.octic[0]) +
        " ± " +
        format(r.models.octic[1]),
    );
  const raw = $("rawrow");
  raw.replaceChildren();
  const pairs = current.columns
    ? current.columns.map((k, j) => [k, current.rawRows[index][j]])
    : Object.entries(r).filter(([k]) => k !== "models");
  for (const [k, v] of pairs) {
    const term = document.createElement("dt"),
      val = document.createElement("dd");
    term.textContent = k;
    val.textContent = Array.isArray(v) ? v.join(", ") : String(v);
    raw.append(term, val);
  }
  for (const [k, v] of Object.entries(current.hashes || {})) {
    const term = document.createElement("dt"),
      val = document.createElement("dd");
    term.textContent = k + " · SHA-256";
    val.textContent = v;
    raw.append(term, val);
  }
  $("coord").textContent = info.join("\n");
  const cov = current.cov;
  if (cov && cov[index]) {
    let correlations = cov[index]
      .map((v, j) => ({ j, rho: v / Math.sqrt(cov[index][index] * cov[j][j]) }))
      .filter((x) => x.j !== index && Math.abs(x.rho) > 0.01)
      .sort((a, b) => Math.abs(b.rho) - Math.abs(a.rho));
    if (correlations.length)
      $("cov").textContent =
        "Strongest covariance link · " +
        rowName(current.rows[correlations[0].j]) +
        " · ρ " +
        format(correlations[0].rho);
  }
  scene.active = { group: current, row: r };
  scene.marker = null;
  scene.build();
  drawChart();
  updateStatus();
}
function drawChart() {
  const cv = $("chart"),
    box = cv.getBoundingClientRect();
  if (!box.width) return;
  const dpi = Math.min(devicePixelRatio || 1, 2);
  cv.width = Math.round(box.width * dpi);
  cv.height = Math.round(box.height * dpi);
  const ctx = cv.getContext("2d");
  ctx.scale(dpi, dpi);
  const w = box.width,
    h = box.height;
  ctx.clearRect(0, 0, w, h);
  const r = current.rows[index];
  if (!r) {
    $("chartnote").textContent = "";
    return;
  }
  let pts = [],
    xname = "row",
    yname = current.quantity || "value";
  if (current.key === "lowE" && current.curves) {
    pts = current.curves[index].map((y, j) => ({
      x: j * current.curveStep,
      y,
    }));
    xname = "Dℓ (µK²)";
    yname = "relative likelihood";
  } else if (current.geometry === "kernel") {
    for (const b of new Set(r.bins)) {
      const p = current.distributions.map((n) => ({
        x: n[0],
        y: n[b],
        series: b,
      }));
      pts.push(...p);
    }
    xname = "source redshift";
    yname = "source density";
  } else {
    const key = Number.isFinite(r.z)
      ? "z"
      : Number.isFinite(r.ell)
        ? "ell"
        : Number.isFinite(r.theta)
          ? "theta"
          : null;
    xname =
      key === "ell"
        ? "multipole ℓ"
        : key === "z"
          ? "redshift z"
          : key === "theta"
            ? "angular separation θ"
            : "row";
    current.rows.forEach((v, j) => {
      if (key === "z" && !scene.hasZ(v.z)) return;
      if (
        ["bao", "rsdLRG", "rsdQSO", "growthModel"].includes(current.key) &&
        v.label !== r.label
      )
        return;
      if (v.unit !== r.unit) return;
      pts.push({ x: key ? v[key] : j + 1, y: v.v, j });
    });
  }
  if (!pts.length) return;
  const xs = pts.map((v) => v.x),
    ys = pts.map((v) => v.y);
  if (r.models) ys.push(r.models.constant[0], r.models.octic[0]);
  if (Number.isFinite(r.e) && pts.some((v) => v.j === index))
    ys.push(r.v - r.e, r.v + r.e);
  const xmin = Math.min(...xs),
    xmax = Math.max(...xs),
    ymin = Math.min(...ys),
    ymax = Math.max(...ys);
  const X = (x) => 8 + ((w - 16) * (x - xmin)) / (xmax - xmin || 1),
    Y = (y) => h - 11 - ((h - 24) * (y - ymin)) / (ymax - ymin || 1);
  ctx.strokeStyle = "#465562";
  ctx.beginPath();
  ctx.moveTo(8, 4);
  ctx.lineTo(8, h - 9);
  ctx.lineTo(w - 6, h - 9);
  ctx.stroke();
  const connect =
    current.geometry === "kernel" ||
    current.key === "lowE" ||
    (current.rows.length > 1850 && current.family === "Microwave background");
  if (connect) {
    for (const tag of new Set(pts.map((v) => v.series))) {
      ctx.beginPath();
      ctx.strokeStyle = tag % 2 ? "#e9bd93" : "#89bbd3";
      let first = true;
      for (const v of pts.filter((p) => p.series === tag)) {
        if (first) ctx.moveTo(X(v.x), Y(v.y));
        else ctx.lineTo(X(v.x), Y(v.y));
        first = false;
      }
      ctx.stroke();
    }
  } else {
    ctx.fillStyle = colors[current.family];
    for (const v of pts) {
      ctx.globalAlpha = pts.length > 100 ? 0.45 : 0.9;
      ctx.fillRect(X(v.x) - 1, Y(v.y) - 1, 2.5, 2.5);
    }
    ctx.globalAlpha = 1;
  }
  const sel = pts.find((v) => v.j === index);
  if (sel) {
    if (Number.isFinite(r.e)) {
      ctx.strokeStyle = "#f9e4b6";
      ctx.beginPath();
      ctx.moveTo(X(sel.x), Y(r.v - r.e));
      ctx.lineTo(X(sel.x), Y(r.v + r.e));
      ctx.stroke();
    }
    ctx.strokeStyle = "#fff1d0";
    ctx.beginPath();
    ctx.arc(X(sel.x), Y(sel.y), 4.5, 0, TAU);
    ctx.stroke();
    if (r.models) {
      for (const [k, col] of [
        ["constant", "#8ad5cb"],
        ["octic", "#f49294"],
      ]) {
        ctx.fillStyle = col;
        ctx.fillRect(X(sel.x) - 2, Y(r.models[k][0]) - 2, 4, 4);
      }
    }
  }
  $("chartnote").textContent =
    xname +
    " " +
    format(xmin) +
    "–" +
    format(xmax) +
    "  ·  " +
    yname +
    " " +
    format(ymin) +
    "–" +
    format(ymax) +
    (r.unit && current.key !== "lowE" ? " " + r.unit : "");
}
probe.addEventListener("change", () =>
  choose(
    groups.find((g) => g.key === probe.value),
    0,
  ),
);
rowSelect.addEventListener("change", () => {
  index = Number(rowSelect.value);
  show();
});
$("search").addEventListener("input", () => rebuildRows(index));
for (const [btn, n] of [
  ["prev", -1],
  ["next", 1],
])
  $(btn).addEventListener("click", () => {
    const dest = filtered[filtered.indexOf(index) + n];
    if (dest !== undefined) {
      index = dest;
      rowSelect.value = String(index);
      show();
    }
  });
$("radial").addEventListener("change", () => {
  scene.scale = $("radial").value;
  scene.build();
  updateStatus();
});
for (const id of ["zmin", "zmax"])
  $(id).addEventListener("change", () => {
    const low = $("zmin").valueAsNumber,
      high = $("zmax").valueAsNumber;
    if (
      !Number.isFinite(low) ||
      !Number.isFinite(high) ||
      low < 0 ||
      high < low ||
      high > 1100
    ) {
      $("selectionCount").textContent =
        "Enter a redshift range from 0 to 1100 with minimum ≤ maximum.";
      return;
    }
    scene.zmin = low;
    scene.zmax = high;
    rebuildRows(index);
  });
$("plus").onclick = () => scene.zoomBy(1.2);
$("minus").onclick = () => scene.zoomBy(1 / 1.2);
$("reset").onclick = () => {
  scene.reset();
  $("skyread").textContent = "";
};
$("skyMode").onclick = () => {
  const g = groups.find((g) => g.key === "cmbprior");
  $("zmin").value = 0;
  scene.zmin = 0;
  $("zmax").value = 1100;
  scene.zmax = 1100;
  choose(g, 0);
  scene.inspectSky = true;
  $("skyread").textContent = "Select a position on the Planck temperature sky.";
};
$("opacity").addEventListener("input", () => {
  scene.opacity = Number($("opacity").value);
  scene.draw();
});
new ResizeObserver(drawChart).observe($("chart"));
choose(current, index);
