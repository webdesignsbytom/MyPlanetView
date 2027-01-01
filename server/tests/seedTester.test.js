// The tester (prisma/seed/users.js): a blank, verified Economy account for the browser test run
// (docs/launch/LOCAL-BROWSER-TESTS.md). Nothing else in the seed may name it, so it starts with
// no map, no plan record, no challenges and no shares, and its first sign-in is the welcome steps.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it, vi } from 'vitest';

vi.mock('../src/prisma.js', () => ({ prisma: {} }));
vi.mock('../src/auth.js', () => ({ auth: {}, disableAuthEmails: () => {} }));

const { seedAccounts, seedAccountOnPlan } = await import('../prisma/seed/users.js');

const TESTER = 'tester@gmail.com';
const SEED_DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), '../prisma/seed');

const seedFiles = (dir) =>
  fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return seedFiles(full);
    return /\.(js|json)$/.test(entry.name) ? [full] : [];
  });

describe('the tester’s account', () => {
  it('is a seeded Economy login', () => {
    expect(seedAccounts.find((a) => a.email === TESTER)).toEqual({
      role: 'USER',
      email: TESTER,
      password: '12345678',
      name: 'Riley Morgan',
      plan: 'FREE',
    });
  });

  it('comes after the others, so the lookups by role and plan still find Sam', () => {
    expect(seedAccounts.at(-1).email).toBe(TESTER);
    expect(seedAccountOnPlan('FREE').email).toBe('user@gmail.com');
    expect(seedAccounts.find((a) => a.role === 'USER').email).toBe('user@gmail.com');
  });

  it('is named by no other seed file, so it starts blank', () => {
    const naming = seedFiles(SEED_DIR)
      .filter((file) => path.basename(file) !== 'users.js')
      .filter((file) => fs.readFileSync(file, 'utf8').includes(TESTER));
    expect(naming).toEqual([]);
  });
});
