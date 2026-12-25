import { test, expect } from './fixtures.js';

// 25 Dec 2026, the user's words: "stamps dont have half the sides flat they all have the design
// from top and left". The perforations' holes were cut at each tile's top-left corner, so only the
// top and left edges had them. Now each hole sits in the middle of its tile and the tiles start
// half a tile before the stamp, so the holes' centres fall on all four edges.

test('every postage stamp is perforated on all four sides', async ({ page }) => {
  await page.goto('/dev/postage-stamps');
  const faces = page.locator('.scrap-postage-face');
  await expect(faces.first()).toBeVisible();
  // A stamp with a travel poster and one with a drawing
  const samples = [page.locator('[data-postage-stamp]:not([data-postage-stamp=""]) .scrap-postage-face').first(), page.locator('[data-postage-stamp=""] .scrap-postage-face').first()];
  for (const face of samples) {
    const mask = await face.evaluate((el) => {
      const style = getComputedStyle(el);
      return { image: style.maskImage, position: style.maskPosition, size: style.maskSize, repeat: style.maskRepeat };
    });
    // The second layer is the perforations (the first keeps the picture whole)
    const holes = mask.image.slice(mask.image.indexOf('radial-gradient'));
    expect(holes).not.toContain(' at ');
    const [tileX, tileY] = mask.size.split(',')[1].trim().split(' ').map(parseFloat);
    const [offsetX, offsetY] = mask.position.split(',')[1].trim().split(' ').map(parseFloat);
    expect(offsetX).toBeCloseTo(-tileX / 2, 1);
    expect(offsetY).toBeCloseTo(-tileY / 2, 1);
    expect(mask.repeat.split(',')[1].trim()).toBe('round');
  }
});

// 25 Dec 2026, the user: the line icons were "the shitty svg icon style i dont like most", and of
// the model stamps' pale fields "use the colours from the row above them and add a couple more
// like that". Each decorative stamp prints a scene filling its frame in tones of its own field
// (the user: "do all 30"); each place's stamp sits on the books' deep shades or the site's olive
// bronze and copper. And every stamp has a texture of its own (the user: "need more background
// options for variety. cant just have these horizontal lines on everything").
test('the decorative stamps print their scenes in their field’s tones, each place’s stamp its model on a deep shade', async ({ page }) => {
  await page.goto('/dev/postage-stamps');
  const drawn = page.locator('[data-stamp-scenes] [data-postage-kind="drawn"]');
  await expect(drawn.first()).toBeVisible();
  const scenes = await drawn.evaluateAll((stamps) =>
    stamps.map((stamp) => {
      const art = stamp.querySelector('.scrap-postage-art').getBoundingClientRect();
      const scene = stamp.querySelector('[data-stamp-scene]');
      const box = scene.getBoundingClientRect();
      const shaded = scene.querySelector('.s-0, .s-1, .s-2, .s-3, .s-4, .s-5, .s-hi');
      return {
        scene: scene.getAttribute('data-stamp-scene'),
        fills: Math.abs(box.width - art.width) < 1 && Math.abs(box.height - art.height) < 1,
        shaded: shaded ? getComputedStyle(shaded).fill : 'none',
        words: stamp.querySelector('.scrap-postage-name').textContent,
      };
    })
  );
  expect(scenes.length).toBeGreaterThanOrEqual(34);
  expect(new Set(scenes.map((one) => one.scene)).size).toBe(scenes.length);
  for (const one of scenes) {
    expect(one.fills, one.scene).toBe(true);
    // The tones come from the field: none falls back to black
    expect(one.shaded, one.scene).not.toBe('rgb(0, 0, 0)');
    expect(one.shaded, one.scene).not.toBe('none');
    // The user: "these are not supposed to be country stamps they are just supposed to be cool
    // looking stamps": a stamp's words, never a country's name
    expect(one.words, one.scene).not.toBe('');
  }
  await expect(drawn.locator('.scrap-postage-name').first()).toHaveText('Postage');
  // Every name fits whole on its stamp, the longest on up to three lines
  const cut = await page.locator('.scrap-postage-name').evaluateAll((names) =>
    names.filter((name) => name.scrollHeight > name.clientHeight + 2 || name.scrollWidth > name.clientWidth + 1).map((name) => name.textContent)
  );
  expect(cut).toEqual([]);
  // The textures: a dozen or more across the places' stamps, each drawn over its print, and a
  // scene's over its picture
  const textures = await page.locator('.scrap-postage[data-tinted]').evaluateAll((stamps) =>
    stamps.map((stamp) => ({ texture: stamp.dataset.texture, mask: getComputedStyle(stamp.querySelector('.scrap-postage-print'), '::before').maskImage }))
  );
  expect(new Set(textures.map((one) => one.texture)).size).toBeGreaterThanOrEqual(12);
  for (const one of textures) {
    expect(one.mask, one.texture).not.toBe('none');
    if (one.texture === 'waves' || one.texture === 'scales') expect(one.mask, one.texture).toContain('data:image/svg+xml');
    if (one.texture === 'dots') expect(one.mask, one.texture).toContain('radial-gradient');
  }
  const overlay = await drawn.first().evaluate((stamp) => getComputedStyle(stamp.querySelector('.scrap-postage-art'), '::after').maskImage);
  expect(overlay).not.toBe('none');
  // Every place's own stamp (the user: "replace all the stamps with posters like that"): its
  // model, or the mountains where it has none, on a deep shade, and never a travel poster
  const deep = ['rose-deep', 'leaf-deep', 'atlas-night', 'atlas-red-top', 'poster-gold-dark', 'atlas-ring'].map((name) => `var(--${name})`);
  const fields = await page.locator('.scrap-postage[data-tinted]').evaluateAll((stamps) => stamps.map((stamp) => stamp.style.getPropertyValue('--stamp-field')));
  expect(fields.length).toBeGreaterThan(200);
  for (const field of fields) expect(deep).toContain(field);
  await expect(page.locator('.scrap-postage picture, .scrap-postage source')).toHaveCount(0);
  expect(await page.locator('[data-postage-kind="model"]').count()).toBeGreaterThan(100);
  // The user: "wasted space in a bunch of these the landmark models should be centered": each
  // model's picture sits in the middle of the field, as much room above it as below (the first
  // row's, as the rest load as they scroll near)
  const row = 8;
  const models = page.locator('[data-postage-kind="model"] .scrap-postage-model');
  await models.first().scrollIntoViewIfNeeded();
  await expect
    .poll(() => models.evaluateAll((pictures, n) => pictures.slice(0, n).every((picture) => picture.complete && picture.naturalWidth > 0), row))
    .toBe(true);
  const gaps = await models.evaluateAll(
    (pictures, n) =>
      pictures.slice(0, n).map((picture) => {
        const box = picture.getBoundingClientRect();
        const scale = Math.min(box.width / picture.naturalWidth, box.height / picture.naturalHeight);
        const drawn = picture.naturalHeight * scale;
        const position = getComputedStyle(picture).objectPosition;
        const art = picture.parentElement.getBoundingClientRect();
        return { position, above: box.top - art.top + (box.height - drawn) / 2, below: art.bottom - box.bottom + (box.height - drawn) / 2 };
      }),
    row
  );
  expect(gaps).toHaveLength(row);
  for (const gap of gaps) {
    expect(gap.position).toBe('50% 50%');
    expect(Math.abs(gap.above - gap.below)).toBeLessThan(1);
  }
});

