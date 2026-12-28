import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import ShareCardDialog from '@/components/shareCard/ShareCardDialog';
import ShareCardPreview from '@/components/shareCard/ShareCardPreview';
import { drawShareCard } from '@/utils/shareCard/drawShareCard';
import { drawTicketCard } from '@/utils/shareCard/ticketCards';

// The canvas drawing is drawShareCard's and ticketCards' own tests'; here it hands back a PNG blob
vi.mock('@/utils/shareCard/drawShareCard', () => ({ drawShareCard: vi.fn() }));
vi.mock('@/utils/shareCard/ticketCards', async (importOriginal) => ({ ...(await importOriginal()), drawTicketCard: vi.fn() }));

const CARD = {
  title: '2026 in travel',
  stats: [
    { value: 12, label: 'countries' },
    { value: 340, label: 'photos' },
  ],
  fileName: 'my-planet-view-2026.png',
  shareText: 'My 2026 in travel: 12 countries.',
};
const PNG = new Blob(['png'], { type: 'image/png' });

const setNavigator = (name, value) => Object.defineProperty(navigator, name, { value, configurable: true, writable: true });

let saved;

beforeEach(() => {
  vi.clearAllMocks();
  drawShareCard.mockResolvedValue(PNG);
  drawTicketCard.mockResolvedValue(PNG);
  URL.createObjectURL = vi.fn(() => 'blob:share-card');
  URL.revokeObjectURL = vi.fn();
  saved = [];
  // The download link's click: noted, not followed
  vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function click() {
    saved.push({ href: this.getAttribute('href'), download: this.download });
  });
});

afterEach(() => {
  window.sessionStorage.clear();
  window.localStorage.clear();
  delete navigator.canShare;
  delete navigator.share;
  delete URL.createObjectURL;
  delete URL.revokeObjectURL;
});

