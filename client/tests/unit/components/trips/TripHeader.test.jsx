import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import TripHeader from '@/components/trips/TripHeader';
import { tripPostmarkFor } from '@/utils/trips/tripPostmark';
import { putTripTravellers, updateTrip } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ putTripTravellers: vi.fn(), updateTrip: vi.fn() }));

const TRIP = {
  id: 'trip-1',
  mapId: 'map-1',
  mapName: 'Charlie & Alex',
  canOpenMap: true,
  canDelete: true,
  title: 'Italian summer',
  description: 'Pasta.\nGelato.',
  status: 'COMPLETED',
  startDate: '2025-07-01',
  endDate: '2025-07-10',
  role: 'OWNER',
  travellers: [
    { id: 'a', name: 'Charlie' },
    { id: 'b', name: 'Alex' },
  ],
  travellerIds: ['a'],
};

const show = (props = {}) => {
  const handlers = { onChanged: vi.fn(), onShare: vi.fn(), onDelete: vi.fn() };
  const view = render(
    <MemoryRouter>
      <TripHeader trip={TRIP} canEdit {...handlers} {...props} />
    </MemoryRouter>,
  );
  return { ...view, ...handlers };
};

describe('TripHeader', () => {
  beforeEach(() => vi.clearAllMocks());

  it('puts the title in the page’s h1, its status as a tag above it and its dates under it', () => {
    const { container } = show();
    const h1 = container.querySelector('h1#trip-title');
    expect(h1.textContent).toBe('Italian summer');
    const status = container.querySelector('[data-trip-status]');
    expect(status.getAttribute('data-trip-status')).toBe('COMPLETED');
    expect(status.textContent).toBe('Done');
    expect(status.querySelector('svg')).toBeTruthy();
    const dates = container.querySelector('[data-trip-dates]');
    expect(dates.textContent).toBe('1 Jul 2025 – 10 Jul 2025');
    expect(dates.querySelector('svg')).toBeTruthy();
    // In reading order: the tag, the title, the dates, the notes
    const order = [status, h1, dates, screen.getByText(/Pasta\./)];
    for (let i = 1; i < order.length; i += 1) expect(order[i - 1].compareDocumentPosition(order[i]) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  // 15 Dec 2026, the user's wish: "so ugly. and badly arranged"
  it('lines everything up on the left, the way back first, the pencil and bin at the far right', () => {
    const { container } = show({ travelDesk: <button type='button'>Travel Desk</button> });
    const header = container.querySelector('[data-trip-header]');
    expect(header.querySelector('[data-atlas-title]')).toBeNull();
    const back = header.querySelector('a');
    const tools = header.querySelector('[data-trip-tools]');
    expect(back.compareDocumentPosition(header.querySelector('h1')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(tools.parentElement).toBe(back.closest('[data-trip-nav]').parentElement);
    const edit = tools.querySelector('[data-trip-edit]');
    const remove = tools.querySelector('[data-trip-delete]');
    for (const button of [edit, remove]) {
      expect(button.textContent).toBe('');
      expect(button.querySelector('svg')).toBeTruthy();
      expect(button.className).toContain('rounded-full');
    }
    expect(edit.getAttribute('aria-label')).toBe('Edit trip');
    expect(remove.getAttribute('aria-label')).toBe('Delete trip');
    expect(remove.className).toContain('btn-danger');
    // The Travel Desk and Share beside the title from sm
    const actions = header.querySelector('[data-trip-actions]');
    expect(actions.parentElement.className).toContain('sm:grid-cols-[minmax(0,1fr)_auto]');
    expect([...actions.querySelectorAll('button')].map((b) => b.textContent)).toEqual(['Travel Desk', 'Share']);
  });

  // 29 Dec 2026, the user's wish: no partner desk until there are real partners
  it('hides the row beside the title when the desk draws nothing and there is no Share', () => {
    const NoDesk = () => null;
    const { container } = show({ canEdit: false, onShare: null, onDelete: null, travelDesk: <NoDesk /> });
    const actions = container.querySelector('[data-trip-actions]');
    expect(actions.childElementCount).toBe(0);
    expect(actions.className.split(' ')).toContain('empty:hidden');
  });

  // 19 Dec 2026, the user's wish: "The header needs restyling as well to match the theme. Check out
  // the other pages"
  it('draws its top as the other pages’ tops, on the page’s paper: the status between gold lines, the h1, the swash', () => {
    const { container } = show({ tripsHref: '/maps/map-1/trips' });
    const header = container.querySelector('[data-trip-header]');
    // No card round it; its words the ground's
    expect(header.closest('[data-atlas-card], .ticket-edge')).toBeNull();
    expect(header.className).toContain('text-ground-ink');
    const kicker = header.querySelector('[data-trip-status]').closest('p');
    expect(kicker.querySelectorAll('span[aria-hidden="true"].bg-ground-gold')).toHaveLength(2);
    const h1 = header.querySelector('h1');
    expect(h1.className).toContain('text-ground-title');
    expect(h1.className).toContain('font-bold');
    expect(h1.nextElementSibling.getAttribute('data-gold-swash')).toBe('');
    // The way back and "All trips" as navy pills
    for (const link of header.querySelectorAll('[data-trip-nav] > *')) expect(link.className).toContain('rounded-full');
    // Who's on it, on a card of its own under the top
    const people = container.querySelector('[data-trip-people]');
    expect(people.previousElementSibling).toBe(header);
    expect(people.querySelector('[data-traveller-chips]')).toBeTruthy();
  });

  it('has no card under the top with no one to list, nothing to edit and nothing to say', () => {
    const { container } = show({ trip: { ...TRIP, travellers: [] }, canEdit: false, onDelete: null });
    expect(container.querySelector('[data-trip-people]')).toBeNull();
  });

  // 15 Dec 2026, the user's report: "on this page i have no way to see my other trips or planned
  // trips"; since 21 Dec 2026 (the user's wish) a link to the map's trips page, no longer a dialog
  it('puts “All trips” beside the way back, a link to the map’s trips page', () => {
    const { container } = show({ tripsHref: '/maps/map-1/trips' });
    const nav = container.querySelector('nav[data-trip-nav]');
    expect(nav.getAttribute('aria-label')).toBe('Trips');
    const all = nav.querySelector('[data-all-trips]');
    expect([...nav.children].map((el) => el.textContent)).toEqual(['Back to Charlie & Alex', 'All trips']);
    expect(all.tagName).toBe('A');
    expect(all.getAttribute('href')).toBe('/maps/map-1/trips');
    expect(all.getAttribute('aria-haspopup')).toBeNull();
  });

  it('has no “All trips” without its list', () => {
    expect(show().container.querySelector('[data-all-trips]')).toBeNull();
  });

  // 15 Dec 2026, the user's wish: "Who's going" on a trip from the past; since 20 Dec 2026 (the
  // people ticket) its words head the ticket's half, the chips' legend read out alone
  it('names who’s on the trip in its tense, over their names', () => {
    const legendOf = (status) => {
      const { container, unmount } = show({ trip: { ...TRIP, status } });
      const chips = container.querySelector('[data-traveller-chips]');
      const heading = container.querySelector('[data-trip-people-part="who"] [data-ticket-part-heading]');
      const words = [chips.querySelector('legend').textContent, heading.textContent];
      expect(chips.querySelector('legend').className).toContain('sr-only');
      expect(heading.getAttribute('aria-hidden')).toBe('true');
      unmount();
      return words;
    };
    expect(legendOf('COMPLETED')).toEqual(['Who went', 'Who went']);
    expect(legendOf('ACTIVE')).toEqual(['Who’s travelling', 'Who’s travelling']);
    expect(legendOf('PLANNED')).toEqual(['Who’s going', 'Who’s going']);
  });

  it('says what someone added to the trip may do', () => {
    const { container } = show({ trip: { ...TRIP, role: 'VIEWER' }, canEdit: false });
    expect(container.querySelector('[data-trip-dates]').textContent).toBe('1 Jul 2025 – 10 Jul 2025 · You can view');
  });

  it('links back to its map for someone who can open it, never through a share link', () => {
    const { container, unmount } = show();
    expect(container.querySelector('a').getAttribute('href')).toBe('/maps/map-1');
    expect(container.querySelector('a').textContent).toBe('Back to Charlie & Alex');
    unmount();
    const shared = show({ linkToMap: false });
    expect(shared.container.querySelector('a')).toBeNull();
    shared.unmount();
    const tripOnly = show({ trip: { ...TRIP, canOpenMap: false } });
    expect(tripOnly.container.querySelector('a')).toBeNull();
  });

  it('shows the notes and who went', () => {
    show();
    expect(screen.getByText(/Pasta\./)).toBeTruthy();
    expect(screen.getByText('Charlie').closest('button').getAttribute('aria-pressed')).toBe('true');
    expect(screen.getByText('Alex').closest('button').getAttribute('aria-pressed')).toBe('false');
  });

  it('saves a change of who went', async () => {
    const updated = { ...TRIP, travellerIds: ['a', 'b'] };
    putTripTravellers.mockResolvedValue({ trip: updated });
    const { onChanged } = show();
    fireEvent.click(screen.getByText('Alex'));
    await waitFor(() => expect(onChanged).toHaveBeenCalledWith(updated));
    expect(putTripTravellers).toHaveBeenCalledWith('trip-1', ['a', 'b']);
  });

  it('says why a change of who went failed', async () => {
    putTripTravellers.mockRejectedValue(new Error('x'));
    show();
    fireEvent.click(screen.getByText('Alex'));
    expect((await screen.findByRole('alert')).textContent).toBe('That change could not be saved.');
  });

  it('shows only the chosen travellers, with no buttons, to a viewer', () => {
    show({ canEdit: false, onShare: null, onDelete: null });
    expect(screen.getByText('Charlie').tagName).toBe('SPAN');
    expect(screen.queryByText('Alex')).toBeNull();
    expect(screen.queryByLabelText('Edit trip')).toBeNull();
    expect(screen.queryByLabelText('Delete trip')).toBeNull();
    expect(document.querySelector('[data-trip-tools]')).toBeNull();
  });

  it('shares and deletes', () => {
    const { onShare, onDelete } = show({ travelDesk: <button type='button'>Travel Desk</button> });
    fireEvent.click(screen.getByText('Share'));
    expect(onShare).toHaveBeenCalled();
    fireEvent.click(screen.getByLabelText('Delete trip'));
    expect(onDelete).toHaveBeenCalled();
  });

  // Sending a copy to someone who was there (docs/API.md "Sending a trip"; 25 Dec 2026)
  it('offers "Send a copy" under who went, only when given it, leaving the top row as it was', () => {
    const onSendCopy = vi.fn();
    show({ onSendCopy });
    const who = document.querySelector('[data-trip-people-part="who"]');
    expect(who.textContent).toContain('Send a copy');
    expect([...document.querySelector('[data-trip-actions]').querySelectorAll('button')].map((b) => b.textContent)).toEqual(['Share']);
    fireEvent.click(screen.getByText('Send a copy'));
    expect(onSendCopy).toHaveBeenCalled();
  });

  it('has no "Send a copy" without it', () => {
    show();
    expect(screen.queryByText('Send a copy')).toBeNull();
  });

  it('offers no delete to someone added to the trip alone', () => {
    show({ trip: { ...TRIP, canDelete: false, role: 'EDITOR' } });
    expect(screen.getByLabelText('Edit trip')).toBeTruthy();
    expect(screen.queryByLabelText('Delete trip')).toBeNull();
  });

  it('says why an unverified editor’s controls are missing', () => {
    show({ canEdit: false, locked: true, onShare: null, onDelete: null });
    expect(screen.getByText(/Verify your email address to change this trip, its stops, moments or photos/)).toBeTruthy();
  });

  it('edits the trip in the same card, keeping the h1', { timeout: 20000 }, async () => {
    const updated = { ...TRIP, title: 'Italian summer 2025' };
    updateTrip.mockResolvedValue({ trip: updated });
    const { container, onChanged } = show({ travelDesk: <button type='button'>Travel Desk</button> });
    fireEvent.click(screen.getByLabelText('Edit trip'));
    expect(screen.getByText('Edit trip', { selector: 'h2' })).toBeTruthy();
    // The buttons go while the form shows
    expect(container.querySelector('[data-trip-tools]')).toBeNull();
    expect(container.querySelector('[data-trip-actions]')).toBeNull();
    const title = await screen.findByLabelText(/^Title/, {}, { timeout: 10000 });
    expect(title.value).toBe('Italian summer');
    // No traveller chips in the edit form
    expect(screen.queryByText('Charlie')).toBeNull();
    fireEvent.change(title, { target: { value: 'Italian summer 2025' } });
    fireEvent.click(screen.getByText('Save trip'));
    await waitFor(() => expect(onChanged).toHaveBeenCalledWith(updated));
    expect(updateTrip).toHaveBeenCalledWith('trip-1', expect.objectContaining({ title: 'Italian summer 2025', status: 'COMPLETED' }));
    expect(updateTrip.mock.calls[0][1]).not.toHaveProperty('travellerIds');
    await waitFor(() => expect(screen.queryByLabelText(/^Title/)).toBeNull());
    expect(container.querySelector('h1#trip-title')).toBeTruthy();
  });

  // 20 Dec 2026, the user's wish: "merge these two and style them better" (who went and On your maps)
  it('puts who went and the trip on your maps on one ticket, behind a punched perforation', () => {
    const { container } = show({ myMaps: <section data-my-maps-half aria-label='On your maps' /> });
    const ticket = container.querySelector('[data-trip-people]');
    expect(ticket.className).toContain('stub-ticket');
    expect(ticket.className).toContain('lg:grid-cols-[minmax(0,1fr)_minmax(0,1.6fr)]');
    const who = ticket.querySelector('[data-trip-people-part="who"]');
    // Its heading a picture of the chips' own legend, which names them
    const heading = who.querySelector('[data-ticket-part-heading]');
    expect(heading.getAttribute('aria-hidden')).toBe('true');
    expect(heading.textContent).toBe('Who went');
    expect(screen.getByRole('group', { name: 'Who went' })).toBeTruthy();
    const maps = ticket.querySelector('[data-trip-people-maps]');
    expect(maps.querySelector('[data-my-maps-half]')).toBeTruthy();
    expect(maps.className).toContain('border-dashed');
    expect(maps.className).toContain('lg:border-l-2');
    const notches = maps.querySelectorAll('[data-ticket-notch]');
    expect(notches).toHaveLength(2);
    for (const notch of notches) expect(notch.className).toContain('atlas-navy');
  });

  it('has no perforation with one half alone, and keeps the maps half while the trip is edited', async () => {
    const viewer = show({ trip: { ...TRIP, travellers: [] }, canEdit: false, onDelete: null, myMaps: <section data-my-maps-half /> });
    const ticket = viewer.container.querySelector('[data-trip-people]');
    expect(ticket.querySelector('[data-trip-people-part="who"]')).toBeNull();
    expect(ticket.querySelector('[data-ticket-notch]')).toBeNull();
    expect(ticket.querySelector('[data-trip-people-maps]').className).not.toContain('border-dashed');
    viewer.unmount();
    const { container } = show({ myMaps: <section data-my-maps-half /> });
    fireEvent.click(screen.getByLabelText('Edit trip'));
    expect(container.querySelector('[data-trip-edit-card]')).toBeTruthy();
    // Who went goes while the form shows; the maps half stays, alone, with no perforation
    expect(container.querySelector('[data-trip-people-part="who"]')).toBeNull();
    expect(container.querySelector('[data-trip-people] [data-my-maps-half]')).toBeTruthy();
    expect(container.querySelector('[data-trip-people] [data-ticket-notch]')).toBeNull();
  });

  it('cancels editing', async () => {
    show();
    fireEvent.click(screen.getByLabelText('Edit trip'));
    fireEvent.click(await screen.findByText('Cancel'));
    expect(screen.queryByLabelText(/^Title/)).toBeNull();
    expect(screen.getByLabelText('Edit trip')).toBeTruthy();
  });
});

// 21 Dec 2026, the user's wish: "add the country/s and contenent/s to the hero below the title"
describe('TripHeader’s places', () => {
  const stop = (countryCode) => ({ id: countryCode, countryCode });

  it('names its countries and continents under the title, each once in the stops’ order, before the dates', () => {
    const { container } = show({ trip: { ...TRIP, stops: [stop('US'), stop('MX'), stop('US'), stop('JP')] } });
    const places = container.querySelector('[data-trip-places]');
    expect(places.querySelector('[data-trip-countries]').textContent).toBe('United States, Mexico and Japan');
    expect(places.querySelector('[data-trip-continents]').textContent).toBe('North America and Asia');
    // Read out as one sentence; its marks are pictures
    expect(places.textContent).toBe('United States, Mexico and Japan·, in North America and Asia');
    for (const icon of places.querySelectorAll('svg')) expect(icon.getAttribute('aria-hidden')).toBe('true');
    const swash = container.querySelector('h1').nextElementSibling;
    expect(swash.nextElementSibling).toBe(places);
    expect(places.nextElementSibling).toBe(container.querySelector('[data-trip-dates]'));
  });

  it('says a UK nation, a region and a special place by their own names', () => {
    const { container } = show({ trip: { ...TRIP, stops: [stop('XC'), stop('XB'), stop('XN')] } });
    expect(container.querySelector('[data-trip-countries]').textContent).toBe('Scotland, Bali and North Pole');
    // The North Pole is on no continent
    expect(container.querySelector('[data-trip-continents]').textContent).toBe('Europe and Asia');
  });

  it('has no line with no stops', () => {
    expect(show().container.querySelector('[data-trip-places]')).toBeNull();
    expect(show({ trip: { ...TRIP, stops: [] } }).container.querySelector('[data-trip-places]')).toBeNull();
  });
});

// 21 Dec 2026, the user's wish: "i want a plus icon to add more people to a trip"
describe('TripHeader’s people who came along', () => {
  beforeEach(() => vi.clearAllMocks());

  it('gives an editor a round plus beside “Who went” that opens a box for a name', () => {
    const { container } = show();
    const plus = container.querySelector('[data-trip-add-companion]');
    expect(plus.getAttribute('aria-label')).toBe('Add someone who came along');
    expect(plus.getAttribute('aria-expanded')).toBe('false');
    expect(plus.className).toContain('rounded-full');
    expect(plus.className).toContain('btn-paper');
    // Level with the heading
    expect(plus.parentElement.querySelector('[data-ticket-part-heading]')).toBeTruthy();
    expect(container.querySelector('[data-trip-companion-field]')).toBeNull();
    fireEvent.click(plus);
    const field = container.querySelector('[data-trip-companion-field]');
    expect(plus.getAttribute('aria-expanded')).toBe('true');
    expect(plus.getAttribute('aria-controls')).toBe(field.id);
    expect(plus.getAttribute('aria-label')).toBe('Stop adding people');
    expect(plus.getAttribute('data-trip-add-companion')).toBe('cancel');
    expect(plus.className).toContain('btn-danger');
    expect(document.activeElement).toBe(screen.getByLabelText('Someone who came along'));
    fireEvent.click(plus);
    expect(container.querySelector('[data-trip-companion-field]')).toBeNull();
  });

  it('saves a name typed, with Enter or the plus, and keeps the box open for the next', async () => {
    const updated = { ...TRIP, companions: ['Lena'] };
    updateTrip.mockResolvedValue({ trip: updated });
    const { container, onChanged } = show();
    fireEvent.click(container.querySelector('[data-trip-add-companion]'));
    const box = screen.getByLabelText('Someone who came along');
    fireEvent.change(box, { target: { value: '  Lena ' } });
    fireEvent.keyDown(box, { key: 'Enter' });
    await waitFor(() => expect(onChanged).toHaveBeenCalledWith(updated));
    expect(updateTrip).toHaveBeenCalledWith('trip-1', { companions: ['Lena'] });
    await waitFor(() => expect(box.value).toBe(''));
    expect(container.querySelector('[data-trip-companion-field]')).toBeTruthy();
    fireEvent.change(box, { target: { value: 'Tom' } });
    fireEvent.click(container.querySelector('[data-trip-companion-add]'));
    await waitFor(() => expect(updateTrip).toHaveBeenCalledTimes(2));
    expect(updateTrip).toHaveBeenLastCalledWith('trip-1', { companions: ['Tom'] });
  });

  it('saves nothing for a name already there, whatever its capitals', () => {
    const { container } = show({ trip: { ...TRIP, companions: ['Lena'] } });
    fireEvent.click(container.querySelector('[data-trip-add-companion]'));
    const box = screen.getByLabelText('Someone who came along');
    fireEvent.change(box, { target: { value: 'LENA' } });
    fireEvent.keyDown(box, { key: 'Enter' });
    expect(updateTrip).not.toHaveBeenCalled();
    expect(box.value).toBe('');
  });

  it('keeps the name typed and says why when it can’t be saved', async () => {
    updateTrip.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Write up to 20 names of people who came along, each a line of text.' }));
    const { container } = show();
    fireEvent.click(container.querySelector('[data-trip-add-companion]'));
    const box = screen.getByLabelText('Someone who came along');
    fireEvent.change(box, { target: { value: 'Lena' } });
    fireEvent.keyDown(box, { key: 'Enter' });
    expect((await screen.findByRole('alert')).textContent).toBe('Write up to 20 names of people who came along, each a line of text.');
    expect(box.value).toBe('Lena');
  });

  it('shows the people who came along after the map’s travellers, each with a cross to take them off', async () => {
    const updated = { ...TRIP, companions: ['Tom'] };
    updateTrip.mockResolvedValue({ trip: updated });
    const { container, onChanged } = show({ trip: { ...TRIP, companions: ['Lena', 'Tom'] } });
    const group = screen.getByRole('group', { name: 'Who went' });
    const tags = [...group.querySelectorAll('[data-trip-companion]')];
    expect(tags.map((tag) => tag.getAttribute('data-trip-companion'))).toEqual(['Lena', 'Tom']);
    // After the travellers' chips, in their row
    const chips = group.querySelectorAll('[data-traveller-chip]');
    expect(chips[chips.length - 1].compareDocumentPosition(tags[0]) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(tags[0].parentElement).toBe(chips[0].parentElement);
    fireEvent.click(screen.getByLabelText('Take Lena off the trip'));
    await waitFor(() => expect(onChanged).toHaveBeenCalledWith(updated));
    expect(updateTrip).toHaveBeenCalledWith('trip-1', { companions: ['Tom'] });
    expect(container.querySelector('[data-trip-companion-field]')).toBeNull();
  });

  it('shows them to a viewer with nothing to change, and no plus', () => {
    const { container } = show({ trip: { ...TRIP, companions: ['Lena'] }, canEdit: false, onShare: null, onDelete: null });
    expect(container.querySelector('[data-trip-companion="Lena"]').textContent).toBe('Lena');
    expect(container.querySelector('[data-trip-companion-remove]')).toBeNull();
    expect(container.querySelector('[data-trip-add-companion]')).toBeNull();
  });

  it('lists them for a viewer when none of the map’s travellers went', () => {
    const { container } = show({ trip: { ...TRIP, travellerIds: [], travellers: [], companions: ['Lena'] }, canEdit: false, onDelete: null });
    const who = container.querySelector('[data-trip-people-part="who"]');
    expect(who.querySelector('[data-ticket-part-heading]').textContent).toBe('Who went');
    expect(who.querySelector('[data-trip-companion="Lena"]')).toBeTruthy();
  });

  it('gives an unverified editor no plus', () => {
    const { container } = show({ canEdit: false, locked: true, onShare: null, onDelete: null });
    expect(container.querySelector('[data-trip-add-companion]')).toBeNull();
  });
});

// 21 Dec 2026, the user's wish: "this page should have a image on the right in the hero taken from
// the trips photo list, a random one each time"
describe('TripHeader’s photo', () => {
  const picture = { id: 'p-1', kind: 'PHOTO', caption: 'Sunset over Florence', displayUrl: 'florence.jpg', thumbUrl: 'florence-thumb.jpg' };

  // 22 Dec 2026, the user's wish: "a combination of these country stamps and the little stamps"
  it('puts the photo’s country’s stamp on its print’s bottom corner, inside it on a phone, where its country has one', () => {
    const stamp = show({ picture: { ...picture, countryCode: 'IT' } }).container.querySelector('[data-trip-hero-photo] svg[data-trip-hero-stamp="IT"]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.textContent).toContain('ROME');
    expect(stamp.getAttribute('class').split(' ')).toEqual(expect.arrayContaining(['left-0', 'sm:left-[-4%]', 'stamp-cream-in-dark']));
    cleanup();
    expect(show({ picture: { ...picture, countryCode: 'BD' } }).container.querySelector('[data-trip-hero-stamp]')).toBeNull();
  });

  // 23 Dec 2026, the user's wish: the daily landmark's mix of stamps, different per page
  it('picks the postmark by the photo’s country, so trips don’t all wear the same one', () => {
    expect(tripPostmarkFor('IT').bottom).toBe('MAIL');
    const postmark = show({ picture: { ...picture, countryCode: 'IT' } }).container.querySelector('[data-trip-hero-postmark]');
    expect(postmark.getAttribute('data-trip-hero-postmark')).toBe('mail');
    expect(postmark.getAttribute('class')).toContain('postmark-blue');
    expect(postmark.textContent).toBe('AIRMAIL');
  });

  it('puts one of the trip’s photos on a print beside the title, under a postmark, named by its caption', () => {
    const { container } = show({ picture });
    const print = container.querySelector('[data-trip-hero-photo="p-1"]');
    expect(print.querySelector('img').getAttribute('src')).toBe('florence.jpg');
    expect(print.querySelector('img').getAttribute('alt')).toBe('Sunset over Florence');
    expect(print.querySelector('.deckle-print')).toBeTruthy();
    const postmark = print.querySelector('[data-trip-hero-postmark]');
    expect(postmark.getAttribute('aria-hidden')).toBe('true');
    // Inside the print's corner on a phone, where the print is the column's whole width (hanging
    // past it made the page wider than the screen), over its edge from sm
    expect(postmark.getAttribute('class').split(' ')).toEqual(expect.arrayContaining(['right-0', 'sm:right-[-4%]']));
    // No country, no country stamp
    expect(print.querySelector('[data-trip-hero-stamp]')).toBeNull();
    // In the header, beside the words from lg
    expect(print.closest('header[data-trip-header]')).toBeTruthy();
    expect(print.parentElement.className).toContain('lg:grid-cols-[minmax(0,1fr)_minmax(0,26rem)]');
  });

  it('names a photo with no caption as one from the trip, and shows none with no photo or while editing', async () => {
    const { container, unmount } = show({ picture: { ...picture, caption: null } });
    expect(container.querySelector('[data-trip-hero-photo] img').getAttribute('alt')).toBe(`A photo from ${TRIP.title}`);
    fireEvent.click(screen.getByLabelText('Edit trip'));
    await screen.findByText('Cancel');
    expect(container.querySelector('[data-trip-hero-photo]')).toBeNull();
    unmount();
    expect(show().container.querySelector('[data-trip-hero-photo]')).toBeNull();
  });
});
