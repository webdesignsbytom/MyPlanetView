import React, { useId, useMemo } from 'react';
// Hooks
import useLandmarkPhotos from '@/hooks/useLandmarkPhotos';
import useLandmarks from '@/hooks/useLandmarks';
// Components
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import ScrapbookCountryPage from './ScrapbookCountryPage';
// Utils
import { bookExample } from '@/utils/scrapbook/bookExamples';
import { SCRAPBOOK_DESIGNS } from '@/utils/scrapbook/scrapbookDesigns';

/**
 * Pick the map's scrapbook (24 Dec 2026, the user's wish: "on a users first visit to the
 * scrapbook page we need to have a component that lets them pick a style of scrap book they want.
 * showing them some hard coded examples of filled out pages"): the four books
 * (utils/scrapbook/scrapbookDesigns.js), each with a made-up page filled in as that book draws
 * every page (utils/scrapbook/bookExamples.js), and a button to choose it. `chosen` is the book
 * the map has (null on the first visit), `saving` the one being saved, `error` why the last try
 * failed. `onClose`, when given, puts the book back as it was ("Keep this book").
 */
function ScrapbookBookPicker({ chosen = null, saving = null, error = '', onChoose, onClose = null }) {
  const headingId = useId();
  const { landmarks } = useLandmarks('');
  const photoData = useLandmarkPhotos();
  const examples = useMemo(
    () => Object.fromEntries(SCRAPBOOK_DESIGNS.map((design) => [design.id, bookExample(design.id, landmarks, photoData)])),
    [landmarks, photoData],
  );

  return (
    <section aria-labelledby={headingId} className='scrap-picker grid gap-5' data-scrap-book-picker=''>
      <header className='grid gap-1 text-center'>
        <h2 id={headingId} className='font-atlas text-2xl font-bold ground-inset'>
          {chosen ? 'Change your scrapbook' : 'Pick your scrapbook'}
        </h2>
        <p className='mx-auto max-w-prose text-sm ground-inset'>
          Every page is made in the book you pick: the cover, a page for each country you’ve been to and one for each landmark. Here’s a page from each.
          You can change it any time.
        </p>
      </header>

      <ul className='scrap-picker-books grid gap-6 lg:grid-cols-2'>
        {SCRAPBOOK_DESIGNS.map((design) => {
          const example = examples[design.id];
          const on = chosen === design.value;
          const busy = saving === design.value;
          return (
            <li key={design.id} className='scrap-picker-book grid content-start gap-3' data-scrap-design={design.id} data-scrap-picker-book={design.id}>
              <div className='grid gap-0.5'>
                <h3 className='font-atlas text-lg font-bold ground-inset'>{design.name}</h3>
                <p className='text-sm ground-inset'>{design.about}</p>
              </div>
              <div className='scrap-picker-sample' aria-hidden='true' inert>
                <ScrapbookCountryPage design={design} page={example.page} mapId={null} note={example.note} examplePhotos={example.photos} titleAs='h4' />
              </div>
              <button
                type='button'
                className={`grid-row justify-self-center gap-2 ${on ? 'btn-poster' : 'btn-paper'}`}
                aria-pressed={on}
                aria-busy={busy ? 'true' : undefined}
                disabled={Boolean(saving)}
                onClick={() => onChoose(design.value)}
                data-scrap-choose={design.id}
              >
                {busy ? <LoadingSpinner xs /> : null}
                {on ? `${design.name}: your book` : `Choose ${design.name}`}
              </button>
            </li>
          );
        })}
      </ul>

      {error ? (
        <p role='alert' className='text-center text-sm font-medium text-status-critical'>
          {error}
        </p>
      ) : null}
      {onClose ? (
        <button type='button' className='btn-paper justify-self-center' onClick={onClose} disabled={Boolean(saving)} data-scrap-picker-close=''>
          Keep this book
        </button>
      ) : null}
    </section>
  );
}

export default ScrapbookBookPicker;
