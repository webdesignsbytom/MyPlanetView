import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import LandmarkCard from '@/components/map/LandmarkCard';
import CountryLandmarks from '@/components/map/CountryLandmarks';
import useLandmarks from '@/hooks/useLandmarks';
import { LandmarkMarksContext } from '@/hooks/useLandmarkMarks';

vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));
// The landmark's own card (its own test: LandmarkDialog.test.jsx), as what it's handed
vi.mock('@/components/landmarks/LandmarkDialog', () => ({
  default: ({ landmark, countryName, moments = [], onClose }) => (
    <div role='dialog' data-landmark-dialog={landmark.id} data-country={countryName} data-moments={moments.map((m) => m.title).join(',')}>
      <button type='button' onClick={onClose}>
        Close
      </button>
    </div>
  ),
}));
vi.mock('@/hooks/useLandmarkPhotos', () => ({
  default: () => ({
    LICENCES: [['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/']],
    LANDMARK_PHOTOS: { 'eiffel-tower': [480, 320, 'A. Photographer', 0, 'Eiffel.jpg'] },
  }),
}));

const PHOTO = {
  avif: '/p.avif',
  webp: '/p.webp',
  width: 480,
  height: 320,
  author: 'A. Photographer',
  licence: 'CC BY 4.0',
  licenceUrl: 'https://creativecommons.org/licenses/by/4.0/',
  source: 'https://commons.wikimedia.org/wiki/File:X.jpg',
};
const card = (props) =>
  render(
    <ul>
      <LandmarkCard landmark={{ id: 'l1', name: 'Louvre', isUnesco: false }} {...props} />
    </ul>,
  );

describe('LandmarkCard', () => {
  it('frames the photo and credits it as its licence asks', () => {
    const { container } = card({ photo: PHOTO });
    const img = container.querySelector('img');
    expect(img.getAttribute('src')).toBe('/p.webp');
    expect(img.getAttribute('alt')).toBe('');
    expect(container.querySelector('source').getAttribute('srcset')).toBe('/p.avif');
    const [author, licence] = container.querySelectorAll('a');
    expect(author.textContent).toBe('A. Photographer (opens in a new tab)');
    expect(author.getAttribute('href')).toBe(PHOTO.source);
    expect(author.getAttribute('rel')).toBe('noopener noreferrer');
    expect(licence.textContent).toBe('CC BY 4.0 (opens in a new tab)');
  });

  it('shows the licence unlinked when it has no address, and the landmark icon without a photo', () => {
    const { container } = card({ photo: { ...PHOTO, licenceUrl: '' } });
    expect(container.querySelectorAll('a').length).toBe(1);
    expect(container.textContent).toContain('CC BY 4.0');
    const { container: bare } = card({ photo: null });
    expect(bare.querySelector('img')).toBeNull();
    expect(bare.querySelector('svg')).not.toBeNull();
  });

  it('marks a World Heritage Site for screen readers too', () => {
    const { container } = card({ landmark: { id: 'l2', name: 'Petra', isUnesco: true } });
    expect(container.textContent).toContain('Petra (UNESCO World Heritage Site)');
  });

  // 15 Dec 2026, the user's wish: one card with a tick and two without looked uneven, so a
  // photo's stamp and a tick read the same, and no card has a box
  it('says a landmark stamped by a photo or ticked is in the passport, the same way, with no box', () => {
    for (const mark of ['stamped', 'ticked']) {
      const { container, unmount } = card({ mark, onOpen: vi.fn() });
      expect(container.querySelector(`[data-landmark-mark="${mark}"]`).textContent).toBe('Stamped in the passport');
      expect(container.querySelector('input')).toBeNull();
      unmount();
    }
  });

  // 16 Dec 2026, the user's wording; a viewer's passport isn't theirs, so they keep "the"
  it('says "your passport" to the map’s editors', () => {
    const { container } = card({ mark: 'ticked', yours: true, onOpen: vi.fn() });
    expect(container.querySelector('[data-landmark-mark="ticked"]').textContent).toBe('Stamped in your passport');
  });

  it('says nothing of the passport for a landmark not been to', () => {
    const { container } = card({ mark: null, onOpen: vi.fn() });
    expect(container.querySelector('[data-landmark-mark]')).toBeNull();
    expect(container.querySelector('input')).toBeNull();
  });

  it('opens the landmark from its photo and name: one button, named by it', () => {
    const onOpen = vi.fn();
    const { container } = card({ photo: PHOTO, onOpen, landmark: { id: 'l2', name: 'Petra', isUnesco: true } });
    const button = screen.getByRole('button');
    expect(button.textContent).toBe('Petra (UNESCO World Heritage Site)');
    expect(button.getAttribute('aria-haspopup')).toBe('dialog');
    expect(button.getAttribute('data-landmark-open')).toBe('l2');
    expect(button.contains(container.querySelector('img'))).toBe(true);
    // The credit's links stay outside it
    expect(button.querySelector('a')).toBeNull();
    fireEvent.click(button);
    expect(onOpen).toHaveBeenCalledWith({ id: 'l2', name: 'Petra', isUnesco: true });
  });

  it('is no button without a way to open it', () => {
    card({ photo: PHOTO });
    expect(screen.queryByRole('button')).toBeNull();
  });

  it('lists two of its moments, then how many more', () => {
    const moments = [
      { id: 'm1', title: 'Engaged', happenedOn: '2020-06-01', datePrecision: 'DAY' },
      { id: 'm2', title: 'Picnic', happenedOn: null, datePrecision: null },
      { id: 'm3', title: 'Third' },
      { id: 'm4', title: 'Fourth' },
    ];
    const { container } = card({ moments });
    const list = container.querySelector('ul[aria-label="Moments at Louvre"]');
    const items = [...list.querySelectorAll('li')].map((li) => li.textContent);
    expect(items.length).toBe(3);
    expect(items[0]).toMatch(/^Engaged, .+2020/);
    expect(items[1]).toBe('Picnic');
    expect(items[2]).toBe('and 2 more');
  });
});

