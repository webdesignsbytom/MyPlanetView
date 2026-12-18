import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import FirstVisitDateField from '@/components/map/FirstVisitDateField';
import CountryNotes from '@/components/map/CountryNotes';
import UkNationsPrompt from '@/components/map/UkNationsPrompt';
import CountryPlannedTrips from '@/components/map/CountryPlannedTrips';
import { formatDayRange } from '@/utils/functions/dates';
import { withProviders } from './helpers';

// The parts of a country's ticket

describe('FirstVisitDateField', () => {
  afterEach(() => vi.useRealTimers());
  const field = (props) => {
    const onSave = vi.fn();
    const { container } = render(<FirstVisitDateField id='first' value='' onSave={onSave} {...props} />);
    return { onSave, input: container.querySelector('input#first'), container };
  };

  // 18 Dec 2026, the user's wish: half the usual gap between the label and the box
  it('sits its label half the usual gap above the box', () => {
    const { container } = field();
    const wrapper = container.querySelector('label[for="first"]').parentElement;
    expect(wrapper.className).toContain('gap-y-1');
    expect(wrapper.className).not.toContain('gap-y-2');
  });

  it('shows the saved date, from 1900 to today', () => {
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(new Date(2026, 10, 23, 12));
    const { input } = field({ value: '2019-05-01' });
    expect(input.value).toBe('2019-05-01');
    expect(input.getAttribute('min')).toBe('1900-01-01');
    expect(input.getAttribute('max')).toBe('2026-11-23');
  });

  it('saves a complete date after a short pause, and not a year half typed', () => {
    vi.useFakeTimers();
    const { input, onSave } = field();
    fireEvent.change(input, { target: { value: '0201-05-01' } });
    act(() => {
      vi.advanceTimersByTime(1000);
    });
    expect(onSave).not.toHaveBeenCalled();
    fireEvent.change(input, { target: { value: '2015-05-01' } });
    act(() => {
      vi.advanceTimersByTime(599);
    });
    expect(onSave).not.toHaveBeenCalled();
    act(() => {
      vi.advanceTimersByTime(1);
    });
    expect(onSave).toHaveBeenCalledWith('2015-05-01');
  });

  it('saves at once on leaving the field, and only a change', () => {
    const { input, onSave } = field({ value: '2010-01-01' });
    fireEvent.change(input, { target: { value: '2012-03-04' } });
    fireEvent.blur(input);
    expect(onSave).toHaveBeenCalledWith('2012-03-04');
    onSave.mockClear();
    fireEvent.blur(input);
    expect(onSave).not.toHaveBeenCalled();
  });

  it('refuses a day before 1900 or after today, and goes back to the saved one', () => {
    const { input, onSave } = field({ value: '2010-01-01' });
    fireEvent.change(input, { target: { value: '1850-01-01' } });
    fireEvent.blur(input);
    expect(onSave).not.toHaveBeenCalled();
    expect(screen.getByRole('alert').textContent).toBe('Choose a day from 1900 to today. That date wasn’t saved.');
    expect(input.value).toBe('2010-01-01');
  });

  it('clears the date when every part is emptied and the field left', () => {
    const { input, onSave } = field({ value: '2010-01-01' });
    fireEvent.change(input, { target: { value: '' } });
    fireEvent.blur(input);
    expect(onSave).toHaveBeenCalledWith(null);
  });

  // 15 Dec 2026, the user's wish: no "Clear date" link under the field
  it('has no "Clear date" link with a date', () => {
    field({ value: '2010-01-01' });
    expect(screen.queryByText('Clear date')).toBeNull();
    expect(screen.queryByRole('button')).toBeNull();
  });

  it('saves nothing when an empty field is left', () => {
    const { input, onSave } = field({ value: '' });
    fireEvent.blur(input);
    expect(onSave).not.toHaveBeenCalled();
  });
});

