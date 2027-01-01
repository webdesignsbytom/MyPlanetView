import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react';
import WelcomePage from '@/pages/onboarding/WelcomePage';
import { createMap, getMap, getMyMaps, updateMap } from '@/api/travelApi';
import { getTrial, syncBilling } from '@/api/plansApi';
import { saveMapSetup } from '@/utils/map/saveMapSetup';
import { trackCheckoutPaid, trackMapSetUp, trackTrialReturned } from '@/utils/analytics/siteActions';
import { WELCOME_PAGE_URL } from '@/utils/constants/routes';
import { elsewhere, headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/travelApi', () => ({ createMap: vi.fn(), getMap: vi.fn(), getMyMaps: vi.fn(), updateMap: vi.fn() }));
vi.mock('@/api/plansApi', () => ({ getTrial: vi.fn(), syncBilling: vi.fn(() => Promise.resolve({})) }));
vi.mock('@/utils/map/saveMapSetup', async (importOriginal) => ({ ...(await importOriginal()), saveMapSetup: vi.fn() }));
vi.mock('@/utils/analytics/siteActions', async (importOriginal) => ({
  ...(await importOriginal()),
  trackMapSetUp: vi.fn(),
  trackCheckoutPaid: vi.fn(),
  trackTrialReturned: vi.fn(),
}));

const DEFAULT = { id: 'map-1', name: 'My map', groupType: 'SOLO', splitUk: true, travellers: [{ id: 't1', name: 'Charlie' }] };
const open = (user = {}, at = WELCOME_PAGE_URL) => renderPage(<WelcomePage />, { path: WELCOME_PAGE_URL, at, auth: signedIn(user) });

beforeEach(() => {
  vi.clearAllMocks();
  getTrial.mockResolvedValue({ trial: null, trialRefused: null });
  syncBilling.mockResolvedValue({});
});

// The set-up form's traveller dropdowns list every country: lookups by id
describe('WelcomePage', { timeout: 20000 }, () => {
  it('has one main, labelled by the welcome and described by the intro, with a loading state', () => {
    getMyMaps.mockReturnValue(new Promise(() => {}));
    open();
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('welcome-heading');
    expect(main.getAttribute('aria-describedby')).toBe('welcome-intro');
    expect(headings()).toEqual(['Welcome, Charlie Reid']);
    // The loading stamp in its box, a map (21 Dec 2026: no plain spinner)
    const busy = main.querySelector('[data-panel-busy]');
    expect(busy.getAttribute('role')).toBe('status');
    expect(busy.querySelector('p').textContent).toBe('Opening your map…');
    expect(main.querySelector('.animate-spin')).toBeNull();
  });

  it('loads your default map into the form, and saves it before opening the map', async () => {
    getMyMaps.mockResolvedValue({ maps: [{ id: 'map-2', role: 'EDITOR' }, { id: 'map-1', role: 'OWNER', isDefault: true }] });
    getMap.mockResolvedValue({ map: DEFAULT });
    saveMapSetup.mockResolvedValue();
    open();
    await waitFor(() => expect(document.getElementById('traveller-0-name')?.value).toBe('Charlie'));
    expect(getMap).toHaveBeenCalledWith('map-1');
    fireEvent.click(screen.getByText('Start my map'));
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/map'));
    expect(saveMapSetup).toHaveBeenCalledWith('map-1', DEFAULT, expect.objectContaining({ name: 'My map', groupType: 'SOLO', travellers: [expect.objectContaining({ id: 't1', name: 'Charlie' })] }),
    );
    expect(createMap).not.toHaveBeenCalled();
    // Who the map is for, counted once (job 4, 9 Dec 2026)
    expect(trackMapSetUp).toHaveBeenCalledTimes(1);
    expect(trackMapSetUp).toHaveBeenCalledWith('SOLO');
  });

  // The photo scan from a folder (job 17): ticked, the map's set up first, then the scan
  it('opens the photo scan for the map once it’s saved, when asked to', async () => {
    getMyMaps.mockResolvedValue({ maps: [{ id: 'map-1', role: 'OWNER', isDefault: true }] });
    getMap.mockResolvedValue({ map: DEFAULT });
    saveMapSetup.mockResolvedValue();
    open();
    await waitFor(() => expect(document.getElementById('traveller-0-name')?.value).toBe('Charlie'));
    const box = document.getElementById('welcome-then-scan');
    expect(box.checked).toBe(false);
    expect(box.closest('[data-welcome-scan]')).toBeTruthy();
    fireEvent.click(box);
    fireEvent.click(screen.getByText('Start my map'));
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/scan?map=map-1'));
    expect(saveMapSetup).toHaveBeenCalled();
  });

  it('with no map yet, starts the form from your name and makes the map', async () => {
    getMyMaps.mockResolvedValue({ maps: [] });
    createMap.mockResolvedValue({ map: { id: 'new' } });
    open({ name: 'Sam' });
    await waitFor(() => expect(document.getElementById('traveller-0-name')?.value).toBe('Sam'));
    fireEvent.change(document.getElementById('map-name'), { target: { value: '  Sam’s world ' } });
    fireEvent.click(document.getElementById('map-split-uk'));
    fireEvent.click(screen.getByText('Start my map'));
    await waitFor(() => expect(elsewhere()?.getAttribute('data-elsewhere')).toBe('/map'));
    expect(createMap).toHaveBeenCalledWith({
      name: 'Sam’s world',
      groupType: 'SOLO',
      travellers: [{ name: 'Sam', lastName: null, birthCountryCode: null, favouriteCountryCode: null }],
    });
    // A new map splits the UK unless they turned it off
    expect(updateMap).toHaveBeenCalledWith('new', { splitUk: false });
    expect(trackMapSetUp).toHaveBeenCalledTimes(1);
  });

  // 2 Jan 2027, the browser test run's finding 5: "Riley Morgan" went all in "First name"
  it('with no map yet, splits your name into a first and a last name, and names the map with ’', async () => {
    getMyMaps.mockResolvedValue({ maps: [] });
    createMap.mockResolvedValue({ map: { id: 'new' } });
    open({ name: '  Riley  Anne Morgan ' });
    await waitFor(() => expect(document.getElementById('traveller-0-name')?.value).toBe('Riley'));
    expect(document.getElementById('traveller-0-lastname').value).toBe('Anne Morgan');
    // Both stay editable
    fireEvent.change(document.getElementById('traveller-0-lastname'), { target: { value: 'Morgan' } });
    fireEvent.click(screen.getByText('Start my map'));
    await waitFor(() => expect(createMap).toHaveBeenCalled());
    expect(createMap.mock.calls[0][0]).toMatchObject({ name: 'Riley’s travels', travellers: [{ name: 'Riley', lastName: 'Morgan' }] });
  });

  // 2 Jan 2027, the browser test run's finding 4: "A couple" saved with only traveller 1
  it('won’t start a couple’s map with the second first name empty: says so there and focuses it', async () => {
    getMyMaps.mockResolvedValue({ maps: [{ id: 'map-1', role: 'OWNER', isDefault: true }] });
    getMap.mockResolvedValue({ map: DEFAULT });
    open();
    await waitFor(() => expect(document.getElementById('traveller-0-name')?.value).toBe('Charlie'));
    fireEvent.click(document.querySelector('input[name="groupType"][value="COUPLE"]'));
    fireEvent.click(screen.getByText('Start my map'));
    expect(await screen.findByText('Add traveller 2’s first name.')).toBeTruthy();
    expect(document.activeElement).toBe(document.getElementById('traveller-1-name'));
    expect(saveMapSetup).not.toHaveBeenCalled();
    expect(elsewhere()).toBeFalsy();
  });

  it('tells an unverified user what waits for the link', async () => {
    getMyMaps.mockResolvedValue({ maps: [] });
    open({ emailVerified: false, email: 'sam@example.com' });
    const note = await screen.findByText(/We’ve emailed a link to sam@example\.com/);
    // The account page's note look, never the green or blue alert colours (27 Dec 2026)
    expect(note.className.split(' ')).toEqual(expect.arrayContaining(['rounded-lg', 'border', 'border-atlas-gold/70', 'bg-atlas-raised/60']));
    expect(note.className).not.toMatch(/tone-/);
  });

  // 27 Dec 2026: Stripe's notice may come late (or, on a laptop, never), so the server is asked to
  // record what was paid for first, and the map and account page show the plan at once
  it('back from Checkout, records what was paid for before reading the trial; not on a plain visit', async () => {
    getMyMaps.mockResolvedValue({ maps: [] });
    let recorded;
    syncBilling.mockReturnValue(new Promise((resolve) => (recorded = resolve)));
    open({}, '/welcome?billing=success');
    await vi.waitFor(() => expect(syncBilling).toHaveBeenCalledTimes(1));
    expect(getTrial).not.toHaveBeenCalled();
    recorded({});
    await vi.waitFor(() => expect(getTrial).toHaveBeenCalledTimes(1));
  });

  it('on a plain visit, asks Stripe for nothing', async () => {
    getMyMaps.mockResolvedValue({ maps: [] });
    open();
    await screen.findByRole('main');
    expect(syncBilling).not.toHaveBeenCalled();
  });

  // 27 Dec 2026, the user: the green "thank you" box "looks terrible"
  it('says thank you in the ticket’s own note look, read out as news', async () => {
    getMyMaps.mockResolvedValue({ maps: [] });
    open({}, '/welcome?billing=success');
    const note = (await screen.findByText(/Thank you: your payment went through/)).closest('[data-welcome-note]');
    expect(note.getAttribute('data-welcome-note')).toBe('paid');
    expect(note.getAttribute('role')).toBe('status');
    expect(note.className.split(' ')).toEqual(expect.arrayContaining(['border-atlas-gold/70', 'bg-atlas-raised/60']));
    expect(note.className).not.toMatch(/tone-/);
  });

  // Back from the plan page's Checkout (25 Dec 2026): says so, and counts it once
  it('back from a free trial’s Checkout, says it has started and counts it', async () => {
    getMyMaps.mockResolvedValue({ maps: [] });
    open({}, '/welcome?billing=trial');
    expect(await screen.findByText(/Your free trial has started: nothing is charged until it ends/)).toBeTruthy();
    expect(trackTrialReturned).toHaveBeenCalledTimes(1);
    expect(trackCheckoutPaid).not.toHaveBeenCalled();
  });

  it('back from a paid Checkout, thanks them and counts it; with no return, says neither', async () => {
    getMyMaps.mockResolvedValue({ maps: [] });
    open({}, '/welcome?billing=success');
    expect(await screen.findByText(/Thank you: your payment went through/)).toBeTruthy();
    expect(trackCheckoutPaid).toHaveBeenCalledWith('plan');
    cleanup();
    vi.clearAllMocks();
    open();
    await waitFor(() => expect(document.getElementById('traveller-0-name')).toBeTruthy());
    expect(screen.queryByText(/Your free trial has started/)).toBeNull();
    expect(screen.queryByText(/Thank you: your payment went through/)).toBeNull();
    expect(trackCheckoutPaid).not.toHaveBeenCalled();
    expect(trackTrialReturned).not.toHaveBeenCalled();
  });

  // One free trial per card (26 Dec 2026): free days refused, as the card had a free trial on
  // another account, are said instead of the trial's start
  it('back from Checkout with the free days refused, says why and links to the plans', async () => {
    getMyMaps.mockResolvedValue({ maps: [] });
    getTrial.mockResolvedValue({ trial: null, trialRefused: { at: '2026-12-26T10:00:00.000Z' } });
    open({}, '/welcome?billing=trial');
    const note = (await screen.findByText(/This card has had a free trial already, on another account/)).closest('[role="status"]');
    expect(note.textContent).toMatch(/wasn’t started and nothing was charged/);
    expect(note.className.split(' ')).toEqual(expect.arrayContaining(['border-atlas-gold/70', 'bg-atlas-raised/60']));
    expect(note.querySelector('a').getAttribute('href')).toBe('/account#account-plan-heading');
    expect(screen.queryByText(/Your free trial has started/)).toBeNull();
    // Counted as a return all the same: the person did come back from Checkout
    expect(trackTrialReturned).toHaveBeenCalledTimes(1);
  });

  it('asks again a moment later, as Stripe’s news may land after the person does; never without a return', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      getMyMaps.mockResolvedValue({ maps: [] });
      getTrial.mockResolvedValueOnce({ trial: null, trialRefused: null }).mockResolvedValue({ trial: null, trialRefused: { at: '2026-12-26T10:00:00.000Z' } });
      open({}, '/welcome?billing=success');
      expect(await screen.findByText(/Thank you: your payment went through/)).toBeTruthy();
      await vi.advanceTimersByTimeAsync(3000);
      await waitFor(() => expect(screen.queryByText(/This card has had a free trial already/)).toBeTruthy());
      expect(screen.queryByText(/Thank you: your payment went through/)).toBeNull();
      expect(getTrial).toHaveBeenCalledTimes(2);
    } finally {
      vi.useRealTimers();
    }
    cleanup();
    vi.clearAllMocks();
    getMyMaps.mockResolvedValue({ maps: [] });
    open();
    await waitFor(() => expect(document.getElementById('traveller-0-name')).toBeTruthy());
    expect(getTrial).not.toHaveBeenCalled();
  });

  it('a plan paid for straight after a refusal: the notice goes once Stripe’s news lands', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      getMyMaps.mockResolvedValue({ maps: [] });
      getTrial.mockResolvedValueOnce({ trial: null, trialRefused: { at: '2026-12-26T10:00:00.000Z' } }).mockResolvedValue({ trial: null, trialRefused: null });
      open({}, '/welcome?billing=success');
      expect(await screen.findByText(/This card has had a free trial already/)).toBeTruthy();
      await vi.advanceTimersByTimeAsync(3000);
      await waitFor(() => expect(screen.queryByText(/Thank you: your payment went through/)).toBeTruthy());
      expect(screen.queryByText(/This card has had a free trial already/)).toBeNull();
    } finally {
      vi.useRealTimers();
    }
  });

  it('shows why the map couldn’t be loaded, without the form', async () => {
    getMyMaps.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Maps are resting.' }));
    open();
    expect(await screen.findByText('Maps are resting.')).toBeTruthy();
    expect(document.querySelector('main [role="status"]')).toBeNull();
    expect(screen.queryByText('Start my map')).toBeNull();
  });
});
