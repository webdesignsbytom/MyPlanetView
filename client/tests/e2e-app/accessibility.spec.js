import { createRequire } from 'node:module';
import { test, expect, goInApp, signOut } from './fixtures.js';

// The pages' accessibility, checked by axe-core against WCAG 2.2 AA (26 Nov 2026, the
// audit: cream lettering on the poster red, gold on the deep red, red words on paper, links
// told apart by colour alone and an unnamed file input; the launch checklist wants
// Lighthouse's accessibility score at 95 or more). Mock mode signs the test user in.

const AXE_SCRIPT = createRequire(import.meta.url).resolve('axe-core/axe.min.js');

const PAGES = [
  ['home', '/', 'h1'],
  ['about', '/about', 'h1'],
  ['FAQ', '/faq', 'h1'],
  ['pricing', '/pricing', '[data-current-plan]'],
  ['sign-up', '/sign-up', 'h1'],
  ['forgot password', '/forgot-password', 'h1'],
  ['account', '/account', 'h1'],
  ['countries', '/countries', '[data-country-finder]'],
  ['a country guide', '/countries/japan', 'h1'],
  ['a month', '/where-to-go/january', 'h1'],
  ['challenges', '/challenges', 'h1'],
  ['gifts', '/gifts', 'h1'],
  // The bucket list's own page (10 Dec 2026): the list, its progress and the form
  ['bucket list', '/bucket-list', '[data-bucket-row]'],
];

/** Every WCAG A and AA problem axe finds on the page, one line each. */
async function problems(page) {
  if (!(await page.evaluate(() => Boolean(window.axe)))) await page.addScriptTag({ path: AXE_SCRIPT });
  return page.evaluate(async () => {
    // eslint-disable-next-line no-undef
    const result = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] }, resultTypes: ['violations'] });
    return result.violations.flatMap((v) => v.nodes.map((node) => `${v.id}: ${node.target.join(' ')} (${node.failureSummary?.split('\n')[1]?.trim() ?? ''})`));
  });
}

test.describe('Accessibility', () => {
  for (const [name, path, ready] of PAGES) {
    test(`the ${name} page has no WCAG AA problems`, { tag: '@phone' }, async ({ page }) => {
      await page.goto(path);
      await expect(page.locator(ready).first()).toBeVisible();
      await page.waitForLoadState('networkidle');
      // Checked again until the page has settled: a lasting problem still fails, a moment of
      // one doesn't (CI, 27 Nov 2026: a nav tab measured over the frame's red as it drew)
      await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    });
  }

  // The daily landmark (9 Dec 2026), while it's played and once it's won (landmark #1 is in
  // Finland); its models' list takes a while on the dev server
  test('the daily landmark has no WCAG AA problems, playing or finished', { tag: '@phone' }, async ({ page }) => {
    await page.clock.setFixedTime(new Date('2026-12-09T12:00:00Z'));
    await page.goto('/daily');
    await expect(page.locator('[data-daily-guess-form]')).toBeVisible({ timeout: 60_000 });
    await page.waitForLoadState('networkidle');
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
    await page.getByRole('combobox', { name: 'Which country is it in?' }).fill('Finland');
    await page.getByRole('button', { name: 'Guess', exact: true }).click();
    await expect(page.locator('[data-daily-about] [data-daily-mark]')).toBeVisible({ timeout: 30_000 });
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
  });

  // Signed out, as mock mode signs the test user in on every load (3 Dec 2026: the first page in
  // the atlas look, cream and gold on green)
  // The bucket list with a thing being changed and another asked about before it's deleted
  test('the bucket list has no WCAG AA problems while a thing is changed or deleted', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/bucket-list');
    await expect(page.locator('[data-bucket-row]').first()).toBeVisible();
    await page.getByRole('button', { name: 'Change Swim with dolphins' }).click();
    await expect(page.getByRole('form', { name: 'Change Swim with dolphins' })).toBeVisible();
    await page.getByRole('button', { name: 'Delete Fly in a hot-air balloon' }).click();
    await expect(page.getByRole('group', { name: 'Delete Fly in a hot-air balloon?' })).toBeVisible();
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
  });

  test('the login page has no WCAG AA problems', { tag: '@phone' }, async ({ page }) => {
    await signOut(page);
    await goInApp(page, '/login');
    await expect(page.getByRole('heading', { level: 1, name: 'Welcome back' })).toBeVisible();
    await page.waitForLoadState('networkidle');
    await expect.poll(() => problems(page), { timeout: 15_000 }).toEqual([]);
  });

  test('the links inside sentences are underlined, not told apart by colour alone', async ({ page }) => {
    await page.goto('/forgot-password');
    const link = page.getByRole('link', { name: 'Go to login page' });
    await expect(link).toBeVisible();
    expect(await link.evaluate((el) => getComputedStyle(el).textDecorationLine)).toContain('underline');
  });

  test('the avatar’s file input is named and left out of the Tab order', async ({ page }) => {
    await page.goto('/account');
    const input = page.locator('#avatar-file');
    await expect(input).toHaveAttribute('aria-label', 'Choose an avatar picture');
    await expect(input).toHaveAttribute('tabindex', '-1');
  });
});
