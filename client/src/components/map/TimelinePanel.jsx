import React, { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaHistory, FaMapMarkerAlt, FaRoute } from 'react-icons/fa';
// Constants
import { tripPath } from '@/utils/constants/routes';
// Hooks
import useMomentPage from '@/hooks/useMomentPage';
// Components
import MapPanel from './MapPanel';
import MapActionButton from './MapActionButton';
import PanelEmptyState from './PanelEmptyState';
import MomentStamp from '@/components/moments/MomentStamp';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import LoadingSpinner from '@/components/utils/LoadingSpinner';
// Utils
import { MOMENT_KIND_LABELS } from '@/utils/moments/momentKinds';
import { formatMomentDate } from '@/utils/moments/momentDates';
import { countryName } from '@/utils/map/countries';
import { TRIP_STATUS_LABELS } from '@/utils/trips/tripStatus';
import { tripDatesOf } from '@/utils/trips/tripDates';
import { TIMELINE_MOMENTS } from '@/utils/moments/timelineMoments';
import { FOR_THE_VISIT } from '@/utils/data/panelCache';

// Each row filled as the tips' box is (paper-aged; 17 Dec 2026, the user's wish), so a row that
// opens something shows it by its edge alone: a fill on hover would lighten the raised navy away
const ROW = 'paper-aged grid w-full grid-cols-reg items-start gap-3 border-2 border-dashed border-poster-brown/60 p-2 text-left';
const ROW_LINK = `${ROW} transition hover:border-solid hover:border-poster-brown`;
const UNDATED = 'Undated';

// A trip's mark in the list: the toolbar's route stamp
function TripStamp() {
  return (
    <span aria-hidden='true' className='grid h-10 w-10 rotate-3 place-items-center rounded-full border-4 border-double border-colour7 bg-poster-paper text-lg text-colour7 shadow-paper'>
      <FaRoute />
    </span>
  );
}

// The year an item belongs under, or Undated
const yearOf = (date) => (date ? date.slice(0, 4) : UNDATED);

// Date order, oldest first, undated last; a trip before the moments of its first day
function byDate(a, b) {
  if (!a.date !== !b.date) return a.date ? -1 : 1;
  if (a.date && a.date !== b.date) return a.date < b.date ? -1 : 1;
  if (a.type !== b.type) return a.type === 'trip' ? -1 : 1;
  return a.key < b.key ? -1 : 1;
}

/**
 * The map's story: its moments and trips together in date order, under each year, for
 * everyone or one traveller (`travellers`). The moments (`momentSource`: the map, or a share
 * link) come every page at once, up to 600 (utils/moments/timelineMoments.js), loaded behind
 * the map's loading screen and kept for the visit; should they not be in yet, the timeline's
 * own loading page fills the panel, never the trips alone (17 Dec 2026, the user's wish: it
 * opened with the trips, then the moments slotted in between them). Beyond 600, "Show more of
 * the story", and only the trips up to the last moment loaded are shown, so nothing comes in
 * out of order. A moment
 * opens its country (`onShowCountry`); a trip its page, when the viewer can open it (not
 * through a share link, nor a group trip they aren't on). Group trips from other maps
 * aren't anyone's here, so a traveller's story leaves them out. With nothing on it yet, a
 * passport page waiting for its first stamp (PanelEmptyState) says what goes here, and an
 * editor (`canEdit`) gets the way to each (`onOpenTool`: the country list, the trips).
 */
