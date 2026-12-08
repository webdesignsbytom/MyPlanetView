import React from 'react';
import { describe, expect, it } from 'vitest';
import { act, fireEvent, screen } from '@testing-library/react';
import MapCantOpen from '@/components/map/MapCantOpen';
import { MAP_ERROR_REASON_KEYS } from '@/utils/map/mapErrorReason';
import { elsewhere, headings, onlyMain, renderPage, signedIn } from '../../pages/renderPage';

// The map page when its map can't be opened: a look for each reason (9 Dec 2026, the user's
// wish: "try a different style on each"), else the plain card
const open = (props, auth) =>
  renderPage(<MapCantOpen {...props} />, { path: '/maps/:mapId', at: '/maps/map-7?from=list', ...(auth ? { auth } : {}) });
const look = () => document.querySelector('[data-cant-open]');
const link = (name) => screen.queryByRole('link', { name });

describe('MapCantOpen: every look', () => {
  it.each(MAP_ERROR_REASON_KEYS)('%s is the page’s one main, on the site’s navy, with one h1', (reason) => {
    open({ reason, message: 'Why.', ownMapLink: true });
    const { count, id, main } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.className).toContain('bg-atlas-night');
    expect(headings()).toHaveLength(1);
    expect(look().getAttribute('data-cant-open')).toBe(reason);
  });
});