// 25 Dec 2026, the user: "yes pick a random one per country": each country page's postage stamp
// has a scene picked for its country, the same every time the page opens, in place of one per book.
test('each country page’s postage stamp has a scene picked for its country, the same each time', async ({ page }) => {
  await page.goto('/maps/map-home/scrapbook');
  const choose = page.locator('[data-scrap-choose="collage"]');
  const countries = page.locator('[data-scrapbook-country]');
  await choose.or(countries.first()).first().waitFor({ timeout: 30_000 });
  if (await choose.isVisible()) await choose.click();
  await expect(countries.first()).toBeVisible({ timeout: 30_000 });
  const back = page.getByRole('button', { name: 'Back to all pages' }).first();
  const total = Math.min(await countries.count(), 5);
  expect(total).toBeGreaterThan(2);
  const sceneOf = async (i) => {
    await countries.nth(i).click();
    const scene = page.locator('[data-country-page] .cpage-postage [data-stamp-scene]');
    await expect(scene).toHaveCount(1);
    const picked = { code: await page.locator('[data-country-page]').getAttribute('data-country-page'), scene: await scene.getAttribute('data-stamp-scene') };
    await back.click();
    await expect(countries.first()).toBeVisible();
    return picked;
  };
  const picked = [];
  for (let i = 0; i < total; i += 1) picked.push(await sceneOf(i));
  // Different countries, not all the one scene
  expect(new Set(picked.map((one) => one.code)).size).toBe(total);
  expect(new Set(picked.map((one) => one.scene)).size).toBeGreaterThan(1);
  // The same scene when the first country's page opens again
  expect(await sceneOf(0)).toEqual(picked[0]);
});

