import { afterEach, describe, expect, it, vi } from 'vitest';
import { canShareFile, canShareImageSet, canShareImages, downloadImage, downloadImages, shareImage, shareImageSet, withSiteAddress } from '@/utils/shareCard/shareImage';
import { trackShare } from '@/utils/analytics/siteActions';
import { FULL_BUSINESS_URL } from '@/utils/constants/constants';

vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackShare: vi.fn() }));

const setNavigator = (name, value) => Object.defineProperty(navigator, name, { value, configurable: true });
afterEach(() => {
  delete navigator.canShare;
  delete navigator.share;
  vi.useRealTimers();
  vi.restoreAllMocks();
  trackShare.mockClear();
});

describe('canShareImages', () => {
  it('is false where the browser can’t share files', () => {
    expect(canShareImages()).toBe(false);
  });

  it('asks the browser about an image file', () => {
    const canShare = vi.fn(({ files }) => files[0] instanceof File && files[0].type === 'image/png');
    setNavigator('canShare', canShare);
    expect(canShareImages()).toBe(true);
    canShare.mockReturnValue(false);
    expect(canShareImages()).toBe(false);
    canShare.mockImplementation(() => {
      throw new TypeError('nope');
    });
    expect(canShareImages()).toBe(false);
  });
});

describe('canShareFile', () => {
  it('asks the browser about this very file, and is false where it can’t share files', () => {
    const blob = new Blob(['mp4'], { type: 'video/mp4' });
    expect(canShareFile(blob, 'reveal.mp4')).toBe(false);
    const canShare = vi.fn(({ files }) => files[0].name === 'reveal.mp4' && files[0].type === 'video/mp4');
    setNavigator('canShare', canShare);
    expect(canShareFile(blob, 'reveal.mp4')).toBe(true);
    expect(canShareFile(blob, 'other.mp4')).toBe(false);
    expect(canShareFile(null, 'reveal.mp4')).toBe(false);
    canShare.mockImplementation(() => {
      throw new TypeError('nope');
    });
    expect(canShareFile(blob, 'reveal.mp4')).toBe(false);
  });
});

// 23 Dec 2026, the user's wish: "include a url for the website. Just the sites url not theirs"
describe('withSiteAddress', () => {
  it('puts the site’s own address on a line under the words, trimmed', () => {
    expect(FULL_BUSINESS_URL).toBe('https://myplanetview.me');
    expect(withSiteAddress('  My 2026 in travel: 3 countries.  ')).toBe('My 2026 in travel: 3 countries.\nhttps://myplanetview.me');
  });

  it('is the address alone with no words', () => {
    expect(withSiteAddress('')).toBe(FULL_BUSINESS_URL);
    expect(withSiteAddress('   ')).toBe(FULL_BUSINESS_URL);
    expect(withSiteAddress(undefined)).toBe(FULL_BUSINESS_URL);
    expect(withSiteAddress(null)).toBe(FULL_BUSINESS_URL);
  });

  it('never adds it twice when the words have it already, however it’s written', () => {
    expect(withSiteAddress('Made on myplanetview.me')).toBe('Made on myplanetview.me');
    expect(withSiteAddress('See https://MyPlanetView.me')).toBe('See https://MyPlanetView.me');
  });

  it('a video and a set of stories take it too', async () => {
    const share = vi.fn().mockResolvedValue();
    setNavigator('share', share);
    await shareImage(new Blob(['mp4'], { type: 'video/mp4' }), { fileName: 'reveal.mp4', text: 'Our trip', method: 'video' });
    await shareImageSet(pictures, {});
    expect(share.mock.calls.map(([data]) => data.text)).toEqual([`Our trip\n${FULL_BUSINESS_URL}`, FULL_BUSINESS_URL]);
  });
});

describe('shareImage', () => {
  it('opens the share sheet with the picture as a file', async () => {
    const share = vi.fn().mockResolvedValue();
    setNavigator('share', share);
    const blob = new Blob(['png'], { type: 'image/png' });
    expect(await shareImage(blob, { fileName: 'map.png', title: 'My map', text: 'Look' })).toBe(true);
    const [{ files, title, text }] = share.mock.calls[0];
    expect(files[0].name).toBe('map.png');
    expect(files[0].type).toBe('image/png');
    // The site's address on a line under the words (23 Dec 2026, the user's wish)
    expect({ title, text }).toEqual({ title: 'My map', text: `Look\n${FULL_BUSINESS_URL}` });
    expect(trackShare).toHaveBeenCalledWith({ method: 'picture', contentType: 'card' });
  });

  // 10 Dec 2026, job 7: a story's picture counted as a story
  it('counts a story as one', async () => {
    setNavigator('share', vi.fn().mockResolvedValue());
    await shareImage(new Blob(['png'], { type: 'image/png' }), { fileName: 'map-story.png', contentType: 'story' });
    expect(trackShare).toHaveBeenCalledWith({ method: 'picture', contentType: 'story' });
  });

  // 10 Dec 2026, job 8: a travel video shared the same way, counted as one
  it('shares a video as a file of its own type, counted as a video', async () => {
    const share = vi.fn().mockResolvedValue();
    setNavigator('share', share);
    await shareImage(new Blob(['mp4'], { type: 'video/mp4' }), { fileName: 'reveal.mp4', contentType: 'video', method: 'video' });
    expect(share.mock.calls[0][0].files[0].type).toBe('video/mp4');
    expect(trackShare).toHaveBeenCalledWith({ method: 'video', contentType: 'video' });
  });

  it('gives false when the sheet is closed, and throws any other failure', async () => {
    const share = vi.fn().mockRejectedValueOnce(new DOMException('closed', 'AbortError')).mockRejectedValueOnce(new DOMException('no', 'NotAllowedError'));
    setNavigator('share', share);
    const blob = new Blob(['png']);
    expect(await shareImage(blob, { fileName: 'a.png' })).toBe(false);
    await expect(shareImage(blob, { fileName: 'a.png' })).rejects.toMatchObject({ name: 'NotAllowedError' });
    expect(share.mock.calls[0][0].files[0].type).toBe('image/png');
  });
});

