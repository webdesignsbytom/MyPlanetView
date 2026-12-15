import { test, expect, openMap, openTool } from './fixtures.js';

// No focus ring after a click or a tap, anywhere (15 Dec 2026, the user's wish: "things i do by
// accident keep causing these boxes to appear around headers or buttons"): a click then any key
// (a screenshot's shortcut, say) used to draw one. Moving with the keyboard still shows it.
// utils/layout/pointerFocusRing.js, index.css.

const outlineOf = (locator) => locator.evaluate((el) => getComputedStyle(el).outlineStyle);
const focusedOutline = (page, closest = null) =>
  page.evaluate((selector) => {
    const el = selector ? document.activeElement.closest(selector) : document.activeElement;
    return getComputedStyle(el).outlineStyle;
  }, closest);

test('a button clicked shows no ring when a key is pressed after; one reached by the keyboard does', async ({ page }) => {
  await openMap(page);
  const settings = await openTool(page, 'Map settings', 'Settings');
  const tabs = settings.getByRole('tab');
  const second = tabs.nth(1);
  await second.click();
  await expect(second).toBeFocused();
  await page.keyboard.press('a');
  expect(await outlineOf(second)).toBe('none');

  // The arrow moves to the first tab: the keyboard's ring shows
  await page.keyboard.press('ArrowLeft');
  await expect(tabs.first()).toBeFocused();
  expect(await focusedOutline(page)).not.toBe('none');
});

test('a picker’s card clicked shows no ring round it; moving to the next with an arrow does', async ({ page }) => {
  await openMap(page);
  const settings = await openTool(page, 'Map settings', 'Settings');
  const mono = settings.locator('label[data-map-style="mono"]');
  await mono.click();
  await expect(mono.locator('input')).toBeFocused();
  await page.keyboard.press('a');
  expect(await outlineOf(mono)).toBe('none');

  await page.keyboard.press('ArrowRight');
  await expect(mono.locator('input')).not.toBeFocused();
  expect(await focusedOutline(page, 'label')).not.toBe('none');
});
