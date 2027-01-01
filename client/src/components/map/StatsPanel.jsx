import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
// Icons
import {
  FaBalanceScale,
  FaCalendarAlt,
  FaCamera,
  FaGlobeAmericas,
  FaHourglassHalf,
  FaLandmark,
  FaMapMarkerAlt,
  FaMedal,
  FaMountain,
  FaPassport,
  FaPlane,
  FaPrint,
  FaQuestionCircle,
  FaRegCalendarAlt,
  FaRegMap,
  FaShareAlt,
  FaStar,
  FaSuitcase,
  FaSuitcaseRolling,
  FaVideo,
} from 'react-icons/fa';
import { FiGlobe } from 'react-icons/fi';
// Components
import MapPanel from './MapPanel';
import MapActionButton from './MapActionButton';
import WorldCoverageStamp from './stats/WorldCoverageStamp';
import StatsRow from './stats/StatsRow';
import StatsRule from './stats/StatsRule';
import StatsDistance from './stats/StatsDistance';
import StatsTimeAway from './StatsTimeAway';
import CollectorCounts from './CollectorCounts';
import UnplacedPhotosButton from './UnplacedPhotosButton';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
import useDistanceUnit from '@/hooks/useDistanceUnit';
// Utils
import { CONTINENT_TOTAL, SPECIAL_PLACE_TOTAL } from '@/utils/map/specialPlaces';
import { REGION_CODES } from '@/utils/map/regionPlaces';
import { countryName } from '@/utils/map/countries';
import { aboutDistance, aboutDistanceWords, dayWords, withThe, worldShare } from '@/utils/map/travelStatWords';
import { distanceSentence } from '@/utils/map/distanceComparisons';
import { lifeShareWords } from '@/utils/map/birthDates';
import { mapActionClass } from '@/utils/map/mapActionClass';
import { plural } from '@/utils/functions/plural';

// Travel statistics, counted by the server from what this viewer may see. Countries
// leave out the special places (Antarctica and the poles), which have their own count;
// continents count them (Antarctica is the seventh). Regions (Bali, Tasmania) have their own
// count too, and open no continent (their country does). The photos with no country
// (counted, but on no country) are a button away, and so are the badges and goals (on a
// phone, the toolbar leaves their stamp out: MapToolbar). `passportHref` links to the map's
// passport (its own address, or through the share link).
// `onShareCard` makes a picture of the map to share (ShareCardDialog), `onPoster` the map as a
// printed poster (MapPosterDialog, 22 Nov 2026), `onMakeVideo` a video for TikTok, Reels and
// Shorts (VideoMakerDialog, 10 Dec 2026, job 8); `compareHref` the compare page with this
// map first (22 Nov 2026); `vsHref` Vs mode, you and friends compared with medals (26 Nov
// 2026); `onYearRecap` opens
// "Your year in travel" (YearRecapDialog). `collected` (the map's landmark marks: stamped and
// ticked Sets) counts the collection (docs/API.md "Collecting"): the landmarks been to, and
// the World Heritage Sites among them, out of all there are. Then how far they've gone
// (docs/API.md "Stats"; 21 Nov 2026): the share of the world's countries, the days away and
// the distance on completed trips (home, the stops, home again), and the place furthest from
// the map's home (Settings, "This map"). Time away in more detail (23 Nov 2026, the user's
// wish): the longest trip, the days away each year and in each country (StatsTimeAway), and
// each traveller's days beside their countries. Collector's counts (24 Nov 2026): the UN's 193
// member states been to, from the map's `visits`, with the ones to go, each opening its ticket
// (`onOpenCountry`). Distances are in the map's unit (useDistanceUnit: kilometres, or miles for
// an American map or by choice; 24 Nov 2026, the user's wish), the other under it, and a line
// says what the distance travelled is like ("27,300 km is nearly as far as the Pan-American
// Highway": utils/map/distanceComparisons.js). The figures are laid out as the user drew them for
// phones (18 Dec 2026), wide screens the same in Settings' width (`roomy`): the world's share as
// a passport postmark (stats/WorldCoverageStamp), then rows of three with an icon each
// (stats/StatsRow, StatCell) under gold lines with a star (stats/StatsRule), and the distance
// travelled in the middle at the foot (stats/StatsDistance). The buttons under them are as
// they were.
// The buttons two across under the share button (19 Dec 2026, the user's wishes): each icon fixed
// at its left (a size smaller on a phone, as every map panel's button)
const GRID_BUTTON = { quiet: true, iconStart: true };