describe('ShareCardPreview', () => {
  it('draws the picture, then shows it with words for screen readers', async () => {
    render(<ShareCardPreview card={CARD} />);
    expect(screen.getByText('Making your picture…')).toBeTruthy();
    const img = await waitFor(() => {
      const found = document.querySelector('[data-share-card]');
      if (!found) throw new Error('not yet');
      return found;
    });
    expect(drawShareCard).toHaveBeenCalledWith({ ...CARD, format: 'post' });
    expect(img.getAttribute('src')).toBe('blob:share-card');
    expect(img.getAttribute('alt')).toBe('Your share card: 2026 in travel, 12 countries, 340 photos');
  });

  it('a browser that can’t share files gets Save only, which downloads the PNG by its name', async () => {
    render(<ShareCardPreview card={CARD} />);
    expect(screen.queryByText('Share')).toBeNull();
    const save = screen.getByText('Save picture').closest('button');
    expect(save.disabled).toBe(true);
    await waitFor(() => expect(save.disabled).toBe(false));
    fireEvent.click(save);
    expect(saved).toEqual([{ href: 'blob:share-card', download: 'my-planet-view-2026.png' }]);
    expect(screen.getByText('Saved to your downloads.')).toBeTruthy();
  });

  it('shares the picture as a file with its title and text', async () => {
    setNavigator('canShare', vi.fn(() => true));
    setNavigator('share', vi.fn().mockResolvedValue());
    render(<ShareCardPreview card={CARD} />);
    const share = screen.getByText('Share').closest('button');
    await waitFor(() => expect(share.disabled).toBe(false));
    fireEvent.click(share);
    await waitFor(() => expect(navigator.share).toHaveBeenCalled());
    const [{ files, title, text }] = navigator.share.mock.calls[0];
    expect(files[0].name).toBe('my-planet-view-2026.png');
    expect(files[0].type).toBe('image/png');
    expect(title).toBe('2026 in travel');
    // The site's address on a line under the words (23 Dec 2026, the user's wish)
    expect(text).toBe('My 2026 in travel: 12 countries.\nhttps://myplanetview.me');
    expect(saved).toEqual([]);
  });

  it('saves instead when sharing fails, and says so', async () => {
    setNavigator('canShare', vi.fn(() => true));
    setNavigator('share', vi.fn().mockRejectedValue(new Error('not allowed')));
    render(<ShareCardPreview card={CARD} />);
    const share = screen.getByText('Share').closest('button');
    await waitFor(() => expect(share.disabled).toBe(false));
    fireEvent.click(share);
    expect(await screen.findByText('Saved to your downloads instead.')).toBeTruthy();
    expect(saved[0].download).toBe('my-planet-view-2026.png');
  });

  it('closing the share sheet is not a failure: nothing is saved', async () => {
    setNavigator('canShare', vi.fn(() => true));
    setNavigator('share', vi.fn().mockRejectedValue(Object.assign(new Error('closed'), { name: 'AbortError' })));
    render(<ShareCardPreview card={CARD} />);
    const share = screen.getByText('Share').closest('button');
    await waitFor(() => expect(share.disabled).toBe(false));
    fireEvent.click(share);
    await waitFor(() => expect(navigator.share).toHaveBeenCalled());
    expect(saved).toEqual([]);
    expect(screen.queryByText(/Saved to your downloads/)).toBeNull();
  });

  it('says why the picture couldn’t be made', async () => {
    drawShareCard.mockRejectedValue(new Error('No canvas here.'));
    render(<ShareCardPreview card={CARD} />);
    expect((await screen.findByText('No canvas here.')).getAttribute('role')).toBe('alert');
    expect(screen.getByText('Save picture').closest('button').disabled).toBe(true);
  });

  // 25 Nov 2026, the user's wish: "a preview of the post"
  it('shows the post: the picture with its words under it, together', async () => {
    render(<ShareCardPreview card={CARD} />);
    const post = document.querySelector('[data-post-preview]');
    expect(post.getAttribute('aria-label')).toBe('Preview of your post');
    await waitFor(() => expect(post.querySelector('[data-share-card]')).toBeTruthy());
    const words = screen.getByLabelText('Words to go with it');
    expect(post.contains(words)).toBe(true);
    expect(words.value).toBe('My 2026 in travel: 12 countries.');
  });

  it('sends the words as they were changed', async () => {
    setNavigator('canShare', vi.fn(() => true));
    setNavigator('share', vi.fn().mockResolvedValue());
    render(<ShareCardPreview card={CARD} />);
    fireEvent.change(screen.getByLabelText('Words to go with it'), { target: { value: '  Twelve and counting!  ' } });
    const share = screen.getByText('Share').closest('button');
    await waitFor(() => expect(share.disabled).toBe(false));
    fireEvent.click(share);
    await waitFor(() => expect(navigator.share).toHaveBeenCalled());
    // The site's address added under them as it's sent, never into the box (23 Dec 2026)
    expect(navigator.share.mock.calls[0][0].text).toBe('Twelve and counting!\nhttps://myplanetview.me');
    expect(screen.getByLabelText('Words to go with it').value).toBe('  Twelve and counting!  ');
  });

  it('has no Copy words: the words go with Share (19 Dec 2026, the user’s wish)', () => {
    render(<ShareCardPreview card={CARD} />);
    expect(screen.queryByText('Copy words')).toBeNull();
    expect(screen.queryByText(/Copy/)).toBeNull();
  });

  it('a new card starts with its own words', () => {
    const { rerender } = render(<ShareCardPreview card={CARD} />);
    fireEvent.change(screen.getByLabelText('Words to go with it'), { target: { value: 'Changed.' } });
    rerender(<ShareCardPreview card={{ ...CARD, shareText: 'Another card.' }} />);
    expect(screen.getByLabelText('Words to go with it').value).toBe('Another card.');
  });

  it('lets the old picture go when it unmounts', async () => {
    const { unmount } = render(<ShareCardPreview card={CARD} />);
    await waitFor(() => expect(document.querySelector('[data-share-card]')).toBeTruthy());
    unmount();
    expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:share-card');
  });
});

