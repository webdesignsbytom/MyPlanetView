import React, { useId, useMemo } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaBookOpen, FaMapMarkedAlt, FaPassport, FaRoute, FaStar } from 'react-icons/fa';
import { FiArrowRight } from 'react-icons/fi';
// Components
import PaperStripHeader from '@/components/common/PaperStripHeader';
import AppLink from '@/components/common/AppLink';
import MapActionButton from '@/components/map/MapActionButton';
import MonthLinks, { MONTH_PILL } from '@/components/months/MonthLinks';
import { TICKET_LABEL } from './shareDialog/labParts';
// Hooks
import useCountryGuides from '@/hooks/useCountryGuides';
// Constants
import { monthPagePath } from '@/utils/constants/routes';
import { countryPagePath } from '@/utils/countries/countryPages';
// Utils
import { MONTH_NAMES, MONTH_SHORT, bestMonthsText } from '@/utils/countries/countryContent';
import { MONTH_TONES } from '@/utils/countries/monthTones';
import { whereNext } from '@/utils/countries/whereNext';
import { countryName } from '@/utils/map/countries';
import { mapActionClass } from '@/utils/map/mapActionClass';
import { CHECKED_MONTH_PAGES } from '@/utils/months/monthPages';
import { WHERE_NEXT_SAMPLE_CODES, WHERE_NEXT_SAMPLE_MONTH } from '@/utils/designLab/whereNextOptions';

const NOTHING = () => {};
const MONTH = WHERE_NEXT_SAMPLE_MONTH;
// This month and the next, 1–12, as the panel's month links (December's next is January)
const LINK_MONTHS = [MONTH + 1, ((MONTH + 1) % 12) + 1];
const RATING_WORDS = { best: 'Best time', good: 'Good time' };
const bestOf = (place) => (place.guide ? bestMonthsText(place.guide.months, { short: true }) : '');
// The upcoming groups as one list, each place with the month it's at its best (or good)
const laterPlaces = (plan) => plan.upcoming.flatMap((group) => group.places.map((place) => ({ ...place, month: group.month })));
const noGuidePlaces = (plan) => plan.noGuide.map((code) => ({ code, rating: null, guide: null }));

// The sample's plan: the real country guides for the sample's countries, in December. Null until
// the guides have arrived
function usePlan() {
  const guides = useCountryGuides(WHERE_NEXT_SAMPLE_CODES);
  const plan = useMemo(() => whereNext({ codes: WHERE_NEXT_SAMPLE_CODES, guides, month: MONTH }), [guides]);
  return guides.length ? plan : null;
}

// The panel's card as on the map, drawn on the lab's page: its title strip (the close stamp does
// nothing here), kept navy in dark mode as it is on the map, a panel's width or a phone's
function Frame({ design, narrow, children }) {
  const titleId = useId();
  return (
    <div
      role='group'
      aria-labelledby={titleId}
      data-keep-navy=''
      data-lab-where-next={design}
      className={`atlas-card atlas-fields grid w-full overflow-hidden text-colour4 ${narrow ? 'max-w-[21rem]' : 'max-w-[28.5rem]'}`}
    >
      <PaperStripHeader titleId={titleId} title='Where to go next' onClose={NOTHING} closeLabel='Close Where to go next' headingLevel={4} />
      <div className='grid min-w-0 content-start gap-4 px-5 py-4'>{children}</div>
    </div>
  );
}

// Passport and Plan a trip, as the panel's (they do nothing here)
function TopRow() {
  return (
    <div className='grid grid-cols-2 gap-2'>
      <MapActionButton quiet>
        <FaPassport aria-hidden='true' className='self-center' />
        <span>Passport</span>
      </MapActionButton>
      <MapActionButton quiet>
        <FaRoute aria-hidden='true' className='self-center' />
        <span>Plan a trip</span>
      </MapActionButton>
    </div>
  );
}

// A country's name, which opens its ticket on the map (nothing here)
function NameButton({ code, className }) {
  return (
    <button type='button' onClick={NOTHING} className={className}>
      {countryName(code)}
    </button>
  );
}

// A round book stamp opening a country's guide
function GuideStamp({ place, small = false }) {
  if (!place.guide) return <span aria-hidden='true' />;
  return (
    <Link
      to={countryPagePath(place.guide.slug)}
      aria-label={`Read the guide to ${countryName(place.code)}`}
      className={`grid place-items-center rounded-full border border-atlas-gold-muted text-atlas-gold transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright ${small ? 'size-7 text-xs' : 'size-8 text-sm'}`}
    >
      <FaBookOpen aria-hidden='true' />
    </Link>
  );
}