const LANDMARKS = Array.from({ length: 8 }, (_, i) => ({
  id: `l${i}`,
  name: `Landmark ${i}`,
  slug: i === 0 ? 'eiffel-tower' : `landmark-${i}`,
  isUnesco: i === 3,
}));
const marks = (value) => ({ stamped: new Set(), ticked: new Set(), onToggle: null, ...value });
const landmarks = (props = {}, value = marks()) =>
  render(
    <LandmarkMarksContext.Provider value={value}>
      <CountryLandmarks countryCode='FR' {...props} />
    </LandmarkMarksContext.Provider>,
  );

describe('CountryLandmarks', () => {
  beforeEach(() => useLandmarks.mockReturnValue({ landmarks: LANDMARKS, loading: false, error: null }));

  it('says while it loads, or why it failed, and shows nothing for a country with none', () => {
    useLandmarks.mockReturnValueOnce({ landmarks: [], loading: true, error: null });
    expect(landmarks().container.textContent).toBe('Loading landmarks…');
    useLandmarks.mockReturnValueOnce({ landmarks: [], loading: false, error: 'Offline.' });
    expect(landmarks().container.textContent).toBe('Offline.');
    useLandmarks.mockReturnValueOnce({ landmarks: [], loading: false, error: null });
    expect(landmarks().container.textContent).toBe('');
  });

  it('shows six, then the rest on asking', () => {
    const { container } = landmarks();
    expect(container.querySelector('h3').textContent).toBe('Landmarks (8)');
    expect(container.querySelectorAll('#landmarks-list-FR > li').length).toBe(6);
    const more = screen.getByText('Show all 8 landmarks');
    expect(more.getAttribute('aria-expanded')).toBe('false');
    expect(more.getAttribute('aria-controls')).toBe('landmarks-list-FR');
    fireEvent.click(more);
    expect(container.querySelectorAll('#landmarks-list-FR > li').length).toBe(8);
    expect(screen.getByText('Show fewer').getAttribute('aria-expanded')).toBe('true');
    // A World Heritage Site among them: the key's line
    expect(screen.getByText('UNESCO World Heritage Site')).toBeTruthy();
  });

  it('gives each card its photo from the credits', () => {
    const { container } = landmarks();
    expect(container.querySelectorAll('img').length).toBe(1);
  });

  it('counts the landmarks been to, stamped or ticked', () => {
    const { container } = landmarks({}, marks({ stamped: new Set(['l1']), ticked: new Set(['l2', 'l5']) }));
    const progress = container.querySelector('[data-landmark-progress]');
    expect(progress.getAttribute('data-landmark-progress')).toBe('3');
    expect(progress.textContent).toBe('Been to 3 of 8: open one to read about it.');
    expect(container.querySelector('[data-landmark-mark="stamped"]')).not.toBeNull();
    expect(container.querySelectorAll('[data-landmark-mark="ticked"]').length).toBe(2);
  });

  // 23 Nov 2026: a tick stamps the passport too, so it comes first: it can be taken off (in the
  // landmark's card), and a photo's stamp shows once it is
  it('marks a landmark both stamped by a photo and ticked as ticked', () => {
    const { container } = landmarks({}, marks({ stamped: new Set(['l1']), ticked: new Set(['l1']), onToggle: vi.fn() }));
    expect(container.querySelector('[data-landmark-open="l1"]').closest('li').querySelector('[data-landmark-mark]').getAttribute('data-landmark-mark')).toBe('ticked');
  });

  it('puts the landmarks where something happened first', () => {
    const moments = [{ id: 'm1', title: 'Wedding', landmark: { id: 'l7' } }, { id: 'm2', title: 'No place' }];
    const { container } = landmarks({ moments });
    const first = container.querySelector('#landmarks-list-FR > li');
    expect(first.textContent).toContain('Landmark 7');
    expect(first.textContent).toContain('Wedding');
  });

  it('tells an editor a landmark opens to be ticked, and has no box in the list', () => {
    const { container } = landmarks({}, marks({ onToggle: vi.fn() }));
    expect(container.querySelector('[data-landmark-progress]').textContent).toBe('Been to 0 of 8: open one to read about it, and tick it if you’ve been, photo or not.');
    expect(container.querySelector('input')).toBeNull();
  });

  // 15 Dec 2026, the user's wish: "we should be able to click on the landmark and open a container
  // that lets us edit it and read about it"
  it('opens a landmark’s own card, with the country’s name and its moments, and closes it', async () => {
    const moments = [{ id: 'm1', title: 'Wedding', landmark: { id: 'l7' } }];
    const { container } = landmarks({ moments }, marks({ onToggle: vi.fn() }));
    expect(container.querySelectorAll('[data-landmark-open]').length).toBe(6);
    fireEvent.click(screen.getByRole('button', { name: 'Landmark 7' }));
    const dialog = await screen.findByRole('dialog');
    expect(dialog.getAttribute('data-landmark-dialog')).toBe('l7');
    expect(dialog.getAttribute('data-country')).toBe('France');
    expect(dialog.getAttribute('data-moments')).toBe('Wedding');
    fireEvent.click(screen.getByText('Close'));
    expect(screen.queryByRole('dialog')).toBeNull();
    // Another, with none
    fireEvent.click(screen.getByRole('button', { name: 'Landmark 1' }));
    expect((await screen.findByRole('dialog')).getAttribute('data-moments')).toBe('');
  });
});
