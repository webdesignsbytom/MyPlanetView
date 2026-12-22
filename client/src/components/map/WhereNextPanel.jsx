import React, { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaBookOpen, FaCalendarCheck, FaMapMarkedAlt, FaPlaneDeparture, FaRoute, FaSuitcaseRolling } from 'react-icons/fa';
// Components
import MapPanel from './MapPanel';
import MapActionButton from './MapActionButton';
import PanelEmptyState from './PanelEmptyState';
import PassportLink from './PassportLink';
import MonthLinks from '@/components/months/MonthLinks';
// Hooks
import useCountryGuides from '@/hooks/useCountryGuides';
// Constants
import { countryPagePath } from '@/utils/constants/routes';
// Utils
import { COUNTRY_PAGES } from '@/utils/countries/countryPages';
import { MONTH_NAMES, MONTH_SHORT } from '@/utils/countries/countryContent';
import { MONTH_TONES } from '@/utils/countries/monthTones';
import { whereNext } from '@/utils/countries/whereNext';
import { countryName } from '@/utils/map/countries';
import { countryOf } from '@/utils/map/ukNations';
import { PANEL_LOADING } from '@/utils/map/panelLoading';

const RATING_WORDS = { best: 'Best time', good: 'Good time' };
// The board's columns: Destination, When, Guide
const BOARD_ROW = 'grid grid-cols-[minmax(0,1fr)_5.25rem_2rem] items-center gap-2 px-3';
const BOARD_LABEL = 'text-2xs font-bold uppercase tracking-xl text-atlas-gold';

// A round book stamp opening a place's guide; an empty cell without one
function GuideStamp({ place }) {
  if (!place.guide) return <span aria-hidden='true' />;
  return (
    <Link
      to={countryPagePath(place.guide.slug)}
      aria-label={`Read the guide to ${countryName(place.code)}`}
      className='grid size-7 place-items-center rounded-full border border-atlas-gold-muted text-xs text-atlas-gold transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright'
    >
      <FaBookOpen aria-hidden='true' />
    </Link>
  );
}

// One part of the board under its gold label: each place's name (opens its ticket on the map),
// when to go as the guides' month colours (`when(place)`: the box's text, its tone, and the
// words a screen reader hears) and its guide. `emptyText` keeps the part with none in it
function BoardGroup({ id, label, places, when, onShowCountry, emptyText = null }) {
  if (!places.length && !emptyText) return null;
  return (
    <section className='grid' aria-labelledby={id}>
      <h3 id={id} className={`border-b border-atlas-gold-muted/50 bg-atlas-raised/60 px-3 py-1 ${BOARD_LABEL}`}>
        {label}
      </h3>
      {places.length ? (
        <ul className='grid'>
          {places.map((place) => {
            const { text, tone, words } = when(place);
            const name = countryName(place.code);
            return (
              <li key={place.code} className={`${BOARD_ROW} border-b border-dashed border-atlas-gold-muted/40 py-2`} data-where-next={place.code}>
                <button
                  type='button'
                  onClick={() => onShowCountry(place.code)}
                  title={name}
                  className='max-w-full justify-self-start truncate text-left font-travel text-base uppercase tracking-wide text-atlas-cream hover:text-atlas-gold-bright phone:text-sm'
                >
                  {name}
                </button>
                <span
                  className={`grid h-7 place-items-center rounded border px-1 text-2xs font-bold uppercase tracking-wide ${
                    tone ? MONTH_TONES[tone] : 'border-dashed border-atlas-gold-muted text-atlas-muted'
                  }`}
                  data-where-next-when={tone ?? 'none'}
                >
                  <span aria-hidden='true'>{text}</span>
                  <span className='sr-only'>{words}</span>
                </span>
                <span className='grid justify-items-center'>
                  <GuideStamp place={place} />
                </span>
              </li>
            );
          })}
        </ul>
      ) : (
        <p className='border-b border-dashed border-atlas-gold-muted/40 px-3 py-2 text-sm text-atlas-muted'>{emptyText}</p>
      )}
    </section>
  );
}

/**
 * Where to go next (22 Nov 2026, the user's wish; utils/countries/whereNext.js): the map's
 * "want to go" places matched to the best time for each, from the country guides. Drawn as an
 * airport departures board since 22 Dec 2026 (the user's pick from the design lab's
 * "Departures board"): Destination, When, Guide on the panel's deeper navy; "Boarding in
 * <month>" first, each "Best now" or "Good now" in the guides' month colours, then "Later
 * departures" with the month each is at its best (or good), then "Any time you can" for a
 * guide that rates no month, then "No timetable yet" for those with no guide. A place's name
 * opens its ticket on the map, its book stamp its guide. For everyone who can see the map
 * (share links too).
 * `passportHref` puts "Passport" at the top (24 Nov 2026, the user's wish; "Open passport"
 * until 19 Dec 2026).
 * With nothing marked "want to go", a passport page waiting for its first stamp fills the panel
 * (PanelEmptyState, as the trips' and the timeline's; 27 Nov 2026, the user's wish: a line of
 * text at the top looked bare): a plane, what the panel does, and for an editor (`canEdit`) how
 * to start, with "Open the country list" (`onOpenCountries`).
 * `onOpenTrips` puts "Plan a trip" beside "Passport", opening the trips panel (9 Dec
 * 2026, the user's wish: the trips' way in, its toolbar stamp gone); "See the trips" for
 * someone who can't edit (a share link's viewer), whose only way to the trips' list it is.
 */
