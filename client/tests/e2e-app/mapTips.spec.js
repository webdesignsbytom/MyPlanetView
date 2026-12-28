import { test, expect, MOCK_STORE_KEY, openMap, openSettings, openTool, openTipsFromSettings } from './fixtures.js';
import { COOKIE_POLICY_NAME, COOKIE_TIMER } from '../../src/utils/constants/constants.js';

// The tips the map opens with (MapTipsDialog, 17 Nov 2026): once a visit while the viewer's
// `showTips` setting is on; the dialog's box turns it off, Settings back on. One tip at a
// time with Previous and Next, and Settings' "Show the tips" opens them any time (23 Nov 2026; a "Tips" stamp until 24 Nov). The
// other tests start as if the tips had shown (fixtures.js `mapTips`).
test.use({ mapTips: true });

const tipsDialog = (page) => page.getByRole('dialog', { name: 'Tips', exact: true });
const tipHeading = (tips) => tips.locator('[data-tip] h3');

test.describe('Map tips', () => {
  test('they open with the map once a visit, one at a time, and the box turns them off', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const tips = tipsDialog(page);
    await expect(tips).toBeVisible();

    // A phone hears first that the site goes on the home screen (here from the browser's menu: in
    // development the browser makes no offer of its own), then about full screen (the menu's
    // Full screen: Chromium has it); a wide screen hears neither, and starts with countries
    const phone = page.viewportSize().width < 768;
    const next = tips.getByRole('button', { name: 'Next tip', exact: true });
    const previous = tips.getByRole('button', { name: 'Previous tip', exact: true });
    await expect(previous).toBeDisabled();
    if (phone) {
      await expect(tipHeading(tips)).toHaveText('Add it to your home screen');
      await expect(tips).toContainText('is a website, so there’s nothing to download from an app store');
      await expect(tips).toContainText('choose Install app or Add to Home screen');
      await next.click();
      await expect(tipHeading(tips)).toHaveText('Full screen');
      await expect(tips).toContainText('Open the Menu and choose Full screen');
      await next.click();
      await expect(tips).toContainText('Tap a country to open its ticket');
    } else {
      await expect(tipHeading(tips)).toHaveText('Countries');
      await expect(tips).toContainText('Click a country to open its ticket');
      await expect(tips.getByRole('button', { name: /^Tip \d+: Add it to your home screen$/ })).toHaveCount(0);
      await expect(tips.getByRole('button', { name: /^Tip \d+: Full screen$/ })).toHaveCount(0);
    }
    await expect(tips).toContainText(/Tip \d of \d/);

    // Back again, then a stamp jumps to a tip; the owner's last tip is sharing, where Next
    // becomes "Got it"
    await next.click();
    await previous.click();
    const share = tips.getByRole('button', { name: /^Tip \d+: Share your map$/ });
    await share.click();
    await expect(share).toHaveAttribute('aria-current', 'step');
    await expect(tipHeading(tips)).toHaveText('Share your map');
    await expect(tips).toContainText('no app to install and no account needed');
    await expect(next).toHaveCount(0);

    // Closed, they don't come back in the same visit
    await tips.getByRole('button', { name: 'Got it', exact: true }).click();
    await expect(tips).toBeHidden();
    await openMap(page);
    // (A tool opens and shuts: the tips would be over the map by then, and in its way)
    const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
    await stats.getByRole('button', { name: /^Close/ }).first().click();
    await expect(tipsDialog(page)).toHaveCount(0);

    // A new visit (a fresh tab's session) brings them back, until the box is ticked
    await page.evaluate(() => sessionStorage.clear());
    await openMap(page);
    await expect(tips).toBeVisible();
    await tips.getByRole('checkbox', { name: 'Don’t show these tips again' }).check();
    await expect
      .poll(() => page.evaluate((key) => JSON.parse(localStorage.getItem(key) || 'null')?.mapSettings?.showTips, MOCK_STORE_KEY))
      .toBe(false);
    await tips.getByRole('button', { name: /^Close/ }).first().click();

    await page.evaluate(() => sessionStorage.clear());
    await openMap(page);
    await expect(tipsDialog(page)).toHaveCount(0);

    // Settings still opens them, from the first ("Show the tips"; their own stamp until 24 Nov 2026)
    const again = await openTipsFromSettings(page);
    await expect(again).toContainText('Tip 1 of');
    await page.keyboard.press('ArrowRight');
    await expect(again).toContainText('Tip 2 of');
    await again.getByRole('button', { name: /^Close/ }).first().click();
    await expect(tipsDialog(page)).toHaveCount(0);

    // Settings turns them back on
    const { part: preferences } = await openSettings(page, 'Preferences');
    const tipsSwitch = preferences.getByRole('switch', { name: 'Tips when the map opens' });
    await expect(tipsSwitch).not.toBeChecked();
    await preferences.getByText('Tips when the map opens', { exact: true }).click();
    // On, and as they haven't had their turn this visit (shown only from Settings) they open at
    // once, over Settings, which hides the switch from the page's roles: read the setting instead
    // (27 Dec 2026: checking the switch raced the tips opening, and lost on a busy machine)
    await expect
      .poll(() => page.evaluate((key) => JSON.parse(localStorage.getItem(key) || 'null')?.mapSettings?.showTips, MOCK_STORE_KEY))
      .not.toBe(false);
    await expect(tipsDialog(page)).toBeVisible();
  });

  // 26 Nov 2026, the audit: on a phone's first visit the cookie pop-up covered the tips and
  // their Next button. The tips now wait until it's answered.
  // 17 Dec 2026, the user's wish: "anything on the map page inside the dashed border boxes have
  // the same thing. like stats, timeline": the tips' box is the pattern (paper-aged). The
  // statistics have no boxes since their redesign (18 Dec 2026, the user's drawing: figures under
  // gold lines), so only the timeline's rows are checked
  test('the timeline’s rows are filled as the tips’ box is', async ({ page }) => {
    await openMap(page);
    const tips = tipsDialog(page);
    await expect(tips).toBeVisible();
    const fillOf = (box) => box.evaluate((el) => {
      const style = getComputedStyle(el);
      return `${style.backgroundColor} ${style.backgroundImage}`;
    });
    const tipFill = await fillOf(tips.locator('[data-tip]'));
    expect(tipFill).toContain('radial-gradient');
    await tips.getByRole('button', { name: /^Close/ }).first().click();
    await expect(tips).toBeHidden();

    const timeline = await openTool(page, 'Timeline', 'Timeline');
    const row = timeline.locator('ol > li > *').first();
    await expect(row).toBeVisible();
    expect(await fillOf(row)).toBe(tipFill);
    // A row that opens something keeps its fill under the pointer: only its edge changes
    await row.hover();
    expect(await fillOf(row)).toBe(tipFill);
  });

  test('on a first visit they wait for the cookie pop-up to be answered', { tag: '@phone' }, async ({ page }) => {
    await page.addInitScript((key) => {
      if (!sessionStorage.getItem('e2e-cookies-cleared')) {
        sessionStorage.setItem('e2e-cookies-cleared', '1');
        localStorage.removeItem(key);
      }
    }, COOKIE_POLICY_NAME);
    await page.route(/googletagmanager\.com|google-analytics\.com/, (route) => route.abort());
    await openMap(page);
    const banner = page.getByRole('dialog', { name: 'Cookie choices' });
    await expect(banner).toBeVisible({ timeout: COOKIE_TIMER + 10000 });
    await expect(tipsDialog(page)).toHaveCount(0);
    await banner.getByRole('button', { name: 'No thanks' }).click();
    await expect(banner).toBeHidden();
    await expect(tipsDialog(page)).toBeVisible();
    await expect(tipsDialog(page).getByRole('button', { name: 'Next tip', exact: true })).toBeInViewport();
  });
});
