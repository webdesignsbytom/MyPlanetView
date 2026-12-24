// The scrapbook page's top as a scrapbook album's cover (src/components/scrapbook/ScrapbookCover.jsx;
// 15 Dec 2026, the user's photo of one: a cloth spine, roses, stamps, a postmark, "Travel
// memories").
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import ScrapbookCover from '@/components/scrapbook/ScrapbookCover';
import { modelForLandmark } from '@/utils/map/celebrationModels';
import { modelPictures } from '@/utils/scrapbook/modelPictures';

const LANDMARKS = [
  { id: 'lm-eiffel', name: 'Eiffel Tower', wikidataId: 'Q243', countryCode: 'FR' },
  { id: 'lm-colosseum', name: 'Colosseum', wikidataId: 'Q10285', countryCode: 'IT' },
  { id: 'lm-liberty', name: 'Statue of Liberty', wikidataId: 'Q9202', countryCode: 'US' },
  { id: 'lm-taj', name: 'Taj Mahal', wikidataId: 'Q9141', countryCode: 'IN' },
  { id: 'lm-x', name: 'Somewhere quiet', wikidataId: 'Q0', countryCode: 'FR' },
];
const byId = new Map(LANDMARKS.map((l) => [l.id, l]));
const seen = (...ids) => ids.map((id) => ({ landmarkId: id, name: byId.get(id).name, countryCode: byId.get(id).countryCode, stampedOn: '2019-04-12' }));
const cover = () => document.querySelector('[data-scrapbook-cover]');

describe('ScrapbookCover', () => {
  it('holds the page’s h1, the subtitle and what it’s given, on the poster look', () => {
    render(
      <ScrapbookCover headingId='scrapbook-h1' subtitle='Every landmark seen on Our map.' seen={seen('lm-eiffel')} landmarkById={byId}>
        <p data-extra=''>3 of 4 seen</p>
      </ScrapbookCover>
    );
    expect(cover().tagName).toBe('HEADER');
    expect(cover().classList.contains('poster-look')).toBe(true);
    const h1 = cover().querySelector('h1');
    expect(h1.id).toBe('scrapbook-h1');
    expect(h1.textContent).toBe('Scrapbook');
    expect(cover().textContent).toContain('Every landmark seen on Our map.');
    expect(cover().querySelector('[data-extra]').textContent).toBe('3 of 4 seen');
  });

  it('sticks on the models of the first sights seen that have one, three at most, the first the biggest', () => {
    for (const l of LANDMARKS.slice(0, 4)) expect(modelForLandmark(l), l.name).toBeTruthy();
    render(<ScrapbookCover headingId='h' seen={seen('lm-x', 'lm-eiffel', 'lm-colosseum', 'lm-liberty', 'lm-taj')} landmarkById={byId} />);
    const models = [...cover().querySelectorAll('[data-cover-model]')];
    expect(models).toHaveLength(3);
    expect(models[0].getAttribute('src')).toBe(modelPictures(modelForLandmark(byId.get('lm-eiffel')))[320]);
    expect(models[1].getAttribute('src')).toBe(modelPictures(modelForLandmark(byId.get('lm-colosseum')))[160]);
    expect(models[2].getAttribute('src')).toBe(modelPictures(modelForLandmark(byId.get('lm-liberty')))[160]);
    for (const model of models) expect(model.getAttribute('alt')).toBe('');
  });

  it('franks the first sight’s country, its stamp loaded at once as it’s at the top', () => {
    render(<ScrapbookCover headingId='h' seen={seen('lm-colosseum', 'lm-eiffel')} landmarkById={byId} />);
    expect(cover().querySelector('[data-postmark] textPath').textContent).toBe('ITALY');
    expect(cover().querySelector('[data-postage-stamp] img').getAttribute('loading')).toBe('eager');
  });

  it('keeps its art from screen readers, and the ribbon’s words too, as the h1 says it', () => {
    render(<ScrapbookCover headingId='h' seen={seen('lm-eiffel')} landmarkById={byId} />);
    for (const art of cover().querySelectorAll('.scrap-cover-spine, .scrap-collage, .scrap-cover-art, .scrap-cover-ribbon')) {
      expect(art.getAttribute('aria-hidden')).toBe('true');
    }
  });

  it('is a plain cover before anything is seen, or before the landmarks arrive', () => {
    render(<ScrapbookCover headingId='h' seen={[]} landmarkById={new Map()} />);
    expect(cover().querySelector('[data-cover-model]')).toBeNull();
    expect(cover().querySelector('[data-postage-stamp]')).toBeNull();
    expect(cover().querySelector('.scrap-collage-script').textContent).toBe('Travel memories');
  });
});
