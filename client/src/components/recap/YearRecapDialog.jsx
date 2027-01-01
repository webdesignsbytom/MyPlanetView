import React, { Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import RecapYearTickets from './RecapYearTickets';
import PanelEmptyState from '@/components/map/PanelEmptyState';
// Icons
import { FaCalendarAlt } from 'react-icons/fa';
import { Slideshow } from '@/components/map/lazyMapPanels';
import RecapSlide from './RecapSlide';
import SlideshowOffer from '@/components/slideshow/SlideshowOffer';
// Hooks
import useGalleryOffers from '@/hooks/useGalleryOffers';
// Utils
import { loadRangeRecap, loadYearRecap, recapCardOptions, recapSlideCount, recapSlideNumber, recapSlides } from '@/utils/recap/recap';
import { cardMapView } from '@/utils/shareCard/cardMapView';
import { clamp } from '@/utils/functions/numbers';
import { yoursOr } from '@/utils/map/mapOwnerWords';

const BIRTHDAY_KEY = 'birthday';
// The box every slide draws in: on a big screen the aged paper with its gold edge. Our advert's
// slide too (2 Jan 2027, the user's choice after the browser test run's finding 28: "do 2", the
// travel offer's brochure looked lost on the bare stage)
const SLIDE_BOX = 'grid md:min-h-72 lg:paper-aged lg:rounded-2xl lg:border-2 lg:border-poster-brown lg:p-6';
// A wide screen, as Tailwind's md: (the stage keeps still there)
const WIDE_STAGE = '(min-width: 48rem)';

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
// `onShareLink` (null for those who can't open the map's sharing): the share slide's "Share my
// map's link", which the map page answers by closing this and opening "Share this map".
// `adEvery` (the map's `ads.every`; null for someone paying): our advert, a slide of its own just before
// the share card (docs/adverts/PLACEMENTS.md; 29 Dec 2026), filling the stage in the box every
// slide draws in (2 Jan 2027)
// `whose` (utils/map/mapOwnerWords.js): a viewer's year is the owner's, "Riley’s year in travel",
// on its slides and its share card too (2 Jan 2027, the browser test run's finding 38); null, "Your".
// A birthday's look back stays the reader's own: it's their own traveller's birthday.
function YearRecapDialog({ map, design = null, whose = null, year: firstYear, lookBack = null, adEvery = null, onShareLink = null, onClose }) {
  const birthday = lookBack?.kind === 'birthday' ? lookBack : null;
  const Whose = birthday ? 'Your' : yoursOr(whose);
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
      .catch((err) => alive && setLoaded((was) => ({ ...was, [key]: { error: err?.friendlyMessage || `${Whose} year couldn’t be loaded.` } })));
    return () => {
      alive = false;
    };
  }, [map.id, year, from, to, key, Whose]);

  const answer = loaded[key];
  const recap = answer?.recap ?? null;
  // The year at an age: the one before the birthday's
  const age = birthday ? birthday.age - 1 : null;
  const slides = useMemo(() => recapSlides(recap, { advert: Boolean(adEvery) }), [recap, adEvery]);
  const adverts = useGalleryOffers({ every: adEvery, slotKey: `map:${map.id}:year`, placement: 'SLIDESHOW', plannedTrip: null, mapId: map.id, fill: true });
  const cardWhose = birthday ? null : whose;
  const card = useMemo(() => (recap ? recapCardOptions(recap, map, design, { closeUp, age, whose: cardWhose }) : null), [recap, map, design, closeUp, age, cardWhose]);
  // A close-up only when it shows something the whole world doesn't (places near each other)
  const canCloseUp = useMemo(() => Boolean(recap) && cardMapView(recap.places).kind !== 'world', [recap]);
  const at = Math.min(index, Math.max(0, slides.length - 1));
  // Every year any answer so far has listed, so the tickets stay while another year loads
  const years = useMemo(
    () =>
      [...new Set([year, ...Object.values(loaded).flatMap((one) => one.recap?.years ?? [])])].filter((y) => y !== null && y !== undefined).sort((a, b) => b - a),
    [loaded, year],
  );
  // What the slides are of, in words, and the greeting on the cover (the New Year's on its own year alone)
  const occasion = useMemo(
    () => (birthday ? { kind: 'birthday', age: birthday.age, name: birthday.name } : lookBack?.kind === 'newYear' && year === lookBack.year ? { kind: 'newYear' } : null),
    [birthday, lookBack, year],
  );
  // The year as stories, one picture a slide (10 Dec 2026, job 7): what they're drawn from
  const stories = useMemo(
    () => (recap ? { recap, map, design, occasion, closeUp: Boolean(canCloseUp && closeUp), age, whose: cardWhose } : null),
    [recap, map, design, occasion, canCloseUp, closeUp, age, cardWhose],
  );
  const showTitle = birthday ? `Your year at ${age}` : `${year} in travel`;
  // The slideshow's days: the recap's own (`to` not included)
  const canPlay = Boolean(recap && (recap.photos || recap.videos));

  // On a wide screen the stage never shrinks while the dialog is open (22 Dec 2026, the user's
  // wish: "the container reloads on a new year or pressing next. it shrinks down. it should stay
  // the same size"): as tall as the tallest it has been (`--stage-tallest`), so a shorter slide or a
  // year loading keeps the dialog still. On a phone each slide is its own height (the same day:
  // "these ones dont need to have all this empty space"), only a year loading keeping the height
  // the stage had (`--stage-last`)
  const stageRef = useRef(null);
  useEffect(() => {
    const stage = stageRef.current;
    if (!stage || typeof ResizeObserver === 'undefined') return undefined;
    let tallest = 0;
    const observer = new ResizeObserver(() => {
      const height = stage.offsetHeight;
      stage.style.setProperty('--stage-last', `${height}px`);
      if (height <= tallest || !window.matchMedia?.(WIDE_STAGE)?.matches) return;
      tallest = height;
      stage.style.setProperty('--stage-tallest', `${height}px`);
    });
    observer.observe(stage);
    return () => observer.disconnect();
  }, []);

  // A slide moved to puts focus on its heading, so it's read out
  useEffect(() => {
    if (movedRef.current) headingRef.current?.focus();
  }, [at, year]);

  const go = (step) => {
    movedRef.current = true;
    setIndex(clamp(at + step, 0, slides.length - 1));
  };
  const onKeyDown = (e) => {
    // Never from a field: the share slide's words move their caret with the arrows
    if (e.target.closest?.('select, input, textarea, button')) return;
    if (e.key === 'ArrowRight') go(1);
    else if (e.key === 'ArrowLeft') go(-1);
  };

  return createPortal(
    <>
      <Modal title={`${Whose} year in travel`} onClose={onClose} wide fill stretchBody phoneFull>
        {/* One column no wider than the dialog: the years' row scrolls inside it, never the dialog.
            On a phone (the dialog the screen's height) the stage takes the room a short slide
            leaves, so Back and Next stay at the bottom (22 Dec 2026, the user's wish) */}
        <div
          className={`grid grid-cols-[minmax(0,1fr)] gap-3 ${slides.length || !answer ? 'grid-rows-[auto_1fr_auto]' : 'grid-rows-[auto_1fr]'}`}
          onKeyDown={onKeyDown} data-year-recap={birthday ? `${from}:${to}` : year} data-look-back={lookBack?.kind}>
          {/* The years as little tickets, with no "Year" over them, and no "1 of 6" (22 Dec 2026, the
              user's wishes): the cover lists the slides to come, and each slide's heading takes focus */}
          {birthday ? (
            <p className='text-sm font-semibold'>Since your last birthday</p>
          ) : (
            <RecapYearTickets
              years={years}
              value={year}
              onChange={(y) => {
                movedRef.current = false;
                setIndex(0);
                setYear(y);
              }}
            />
          )}

          {/* The slides' stage, never shrinking while the dialog is open (stageRef): a year loading
              is the stamp loader filling it, a calendar on the stamp, as the Year of Travel button */}
          <div
            ref={stageRef}
            // Our advert takes the stage's room, no more: on a phone what's left between the years and Back
            // and Next; on its side at least a strip's height, the years scrolled past (docs/adverts/
            // PLACEMENTS.md section 3: 821 × 231)
            className={`grid md:min-h-[max(30rem,var(--stage-tallest,0px))] ${
              slides[at] === 'advert' && answer ? 'min-h-0 content-stretch phone:min-h-[14.5rem]!' : answer ? 'content-start md:content-stretch' : 'min-h-[max(18rem,var(--stage-last,0px))]'
            }`}
            data-recap-stage=''
          >
          {!answer ? (
            <PanelEmptyState busy shape='fill' icon={<FaCalendarAlt />} title={birthday ? 'Gathering your year…' : `Gathering ${yoursOr(whose, { lower: true })} ${year}…`} />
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
            // The share slide fills the stage, so its picture can take the room (22 Dec 2026, the
            // user's wish: "fill the space available"); the others sit at its top
            <section
              aria-roledescription='slide'
              // Read out as "3 of 7": the year's own slides alone, our advert named for what it is and
              // never counted (2 Jan 2027, the browser test run's finding 28)
              aria-label={slides[at] === 'advert' ? 'Advert' : `${recapSlideNumber(slides, at)} of ${recapSlideCount(slides)}`}
              // Our advert's slide in the same box, filling the stage as the share slide does, never
              // taller than it (min-h-0)
              className={`${SLIDE_BOX} ${
                slides[at] === 'advert' ? 'min-h-0 grid-rows-[minmax(0,1fr)]' : slides[at] === 'share' ? 'grid-rows-[minmax(0,1fr)]' : 'content-start'
              }`}
              data-recap-slide-kind={slides[at]}
            >
              {slides[at] === 'advert' ? (
                // Our advert filling the slide's box; it takes the focus a slide's heading would. Its size
                // the box's, never its content's (contain: size), so it never pushes Back and Next away.
                // Our own card fills it; a travel offer's brochure sits in its middle with "No ads with
                // Business" just under it, as in the slideshow, whose stage centres it (2 Jan 2027, the
                // browser test run's finding 28: here it sat in the top left, the stretched rows leaving
                // the link floating far below); safe, so a box shorter than it starts it at the top
                <div ref={headingRef} tabIndex={-1} className='grid min-h-0 place-items-center-safe outline-none [contain:size]' data-recap-advert=''>
                  <SlideshowOffer card={adverts?.cardAt(0, []) ?? null} onLeave={onClose} />
                </div>
              ) : (
              <RecapSlide
                key={`${key}-${slides[at]}`}
                kind={slides[at]}
                recap={recap}
                map={map}
                card={card}
                occasion={occasion}
                whose={cardWhose}
                closeUp={canCloseUp ? closeUp : null}
                onCloseUp={setCloseUp}
                onPlay={canPlay ? () => setPlaying(true) : null}
                stories={stories}
                slides={slides}
                onGo={(to) => {
                  movedRef.current = true;
                  setIndex(to);
                }}
                onShareLink={onShareLink}
                headingRef={headingRef}
              />
              )}
            </section>
          )}
          </div>

          {/* Back and Next stay, pressed in, while a year loads, so the dialog keeps its size */}
          {slides.length || !answer ? (
            <div className='grid grid-cols-2 gap-2'>
              <Button quiet disabled={!answer || at === 0} onClick={() => go(-1)}>
                Back
              </Button>
              {!answer || at < slides.length - 1 ? (
                <Button disabled={!answer} onClick={() => go(1)}>
                  Next
                </Button>
              ) : (
                <Button onClick={onClose}>Done</Button>
              )}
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
