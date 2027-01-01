import { prisma } from '../prisma.js';

// The daily jobs' small notes that must outlast the audit log's 90 days (1 Jan 2027): where a job
// working through a long outside list stopped, so its next run carries on from there (the Mux
// clean-up: services/stream/videos.js), the year a yearly reminder was last emailed
// (services/system/reminders.js), and when each daily job last ran, for the uptime monitor
// (`ran:<job>`, services/system/cronRuns.js; GET /health/daily-jobs)

/** The job's kept place, or null (start from the top). */
export const findCronCursor = async (job) =>
  (await prisma.cronCursor.findUnique({ where: { job }, select: { cursor: true } }))?.cursor ?? null;

/** Keep the job's place (null: from the top next time). */
export const saveCronCursor = (job, cursor) =>
  prisma.cronCursor.upsert({ where: { job }, create: { job, cursor }, update: { cursor } });

/** When each of these notes was last saved, by its key: `{ [job]: Date }` (a key never saved left out). */
export const findCronCursorTimes = async (jobs) =>
  Object.fromEntries(
    (await prisma.cronCursor.findMany({ where: { job: { in: jobs } }, select: { job: true, updatedAt: true } })).map((row) => [row.job, row.updatedAt])
  );
