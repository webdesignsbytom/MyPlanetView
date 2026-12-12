import React, { Suspense, useEffect, useId, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import { Slideshow } from '@/components/map/lazyMapPanels';
import RecapSlide from './RecapSlide';
// Utils
import { loadRangeRecap, loadYearRecap, recapCardOptions, recapSlides } from '@/utils/recap/recap';
import { cardMapView } from '@/utils/shareCard/cardMapView';

const BIRTHDAY_KEY = 'birthday';

// "Your year in travel" (docs/API.md "Year in travel"; 21 Nov 2026, the user's wish): one year
// of the map as a few slides (RecapSlide), Back and Next (or the arrow keys), ending on its
// share card, in `design`'s colours (the design the map is shown in, or null). Any year the
// map has something in can be chosen. Portalled over the page. The card's map is the whole
// world, or the year's places close up, by the owner's choice on its slide (24 Nov 2026, the
// user's wish: "offer both on the year card").
//
// The map's looks back (8 Dec 2026, the user's wish; utils/recap/lookBacks.js) open it too:
// `lookBack` `{ kind: 'newYear', year }`, the New Year's, greets on last year's cover; `{ kind:
// 'birthday', from, to, age, name }` is the year since the last birthday, with no year to
// choose. Either way "Play the slideshow" plays the photos of those days (the Slideshow over it,
// with their moments and a poster at each new country), back to the slides when it closes.
function YearRecapDialog({ map, design = null, year: firstYear, lookBack = null, onClose }) {
  const uid = useId();
  const birthday = lookBack?.kind === 'birthday' ? lookBack : null;
  const [year, setYear] = useState(firstYear ?? lookBack?.year ?? null);
  const key = birthday ? BIRTHDAY_KEY : year;
  // Each year's answer as it arrives (`{ recap }` or `{ error }`), so a year comes back at once
  const [loaded, setLoaded] = useState({});
  const [index, setIndex] = useState(0);
  const [closeUp, setCloseUp] = useState(false);
  const [playing, setPlaying] = useState(false);
  const headingRef = useRef(null);
  const movedRef = useRef(false);

  const from = birthday?.from;
  const to = birthday?.to;
  useEffect(() => {
    let alive = true;
    const load = from ? loadRangeRecap(map.id, from, to) : loadYearRecap(map.id, year);
    load
      .then((recap) => alive && setLoaded((was) => ({ ...was, [key]: { recap } })))
      .catch((err) => alive && setLoaded((was) => ({ ...was, [key]: { error: err?.friendlyMessage || 'Your year couldn’t be loaded.' } })));
    return () => {
      alive = false;
    };
  }, [map.id, year, from, to, key]);

  const answer = loaded[key];
  const recap = answer?.recap ?? null;
  // The year at an age: the one before the birthday's
  const age = birthday ? birthday.age - 1 : null;
  const slides = useMemo(() => recapSlides(recap), [recap]);
  const card = useMemo(() => (recap ? recapCardOptions(recap, map, design, { closeUp, age }) : null), [recap, map, design, closeUp, age]);
  // A close-up only when it shows something the whole world doesn't (places near each other)
  const canCloseUp = useMemo(() => Boolean(recap) && cardMapView(recap.places).kind !== 'world', [recap]);
  const at = Math.min(index, Math.max(0, slides.length - 1));
  const years = recap?.years?.length ? [...new Set([year, ...recap.years])].sort((a, b) => b - a) : [year];
  // What the slides are of, in words, and the greeting on the cover (the New Year's on its own year alone)
  const occasion = useMemo(
    () => (birthday ? { kind: 'birthday', age: birthday.age, name: birthday.name } : lookBack?.kind === 'newYear' && year === lookBack.year ? { kind: 'newYear' } : null),
    [birthday, lookBack, year],
  );
  // The year as stories, one picture a slide (10 Dec 2026, job 7): what they're drawn from
  const stories = useMemo(() => (recap ? { recap, map, design, occasion, closeUp: Boolean(canCloseUp && closeUp), age } : null), [recap, map, design, occasion, canCloseUp, closeUp, age]);
  const showTitle = birthday ? `Your year at ${age}` : `${year} in travel`;
  // The slideshow's days: the recap's own (`to` not included)
  const canPlay = Boolean(recap && (recap.photos || recap.videos));

  // A slide moved to puts focus on its heading, so it's read out
  useEffect(() => {
    if (movedRef.current) headingRef.current?.focus();
  }, [at, year]);

  const go = (step) => {
    movedRef.current = true;
    setIndex(Math.min(Math.max(0, at + step), slides.length - 1));
  };
  const onKeyDown = (e) => {
    // Never from a field: the share slide's words move their caret with the arrows
    if (e.target.closest?.('select, input, textarea, button')) return;
    if (e.key === 'ArrowRight') go(1);
    else if (e.key === 'ArrowLeft') go(-1);
  };

  return createPortal(
    <>
      <Modal title='Your year in travel' onClose={onClose} wide fill>
        <div className='grid gap-4' onKeyDown={onKeyDown} data-year-recap={birthday ? `${from}:${to}` : year} data-look-back={lookBack?.kind}>
          <div className='grid grid-cols-[minmax(0,1fr)_auto] items-end gap-3'>
            {birthday ? (
              <p className='pb-2 text-sm font-semibold'>Since your last birthday</p>
            ) : (
              <FormField id={`${uid}-year`} label='Year' align='start'>
                <PlainOptionSelect
                  value={String(year)}
                  onChange={(e) => {
                    movedRef.current = false;
                    setIndex(0);
                    setYear(Number(e.target.value));
                  }}
                  options={years.map((y) => ({ value: String(y), label: String(y) }))}
                />
              </FormField>
            )}
            {slides.length ? (
              <p className='pb-2 text-sm' aria-live='polite'>
                {at + 1} of {slides.length}
              </p>
            ) : null}
          </div>

          {!answer ? (
            <p aria-live='polite'>{birthday ? 'Gathering your year…' : `Gathering your ${year}…`}</p>
          ) : answer.error ? (
            <p role='alert' className='font-medium text-status-critical'>
              {answer.error}
            </p>
          ) : !slides.length ? (
            birthday ? (
              <p>Nothing on “{map.name}” since your last birthday yet. Photos, trips, moments and first visits fill it in.</p>
            ) : (
              <p>
                Nothing on “{map.name}” for {year} yet. Photos taken that year, trips, moments and first visits fill it in.
                {years.length > 1 ? ' Choose another year above.' : ''}
              </p>
            )
          ) : (
            <section aria-roledescription='slide' aria-label={`${at + 1} of ${slides.length}`} className='paper-aged grid min-h-72 content-start border-2 border-poster-brown p-4 sm:p-6'>
              <RecapSlide
                key={`${key}-${slides[at]}`}
                kind={slides[at]}
                recap={recap}
                map={map}
                card={card}
                occasion={occasion}
                closeUp={canCloseUp ? closeUp : null}
                onCloseUp={setCloseUp}
                onPlay={canPlay ? () => setPlaying(true) : null}
                stories={stories}
                headingRef={headingRef}
              />
            </section>
          )}

          {slides.length ? (
            <div className='grid grid-cols-2 gap-2'>
              <Button quiet disabled={at === 0} onClick={() => go(-1)}>
                Back
              </Button>
              {at < slides.length - 1 ? <Button onClick={() => go(1)}>Next</Button> : <Button onClick={onClose}>Done</Button>}
            </div>
          ) : null}
        </div>
      </Modal>
      {/* Over the slides; closing it comes back to them */}
      {playing && recap ? (
        <Suspense fallback={null}>
          <Slideshow
            source={{ mapId: map.id, shotFrom: recap.from, shotTo: recap.to }}
            titleCards
            title={`Slideshow: ${showTitle}`}
            intro={showTitle}
            onClose={() => setPlaying(false)}
          />
        </Suspense>
      ) : null}
    </>,
    document.body,
  );
}

export default YearRecapDialog;
