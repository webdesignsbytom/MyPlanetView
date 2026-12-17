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

  it('lays the dialog’s contents out unseen underneath, with the real name, so it’s as tall', () => {
    render(<ShareLoading id='m1' name='Maya’s world' role='OWNER' resource='maps' picture onClose={() => {}} />);
    expect(unseen().getAttribute('aria-hidden')).toBe('true');
    expect(unseen().hasAttribute('inert')).toBe(true);
    expect(unseen().className).toContain('invisible');
    expect(unseen().querySelector('[data-share-name]').textContent).toBe('Maya’s world');
    // The picture's room alone, never the drawing
    expect(unseen().querySelector('[data-share-picture]')).toBeNull();
    expect(unseen().querySelector('.aspect-\\[50\\/21\\]')).toBeTruthy();
    expect(unseen().querySelector('[data-share-link-feature]')).toBeTruthy();
    expect(rowIds()).toEqual(['invite', 'access', 'embed', 'slideshows']);
    // Restricted to start with, as a new map
    expect(unseen().querySelector('[data-share-row="access"] [data-share-row-summary]').textContent).toBe('Owner · Restricted');
  });

  it('has the rows the person will have: a trip’s owner two, a map’s editor one, a viewer none', () => {
    for (const [resource, role, rows] of [
      ['trips', 'OWNER', ['invite', 'access']],
      ['maps', 'CO_OWNER', ['invite', 'access', 'embed', 'slideshows']],
      ['maps', 'EDITOR', ['slideshows']],
      ['maps', 'VIEWER', []],
      ['trips', 'EDITOR', []],
    ]) {
      render(<ShareLoading id='x' name='X' role={role} resource={resource} onClose={() => {}} />);
      expect(rowIds()).toEqual(rows);
      // A member's note in the link's place
      expect(Boolean(unseen().querySelector('[data-share-link-feature]'))).toBe(role === 'OWNER' || role === 'CO_OWNER');
      cleanup();
    }
  });

  it('takes the link setting kept from an earlier opening this visit', () => {
    remember(sharingKey('maps', 'm9'), { linkAccess: 'ANYONE_WITH_LINK' });
    render(<ShareLoading id='m9' name='X' role='OWNER' resource='maps' onClose={() => {}} />);
    expect(unseen().querySelector('[data-share-row="access"] [data-share-row-summary]').textContent).toBe('Owner · Anyone with the link');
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
