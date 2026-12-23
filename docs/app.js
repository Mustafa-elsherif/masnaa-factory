"use strict";
// Replays the test runs on six machines and scores each run with the shipped model.
{
  const $ = (id) => document.getElementById(id);
  const NS = "http://www.w3.org/2000/svg";
  const TYPES = ["Low", "Medium", "High"];
  const LABEL = { air: "air temperature", process: "process temperature", speed: "speed", torque: "torque", wear: "tool wear" };
  const MACHINES = 6;
  let model, replay, runs = [], next = 0, timer = 0, playing = true, history = [], alarms = [];
  let level = 0.5, ratio = 10;

  function el(tag, text, cls) { const n = document.createElement(tag); if (text !== undefined) n.textContent = text; if (cls) n.className = cls; return n; }
  function svg(tag, attrs, text) { const n = document.createElementNS(NS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); if (text !== undefined) n.textContent = text; return n; }
  const pct = (p) => (p * 100 < 1 ? "<1" : Math.round(p * 100)) + "%";

  // The cheapest alarm level on the runs scored so far, for a given cost ratio.
  function cheapest(r) {
    const seen = history.filter((h) => h.scored);
    if (seen.length < 50) return model.threshold;
    const levels = [...new Set(seen.map((h) => h.p))].sort((a, b) => a - b);
    let best = model.threshold, cost = Infinity;
    for (const t of levels) {
      let c = 0;
      for (const h of seen) c += h.p >= t ? 1 : h.failed ? r : 0;
      if (c < cost) { cost = c; best = t; }
    }
    return best;
  }

  function buildMachines() {
    $("line").replaceChildren(...Array.from({ length: MACHINES }, (_, i) => {
      const card = el("article", undefined, "glass machine");
      card.id = "m" + i;
      const head = el("header");
      head.append(el("h3", "Mill " + (i + 1)), el("span", "–", "badge"));
      const meter = el("div", undefined, "meter");
      meter.append(el("b"));
      const list = el("dl");
      for (const k of ["torque", "speed", "wear"]) list.append(el("dt", LABEL[k]), el("dd", "–"));
      card.append(head, el("p", "–", "risk"), meter, list, el("p", "", "why"));
      return card;
    }));
  }

  function showMachine(i, run) {
    const card = $("m" + i);
    const alarm = run.p >= level;
    card.className = "glass machine" + (alarm ? " alarm" : "") + (run.failed ? " down" : "");
    card.querySelector(".badge").textContent = TYPES[run.kind];
    card.querySelector(".risk").textContent = pct(run.p);
    card.querySelector(".meter b").style.width = Math.max(run.p * 100, 2) + "%";
    const values = card.querySelectorAll("dd");
    values[0].textContent = run.torque.toFixed(1) + " Nm";
    values[1].textContent = Math.round(run.speed) + " rpm";
    values[2].textContent = Math.round(run.wear) + " min";
    const top = Masnaa.reasons(model, run)[0];
    card.querySelector(".why").textContent = run.p >= 0.05 && top.effect > 0 ? "Driven by " + LABEL[top.reading] : "Within normal range";
  }

  function drawChart() {
    const box = $("chart");
    const w = box.clientWidth || 600, h = box.clientHeight || 270, pad = { l: 40, r: 8, t: 10, b: 24 };
    box.setAttribute("viewBox", `0 0 ${w} ${h}`);
    box.replaceChildren();
    const shown = history.slice(-60), step = (w - pad.l - pad.r) / 60, bw = Math.max(step * 0.6, 1);
    // A square-root scale, so that low but rising risk is still visible.
    const y = (p) => pad.t + (h - pad.t - pad.b) * (1 - Math.sqrt(p));
    for (const p of [0, 0.01, 0.1, 0.25, 0.5, 1]) {
      box.append(svg("line", { class: "grid", x1: pad.l, x2: w - pad.r, y1: y(p), y2: y(p) }));
      box.append(svg("text", { x: pad.l - 6, y: y(p) + 4, "text-anchor": "end" }, Math.round(p * 100) + "%"));
    }
    shown.forEach((r, i) => {
      const x = pad.l + i * step + (step - bw) / 2;
      const top = y(Math.max(r.p, 0.0004));
      box.append(svg("rect", { class: "bar" + (r.p >= level ? " hot" : ""), x, y: top, width: bw, height: h - pad.b - top, rx: Math.min(bw / 2, 3) }));
      if (r.failed) box.append(svg("circle", { class: "fail", cx: x + bw / 2, cy: h - pad.b + 10, r: 4 }));
    });
    box.append(svg("line", { class: "level", x1: pad.l, x2: w - pad.r, y1: y(level), y2: y(level) }));
    $("risk-note").textContent = "Dashed line: alarm level. Red dots: runs that failed.";
  }

  function totals() {
    let caught = 0, missed = 0, falses = 0, raised = 0;
    for (const r of history) {
      const alarm = r.p >= level;
      raised += alarm;
      if (r.failed) alarm ? caught++ : missed++;
      else if (alarm) falses++;
    }
    $("t-runs").textContent = history.length.toLocaleString("en");
    $("t-caught").textContent = caught;
    $("t-missed").textContent = missed + " missed";
    $("t-false").textContent = falses;
    // Without a model every failure is a breakdown; with it, misses still are, and alarms cost one each.
    const without = (caught + missed) * ratio, withModel = missed * ratio + raised;
    const saved = Math.round(without - withModel);
    $("t-saving").textContent = saved.toLocaleString("en");
  }

  function addAlarm(run, machine) {
    alarms.unshift({ run, machine });
    alarms = alarms.slice(0, 20);
    $("alarm-list").replaceChildren(...alarms.map(({ run: r, machine: m }) => {
      const li = el("li", undefined, r.failed ? "true" : "");
      const text = el("span", "Mill " + (m + 1) + ": risk " + pct(r.p) + ", " + LABEL[Masnaa.reasons(model, r)[0].reading]);
      li.append(el("i"), text, el("em", r.failed ? (r.mode ? r.mode + " failure" : "failure") : "no failure found"));
      return li;
    }));
  }

  function tick() {
    if (next >= runs.length) { next = 0; history = []; alarms = []; }
    const machine = next % MACHINES, run = runs[next++];
    history.push(run);
    if (run.p >= level) addAlarm(run, machine);
    showMachine(machine, run);
    drawChart();
    totals();
  }

  function setLevel() {
    ratio = Number($("ratio").value);
    $("ratio-label").textContent = ratio;
    level = ratio === 10 ? model.threshold : cheapest(ratio);
    $("dial-value").textContent = pct(level);
    $("dial-arc").setAttribute("stroke-dasharray", `${367 * Math.min(level * 2, 1)} 490`);
    drawChart();
    totals();
  }

  function schedule() {
    clearInterval(timer);
    if (playing) timer = setInterval(tick, 1400 / Number($("speed").value));
  }

  function importance(rows) {
    const entries = Object.entries(rows).filter(([, v]) => v > 0.002).slice(0, 6);
    const most = entries[0][1];
    const names = { power_w: "Power", strain_nm_min: "Strain", wear_min: "Tool wear", type_m: "Medium variant", torque_nm: "Torque", air_k: "Air temperature", type_h: "High variant", speed_rpm: "Speed" };
    $("importance").replaceChildren(...entries.map(([k, v]) => {
      const row = el("div");
      const bar = el("b");
      bar.style.width = (v / most * 100) + "%";
      row.append(el("span", names[k] || k), bar, el("em", v.toFixed(2)));
      return row;
    }));
  }

  $("play").addEventListener("click", () => {
    playing = !playing;
    $("play").setAttribute("aria-label", playing ? "Pause" : "Play");
    $("play").querySelector("svg").innerHTML = playing
      ? '<rect x="7" y="5" width="3.5" height="14" rx="1"/><rect x="13.5" y="5" width="3.5" height="14" rx="1"/>'
      : '<path d="M8 5l11 7-11 7z"/>';
    schedule();
  });
  // Remember the two sliders for the next visit; storage can be missing or blocked.
  function remember() {
    try { localStorage.setItem("masnaa", JSON.stringify({ speed: $("speed").value, ratio: $("ratio").value })); } catch { /* not kept */ }
  }
  try {
    const saved = JSON.parse(localStorage.getItem("masnaa") || "{}");
    if (saved.speed) $("speed").value = saved.speed;
    if (saved.ratio) $("ratio").value = saved.ratio;
  } catch { /* defaults */ }
  $("speed").addEventListener("input", () => { schedule(); remember(); });
  $("ratio").addEventListener("input", () => { setLevel(); remember(); });
  // Space pauses and resumes, unless a slider has the focus.
  document.addEventListener("keydown", (e) => {
    if (e.code === "Space" && e.target.tagName !== "INPUT" && e.target.tagName !== "BUTTON") { e.preventDefault(); $("play").click(); }
  });

  buildMachines();
  Promise.all(["model.json", "replay.json", "results.json"].map((f) => fetch(f).then((r) => { if (!r.ok) throw new Error(f); return r.json(); })))
    .then(([m, r, results]) => {
      model = Masnaa.check(m);
      replay = r;
      runs = r.failed.map((_, i) => {
        const run = { kind: r.kind[i], air: r.air[i], process: r.process[i], speed: r.speed[i], torque: r.torque[i], wear: r.wear[i], failed: r.failed[i], mode: r.mode[i], scored: true };
        run.p = Masnaa.probability(model, run);
        return run;
      });
      importance(results.importance);
      const names = { air_k: "Air temperature", process_k: "Process temperature", temperature_gap_k: "Temperature gap", torque_nm: "Torque", speed_rpm: "Speed", wear_min: "Tool wear", power_w: "Power", strain_nm_min: "Strain" };
      $("drift").replaceChildren(...Object.entries(names).map(([k, label]) => {
        const d = results.drift_train_to_test[k], card = el("div", undefined, d.verdict);
        card.append(el("span", label), el("b", d.index.toFixed(2)), el("em", d.verdict));
        return card;
      }));
      // Open on the first stretch of 60 runs that holds two failures, so the board starts busy.
      let start = 0;
      for (let i = 0; i + 60 <= runs.length; i += MACHINES)
        if (runs.slice(i, i + 60).filter((r) => r.failed).length >= 2) { start = i; break; }
      next = start;
      for (let i = 0; i < 60; i++) tick();
      setLevel();
      schedule();
      const watcher = new ResizeObserver(drawChart);
      watcher.observe($("chart"));
    })
    .catch(() => { $("risk-note").textContent = "The model could not be loaded."; });
}
