// Search simulation for Topic #120 — replicates assets/js/search.js
// scoring exactly (norm + score + content-first ordering) and runs it
// against the built search-index.json. Usage: node verify_cobra_search.js
const fs = require("fs");
const path = require("path");

const idx = JSON.parse(
  fs.readFileSync(path.join(__dirname, "..", "assets", "search-index.json"), "utf8")
);

function norm(s) {
  return (s || "").toLowerCase().replace(/[^a-z0-9\s]/g, " ");
}
function score(entry, words) {
  let s = 0;
  const h = norm(entry.h), t = norm(entry.t), p = norm(entry.p);
  for (const w of words) {
    if (!w) continue;
    if (h.indexOf(w) !== -1) s += 5;
    else if (p.indexOf(w) !== -1) s += 2;
    else if (t.indexOf(w) !== -1) s += 1;
    else return -1;
  }
  return s;
}
function runSearch(q) {
  const words = norm(q).split(/\s+/);
  const content = [], helper = [];
  for (const e of idx) {
    const s = score(e, words);
    if (s <= 0) continue;
    if (e.a === "helper") { helper.push({ e, s }); continue; }
    content.push({ e, s });
  }
  content.sort((a, b) => b.s - a.s);
  helper.sort((a, b) => b.s - a.s);
  return content.concat(helper);
}

let failures = 0;
function check(name, ok, detail) {
  console.log((ok ? "PASS " : "FAIL ") + name + (ok ? "" : " — " + detail));
  if (!ok) failures++;
}

const cobra = runSearch("cobra");
const cobraNew = cobra.filter(r => (r.e.a || "").startsWith("cobra-keeping-health-coverage-after-a-job-loss-in-"));
check('"cobra" returns all 50 new state entries', cobraNew.length === 50, `got ${cobraNew.length}`);
check('"cobra" top result is a new entry',
  cobra.length > 0 && (cobra[0].e.a || "").startsWith("cobra-keeping-health-coverage-after-a-job-loss-in-"),
  cobra.length ? cobra[0].e.h : "no results");
console.log(`  "cobra" total results: ${cobra.length}; new entries: ${cobraNew.length}; top 3:`);
cobra.slice(0, 3).forEach(r => console.log(`    [${r.s}] ${r.e.h} (${r.e.u}#${r.e.a})`));

const mn = runSearch("cobra minnesota");
check('"cobra minnesota" top result is the Minnesota entry',
  mn.length > 0 && mn[0].e.a === "cobra-keeping-health-coverage-after-a-job-loss-in-minnesota",
  mn.length ? `${mn[0].e.h} (${mn[0].e.u}#${mn[0].e.a})` : "no results");

const mini = runSearch("mini cobra");
const miniNew = mini.filter(r => (r.e.a || "").startsWith("cobra-keeping-health-coverage-after-a-job-loss-in-"));
check('"mini cobra" returns all 50 new state entries', miniNew.length === 50, `got ${miniNew.length}`);

const keep = runSearch("keep health coverage after job loss");
const keepNew = keep.filter(r => (r.e.a || "").startsWith("cobra-keeping-health-coverage-after-a-job-loss-in-"));
check('"keep health coverage after job loss" returns all 50 new state entries', keepNew.length === 50, `got ${keepNew.length}`);

if (failures) { console.log(`${failures} FAILURES`); process.exit(1); }
console.log("SEARCH SIMULATION PASSED");
