// The bucket list page's numbers card, drawn a few ways to pick from on the design lab
// (src/components/bucketList/cardOptions/; 16 Dec 2026, the user's wishes): each design with the
// list's numbers, "Add an experience" and the three ways on, working.
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import { CARD_OPTIONS } from '@/components/bucketList/cardOptions/cardOptionList';
import { seatPlan } from '@/components/bucketList/cardOptions/cardData';

function Elsewhere() {
  const location = useLocation();
  return <p data-elsewhere={location.pathname}>{JSON.stringify(location.state)}</p>;
}

// Every design, each in its own box, as the lab draws them
const show = (props = {}) =>
  render(
    <MemoryRouter initialEntries={['/lab']}>
      <Routes>
        <Route
          path='/lab'
          element={CARD_OPTIONS.map((option) => {
            const Card = option.Card;
            return (
              <div key={option.id} data-design={option.id}>
                <Card progress={{ items: 8, done: 2 }} yours ownMap mapHref='/map' onAdd={() => {}} onShowList={() => {}} {...props} />
              </div>
            );
          })}
        />
        <Route path='/map' element={<Elsewhere />} />
      </Routes>
    </MemoryRouter>,
  );

const designs = () => [...document.querySelectorAll('[data-design]')];

describe('CARD_OPTIONS', () => {
  it('lists each design named and described, the one the page shows marked “(now)”', () => {
    expect(CARD_OPTIONS.map((option) => option.id)).toEqual([
      'stamps',
      'board',
      'compass',
      'tickets',
      'tags',
      'pass',
      'passport',
      'suitcase',
      'postcards',
      'signpost',
      'polaroids',
      'medals',
      'instruments',
      'flight-map',
      'seats',
      'cover',
    ]);
    expect(CARD_OPTIONS.filter((option) => option.name.endsWith('(now)')).map((option) => option.id)).toEqual(['tickets']);
    for (const option of CARD_OPTIONS) {
      expect(option.name.length).toBeGreaterThan(0);
      expect(option.about).toMatch(/\.$/);
    }
    show();
    expect(designs()[0].querySelector('[data-bucket-journey]')).toBeTruthy();
  });

  it('gives every design the list’s three numbers', () => {
    show();
    for (const design of designs()) {
      const numbers = within(design).getByRole('list', { name: 'The list in numbers' });
      expect(numbers.textContent).toContain('Experiences on your list');
      expect(numbers.textContent).toContain('Completed adventures');
      expect(numbers.textContent).toContain('Still to explore');
      for (const count of ['8', '2', '6']) expect(numbers.textContent).toContain(count);
    }
  });

  it('works every design’s buttons: add, the list, and the map with its panel', () => {
    const onAdd = vi.fn();
    const onShowList = vi.fn();
    show({ onAdd, onShowList });
    for (const design of designs()) {
      fireEvent.click(within(design).getByRole('button', { name: 'Add an experience' }));
      fireEvent.click(within(design).getByRole('button', { name: 'Manage list' }));
      expect(within(design).getByRole('link', { name: 'View on map' }).getAttribute('href')).toBe('/map');
      expect(within(design).getByRole('link', { name: 'My photos' }).getAttribute('href')).toBe('/map');
    }
    expect(onAdd).toHaveBeenCalledTimes(CARD_OPTIONS.length);
    expect(onShowList).toHaveBeenCalledTimes(CARD_OPTIONS.length);
    fireEvent.click(within(designs()[2]).getByRole('link', { name: 'View on map' }));
    expect(JSON.parse(document.querySelector('[data-elsewhere="/map"]').textContent)).toEqual({ openPanel: 'bucket' });
  });

  it('says how far the list is in the designs that show it', () => {
    show();
    expect(within(designs()[1]).getByText('25% boarded')).toBeTruthy();
    expect(within(designs()[2]).getByRole('progressbar', { name: 'Ticked off' }).getAttribute('aria-valuetext')).toBe('2 of 8 ticked off');
  });

  it('leaves "Add an experience" out of every design for someone who can’t write the list', () => {
    show({ onAdd: null, yours: false });
    expect(screen.queryAllByRole('button', { name: 'Add an experience' })).toEqual([]);
    expect(screen.getAllByRole('button', { name: 'See the list' })).toHaveLength(CARD_OPTIONS.length);
  });

  // 16 Dec 2026, the user's wish: "let me see option 4 on both pages of the bucket list"
  it('gives every design’s buttons the page’s data-*, and those whose numbers read number first its numbers’', () => {
    show();
    for (const design of designs()) {
      for (const data of ['add', 'map-link', 'photos-link', 'show-list']) expect(design.querySelectorAll(`[data-bucket-${data}]`)).toHaveLength(1);
    }
    // The designs whose numbers read number first, as the page's tests read them (a departures
    // board's and a boarding pass's read their words first; the compass dial's never had them)
    const numberFirst = designs().filter((el) => !['board', 'compass', 'pass'].includes(el.getAttribute('data-design')));
    expect(numberFirst.length).toBe(CARD_OPTIONS.length - 3);
    for (const design of numberFirst) {
      expect(design.querySelector('[data-bucket-stats]').getAttribute('data-bucket-progress')).toBe('2');
      expect(design.querySelector('[data-bucket-stat="done"]').textContent).toBe('2 Completed adventures');
    }
  });

  it('draws Option 4’s tickets navy on the cream page, and cream with navy words on its navy copy', () => {
    const Tickets = CARD_OPTIONS.find((option) => option.id === 'tickets').Card;
    const ticket = () => document.querySelector('[data-bucket-stat="done"]').closest('.bucket-ticket');
    const { unmount } = render(
      <MemoryRouter>
        <Tickets progress={{ items: 8, done: 2 }} yours ownMap mapHref='/map' onAdd={() => {}} onShowList={() => {}} />
      </MemoryRouter>,
    );
    expect(ticket().className).toContain('text-atlas-cream');
    expect(document.querySelector('[data-bucket-stat="done"] strong').className).toContain('text-atlas-gold');
    expect(document.querySelector('[data-bucket-map-link]').className).toContain('text-atlas-cream');
    unmount();
    render(
      <MemoryRouter>
        <Tickets look='navy' progress={{ items: 8, done: 2 }} yours ownMap mapHref='/map' onAdd={() => {}} onShowList={() => {}} />
      </MemoryRouter>,
    );
    expect(ticket().className).toContain('text-atlas-deep');
    expect(document.querySelector('[data-bucket-stat="done"] strong').className).toContain('text-atlas-deep');
    expect(document.querySelector('[data-bucket-map-link]').className).toContain('text-atlas-gold');
    expect(document.querySelector('[data-bucket-add]').className).toContain('from-atlas-gold-bright');
  });

  // 16 Dec 2026, the user's wish: "draw another few designs in the lab"
  it('says how far the list is on the boarding pass’s stub, and draws each sticker with its words', () => {
    show();
    const pass = designs().find((el) => el.getAttribute('data-design') === 'pass');
    expect(pass.textContent).toContain('Someday');
    expect(pass.textContent).toContain('25%');
    // The stub's "Add an experience"
    expect(within(pass).getByRole('button', { name: 'Add an experience' }).parentElement.querySelector('.atlas-barcode')).not.toBeNull();
    const suitcase = designs().find((el) => el.getAttribute('data-design') === 'suitcase');
    const stickers = [...suitcase.querySelectorAll('ul svg')];
    expect(stickers).toHaveLength(3);
    for (const sticker of stickers) expect(sticker.getAttribute('aria-hidden')).toBe('true');
    // Each sticker's words on paths of its own
    const paths = [...suitcase.querySelectorAll('textPath')].map((el) => el.getAttribute('href'));
    expect(new Set(paths).size).toBe(6);
    for (const href of paths) expect(suitcase.querySelector(href)).not.toBeNull();
    expect(suitcase.textContent).toContain('ON YOUR LIST');
    // The passport's stamps in fixed inks, never the ones that change with dark mode or the poster
    // reds an atlas page points at its gold
    const passport = designs().find((el) => el.getAttribute('data-design') === 'passport');
    const inks = [...passport.querySelectorAll('[data-bucket-stat]')].map((el) => el.parentElement.className);
    expect(inks.map((ink) => ink.match(/text-(\(--atlas-red-top\)|atlas-night|poster-green)/)?.[1])).toEqual(['(--atlas-red-top)', 'atlas-night', 'poster-green']);
    expect(suitcase.querySelector('ul path').getAttribute('class')).toBe('fill-(--atlas-red-top)');
    for (const el of [passport, suitcase]) expect(el.innerHTML).not.toMatch(/poster-red/);
  });

  // 16 Dec 2026, the user's wish: "keep going and do a few more"
  it('gives the signpost’s boards their arrows and the medals their metals, the things done gold', () => {
    show();
    const design = (id) => designs().find((el) => el.getAttribute('data-design') === id);
    const arrows = [...design('signpost').querySelectorAll('[data-bucket-stat]')].map((el) => el.parentElement.className.match(/bucket-arrow-(left|right)/)[1]);
    expect(arrows).toEqual(['right', 'left', 'right']);
    const metals = [...design('medals').querySelectorAll('[data-bucket-stat]')].map((el) => el.querySelector('strong').parentElement.className.match(/bucket-medal-(\w+)/)[1]);
    expect(metals).toEqual(['silver', 'gold', 'bronze']);
    // Each postcard's stamp and postmark drawn only, its words said
    for (const card of design('postcards').querySelectorAll('li')) {
      expect(card.querySelector('[aria-hidden="true"] svg[aria-hidden="true"]')).not.toBeNull();
      expect(card.querySelector('[data-bucket-stat]').textContent).toMatch(/^\d+ \S/);
    }
  });

  // 16 Dec 2026, the user's wish: "i like the first 4 best. can we make some more in that sort of style"
  it('turns each dial as far as its share of the list, flies the plane as far, and seats the list', () => {
    show();
    const design = (id) => designs().find((el) => el.getAttribute('data-design') === id);
    // The dials: the whole list, a quarter done, three quarters left; each with its number beside
    const dials = [...design('instruments').querySelectorAll('[data-bucket-stat]')];
    expect(dials.map((el) => el.textContent)).toEqual(['8 Experiences on your list', '2 Completed adventures', '6 Still to explore']);
    for (const el of dials) expect(el.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    // The in-flight map's route says how far as a progressbar, the plane on it
    const route = within(design('flight-map')).getByRole('progressbar', { name: 'Ticked off' });
    expect(route.getAttribute('aria-valuetext')).toBe('2 of 8 ticked off');
    expect(design('flight-map').textContent).toContain('25% flown');
    // The seat map: a seat for each thing, the things done gold
    const seats = design('seats');
    expect(seats.querySelectorAll('[data-seat]')).toHaveLength(8);
    expect(seats.querySelectorAll('[data-seat="taken"]')).toHaveLength(2);
    // The passport cover wears the passport's own crest and chip mark, in its gold
    const cover = design('cover');
    expect(cover.querySelectorAll('svg[aria-hidden="true"]').length).toBeGreaterThanOrEqual(2);
    expect(cover.querySelector('[data-bucket-stat="done"]').textContent).toBe('2 Completed adventures');
  });

  it('gives a long list a seat for several things, so the cabin fits a phone', () => {
    expect(seatPlan(8, 2)).toEqual({ perSeat: 1, seats: 8, taken: 2 });
    expect(seatPlan(0, 0)).toEqual({ perSeat: 1, seats: 0, taken: 0 });
    expect(seatPlan(24, 24)).toEqual({ perSeat: 1, seats: 24, taken: 24 });
    expect(seatPlan(100, 30)).toEqual({ perSeat: 5, seats: 20, taken: 6 });
    expect(seatPlan(500, 499).seats).toBeLessThanOrEqual(24);
    expect(seatPlan(500, 499).taken).toBeLessThanOrEqual(seatPlan(500, 499).seats);
  });
});
