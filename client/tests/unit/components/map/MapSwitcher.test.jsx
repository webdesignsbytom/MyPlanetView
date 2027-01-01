import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { useLocation } from 'react-router-dom';
import MapSwitcher from '@/components/map/MapSwitcher';
import MapSwitcherItem from '@/components/map/MapSwitcherItem';
import NewMapForm from '@/components/map/NewMapForm';
import { createMap } from '@/api/travelApi';
import { getMyTripOffers } from '@/api/tripOffersApi';
import { getBilling } from '@/api/plansApi';
import { forgetMapLists, myMaps, sharedTrips } from '@/utils/map/mapListCache';
import { SiteLookContext } from '@/components/site/siteLook';
import { withProviders } from './helpers';

vi.mock('@/api/travelApi', () => ({ createMap: vi.fn() }));
vi.mock('@/api/tripOffersApi', () => ({ getMyTripOffers: vi.fn() }));
vi.mock('@/api/plansApi', () => ({ getBilling: vi.fn() }));
vi.mock('@/utils/map/mapListCache', () => ({
  forgetMapLists: vi.fn(),
  myMaps: { peek: vi.fn(), load: vi.fn() },
  sharedTrips: { peek: vi.fn(), load: vi.fn() },
}));
vi.mock('@/components/map/MapBinSection', () => ({
  default: ({ userId, locked, onOpened }) => (
    <button type='button' data-map-bin={userId} data-locked={String(locked)} onClick={onOpened}>
      Bin
    </button>
  ),
}));
vi.mock('@/components/trips/TripCard', () => ({ default: ({ trip, subtitle }) => <li data-trip-card={trip.id}>{`${trip.title} (${subtitle})`}</li> }));
vi.mock('@/components/plans/ExtraMapDialog', () => ({
  default: ({ reason, pendingMap, onPaid, onClose }) => (
    <div data-extra-map={reason} data-pending={pendingMap.name}>
      <button type='button' onClick={onPaid}>
        Paid
      </button>
      <button type='button' onClick={onClose}>
        Not now
      </button>
    </div>
  ),
}));

const MAPS = [
  { id: 'm1', name: 'My map', role: 'OWNER', counts: { countries: 1, photos: 3 } },
  { id: 'm2', name: 'The Morgans', role: 'VIEWER', ownerName: 'Alex', counts: { countries: 4, photos: 1 } },
];

function Where() {
  return <p data-where={useLocation().pathname} />;
}

const open = (props = {}) => {
  const onClose = vi.fn();
  const result = render(
    withProviders(
      <>
        <MapSwitcher currentMapId='m1' userId='u1' userName='Charlie' onClose={onClose} {...props} />
        <Where />
      </>,
      { route: '/maps/m1' },
    ),
  );
  return { ...result, onClose, where: () => result.container.querySelector('[data-where]').getAttribute('data-where') };
};

beforeEach(() => {
  vi.clearAllMocks();
  myMaps.peek.mockReturnValue(null);
  sharedTrips.peek.mockReturnValue(null);
  myMaps.load.mockResolvedValue(MAPS);
  sharedTrips.load.mockResolvedValue([{ id: 't1', title: 'Stag do', mapName: 'Tom’s map' }]);
  getMyTripOffers.mockResolvedValue({ offers: [] });
  // Room for a new map, unless a test says otherwise
  getBilling.mockResolvedValue({ plan: 'FREE', currency: 'GBP', canCreateMap: true });
});

// Trips people sent you (docs/API.md "Sending a trip"; 25 Dec 2026)
describe('MapSwitcher: sent to you', () => {
  it('lists each trip waiting for you, linking to its page; none, no section', async () => {
    getMyTripOffers.mockResolvedValue({ offers: [{ id: 'o1', from: 'Alex Morgan', trip: { title: 'Spain at Easter' } }] });
    const { onClose, where } = open();
    await waitFor(() => expect(document.querySelector('[data-sent-to-you]')).toBeTruthy());
    const link = document.querySelector('[data-sent-to-you-trip]');
    expect(link.textContent).toBe('Spain at EasterFrom Alex Morgan: save it to your map');
    fireEvent.click(link);
    expect(where()).toBe('/sent-trip/o1');
    expect(onClose).toHaveBeenCalled();
  });

  it('shows no section when nothing is waiting, or the list fails', async () => {
    getMyTripOffers.mockRejectedValue(new Error('offline'));
    open();
    await waitFor(() => expect(myMaps.load).toHaveBeenCalled());
    expect(document.querySelector('[data-sent-to-you]')).toBeNull();
  });
});

