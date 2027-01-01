import React, { memo } from 'react';
// Components
import Doodle from './art/Doodle';
import Tape from './art/Tape';
// Utils
import { posterUrl, postersFor } from '@/utils/map/posterData';
import { formatDay } from '@/utils/functions/dates';
import { artTilt } from '@/utils/scrapbook/scrapbook';
import { plural } from '@/utils/functions/plural';

// "11 landmarks seen", "1 landmark seen", "No landmarks seen yet"
const landmarkWords = (count) => (count ? `${plural(count, 'landmark')} seen` : 'No landmarks seen yet');

/**
 * A country's own page of the scrapbook as a card (24 Dec 2026, the user's wish: "we need a
 * special one for country. so i can see the country one first and then all the french landmark
 * ones would come after that"): wider than a landmark's card and starting a row of its own, so
 * each country's cards follow it. The country's travel poster taped on (a drawn one where it has
 * none), "Postcards from" on a rose ribbon, its name, its first visit and its landmarks seen, on
 * the cover's vintage paper. A button: `onOpen(id)` opens its page. `page` is the scrapbook's
 * country page (utils/scrapbook/countryPages.js).
 */
function ScrapbookCountryCard({ page, onOpen }) {
  const poster = postersFor(page.countryCode)[0] || null;
  const since = formatDay(page.enteredOn ? String(page.enteredOn).slice(0, 10) : '');
  return (
    <button
      type='button'
      className='scrap-card scrap-country-card'
      onClick={() => onOpen(page.id)}
      style={{ '--turn': `${artTilt(page.id, 'card', 1).toFixed(2)}deg` }}
      data-scrapbook-card={page.id}
      data-scrapbook-country={page.countryCode}
    >
      <span className='scrap-country-card-poster' aria-hidden='true' style={{ '--turn': `${artTilt(page.id, 'poster', 4).toFixed(2)}deg` }}>
        <Tape tone='blush' pattern='dots' className='scrap-country-card-tape' />
        {poster ? (
          <picture className='contents'>
            <source type='image/avif' srcSet={posterUrl(poster.name, 'avif')} />
            <img src={posterUrl(poster.name, 'webp')} alt='' loading='lazy' decoding='async' draggable='false' data-country-card-poster={poster.name} />
          </picture>
        ) : (
          <span className='scrap-country-card-blank'>
            <Doodle name='mountains' pen={1.4} />
          </span>
        )}
      </span>
      <span className='scrap-country-card-words'>
        <span className='scrap-country-card-ribbon'>Postcards from</span>
        <span className='scrap-card-name scrap-country-card-name'>{page.name}</span>
        {since ? <span className='scrap-card-meta'>First visit · {since}</span> : null}
        <span className='scrap-card-photos'>{landmarkWords(page.sights.length)}</span>
      </span>
    </button>
  );
}

export default memo(ScrapbookCountryCard);
