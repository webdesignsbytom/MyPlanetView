// What the GPU process's main thread spends its time on: the slices directly inside each
// task, by name, and per second of the trace.
// Usage: node gpuBreakdown.mjs <trace.json>
import fs from 'node:fs';

const { traceEvents: ev } = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const threads = new Map();
for (const e of ev) if (e.ph === 'M' && e.name === 'thread_name') threads.set(`${e.pid}:${e.tid}`, e.args.name);
const gpuKey = [...threads].find(([, n]) => n === 'CrGpuMain')?.[0];
if (!gpuKey) {
  console.log('no CrGpuMain in this trace');
  process.exit(0);
}
let t0 = Infinity;
let tEnd = 0;
for (const e of ev) if (e.ts > 0) { t0 = Math.min(t0, e.ts); tEnd = Math.max(tEnd, e.ts + (e.dur || 0)); }
const span = tEnd - t0;
const gpu = ev.filter((e) => `${e.pid}:${e.tid}` === gpuKey && e.ph === 'X').sort((a, b) => a.ts - b.ts);
const tasks = gpu.filter((e) => e.name === 'RunTask' || e.name === 'ThreadControllerImpl::RunTask');
const busy = tasks.reduce((a, t) => a + t.dur, 0);
console.log(`trace ${Math.round(span / 1000)} ms, CrGpuMain tasks ${tasks.length}, busy ${Math.round(busy / 1000)} ms (${Math.round((100 * busy) / span)}%)`);

// Every slice by name (self-inclusive durations, so nested ones overlap)
const byName = new Map();
for (const e of gpu) {
  if (e.name === 'RunTask' || e.name === 'ThreadControllerImpl::RunTask') continue;
  const x = byName.get(e.name) || { ms: 0, n: 0 };
  x.ms += e.dur / 1000;
  x.n++;
  byName.set(e.name, x);
}
console.log('\nSlices on CrGpuMain by total time (nested slices overlap):');
for (const [n, x] of [...byName].sort((a, b) => b[1].ms - a[1].ms).slice(0, 25)) console.log(`  ${Math.round(x.ms)} ms  x${x.n}  ${n}`);

// The task's posted-from location, when the trace has it
const from = new Map();
for (const t of tasks) {
  const src = t.args?.src_file ? `${t.args.src_file}:${t.args.src_func}` : t.args?.task?.posted_from?.function_name || t.args?.posted_from || '?';
  const x = from.get(src) || { ms: 0, n: 0 };
  x.ms += t.dur / 1000;
  x.n++;
  from.set(src, x);
}
console.log('\nTasks by where they were posted from:');
for (const [n, x] of [...from].sort((a, b) => b[1].ms - a[1].ms).slice(0, 12)) console.log(`  ${Math.round(x.ms)} ms  x${x.n}  ${n}`);

// Busy share per second
const perSec = new Array(Math.ceil(span / 1e6)).fill(0);
for (const t of tasks) {
  let s = t.ts;
  const end = t.ts + t.dur;
  while (s < end) {
    const sec = Math.floor((s - t0) / 1e6);
    const secEnd = t0 + (sec + 1) * 1e6;
    const piece = Math.min(end, secEnd) - s;
    if (sec >= 0 && sec < perSec.length) perSec[sec] += piece;
    s += piece;
  }
}
console.log('\nCrGpuMain busy % per second:', perSec.map((u) => Math.round(u / 1e4)).join(' '));

// Longest tasks and what's directly inside
console.log('\nLongest CrGpuMain tasks:');
for (const t of [...tasks].sort((a, b) => b.dur - a.dur).slice(0, 5)) {
  const inside = gpu.filter((e) => e !== t && e.ts >= t.ts && e.ts + e.dur <= t.ts + t.dur);
  const top = new Map();
  for (const e of inside) top.set(e.name, (top.get(e.name) || 0) + e.dur);
  console.log(`  at ${Math.round((t.ts - t0) / 1000)} ms, ${Math.round(t.dur / 1000)} ms:`, [...top].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([n, d]) => `${n} ${Math.round(d / 1000)}`).join(' | '));
}
