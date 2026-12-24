// The seed's paid accounts (prisma/seed/plans.js seedPlans): each subscription's record starts
// and is paid at the same moment. Left to the database's default, startedAt came a moment after
// Node's paidAt, and CHECK subscription_run_order ("paidAt" >= "startedAt") stopped the seed
// (24 Dec 2026)
import { describe, expect, it, vi } from 'vitest';

const runs = [];
vi.mock('../src/prisma.js', () => ({
  prisma: {
    user: { findUniqueOrThrow: async ({ where }) => ({ id: `id-${where.email}` }) },
    subscription: { create: async () => ({}) },
    subscriptionRun: { create: async ({ data }) => runs.push(data) },
  },
}));

const { seedPlans } = await import('../prisma/seed/plans.js');
const { seedAccounts } = await import('../prisma/seed/users.js');

describe('seedPlans', () => {
  it('gives each paid account a record that starts when it is paid', async () => {
    vi.spyOn(console, 'log').mockImplementation(() => {});
    await seedPlans();
    expect(runs).toHaveLength(seedAccounts.filter((a) => a.plan !== 'FREE').length);
    for (const run of runs) {
      expect(run.startedAt).toBeInstanceOf(Date);
      expect(run.paidAt.getTime()).toBe(run.startedAt.getTime());
    }
  });
});