describe('MapSwitcherItem', () => {
  it('links to the map, saying whose it is and what is on it', () => {
    const onPick = vi.fn();
    const { container } = render(withProviders(<ul><MapSwitcherItem map={MAPS[1]} current={false} onPick={onPick} /></ul>));
    const link = container.querySelector('a');
    expect(link.getAttribute('href')).toBe('/maps/m2');
    expect(link.hasAttribute('aria-current')).toBe(false);
    expect(link.getAttribute('data-map-item')).toBe('');
    expect(container.querySelector('[data-open-now]')).toBeNull();
    expect(link.textContent).not.toContain('Open now');
    expect(link.textContent).toContain('Viewer, Alex’s map · 4 countries · 1 photo');
    fireEvent.click(link);
    expect(onPick).toHaveBeenCalled();
  });

  // 14 Dec 2026, the user's report: a solid edge against dashed ones didn't show which was open;
  // 19 Dec 2026, the user's design: a burgundy ticket (styles/mapTicket.css) with a gold tick
  it('marks the open map with a tick, "Open now" to screen readers, and says nothing of whose for your own', () => {
    const { container } = render(withProviders(<ul><MapSwitcherItem map={MAPS[0]} current onPick={() => {}} /></ul>));
    const link = container.querySelector('a');
    expect(link.getAttribute('aria-current')).toBe('page');
    expect(link.getAttribute('data-map-item')).toBe('open');
    const tick = container.querySelector('[data-open-now]');
    expect(tick.textContent).toBe('Open now');
    expect(tick.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    expect(tick.querySelector('.sr-only').textContent).toBe('Open now');
    expect(link.textContent).toContain('1 country · 3 photos');
    expect(link.textContent).not.toContain('Owner');
  });

  // 19 Dec 2026, the user's design: a ticket with a gold world map, a line, then the name over what's on it
  it('is a ticket: a world map, a line, then the name over what is on it', () => {
    const { container } = render(withProviders(<ul><MapSwitcherItem map={MAPS[1]} current={false} onPick={() => {}} /></ul>));
    const link = container.querySelector('a');
    expect(link.classList.contains('map-ticket')).toBe(true);
    const [icon, divider, words] = link.children;
    expect(icon.hasAttribute('data-world-map-icon')).toBe(true);
    expect(icon.getAttribute('aria-hidden')).toBe('true');
    expect(icon.className).toContain('text-atlas-gold');
    expect(icon.style.maskImage).toContain('world-land');
    expect(divider.hasAttribute('data-ticket-divider')).toBe(true);
    expect(divider.getAttribute('aria-hidden')).toBe('true');
    expect(words.children[0].textContent).toBe('The Morgans');
    expect(words.children[0].className).toContain('font-bold');
    expect(words.children[1].textContent).toBe('Viewer, Alex’s map · 4 countries · 1 photo');
  });
});

describe('NewMapForm', () => {
  it('needs a name', () => {
    const onCreate = vi.fn();
    render(<NewMapForm firstTraveller='Charlie' onCreate={onCreate} onCancel={() => {}} />);
    fireEvent.click(screen.getByText('Create map'));
    expect(screen.getByRole('alert').textContent).toBe('Give the map a name.');
    expect(onCreate).not.toHaveBeenCalled();
  });

  it('makes a couple’s map with you as its first traveller', async () => {
    const onCreate = vi.fn().mockResolvedValue();
    render(<NewMapForm firstTraveller='Charlie' onCreate={onCreate} onCancel={() => {}} />);
    fireEvent.change(screen.getByLabelText(/Map name/), { target: { value: '  Our trips ' } });
    fireEvent.click(screen.getByText('Create map'));
    await waitFor(() => expect(onCreate).toHaveBeenCalledWith({ name: 'Our trips', groupType: 'COUPLE', travellers: [{ name: 'Charlie' }] }));
  });

  // 2 Jan 2027, the browser test run's finding 5 (and 35): the whole name went in the first name
  it('splits your name into the traveller’s first and last names', async () => {
    const onCreate = vi.fn().mockResolvedValue();
    render(<NewMapForm firstTraveller='  Riley  Anne Morgan ' onCreate={onCreate} onCancel={() => {}} />);
    fireEvent.change(screen.getByLabelText(/Map name/), { target: { value: 'Ours' } });
    fireEvent.click(screen.getByText('Create map'));
    await waitFor(() => expect(onCreate).toHaveBeenCalled());
    expect(onCreate.mock.calls[0][0].travellers).toEqual([{ name: 'Riley', lastName: 'Anne Morgan' }]);
  });

  // 2 Jan 2027, the browser test run's finding 35: the cost of a map past the free ones on the button
  it('says the price on its button when the map must be paid for, and makes it the same way', async () => {
    const onCreate = vi.fn().mockResolvedValue();
    render(<NewMapForm firstTraveller='Charlie' price='£2.99 a month' onCreate={onCreate} onCancel={() => {}} />);
    expect(screen.queryByText('Create map')).toBeNull();
    fireEvent.change(screen.getByLabelText(/Map name/), { target: { value: 'Fourth' } });
    fireEvent.click(screen.getByText('Create new map for £2.99 a month'));
    await waitFor(() => expect(onCreate).toHaveBeenCalledWith({ name: 'Fourth', groupType: 'COUPLE', travellers: [{ name: 'Charlie' }] }));
  });

  // 2 Jan 2027, finding 35 at phone width: the priced button pushed the form off the screen; the
  // user's yes: on its own line above Cancel, full width, the lettering the same size
  it('puts the priced button on its own line above Cancel, its words breaking on a narrow screen', () => {
    const { container, unmount } = render(<NewMapForm firstTraveller='Charlie' price='£29.00 a year' onCreate={() => {}} onCancel={() => {}} />);
    const row = container.querySelector('[data-new-map-buttons]');
    expect(row.getAttribute('data-new-map-buttons')).toBe('stacked');
    // One column at every width: the pair never fits side by side in the panel
    expect(row.className.split(' ')).toEqual(['grid', 'gap-2']);
    const [cancel, create] = row.querySelectorAll('button');
    expect(cancel.textContent).toBe('Cancel');
    // First when stacked, whatever the order in the page
    expect(create.className.split(' ')).toContain('row-start-1');
    expect(create.className).not.toContain('row-start-auto');
    // One size of lettering for both (Button's usual size)
    expect(create.className).toContain('[--btn-size:1.125rem]');
    expect(cancel.className).toContain('[--btn-size:1.125rem]');
    // A break after "Create new map" below 450px wide, the same words either way
    expect(create.querySelector('br').getAttribute('class')).toBe('min-[450px]:hidden');
    expect(create.textContent).toBe('Create new map for £29.00 a year');
    unmount();

    // Without a price: side by side from 329px wide, Cancel then "Create map", as before;
    // stacked the same way below it
    const plain = render(<NewMapForm firstTraveller='Charlie' onCreate={() => {}} onCancel={() => {}} />);
    const plainRow = plain.container.querySelector('[data-new-map-buttons]');
    expect(plainRow.getAttribute('data-new-map-buttons')).toBe('row');
    expect(plainRow.className.split(' ')).toEqual(['grid', 'gap-2', 'min-[329px]:grid-row', 'min-[329px]:justify-end']);
    const plainCreate = plainRow.querySelectorAll('button')[1];
    expect(plainCreate.textContent).toBe('Create map');
    expect(plainCreate.className).toContain('row-start-1 min-[329px]:row-start-auto');
    expect(plainCreate.querySelector('br')).toBeNull();
  });

  it('calls you "Me" without a name, and says why a map wasn’t made', async () => {
    const onCreate = vi.fn().mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Too many maps today.' }));
    const onCancel = vi.fn();
    render(<NewMapForm onCreate={onCreate} onCancel={onCancel} />);
    fireEvent.change(screen.getByLabelText(/Map name/), { target: { value: 'Solo' } });
    fireEvent.click(screen.getByText('Create map'));
    expect((await screen.findByRole('alert')).textContent).toBe('Too many maps today.');
    expect(onCreate.mock.calls[0][0].travellers).toEqual([{ name: 'Me' }]);
    fireEvent.click(screen.getByText('Cancel'));
    expect(onCancel).toHaveBeenCalled();
  });
});

describe('MapSwitcher', () => {
  it('loads your maps, then the ones shared with you and the group trips', async () => {
    const { container } = open();
    expect(screen.getByText('Loading your maps…')).toBeTruthy();
    expect(await screen.findByText('Shared with you')).toBeTruthy();
    expect(container.querySelector('a[aria-current="page"]').getAttribute('href')).toBe('/maps/m1');
    expect(screen.getByText('Group trips')).toBeTruthy();
    expect(container.querySelector('[data-trip-card="t1"]').textContent).toBe('Stag do (Tom’s map)');
    expect(myMaps.load).toHaveBeenCalledWith('u1');
  });

  it('shows the lists from earlier at once', () => {
    myMaps.peek.mockReturnValue(MAPS);
    myMaps.load.mockReturnValue(new Promise(() => {}));
    open();
    expect(screen.queryByText('Loading your maps…')).toBeNull();
    expect(screen.getByText('The Morgans')).toBeTruthy();
  });

  it('says when the maps can’t be loaded', async () => {
    myMaps.load.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    open();
    expect((await screen.findByRole('alert')).textContent).toBe('Offline.');
  });

  it('makes a new map, then opens it', async () => {
    createMap.mockResolvedValue({ map: { id: 'm9' } });
    const { onClose, where } = open();
    fireEvent.click(await screen.findByText('New map'));
    fireEvent.change(screen.getByLabelText(/Map name/), { target: { value: 'Japan 2027' } });
    fireEvent.click(screen.getByText('Create map'));
    await waitFor(() => expect(where()).toBe('/maps/m9'));
    expect(forgetMapLists).toHaveBeenCalled();
    expect(onClose).toHaveBeenCalled();
  });

  it('offers to pay for an extra map when every slot is used, then makes it', async () => {
    createMap.mockRejectedValueOnce(Object.assign(new Error('x'), { response: { status: 402 } })).mockResolvedValue({ map: { id: 'm8' } });
    const { container, where } = open();
    fireEvent.click(await screen.findByText('New map'));
    fireEvent.change(screen.getByLabelText(/Map name/), { target: { value: 'Extra' } });
    fireEvent.click(screen.getByText('Create map'));
    const dialog = await waitFor(() => {
      const found = container.querySelector('[data-extra-map]');
      expect(found).not.toBeNull();
      return found;
    });
    expect(dialog.getAttribute('data-extra-map')).toBe('new');
    expect(dialog.getAttribute('data-pending')).toBe('Extra');
    fireEvent.click(screen.getByText('Paid'));
    await waitFor(() => expect(where()).toBe('/maps/m8'));
  });

  // 2 Jan 2027, the browser test run's finding 35, the user's wish: "create map button should say
  // create new map for £xxx" (at 3 of 3 maps the cost showed only after "Create map" was pressed)
  it('says on the button what a new map costs when every slot is used, then offers to pay as before', async () => {
    getBilling.mockResolvedValue({ plan: 'FREE', currency: 'GBP', canCreateMap: false });
    createMap.mockRejectedValueOnce(Object.assign(new Error('x'), { response: { status: 402 } }));
    const { container } = open();
    fireEvent.click(await screen.findByText('New map'));
    expect(await screen.findByText('Create new map for £29.00 a year')).toBeTruthy();
    expect(screen.queryByText('Create map')).toBeNull();
    // Asked for once, as the form opened
    expect(getBilling).toHaveBeenCalledTimes(1);
    fireEvent.change(screen.getByLabelText(/Map name/), { target: { value: 'Fourth' } });
    fireEvent.click(screen.getByText('Create new map for £29.00 a year'));
    await waitFor(() => expect(container.querySelector('[data-extra-map="new"]')).not.toBeNull());
    expect(container.querySelector('[data-extra-map]').getAttribute('data-pending')).toBe('Fourth');
  });

  it('keeps “Create map” while a new map fits, or when the plan can’t be loaded', async () => {
    const { unmount } = open();
    expect(getBilling).not.toHaveBeenCalled();
    fireEvent.click(await screen.findByText('New map'));
    await waitFor(() => expect(getBilling).toHaveBeenCalled());
    expect(screen.getByText('Create map')).toBeTruthy();
    expect(screen.queryByText(/Create new map for/)).toBeNull();
    unmount();
    getBilling.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    open();
    fireEvent.click(await screen.findByText('New map'));
    await waitFor(() => expect(getBilling).toHaveBeenCalledTimes(2));
    expect(screen.getByText('Create map')).toBeTruthy();
  });

  // 19 Dec 2026, the user's design: the title as written, in cream, and "+ New map" as the burgundy button
  it('has its title as written, and “+ New map” as the burgundy button', async () => {
    const { container } = render(
      withProviders(
        <SiteLookContext.Provider value='atlas'>
          <MapSwitcher currentMapId='m1' userId='u1' userName='Charlie' onClose={() => {}} />
        </SiteLookContext.Provider>,
        { route: '/maps/m1' },
      ),
    );
    expect(container.querySelector('h2').textContent).toBe('Your maps');
    expect(container.querySelector('h2').hasAttribute('data-plain-title')).toBe(true);
    const button = await waitFor(() => {
      const found = container.querySelector('[data-new-map]');
      expect(found).not.toBeNull();
      return found;
    });
    expect(button.textContent).toBe('New map');
    expect(button.className).toContain('btn-poster');
    expect(button.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    expect(container.querySelectorAll('.map-ticket')).toHaveLength(2);
  });

  it('tells an unverified user why they can’t make a map', async () => {
    open({ locked: true });
    expect(await screen.findByText(/to make another map/)).toBeTruthy();
    expect(screen.queryByText('New map')).toBeNull();
  });

  // The bin (14 Dec 2026): "Recently deleted" once the maps are in, and it closes the panel on opening one
  it('ends with the maps deleted lately', async () => {
    const { container, onClose } = open({ locked: true });
    expect(container.querySelector('[data-map-bin]')).toBeNull();
    const bin = await waitFor(() => {
      const found = container.querySelector('[data-map-bin]');
      expect(found).not.toBeNull();
      return found;
    });
    expect(bin.getAttribute('data-map-bin')).toBe('u1');
    expect(bin.getAttribute('data-locked')).toBe('true');
    fireEvent.click(bin);
    expect(onClose).toHaveBeenCalled();
  });
});
