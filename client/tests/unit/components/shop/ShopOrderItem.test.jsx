import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import ShopOrderItem from '@/components/shop/ShopOrderItem';

const ORDER = {
  id: 'order-1',
  status: 'SHIPPED',
  quantity: 1,
  name: 'Poster of your map',
  totalPence: 6616,
  currency: 'gbp',
  reference: 'MPV-1234',
  recipient: { name: 'Alex', countryCode: 'GB' },
  paidAt: '2026-12-01T10:00:00.000Z',
  trackingUrl: 'https://example.com/track/JD014600003828',
};

const renderItem = (order) =>
  render(
    <MemoryRouter>
      <ul>
        <ShopOrderItem order={order} />
      </ul>
    </MemoryRouter>,
  );

describe('ShopOrderItem', () => {
  // Audit 2 (22 Dec 2026), D1: padded to 24 px tall (WCAG 2.2's target size), its words the same size
  it('links the parcel’s tracking in a new tab, padded to a 24 px target', () => {
    renderItem(ORDER);
    const link = screen.getByText('Track the parcel (opens in a new tab)');
    expect(link.getAttribute('href')).toBe(ORDER.trackingUrl);
    expect(link.getAttribute('target')).toBe('_blank');
    expect(link.className.split(' ')).toEqual(expect.arrayContaining(['py-0.5', 'text-sm']));
  });

  it('has no tracking link before the parcel has one', () => {
    renderItem({ ...ORDER, trackingUrl: null });
    expect(screen.queryByText(/Track the parcel/)).toBeNull();
  });
});
