// The scrapbook page's grey grid of landmarks still to see (src/components/scrapbook/ScrapbookGrid.jsx;
// 15 Dec 2026): a tile each, cut from a few shared sheets fetched only as the grid is scrolled to.
import React from 'react';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import ScrapbookGrid from '@/components/scrapbook/ScrapbookGrid';
import { SCRAPBOOK_SPOTS } from '@/utils/scrapbook/scrapbookSheets';
import { install, observed, reach, uninstall } from './observer';

// Two landmarks with a model on different sheets, and one with none
const spots = Object.entries(SCRAPBOOK_SPOTS);
const [firstId, [firstModel, firstSheet]] = spots[0];
const [otherId, [, otherSheet]] = spots.find(([, [, sheet]]) => sheet !== firstSheet);
const LANDMARKS = [
  { id: 'lm-1', name: 'First landmark', wikidataId: firstId },
  { id: 'lm-2', name: 'Second landmark', wikidataId: otherId },
  { id: 'lm-3', name: 'A landmark with no model yet', wikidataId: 'Q0' },
];

const tile = (id) => document.querySelector(`[data-sight-tile="${id}"]`);
const picture = (id) => tile(id).querySelector('.scrap-tile-picture');

describe('ScrapbookGrid', () => {
  beforeEach(install);
  afterEach(uninstall);

  it('is a list of the landmarks’ names, a tile each, the pictures decorative', () => {
    render(<ScrapbookGrid landmarks={LANDMARKS} />);
    const list = document.querySelector('ul[data-sight-grid]');
    expect([...list.querySelectorAll('li')].map((li) => li.textContent.replace('?', ''))).toEqual(LANDMARKS.map((l) => l.name));
    expect(picture('lm-1').getAttribute('aria-hidden')).toBe('true');
    expect(firstModel).toBeTruthy();
  });

  it('fetches no sheet until a tile nears the screen, then only that tile’s sheet', () => {
    render(<ScrapbookGrid landmarks={LANDMARKS} />);
    expect(document.querySelectorAll('[data-ready]')).toHaveLength(0);
    // Only the tiles with a model are watched
    expect(observed()).toEqual([tile('lm-1'), tile('lm-2')]);
    expect(tile('lm-1').getAttribute('data-sheet')).toBe(String(firstSheet));

    reach(tile('lm-1'));
    expect(tile('lm-1').getAttribute('data-ready')).toBe('true');
    expect(picture('lm-1').hasAttribute('data-ready')).toBe(true);
    expect(tile('lm-2').getAttribute('data-ready')).toBeNull();
    expect(picture('lm-1').style.getPropertyValue('--sheet-avif')).toMatch(new RegExp(`scrapbook-${firstSheet + 1}\\.avif`));
    expect(picture('lm-1').style.getPropertyValue('--sheet-webp')).toMatch(new RegExp(`scrapbook-${firstSheet + 1}\\.webp`));

    reach(tile('lm-2'));
    expect(tile('lm-2').getAttribute('data-ready')).toBe('true');
    expect(picture('lm-2').style.getPropertyValue('--sheet-avif')).toMatch(new RegExp(`scrapbook-${otherSheet + 1}\\.avif`));
  });

  it('shows each tile its own spot on its sheet, at three quarters of the sheet’s size', () => {
    render(<ScrapbookGrid landmarks={LANDMARKS} />);
    reach(tile('lm-1'));
    const [, , column, row] = SCRAPBOOK_SPOTS[firstId];
    expect(picture('lm-1').style.getPropertyValue('--sheet-at')).toBe(`${-column * 120 * 0.75}px ${-row * 96 * 0.75}px`);
  });

  it('gives a landmark with no model an empty slot, never a sheet', () => {
    render(<ScrapbookGrid landmarks={LANDMARKS} />);
    expect(tile('lm-3').hasAttribute('data-sheet')).toBe(false);
    expect(picture('lm-3').querySelector('.scrap-tile-empty').textContent).toBe('?');
    expect(picture('lm-3').style.getPropertyValue('--sheet-avif')).toBe('');
  });

  it('stops watching a tile that leaves the grid', () => {
    const { rerender } = render(<ScrapbookGrid landmarks={LANDMARKS} />);
    rerender(<ScrapbookGrid landmarks={LANDMARKS.slice(1)} />);
    expect(observed()).toEqual([tile('lm-2')]);
  });

  it('shows every sheet at once where the browser can’t tell what’s near', () => {
    uninstall();
    render(<ScrapbookGrid landmarks={LANDMARKS} />);
    expect(tile('lm-1').getAttribute('data-ready')).toBe('true');
    expect(tile('lm-2').getAttribute('data-ready')).toBe('true');
  });
});
