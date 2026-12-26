// Writes src/content/countries/travelAdvice.generated.js: for each country guide, the UK's and
// Canada's official travel advice for that country (20 Dec 2026, the SEO review, docs/seo/reports/
// 2026-12-19.md 2.3: the guides' practical facts link to official advice). From the two
// governments' own lists, so every address is one they publish:
// - the UK's FCDO: https://www.gov.uk/api/content/foreign-travel-advice (each country's page);
// - Canada's: https://data.international.gc.ca/travel-voyage/index-alpha-eng.json (by ISO code).
// The US State Department's list was left out: its site refuses every automated check, so its
// links couldn't be confirmed.
//
// Run from client/: node scripts/generate-travel-advice.mjs [--verify]
// Reads no env file. --verify opens every address and leaves out any that doesn't answer 200.
// Re-run now and then (a government may rename a page) and after adding a guide.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { COUNTRY_BY_CODE } from '../src/utils/map/countries.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const contentDir = path.join(here, '../src/content/countries');
const OUT = path.join(contentDir, 'travelAdvice.generated.js');
const UK_LIST = 'https://www.gov.uk/api/content/foreign-travel-advice';
const CA_LIST = 'https://data.international.gc.ca/travel-voyage/index-alpha-eng.json';
const UA = 'Mozilla/5.0 (compatible; MyPlanetView-guides/1.0)';

// A guide whose country the UK's list names otherwise, or covers on another country's page
// (checked 20 Dec 2026: the USA's page covers its territories, Denmark's the Faroes and Greenland,
// Italy's the Vatican, Spain's the Canaries). null: the UK gives no advice for itself.
const UK_NAMES = {
  AS: 'usa', GU: 'usa', MP: 'usa', PR: 'usa', VI: 'usa', US: 'usa',
  BL: 'st martin and st barthelemy', MF: 'st martin and st barthelemy',
  BQ: 'bonaire sint eustatius saba',
  CG: 'congo',
  FM: 'federated states of micronesia',
  FO: 'denmark', GL: 'denmark',
  // The UK's one page for Antarctica, "Antarctica/British Antarctic Territory" (26 Dec 2026)
  AQ: 'antarctica british antarctic territory',
  IC: 'spain',
  KN: 'st kitts and nevis', LC: 'st lucia', VC: 'st vincent and the grenadines',
  MM: 'myanmar burma',
  NR: 'naoero',
  VA: 'italy',
  GB: null,
};

// The same for Canada's list, by ISO code (its Denmark page covers the Faroes, Morocco's Western
// Sahara, "Israel and Palestine" Palestine). null: no advice for itself, or none to be sure of.
const CA_CODES = { IC: 'ES', FO: 'DK', EH: 'MA', PS: 'IL', CA: null, VA: null };

const plain = (name) =>
  name.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/^the /, '').replace(/[^a-z]+/g, ' ').trim();

async function getJson(url) {
  const res = await fetch(url, { headers: { 'user-agent': UA, accept: 'application/json' } });
  if (!res.ok) throw new Error(`${url} answered ${res.status}`);
  return res.json();
}

async function answers(url) {
  try {
    const res = await fetch(url, { method: 'GET', redirect: 'follow', headers: { 'user-agent': UA } });
    return res.status;
  } catch {
    return 'failed';
  }
}

const codes = fs
  .readdirSync(contentDir)
  .filter((file) => /^[a-z]{2}\.json$/.test(file))
  .map((file) => file.slice(0, 2).toUpperCase())
  .sort();

const [ukList, caList] = await Promise.all([getJson(UK_LIST), getJson(CA_LIST)]);
const ukByName = new Map(
  ukList.links.children.map((page) => [plain(page.details?.country?.name || page.title), `https://www.gov.uk${page.base_path}`])
);
const caPage = (code) => {
  const slug = caList.data[code]?.eng?.['url-slug'];
  return slug ? `https://travel.gc.ca/destinations/${slug}` : null;
};

const advice = {};
const missing = [];
for (const code of codes) {
  const name = COUNTRY_BY_CODE[code]?.name;
  if (!name) throw new Error(`No country named for the guide ${code}`);
  const ukName = code in UK_NAMES ? UK_NAMES[code] : plain(name);
  const uk = ukName === null ? null : ukByName.get(ukName) || null;
  const caCode = code in CA_CODES ? CA_CODES[code] : code;
  const ca = caCode === null ? null : caPage(caCode);
  if (ukName !== null && !uk) missing.push(`${code} ${name}: the UK's`);
  if (caCode !== null && !ca) missing.push(`${code} ${name}: Canada's`);
  if (uk || ca) advice[code] = { ...(uk ? { uk } : {}), ...(ca ? { ca } : {}) };
}

if (process.argv.includes('--verify')) {
  const all = Object.entries(advice).flatMap(([code, links]) => Object.entries(links).map(([who, url]) => ({ code, who, url })));
  for (let i = 0; i < all.length; i += 4) {
    const batch = all.slice(i, i + 4);
    const statuses = await Promise.all(batch.map(({ url }) => answers(url)));
    batch.forEach(({ code, who, url }, j) => {
      if (statuses[j] !== 200) {
        missing.push(`${code}: ${url} answered ${statuses[j]}, left out`);
        delete advice[code][who];
        if (!Object.keys(advice[code]).length) delete advice[code];
      }
    });
  }
}

const today = new Date().toISOString().slice(0, 10);
const body = `// GENERATED by scripts/generate-travel-advice.mjs on ${today}: do not edit.
// Each country guide's official travel advice: the UK's (FCDO) and Canada's, from their own lists.

export const TRAVEL_ADVICE_CHECKED = '${today}';

export const TRAVEL_ADVICE = ${JSON.stringify(advice, null, 2)};
`;
fs.writeFileSync(OUT, body, 'utf8');
console.log(`✅ ${Object.keys(advice).length} of ${codes.length} guides have official advice (${path.relative(process.cwd(), OUT)})`);
if (missing.length) console.log(`⚠️  Not found:\n  ${missing.join('\n  ')}`);
