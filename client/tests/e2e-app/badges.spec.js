import { test, expect, SAM_MAP, closeLandmark, openMap, openSettings, openTool, toolButton, toolbar } from './fixtures.js';

// Badges and goals (docs/API.md, "Badges and goals"). The seed (src/dev/mock/seed.js) gives
// the test user's map three goals: twenty-five countries by the end of 2027 (20 of 25: the
// demo couple's travels, on every continent but South America and Antarctica), a bucket
// list of its "want to go" countries (Japan, Peru, Iceland: 0 of 3) and the British Isles
// (reached). What the demo data has already earned is awarded quietly, so nothing is
// announced on the first visit. Sam's map (the test user views it) has one goal.

/** The luggage tag under the map's title: the nearest unmet goal. */
const goalTag = (page) => page.getByRole('button', { name: /\. Open Badges & Goals$/ });
/** A badge's sticker, found by its description. */
const sticker = (panel, description) => panel.getByRole('listitem').filter({ hasText: description });

test.describe('Badges & Goals', () => {
  test('the owner sees the badges, adds a goal, and a new badge is announced', { tag: '@phone' }, async ({ page }) => {
    const phone = page.viewportSize().width < 768;
    // On a phone a note at the top left takes the flag's place until closed (19 Dec 2026, the
    // user's wish): on this day the only note is the countdown to Japan
    if (phone) await page.clock.setFixedTime(new Date('2027-03-20T12:00:00'));
    await openMap(page);
    // On a phone the tag is folded behind its flag stamp until asked for
    if (phone) {
      await page.getByRole('button', { name: 'Close: your next trip' }).click();
      const flag = page.getByRole('button', { name: 'Next goal', exact: true });
      await expect(flag).toHaveAttribute('aria-pressed', 'false');
      await expect(goalTag(page)).toBeHidden();
      await flag.click();
      await expect(flag).toHaveAttribute('aria-pressed', 'true');
    }
    await expect(goalTag(page)).toHaveAccessibleName(
      'Next goal: Twenty-five countries by the end of 2027, 20 of 25 countries. Open Badges & Goals',
    );

    // The goal tag opens the panel (on a phone, the toolbar has no stamp for it)
    await goalTag(page).click();
    const panel = page.getByRole('dialog', { name: 'Badges & Goals' });
    await expect(panel).toBeVisible();
    // The goals, with their progress
    await expect(panel.getByRole('article', { name: 'Twenty-five countries by the end of 2027' })).toContainText('20 of 25 countries');
    await expect(panel.getByRole('article', { name: 'Our bucket list' })).toContainText('Still to go: Japan, Peru and Iceland');
    await expect(panel.getByRole('article', { name: 'Every country in the British Isles' })).toContainText('Reached');
    // Badges: earned ones say so with a date; the others how far along they are (words, not colour)
    await expect(sticker(panel, 'A first country in Europe.')).toContainText(/Earned \d+ \w+ \d{4}/);
    await expect(sticker(panel, 'A first country in Asia.')).toContainText(/Earned/);
    await expect(sticker(panel, 'A first country in South America.')).toContainText('0 of 1');
    await expect(sticker(panel, 'A first landmark stamped')).toContainText(/Earned/);

    // A new goal: every country in Benelux (the Netherlands is done)
    await panel.getByRole('button', { name: 'Add a goal' }).click();
    const form = panel.getByRole('form', { name: 'New goal' });
    await expect(form.getByRole('combobox', { name: 'What kind of goal' })).toBeFocused();
    await form.getByRole('combobox', { name: 'What kind of goal' }).selectOption('Every country in a region or continent');
    await expect(form.getByText(/counts once you went there by the end of that day/)).toBeVisible();
    await form.getByRole('button', { name: 'Add goal' }).click();
    await expect(form.getByRole('alert')).toHaveText('Choose a region or a continent.');
    await form.getByRole('combobox', { name: 'Which region or continent' }).selectOption('Benelux');
    await form.getByRole('button', { name: 'Add goal' }).click();
    const benelux = panel.getByRole('article', { name: 'Every country in Benelux' });
    await expect(benelux).toContainText('1 of 3 countries');
    await expect(benelux).toContainText('Still to go: Belgium and Luxembourg');
    await panel.getByRole('button', { name: 'Close Badges & Goals' }).click();

    // Peru visited: South America's badge, and with it six continents, announced once; the
    // bucket list moves on
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('peru');
    await list.getByRole('button', { name: 'Status for Peru: Want to go' }).click();
    await list.getByRole('combobox', { name: 'Status for Peru' }).selectOption('Visited');
    const news = page.getByRole('status').filter({ hasText: 'New badges: South America and Six continents.' });
    await expect(news).toBeVisible();
    // On a phone it's at the very top, over the Menu stamp (27 Nov 2026, the user's wish)
    if (test.info().project.name === 'phone') {
      const [box, menu] = await Promise.all([news.boundingBox(), toolbar(page).getByRole('button', { name: 'Menu', exact: true }).boundingBox()]);
      // It covers the stamp's middle (the stamp's ring stands a little proud of the top edge)
      const [middleX, middleY] = [menu.x + menu.width / 2, menu.y + menu.height / 2];
      expect(box.y).toBeLessThan(middleY);
      expect(box.y + box.height).toBeGreaterThan(middleY);
      expect(box.x).toBeLessThan(middleX);
      expect(box.x + box.width).toBeGreaterThan(middleX);
    }
    await news.getByRole('button', { name: 'See Badges & Goals' }).click();
    const again = page.getByRole('dialog', { name: 'Badges & Goals' });
    await expect(news).toBeHidden();
    await expect(sticker(again, 'A first country in South America.')).toContainText(/Earned/);
    await expect(again.getByRole('article', { name: 'Our bucket list' })).toContainText('1 of 3 places');
    // A deadline counts the day a country was marked too (19 Nov 2026, the user's decision):
    // Peru, ticked by hand today, moves this one
    await expect(again.getByRole('article', { name: 'Twenty-five countries by the end of 2027' })).toContainText('21 of 25 countries');
  });

  // 27 Nov 2026, the user's wish: "click on a achieved badge and see a cool looking container
  // with the badge and what they did to earn it"
  test('an earned badge opens its own card: what earned it, in order, the one that did marked', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    // No card ever shows a spinner (8 Dec 2026, the user's wish: opened again, it loaded again):
    // every earned badge's story came with the map, behind its loading screen
    await page.evaluate(() => {
      window.__storySpinner = false;
      const isSpinner = (node) => node.nodeType === 1 && (node.matches('[data-badge-story-loading]') || node.querySelector('[data-badge-story-loading]'));
      new MutationObserver((records) => {
        if (records.some((record) => [...record.addedNodes].some(isSpinner))) window.__storySpinner = true;
      }).observe(document.body, { childList: true, subtree: true });
    });
    // Only earned badges open: the demo couple has ten countries, not 25
    await expect(panel.locator('[data-badge-open="countries-25"]')).toHaveCount(0);
    await panel.locator('[data-badge-open="countries-10"]').click();

    const card = page.getByRole('dialog', { name: 'Ten countries' });
    await expect(card).toBeVisible();
    await expect(card).toContainText(/Earned \d+ \w+ \d{4}/);
    await expect(card).toContainText('10 countries visited or lived in');
    // The tenth country first visited: Morocco, on the year off round the world
    const earned = card.locator('[data-badge-earned-with]');
    await expect(earned).toContainText('Your tenth country');
    await expect(earned).toContainText('Morocco');
    const rows = card.locator('[data-badge-story-list] li');
    await expect(rows).toHaveCount(10);
    await expect(rows.first()).toContainText('United Kingdom');
    await expect(card.locator('[data-earned-it]')).toContainText('Morocco');

    // Escape closes the card, leaving the panel open
    await page.keyboard.press('Escape');
    await expect(card).toBeHidden();
    await expect(panel).toBeVisible();

    // A country collection's medal opens its card too: Ireland's bronze, by the Cliffs of Moher
    await panel.locator('[data-badge-open="collect-IE-bronze"]').click();
    const medal = page.getByRole('dialog', { name: 'Bronze for Ireland' });
    await expect(medal.locator('[data-badge-earned-with]')).toContainText('Won Ireland’s bronze');
    await expect(medal.locator('[data-badge-earned-with]')).toContainText('Cliffs of Moher');
    await medal.getByRole('button', { name: 'Carry on' }).click();
    await expect(medal).toBeHidden();

    // Opened again, at once, from what's kept
    await panel.locator('[data-badge-open="countries-10"]').click();
    await expect(card.locator('[data-badge-earned-with]')).toContainText('Morocco');
    await page.keyboard.press('Escape');
    expect(await page.evaluate(() => window.__storySpinner)).toBe(false);
  });

  // 9 Dec 2026, the user's wish: a Share button on an earned badge's own card
  test('an earned badge’s card shares it as a picture, a medal’s too', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    await panel.locator('[data-badge-open="countries-10"]').click();
    const card = page.getByRole('dialog', { name: 'Ten countries' });
    await card.getByRole('button', { name: 'Share a picture' }).click();
    // The card makes way for the picture, the panel stays under it
    await expect(card).toBeHidden();

    const share = page.getByRole('dialog', { name: 'Share your badge' });
    const post = share.getByRole('region', { name: 'Preview of your post' });
    const picture = post.locator('img[data-share-card]');
    await expect(picture).toHaveAccessibleName(/^Your share card: Ten countries, \d+ countries, \d+ continents/);
    await expect.poll(() => picture.evaluate((img) => [img.naturalWidth, img.naturalHeight].join('×'))).toBe('1080×1350');
    await expect(post.getByRole('textbox', { name: 'Words to go with it' })).toHaveValue(/^New badge on my travel map: Ten countries! \d+ countries so far\.$/);
    const download = page.waitForEvent('download');
    await share.getByRole('button', { name: 'Save picture' }).click();
    expect((await download).suggestedFilename()).toBe('my-planet-view-badge-countries-10.png');
    await share.getByRole('button', { name: 'Close' }).click();
    await expect(share).toBeHidden();
    await expect(panel).toBeVisible();

    // A country collection's medal shares the medal opened: Ireland's bronze
    await panel.locator('[data-badge-open="collect-IE-bronze"]').click();
    await page.getByRole('dialog', { name: 'Bronze for Ireland' }).getByRole('button', { name: 'Share a picture' }).click();
    const medal = page.getByRole('dialog', { name: 'Share your medal' });
    await expect(medal.locator('[data-share-card]')).toHaveAccessibleName(/^Your share card: Ireland, \d+ landmarks? stamped, \d+ landmarks in Ireland$/);
    await expect(medal.getByRole('textbox', { name: 'Words to go with it' })).toHaveValue(/^Bronze for Ireland: \d+ of its \d+ landmarks stamped in my travel passport\.$/);
  });

  test('a viewer’s badge card has nothing to share: the picture is for the map’s own people', async ({ page }) => {
    await openMap(page, '/maps/map-sam');
    await expect(page.getByRole('application', { name: `${SAM_MAP}: world map` })).toBeVisible();
    const panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    await panel.locator('[data-badge-open]').first().click();
    const card = page.locator('[data-badge-story]');
    await expect(card.getByRole('button', { name: 'Carry on' })).toBeVisible();
    await expect(card.getByRole('button', { name: 'Share a picture' })).toHaveCount(0);
  });

  // 25 Nov 2026, the user's wish: "when you earn a badge have the popup modal have a share
  // button. Share modal needs a preview of the post."
  test('a new badge is shared as a picture from its pop-up, the post previewed with its words', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('peru');
    await list.getByRole('button', { name: 'Status for Peru: Want to go' }).click();
    await list.getByRole('combobox', { name: 'Status for Peru' }).selectOption('Visited');
    const news = page.getByRole('status').filter({ hasText: 'New badges: South America and Six continents.' });
    await news.getByRole('button', { name: 'Share a picture' }).click();
    await expect(news).toBeHidden();

    // Two at once: the first to start with, the other a press away
    const dialog = page.getByRole('dialog', { name: 'Share what you earned' });
    const choice = dialog.getByRole('group', { name: 'Which one to share' });
    await expect(choice.getByRole('button', { name: 'South America' })).toHaveAttribute('aria-pressed', 'true');
    await expect(choice.getByRole('button', { name: 'Six continents' })).toHaveAttribute('aria-pressed', 'false');
    // The post: the badge's picture, its words under it
    const post = dialog.getByRole('region', { name: 'Preview of your post' });
    const card = post.locator('img[data-share-card]');
    await expect(card).toHaveAccessibleName(/^Your share card: South America, \d+ countries, \d+ continents/);
    await expect.poll(() => card.evaluate((img) => [img.naturalWidth, img.naturalHeight].join('×'))).toBe('1080×1350');
    const words = post.getByRole('textbox', { name: 'Words to go with it' });
    await expect(words).toHaveValue(/^New badge on my travel map: South America! \d+ countries so far\.$/);

    await choice.getByRole('button', { name: 'Six continents' }).click();
    await expect(card).toHaveAccessibleName(/^Your share card: Six continents,/);
    await expect(words).toHaveValue(/^New badge on my travel map: Six continents! /);
    await words.fill('Every continent people live on!');
    await expect(words).toHaveValue('Every continent people live on!');

    const download = page.waitForEvent('download');
    await dialog.getByRole('button', { name: 'Save picture' }).click();
    expect((await download).suggestedFilename()).toBe('my-planet-view-badge-continents-all.png');
    await expect(dialog.getByText('Saved to your downloads.')).toBeVisible();
    await dialog.getByRole('button', { name: 'Close' }).click();
    await expect(dialog).toBeHidden();
  });

  // The country collections (24 Nov 2026, the user's wish): bronze, silver and gold for a
  // quarter, half and all of a country's landmarks stamped, each medal shared as a picture
  test('a country’s landmarks earn its medals, shown on the suitcase and shared as a picture', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('button', { name: 'Malta', exact: true }).click();
    const malta = page.getByRole('dialog', { name: 'Malta' });
    // Malta has three landmarks: bronze at one, silver at two, gold at three, each ticked in its
    // own card (15 Dec 2026; its capital, Valletta, has a box of its own above them: job 19)
    const landmarks = malta.getByRole('region', { name: /^Landmarks/ }).locator('[data-landmark-open]');
    await expect(landmarks).toHaveCount(3);
    const tickNth = async (n) => {
      await landmarks.nth(n).click();
      const card = page.getByRole('dialog').filter({ has: page.locator('[data-landmark-dialog]') });
      await card.getByRole('checkbox', { name: /^Been to / }).check();
      await closeLandmark(card);
    };
    await tickNth(0);
    await expect(page.getByRole('status').filter({ hasText: 'Bronze for Malta' })).toBeVisible();
    await tickNth(1);
    const news = page.getByRole('status').filter({ hasText: 'Silver for Malta' });
    await expect(news).toBeVisible();
    await news.getByRole('button', { name: 'See Badges & Goals' }).click();

    const panel = page.getByRole('dialog', { name: 'Badges & Goals' });
    await expect(panel.getByRole('heading', { name: 'Country collections' })).toBeVisible();
    const row = panel.locator('[data-collection="MT"]');
    await expect(row).toContainText('2 of 3 landmarks stamped');
    await expect(row.locator('[data-medal="bronze"]')).toContainText(/Earned \d+ \w+ \d{4}/);
    await expect(row.locator('[data-medal="silver"]')).toContainText(/Earned/);
    await expect(row.locator('[data-medal="gold"]')).toContainText('2 of 3');
    // Each earned medal is the site's own drawing of one (19 Dec 2026, the user's report: the flat
    // discs were "terrible"), drawn by the browser; the one still to win a dashed ring
    for (const tier of ['bronze', 'silver']) {
      const art = row.locator(`[data-medal="${tier}"] img[data-medal-art="${tier}"]`);
      await expect(art).toBeVisible();
      expect(await art.evaluate((img) => img.decode().then(() => img.naturalWidth)), tier).toBeGreaterThan(0);
    }
    await expect(row.locator('[data-medal="gold"] img')).toHaveCount(0);

    // The best medal as a picture to post
    await row.getByRole('button', { name: 'Share your silver medal for Malta' }).click();
    const card = page.getByRole('dialog', { name: 'Share your medal' });
    await expect(card.locator('[data-share-card]')).toHaveAccessibleName('Your share card: Malta, 2 landmarks stamped, 3 landmarks in Malta');
    // The silver medal is drawn on the picture: down its middle, the silver of its disc and star
    // (bluish greys lighter than the navy lettering; the paper is warmer than either)
    const silver = await card.locator('[data-share-card]').evaluate(async (img) => {
      await img.decode();
      const canvas = document.createElement('canvas');
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0);
      const column = ctx.getImageData(Math.round(img.naturalWidth / 2), 0, 1, img.naturalHeight).data;
      let count = 0;
      for (let i = 0; i < column.length; i += 4) if (column[i] > 120 && column[i + 2] > column[i] + 5) count += 1;
      return count;
    });
    expect(silver).toBeGreaterThan(200);
    await expect(card.getByRole('button', { name: /^(Share|Save picture)$/ }).first()).toBeEnabled();
    // Laid out as the user designed it (19 Dec 2026): headed as a country's ticket is, its title and
    // own line, and all of it on the screen, down to its last button
    await expect(card.getByRole('heading', { name: 'Share your medal' })).toBeVisible();
    await expect(card.locator('[data-share-heading]')).toContainText('Share your travel medal on Instagram, WhatsApp or anywhere.');
    await expect(card.locator('[data-share-actions] button').last()).toBeInViewport({ ratio: 1 });
  });

  // Each group of badges folds away under its heading's arrow (24 Nov 2026, the user's wish:
  // to save space), and stays folded for the visit
  test('a group of badges folds away and opens again, and stays as it was left', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    let panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    const continents = panel.getByRole('button', { name: 'Continents', exact: true });
    await expect(continents).toHaveAttribute('aria-expanded', 'true');
    await expect(sticker(panel, 'A first country in Europe.')).toBeVisible();
    // Its arrow at the far right of the suitcase, the words at the left (25 Nov 2026, the user's wish)
    const [arrow, heading] = await Promise.all([continents.locator('svg').boundingBox(), continents.boundingBox()]);
    expect(heading.x + heading.width - (arrow.x + arrow.width)).toBeLessThan(2);
    expect(arrow.x).toBeGreaterThan(heading.x + heading.width / 2);
    // At least twice the old 8px between the count line and the suitcase's handle (17 Dec 2026, the user's wish)
    const [count, handle] = await Promise.all([
      panel.getByText(/of \d+ earned\./).boundingBox(),
      panel.locator('[data-suitcase-handle]').boundingBox(),
    ]);
    expect(handle.y - (count.y + count.height)).toBeGreaterThanOrEqual(16);

    await continents.click();
    await expect(continents).toHaveAttribute('aria-expanded', 'false');
    await expect(sticker(panel, 'A first country in Europe.')).toBeHidden();
    // The heading stays, and the other groups are still open
    await expect(panel.getByRole('heading', { name: 'Continents' })).toBeVisible();
    await expect(panel.getByRole('button', { name: 'Countries', exact: true })).toHaveAttribute('aria-expanded', 'true');

    // Closed and opened again, the panel is as it was left
    await panel.getByRole('button', { name: 'Close Badges & Goals' }).click();
    panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    const again = panel.getByRole('button', { name: 'Continents', exact: true });
    await expect(again).toHaveAttribute('aria-expanded', 'false');
    await expect(sticker(panel, 'A first country in Europe.')).toBeHidden();

    await again.click();
    await expect(again).toHaveAttribute('aria-expanded', 'true');
    await expect(sticker(panel, 'A first country in Europe.')).toBeVisible();
  });

  // The goals fold away under their heading's arrow too, each goal's edit and delete are a round
  // pencil and bin, and a thin gold line with room either side parts "Add a goal" from the
  // badges (15 Dec 2026, the user's wishes)
  test('the goals fold away, their buttons are a pencil and a bin, and a line parts them from the badges', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    let panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    const goals = panel.getByRole('button', { name: 'Goals', exact: true });
    await expect(goals).toHaveAttribute('aria-expanded', 'true');
    const [arrow, heading] = await Promise.all([goals.locator('svg').boundingBox(), goals.boundingBox()]);
    expect(heading.x + heading.width - (arrow.x + arrow.width)).toBeLessThan(2);

    // Round icon buttons, named by the goal, no words on them
    const edit = panel.getByRole('button', { name: 'Edit Twenty-five countries by the end of 2027' });
    const remove = panel.getByRole('button', { name: 'Delete Twenty-five countries by the end of 2027' });
    for (const button of [edit, remove]) {
      await expect(button).toHaveText('');
      await expect(button.locator('svg')).toBeVisible();
      const box = await button.boundingBox();
      expect(Math.abs(box.width - box.height)).toBeLessThan(1);
    }

    // The line between the button and the Badges heading, with room above and below it
    const add = panel.getByRole('button', { name: 'Add a goal' });
    const rule = panel.locator('[data-badges-rule]');
    const badges = panel.getByRole('heading', { name: 'Badges', exact: true });
    const [addBox, ruleBox, badgesBox] = await Promise.all([add.boundingBox(), rule.boundingBox(), badges.boundingBox()]);
    expect(ruleBox.y - (addBox.y + addBox.height)).toBeGreaterThanOrEqual(18);
    expect(badgesBox.y - (ruleBox.y + ruleBox.height)).toBeGreaterThanOrEqual(18);
    expect(ruleBox.height).toBeGreaterThan(0);

    // The two headings are the same size, and neither has a rule under it
    const sizes = await Promise.all([goals, badges].map((part) => part.evaluate((el) => getComputedStyle(el).fontSize)));
    expect(sizes[0]).toBe(sizes[1]);
    const goalsRule = await panel.getByRole('heading', { name: 'Goals', exact: true }).evaluate((el) => getComputedStyle(el).borderBottomWidth);
    expect(goalsRule).toBe('0px');

    await goals.click();
    await expect(goals).toHaveAttribute('aria-expanded', 'false');
    await expect(add).toBeHidden();
    await expect(badges).toBeVisible();

    // Closed and opened again, the goals are still folded
    await panel.getByRole('button', { name: 'Close Badges & Goals' }).click();
    panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    const again = panel.getByRole('button', { name: 'Goals', exact: true });
    await expect(again).toHaveAttribute('aria-expanded', 'false');
    await again.click();
    await expect(panel.getByRole('button', { name: 'Add a goal' })).toBeVisible();
  });

  test('a goal is changed and deleted, and a bucket list starts from the “want to go” countries', async ({ page }) => {
    await openMap(page);
    const panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');

    await panel.getByRole('button', { name: 'Edit Twenty-five countries by the end of 2027' }).click();
    const edit = panel.getByRole('form', { name: 'Change the goal' });
    await edit.getByRole('spinbutton', { name: 'How many countries' }).fill('8');
    await edit.getByRole('textbox', { name: 'Name it (optional)' }).fill('');
    await edit.getByRole('button', { name: 'Save goal' }).click();
    // Met as soon as it's asked for less: reached, under the name made from what it asks
    await expect(panel.getByRole('article', { name: '8 countries' })).toContainText('Reached');

    await panel.getByRole('button', { name: 'Delete 8 countries' }).click();
    await panel.getByRole('button', { name: 'Yes, delete' }).click();
    await expect(panel.getByRole('article', { name: '8 countries' })).toHaveCount(0);

    await panel.getByRole('button', { name: 'Add a goal' }).click();
    const form = panel.getByRole('form', { name: 'New goal' });
    await form.getByRole('combobox', { name: 'What kind of goal' }).selectOption('A bucket list of places');
    await form.getByRole('button', { name: 'Add your “want to go” countries (3)' }).click();
    await expect(form.getByRole('list', { name: 'Places on the list' }).getByRole('listitem')).toHaveText(['Japan', 'Peru', 'Iceland']);
    await form.getByRole('button', { name: 'Take Peru off the list' }).click();
    await form.getByRole('textbox', { name: 'Name it (optional)' }).fill('Next summer');
    await form.getByRole('button', { name: 'Add goal' }).click();
    await expect(panel.getByRole('article', { name: 'Next summer' })).toContainText('0 of 2 places');
  });

  test('a viewer sees the badges and goals but can’t change them', async ({ page }) => {
    await openMap(page, '/maps/map-sam');
    await expect(page.getByRole('application', { name: `${SAM_MAP}: world map` })).toBeVisible();
    await expect(goalTag(page)).toHaveAccessibleName('Next goal: All of Southeast Asia, 3 of 11 countries. Open Badges & Goals');
    const panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    await expect(panel.getByRole('article', { name: 'All of Southeast Asia' })).toContainText('3 of 11 countries');
    await expect(sticker(panel, 'A first country in Oceania.')).toContainText(/Earned/);
    await expect(panel.getByRole('button', { name: 'Add a goal' })).toHaveCount(0);
    await expect(panel.getByRole('button', { name: /^(Edit|Delete) / })).toHaveCount(0);
    await expect(panel.getByRole('link', { name: 'Open the passport' })).toHaveAttribute('href', '/maps/map-sam/passport');
  });

  test('the goal tag can be hidden in the map settings', async ({ page }) => {
    await openMap(page);
    await expect(goalTag(page)).toBeVisible();
    const { part: overlays } = await openSettings(page, 'Map overlays');
    // The switch is drawn over its input: press its name
    await overlays.getByText('Goal progress tag', { exact: true }).click();
    await expect(overlays.getByRole('switch', { name: 'Goal progress tag' })).not.toBeChecked();
    await expect(goalTag(page)).toHaveCount(0);
    // The panel is still a stamp away, and the stats link to it
    await expect(await toolButton(page, 'Badges & Goals')).toBeVisible();
    await openTool(page, 'Travel statistics', 'Travel statistics');
    await page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('button', { name: 'Badges & Goals' }).click();
    await expect(page.getByRole('dialog', { name: 'Badges & Goals' })).toBeVisible();
  });

  test('the goal tag closes behind its flag for the visit, and the flag brings it back', async ({ page }) => {
    await openMap(page);
    const flag = page.getByRole('button', { name: 'Next goal', exact: true });
    await expect(goalTag(page)).toBeVisible();
    await expect(flag).toBeHidden();
    await page.getByRole('button', { name: 'Close: next goal' }).click();
    await expect(goalTag(page)).toHaveCount(0);
    await expect(flag).toBeVisible();
    // Still closed after a reload in the same visit
    await page.reload();
    await expect(page.getByRole('application', { name: /: world map$/ })).toBeVisible();
    await expect(flag).toBeVisible();
    await expect(goalTag(page)).toHaveCount(0);
    await flag.click();
    await expect(goalTag(page)).toBeVisible();
    await expect(flag).toBeHidden();
  });

  test('a couple shares its badges; on a family’s map each traveller has their own, from the completed trips they were on', async ({ page }) => {
    await openMap(page);
    // A couple travels together: one set of badges, no one's own (18 Nov 2026, the user's wish)
    let panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    await expect(panel.getByRole('group', { name: 'Whose badges' })).toHaveCount(0);

    const { part: thisMap } = await openSettings(page, 'This map');
    // Who it's for is behind "Change map type" (27 Nov 2026, the user's wish)
    await thisMap.getByRole('button', { name: 'Change map type' }).click();
    await thisMap.getByText('A family', { exact: true }).click();
    await thisMap.getByRole('button', { name: 'Save map' }).click();
    await expect(thisMap.getByRole('status').filter({ hasText: 'Saved' })).toBeVisible();

    panel = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    const whose = panel.getByRole('group', { name: 'Whose badges' });
    await expect(whose.getByRole('button', { name: 'Everyone' })).toHaveAttribute('aria-pressed', 'true');

    // Alex's first completed trip in Europe was the Amsterdam weekend (ending 14 March 2016);
    // Alex was on none in South America
    await whose.getByRole('button', { name: 'Alex' }).click();
    await expect(whose.getByRole('button', { name: 'Alex' })).toHaveAttribute('aria-pressed', 'true');
    await expect(panel.getByText(/From the completed trips Alex was on\./)).toBeVisible();
    await expect(sticker(panel, 'A first country in Europe.')).toContainText('Earned 14 Mar 2016');
    await expect(sticker(panel, 'A first country in South America.')).toContainText('0 of 1');
    // Travel badges only: no landmarks or photos for one person
    await expect(sticker(panel, 'A first landmark stamped')).toHaveCount(0);

    await whose.getByRole('button', { name: 'Everyone' }).click();
    await expect(sticker(panel, 'A first landmark stamped')).toContainText(/Earned/);
  });
});
