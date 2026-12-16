import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { act, fireEvent, waitFor, within } from '@testing-library/react';
import ButtonLabPage from '@/pages/dev/ButtonLabPage';
import { DEV_BUTTON_LAB_PAGE_URL } from '@/utils/constants/routes';
import { ACTION_DESIGNS, ALBUM_DESIGNS, SAMPLE_ACTIONS, SAMPLE_ALBUMS } from '@/utils/buttonLab/buttonOptions';
import { LOADER_TYPES } from '@/utils/buttonLab/loaderOptions';
import { BAR_MS } from '@/components/buttonLab/LoopingBarSample';
import { LOAD_MS } from '@/components/buttonLab/MapLoadingLoop';
import { PICTURE_LOADING_CLASS } from '@/components/common/AppImage';
import { headings, onlyMain, renderPage } from '../renderPage';

// 15 Dec 2026, the user's wish: "make a new test page with a bunch of different options"
const designs = (section) => [...document.querySelectorAll(`section[aria-labelledby="${section}"] [data-lab-design]`)];

describe('ButtonLabPage (dev server only)', () => {
  it('has one main, labelled by its h1, and is never indexed', async () => {
    renderPage(<ButtonLabPage />, { path: DEV_BUTTON_LAB_PAGE_URL });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('button-lab-heading');
    expect(headings()[0]).toBe('Button lab');
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('noindex,nofollow'));
  });

  it('numbers every design of both sets, the ticket’s own first', () => {
    renderPage(<ButtonLabPage />, { path: DEV_BUTTON_LAB_PAGE_URL });
    expect(ALBUM_DESIGNS.length).toBeGreaterThanOrEqual(6);
    expect(ACTION_DESIGNS.length).toBeGreaterThanOrEqual(6);
    const albums = designs('lab-albums');
    const actions = designs('lab-actions');
    expect(albums.map((el) => el.getAttribute('data-lab-design'))).toEqual(ALBUM_DESIGNS.map((d) => d.id));
    expect(actions.map((el) => el.getAttribute('data-lab-design'))).toEqual(ACTION_DESIGNS.map((d) => d.id));
    expect(albums[0].querySelector('h3').textContent).toBe('1. Pressed keys (now)');
    expect(actions[0].querySelector('h3').textContent).toBe('1. Big pills (now)');
    // Each the ticket's buttons drawn its way: every album, every action
    for (const el of albums) for (const album of SAMPLE_ALBUMS) expect(el.textContent).toContain(album.title);
    for (const el of actions.filter((el) => el.getAttribute('data-lab-design') !== 'more')) {
      for (const action of SAMPLE_ACTIONS) expect(el.textContent).toMatch(new RegExp(`${action.label}|${action.short}`));
    }
  });

  it('presses an album in one design without changing the others', () => {
    renderPage(<ButtonLabPage />, { path: DEV_BUTTON_LAB_PAGE_URL });
    const [keys, tabs] = designs('lab-albums');
    const pressed = (el) => [...el.querySelectorAll('[aria-pressed="true"]')].map((b) => b.textContent);
    const second = SAMPLE_ALBUMS[1].title;
    fireEvent.click(within(tabs).getByText(new RegExp(second)));
    expect(pressed(tabs).join()).toContain(second);
    expect(pressed(keys).join()).not.toContain(second);
  });

  it('opens the “More” design’s menu, and draws every sample at a phone’s width when asked', () => {
    renderPage(<ButtonLabPage />, { path: DEV_BUTTON_LAB_PAGE_URL });
    const more = document.querySelector('[data-lab-design="more"]');
    const toggle = within(more).getByRole('button', { expanded: false });
    fireEvent.click(toggle);
    expect(toggle.getAttribute('aria-expanded')).toBe('true');
    for (const action of SAMPLE_ACTIONS) expect(more.textContent).toMatch(new RegExp(`${action.label}|${action.short}`));

    const ground = () => document.querySelector('[data-lab-design] .atlas-card');
    expect(ground().className).toContain('max-w-[36rem]');
    fireEvent.click(document.getElementById('button-lab-phone'));
    expect(ground().className).toContain('max-w-[21rem]');
  });

  // 16 Dec 2026, the user's wish: "a new section to the bottom of that page for all our types of
  // loading bars ... all just running on a endless loop ... and a list of where each type is used"
  describe('Loading', () => {
    const loader = (id) => document.querySelector(`section[aria-labelledby="lab-loaders"] [data-lab-loader="${id}"]`);

    it('numbers every loading look, last on the page, each with where it’s used', () => {
      renderPage(<ButtonLabPage />, { path: DEV_BUTTON_LAB_PAGE_URL });
      const sections = [...document.querySelectorAll('main section[aria-labelledby^="lab-"]')].map((s) => s.getAttribute('aria-labelledby'));
      expect(sections.at(-1)).toBe('lab-loaders');
      const loaders = [...document.querySelectorAll('section[aria-labelledby="lab-loaders"] [data-lab-loader]')];
      expect(loaders.map((el) => el.getAttribute('data-lab-loader'))).toEqual(LOADER_TYPES.map((t) => t.id));
      loaders.forEach((el, i) => {
        expect(el.querySelector('h3').textContent).toBe(`${i + 1}. ${LOADER_TYPES[i].name}`);
        const used = [...el.querySelectorAll('[data-lab-used-on] li')].map((li) => li.textContent);
        expect(used.length).toBeGreaterThan(0);
        expect(used).toEqual(LOADER_TYPES[i].usedOn);
      });
      // The map's screen has no h1 of its own (the overlay's), so the page keeps one
      expect(headings().filter((h) => h === 'Button lab')).toHaveLength(1);
      expect(document.querySelectorAll('h1')).toHaveLength(1);
    });

    it('draws each with the site’s own component', () => {
      renderPage(<ButtonLabPage />, { path: DEV_BUTTON_LAB_PAGE_URL });
      expect(loader('map').querySelector('[data-loading-bar]')).not.toBeNull();
      expect(loader('map').querySelector('[data-loading-stamps]')).not.toBeNull();
      expect(loader('album').querySelector('[data-panel-busy] [data-busy-ring]')).not.toBeNull();
      expect([...loader('spinner').querySelectorAll('[data-lab-spinner]')].map((el) => el.getAttribute('data-lab-spinner'))).toEqual(['xs', 'sm', 'md', 'lg']);
      // Never two loading screens in one container (16 Dec 2026, the user's wish)
      for (const key of ['album', 'passport']) expect(loader('album').querySelectorAll(`[data-lab-sample="${key}"] [data-panel-busy]`)).toHaveLength(1);
      expect(loader('album').querySelector('[data-lab-sample="passport"] [data-shape="passport"]')).not.toBeNull();
      // Each in its own gold-edged card, the passport's as the album's
      for (const key of ['album', 'passport']) expect(loader('album').querySelectorAll(`[data-lab-sample="${key}"] .atlas-card`)).toHaveLength(1);
      expect(loader('album').querySelector('[data-lab-sample="passport"] [data-passport-loading]')).not.toBeNull();
      // A panel still downloading: one with its own icon, one with the camera, each its own card
      const fallbacks = [...loader('panelFallback').querySelectorAll('[data-panel-loading]')];
      expect(fallbacks.map((el) => el.getAttribute('data-panel-loading'))).toEqual(['stats', '']);
      for (const el of fallbacks) expect(el.querySelectorAll('[data-panel-busy] [data-busy-ring]')).toHaveLength(1);
      expect(loader('saving').querySelector('[data-saving]')).not.toBeNull();
      expect(loader('upload').textContent).toContain('IMG_2041.jpg');
      expect(loader('zip').querySelector('progress')).not.toBeNull();
      expect(loader('video').querySelector('[role="progressbar"][aria-label="Making the video"]')).not.toBeNull();
      expect(loader('picture').querySelector('[data-lab-picture]').className).toContain(PICTURE_LOADING_CLASS);
      expect(loader('picture').querySelector('[data-picture-loading] [data-busy-ring]')).not.toBeNull();
    });

    it('keeps them running: the bars fill and start again, and the map’s screen plays a load and starts again', () => {
      vi.useFakeTimers();
      try {
        renderPage(<ButtonLabPage />, { path: DEV_BUTTON_LAB_PAGE_URL });
        const video = () => Number(loader('video').querySelector('[role="progressbar"]').getAttribute('aria-valuenow'));
        const mapBar = () => Number(loader('map').querySelector('[role="progressbar"]').getAttribute('aria-valuenow'));
        const zip = () => Number(loader('zip').querySelector('progress').getAttribute('value'));

        act(() => vi.advanceTimersByTime(BAR_MS / 2));
        expect(video()).toBe(50);
        expect(zip()).toBeGreaterThan(0);
        act(() => vi.advanceTimersByTime(BAR_MS / 2 + 500));
        expect(video()).toBe(100);
        // Then it starts again
        act(() => vi.advanceTimersByTime(1000));
        expect(video()).toBeLessThan(20);

        // The map's jobs are all in before the load starts again…
        act(() => vi.advanceTimersByTime(LOAD_MS - 2000 - BAR_MS - 1500));
        expect(mapBar()).toBe(100);
        expect(loader('map').querySelector('[data-lab-map-loading]').getAttribute('data-lab-map-loading')).toBe('0');
        // …then a new load starts from an empty bar
        act(() => vi.advanceTimersByTime(2500));
        expect(loader('map').querySelector('[data-lab-map-loading]').getAttribute('data-lab-map-loading')).toBe('1');
        expect(mapBar()).toBeLessThan(20);
      } finally {
        vi.useRealTimers();
      }
    });
  });
});
