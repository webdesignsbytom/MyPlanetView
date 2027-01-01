import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import DeleteMapSection from '@/components/map/DeleteMapSection';
import MainMapSection from '@/components/map/MainMapSection';
import MapUpgradeSection from '@/components/map/MapUpgradeSection';
import MapHomeSection from '@/components/map/MapHomeSection';
import MapDownloadSection from '@/components/map/MapDownloadSection';
import MapImportSection from '@/components/map/MapImportSection';
import { mapActionClass } from '@/utils/map/mapActionClass';
import { cancelMapUpgrade, deleteMap, makeMainMap, transferMap, updateMap, upgradeMap } from '@/api/travelApi';
import { recall } from '@/utils/data/panelCache';
import { preloadSharing } from '@/utils/sharing/sharingCache';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { withProviders } from './helpers';

vi.mock('@/api/travelApi', () => ({
  deleteMap: vi.fn(),
  transferMap: vi.fn(),
  makeMainMap: vi.fn(),
  upgradeMap: vi.fn(),
  cancelMapUpgrade: vi.fn(),
  updateMap: vi.fn(),
}));
vi.mock('@/utils/map/mapListCache', () => ({ forgetMapLists: vi.fn() }));
// The map's sharing settings, kept by the map page (DeleteMapSection reads its co-owners)
vi.mock('@/utils/sharing/sharingCache', () => ({ sharingKey: (r, id) => `sharing:${r}:${id}`, preloadSharing: vi.fn(() => Promise.resolve()) }));
vi.mock('@/utils/data/panelCache', () => ({ recall: vi.fn(() => null) }));
vi.mock('@/components/photos/PrintDownload', () => ({
  default: (props) => <button type='button' data-print-download={JSON.stringify(props.scope)} data-by-country={String(props.byCountry)}>{props.label}</button>,
}));

const MAP = { id: 'map-1', name: 'Our trips' };
const fail = (message) => Object.assign(new Error('no'), { friendlyMessage: message });

beforeEach(() => vi.clearAllMocks());