describe('downloadImage', () => {
  it('saves the picture as a file, then lets its link go', () => {
    vi.useFakeTimers();
    vi.spyOn(URL, 'createObjectURL').mockReturnValue('blob:card');
    const revoke = vi.spyOn(URL, 'revokeObjectURL').mockImplementation(() => {});
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function () {
      expect(this.download).toBe('card.png');
      expect(this.getAttribute('href')).toBe('blob:card');
    });
    downloadImage(new Blob(['png']), 'card.png');
    expect(click).toHaveBeenCalledTimes(1);
    expect(document.querySelector('a')).toBeNull();
    vi.advanceTimersByTime(2000);
    expect(revoke).toHaveBeenCalledWith('blob:card');
  });
});

// 10 Dec 2026, job 7: a year's stories, shared or saved together
const pictures = [
  { blob: new Blob(['1'], { type: 'image/png' }), fileName: 'story-1.png' },
  { blob: new Blob(['2']), fileName: 'story-2.png' },
];

describe('canShareImageSet', () => {
  it('is false with nothing to share, or a browser that can’t share files', () => {
    expect(canShareImageSet(pictures)).toBe(false);
    setNavigator('canShare', vi.fn(() => true));
    expect(canShareImageSet([])).toBe(false);
    expect(canShareImageSet(null)).toBe(false);
  });

  it('asks the browser about every picture together, as PNG files', () => {
    const canShare = vi.fn(({ files }) => files.length === 2 && files.every((file) => file instanceof File && file.type === 'image/png'));
    setNavigator('canShare', canShare);
    expect(canShareImageSet(pictures)).toBe(true);
    expect(canShare.mock.calls[0][0].files.map((file) => file.name)).toEqual(['story-1.png', 'story-2.png']);
    canShare.mockImplementation(() => {
      throw new TypeError('too many');
    });
    expect(canShareImageSet(pictures)).toBe(false);
  });
});

describe('shareImageSet', () => {
  it('opens the share sheet with every picture in order, counted as stories', async () => {
    const share = vi.fn().mockResolvedValue();
    setNavigator('share', share);
    expect(await shareImageSet(pictures, { title: 'My 2025', text: 'My year' })).toBe(true);
    const [{ files, title, text }] = share.mock.calls[0];
    expect(files.map((file) => [file.name, file.type])).toEqual([
      ['story-1.png', 'image/png'],
      ['story-2.png', 'image/png'],
    ]);
    expect({ title, text }).toEqual({ title: 'My 2025', text: `My year\n${FULL_BUSINESS_URL}` });
    expect(trackShare).toHaveBeenCalledWith({ method: 'picture', contentType: 'story' });
  });

  it('gives false when the sheet is closed, and throws any other failure', async () => {
    setNavigator('share', vi.fn().mockRejectedValueOnce(new DOMException('closed', 'AbortError')).mockRejectedValueOnce(new DOMException('no', 'NotAllowedError')));
    expect(await shareImageSet(pictures, {})).toBe(false);
    await expect(shareImageSet(pictures, {})).rejects.toMatchObject({ name: 'NotAllowedError' });
    expect(trackShare).not.toHaveBeenCalled();
  });
});

describe('downloadImages', () => {
  it('saves each picture in turn, a moment apart', async () => {
    vi.useFakeTimers();
    vi.spyOn(URL, 'createObjectURL').mockReturnValue('blob:story');
    vi.spyOn(URL, 'revokeObjectURL').mockImplementation(() => {});
    const saved = [];
    vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function () {
      saved.push(this.download);
    });
    const done = downloadImages(pictures, { gapMs: 300 });
    expect(saved).toEqual(['story-1.png']);
    await vi.advanceTimersByTimeAsync(300);
    await done;
    expect(saved).toEqual(['story-1.png', 'story-2.png']);
  });
});