function TimelinePanel({ momentSource, trips = [], travellers = [], shareCode = null, canEdit = false, onOpenTool, onShowCountry, onClose }) {
  const [travellerId, setTravellerId] = useState('');
  const list = useMomentPage({ ...momentSource, ...TIMELINE_MOMENTS, showFor: FOR_THE_VISIT });
  const { moments, nextCursor, loading, error } = list;
  // The first load still on its way (a kept list shows at once, refreshed quietly): nothing but
  // the loading page until it's in
  const opening = loading && !moments.length;

  const groups = useMemo(() => {
    const last = moments[moments.length - 1];
    // With more moments to come, trips wait until the moments around them are in
    const cutoff = nextCursor ? last?.happenedOn || UNDATED : null;
    const tripShows = (date) => !cutoff || (cutoff === UNDATED ? Boolean(date) : Boolean(date) && date <= cutoff);
    const items = [
      ...moments
        .filter((m) => !travellerId || m.travellerIds.includes(travellerId))
        .map((m) => ({ type: 'moment', key: `m-${m.id}`, date: m.happenedOn, moment: m })),
      ...trips
        .filter((t) => !travellerId || (!t.linked && t.travellerIds?.includes(travellerId)))
        .map((t) => ({ type: 'trip', key: `t-${t.id}`, date: t.startDate || t.endDate || null, trip: t }))
        .filter((item) => tripShows(item.date)),
    ].sort(byDate);
    const byYear = [];
    for (const item of items) {
      const year = yearOf(item.date);
      if (byYear[byYear.length - 1]?.year !== year) byYear.push({ year, items: [] });
      byYear[byYear.length - 1].items.push(item);
    }
    return byYear;
  }, [moments, nextCursor, trips, travellerId]);

  const renderMoment = (m) => (
    <button type='button' className={ROW_LINK} onClick={() => onShowCountry(m.countryCode)}>
      <MomentStamp kind={m.kind} />
      <span className='grid min-w-0 gap-0.5'>
        <span className='break-words font-travel text-base uppercase leading-tight tracking-wide'>{m.title}</span>
        <span className='text-xs opacity-80'>
          {[MOMENT_KIND_LABELS[m.kind], formatMomentDate(m), countryName(m.countryCode)].filter(Boolean).join(' · ')}
        </span>
        {m.hidden ? <span className='text-xs font-medium text-poster-red-deep'>Hidden from viewers</span> : null}
      </span>
    </button>
  );

  const renderTrip = (t) => {
    const body = (
      <>
        <TripStamp />
        <span className='grid min-w-0 gap-0.5'>
          <span className='break-words font-travel text-base uppercase leading-tight tracking-wide'>{t.title}</span>
          <span className='text-xs opacity-80'>
            {[t.linked ? `Group trip from ${t.organiserMapName}` : 'Trip', tripDatesOf(t), TRIP_STATUS_LABELS[t.status]]
              .filter(Boolean)
              .join(' · ')}
          </span>
        </span>
      </>
    );
    return t.canOpen !== false && !shareCode ? (
      <Link to={tripPath(t.id)} className={ROW_LINK}>
        {body}
      </Link>
    ) : (
      <div className={ROW}>{body}</div>
    );
  };

  // Nothing at all yet (not just nothing for one traveller): the empty page fills the panel
  const empty = !groups.length && !loading && !error && !travellerId;

  if (opening) {
    return (
      <MapPanel title='Timeline' onClose={onClose} fill>
        <PanelEmptyState busy icon={<FaHistory />} title='Opening the timeline…' />
      </MapPanel>
    );
  }

  return (
    <MapPanel title='Timeline' onClose={onClose} fill={empty}>
      <div className={`grid gap-4 ${empty ? (travellers.length > 1 ? 'grid-rows-[auto_minmax(0,1fr)]' : 'grid-rows-[minmax(0,1fr)]') : 'content-start'}`}>
      {travellers.length > 1 ? (
        <FormField id='timeline-traveller' label='Whose story'>
          <PlainOptionSelect
            value={travellerId}
            onChange={(e) => setTravellerId(e.target.value)}
            options={[{ value: '', label: 'Everyone' }, ...travellers.map((t) => ({ value: t.id, label: t.name }))]}
          />
        </FormField>
      ) : null}

      {error ? (
        <p role='alert' className='text-sm text-status-critical'>
          {error}
        </p>
      ) : null}

      {groups.length ? (
        <div className='grid gap-4'>
          {groups.map((group) => (
            <section key={group.year} className='grid gap-2' aria-labelledby={`timeline-${group.year}`}>
              <h3 id={`timeline-${group.year}`} className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
                {group.year}
              </h3>
              <ol className='grid gap-2'>
                {group.items.map((item) => (
                  <li key={item.key}>{item.type === 'moment' ? renderMoment(item.moment) : renderTrip(item.trip)}</li>
                ))}
              </ol>
            </section>
          ))}
        </div>
      ) : empty ? (
        <PanelEmptyState
          icon={<FaHistory />}
          title={canEdit ? 'Your story starts here' : 'Nothing here yet'}
          text={
            canEdit
              ? 'Your moments and trips line up here by date, year by year: the day you got engaged in Paris, the summer you moved abroad, every trip you take.'
              : 'When moments and trips are added to this map, they line up here by date, year by year.'
          }
          steps={
            canEdit
              ? [
                  { icon: <FaMapMarkerAlt />, text: 'Open a country on the map and add a moment.' },
                  { icon: <FaRoute />, text: 'Plan a trip, or add one you’ve been on, in Trips.' },
                ]
              : []
          }
        >
          {canEdit && onOpenTool ? (
            <>
              <MapActionButton onClick={() => onOpenTool('countries')}>Choose a country</MapActionButton>
              <MapActionButton quiet onClick={() => onOpenTool('trips')}>
                Go to Trips
              </MapActionButton>
            </>
          ) : null}
        </PanelEmptyState>
      ) : !loading && !error ? (
        <p className='text-sm opacity-80'>Nothing for them yet.</p>
      ) : null}

      {loading ? (
        <div className='grid place-items-center py-2' role='status'>
          <LoadingSpinner />
          <span className='sr-only'>Loading more of the story…</span>
        </div>
      ) : null}
      {nextCursor && !loading ? (
        <button type='button' onClick={list.loadMore} className='justify-self-start text-sm font-medium underline underline-offset-2'>
          Show more of the story
        </button>
      ) : null}
      </div>
    </MapPanel>
  );
}

export default TimelinePanel;
