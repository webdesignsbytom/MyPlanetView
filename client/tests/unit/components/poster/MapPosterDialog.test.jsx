import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import MapPosterDialog from '@/components/poster/MapPosterDialog';
import { posterPng, printablePixels } from '@/utils/poster/posterSizes';
import { ticketMapPictureCanvas } from '@/utils/pictures/ticketPictures';
import { TICKET_LOOK_KEY } from '@/utils/pictures/ticketLookChoice';
import { downloadImage } from '@/utils/shareCard/shareImage';
import useOffers from '@/hooks/useOffers';
import { trackKeepsakeMade } from '@/utils/analytics/siteActions';

// The canvas drawing is the ticket's own (ticketPictures.js); here it's a fake canvas that hands back a PNG
vi.mock('@/utils/poster/posterSizes', async (importOriginal) => ({
  ...(await importOriginal()),
  posterPng: vi.fn(),
  printablePixels: vi.fn(),
}));
vi.mock('@/utils/pictures/ticketPictures', async (importOriginal) => ({ ...(await importOriginal()), ticketMapPictureCanvas: vi.fn() }));
vi.mock('@/utils/shareCard/shareImage', () => ({ downloadImage: vi.fn() }));
vi.mock('@/hooks/useOffers', () => ({ default: vi.fn() }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackKeepsakeMade: vi.fn() }));

const POSTER = {
  title: 'Charlie & Alex’s travels',
  subtitle: '12 countries',
  highlight: ['FR'],
  stats: { countries: 12, continents: 3, countriesInWorld: 228 },
  splitUk: false,
  fileBase: 'charlie-alex',
};
const PNG = new Blob(['png'], { type: 'image/png' });
const fakeCanvas = () => ({ width: 1, height: 1, toBlob: (done) => done(PNG) });

const open = (poster = POSTER) => render(<MapPosterDialog poster={poster} onClose={vi.fn()} />);
const dialog = () => document.querySelector('[role="dialog"]');
const status = () => dialog().querySelector('[data-poster-status]');

beforeEach(() => {
  vi.clearAllMocks();
  window.localStorage.removeItem(TICKET_LOOK_KEY);
  ticketMapPictureCanvas.mockImplementation(async () => fakeCanvas());
  posterPng.mockResolvedValue(PNG);
  printablePixels.mockReturnValue({ width: 4961, height: 3508, dpi: 300 });
  useOffers.mockReturnValue({ offers: [], loading: false, error: null });
  URL.createObjectURL = vi.fn(() => 'blob:poster');
  URL.revokeObjectURL = vi.fn();
});

afterEach(() => {
  delete URL.createObjectURL;
  delete URL.revokeObjectURL;
});