// 25 Dec 2026, the user: "do all of them" (the triangles, diamonds, rounds, blocks of four,
// overprints, cancellings, values and gold among them), "do more of the different shape ones" and
// "use a few more of the decortive stamps": most scenes print on a shaped stamp, its paper cut
// round its own perforations, its picture clipped to the shape, its words kept whole inside it.
test('the decorative stamps come in a dozen shapes, each cut round its perforations', async ({ page }) => {
  await page.goto('/dev/postage-stamps');
  const stamps = page.locator('[data-stamp-scenes] .scrap-postage');
  await expect(stamps.first()).toBeVisible();
  const looks = await stamps.evaluateAll((all) =>
    all.map((stamp) => {
      const face = stamp.querySelector('.scrap-postage-face').getBoundingClientRect();
      const print = stamp.querySelector('.scrap-postage-print');
      const frame = stamp.querySelector('.scrap-postage-frame')?.getBoundingClientRect();
      return {
        shape: stamp.dataset.shape,
        cut: 'cut' in stamp.dataset,
        ratio: face.width / face.height,
        clip: getComputedStyle(print).clipPath,
        holes: stamp.querySelectorAll('.scrap-postage-paper mask circle').length,
        frameInside: !frame || (frame.left >= face.left - 1 && frame.right <= face.right + 1 && frame.top >= face.top - 1 && frame.bottom <= face.bottom + 1),
        quarters: stamp.querySelectorAll('[data-stamp-scene][data-part]').length,
        cancelled: 'cancelled' in stamp.dataset,
        cancel: Boolean(stamp.querySelector('.scrap-postage-cancel')),
      };
    })
  );
  expect(new Set(looks.map((one) => one.shape)).size).toBe(12);
  expect(looks.filter((one) => one.shape !== 'upright').length).toBeGreaterThanOrEqual(55);
  for (const one of looks) {
    if (one.cut) {
      expect(one.clip, one.shape).toMatch(/^(polygon|ellipse)\(/);
      expect(one.holes, one.shape).toBeGreaterThan(20);
      expect(one.frameInside, one.shape).toBe(true);
    }
    expect(one.cancel, one.shape).toBe(one.cancelled);
    expect(one.quarters, one.shape).toBe(one.shape === 'block' ? 4 : 0);
  }
  // Each shape keeps its own proportions: a round stamp as wide as it's tall, a wide one wider
  const ratioOf = (shape) => looks.find((one) => one.shape === shape).ratio;
  expect(ratioOf('round')).toBeCloseTo(1, 1);
  expect(ratioOf('square')).toBeCloseTo(1, 1);
  expect(ratioOf('wide')).toBeCloseTo(1.25, 1);
  expect(ratioOf('oval')).toBeLessThan(0.85);
  // Every value and name sits inside its stamp's face
  const outside = await stamps.evaluateAll((all) =>
    all.flatMap((stamp) =>
      [...stamp.querySelectorAll('.scrap-postage-face')].flatMap((face) => {
        const box = face.getBoundingClientRect();
        return [...face.querySelectorAll('.scrap-postage-value, .scrap-postage-name')]
          .map((label) => label.getBoundingClientRect())
          .filter((label) => label.left < box.left - 1 || label.right > box.right + 1 || label.top < box.top - 1 || label.bottom > box.bottom + 1)
          .map(() => stamp.dataset.shape);
      })
    )
  );
  expect(outside).toEqual([]);
});

// 25 Dec 2026, the user: "replace any stamps on the site with these": the scrapbook's cover and
// landmark pages and the account's sent postcards stick on the decorative stamps, each its
// country's scene on its shade, never a landmark's model; a stamp brings its own styles with it
test('the scrapbook’s cover and landmark pages, and the account’s postcards, carry the decorative stamps', async ({ page }) => {
  await page.goto('/maps/map-home/scrapbook');
  const choose = page.locator('[data-scrap-choose="collage"]');
  const sights = page.locator('[data-scrapbook-card]:not([data-scrapbook-country])');
  await choose.or(sights.first()).first().waitFor({ timeout: 30_000 });
  if (await choose.isVisible()) await choose.click();
  await expect(sights.first()).toBeVisible({ timeout: 30_000 });
  const drawn = async (stamp) => {
    await expect(stamp.locator('[data-stamp-scene]').first()).toBeAttached();
    await expect(stamp).toHaveAttribute('data-postage-kind', 'drawn');
    await expect(stamp).toHaveAttribute('data-tinted', '');
    await expect(stamp.locator('img')).toHaveCount(0);
    // Its own styles: the paper's white, its print on the place's shade
    const look = await stamp.evaluate((el) => ({
      paper: getComputedStyle(el).getPropertyValue('--note').trim(),
      field: getComputedStyle(el.querySelector('.scrap-postage-print')).backgroundColor,
    }));
    expect(look.paper).toBe('#fffdf7');
    expect(look.field).not.toBe('rgba(0, 0, 0, 0)');
  };
  await drawn(page.locator('[data-scrapbook-cover] .scrap-cover-postage'));
  await sights.first().click();
  await drawn(page.locator('[data-sight-entry] .scrap-keep-postage'));
  await expect(page.locator('[data-postage-kind="model"]')).toHaveCount(0);
  await page.goto('/account');
  const rows = page.locator('[data-postcard-row]');
  await expect(rows.first()).toBeVisible();
  const total = await rows.count();
  expect(total).toBeGreaterThan(1);
  for (let i = 0; i < total; i += 1) await drawn(rows.nth(i).locator('[data-postage-stamp]'));
});
