// A credits page photo full screen (src/components/credits/CreditPhotoViewer.jsx; 20 Dec 2026, the
// user's wish: "click a image to open it full screen"): on black, its name and credit under it,
// a small photo never drawn past twice its own size.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import CreditPhotoViewer from '@/components/credits/CreditPhotoViewer';
import { MAX_SCALE, viewerLimit } from '@/utils/credits/creditViewer';

const ITEM = {
  id: 'landmark:colosseum',
  name: 'Colosseum',
  word: 'Photo',
  author: 'FeaturedPics',
  licence: 'CC BY-SA 4.0',
  licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
  source: 'https://commons.wikimedia.org/wiki/File:Colosseo_2020.jpg',
  picture: { avif: '/m/colosseum-480.avif', webp: '/m/colosseum-480.webp', src: '/m/colosseum-480.webp', width: 480, height: 320 },
};

describe('viewerLimit', () => {
  it('keeps a photo of known size to twice its own size, and leaves one of unknown size free', () => {
    expect(MAX_SCALE).toBe(2);
    expect(viewerLimit({ width: 480, height: 320 })).toEqual({ maxWidth: '960px', maxHeight: '640px' });
    expect(viewerLimit({ src: '/a.jpg' })).toBeUndefined();
    expect(viewerLimit(null)).toBeUndefined();
  });
});

describe('CreditPhotoViewer', () => {
  it('shows the photo on black, its sources at the screen’s width, with its name and credit', () => {
    render(<CreditPhotoViewer item={ITEM} onClose={() => {}} />);
    const viewer = screen.getByRole('dialog', { name: 'Colosseum' });
    expect(viewer.parentElement).toBe(document.body);
    expect(viewer.getAttribute('aria-modal')).toBe('true');
    expect(viewer.className).toContain('bg-photo-stage');
    expect(viewer.hasAttribute('data-keep-navy')).toBe(true);
    const sources = [...viewer.querySelectorAll('source')];
    expect(sources.map((s) => [s.getAttribute('type'), s.getAttribute('srcset'), s.getAttribute('sizes')])).toEqual([
      ['image/avif', '/m/colosseum-480.avif', '100vw'],
      ['image/webp', '/m/colosseum-480.webp', '100vw'],
    ]);
    const photo = viewer.querySelector('[data-credit-viewer-photo]');
    expect(photo.style.maxWidth).toBe('960px');
    expect(photo.style.maxHeight).toBe('640px');
    const [author, licence] = viewer.querySelectorAll('[data-credit-line] a');
    expect(author.textContent).toBe('FeaturedPics (opens in a new tab)');
    expect(author.getAttribute('href')).toBe(ITEM.source);
    expect(author.getAttribute('target')).toBe('_blank');
    expect(licence.getAttribute('href')).toBe(ITEM.licenceUrl);
  });

  it('opens a row’s bigger copy where it shows a smaller one (the home page’s cards)', () => {
    const item = { ...ITEM, picture: { avif: '', webp: '', src: '/home/392-card.webp', full: '/home/392.jpg' } };
    render(<CreditPhotoViewer item={item} onClose={() => {}} />);
    const photo = screen.getByRole('dialog').querySelector('[data-credit-viewer-photo]');
    expect(photo.getAttribute('src')).toBe('/home/392.jpg');
    expect(photo.style.maxWidth).toBe('');
    expect(screen.getByRole('dialog').querySelectorAll('source')).toHaveLength(0);
  });

  it('closes on a press beside or on the photo, never on its credit', () => {
    const onClose = vi.fn();
    render(<CreditPhotoViewer item={ITEM} onClose={onClose} />);
    const viewer = screen.getByRole('dialog');
    fireEvent.click(viewer.querySelector('[data-credit-line]'));
    fireEvent.click(viewer.querySelector('h2'));
    expect(onClose).not.toHaveBeenCalled();
    fireEvent.click(viewer.querySelector('[data-credit-viewer-photo]'));
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.click(viewer);
    expect(onClose).toHaveBeenCalledTimes(2);
  });
});
