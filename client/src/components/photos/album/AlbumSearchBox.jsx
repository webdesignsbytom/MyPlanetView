import React, { useEffect, useId, useRef, useState } from 'react';
// Icons
import { FaSearch } from 'react-icons/fa';
// Hooks
import usePhotoSearchResults from '@/hooks/usePhotoSearchResults';
// Components
import LoadingSpinner from '@/components/utils/LoadingSpinner';
import TextInput from '@/components/ui/TextInput';
// Utils
import { PHOTO_SEARCH_MAX, groupResults, photoCountWords, resultWords } from '@/utils/photos/photoSearch';

/**
 * The photo album's search, at its top in every view (17 Dec 2026, the user's redesign; docs/API.md
 * "Photo tags and search"): what the map knows (a tag, a place, a landmark, a trip, a year, a
 * moment's kind, a One Shot, a caption's words), its results under the box as they're typed, by
 * kind, each with its photos' count. Choosing one (`onChoose(result)`; Enter takes the first)
 * empties the box: the album shows those photos ("Search by tag"). Escape or a press elsewhere
 * puts the results away. `source` is `{ mapId }` or `{ shareCode }`. The box is the site's usual
 * field (ui/TextInput; 21 Dec 2026, the user's wish: one look for every form, it was a navy pill).
 */
function AlbumSearchBox({ source, onChoose, placeholder = 'Search photos…' }) {
  const uid = useId();
  const [text, setText] = useState('');
  const [open, setOpen] = useState(false);
  const boxRef = useRef(null);
  const found = usePhotoSearchResults(source, text);
  const groups = groupResults(found.results);
  const showing = open && Boolean(text.trim());

  useEffect(() => {
    if (!showing) return undefined;
    const away = (event) => {
      if (!boxRef.current?.contains(event.target)) setOpen(false);
    };
    document.addEventListener('pointerdown', away);
    return () => document.removeEventListener('pointerdown', away);
  }, [showing]);

  const choose = (result) => {
    setText('');
    setOpen(false);
    onChoose(result);
  };

  return (
    <div
      ref={boxRef}
      className='relative grid min-w-0'
      data-album-search-box=''
      onKeyDown={(event) => {
        if (event.key === 'Escape' && showing) {
          // Only the results go, not the panel (useMapPanel leaves a handled key alone)
          event.preventDefault();
          setOpen(false);
        }
      }}
    >
      <form
        role='search'
        aria-label='Photo search'
        onSubmit={(event) => {
          event.preventDefault();
          if (groups.length) choose(groups[0].results[0]);
        }}
        className='relative grid'
      >
        <label htmlFor={`${uid}-q`} className='sr-only'>
          Search the photos
        </label>
        <FaSearch aria-hidden='true' className='pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-sm text-colour4 opacity-75' />
        <TextInput
          id={`${uid}-q`}
          type='search'
          value={text}
          onChange={(event) => {
            setText(event.target.value);
            setOpen(true);
          }}
          onFocus={() => setOpen(true)}
          maxLength={PHOTO_SEARCH_MAX}
          placeholder={placeholder}
          autoComplete='off'
          spellCheck={false}
          aria-controls={showing ? `${uid}-results` : undefined}
          aria-expanded={showing}
          className='min-w-0 pl-10!'
        />
      </form>

      {/* What the search finds, as it's typed */}
      {showing ? (
        <section
          id={`${uid}-results`}
          aria-label='Search results'
          className='absolute left-0 right-0 top-[calc(100%+0.5rem)] z-30 grid max-h-[60vh] min-w-[18rem] gap-3 overflow-y-auto rounded-lg border border-atlas-gold-muted bg-atlas-deep p-3 shadow-lift'
          data-search-results=''
        >
          {found.loading && !found.results.length ? (
            <div className='grid place-items-center py-2' role='status'>
              <LoadingSpinner />
              <span className='sr-only'>Searching…</span>
            </div>
          ) : found.error ? (
            <p role='alert' className='text-sm text-status-critical'>
              {found.error}
            </p>
          ) : !groups.length ? (
            <p role='status' className='text-sm' data-search-empty=''>
              {`Nothing found for “${text.trim()}”.`}
            </p>
          ) : (
            groups.map((group) => (
              <div key={group.kind} className='grid gap-1.5'>
                <h3 className='text-xs font-semibold uppercase tracking-wide text-atlas-muted'>{group.heading}</h3>
                <ul className='grid gap-1'>
                  {group.results.map((result) => (
                    <li key={`${result.kind}:${result.value}`} className='grid'>
                      <button
                        type='button'
                        onClick={() => choose(result)}
                        data-search-result={`${result.kind}:${result.value}`}
                        className='grid cursor-pointer grid-cols-[minmax(0,1fr)_auto] items-center gap-3 rounded-md px-3 py-2 text-left text-sm text-atlas-cream transition hover:bg-atlas-gold/10 motion-reduce:transition-none'
                      >
                        <span className='truncate font-semibold'>{resultWords(result)}</span>
                        <span className='text-xs text-atlas-muted'>{photoCountWords(result.count)}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            ))
          )}
        </section>
      ) : null}
    </div>
  );
}

export default AlbumSearchBox;
