import { test, expect, HOME_MAP, openMap, openShareRow, pressTool } from './fixtures.js';

// The share dialog for links (29 Nov 2026, the user's wish; docs/FEATURE-PLAN.md "Sharing links"):
// every link box's "Share" opens it, with a ready-made message to change, then chat apps, a text,
// email from the sender's own app, social sites and copying. The ways to send open their app's
// address; here window.open is caught, so nothing leaves the test.

const SEEDED = 'Two years on the road';
// The seeded challenge runs to the end of 2026; a finished one has no invite card
const seededRunning = () => Date.now() < Date.parse('2027-01-01T00:00:00Z');

const catchOpened = (page) =>
  page.evaluate(() => {
    window.__opened = [];
    window.open = (url) => {
      window.__opened.push(url);
      return null;
    };
  });
const opened = (page) => page.evaluate(() => window.__opened);

test.describe('Sending a link', () => {
  test('a challenge’s link goes by WhatsApp with its ready-made message, changed or not', { tag: '@phone' }, async ({ page }) => {
    test.skip(!seededRunning(), 'the seeded challenge has ended');
    await page.goto('/challenges');
    await page.getByRole('region', { name: 'Your challenges' }).getByRole('link', { name: SEEDED }).click();
    await expect(page.getByRole('heading', { level: 1, name: SEEDED })).toBeVisible();
    const invite = page.getByRole('region', { name: 'Invite friends' });
    const link = await invite.getByRole('textbox', { name: 'Join link' }).inputValue();
    await catchOpened(page);

    await invite.getByRole('button', { name: 'Share the link' }).click();
    const dialog = page.getByRole('dialog', { name: 'Share the link' });
    const message = dialog.getByRole('textbox', { name: 'Your message' });
    // The user's wording, the sender by their first name
    await expect(message).toHaveValue(`Charlie challenges you to ${SEEDED}. Try and beat Charlie on My Planet View:`);
    const ways = dialog.getByRole('list', { name: 'Send it with' });
    for (const name of ['WhatsApp', 'Telegram', 'Email', 'Facebook', 'X']) await expect(ways.getByRole('button', { name, exact: true })).toBeVisible();
    // Texts and Messenger only where a finger is the pointer
    const touch = await page.evaluate(() => matchMedia('(pointer: coarse)').matches);
    await expect(ways.getByRole('button', { name: 'Text message' })).toHaveCount(touch ? 1 : 0);

    await ways.getByRole('button', { name: 'WhatsApp' }).click();
    let sent = new URL((await opened(page))[0]);
    expect(sent.origin).toBe('https://wa.me');
    expect(sent.searchParams.get('text')).toBe(`Charlie challenges you to ${SEEDED}. Try and beat Charlie on My Planet View: ${link}`);

    // Changed words go as changed; X takes the link apart from them
    await message.fill('Race you!');
    await ways.getByRole('button', { name: 'X', exact: true }).click();
    sent = new URL((await opened(page))[1]);
    expect(sent.origin + sent.pathname).toBe('https://x.com/intent/post');
    expect(sent.searchParams.get('text')).toBe('Race you!');
    expect(sent.searchParams.get('url')).toBe(link);

    // Or copied, to paste anywhere: each field has its copy icon inside it, at its right
    await expect(dialog.getByRole('textbox', { name: 'The link goes after it' })).toHaveValue(link);
    const copyMessage = dialog.getByRole('button', { name: 'Copy the message and link' });
    await copyMessage.click();
    await expect(copyMessage).toHaveAttribute('data-copied', 'true');
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(`Race you! ${link}`);
    for (const which of ['message', 'link']) {
      const field = await dialog.locator(`[data-copy-field="${which}"]`).locator('textarea, input').boundingBox();
      const icon = await dialog.locator(`[data-copy-field="${which}"] button`).boundingBox();
      expect(icon.x).toBeGreaterThan(field.x + field.width / 2);
      expect(icon.x + icon.width).toBeLessThanOrEqual(field.x + field.width);
      expect(icon.y).toBeGreaterThanOrEqual(field.y);
      expect(icon.y + icon.height).toBeLessThanOrEqual(field.y + field.height);
    }
    // The ways to send are one width, in even columns
    const widths = await ways.locator('[data-send-via]').evaluateAll((buttons) => buttons.map((b) => Math.round(b.getBoundingClientRect().width)));
    expect(new Set(widths).size).toBe(1);
    // A boarding pass: the ways are its stub, behind the perforation, each a stamp with its name under it
    await expect(dialog.locator('[data-send-pass] [data-send-rule]').getByRole('list', { name: 'Send it with' })).toBeVisible();
    const whatsapp = ways.getByRole('button', { name: 'WhatsApp' });
    const stamp = await whatsapp.locator('[data-send-stamp]').boundingBox();
    const name = await whatsapp.getByText('WhatsApp').boundingBox();
    expect(name.y).toBeGreaterThanOrEqual(stamp.y + stamp.height - 1);
    // Every way stays inside the ticket
    const pass = await dialog.locator('[data-send-pass]').boundingBox();
    for (const box of await ways.locator('[data-send-via]').evaluateAll((buttons) => buttons.map((b) => b.getBoundingClientRect().toJSON()))) {
      expect(box.left).toBeGreaterThanOrEqual(pass.x);
      expect(box.right).toBeLessThanOrEqual(pass.x + pass.width);
    }

    await page.keyboard.press('Escape');
    await expect(dialog).toHaveCount(0);
    await expect(invite.getByRole('button', { name: 'Share the link' })).toBeVisible();
  });

  test('the map’s link opens the share dialog over the sharing dialog, which stays open behind it', async ({ page }) => {
    await openMap(page);
    await pressTool(page, 'Share this map');
    const sharing = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
    await openShareRow(sharing, 'People with access');
    await expect(sharing.getByRole('region', { name: 'People with access' })).toBeVisible();
    const link = await sharing.getByRole('textbox', { name: 'Share link' }).inputValue();
    await catchOpened(page);

    await sharing.getByRole('button', { name: 'Share the link' }).click();
    const dialog = page.getByRole('dialog', { name: 'Share the link' });
    await expect(dialog.getByRole('textbox', { name: 'Your message' })).toHaveValue('Have a look at my travel map on My Planet View:');
    await dialog.getByRole('button', { name: 'Telegram' }).click();
    const sent = new URL((await opened(page))[0]);
    expect(sent.origin + sent.pathname).toBe('https://t.me/share/url');
    expect(sent.searchParams.get('url')).toBe(link);

    // Escape closes only the newest dialog
    await page.keyboard.press('Escape');
    await expect(dialog).toHaveCount(0);
    await expect(sharing.getByRole('region', { name: 'People with access' })).toBeVisible();
  });
});
