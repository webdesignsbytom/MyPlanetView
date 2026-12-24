import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render } from '@testing-library/react';
import VideoMakerDialog, { WEBM_NOTE } from '@/components/travelVideos/VideoMakerDialog';
import { makeTravelVideo } from '@/utils/travelVideos/makeTravelVideo';
import { canShareFile, downloadImage, shareImage } from '@/utils/shareCard/shareImage';
import { trackKeepsakeMade } from '@/utils/analytics/siteActions';
import { VIDEO_SECONDS_KEY } from '@/utils/travelVideos/videoLength';
import { TICKET_LOOK_KEY } from '@/utils/pictures/ticketLookChoice';

// The drawing and encoding are makeTravelVideo's own (its tests); here it answers as told
vi.mock('@/utils/travelVideos/makeTravelVideo', () => ({ makeTravelVideo: vi.fn() }));
vi.mock('@/utils/shareCard/shareImage', () => ({ canShareFile: vi.fn(), downloadImage: vi.fn(), shareImage: vi.fn() }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({ ...(await importOriginal()), trackKeepsakeMade: vi.fn() }));

const MAP = { id: 'm1', name: 'Charlie & Alex’s travels', visits: [] };
const MP4 = { blob: new Blob(['mp4'], { type: 'video/mp4' }), type: 'video/mp4', extension: 'mp4', webm: false, fileName: 'my-planet-view-map-reveal.mp4', seconds: 12 };

const open = (props = {}) => render(<VideoMakerDialog map={MAP} onClose={vi.fn()} {...props} />);
const dialog = () => document.querySelector('[data-video-maker]');
const button = (text) => [...dialog().querySelectorAll('button')].find((b) => b.textContent === text);
const kind = (id) => dialog().querySelector(`input[value="${id}"]`);
const note = () => dialog().querySelector('[data-video-note]').textContent;
const made = async () => vi.waitFor(() => {
  const found = dialog().querySelector('[data-video-made]');
  if (!found) throw new Error('not yet');
  return found;
});

beforeEach(() => {
  vi.clearAllMocks();
  makeTravelVideo.mockResolvedValue(MP4);
  canShareFile.mockReturnValue(false);
  URL.createObjectURL = vi.fn(() => 'blob:video');
  URL.revokeObjectURL = vi.fn();
});

afterEach(() => {
  delete URL.createObjectURL;
  delete URL.revokeObjectURL;
  window.localStorage.removeItem(VIDEO_SECONDS_KEY);
  window.localStorage.removeItem(TICKET_LOOK_KEY);
});

const look = (id) => dialog().querySelector(`[data-ticket-look-option="${id}"] input`);

describe('VideoMakerDialog', () => {
  it('offers the three videos, the reveal first, the slideshow only with photos', () => {
    open({ hasPhotos: false });
    expect(dialog().closest('[role="dialog"]').textContent).toContain('Make a video');
    expect(kind('reveal').checked).toBe(true);
    expect(kind('slideshow').disabled).toBe(true);
    expect(dialog().textContent).toContain('Add some photos to your map first.');
    expect(kind('passport').disabled).toBe(false);
  });

  it('makes the chosen video, shows it and saves it', async () => {
    open();
    fireEvent.click(kind('passport'));
    fireEvent.click(button('Make the video'));
    const section = await made();
    expect(makeTravelVideo).toHaveBeenCalledWith('passport', expect.objectContaining({ map: MAP, look: 'navy', seconds: undefined }));
    expect(section.dataset.videoMade).toBe('passport');
    expect(section.dataset.videoType).toBe('video/mp4');
    expect(section.querySelector('video[data-video-preview]').getAttribute('src')).toBe('blob:video');
    expect(section.querySelector('[data-video-webm]')).toBeNull();
    expect(trackKeepsakeMade).toHaveBeenCalledWith('video');
    // No share sheet for a video here: saving is the one button
    expect(button('Share')).toBeUndefined();
    fireEvent.click(button('Save the video'));
    expect(downloadImage).toHaveBeenCalledWith(MP4.blob, MP4.fileName);
    expect(note()).toBe(`Saved as ${MP4.fileName}.`);
    expect(button('Make it again')).toBeTruthy();
  });

  // 24 Dec 2026, the user's wish ("ship them to the live side replacing the old ones"): the
  // videos on the share cards' ticket, Navy, Cream or Admit one, remembered for each video
  it('draws it on the ticket chosen, remembered for each kind of video', async () => {
    const first = open();
    expect(dialog().querySelector('[data-ticket-look-choice]').dataset.ticketLookChoice).toBe('navy');
    fireEvent.click(look('window'));
    fireEvent.click(button('Make the video'));
    await made();
    expect(makeTravelVideo).toHaveBeenLastCalledWith('reveal', expect.objectContaining({ look: 'window' }));
    // Another ticket asks for the video again
    fireEvent.click(look('cream'));
    expect(button('Make the video')).toBeTruthy();
    // The passport keeps its own: navy until chosen
    fireEvent.click(kind('passport'));
    expect(dialog().querySelector('[data-ticket-look-choice]').dataset.ticketLookChoice).toBe('navy');
    fireEvent.click(kind('reveal'));
    expect(dialog().querySelector('[data-ticket-look-choice]').dataset.ticketLookChoice).toBe('cream');
    first.unmount();
    open();
    expect(dialog().querySelector('[data-ticket-look-choice]').dataset.ticketLookChoice).toBe('cream');
  });

  it('shares it with the phone’s share sheet where it takes a video', async () => {
    canShareFile.mockReturnValue(true);
    shareImage.mockResolvedValue(true);
    open();
    fireEvent.click(button('Make the video'));
    await made();
    await act(async () => fireEvent.click(button('Share')));
    expect(shareImage).toHaveBeenCalledWith(MP4.blob, expect.objectContaining({ fileName: MP4.fileName, title: MAP.name, contentType: 'video', method: 'video' }));
    expect(note()).toBe('Shared.');
    shareImage.mockRejectedValue(new Error('no'));
    await act(async () => fireEvent.click(button('Share')));
    expect(note()).toContain('save it, then post it');
  });

  it('says a WebM may be refused', async () => {
    makeTravelVideo.mockResolvedValue({ ...MP4, type: 'video/webm', extension: 'webm', webm: true, fileName: 'my-planet-view-map-reveal.webm' });
    open();
    fireEvent.click(button('Make the video'));
    expect((await made()).querySelector('[data-video-webm]').textContent).toBe(WEBM_NOTE);
  });

  it('shows how far it has got, and stops when asked', async () => {
    let progress;
    let signal;
    makeTravelVideo.mockImplementation((_, options) => {
      progress = options.onProgress;
      signal = options.signal;
      return new Promise(() => {});
    });
    open();
    fireEvent.click(button('Make the video'));
    await vi.waitFor(() => expect(progress).toBeTypeOf('function'));
    act(() => progress({ stage: 'photos', share: 0 }));
    expect(dialog().querySelector('[data-video-making]').textContent).toContain('Choosing your photos…');
    act(() => progress({ stage: 'drawing', share: 0.42 }));
    expect(dialog().querySelector('[role="progressbar"]').getAttribute('aria-valuenow')).toBe('42');
    expect(dialog().querySelector('[data-video-kinds]').disabled).toBe(true);
    fireEvent.click(button('Stop'));
    expect(signal.aborted).toBe(true);
    expect(note()).toBe('Stopped.');
    expect(button('Make the video')).toBeTruthy();
  });

  it('says why it couldn’t make one', async () => {
    makeTravelVideo.mockRejectedValue(new Error('Mark a country visited first: the video shows your map filling in.'));
    open();
    fireEvent.click(button('Make the video'));
    await vi.waitFor(() => expect(note()).toContain('Mark a country visited first'));
    expect(dialog().querySelector('[data-video-note]').getAttribute('role')).toBe('alert');
    expect(trackKeepsakeMade).not.toHaveBeenCalled();
  });

  it('asks for the tests’ short length when one is set', async () => {
    window.localStorage.setItem(VIDEO_SECONDS_KEY, '3');
    open();
    fireEvent.click(button('Make the video'));
    await made();
    expect(makeTravelVideo.mock.calls[0][1].seconds).toBe(3);
  });

  it('stops the work when the dialog closes', async () => {
    let signal;
    makeTravelVideo.mockImplementation((_, options) => {
      signal = options.signal;
      return new Promise(() => {});
    });
    const view = open();
    fireEvent.click(button('Make the video'));
    await vi.waitFor(() => expect(signal).toBeTruthy());
    view.unmount();
    expect(signal.aborted).toBe(true);
  });
});
