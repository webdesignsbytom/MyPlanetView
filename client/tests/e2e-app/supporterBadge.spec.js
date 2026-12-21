import { test, expect, HOME_MAP, HOME_SHARE_CODE, goInApp, mapReady, openMap, openSettings, openTool, pressTool, toolbar, sharedMapReady } from './fixtures.js';

// The supporter badge (docs/API.md "The supporter badge"; 24 Nov 2026, the user's wish): a paying
// member's plan is part of their map's banner, stitched into its band under the name (27 Nov
// 2026, the user's wish: it hung below the band), for everyone who opens it, share links too, and
// their Settings turn it off. The test user pays for Business. The banner is wide screens' only.

const banner = (page) => page.getByRole('region', { name: 'Map banner' });
const badgeIn = (where) => where.getByRole('link', { name: 'Business Class member. About our plans (opens in a new tab)' });

test('a paying member’s badge is in their banner, for everyone, until Settings turns it off', async ({ page }) => {
  await openMap(page);
  const badge = badgeIn(banner(page));
  await expect(badge).toBeVisible();
  // Inside the band, under the name
  const band = await banner(page).locator('[data-banner-band]').boundingBox();
  const name = await banner(page).locator('[data-banner-band] p').boundingBox();
  const tag = await badge.boundingBox();
  expect(tag.y).toBeGreaterThanOrEqual(name.y + name.height);
  expect(tag.y + tag.height).toBeLessThanOrEqual(band.y + band.height);
  expect(tag.x).toBeGreaterThan(band.x);
  expect(tag.x + tag.width).toBeLessThan(band.x + band.width);
  await expect(badge).toHaveAttribute('href', '/pricing');
  await expect(badge).toHaveAttribute('target', '_blank');

  // Through its share link too
  await pressTool(page, 'Share this map');
  const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  await dialog.getByRole('combobox', { name: 'Who can open it' }).selectOption('Anyone with the link');
  await expect(dialog.getByRole('combobox', { name: 'Who can open it' })).toHaveValue('ANYONE_WITH_LINK');
  await dialog.getByRole('button', { name: 'Close', exact: true }).click();
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect(page).toHaveURL(new RegExp(`/shared/${HOME_SHARE_CODE}$`));
  await expect(badgeIn(banner(page))).toBeVisible();

  // Settings show the owner their badge and its switch: off, it goes from the banner at once
  await goInApp(page, '/map');
  await mapReady(page);
  // In Settings' Preferences, "Travel class" (18 Dec 2026, the user's redesign)
  const { settings } = await openSettings(page, 'Preferences');
  await expect(settings.locator('[data-supporter-settings] [data-supporter-badge]')).toHaveText(/Business Class member/);
  const box = settings.getByRole('switch', { name: 'Show my Business Class badge' });
  await expect(box).toBeChecked();
  await settings.getByText('Show my Business Class badge', { exact: true }).click();
  await expect(box).not.toBeChecked();
  await expect(banner(page).locator('[data-supporter-badge]')).toHaveCount(0);
  await settings.getByRole('button', { name: 'Close Settings' }).click();

  // ...and from the share link
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect(page).toHaveURL(new RegExp(`/shared/${HOME_SHARE_CODE}$`));
  await expect(banner(page)).toBeVisible();
  await expect(banner(page).locator('[data-supporter-badge]')).toHaveCount(0);
});

test('through a share link, Settings has no badge switch, even for the owner', async ({ page }) => {
  await openMap(page);
  await pressTool(page, 'Share this map');
  const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  await dialog.getByRole('combobox', { name: 'Who can open it' }).selectOption('Anyone with the link');
  await dialog.getByRole('button', { name: 'Close', exact: true }).click();
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect(page).toHaveURL(new RegExp(`/shared/${HOME_SHARE_CODE}$`));
  // The same map's page stays on screen while the share page's code loads, so Settings could be
  // opened on it and go with it (CI, 24-26 Nov 2026): wait for the share page, which has no
  // sharing, as grouptrips.spec.js does
  await expect(toolbar(page).getByRole('button', { name: 'Share this map', exact: true })).toHaveCount(0);
  await mapReady(page);
  await expect(badgeIn(banner(page))).toBeVisible();
  const settings = await openTool(page, 'Map settings', 'Settings');
  await expect(settings.locator('[data-supporter-settings]')).toHaveCount(0);
});

// 14 Dec 2026, the user's report: "text isnt vertically centered on the first class banner".
// Capitals alone sat high in the tag (4px above them, 7.75px below): measured from the picture,
// the rows of lettering between the tag's edges, in the banner and in Settings.
async function letteringGaps(page, tag) {
  const png = await tag.screenshot();
  return page.evaluate(async (src) => {
    const img = new Image();
    img.src = src;
    await img.decode();
    const canvas = document.createElement('canvas');
    canvas.width = img.width;
    canvas.height = img.height;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, 0, 0);
    const { data } = ctx.getImageData(0, 0, img.width, img.height);
    // The words' columns (the middle of the tag, clear of the stars); a light pixel is foil
    const from = Math.round(img.width * 0.2);
    const to = Math.round(img.width * 0.8);
    const light = (y) => {
      let n = 0;
      for (let x = from; x < to; x += 1) {
        const i = (y * img.width + x) * 4;
        if (0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2] > 120) n += 1;
      }
      return n;
    };
    const rows = Array.from({ length: img.height }, (_, y) => light(y));
    // The edge's rows are light all across; the lettering's only in part
    const edge = rows.map((n, y) => (n > (to - from) * 0.9 ? y : null)).filter((y) => y !== null);
    const inside = { top: Math.max(...edge.filter((y) => y < img.height / 2)) + 1, bottom: Math.min(...edge.filter((y) => y > img.height / 2)) - 1 };
    const ink = rows.map((n, y) => (n > 0 && y >= inside.top && y <= inside.bottom ? y : null)).filter((y) => y !== null);
    return { above: Math.min(...ink) - inside.top, below: inside.bottom - Math.max(...ink) };
  }, `data:image/png;base64,${png.toString('base64')}`);
}

test('the badge’s lettering sits in the middle of its tag', async ({ page }) => {
  await openMap(page);
  const inBanner = await letteringGaps(page, banner(page).locator('[data-supporter-badge]'));
  expect(Math.abs(inBanner.above - inBanner.below)).toBeLessThanOrEqual(1.5);
  const { settings } = await openSettings(page, 'Preferences');
  const inSettings = await letteringGaps(page, settings.locator('[data-supporter-settings] [data-supporter-badge]'));
  expect(Math.abs(inSettings.above - inSettings.below)).toBeLessThanOrEqual(1.5);
});
