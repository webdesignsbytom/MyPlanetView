// Mock mode only: the admin's sign-ups by source (docs/API.md "Where sign-ups come from"): the
// server's domain/admin.js findSignupFunnel counted over the store, then its
// utils/signupSources.js signupSourcesView, copied here (compared with it by a test).
import { FUNNEL_STEPS } from '@/utils/admin/signupSources';
import { COUNTING_SUBSCRIPTION_STATUSES } from '@/utils/constants/plans';
import { DAY_MS } from '@/utils/functions/time';

const emptySteps = () => Object.fromEntries(FUNNEL_STEPS.map((step) => [step, 0]));
// Paying: a subscription that's active or past due (a trial is counted on its own)
const PAYING = new Set(COUNTING_SUBSCRIPTION_STATUSES.filter((status) => status !== 'trialing'));

/** The funnel's rows, as the server's query gives them: one per source and recent or not. */
export function signupFunnelRows(db, now = new Date()) {
  const recentFrom = now.getTime() - 30 * DAY_MS;
  const rows = new Map();
  for (const user of db.users || []) {
    const source = user.signupSource || '';
    const recent = new Date(user.createdAt).getTime() >= recentFrom;
    const key = `${source}|${recent}`;
    const row = rows.get(key) ?? { source, recent, ...emptySteps() };
    rows.set(key, row);
    const maps = (db.maps || []).filter((m) => m.ownerId === user.id);
    const mapIds = new Set(maps.map((m) => m.id));
    const born = (mapId, code) => (db.travellers || []).some((t) => t.mapId === mapId && t.birthCountryCode === code);
    const steps = {
      signedUp: true,
      verified: user.emailVerified !== false,
      markedCountry: (db.visits || []).some((v) => mapIds.has(v.mapId) && (v.status === 'VISITED' || v.status === 'LIVED') && !born(v.mapId, v.countryCode)),
      addedPhoto: (db.photos || []).some((p) => p.uploaderId === user.id),
      shared:
        maps.some((m) => m.linkAccess === 'ANYONE_WITH_LINK') ||
        (db.mapMembers || []).some((m) => mapIds.has(m.mapId)) ||
        (db.trips || []).some((t) => mapIds.has(t.mapId) && t.linkAccess === 'ANYONE_WITH_LINK') ||
        (db.invites || []).some((i) => i.invitedById === user.id),
      trial: (db.planTrials || []).some((t) => t.userId === user.id),
      paying: (db.subscriptions || []).some((s) => s.userId === user.id && PAYING.has(s.status)),
    };
    for (const step of FUNNEL_STEPS) if (steps[step]) row[step] += 1;
  }
  return [...rows.values()];
}

/** The server's signupSourcesView, word for word. */
export function signupSourcesView(rows) {
  const bySource = new Map();
  const totals = { recent: emptySteps(), allTime: emptySteps() };
  for (const row of rows || []) {
    const source = row.source || null;
    const entry = bySource.get(source) ?? { source, recent: emptySteps(), allTime: emptySteps() };
    for (const step of FUNNEL_STEPS) {
      const n = Number(row[step]) || 0;
      entry.allTime[step] += n;
      totals.allTime[step] += n;
      if (row.recent) {
        entry.recent[step] += n;
        totals.recent[step] += n;
      }
    }
    bySource.set(source, entry);
  }
  const sources = [...bySource.values()].sort((a, b) => {
    if (!a.source !== !b.source) return a.source ? -1 : 1;
    return b.allTime.signedUp - a.allTime.signedUp || String(a.source).localeCompare(String(b.source));
  });
  return { sources, totals };
}