// Twelve small tiles in the guides' month colours, this month ringed in gold; hidden from screen
// readers, so its best months are always said in words beside it
function MiniStrip({ months }) {
  return (
    <ol aria-hidden='true' className='grid grid-cols-12 gap-0.5'>
      {months.map((rating, i) => (
        <li
          key={MONTH_NAMES[i]}
          className={`grid h-6 place-items-center rounded-sm border text-2xs font-semibold ${MONTH_TONES[rating]} ${rating === 'avoid' ? 'line-through' : ''} ${
            i === MONTH ? 'outline-2 outline-offset-1 outline-atlas-gold-bright' : ''
          }`}
        >
          {MONTH_SHORT[i].charAt(0)}
        </li>
      ))}
    </ol>
  );
}

// This month and the next as the guides' pills, each with an arrow
function MonthPills() {
  const pages = LINK_MONTHS.map((month) => CHECKED_MONTH_PAGES.find((page) => page.month === month)).filter(Boolean);
  if (!pages.length) return null;
  return (
    <nav aria-label='Where to go, month by month' className='grid gap-2'>
      <p className='text-sm text-colour5'>Where else to go in {MONTH_NAMES[MONTH]} and {MONTH_NAMES[LINK_MONTHS[1] - 1]}:</p>
      <ul className='grid grid-cols-2 gap-2'>
        {pages.map(({ month, slug }) => (
          <li key={slug} className='grid'>
            <Link to={monthPagePath(slug)} className={MONTH_PILL}>
              <span>{MONTH_NAMES[month - 1]}</span>
              <FiArrowRight aria-hidden='true' />
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}

const Heading = ({ id, children }) => (
  <h5 id={id} className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
    {children}
  </h5>
);

// 1. As it was: the panel's own list until 22 Dec 2026 (components/map/WhereNextPanel.jsx is the board now)
function NowPlace({ place, showRating = true }) {
  const best = bestOf(place);
  return (
    <li className='grid gap-0.5 py-2'>
      <span className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2'>
        <NameButton code={place.code} className='justify-self-start text-left font-semibold text-poster-red-deep underline underline-offset-2' />
        {showRating && place.rating ? <span className='text-xs font-semibold uppercase tracking-wide text-colour9'>{RATING_WORDS[place.rating]}</span> : null}
      </span>
      {place.guide ? (
        <span className='text-xs'>
          {best ? `Best: ${best}. ` : ''}
          <AppLink to={countryPagePath(place.guide.slug)} label='Read the guide' className='underline underline-offset-2' />
        </span>
      ) : null}
    </li>
  );
}

const NowList = ({ children }) => <ul className='grid divide-y divide-dashed divide-poster-brown/40'>{children}</ul>;

function NowDesign({ plan, uid }) {
  return (
    <div className='grid gap-5'>
      <p className='text-sm'>Your “want to go” countries, and the best time for each, from our country guides.</p>
      <section className='grid gap-1' aria-labelledby={`${uid}-now`}>
        <Heading id={`${uid}-now`}>Good in {MONTH_NAMES[MONTH]}</Heading>
        <NowList>
          {plan.now.map((place) => (
            <NowPlace key={place.code} place={place} />
          ))}
        </NowList>
      </section>
      {plan.upcoming.length ? (
        <section className='grid gap-2' aria-labelledby={`${uid}-later`}>
          <Heading id={`${uid}-later`}>Coming up</Heading>
          {plan.upcoming.map((group) => (
            <section key={group.month} className='grid gap-0.5' aria-label={MONTH_NAMES[group.month]}>
              <h6 className='font-semibold'>{MONTH_NAMES[group.month]}</h6>
              <NowList>
                {group.places.map((place) => (
                  <NowPlace key={place.code} place={place} />
                ))}
              </NowList>
            </section>
          ))}
        </section>
      ) : null}
      {plan.noGuide.length ? (
        <section className='grid gap-1' aria-labelledby={`${uid}-no-guide`}>
          <Heading id={`${uid}-no-guide`}>No guide yet</Heading>
          <p className='text-sm'>Our guides to these are still being written.</p>
          <NowList>
            {noGuidePlaces(plan).map((place) => (
              <NowPlace key={place.code} place={place} showRating={false} />
            ))}
          </NowList>
        </section>
      ) : null}
      <MonthLinks months={LINK_MONTHS} lead='More ideas for this month and next:' />
    </div>
  );
}

// 2. Month strips: the guides' strip under each name
function StripPlace({ place, now = false }) {
  const best = bestOf(place);
  return (
    <li className='grid gap-1.5 py-3'>
      <span className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
        <NameButton
          code={place.code}
          className='justify-self-start text-left font-atlas text-lg leading-tight text-atlas-title underline decoration-atlas-gold-muted underline-offset-4 hover:text-atlas-gold-bright'
        />
        {now && place.rating === 'best' ? (
          <span className='month-best grid grid-flow-col items-center gap-1 rounded-full border px-2 py-0.5 text-2xs font-bold uppercase tracking-wide'>
            <FaStar aria-hidden='true' className='text-(--atlas-gold-bright)' />
            Best now
          </span>
        ) : null}
      </span>
      {place.guide ? <MiniStrip months={place.guide.months} /> : null}
      <span className='text-xs text-atlas-muted'>
        {place.guide ? (
          <>
            {best ? `Best: ${best}. ` : ''}
            <AppLink to={countryPagePath(place.guide.slug)} label='Read the guide' className='text-atlas-gold underline underline-offset-2 hover:text-atlas-gold-bright' />
          </>
        ) : (
          'Our guide to it is still being written.'
        )}
      </span>
    </li>
  );
}

const StripList = ({ children }) => <ul className='grid divide-y divide-dashed divide-atlas-gold-muted/50'>{children}</ul>;

// The strip's key: a tile of each colour, and the ring for this month
function StripKey() {
  const tile = 'inline-grid size-3.5 rounded-sm border align-[-0.15em]';
  return (
    <p className='grid grid-flow-col justify-start gap-3 text-xs text-atlas-muted' aria-hidden='true'>
      <span className='grid grid-flow-col items-center gap-1'>
        <span className={`${tile} month-best`} /> Best
      </span>
      <span className='grid grid-flow-col items-center gap-1'>
        <span className={`${tile} month-good`} /> Good
      </span>
      <span className='grid grid-flow-col items-center gap-1'>
        <span className={`${tile} month-avoid`} /> Avoid
      </span>
      <span className='grid grid-flow-col items-center gap-1'>
        <span className={`${tile} outline-2 outline-offset-1 outline-atlas-gold-bright`} /> {MONTH_NAMES[MONTH]}
      </span>
    </p>
  );
}

function StripsDesign({ plan, uid }) {
  return (
    <div className='grid gap-5'>
      <StripKey />
      <section className='grid gap-1' aria-labelledby={`${uid}-now`}>
        <Heading id={`${uid}-now`}>Good in {MONTH_NAMES[MONTH]}</Heading>
        <StripList>
          {plan.now.map((place) => (
            <StripPlace key={place.code} place={place} now />
          ))}
        </StripList>
      </section>
      {plan.upcoming.length ? (
        <section className='grid gap-1' aria-labelledby={`${uid}-later`}>
          <Heading id={`${uid}-later`}>Coming up</Heading>
          <StripList>
            {plan.upcoming.flatMap((group) => group.places).map((place) => (
              <StripPlace key={place.code} place={place} />
            ))}
          </StripList>
        </section>
      ) : null}
      {plan.noGuide.length ? (
        <section className='grid gap-1' aria-labelledby={`${uid}-no-guide`}>
          <Heading id={`${uid}-no-guide`}>No guide yet</Heading>
          <StripList>
            {noGuidePlaces(plan).map((place) => (
              <StripPlace key={place.code} place={place} />
            ))}
          </StripList>
        </section>
      ) : null}
      <MonthPills />
    </div>
  );
}

// 3. Departures board
const BOARD_ROW = 'grid grid-cols-[minmax(0,1fr)_5.25rem_2rem] items-center gap-2 px-3';

function BoardGroup({ label, places, when, narrow }) {
  if (!places.length) return null;
  return (
    <li className='grid'>
      <p className='border-b border-atlas-gold-muted/50 bg-atlas-raised/60 px-3 py-1 text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{label}</p>
      <ul className='grid'>
        {places.map((place) => {
          const { text, tone, words } = when(place);
          return (
            <li key={place.code} className={`${BOARD_ROW} border-b border-dashed border-atlas-gold-muted/40 py-2`}>
              <NameButton
                code={place.code}
                className={`justify-self-start truncate text-left font-travel uppercase tracking-wide text-atlas-cream hover:text-atlas-gold-bright ${narrow ? 'text-sm' : 'text-base'}`}
              />
              <span className={`grid h-7 place-items-center rounded border px-1 text-2xs font-bold uppercase tracking-wide ${tone ? MONTH_TONES[tone] : 'border-dashed border-atlas-gold-muted text-atlas-muted'}`}>
                <span aria-hidden='true'>{text}</span>
                <span className='sr-only'>{words}</span>
              </span>
              <span className='grid justify-items-center'>
                <GuideStamp place={place} small />
              </span>
            </li>
          );
        })}
      </ul>
    </li>
  );
}

function BoardDesign({ plan, narrow }) {
  return (
    <div className='grid gap-5'>
      <div className='grid overflow-hidden rounded-lg border border-atlas-gold-muted bg-atlas-deep'>
        <p aria-hidden='true' className={`${BOARD_ROW} border-b border-atlas-gold-muted py-2 ${TICKET_LABEL}`}>
          <span>Destination</span>
          <span className='text-center'>When</span>
          {/* The guide column's head: its book, as the word didn't fit its column */}
          <FaBookOpen className='justify-self-center' />
        </p>
        <ul className='grid'>
          <BoardGroup
            label={`Boarding in ${MONTH_NAMES[MONTH]}`}
            places={plan.now}
            narrow={narrow}
            when={(place) => ({ text: place.rating === 'best' ? 'Best now' : 'Good now', tone: place.rating, words: `${RATING_WORDS[place.rating]} now` })}
          />
          <BoardGroup
            label='Later departures'
            places={laterPlaces(plan)}
            narrow={narrow}
            when={(place) => ({ text: MONTH_SHORT[place.month], tone: place.rating, words: `${RATING_WORDS[place.rating]} in ${MONTH_NAMES[place.month]}` })}
          />
          <BoardGroup label='No timetable yet' places={noGuidePlaces(plan)} narrow={narrow} when={() => ({ text: 'Soon', tone: null, words: 'No guide yet' })} />
        </ul>
      </div>
      <MonthPills />
    </div>
  );
}

// 4. Calendar down the side
function CalendarChip({ place }) {
  const best = place.rating === 'best';
  return (
    <li className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-1 rounded-lg border border-atlas-gold-muted/70 bg-atlas-raised py-1 pl-3 pr-1'>
      <button type='button' onClick={NOTHING} className='grid min-w-0 grid-flow-col items-center justify-start gap-1.5 text-left text-sm font-semibold text-atlas-cream hover:text-atlas-gold-bright'>
        {best ? <FaStar aria-hidden='true' className='text-xs text-atlas-gold-bright' /> : null}
        <span className='truncate'>{countryName(place.code)}</span>
        {best ? <span className='sr-only'>, the best time</span> : null}
      </button>
      <GuideStamp place={place} small />
    </li>
  );
}

function CalendarDesign({ plan }) {
  const groups = [{ key: 'now', month: MONTH, now: true, places: plan.now }, ...plan.upcoming.map((group) => ({ key: group.month, month: group.month, places: group.places }))];
  const whenever = [...plan.never, ...noGuidePlaces(plan)];
  const disc = 'z-[1] grid size-10 place-items-center rounded-full border-2 font-travel text-xs uppercase leading-none';
  return (
    <div className='grid gap-5'>
      <p className='text-sm'>
        Your “want to go” countries by the month that suits each, from our country guides.{' '}
        <FaStar aria-hidden='true' className='inline text-xs text-atlas-gold-bright' /> marks the best time.
      </p>
      <ol className='relative grid gap-5'>
        <span aria-hidden='true' className='absolute bottom-5 left-[1.1875rem] top-5 w-0.5 bg-atlas-gold-muted/60' />
        {groups.map((group) => (
          <li key={group.key} className='relative grid grid-cols-[2.5rem_minmax(0,1fr)] gap-3'>
            <span aria-hidden='true' className={`${disc} ${group.now ? 'month-best' : 'border-atlas-gold-muted bg-atlas-deep text-atlas-gold'}`}>
              {group.now ? 'Now' : MONTH_SHORT[group.month]}
            </span>
            <div className='grid gap-2'>
              <h5 className='pt-2 font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
                {MONTH_NAMES[group.month]}
                {group.now ? <span className='sr-only'>, now</span> : null}
              </h5>
              <ul className='grid grid-cols-[repeat(auto-fill,minmax(9.5rem,1fr))] gap-2'>
                {group.places.map((place) => (
                  <CalendarChip key={place.code} place={place} />
                ))}
              </ul>
            </div>
          </li>
        ))}
        {whenever.length ? (
          <li className='relative grid grid-cols-[2.5rem_minmax(0,1fr)] gap-3'>
            <span aria-hidden='true' className={`${disc} border-dashed border-atlas-gold-muted bg-atlas-deep text-atlas-muted`}>
              ?
            </span>
            <div className='grid gap-2'>
              <h5 className='pt-2 font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>Whenever you like</h5>
              <p className='text-xs text-atlas-muted'>No guide yet, so no best time.</p>
              <ul className='grid grid-cols-[repeat(auto-fill,minmax(9.5rem,1fr))] gap-2'>
                {whenever.map((place) => (
                  <CalendarChip key={place.code} place={place} />
                ))}
              </ul>
            </div>
          </li>
        ) : null}
      </ol>
      <MonthPills />
    </div>
  );
}

// 5. Boarding passes: the month to go on each ticket's stub
function Ticket({ place }) {
  const best = place.rating === 'best';
  const months = bestOf(place);
  return (
    <li className='relative grid grid-cols-[4.5rem_minmax(0,1fr)_auto] items-center overflow-hidden rounded-xl border border-atlas-gold-muted bg-linear-to-br from-atlas-raised to-atlas-deep'>
      <span
        className={`grid h-full content-center justify-items-center gap-0.5 border-r-2 border-dashed border-atlas-gold-muted py-3 ${
          best ? 'bg-linear-to-b from-(--atlas-red-top) via-(--atlas-red) to-(--atlas-red-deep) text-atlas-cream' : 'text-atlas-gold'
        }`}
      >
        <span className='text-2xs font-bold uppercase tracking-xl'>{place.now ? 'Now' : 'Go in'}</span>
        <span className='font-travel text-2xl uppercase leading-none'>{MONTH_SHORT[place.month]}</span>
        <span className='grid grid-flow-col items-center gap-1 text-2xs font-semibold uppercase tracking-wide'>
          {best ? <FaStar aria-hidden='true' className='text-(--atlas-gold-bright)' /> : null}
          {best ? 'Best' : 'Good'}
        </span>
      </span>
      <span className='grid min-w-0 gap-0.5 px-4 py-3'>
        <NameButton code={place.code} className='justify-self-start truncate text-left font-atlas text-lg leading-tight text-atlas-title hover:text-atlas-gold-bright' />
        {months ? <span className='text-xs text-atlas-muted'>Best: {months}</span> : null}
      </span>
      <Link
        to={countryPagePath(place.guide.slug)}
        aria-label={`Read the guide to ${countryName(place.code)}`}
        className='mr-4 grid grid-flow-col items-center gap-1 text-xs font-semibold text-atlas-gold underline underline-offset-2 hover:text-atlas-gold-bright'
      >
        Guide
        <FiArrowRight aria-hidden='true' />
      </Link>
      <span aria-hidden='true' className='stub-ticket-notch absolute left-[calc(4.5rem-1px-0.625rem)] top-[-0.625rem] z-[2] size-5 rounded-full' />
      <span aria-hidden='true' className='stub-ticket-notch absolute bottom-[-0.625rem] left-[calc(4.5rem-1px-0.625rem)] z-[2] size-5 rounded-full' />
    </li>
  );
}

function TicketsDesign({ plan }) {
  const tickets = [...plan.now.map((place) => ({ ...place, month: MONTH, now: true })), ...laterPlaces(plan)];
  const rest = [...plan.never, ...noGuidePlaces(plan)];
  return (
    <div className='grid gap-5'>
      <ul className='grid gap-3'>
        {tickets.map((place) => (
          <Ticket key={place.code} place={place} />
        ))}
      </ul>
      {rest.length ? (
        <p className='text-sm text-atlas-muted'>
          No guide yet:{' '}
          {rest.map((place, i) => (
            <React.Fragment key={place.code}>
              {i ? ', ' : ''}
              <NameButton code={place.code} className='font-semibold text-atlas-cream underline underline-offset-2 hover:text-atlas-gold-bright' />
            </React.Fragment>
          ))}
          .
        </p>
      ) : null}
      <MonthPills />
    </div>
  );
}

// 6. Top pick, then the rest
function PickRow({ place, text, words }) {
  return (
    <li className='grid grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-3 py-2'>
      <NameButton code={place.code} className='justify-self-start truncate text-left font-semibold text-atlas-cream underline decoration-atlas-gold-muted underline-offset-2 hover:text-atlas-gold-bright' />
      <span className={`rounded-full border px-2.5 py-0.5 text-2xs font-bold uppercase tracking-wide ${MONTH_TONES[place.rating]}`}>
        <span aria-hidden='true'>{text}</span>
        <span className='sr-only'>{words}</span>
      </span>
      <GuideStamp place={place} small />
    </li>
  );
}

function PickDesign({ plan, uid, narrow }) {
  const [top, ...alsoNow] = plan.now;
  const later = laterPlaces(plan);
  const rest = [...plan.never, ...noGuidePlaces(plan)];
  return (
    <div className='grid gap-5'>
      {top ? (
        <article className='grid gap-3 rounded-xl border border-atlas-gold-muted bg-atlas-paper p-4 text-atlas-deep shadow-md' aria-labelledby={`${uid}-top`}>
          <p className='text-2xs font-bold uppercase tracking-xl text-(--atlas-red)'>Top pick for {MONTH_NAMES[MONTH]}</p>
          <h5 id={`${uid}-top`} className='font-atlas text-2xl leading-tight'>
            {countryName(top.code)}
          </h5>
          <p className='text-sm'>
            {top.rating === 'best' ? 'Now is the best time to go.' : 'Now is a good time to go.'} Best: {bestOf(top)}.
          </p>
          <MiniStrip months={top.guide.months} />
          {/* Side by side, or one under the other on a phone, where side by side squeezed them to three lines */}
          <div className={`grid gap-2 pt-1 ${narrow ? '' : 'grid-cols-2'}`}>
            <MapActionButton quiet>
              <FaMapMarkedAlt aria-hidden='true' className='self-center' />
              <span>Show on map</span>
            </MapActionButton>
            <Link to={countryPagePath(top.guide.slug)} className={mapActionClass({ quiet: true })}>
              <FaBookOpen aria-hidden='true' className='self-center' />
              <span>Read the guide</span>
            </Link>
          </div>
        </article>
      ) : null}
      {alsoNow.length ? (
        <section className='grid gap-1' aria-labelledby={`${uid}-also`}>
          <Heading id={`${uid}-also`}>Also good now</Heading>
          <ul className='grid divide-y divide-dashed divide-atlas-gold-muted/50'>
            {alsoNow.map((place) => (
              <PickRow key={place.code} place={place} text={place.rating === 'best' ? 'Best now' : 'Now'} words={`${RATING_WORDS[place.rating]} now`} />
            ))}
          </ul>
        </section>
      ) : null}
      {later.length ? (
        <section className='grid gap-1' aria-labelledby={`${uid}-later`}>
          <Heading id={`${uid}-later`}>Later on</Heading>
          <ul className='grid divide-y divide-dashed divide-atlas-gold-muted/50'>
            {later.map((place) => (
              <PickRow key={place.code} place={place} text={MONTH_SHORT[place.month]} words={`${RATING_WORDS[place.rating]} in ${MONTH_NAMES[place.month]}`} />
            ))}
          </ul>
        </section>
      ) : null}
      {rest.length ? (
        <p className='text-sm text-atlas-muted'>
          Our guides to{' '}
          {rest.map((place, i) => (
            <React.Fragment key={place.code}>
              {i ? ', ' : ''}
              <NameButton code={place.code} className='font-semibold text-atlas-cream underline underline-offset-2 hover:text-atlas-gold-bright' />
            </React.Fragment>
          ))}{' '}
          are still being written.
        </p>
      ) : null}
      <MonthPills />
    </div>
  );
}

const DESIGNS = { now: NowDesign, strips: StripsDesign, board: BoardDesign, calendar: CalendarDesign, tickets: TicketsDesign, pick: PickDesign };

/**
 * The map's "Where to go next" panel drawn on the design lab's page (22 Dec 2026, the user's wish:
 * "can you copy this panel into the dev page and do some redesigns for me";
 * utils/designLab/whereNextOptions.js): `design` one of WHERE_NEXT_DESIGNS' ids, with the sample's
 * want-to-go countries and the real country guides, in December; `narrow` a phone's width. The
 * names and buttons do nothing here; the guide and month links open their pages.
 */
function WhereNextSample({ design, narrow = false }) {
  const uid = useId();
  const plan = usePlan();
  const Design = DESIGNS[design] ?? NowDesign;
  return (
    <Frame design={design} narrow={narrow}>
      <TopRow />
      {plan ? (
        <Design plan={plan} uid={uid} narrow={narrow} />
      ) : (
        <p className='text-sm' role='status'>
          Reading the country guides…
        </p>
      )}
    </Frame>
  );
}

export default WhereNextSample;
