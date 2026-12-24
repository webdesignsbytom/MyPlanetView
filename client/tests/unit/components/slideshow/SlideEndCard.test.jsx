import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import SlideEndCard from '@/components/slideshow/SlideEndCard';
import { LANDMARK_ICON_FILES } from '@/utils/map/landmarkIconFiles';

// A slideshow's end card (19 Dec 2026, the user's design): the show's first photo on an old print,
// a plane's postmark and its landmark's, then Play again and Shuffle and play
const COLOSSEUM = {
  id: 'p1',
  displayUrl: '/display.jpg',
  thumbUrl: '/thumb.jpg',
  landmarks: [
    { id: 'l0', name: 'Trevi Fountain', confirmed: false },
    { id: 'l1', name: 'Colosseum', confirmed: true },
  ],
};

const renderCard = (props = {}) => {
  const handlers = { onPlayAgain: vi.fn(), onShuffleAndPlay: vi.fn() };
  render(<SlideEndCard photo={COLOSSEUM} {...handlers} {...props} />);
  return handlers;
};

describe('SlideEndCard', () => {
  // 19 Dec 2026, the user's wish: the contact page's passport office stamp fills the room above
  // the photo, in rows of its own, so the photo stays where it was
  it('has the passport office’s stamp above the photo, in the room kept for it', () => {
    renderCard();
    const card = document.querySelector('[data-slide-end]');
    expect(card.className).toContain('grid-rows-[minmax(0,1fr)_4rem_auto_minmax(0,1fr)]');
    const stamp = card.querySelector('[data-end-office-stamp]');
    expect(stamp.querySelector('[data-passport-office-stamp]').getAttribute('aria-hidden')).toBe('true');
    expect(stamp.textContent).toContain('PASSPORT OFFICE');
    // Before the print, the buttons after it
    expect(stamp.compareDocumentPosition(card.querySelector('[data-end-print]')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  it('puts the photo on an old print, hidden from screen readers, under its two postmarks', () => {
    renderCard();
    const print = document.querySelector('[data-end-print]');
    expect(print.getAttribute('data-end-print')).toBe('p1');
    expect(print.getAttribute('aria-hidden')).toBe('true');
    expect(print.querySelector('.deckle-print.deckle-print-aged img').getAttribute('src')).toBe('/display.jpg');
    expect(print.querySelector('[data-end-postmark="plane"]')).toBeTruthy();
    // Their outer rings stay thin: only the pages' postmarks got the thicker one (24 Dec 2026)
    for (const ring of print.querySelectorAll('[data-end-postmark] [data-postmark-ring="outer"]')) expect(ring.getAttribute('stroke-width')).toBe('5');
    // The first confirmed landmark's kind, its picture as a mask in the ink
    const place = print.querySelector('[data-end-postmark="landmark"]');
    expect(place.getAttribute('data-landmark-kind')).toBe('ancient-ruins');
    const mask = place.querySelector('mask');
    expect(mask.querySelector('image').getAttribute('href')).toBe(LANDMARK_ICON_FILES['ancient-ruins']);
    expect(place.querySelector('rect').getAttribute('mask')).toBe(`url(#${mask.id})`);
    // The two postmarks' ids are their own
    expect(new Set([...document.querySelectorAll('[id]')].map((el) => el.id)).size).toBe(document.querySelectorAll('[id]').length);
  });

  it('takes a video’s still (no display copy: its thumbnail), and mountains with no landmark', () => {
    renderCard({ photo: { id: 'v1', thumbUrl: '/still.jpg', landmarks: [] } });
    expect(document.querySelector('[data-end-print] img').getAttribute('src')).toBe('/still.jpg');
    const place = document.querySelector('[data-end-postmark="landmark"]');
    expect(place.getAttribute('data-landmark-kind')).toBe('none');
    expect(place.querySelector('mask')).toBeNull();
  });

  it('draws a classical building for a landmark of a kind with no picture yet', () => {
    renderCard({ photo: { id: 'p2', displayUrl: '/x.jpg', landmarks: [{ id: 'l', name: 'Somewhere unheard of', confirmed: true }] } });
    const place = document.querySelector('[data-end-postmark="landmark"]');
    expect(place.getAttribute('data-landmark-kind')).toBe('landmark');
    expect(place.querySelector('mask')).toBeNull();
    expect(place.querySelector('svg')).toBeTruthy();
  });

  it('has no print without a photo; its buttons play again, and what the show adds goes under them', () => {
    const { onPlayAgain, onShuffleAndPlay } = renderCard({ photo: null, children: <p>Made with My Planet View</p> });
    expect(document.querySelector('[data-end-print]')).toBeNull();
    fireEvent.click(screen.getByText('Play again'));
    fireEvent.click(screen.getByText('Shuffle and play'));
    expect(onPlayAgain).toHaveBeenCalledTimes(1);
    expect(onShuffleAndPlay).toHaveBeenCalledTimes(1);
    expect(screen.getByText('Made with My Planet View')).toBeTruthy();
    expect(screen.queryByText('The end')).toBeNull();
    // No Share unless the show can be shared
    expect(screen.queryByLabelText('Share this slideshow')).toBeNull();
  });

  // 19 Dec 2026, the user's wish: a Share button on the end card, beside the other two from sm and
  // on a row of its own under them on a phone, the print leaving room for that row
  it('has Share after Play again and Shuffle and play when the show can be shared', () => {
    const onShare = vi.fn();
    renderCard({ onShare });
    const share = screen.getByLabelText('Share this slideshow');
    expect(share.textContent).toBe('Share');
    const row = document.querySelector('[data-end-buttons]');
    expect([...row.querySelectorAll('button')].map((b) => b.textContent)).toEqual(['Play again', 'Shuffle and play', 'Share']);
    expect(row.className).toContain('grid-cols-[auto_auto]');
    expect(row.className).toContain('sm:grid-cols-[auto_auto_auto]');
    expect(share.className).toContain('col-span-2');
    expect(share.className).toContain('sm:col-span-1');
    expect(document.querySelector('[data-end-print]').className).toContain('100svh_-_32rem');
    fireEvent.click(share);
    expect(onShare).toHaveBeenCalledTimes(1);
  });
});
