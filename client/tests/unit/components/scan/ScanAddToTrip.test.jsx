import React, { useState } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, waitFor } from '@testing-library/react';
import ScanAddToTrip from '@/components/scan/ScanAddToTrip';

const createTrip = vi.hoisted(() => vi.fn());
vi.mock('@/api/travelApi', () => ({ createTrip }));

const TRIPS = [
  { id: 't1', title: 'Vietnam 2015' },
  { id: 'g1', title: 'Group', linked: true },
];

function Harness({ onCreated = () => {} }) {
  const [value, setValue] = useState({ on: false, tripId: '' });
  return (
    <>
      <ScanAddToTrip mapId='m1' trips={TRIPS} value={value} onChange={setValue} onCreated={onCreated} />
      <output data-value=''>{JSON.stringify(value)}</output>
    </>
  );
}

describe('ScanAddToTrip', () => {
  afterEach(cleanup);

  it('shows the trip dropdown only once ticked, without linked group trips', () => {
    const { container } = render(<Harness />);
    expect(container.querySelector('[data-scan-trip-picker]')).toBeNull();
    fireEvent.click(container.querySelector('input[type=checkbox]'));
    const options = [...container.querySelectorAll('select option')].map((o) => o.textContent);
    expect(options).toEqual(['Choose a trip', 'Vietnam 2015']);
  });

  it('chooses a trip from the dropdown', () => {
    const { container } = render(<Harness />);
    fireEvent.click(container.querySelector('input[type=checkbox]'));
    fireEvent.change(container.querySelector('select'), { target: { value: 't1' } });
    expect(JSON.parse(container.querySelector('[data-value]').textContent)).toEqual({ on: true, tripId: 't1' });
  });

  it('makes a new trip in a dialog over the page and chooses it', async () => {
    createTrip.mockResolvedValue({ trip: { id: 'new1', title: 'Peru' } });
    const onCreated = vi.fn();
    const { container } = render(<Harness onCreated={onCreated} />);
    fireEvent.click(container.querySelector('input[type=checkbox]'));
    fireEvent.click(container.querySelector('button[aria-label="Make a new trip"]'));
    const dialog = document.body.querySelector('[role=dialog]');
    expect(dialog).not.toBeNull();
    fireEvent.change(dialog.querySelector('input[type=text], input:not([type])'), { target: { value: 'Peru' } });
    fireEvent.submit(dialog.querySelector('form'));
    await waitFor(() => expect(onCreated).toHaveBeenCalledWith({ id: 'new1', title: 'Peru' }));
    expect(createTrip).toHaveBeenCalledWith('m1', expect.objectContaining({ title: 'Peru' }));
    await waitFor(() => expect(document.body.querySelector('[role=dialog]')).toBeNull());
    expect(JSON.parse(container.querySelector('[data-value]').textContent)).toEqual({ on: true, tripId: 'new1' });
  });
});
