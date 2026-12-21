import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import HomeDraftPage from '@/pages/dev/HomeDraftPage';
import { DEV_HOME_DRAFT_PAGE_URL } from '@/utils/constants/routes';
import { BACKGROUND_CHOICES, BACKGROUND_KEY } from '@/utils/homeDraft/backgroundChoices';
import { authValue, headings, onlyMain, renderPage } from '../renderPage';

// The community count (docs/API.md "Community counts") is asked for after the first render:
// none here, so the page tries no network
vi.mock('@/api/communityApi', () => ({ getCommunityCounts: () => Promise.resolve({ countriesColouredIn: null }) }));
// The founding members' offer over the plans (components/home/HomePlans.jsx), asked after the first
// render: none here
vi.mock('@/api/plansApi', () => ({ getFoundingOffer: () => Promise.resolve({ founding: null }) }));

// The home page with other pictures to try behind its hero (dev server only, /dev/home). It shares
// the home page's components, which HomePage.test.jsx tests; jsdom loads no pictures, so the globe
// is never drawn here (the e2e test, homeDraft.spec.js, sees it)
const open = (auth = authValue()) => renderPage(<HomeDraftPage />, { path: DEV_HOME_DRAFT_PAGE_URL, auth });

describe('HomeDraftPage (dev server only)', () => {
  it('is the home page, with one main labelled by its h1, and is never indexed', async () => {
    open();
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('home-heading');
    expect(headings()).toEqual(['Your travel Photo Album on your own world map']);
    expect(document.querySelectorAll('[data-destination]')).toHaveLength(3);
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('noindex,nofollow'));
    // The picture tried isn't preloaded: that's the real page's own
    expect(document.head.querySelector('link[rel="preload"][as="image"]')).toBeNull();
  });
});

// 27 Nov 2026, the user's wish: "under the hero add some buttons so i can swap between all these
// images and not have the buttons in the way on the hero"
describe('HomeDraftPage: the background pictures to try', () => {
  const hero = () => document.querySelector('main .hero');
  const shown = () => hero().querySelector('[data-hero-picture]').getAttribute('data-hero-picture');
  const shownSrc = () => hero().querySelector('[data-hero-picture]').getAttribute('src');
  const picker = () => document.querySelector('[data-background-picker]');
  const choice = (id) => document.querySelector(`[data-background-choice="${id}"]`);
  const pressed = () => [...document.querySelectorAll('[data-background-choice][aria-pressed="true"]')].map((b) => b.getAttribute('data-background-choice'));
  const key = (name, target = document.body, extra = {}) => fireEvent.keyDown(target, { key: name, ...extra });

  beforeEach(() => {
    localStorage.clear();
    vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
  });
  afterEach(() => vi.restoreAllMocks());

  it('sit under the hero, never in it: a numbered thumbnail each, the first pressed', () => {
    open();
    expect(hero().contains(picker())).toBe(false);
    expect(hero().compareDocumentPosition(picker()) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(within(picker()).getByRole('heading', { level: 2 }).textContent).toBe('Background picture');
    const buttons = picker().querySelectorAll('[data-background-choice]');
    expect(buttons).toHaveLength(BACKGROUND_CHOICES.length);
    expect(buttons[0].textContent).toBe('1. Asymmetric cobalt travel photo collage');
    expect(buttons[0].querySelector('img').getAttribute('alt')).toBe('');
    // The design's own explorer's desk isn't offered (27 Nov 2026, the user's wish)
    expect(picker().textContent).not.toContain('explorer');
    expect(pressed()).toEqual(['picture-01']);
    expect(shown()).toBe('picture-01');
    expect(shownSrc()).toMatch(/picture-01.webp/);
    expect(screen.getByText(/^1 of 21:/).textContent).toBe('1 of 21: Asymmetric cobalt travel photo collage');
  });

  it('show the picture chosen behind the hero, scroll back up to it, and keep it for the next visit', () => {
    const { unmount } = open();
    fireEvent.click(choice('picture-03'));
    expect(pressed()).toEqual(['picture-03']);
    expect(shown()).toBe('picture-03');
    expect(shownSrc()).toMatch(/picture-03.webp/);
    expect(window.scrollTo).toHaveBeenCalledWith(expect.objectContaining({ top: 0 }));
    expect(screen.getByText(/^3 of 21:/).textContent).toBe('3 of 21: Blue horizons: Penang, Swiss rails, Thai sea');
    expect(localStorage.getItem(BACKGROUND_KEY)).toBe('picture-03');
    unmount();
    open();
    expect(shown()).toBe('picture-03');
  });

  it('change with the ← and → keys from anywhere, round from the end, but not while typing, with a modifier or over a dialog', () => {
    open();
    key('ArrowRight');
    expect(shown()).toBe('picture-02');
    key('ArrowLeft');
    key('ArrowLeft');
    expect(shown()).toBe(BACKGROUND_CHOICES.at(-1).id);
    expect(localStorage.getItem(BACKGROUND_KEY)).toBe(BACKGROUND_CHOICES.at(-1).id);
    key('ArrowRight');
    expect(shown()).toBe('picture-01');
    // Held with a modifier (the browser's back and forward), or typed into a field: no change
    key('ArrowRight', document.body, { altKey: true });
    const field = document.body.appendChild(document.createElement('input'));
    key('ArrowRight', field);
    field.remove();
    expect(shown()).toBe('picture-01');
    // A destination's photo is open: the keys are the dialog's
    fireEvent.click(document.querySelector('[data-destination="392"]'));
    key('ArrowRight');
    expect(shown()).toBe('picture-01');
  });

  it('ignore a saved choice that’s no longer one, the desk’s own too', () => {
    for (const gone of ['picture-99', 'original']) {
      localStorage.setItem(BACKGROUND_KEY, gone);
      const { unmount } = open();
      expect(shown()).toBe('picture-01');
      unmount();
    }
  });
});
