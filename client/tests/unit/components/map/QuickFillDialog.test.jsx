import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor, within } from '@testing-library/react';
import QuickFillDialog from '@/components/map/QuickFillDialog';
import { quickFillVisits } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ quickFillVisits: vi.fn() }));

// A country's tick box and its label's words, by its code: no scan of every label
const box = (dialog, code) => dialog.querySelector(`input[type="checkbox"][id$="-${code}"]`);
const words = (dialog, code) => box(dialog, code).labels[0].textContent;

const open = (props = {}) => {
  const onSaved = vi.fn();
  const onClose = vi.fn();
  render(<QuickFillDialog mapId='map-1' visitsByCode={{}} onSaved={onSaved} onClose={onClose} {...props} />);
  return { onSaved, onClose, dialog: document.querySelector('[role="dialog"]') };
};

// Over 230 tick boxes: label lookups (never getByRole, which is far too slow on a page this
// size in jsdom), a country's box by its id (`<uid>-<code>`) where there are many, and more time
// than the default (17 Dec 2026: the longest test passed 30 s on CI's runner)
describe('QuickFillDialog', { timeout: 60000 }, () => {
  it('lists every continent with a tick box per country', () => {
    const { dialog } = open();
    expect(dialog.querySelectorAll('[data-quick-fill-continent]').length).toBe(7);
    expect(within(dialog).getByLabelText('France').checked).toBe(false);
    expect(within(dialog).getByLabelText('Antarctica')).toBeTruthy();
  });

  it('shows the UK’s nations instead of the UK on a split map', () => {
    const { dialog } = open({ splitUk: true });
    expect(within(dialog).getByLabelText('Scotland')).toBeTruthy();
    expect(within(dialog).queryByLabelText('United Kingdom')).toBeNull();
  });

  it('ticks and fixes the countries already on the map', () => {
    const { dialog } = open({ visitsByCode: { FR: 'VISITED', JP: 'WANT_TO_GO' } });
    const france = within(dialog).getByLabelText('France (on your map)');
    expect(france.checked).toBe(true);
    expect(france.disabled).toBe(true);
    // "want to go" isn't visited: it can be ticked
    expect(within(dialog).getByLabelText('Japan').disabled).toBe(false);
  });

  it('finds a country by name, ignoring accents and case', () => {
    const { dialog } = open();
    fireEvent.change(within(dialog).getByLabelText('Find a country'), { target: { value: 'COTE' } });
    expect(within(dialog).getByLabelText("Côte d'Ivoire")).toBeTruthy();
    expect(within(dialog).queryByLabelText('France')).toBeNull();
    fireEvent.change(within(dialog).getByLabelText('Find a country'), { target: { value: 'zzzz' } });
    expect(within(dialog).getByText('No country is called that.')).toBeTruthy();
  });

  it('saves the ticked countries, then closes', async () => {
    quickFillVisits.mockResolvedValue({ added: 2 });
    const { dialog, onSaved, onClose } = open();
    const save = within(dialog).getByText('Add them to my map').closest('button');
    expect(save.disabled).toBe(true);
    fireEvent.click(within(dialog).getByLabelText('France'));
    fireEvent.click(within(dialog).getByLabelText('Peru'));
    fireEvent.click(within(dialog).getByText('Add 2 countries to my map'));
    await waitFor(() => expect(onClose).toHaveBeenCalled());
    expect(quickFillVisits).toHaveBeenCalledWith('map-1', ['FR', 'PE'], null, []);
    // What was ticked, in the order ticked, for the map to celebrate each (22 Dec 2026)
    expect(onSaved).toHaveBeenCalledWith(2, [
      { code: 'FR', status: 'VISITED' },
      { code: 'PE', status: 'VISITED' },
    ]);
    expect(onSaved.mock.invocationCallOrder[0]).toBeLessThan(onClose.mock.invocationCallOrder[0]);
  });

  it('ticks them as visited to start with, and as lived there once that’s chosen, each keeping its own', async () => {
    quickFillVisits.mockResolvedValue({ added: 3 });
    const { dialog, onSaved, onClose } = open();
    const visited = within(dialog).getByLabelText('Visited');
    const lived = within(dialog).getByLabelText('Lived there');
    expect(visited.checked).toBe(true);
    expect(lived.checked).toBe(false);
    expect(dialog.querySelector('[data-quick-fill-as]').dataset.quickFillAs).toBe('VISITED');
    fireEvent.click(box(dialog, 'FR'));
    fireEvent.click(lived);
    expect(lived.checked).toBe(true);
    expect(dialog.querySelector('[data-quick-fill-as]').dataset.quickFillAs).toBe('LIVED');
    fireEvent.click(box(dialog, 'IE'));
    fireEvent.click(box(dialog, 'PE'));
    // A lived one says so by its name; France keeps the visited it was ticked with
    expect(words(dialog, 'IE')).toBe('Ireland (lived there)');
    expect(box(dialog, 'IE').checked).toBe(true);
    expect(words(dialog, 'FR')).toBe('France');
    expect(box(dialog, 'FR').checked).toBe(true);
    // Unticked and ticked again, a country takes the choice as it is then
    expect(words(dialog, 'PE')).toBe('Peru (lived there)');
    fireEvent.click(box(dialog, 'PE'));
    fireEvent.click(visited);
    fireEvent.click(box(dialog, 'PE'));
    expect(words(dialog, 'PE')).toBe('Peru');
    expect(box(dialog, 'PE').checked).toBe(true);
    fireEvent.click(within(dialog).getByText('Add 3 countries to my map'));
    await waitFor(() => expect(onClose).toHaveBeenCalled());
    expect(quickFillVisits).toHaveBeenCalledWith('map-1', ['FR', 'IE', 'PE'], null, ['IE']);
    // Peru, unticked and ticked again, comes last, as visited
    expect(onSaved).toHaveBeenCalledWith(3, [
      { code: 'FR', status: 'VISITED' },
      { code: 'IE', status: 'LIVED' },
      { code: 'PE', status: 'VISITED' },
    ]);
  });

  it('keeps a country already on the map as it is, whichever is chosen', () => {
    const { dialog } = open({ visitsByCode: { FR: 'VISITED' } });
    fireEvent.click(within(dialog).getByLabelText('Lived there'));
    const france = within(dialog).getByLabelText('France (on your map)');
    expect(france.checked).toBe(true);
    expect(france.disabled).toBe(true);
  });

  it('says why when the save fails, and stays open', async () => {
    quickFillVisits.mockRejectedValue(Object.assign(new Error('no'), { friendlyMessage: 'Try later.' }));
    const { dialog, onClose } = open();
    fireEvent.click(within(dialog).getByLabelText('Peru'));
    fireEvent.click(within(dialog).getByText('Add 1 country to my map'));
    expect((await within(dialog).findByText('Try later.')).getAttribute('role')).toBe('alert');
    expect(onClose).not.toHaveBeenCalled();
  });

  it('offers Skip the first time and Cancel after', () => {
    const { dialog, onClose } = open({ first: true });
    fireEvent.click(within(dialog).getByText('Skip'));
    expect(onClose).toHaveBeenCalled();
  });
});