describe('DeleteMapSection', () => {
  // The bin (14 Dec 2026, the user's wish: "30 days is fine")
  it('says the map goes in the bin for 30 days, to restore from Your maps', () => {
    render(<DeleteMapSection map={MAP} onDeleted={() => {}} />);
    expect(screen.getByText(/“Our trips” goes in the bin for 30 days/).textContent).toContain('You can restore it from Your maps until then');
    expect(preloadSharing).toHaveBeenCalledWith('map', 'map-1');
    expect(screen.queryByText(/instead/)).toBeNull();
  });

  it('offers to give the map to its co-owner instead, asking first, and says they’re emailed', async () => {
    recall.mockReturnValue({
      members: [
        { userId: 'u-ed', name: 'Jo', role: 'EDITOR' },
        { userId: 'u-sam', name: 'Sam', role: 'CO_OWNER' },
      ],
    });
    transferMap.mockResolvedValue({ map: { id: 'map-1', role: null } });
    const onDeleted = vi.fn();
    render(<DeleteMapSection map={MAP} onDeleted={onDeleted} />);
    expect(screen.getByText(/We’ll email Sam, and they can keep the map as their own/)).toBeTruthy();
    fireEvent.click(screen.getByText('Give it to Sam instead'));
    expect(screen.getByText(/Sam becomes the map’s owner, and you leave it/)).toBeTruthy();
    fireEvent.click(screen.getByText('Keep it'));
    expect(transferMap).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Give it to Sam instead'));
    fireEvent.click(screen.getByText('Yes, give it to Sam'));
    await waitFor(() => expect(onDeleted).toHaveBeenCalled());
    expect(transferMap).toHaveBeenCalledWith('map-1', { userId: 'u-sam', stayAsEditor: false });
    expect(deleteMap).not.toHaveBeenCalled();
    recall.mockReturnValue(null);
  });

  it('asks before deleting, and can be kept', () => {
    render(<DeleteMapSection map={MAP} onDeleted={() => {}} />);
    fireEvent.click(screen.getByText('Delete map'));
    fireEvent.click(screen.getByText('Keep it'));
    expect(screen.getByText('Delete map')).toBeTruthy();
    expect(deleteMap).not.toHaveBeenCalled();
  });

  // 14 Dec 2026, the user's wish: DELETE MAP typed first, then "Confirm and delete"
  it('deletes the map only once DELETE MAP is typed and confirmed', async () => {
    deleteMap.mockResolvedValue({});
    const onDeleted = vi.fn();
    render(<DeleteMapSection map={MAP} onDeleted={onDeleted} />);
    fireEvent.click(screen.getByText('Delete map'));
    expect(screen.queryByText('Yes, delete it')).toBeNull();
    const field = screen.getByLabelText('Type DELETE MAP to confirm');
    const confirm = screen.getByText('Confirm and delete');
    expect(confirm.disabled).toBe(true);
    fireEvent.change(field, { target: { value: 'DELETE' } });
    expect(confirm.disabled).toBe(true);
    // Enter with the words not typed does nothing
    fireEvent.submit(field.closest('form'));
    expect(deleteMap).not.toHaveBeenCalled();
    fireEvent.change(field, { target: { value: 'Delete map' } });
    expect(confirm.disabled).toBe(false);
    fireEvent.click(confirm);
    await waitFor(() => expect(onDeleted).toHaveBeenCalled());
    expect(deleteMap).toHaveBeenCalledWith('map-1');
  });

  it('forgets what was typed when kept', () => {
    render(<DeleteMapSection map={MAP} onDeleted={() => {}} />);
    fireEvent.click(screen.getByText('Delete map'));
    fireEvent.change(screen.getByLabelText('Type DELETE MAP to confirm'), { target: { value: 'DELETE MAP' } });
    fireEvent.click(screen.getByText('Keep it'));
    fireEvent.click(screen.getByText('Delete map'));
    expect(screen.getByLabelText('Type DELETE MAP to confirm').value).toBe('');
    expect(screen.getByText('Confirm and delete').disabled).toBe(true);
  });

  it('says why when it can’t delete', async () => {
    deleteMap.mockRejectedValue(fail('Not now.'));
    render(<DeleteMapSection map={MAP} onDeleted={() => {}} />);
    fireEvent.click(screen.getByText('Delete map'));
    fireEvent.change(screen.getByLabelText('Type DELETE MAP to confirm'), { target: { value: 'DELETE MAP' } });
    fireEvent.click(screen.getByText('Confirm and delete'));
    expect((await screen.findByRole('alert')).textContent).toBe('Not now.');
    expect(screen.getByText('Confirm and delete').disabled).toBe(false);
  });

  it('is locked until the email address is verified', () => {
    render(<DeleteMapSection map={MAP} locked onDeleted={() => {}} />);
    expect(screen.queryByText('Delete map')).toBeNull();
    expect(screen.getByText(/Verify your email address to delete a map/)).toBeTruthy();
  });
});

describe('MainMapSection', () => {
  it('makes the map the main one, forgets the map lists and refreshes', async () => {
    makeMainMap.mockResolvedValue({});
    const onChanged = vi.fn();
    render(<MainMapSection map={MAP} onChanged={onChanged} />);
    fireEvent.click(screen.getByText('Make this my main map'));
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(makeMainMap).toHaveBeenCalledWith('map-1');
    expect(forgetMapLists).toHaveBeenCalled();
  });

  it('says why when it fails', async () => {
    makeMainMap.mockRejectedValue(new Error('x'));
    render(<MainMapSection map={MAP} />);
    fireEvent.click(screen.getByText('Make this my main map'));
    expect((await screen.findByRole('alert')).textContent).toBe('That didn’t work. Try again.');
  });

  it('is locked until the email address is verified', () => {
    render(<MainMapSection map={MAP} locked />);
    expect(screen.queryByText('Make this my main map')).toBeNull();
    expect(screen.getByText(/to choose your main map/)).toBeTruthy();
  });
});

