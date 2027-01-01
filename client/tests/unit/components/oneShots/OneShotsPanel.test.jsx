import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import OneShotsPanel, { LIST_BUTTONS_QUERY } from '@/components/oneShots/OneShotsPanel';
import { withProviders } from '../map/helpers';
import usePhotoPage from '@/hooks/usePhotoPage';
import useTravelDeskShown from '@/hooks/useTravelDeskShown';

// The photos' credits are their own chunk: none here, so the items show their binoculars
// (`creditsLoading` says they're still on their way, as the panel's loading page test needs)
const credits = vi.hoisted(() => ({ loading: false }));
vi.mock('@/hooks/useOneShotPhotos', () => ({
  default: () => null,
  useOneShotPhotoState: () => ({ photos: null, loading: credits.loading }),
}));
// The map's photos to choose from, and an uploader that saves one photo when pressed
vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
// The Travel Desk shows only with partner offers for the place: here there are some, but where a test says not
vi.mock('@/hooks/useTravelDeskShown', () => ({ default: vi.fn(() => true) }));
vi.mock('@/components/photos/PhotoUploader', () => ({
  default: ({ onUploaded, countryCode, dropOnly, photosOnly, maxFiles, previews }) => (
    <button
      type='button'
      onClick={() => onUploaded({ id: 'new-1', kind: 'PHOTO', thumbUrl: '/new.webp' })}
      data-drop-only={dropOnly && photosOnly ? '' : undefined}
      data-max-files={maxFiles}
      data-previews={previews ? '' : undefined}
    >
      {`Upload (${countryCode || 'no country'})`}
    </button>
  ),
}));

// The photo album opened to choose from (its own tests: tests/unit/components/photos/album/): the
// map's photos to press, up to the most
vi.mock('@/components/photos/album/AlbumPickerDialog', () => ({
  default: ({ chosen, onChange, max, fullText, onClose }) => {
    const all = [1, 2, 3, 4, 5, 6].map((n) => ({ id: `p${n}`, thumbUrl: `/p${n}.webp`, name: `Photo ${n}` }));
    const on = (photo) => chosen.some((p) => p.id === photo.id);
    return (
      <div role='dialog' aria-label='Choose your photos'>
        {all.map((photo) => (
          <button
            key={photo.id}
            type='button'
            aria-pressed={on(photo)}
            disabled={!on(photo) && chosen.length >= max}
            onClick={() => onChange(on(photo) ? chosen.filter((p) => p.id !== photo.id) : [...chosen, { id: photo.id, thumbUrl: photo.thumbUrl }])}
          >
            {photo.name}
          </button>
        ))}
        {chosen.length >= max ? <p>{fullText}</p> : null}
        <button type='button' onClick={onClose}>
          Done
        </button>
      </div>
    );
  },
}));

const TRAVELLERS = [
  { id: 'trav-test', name: 'Charlie' },
  { id: 'trav-alex', name: 'Alex' },
];
const PUFFIN = { id: 't1', itemKey: 'puffin', seenOn: '2013-06-01', datePrecision: 'MONTH', countryCode: 'IE', notes: 'On the Skelligs', travellerIds: ['trav-test'], photo: null };
const EQUATOR = { itemKey: 'equator', seenOn: '2019-03-02', from: 'FLIGHT', flight: { id: 'f1', fromAirport: 'LHR', toAirport: 'NBO', flownOn: '2019-03-02' } };

const open = (props = {}) => {
  const onSave = vi.fn().mockResolvedValue({ created: true });
  const onRemove = vi.fn().mockResolvedValue();
  const onClose = vi.fn();
  const oneShots = { oneShots: [PUFFIN], suggestions: [EQUATOR], loading: false, error: null, ...props.oneShots };
  const view = render(
    withProviders(
      <OneShotsPanel oneShots={oneShots} travellers={TRAVELLERS} onSave={onSave} onRemove={onRemove} onClose={onClose} {...props} />,
    ),
  );
  return { ...view, onSave, onRemove, onClose };
};
const card = (container, key) => container.querySelector(`[data-one-shot="${key}"]`);
// A chapter of the list showing, from its index
// A chapter's name: its button's, the count being its description
const chapterName = (button) => document.getElementById(button.getAttribute('aria-labelledby')).textContent;
const chapter = (name) => fireEvent.click(within(document.querySelector('[data-one-shot-chapters]')).getByRole('button', { name }));
const listPicker = () => screen.getByRole('combobox', { name: 'Which list' });

const MAP_PHOTOS = [1, 2, 3, 4, 5, 6].map((n) => ({ id: `p${n}`, kind: 'PHOTO', caption: `Photo ${n}`, thumbUrl: `/p${n}.webp` }));

beforeEach(() => {
  vi.clearAllMocks();
  sessionStorage.removeItem('mpv:oneShotChapter');
  credits.loading = false;
  usePhotoPage.mockReturnValue({ photos: MAP_PHOTOS, loading: false, error: null, nextCursor: null, loadMore: vi.fn() });
});