describe('CountryNotes', () => {
  it('shows the note to someone who can’t edit it, or nothing without one', () => {
    const { container } = render(<CountryNotes code='JP' notes={'Cherry blossom\nin April'} canEdit={false} />);
    expect(container.querySelector('h3').textContent).toBe('Notes');
    expect(container.querySelector('p').textContent).toBe('Cherry blossom\nin April');
    expect(render(<CountryNotes code='FR' notes={null} canEdit={false} />).container.firstChild).toBeNull();
  });

  // 19 Dec 2026, the user's wish: "notes should have a rounded border"
  it('shows the note in a card with rounded corners', () => {
    const { container } = render(<CountryNotes code='JP' notes='Cherry blossom' canEdit={false} />);
    expect(container.querySelector('[data-notes-card]').className.split(' ')).toEqual(expect.arrayContaining(['rounded-lg', 'border-2']));
  });

  it('saves an editor’s note, cleaned, and says so', async () => {
    const onSave = vi.fn().mockResolvedValue({});
    const onSaved = vi.fn();
    const { container } = render(<CountryNotes code='JP' notes='' canEdit onSave={onSave} onSaved={onSaved} />);
    const save = screen.getByText('Save note');
    expect(save.disabled).toBe(true);
    fireEvent.change(container.querySelector('textarea'), { target: { value: '  Go in spring  ' } });
    expect(save.disabled).toBe(false);
    fireEvent.click(save);
    await waitFor(() => expect(screen.getByRole('status').textContent).toBe('Note saved'));
    expect(onSave).toHaveBeenCalledWith('Go in spring');
    // The ticket's cue to close the box
    expect(onSaved).toHaveBeenCalledTimes(1);
    expect(container.querySelector('textarea').value).toBe('Go in spring');
  });

  // 19 Dec 2026, the user's wishes: "close the input once saved", and a "Note saved" no one misses
  it('shows a green “Note saved” stamp under the note once its box closes, gone when it opens again', async () => {
    const onSave = vi.fn().mockResolvedValue({});
    const props = { code: 'JP', canEdit: true, onSave };
    const { container, rerender } = render(<CountryNotes {...props} notes='' open />);
    fireEvent.change(container.querySelector('textarea'), { target: { value: 'Go in spring' } });
    fireEvent.submit(container.querySelector('form'));
    await screen.findByText('Note saved');
    // Closed by the ticket, with the note saved: the note as text, the stamp under it
    rerender(<CountryNotes {...props} notes='Go in spring' open={false} />);
    expect(container.querySelector('textarea')).toBeNull();
    expect(container.querySelector('section p').textContent).toBe('Go in spring');
    const stamp = screen.getByRole('status');
    expect(stamp.textContent).toBe('Note saved');
    expect(stamp.querySelector('p').className).toContain('text-status-good');
    expect(container.querySelector('section').nextElementSibling).toBe(stamp);
    // Opened again, it's gone, and stays gone once closed without a save
    rerender(<CountryNotes {...props} notes='Go in spring' open />);
    expect(screen.queryByRole('status')).toBeNull();
    rerender(<CountryNotes {...props} notes='Go in spring' open={false} />);
    expect(screen.queryByRole('status')).toBeNull();
  });

  it('keeps no stamp from one place on the next', async () => {
    const onSave = vi.fn().mockResolvedValue({});
    const { container, rerender } = render(<CountryNotes code='JP' notes='' canEdit onSave={onSave} open />);
    fireEvent.change(container.querySelector('textarea'), { target: { value: 'Go in spring' } });
    fireEvent.submit(container.querySelector('form'));
    await screen.findByText('Note saved');
    rerender(<CountryNotes code='FR' notes='Paris' canEdit onSave={onSave} open={false} />);
    expect(screen.queryByRole('status')).toBeNull();
  });

  // 19 Dec 2026, the user's wish: a small spinner in the button while it saves
  it('turns a small spinner in "Save note" while it saves, gone once saved', async () => {
    let finish;
    const onSave = vi.fn(() => new Promise((resolve) => (finish = resolve)));
    const { container } = render(<CountryNotes code='JP' notes='' canEdit onSave={onSave} />);
    const save = screen.getByText('Save note');
    expect(save.querySelector('[data-saving]')).toBeNull();
    fireEvent.change(container.querySelector('textarea'), { target: { value: 'Go in spring' } });
    fireEvent.submit(container.querySelector('form'));
    await vi.waitFor(() => expect(save.querySelector('[data-saving]')).not.toBeNull());
    expect(save.querySelector('[data-saving]').getAttribute('aria-hidden')).toBe('true');
    expect(save.getAttribute('aria-busy')).toBe('true');
    expect(save.textContent).toBe('Save note');
    finish();
    await vi.waitFor(() => expect(save.querySelector('[data-saving]')).toBeNull());
    expect(screen.getByText('Note saved')).toBeTruthy();
  });

  it('clears a note emptied out', async () => {
    const onSave = vi.fn().mockResolvedValue({});
    const { container } = render(<CountryNotes code='JP' notes='Old' canEdit onSave={onSave} />);
    fireEvent.change(container.querySelector('textarea'), { target: { value: '   ' } });
    fireEvent.submit(container.querySelector('form'));
    await waitFor(() => expect(screen.getByRole('status').textContent).toBe('Note cleared'));
    expect(onSave).toHaveBeenCalledWith(null);
  });

  // 15 Dec 2026, the user's wish: the ticket's pen opens the box
  it('shows an editor the note as text while its box is closed, keeping what was typed', () => {
    const { container, rerender } = render(<CountryNotes code='JP' notes='Cherry blossom' canEdit open={false} onSave={vi.fn()} />);
    expect(container.querySelector('textarea')).toBeNull();
    expect(container.querySelector('p').textContent).toBe('Cherry blossom');
    expect(render(<CountryNotes code='FR' notes='' canEdit open={false} onSave={vi.fn()} />).container.firstChild).toBeNull();
    rerender(<CountryNotes code='JP' notes='Cherry blossom' canEdit open formId='notes-form-JP' onSave={vi.fn()} />);
    const box = container.querySelector('textarea');
    expect(document.activeElement).toBe(box);
    expect(container.querySelector('form').id).toBe('notes-form-JP');
    fireEvent.change(box, { target: { value: 'Cherry blossom in April' } });
    rerender(<CountryNotes code='JP' notes='Cherry blossom' canEdit open={false} onSave={vi.fn()} />);
    rerender(<CountryNotes code='JP' notes='Cherry blossom' canEdit open onSave={vi.fn()} />);
    expect(container.querySelector('textarea').value).toBe('Cherry blossom in April');
  });

  it('says why when it can’t save', async () => {
    const onSave = vi.fn().mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    const { container } = render(<CountryNotes code='JP' notes='' canEdit onSave={onSave} />);
    fireEvent.change(container.querySelector('textarea'), { target: { value: 'A plan' } });
    fireEvent.click(screen.getByText('Save note'));
    expect((await screen.findByRole('alert')).textContent).toBe('Offline.');
  });
});

