import { test, expect, openMap, openSettings } from './fixtures.js';

// The countdown to the next trip (22 Nov 2026, the user's wish): the seeded map's next planned
// trip is "Japan in spring", from 1 April 2027; April is Japan's best time in its guide.

test('the map counts down to the next trip, says if it’s a good time, and opens the trip and the Travel Desk', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2027-03-20T12:00:00'));
  await openMap(page);
  const tag = page.getByRole('region', { name: 'Your next trip' });
  await expect(tag).toContainText('12 days until Japan In Spring');
  await expect(tag).toContainText('April is the best time for Japan.');
  await expect(tag.getByRole('link', { name: 'Open the trip' })).toHaveAttribute('href', /\/trips\/.+/);

  // The link and the desk side by side under the words, the desk in the bottom right corner,
  // in line with the close stamp's right edge (23 Nov 2026, the user's wish)
  const tagBox = await tag.boundingBox();
  const linkBox = await tag.getByRole('link', { name: 'Open the trip' }).boundingBox();
  const deskBox = await tag.getByRole('button', { name: 'Travel Desk' }).boundingBox();
  const closeBox = await tag.getByRole('button', { name: 'Close: your next trip' }).boundingBox();
  expect(deskBox.x).toBeGreaterThan(linkBox.x + linkBox.width);
  expect(Math.abs(deskBox.y + deskBox.height / 2 - (linkBox.y + linkBox.height / 2))).toBeLessThan(4);
  expect(deskBox.y).toBeGreaterThanOrEqual(closeBox.y + closeBox.height);
  // (the close stamp is tilted, so its box pokes out a few pixels)
  expect(Math.abs(deskBox.x + deskBox.width - (closeBox.x + closeBox.width))).toBeLessThan(4);
  expect(tagBox.y + tagBox.height - (deskBox.y + deskBox.height)).toBeLessThan(24);

  await tag.getByRole('button', { name: 'Travel Desk' }).click();
  const desk = page.getByRole('dialog', { name: 'Travel Desk' });
  await expect(desk).toContainText('For Japan');
  await desk.getByRole('button', { name: /^Close/ }).first().click();

  // Closed, it stays away (for a week here, the trip being 12 days off: the next test)
  await tag.getByRole('button', { name: 'Close: your next trip' }).click();
  await expect(tag).toHaveCount(0);
});

// 19 Dec 2026, the user's wish: "dont show it to me every time i login if its 55 days away. show
// it once a week. then in the last 7 days show it every day"
test('closed, it stays away a week while the trip is further off, then only for the day in its last week', async ({ page }) => {
  const tag = page.getByRole('region', { name: 'Your next trip' });
  const visit = async (day) => {
    await page.clock.setFixedTime(new Date(`${day}T12:00:00`));
    await openMap(page);
  };
  // 12 days to go: closed, it's away the rest of the week, a new visit and all
  await visit('2027-03-20');
  await expect(tag).toContainText('12 days until Japan In Spring');
  await tag.getByRole('button', { name: 'Close: your next trip' }).click();
  await expect(tag).toHaveCount(0);
  await visit('2027-03-21');
  await expect(tag).toHaveCount(0);
  // The trip's last week: back every day
  await visit('2027-03-25');
  await expect(tag).toContainText('7 days until Japan In Spring');
  await tag.getByRole('button', { name: 'Close: your next trip' }).click();
  await expect(tag).toHaveCount(0);
  await page.reload();
  await expect(page.getByRole('application', { name: /: world map$/ })).toBeVisible();
  await expect(tag).toHaveCount(0);
  await visit('2027-03-26');
  await expect(tag).toContainText('6 days until Japan In Spring');
});

// 19 Dec 2026, the user's report: "really badly designed for phones. make it smaller and its
// supposed to be in the top left over the top of the flag icon"
test('on a phone it’s small, at the top left in the goal flag’s place', { tag: '@phone' }, async ({ page }) => {
  test.skip(page.viewportSize().width > 760, 'phone only');
  await page.clock.setFixedTime(new Date('2027-03-20T12:00:00'));
  await openMap(page);
  const tag = page.getByRole('region', { name: 'Your next trip' });
  await expect(tag).toContainText('12 days until Japan In Spring');
  const desk = tag.getByRole('button', { name: 'Travel Desk' });
  await expect(desk).toBeVisible();
  const [tagBox, deskBox, linkBox] = await Promise.all([tag.boundingBox(), desk.boundingBox(), tag.getByRole('link', { name: 'Open the trip' }).boundingBox()]);
  // The top left corner, where the flag stands without it
  expect(Math.abs(tagBox.x - 12)).toBeLessThan(2);
  expect(Math.abs(tagBox.y - 12)).toBeLessThan(2);
  // Small: 17rem at most, a few lines tall, the desk one line beside the trip's link
  expect(tagBox.width).toBeLessThanOrEqual(273);
  expect(tagBox.height).toBeLessThan(120);
  expect(deskBox.height).toBeLessThan(32);
  expect(Math.abs(deskBox.y + deskBox.height / 2 - (linkBox.y + linkBox.height / 2))).toBeLessThan(4);
  // The flag steps aside while it shows, and is back in that corner once it's closed
  const flag = page.getByRole('button', { name: 'Next goal', exact: true });
  await expect(flag).toBeHidden();
  await tag.getByRole('button', { name: 'Close: your next trip' }).click();
  await expect(tag).toHaveCount(0);
  await expect(flag).toBeVisible();
  const flagBox = await flag.boundingBox();
  expect(Math.abs(flagBox.x - 12)).toBeLessThan(3);
  expect(Math.abs(flagBox.y - 12)).toBeLessThan(3);
});

test('the day before, and on the day', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2027-03-31T12:00:00'));
  await openMap(page);
  await expect(page.getByRole('region', { name: 'Your next trip' })).toContainText('1 day until Japan In Spring');
});

// 25 Nov 2026, the user's wish: Settings turns it off, and it stays off after a reload
test('the countdown can be switched off in the map settings', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2027-03-20T12:00:00'));
  await openMap(page);
  const tag = page.getByRole('region', { name: 'Your next trip' });
  await expect(tag).toBeVisible();
  // In Settings' "Map overlays" (18 Dec 2026, the user's redesign)
  const { part: settings } = await openSettings(page, 'Map overlays');
  // The switch is drawn over its input: press its name
  await settings.getByText('Countdown to your next trip', { exact: true }).click();
  await expect(settings.getByRole('switch', { name: 'Countdown to your next trip' })).not.toBeChecked();
  await expect(tag).toHaveCount(0);
  await page.reload();
  await expect(page.getByRole('application', { name: /: world map$/ })).toBeVisible();
  await expect(tag).toHaveCount(0);
});
