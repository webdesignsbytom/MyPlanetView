// A scrapbook page as a little card (components/scrapbook/ScrapbookCard.jsx; 24 Dec 2026, the
// user's wish: "little cards load first with a preview of each page").
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import ScrapbookCard from '@/components/scrapbook/ScrapbookCard';

const EIFFEL = { id: 'lm-eiffel', name: 'Eiffel Tower', slug: 'eiffel-tower', wikidataId: 'Q243', countryCode: 'FR', isUnesco: false };
const sight = (extra = {}) => ({ landmarkId: 'lm-eiffel', name: 'Eiffel Tower', countryCode: 'FR', stampedOn: '2019-04-12', photoCount: 7, moments: [], ...extra });

describe('ScrapbookCard', () => {
  it('is a button with the model, the name, where and when it was first seen and its photos', () => {
    const { container } = render(<ScrapbookCard sight={sight()} landmark={EIFFEL} onOpen={() => {}} />);
    const card = container.querySelector('[data-scrapbook-card="lm-eiffel"]');
    expect(card.tagName).toBe('BUTTON');
    expect(card.querySelector('img.scrap-model').getAttribute('src')).toBeTruthy();
    expect(card.querySelector('.scrap-card-name').textContent).toBe('Eiffel Tower');
    expect(card.querySelector('.scrap-card-meta').textContent).toBe('France · 12 Apr 2019');
    expect(card.querySelector('.scrap-card-photos').textContent).toBe('7 photos');
    // A little askew
    expect(card.style.getPropertyValue('--turn')).toMatch(/deg$/);
  });

  it('says one photo, or "Been here" with none', () => {
    const one = render(<ScrapbookCard sight={sight({ photoCount: 1 })} landmark={EIFFEL} onOpen={() => {}} />);
    expect(one.container.querySelector('.scrap-card-photos').textContent).toBe('1 photo');
    const none = render(<ScrapbookCard sight={sight({ photoCount: 0 })} landmark={EIFFEL} onOpen={() => {}} />);
    expect(none.container.querySelector('.scrap-card-photos').textContent).toBe('Been here');
  });

  it('has a landmark icon in the model’s place while it has none, or the landmarks are loading', () => {
    const { container } = render(<ScrapbookCard sight={sight()} landmark={null} onOpen={() => {}} />);
    expect(container.querySelector('img')).toBeNull();
    expect(container.querySelector('.scrap-card-icon')).toBeTruthy();
  });

  it('opens its page', () => {
    const onOpen = vi.fn();
    const { container } = render(<ScrapbookCard sight={sight()} landmark={EIFFEL} onOpen={onOpen} />);
    fireEvent.click(container.querySelector('button'));
    expect(onOpen).toHaveBeenCalledWith('lm-eiffel');
  });
});
