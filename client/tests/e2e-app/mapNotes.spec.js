import { test, expect, openMap } from './fixtures.js';

// The map's notes that come and go share one place, one at a time with arrows between them
// (components/map/MapTagStack.jsx; 26 Nov 2026, the audit: stacked, they covered Alaska,
// Hawaii and the west coast on a desktop, and the top third of a phone's map). On 26 Nov
// 2026 the demo map has two: a moment's day ("3 years ago today: The Taj Mahal at dawn")
// and the countdown to Japan.

test('two notes share one place: the first shows, the arrows show the other', { tag: '@phone' }, async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-11-26T12:00:00'));
  await openMap(page);
  const anniversary = page.getByRole('region', { name: 'On this day' });
  const countdown = page.getByRole('region', { name: 'Your next trip' });
  const stepper = page.getByRole('group', { name: 'More notes' });

  await expect(anniversary).toContainText('3 years ago today');
  await expect(countdown).toHaveCount(0);
  await expect(stepper).toContainText('1 of 2');

  await stepper.getByRole('button', { name: 'Next note' }).click();
  await expect(countdown).toContainText('days until Japan In Spring');
  await expect(anniversary).toHaveCount(0);
  await expect(stepper).toContainText('2 of 2');

  // Round again, then closing one closes them both (16 Dec 2026, the user's wish: closing one
  // showed the next), each kept closed in its own way (the day's anniversary for the visit, the
  // countdown past it: 19 Dec 2026, a week while the trip is more than a week off)
  await stepper.getByRole('button', { name: 'Next note' }).click();
  await expect(anniversary).toBeVisible();
  await anniversary.getByRole('button', { name: 'Close: on this day' }).click();
  await expect(anniversary).toHaveCount(0);
  await expect(countdown).toHaveCount(0);
  await expect(stepper).toHaveCount(0);
  const kept = await page.evaluate(() => [sessionStorage.getItem('mpv:anniversaryTagClosed'), localStorage.getItem('mpv:tripCountdownClosed')]);
  expect(kept.every((value) => value && value.endsWith(':2026-11-26'))).toBe(true);
});

// 16 Dec 2026, the user's report: the arrows sat closer to the note above them than to the
// goal tag below
test('the note, its arrows and the goal tag under them are evenly spaced', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-11-26T12:00:00'));
  await openMap(page);
  const note = page.getByRole('region', { name: 'On this day' });
  const stepper = page.getByRole('group', { name: 'More notes' });
  // The tag itself: its button is the words inside it, beside the close stamp
  const goal = page.locator('[data-goal-tag]');
  await expect(note).toBeVisible();
  await expect(stepper).toBeVisible();
  await expect(goal).toBeVisible();
  const [above, middle, below] = await Promise.all([note.boundingBox(), stepper.boundingBox(), goal.boundingBox()]);
  const gapAbove = middle.y - (above.y + above.height);
  const gapBelow = below.y - (middle.y + middle.height);
  expect(gapAbove).toBeGreaterThan(0);
  expect(Math.abs(gapAbove - gapBelow)).toBeLessThan(1);
});

test('with one note there are no arrows', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2027-03-20T12:00:00'));
  await openMap(page);
  await expect(page.getByRole('region', { name: 'Your next trip' })).toBeVisible();
  await expect(page.getByRole('group', { name: 'More notes' })).toHaveCount(0);
});
