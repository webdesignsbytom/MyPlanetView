import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import OneShotsPanel, { LIST_BUTTONS_QUERY } from '@/components/oneShots/OneShotsPanel';
import { withProviders } from '../map/helpers';
import usePhotoPage from '@/hooks/usePhotoPage';

// The photos' credits are their own chunk: none here, so the items show their binoculars
// (`creditsLoading` says they're still on their way, as the panel's loading page test needs)
const credits = vi.hoisted(() => ({ loading: false }));
vi.mock('@/hooks/useOneShotPhotos', () => ({
  default: () => null,
  useOneShotPhotoState: () => ({ photos: null, loading: credits.loading }),
}));
// The map's photos to choose from, and an uploader that saves one photo when pressed
vi.mock('@/hooks/usePhotoPage', () => ({ default: vi.fn() }));
vi.mock('@/components/photos/PhotoUploader', () => ({
  default: ({ onUploaded, defaultCountryCode }) => (
    <button type='button' onClick={() => onUploaded({ id: 'new-1', kind: 'PHOTO', thumbUrl: '/new.webp' })}>
      {`Upload (${defaultCountryCode || 'no country'})`}
    </button>
  ),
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
    expect([...picker.querySelectorAll('option')].map((o) => o.textContent)).toEqual(['Wildlife 1/80', 'Nature’s wonders 0/32', 'Journeys and feats 0/43']);
  });

  // 17 Dec 2026, the user's wish: the gap between the rows of cards 80% less
  it('keeps its rows of cards close together', () => {
    const { container } = open();
    const grid = container.querySelector('[data-one-shot-group]');
    expect(grid.className).toMatch(/(^| )gap-y-1( |$)/);
    expect(grid.className).toContain('phone:gap-y-[0.2rem]');
    expect(grid.className).not.toMatch(/gap-y-5|phone:gap-y-4/);
  });

  it('lists a list’s chapters with their icons, the first showing beside them', () => {
    const { container } = open();
    const index = within(screen.getByRole('navigation', { name: 'Chapters' }));
    const rows = index.getAllByRole('button');
    expect(rows.map((b) => b.textContent)).toEqual(['On safari', 'Asia', 'The Americas', 'Australia and New Zealand', 'The cold north and south', 'In the ocean', 'Birds']);
    // The user's own icons, as masks in the look's gold
    expect(rows.every((b) => b.querySelector('[data-group-icon="picture"]'))).toBe(true);
    expect(rows[0].querySelector('[data-group-icon]').style.maskImage).toContain('wildlife-safari.webp');
    // The one showing burgundy, its cards beside the index under its name
    expect(rows[0].getAttribute('aria-current')).toBe('true');
    expect(rows[0].className).toContain('nophone:from-(--atlas-red-top)');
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
    expect(rows.map((b) => b.textContent)).toEqual(['In the sky', 'Volcanoes', 'Water and ice', 'Land and life']);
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
      const { container } = open({ onShareCard: vi.fn() });
      expect(container.querySelector('[data-one-shots-view]').getAttribute('data-one-shots-view')).toBe('index');
      // The header keeps the share button alone: the list goes over the index
      const actions = container.querySelector('[data-panel-actions]');
      expect(actions.contains(listPicker())).toBe(false);
      expect(within(actions).getByRole('button', { name: 'Share a picture' })).toBeTruthy();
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
      expect(within(screen.getByRole('navigation', { name: 'Chapters' })).getAllByRole('button')[0].textContent).toBe('By rail');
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

    it('has a button for each list in its header before Share, the chosen one burgundy, and no dropdown', () => {
      const { container } = open({ onShareCard: vi.fn() });
      expect(screen.queryByRole('combobox', { name: 'Which list' })).toBeNull();
      const group = screen.getByRole('group', { name: 'Which list' });
      const actions = container.querySelector('[data-panel-actions]');
      expect(actions.contains(group)).toBe(true);
      const buttons = within(group).getAllByRole('button');
      expect(buttons.map((b) => b.textContent)).toEqual(['Wildlife 1/80', 'Nature’s wonders 0/32', 'Journeys and feats 0/43']);
      expect(buttons.map((b) => b.getAttribute('aria-pressed'))).toEqual(['true', 'false', 'false']);
      expect(buttons[0].className).toMatch(/\bbtn-poster\b/);
      expect(buttons[0].className).not.toMatch(/\bbtn-paper\b/);
      for (const button of buttons.slice(1)) expect(button.className).toMatch(/\bbtn-paper\b/);
      const share = within(actions).getByRole('button', { name: 'Share a picture' });
      expect(group.compareDocumentPosition(share) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    });

    it('turns to another list on its first chapter, its button now the burgundy one', () => {
      open();
      chapter('Birds');
      fireEvent.click(screen.getByRole('button', { name: 'Journeys and feats 0/43' }));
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
    expect(dialog.textContent).toContain('Wildlife · On safari');
    expect(dialog.textContent).toContain('Not ticked yet on this map.');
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
    const tick = puffin.querySelector('[data-one-shot-tick]');
    expect(tick.textContent).toContain('Lena');
    expect(tick.textContent).not.toContain('Maya');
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

  it('pairs “When” with “Where”, the two photo actions, and “Tick it” with the Travel Desk', () => {
    const { container } = open({ canEdit: true, photoSource: { mapId: 'm1' }, uploader: { mapId: 'm1', onUploaded: vi.fn() } });
    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Lion' });
    const whenWhere = dialog.querySelector('[data-one-shot-when-where]');
    expect(whenWhere.className).toContain('sm:grid-cols-2');
    // The date's fields join its grid, so "Where" sits beside "When"
    expect(whenWhere.firstElementChild.className).toBe('contents');
    expect(within(whenWhere).getByRole('combobox', { name: /When/ })).toBeTruthy();
    expect(within(whenWhere).getByRole('combobox', { name: /Where/ })).toBeTruthy();
    const photoRow = dialog.querySelector('[data-photo-picker-actions]');
    expect([...photoRow.children].map((el) => el.getAttribute('data-photo-source'))).toEqual(['albums', 'upload']);
    const save = within(dialog).getByRole('button', { name: 'Tick it' });
    const desk = within(dialog).getByRole('button', { name: 'Travel Desk' });
    const row = save.parentElement;
    expect(row.className).toContain('sm:grid-cols-2');
    expect(row.contains(desk)).toBe(true);
    expect(within(dialog).getAllByRole('button', { name: 'Travel Desk' })).toHaveLength(1);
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

  it('changes and takes off a tick', async () => {
    const { container, onSave, onRemove } = open({ canEdit: true });
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
    expect(dialog.querySelector('[data-one-shot-tick]').textContent).toContain('Seen: June 2013, in Ireland');
    expect(within(dialog).getByRole('textbox', { name: 'A note' }).value).toBe('On the Skelligs');
    fireEvent.click(within(dialog).getByRole('button', { name: 'Save' }));
    await waitFor(() => expect(onSave).toHaveBeenCalledWith('puffin', expect.objectContaining({ seenOn: '2013-06-01', datePrecision: 'MONTH', countryCode: 'IE', notes: 'On the Skelligs' })));

    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    fireEvent.click(within(screen.getByRole('dialog', { name: 'Atlantic puffin' })).getByRole('button', { name: 'Take it off' }));
    await waitFor(() => expect(onRemove).toHaveBeenCalledWith('puffin'));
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
    expect(dialog.textContent).toContain('Charlie');
    expect(dialog.textContent).toContain('On the Skelligs');
  });

  it('tells an unverified editor why it’s locked', () => {
    const { container } = open({ canEdit: true, locked: true });
    expect(container.querySelector('[data-one-shot-suggestions]')).toBeNull();
    fireEvent.click(within(card(container, 'lion')).getByRole('button'));
    expect(screen.getByRole('dialog', { name: 'Lion' }).textContent).toContain('Verify your email address to tick Life’s One Shots');
  });

  it('shares a picture of the lists from its header, only where it’s offered and something is ticked', () => {
    const onShareCard = vi.fn();
    const { container, unmount } = open({ onShareCard });
    const share = within(container.querySelector('[data-panel-actions]')).getByRole('button', { name: 'Share a picture' });
    expect(share.textContent).toBe('Share');
    expect(share.className).toContain('btn-atlas');
    fireEvent.click(share);
    expect(onShareCard).toHaveBeenCalled();
    unmount();
    open({ onShareCard, oneShots: { oneShots: [], suggestions: [] } });
    expect(screen.queryByRole('button', { name: 'Share a picture' })).toBeNull();
    // Without it, the header has the list alone
    expect(document.querySelector('[data-panel-actions]').contains(listPicker())).toBe(true);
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
    fireEvent.click(within(dialog).getByRole('button', { name: 'Choose from your albums' }));
    for (const n of [1, 2, 3, 4, 5]) fireEvent.click(within(dialog).getByRole('button', { name: `Photo ${n}` }));
    expect(within(dialog).getByRole('button', { name: 'Photo 6' }).disabled).toBe(true);
    expect(dialog.textContent).toContain('That’s the most: 5.');
    for (const n of [3, 4, 5]) fireEvent.click(within(dialog).getByRole('button', { name: `Photo ${n}` }));
    fireEvent.click(within(dialog).getByRole('button', { name: 'Choose from your albums' }));
    fireEvent.click(within(dialog).getByRole('button', { name: 'Put photo 2 on the card' }));
    expect(dialog.textContent).toContain('The first is on its card');

    // A new photo uploaded here joins the tick, never a video
    fireEvent.change(within(dialog).getByRole('combobox', { name: /Where/ }), { target: { value: 'KE' } });
    fireEvent.click(within(dialog).getByRole('button', { name: 'Upload new photos' }));
    fireEvent.click(within(dialog).getByRole('button', { name: 'Upload (KE)' }));
    expect(uploaded).toHaveBeenCalledWith(expect.objectContaining({ id: 'new-1' }));
    fireEvent.click(within(dialog).getByRole('button', { name: 'Tick it' }));
    await waitFor(() => expect(onSave).toHaveBeenCalledWith('lion', expect.objectContaining({ countryCode: 'KE', photoIds: ['p2', 'p1', 'new-1'] })));
  });

  it('keeps a tick’s photos when it’s changed, and offers no upload without the uploader', async () => {
    const photos = [{ id: 'p4', thumbUrl: '/p4.webp', displayUrl: '/p4d.webp' }];
    const { container, onSave } = open({ canEdit: true, photoSource: { mapId: 'm1' }, oneShots: { oneShots: [{ ...PUFFIN, photos, photo: photos[0] }], suggestions: [] } });
    chapter('Birds');
    fireEvent.click(within(card(container, 'puffin')).getByRole('button'));
    const dialog = screen.getByRole('dialog', { name: 'Atlantic puffin' });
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
