import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import TripForm from '@/components/trips/TripForm';

const TRAVELLERS = [
  { id: 'a', name: 'Charlie' },
  { id: 'b', name: 'Alex' },
];

const type = (label, value) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
const submit = () => fireEvent.submit(document.querySelector('form'));

describe('TripForm', () => {
  it('starts as a new planned trip with every traveller going', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    render(<TripForm travellers={TRAVELLERS} onSubmit={onSubmit} />);
    expect(screen.getByLabelText('Status').value).toBe('PLANNED');
    expect(screen.getByText('Charlie').closest('button').getAttribute('aria-pressed')).toBe('true');
    expect(screen.getByText('Create')).toBeTruthy();
    type(/^Title/, '  Japan in spring  ');
    type(/^From/, '2027-04-01');
    type(/^To/, '2027-04-14');
    type('Notes', '  Cherry blossom ');
    submit();
    await waitFor(() => expect(onSubmit).toHaveBeenCalled());
    expect(onSubmit).toHaveBeenCalledWith({
      title: 'Japan in spring',
      description: 'Cherry blossom',
      status: 'PLANNED',
      startDate: '2027-04-01',
      endDate: '2027-04-14',
      travellerIds: ['a', 'b'],
    });
  });

  it('sends empty notes as null, and who was chosen', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    render(<TripForm travellers={TRAVELLERS} onSubmit={onSubmit} />);
    type(/^Title/, 'Weekend');
    type(/^From/, '2026-06-06');
    type(/^To/, '2026-06-07');
    fireEvent.click(screen.getByText('Alex'));
    fireEvent.change(screen.getByLabelText('Status'), { target: { value: 'COMPLETED' } });
    submit();
    await waitFor(() => expect(onSubmit).toHaveBeenCalled());
    expect(onSubmit.mock.calls[0][0]).toEqual({
      title: 'Weekend',
      description: null,
      status: 'COMPLETED',
      startDate: '2026-06-06',
      endDate: '2026-06-07',
      travellerIds: ['a'],
    });
  });

  it('takes either day, both or neither (9 Dec 2026: a planned trip may know only one)', async () => {
    const days = async (start, end) => {
      const onSubmit = vi.fn().mockResolvedValue();
      const { unmount } = render(<TripForm onSubmit={onSubmit} />);
      expect(screen.getByLabelText(/^From/).required).toBe(false);
      expect(screen.getByLabelText(/^To/).required).toBe(false);
      type(/^Title/, 'Someday');
      if (start) type(/^From/, start);
      if (end) type(/^To/, end);
      submit();
      await waitFor(() => expect(onSubmit).toHaveBeenCalled());
      const sent = onSubmit.mock.calls[0][0];
      unmount();
      return [sent.startDate, sent.endDate];
    };
    expect(await days(null, null)).toEqual([null, null]);
    expect(await days('2027-05-01', null)).toEqual(['2027-05-01', null]);
    expect(await days(null, '2027-05-09')).toEqual([null, '2027-05-09']);
    expect(await days('2027-05-01', '2027-05-09')).toEqual(['2027-05-01', '2027-05-09']);
  });

  // 15 Dec 2026, the user's wish: the words under them made the two boxes uneven
  it('has no words under the days, the two laid out alike', () => {
    const { container } = render(<TripForm onSubmit={vi.fn()} />);
    expect(screen.queryByText(/if you know it/)).toBeNull();
    const from = screen.getByLabelText(/^From/);
    const to = screen.getByLabelText(/^To/);
    expect(from.getAttribute('aria-describedby')).toBeNull();
    expect(to.getAttribute('aria-describedby')).toBeNull();
    expect(from.parentElement.className).toBe(to.parentElement.className);
    expect(container.querySelector('[data-trip-form-top]').className).toContain('sm:grid-cols-');
  });

  // 15 Dec 2026, the user's wish: "we shouldnt have the owner of the map as a option cos they are
  // obviously going", as a moment's "with"
  it('offers only the map’s other people, the map’s own going unseen', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    render(<TripForm travellers={[{ id: 'a', name: 'Maya', ownsMap: true }, { id: 'b', name: 'Lena' }]} onSubmit={onSubmit} />);
    expect(screen.queryByText('Maya')).toBeNull();
    fireEvent.click(screen.getByText('Lena'));
    type(/^Title/, 'Alone');
    submit();
    await waitFor(() => expect(onSubmit).toHaveBeenCalled());
    expect(onSubmit.mock.calls[0][0].travellerIds).toEqual(['a']);
  });

  it('shows no “Who’s going” when everyone is the map’s own', () => {
    render(<TripForm travellers={[{ id: 'a', name: 'Maya', ownsMap: true }]} onSubmit={vi.fn()} />);
    expect(screen.queryByText('Who’s going')).toBeNull();
  });

  // 15 Dec 2026, the user's wish: the moment form's buttons, Cancel red, "Create" the navy
  it('ends with the moment form’s small buttons side by side', () => {
    const { container } = render(<TripForm onSubmit={vi.fn()} onCancel={vi.fn()} />);
    const row = container.querySelector('[data-trip-form-buttons]');
    expect(row.className).toContain('grid grid-row');
    const [cancel, create] = row.querySelectorAll('button');
    expect(cancel.textContent).toBe('Cancel');
    expect(cancel.className).toContain('btn-danger');
    expect(create.textContent).toBe('Create');
    expect(create.className).toContain('btn-paper');
    for (const button of [cancel, create]) expect(button.className).toContain('[--btn-size:1rem]');
  });

  it('takes a day off an edited trip when it is cleared', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    render(<TripForm initial={{ title: 'Porto', startDate: '2026-01-01', endDate: '2026-01-05' }} submitLabel='Save trip' onSubmit={onSubmit} />);
    type(/^To/, '');
    submit();
    await waitFor(() => expect(onSubmit).toHaveBeenCalled());
    expect(onSubmit.mock.calls[0][0]).toMatchObject({ startDate: '2026-01-01', endDate: null });
  });

  it('asks for a title first', () => {
    const onSubmit = vi.fn();
    render(<TripForm onSubmit={onSubmit} />);
    type(/^Title/, '   ');
    submit();
    expect(screen.getByRole('alert').textContent).toBe('Give the trip a title.');
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it('refuses a trip that ends before it starts', () => {
    const onSubmit = vi.fn();
    render(<TripForm onSubmit={onSubmit} />);
    type(/^Title/, 'Backwards');
    type(/^From/, '2027-05-10');
    type(/^To/, '2027-05-01');
    expect(screen.getByLabelText(/^To/).getAttribute('min')).toBe('2027-05-10');
    submit();
    expect(screen.getByRole('alert').textContent).toBe('The trip ends before it starts.');
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it('says why a save failed and lets it be tried again', async () => {
    const onSubmit = vi.fn().mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'The server is busy.' }));
    render(<TripForm onSubmit={onSubmit} />);
    type(/^Title/, 'Again');
    type(/^From/, '2027-05-01');
    type(/^To/, '2027-05-02');
    submit();
    expect((await screen.findByRole('alert')).textContent).toBe('The server is busy.');
    expect(screen.getByText('Create').closest('button').disabled).toBe(false);
  });

  it('falls back to its own words when the error has none', async () => {
    render(<TripForm onSubmit={vi.fn().mockRejectedValue(new Error('x'))} />);
    type(/^Title/, 'Again');
    type(/^From/, '2027-05-01');
    type(/^To/, '2027-05-02');
    submit();
    expect((await screen.findByRole('alert')).textContent).toBe('The trip could not be saved.');
  });

  it('edits a trip without its travellers, with its own button and Cancel', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    const onCancel = vi.fn();
    render(
      <TripForm
        initial={{ title: 'Old', description: 'Notes', status: 'ACTIVE', startDate: '2026-01-01', endDate: '2026-01-05' }}
        travellers={TRAVELLERS}
        showTravellers={false}
        submitLabel='Save trip'
        onSubmit={onSubmit}
        onCancel={onCancel}
      />,
    );
    expect(screen.getByLabelText(/^Title/).value).toBe('Old');
    expect(screen.getByLabelText('Status').value).toBe('ACTIVE');
    expect(screen.queryByText('Charlie')).toBeNull();
    fireEvent.click(screen.getByText('Cancel'));
    expect(onCancel).toHaveBeenCalled();
    fireEvent.click(screen.getByText('Save trip'));
    await waitFor(() => expect(onSubmit).toHaveBeenCalled());
    expect(onSubmit.mock.calls[0][0]).not.toHaveProperty('travellerIds');
    expect(onSubmit.mock.calls[0][0].status).toBe('ACTIVE');
  });

  it('keeps the travellers already on the trip when editing', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    render(<TripForm initial={{ title: 'T', startDate: '2026-01-01', endDate: '2026-01-02', travellerIds: ['b'] }} travellers={TRAVELLERS} onSubmit={onSubmit} />);
    expect(screen.getByText('Charlie').closest('button').getAttribute('aria-pressed')).toBe('false');
    submit();
    await waitFor(() => expect(onSubmit).toHaveBeenCalled());
    expect(onSubmit.mock.calls[0][0].travellerIds).toEqual(['b']);
  });

  it('keeps the trip page’s look without `planner`: centred labels, plain days, small buttons', () => {
    const { container } = render(<TripForm travellers={TRAVELLERS} onSubmit={vi.fn()} onCancel={vi.fn()} />);
    expect(container.querySelector('label').className).toContain('text-center');
    expect(container.querySelector('[data-trip-date]')).toBeNull();
    expect(container.querySelector('[data-trip-form-top]').className).toContain('sm:grid-cols-');
    expect(screen.getByText('Cancel').className).toContain('btn-danger');
  });

  // 19 Dec 2026, the user's design of the trip planner
  it('in the planner, has its labels at their start, the title over the status, days with a calendar and a word, and big buttons', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    const onCancel = vi.fn();
    const { container } = render(<TripForm planner submitLabel='Create trip' travellers={TRAVELLERS} onSubmit={onSubmit} onCancel={onCancel} />);
    for (const label of container.querySelectorAll('label')) expect(label.className).toContain('text-left');
    expect(container.querySelector('[data-trip-form-top]').className).not.toContain('grid-cols');
    // Side by side on every screen, as drawn
    expect(container.querySelector('[data-trip-form-days]').className).toContain('min-[30rem]:grid-cols-2');
    expect([...container.querySelectorAll('[data-trip-date-placeholder]')].map((el) => el.textContent)).toEqual(['Start date', 'End date']);
    expect(screen.getByLabelText('Notes').getAttribute('placeholder')).toBe('Notes (optional)');
    // Cancel the navy, the save the burgundy, full size, side by side
    const cancel = screen.getByText('Cancel');
    const create = screen.getByText('Create trip');
    expect(cancel.className).toContain('btn-paper');
    expect(create.className).toContain('btn-poster');
    expect(create.className).not.toContain('--btn-size:1rem');
    // One size, so one size of lettering: no size of its own for Cancel (21 Dec 2026, every kind
    // of button draws its lettering at 0.9 of --btn-size, the burgundy too)
    const size = (button) => button.className.match(/\[--btn-size:[^\]]+\]!?/g);
    expect(size(cancel)).toEqual(size(create));
    expect(container.querySelector('[data-trip-form-buttons]').className).toContain('grid-cols-2');
    fireEvent.click(cancel);
    expect(onCancel).toHaveBeenCalled();
    // Its days still go to the server as before, the end never before the start
    type(/^Title/, 'Peru');
    type(/^From/, '2027-09-01');
    expect(screen.getByLabelText(/^To/).getAttribute('min')).toBe('2027-09-01');
    type(/^To/, '2027-09-12');
    submit();
    await waitFor(() => expect(onSubmit).toHaveBeenCalled());
    expect(onSubmit.mock.calls[0][0]).toEqual(expect.objectContaining({ title: 'Peru', startDate: '2027-09-01', endDate: '2027-09-12' }));
  });

  // The planner's stops have forms of their own, which can't sit inside the trip's
  it('in the planner, puts what it’s given between the fields and the buttons, outside its form, the save naming the form', async () => {
    const onSubmit = vi.fn().mockResolvedValue();
    const { container } = render(
      <TripForm
        planner
        submitLabel='Create trip'
        onSubmit={onSubmit}
        onCancel={vi.fn()}
        beforeButtons={
          <form data-stops=''>
            <button type='submit'>Add stop</button>
          </form>
        }
      />,
    );
    const tripForm = container.querySelector('form:not([data-stops])');
    const stops = container.querySelector('[data-stops]');
    const buttons = container.querySelector('[data-trip-form-buttons]');
    expect(tripForm.contains(stops)).toBe(false);
    expect(tripForm.contains(buttons)).toBe(false);
    expect(tripForm.compareDocumentPosition(stops) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(stops.compareDocumentPosition(buttons) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    const create = screen.getByText('Create trip').closest('button');
    expect(create.getAttribute('form')).toBe(tripForm.id);
    expect(create.form).toBe(tripForm);
    // Its button makes the trip; the stops' own button doesn't
    type(/^Title/, 'Tour');
    fireEvent.submit(stops);
    expect(onSubmit).not.toHaveBeenCalled();
    fireEvent.click(create);
    await waitFor(() => expect(onSubmit).toHaveBeenCalledWith(expect.objectContaining({ title: 'Tour' })));
  });
});
