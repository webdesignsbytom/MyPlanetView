import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import ShareLoading from '@/components/sharing/ShareLoading';
import { remember } from '@/utils/data/panelCache';
import { sharingKey } from '@/utils/sharing/sharingCache';

afterEach(cleanup);

// 17 Dec 2026, the user's wish: "the loading cotnainer for the share modal should be the same
// shape and size as the open modal"
describe('ShareLoading', () => {
  const shell = () => document.querySelector('[role="dialog"]');
  const unseen = () => document.querySelector('[data-share-unseen]');
  const rowIds = () => [...unseen().querySelectorAll('[data-share-row]')].map((el) => el.getAttribute('data-share-row'));

  it('is the dialog’s own frame: its title, close stamp and width, the loading stamp over its body', () => {
    render(<ShareLoading id='m1' name='Maya’s world' role='OWNER' resource='maps' picture onClose={() => {}} />);
    expect(screen.getByRole('dialog', { name: 'Share Maya’s world' })).toBeTruthy();
    expect(shell().className).toContain('max-w-2xl');
    expect(screen.getByRole('button', { name: 'Close' })).toBeTruthy();
    const loader = document.querySelector('[data-share-loading]');
    expect(shell().querySelector('[data-modal-body]').contains(loader)).toBe(true);
    expect(loader.querySelector('[role="status"][data-shape="fill"]').textContent).toContain('Opening sharing…');
    expect(loader.querySelector('[data-busy-ring]')).toBeTruthy();
    // The body one row as tall as its contents, less where the screen is shorter, never scrolling
    expect(shell().querySelector('[data-modal-body]').className).toContain('grid-rows-[minmax(0,max-content)]');
  });

  // Since 21 Dec 2026 the boarding pass (the user's pick from the design lab): its facts and every
  // row's line laid out too, each one line whatever it will say
  it('lays the dialog’s contents out unseen underneath, so it’s as tall', () => {
    render(<ShareLoading id='m1' name='Maya’s world' role='OWNER' resource='maps' picture onClose={() => {}} />);
    expect(unseen().getAttribute('aria-hidden')).toBe('true');
    expect(unseen().hasAttribute('inert')).toBe(true);
    expect(unseen().className).toContain('invisible');
    expect(unseen().querySelector('[data-share-pass]')).toBeTruthy();
    expect([...unseen().querySelectorAll('[data-share-fact]')].map((f) => f.getAttribute('data-share-fact'))).toEqual(['role', 'people', 'places']);
    // The picture's room alone, never the drawing
    expect(unseen().querySelector('[data-share-picture]')).toBeNull();
    expect(unseen().querySelector('.aspect-\\[50\\/21\\]')).toBeTruthy();
    expect(unseen().querySelector('[data-share-link-feature]')).toBeTruthy();
    expect(rowIds()).toEqual(['invite', 'access', 'embed', 'slideshows']);
    expect([...unseen().querySelectorAll('[data-share-row-summary]')].every((line) => line.textContent)).toBe(true);
    // Restricted to start with, as a new map: the website's code waits for the link
    expect(unseen().querySelector('[data-share-row="embed"] [data-share-row-summary]').textContent).toBe('Needs “Anyone with the link” above');
  });

  // A map's editors manage its sharing, and its trips', since 2 Jan 2027 (a trip's reply says:
  // `manages`); someone on a trip alone, or a viewer, doesn't
  it('has the rows the person will have: a trip’s owner two, a map’s editor all four, a viewer none', () => {
    for (const [resource, role, manages, rows] of [
      ['trips', 'OWNER', null, ['invite', 'access']],
      ['maps', 'CO_OWNER', null, ['invite', 'access', 'embed', 'slideshows']],
      ['maps', 'EDITOR', null, ['invite', 'access', 'embed', 'slideshows']],
      ['maps', 'VIEWER', null, []],
      ['trips', 'EDITOR', null, []],
      ['trips', 'EDITOR', true, ['invite', 'access']],
      ['trips', 'EDITOR', false, []],
    ]) {
      render(<ShareLoading id='x' name='X' role={role} manages={manages} resource={resource} onClose={() => {}} />);
      expect(rowIds()).toEqual(rows);
      // A member's note in the link's place
      expect(Boolean(unseen().querySelector('[data-share-link-feature]'))).toBe(rows.includes('access'));
      cleanup();
    }
  });

  it('tells someone who can’t manage it who can, as the dialog does', () => {
    render(<ShareLoading id='m1' name='X' role='VIEWER' resource='maps' onClose={() => {}} />);
    expect(unseen().textContent).toContain('You’re a viewer on this map. Only its owner, co-owners and editors can change who has access.');
    cleanup();
    render(<ShareLoading id='t1' name='X' role='EDITOR' manages={false} resource='trips' onClose={() => {}} />);
    expect(unseen().textContent).toContain('You’re an editor on this trip. Only the people who own or edit its map can change who has access.');
  });

  // 1 Jan 2027, the browser test run's finding 39: as tall as the dialog will be, whose leaving
  // is only for someone on the trip itself
  it('lays out leaving as the dialog will: the button on the trip, the map’s line through it, else nothing', () => {
    render(<ShareLoading id='t1' name='X' role='VIEWER' resource='trips' onClose={() => {}} />);
    expect(unseen().textContent).toContain('Remove me from this trip');
    cleanup();

    render(<ShareLoading id='t1' name='X' role='VIEWER' resource='trips' canLeave={false} throughMap='Riley’s travels' onClose={() => {}} />);
    expect(unseen().textContent).not.toContain('Remove me from this trip');
    expect(unseen().querySelector('[data-share-through-map]').textContent).toContain('“Riley’s travels”');
    cleanup();

    render(<ShareLoading id='t1' name='X' role='VIEWER' resource='trips' canLeave={false} onClose={() => {}} />);
    expect(unseen().textContent).not.toContain('Remove me from this trip');
    expect(unseen().querySelector('[data-share-through-map]')).toBeNull();
  });

  it('takes the link setting kept from an earlier opening this visit', () => {
    remember(sharingKey('maps', 'm9'), { linkAccess: 'ANYONE_WITH_LINK' });
    render(<ShareLoading id='m9' name='X' role='OWNER' resource='maps' onClose={() => {}} />);
    expect(unseen().querySelector('[data-share-row="embed"] [data-share-row-summary]').textContent).toBe('Your map on a blog or website, kept up to date');
  });

  it('closes with its close stamp, Escape or a press on the dimmed page', () => {
    const onClose = vi.fn();
    render(<ShareLoading name='X' role='OWNER' onClose={onClose} />);
    fireEvent.click(screen.getByRole('button', { name: 'Close' }));
    fireEvent.keyDown(document, { key: 'Escape' });
    fireEvent.mouseDown(shell().parentElement);
    expect(onClose).toHaveBeenCalledTimes(3);
  });
});
