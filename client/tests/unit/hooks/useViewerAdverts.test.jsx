// useViewerAdverts: our advert between a viewer's photos, at its gallery's spots (docs/adverts/PLACEMENTS.md)
import React, { useState } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render } from '@testing-library/react';
import useViewerAdverts from '@/hooks/useViewerAdverts';

const photos = Array.from({ length: 7 }, (_, i) => ({ id: `p${i + 1}`, countryCode: i < 3 ? 'FR' : 'IT' }));

// A viewer with Previous and Next, saying what's on show
function Viewer({ adverts, start = 0, onMoved = () => {} }) {
  const [index, setIndex] = useState(start);
  const onIndex = (i) => {
    if (i < 0 || i >= photos.length) return;
    onMoved(i);
    setIndex(i);
  };
  const { advert, step } = useViewerAdverts({ adverts, photos, index, onIndex });
  return (
    <div>
      <p data-on-show=''>{advert ? `advert:${advert.house}` : photos[index].id}</p>
      <button type='button' onClick={() => step(-1)}>
        Previous
      </button>
      <button type='button' onClick={() => step(1)}>
        Next
      </button>
      <button type='button' onClick={() => onIndex(5)}>
        Jump
      </button>
    </div>
  );
}

const onShow = () => document.querySelector('[data-on-show]').textContent;
const press = (name) => act(() => fireEvent.click(document.evaluate(`//button[text()='${name}']`, document).iterateNext()));

describe('useViewerAdverts', () => {
  it('shows our advert after every `every` photos, Next and Previous going past it', () => {
    const cardAt = vi.fn((slot) => ({ house: slot ? 'gift' : 'business' }));
    render(<Viewer adverts={{ every: 3, cardAt }} />);
    const seen = [onShow()];
    for (let i = 0; i < 8; i++) {
      press('Next');
      seen.push(onShow());
    }
    expect(seen).toEqual(['p1', 'p2', 'p3', 'advert:business', 'p4', 'p5', 'p6', 'advert:gift', 'p7']);
    // Each slot's card, given the photos round it, as the gallery asks
    expect(cardAt.mock.calls[0][0]).toBe(0);
    expect(cardAt.mock.calls.some(([slot]) => slot === 1)).toBe(true);
    const back = [];
    for (let i = 0; i < 4; i++) {
      press('Previous');
      back.push(onShow());
    }
    expect(back).toEqual(['advert:gift', 'p6', 'p5', 'p4']);
    press('Previous');
    expect(onShow()).toBe('advert:business');
    press('Previous');
    expect(onShow()).toBe('p3');
  });

  it('never puts one after the last photo', () => {
    render(<Viewer adverts={{ every: 7, cardAt: () => ({ house: 'gift' }) }} start={5} />);
    press('Next');
    expect(onShow()).toBe('p7');
    press('Next');
    expect(onShow()).toBe('p7');
  });

  it('passes a slot a travel offer fills (ours only)', () => {
    render(<Viewer adverts={{ every: 2, cardAt: () => ({ offer: { id: 'o1' }, href: '/go/o1' }) }} />);
    press('Next');
    press('Next');
    expect(onShow()).toBe('p3');
  });

  it('shows none without the gallery’s adverts (someone paying)', () => {
    render(<Viewer adverts={null} />);
    for (let i = 0; i < 3; i++) press('Next');
    expect(onShow()).toBe('p4');
  });

  it('lets the advert go when the photo changes some other way', () => {
    render(<Viewer adverts={{ every: 1, cardAt: () => ({ house: 'gift' }) }} />);
    press('Next');
    expect(onShow()).toBe('advert:gift');
    press('Jump');
    expect(onShow()).toBe('p6');
  });
});