// 10 Dec 2026, job 7: a post's shape or a story's
describe('ShareCardPreview’s shape', () => {
  const shownCard = () =>
    waitFor(() => {
      const found = document.querySelector('[data-share-card]');
      if (!found) throw new Error('not yet');
      return found;
    });

  it('offers a post and a story, a post to start with', async () => {
    render(<ShareCardPreview card={CARD} />);
    const choice = document.querySelector('[data-card-format-choice]');
    expect(choice.querySelector('legend').textContent).toBe('Shape');
    const post = screen.getByLabelText(/^Post/);
    const story = screen.getByLabelText(/^Story/);
    expect(post.checked).toBe(true);
    expect(story.checked).toBe(false);
    // Just the two names: nothing said about what each is for (19 Dec 2026, the user's wish)
    expect(choice.textContent).toBe('ShapePostStory');
    expect((await shownCard()).getAttribute('data-card-format')).toBe('post');
  });

  // 19 Dec 2026, the user's design: the site's choice buttons, blue, the chosen one burgundy
  it('draws Post and Story as the site’s buttons, the chosen one burgundy', () => {
    render(<ShareCardPreview card={CARD} />);
    const option = (id) => document.querySelector(`[data-card-format-option="${id}"]`);
    expect(option('post').className).toContain('btn-poster');
    expect(option('story').className).toContain('btn-paper');
    // The radio is hidden in its button: the button is what's pressed
    expect(option('post').querySelector('input[type="radio"]').className).toContain('sr-only');
    fireEvent.click(screen.getByLabelText(/^Story/));
    expect(option('story').className).toContain('btn-poster');
    expect(option('post').className).toContain('btn-paper');
  });

  it('keeps the picture’s frame in its shape while it’s drawn, so nothing moves as it arrives', async () => {
    render(<ShareCardPreview card={CARD} />);
    const frame = document.querySelector('[data-share-frame]');
    expect(frame.getAttribute('data-share-frame')).toBe('post');
    expect(frame.className).toContain('aspect-[4/5]');
    expect(frame.textContent).toBe('Making your picture…');
    await shownCard();
    fireEvent.click(screen.getByLabelText(/^Story/));
    expect(document.querySelector('[data-share-frame]').className).toContain('aspect-[9/16]');
  });

  it('draws a story when chosen, saves it under its own name, and keeps the choice for the visit', async () => {
    const { unmount } = render(<ShareCardPreview card={CARD} />);
    await shownCard();
    fireEvent.click(screen.getByLabelText(/^Story/));
    // The post's picture goes at once: nothing to save until the story is drawn
    expect(document.querySelector('[data-share-card]')).toBeNull();
    expect(screen.getByText('Save picture').closest('button').disabled).toBe(true);
    const img = await shownCard();
    expect(img.getAttribute('data-card-format')).toBe('story');
    expect(drawShareCard).toHaveBeenLastCalledWith({ ...CARD, format: 'story' });
    fireEvent.click(screen.getByText('Save picture'));
    expect(saved.at(-1)).toEqual({ href: 'blob:share-card', download: 'my-planet-view-2026-story.png' });
    expect(window.sessionStorage.getItem('mpv:shareCardFormat')).toBe('story');
    unmount();
    // The next picture opens as a story
    render(<ShareCardPreview card={CARD} />);
    expect(screen.getByLabelText(/^Story/).checked).toBe(true);
    await waitFor(() => expect(drawShareCard).toHaveBeenLastCalledWith({ ...CARD, format: 'story' }));
  });

  it('shares a story as a file of its own name, and choosing the same shape again draws nothing new', async () => {
    setNavigator('canShare', vi.fn(() => true));
    setNavigator('share', vi.fn().mockResolvedValue());
    render(<ShareCardPreview card={CARD} />);
    await shownCard();
    fireEvent.click(screen.getByLabelText(/^Post/));
    expect(drawShareCard).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByLabelText(/^Story/));
    await waitFor(() => expect(document.querySelector('[data-card-format="story"]')).toBeTruthy());
    fireEvent.click(screen.getByText('Share'));
    await waitFor(() => expect(navigator.share).toHaveBeenCalled());
    expect(navigator.share.mock.calls[0][0].files[0].name).toBe('my-planet-view-2026-story.png');
  });
});

