// A travel offer card counts as seen once it's been half on screen for a second, once each time
// it's drawn (hooks/useOfferSeen.js); an admin's preview, with no link, never counts
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, render } from '@testing-library/react';

vi.mock('@/utils/offers/offerSeen', async (importOriginal) => ({ ...(await importOriginal()), noteOfferSeen: vi.fn() }));

const { noteOfferSeen } = await import('@/utils/offers/offerSeen');
const { default: OfferTile } = await import('@/components/offers/OfferTile');
const { default: OfferBrochure } = await import('@/components/offers/OfferBrochure');

const OFFER = { id: 'o1', title: 'Paris hotels', partner: 'Example Stays', kind: 'HOTEL', blurb: 'Rooms.', imageKey: null };

// jsdom has no IntersectionObserver: this one is told how much of a card shows
const observers = new Set();
class FakeObserver {
  constructor(callback) {
    this.callback = callback;
    this.elements = new Set();
    observers.add(this);
  }
  observe(element) {
    this.elements.add(element);
  }
  disconnect() {
    this.elements.clear();
    observers.delete(this);
  }
}
const show = (element, ratio) =>
  act(() => {
    for (const observer of [...observers]) {
      if (observer.elements.has(element)) observer.callback([{ target: element, isIntersecting: ratio > 0, intersectionRatio: ratio }]);
    }
  });

beforeEach(() => {
  vi.useFakeTimers();
  observers.clear();
  globalThis.IntersectionObserver = FakeObserver;
  noteOfferSeen.mockClear();
});
afterEach(() => {
  delete globalThis.IntersectionObserver;
  vi.useRealTimers();
});

describe('useOfferSeen on the cards', () => {
  it('counts a gallery card half on screen for a second, once', () => {
    const { container } = render(<OfferTile offer={OFFER} href='https://api.example/go/o1' placement='GALLERY' />);
    const card = container.querySelector('a');
    show(card, 0.6);
    act(() => vi.advanceTimersByTime(999));
    expect(noteOfferSeen).not.toHaveBeenCalled();
    act(() => vi.advanceTimersByTime(1));
    expect(noteOfferSeen).toHaveBeenCalledWith('o1', 'GALLERY');
    show(card, 0);
    show(card, 1);
    act(() => vi.advanceTimersByTime(2000));
    expect(noteOfferSeen).toHaveBeenCalledTimes(1);
  });

  it('doesn’t count a card scrolled past, or barely on screen', () => {
    const { container } = render(<OfferBrochure offer={OFFER} href='https://api.example/go/o1' placement='TRAVEL_DESK' />);
    const card = container.querySelector('a');
    show(card, 0.8);
    act(() => vi.advanceTimersByTime(500));
    show(card, 0);
    act(() => vi.advanceTimersByTime(2000));
    show(card, 0.3);
    act(() => vi.advanceTimersByTime(2000));
    expect(noteOfferSeen).not.toHaveBeenCalled();
  });

  it('doesn’t count while the page is hidden', () => {
    const { container } = render(<OfferBrochure offer={OFFER} href='https://api.example/go/o1' placement='PRINT' />);
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
    show(container.querySelector('a'), 1);
    act(() => vi.advanceTimersByTime(5000));
    expect(noteOfferSeen).not.toHaveBeenCalled();
    delete document.visibilityState;
    act(() => document.dispatchEvent(new Event('visibilitychange')));
    act(() => vi.advanceTimersByTime(1000));
    expect(noteOfferSeen).toHaveBeenCalledWith('o1', 'PRINT');
  });

  it('never watches a preview with no link, nor a card with no place', () => {
    render(<OfferTile offer={OFFER} placement='GALLERY' />);
    render(<OfferBrochure offer={OFFER} href='https://api.example/go/o1' />);
    expect(observers.size).toBe(0);
  });

  it('stops watching once the card is gone', () => {
    const { container, unmount } = render(<OfferTile offer={OFFER} href='https://api.example/go/o1' placement='GALLERY' />);
    show(container.querySelector('a'), 1);
    unmount();
    act(() => vi.advanceTimersByTime(2000));
    expect(noteOfferSeen).not.toHaveBeenCalled();
    expect(observers.size).toBe(0);
  });
});
