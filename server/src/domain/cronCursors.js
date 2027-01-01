import { prisma } from '../prisma.js';

// Where a daily job working through a long outside list stopped, so its next run carries on
// from there (the Mux clean-up: services/stream/videos.js; 1 Jan 2027)

/** The job's kept place, or null (start from the top). */
export const findCronCursor = async (job) =>
  (await prisma.cronCursor.findUnique({ where: { job }, select: { cursor: true } }))?.cursor ?? null;

/** Keep the job's place (null: from the top next time). */
export const saveCronCursor = (job, cursor) =>
  prisma.cronCursor.upsert({ where: { job }, create: { job, cursor }, update: { cursor } });