describe('ShareCardDialog', () => {
  it('is a dialog over the page with its title, the note and the preview', async () => {
    const onClose = vi.fn();
    render(<ShareCardDialog card={CARD} onClose={onClose} />);
    const dialog = document.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain('Share a picture of your map');
    expect(dialog.textContent).toContain('Never your photos');
    await waitFor(() => expect(dialog.querySelector('[data-share-card]')).toBeTruthy());
  });

  it('takes its own title', () => {
    render(<ShareCardDialog card={CARD} title='Share your year' onClose={() => {}} />);
    expect(document.querySelector('[role="dialog"]').textContent).toContain('Share your year');
  });

  // 19 Dec 2026, the user's design: "do like we do on the country page with the lighter blue"
  it('heads a picture as a country’s ticket is headed: a lighter strip with its title and line, the gold rule under it', () => {
    const medal = { ...CARD, dialogTitle: 'Share your medal', dialogIntro: 'Share your travel medal on Instagram, WhatsApp or anywhere.' };
    render(<ShareCardDialog card={medal} onClose={() => {}} />);
    const dialog = document.querySelector('[role="dialog"]');
    const heading = dialog.querySelector('[data-share-heading]');
    const title = heading.querySelector('h2');
    expect(title.textContent).toBe('Share your medal');
    expect(dialog.getAttribute('aria-labelledby')).toBe(title.id);
    expect(heading.textContent).toContain('Share your travel medal on Instagram, WhatsApp or anywhere.');
    expect(heading.querySelector('header').className).toContain('paper-aged');
    expect(title.className).toContain('uppercase');
    expect(heading.querySelector('[data-share-heading-rule]').className).toContain('atlas-rule');
    // No compass star between two lines
    expect(heading.querySelector('svg')).toBeNull();
    // No title strip: the close stamp alone in the corner
    expect(dialog.querySelector('[data-modal-close]')).toBeTruthy();
    expect(dialog.className).toContain('max-w-md');
  });

  // 21 Dec 2026, the user's report: the link's dialog headed as a picture's
  it('a link is headed as a picture is: its title and words on the lighter strip', () => {
    render(<ShareCardDialog link={{ url: 'https://example.com/x', message: 'Look' }} onClose={() => {}} />);
    const dialog = document.querySelector('[role="dialog"]');
    const heading = dialog.querySelector('[data-share-heading]');
    expect(heading.querySelector('h2').textContent).toBe('Share the link');
    expect(dialog.getAttribute('aria-labelledby')).toBe(heading.querySelector('h2').id);
    expect(heading.textContent).toContain('Choose how to send it.');
    expect(dialog.querySelector('[data-modal-close]')).toBeTruthy();
  });
});

// 19 Dec 2026, the user's design: Share across, Save picture under it
describe('ShareCardPreview’s buttons', () => {
  it('with a share sheet: Share across the card, the blue Save picture under it', () => {
    setNavigator('canShare', vi.fn(() => true));
    setNavigator('share', vi.fn().mockResolvedValue());
    render(<ShareCardPreview card={CARD} />);
    const buttons = [...document.querySelector('[data-share-actions]').querySelectorAll('button')];
    expect(buttons.map((b) => b.textContent)).toEqual(['Share', 'Save picture']);
    expect(buttons[0].className).toContain('btn-poster');
    expect(buttons[1].className).toContain('btn-paper');
  });

  it('without one, Save picture alone, the burgundy one', () => {
    render(<ShareCardPreview card={CARD} />);
    const buttons = [...document.querySelector('[data-share-actions]').querySelectorAll('button')];
    expect(buttons.map((b) => b.textContent)).toEqual(['Save picture']);
    expect(buttons[0].className).toContain('btn-poster');
  });

  it('the words have a pencil to say they can be changed, and are named for screen readers', () => {
    render(<ShareCardPreview card={CARD} />);
    const words = screen.getByLabelText('Words to go with it');
    expect(words.parentElement.querySelector('[data-words-pencil]').getAttribute('aria-hidden')).toBe('true');
  });

  it('without split, the picture keeps its height on every screen', () => {
    render(<ShareCardPreview card={CARD} />);
    const frame = document.querySelector('[data-share-frame]');
    expect(frame.className).toContain('h-[clamp(11rem,calc(100dvh-34rem),20rem)]');
    expect(frame.className.split(' ')).not.toContain('w-full');
  });

  it('without split, the words are in the post and nothing is beside it', () => {
    render(
      <ShareCardPreview card={CARD} options={<p data-test-options=''>Choice</p>}>
        <p data-test-more=''>More</p>
      </ShareCardPreview>,
    );
    const outer = document.querySelector('[data-share-picture]');
    expect(outer.hasAttribute('data-share-split')).toBe(false);
    expect(outer.className).not.toContain('md:grid-cols');
    expect(document.querySelector('[data-post-preview]').contains(screen.getByLabelText('Words to go with it'))).toBe(true);
    expect(document.querySelector('[data-share-side]')).toBeNull();
    // The options above the picture, the rest after the buttons
    const parts = [...outer.children].map((el) => el.getAttribute('aria-label') || Object.keys(el.dataset)[0]);
    expect(parts).toEqual(['testOptions', 'Preview of your post', 'shareActions', 'testMore']);
  });
});

