// Reads a Chrome trace: the page's main thread's longest tasks and what filled them,
// and how busy the compositor and GPU threads were.
// Usage: node readTrace.mjs <trace.json>
import fs from 'node:fs';

const { traceEvents: ev } = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const threads = new Map();
const procs = new Map();
for (const e of ev) {
  if (e.ph === 'M' && e.name === 'thread_name') threads.set(`${e.pid}:${e.tid}`, e.args.name);
  if (e.ph === 'M' && e.name === 'process_name') procs.set(e.pid, e.args.name);
}
const mainKeys = [...threads].filter(([, n]) => n === 'CrRendererMain').map(([k]) => k);
// The page's renderer: the main thread with the most events
const count = new Map();
for (const e of ev) {
  const k = `${e.pid}:${e.tid}`;
  if (mainKeys.includes(k)) count.set(k, (count.get(k) || 0) + 1);
}
const main = [...count].sort((a, b) => b[1] - a[1])[0][0];
const [mainPid] = main.split(':').map(Number);
let t0 = Infinity; for (const e of ev) if (e.ts > 0 && e.ts < t0) t0 = e.ts;
const ms = (us) => Math.round(us / 1000);

const onThread = (k) => ev.filter((e) => `${e.pid}:${e.tid}` === k && e.ph === 'X');
const mainEv = onThread(main);
const tasks = mainEv.filter((e) => e.name === 'RunTask' || e.name === 'ThreadControllerImpl::RunTask').sort((a, b) => b.dur - a.dur);
console.log('Page main thread', main, threads.get(main), '| process', procs.get(mainPid));
console.log('Main thread tasks over 50 ms:', tasks.filter((t) => t.dur > 50_000).length);
for (const t of tasks.slice(0, 6)) {
  if (t.dur < 50_000) break;
  const inside = mainEv.filter((e) => e !== t && e.ts >= t.ts && e.ts + (e.dur || 0) <= t.ts + t.dur);
  const byName = new Map();
  for (const e of inside) byName.set(e.name, (byName.get(e.name) || 0) + e.dur);
  const top = [...byName].sort((a, b) => b[1] - a[1]).slice(0, 12).map(([n, d]) => `${n} ${ms(d)}`);
  const fns = inside.filter((e) => e.name === 'FunctionCall' || e.name === 'EventDispatch' || e.name === 'TimerFire' || e.name === 'FireAnimationFrame').sort((a, b) => b.dur - a.dur).slice(0, 4).map((e) => `${e.name} ${ms(e.dur)}ms ${JSON.stringify(e.args?.data || {}).slice(0, 160)}`);
  console.log(`\n  task at ${ms(t.ts - t0)} ms, ${ms(t.dur)} ms:`);
  console.log('   inside (ms, overlapping):', top.join(' | '));
  for (const f of fns) console.log('   ', f);
}

// Busy time of every thread of the page's renderer and the GPU process, in the trace
const busy = new Map();
for (const e of ev) {
  if (e.ph !== 'X' || !e.dur) continue;
  if (!(e.name === 'RunTask' || e.name === 'ThreadControllerImpl::RunTask' || e.name === 'ThreadPool_RunTask')) continue;
  const k = `${e.pid}:${e.tid}`;
  busy.set(k, (busy.get(k) || 0) + e.dur);
}
let span = 0; for (const e of ev) if (e.ts > 0) span = Math.max(span, e.ts + (e.dur || 0) - t0);
console.log(`\nTrace span ${ms(span)} ms. Busiest threads (task time):`);
for (const [k, d] of [...busy].sort((a, b) => b[1] - a[1]).slice(0, 10)) {
  const pid = Number(k.split(':')[0]);
  console.log(`  ${threads.get(k) || k} [${procs.get(pid) || pid}] ${ms(d)} ms (${Math.round((100 * d) / span)}%)`);
}

// Longest single events of any kind on the GPU process's main thread and the compositor
for (const want of ['CrGpuMain', 'VizCompositorThread', 'Compositor']) {
  const keys = [...threads].filter(([, n]) => n === want).map(([k]) => k);
  for (const k of keys) {
    const list = onThread(k).filter((e) => e.dur > 50_000).sort((a, b) => b.dur - a.dur).slice(0, 5);
    if (list.length) console.log(`\nLongest on ${want} [${procs.get(Number(k.split(':')[0]))}]:`, list.map((e) => `${e.name} ${ms(e.dur)}ms at ${ms(e.ts - t0)}`).join(' | '));
  }
}
