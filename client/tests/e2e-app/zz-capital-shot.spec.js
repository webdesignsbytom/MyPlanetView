import { test, expect, openMap, openTool } from './fixtures.js';

// Temporary: a close look at the ticket's capital line (deleted after the check)
const OUT = 'C:/Users/User/AppData/Local/Temp/claude/s/039669750770/scratchpad';

test('capital line close-up', async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'France', exact: true }).click();
  const paris = page.getByRole('dialog', { name: 'France' }).locator('[data-capital="Q90"]');
  await expect(paris).toContainText('Capital: Paris');
  await paris.screenshot({ path: `${OUT}/capital-before.png`, scale: 'device' });
  await paris.getByRole('checkbox', { name: 'Been to Paris, the capital' }).check();
  await expect(paris.locator('[data-count-up]')).toBeVisible();
  await paris.screenshot({ path: `${OUT}/capital-ticked.png`, scale: 'device' });
});