// `whose` (utils/map/mapOwnerWords.js): a viewer's share button names the owner, "Share a picture of
// Riley’s map" (2 Jan 2027, the browser test run's finding 38); null, "of my map".
function StatsPanel({ stats, travellers = [], visits = [], onOpenCountry = null, capitalKeys = null, onOpenCapitals = null, unplacedCount = 0, unplacedMore = false, onShowUnplaced, onShowBadges, onShareCard, onPoster, onMakeVideo, onGuessGame, onFlightLog, compareHref, vsHref, onYearRecap, collected = null, passportHref, whose = null, onClose }) {
  const byTraveller = stats?.byTraveller || [];
  const unit = useDistanceUnit();
  const distance = aboutDistance(stats?.distanceKm, unit);
  const distanceLike = stats?.distanceKm ? distanceSentence(stats.distanceKm, unit) : null;
  const { landmarks } = useLandmarks(null, { enabled: Boolean(collected) });
  const collection = useMemo(() => {
    if (!collected || !landmarks.length) return null;
    const been = (l) => collected.stamped.has(l.id) || collected.ticked.has(l.id);
    const heritage = landmarks.filter((l) => l.isUnesco);
    return {
      landmarks: landmarks.filter(been).length,
      landmarksTotal: landmarks.length,
      heritage: heritage.filter(been).length,
      heritageTotal: heritage.length,
    };
  }, [collected, landmarks]);
  // The figures under the postmark, three to a row in the order the user drew them (18 Dec
  // 2026), then the longest trip and the furthest place once a trip is completed
  const rows = stats
    ? inRows(
        [
          { key: 'countries', icon: FiGlobe, label: 'Countries', value: stats.countries },
          { key: 'continents', icon: FaGlobeAmericas, label: 'Continents', value: stats.continents, outOf: CONTINENT_TOTAL },
          { key: 'regions', icon: FaRegMap, label: 'Regions', value: stats.regions ?? 0, outOf: REGION_CODES.length },
          { key: 'special', icon: FaStar, label: 'Special places', value: stats.specialPlaces, outOf: SPECIAL_PLACE_TOTAL },
          { key: 'photos', icon: FaCamera, label: 'Photos', value: stats.photos },
          // The landmarks been to out of all there are once they're loaded, else the server's count
          collection
            ? { key: 'landmarks', icon: FaMountain, label: 'Landmarks', value: collection.landmarks, outOf: collection.landmarksTotal.toLocaleString('en-GB') }
            : { key: 'landmarks', icon: FaMountain, label: 'Landmarks', value: stats.landmarks },
          collection
            ? { key: 'heritage', icon: FaLandmark, label: 'Heritage sites', value: collection.heritage, outOf: collection.heritageTotal.toLocaleString('en-GB') }
            : null,
          { key: 'trips', icon: FaSuitcaseRolling, label: 'Trips', value: stats.trips },
          { key: 'days', icon: FaRegCalendarAlt, label: 'Days away', value: (stats.daysAway ?? 0).toLocaleString('en-GB'), note: '(completed trips)' },
          stats.longestTrip
            ? { key: 'longest', icon: FaHourglassHalf, label: 'Longest trip', value: dayWords(stats.longestTrip.days), note: stats.longestTrip.title }
            : null,
          stats.furthest
            ? {
                key: 'furthest',
                icon: FaMapMarkerAlt,
                label: 'Furthest from home',
                value: countryName(stats.furthest.countryCode),
                note: `About ${aboutDistanceWords(stats.furthest.km, unit)} from ${withThe(countryName(stats.homeCountryCode))}`,
              }
            : null,
        ].filter(Boolean),
      )
    : [];
  // Any of the buttons under the share button (none through a share link)
  const hasMoreActions = Boolean(
    onPoster || onMakeVideo || onFlightLog || onGuessGame || onYearRecap || (onShowUnplaced && unplacedCount) || onShowBadges || compareHref || vsHref || passportHref,
  );
  return (
    <MapPanel title='Travel statistics' onClose={onClose} roomy>
      {stats ? (
        <>
          {/* The figures as the user drew them (18 Dec 2026): the world's share as a postmark,
              then rows of three under gold lines, the distance travelled in the middle at the foot */}
          <div data-stat-tiles className='grid'>
            {stats.countriesInWorld ? (
              <WorldCoverageStamp share={worldShare(stats.countries, stats.countriesInWorld)} countries={stats.countries} countriesInWorld={stats.countriesInWorld} />
            ) : null}
            {/* Each row kept by its place, so the rows aren't made afresh when the World Heritage
                Sites arrive (once the landmarks are known) and the figures after them move along */}
            {rows.map((cells, i) => (
              <React.Fragment key={i}>
                {i > 0 ? <StatsRule /> : null}
                <StatsRow cells={cells} />
              </React.Fragment>
            ))}
            <StatsRule />
            <StatsDistance
              value={distance.value}
              unit={distance.unit}
              // In the unit Settings chooses alone, never the other too (15 Dec 2026, the user's wish)
              note={stats.distanceKm ? null : '(home and back)'}
            />
          </div>
          {/* What the distance is like: round the world, to the Moon (24 Nov 2026, the user's wish) */}
          {distanceLike ? (
            <p className='text-center text-sm text-colour9' data-distance-comparison>
              {distanceLike}
            </p>
          ) : null}
          {onShareCard ? (
            <MapActionButton onClick={onShareCard}>
              <FaShareAlt aria-hidden='true' />
              <span>{whose ? `Share a picture of ${whose}’s map` : whose === '' ? 'Share a picture of this map' : 'Share a picture of my map'}</span>
            </MapActionButton>
          ) : null}
          {/* The rest two across, the share button above them on its own (15 Dec 2026, the user's
              wish); the gap between the two columns half the rows' (19 Dec 2026, the user's wish) */}
          {hasMoreActions ? (
            <div data-stats-actions className='grid grid-cols-2 gap-x-1.5 gap-y-3'>
              {onPoster ? (
                <MapActionButton {...GRID_BUTTON} onClick={onPoster}>
                  <FaPrint aria-hidden='true' />
                  <span>Map Poster</span>
                </MapActionButton>
              ) : null}
              {/* Videos for TikTok, Reels and Shorts (10 Dec 2026, job 8) */}
              {onMakeVideo ? (
                <MapActionButton {...GRID_BUTTON} onClick={onMakeVideo}>
                  <FaVideo aria-hidden='true' />
                  <span>Make a video</span>
                </MapActionButton>
              ) : null}
              {/* The flight log (23 Nov 2026): flights, airports and distance, from boarding passes */}
              {onFlightLog ? (
                <MapActionButton {...GRID_BUTTON} onClick={onFlightLog}>
                  <FaPlane aria-hidden='true' />
                  <span>Flight log</span>
                </MapActionButton>
              ) : null}
              {/* "Guess where I was" (23 Nov 2026): a game of the map's photos for friends */}
              {onGuessGame ? (
                <MapActionButton {...GRID_BUTTON} onClick={onGuessGame}>
                  <FaQuestionCircle aria-hidden='true' />
                  <span>Travel Game</span>
                </MapActionButton>
              ) : null}
              {onYearRecap ? (
                <MapActionButton {...GRID_BUTTON} onClick={onYearRecap}>
                  <FaCalendarAlt aria-hidden='true' />
                  <span>Year of Travel</span>
                </MapActionButton>
              ) : null}
              {onShowUnplaced ? <UnplacedPhotosButton count={unplacedCount} more={unplacedMore} onOpen={onShowUnplaced} stretch iconStart /> : null}
              {onShowBadges ? (
                <MapActionButton {...GRID_BUTTON} onClick={onShowBadges}>
                  <FaSuitcase aria-hidden='true' />
                  <span>Badges &amp; Goals</span>
                </MapActionButton>
              ) : null}
              {compareHref ? (
                <Link to={compareHref} className={mapActionClass(GRID_BUTTON)}>
                  <FaBalanceScale aria-hidden='true' />
                  <span>Compare map</span>
                </Link>
              ) : null}
              {/* Vs mode (26 Nov 2026, the user's wish): you and up to seven friends, with medals */}
              {vsHref ? (
                <Link to={vsHref} className={mapActionClass(GRID_BUTTON)}>
                  <FaMedal aria-hidden='true' />
                  <span>VS mode</span>
                </Link>
              ) : null}
              {passportHref ? (
                <Link to={passportHref} className={mapActionClass(GRID_BUTTON)}>
                  <FaPassport aria-hidden='true' />
                  <span>Passport</span>
                </Link>
              ) : null}
            </div>
          ) : null}
          {/* The UN's 193, beside the map's own count (24 Nov 2026): a counter, the map unchanged */}
          <CollectorCounts
            count={stats.unCountries ?? null}
            visits={visits}
            onOpenCountry={onOpenCountry}
            // The capital cities ticked, and their checklist (job 19, 10 Dec 2026)
            capitalKeys={capitalKeys}
            onOpenCapitals={onOpenCapitals}
          />
          <StatsTimeAway daysByYear={stats.daysByYear} daysByPlace={stats.daysByPlace} />
          {travellers.length > 1 && byTraveller.length ? (
            <section className='grid gap-3 pt-3' aria-labelledby='stats-by-traveller'>
              <h3 id='stats-by-traveller' className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
                Each traveller, from completed trips
              </h3>
              <ul className='grid divide-y divide-dashed divide-poster-brown/40 text-sm'>
                {byTraveller.map((row) => (
                  <li key={row.travellerId} data-traveller-stats className='grid grid-cols-rev gap-2 py-2.5'>
                    <span>{row.name}</span>
                    <span className='font-semibold'>
                      {[
                        plural(row.countries, 'country', 'countries'),
                        dayWords(row.daysAway ?? 0),
                        // The share of their life (editors, with a date of birth; 23 Nov 2026)
                        row.daysAway ? lifeShareWords(row.lifeAwayShare) : null,
                      ]
                        .filter(Boolean)
                        .join(' · ')}
                    </span>
                  </li>
                ))}
              </ul>
            </section>
          ) : null}
        </>
      ) : (
        <p className='text-sm'>No statistics yet.</p>
      )}
    </MapPanel>
  );
}

// The figures three to a row, the last row with what's left
function inRows(cells) {
  const rows = [];
  for (let i = 0; i < cells.length; i += 3) rows.push(cells.slice(i, i + 3));
  return rows;
}

export default StatsPanel;
