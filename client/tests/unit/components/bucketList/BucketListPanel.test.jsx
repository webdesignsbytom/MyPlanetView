import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import BucketListPanel from '@/components/bucketList/BucketListPanel';
import { createMoment, deleteBucketItem, deleteMoment, getBucketList } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';
import { withProviders } from '../map/helpers';

vi.mock('@/api/travelApi', () => ({
  getBucketList: vi.fn(),
  addBucketItem: vi.fn(),
  updateBucketItem: vi.fn(),
  deleteBucketItem: vi.fn(),
  reorderBucketList: vi.fn(),
  createMoment: vi.fn(),
  deleteMoment: vi.fn(),
}));
// The tick form has its own tests: here it offers to mark Mexico, and saves
vi.mock('@/components/bucketList/BucketTickForm', () => ({
  default: ({ item, create, onMarkVisit, onSaved }) => (
    <div data-stub-form={item.id}>
      <button
        type='button'
        onClick={async () => {
          onMarkVisit?.('VISITED', 'MX');
          const answer = await create({ countryCode: 'MX', happenedOn: '2024-12-01', datePrecision: 'DAY' });
          onSaved(answer);
        }}
      >
        Tick it off
      </button>
    </div>
  ),
}));
// The moment form (a thing done's "Change") has its own tests too
vi.mock('@/components/moments/MomentForm', () => ({
  default: ({ bucketItem, moment, create, onMarkVisit, onSaved, submitLabel }) => (
    <div data-stub-form={bucketItem?.id || moment?.id}>
      <button
        type='button'
        onClick={async () => {
          onMarkVisit?.('VISITED', 'MX');
          const answer = await create({ countryCode: 'MX', happenedOn: '2024-12-01', datePrecision: 'DAY' });
          onSaved(answer.moment, answer);
        }}
      >
        {submitLabel || 'Save the stub'}
      </button>
    </div>
  ),
}));

const MAP = { id: 'm1', name: 'Our map', splitUk: false, canEdit: true };
const TRAVELLERS = [
  { id: 'trav-test', name: 'Charlie' },
  { id: 'trav-alex', name: 'Alex' },
];
const KISS = {
  id: 'bucket-eiffel',
  title: 'Kiss at the top of the Eiffel Tower',
  notes: null,
  countryCode: 'FR',
  landmark: { id: 'lm-eiffel-tower', name: 'Eiffel Tower' },
  done: true,
  moment: {
    id: 'mo-kiss',
    happenedOn: '2019-04-14',
    datePrecision: 'DAY',
    countryCode: 'FR',
    landmark: { id: 'lm-eiffel-tower', name: 'Eiffel Tower' },
    travellerIds: ['trav-test', 'trav-alex'],
    text: 'At sunset',
    photos: [{ id: 'p1', thumbUrl: '/thumb.webp', displayUrl: '/display.webp' }],
  },
};
const DOLPHINS = { id: 'bucket-dolphins', title: 'Swim with dolphins', notes: null, countryCode: null, landmark: null, done: false, moment: null };
const KILI = { id: 'bucket-kili', title: 'Climb Kilimanjaro', notes: null, countryCode: 'TZ', landmark: { id: 'lm-kili', name: 'Mount Kilimanjaro' }, done: false, moment: null };
const reply = (items) => ({ map: MAP, items, progress: { items: items.length, done: items.filter((it) => it.done).length } });

const open = (props = {}) => {
  const handlers = { onTicked: vi.fn(), onChanged: vi.fn(), onShare: vi.fn(), onClose: vi.fn() };
  const view = render(
    withProviders(<BucketListPanel mapId='m1' canEdit travellers={TRAVELLERS} listHref='/maps/m1/bucket-list' visitStatusOf={() => null} {...handlers} {...props} />),
  );
  return { ...view, ...handlers };
};
const row = (container, id) => container.querySelector(`[data-bucket-item="${id}"]`);
// A thing done's own button, which opens its card (an editor's row has its bin too). "Done: " is a
// hidden span; jsdom 31 (rightly) calls a span inline and the tests' name library trims an inline
// element's words, so it reads "Done:Kiss…" where a browser reads "Done: Kiss…": the space is optional
const openDone = (container, id) => fireEvent.click(within(row(container, id)).getByRole('button', { name: /^Done: ?/ }));

beforeEach(() => {
  vi.resetAllMocks();
  clearPanelCache();
  getBucketList.mockResolvedValue(reply([KISS, DOLPHINS, KILI]));
});