// 22 Dec 2026, the user's wish for the year recap's share slide
describe('ShareCardPreview split', () => {
  const renderSplit = () =>
    render(
      <ShareCardPreview card={CARD} split options={<p data-test-options=''>Choice</p>}>
        <p data-test-more=''>More</p>
      </ShareCardPreview>,
    );

  it('Share and Save picture side by side, one size', () => {
    setNavigator('canShare', vi.fn(() => true));
    setNavigator('share', vi.fn().mockResolvedValue());
    renderSplit();
    const actions = document.querySelector('[data-share-actions]');
    expect(actions.className).toContain('grid-cols-2');
    const buttons = [...actions.querySelectorAll('button')];
    // "Save" with its icon, like the stories' Save, still "Save picture" to a screen reader
    expect(buttons.map((b) => b.textContent)).toEqual(['Share', 'Save']);
    expect(buttons[1].getAttribute('aria-label')).toBe('Save picture');
    expect(buttons[1].querySelector('svg[aria-hidden="true"]')).toBeTruthy();
    expect(buttons[1].className).toContain('btn-paper');
    // Neither is the small size: buttons in a row share one
    expect(buttons[0].className).toContain('[--btn-size:1.125rem]');
    expect(buttons[1].className).toContain('[--btn-size:1.125rem]');
    // What happened, for screen readers only: no words under the buttons
    expect(actions.querySelector('[data-share-note]').className).toBe('sr-only');
  });

  it('without a share sheet, Save alone across, and what it did for screen readers only', async () => {
    renderSplit();
    const actions = document.querySelector('[data-share-actions]');
    expect(actions.className).not.toContain('grid-cols-2');
    expect([...actions.querySelectorAll('button')].map((b) => b.textContent)).toEqual(['Save']);
    const save = screen.getByLabelText('Save picture');
    await waitFor(() => expect(save.disabled).toBe(false));
    fireEvent.click(save);
    expect(saved).toEqual([{ href: 'blob:share-card', download: 'my-planet-view-2026.png' }]);
    expect(screen.getByText('Saved to your downloads.').className).toBe('sr-only');
  });

  it('the picture and its shape on the left on a wide screen, the rest on the right in order', () => {
    renderSplit();
    const outer = document.querySelector('[data-share-picture]');
    expect(outer.hasAttribute('data-share-split')).toBe(true);
    expect(outer.className).toContain('md:grid-cols-[18rem_minmax(0,1fr)]');
    const post = document.querySelector('[data-post-preview]');
    expect(post.className).toContain('md:grid-rows-[minmax(20rem,1fr)_auto]');
    const frame = post.querySelector('[data-share-slot] [data-share-frame]');
    expect(frame.className).toContain('md:h-[var(--fit-h,20rem)]');
    // On a phone as wide as it can be, its height from its shape ("full width on phones")
    expect(frame.className).toContain('w-full h-auto');
    expect(frame.className).not.toContain('h-[clamp(');
    expect(post.querySelector('[data-card-format-choice]')).toBeTruthy();
    expect(post.contains(screen.getByLabelText('Words to go with it'))).toBe(false);
    const side = document.querySelector('[data-share-side]');
    expect([...outer.children]).toEqual([post, side]);
    const parts = [...side.children].map((el) => Object.keys(el.dataset)[0] || (el.querySelector('textarea') ? 'words' : ''));
    expect(parts).toEqual(['testOptions', 'words', 'shareActions', 'testMore']);
  });

  // The same day, the user's wish: "lets fill the space available"
  it('the picture fills the room above Post and Story, in its shape, as the room changes', () => {
    const observers = [];
    const original = window.ResizeObserver;
    window.ResizeObserver = class {
      constructor(callback) {
        this.callback = callback;
        observers.push(this);
      }
      observe() {}
      disconnect() {}
    };
    const room = { width: 288, height: 400 };
    const size = (name) => ({ configurable: true, get: () => room[name] });
    try {
      renderSplit();
      const slot = document.querySelector('[data-share-slot]');
      Object.defineProperty(slot, 'clientWidth', size('width'));
      Object.defineProperty(slot, 'clientHeight', size('height'));
      const frame = slot.querySelector('[data-share-frame]');
      const fitted = () => [frame.style.getPropertyValue('--fit-w'), frame.style.getPropertyValue('--fit-h')];
      // A post (4:5) in a 288 × 400 room: as wide as the room
      observers.at(-1).callback();
      expect(fitted()).toEqual(['288px', '360px']);
      // A shorter room: as tall as it
      room.height = 300;
      observers.at(-1).callback();
      expect(fitted()).toEqual(['240px', '300px']);
      // A story (9:16): measured again for its shape
      fireEvent.click(screen.getByLabelText('Story'));
      room.height = 400;
      observers.at(-1).callback();
      expect(fitted()).toEqual(['225px', '400px']);
      expect(frame.className).toContain('md:w-[var(--fit-w,11.25rem)]');
    } finally {
      window.ResizeObserver = original;
    }
  });
});