describe('UkNationsPrompt', () => {
  const visits = { XC: { status: 'VISITED' } };
  const visitOf = (code) => visits[code] || null;

  it('only tells a viewer how the UK was marked', () => {
    const { container } = render(<UkNationsPrompt ukStatus='VISITED' visitOf={visitOf} canEdit={false} />);
    expect(container.textContent).toContain('The United Kingdom was marked “Visited” before this map showed it as England');
    expect(container.querySelector('input')).toBeNull();
  });

  it('ticks the nations marked already, and saves the ones chosen', async () => {
    const onChoose = vi.fn().mockResolvedValue();
    render(<UkNationsPrompt ukStatus='LIVED' visitOf={visitOf} canEdit onChoose={onChoose} />);
    expect(screen.getByLabelText('Scotland').checked).toBe(true);
    expect(screen.getByLabelText('England').checked).toBe(false);
    fireEvent.click(screen.getByLabelText('England'));
    fireEvent.click(screen.getByText('Save'));
    await waitFor(() => expect(onChoose).toHaveBeenCalledWith(['XC', 'XE']));
  });

  it('needs at least one nation, and says why a save fails', async () => {
    const onChoose = vi.fn().mockRejectedValue(new Error('x'));
    render(<UkNationsPrompt ukStatus='VISITED' visitOf={() => null} canEdit onChoose={onChoose} />);
    expect(screen.getByText('Save').disabled).toBe(true);
    fireEvent.click(screen.getByLabelText('Wales'));
    fireEvent.click(screen.getByText('Save'));
    expect((await screen.findByRole('alert')).textContent).toBe('That change could not be saved.');
  });
});

describe('CountryPlannedTrips', () => {
  it('shows nothing without trips', () => {
    expect(render(withProviders(<CountryPlannedTrips code='JP' trips={[]} />)).container.textContent).toBe('');
  });

  it('lists the trips planned there, each opening its trip with its dates', () => {
    const trips = [
      { id: 't1', title: 'Spring in Japan', startDate: '2027-04-01', endDate: '2027-04-10', status: 'PLANNED' },
      { id: 't2', title: 'Group tour', startDate: null, endDate: null, status: 'ACTIVE', canOpen: false },
    ];
    const { container } = render(withProviders(<CountryPlannedTrips code='JP' trips={trips} />));
    const section = container.querySelector('[data-planned-trips]');
    expect(section.querySelector('h3').textContent).toBe('Planned trips');
    expect(container.querySelector('a').getAttribute('href')).toBe('/trips/t1');
    expect(section.textContent).toContain(`Spring in Japan, ${formatDayRange('2027-04-01', '2027-04-10')}`);
    // A group trip the viewer isn't on is its title alone
    expect(screen.getByText('Group tour').tagName).toBe('SPAN');
    expect(section.textContent).toContain('Group tour (under way)');
  });

  it('says "Planned trip" for one', () => {
    const { container } = render(withProviders(<CountryPlannedTrips code='JP' trips={[{ id: 't1', title: 'T', status: 'PLANNED' }]} />));
    expect(container.querySelector('h3').textContent).toBe('Planned trip');
  });
});