describe('BucketListPanel', () => {
  it('says it’s opening, then shows how far the list is and the things still to do', async () => {
    const { container } = open();
    expect(screen.getByText('Opening the bucket list…')).toBeTruthy();
    await waitFor(() => expect(container.querySelector('[data-bucket-panel]')).toBeTruthy());
    expect(container.querySelector('[data-bucket-progress]').textContent).toContain('1 of 3 done');
    expect(row(container, 'bucket-kili').textContent).toContain('Mount Kilimanjaro, Tanzania');
    expect(row(container, 'bucket-dolphins').getAttribute('data-bucket-done')).toBe('false');
    expect(row(container, 'bucket-eiffel').getAttribute('data-bucket-done')).toBe('true');
    expect(row(container, 'bucket-eiffel').textContent).toContain('14 Apr 2019 · Eiffel Tower, France');
    expect(container.querySelector('[data-bucket-edit-link]').getAttribute('href')).toBe('/maps/m1/bucket-list');
    expect(container.querySelector('[data-bucket-edit-link]').textContent).toBe('Add or edit bucket list');
  });

  it('centres the edit button on every screen (22 Dec 2026, the user’s wish)', async () => {
    const { container } = open();
    await waitFor(() => expect(container.querySelector('[data-bucket-panel]')).toBeTruthy());
    const rowClasses = container.querySelector('[data-bucket-edit-row]').className.split(' ');
    expect(rowClasses).toContain('justify-items-center');
    expect(rowClasses).not.toContain('justify-items-start');
  });

  it('asks an editor with no list yet to write one, on its own page', async () => {
    getBucketList.mockResolvedValue(reply([]));
    const { container } = open();
    await waitFor(() => expect(container.querySelector('[data-bucket-write]')).toBeTruthy());
    expect(screen.getByText('Write your bucket list')).toBeTruthy();
    expect(container.querySelector('[data-bucket-write]').getAttribute('href')).toBe('/maps/m1/bucket-list');
  });

  it('shows a viewer the list with nothing to tick, and no list as none yet', async () => {
    const { container } = open({ canEdit: false });
    await waitFor(() => expect(container.querySelector('[data-bucket-panel]')).toBeTruthy());
    expect(screen.queryByRole('button', { name: /^Tick off/ })).toBeNull();
    expect(container.querySelector('[data-bucket-edit-link]').textContent).toBe('See the whole list');

    clearPanelCache();
    getBucketList.mockResolvedValue(reply([]));
    const second = render(withProviders(<BucketListPanel mapId='m2' canEdit={false} onClose={() => {}} />));
    await within(second.container).findByText('No bucket list yet');
    expect(second.container.querySelector('[data-bucket-write]')).toBeNull();
  });

  it('tells an editor whose email isn’t verified why they can’t tick things off', async () => {
    open({ locked: true });
    await screen.findByText(/tick things off the bucket list/);
    expect(screen.queryByRole('button', { name: /^Tick off/ })).toBeNull();
  });

  // 15 Dec 2026, the user's wish: "the bucket list needs a tick and bin icons on them to complete or
  // delete. deleting should have a are you sure modal pop up over the top"
  it('gives an editor a round tick and bin on each thing to do, and a bin on each thing done', async () => {
    const { container } = open();
    await waitFor(() => expect(row(container, 'bucket-dolphins')).toBeTruthy());
    const dolphins = row(container, 'bucket-dolphins');
    const tick = within(dolphins).getByRole('button', { name: 'Tick off Swim with dolphins' });
    expect(tick.getAttribute('data-bucket-tick')).toBe('bucket-dolphins');
    expect(tick.className).toContain('rounded-full');
    expect(tick.querySelector('svg')).not.toBeNull();
    expect(tick.textContent).toBe('');
    const bin = within(dolphins).getByRole('button', { name: 'Delete Swim with dolphins' });
    expect(bin.className).toContain('btn-danger');
    // The tick first, then the bin
    expect(tick.compareDocumentPosition(bin) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    // A thing done: its bin, inside its row, and no tick
    const kiss = row(container, 'bucket-eiffel');
    expect(within(kiss).getByRole('button', { name: 'Delete Kiss at the top of the Eiffel Tower' })).toBeTruthy();
    expect(within(kiss).queryByRole('button', { name: /^Tick off/ })).toBeNull();
  });

  // 17 Dec 2026, the user's report: under the pointer only the part left of the bin lit up
  it('lights a thing done up as a whole: its card’s button fills the row, the bin over its right', async () => {
    const { container } = open();
    await waitFor(() => expect(row(container, 'bucket-eiffel')).toBeTruthy());
    const kiss = row(container, 'bucket-eiffel');
    // A shade lighter as a whole while its button is pointed at (styles/stubTicket.css)
    expect(kiss.className).toContain('stub-ticket-link');
    const opener = kiss.querySelector('[data-bucket-open="bucket-eiffel"]');
    expect(opener.hasAttribute('data-ticket-open')).toBe(true);
    expect(opener.className).toContain('col-span-full');
    expect(opener.className).not.toContain('hover:');
    // Room on its right for the bin, which shares its row
    expect(opener.className).toContain('pr-14');
    const binCell = within(kiss).getByRole('button', { name: 'Delete Kiss at the top of the Eiffel Tower' }).parentElement;
    expect(binCell.className).toContain('row-start-1');
    expect(opener.compareDocumentPosition(binCell) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    // A viewer's has no bin, so no room kept for one
    clearPanelCache();
    const viewer = open({ canEdit: false, mapId: 'm9' });
    await waitFor(() => expect(row(viewer.container, 'bucket-eiffel')).toBeTruthy());
    expect(row(viewer.container, 'bucket-eiffel').querySelector('[data-bucket-open]').className).toContain('pr-3');
  });

  // 21 Dec 2026, the user's wish: the rows "need some better styling. The dont quite match our theme"
  it('draws each thing as a slim ticket: its stub behind a punched perforation, its words, then its buttons', async () => {
    const { container } = open();
    await waitFor(() => expect(row(container, 'bucket-eiffel')).toBeTruthy());
    for (const id of ['bucket-dolphins', 'bucket-kili', 'bucket-eiffel']) {
      const ticket = row(container, id);
      expect(ticket.className.split(' ')).toEqual(expect.arrayContaining(['stub-ticket', 'stub-ticket-slim']));
      const stub = ticket.querySelector('[data-bucket-stub]');
      expect(stub.getAttribute('aria-hidden')).toBe('true');
      expect(stub.className).toContain('border-dashed');
      expect(stub.querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
    }
    // Still to do: an empty ring; where it is after a gold pin
    expect(row(container, 'bucket-kili').querySelector('[data-bucket-stub="todo"] [data-bucket-stub-mark="todo"]')).not.toBeNull();
    expect(row(container, 'bucket-kili').textContent).toContain('Mount Kilimanjaro, Tanzania');
    // Done: its photo on the stub with no frame, the ticket's words saying it's done
    const photo = row(container, 'bucket-eiffel').querySelector('[data-bucket-stub="done"] [data-bucket-done-photo] img');
    expect(photo.getAttribute('src')).toBe('/thumb.webp');
    expect(photo.closest('[data-bucket-done-photo]').className).not.toMatch(/border-/);
    expect(within(row(container, 'bucket-eiffel')).getByRole('button', { name: /^Done: ?Kiss at the top of the Eiffel Tower/ })).toBeTruthy();
    // Each part headed with its count for the eye, its name alone for screen readers
    const todo = screen.getByRole('region', { name: 'Still to do' });
    expect(todo.querySelector('[data-bucket-part-heading]').textContent).toBe('Still to do· 2');
    expect(screen.getByRole('region', { name: 'Done' }).querySelector('[data-bucket-part-heading]').textContent).toBe('Done· 1');
  });

  it('gives a thing done with no photo a gold tick stamp on its stub', async () => {
    getBucketList.mockResolvedValue(reply([{ ...KISS, moment: { ...KISS.moment, photos: [] } }, DOLPHINS]));
    const { container } = open();
    await waitFor(() => expect(row(container, 'bucket-eiffel')).toBeTruthy());
    expect(row(container, 'bucket-eiffel').querySelector('[data-bucket-stub-mark="done"]')).not.toBeNull();
    expect(row(container, 'bucket-eiffel').querySelector('[data-bucket-done-photo]')).toBeNull();
  });

  it('gives a viewer, and an editor still to verify, neither', async () => {
    const { container, unmount } = open({ canEdit: false });
    await waitFor(() => expect(row(container, 'bucket-dolphins')).toBeTruthy());
    expect(container.querySelector('[data-bucket-delete], [data-bucket-tick]')).toBeNull();
    unmount();
    const locked = open({ locked: true });
    await waitFor(() => expect(row(locked.container, 'bucket-dolphins')).toBeTruthy());
    expect(locked.container.querySelector('[data-bucket-delete], [data-bucket-tick]')).toBeNull();
  });

  it('asks before deleting, in a pop-up over the page, and Cancel keeps it', async () => {
    const { container } = open();
    await waitFor(() => expect(row(container, 'bucket-kili')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: 'Delete Climb Kilimanjaro' }));
    const ask = screen.getByRole('dialog', { name: 'Delete this from the list?' });
    // In the page's body, over the panel
    expect(ask.parentElement.parentElement).toBe(document.body);
    expect(ask).toHaveProperty('textContent', expect.stringContaining('Climb Kilimanjaro will be deleted from your bucket list. It can’t be brought back.'));
    fireEvent.click(within(ask).getByRole('button', { name: 'Cancel' }));
    expect(screen.queryByRole('dialog', { name: 'Delete this from the list?' })).toBeNull();
    expect(deleteBucketItem).not.toHaveBeenCalled();
    expect(row(container, 'bucket-kili')).toBeTruthy();
  });

  it('deletes a thing once asked, tells the map, and puts focus on its part of the list', async () => {
    const { container, onChanged } = open();
    await waitFor(() => expect(row(container, 'bucket-kili')).toBeTruthy());
    deleteBucketItem.mockResolvedValue({});
    fireEvent.click(screen.getByRole('button', { name: 'Delete Climb Kilimanjaro' }));
    fireEvent.click(within(screen.getByRole('dialog', { name: 'Delete this from the list?' })).getByRole('button', { name: 'Delete' }));
    await waitFor(() => expect(row(container, 'bucket-kili')).toBeNull());
    expect(deleteBucketItem).toHaveBeenCalledWith('m1', 'bucket-kili');
    expect(onChanged).toHaveBeenCalled();
    expect(container.querySelector('[data-bucket-progress]').textContent).toContain('1 of 2 done');
    expect(document.activeElement).toBe(screen.getByRole('heading', { name: 'Still to do' }));
  });

  it('says a thing done goes with its tick, its photos staying, and says when a delete fails', async () => {
    const { container } = open();
    await waitFor(() => expect(row(container, 'bucket-eiffel')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: 'Delete Kiss at the top of the Eiffel Tower' }));
    const ask = screen.getByRole('dialog', { name: 'Delete this from the list?' });
    expect(ask.textContent).toContain('and its tick with it. Its photos stay on the map.');
    deleteBucketItem.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'No connection.' }));
    fireEvent.click(within(ask).getByRole('button', { name: 'Delete' }));
    expect(await screen.findByText('No connection.')).toBeTruthy();
    expect(row(container, 'bucket-eiffel')).toBeTruthy();
  });

  // 17 Dec 2026, the user's wish: no quote marks round the thing's name
  it('names the thing plainly when a delete fails with no words of its own', async () => {
    const { container } = open();
    await waitFor(() => expect(row(container, 'bucket-eiffel')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: 'Delete Kiss at the top of the Eiffel Tower' }));
    deleteBucketItem.mockRejectedValue(new Error('x'));
    fireEvent.click(within(screen.getByRole('dialog', { name: 'Delete this from the list?' })).getByRole('button', { name: 'Delete' }));
    expect(await screen.findByText('Kiss at the top of the Eiffel Tower couldn’t be deleted. Please try again.')).toBeTruthy();
  });

  it('ticks a thing off, then hands the map the answer and the country to mark', async () => {
    const { onTicked } = open();
    fireEvent.click(await screen.findByRole('button', { name: 'Tick off Swim with dolphins' }));
    const dialog = await screen.findByRole('dialog', { name: 'Tick it off: Swim with dolphins' });
    createMoment.mockResolvedValue({ moment: { id: 'mo-dolphins', bucketItemId: 'bucket-dolphins' } });
    getBucketList.mockResolvedValue(reply([KISS, { ...DOLPHINS, done: true, moment: { id: 'mo-dolphins', photos: [] } }, KILI]));
    fireEvent.click(within(dialog).getByRole('button', { name: 'Tick it off' }));
    await waitFor(() => expect(onTicked).toHaveBeenCalled());
    expect(createMoment).toHaveBeenCalledWith('m1', { countryCode: 'MX', happenedOn: '2024-12-01', datePrecision: 'DAY', bucketItemId: 'bucket-dolphins' });
    const [answer, mark] = onTicked.mock.calls[0];
    expect(answer).toMatchObject({ moment: { id: 'mo-dolphins' }, item: { id: 'bucket-dolphins', done: true }, progress: { items: 3, done: 2 } });
    expect(mark).toEqual({ status: 'VISITED', code: 'MX' });
    await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Tick it off: Swim with dolphins' })).toBeNull());
  });

  // 14 Dec 2026, the user's wish: reaching for the scrollbar, a press just outside lost the form
  it('keeps the tick form open when the dimmed page round it is pressed', async () => {
    open();
    fireEvent.click(await screen.findByRole('button', { name: 'Tick off Swim with dolphins' }));
    const dialog = await screen.findByRole('dialog', { name: 'Tick it off: Swim with dolphins' });
    fireEvent.mouseDown(dialog.parentElement);
    expect(screen.getByRole('dialog', { name: 'Tick it off: Swim with dolphins' })).toBeTruthy();
    fireEvent.click(within(dialog).getByLabelText('Close'));
    await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Tick it off: Swim with dolphins' })).toBeNull());
  });

  // 15 Dec 2026, the user's wishes: never "with" the map's own people, and the people met there
  it('says a thing done was with the people met there, never the map’s own people', async () => {
    const own = [
      { id: 'trav-test', name: 'Charlie', ownsMap: true },
      { id: 'trav-alex', name: 'Alex', ownsMap: true },
    ];
    getBucketList.mockResolvedValue(reply([{ ...KISS, moment: { ...KISS.moment, peopleMet: ['Pierre'] } }, DOLPHINS, KILI]));
    const { container } = open({ travellers: own });
    await waitFor(() => expect(row(container, 'bucket-eiffel')).toBeTruthy());
    openDone(container, 'bucket-eiffel');
    const card = await screen.findByRole('dialog', { name: 'Kiss at the top of the Eiffel Tower' });
    expect(card.textContent).toContain('With Pierre');
    expect(card.textContent).not.toMatch(/Charlie|Alex/);
  });

  it('opens a thing done: its photos, when, who and the story, then shares it', async () => {
    const { container, onShare } = open();
    await waitFor(() => expect(row(container, 'bucket-eiffel')).toBeTruthy());
    openDone(container, 'bucket-eiffel');
    const card = await screen.findByRole('dialog', { name: 'Kiss at the top of the Eiffel Tower' });
    expect(card.textContent).toContain('Done: 14 Apr 2019 · Eiffel Tower, France');
    expect(card.textContent).toContain('With Charlie and Alex');
    expect(card.textContent).toContain('At sunset');
    expect(card.querySelector('[data-bucket-photos] img').getAttribute('src')).toBe('/display.webp');
    fireEvent.click(within(card).getByRole('button', { name: 'Share a picture' }));
    expect(onShare).toHaveBeenCalledWith(KISS, { items: 3, done: 1 });
  });

  it('takes a tick off after asking; its photos stay', async () => {
    const { container, onChanged } = open();
    await waitFor(() => expect(row(container, 'bucket-eiffel')).toBeTruthy());
    openDone(container, 'bucket-eiffel');
    const card = await screen.findByRole('dialog', { name: 'Kiss at the top of the Eiffel Tower' });
    fireEvent.click(within(card).getByRole('button', { name: 'Take it off' }));
    const ask = within(card).getByRole('group', { name: 'Take it off the list of things done?' });
    expect(ask.textContent).toContain('Its photos stay on the map');
    deleteMoment.mockResolvedValue({});
    getBucketList.mockResolvedValue(reply([{ ...KISS, done: false, moment: null }, DOLPHINS, KILI]));
    fireEvent.click(within(ask).getByRole('button', { name: 'Take it off' }));
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(deleteMoment).toHaveBeenCalledWith('mo-kiss');
    await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Kiss at the top of the Eiffel Tower' })).toBeNull());
    await waitFor(() => expect(row(container, 'bucket-eiffel').getAttribute('data-bucket-done')).toBe('false'));
  });

  it('gives a viewer the card with no changes, and no share without the map’s own people', async () => {
    const { container } = open({ canEdit: false, onShare: null });
    await waitFor(() => expect(row(container, 'bucket-eiffel')).toBeTruthy());
    openDone(container, 'bucket-eiffel');
    const card = await screen.findByRole('dialog', { name: 'Kiss at the top of the Eiffel Tower' });
    expect(within(card).queryByRole('button', { name: 'Share a picture' })).toBeNull();
    expect(within(card).queryByRole('button', { name: 'Change' })).toBeNull();
    expect(within(card).queryByRole('button', { name: 'Take it off' })).toBeNull();
  });
});
