// Picking the map's scrapbook (src/components/scrapbook/ScrapbookBookPicker.jsx; 24 Dec 2026, the
// user's wish: "a component that lets them pick a style of scrap book they want. showing them some
// hard coded examples of filled out pages").
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import ScrapbookBookPicker from '@/components/scrapbook/ScrapbookBookPicker';
import { getPhotoPage } from '@/api/travelApi';
import useLandmarks from '@/hooks/useLandmarks';
import { install, reach, uninstall } from './observer';

vi.mock('@/api/travelApi', () => ({ getPhotoPage: vi.fn() }));
vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useLandmarkPhotos', () => ({
  default: () => ({ LICENCES: [['CC BY 4.0', '']], LANDMARK_PHOTOS: { colosseum: [640, 427, 'A. Photographer', 0, 'Colosseum.jpg'] } }),
}));

const LANDMARKS = [
  { id: 'lm-colosseum', name: 'Colosseum', slug: 'colosseum', wikidataId: 'Q10285', countryCode: 'IT', isUnesco: true },
  { id: 'lm-fuji', name: 'Mount Fuji', slug: 'mount-fuji', wikidataId: 'Q39231', countryCode: 'JP', isUnesco: true },
];
const books = () => [...document.querySelectorAll('[data-scrap-picker-book]')].map((b) => b.getAttribute('data-scrap-picker-book'));
const choose = (id) => document.querySelector(`[data-scrap-choose="${id}"]`);

beforeEach(() => {
  vi.clearAllMocks();
  install();
  useLandmarks.mockReturnValue({ landmarks: LANDMARKS, loading: false, error: null });
});
afterEach(uninstall);

describe('ScrapbookBookPicker', () => {
  it('shows the four books, each named, with a made-up page in its own design', () => {
    render(<ScrapbookBookPicker onChoose={() => {}} />);
    expect(screen.getByText('Pick your scrapbook')).toBeTruthy();
    expect(books()).toEqual(['collage', 'journal', 'night', 'keepsake']);
    expect(screen.getByText('Rose collage')).toBeTruthy();
    expect(screen.getByText('Ivory keepsake')).toBeTruthy();
    const pages = [...document.querySelectorAll('[data-country-page]')];
    expect(pages.map((p) => [p.getAttribute('data-design'), p.getAttribute('data-country-page')])).toEqual([
      ['collage', 'IT'],
      ['journal', 'JP'],
      ['night', 'GR'],
      ['keepsake', 'PE'],
    ]);
    // Only to look at: hidden from screen readers and out of reach of the keyboard
    for (const sample of document.querySelectorAll('.scrap-picker-sample')) {
      expect(sample.getAttribute('aria-hidden')).toBe('true');
      expect(sample.hasAttribute('inert')).toBe(true);
    }
    // Its landmarks stamped and noted
    expect(document.querySelector('[data-scrap-picker-book="collage"] [data-country-page-note]').textContent).toContain('Colosseum');
    expect(document.querySelector('[data-scrap-picker-book="collage"] [data-country-page-dates]').textContent).toContain('12 Apr 2019');
  });

  it('sticks in the landmarks’ own photos, fetching none of the map’s, even once near', () => {
    render(<ScrapbookBookPicker onChoose={() => {}} />);
    reach();
    const collage = document.querySelector('[data-scrap-picker-book="collage"]');
    const picture = collage.querySelector('.scrap-print-picture source');
    expect(picture.getAttribute('srcset')).toMatch(/landmarkPhotos\/colosseum-640\.avif$/);
    // Nothing to open
    expect(collage.querySelector('[data-sight-print]')).toBeNull();
    expect(collage.querySelector('[data-sight-all-photos]')).toBeNull();
    expect(getPhotoPage).not.toHaveBeenCalled();
  });

  it('chooses a book by its value, the one the map has marked', () => {
    const onChoose = vi.fn();
    render(<ScrapbookBookPicker chosen='NIGHT' onChoose={onChoose} onClose={() => {}} />);
    expect(screen.getByText('Change your scrapbook')).toBeTruthy();
    expect(choose('night').getAttribute('aria-pressed')).toBe('true');
    expect(choose('night').textContent).toBe('Black album: your book');
    expect(choose('night').className).toContain('btn-poster');
    expect(choose('journal').getAttribute('aria-pressed')).toBe('false');
    expect(choose('journal').className).toContain('btn-paper');
    fireEvent.click(choose('journal'));
    expect(onChoose).toHaveBeenCalledWith('JOURNAL');
  });

  it('while one saves, holds every button with a spinner on that one, and says why one failed', () => {
    const onClose = vi.fn();
    render(<ScrapbookBookPicker saving='COLLAGE' error='The book couldn’t be saved. Try again.' onChoose={() => {}} onClose={onClose} />);
    for (const id of books()) expect(choose(id).disabled).toBe(true);
    expect(choose('collage').getAttribute('aria-busy')).toBe('true');
    expect(choose('journal').getAttribute('aria-busy')).toBeNull();
    expect(screen.getByRole('alert').textContent).toBe('The book couldn’t be saved. Try again.');
    expect(document.querySelector('[data-scrap-picker-close]').disabled).toBe(true);
  });

  it('offers “Keep this book” only when there’s one to keep', () => {
    const onClose = vi.fn();
    const { rerender } = render(<ScrapbookBookPicker onChoose={() => {}} />);
    expect(document.querySelector('[data-scrap-picker-close]')).toBeNull();
    rerender(<ScrapbookBookPicker chosen='JOURNAL' onChoose={() => {}} onClose={onClose} />);
    fireEvent.click(screen.getByText('Keep this book'));
    expect(onClose).toHaveBeenCalledTimes(1);
  });
});
