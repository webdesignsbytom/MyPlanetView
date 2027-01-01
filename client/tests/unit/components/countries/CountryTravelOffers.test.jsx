import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, waitFor, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CountryTravelOffers from '@/components/countries/CountryTravelOffers';
import { getOffers } from '@/api/offersApi';
import { PARTNER_OFFERS_NOTE } from '@/utils/offers/offerKinds';

vi.mock('@/api/offersApi', async (importOriginal) => ({ ...(await importOriginal()), getOffers: vi.fn() }));

const offer = (id, overrides = {}) => ({
  id,
  partner: `Partner ${id}`,
  kind: 'HOTEL',
  title: `Offer ${id}`,
  blurb: '',
  countryCode: 'FR',
  placements: ['COUNTRY_PAGE'],
  imageKey: null,
  weight: 1,
  ...overrides,
});

const guide = { code: 'FR', name: 'France', slug: 'france', months: Array(12).fill('good') };

const show = () =>
  render(
    <MemoryRouter>
      <CountryTravelOffers guide={guide} named='France' />
    </MemoryRouter>,
  );

const cards = (container) => [...container.querySelectorAll('a[data-offer-id]')];
// One general offer for the Travel Desk: the banner and its desk show, with no cards
const DESK_ONLY = [offer('desk', { countryCode: null, kind: 'INSURANCE', placements: ['TRAVEL_DESK'] })];
const heading = (container) => container.querySelector('#country-offers-heading');

describe('CountryTravelOffers', () => {
  beforeEach(() => {
    getOffers.mockReset();
  });

  // 29 Dec 2026, the user's wish: hidden until there are real partners to fill it
  it('shows nothing before the offers arrive, nor when there are none', async () => {
    getOffers.mockReturnValue(new Promise(() => {}));
    expect(show().container.innerHTML).toBe('');
    getOffers.mockReset();
    getOffers.mockResolvedValue([]);
    const { container } = show();
    await waitFor(() => expect(getOffers).toHaveBeenCalled());
    await Promise.resolve();
    expect(container.innerHTML).toBe('');
  });

  it('shows nothing when the offers are for other places only', async () => {
    getOffers.mockResolvedValue([offer('it', { countryCode: 'IT', placements: ['COUNTRY_PAGE', 'TRAVEL_DESK'] })]);
    const { container } = show();
    await waitFor(() => expect(getOffers).toHaveBeenCalled());
    await Promise.resolve();
    expect(container.innerHTML).toBe('');
  });

  it('says what the offers are and has the Travel Desk once the desk has an offer, with no cards', async () => {
    getOffers.mockResolvedValue(DESK_ONLY);
    const { container, getByText, findByText } = show();
    await waitFor(() => expect(heading(container)).not.toBeNull());
    expect(heading(container).textContent).toBe('Plan your trip');
    expect(container.textContent).toContain('travel insurance for France, from our travel partners');
    // The desk's button asks for the offers itself, so it can come a moment after the banner
    expect((await findByText('Travel Desk')).closest('button')).toBeTruthy();
    expect(getByText(PARTNER_OFFERS_NOTE)).toBeTruthy();
    expect(cards(container)).toEqual([]);
  });

  it('shows two of the country’s offers, of two kinds, each through the click link', async () => {
    getOffers.mockResolvedValue([
      offer('h1'),
      offer('h2'),
      offer('t1', { kind: 'TOUR' }),
      offer('es', { countryCode: 'ES' }),
      offer('desk', { placements: ['TRAVEL_DESK'] }),
    ]);
    const { container } = show();
    await waitFor(() => expect(cards(container).length).toBe(2));
    const shown = cards(container);
    const ids = shown.map((a) => a.getAttribute('data-offer-id'));
    expect(ids).toContain('t1');
    expect(ids.some((id) => id === 'h1' || id === 'h2')).toBe(true);
    for (const a of shown) {
      expect(a.getAttribute('href')).toBe(`/go/${a.getAttribute('data-offer-id')}?p=COUNTRY_PAGE&dest=France&country=FR`);
    }
  });

  it('falls back on general offers when the country has none', async () => {
    getOffers.mockResolvedValue([offer('g1', { countryCode: null, kind: 'INSURANCE' }), offer('it', { countryCode: 'IT' })]);
    const { container } = show();
    await waitFor(() => expect(cards(container).length).toBe(1));
    expect(cards(container)[0].getAttribute('data-offer-id')).toBe('g1');
    expect(cards(container)[0].getAttribute('href')).toBe('/go/g1?p=COUNTRY_PAGE&dest=France&country=FR');
  });

  it('shows nothing when the list can’t be had', async () => {
    getOffers.mockRejectedValue(Object.assign(new Error('down'), { friendlyMessage: 'Down.' }));
    const { container } = show();
    await waitFor(() => expect(getOffers).toHaveBeenCalled());
    await Promise.resolve();
    expect(container.innerHTML).toBe('');
  });

  // 19 Dec 2026, the guides' new look: a navy banner in both modes, as About's to the plans
  it('is a navy banner in both modes', async () => {
    getOffers.mockResolvedValue(DESK_ONLY);
    const { container } = show();
    await waitFor(() => expect(heading(container)).not.toBeNull());
    const banner = container.querySelector('section[aria-labelledby="country-offers-heading"]');
    expect(banner.className).toContain('guide-banner');
    expect(banner.hasAttribute('data-keep-navy')).toBe(true);
  });

  // The same day, the user's wish: "more of the ticket style"
  it('is a boarding pass: its fields, then a punched stub with the country’s code, the Travel Desk and a barcode', async () => {
    getOffers.mockResolvedValue(DESK_ONLY);
    const months = ['good', 'good', 'good', 'good', 'best', 'best', 'avoid', 'avoid', 'best', 'good', 'good', 'good'];
    const { container } = render(
      <MemoryRouter>
        <CountryTravelOffers guide={{ ...guide, months }} named='France' />
      </MemoryRouter>,
    );
    await waitFor(() => expect(within(container).queryByText('Travel Desk')).not.toBeNull());
    const fields = [...container.querySelectorAll('[data-guide-plan-field]')];
    expect(fields.map((field) => field.getAttribute('data-guide-plan-field'))).toEqual(['to', 'best', 'desk']);
    expect(fields.map((field) => field.querySelector('dd').textContent)).toEqual(['France', 'May–Jun, Sep', 'Stays, tours, flights, insurance']);
    const stub = container.querySelector('[data-guide-plan-stub]');
    expect(stub.className).toContain('border-dashed');
    expect(stub.querySelectorAll('.atlas-navy')).toHaveLength(2);
    expect(stub.querySelector('[data-guide-plan-code]').textContent).toBe('DestinationFR');
    expect(stub.querySelector('[data-guide-plan-code]').getAttribute('aria-hidden')).toBe('true');
    expect(stub.querySelector('[data-barcode]').getAttribute('aria-hidden')).toBe('true');
    expect(within(stub).getByText('Travel Desk').closest('button')).toBeTruthy();
  });

  it('leaves the best months out of the pass when no month stands out', async () => {
    getOffers.mockResolvedValue(DESK_ONLY);
    const { container } = show();
    await waitFor(() => expect(heading(container)).not.toBeNull());
    expect([...container.querySelectorAll('[data-guide-plan-field]')].map((field) => field.getAttribute('data-guide-plan-field'))).toEqual(['to', 'desk']);
  });
});
