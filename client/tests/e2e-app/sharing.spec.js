import { test, expect, HOME_MAP, HOME_SHARE_CODE, MOCK_STORE_KEY, SAM_MAP, SAM_SHARE_CODE, expectMapOpen, expectStats, goInApp, mapReady, sharedMapReady, openMap, openShareRow, openSwitcher, openTool, openTrips, pressTool, settingsPart, showsBanner, showTools, signOut, toolbar } from './fixtures.js';

// The dialog with one of its rows open, Manage access unless told (17 Dec 2026, the user's design
// and wishes: its rows fold open under themselves, one at a time)
async function openShareDialog(page, row = 'Manage access') {
  await pressTool(page, 'Share this map');
  const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  await openShareRow(dialog, row);
  return dialog;
}
const inviteRow = (dialog) => openShareRow(dialog, 'Invite people');
const accessRow = (dialog) => openShareRow(dialog, 'Manage access');

const people = (dialog) => dialog.getByRole('region', { name: 'People with access' }).getByRole('listitem');

/**
 * Watches the page for the share dialog (17 Dec 2026, the user's wish: a loading stamp, and the
 * dialog only once everything has loaded): each change of what shows is noted, 'loading' for the
 * stamp, 'whole' for the dialog with its people (and, given `shows`, its slideshows' count),
 * 'part' for the dialog without them. Read with `shareSeen(page)`.
 */
async function watchShareDialog(page, { shows }) {
  await page.evaluate((needShows) => {
    const seen = [];
    window.__shareSeen = seen;
    const look = () => {
      const dialog = [...document.querySelectorAll('[role="dialog"]')].find((el) => el.textContent.includes('Share '));
      const now = document.querySelector('[data-share-loading]')
        ? 'loading'
        : dialog
          ? dialog.querySelector('#people-with-access') && (!needShows || dialog.querySelector('[data-shows-count]'))
            ? 'whole'
            : 'part'
          : null;
      if (now && seen[seen.length - 1] !== now) seen.push(now);
    };
    new MutationObserver(look).observe(document.body, { childList: true, subtree: true, characterData: true });
  }, shows);
}
const shareSeen = (page) => page.evaluate(() => window.__shareSeen);

