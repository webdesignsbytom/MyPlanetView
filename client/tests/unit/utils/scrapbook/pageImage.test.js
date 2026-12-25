// Each scrapbook page as a picture to keep (utils/scrapbook/pageImage.js; 25 Dec 2026, the user's
// wish: "each scrapbook page should be downloadable as a image").
import { afterEach, describe, expect, it, vi } from 'vitest';
import { domToBlob } from 'modern-screenshot';
import { downloadPageImage, keepInPicture, PAGE_TEXTURES, pageImageName, pageImageScale } from '@/utils/scrapbook/pageImage';

vi.mock('modern-screenshot', () => ({ domToBlob: vi.fn(async () => new Blob(['png'], { type: 'image/png' })) }));

afterEach(() => {
  vi.restoreAllMocks();
  domToBlob.mockClear();
  document.body.innerHTML = '';
});

describe('pageImageName', () => {
  it('names the file after the page, in plain letters', () => {
    expect(pageImageName('Historic Centre of Lima')).toBe('scrapbook-historic-centre-of-lima.png');
    expect(pageImageName('Côte d’Ivoire')).toBe('scrapbook-cote-d-ivoire.png');
    expect(pageImageName('  Sagrada Família!  ')).toBe('scrapbook-sagrada-familia.png');
  });

  it('falls back to “page” for a name with no letters', () => {
    expect(pageImageName('')).toBe('scrapbook-page.png');
    expect(pageImageName(null)).toBe('scrapbook-page.png');
    expect(pageImageName('東京')).toBe('scrapbook-page.png');
  });
});

describe('pageImageScale', () => {
  it('is at least twice the page, three times at most, aiming at 1,600 pixels across', () => {
    expect(pageImageScale(1216)).toBe(2);
    expect(pageImageScale(640)).toBe(2.5);
    expect(pageImageScale(360)).toBe(3);
    expect(pageImageScale(0)).toBe(3);
  });
});

describe('keepInPicture', () => {
  it('leaves out a <picture>’s sources, keeping its <img> and everything else', () => {
    expect(keepInPicture(document.createElement('source'))).toBe(false);
    expect(keepInPicture(document.createElement('img'))).toBe(true);
    expect(keepInPicture(document.createTextNode('Peru'))).toBe(true);
  });
});

describe('downloadPageImage', () => {
  it('draws the page and saves it as a PNG named after it', async () => {
    const page = document.createElement('article');
    document.body.append(page);
    vi.spyOn(page, 'getBoundingClientRect').mockReturnValue({ width: 1216 });
    URL.createObjectURL = vi.fn(() => 'blob:page');
    URL.revokeObjectURL = vi.fn();
    const clicks = [];
    vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function click() {
      clicks.push({ href: this.getAttribute('href'), download: this.download, inPage: document.body.contains(this) });
    });

    await downloadPageImage(page, 'Machu Picchu');

    expect(domToBlob).toHaveBeenCalledTimes(1);
    const [drawn, options] = domToBlob.mock.calls[0];
    expect(drawn).toBe(page);
    expect(options).toMatchObject({ scale: 2, type: 'image/png', filter: keepInPicture });
    expect(clicks).toEqual([{ href: 'blob:page', download: 'scrapbook-machu-picchu.png', inPage: true }]);
    expect(document.querySelector('a')).toBeNull();
  });

  it('puts the page’s textures back as they were, even when the drawing fails', async () => {
    const page = document.createElement('article');
    for (const name of PAGE_TEXTURES) page.style.setProperty(name, 'url("data:image/svg+xml,%3Csvg/%3E")');
    document.body.append(page);
    const before = page.getAttribute('style');
    domToBlob.mockRejectedValueOnce(new Error('No picture'));
    await expect(downloadPageImage(page, 'Peru')).rejects.toThrow('No picture');
    expect(page.getAttribute('style')).toBe(before);
  });
});
