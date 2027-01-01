import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import PhotoAlbumViewer from '@/components/photos/PhotoAlbumViewer';
import VideoPlayer from '@/components/photos/VideoPlayer';
import useVideoSource from '@/hooks/useVideoSource';

vi.mock('@/components/plans/HouseSlotCard', () => ({
  default: ({ card, fill }) => <a data-house-card={card.house} data-fill={fill ? '' : undefined} href='/gifts' />,
}));
vi.mock('@/hooks/useVideoSource', () => ({
  default: vi.fn(),
  isHlsUrl: (url) => /\.m3u8(?:[?#]|$)/i.test(String(url || '')),
}));

// jsdom has no PointerEvent, so fireEvent would send a plain Event without the position
class FakePointerEvent extends MouseEvent {
  constructor(type, init = {}) {
    super(type, init);
    this.pointerType = init.pointerType ?? '';
  }
}

const album = [
  { id: 'a', caption: 'Sunrise over Angkor', displayUrl: '/d/a.jpg' },
  { id: 'b', countryCode: 'FR', displayUrl: '/d/b.jpg' },
  { id: 'c', displayUrl: '/d/c.jpg' },
];

describe('PhotoAlbumViewer', () => {
  beforeEach(() => vi.stubGlobal('PointerEvent', FakePointerEvent));

  const open = (props = {}) => {
    const onIndex = vi.fn();
    const onClose = vi.fn();
    render(<PhotoAlbumViewer photos={album} index={1} onIndex={onIndex} onClose={onClose} {...props} />);
    return { onIndex, onClose, dialog: document.querySelector('[role="dialog"]') };
  };

  it('is a full-screen dialog titled with the caption, else the country, else “Photo”', () => {
    const { dialog } = open({ index: 0 });
    expect(dialog.getAttribute('aria-modal')).toBe('true');
    expect(document.getElementById(dialog.getAttribute('aria-labelledby')).textContent).toBe('Sunrise over Angkor');
    expect(screen.getByAltText('Sunrise over Angkor').getAttribute('src')).toBe('/d/a.jpg');
  });

  it('names a photo with no caption by its country, and one with neither “Photo”', () => {
    const { dialog } = open();
    expect(dialog.querySelector('h2').textContent).toBe('France');
    expect(screen.getByText('Photo 2 of 3: France').getAttribute('role')).toBe('status');
  });

  // 15 Dec 2026, the user's wishes: a black background, the photo as big as it goes, the
  // buttons over it taking no row, their arrows gold
  it('fills the screen on black, the title and buttons over the photo', () => {
    const { dialog } = open();
    expect(dialog.className).toContain('bg-photo-stage');
    expect(dialog.className).toContain('grid-rows-[minmax(0,1fr)]');
    // One child in the grid's flow: the photo's stage; the rest float over it
    const inFlow = [...dialog.children].filter((el) => !/\babsolute\b|sr-only/.test(el.className));
    expect(inFlow).toHaveLength(1);
    expect(inFlow[0].querySelector('img')).toBeTruthy();
    expect(inFlow[0].className).not.toMatch(/\bp[xy]?-\d/);
    expect(dialog.querySelector('[data-photo-stage-top]').contains(dialog.querySelector('h2'))).toBe(true);
    for (const step of dialog.querySelectorAll('[data-photo-step]')) {
      expect(step.className).toContain('absolute');
      expect(step.className).toContain('[&_svg]:text-atlas-gold');
    }
  });

  // 21 Dec 2026, the user's report: photos full screen "keep seeming to try to resize after loading
  // … blurry or cropped or load a smaller version over the top"
  it('fills the screen from the start, the photo its own shape in it, its thumbnail in its place only until it loads', () => {
    const photos = [{ id: 'a', caption: 'Ha Long Bay', displayUrl: '/d/a.jpg', thumbUrl: '/t/a.jpg', width: 1200, height: 800 }];
    render(<PhotoAlbumViewer photos={photos} index={0} onIndex={() => {}} onClose={() => {}} />);
    const img = screen.getByAltText('Ha Long Bay');
    // Never sized by the picture as it arrives: the screen's whole cell, the picture contained in it
    for (const name of ['size-full', 'object-contain']) expect(img.className).toContain(name);
    expect(img.className).not.toMatch(/\bmax-[hw]-full\b/);
    expect(img.getAttribute('width')).toBe('1200');
    expect(img.getAttribute('src')).toBe('/d/a.jpg');
    expect(img.style.backgroundImage).toContain('/t/a.jpg');
    fireEvent.load(img);
    expect(img.style.backgroundImage).toBe('');
  });

  it('steps with the stamps over the photo, switched off at the ends', () => {
    const { onIndex } = open({ index: 0 });
    expect(screen.getByLabelText('Previous photo').disabled).toBe(true);
    fireEvent.click(screen.getByLabelText('Next photo'));
    expect(onIndex).toHaveBeenCalledWith(1);
  });

  it('steps with the arrow keys anywhere but in a video’s controls', () => {
    const { onIndex } = open();
    fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(onIndex).toHaveBeenLastCalledWith(2);
    fireEvent.keyDown(document, { key: 'ArrowLeft' });
    expect(onIndex).toHaveBeenLastCalledWith(0);
    fireEvent.keyDown(document, { key: 'ArrowRight', ctrlKey: true });
    expect(onIndex).toHaveBeenCalledTimes(2);
  });

  it('steps with a sideways swipe, not a mouse drag', () => {
    const { onIndex, dialog } = open();
    const stage = dialog.querySelector('img').parentElement;
    fireEvent.pointerDown(stage, { pointerType: 'mouse', clientX: 300, clientY: 100 });
    fireEvent.pointerUp(stage, { pointerType: 'mouse', clientX: 100, clientY: 100 });
    expect(onIndex).not.toHaveBeenCalled();
    fireEvent.pointerDown(stage, { pointerType: 'touch', clientX: 100, clientY: 100 });
    fireEvent.pointerUp(stage, { pointerType: 'touch', clientX: 300, clientY: 110 });
    expect(onIndex).toHaveBeenCalledWith(0);
  });

  it('loads the next page as the end comes near', () => {
    const onLoadMore = vi.fn();
    open({ index: 1, hasMore: true, onLoadMore });
    expect(onLoadMore).toHaveBeenCalled();
    expect(screen.getByText('Photo 2 of 3 or more: France')).toBeTruthy();
  });

  it('closes with its close stamp and with Escape', () => {
    const { onClose } = open();
    fireEvent.click(screen.getByLabelText('Close the photo'));
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.keyDown(document.querySelector('[role="dialog"]'), { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(2);
  });

  it('plays a ready video, and shows a still for one with no link yet', () => {
    const photos = [
      { id: 'v', kind: 'VIDEO', videoState: 'READY', videoUrl: '/v.m3u8', durationS: 30, displayUrl: '/v.jpg' },
      { id: 'w', kind: 'VIDEO', videoState: 'PROCESSING', thumbUrl: '/w.jpg', caption: 'Coming' },
    ];
    const { rerender } = render(<PhotoAlbumViewer photos={photos} index={0} onIndex={() => {}} onClose={() => {}} />);
    expect(document.querySelector('video').getAttribute('aria-label')).toBe('Video, 30 seconds');
    rerender(<PhotoAlbumViewer photos={photos} index={1} onIndex={() => {}} onClose={() => {}} />);
    expect(screen.getByAltText('Coming').getAttribute('src')).toBe('/w.jpg');
  });
});

describe('VideoPlayer', () => {
  it('says a video is being prepared, with “Check now”', () => {
    const onRefresh = vi.fn();
    render(<VideoPlayer photo={{ id: 'v', kind: 'VIDEO', videoState: 'PROCESSING' }} onRefresh={onRefresh} />);
    expect(screen.getByText('Getting this video ready')).toBeTruthy();
    fireEvent.click(screen.getByText('Check now'));
    expect(onRefresh).toHaveBeenCalled();
  });

  it('says a failed video couldn’t be prepared, with nothing to check', () => {
    render(<VideoPlayer photo={{ id: 'v', kind: 'VIDEO', videoState: 'FAILED' }} onRefresh={() => {}} />);
    expect(screen.getByText('This video couldn’t be prepared')).toBeTruthy();
    expect(screen.queryByText('Check now')).toBeNull();
  });

  it('plays a ready one from its link, over its poster frame', () => {
    render(<VideoPlayer photo={{ id: 'v', videoState: 'READY', videoUrl: '/v.m3u8', displayUrl: '/p.jpg', durationS: 90 }} />);
    const video = document.querySelector('video');
    expect(video.getAttribute('poster')).toBe('/p.jpg');
    expect(video.getAttribute('aria-label')).toBe('Video, 1 minute 30 seconds');
    expect(useVideoSource.mock.lastCall[1]).toBe('/v.m3u8');
  });

  // 25 Dec 2026, the user's wish: the browser's own controls faded away while it played
  it('has its own controls always under it, never the browser’s, and a click on the picture plays it', () => {
    render(<VideoPlayer photo={{ id: 'v', videoState: 'READY', videoUrl: '/v.m3u8', displayUrl: '/p.jpg', durationS: 90 }} />);
    const video = document.querySelector('video');
    expect(video.hasAttribute('controls')).toBe(false);
    expect(document.querySelector('[data-video-box] [data-video-controls]')).toBeTruthy();
    expect(document.querySelector('[data-video-time]').textContent).toBe('0:00 / 1:30');
    const play = vi.fn(() => Promise.resolve());
    Object.defineProperty(video, 'play', { value: play, configurable: true });
    fireEvent.click(video);
    expect(play).toHaveBeenCalled();
  });

  // 21 Dec 2026, the user's wish: no cream frame round a photo; the album viewer's photos have none
  it('plays in the album viewer on its black with no frame, as its photos', () => {
    render(<VideoPlayer photo={{ id: 'v', videoState: 'READY', videoUrl: '/v.m3u8', displayUrl: '/p.jpg' }} />);
    const classes = document.querySelector('video').className;
    expect(classes).toContain('bg-photo-stage');
    expect(classes).not.toMatch(/border|poster-cream/);
  });

  // 21 Dec 2026: a video with no size is 300 by 150 until its first frame, then jumped to its own
  it('has its own shape before it loads', () => {
    render(<VideoPlayer photo={{ id: 'v', videoState: 'READY', videoUrl: '/v.m3u8', displayUrl: '/p.jpg', width: 1920, height: 1080 }} />);
    const video = document.querySelector('video');
    expect(video.getAttribute('width')).toBe('1920');
    expect(video.getAttribute('height')).toBe('1080');
  });

  // 25 Dec 2026: in the photo viewer a big still pushed the words out of its area, unseen
  it('keeps the words saying it can’t play in sight in the photo viewer, and says why in the console', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    render(<VideoPlayer fill photo={{ id: 'v', videoState: 'READY', videoUrl: '/v.m3u8', displayUrl: '/p.jpg' }} />);
    act(() => useVideoSource.mock.lastCall[2]('hls.js: networkError manifestLoadError (HTTP 403)'));
    expect(warn).toHaveBeenCalledWith('[VideoPlayer] This video can’t play:', 'hls.js: networkError manifestLoadError (HTTP 403)');
    const box = document.querySelector('[data-video-failed]');
    expect(box.className).toContain('min-h-0');
    expect(box.className).toContain('grid-rows-[minmax(0,1fr)_auto]');
    expect(screen.getByText('This browser can’t play this video.')).toBeTruthy();
    warn.mockRestore();
  });

  it('offers a plain file to download when this browser can’t play it', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {});
    render(<VideoPlayer photo={{ id: 'v', videoState: 'READY', videoUrl: '/v.mp4' }} />);
    fireEvent.error(document.querySelector('video'));
    expect(warn).toHaveBeenCalled();
    warn.mockRestore();
    expect(screen.getByText('This browser can’t play this video.')).toBeTruthy();
    expect(screen.getByText('Download to watch').closest('a').getAttribute('href')).toBe('/v.mp4');
    expect(useVideoSource.mock.lastCall[1]).toBeNull();
  });

  it('suggests another browser for a stream it can’t play', () => {
    render(<VideoPlayer photo={{ id: 'v', videoState: 'READY', videoUrl: '/v.m3u8' }} />);
    // useVideoSource's own failure
    const fail = useVideoSource.mock.lastCall[2];
    act(() => fail());
    expect(screen.getByText('Try it in another browser, or on another device.')).toBeTruthy();
    expect(screen.queryByText('Download to watch')).toBeNull();
  });
});

// docs/adverts/PLACEMENTS.md (29 Dec 2026): our advert filling the screen between the album's photos
describe('PhotoAlbumViewer adverts', () => {
  beforeEach(() => vi.stubGlobal('PointerEvent', FakePointerEvent));

  function Album({ adverts }) {
    const [index, setIndex] = React.useState(0);
    return <PhotoAlbumViewer photos={album} index={index} onIndex={setIndex} adverts={adverts} onClose={() => {}} />;
  }
  const next = () => fireEvent.click(screen.getByLabelText('Next photo'));
  const previous = () => fireEvent.click(screen.getByLabelText('Previous photo'));

  it('fills the screen with our advert after every `every` photos, titled as ours, the steps still there', () => {
    render(<Album adverts={{ every: 2, cardAt: () => ({ house: 'gift' }) }} />);
    next();
    expect(screen.getByAltText('France')).toBeTruthy();
    next();
    const advert = document.querySelector('[data-album-advert] [data-house-card="gift"]');
    expect(advert.hasAttribute('data-fill')).toBe(true);
    expect(document.querySelector('[role="dialog"] h2').textContent).toBe('From My Planet View');
    // Shown by the advert itself, so the title is for screen readers only
    expect(document.querySelector('[role="dialog"] h2').className).toBe('sr-only');
    // Clear of the close stamp over the top and Back and Next over the foot
    expect(document.querySelector('[data-album-advert]').className).toEqual(expect.stringContaining('pt-16 pb-16'));
    expect(document.querySelector('[role="status"]').textContent).toBe('From My Planet View');
    expect(screen.queryByRole('img')).toBeNull();
    next();
    expect(document.querySelector('[data-album-advert]')).toBeNull();
    expect(document.querySelector('[role="dialog"] h2').textContent).toBe('Photo');
    previous();
    expect(document.querySelector('[data-album-advert]')).not.toBeNull();
    previous();
    expect(document.querySelector('[role="dialog"] h2').textContent).toBe('France');
  });

  it('steps past it with the arrow keys and a swipe too', () => {
    render(<Album adverts={{ every: 1, cardAt: () => ({ house: 'gift' }) }} />);
    fireEvent.keyDown(document, { key: 'ArrowRight' });
    expect(document.querySelector('[data-album-advert]')).not.toBeNull();
    const stage = document.querySelector('[data-album-advert]').parentElement;
    fireEvent(stage, new FakePointerEvent('pointerdown', { bubbles: true, clientX: 300, clientY: 100, pointerType: 'touch' }));
    fireEvent(stage, new FakePointerEvent('pointerup', { bubbles: true, clientX: 100, clientY: 100, pointerType: 'touch' }));
    expect(document.querySelector('[data-album-advert]')).toBeNull();
    expect(document.querySelector('[role="dialog"] h2').textContent).toBe('France');
  });

  it('has none without the gallery’s adverts', () => {
    render(<Album adverts={null} />);
    next();
    next();
    expect(document.querySelector('[data-album-advert]')).toBeNull();
    expect(document.querySelector('[role="dialog"] h2').textContent).toBe('Photo');
  });
});