describe('OneShotsPanel', { timeout: 20000 }, () => {
  // 17 Dec 2026, the user's wish: "have its size fixed at the full size, have a custom loading
  // spinner with the container icon if there is any loading time anywhere on it"
  it('is always the whole height the map gives it, the photo album’s size', () => {
    const { container } = open();
    const panel = container.querySelector('[data-map-panel]');
    expect(panel.className).toContain('nophone:h-full');
    expect(panel.className).not.toContain('nophone:h-auto');
  });

  it('shows the album’s loading page round its binoculars while its ticks load, and nothing else', () => {
    const { container } = open({ oneShots: { oneShots: [], suggestions: [], loading: true, error: null }, canEdit: true });
    const busy = container.querySelector('[data-panel-busy]');
    expect(busy).not.toBeNull();
    expect(busy.getAttribute('role')).toBe('status');
    expect(busy.textContent).toContain('Opening Life’s One Shots…');
    expect(busy.querySelector('[data-busy-ring]')).not.toBeNull();
    // Still introduced, the lists, their chapters and the header's buttons not drawn yet
    expect(container.querySelector('[data-one-shots-intro]')).not.toBeNull();
    expect(container.querySelector('[data-one-shot-chapters]')).toBeNull();
    expect(screen.queryByRole('combobox', { name: 'Which list' })).toBeNull();
    expect(container.querySelector('[data-panel-actions]')).toBeNull();
    expect(container.querySelector('[data-one-shot-suggestions]')).toBeNull();
  });

  it('shows the loading page while the photos’ credits are on their way, then the lists', () => {
    credits.loading = true;
    const { container, rerender } = open();
    expect(container.querySelector('[data-panel-busy]')).not.toBeNull();
    expect(container.querySelector('[data-one-shot-chapters]')).toBeNull();
    credits.loading = false;
    rerender(
      withProviders(
        <OneShotsPanel oneShots={{ oneShots: [PUFFIN], suggestions: [], loading: false, error: null }} travellers={TRAVELLERS} onSave={vi.fn()} onRemove={vi.fn()} onClose={vi.fn()} />,
      ),
    );
    expect(container.querySelector('[data-panel-busy]')).toBeNull();
    expect(container.querySelector('[data-one-shot-chapters]')).not.toBeNull();
  });

  it('opens an item asked for only once it has loaded', () => {
    const { container, rerender } = open({ focusKey: 'puffin', oneShots: { oneShots: [], suggestions: [], loading: true, error: null } });
    expect(container.querySelector('[data-panel-busy]')).not.toBeNull();
    expect(screen.queryByRole('dialog', { name: 'Atlantic puffin' })).toBeNull();
    rerender(
      withProviders(
        <OneShotsPanel focusKey='puffin' oneShots={{ oneShots: [PUFFIN], suggestions: [], loading: false, error: null }} travellers={TRAVELLERS} onSave={vi.fn()} onRemove={vi.fn()} onClose={vi.fn()} />,
      ),
    );
    expect(screen.getByRole('dialog', { name: 'Atlantic puffin' })).toBeTruthy();
  });

  // 9 Dec 2026, the user's wish: "Tick the ones you’ve had" under the first line, not after it
  it('says what it is, then, on a line of its own for an editor, to tick them', () => {
    const { container, unmount } = open({ canEdit: true });
    const lines = [...container.querySelectorAll('[data-one-shots-intro] p')].map((p) => p.textContent);
    expect(lines).toEqual(['Things seen or done once in a lifetime: wildlife, nature’s wonders and great journeys.', 'Tick the ones you’ve had.']);
    unmount();
    const viewer = open();
    expect([...viewer.container.querySelectorAll('[data-one-shots-intro] p')].map((p) => p.textContent)).toEqual([
      'Things seen or done once in a lifetime: wildlife, nature’s wonders and great journeys.',
    ]);
  });

  // 17 Dec 2026, the user's redesign: the lists in a dropdown ("Wildlife 28/80") in the header,
  // each list's groups as chapters, each with its icon, the chapter showing beside them
  it('is a map panel with the three lists in a dropdown in its header, each with how many are ticked', () => {
    const { container } = open();
    expect(screen.getByRole('heading', { level: 2, name: 'Life’s One Shots' })).toBeTruthy();
    expect(container.querySelector('[role="tablist"]')).toBeNull();
    const picker = listPicker();
    expect(container.querySelector('[data-panel-actions]').contains(picker)).toBe(true);
    // The site's own dropdown (the same day, the user's wish: a burgundy pill "looks terrible")
    expect(picker.className.trim()).toBe('app-select');
    expect(picker.value).toBe('WILDLIFE');
    expect([...picker.querySelectorAll('option')].map((o) => o.textContent)).toEqual(['Wildlife 1/129', 'Nature’s wonders 0/50', 'Journeys and feats 0/58']);
  });

  // 17 Dec 2026, the user's wish: the gap between the rows of cards 80% less
  it('keeps its rows of cards close together', () => {
    const { container } = open();
    const grid = container.querySelector('[data-one-shot-group]');
    expect(grid.className).toMatch(/(^| )gap-y-1( |$)/);
    expect(grid.className).toContain('phone:gap-y-[0.2rem]');
    expect(grid.className).not.toMatch(/gap-y-5|phone:gap-y-4/);
  });

  // 19 Dec 2026, the user's report: on a phone the photos sat inside the dropdown above them. The
  // room round the cards (for a seal and the focus ring) reaches out past the column's edges
  it('lets the room round its cards reach out past the column, so the pictures line up with it', () => {
    const { container } = open();
    const grid = container.querySelector('[data-one-shot-group]');
    expect(grid.className.split(' ')).toEqual(expect.arrayContaining(['-mx-3', 'p-2']));
    expect(grid.parentElement.className.split(' ')).toEqual(expect.arrayContaining(['-mx-3', 'px-3', 'overflow-y-auto']));
  });

  it('lists a list’s chapters with their icons, the first showing beside them', () => {
    const { container } = open();
    const index = within(screen.getByRole('navigation', { name: 'Chapters' }));
    const rows = index.getAllByRole('button');
    expect(rows.map(chapterName)).toEqual(['On safari', 'Asia', 'The Americas', 'Australia and New Zealand', 'The cold north and south', 'In the ocean', 'Nudibranchs', 'Birds']);
    // Each a slim ticket with how many of it are ticked: the puffin among the birds (22 Dec 2026,
    // the user's pick)
    expect(rows.every((b) => b.closest('li').classList.contains('stub-ticket-slim'))).toBe(true);
    const birds = rows[7];
    expect(birds.querySelector('[data-one-shot-chapter-count] [aria-hidden="true"]').textContent).toMatch(/^1\/\d+$/);
    expect(document.getElementById(birds.getAttribute('aria-describedby')).textContent).toMatch(/^1 of \d+ ticked$/);
    expect(rows[0].querySelector('[data-one-shot-chapter-count] [aria-hidden="true"]').textContent).toMatch(/^0\/20$/);
    // The user's own icons, as masks in the look's gold
    expect(rows.every((b) => b.querySelector('[data-group-icon="picture"]'))).toBe(true);
    expect(rows[6].querySelector('[data-group-icon]').style.maskImage).toContain('wildlife-nudibranchs.webp');
    expect(rows[0].querySelector('[data-group-icon]').style.maskImage).toContain('wildlife-safari.webp');
    // The one showing burgundy, its cards beside the index under its name
    expect(rows[0].getAttribute('aria-current')).toBe('true');
    expect(rows[0].closest('li').classList.contains('stub-ticket-chosen')).toBe(true);
    expect(rows[1].closest('li').classList.contains('stub-ticket-chosen')).toBe(false);
    expect(rows[1].hasAttribute('aria-current')).toBe(false);
    // Its name not said again over its cards on a wide screen (the user's wish), but named for
    // screen readers
    expect(screen.getByRole('heading', { level: 3, name: 'On safari' }).className).toBe('sr-only');
    const cards = container.querySelector('[data-one-shot-group="WILDLIFE:safari"]');
    expect(rows[0].getAttribute('aria-controls')).toBe(cards.id);
    expect(card(container, 'lion')).not.toBeNull();
    expect(card(container, 'puffin')).toBeNull();
  });

  it('shows what’s ticked, its year and place in gold, and nothing under what isn’t yet', () => {
    const { container } = open();
    chapter('Birds');
    const puffin = card(container, 'puffin');
    expect(puffin.hasAttribute('data-ticked')).toBe(true);
    expect(puffin.querySelector('[data-one-shot-seen]').textContent).toBe('2013, Ireland');
    expect(puffin.querySelector('[data-one-shot-seen]').className).toContain('text-atlas-gold');
    expect(puffin.querySelector('[data-one-shot-seal]').className).toContain('atlas-seal');
    expect(within(puffin).getByRole('button').getAttribute('aria-label')).toBe('Atlantic puffin: ticked, 2013, in Ireland');
    // No hover look, on the card or its photo (17 Dec 2026, the user's wish)
    expect(puffin.innerHTML).not.toMatch(/hover:/);
    // Its photo a print in the landmark cards' white frame, never at an angle (19 Dec 2026, the user's wish)
    const print = puffin.querySelector('.border-photo-white');
    expect(print.className.split(' ')).toEqual(expect.arrayContaining(['border-4', 'shadow-paper']));
    expect(print.className).not.toMatch(/rotate|rounded/);
    const eagle = card(container, 'bald-eagle');
    expect(eagle.querySelector('[data-one-shot-seen]')).toBeNull();
    expect(eagle.querySelector('[data-one-shot-seal]')).toBeNull();
    expect(eagle.textContent).not.toContain('Not yet');
  });

  it('shows another chapter when one is pressed, and opens where it was left for the rest of the visit', () => {
    const { container, unmount } = open();
    const birds = screen.getByRole('button', { name: 'Birds' });
    birds.focus();
    fireEvent.click(birds);
    expect(birds.getAttribute('aria-current')).toBe('true');
    expect(screen.getByRole('button', { name: 'On safari' }).hasAttribute('aria-current')).toBe(false);
    expect(screen.getByRole('heading', { level: 3, name: 'Birds' })).toBeTruthy();
    expect(card(container, 'puffin')).not.toBeNull();
    expect(card(container, 'lion')).toBeNull();
    // Wide, the focus stays on the index
    expect(document.activeElement).toBe(birds);
    expect(JSON.parse(sessionStorage.getItem('mpv:oneShotChapter'))).toEqual({ list: 'WILDLIFE', group: 'birds' });

    unmount();
    const again = open();
    expect(screen.getByRole('button', { name: 'Birds' }).getAttribute('aria-current')).toBe('true');
    expect(card(again.container, 'puffin')).not.toBeNull();
  });

  it('turns to another list from the dropdown, on its first chapter, each with its own icon', () => {
    const { container } = open();
    chapter('Birds');
    fireEvent.change(listPicker(), { target: { value: 'WONDERS' } });
    expect(listPicker().value).toBe('WONDERS');
    const rows = within(screen.getByRole('navigation', { name: 'Chapters' })).getAllByRole('button');
    expect(rows.map(chapterName)).toEqual(['In the sky', 'Volcanoes', 'Water and ice', 'Land and life']);
    expect(rows.every((b) => b.querySelector('[data-group-icon="picture"]'))).toBe(true);
    expect(rows[0].getAttribute('aria-current')).toBe('true');
    expect(screen.getByRole('heading', { level: 3, name: 'In the sky' })).toBeTruthy();
    chapter('Volcanoes');
    expect(card(container, 'erupting-volcano')).not.toBeNull();
    fireEvent.change(listPicker(), { target: { value: 'JOURNEYS' } });
    expect(screen.getByRole('heading', { level: 3, name: 'By rail' })).toBeTruthy();
    expect(JSON.parse(sessionStorage.getItem('mpv:oneShotChapter'))).toEqual({ list: 'JOURNEYS', group: 'rail' });
  });

  it('opens a chapter kept from earlier in the visit only while it’s still one of its list', () => {
    sessionStorage.setItem('mpv:oneShotChapter', JSON.stringify({ list: 'WONDERS', group: 'no-such-group' }));
    open();
    expect(listPicker().value).toBe('WONDERS');
    expect(screen.getByRole('heading', { level: 3, name: 'In the sky' })).toBeTruthy();
  });

  describe('on a phone', () => {
    let matchMedia;
    beforeEach(() => {
      matchMedia = window.matchMedia;
      window.matchMedia = vi.fn((query) => ({ matches: query.includes('max-width'), media: query, addEventListener: () => {}, removeEventListener: () => {} }));
    });
    afterEach(() => {
      window.matchMedia = matchMedia;
    });

    it('shows the index first, the list under the header, and a chapter in its place with a way back', () => {
      const { container } = open({ onShare: vi.fn() });
      expect(container.querySelector('[data-one-shots-view]').getAttribute('data-one-shots-view')).toBe('index');
      // Nothing in the header: the list goes over the index
      expect(container.querySelector('[data-panel-actions]')).toBeNull();
      expect(document.body.contains(listPicker())).toBe(true);
      expect(card(container, 'lion')).toBeNull();
      expect(screen.queryByRole('button', { name: 'Back to the chapters' })).toBeNull();

      chapter('On safari');
      expect(container.querySelector('[data-one-shots-view]').getAttribute('data-one-shots-view')).toBe('chapter');
      expect(container.querySelector('[data-one-shot-chapters]')).toBeNull();
      expect(card(container, 'lion')).not.toBeNull();
      // Focus on the chapter's name, beside the way back, under the list
      const heading = screen.getByRole('heading', { level: 3, name: 'On safari' });
      expect(document.activeElement).toBe(heading);
      expect(heading.className).not.toContain('sr-only');
      expect(heading.parentElement.contains(screen.getByRole('button', { name: 'Back to the chapters' }))).toBe(true);
      expect(heading.parentElement.contains(listPicker())).toBe(false);
      expect(listPicker().compareDocumentPosition(heading) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();

      fireEvent.click(screen.getByRole('button', { name: 'Back to the chapters' }));
      expect(container.querySelector('[data-one-shots-view]').getAttribute('data-one-shots-view')).toBe('index');
      expect(document.activeElement).toBe(screen.getByRole('button', { name: 'On safari' }));
    });

    it('goes back to the index for a list chosen in a chapter', () => {
      const { container } = open();
      chapter('Birds');
      fireEvent.change(listPicker(), { target: { value: 'JOURNEYS' } });
      expect(container.querySelector('[data-one-shots-view]').getAttribute('data-one-shots-view')).toBe('index');
      expect(within(screen.getByRole('navigation', { name: 'Chapters' })).getAllByRole('button')[0]).toBe(screen.getByRole('button', { name: 'By rail' }));
    });

    it('opens an item asked for on its chapter', () => {
      const { container } = open({ focusKey: 'puffin' });
      expect(container.querySelector('[data-one-shots-view]').getAttribute('data-one-shots-view')).toBe('chapter');
      expect(screen.getByRole('heading', { level: 3, name: 'Birds' })).toBeTruthy();
      expect(screen.getByRole('dialog', { name: 'Atlantic puffin' })).toBeTruthy();
    });
  });

  // 17 Dec 2026, the user's wishes: where they fit, a button each in the header in place of the
  // dropdown, the site's blue secondary buttons with the chosen one burgundy
  describe('where the lists fit as buttons', () => {
    let matchMedia;
    beforeEach(() => {
      matchMedia = window.matchMedia;
      window.matchMedia = vi.fn((query) => ({ matches: query === LIST_BUTTONS_QUERY, media: query, addEventListener: () => {}, removeEventListener: () => {} }));
    });
    afterEach(() => {
      window.matchMedia = matchMedia;
    });

    it('fits them from 1280px wide, never on a phone held sideways', () => {
      expect(LIST_BUTTONS_QUERY).toBe('(min-width: 1280px) and (min-height: 500px)');
    });

    it('has a button for each list in its header, the chosen one burgundy, and no dropdown', () => {
      const { container } = open({ onShare: vi.fn() });
      expect(screen.queryByRole('combobox', { name: 'Which list' })).toBeNull();
      const group = screen.getByRole('group', { name: 'Which list' });
      const actions = container.querySelector('[data-panel-actions]');
      expect(actions.contains(group)).toBe(true);
      const buttons = within(group).getAllByRole('button');
      expect(buttons.map((b) => b.textContent)).toEqual(['Wildlife 1/129', 'Nature’s wonders 0/50', 'Journeys and feats 0/58']);
      expect(buttons.map((b) => b.getAttribute('aria-pressed'))).toEqual(['true', 'false', 'false']);
      expect(buttons[0].className).toMatch(/\bbtn-poster\b/);
      expect(buttons[0].className).not.toMatch(/\bbtn-paper\b/);
      for (const button of buttons.slice(1)) expect(button.className).toMatch(/\bbtn-paper\b/);
      // No Share beside them (19 Dec 2026): each tick shares itself
      expect(within(actions).queryByRole('button', { name: /Share/ })).toBeNull();
    });

    it('turns to another list on its first chapter, its button now the burgundy one', () => {
      open();
      chapter('Birds');
      fireEvent.click(screen.getByRole('button', { name: 'Journeys and feats 0/58' }));
      const buttons = within(screen.getByRole('group', { name: 'Which list' })).getAllByRole('button');
      expect(buttons.map((b) => b.getAttribute('aria-pressed'))).toEqual(['false', 'false', 'true']);
      expect(buttons[2].className).toMatch(/\bbtn-poster\b/);
      expect(buttons[0].className).toMatch(/\bbtn-paper\b/);
      expect(screen.getByRole('heading', { level: 3, name: 'By rail' })).toBeTruthy();
      expect(JSON.parse(sessionStorage.getItem('mpv:oneShotChapter'))).toEqual({ list: 'JOURNEYS', group: 'rail' });
    });
  });

  it('opens an item, and an editor ticks it with when, where and who', async () => {
    const { container, onSave } = open({ canEdit: true });
    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Lion' });
    // Laid out as the user drew it (18 Dec 2026): the photo across the top with its name, list and
    // group and whether it's ticked over it; on a phone the panel's own box
    const hero = dialog.querySelector('[data-modal-body]').firstElementChild.querySelector('[data-one-shot-hero]');
    expect(within(hero).getByRole('heading', { level: 2, name: 'Lion' })).toBeTruthy();
    expect(hero.textContent).toContain('Wildlife · On safari');
    // 18 Dec 2026, the user's wish: "not ticked yet should say not yet seen"
    expect(hero.querySelector('[data-one-shot-not-ticked]').textContent).toBe('Not yet seen');
    // A new tick is the form at once: nothing to write out yet
    expect(dialog.querySelector('[data-one-shot-details]')).toBeNull();
    expect(dialog.className).toContain('phone:h-full');
    expect(dialog.parentElement.className).toContain('p-3 nophone:px-4 nophone:py-6');
    fireEvent.change(within(dialog).getByRole('combobox', { name: /Where/ }), { target: { value: 'KE' } });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Charlie' }));
    fireEvent.click(within(dialog).getByRole('button', { name: 'Tick it' }));
    await waitFor(() => expect(onSave).toHaveBeenCalled());
    expect(onSave).toHaveBeenCalledWith('lion', { seenOn: null, datePrecision: null, countryCode: 'KE', travellerIds: ['trav-test'], photoIds: [], notes: null });
    await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Lion' })).toBeNull());
  });

  // 9 Dec 2026, the user's wish: two to a row where they fit
  // 15 Dec 2026, the user's wish: "we dont need that cos we know they saw it, its their map"
  it('never offers or names the map’s own people, who go on a new tick unseen', async () => {
    const mine = [
      { id: 'maya', name: 'Maya', ownsMap: true },
      { id: 'lena', name: 'Lena' },
    ];
    const { container, onSave } = open({ canEdit: true, travellers: mine, oneShots: { oneShots: [{ ...PUFFIN, travellerIds: ['maya', 'lena'] }], suggestions: [], loading: false, error: null } });
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const puffin = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    expect(puffin.querySelector('[data-one-shot-tick]').textContent).not.toContain('Maya');
    expect(puffin.querySelector('[data-one-shot-detail="who"]').textContent).toBe('With Lena');
    fireEvent.click(within(puffin).getByRole('button', { name: 'Edit' }));
    expect(within(puffin).getByRole('button', { name: 'Lena' }).getAttribute('aria-pressed')).toBe('true');
    expect(within(puffin).queryByRole('button', { name: 'Maya' })).toBeNull();
    fireEvent.click(within(puffin).getByRole('button', { name: /^Close/ }));
    chapter('On safari');

    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    const lion = screen.getByRole('dialog', { name: 'Lion' });
    expect(within(lion).queryByRole('button', { name: 'Maya' })).toBeNull();
    expect(within(lion).getByRole('button', { name: 'Lena' }).getAttribute('aria-pressed')).toBe('false');
    fireEvent.click(within(lion).getByRole('button', { name: 'Tick it' }));
    await waitFor(() => expect(onSave).toHaveBeenCalled());
    expect(onSave.mock.calls[0][1].travellerIds).toEqual(['maya']);
  });

  it('shows no “Who saw it” at all on a map of the map’s own people alone', () => {
    const { container } = open({ canEdit: true, travellers: [{ id: 'maya', name: 'Maya', ownsMap: true }] });
    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    expect(screen.getByRole('dialog', { name: 'Lion' }).querySelector('fieldset legend')?.textContent).not.toBe('Who saw it');
    expect(screen.queryByText('Who saw it')).toBeNull();
  });

  // 18 Dec 2026, the user's design: "When" beside "Where" and "Albums" beside "Upload" on a phone too
  it('pairs “When” with “Where” and the two photo buttons everywhere, “Tick it” with the Travel Desk where there’s room', () => {
    const { container } = open({ canEdit: true, photoSource: { mapId: 'm1' }, uploader: { mapId: 'm1', onUploaded: vi.fn() } });
    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Lion' });
    const whenWhere = dialog.querySelector('[data-one-shot-when-where]');
    expect(whenWhere.className.split(' ')).toContain('grid-cols-2');
    expect(whenWhere.className).not.toContain('sm:grid-cols-2');
    // The date's fields join its grid, so "Where" sits beside "When"
    expect(whenWhere.firstElementChild.className).toBe('contents');
    expect(within(whenWhere).getByRole('combobox', { name: /When/ })).toBeTruthy();
    expect(within(whenWhere).getByRole('combobox', { name: /Where/ })).toBeTruthy();
    const photoRow = dialog.querySelector('[data-photo-picker-actions]');
    expect(photoRow.className.split(' ')).toContain('grid-cols-2');
    expect([...photoRow.children].map((el) => el.getAttribute('data-photo-source'))).toEqual(['albums', 'upload']);
    expect(within(photoRow).getByRole('button', { name: 'Choose from your albums' }).textContent).toBe('Albums');
    expect(within(dialog).getByRole('group', { name: 'Your photos' }).querySelector('legend').textContent).toBe('Your photos · 0/5');
    const save = within(dialog).getByRole('button', { name: 'Tick it' });
    const desk = within(dialog).getByRole('button', { name: 'Travel Desk' });
    const row = save.parentElement;
    expect(row.className).toContain('sm:grid-cols-2');
    expect(row.contains(desk)).toBe(true);
    expect(within(dialog).getAllByRole('button', { name: 'Travel Desk' })).toHaveLength(1);
  });

  // 29 Dec 2026, the user's wish: no partner desk until there are real partners
  it('has no Travel Desk while there are no partner offers for the place, “Tick it” then alone', () => {
    useTravelDeskShown.mockReturnValue(false);
    try {
      const { container } = open({ canEdit: true, photoSource: { mapId: 'm1' }, uploader: { mapId: 'm1', onUploaded: vi.fn() } });
      fireEvent.click(within(card(container, 'lion')).getByRole('button'));
      const dialog = screen.getByRole('dialog', { name: 'Lion' });
      expect(within(dialog).queryByRole('button', { name: 'Travel Desk' })).toBeNull();
      expect([...within(dialog).getByRole('button', { name: 'Tick it' }).parentElement.children]).toHaveLength(1);
    } finally {
      useTravelDeskShown.mockReturnValue(true);
    }
  });

  it('keeps the Travel Desk under the dialog for a viewer, and none on an item ticked', () => {
    const { container } = open();
    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    const lion = screen.getByRole('dialog', { name: 'Lion' });
    expect(lion.querySelector('[data-one-shot-form]')).toBeNull();
    expect(within(lion).getByRole('button', { name: 'Travel Desk' })).toBeTruthy();
    fireEvent.click(within(lion).getByRole('button', { name: /^Close/ }));
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    expect(within(screen.getByRole('dialog', { name: 'Atlantic puffin' })).queryByRole('button', { name: 'Travel Desk' })).toBeNull();
  });

  // 18 Dec 2026, the user's wish: "if they have already marked it as seen and added dates on and
  // locations. we can hide all the inputs. print the info and have a edit button"
  it('writes a tick out with an Edit button, which swaps in the form; Cancel goes back', () => {
    const { container } = open({ canEdit: true });
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    expect(dialog.querySelector('[data-one-shot-form]')).toBeNull();
    expect(within(dialog).queryByRole('combobox')).toBeNull();
    expect(within(dialog).queryByRole('textbox')).toBeNull();
    const details = dialog.querySelector('[data-one-shot-details]');
    // Written as a ticket (22 Dec 2026, the user's pick): the day and the place as its route, side
    // by side, then who else was there and the note in quotes
    const detail = (key) => details.querySelector(`[data-one-shot-detail="${key}"]`);
    const lines = (key) => [...detail(key).querySelectorAll('dt, dd')].map((line) => line.textContent);
    expect(lines('when')).toEqual(['Seen', 'June', '2013']);
    expect(lines('where')).toEqual(['Where', 'IE', 'Ireland']);
    expect(detail('who').textContent).toBe('With Charlie');
    expect(detail('note').textContent).toBe('“On the Skelligs”');
    expect(details.querySelector('[data-one-shot-route]').className.split(' ')).toContain('grid-cols-2');
    // The binoculars between the two sides, for the eye only
    expect(detail('where').querySelector('dt svg').getAttribute('aria-hidden')).toBe('true');
    // Then the perforation and the stub: the list's name, a barcode and its number
    const perforation = details.querySelector('[data-one-shot-perforation]');
    expect(perforation.getAttribute('aria-hidden')).toBe('true');
    // Its punches clipped by its own row, so the dialog never scrolls sideways (the user's report)
    expect(perforation.className.split(' ')).toContain('overflow-hidden');
    expect(details.querySelector('[data-one-shot-stub-line]').textContent).toBe('Life’s One ShotsIE·2013');
    expect(details.querySelector('[data-one-shot-stub-line] .atlas-barcode')).toBeTruthy();

    fireEvent.click(within(dialog).getByRole('button', { name: 'Edit' }));
    expect(dialog.querySelector('[data-one-shot-details]')).toBeNull();
    const when = within(dialog).getByRole('combobox', { name: 'When' });
    expect(document.activeElement).toBe(when);
    expect(within(dialog).queryByRole('button', { name: 'Take it off' })).toBeNull();
    fireEvent.change(within(dialog).getByRole('textbox', { name: 'A note' }), { target: { value: 'Not kept' } });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Cancel' }));
    expect(dialog.querySelector('[data-one-shot-form]')).toBeNull();
    expect(dialog.querySelector('[data-one-shot-detail="note"]').textContent).toBe('“On the Skelligs”');
    expect(document.activeElement).toBe(within(dialog).getByRole('button', { name: 'Edit' }));
  });

  // 18 Dec 2026, the user's wish: "we still have space for the persons images to be on the ticked
  // items"; since 22 Dec 2026 (the user's pick, "the photo bar from 5") a bar joined under the photo
  it('puts a tick’s own photos in a bar under the photo, a plus while there’s room; with none, an editor is offered to add some', () => {
    const photos = [1, 2, 3, 4].map((n) => ({ id: `o${n}`, thumbUrl: `/o${n}.webp`, displayUrl: `/o${n}d.webp` }));
    const { container, unmount } = open({ canEdit: true, oneShots: { oneShots: [{ ...PUFFIN, photos, photo: photos[0] }], suggestions: [] } });
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    let dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    const bar = dialog.querySelector('[data-one-shot-top] > [data-one-shot-photo-bar]');
    expect(bar.querySelectorAll('[data-one-shot-bar-photo]')).toHaveLength(4);
    expect(within(bar).getByRole('list', { name: 'Your photos of it' })).toBeTruthy();
    fireEvent.click(within(bar).getByRole('button', { name: 'Show photo 3' }));
    expect(within(dialog).getByRole('img', { name: 'Photo 3 of 4: Atlantic puffin' }).getAttribute('src')).toBe('/o3d.webp');
    expect(within(bar).getByRole('button', { name: 'Show photo 3' }).getAttribute('aria-pressed')).toBe('true');
    // The stamp hangs over the bar's end, wider than a phone
    expect(dialog.querySelector('[data-one-shot-stamp]').className).toContain('nophone:-bottom-12');
    // The plus opens the form, and the bar goes while it's open
    fireEvent.click(bar.querySelector('[data-one-shot-add-photo]'));
    expect(dialog.querySelector('[data-one-shot-form]')).toBeTruthy();
    expect(dialog.querySelector('[data-one-shot-photo-bar]')).toBeNull();
    unmount();

    const none = open({ canEdit: true, photoSource: { mapId: 'm1' } });
    chapter('Birds');
    fireEvent.click(within(card(none.container, 'puffin')).getByRole('button'));
    dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    expect(dialog.querySelector('[data-one-shot-no-photos]').textContent).toContain('None of yours yet: up to 5.');
    fireEvent.click(within(dialog.querySelector('[data-one-shot-no-photos]')).getByRole('button', { name: 'Add photos' }));
    expect(dialog.querySelector('[data-one-shot-form]')).toBeTruthy();
  });

  // 21 Dec 2026, the user's report: a visitor read "Your photos · 2/5" of the owner's photos
  it('gives a viewer the photos alone: never “your”, nor a plus', () => {
    const photos = [1, 2].map((n) => ({ id: `o${n}`, thumbUrl: `/o${n}.webp`, displayUrl: `/o${n}d.webp` }));
    const { container } = open({ oneShots: { oneShots: [{ ...PUFFIN, photos, photo: photos[0] }], suggestions: [] } });
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    const bar = dialog.querySelector('[data-one-shot-photo-bar]');
    expect(within(bar).getByRole('list', { name: 'Photos of it' })).toBeTruthy();
    expect(bar.querySelectorAll('[data-one-shot-bar-photo]')).toHaveLength(2);
    expect(bar.querySelector('[data-one-shot-add-photo]')).toBeNull();
    expect(dialog.textContent).not.toContain('Your photos');
    expect(dialog.textContent).not.toContain('None of yours');
  });

  it('shows a viewer no photo bar when the tick has none, the stamp on the photo’s corner', () => {
    const { container } = open();
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    expect(dialog.querySelector('[data-one-shot-photo-bar]')).toBeNull();
    expect(dialog.querySelector('[data-one-shot-stamp]').className).not.toContain('-bottom-12');
  });

  it('writes out only what a tick has', () => {
    const { container } = open({ canEdit: true, oneShots: { oneShots: [{ ...PUFFIN, seenOn: null, datePrecision: null, notes: null, travellerIds: [] }], suggestions: [] } });
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const details = screen.getByRole('dialog', { name: 'Atlantic puffin' }).querySelector('[data-one-shot-details]');
    expect([...details.querySelectorAll('[data-one-shot-detail]')].map((row) => row.getAttribute('data-one-shot-detail'))).toEqual(['where']);
    // The place alone: no second side, no binoculars
    expect(details.querySelector('[data-one-shot-route]').className.split(' ')).not.toContain('grid-cols-2');
    expect(details.querySelector('[data-one-shot-route] svg')).toBeNull();
    expect(details.querySelector('[data-one-shot-number]').textContent).toBe('IE');
  });

  it('changes and takes off a tick', async () => {
    const { container, onSave, onRemove } = open({ canEdit: true });
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    expect(dialog.querySelector('[data-one-shot-tick]').textContent).toContain('Seen: June 2013, in Ireland');
    fireEvent.click(within(dialog).getByRole('button', { name: 'Edit' }));
    expect(within(dialog).getByRole('textbox', { name: 'A note' }).value).toBe('On the Skelligs');
    fireEvent.click(within(dialog).getByRole('button', { name: 'Save' }));
    await waitFor(() => expect(onSave).toHaveBeenCalledWith('puffin', expect.objectContaining({ seenOn: '2013-06-01', datePrecision: 'MONTH', countryCode: 'IE', notes: 'On the Skelligs' })));

    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    fireEvent.click(within(screen.getByRole('dialog', { name: 'Atlantic puffin' })).getByRole('button', { name: 'Take it off' }));
    await waitFor(() => expect(onRemove).toHaveBeenCalledWith('puffin'));
  });

  it('says why a tick wasn’t taken off, and keeps it', async () => {
    const { container, onRemove } = open({ canEdit: true });
    onRemove.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Take it off' }));
    await waitFor(() => expect(within(dialog).getByRole('alert').textContent).toBe('Offline.'));
    expect(within(dialog).getByRole('button', { name: 'Take it off' }).disabled).toBe(false);
    expect(dialog.querySelector('[data-one-shot-details]')).toBeTruthy();
  });

  it('says why a tick didn’t save', async () => {
    const { container, onSave } = open({ canEdit: true });
    onSave.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    fireEvent.click(within(screen.getByRole('dialog', { name: 'Lion' })).getByRole('button', { name: 'Tick it' }));
    await waitFor(() => expect(screen.getByRole('alert').textContent).toBe('Offline.'));
  });

  it('offers what a flight crossed, filled in with its day and source', async () => {
    const { container, onSave } = open({ canEdit: true });
    const suggested = container.querySelector('[data-one-shot-suggestions]');
    expect(suggested.textContent).toContain('Across the equator');
    expect(suggested.textContent).toContain('Your flight from LHR to NBO, 2 Mar 2019');
    fireEvent.click(within(suggested).getByRole('button', { name: 'Tick Across the equator' }));
    const dialog = screen.getByRole('dialog', { name: 'Across the equator' });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Tick it' }));
    await waitFor(() => expect(onSave).toHaveBeenCalledWith('equator', expect.objectContaining({ seenOn: '2019-03-02', datePrecision: 'DAY', source: 'FLIGHT' })));
  });

  it('gives a viewer the lists to read: no suggestions, no form', () => {
    const { container } = open();
    expect(container.querySelector('[data-one-shot-suggestions]')).toBeNull();
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    expect(dialog.querySelector('[data-one-shot-form]')).toBeNull();
    expect(dialog.querySelector('[data-one-shot-tick]').textContent).toBe('Seen: June 2013, in Ireland');
    const details = dialog.querySelector('[data-one-shot-details]');
    expect(details.textContent).toContain('Charlie');
    expect(details.textContent).toContain('On the Skelligs');
    // Nothing to change: no buttons
    expect(within(details).queryByRole('button')).toBeNull();
  });

  it('tells an unverified editor why it’s locked', () => {
    const { container } = open({ canEdit: true, locked: true });
    expect(container.querySelector('[data-one-shot-suggestions]')).toBeNull();
    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    expect(screen.getByRole('dialog', { name: 'Lion' }).textContent).toContain('Verify your email address to tick Life’s One Shots');
  });

  // 19 Dec 2026, the user's wish: the header's Share made a picture of the world, so it went;
  // each tick shares itself from its dialog
  it('shares one tick from its dialog, with its item, tick and photo; nothing in the header', () => {
    const onShare = vi.fn();
    const { container, unmount } = open({ onShare, canEdit: true, focusKey: 'puffin' });
    // The header has the list alone
    const actions = container.querySelector('[data-panel-actions]');
    expect(actions.contains(listPicker())).toBe(true);
    expect(within(actions).queryByRole('button', { name: /Share/ })).toBeNull();
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    const share = within(dialog).getByRole('button', { name: 'Share' });
    // Beside Edit and "Take it off", three across where there's room
    const row = dialog.querySelector('[data-one-shot-actions]');
    expect(row.contains(share)).toBe(true);
    expect([...row.children].map((b) => b.textContent)).toEqual(['Edit', 'Share', 'Take it off']);
    expect(row.className).toContain('sm:grid-cols-3');
    fireEvent.click(share);
    expect(onShare).toHaveBeenCalledWith(expect.objectContaining({ key: 'puffin', name: 'Atlantic puffin' }), PUFFIN, null);
    unmount();
    // Not ticked: nothing to share yet
    open({ onShare, canEdit: true, focusKey: 'lion' });
    expect(within(screen.getByRole('dialog', { name: 'Lion' })).queryByRole('button', { name: 'Share' })).toBeNull();
  });

  it('offers no Share without it (a share link, a viewer)', () => {
    open({ focusKey: 'puffin' });
    expect(within(screen.getByRole('dialog', { name: 'Atlantic puffin' })).queryByRole('button', { name: 'Share' })).toBeNull();
  });

  // 26 Nov 2026, the user's wish: "a photo/multiple photos of you with" it
  it('shows your own photo on the card and in the dialog, the others a press away', () => {
    const photos = [
      { id: 'p1', thumbUrl: '/t1.webp', displayUrl: '/d1.webp' },
      { id: 'p2', thumbUrl: '/t2.webp', displayUrl: '/d2.webp' },
    ];
    const { container } = open({ oneShots: { oneShots: [{ ...PUFFIN, photos, photo: photos[0] }], suggestions: [] } });
    expect(card(container, 'lion').querySelector('[data-own-photo]')).toBeNull();
    chapter('Birds');
    expect(card(container, 'puffin').querySelector('[data-own-photo] img').getAttribute('src')).toBe('/t1.webp');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    const shown = within(dialog).getByRole('img', { name: 'Photo 1 of 2: Atlantic puffin' });
    expect(shown.getAttribute('src')).toBe('/d1.webp');
    fireEvent.click(within(dialog).getByRole('button', { name: 'Show photo 2' }));
    expect(within(dialog).getByRole('img', { name: 'Photo 2 of 2: Atlantic puffin' }).getAttribute('src')).toBe('/d2.webp');
    // Not the Commons photo's credit: it isn't shown
    expect(dialog.textContent).not.toContain('Photo:');
  });

  it('lets an editor choose up to 5 photos, put another on the card and upload new ones', async () => {
    const uploaded = vi.fn();
    const { container, onSave } = open({ canEdit: true, photoSource: { mapId: 'm1' }, uploader: { mapId: 'm1', onUploaded: uploaded } });
    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Lion' });
    expect(within(dialog).getByRole('group', { name: 'Your photos' })).toBeTruthy();
    // The photo album opens over it to choose in (18 Dec 2026, the user's wish)
    fireEvent.click(within(dialog).getByRole('button', { name: 'Choose from your albums' }));
    const picker = await screen.findByRole('dialog', { name: 'Choose your photos' });
    for (const n of [1, 2, 3, 4, 5]) fireEvent.click(within(picker).getByRole('button', { name: `Photo ${n}` }));
    expect(within(picker).getByRole('button', { name: 'Photo 6' }).disabled).toBe(true);
    expect(picker.textContent).toContain('That’s the most: 5.');
    for (const n of [3, 4, 5]) fireEvent.click(within(picker).getByRole('button', { name: `Photo ${n}` }));
    fireEvent.click(within(picker).getByRole('button', { name: 'Done' }));
    expect(screen.queryByRole('dialog', { name: 'Choose your photos' })).toBeNull();
    fireEvent.click(within(dialog).getByRole('button', { name: 'Put photo 2 on the card' }));
    expect(dialog.textContent).toContain('The first is on its card');

    // A new photo uploaded here joins the tick, never a video
    fireEvent.change(within(dialog).getByRole('combobox', { name: /Where/ }), { target: { value: 'KE' } });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Upload new photos' }));
    // In a dialog of its own over the form: the drop box alone, its photos going where "Where"
    // says, only as many as still fit, each a small preview (18 Dec 2026, the user's wishes)
    const uploads = screen.getByRole('dialog', { name: 'Upload photos' });
    expect(dialog.contains(uploads)).toBe(false);
    expect(within(uploads).getByRole('status').textContent).toBe('2 of 5 chosen');
    const uploader = within(uploads).getByRole('button', { name: 'Upload (KE)' });
    expect(uploader.hasAttribute('data-drop-only')).toBe(true);
    expect(uploader.hasAttribute('data-previews')).toBe(true);
    expect(uploader.getAttribute('data-max-files')).toBe('3');
    fireEvent.click(uploader);
    expect(uploaded).toHaveBeenCalledWith(expect.objectContaining({ id: 'new-1' }));
    expect(within(uploads).getByRole('status').textContent).toBe('3 of 5 chosen');
    expect(within(uploads).getByRole('button', { name: 'Upload (KE)' }).getAttribute('data-max-files')).toBe('2');
    fireEvent.click(within(uploads).getByRole('button', { name: 'Done' }));
    expect(screen.queryByRole('dialog', { name: 'Upload photos' })).toBeNull();
    fireEvent.click(within(dialog).getByRole('button', { name: 'Tick it' }));
    await waitFor(() => expect(onSave).toHaveBeenCalledWith('lion', expect.objectContaining({ countryCode: 'KE', photoIds: ['p2', 'p1', 'new-1'] })));
  });

  it('keeps a tick’s photos when it’s changed, and offers no upload without the uploader', async () => {
    const photos = [{ id: 'p4', thumbUrl: '/p4.webp', displayUrl: '/p4d.webp' }];
    const { container, onSave } = open({ canEdit: true, photoSource: { mapId: 'm1' }, oneShots: { oneShots: [{ ...PUFFIN, photos, photo: photos[0] }], suggestions: [] } });
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Edit' }));
    expect(within(dialog).queryByRole('button', { name: 'Upload new photos' })).toBeNull();
    fireEvent.click(within(dialog).getByRole('button', { name: 'Save' }));
    await waitFor(() => expect(onSave).toHaveBeenCalledWith('puffin', expect.objectContaining({ photoIds: ['p4'] })));
  });

  it('opens one item at once, on its own list and chapter', () => {
    open({ focusKey: 'erupting-volcano' });
    expect(listPicker().value).toBe('WONDERS');
    expect(screen.getByRole('button', { name: 'Volcanoes' }).getAttribute('aria-current')).toBe('true');
    expect(screen.getByRole('dialog', { name: 'A volcano erupting' })).toBeTruthy();
  });
});