describe('MapUpgradeSection', () => {
  const draw = (map, props = {}) => render(withProviders(<MapUpgradeSection map={{ ...MAP, ...map }} {...props} />));

  it('shows nothing for a map with no tier, or a locked one', () => {
    expect(draw({}).container.textContent).toBe('');
    expect(draw({ tier: 'LOCKED' }).container.textContent).toBe('');
  });

  it('sends an Economy account to choose a plan first', () => {
    const { container } = draw({ tier: 'ECONOMY', accountPlan: { id: 'FREE' } });
    expect(screen.getByText(/one of your 3 free maps, on Economy. Choose Business or First Class/)).toBeTruthy();
    expect(container.querySelector('a').getAttribute('href')).toBe('/account#account-plan-heading');
  });

  it('upgrades a free map on a paid account, and pays when no extra map is spare', async () => {
    upgradeMap.mockResolvedValue({ map: { tier: 'ECONOMY' } });
    const onChanged = vi.fn();
    const onPay = vi.fn();
    draw({ tier: 'ECONOMY', accountPlan: { id: 'REGULAR' } }, { onChanged, onPay });
    expect(screen.getByText(/An extra map costs/)).toBeTruthy();
    fireEvent.click(screen.getByText('Upgrade this map to Business'));
    await waitFor(() => expect(onPay).toHaveBeenCalled());
    expect(upgradeMap).toHaveBeenCalledWith('map-1');
    expect(forgetMapLists).toHaveBeenCalled();
    expect(onChanged).toHaveBeenCalled();
  });

  it('needs no payment when the upgrade lands on the plan at once', async () => {
    upgradeMap.mockResolvedValue({ map: { tier: 'PLAN' } });
    const onPay = vi.fn();
    const onChanged = vi.fn();
    draw({ tier: 'ECONOMY', accountPlan: { id: 'PREMIUM' } }, { onPay, onChanged });
    fireEvent.click(screen.getByText('Upgrade this map to First Class'));
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(onPay).not.toHaveBeenCalled();
  });

  it('offers to pay for a map waiting on its upgrade', () => {
    const onPay = vi.fn();
    draw({ tier: 'ECONOMY', upgraded: true, accountPlan: { id: 'REGULAR' } }, { onPay });
    expect(screen.getByText(/is waiting for its upgrade to Business/)).toBeTruthy();
    fireEvent.click(screen.getByText('Pay for an extra map'));
    expect(onPay).toHaveBeenCalled();
  });

  it('moves the upgrade off a map on the plan by choice', async () => {
    cancelMapUpgrade.mockResolvedValue({});
    const onChanged = vi.fn();
    draw({ tier: 'PLAN', upgraded: true, accountPlan: { id: 'REGULAR' } }, { onChanged });
    expect(screen.getByText(/runs on your Business plan, as one of your extra maps/)).toBeTruthy();
    fireEvent.click(screen.getByText('Move the upgrade off this map'));
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(cancelMapUpgrade).toHaveBeenCalledWith('map-1');
  });

  // 25 Dec 2026, the user's wish: every free map is on the account's plan
  it('says a map is on the plan as all of them are, with no button on a paid account', () => {
    const { container } = draw({ tier: 'PLAN', accountPlan: { id: 'REGULAR' } });
    expect(screen.getByText('“Our trips” runs on your Business plan, as all your maps do.')).toBeTruthy();
    expect(container.querySelector('button')).toBeNull();
    expect(container.querySelector('a')).toBeNull();
  });

  it('on an Economy account, says every map moves up with a plan, and links to choose one', () => {
    const { container } = draw({ tier: 'PLAN', accountPlan: { id: 'FREE' } });
    expect(screen.getByText(/runs on Economy, as all your maps do. Choose Business or First Class for your account, and every map moves up with it./)).toBeTruthy();
    expect(container.querySelector('a').getAttribute('href')).toBe('/account#account-plan-heading');
    expect(container.querySelector('button')).toBeNull();
  });

  it('says why when it fails', async () => {
    upgradeMap.mockRejectedValue(fail('Try later.'));
    draw({ tier: 'ECONOMY', accountPlan: { id: 'REGULAR' } });
    fireEvent.click(screen.getByText('Upgrade this map to Business'));
    expect((await screen.findByRole('alert')).textContent).toBe('Try later.');
  });

  // 26 Dec 2026, the user's decision: paying needs no verified address, here as on the plan page
  it('never asks for a verified address first', () => {
    const { container } = draw({ tier: 'ECONOMY', accountPlan: { id: 'REGULAR' } }, { locked: true });
    expect(screen.getByText('Upgrade this map to Business')).toBeTruthy();
    expect(container.textContent).not.toMatch(/verif/i);
  });
});

