import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import RecapStories from '@/components/recap/RecapStories';
import { drawRecapStories } from '@/utils/recap/recapStories';
import { canShareImageSet, downloadImages, shareImageSet } from '@/utils/shareCard/shareImage';
import { TICKET_LOOK_KEY } from '@/utils/pictures/ticketLookChoice';

// "Your year as stories" (10 Dec 2026, job 7): the drawing is recapStories' own test's; here it
// hands back three pictures
vi.mock('@/utils/recap/recapStories', () => ({ drawRecapStories: vi.fn() }));
vi.mock('@/utils/shareCard/shareImage', () => ({ canShareImageSet: vi.fn(), shareImageSet: vi.fn(), downloadImages: vi.fn() }));

const OPTIONS = { recap: { year: 2025 }, map: { name: 'Our map' }, closeUp: false };
const story = (kind, label, n) => ({ kind, label, blob: new Blob([kind], { type: 'image/png' }), fileName: `my-planet-view-2025-story-${n}.png` });
const STORIES = [story('cover', 'the cover', 1), story('photos', 'the photos', 2), story('share', 'the year’s card', 3)];

const section = () => document.querySelector('[data-recap-stories]');
const shown = () =>
  waitFor(() => {
    if (section().getAttribute('data-recap-stories') !== 'ready') throw new Error('not yet');
    return section();
  });

beforeEach(() => {
  vi.clearAllMocks();
  window.localStorage.removeItem(TICKET_LOOK_KEY);
  drawRecapStories.mockResolvedValue(STORIES);
  canShareImageSet.mockReturnValue(false);
  shareImageSet.mockResolvedValue(true);
  downloadImages.mockResolvedValue();
  let n = 0;
  URL.createObjectURL = vi.fn(() => `blob:story-${(n += 1)}`);
  URL.revokeObjectURL = vi.fn();
});

afterEach(() => {
  delete URL.createObjectURL;
  delete URL.revokeObjectURL;
});