function WhereNextPanel({ visits = [], onShowCountry, passportHref = null, canEdit = false, onOpenCountries = null, onOpenTrips = null, onClose }) {
  // This month, read once as the panel opens (the map page is never pre-rendered)
  const [month] = useState(() => new Date().getMonth());
  const codes = useMemo(() => visits.filter((v) => v.status === 'WANT_TO_GO').map((v) => v.countryCode), [visits]);
  const guides = useCountryGuides(codes);
  // Some have a guide in this build, and they haven't arrived yet
  const waiting = !guides.length && codes.some((code) => COUNTRY_PAGES.some((page) => page.code === countryOf(code)));
  const plan = useMemo(() => whereNext({ codes, guides, month }), [codes, guides, month]);
  // The months to come as one list, each place with the month it's at its best (or good)
  const later = useMemo(() => plan.upcoming.flatMap((group) => group.places.map((place) => ({ ...place, month: group.month }))), [plan]);
  const noGuide = useMemo(() => plan.noGuide.map((code) => ({ code, rating: null, guide: null })), [plan]);
  const nextMonth = (month + 1) % 12;
  const empty = !codes.length;
  // The empty page and the loading stamp each fill the panel
  const filled = empty || waiting;
  const topRow = Boolean(passportHref || onOpenTrips);
  const { Icon: LoadingIcon, title: loadingTitle } = PANEL_LOADING.next;

  return (
    <MapPanel title='Where to go next' onClose={onClose} fill={filled}>
      {/* Empty or loading, one cell that fills the panel: the passport link on top, the page below it */}
      <div className={`grid gap-4 ${filled ? (topRow ? 'grid-rows-[auto_minmax(0,1fr)]' : 'grid-rows-[minmax(0,1fr)]') : 'content-start'}`}>
      {topRow ? (
        <div className={`grid gap-2 ${passportHref && onOpenTrips ? 'grid-cols-2' : ''}`} data-where-next-actions>
          {/* "Passport" (19 Dec 2026, the user's wish) */}
          {passportHref ? <PassportLink href={passportHref} label='Passport' /> : null}
          {onOpenTrips ? (
            <MapActionButton quiet onClick={onOpenTrips}>
              <FaRoute aria-hidden='true' className='self-center' />
              <span>{canEdit ? 'Plan a trip' : 'See the trips'}</span>
            </MapActionButton>
          ) : null}
        </div>
      ) : null}
      {empty ? (
        <PanelEmptyState
          icon={<FaPlaneDeparture />}
          title='Where will you go?'
          text={
            canEdit
              ? 'Nothing is marked “Want to go” yet. Mark the countries you’d like to visit, and this shows the best time to go to each.'
              : 'Nothing on this map is marked “Want to go” yet. When it is, this shows the best time to go to each.'
          }
          steps={
            canEdit
              ? [
                  { icon: <FaMapMarkedAlt />, text: 'Mark a country “Want to go”, on the map or in the country list.' },
                  { icon: <FaCalendarCheck />, text: 'See the best month for each, from our country guides.' },
                  { icon: <FaSuitcaseRolling />, text: 'Plan the trip, and count down the days.' },
                ]
              : []
          }
        >
          {canEdit && onOpenCountries ? <MapActionButton onClick={onOpenCountries}>Open the country list</MapActionButton> : null}
        </PanelEmptyState>
      ) : waiting ? (
        // While the guides load, the stamp loader filling the panel, the same as the card shown
        // while the panel's code loads (MapPanelFallback), so the panel neither shrinks to a line
        // of text nor grows when the board arrives (22 Dec 2026, the user's wish)
        <PanelEmptyState busy icon={<LoadingIcon />} title={loadingTitle} />
      ) : (
        <div className='grid gap-5'>
          <div className='grid overflow-hidden rounded-lg border border-atlas-gold-muted bg-atlas-deep' data-where-next-board>
            {/* The board's heads; each row says its own to a screen reader */}
            <p aria-hidden='true' className={`${BOARD_ROW} border-b border-atlas-gold-muted py-2 ${BOARD_LABEL}`}>
              <span>Destination</span>
              <span className='text-center'>When</span>
              {/* The guide column's head: its book, as the word doesn't fit its column */}
              <FaBookOpen className='justify-self-center' />
            </p>
            <BoardGroup
              id='where-next-now'
              label={`Boarding in ${MONTH_NAMES[month]}`}
              places={plan.now}
              onShowCountry={onShowCountry}
              emptyText='None of them is at its best this month.'
              when={(place) => ({ text: place.rating === 'best' ? 'Best now' : 'Good now', tone: place.rating, words: `${RATING_WORDS[place.rating]} now` })}
            />
            <BoardGroup
              id='where-next-later'
              label='Later departures'
              places={later}
              onShowCountry={onShowCountry}
              when={(place) => ({ text: MONTH_SHORT[place.month], tone: place.rating, words: `${RATING_WORDS[place.rating]} in ${MONTH_NAMES[place.month]}` })}
            />
            <BoardGroup
              id='where-next-never'
              label='Any time you can'
              places={plan.never}
              onShowCountry={onShowCountry}
              when={() => ({ text: 'Any time', tone: null, words: 'Any time' })}
            />
            <BoardGroup
              id='where-next-no-guide'
              label='No timetable yet'
              places={noGuide}
              onShowCountry={onShowCountry}
              when={() => ({ text: 'Soon', tone: null, words: 'No guide yet' })}
            />
          </div>

          {/* This month, then the next beside it (15 Dec 2026, the user's wish), as the guides' pills */}
          <MonthLinks
            months={[month + 1, nextMonth + 1]}
            look='pill'
            columns='grid-cols-2'
            lead={`Where else to go in ${MONTH_NAMES[month]} and ${MONTH_NAMES[nextMonth]}:`}
          />
        </div>
      )}
      </div>
    </MapPanel>
  );
}

export default WhereNextPanel;
