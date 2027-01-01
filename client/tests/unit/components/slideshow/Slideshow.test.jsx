import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import Slideshow from '@/components/slideshow/Slideshow';
import useSlideshowPhotos from '@/hooks/useSlideshowPhotos';
import useSlideshowMoments from '@/hooks/useSlideshowMoments';
import useWakeLock from '@/hooks/useWakeLock';
import useGalleryOffers from '@/hooks/useGalleryOffers';

vi.mock('@/hooks/useSlideshowPhotos', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useSlideshowMoments', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useWakeLock', () => ({ default: vi.fn() }));
vi.mock('@/hooks/usePrefersReducedMotion', () => ({ default: () => true }));
vi.mock('@/components/slideshow/SlideshowOffer', () => ({ default: ({ card }) => <div data-slideshow-offer={card?.house ?? ''} /> }));
vi.mock('@/hooks/useGalleryOffers', () => ({ default: vi.fn(() => null) }));
vi.mock('@/hooks/usePlannedTripPlace', () => ({ default: vi.fn(() => null) }));
// The end card's Share opens one of these (lazy): stand-ins saying what they were given
vi.mock('@/components/shareCard/ShareCardDialog', () => ({
  default: ({ link, title, onClose }) => (
    <div data-share-dialog={link.url} data-message={link.message} data-title={title}>
      <button type='button' onClick={onClose}>
        Close the share dialog
      </button>
    </div>
  ),
}));
vi.mock('@/components/shows/ShowMakerDialog', () => ({
  default: ({ mapId, source, defaultTitle, startWith, onClose }) => (
    <div data-show-maker={mapId} data-title={defaultTitle} data-source={JSON.stringify(source)} data-start-with={startWith.map((p) => p.id).join(',')}>
      <button type='button' onClick={onClose}>
        Close the maker
      </button>
    </div>
  ),
}));

// jsdom has no PointerEvent, so fireEvent would send a plain Event without the position
class FakePointerEvent extends MouseEvent {
  constructor(type, init = {}) {
    super(type, init);
    this.pointerType = init.pointerType ?? '';
  }
}

const PHOTOS = [
  { id: 'p1', countryCode: 'FR', takenAt: '2024-05-01T10:00:00Z', displayUrl: '/1.jpg', caption: 'Paris' },
  { id: 'p2', countryCode: 'FR', takenAt: '2024-05-02T10:00:00Z', displayUrl: '/2.jpg' },
  { id: 'p3', countryCode: 'IT', takenAt: '2024-06-01T10:00:00Z', displayUrl: '/3.jpg' },
];

const listOf = (photos, extra = {}) => ({
  photos,
  complete: true,
  loading: false,
  error: null,
  nextCursor: null,
  loadMore: vi.fn(),
  stale: false,
  ...extra,
});

beforeEach(() => {
  vi.clearAllMocks();
  vi.stubGlobal('PointerEvent', FakePointerEvent);
  useSlideshowPhotos.mockReturnValue(listOf(PHOTOS));
  useSlideshowMoments.mockReturnValue({ ready: true, moments: [] });
  useGalleryOffers.mockReturnValue(null);
});
afterEach(() => vi.useRealTimers());

const stage = () => document.querySelector('[data-slide-kind]');
const kind = () => stage().getAttribute('data-slide-kind');
const slideId = () => stage().getAttribute('data-slide-id');

const open = (props = {}) => {
  const onClose = vi.fn();
  render(<Slideshow source={{ mapId: 'm1' }} title='Play my world' onClose={onClose} {...props} />);
  return { onClose };
};

