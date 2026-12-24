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
    // Every group but the trial of thicker borders
    const groupNames = [...document.querySelectorAll('nav[aria-label="Kinds of stamp"] button')]
      .map((button) => button.textContent)
      .filter((name) => name !== 'Country stamps, thicker borders');
    const names = [...tiles('one-of-each')].map((tile) => tile.querySelector('figcaption strong').textContent);
    expect(names).toEqual(groupNames);
    // Each tile draws a stamp and says which one
    for (const tile of tiles('one-of-each')) {
      expect(tile.querySelector('svg, img'), tile.dataset.stampTile).not.toBeNull();
      expect(tile.querySelector('figcaption span').textContent, tile.dataset.stampTile).not.toBe('');
    }
  });

  // 24 Dec 2026, the user's wish: "a new row with a copy of these stamps but making them look a
  // little worn with little bits missing like a real stamp"
  it('prints the same stamps again worn, each with its own wear, after the clean row', () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    const order = [...document.querySelectorAll('[data-stamp-section]')].map((group) => group.dataset.stampSection);
    expect(order.slice(0, 2)).toEqual(['one-of-each', 'one-of-each-worn']);
    const names = (id) => [...tiles(id)].map((tile) => tile.querySelector('figcaption strong').textContent);
    // All but the kinds always printed perfect (24 Dec 2026, the user's word: "they can always be
    // perfect this type of stamp")
    const perfect = ['Gold postmarks', 'Round rubber stamps'];
    expect(names('one-of-each-worn')).toEqual(names('one-of-each').filter((name) => !perfect.includes(name)));
    expect(names('one-of-each')).toEqual(expect.arrayContaining(perfect));
    const worn = [...tiles('one-of-each-worn')].map((tile) => tile.querySelector('[data-stamp-worn]'));
    const filters = worn.map((drawing) => drawing.dataset.stampWorn);
    // Each its own filter, which is on the page, and set on the drawing
    expect(new Set(filters).size).toBe(filters.length);
    for (const [i, drawing] of worn.entries()) {
      expect(document.querySelector(`[data-worn-filters] filter#${filters[i]}`)).not.toBeNull();
      expect(drawing.style.filter).toMatch(new RegExp(`^url\\("?#${filters[i]}"?\\)$`));
      expect(drawing.querySelector('svg, img')).not.toBeNull();
    }
    // The clean row is never worn
    expect(section('one-of-each').querySelector('[data-stamp-worn]')).toBeNull();
  });

  // 24 Dec 2026, the user's wish: "can i see the country/city stamps with both borders a little thicker"
  it('draws the country stamps again with both borders thicker, the clean ones as they were', () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    expect(tiles('country-stamps-thick')).toHaveLength(tiles('country-stamps').length);
    for (const tile of tiles('country-stamps-thick')) {
      const drawing = tile.querySelector('figure > div > div');
      expect(drawing.className).toContain('[&_[data-stamp-border=outer]]:[stroke-width:5.5px]');
      expect(drawing.className).toContain('[&_[data-stamp-border=inner]]:[stroke-width:2.5px]');
      // Each shape marks its two borders
      expect(tile.querySelectorAll('[data-stamp-border="outer"]'), tile.dataset.stampTile).toHaveLength(1);
      expect(tile.querySelectorAll('[data-stamp-border="inner"]'), tile.dataset.stampTile).toHaveLength(1);
    }
    for (const tile of tiles('country-stamps')) expect(tile.querySelector('figure > div > div').className).not.toContain('stroke-width');
  });

  it('groups the stamps by kind, each named with where it is used, with a button to each group', () => {
    renderPage(<StampLabPage />, { path: DEV_STAMP_LAB_PAGE_URL });
    const groups = [...document.querySelectorAll('[data-stamp-section]')]
      .map((group) => group.dataset.stampSection)
      .filter((id) => !id.startsWith('one-of-each'));
    expect(groups).toEqual([
      'postmarks',
      'gold-postmarks',
      'rubber-stamps',
      'country-stamps',
      'country-stamps-thick',
      'passport-stamps',
      'airport-stamps',
      'site-stamps',
    ]);
    // Icons drawn round (the moments', the stamp loader's, close, menu, cookies) and the Wonders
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
});
