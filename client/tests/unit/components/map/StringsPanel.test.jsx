import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import StringsPanel from '@/components/map/StringsPanel';
import useMapDesignEditor from '@/hooks/useMapDesignEditor';
import { withProviders } from './helpers';
import { STRING_COLOUR_HELP, STRING_WORDS, STRINGS_LIST_CLOSED_KEYS } from '@/utils/map/stringWords';

vi.mock('@/hooks/useMapDesignEditor', () => ({ default: vi.fn() }));

// The visited strings, and one planned (25 Nov 2026, the user's wish: apart)
const STRINGS = [
  { id: 's1', kind: 'VISITED', from: 'FR', to: 'JP' },
  { id: 's2', from: 'BR', to: 'PE' },
  { id: 'p1', kind: 'PLANNED', from: 'IS', to: 'JP' },
];
const MAP = { id: 'm1', name: 'Our map', designs: { animated: { shown: true, string: '#c0ffee', plannedString: '#1d4ed8' } } };

const editor = (overrides = {}) => ({ design: MAP.designs.animated, status: { state: 'idle', error: '' }, change: vi.fn(), ...overrides });

function open(props = {}) {
  const handlers = {
    onShowStrings: vi.fn(),
    onTie: vi.fn().mockResolvedValue({ id: 's9', from: 'DE', to: 'IT' }),
    onTieAuto: vi.fn().mockResolvedValue({ added: 3, full: false, strings: [] }),
    onUntie: vi.fn().mockResolvedValue(undefined),
    onUntieAll: vi.fn().mockResolvedValue(undefined),
    onStringMode: vi.fn(),
    onClose: vi.fn(),
  };
  const view = render(withProviders(<StringsPanel map={MAP} styleId='animated' strings={STRINGS} {...handlers} {...props} />));
  return { ...handlers, ...view };
}

// The chosen kind's controls (one kind at a time since the dropdown, 19 Dec 2026)
const tab = () => within(document.querySelector('[data-strings-tab]'));
const button = (text) => tab().getByText(text).closest('button');
const status = () => tab().getByRole('status').textContent;
const choose = (kind) => fireEvent.change(screen.getByLabelText('Which strings'), { target: { value: kind } });