describe('RecapStories', () => {
  it('waits to be asked: a heading, what they are, and “Make my stories”', () => {
    render(<RecapStories options={OPTIONS} shareText='My 2025 in travel' />);
    expect(section().getAttribute('data-recap-stories')).toBe('idle');
    const heading = screen.getByText('Your year as stories');
    expect(section().getAttribute('aria-labelledby')).toBe(heading.id);
    // 24 Dec 2026, the user's decision: the photos' story shows three of the year's photos
    expect(section().textContent).toContain('three of your year’s photos');
    expect(section().textContent).not.toContain('never your photos');
    expect(screen.getByText('Make my stories')).toBeTruthy();
    expect(drawRecapStories).not.toHaveBeenCalled();
  });

  it('stretches “Make my stories” across the container', () => {
    render(<RecapStories options={OPTIONS} shareText='My 2025 in travel' />);
    const cell = section().querySelector('[data-recap-stories-make]');
    expect(cell.textContent).toContain('Make my stories');
    expect(cell.className).toBe('grid');
  });

  it('makes one picture a slide, each described, in order', async () => {
    render(<RecapStories options={OPTIONS} />);
    fireEvent.click(screen.getByText('Make my stories'));
    expect(section().getAttribute('data-recap-stories')).toBe('making');
    expect(screen.getByText('Making your stories…').className).toBe('sr-only');
    await shown();
    expect(drawRecapStories).toHaveBeenCalledWith({ ...OPTIONS, look: 'navy' });
    const list = screen.getByLabelText('Your stories');
    const pictures = [...list.querySelectorAll('img')];
    expect(pictures.map((img) => img.getAttribute('data-recap-story'))).toEqual(['cover', 'photos', 'share']);
    expect(pictures.map((img) => img.getAttribute('alt'))).toEqual(['Story 1 of 3: the cover', 'Story 2 of 3: the photos', 'Story 3 of 3: the year’s card']);
    expect(pictures.map((img) => img.getAttribute('src'))).toEqual(['blob:story-1', 'blob:story-2', 'blob:story-3']);
    expect(screen.queryByText('Make my stories')).toBeNull();
  });

  it('a browser that can’t share several files gets Save only, which saves them all', async () => {
    render(<RecapStories options={OPTIONS} />);
    fireEvent.click(screen.getByText('Make my stories'));
    await shown();
    expect(screen.queryByText('Share them')).toBeNull();
    // "Save" with its icon, named for screen readers (22 Dec 2026, the user's wish)
    const save = screen.getByLabelText('Save your stories');
    expect(save.textContent).toBe('Save');
    expect(save.querySelector('svg[aria-hidden="true"]')).toBeTruthy();
    fireEvent.click(save);
    // What happened, for screen readers only: no words under the buttons
    await waitFor(() => expect(screen.getByText('Saved 3 pictures to your downloads.').className).toBe('sr-only'));
    expect(downloadImages).toHaveBeenCalledWith([expect.objectContaining({ kind: 'cover', fileName: 'my-planet-view-2025-story-1.png' }), expect.anything(), expect.anything()]);
  });

  it('shares them together with the year’s words, and saves them when the share sheet refuses', async () => {
    canShareImageSet.mockReturnValue(true);
    render(<RecapStories options={OPTIONS} shareText='  My 2025 in travel  ' />);
    fireEvent.click(screen.getByText('Make my stories'));
    await shown();
    fireEvent.click(screen.getByText('Share them'));
    await waitFor(() => expect(shareImageSet).toHaveBeenCalled());
    const [pictures, words] = shareImageSet.mock.calls[0];
    expect(pictures.map((picture) => picture.kind)).toEqual(['cover', 'photos', 'share']);
    expect(words).toEqual({ title: 'My year in travel', text: 'My 2025 in travel' });
    expect(downloadImages).not.toHaveBeenCalled();

    shareImageSet.mockRejectedValueOnce(new DOMException('no', 'NotAllowedError'));
    fireEvent.click(screen.getByText('Share them'));
    await waitFor(() => expect(screen.getByText('Saved to your downloads instead.')).toBeTruthy());
    expect(downloadImages).toHaveBeenCalledTimes(1);
  });

  it('says why they couldn’t be made, and offers to try again', async () => {
    drawRecapStories.mockRejectedValueOnce(new Error('The picture couldn’t be made.'));
    render(<RecapStories options={OPTIONS} />);
    fireEvent.click(screen.getByText('Make my stories'));
    expect((await screen.findByRole('alert')).textContent).toBe('The picture couldn’t be made.');
    expect(section().getAttribute('data-recap-stories')).toBe('error');
    fireEvent.click(screen.getByText('Make my stories'));
    await shown();
    expect(screen.queryByRole('alert')).toBeNull();
  });

  it('lets the pictures go when it unmounts', async () => {
    const { unmount } = render(<RecapStories options={OPTIONS} />);
    fireEvent.click(screen.getByText('Make my stories'));
    await shown();
    unmount();
    expect(URL.revokeObjectURL.mock.calls.map(([url]) => url)).toEqual(['blob:story-1', 'blob:story-2', 'blob:story-3']);
  });

  // 24 Dec 2026, the user's wish: each picture on the ticket people pick, remembered
  it('offers the three tickets, Navy first, and draws the stories on the one chosen', async () => {
    render(<RecapStories options={OPTIONS} />);
    const choice = section().querySelector('[data-ticket-look-choice]');
    expect([...choice.querySelectorAll('[data-ticket-look-option]')].map((o) => o.textContent)).toEqual(['Navy', 'Cream', 'Admit one']);
    expect(screen.getByLabelText('Navy').checked).toBe(true);
    fireEvent.click(screen.getByLabelText('Cream'));
    fireEvent.click(screen.getByText('Make my stories'));
    await shown();
    expect(drawRecapStories).toHaveBeenLastCalledWith({ ...OPTIONS, look: 'cream' });
    expect(JSON.parse(window.localStorage.getItem(TICKET_LOOK_KEY))).toEqual({ stories: 'cream' });
  });

  it('draws them again on a new ticket once they’re made, and starts on the ticket kept', async () => {
    window.localStorage.setItem(TICKET_LOOK_KEY, JSON.stringify({ stories: 'window' }));
    render(<RecapStories options={OPTIONS} />);
    expect(screen.getByLabelText('Admit one').checked).toBe(true);
    fireEvent.click(screen.getByText('Make my stories'));
    await shown();
    expect(drawRecapStories).toHaveBeenLastCalledWith({ ...OPTIONS, look: 'window' });
    fireEvent.click(screen.getByLabelText('Navy'));
    await waitFor(() => expect(drawRecapStories).toHaveBeenLastCalledWith({ ...OPTIONS, look: 'navy' }));
    await shown();
    expect(drawRecapStories).toHaveBeenCalledTimes(2);
  });
});
