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
    expect(screen.getByText('Create trip')).toBeTruthy();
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

  it('says what each day is, and that it can be left out', () => {
    render(<TripForm onSubmit={vi.fn()} />);
    expect(screen.getByText('The day you leave, if you know it.')).toBeTruthy();
    expect(screen.getByText('The day you’re back, if you know it.')).toBeTruthy();
    expect(screen.getByLabelText(/^To/).getAttribute('aria-describedby')).toContain('hint');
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
    expect(screen.getByText('Create trip').closest('button').disabled).toBe(false);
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
});
