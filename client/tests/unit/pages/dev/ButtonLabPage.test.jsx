import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, waitFor, within } from '@testing-library/react';
import ButtonLabPage from '@/pages/dev/ButtonLabPage';
import { DEV_BUTTON_LAB_PAGE_URL } from '@/utils/constants/routes';
import { ACTION_DESIGNS, ALBUM_DESIGNS, SAMPLE_ACTIONS, SAMPLE_ALBUMS } from '@/utils/buttonLab/buttonOptions';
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
});