describe('MapCantOpen: the session ended', () => {
  it('is a boarding pass stamped “Expired”, saying what happened', () => {
    open({ reason: 'session', message: 'No valid session found.', ownMapLink: true });
    expect(headings()).toEqual(['Pass expired']);
    expect(look().querySelector('[data-boarding-pass]')).not.toBeNull();
    expect(screen.getByText('You were signed out while this page was open.')).toBeTruthy();
    // The stamp is decoration: the words say it
    const stamp = look().querySelector('[data-expired-stamp]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.textContent).toBe('Expired');
    // Not the server's own words, and no way to your own map, which would fail the same way
    expect(screen.queryByText('No valid session found.')).toBeNull();
    expect(link('Go to your own map')).toBeNull();
  });

  // The page still thinks it's signed in, and the sign-in page sends a signed-in visitor straight
  // back: so it asks the server first, whose 401 signs the page out, then opens the sign-in page
  it('signs in again: asks the server first, then the sign-in page, coming back to this map afterwards', async () => {
    let answer;
    const auth = signedIn();
    auth.refresh.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    open({ reason: 'session', message: 'No valid session found.' }, auth);
    const button = screen.getByRole('button', { name: 'Sign in again' });
    expect(button.getAttribute('type')).toBe('button');
    fireEvent.click(button);
    expect(auth.refresh).toHaveBeenCalledWith({ silent: true });
    // Pressed once: it waits for the answer
    expect(button.disabled).toBe(true);
    expect(elsewhere()).toBeNull();
    await act(async () => answer({ ok: false, error: 'Not signed in.' }));
    expect(elsewhere().getAttribute('data-elsewhere')).toBe('/login');
    expect(elsewhere().getAttribute('data-from')).toBe('/maps/map-7?from=list');
  });

  it('leaves the move to the sign-in guard when it got there first', async () => {
    let answer;
    const auth = signedIn();
    auth.refresh.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    const page = open({ reason: 'session', message: 'No valid session found.' }, auth);
    fireEvent.click(screen.getByRole('button', { name: 'Sign in again' }));
    // The guard moved the page on (AuthenticateUser): the screen is gone before the answer
    page.unmount();
    await act(async () => answer({ ok: false, error: 'Not signed in.' }));
    expect(document.querySelector('[data-elsewhere]')).toBeNull();
  });
});

describe('MapCantOpen: a map not found or not shared', () => {
  it('is a luggage tag, its destination stamped “Unclaimed”, with the server’s words', () => {
    open({ reason: 'notFound', message: 'That map doesn’t exist, or it hasn’t been shared with you.', ownMapLink: true });
    expect(headings()).toEqual(['Lost luggage']);
    expect(look().querySelector('[data-luggage-tag]').className).toContain('atlas-card');
    // Its end: an eyelet in the middle, decoration, and no string (the user: "it looks great
    // without the string")
    const end = look().querySelector('[data-tag-end]');
    expect(end.getAttribute('aria-hidden')).toBe('true');
    expect(end.className).toContain('place-items-center');
    expect(end.children).toHaveLength(1);
    expect(look().querySelector('[data-tag-cord]')).toBeNull();
    expect(look().querySelector('[data-cant-open-message]').textContent).toBe('That map doesn’t exist, or it hasn’t been shared with you.');
    expect(screen.getByText('It may have been deleted, or the link is an old one.')).toBeTruthy();
    // The stamp and the tag's print are decoration: the words say it
    const stamp = look().querySelector('[data-unclaimed-stamp]');
    expect(stamp.textContent).toBe('Unclaimed');
    expect(stamp.className).toContain('motion-safe:animate-stamp-slam');
    expect(stamp.closest('[aria-hidden="true"]')).not.toBeNull();
    expect(screen.getByText('???').closest('[aria-hidden="true"]')).not.toBeNull();
    expect(link('Go to your own map').getAttribute('href')).toBe('/map');
  });

  it('says it in its own words without the server’s, and offers the home page on your own map’s address', () => {
    open({ reason: 'notFound', message: null });
    expect(look().querySelector('[data-cant-open-message]').textContent).toBe('That map doesn’t exist, or it hasn’t been shared with you.');
    expect(link('Go to your own map')).toBeNull();
    expect(link('Back to the home page').getAttribute('href')).toBe('/');
  });
});

describe('MapCantOpen: no answer from the server', () => {
  it('is a departures board with your map’s flight delayed and Try again', () => {
    open({ reason: 'offline', message: 'No response from the server. Please try again.', ownMapLink: true });
    expect(headings()).toEqual(['Flight delayed']);
    expect(screen.getByText('We couldn’t reach the server.')).toBeTruthy();
    expect(screen.getByText('Check your connection, then try again.')).toBeTruthy();
    const board = look().querySelector('[data-departures-board]');
    expect(board.getAttribute('aria-hidden')).toBe('true');
    // Your row says DELAYED, a tile a letter, flapping over one after another
    const yours = board.querySelector('[data-board-row="yours"]');
    expect(yours.textContent.replace(/\s/g, ' ')).toContain('YOUR MAP');
    const flaps = [...yours.querySelectorAll('.motion-safe\\:animate-flap-in')];
    expect(flaps.map((tile) => tile.textContent).join('').trim()).toBe('DELAYED');
    const delays = flaps.map((tile) => parseInt(tile.style.getPropertyValue('--flap-delay'), 10));
    expect(delays).toEqual([...delays].sort((a, b) => a - b));
    // The board as wide as its header and rows, so its padding is the same on every side, and the
    // card as wide as the board (the user's reports: lopsided, then too wide)
    expect(board.className).toContain('w-fit');
    expect(look().className).toContain('w-fit');
    const rows = board.querySelector('[data-board-rows]');
    expect(rows.parentElement).toBe(board);
    expect(rows.querySelectorAll('[data-board-row]')).toHaveLength(3);
    // No plane circling a pin over the heading (the user's wish)
    expect(look().querySelector('[data-holding-plane]')).toBeNull();
    expect(screen.getByRole('button', { name: 'Try again' }).getAttribute('type')).toBe('button');
    expect(link('Go to your own map').getAttribute('href')).toBe('/map');
  });

  it('has no way to your own map on your own map’s address', () => {
    open({ reason: 'offline', message: 'No response from the server. Please try again.' });
    expect(screen.getByRole('button', { name: 'Try again' })).toBeTruthy();
    expect(link('Go to your own map')).toBeNull();
  });
});

describe('MapCantOpen: anything else', () => {
  it('is the plain card with the server’s words', () => {
    open({ reason: null, message: 'An unexpected server error occurred.', ownMapLink: true });
    expect(headings()).toEqual(['This map can’t be opened']);
    expect(look()).toBeNull();
    expect(screen.getByText('An unexpected server error occurred.')).toBeTruthy();
    expect(link('Go to your own map').getAttribute('href')).toBe('/map');
  });

  it('takes a reason it doesn’t know as anything else', () => {
    open({ reason: 'teapot', message: 'Short and stout.' });
    expect(headings()).toEqual(['This map can’t be opened']);
    expect(link('Back to the home page').getAttribute('href')).toBe('/');
  });
});
