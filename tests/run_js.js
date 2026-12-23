const fs = require("fs");
const M = require("../docs/masnaa.js");
const job = JSON.parse(fs.readFileSync(0, "utf8"));
const model = M.check(JSON.parse(fs.readFileSync(job.model, "utf8")));
process.stdout.write(JSON.stringify(job.runs.map((r) => M.logit(model, M.features(r)))));