describe('MapHomeSection', () => {
  it('is headed “Home country”, which names its dropdown, with no label over it', () => {
    const { container } = render(<MapHomeSection map={{ ...MAP }} />);
    expect(screen.getByRole('heading', { name: 'Home country' })).toBeTruthy();
    expect(screen.getByRole('region', { name: 'Home country' })).toBeTruthy();
    expect(screen.getByRole('combobox', { name: 'Home country' }).id).toBe('map-home-country');
    expect(container.querySelector('label')).toBeNull();
    expect(screen.queryByText('Where you live')).toBeNull();
  });

  it('names the birthplace it falls back to, and saves the home chosen', async () => {
    updateMap.mockResolvedValue({});
    const onChanged = vi.fn();
    const { container } = render(<MapHomeSection map={{ ...MAP, homeCountryCode: null, stats: { homeCountryCode: 'NL' } }} onChanged={onChanged} />);
    expect(screen.getByText(/Not set, home is the Netherlands, where a traveller was born/)).toBeTruthy();
    const select = container.querySelector('select#map-home-country');
    expect(select.value).toBe('');
    fireEvent.change(select, { target: { value: 'FR' } });
    expect(await screen.findByText('Saved')).toBeTruthy();
    expect(updateMap).toHaveBeenCalledWith('map-1', { homeCountryCode: 'FR' });
    expect(onChanged).toHaveBeenCalled();
  });

  it('clears the home with "Not set"', async () => {
    updateMap.mockResolvedValue({});
    const { container } = render(<MapHomeSection map={{ ...MAP, homeCountryCode: 'FR' }} />);
    expect(screen.getByText('The statistics measure distances from home. Not set, home is where a traveller was born.')).toBeTruthy();
    fireEvent.change(container.querySelector('select'), { target: { value: '' } });
    await waitFor(() => expect(updateMap).toHaveBeenCalledWith('map-1', { homeCountryCode: null }));
  });

  it('says why when it doesn’t save', async () => {
    updateMap.mockRejectedValue(fail('No.'));
    const { container } = render(<MapHomeSection map={{ ...MAP }} />);
    fireEvent.change(container.querySelector('select'), { target: { value: 'JP' } });
    expect((await screen.findByRole('alert')).textContent).toBe('No.');
  });
});

describe('MapDownloadSection and MapImportSection', () => {
  it('offers the whole map’s photos as a zip, a folder per country', () => {
    const { container } = render(<MapDownloadSection map={MAP} />);
    const button = container.querySelector('[data-print-download]');
    expect(JSON.parse(button.getAttribute('data-print-download'))).toEqual({ mapId: 'map-1' });
    expect(button.getAttribute('data-by-country')).toBe('true');
    expect(button.textContent).toBe('Download or print photos');
    expect(screen.getByText(/Every photo on “Our trips” as a zip/)).toBeTruthy();
  });

  it('links to the import page for this map', () => {
    const { container } = render(withProviders(<MapImportSection map={MAP} />));
    expect(container.querySelector('a').getAttribute('href')).toBe('/import?map=map-1');
    expect(screen.getByText(/onto “Our trips”/)).toBeTruthy();
  });

  it('draws the import link the size of the panel’s other buttons', () => {
    const { container } = render(withProviders(<MapImportSection map={MAP} />));
    expect(container.querySelector('a').className).toBe(mapActionClass({ quiet: true }));
    expect(container.querySelector('a').className).toContain('[--btn-size:1.0625rem]');
  });
});