describe('Slideshow', () => {
  it('is a modal dialog with its title, opening on the first slide with focus on Pause', () => {
    open({ titleCards: true });
    const dialog = document.querySelector('[role="dialog"]');
    expect(dialog.getAttribute('aria-modal')).toBe('true');
    expect(screen.getByText('Play my world')).toBeTruthy();
    expect(kind()).toBe('card');
    expect(slideId()).toBe('card-p1');
    expect(document.activeElement.getAttribute('aria-label')).toBe('Pause');
    expect(useSlideshowPhotos.mock.calls[0][0]).toMatchObject({ mapId: 'm1', order: 'taken' });
  });

  // The album's "Play these" (docs/API.md "Photo tags and search"; 15 Dec 2026): the search's photos, no moments
  it('plays an album search’s photos, with no moments among them', () => {
    open({ source: { mapId: 'm1', search: { tag: 'sunset' } }, title: 'Slideshow: sunset' });
    expect(useSlideshowPhotos.mock.calls[0][0]).toMatchObject({ mapId: 'm1', search: { tag: 'sunset' }, order: 'taken' });
    expect(useSlideshowMoments.mock.calls[0][0]).toMatchObject({ enabled: false });
  });

  it('puts a title card before each change of country in the worldwide show, then the end', () => {
    open({ titleCards: true });
    const seen = [];
    for (let i = 0; i < 6; i++) {
      seen.push(slideId());
      fireEvent.keyDown(document, { key: 'ArrowRight' });
    }
    expect(seen).toEqual(['card-p1', 'p1', 'p2', 'card-p3', 'p3', 'end']);
    expect(document.querySelector('[data-slide-end]')).toBeTruthy();
  });

  // 19 Dec 2026, the user's design: the end card shows the show's first photo again, and no "The end"
  it('shows the show’s first photo on its end card, after its title and cards', () => {
    open({ titleCards: true, intro: 'Our trip' });
    for (let i = 0; i < 6; i++) fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(kind()).toBe('end');
    const print = document.querySelector('[data-end-print]');
    expect(print.getAttribute('data-end-print')).toBe('p1');
    expect(print.querySelector('img').getAttribute('src')).toBe('/1.jpg');
    expect(screen.queryByText('The end')).toBeNull();
  });

  it('puts the dated moments in as cards, and waits for them before its first slide', () => {
    useSlideshowMoments.mockReturnValue({ ready: false, moments: [] });
    const { rerender } = render(<Slideshow source={{ mapId: 'm1' }} title='Show' onClose={() => {}} />);
    // While it waits, the stage is the panels' loading page (20 Dec 2026, the user's wish): the
    // dashed ring round a stamp, its words a status, never a plain spinner
    const loading = document.querySelector('[data-slideshow-loading] [data-panel-busy]');
    expect(loading.getAttribute('role')).toBe('status');
    expect(loading.querySelector('[data-busy-ring]')).toBeTruthy();
    expect(loading.textContent).toContain('Loading the photos…');
    useSlideshowMoments.mockReturnValue({
      ready: true,
      moments: [{ id: 'm9', kind: 'WEDDING', title: 'Our wedding', happenedOn: '2024-05-02', datePrecision: 'DAY', countryCode: 'FR' }],
    });
    rerender(<Slideshow source={{ mapId: 'm1' }} title='Show' onClose={() => {}} />);
    fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(slideId()).toBe('moment-m9');
    expect(screen.getByLabelText('Moment: Our wedding')).toBeTruthy();
  });

  it('steps with the arrow keys and the stamps, Previous switched off at the start', () => {
    open();
    expect(screen.getByLabelText('Previous').disabled).toBe(true);
    fireEvent.click(screen.getByLabelText('Next'));
    expect(slideId()).toBe('p2');
    fireEvent.keyDown(document, { key: 'ArrowLeft' });
    expect(slideId()).toBe('p1');
    // Not while typing in a field, nor with a modifier
    fireEvent.keyDown(document, { key: 'ArrowRight', altKey: true });
    expect(slideId()).toBe('p1');
  });

  it('plays and pauses with Space, unless a button has focus', () => {
    open();
    act(() => document.body.focus());
    fireEvent.keyDown(document.body, { key: ' ' });
    // The group of stamps is called "Play" too
    expect(document.querySelector('button[aria-label="Play"]')).toBeTruthy();
    fireEvent.keyDown(document.body, { key: ' ' });
    expect(screen.getByLabelText('Pause')).toBeTruthy();
    fireEvent.keyDown(screen.getByLabelText('Next'), { key: ' ' });
    expect(screen.getByLabelText('Pause')).toBeTruthy();
  });

  it('keeps the screen awake only while it plays', () => {
    open();
    expect(useWakeLock).toHaveBeenLastCalledWith(true);
    fireEvent.click(screen.getByLabelText('Pause'));
    expect(useWakeLock).toHaveBeenLastCalledWith(false);
  });

  // A shared slideshow (25 Nov 2026; docs/API.md "Photo slideshows")
  describe('a shared slideshow', () => {
    const openShow = (props = {}) =>
      open({ source: { showCode: 'SPN2-SHW8-TRP5' }, title: 'Our summer', intro: 'Our summer', photoCount: 3, startSpeed: 8, endNote: <a href='/sign-up'>Make your own</a>, ...props });

    it('opens on its title card, plays its own photos with no moments, and ends with its note', () => {
      openShow();
      expect(kind()).toBe('intro');
      expect(stage().textContent).toContain('Our summer');
      expect(stage().textContent).toContain('3 photos');
      expect(useSlideshowPhotos.mock.calls[0][0]).toMatchObject({ showCode: 'SPN2-SHW8-TRP5', order: 'taken' });
      expect(useSlideshowMoments.mock.calls[0][0]).toMatchObject({ enabled: false });
      for (let i = 0; i < 4; i++) fireEvent.keyDown(document, { key: 'ArrowRight' });
      expect(kind()).toBe('end');
      expect(screen.getByText('Make your own').getAttribute('href')).toBe('/sign-up');
    });

    it('starts at its own speed, unless this browser has one of its own', () => {
      openShow();
      expect(screen.getByLabelText('8 seconds a photo').getAttribute('aria-pressed')).toBe('true');
    });

    it('keeps the viewer’s own speed', () => {
      localStorage.setItem('mpv:slideshowSpeed', '3');
      openShow();
      expect(screen.getByLabelText('3 seconds a photo').getAttribute('aria-pressed')).toBe('true');
    });

    it('moves on from its title card after at most 3 s', () => {
      vi.useFakeTimers();
      openShow();
      act(() => vi.advanceTimersByTime(3100));
      expect(slideId()).toBe('p1');
    });
  });

  it('remembers the chosen speed in this browser', () => {
    open();
    expect(screen.getByLabelText('5 seconds a photo').getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(screen.getByLabelText('8 seconds a photo'));
    expect(localStorage.getItem('mpv:slideshowSpeed')).toBe('8');
    expect(screen.getByLabelText('8 seconds a photo').getAttribute('aria-pressed')).toBe('true');
  });

  it('starts from the speed remembered', () => {
    localStorage.setItem('mpv:slideshowSpeed', '3');
    open();
    expect(screen.getByLabelText('3 seconds a photo').getAttribute('aria-pressed')).toBe('true');
  });

  it('moves on by itself: a photo once loaded, for the chosen time; a title card for at most 3 s', () => {
    vi.useFakeTimers();
    open({ titleCards: true });
    expect(slideId()).toBe('card-p1');
    act(() => vi.advanceTimersByTime(2900));
    expect(slideId()).toBe('card-p1');
    act(() => vi.advanceTimersByTime(200));
    expect(slideId()).toBe('p1');
    // Its time starts once the picture has loaded
    act(() => vi.advanceTimersByTime(10000));
    expect(slideId()).toBe('p1');
    fireEvent.load(screen.getByAltText('Paris'));
    act(() => vi.advanceTimersByTime(4900));
    expect(slideId()).toBe('p1');
    act(() => vi.advanceTimersByTime(200));
    expect(slideId()).toBe('p2');
  });

  it('stops at the end card, with Play again and Shuffle and play', () => {
    open();
    for (let i = 0; i < 3; i++) fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(kind()).toBe('end');
    fireEvent.click(screen.getByText('Shuffle and play'));
    expect(slideId()).toBe('p1');
    expect(useSlideshowPhotos.mock.lastCall[0].order).toBe('shuffle');
  });

  // 29 Dec 2026, the user's wishes: on a phone the show fills the screen and a photo its whole
  // stage, and on its side the bars above and below are half height
  it('fills a phone’s screen with no padding round a photo, its bars half height on a phone on its side', () => {
    open();
    expect(kind()).toBe('photo');
    const backdrop = document.querySelector('[role="dialog"]').parentElement.className.split(' ');
    expect(backdrop).toContain('nophone:p-4');
    expect(backdrop).not.toContain('sm:p-4');
    expect(stage().hasAttribute('data-slide-bare')).toBe(true);
    expect(stage().className.split(' ')).toContain('phone:p-0');
    expect(document.querySelector('[role="dialog"] header').outerHTML).toMatch(/sideways:py-0(?![.\d])/);
    expect(document.querySelector('[role="dialog"] footer').className.split(' ')).toContain('sideways:py-0.5');
    expect(screen.getByLabelText('Pause').className.split(' ')).toContain('sideways:h-7');
    expect(screen.getByLabelText('Close the slideshow').className.split(' ')).toContain('sideways:h-7');

    // A card keeps its padding: only photos fill the stage
    for (let i = 0; i < 3; i++) fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(kind()).toBe('end');
    expect(stage().hasAttribute('data-slide-bare')).toBe(false);
    expect(stage().className.split(' ')).not.toContain('phone:p-0');
  });

  // Job 3 (10 Dec 2026): a shared map's "Make your own map" card comes after a show's end
  it('says each time it reaches the end card', () => {
    const onEnd = vi.fn();
    open({ onEnd });
    fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(onEnd).not.toHaveBeenCalled();
    for (let i = 0; i < 2; i++) fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(kind()).toBe('end');
    expect(onEnd).toHaveBeenCalledTimes(1);
    fireEvent.keyDown(document, { key: 'ArrowLeft' });
    fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(onEnd).toHaveBeenCalledTimes(2);
  });

  // 19 Dec 2026, the user's wish: a Share button on the end card
  describe('Share on the end card', () => {
    const toEnd = (steps = 3) => {
      for (let i = 0; i < steps; i++) fireEvent.keyDown(document, { key: 'ArrowRight' });
      expect(kind()).toBe('end');
    };

    it('isn’t there for a show that can’t be shared (a viewer’s, a share link’s)', () => {
      open();
      toEnd();
      expect(screen.queryByLabelText('Share this slideshow')).toBeNull();
    });

    it('shares a saved show’s own link, the show’s keys off while it’s open', async () => {
      open({ source: { showCode: 'SPN2SHW8TRP5' }, title: 'Our favourite photos', intro: 'Our favourite photos' });
      toEnd(4);
      fireEvent.click(screen.getByLabelText('Share this slideshow'));
      const dialog = await vi.waitFor(() => {
        const found = document.querySelector('[data-share-dialog]');
        if (!found) throw new Error('no share dialog yet');
        return found;
      });
      expect(dialog.getAttribute('data-share-dialog')).toBe(`${window.location.origin}/show/SPN2SHW8TRP5`);
      expect(dialog.getAttribute('data-message')).toBe('Watch the slideshow “Our favourite photos” on My Planet View:');
      expect(dialog.getAttribute('data-title')).toBe('Share Our favourite photos');
      // Outside the stage, so a press or swipe on it never moves the show
      expect(stage().contains(dialog)).toBe(false);
      fireEvent.keyDown(document, { key: 'ArrowLeft' });
      expect(kind()).toBe('end');
      fireEvent.click(screen.getByText('Close the share dialog'));
      expect(document.querySelector('[data-share-dialog]')).toBeNull();
      fireEvent.keyDown(document, { key: 'ArrowLeft' });
      expect(slideId()).toBe('p3');
      expect(document.querySelector('[data-show-maker]')).toBeNull();
    });

    it('opens “Make a slideshow” for the map’s editors, with the show’s photos ticked', async () => {
      const makeShow = { mapId: 'm1', source: { mapId: 'm1', limit: 60, display: true }, defaultTitle: 'Our travels' };
      open({ makeShow });
      toEnd();
      fireEvent.click(screen.getByLabelText('Share this slideshow'));
      const maker = await vi.waitFor(() => {
        const found = document.querySelector('[data-show-maker]');
        if (!found) throw new Error('no maker yet');
        return found;
      });
      expect(maker.getAttribute('data-show-maker')).toBe('m1');
      expect(maker.getAttribute('data-title')).toBe('Our travels');
      expect(JSON.parse(maker.getAttribute('data-source'))).toEqual(makeShow.source);
      expect(maker.getAttribute('data-start-with')).toBe('p1,p2,p3');
      expect(document.querySelector('[data-share-dialog]')).toBeNull();
      fireEvent.click(screen.getByText('Close the maker'));
      expect(document.querySelector('[data-show-maker]')).toBeNull();
    });

    // A dialog over the page can't show over the show's own full screen
    it('leaves the show’s own full screen first', async () => {
      let full = null;
      Object.defineProperty(document, 'fullscreenElement', { get: () => full, configurable: true });
      const exitFullscreen = vi.fn(() => Promise.resolve());
      document.exitFullscreen = exitFullscreen;
      try {
        open({ source: { showCode: 'SPN2SHW8TRP5' }, title: 'Our favourite photos' });
        toEnd();
        full = document.querySelector('[role="dialog"]');
        fireEvent.click(screen.getByLabelText('Share this slideshow'));
        expect(exitFullscreen).toHaveBeenCalledTimes(1);
        await vi.waitFor(() => {
          if (!document.querySelector('[data-share-dialog]')) throw new Error('no share dialog yet');
        });
      } finally {
        delete document.fullscreenElement;
        delete document.exitFullscreen;
      }
    });
  });

  it('turns Shuffle on and off, pressed while on', () => {
    open();
    fireEvent.click(screen.getByLabelText('Shuffle'));
    expect(useSlideshowPhotos.mock.lastCall[0].order).toBe('shuffle');
    expect(useSlideshowMoments.mock.lastCall[0].enabled).toBe(false);
    expect(screen.getByLabelText('Shuffle').getAttribute('aria-pressed')).toBe('true');
  });

  it('flashes every control at the foot while it is pressed, so a press shows', () => {
    open();
    const footer = document.querySelector('footer');
    const controls = [...footer.querySelectorAll('button')];
    // Previous, Pause, Next, Shuffle and the three speeds (no full screen in jsdom)
    expect(controls).toHaveLength(7);
    for (const button of controls) {
      expect(button.hasAttribute('data-press-flash')).toBe(true);
      expect(button.className).toContain('enabled:active:bg-(--atlas-red-top)');
    }
  });

  // docs/adverts/PLACEMENTS.md (29 Dec 2026, the user: "one at the halfway point at normal time, and
  // one at the end at twice the time"; "the end card and the advert shouldnt be the same thing")
  describe('adverts', () => {
    const EIGHT = Array.from({ length: 8 }, (_, i) => ({ id: `q${i + 1}`, countryCode: 'FR', takenAt: `2024-05-0${i + 1}T10:00:00Z`, displayUrl: `/q${i + 1}.jpg` }));
    const steps = (count) => {
      const seen = [slideId()];
      for (let i = 0; i < count; i++) {
        fireEvent.keyDown(document, { key: 'ArrowRight' });
        seen.push(slideId());
      }
      return seen;
    };

    it('puts two advert slides in where the galleries show cards: after the middle photo, and just before the end card', () => {
      const cardAt = vi.fn((slot) => ({ house: slot ? 'gift' : 'business' }));
      useGalleryOffers.mockReturnValue({ every: 12, cardAt });
      useSlideshowPhotos.mockReturnValue(listOf(EIGHT, { total: 8 }));
      open({ adEvery: 12, mapKey: 'map:m1', country: 'FR' });
      expect(steps(10)).toEqual(['q1', 'q2', 'q3', 'q4', 'advert-middle', 'q5', 'q6', 'q7', 'q8', 'advert-end', 'end']);
      // The show's own slots, from the gallery's offers: SLIDESHOW, the show's key, filled
      expect(useGalleryOffers.mock.lastCall[0]).toMatchObject({ every: 12, slotKey: 'map:m1:show:FR', placement: 'SLIDESHOW', country: 'FR', mapId: 'm1', fill: true });
      // Each its slot's card, given the photos before it (newest first, as a gallery's)
      expect(cardAt).toHaveBeenCalledWith(0, [EIGHT[3], EIGHT[2], EIGHT[1], EIGHT[0]]);
      expect(cardAt.mock.lastCall[0]).toBe(1);
      expect(cardAt.mock.lastCall[1].map((p) => p.id)).toEqual(['q8', 'q7', 'q6', 'q5', 'q4', 'q3', 'q2', 'q1']);
      // The end card has none of its own
      expect(kind()).toBe('end');
      expect(document.querySelector('[data-slideshow-offer]')).toBeNull();
    });

    it('fills the stage edge to edge on a phone, as a photo does, and says whose it is', () => {
      useGalleryOffers.mockReturnValue({ every: 12, cardAt: () => ({ house: 'gift' }) });
      useSlideshowPhotos.mockReturnValue(listOf(EIGHT, { total: 8 }));
      open({ adEvery: 12 });
      steps(4);
      expect(kind()).toBe('advert');
      expect(document.querySelector('[data-slideshow-offer]').getAttribute('data-slideshow-offer')).toBe('gift');
      expect(stage().hasAttribute('data-slide-bare')).toBe(true);
    });

    it('has the middle one only once the show’s size is known, and only in a show of 6 photos or more', () => {
      useGalleryOffers.mockReturnValue({ every: 12, cardAt: () => ({ house: 'gift' }) });
      // Three photos: the end's only
      open({ adEvery: 12 });
      expect(steps(4)).toEqual(['p1', 'p2', 'p3', 'advert-end', 'end']);
    });

    it('has none where the galleries show no cards (someone paying)', () => {
      useSlideshowPhotos.mockReturnValue(listOf(EIGHT, { total: 8 }));
      open();
      expect(steps(8)).toEqual(['q1', 'q2', 'q3', 'q4', 'q5', 'q6', 'q7', 'q8', 'end']);
      expect(document.querySelector('[data-slideshow-offer]')).toBeNull();
    });

    it('keeps the middle one up for a photo’s time and the end one for twice that', () => {
      vi.useFakeTimers();
      useGalleryOffers.mockReturnValue({ every: 12, cardAt: () => ({ house: 'gift' }) });
      useSlideshowPhotos.mockReturnValue(listOf(EIGHT, { total: 8 }));
      open({ adEvery: 12 });
      steps(4);
      expect(slideId()).toBe('advert-middle');
      act(() => vi.advanceTimersByTime(4900));
      expect(slideId()).toBe('advert-middle');
      act(() => vi.advanceTimersByTime(200));
      expect(slideId()).toBe('q5');
      steps(4);
      expect(slideId()).toBe('advert-end');
      act(() => vi.advanceTimersByTime(9900));
      expect(slideId()).toBe('advert-end');
      act(() => vi.advanceTimersByTime(200));
      expect(slideId()).toBe('end');
    });
  });

  it('says when there are no photos, and shows a failure', () => {
    useSlideshowPhotos.mockReturnValue(listOf([]));
    const { unmount } = render(<Slideshow source={{ tripId: 't1' }} title='Trip' onClose={() => {}} />);
    expect(screen.getByText('No photos to play yet.')).toBeTruthy();
    unmount();
    useSlideshowPhotos.mockReturnValue(listOf([], { complete: false, error: 'No connection.' }));
    render(<Slideshow source={{ tripId: 't1' }} title='Trip' onClose={() => {}} />);
    expect(screen.getByText('No connection.')).toBeTruthy();
  });

  it('starts again, saying why, when the photos changed as it played', () => {
    useSlideshowPhotos.mockReturnValue(listOf(PHOTOS, { stale: true }));
    open();
    expect(screen.getByText('The photos changed while the show played, so it started again.')).toBeTruthy();
  });

  it('fetches the next page before the end of this one', () => {
    const loadMore = vi.fn();
    useSlideshowPhotos.mockReturnValue(listOf(PHOTOS, { complete: false, nextCursor: 'c2', loadMore }));
    open();
    expect(loadMore).toHaveBeenCalled();
  });

  it('steps with a swipe', () => {
    open();
    fireEvent.pointerDown(stage(), { clientX: 300, clientY: 100 });
    fireEvent.pointerUp(stage(), { clientX: 100, clientY: 105 });
    expect(slideId()).toBe('p2');
    fireEvent.pointerDown(stage(), { clientX: 100, clientY: 100 });
    fireEvent.pointerUp(stage(), { clientX: 300, clientY: 100 });
    expect(slideId()).toBe('p1');
  });

  it('closes with its stamp, Escape, or a press on the backdrop', () => {
    const { onClose } = open();
    fireEvent.click(screen.getByLabelText('Close the slideshow'));
    fireEvent.keyDown(document.querySelector('[role="dialog"]'), { key: 'Escape' });
    fireEvent.mouseDown(document.querySelector('[role="dialog"]').parentElement);
    expect(onClose).toHaveBeenCalledTimes(3);
  });

  it('reads what is on screen out when paused, counting the photos', () => {
    open();
    fireEvent.click(screen.getByLabelText('Pause'));
    const live = document.querySelector('[aria-live]');
    expect(live.getAttribute('aria-live')).toBe('polite');
    expect(live.textContent).toBe('Photo 1 of 3. France. 1 May 2024. Paris');
  });

  it('offers full screen where the browser allows it', () => {
    Object.defineProperty(document, 'fullscreenEnabled', { value: true, configurable: true });
    const requestFullscreen = vi.fn(() => Promise.resolve());
    HTMLElement.prototype.requestFullscreen = requestFullscreen;
    try {
      open();
      fireEvent.click(screen.getByLabelText('Full screen'));
      expect(requestFullscreen).toHaveBeenCalled();
    } finally {
      delete document.fullscreenEnabled;
      delete HTMLElement.prototype.requestFullscreen;
    }
  });

  // 19 Dec 2026, the user's report: leaving the show's full screen inside the page's took the
  // page's away too on a phone. Inside it, the show only fills the screen
  it('fills the screen without asking the browser when the page is full screen already', () => {
    Object.defineProperty(document, 'fullscreenEnabled', { value: true, configurable: true });
    let pageFull = true;
    Object.defineProperty(document, 'fullscreenElement', { get: () => (pageFull ? document.documentElement : null), configurable: true });
    const requestFullscreen = vi.fn(() => Promise.resolve());
    const exitFullscreen = vi.fn(() => Promise.resolve());
    HTMLElement.prototype.requestFullscreen = requestFullscreen;
    document.exitFullscreen = exitFullscreen;
    try {
      open();
      const dialog = document.querySelector('[role="dialog"]');
      fireEvent.click(screen.getByLabelText('Full screen'));
      expect(dialog.hasAttribute('data-fills-screen')).toBe(true);
      expect(dialog.className).not.toContain('sm:max-w-6xl');
      fireEvent.click(screen.getByLabelText('Leave full screen'));
      expect(dialog.hasAttribute('data-fills-screen')).toBe(false);
      expect(dialog.className).toContain('sm:max-w-6xl');
      expect(requestFullscreen).not.toHaveBeenCalled();
      expect(exitFullscreen).not.toHaveBeenCalled();

      // Filling it, then the page leaves full screen (the phone's back gesture): back to its frame
      fireEvent.click(screen.getByLabelText('Full screen'));
      pageFull = false;
      act(() => {
        document.dispatchEvent(new Event('fullscreenchange'));
      });
      expect(dialog.hasAttribute('data-fills-screen')).toBe(false);
      expect(screen.getByLabelText('Full screen')).toBeTruthy();
      expect(exitFullscreen).not.toHaveBeenCalled();
    } finally {
      delete document.fullscreenEnabled;
      delete document.fullscreenElement;
      delete document.exitFullscreen;
      delete HTMLElement.prototype.requestFullscreen;
    }
  });

  // 2 Jan 2027, the browser test run's finding 29 (one Escape left full screen and closed the show
  // too); the user: "closing the slideshow full screen should not exit the apps full screen mode"
  describe('Escape and full screen', () => {
    let full;
    let exitFullscreen;
    let requestFullscreen;
    const dialog = () => document.querySelector('[role="dialog"]');
    const escape = (init = {}) => fireEvent.keyDown(dialog(), { key: 'Escape', ...init });
    const changed = () =>
      act(() => {
        document.dispatchEvent(new Event('fullscreenchange'));
      });
    // Chrome's Keyboard Lock: the page gets a short Escape press while it's full screen
    const withKeyboardLock = () => {
      const keyboard = { lock: vi.fn(() => Promise.resolve()), unlock: vi.fn() };
      Object.defineProperty(navigator, 'keyboard', { value: keyboard, configurable: true });
      return keyboard;
    };
    const keptYet = () => act(async () => {});

    beforeEach(() => {
      full = null;
      exitFullscreen = vi.fn(() => Promise.resolve());
      requestFullscreen = vi.fn(function request() {
        full = this;
        return Promise.resolve();
      });
      Object.defineProperty(document, 'fullscreenEnabled', { value: true, configurable: true });
      Object.defineProperty(document, 'fullscreenElement', { get: () => full, configurable: true });
      document.exitFullscreen = exitFullscreen;
      HTMLElement.prototype.requestFullscreen = requestFullscreen;
    });
    afterEach(() => {
      delete document.fullscreenEnabled;
      delete document.fullscreenElement;
      delete document.exitFullscreen;
      delete HTMLElement.prototype.requestFullscreen;
      delete navigator.keyboard;
    });

    it('keeps the page’s own full screen when it closes, by its stamp or by Escape, keeping Escape from the browser', async () => {
      const keyboard = withKeyboardLock();
      full = document.documentElement;
      const first = open();
      await keptYet();
      expect(keyboard.lock).toHaveBeenCalledWith(['Escape']);
      escape();
      fireEvent.keyUp(dialog(), { key: 'Escape' });
      expect(first.onClose).toHaveBeenCalledTimes(1);
      first.onClose.mockClear();
      fireEvent.click(screen.getByLabelText('Close the slideshow'));
      expect(first.onClose).toHaveBeenCalledTimes(1);
      cleanup();
      expect(exitFullscreen).not.toHaveBeenCalled();
      expect(requestFullscreen).not.toHaveBeenCalled();
      // The key goes back to the browser with the show
      expect(keyboard.unlock).toHaveBeenCalled();
    });

    it('over a full-screen page, the first Escape stops it filling the screen and the next closes it', async () => {
      withKeyboardLock();
      full = document.documentElement;
      const { onClose } = open();
      await keptYet();
      fireEvent.click(screen.getByLabelText('Full screen'));
      expect(dialog().hasAttribute('data-fills-screen')).toBe(true);
      escape();
      expect(dialog().hasAttribute('data-fills-screen')).toBe(false);
      expect(onClose).not.toHaveBeenCalled();
      // Held down (the browser's "hold Esc to leave full screen"): nothing closes
      escape({ repeat: true });
      expect(onClose).not.toHaveBeenCalled();
      fireEvent.keyUp(dialog(), { key: 'Escape' });
      escape();
      expect(onClose).toHaveBeenCalledTimes(1);
      expect(exitFullscreen).not.toHaveBeenCalled();
      expect(requestFullscreen).not.toHaveBeenCalled();
    });

    it('where Escape can’t be kept, a press the browser takes to leave the page’s full screen only does that', () => {
      full = document.documentElement;
      const now = vi.spyOn(Date, 'now').mockReturnValue(1_000_000);
      const { onClose } = open();
      fireEvent.click(screen.getByLabelText('Full screen'));
      // The browser leaves full screen on the press, telling the page before or after the change
      escape();
      expect(onClose).not.toHaveBeenCalled();
      full = null;
      changed();
      escape();
      expect(onClose).not.toHaveBeenCalled();
      expect(dialog().hasAttribute('data-fills-screen')).toBe(false);
      // A press of its own later closes it
      now.mockReturnValue(1_002_000);
      escape();
      expect(onClose).toHaveBeenCalledTimes(1);
      expect(exitFullscreen).not.toHaveBeenCalled();
    });

    it('an Escape leaving the show’s own full screen leaves it open, and the show going leaves only its own full screen', () => {
      const now = vi.spyOn(Date, 'now').mockReturnValue(1_000_000);
      const { onClose } = open();
      fireEvent.click(screen.getByLabelText('Full screen'));
      expect(requestFullscreen).toHaveBeenCalledTimes(1);
      changed();
      expect(screen.getByLabelText('Leave full screen')).toBeTruthy();
      // The browser's press: the show stays, and the show doesn't leave full screen itself
      escape();
      expect(onClose).not.toHaveBeenCalled();
      expect(exitFullscreen).not.toHaveBeenCalled();
      full = null;
      changed();
      escape();
      expect(onClose).not.toHaveBeenCalled();
      now.mockReturnValue(1_002_000);
      escape();
      expect(onClose).toHaveBeenCalledTimes(1);

      // In its own full screen again, closed: it leaves that (the page wasn't full screen)
      fireEvent.click(screen.getByLabelText('Full screen'));
      changed();
      cleanup();
      expect(exitFullscreen).toHaveBeenCalledTimes(1);
    });
  });
});
