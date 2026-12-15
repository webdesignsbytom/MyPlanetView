import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import MapLegend from '@/components/map/MapLegend';

const rows = (props) => {
  const { container } = render(<MapLegend {...props} />);
  const list = container.querySelector('ul');
  return { list, words: [...list.querySelectorAll('li')].map((li) => li.textContent.trim()) };
};

describe('MapLegend', () => {
  it('always explains the badges and "want to go", and moments by default', () => {
    const { list, words } = rows();
    expect(list.getAttribute('aria-label')).toBe('Map key');
    expect(words).toEqual(['Visited', 'Lived there', 'Special place', 'Want to go', 'Moments']);
  });

  it('adds the planned trip outline only once one shows', () => {
    expect(rows({ showPlanned: true }).words).toContain('Planned trip');
    expect(rows().words).not.toContain('Planned trip');
  });

  it('adds the moment spots only while moments show', () => {
    expect(rows({ showSpots: true }).words).toContain('A moment’s spot');
    const hidden = rows({ showSpots: true, showMoments: false }).words;
    expect(hidden).not.toContain('A moment’s spot');
    expect(hidden).not.toContain('Moments');
  });

  // 10 Dec 2026: a bucket list item done on its exact spot is a gold pin with a tick
  it('adds the bucket list’s pins only once one shows, while moments show', () => {
    const { list, words } = rows({ showBucketSpots: true });
    expect(words).toContain('Bucket list, done here');
    expect(words).not.toContain('A moment’s spot');
    const icon = [...list.querySelectorAll('li')].find((li) => li.textContent.includes('Bucket list')).querySelector('path');
    expect(icon.getAttribute('class')).toContain('fill-poster-gold-bright');
    expect(rows().words).not.toContain('Bucket list, done here');
    expect(rows({ showBucketSpots: true, showMoments: false }).words).not.toContain('Bucket list, done here');
  });

  it('adds the stamped landmark once the map has one', () => {
    expect(rows({ showStamps: true }).words).toContain('Stamped landmark');
    expect(rows().words).not.toContain('Stamped landmark');
  });

  // How the map's design shows the places been to (25 Nov 2026, the user's wish)
  it('shows the visited colour in the badges’ place, or beside them', () => {
    const colour = rows({ visitedLook: 'COLOUR' });
    expect(colour.words).toEqual(['Visited or lived there', 'Special place', 'Want to go', 'Moments']);
    expect(colour.list.querySelector('[data-key-visited-colour] span').getAttribute('class')).toContain('bg-map-visited');
    expect(rows({ visitedLook: 'BOTH' }).words).toEqual(['Visited or lived there', 'Visited', 'Lived there', 'Special place', 'Want to go', 'Moments']);
    expect(rows({ visitedLook: 'BADGE' }).words).toEqual(['Visited', 'Lived there', 'Special place', 'Want to go', 'Moments']);
  });

  // The Christmas map's paper (3 Dec 2026): it takes the visited look's place
  it('explains the Christmas paper: the places visited and lived in, or those not been to', () => {
    const wrapped = rows({ christmas: 'visited', visitedLook: 'COLOUR' });
    expect(wrapped.words).toEqual(['Wrapped: visited', 'Wrapped: lived there', 'Visited', 'Lived there', 'Special place', 'Want to go', 'Moments']);
    expect(wrapped.list.querySelector('[data-key-christmas="visited"] span').getAttribute('class')).toContain('xmas-paper');
    expect(wrapped.list.querySelector('[data-key-christmas="lived"] span').getAttribute('class')).toContain('xmas-paper-green');
    const swapped = rows({ christmas: 'unvisited' });
    expect(swapped.words).toEqual(['Not been yet', 'Visited', 'Lived there', 'Special place', 'Want to go', 'Moments']);
  });

  // 16 Dec 2026, the user's wish: the key's words can't be highlighted
  it('can’t have its words selected', () => {
    const { container } = render(<MapLegend />);
    expect(container.querySelector('[data-map-key]').getAttribute('class')).toContain('select-none');
  });

  it('draws every mark hidden from screen readers (the words say it)', () => {
    const { list } = rows({ showPlanned: true, showSpots: true, showStamps: true, visitedLook: 'BOTH' });
    for (const li of list.querySelectorAll('li')) {
      expect(li.firstElementChild.getAttribute('aria-hidden')).toBe('true');
    }
  });
});