// The designs (22 Dec 2026, the user's wish: "people will have the option of which one they
// share… shows the first image and there are arrows to switch to the next one… save their
// preference… for each share option it loads the previous style first"; and a map style "if a
// share card has a map on it")
describe('ShareCardPreview’s designs', () => {
  const MAP_CARD = { ...CARD, kind: 'map', title: 'Our map', fileName: 'my-planet-view-map.png' };
  const MEDAL_CARD = { ...CARD, kind: 'medal', title: 'Malta', medal: 'silver' };
  const shownCard = () =>
    waitFor(() => {
      const found = document.querySelector('[data-share-card]');
      if (!found) throw new Error('not yet');
      return found;
    });
  const designShown = () => document.querySelector('[data-card-design-name]').textContent;

  // The map card's designs are the bigger map's three: the boxed map's deleted at the user's word
  // (29 Dec 2026, "dont use the orginals anywhere and delete them")
  it('draws a card with a kind in its first design, the arrows going through the rest and round', async () => {
    render(<ShareCardPreview card={MAP_CARD} />);
    const img = await shownCard();
    expect(drawTicketCard).toHaveBeenCalledWith({ ...MAP_CARD, design: 'ticketNavyOpen', format: 'post', mapStyle: null });
    expect(drawShareCard).not.toHaveBeenCalled();
    expect(img.getAttribute('data-card-design')).toBe('ticketNavyOpen');
    expect(designShown()).toBe('Design 1 of 3: Navy ticket');
    // The site's photo arrows, on the picture's sides
    expect(screen.getByLabelText('Previous design').className).toContain('btn-paper');
    expect(document.querySelector('[data-card-design-arrow="back"]').className).toContain('left-1.5');
    expect(document.querySelector('[data-card-design-arrow="next"]').className).toContain('right-1.5');

    fireEvent.click(screen.getByLabelText('Next design'));
    // Nothing to share or save until it's drawn
    expect(document.querySelector('[data-share-card]')).toBeNull();
    await waitFor(() => expect(document.querySelector('[data-card-design="ticketCreamOpen"]')).toBeTruthy());
    expect(designShown()).toBe('Design 2 of 3: Cream ticket');
    fireEvent.click(screen.getByLabelText('Previous design'));
    fireEvent.click(screen.getByLabelText('Previous design'));
    await waitFor(() => expect(document.querySelector('[data-card-design="ticketWindowOpen"]')).toBeTruthy());
    expect(designShown()).toBe('Design 3 of 3: Admit one ticket');
  });

  it('keeps the design chosen for that kind of card, and offers it first next time', async () => {
    const { unmount } = render(<ShareCardPreview card={MAP_CARD} />);
    await shownCard();
    fireEvent.click(screen.getByLabelText('Next design'));
    fireEvent.click(screen.getByLabelText('Next design'));
    await waitFor(() => expect(document.querySelector('[data-card-design="ticketWindowOpen"]')).toBeTruthy());
    expect(JSON.parse(window.localStorage.getItem('mpv:shareCardDesigns'))).toEqual({ map: { design: 'ticketWindowOpen', mapStyle: null } });
    unmount();
    drawTicketCard.mockClear();
    render(<ShareCardPreview card={MAP_CARD} />);
    await shownCard();
    expect(drawTicketCard).toHaveBeenCalledWith(expect.objectContaining({ design: 'ticketWindowOpen' }));
    expect(designShown()).toBe('Design 1 of 3: Admit one ticket');
    // The rest after it, in their order
    fireEvent.click(screen.getByLabelText('Next design'));
    await waitFor(() => expect(document.querySelector('[data-card-design="ticketNavyOpen"]')).toBeTruthy());
  });

  it('starts on the bigger map’s navy for someone who last shared a deleted design', async () => {
    window.localStorage.setItem('mpv:shareCardDesigns', JSON.stringify({ map: { design: 'ticketCream', mapStyle: null } }));
    render(<ShareCardPreview card={MAP_CARD} />);
    await shownCard();
    expect(drawTicketCard).toHaveBeenCalledWith(expect.objectContaining({ design: 'ticketNavyOpen' }));
    expect(drawTicketCard).not.toHaveBeenCalledWith(expect.objectContaining({ design: 'ticketCream' }));
    expect(designShown()).toBe('Design 1 of 3: Navy ticket');
  });

  it('each kind of card keeps its own', async () => {
    window.localStorage.setItem('mpv:shareCardDesigns', JSON.stringify({ map: { design: 'ticketCreamOpen', mapStyle: null } }));
    render(<ShareCardPreview card={MEDAL_CARD} />);
    await shownCard();
    expect(drawTicketCard).toHaveBeenCalledWith(expect.objectContaining({ kind: 'medal', design: 'ticketNavyMap' }));
  });

  it('offers the map styles under Post and Story when the design has a map, and keeps the one chosen', async () => {
    const { unmount } = render(<ShareCardPreview card={MAP_CARD} />);
    await shownCard();
    const select = screen.getByLabelText('Map style');
    expect(select.className).toContain('app-select');
    expect(select.value).toBe('');
    const options = [...select.querySelectorAll('option')].map((option) => option.textContent);
    expect(options).toHaveLength(13);
    expect(options[0]).toBe('Map: the design’s own');
    expect(options).toContain('Map: Sepia chart');
    // Under Post and Story, and the picture a little shorter to make room
    const choices = document.querySelector('[data-card-format-choice]');
    expect(choices.nextElementSibling.getAttribute('data-card-map-style-choice')).toBe('');
    expect(document.querySelector('[data-share-frame]').className).toContain('h-[clamp(11rem,calc(100dvh-37rem),20rem)]');

    fireEvent.change(select, { target: { value: 'sepia' } });
    await waitFor(() => expect(document.querySelector('[data-card-map-style="sepia"]')).toBeTruthy());
    expect(drawTicketCard).toHaveBeenLastCalledWith(expect.objectContaining({ design: 'ticketNavyOpen', mapStyle: 'sepia' }));
    expect(JSON.parse(window.localStorage.getItem('mpv:shareCardDesigns')).map).toEqual({ design: 'ticketNavyOpen', mapStyle: 'sepia' });
    unmount();
    render(<ShareCardPreview card={MAP_CARD} />);
    expect(screen.getByLabelText('Map style').value).toBe('sepia');
    await waitFor(() => expect(drawTicketCard).toHaveBeenLastCalledWith(expect.objectContaining({ mapStyle: 'sepia' })));
  });

  it('has no map style for a design with no map, whatever was kept', async () => {
    window.localStorage.setItem('mpv:shareCardDesigns', JSON.stringify({ medal: { design: 'ticketCreamMap', mapStyle: 'sepia' } }));
    render(<ShareCardPreview card={MEDAL_CARD} />);
    const img = await shownCard();
    expect(screen.queryByLabelText('Map style')).toBeNull();
    expect(drawTicketCard).toHaveBeenCalledWith(expect.objectContaining({ design: 'ticketCreamMap', mapStyle: null }));
    expect(img.getAttribute('data-card-map-style')).toBe('own');
    expect(document.querySelector('[data-share-frame]').className).toContain('h-[clamp(11rem,calc(100dvh-34rem),20rem)]');
  });

  it('a card with no kind is drawn as before, with no arrows and no map style', async () => {
    render(<ShareCardPreview card={CARD} />);
    const img = await shownCard();
    expect(drawShareCard).toHaveBeenCalledWith({ ...CARD, format: 'post' });
    expect(drawTicketCard).not.toHaveBeenCalled();
    expect(img.hasAttribute('data-card-design')).toBe(false);
    expect(screen.queryByLabelText('Next design')).toBeNull();
    expect(screen.queryByLabelText('Map style')).toBeNull();
  });

  it('a new card starts at its own kind’s first design', async () => {
    const { rerender } = render(<ShareCardPreview card={MAP_CARD} />);
    await shownCard();
    fireEvent.click(screen.getByLabelText('Next design'));
    await waitFor(() => expect(document.querySelector('[data-card-design="ticketCreamOpen"]')).toBeTruthy());
    rerender(<ShareCardPreview card={MEDAL_CARD} />);
    await waitFor(() => expect(document.querySelector('[data-card-design="ticketNavyMap"]')).toBeTruthy());
  });
});
