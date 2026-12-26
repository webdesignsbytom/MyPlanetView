import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import CountryCapitals from '@/components/capitals/CountryCapitals';
import CapitalsPanel from '@/components/capitals/CapitalsPanel';
import { CapitalMarksContext } from '@/hooks/useCapitalMarks';
import { SplitUkProvider } from '@/hooks/useSplitUk';
import { getCapitalSuggestions } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';
import { withProviders } from '../map/helpers';

// The capital cities checklist (10 Dec 2026, docs/history/HISTORY.md job 19): a place's capital on its
// ticket, and the checklist panel
vi.mock('@/api/travelApi', () => ({ getCapitalSuggestions: vi.fn() }));

const PARIS = 'Q90';
const LONDON = 'Q84';
const EDINBURGH = 'Q23436';
const ROME = 'Q220';

const withMarks = (ui, { ticked = [], onToggle = null, splitUk = false } = {}) => (
  <SplitUkProvider value={splitUk}>
    <CapitalMarksContext.Provider value={{ ticked: new Set(ticked), onToggle }}>{ui}</CapitalMarksContext.Provider>
  </SplitUkProvider>
);

describe('CountryCapitals', () => {
  it('names the capital with an editor’s "Been here" tick', async () => {
    const onToggle = vi.fn(async () => {});
    const { container } = render(withMarks(<CountryCapitals code='FR' />, { onToggle }));
    const row = container.querySelector(`[data-capital="${PARIS}"]`);
    expect(row.textContent).toContain('Capital: Paris');
    const box = screen.getByLabelText('Been to Paris, the capital');
    expect(box.checked).toBe(false);
    // 26 Dec 2026: "Been here" level with the box's middle, its small words sized on the label
    expect(box.parentElement.className).toContain('items-center');
    expect(screen.getByText('Been here').className).toContain('text-xs');
    fireEvent.click(box);
    expect(onToggle).toHaveBeenCalledWith(PARIS, true);
    // The first capital: 0 to 1
    await waitFor(() => expect(container.querySelector('[data-count-up]')?.getAttribute('data-count-up')).toBe('1'));
  });

  it('shows a tick for anyone who can’t change it, and nothing when not ticked', () => {
    const { container, rerender } = render(withMarks(<CountryCapitals code='FR' />, { ticked: [PARIS] }));
    expect(container.querySelector('[data-capital-mark]').textContent).toBe('Been here');
    expect(container.querySelector('input')).toBeNull();
    rerender(withMarks(<CountryCapitals code='FR' />));
    expect(container.querySelector('[data-capital-mark]')).toBeNull();
  });

  it('lists a country’s every capital, its main one first', () => {
    const { container } = render(withMarks(<CountryCapitals code='ZA' />));
    expect([...container.querySelectorAll('[data-capital]')].map((li) => li.textContent)).toEqual([
      'Capital: Pretoria',
      'Capital: Bloemfontein',
      'Capital: Cape Town',
    ]);
    expect(container.querySelector('section').getAttribute('aria-label')).toBe('Capital cities');
  });

  it('puts a UK capital on its nation’s ticket on a split map', () => {
    const { container, rerender } = render(withMarks(<CountryCapitals code='XC' />, { splitUk: true }));
    expect(container.querySelector(`[data-capital="${EDINBURGH}"]`)).toBeTruthy();
    rerender(withMarks(<CountryCapitals code='GB' />, { splitUk: true }));
    expect(container.querySelector('[data-country-capitals]')).toBeNull();
    rerender(withMarks(<CountryCapitals code='GB' />));
    expect(container.querySelectorAll('[data-capital]')).toHaveLength(4);
  });

  it('shows nothing for a place with no capital, and says when a tick fails', async () => {
    const { container, rerender } = render(withMarks(<CountryCapitals code='AQ' />));
    expect(container.querySelector('[data-country-capitals]')).toBeNull();
    const onToggle = vi.fn(async () => {
      throw Object.assign(new Error('x'), { friendlyMessage: 'Verify your email first.' });
    });
    rerender(withMarks(<CountryCapitals code='FR' />, { onToggle }));
    fireEvent.click(screen.getByLabelText('Been to Paris, the capital'));
    expect((await screen.findByRole('alert')).textContent).toBe('Verify your email first.');
    // No count going up for a tick that wasn't saved
    expect(container.querySelector('[data-count-up]')).toBeNull();
  });

  // 25 Dec 2026, the user's wish: the count of capitals rolls up by one after a tick
  it('shows the map’s count of capitals rolling up by one once a tick is saved, and nothing for a tick taken off', async () => {
    const onToggle = vi.fn(async () => {});
    const { container, rerender } = render(withMarks(<CountryCapitals code='FR' />, { ticked: [LONDON, ROME], onToggle }));
    expect(container.querySelector('[data-count-up]')).toBeNull();
    fireEvent.click(screen.getByLabelText('Been to Paris, the capital'));
    await waitFor(() => expect(container.querySelector('[data-count-up]')).toBeTruthy());
    const pill = container.querySelector(`[data-capital="${PARIS}"] [data-count-up]`);
    expect(pill.getAttribute('data-count-up')).toBe('3');
    expect(pill.textContent).toContain('Capitals');
    expect(pill.querySelector('[data-rolling-digit]').textContent).toBe('23');

    // Taking it off takes the pill away, with no count of its own
    rerender(withMarks(<CountryCapitals code='FR' />, { ticked: [LONDON, ROME, PARIS], onToggle }));
    fireEvent.click(screen.getByLabelText('Been to Paris, the capital'));
    expect(onToggle).toHaveBeenLastCalledWith(PARIS, false);
    expect(container.querySelector('[data-count-up]')).toBeNull();
    await waitFor(() => expect(onToggle).toHaveBeenCalledTimes(2));
    expect(container.querySelector('[data-count-up]')).toBeNull();
  });

  // 26 Dec 2026, the user's rule: a country counts once, so its second capital adds nothing
  it('shows no count rolling up for a second capital of a country already counted', async () => {
    const onToggle = vi.fn(async () => {});
    const { container } = render(withMarks(<CountryCapitals code='ZA' />, { ticked: ['Q3926'], onToggle }));
    fireEvent.click(screen.getByLabelText('Been to Cape Town, the capital'));
    await waitFor(() => expect(onToggle).toHaveBeenCalledWith('Q5465', true));
    await Promise.resolve();
    expect(container.querySelector('[data-count-up]')).toBeNull();
  });
});

