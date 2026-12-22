// A trip on the map's trips page (src/components/trips/MapTripTicket.jsx; 21 Dec 2026, the user's
// wish: "a new page for all trips").
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import MapTripTicket from '@/components/trips/MapTripTicket';

const TRIP = {
  id: 'trip-iceland',
  title: 'Northern lights in Iceland',
  status: 'PLANNED',
  startDate: '2027-02-12',
  endDate: '2027-02-19',
  countryCodes: ['IS'],
  stopCount: 3,
  photoCount: 0,
  coverThumbUrl: null,
};

const show = (trip = TRIP) =>
  render(
    <MemoryRouter>
      <ul>
        <MapTripTicket trip={trip} />
      </ul>
    </MemoryRouter>,
  ).container.querySelector('[data-map-trip]');

describe('MapTripTicket', () => {
  it('is a ticket that opens its trip, its title the link stretched over it', () => {
    const ticket = show();
    expect(ticket.tagName).toBe('LI');
    expect(ticket.className).toContain('stub-ticket');
    expect(ticket.className).toContain('stub-ticket-link');
    const link = ticket.querySelector('h3 a');
    expect(link.getAttribute('href')).toBe('/trips/trip-iceland');
    expect(link.textContent).toBe('Northern lights in Iceland');
    expect(link.className).toContain('after:inset-0');
    expect(ticket.querySelectorAll('a')).toHaveLength(1);
  });

  it('stamps its status and lists when, where, its stops and photos', () => {
    const ticket = show();
    const status = ticket.querySelector('[data-trip-ticket-status]');
    expect(status.getAttribute('data-trip-ticket-status')).toBe('PLANNED');
    expect(status.textContent).toBe('Planning');
    expect(status.className).toContain('-rotate-6');
    const fields = [...ticket.querySelectorAll('[data-trip-field]')].map((f) => [f.getAttribute('data-trip-field'), f.querySelector('dt').textContent, f.querySelector('dd').textContent]);
    expect(fields).toEqual([
      ['when', 'When', '12 Feb 2027 – 19 Feb 2027'],
      ['where', 'Where', 'Iceland'],
      ['stops', 'Stops', '3'],
      ['photos', 'Photos', '0'],
    ]);
  });

  it('puts its cover photo on the stub, else the suitcase stamped, behind a punched perforation', () => {
    const withPhoto = show({ ...TRIP, coverThumbUrl: 'https://img/cover.webp' });
    const stub = withPhoto.querySelector('[data-trip-stub]');
    expect(stub.getAttribute('data-trip-stub')).toBe('photo');
    expect(stub.getAttribute('aria-hidden')).toBe('true');
    expect(stub.querySelector('img').getAttribute('src')).toBe('https://img/cover.webp');
    expect(stub.querySelectorAll('[data-ticket-notch]')).toHaveLength(2);
    // The ticket's dashed line drawn again over the photo
    expect(withPhoto.querySelector('[data-ticket-line]').className).toBe('stub-ticket-line');
    const without = show();
    expect(without.querySelector('[data-trip-stub]').getAttribute('data-trip-stub')).toBe('icon');
    expect(without.querySelector('[data-trip-stub] img')).toBeNull();
    expect(without.querySelector('[data-trip-stub] svg')).toBeTruthy();
  });

  it('says whose map a group trip is from, and doesn’t open one the viewer isn’t on', () => {
    const open = show({ ...TRIP, linked: true, canOpen: true, organiserMapName: 'Tom’s map' });
    expect(open.querySelector('[data-trip-group-from]').textContent).toBe('Group trip · From Tom’s map');
    expect(open.querySelector('a')).toBeTruthy();
    const closed = show({ ...TRIP, linked: true, canOpen: false, organiserMapName: 'Tom’s map' });
    expect(closed.querySelector('a')).toBeNull();
    expect(closed.className).not.toContain('stub-ticket-link');
    expect(closed.querySelector('h3').textContent).toBe('Northern lights in Iceland');
    expect([...closed.querySelectorAll('[data-trip-field]')].map((f) => f.getAttribute('data-trip-field'))).toEqual(['when', 'where']);
  });
});