describe('MapPosterDialog', () => {
  it('draws a preview after a moment, at the paper’s shape', async () => {
    open();
    expect(dialog().textContent).toContain('A poster of your map');
    expect(dialog().textContent).toContain('Drawing the preview…');
    const img = await waitFor(() => {
      const found = dialog().querySelector('[data-poster-preview]');
      if (!found) throw new Error('not yet');
      return found;
    });
    expect(img.getAttribute('src')).toBe('blob:poster');
    expect(img.getAttribute('alt')).toBe('The poster: Charlie & Alex’s travels, with your countries coloured in');
    // A3 landscape: 420 × 297 mm
    expect(ticketMapPictureCanvas).toHaveBeenLastCalledWith(
      expect.objectContaining({ look: 'navy', names: true, mapStyle: null, subtitle: POSTER.subtitle, wallpaper: null, width: 1200, height: 849 }),
    );
    // The map: the title, its numbers, its places
    const { map } = ticketMapPictureCanvas.mock.lastCall[0];
    expect(map).toEqual({ name: POSTER.title, stats: POSTER.stats, visits: [{ countryCode: 'FR' }], splitUk: false });
  });

  // 24 Dec 2026, the user's wish: the ticket, Navy, Cream or Admit one, and the share cards' map styles
  it('offers every paper size, a custom one and the wallpapers, the three tickets and the map styles, A3, Navy and the ticket’s own map first', () => {
    open();
    const size = screen.getByLabelText('Size');
    expect([...size.querySelectorAll('option')].map((o) => o.value)).toEqual(['A4', 'A3', 'A2', '70x50', 'custom', 'phone', 'desktop']);
    expect([...size.querySelectorAll('option')].slice(4).map((o) => o.textContent)).toEqual([
      'Custom size',
      'Phone wallpaper (1,290 × 2,796 pixels)',
      'Computer wallpaper (3,840 × 2,160 pixels)',
    ]);
    expect(size.value).toBe('A3');
    const style = screen.getByLabelText('Map style');
    const styles = [...style.querySelectorAll('option')].map((o) => o.textContent);
    expect(styles[0]).toBe('The ticket’s own');
    expect(styles).toContain('Classic atlas blue');
    expect(style.value).toBe('');
    const tickets = dialog().querySelector('[data-ticket-look-choice]');
    expect([...tickets.querySelectorAll('[data-ticket-look-option]')].map((o) => o.textContent)).toEqual(['Navy', 'Cream', 'Admit one']);
    expect(screen.getByLabelText('Navy').checked).toBe(true);
    expect(dialog().querySelector('[data-poster-custom-size]')).toBeNull();
    expect(screen.getByLabelText('Title').value).toBe(POSTER.title);
    expect(screen.getByLabelText('Name the countries on the ticket').checked).toBe(true);
  });

  it('redraws the preview with each choice', async () => {
    open();
    fireEvent.change(screen.getByLabelText('Size'), { target: { value: '70x50' } });
    fireEvent.click(screen.getByLabelText('Cream'));
    fireEvent.change(screen.getByLabelText('Map style'), { target: { value: 'blue-classic' } });
    fireEvent.change(screen.getByLabelText('Title'), { target: { value: 'Our world' } });
    fireEvent.click(screen.getByLabelText('Name the countries on the ticket'));
    await waitFor(() =>
      expect(ticketMapPictureCanvas).toHaveBeenLastCalledWith(
        expect.objectContaining({ map: expect.objectContaining({ name: 'Our world' }), look: 'cream', mapStyle: expect.objectContaining({ id: 'blue-classic' }), names: false, width: 1200, height: 857 }),
      ),
    );
  });

  // 14 Dec 2026, the user's wish: "we see the old one, a spinner and wait for it to load"
  it('keeps the old preview, dimmed under a spinner, while a new look draws, then shows the new one', async () => {
    let made = 0;
    URL.createObjectURL = vi.fn(() => `blob:poster-${++made}`);
    open();
    const first = await waitFor(() => {
      const found = dialog().querySelector('[data-poster-preview]');
      if (!found) throw new Error('not yet');
      return found;
    });
    expect(first.getAttribute('src')).toBe('blob:poster-1');
    expect(dialog().querySelector('[data-poster-redrawing]')).toBeNull();

    let finish;
    ticketMapPictureCanvas.mockImplementationOnce(() => new Promise((resolve) => (finish = () => resolve(fakeCanvas()))));
    fireEvent.click(screen.getByLabelText('Admit one'));
    // At once: the old picture, dimmed, and the spinner over it, said to screen readers
    const spinner = dialog().querySelector('[data-poster-redrawing]');
    expect(spinner.getAttribute('role')).toBe('status');
    expect(spinner.textContent).toContain('Drawing the new preview…');
    expect(dialog().querySelector('[data-poster-preview-box]').getAttribute('aria-busy')).toBe('true');
    const old = dialog().querySelector('[data-poster-preview]');
    expect(old.getAttribute('src')).toBe('blob:poster-1');
    expect(old.className).toContain('opacity-60');
    await waitFor(() => expect(ticketMapPictureCanvas).toHaveBeenLastCalledWith(expect.objectContaining({ look: 'window' })));
    // Still drawing: the old one's file is kept
    expect(dialog().querySelector('[data-poster-redrawing]')).not.toBeNull();
    expect(URL.revokeObjectURL).not.toHaveBeenCalled();

    finish();
    await waitFor(() => expect(dialog().querySelector('[data-poster-redrawing]')).toBeNull());
    const shown = dialog().querySelector('[data-poster-preview]');
    expect(shown.getAttribute('src')).toBe('blob:poster-2');
    expect(shown.className).not.toContain('opacity-60');
    // Revoked in an effect's clean-up, which React runs just after the new picture is in the page
    await waitFor(() => expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:poster-1'));
  });

  it('shows no spinner before the first preview, only its words', () => {
    open();
    expect(dialog().textContent).toContain('Drawing the preview…');
    expect(dialog().querySelector('[data-poster-redrawing]')).toBeNull();
  });

  // 14 Dec 2026, the user's wish: on a phone as big as the statistics panel it opens from
  it('takes the map panels’ box on phones', () => {
    open();
    expect(dialog().className).toContain('phone:h-full');
    expect(dialog().parentElement.className).toContain('p-3');
  });

  it('remembers the ticket chosen for next time', async () => {
    const { unmount } = open();
    fireEvent.click(screen.getByLabelText('Admit one'));
    expect(JSON.parse(window.localStorage.getItem(TICKET_LOOK_KEY))).toEqual({ poster: 'window' });
    unmount();
    open();
    expect(screen.getByLabelText('Admit one').checked).toBe(true);
    await waitFor(() => expect(ticketMapPictureCanvas).toHaveBeenLastCalledWith(expect.objectContaining({ look: 'window' })));
  });

  it('takes a custom size, starting as the size chosen before, wide or tall', async () => {
    open();
    fireEvent.change(screen.getByLabelText('Size'), { target: { value: 'custom' } });
    const width = screen.getByLabelText('Width (cm)');
    const height = screen.getByLabelText('Height (cm)');
    expect([width.value, height.value]).toEqual(['42', '29.7']);
    expect(width.getAttribute('inputmode')).toBe('decimal');
    expect(dialog().querySelector('[data-poster-custom-size]').textContent).toContain('Any size from 10 to 150 cm a side, wide or tall.');
    // A tall one: the preview's longer side is its height
    fireEvent.change(width, { target: { value: '30' } });
    fireEvent.change(height, { target: { value: '40' } });
    await waitFor(() => expect(ticketMapPictureCanvas).toHaveBeenLastCalledWith(expect.objectContaining({ width: 900, height: 1200 })));

    fireEvent.click(screen.getByText('Download the poster'));
    await waitFor(() => expect(downloadImage).toHaveBeenCalledWith(PNG, 'charlie-alex-poster-30x40cm.png'));
    expect(printablePixels).toHaveBeenCalledWith(expect.objectContaining({ id: 'custom', mm: [300, 400] }));
    expect(status().textContent).toBe('Saved: 4,961 × 3,508 pixels, 30 × 40 cm at 300 dpi.');
  });

  it('says what’s wrong with a custom size, and won’t make it', async () => {
    open();
    fireEvent.change(screen.getByLabelText('Size'), { target: { value: 'custom' } });
    await waitFor(() => expect(ticketMapPictureCanvas).toHaveBeenCalled());
    const drawn = ticketMapPictureCanvas.mock.calls.length;
    fireEvent.change(screen.getByLabelText('Width (cm)'), { target: { value: '500' } });
    const note = dialog().querySelector('[data-poster-custom-size] p');
    expect(note.textContent).toBe('Each side is 10 to 150 cm.');
    expect(note.className).toContain('text-status-critical');
    expect(screen.getByLabelText('Width (cm)').getAttribute('aria-invalid')).toBe('true');
    expect(screen.getByLabelText('Width (cm)').getAttribute('aria-describedby')).toBe(note.id);
    expect(screen.getByText('Download the poster').closest('button').disabled).toBe(true);
    // No preview is drawn for it
    await new Promise((resolve) => setTimeout(resolve, 500));
    expect(ticketMapPictureCanvas.mock.calls.length).toBe(drawn);
    fireEvent.change(screen.getByLabelText('Width (cm)'), { target: { value: '' } });
    expect(note.textContent).toBe('Type the width and the height in centimetres.');
  });

  it('downloads the print-size PNG with its file name and says what it saved', async () => {
    open();
    fireEvent.click(screen.getByText('Download the poster'));
    expect(status().textContent).toContain('Drawing your poster at print size');
    await waitFor(() => expect(downloadImage).toHaveBeenCalledWith(PNG, 'charlie-alex-poster-A3.png'));
    expect(printablePixels).toHaveBeenCalledWith(expect.objectContaining({ id: 'A3' }));
    expect(ticketMapPictureCanvas).toHaveBeenCalledWith(expect.objectContaining({ width: 4961, height: 3508 }));
    expect(posterPng).toHaveBeenCalledWith(expect.anything(), 300);
    expect(status().textContent).toBe('Saved: 4,961 × 3,508 pixels, A3 (42 × 29.7 cm) at 300 dpi.');
    expect(status().className).not.toContain('text-status-critical');
    // A keepsake made, counted once (job 4, 9 Dec 2026)
    expect(trackKeepsakeMade).toHaveBeenCalledTimes(1);
    expect(trackKeepsakeMade).toHaveBeenCalledWith('poster');
  });

  it('says when the browser could only manage fewer dots per inch', async () => {
    printablePixels.mockReturnValue({ width: 3307, height: 2339, dpi: 200 });
    open();
    fireEvent.click(screen.getByText('Download the poster'));
    await waitFor(() => expect(status().textContent).toContain('at 200 dpi (the most this browser can draw)'));
  });

  it('says why a poster too big for the browser couldn’t be made', async () => {
    printablePixels.mockReturnValue(null);
    open();
    fireEvent.change(screen.getByLabelText('Size'), { target: { value: '70x50' } });
    fireEvent.click(screen.getByText('Download the poster'));
    await waitFor(() => expect(status().textContent).toContain('This browser can’t draw a poster that big'));
    expect(status().className).toContain('text-status-critical');
    expect(downloadImage).not.toHaveBeenCalled();
    expect(trackKeepsakeMade).not.toHaveBeenCalled();
  });

  it('says when the preview couldn’t be drawn', async () => {
    ticketMapPictureCanvas.mockRejectedValue(new Error('no canvas'));
    open();
    expect((await screen.findByText('The preview couldn’t be drawn.')).getAttribute('role')).toBe('alert');
  });

  it('ends with the print partners, in its own words', () => {
    open();
    expect(dialog().querySelector('#print-them-heading').textContent).toBe('Have it printed');
    expect(dialog().textContent).toContain('Any print shop or photo printer’s website takes this file');
  });

  // 10 Dec 2026, job 7: the poster as a phone's or a computer's wallpaper
  describe('as a wallpaper', () => {
    it('draws a phone’s tall and says what it’s for, with no print partners', async () => {
      open();
      fireEvent.change(screen.getByLabelText('Size'), { target: { value: 'phone' } });
      await waitFor(() => expect(ticketMapPictureCanvas).toHaveBeenLastCalledWith(expect.objectContaining({ wallpaper: 'phone', width: 554, height: 1200 })));
      const note = dialog().querySelector('[data-poster-wallpaper-note]');
      expect(note.getAttribute('data-poster-wallpaper-note')).toBe('phone');
      expect(note.textContent).toContain('set it as your lock screen or home screen');
      expect(dialog().querySelector('#print-them-heading')).toBeNull();
      expect(dialog().querySelector('[data-poster-custom-size]')).toBeNull();
      // A wallpaper's names are the ticket's own: no choice about them
      expect(screen.queryByLabelText('Name the countries on the ticket')).toBeNull();
    });

    it('downloads a phone’s at its pixels, with no print resolution, and says so', async () => {
      printablePixels.mockReturnValue({ width: 1290, height: 2796, dpi: null });
      open();
      fireEvent.change(screen.getByLabelText('Size'), { target: { value: 'phone' } });
      fireEvent.click(screen.getByText('Download the wallpaper'));
      expect(status().textContent).toBe('Drawing your wallpaper at full size… this takes a moment.');
      await waitFor(() => expect(downloadImage).toHaveBeenCalledWith(PNG, 'charlie-alex-wallpaper-phone.png'));
      expect(printablePixels).toHaveBeenCalledWith(expect.objectContaining({ id: 'phone', px: [1290, 2796] }));
      expect(ticketMapPictureCanvas).toHaveBeenLastCalledWith(expect.objectContaining({ wallpaper: 'phone', width: 1290, height: 2796 }));
      expect(posterPng).toHaveBeenCalledWith(expect.anything(), null);
      expect(status().textContent).toBe('Saved: 1,290 × 2,796 pixels, for a phone’s screen.');
      expect(trackKeepsakeMade).toHaveBeenCalledWith('poster');
    });

    it('downloads a computer’s, as wide as a 4K screen', async () => {
      printablePixels.mockReturnValue({ width: 3840, height: 2160, dpi: null });
      open();
      fireEvent.change(screen.getByLabelText('Size'), { target: { value: 'desktop' } });
      expect(dialog().querySelector('[data-poster-wallpaper-note="desktop"]').textContent).toContain('desktop background');
      await waitFor(() => expect(ticketMapPictureCanvas).toHaveBeenLastCalledWith(expect.objectContaining({ wallpaper: 'desktop', width: 1200, height: 675 })));
      fireEvent.click(screen.getByText('Download the wallpaper'));
      await waitFor(() => expect(downloadImage).toHaveBeenCalledWith(PNG, 'charlie-alex-wallpaper-desktop.png'));
      expect(status().textContent).toBe('Saved: 3,840 × 2,160 pixels, for a computer’s screen.');
    });

    it('says when a wallpaper is too big for the browser', async () => {
      printablePixels.mockReturnValue(null);
      open();
      fireEvent.change(screen.getByLabelText('Size'), { target: { value: 'phone' } });
      fireEvent.click(screen.getByText('Download the wallpaper'));
      await waitFor(() => expect(status().textContent).toContain('This browser can’t draw a wallpaper that big'));
      expect(downloadImage).not.toHaveBeenCalled();
    });

    it('starts a custom size after a wallpaper as A3', () => {
      open();
      fireEvent.change(screen.getByLabelText('Size'), { target: { value: 'phone' } });
      fireEvent.change(screen.getByLabelText('Size'), { target: { value: 'custom' } });
      expect([screen.getByLabelText('Width (cm)').value, screen.getByLabelText('Height (cm)').value]).toEqual(['42', '29.7']);
      expect(dialog().querySelector('[data-poster-wallpaper-note]')).toBeNull();
      expect(screen.getByText('Download the poster')).toBeTruthy();
    });
  });
});
