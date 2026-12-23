// The shipped model in plain JavaScript: same features, same trees, same scores as Python.
"use strict";

function features(r) {
  const omega = r.speed * 2 * Math.PI / 60;
  return [r.kind === 1 ? 1 : 0, r.kind === 2 ? 1 : 0, r.air, r.process, r.speed, r.torque, r.wear,
          r.process - r.air, r.torque * omega, r.torque * r.wear];
}

function check(payload) {
  if (payload.format !== "masnaa-trees-1" || !Array.isArray(payload.trees)) throw new Error("not a tree file");
  if (!(payload.threshold > 0 && payload.threshold < 1)) throw new Error("bad threshold");
  const width = payload.features.length;
  for (const t of payload.trees) {
    const n = t.value.length;
    for (const k of ["feature", "threshold", "left", "right", "leaf", "missing_left"])
      if (!Array.isArray(t[k]) || t[k].length !== n) throw new Error("a tree's lists differ in length");
    for (let i = 0; i < n; i++)
      if (!t.leaf[i] && !(t.feature[i] >= 0 && t.feature[i] < width && t.left[i] > i && t.left[i] < n && t.right[i] > i && t.right[i] < n))
        throw new Error("a tree points outside itself");
  }
  return payload;
}

function logit(payload, x) {
  let s = payload.baseline;
  for (const t of payload.trees) {
    let i = 0;
    while (!t.leaf[i]) i = x[t.feature[i]] <= t.threshold[i] ? t.left[i] : t.right[i];
    s += t.value[i];
  }
  return s;
}

function probability(payload, run) {
  return 1 / (1 + Math.exp(-logit(payload, features(run))));
}

// What pushes this run's risk up: each reading set to a typical value in turn.
const TYPICAL = { air: 300, process: 310, speed: 1500, torque: 40, wear: 100 };
function reasons(payload, run) {
  const base = logit(payload, features(run));
  return Object.keys(TYPICAL).map((k) => {
    const calm = { ...run, [k]: TYPICAL[k] };
    return { reading: k, effect: base - logit(payload, features(calm)) };
  }).sort((a, b) => b.effect - a.effect);
}

const Masnaa = { features, check, logit, probability, reasons };
if (typeof module !== "undefined") module.exports = Masnaa;
else globalThis.Masnaa = Masnaa;