describe('CapitalsPanel', () => {
  beforeEach(() => {
    clearPanelCache();
    getCapitalSuggestions.mockReset();
    getCapitalSuggestions.mockResolvedValue({ suggestions: [] });
  });

  const open = (props = {}, marks = {}) => {
    const onShowCountry = vi.fn();
    const result = render(withProviders(withMarks(<CapitalsPanel onShowCountry={onShowCountry} onClose={() => {}} {...props} />, marks)));
    return { ...result, onShowCountry };
  };

  it('counts each place once of 229, the UK’s nations apart, and groups them by continent', () => {
    const { container } = open({ tickedKeys: [PARIS, EDINBURGH] });
    expect(container.querySelector('[data-capitals-count]').getAttribute('data-capitals-count')).toBe('2');
    expect(container.querySelector('[data-capitals-count]').textContent).toBe('2 of 229 capitals.');
    const europe = container.querySelector('[data-capitals-continent="EUROPE"]');
    expect(europe.querySelector('h3').textContent).toMatch(/^Europe2 of \d+$/);
    expect(europe.querySelector(`[data-capital-row="${PARIS}"] [data-capital-mark]`)).toBeTruthy();
    expect(europe.querySelector(`[data-capital-row="${ROME}"] [data-capital-mark]`)).toBeNull();
  });

  it('gives an editor a box on every capital, and opens a capital’s place', () => {
    const onToggle = vi.fn(async () => {});
    const { container, onShowCountry } = open({ tickedKeys: [PARIS] }, { onToggle });
    // Data selectors: label lookups over 236 boxes take minutes in jsdom
    const box = (key) => container.querySelector(`[data-capital-row="${key}"] input[type="checkbox"]`);
    expect(container.querySelectorAll('[data-capital-row] input[type="checkbox"]').length).toBe(container.querySelectorAll('[data-capital-row]').length);
    expect(box(PARIS).checked).toBe(true);
    expect(box(PARIS).getAttribute('aria-label')).toBe('Been to Paris');
    fireEvent.click(box(PARIS));
    expect(onToggle).toHaveBeenCalledWith(PARIS, false, { method: 'tick' });
    fireEvent.click(box(ROME));
    expect(onToggle).toHaveBeenCalledWith(ROME, true, { method: 'tick' });
    const italy = container.querySelector(`[data-capital-row="${ROME}"] button`);
    expect(italy.textContent).toBe('Italy');
    fireEvent.click(italy);
    expect(onShowCountry).toHaveBeenCalledWith('IT');
  });

  it('opens London’s nation on a split map', () => {
    const { container, onShowCountry } = open({}, { splitUk: true });
    const london = container.querySelector(`[data-capital-row="${LONDON}"]`);
    expect(london.textContent).toContain('England');
    fireEvent.click(london.querySelector('button'));
    expect(onShowCountry).toHaveBeenCalledWith('XE');
  });

  it('finds a capital by its name or its place’s', () => {
    const { container } = open();
    const search = container.querySelector('input[type="search"]');
    expect(container.querySelector(`label[for="${search.id}"]`).textContent).toBe('Search capitals and their countries');
    fireEvent.change(search, { target: { value: 'reykjavik' } });
    expect([...container.querySelectorAll('[data-capital-row]')].map((row) => row.getAttribute('data-capital-row'))).toEqual(['Q1764']);
    fireEvent.change(search, { target: { value: 'zzzz' } });
    expect(screen.getByText('No capital matches “zzzz”.')).toBeTruthy();
  });

  it('suggests the capitals an editor’s photos were taken near, ticked only when asked', async () => {
    getCapitalSuggestions.mockResolvedValue({ suggestions: [{ key: ROME, photos: 3 }, { key: PARIS, photos: 1 }] });
    const onToggle = vi.fn(async () => {});
    const { container } = open({ mapId: 'map-1', tickedKeys: [PARIS] }, { onToggle });
    await waitFor(() => expect(container.querySelector(`[data-capital-suggestion="${ROME}"]`)).toBeTruthy());
    expect(getCapitalSuggestions).toHaveBeenCalledWith('map-1');
    // Paris is ticked already
    expect(container.querySelector(`[data-capital-suggestion="${PARIS}"]`)).toBeNull();
    expect(onToggle).not.toHaveBeenCalled();
    fireEvent.click(container.querySelector(`[data-capital-suggestion="${ROME}"] button`));
    expect(onToggle).toHaveBeenCalledWith(ROME, true, { method: 'photos' });
  });

  it('asks for no suggestions for someone who can’t tick', () => {
    const { container } = open({ mapId: 'map-1' });
    expect(getCapitalSuggestions).not.toHaveBeenCalled();
    expect(container.querySelector('[data-capital-suggestions]')).toBeNull();
    expect(container.querySelector('input[type="checkbox"]')).toBeNull();
  });
});