test.describe('Sharing a map', () => {
  // 8 Dec 2026, the user's reports: the dialog's dropdowns were square with a thick gold edge
  // beside its rounded, thin-edged fields, and their chosen option was the poster's red
  test('the dialog’s dropdowns match its fields: the same edge, corners and room, the chosen option gold', async ({ page }) => {
    await openMap(page);
    const dialog = await openShareDialog(page, 'Invite people');
    const look = (locator) =>
      locator.evaluate((el) => {
        const style = getComputedStyle(el);
        return { edge: style.borderTopWidth, colour: style.borderTopColor, corner: style.borderTopLeftRadius, room: style.paddingLeft };
      });
    const field = await look(dialog.getByRole('textbox', { name: 'Email address' }));
    expect(field.edge).toBe('1px');
    for (const name of ['Role', 'Role for Alex Morgan']) {
      // The members' dropdowns are Manage access's
      if (name !== 'Role') await accessRow(dialog);
      const select = dialog.getByRole('combobox', { name, exact: true });
      expect(await look(select), name).toEqual(field);
      const chosen = select.locator('option:checked');
      await expect(chosen).toHaveCSS('background-color', 'rgb(255, 218, 132)'); // --atlas-gold-bright
      await expect(chosen).toHaveCSS('color', 'rgb(3, 29, 55)'); // --atlas-deep
    }
  });

  // 17 Dec 2026, the user's design: the map's picture with its name and who can open it, the link
  // with a link icon in its field and Share as its icon beside it, "Reset link" under them at the
  // right, then four rows, each folding open under itself; 21 Dec 2026, the user's wish: the copy
  // an icon inside the field at its right, as every share link's
  test('the dialog: the map’s picture and name, the link with its copy icon inside and Share beside it, then rows that fold open', async ({ page }) => {
    await openMap(page);
    await pressTool(page, 'Share this map');
    const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
    const preview = dialog.locator('[data-share-preview]');
    await expect(preview.locator('[data-share-name]')).toHaveText(HOME_MAP);
    // The demo couple's 20 countries in gold (England's the UK's), their shared pins on it
    await expect(preview.locator('[data-share-picture]')).toHaveAttribute('data-lit', '20');
    expect(await preview.locator('[data-picture-pin]').count()).toBeGreaterThan(0);
    const access = dialog.getByRole('combobox', { name: 'General access' });
    await expect(preview.getByRole('combobox', { name: 'General access' })).toBeVisible();
    // Side by side on a wide screen: the picture's left, the name and the dropdown at its right
    const picture = await preview.locator('[data-share-picture]').boundingBox();
    const dropdown = await access.boundingBox();
    expect(dropdown.x).toBeGreaterThan(picture.x + picture.width);

    const field = await dialog.getByRole('textbox', { name: 'Share link' }).boundingBox();
    // The copy icon inside the field, at its right
    const copy = dialog.getByRole('button', { name: 'Copy link', exact: true });
    const copyBox = await copy.boundingBox();
    expect(copyBox.x).toBeGreaterThan(field.x + field.width / 2);
    expect(copyBox.x + copyBox.width).toBeLessThanOrEqual(field.x + field.width);
    expect(Math.abs(copyBox.y + copyBox.height / 2 - (field.y + field.height / 2))).toBeLessThan(2);
    await expect(dialog.getByText('Copy link', { exact: true })).toHaveCount(0);
    // Share its icon alone, on the field's line, beside it
    const share = dialog.getByRole('button', { name: 'Share the link', exact: true });
    await expect(share).toHaveText('');
    const shareBox = await share.boundingBox();
    expect(shareBox.x).toBeGreaterThan(field.x + field.width - 1);
    expect(Math.abs(shareBox.y + shareBox.height / 2 - (field.y + field.height / 2))).toBeLessThan(4);
    const reset = await dialog.getByRole('button', { name: 'Reset link' }).boundingBox();
    expect(reset.y).toBeGreaterThan(field.y + field.height);
    expect(Math.abs(reset.x + reset.width - (shareBox.x + shareBox.width))).toBeLessThan(3);

    // The rows, folded, in order; Manage access says the role and who can open the link
    const rows = dialog.locator('[data-share-row]');
    await expect(rows).toHaveCount(4);
    expect(await rows.evaluateAll((all) => all.map((el) => el.getAttribute('data-share-row')))).toEqual(['invite', 'access', 'embed', 'slideshows']);
    await expect(dialog.locator('[data-share-row="access"] [data-share-row-summary]')).toHaveText('Owner · Restricted');
    await expect(dialog.getByRole('textbox', { name: 'Email address' })).toBeHidden();
    const toggle = dialog.getByRole('region', { name: 'Invite people', exact: true }).locator('[data-share-row-toggle]');
    // Down to open, up to close
    await expect(toggle.locator(':scope > svg')).not.toHaveClass(/rotate-180/);
    await toggle.click();
    await expect(toggle).toHaveAttribute('aria-expanded', 'true');
    await expect(toggle.locator(':scope > svg')).toHaveClass(/rotate-180/);
    await expect(dialog.getByRole('textbox', { name: 'Email address' })).toBeVisible();
    // One at a time: opening another closes it
    const slideshows = dialog.getByRole('region', { name: 'Slideshows', exact: true }).locator('[data-share-row-toggle]');
    await slideshows.click();
    await expect(slideshows).toHaveAttribute('aria-expanded', 'true');
    await expect(toggle).toHaveAttribute('aria-expanded', 'false');
    await expect(dialog.getByRole('textbox', { name: 'Email address' })).toBeHidden();
    await expect(dialog.locator('[data-share-row][data-open="true"]')).toHaveCount(1);
    // The picture, name and link stay at the top while the rows scroll under them (17 Dec 2026,
    // the user's report: opening Slideshows scrolled the map away)
    const scroller = dialog.locator('[data-share-scroll]');
    await scroller.evaluate((el) => {
      el.scrollTop = el.scrollHeight;
    });
    await expect(dialog.locator('[data-share-picture]')).toBeInViewport();
    await expect(copy).toBeInViewport();
    expect(await dialog.locator('[data-modal-body]').evaluate((el) => el.scrollTop)).toBe(0);
    // A double-click on a row's name highlights nothing (the user's wish, the same day); from the
    // top, as scrolled to the bottom its first click folds the row and the second lands elsewhere
    await scroller.evaluate((el) => {
      el.scrollTop = 0;
    });
    await slideshows.dblclick();
    expect(await page.evaluate(() => String(window.getSelection()))).toBe('');
    await expect(slideshows).toHaveAttribute('aria-expanded', 'true');
    // And pressed again, it closes, leaving none open
    await slideshows.click();
    await expect(dialog.locator('[data-share-row][data-open="true"]')).toHaveCount(0);

    // Link access on: the summary says so
    await access.selectOption('Anyone with the link');
    await expect(dialog.locator('[data-share-row="access"] [data-share-row-summary]')).toHaveText('Owner · Anyone with the link');
  });

  test('on a phone the picture is over the name (beside it on a wide screen), the rows still fold', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    await pressTool(page, 'Share this map');
    const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
    const picture = await dialog.locator('[data-share-picture]').boundingBox();
    const name = await dialog.locator('[data-share-name]').boundingBox();
    if (test.info().project.name === 'phone') expect(name.y).toBeGreaterThan(picture.y + picture.height - 1);
    else expect(name.x).toBeGreaterThan(picture.x + picture.width);
    const section = await openShareRow(dialog, 'Manage access');
    await expect(section.getByRole('region', { name: 'People with access' })).toBeVisible();
    // Nothing wider than the screen
    const width = page.viewportSize().width;
    const dialogBox = await dialog.boundingBox();
    expect(dialogBox.x + dialogBox.width).toBeLessThanOrEqual(width + 1);
  });

  // 17 Dec 2026, the user's wish: "a custom loading spinner that runs and doesnt show the actual
  // container until everything has loaded. like the passport does on its page"
  test('the dialog only ever opens whole: a loading stamp while it waits, never the dialog half filled', async ({ page }) => {
    // The map page fetches the map's settings and slideshows behind its own loading screen, so
    // the dialog opens with them (a stamp first only if they, or its code, are still on their way)
    await openMap(page);
    await watchShareDialog(page, { shows: true });
    await openShareDialog(page);
    // Its slideshows are in it, folded in their row
    await expect(page.getByRole('dialog', { name: `Share ${HOME_MAP}` }).locator('[data-shows-count]')).toBeAttached();
    const onMap = await shareSeen(page);
    expect(onMap).not.toContain('part');
    expect(onMap[onMap.length - 1]).toBe('whole');
    await expect(page.locator('[data-share-loading]')).toHaveCount(0);

    // A trip's settings are fetched as its dialog opens: the stamp first, then the dialog whole
    await page.goto('/trips/trip-italy');
    await expect(page.getByRole('heading', { level: 1, name: 'Italian summer' })).toBeVisible();
    await watchShareDialog(page, { shows: false });
    await page.locator('[data-trip-actions]').getByRole('button', { name: 'Share', exact: true }).click();
    const dialog = page.getByRole('dialog', { name: 'Share Italian summer' });
    await expect(dialog.locator('#people-with-access')).toBeAttached();
    expect(await shareSeen(page)).toEqual(['loading', 'whole']);
    // The trip's picture: its countries in gold
    expect(Number(await dialog.locator('[data-share-picture]').getAttribute('data-lit'))).toBeGreaterThan(0);
    await expect(page.locator('[data-share-loading]')).toHaveCount(0);
    // It closes as it did
    await page.keyboard.press('Escape');
    await expect(dialog).toHaveCount(0);
  });

  // 17 Dec 2026, the user's wish: "the loading cotnainer for the share modal should be the same
  // shape and size as the open modal" (ShareLoading's sizes, utils/sharing/shareLoading.js)
  test('the loading box is the open dialog: its title and close stamp, its size and place', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    // The settings and slideshows forgotten and held back, so the loading box stays to be measured
    await page.evaluate(async () => {
      const { httpClient } = await import('/src/api/client.js');
      const { clearPanelCache } = await import('/src/utils/data/panelCache.js');
      window.__shareHeld = new Promise((resolve) => (window.__releaseShare = resolve));
      const adapter = httpClient.defaults.adapter;
      httpClient.defaults.adapter = async (config) => {
        if (/sharing|photo-shows/.test(config.url)) await window.__shareHeld;
        return adapter(config);
      };
      clearPanelCache();
    });
    await pressTool(page, 'Share this map');
    const loading = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
    await expect(loading.locator('[data-share-loading]')).toBeVisible();
    await expect(loading.getByRole('status')).toContainText('Opening sharing');
    await expect(loading.getByRole('button', { name: 'Close' })).toBeVisible();
    await expect(loading.locator('[data-share-unseen]')).toBeHidden();
    await expect(loading.locator('[data-share-rows]')).toHaveCount(0);
    const before = await loading.boundingBox();

    await page.evaluate(() => window.__releaseShare());
    await expect(page.locator('[data-share-loading]')).toHaveCount(0);
    const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
    await expect(dialog.locator('[data-share-rows]')).toBeVisible();
    const after = await dialog.boundingBox();
    for (const side of ['x', 'y', 'width', 'height']) expect(Math.abs(after[side] - before[side])).toBeLessThanOrEqual(1);
  });

  test('the owner copies the link and adds, changes and removes people', async ({ page }) => {
    await openMap(page);
    const dialog = await openShareDialog(page);
    await expect(people(dialog)).toHaveText([/You\s*Owner/, /Alex Morgan/, /Sam Rivers/, /jo@example\.test\s*Invited as viewer/]);
    await expect(dialog.getByRole('combobox', { name: 'Role for Alex Morgan' })).toHaveValue('EDITOR');
    await expect(dialog.getByRole('combobox', { name: 'Role for Sam Rivers' })).toHaveValue('VIEWER');

    // The link, copied
    const link = dialog.getByRole('textbox', { name: 'Share link' });
    await expect(link).toHaveValue(new RegExp(`/shared/${HOME_SHARE_CODE}$`));
    await expect(dialog.getByText(HOME_SHARE_CODE, { exact: true })).toBeVisible();
    const copy = dialog.getByRole('button', { name: 'Copy link' });
    await copy.click();
    await expect(copy).toHaveAttribute('data-copied', 'true');
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(await link.inputValue());

    // Someone with an account is added straight away
    await inviteRow(dialog);
    // Opening Invite people closed Manage access (one row at a time)
    await expect(dialog.getByRole('region', { name: 'People with access' })).toBeHidden();
    await dialog.getByRole('textbox', { name: 'Email address' }).fill('jo@example.test');
    await dialog.getByRole('combobox', { name: 'Role', exact: true }).selectOption('Editor');
    await dialog.getByRole('button', { name: 'Share', exact: true }).click();
    await expect(dialog.getByRole('status').filter({ hasText: 'Shared with jo@example.test.' })).toBeVisible();
    await expect(dialog.getByRole('textbox', { name: 'Email address' })).toHaveValue('');
    await accessRow(dialog);
    await expect(dialog.getByRole('combobox', { name: 'Role for Jo Patel' })).toHaveValue('EDITOR');

    // Anyone else gets an invite, which can be cancelled, after being asked
    await inviteRow(dialog);
    await dialog.getByRole('textbox', { name: 'Email address' }).fill('new.friend@example.test');
    await dialog.getByRole('button', { name: 'Share', exact: true }).click();
    await accessRow(dialog);
    const cancel = dialog.getByRole('button', { name: 'Cancel the invite to new.friend@example.test' });
    await expect(cancel).toBeVisible();
    await cancel.click();
    const cancelling = page.getByRole('dialog', { name: 'Cancel the invite?' });
    await expect(cancelling).toContainText('The invite to new.friend@example.test will stop working');
    await cancelling.getByRole('button', { name: 'Cancel the invite', exact: true }).click();
    await expect(cancelling).toBeHidden();
    await expect(cancel).toHaveCount(0);

    // A role changed, someone removed: asked first, "Keep them" changes nothing
    await dialog.getByRole('combobox', { name: 'Role for Sam Rivers' }).selectOption('Editor');
    await expect(dialog.getByRole('combobox', { name: 'Role for Sam Rivers' })).toHaveValue('EDITOR');
    const removeAlex = dialog.getByRole('button', { name: 'Remove Alex Morgan' });
    await removeAlex.click();
    const removing = page.getByRole('dialog', { name: 'Remove Alex Morgan?' });
    await removing.getByRole('button', { name: 'Keep them' }).click();
    await expect(removing).toBeHidden();
    await expect(removeAlex).toBeVisible();
    await removeAlex.click();
    await removing.getByRole('button', { name: 'Remove', exact: true }).click();
    await expect(removing).toBeHidden();
    await expect(removeAlex).toHaveCount(0);

    // Kept: the dialog opened again shows the same
    await dialog.getByRole('button', { name: 'Close', exact: true }).click();
    await expect(dialog).toBeHidden();
    const again = await openShareDialog(page);
    await expect(people(again)).toHaveText([/You\s*Owner/, /Sam Rivers/, /Jo Patel/, /jo@example\.test\s*Invited as viewer/]);
    await expect(again.getByRole('combobox', { name: 'Role for Sam Rivers' })).toHaveValue('EDITOR');
    // Escape closes it too
    await page.keyboard.press('Escape');
    await expect(again).toBeHidden();
  });

  test('link access decides whether a signed-out visitor can open the map, and a new link retires the old one', async ({ page }) => {
    // Five page loads (signing out and in between): about 36 s of the 60, so a busy machine
    // timed it out once (19 Nov 2026, the audit); three times the time
    test.slow();
    await openMap(page);
    const dialog = await openShareDialog(page);
    const access = dialog.getByRole('combobox', { name: 'General access' });
    await expect(access).toHaveValue('RESTRICTED');
    await access.selectOption('Anyone with the link');
    await expect(access).toHaveValue('ANYONE_WITH_LINK');
    await expect(dialog.getByText('Anyone with the link can view it in their browser: no app or account needed')).toBeVisible();

    // Signed out, the link opens the map to view, without its hidden photo
    await signOut(page);
    await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
    await sharedMapReady(page);
    await expect(page.getByRole('application', { name: `${HOME_MAP}: world map` })).toBeVisible();
    await expect(page.getByRole('region', { name: 'Map banner' })).toContainText(HOME_MAP);
    await expectStats(page, '20 countries, 5 continents, 15 photos');

    // Back as the owner (mock mode signs in again on a page load): a new link
    await openMap(page);
    const reset = await openShareDialog(page);
    await reset.getByRole('button', { name: 'Reset link' }).click();
    await reset.getByRole('button', { name: 'Keep this one' }).click();
    await reset.getByRole('button', { name: 'Reset link' }).click();
    await reset.getByRole('button', { name: 'Reset link' }).click();
    await expect(reset.getByRole('status').filter({ hasText: 'A new link is ready.' })).toBeVisible();
    const newLink = await reset.getByRole('textbox', { name: 'Share link' }).inputValue();
    expect(newLink).not.toContain(HOME_SHARE_CODE);
    const newCode = newLink.split('/shared/')[1];
    expect(newCode).toMatch(/^[2-9A-HJKMNP-TV-Z]{4}-[2-9A-HJKMNP-TV-Z]{4}-[2-9A-HJKMNP-TV-Z]{4}$/);

    // The old link stops working; the new one works, until access is restricted again
    await signOut(page);
    await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
    await expect(page.getByRole('heading', { level: 1, name: 'Link not working' })).toBeVisible();
    await goInApp(page, `/shared/${newCode}`);
    await sharedMapReady(page);
    await expect(page.getByRole('application', { name: `${HOME_MAP}: world map` })).toBeVisible();

    await openMap(page);
    const restrict = await openShareDialog(page);
    await restrict.getByRole('combobox', { name: 'General access' }).selectOption('Restricted');
    await expect(restrict.getByText('Only people added here can open it')).toBeVisible();
    await signOut(page);
    await goInApp(page, `/shared/${newCode}`);
    await expect(page.getByRole('heading', { level: 1, name: 'Link not working' })).toBeVisible();
  });

  test('a shared link opens view-only for someone signed out', { tag: '@phone' }, async ({ page }) => {
    await signOut(page);
    await goInApp(page, `/shared/${SAM_SHARE_CODE}`);
    await sharedMapReady(page);
    await expect(page.getByRole('application', { name: `${SAM_MAP}: world map` })).toBeVisible();
    // The map's name on the banner (wide screens)
    if (showsBanner(page)) await expect(page.getByRole('region', { name: 'Map banner' })).toContainText(SAM_MAP);
    await expectStats(page, '4 countries, 2 continents, 1 photo');

    // No switcher, no adding or sharing
    await expect(page.getByRole('button', { name: /Switch map$/ })).toHaveCount(0);
    // With the phone's menu open, so a tool that's missing is really missing
    await showTools(page);
    await expect(toolbar(page).getByRole('button', { name: 'Your maps' })).toHaveCount(0);
    await expect(toolbar(page).getByRole('button', { name: 'Share this map' })).toHaveCount(0);
    // The map's photos, with their countries, and nothing to add them with
    const gallery = await openTool(page, 'Photo album', 'Photo album');
    await expect(gallery.getByRole('button', { name: 'Open Temple roofs' })).toBeVisible();
    // Where it was taken over its foot (the album's tiles; 17 Dec 2026)
    await expect(gallery.locator('[data-album-caption]')).toContainText('Thailand');
    await expect(gallery.getByRole('button', { name: 'Add photos' })).toHaveCount(0);

    // Statuses are words, not controls
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('thai');
    await expect(list.getByRole('button', { name: /^Status for/ })).toHaveCount(0);
    await expect(list.getByRole('listitem')).toHaveText([/^Thailand\s*Visited$/]);
    await list.getByRole('button', { name: 'Thailand', exact: true }).click();

    const thailand = page.getByRole('dialog', { name: 'Thailand' });
    // On a phone held upright, its stamp and first visit in the header (no stub since 19 Dec 2026)
    if (page.viewportSize().width < 768) {
      const status = thailand.locator('[data-ticket-status]');
      await expect(status).toContainText('Visited');
      await expect(status).toContainText(/First went \d+ \w+ \d{4}/);
    } else {
      await expect(thailand.getByText(/^Visited, first on /)).toBeVisible();
    }
    await expect(thailand.getByRole('combobox')).toHaveCount(0);
    await expect(thailand.getByRole('button', { name: 'Add photos', exact: true })).toHaveCount(0);

    // Its photo opens, with nothing to change and no original to download
    await thailand.getByRole('button', { name: 'Open Temple roofs' }).click();
    const viewer = page.getByRole('dialog', { name: 'Temple roofs' });
    await expect(viewer.getByRole('button', { name: 'Edit' })).toHaveCount(0);
    await expect(viewer.getByRole('button', { name: 'Delete' })).toHaveCount(0);
    await expect(viewer.getByRole('link', { name: 'Download original' })).toHaveCount(0);
    // Its details to read in the dialog its info button opens (17 Dec 2026)
    await viewer.getByRole('button', { name: 'About this photo' }).click();
    const about = page.getByRole('dialog', { name: 'About this photo' });
    await expect(about.getByText('Thailand', { exact: true })).toBeVisible();
    await expect(about.getByRole('combobox')).toHaveCount(0);
    await about.getByRole('button', { name: 'Close' }).click();
    await viewer.getByRole('button', { name: 'Close' }).click();

    // Trips are listed, not opened, and none can be planned
    const trips = await openTrips(page);
    await expect(trips.getByText('South-East Asia loop')).toBeVisible();
    await expect(trips.getByRole('link')).toHaveCount(0);
    await expect(trips.getByRole('button', { name: 'Plan a new trip' })).toHaveCount(0);

    // Settings: only how it looks (18 Dec 2026, the user's redesign: none of the map's own parts)
    const settings = await openTool(page, 'Map settings', 'Settings');
    await expect(settings.locator('[data-settings-item]')).toHaveCount(4);
    for (const part of ['style', 'overlays', 'details', 'preferences']) await expect(settings.locator(`[data-settings-item="${part}"]`)).toHaveCount(1);
    const style = await settingsPart(settings, 'Map style');
    await expect(style.getByRole('radio', { name: 'Old map' })).toBeAttached();
  });

  test('a restricted link, or a code that can’t be one, opens nothing', async ({ page }) => {
    await signOut(page);
    await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
    await expect(page.getByRole('heading', { level: 1, name: 'Link not working' })).toBeVisible();
    await expect(page.getByText(/This link doesn’t work/)).toBeVisible();

    await goInApp(page, '/shared/not-a-code');
    await expect(page.getByRole('heading', { level: 1, name: 'Link not working' })).toBeVisible();
  });

  test('someone the map is shared with sees their role and can leave it', async ({ page }) => {
    await openMap(page, '/maps/map-sam');
    await pressTool(page, 'Share this map');
    const dialog = page.getByRole('dialog', { name: `Share ${SAM_MAP}` });
    await expect(dialog.getByText('You’re a viewer on this map. Only its owner and co-owners can change who has access.')).toBeVisible();
    await expect(dialog.getByRole('textbox', { name: 'Email address' })).toHaveCount(0);

    await dialog.getByRole('button', { name: 'Remove me from this map' }).click();
    await expect(page).toHaveURL(/\/map$/);
    await expectMapOpen(page, HOME_MAP);
    const switcher = await openSwitcher(page);
    await expect(switcher.getByRole('link', { name: new RegExp(`^${HOME_MAP}`) })).toBeVisible();
    await expect(switcher.getByRole('link', { name: new RegExp(`^${SAM_MAP}`) })).toHaveCount(0);
  });
});

