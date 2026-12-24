import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, waitFor } from '@testing-library/react';
import StampLabPage from '@/pages/dev/StampLabPage';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';
import { STAMP_SHAPES } from '@/utils/passport/passportBook';
import { DEV_STAMP_LAB_PAGE_URL } from '@/utils/constants/routes';
import { onlyMain, renderPage } from '../renderPage';

const section = (id) => document.querySelector(`[data-stamp-section="${id}"]`);
const tiles = (id) => section(id).querySelectorAll('[data-stamp-tile]');

// 22 Dec 2026, the user's wish: "a dev page with all the stamps we have anywhere on the site grouped by type"
describe('StampLabPage (dev server only)', () => {
  it('has one main, labelled by its h1, and is never indexed', async () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('stamp-lab-heading');
    expect(document.querySelectorAll('h1')).toHaveLength(1);
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('noindex,nofollow'));
  });

  // 22 Dec 2026, the user's wish: "at the top of the new dev page add one style in each style or section for review"
  it('starts with one stamp from each group, named by its group', () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    const first = document.querySelector('[data-stamp-section]');
    expect(first.dataset.stampSection).toBe('one-of-each');
    const groupNames = [...document.querySelectorAll('nav[aria-label="Kinds of stamp"] button')].map((button) => button.textContent);
    const names = [...tiles('one-of-each')].map((tile) => tile.querySelector('figcaption strong').textContent);
    expect(names).toEqual(groupNames);
    // Each tile draws a stamp and says which one
    for (const tile of tiles('one-of-each')) {
      expect(tile.querySelector('svg, img'), tile.dataset.stampTile).not.toBeNull();
      expect(tile.querySelector('figcaption span').textContent, tile.dataset.stampTile).not.toBe('');
    }
  });

  // 24 Dec 2026, the user's wish: "a new row with a copy of these stamps but making them look a
  // little worn with little bits missing like a real stamp"; then "apply the stamp changes from the
  // dev page site wide": the kinds worn on the site wear themselves, the others the page wears
  it('prints the same stamps again worn after the clean row: the site’s own wear, or the page’s', () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    const order = [...document.querySelectorAll('[data-stamp-section]')].map((group) => group.dataset.stampSection);
    expect(order.slice(0, 2)).toEqual(['one-of-each', 'one-of-each-worn']);
    const names = (id) => [...tiles(id)].map((tile) => tile.querySelector('figcaption strong').textContent);
    // All but the kinds always printed perfect (24 Dec 2026, the user's word: "they can always be
    // perfect this type of stamp")
    const perfect = ['Gold postmarks', 'Round rubber stamps'];
    expect(names('one-of-each-worn')).toEqual(names('one-of-each').filter((name) => !perfect.includes(name)));
    expect(names('one-of-each')).toEqual(expect.arrayContaining(perfect));
    const byName = new Map([...tiles('one-of-each-worn')].map((tile) => [tile.querySelector('figcaption strong').textContent, tile]));
    // Worn by themselves, as on the site
    for (const name of ['Postmarks', 'Country stamps', 'Passport stamps']) {
      expect(byName.get(name).querySelector('svg [data-stamp-wear]'), name).not.toBeNull();
      expect(byName.get(name).querySelector('[data-stamp-worn]'), name).toBeNull();
    }
    // Worn by the page (not worn on the site): each its own filter, on the page, set on the drawing
    const paged = ['Airport stamps', 'Site and notice stamps'].map((name) => byName.get(name).querySelector('[data-stamp-worn]'));
    const filters = paged.map((drawing) => drawing.dataset.stampWorn);
    expect(new Set(filters).size).toBe(filters.length);
    for (const [i, drawing] of paged.entries()) {
      expect(document.querySelector(`[data-worn-filters] filter#${filters[i]}`)).not.toBeNull();
      expect(drawing.style.filter).toMatch(new RegExp(`^url\\("?#${filters[i]}"?\\)$`));
      expect(drawing.querySelector('svg, img')).not.toBeNull();
    }
    // The clean row is never worn
    expect(section('one-of-each').querySelector('[data-stamp-worn], [data-stamp-wear]')).toBeNull();
  });

  // 24 Dec 2026, the user's word: "with the damaged/worn effect, never effect the name of the
  // places or the dates on the stamps"
  it('never wears a place’s name or a date in the worn row', () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    const byName = new Map([...tiles('one-of-each-worn')].map((tile) => [tile.querySelector('figcaption strong').textContent, tile]));
    const keptOutside = (name) => [...byName.get(name).querySelectorAll('[data-stamp-keep]')].filter((text) => !text.closest('[data-stamp-wear]')).map((text) => text.textContent);
    // The site's own wear leaves them out of its worn part
    expect(keptOutside('Country stamps')).toEqual(expect.arrayContaining(['PARIS', '07.07.2017']));
    expect(keptOutside('Passport stamps')).toEqual(['FRANCE', '12 APR 2019']);
    expect(byName.get('Country stamps').querySelector('[data-stamp-wear] [data-stamp-keep]')).toBeNull();
    // The page's: the worn copy hides the marked words, an unworn copy shows only them, hidden from
    // screen readers
    const tile = byName.get('Airport stamps');
    const worn = tile.querySelector('[data-stamp-worn]');
    const words = tile.querySelector('[data-stamp-kept]');
    expect(worn.className).toContain('[&_[data-stamp-keep]]:invisible');
    expect(words.className).toContain('[&_*]:invisible');
    expect(words.className).toContain('[&_[data-stamp-keep]]:visible');
    expect(words.getAttribute('aria-hidden')).toBe('true');
    expect(words.style.filter).toBe('');
    const kept = (layer) => [...tile.querySelectorAll(`${layer} [data-stamp-keep]`)].map((text) => text.textContent);
    expect(kept('[data-stamp-kept]')).toEqual(kept('[data-stamp-worn]'));
    expect(kept('[data-stamp-kept]').slice(0, 2)).toEqual(['NRT', 'TOKYO']);
  });

  it('groups the stamps by kind, each named with where it is used, with a button to each group', () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    const groups = [...document.querySelectorAll('[data-stamp-section]')]
      .map((group) => group.dataset.stampSection)
      .filter((id) => !id.startsWith('one-of-each') && !id.startsWith('trial-'));
    expect(groups).toEqual([
      'postmarks',
      'gold-postmarks',
      'rubber-stamps',
      'country-stamps',
      'passport-stamps',
      'airport-stamps',
      'site-stamps',
    ]);
    // Icons drawn round (the moments', the stamp loader's, close, menu, cookies) and the scrapbook's
    // travel posters aren't stamps (22 Dec 2026, the user's word: "these are not stamps they are icons")
    expect(document.querySelector('[data-stamp-tile="Icon stamp"], [data-stamp-tile="Cookies"], [data-stamp-tile^="Postage stamp"]')).toBeNull();
    // A button for each group, in the same order
    const buttons = [...document.querySelectorAll('nav[aria-label="Kinds of stamp"] button')];
    expect(buttons).toHaveLength(groups.length);
    for (const id of groups) {
      expect(section(id).querySelector('h2')).not.toBeNull();
      expect(tiles(id).length, id).toBeGreaterThan(0);
      for (const tile of tiles(id)) expect(tile.querySelector('figcaption strong').textContent, id).not.toBe('');
    }
    // Every country stamp, and a landmark stamp of every shape
    // and a country guide's two city stamps
    expect(tiles('country-stamps')).toHaveLength(LOADING_STAMPS.length + 2);
    expect(section('country-stamps').querySelector('[data-stamp-tile="City stamp · LUANDA"]')).not.toBeNull();
    expect(section('passport-stamps').textContent).toContain(`Landmark stamp · ${STAMP_SHAPES[0]}`);
    // The postmarks the pages draw, and each word path's id its own
    expect(section('postmarks').textContent).toContain('SAFE · TRAVELS');
    expect(section('postmarks').textContent).toContain('PASSPORT · CONTROL');
    const ids = [...document.querySelectorAll('path[id]')].map((path) => path.id);
    expect(new Set(ids).size).toBe(ids.length);
    // A button scrolls its group into view
    const scrolled = [];
    for (const id of groups) document.getElementById(id).scrollIntoView = () => scrolled.push(id);
    fireEvent.click(buttons[3]);
    expect(scrolled).toEqual(['country-stamps']);
  });

  // 24 Dec 2026, the user's wishes: "apply the worn look to exactly these stamps on the dev page",
  // with the pages' postmarks listed, all the country stamps and the passport stamps; then "apply
  // the stamp changes from the dev page site wide": they wear themselves, as on the site
  it('shows worn, in their groups, exactly the pages’ postmarks, the country stamps and the passport stamps', () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    const nameOf = (tile) => tile.querySelector('figcaption strong').textContent;
    const worn = (id) => [...tiles(id)].filter((tile) => tile.querySelector('[data-stamp-wear]')).map(nameOf);
    expect(worn('postmarks')).toEqual([
      'MY PLANET · VIEW',
      'TRAVEL · STORIES',
      'ALL · ABOARD',
      'WISH YOU · WERE HERE',
      'BON · VOYAGE',
      'AIR · MAIL',
      'ONE DAY · SOMEDAY',
      'RACE YOUR · FRIENDS',
      'AROUND THE · WORLD',
      'FIRST · PLACE',
      'FINISH · LINE',
      'WHERE · NEXT?',
      'SAFE · TRAVELS',
      'GUESS THE · COUNTRY',
      'WHERE IN · THE WORLD?',
      'NEW EVERY · DAY',
      'SIX TRIES · TO GUESS',
      'QUESTIONS · ANSWERED',
      'TRAVEL · GUIDE',
      'PASSPORT · CONTROL',
      'DECEMBER · BEST TIME',
      'DECEMBER · WORLDWIDE',
      'BOARDING · PASS',
      'TRAVEL · PLANS',
      'SEE THE · WORLD',
      'HEAD TO · HEAD',
      'PHOTO · ALBUM',
      'SENT WITH · LOVE',
      'ONCE IN A · LIFETIME',
    ]);
    for (const id of ['country-stamps', 'passport-stamps']) expect(worn(id), id).toEqual([...tiles(id)].map(nameOf));
    expect(worn('country-stamps')).toHaveLength(LOADING_STAMPS.length + 2);
    for (const id of ['gold-postmarks', 'rubber-stamps', 'airport-stamps', 'site-stamps']) expect(worn(id), id).toEqual([]);
    // Only the worn row's airport and site stamps are worn by the page
    expect([...document.querySelectorAll('[data-stamp-worn]')].map((drawing) => drawing.closest('[data-stamp-section]').dataset.stampSection)).toEqual([
      'one-of-each-worn',
      'one-of-each-worn',
    ]);
    // Places' names and dates are never in the worn part
    const kept = (id, name) =>
      [...[...tiles(id)].find((tile) => nameOf(tile) === name).querySelectorAll('[data-stamp-keep]')]
        .filter((text) => !text.closest('[data-stamp-wear]'))
        .map((text) => text.textContent);
    expect(kept('postmarks', 'DECEMBER · BEST TIME')).toEqual(['DECEMBER']);
    expect(kept('postmarks', 'BON · VOYAGE')).toEqual([]);
    expect(kept('passport-stamps', `Landmark stamp · ${STAMP_SHAPES[0]}`)).toEqual(['EIFFEL TOWER', '12 APR 2019']);
    expect(kept('passport-stamps', 'Guide stamp')).toEqual(['PORTUGAL']);
    expect(kept('country-stamps', 'City stamp · LUANDA')).toEqual(expect.arrayContaining(['LUANDA']));
    expect(document.querySelector('[data-stamp-wear] [data-stamp-keep]')).toBeNull();
  });

  // 24 Dec 2026, the user's wish: "try the laurel sprigs on the stamps page"
  it('tries the rectangular stamps with laurel sprigs, after the worn row, beside France as it is now', () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    const order = [...document.querySelectorAll('[data-stamp-section]')].map((group) => group.dataset.stampSection);
    expect(order.slice(0, 3)).toEqual(['one-of-each', 'one-of-each-worn', 'trial-laurels']);
    const laurels = [...tiles('trial-laurels')].map((tile) => [tile.querySelector('figcaption strong').textContent, tile.querySelectorAll('[data-stamp-laurel]').length]);
    expect(laurels).toEqual([
      ['France, as now', 0],
      ['France, with laurels', 2],
      ['Japan, with laurels', 2],
      ['A long name, with laurels', 2],
      ['Guide stamp, with laurels', 2],
    ]);
    // Not on the site's stamps yet
    expect(section('passport-stamps').querySelector('[data-stamp-laurel]')).toBeNull();
  });
});
