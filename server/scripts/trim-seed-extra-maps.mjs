// One-off for the live site (26 Dec 2026, the user's wish). The seed once gave the owner's and
// the special accounts' for-life memberships 2 extra maps, to put their other two free maps on
// the plan beside the main one. Now that all 3 free maps are on the plan, those 2 would make
// room for 5 maps on it: this brings each down to the seed's number now (0). It shows what it
// would change; with --apply it changes it. It never deletes anything, and leaves a membership
// an admin gave, a gift or a friend's reward alone (prisma/seed/liveAccounts.js
// trimSeededExtraMaps). The user runs it, from server/, with the live env file:
//   DOTENV_CONFIG_PATH=.env.production node scripts/trim-seed-extra-maps.mjs
//   DOTENV_CONFIG_PATH=.env.production node scripts/trim-seed-extra-maps.mjs --apply
// Env (DOTENV_CONFIG_PATH's file), then the seed's own connection (the direct URL)
import 'dotenv/config';
import '../prisma/seed/connection.js';
import { prisma } from '../src/prisma.js';
import { trimSeededExtraMaps } from '../prisma/seed/liveAccounts.js';
import { FREE_MAPS, planOf } from '../src/utils/constants/plans.js';

const apply = process.argv.includes('--apply');

function describe({ email, plan, from, to, ownedMaps }) {
  const keeps = FREE_MAPS + to;
  const owns = `owns ${ownedMaps} map${ownedMaps === 1 ? '' : 's'}`;
  const locked = ownedMaps > keeps ? `, more than the ${keeps} on the plan: the newest past them would take no new photos, none deleted` : '';
  return `${email}: ${planOf(plan).name} for life, ${from} → ${to} extra maps (${owns}${locked})`;
}

try {
  const grants = await trimSeededExtraMaps({ apply });
  if (!grants.length) console.log('Nothing to change: no seeded membership has more extra maps than the seed gives.');
  for (const grant of grants) console.log(`${apply ? 'Changed' : 'Would change'} ${describe(grant)}`);
  if (grants.length && !apply) console.log('Nothing changed yet. Run it again with --apply to make these changes.');
} catch (err) {
  console.error('Trimming the extra maps failed:', err);
  process.exitCode = 1;
} finally {
  await prisma.$disconnect();
}