describe('StringsPanel', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    sessionStorage.clear();
    useMapDesignEditor.mockReturnValue(editor());
  });

  // 19 Dec 2026, the user's design: the tabs became a dropdown with each kind's count
  it('chooses the visited or the planned strings from a dropdown with their counts, the visited first', () => {
    open();
    expect(screen.queryByRole('tablist')).toBeNull();
    const select = screen.getByLabelText('Which strings');
    expect(select.tagName).toBe('SELECT');
    expect(select.className).toContain('app-select');
    expect([...select.options].map((o) => [o.value, o.textContent])).toEqual([
      ['VISITED', 'Visited · 2'],
      ['PLANNED', 'Planned · 1'],
    ]);
    expect(select.value).toBe('VISITED');
    expect(document.querySelector('[data-strings-tab]').getAttribute('data-strings-tab')).toBe('VISITED');
    choose('PLANNED');
    expect(document.querySelector('[data-strings-tab]').getAttribute('data-strings-tab')).toBe('PLANNED');
    // One kind's controls at a time
    expect(document.querySelectorAll('[data-strings-tab]')).toHaveLength(1);
    // The dropdown stays put, so it keeps the focus
    expect(screen.getByLabelText('Which strings')).toBe(select);
  });

  // "it just needs to be a good looking image of a few countries joined by strings"
  it('draws a picture of a few countries joined by strings beside the controls, in the chosen kind’s colours', () => {
    open({ strings: [] });
    const aside = document.querySelector('[data-map-panel] [data-panel-aside]');
    const picture = aside.querySelector('[data-strings-picture]');
    expect(picture.getAttribute('data-strings-picture')).toBe('VISITED');
    // Whatever the map has: none here
    expect(picture.querySelector('[data-picture-strings]')).not.toBeNull();
    choose('PLANNED');
    expect(aside.querySelector('[data-strings-picture]').getAttribute('data-strings-picture')).toBe('PLANNED');
    // One size whichever kind shows
    expect(document.querySelector('[data-map-panel]').className).toContain('nophone:h-[39rem]');
  });

  // The long words behind a "?" (19 Dec 2026, the user's design)
  it('says what the strings are and how they work behind a “?”, for the kind chosen', () => {
    open();
    const help = screen.getByRole('button', { name: 'How strings work' });
    const note = document.getElementById(help.getAttribute('aria-controls'));
    expect(help.getAttribute('aria-expanded')).toBe('false');
    expect(note.hidden).toBe(true);
    fireEvent.click(help);
    expect(help.getAttribute('aria-expanded')).toBe('true');
    expect(note.hidden).toBe(false);
    expect(note.textContent).toContain(STRING_WORDS.VISITED.intro);
    expect(note.textContent).toContain('click two countries');
    choose('PLANNED');
    expect(note.textContent).toContain(STRING_WORDS.PLANNED.intro);
    fireEvent.click(help);
    expect(note.hidden).toBe(true);
  });

  it('lists the chosen kind’s strings, from → to, with a way to take each off', () => {
    open();
    const heading = tab().getByRole('heading', { level: 3 });
    expect(heading.textContent).toBe('Visited strings · 2');
    expect(heading.querySelector('[aria-hidden="true"]').textContent).toBe('·');
    const items = () => [...document.querySelectorAll('[data-strings-tab] [data-string-item]')].map((li) => li.getAttribute('data-string-item'));
    expect(items()).toEqual(['FR-JP', 'BR-PE']);
    // "France", the plane arrow, "Japan" (24 Dec 2026, the user's wish), read as "France to Japan"
    const first = document.querySelector('[data-string-item="FR-JP"] span');
    const shown = first.cloneNode(true);
    shown.querySelector('.sr-only').remove();
    expect(shown.textContent.replace(/\s+/g, ' ')).toBe('France Japan');
    expect(first.textContent.replace(/\s+/g, ' ')).toBe('France to Japan');
    expect(first.querySelector('svg[data-plane-arrow="right"]').getAttribute('aria-hidden')).toBe('true');
    expect(first.querySelector('.sr-only').textContent).toBe('to');
    choose('PLANNED');
    expect(items()).toEqual(['IS-JP']);
    expect(tab().getByRole('heading', { level: 3 }).textContent).toBe('Planned strings · 1');
    // A small red delete button with a bin, named for the string (15 Dec 2026, the user's wish)
    const untie = tab().getByLabelText('Take off the string from Iceland to Japan');
    expect(untie.tagName).toBe('BUTTON');
    expect(untie.className).toContain('btn-danger');
    expect(untie.className).toContain('rounded-full');
    expect(untie.textContent).toBe('');
    expect(untie.querySelector('svg')).not.toBeNull();
    // "Remove all", red, with its bin
    const all = button('Remove all planned strings');
    expect(all.className).toContain('btn-danger');
    expect(all.querySelector('svg')).not.toBeNull();
  });

  // 19 Dec 2026, the user's wish: "visited strings needs to be collapsable with open and close arrows"
  it('folds each kind’s list away under its heading, the arrow on its right, kept for the visit', () => {
    const { unmount } = open();
    const toggle = () => tab().getByRole('button', { name: /^Visited strings\s+2$/ });
    const list = () => document.querySelector('[data-strings-tab] [data-strings-list]');
    expect(toggle().closest('h3')).not.toBeNull();
    expect(toggle().getAttribute('aria-expanded')).toBe('true');
    expect(toggle().querySelector('svg')).not.toBeNull();
    expect(list().closest('[hidden]')).toBeNull();
    fireEvent.click(toggle());
    expect(toggle().getAttribute('aria-expanded')).toBe('false');
    // The list and its "Remove all" folded away together
    expect(list().closest('[hidden]')).not.toBeNull();
    expect(button('Remove all visited strings').closest('[hidden]')).not.toBeNull();
    expect(sessionStorage.getItem(STRINGS_LIST_CLOSED_KEYS.VISITED)).toBe('1');
    // The planned ones' list keeps its own
    choose('PLANNED');
    expect(tab().getByRole('button', { name: /^Planned strings\s+1$/ }).getAttribute('aria-expanded')).toBe('true');
    // Opened again for the visit as it was left
    unmount();
    open();
    expect(toggle().getAttribute('aria-expanded')).toBe('false');
    fireEvent.click(toggle());
    expect(list().closest('[hidden]')).toBeNull();
    expect(sessionStorage.getItem(STRINGS_LIST_CLOSED_KEYS.VISITED)).toBeNull();
  });

  it('says so when there are none, with nothing to take off', () => {
    open({ strings: [] });
    expect(tab().getByText('No strings yet')).toBeTruthy();
    expect(tab().queryByText('Remove all visited strings')).toBeNull();
    choose('PLANNED');
    expect(tab().getByText('No planned strings yet')).toBeTruthy();
  });

  // Laid out as the user drew it (19 Dec 2026)
  it('has its switch, then string mode and the automatic ones side by side, compact, with icons', () => {
    open();
    const actions = document.querySelector('[data-strings-tab] [data-strings-actions]');
    expect(actions.querySelector('input[type="checkbox"]').id).toBe(tab().getByLabelText('Show on map').id);
    const [tie, auto] = [button('Tie strings on the map'), button('Add strings automatically')];
    expect(tie.parentElement).toBe(auto.parentElement);
    expect(tie.parentElement.className).toContain('grid-cols-2');
    expect(tie.className).toContain('btn-poster');
    expect(auto.className).toContain('btn-paper');
    for (const b of [tie, auto]) {
      // Big icons, small words (19 Dec 2026, the user's report: "icons too small, text too big")
      expect(b.className).toContain('[--btn-size:0.8125rem]');
      expect(b.className).toContain('grid-cols-[1.5rem_minmax(0,1fr)]');
      expect(b.className).toContain('[&>svg]:size-6');
      expect(b.firstElementChild.tagName.toLowerCase()).toBe('svg');
    }
    // From and To side by side on a phone too
    expect(tab().getByLabelText('From').closest('form').querySelector('.grid-cols-2')).not.toBeNull();
  });

  it('goes into string mode for the chosen kind', () => {
    const { onStringMode } = open();
    fireEvent.click(button('Tie strings on the map'));
    choose('PLANNED');
    fireEvent.click(button('Tie strings on the map'));
    expect(onStringMode.mock.calls).toEqual([['VISITED'], ['PLANNED']]);
  });

  it('ties a string of the chosen kind between two places chosen from the lists', async () => {
    const { onTie } = open();
    choose('PLANNED');
    expect(button('Tie this string').disabled).toBe(true);
    fireEvent.change(tab().getByLabelText('From'), { target: { value: 'DE' } });
    fireEvent.change(tab().getByLabelText('To'), { target: { value: 'IT' } });
    fireEvent.click(button('Tie this string'));
    await waitFor(() => expect(status()).toBe('Tied: Germany to Italy.'));
    expect(onTie).toHaveBeenCalledWith('DE', 'IT', 'PLANNED');
    // Said under the form it came from
    expect(tab().getByRole('status').closest('form')).not.toBeNull();
  });

  it('starts afresh for each kind', () => {
    open();
    fireEvent.change(tab().getByLabelText('From'), { target: { value: 'DE' } });
    choose('PLANNED');
    expect(tab().getByLabelText('From').value).toBe('');
  });

  it('won’t tie a place to itself', () => {
    const { onTie } = open();
    fireEvent.change(tab().getByLabelText('From'), { target: { value: 'DE' } });
    fireEvent.change(tab().getByLabelText('To'), { target: { value: 'DE' } });
    fireEvent.click(button('Tie this string'));
    expect(tab().getByRole('alert').textContent).toBe('Choose two different places.');
    expect(onTie).not.toHaveBeenCalled();
  });

  it('adds each kind’s automatic ones and says how many, from what, under the buttons', async () => {
    const { onTieAuto } = open();
    fireEvent.click(button('Add strings automatically'));
    await waitFor(() => expect(status()).toBe('Added 3 strings from your trips and first visits.'));
    expect(tab().getByRole('status').closest('[data-strings-actions]')).not.toBeNull();
    choose('PLANNED');
    fireEvent.click(button('Add strings automatically'));
    await waitFor(() => expect(status()).toBe('Added 3 strings from your planned trips and the places you want to go.'));
    expect(onTieAuto.mock.calls).toEqual([['VISITED'], ['PLANNED']]);
  });

  it('says when there was nothing new, or no room left', async () => {
    const nothing = open({ onTieAuto: vi.fn().mockResolvedValue({ added: 0, full: false }) });
    choose('PLANNED');
    fireEvent.click(button('Add strings automatically'));
    await waitFor(() => expect(status()).toBe('Nothing new to add: your plans are already strung.'));
    nothing.unmount();
    open({ onTieAuto: vi.fn().mockResolvedValue({ added: 1, full: true }) });
    fireEvent.click(button('Add strings automatically'));
    await waitFor(() => expect(status()).toBe('Added 1 — the map holds no more of these strings.'));
  });

  it('takes one off, and says so under the list', async () => {
    const { onUntie } = open();
    choose('PLANNED');
    fireEvent.click(tab().getByLabelText('Take off the string from Iceland to Japan'));
    await waitFor(() => expect(status()).toBe('Taken off: Iceland to Japan.'));
    expect(onUntie).toHaveBeenCalledWith(STRINGS[2]);
    expect(tab().getByRole('status').closest('section')).not.toBeNull();
  });

  // 2 Jan 2027, the browser test run's finding 10, the user's wish: "make strings in travel order"
  // (marking Antarctica after Kosovo listed "Antarctica to Kosovo", in code order)
  it('lists the strings in travel order, each from the place reached first, and unties the string as the map keeps it', async () => {
    const visits = [
      { countryCode: 'XK', status: 'VISITED', firstVisitedOn: null, markedAt: '2027-01-02T10:00:00Z' },
      { countryCode: 'AQ', status: 'VISITED', firstVisitedOn: null, markedAt: '2027-01-02T10:05:00Z' },
      { countryCode: 'PE', status: 'VISITED', firstVisitedOn: '2018-03-01', markedAt: '2026-12-01T00:00:00Z' },
      { countryCode: 'BR', status: 'VISITED', firstVisitedOn: '2018-04-01', markedAt: '2026-12-01T00:00:00Z' },
    ];
    const tied = { id: 's3', kind: 'VISITED', from: 'AQ', to: 'XK' };
    const strings = [tied, { id: 's2', kind: 'VISITED', from: 'BR', to: 'PE' }];
    const { onUntie, onTie } = open({ map: { ...MAP, visits }, strings });
    const items = () => [...document.querySelectorAll('[data-strings-tab] [data-string-item]')].map((li) => li.textContent.replace(/\s+/g, ' ').trim());
    // Peru then Brazil in 2018, before Kosovo and Antarctica this week
    expect(items()).toEqual(['Peru to Brazil', 'Kosovo to Antarctica']);
    expect(document.querySelector('[data-string-item="XK-AQ"]')).not.toBeNull();
    fireEvent.click(tab().getByLabelText('Take off the string from Kosovo to Antarctica'));
    await waitFor(() => expect(status()).toBe('Taken off: Kosovo to Antarctica.'));
    // The string itself, in code order, so the map's copy still matches it
    expect(onUntie).toHaveBeenCalledWith(tied);
    // A string just tied reads the same way
    onTie.mockResolvedValueOnce({ id: 's9', kind: 'VISITED', from: 'AQ', to: 'PE' });
    fireEvent.change(tab().getByLabelText('From'), { target: { value: 'AQ' } });
    fireEvent.change(tab().getByLabelText('To'), { target: { value: 'PE' } });
    fireEvent.click(button('Tie this string'));
    await waitFor(() => expect(status()).toBe('Tied: Peru to Antarctica.'));
  });

  it('asks before taking every string of a kind off', async () => {
    const { onUntieAll } = open();
    choose('PLANNED');
    fireEvent.click(button('Remove all planned strings'));
    expect(screen.getByText('Remove every planned string?')).toBeTruthy();
    expect(screen.getByText(/All 1 planned strings on this map come off/)).toBeTruthy();
    expect(onUntieAll).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Confirm').closest('button'));
    await waitFor(() => expect(onUntieAll).toHaveBeenCalledWith('PLANNED'));
    await waitFor(() => expect(status()).toBe('Every planned string is off.'));
  });

  it('says why when the server refuses', async () => {
    open({ onTieAuto: vi.fn().mockRejectedValue(Object.assign(new Error('no'), { friendlyMessage: 'Not now.' })) });
    fireEvent.click(button('Add strings automatically'));
    await waitFor(() => expect(tab().getByRole('alert').textContent).toBe('Not now.'));
  });

  it('switches the viewer’s own showing of each kind', () => {
    const { onShowStrings } = open({ shown: { VISITED: true, PLANNED: false } });
    expect(tab().getByLabelText('Show on map').checked).toBe(true);
    fireEvent.click(tab().getByLabelText('Show on map'));
    choose('PLANNED');
    expect(tab().getByLabelText('Show on map').checked).toBe(false);
    fireEvent.click(tab().getByLabelText('Show on map'));
    expect(onShowStrings.mock.calls).toEqual([
      ['VISITED', false],
      ['PLANNED', true],
    ]);
  });

  // Their colours, here with them (25 Nov 2026, the user's wish: "all in one place")
  it('gives each kind its colours in the map’s design, for the owner and co-owners', () => {
    const e = editor();
    useMapDesignEditor.mockReturnValue(e);
    const onDesignChange = vi.fn();
    const preview = { get: () => null, subscribe: () => () => {} };
    open({ onDesignChange, designPreview: preview });
    expect(useMapDesignEditor).toHaveBeenCalledWith({ mapId: 'm1', style: 'animated', design: MAP.designs.animated, onDesignChange, preview });
    expect(tab().getByLabelText('String colour').value).toBe('#c0ffee');
    fireEvent.click(tab().getByLabelText('Two tone string'));
    choose('PLANNED');
    expect(tab().getByLabelText('String colour').value).toBe('#1d4ed8');
    fireEvent.input(tab().getByLabelText('String colour'), { target: { value: '#0000ff' } });
    expect(e.change.mock.calls).toEqual([[{ stringTwist: expect.stringMatching(/^#[0-9a-f]{6}$/) }], [{ plannedString: '#0000ff' }]]);
  });

  // 19 Dec 2026, the user's design: a "?" beside the colour's name
  it('says whose the colours are behind a “?” beside the colour’s name', () => {
    open({ onDesignChange: vi.fn() });
    const help = tab().getByRole('button', { name: 'About the string colours' });
    expect(help.closest('span').querySelector('label').textContent).toBe('String colour');
    const note = document.getElementById(help.getAttribute('aria-controls'));
    expect(note.hidden).toBe(true);
    fireEvent.click(help);
    expect(note.hidden).toBe(false);
    expect(note.textContent).toBe(STRING_COLOUR_HELP);
  });

  it('says whose choice the colours are, for an editor who can’t change them', () => {
    const { container } = open({ onDesignChange: null });
    expect(tab().queryByLabelText('String colour')).toBeNull();
    expect(container.querySelector('[data-strings-tab] [data-string-colour-note]').textContent).toBe('Their colours are the map owner’s choice.');
  });

  // 25 Nov 2026, the user's wish: no "Saved." (a change shows on the map at once); a failure is said
  it('says nothing when the colours are saved, only when they couldn’t be', () => {
    useMapDesignEditor.mockReturnValue(editor({ status: { state: 'saved', error: '' } }));
    const saved = open({ onDesignChange: vi.fn() });
    expect(tab().queryByText('Saved.')).toBeNull();
    expect(tab().queryByRole('alert')).toBeNull();
    saved.unmount();
    useMapDesignEditor.mockReturnValue(editor({ status: { state: 'idle', error: 'The design couldn’t be saved. Please try again.' } }));
    open({ onDesignChange: vi.fn() });
    expect(tab().getByRole('alert').textContent).toBe('The design couldn’t be saved. Please try again.');
  });

  it('locks every change until the email is verified', () => {
    open({ locked: true });
    expect(tab().getByText(/Verify your email address to tie strings/)).toBeTruthy();
    for (const text of ['Tie strings on the map', 'Add strings automatically', 'Tie this string', 'Remove all visited strings']) {
      expect(button(text).disabled).toBe(true);
    }
  });
});