// Co-owners (19 Nov 2026, docs/API.md "Co-owners"): one of the map's travellers with their own login
test.describe('Co-owners', () => {
  test('a co-owner is a traveller with no login yet: with none free, the form says so', async ({ page }) => {
    await openMap(page);
    const dialog = await openShareDialog(page, 'Invite people');
    // Charlie and Alex both have logins
    await dialog.getByRole('combobox', { name: 'Role', exact: true }).selectOption('Co-owner');
    await expect(dialog.getByText(/every traveller here has one/)).toBeVisible();
    await dialog.getByRole('textbox', { name: 'Email address' }).fill('riley@example.test');
    await expect(dialog.getByRole('button', { name: 'Share', exact: true })).toBeDisabled();
  });

  test('invites a traveller as a co-owner, who signs up from the link with the address kept', async ({ page }) => {
    await openMap(page);
    // A family map with a traveller who has no login yet
    await page.evaluate(
      ({ key, name }) => {
        const store = JSON.parse(localStorage.getItem(key));
        const map = store.maps.find((m) => m.name === name);
        map.groupType = 'FAMILY';
        store.travellers.push({ id: 'trav-riley', mapId: map.id, name: 'Riley', position: 2, userId: null, birthCountryCode: null, favouriteCountryCode: null });
        localStorage.setItem(key, JSON.stringify(store));
      },
      { key: MOCK_STORE_KEY, name: HOME_MAP },
    );
    await page.reload();
    await mapReady(page);
    await expectMapOpen(page, HOME_MAP);

    const dialog = await openShareDialog(page, 'Invite people');
    await dialog.getByRole('textbox', { name: 'Email address' }).fill('riley@example.test');
    await dialog.getByRole('combobox', { name: 'Role', exact: true }).selectOption('Co-owner');
    await expect(dialog.getByRole('combobox', { name: 'Which traveller is this?' })).toHaveValue('trav-riley');
    await dialog.getByRole('button', { name: 'Share', exact: true }).click();
    await accessRow(dialog);
    await expect(people(dialog).last()).toHaveText(/riley@example\.test\s*Invited as co-owner \(Riley\)/);

    const token = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)).invites.find((i) => i.email === 'riley@example.test').token, MOCK_STORE_KEY);
    await signOut(page);
    await goInApp(page, `/invite/${token}`);
    await expect(page.getByText(`Charlie Reid invited you to be a co-owner of the map “${HOME_MAP}”, as Riley.`)).toBeVisible();
    // The map is on Business: a new account gets it at half price (the invite offer)
    await expect(page.getByTestId('invite-offer')).toHaveText('Join within 7 days and get Business at half price for your first 3 months (or £8.99 off your first year).');
    await page.getByRole('link', { name: 'Create an account' }).click();

    const email = page.getByRole('textbox', { name: 'Email' });
    await expect(email).toHaveValue('riley@example.test');
    await expect(email).toHaveAttribute('readonly', '');
    await expect(page.getByRole('textbox', { name: 'Username' })).toHaveValue('Riley');

    // Signed up from the link: verified at once, straight to the map (mock mode's one user owns it)
    await page.getByLabel('Password', { exact: true }).fill('Riley-Travels-2026');
    await page.getByLabel('Confirm Password', { exact: true }).fill('Riley-Travels-2026');
    await page.getByRole('checkbox', { name: /13 or over/ }).check();
    await page.getByRole('button', { name: 'Register your account' }).click();
    await expect(page).toHaveURL(/\/maps\/[^/]+$/);
    await expectMapOpen(page, HOME_MAP);
    await expect(page.getByRole('region', { name: 'Verify your email' })).toHaveCount(0);
  });
});
