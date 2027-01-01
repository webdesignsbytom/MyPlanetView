import React, { useEffect, useMemo, useRef, useState } from 'react';
// Icons
import { FaBookOpen, FaCamera, FaLandmark, FaMapMarkedAlt, FaPen, FaPlay, FaSuitcaseRolling } from 'react-icons/fa';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
import useLandmarks from '@/hooks/useLandmarks';
import usePhotoGroups from '@/hooks/usePhotoGroups';
import useMomentPage from '@/hooks/useMomentPage';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import useSplitUk from '@/hooks/useSplitUk';
import usePlannedTripPlace from '@/hooks/usePlannedTripPlace';
import useMediaQuery from '@/hooks/useMediaQuery';
import useOwnCountryNames from '@/hooks/useOwnCountryNames';
import { NOT_PHONE_QUERY, UPRIGHT_PHONE_QUERY } from '@/utils/layout/phone';
// Components
import CountryTicket from './CountryTicket';
import CountryTicketStub from './CountryTicketStub';
import CountryTicketPoster from './CountryTicketPoster';
import CountryTicketStatus from './CountryTicketStatus';
import CountryNotes from './CountryNotes';
import MapActionButton from './MapActionButton';
import MapIconButton from './MapIconButton';
import TicketFoldHeading from './TicketFoldHeading';
import VisitStatusSelect from './VisitStatusSelect';
import FirstVisitDateField from './FirstVisitDateField';
import CountryLandmarks from './CountryLandmarks';
import CountryCapitals from '@/components/capitals/CountryCapitals';
import { capitalsIn } from '@/utils/map/capitalRules';
import OneShotsHere from '@/components/oneShots/OneShotsHere';
import { ExpeditionStampIcon, PlaceBadgeIcon } from './StarBadge';
import VerifyFirstNote from './VerifyFirstNote';
import UkNationsPrompt from './UkNationsPrompt';
import CountryPlannedTrips from './CountryPlannedTrips';
import MomentList from '@/components/moments/MomentList';
import PhotoGrid from '@/components/photos/PhotoGrid';
import CountryTripPhotos from '@/components/photos/CountryTripPhotos';
import PressedChoices from '@/components/photos/PressedChoices';
import PrintDownload from '@/components/photos/PrintDownload';
import ShareShow from '@/components/shows/ShareShow';
import SendPostcard from '@/components/postcards/SendPostcard';
import TravelDesk from '@/components/offers/TravelDesk';
import FormField from '@/components/ui/FormField';
// Utils
import { CONTINENT_LABELS, COUNTRY_BY_CODE } from '@/utils/map/countries';
import { shownName } from '@/utils/map/countryLocalNames';
import { VISIT_STATUS_LABELS, countsAsVisited } from '@/utils/map/visitStatus';
import { formatDay } from '@/utils/functions/dates';
import { isMagneticPole, isSpecialPlace } from '@/utils/map/specialPlaces';
import { countryPhotoFilters } from '@/utils/map/preloadCountryLists';
import { FOR_THE_VISIT } from '@/utils/data/panelCache';
import { countryTripFolders, folderFilters } from '@/utils/photos/photoFolders';
import { regionParent } from '@/utils/map/regionPlaces';
import { countryMapCodeFor, countryMapInfo } from '@/utils/map/countryMapGeo';
import { getSubdivisions } from '@/api/travelApi';
import { NOTES_MAX } from '@/utils/map/visitNotes';
import { closedForVisit, rememberFold } from '@/utils/layout/foldForVisit';
import { holdScrollOnOpen } from '@/utils/layout/holdScrollWhileOpen';
import { STAMP_INK, STAMP_PILL } from '@/utils/layout/stampLook';
import { countryOf } from '@/utils/map/ukNations';
import { tripPath } from '@/utils/constants/routes';
import { countryPagePath } from '@/utils/countries/countryPages';

// A status's weight, to raise a nation to the UK's mark and never lower it
const STATUS_RANK = { WANT_TO_GO: 1, VISITED: 2, LIVED: 3 };

const NO_TRIPS = [];
// How many round buttons fit beside "Play slideshow" on a phone 360px wide (each 2.5rem)
const PHONE_ROUND_BESIDE_PLAY = 3;
// A thin gold line between two parts of the ticket, as under its name (the atlas look's rule)
const TICKET_RULE = <span aria-hidden='true' className='atlas-rule h-px' data-ticket-rule='' />;

// "Open country" in the close stamp's look, its neighbour in the header (utils/layout/stampLook.js;
// 8 Dec 2026, the user's wish), as tall as the stamp: 28px on phones and tablets and 40px from
// lg; on phones the icon alone, a circle
const OPEN_COUNTRY_CLASS = `${STAMP_PILL} ${STAMP_INK} h-7 border-[3px] px-2.5 text-xs lg:h-10 lg:border-4 lg:px-3.5 lg:text-sm phone:aspect-square phone:px-0 phone:text-sm`;

// The Moments and Album sections folded away by the arrow on their headings (23 Nov and 15 Dec
// 2026, the user's wishes): every ticket opens them the same way for the rest of the visit
// (utils/layout/foldForVisit.js)
const MOMENTS_CLOSED_KEY = 'mpv:momentsClosed';
const ALBUM_CLOSED_KEY = 'mpv:albumClosed';

// One country on this map, as a boarding pass (CountryTicket): its poster always on the
// stub to the left (CountryTicketStub), then a row of buttons (the slideshow, adding photos,
// planning a trip, the note's pen), its note, its status, when
// you first went, its moments, your photos from there and its landmarks. An editor's "Been there?" and
// "First went" sit in the stub under the poster from md up (17 Nov 2026, the user's wish);
// on phones the stub is too narrow, so they head the ticket's content. A phone held upright has no
// stub at all (19 Dec 2026, the user's design): the poster, status and first visit are in the
// header, the guide among the round buttons. A special place (Antarctica or a
// pole) says so with a stamp, and a magnetic pole that it moves. The map page centres it
// on wide screens.
// Moments: `mapId` (editors add them; `trips` are the map's own, `travellers` its people,
// `onAddTraveller` adds a baby born here) and `onMomentsChanged` after a change (the
// map's marks count them). `canEditTicks`: the map's owner, who alone changes a bucket list tick. `uploader` (the map page's upload settings, for editors who may
// add photos; null for none) gives a moment's form its "Upload new photos" box. `onPlay(code)` plays the country's photos as a slideshow.
// Travel offers (docs/API.md, "Travel offers"): a card every `adEvery` photos (the map's
// `ads.every`; null for none), and the Travel Desk for this country, on every plan.
// `nextTrip` is the map's soonest planned trip (its list summary): where it goes is worked
// out only when a card or the desk needs it (fetched unless `canFetchTrips` is false, as
// through a share link). `mapKey` names the map in each card slot's seed; `mapId` (above) is also
// where our own cards for a part of the map go (utils/plans/houseCards.js).
// "Print or download" (docs/API.md, "Downloads"): the country's photos as a zip, for the
// map's editors (verified or not), never through a share link.
// "Send a postcard" (docs/API.md "Postcards"; 26 Nov 2026): a card from this place by a link of
// its own, never part of the map, for the map's editors with a verified email.
// A region (Bali, Tasmania: regionPlaces.js) has its own ticket, with its poster, status, first
// visit, note and the landmarks inside it; its photos and moments are its country's, which
// `onOpenPlace(code)` opens from here (18 Nov 2026, the user's wish).
// Planned trips (22 Nov 2026, the user's wish): `plannedTrips` are the trips planned to it
// (utils/trips/plannedTrips.js; none through a share link), and an editor's "Plan a trip"
// (`onPlanTrip(code)`) starts one with it as the first stop.
// `onVisitMarked(code, before, status, firstVisitedOn)`: the ticket's own status control
// saved a new status (the map page celebrates a first visit; 24 Nov 2026), never the UK's
// nations prompt.
function CountryPanel({
  code,
  // A landmark's card to open at once (a friends challenge's "Add a photo of these", docs/history/HISTORY.md job 23)
  openLandmarkId = null,
  visit,
  // The map's visit for any place (the UK's ticket on a map that splits it asks about the nations)
  visitOf = () => null,
  canEdit,
  canEditTicks = false,
  locked = false,
  onSetVisit,
  onVisitMarked = null,
  photoSource,
  photosVersion,
  // What the map reply says is there: { photos, moments }, each 'some', 'none' or 'maybe'
  lists = null,
  onOpenPhoto,
  onPlay,
  onAddPhotos,
  uploader = null,
  mapId = null,
  travellers = [],
  trips = NO_TRIPS,
  plannedTrips = NO_TRIPS,
  onPlanTrip = null,
  onAddTraveller,
  onMomentsChanged,
  adEvery = null,
  nextTrip = null,
  canFetchTrips = true,
  mapKey = '',
  onOpenPlace,
  onOpenCountryMap,
  onClose,
}) {
  const country = COUNTRY_BY_CODE[code];
  // A region's country (Bali: Indonesia), where its photos, moments and landmarks are kept
  const parent = regionParent(code);
  const parentName = parent ? COUNTRY_BY_CODE[parent]?.name : null;
  const splitUk = useSplitUk();
  // The ticket's title in the place's own language and script, when the viewer chose that (13
  // Dec 2026, the user's wish); everything else on it stays in English
  const title = shownName(code, country?.name, useOwnCountryNames());
  const [error, setError] = useState(null);
  const [saving, setSaving] = useState(false);
  const [deskOpened, setDeskOpened] = useState(false);
  // The note's box, opened by the round pen (15 Dec 2026, the user's wish: it was always open);
  // kept with its country's code, so another country's ticket opens with it closed
  const [notesOpenFor, setNotesOpenFor] = useState(null);
  const notesPenRef = useRef(null);
  const [momentsOpen, setMomentsOpen] = useState(() => !closedForVisit(MOMENTS_CLOSED_KEY));
  const toggleMoments = () => {
    setMomentsOpen(!momentsOpen);
    rememberFold(MOMENTS_CLOSED_KEY, !momentsOpen);
  };
  const [albumOpen, setAlbumOpen] = useState(() => !closedForVisit(ALBUM_CLOSED_KEY));
  const toggleAlbum = () => {
    setAlbumOpen(!albumOpen);
    rememberFold(ALBUM_CLOSED_KEY, !albumOpen);
  };
  const photoFilters = useMemo(() => countryPhotoFilters(photoSource, code), [photoSource, code]);
  // Nothing is fetched where the map says there's nothing (`lists`, utils/map/preloadCountryLists.js
  // countryListsOf: a place not been to, for a viewer, or one with no photos or moments by the
  // map's counts): the empty line shows at once, never a spinner (27 Nov 2026, the user's wish).
  // What the map page loaded behind its loading screen shows for the whole visit, checked
  // quietly each time the ticket opens (FOR_THE_VISIT; 19 Dec 2026, the user's wish: with the map
  // open over 20 minutes, a ticket's photos and moments loaded again behind a loader)
  const photos = usePhotoPage({ ...photoFilters, showFor: FOR_THE_VISIT, enabled: Boolean(code) && !parent && lists?.photos !== 'none' });
  const moments = useMomentPage({ ...photoSource, country: code, showFor: FOR_THE_VISIT, enabled: Boolean(code) && !parent && lists?.moments !== 'none' });
  // Its trips' smaller albums (15 Dec 2026, the user's wish: Vietnam 2012, 2015 and 2020 each
  // its own), when its photos are from more than one trip, or a trip and none
  const groups = usePhotoGroups({ ...photoSource, version: photosVersion, showFor: FOR_THE_VISIT, enabled: Boolean(code) && !parent && lists?.photos !== 'none' });
  const tripAlbums = useMemo(() => (parent ? [] : countryTripFolders(groups.groups, code, trips)), [parent, groups.groups, code, trips]);
  const [tripAlbum, setTripAlbum] = useState({ code: null, key: 'all' });
  const chosenAlbum = tripAlbum.code === code ? tripAlbums.find((album) => album.key === tripAlbum.key) ?? null : null;
  const countryCount = groups.groups?.countries.find((folder) => folder.countryCode === code)?.count ?? null;
  const cardsDue = Boolean(adEvery) && photos.photos.length >= adEvery;
  const plannedTrip = usePlannedTripPlace(nextTrip, { enabled: cardsDue || deskOpened, canFetch: canFetchTrips });
  // Our own cards fill the gallery's box (docs/adverts/PLACEMENTS.md; 29 Dec 2026)
  const offerSlots = useGalleryOffers({ every: adEvery, slotKey: `${mapKey}:${code}`, country: code, plannedTrip, mapId, fill: true });
  const deskCountries = useMemo(() => [parent ?? code], [parent, code]);
  // Its landmarks, for the round button that goes down to them (the list's own, kept for the visit)
  const hasLandmarks = useLandmarks(code).landmarks.length > 0;
  const hasCapital = capitalsIn(code, splitUk).length > 0;
  // md and up: the status controls go in the stub (Tailwind's md, 48rem)
  const controlsInStub = useMediaQuery(NOT_PHONE_QUERY);
  // A phone held upright has no stub (19 Dec 2026, the user's design: "move most of the stuff
  // from the left hand col into the top part"): the poster sits beside the name, its status and
  // first visit in a line under it, and the country guide joins the round buttons. A phone on its
  // side keeps the stub, having room across and little down.
  const upright = useMediaQuery(UPRIGHT_PHONE_QUERY);
  const guideSlug = COUNTRY_BY_CODE[countryOf(code)]?.slug;
  // Its own map (a region's is its country's): how many of its states the map has been to
  const mapCode = countryMapCodeFor(code);
  const stateInfo = mapCode ? countryMapInfo(mapCode) : null;
  // The count is drawn at once as 0 while it loads, so the ticket's header doesn't change size
  // when it arrives (19 Nov 2026, the user's wish); kept with its country's code, so another
  // country's count never shows for a moment
  const [statesMarked, setStatesMarked] = useState({ code: null, count: 0 });
  const markedHere = statesMarked.code === mapCode ? statesMarked.count : 0;
  useEffect(() => {
    if (!mapCode || !stateInfo?.count || !photoSource) return undefined;
    let live = true;
    getSubdivisions(photoSource, mapCode)
      .then(({ subdivisions = [] }) => live && setStatesMarked({ code: mapCode, count: subdivisions.filter((s) => countsAsVisited(s.status)).length }))
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [mapCode, stateInfo?.count, photoSource]);
  const { reload } = photos;
  const { reload: reloadMoments } = moments;

  // A new upload or edit elsewhere on the page: show it here too (and in the moments,
  // whose photos may have been hidden or deleted)
  const seenVersionRef = useRef(photosVersion);
  useEffect(() => {
    if (photosVersion === seenVersionRef.current) return;
    seenVersionRef.current = photosVersion;
    reload();
    reloadMoments();
  }, [photosVersion, reload, reloadMoments]);

  if (!country) return null;
  const status = visit?.status || null;
  // Moments belong to a place you've been: the section shows once the country is visited or
  // lived in (18 Nov 2026, the user's wish), or when it has some already (a status cleared
  // later never hides them)
  const showMoments = countsAsVisited(status) || moments.moments.length > 0;
  // Twice the ticket's gap above the first of its lists (the trips planned there, a region's
  // country, the moments, the album), and the ticket's gap between them (15 Dec 2026, the user's
  // wishes: twice the room above the moments, then "the gap between these 3 things isnt even",
  // the planned trip, the moments and the album)
  const firstList = plannedTrips.length ? 'planned' : parent ? 'partOf' : showMoments ? 'moments' : 'album';
  const roomAbove = (part) => (firstList === part ? 'pt-4' : '');
  const special = isSpecialPlace(code);
  const continent = CONTINENT_LABELS[country.continent];
  // The row at the top of the ticket (15 Dec 2026, the user's wish: above the note, with the trip
  // albums under it): the slideshow, adding photos, planning a trip, the note's pen and a way down
  // to the landmarks at the foot of the ticket
  const canPlay = !parent && Boolean(onPlay) && photos.photos.length > 0;
  const canAddPhotos = !parent && canEdit && Boolean(onAddPhotos);
  const canPlanTrip = canEdit && Boolean(onPlanTrip);
  // The round suitcase to the trip planned here (25 Dec 2026, the user's wish), the soonest of
  // several; never a group trip the viewer isn't on, which they can't open
  const plannedHere = plannedTrips.find((trip) => trip.canOpen !== false) ?? null;
  // The note belongs to the visit, so an editor writes one once the country has a status
  const canNote = canEdit && Boolean(status);
  const notesOpen = canNote && notesOpenFor === code;
  const notesFormId = `notes-form-${code}`;
  // Down to the landmarks, their heading taking the focus (smoothly, unless motion is reduced).
  // Only the ticket's content scrolls (15 Dec 2026, the user's report): scrollIntoView moved
  // every box round it too, the ticket's own frame among them, which slid its header and
  // close stamp out of reach and left a gap at its foot.
  const goToLandmarks = () => {
    const heading = document.getElementById(`landmarks-${code}`);
    const box = heading?.closest('[data-ticket-scroll]');
    if (!heading || !box) return;
    const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    const room = parseFloat(getComputedStyle(box).paddingTop) || 0;
    const top = box.scrollTop + heading.getBoundingClientRect().top - box.getBoundingClientRect().top - room;
    box.scrollTo?.({ top: Math.max(0, top), behavior: still ? 'auto' : 'smooth' });
    heading.focus({ preventScroll: true });
  };

  // On a map that splits the UK, the UK itself is marked only from before the split: its
  // ticket asks which nations that means (UkNationsPrompt) instead of offering a status
  const ukToPlace = splitUk && code === 'GB';
  // `codes`: every nation ticked. Each is raised to the UK's status (never lowered), and the
  // UK's note and first visit go to the first of them: the note after its own, the date when
  // it's earlier. Nothing is lost when the nations ticked were marked already (19 Nov 2026,
  // the audit: the note was deleted with the UK's mark, and the date never carried over)
  const chooseNations = async (codes) => {
    const [first] = codes;
    for (const nation of codes) {
      const current = visitOf(nation);
      const raise = (STATUS_RANK[current?.status] ?? 0) < STATUS_RANK[status];
      const extra = {};
      if (nation === first && visit?.notes) {
        extra.notes = current?.notes ? `${current.notes}\n\n${visit.notes}`.slice(0, NOTES_MAX) : visit.notes;
      }
      if (nation === first && visit?.firstVisitedOn && (!current?.firstVisitedOn || visit.firstVisitedOn < current.firstVisitedOn)) {
        extra.firstVisitedOn = visit.firstVisitedOn;
      }
      const hasExtra = Object.keys(extra).length > 0;
      if (raise || hasExtra) await onSetVisit(nation, raise ? status : current.status, hasExtra ? extra : undefined);
    }
    await onSetVisit(code, null);
    onClose();
  };

  const save = async (nextStatus, extra) => {
    setSaving(true);
    setError(null);
    try {
      await onSetVisit(code, nextStatus, extra);
      if (nextStatus !== status) onVisitMarked?.(code, status, nextStatus, extra?.firstVisitedOn ?? visit?.firstVisitedOn ?? null);
    } catch (err) {
      setError(err.friendlyMessage || 'That change could not be saved.');
    } finally {
      setSaving(false);
    }
  };

  // A region's stamp: at the head of the content, but on a phone in the stub under the poster
  // (17 Dec 2026, the user's wish), where there's room
  const regionStamp = (
    <p className='grid justify-start' data-region-stamp=''>
      <span className='-rotate-2 border-2 border-double border-colour9 px-2 py-0.5 font-travel text-xs uppercase tracking-wide text-colour9'>
        Region
      </span>
    </p>
  );

  // The kicker over the name: the place's badge once visited, and its continent (a
  // region's country)
  const kicker = (
    <p className='grid grid-cols-reg items-center justify-start gap-2'>
      {countsAsVisited(status) ? (
        <PlaceBadgeIcon code={code} lived={status === 'LIVED'} className='h-7 w-7 -rotate-6 drop-shadow-md' />
      ) : null}
      <span>{parentName ? `A region of ${parentName}` : continent || 'The world'}</span>
    </p>
  );

  // Marking the country, for editors (the UK on a split map asks about its nations instead).
  // Never disabled while saving (that drops focus); the saves are optimistic.
  const editsStatus = canEdit && !ukToPlace;
  // The dropdown and the date are a step slimmer than other fields (py-1, not py-2: 23 Nov
  // 2026, the user's wish, in the stub), on phones too (27 Nov 2026, the user's wish: there
  // "Been there?" was taller than on wide screens). Each label sits half the usual gap above its
  // box (18 Dec 2026, the user's wish: these two only, not every field on the site). Outside the
  // stub, side by side on every screen once there's a date to ask (19 Dec 2026, the user's wish:
  // on a phone they "can share a row"), the dropdown the whole width alone
  const asksDate = Boolean(status) && status !== 'WANT_TO_GO';
  const statusControls = editsStatus ? (
    <div
      className={`grid w-full items-start gap-3 [&_.app-select]:py-1 [&_input]:py-1 ${controlsInStub || !asksDate ? '' : 'grid-cols-2'}`}
      aria-busy={saving ? 'true' : undefined}
      data-status-controls=''
      // Opening "Been there?" never moves the ticket (2 Jan 2027, the browser test run's finding 9:
      // the browser scrolled the ticket to show the open list's option, cutting its title off)
      onPointerDownCapture={holdScrollOnOpen}
      onKeyDownCapture={holdScrollOnOpen}
    >
      <FormField id={`visit-${code}`} label='Been there?' className='grid gap-y-1'>
        <VisitStatusSelect
          labelled
          countryName={country.name}
          status={status}
          // Never dated by itself (14 Dec 2026, the user's wish: from 24 Nov it was dated today):
          // "First went" stays empty until it's filled in, and a date it has stays
          onChange={(next) => save(next)}
        />
      </FormField>
      {asksDate ? (
        <FirstVisitDateField id={`first-visit-${code}`} value={visit?.firstVisitedOn || ''} onSave={(date) => save(status, { firstVisitedOn: date })} />
      ) : null}
      {error ? (
        <p role='alert' className='col-span-full rounded-lg border px-3 py-2 text-sm tone-danger'>
          {error}
        </p>
      ) : null}
    </div>
  ) : null;

  // Text buttons share the row's room; the round icon buttons keep their own size, each named
  // for screen readers and in its tooltip by its label. One row from md up; on a phone the
  // slideshow has a row of its own when "Plan a trip" is there too, or more round ones than fit
  // beside it, as four in one row there squeezed the words onto three lines. Otherwise (a
  // viewer's ticket: the slideshow, the landmarks and the guide) it shares the row (21 Dec 2026,
  // the user's wish)
  const onPhone = !controlsInStub;
  const actions = [
    canPlay
      ? {
          key: 'play',
          node: (
            <MapActionButton quiet onClick={() => onPlay(code)}>
              <FaPlay aria-hidden='true' className='self-center text-sm' />
              <span>Play slideshow</span>
            </MapActionButton>
          ),
        }
      : null,
    canAddPhotos
      ? {
          key: 'add',
          icon: true,
          node: (
            <MapIconButton quiet label='Add photos' onClick={() => onAddPhotos(code)} data-add-photos=''>
              <FaCamera aria-hidden='true' />
            </MapIconButton>
          ),
        }
      : null,
    canPlanTrip ? { key: 'plan', node: <MapActionButton onClick={() => onPlanTrip(code)}>Plan a trip</MapActionButton> } : null,
    plannedHere
      ? {
          key: 'planned',
          icon: true,
          node: (
            <MapIconButton
              quiet
              label={`${plannedTrips.length > 1 ? 'Next planned trip' : 'Planned trip'}: ${plannedHere.title}`}
              to={tripPath(plannedHere.id)}
              data-planned-trip-button=''
            >
              <FaSuitcaseRolling aria-hidden='true' />
            </MapIconButton>
          ),
        }
      : null,
    canNote
      ? {
          key: 'note',
          icon: true,
          node: (
            <MapIconButton
              quiet
              label='Notes'
              expanded={notesOpen}
              controls={notesOpen ? notesFormId : undefined}
              onClick={() => setNotesOpenFor(notesOpen ? null : code)}
              buttonRef={notesPenRef}
              data-notes-toggle=''
            >
              <FaPen aria-hidden='true' />
            </MapIconButton>
          ),
        }
      : null,
    hasLandmarks
      ? {
          key: 'landmarks',
          icon: true,
          node: (
            <MapIconButton quiet label='Go to the landmarks' onClick={goToLandmarks} data-go-to-landmarks=''>
              <FaLandmark aria-hidden='true' />
            </MapIconButton>
          ),
        }
      : null,
    // The stub's "Country guide" on a phone held upright, which has no stub
    upright && guideSlug
      ? {
          key: 'guide',
          icon: true,
          node: (
            <MapIconButton quiet label='Country guide' to={countryPagePath(guideSlug)} data-country-guide=''>
              <FaBookOpen aria-hidden='true' />
            </MapIconButton>
          ),
        }
      : null,
  ].filter(Boolean);
  const otherWords = actions.some((action) => !action.icon && action.key !== 'play');
  const roundOnes = actions.filter((action) => action.icon).length;
  const ownRow = onPhone && (otherWords || roundOnes > PHONE_ROUND_BESIDE_PLAY) ? actions.find((action) => action.key === 'play') : null;
  const inRow = ownRow ? actions.filter((action) => action !== ownRow) : actions;
  if (onPhone) inRow.sort((a, b) => Number(Boolean(a.icon)) - Number(Boolean(b.icon)));
  // Round ones alone keep to the row's start, an empty column taking the room left (21 Dec 2026:
  // two of them each took half the row, the second standing in its middle)
  const columns = inRow.map((action) => (action.icon ? 'auto' : 'minmax(0,1fr)'));
  if (inRow.every((action) => action.icon)) columns.push('minmax(0,1fr)');
  // Its rows as far apart as the ticket's own parts (19 Dec 2026, the user's wish: on a phone the
  // slideshow's row sat closer to the next than the fields above and the note below did)
  const actionRow = actions.length ? (
    <div className='grid items-center gap-x-2 gap-y-4' style={{ gridTemplateColumns: columns.join(' ') }} data-ticket-buttons=''>
      {ownRow ? (
        <div className='grid' style={{ gridColumn: '1 / -1' }}>
          {ownRow.node}
        </div>
      ) : null}
      {inRow.map((action) => (
        <div key={action.key} className='grid'>
          {action.node}
        </div>
      ))}
    </div>
  ) : null;

  return (
    <CountryTicket
      title={title.name}
      titleLang={title.lang}
      closeName={country.name}
      kicker={kicker}
      // How many of its states the map has been to, under its name
      subtitle={
        stateInfo?.count > 1 ? (
          <span data-states-marked='' aria-busy={statesMarked.code === mapCode ? undefined : 'true'}>
            {markedHere} of {stateInfo.count} {stateInfo.word[1]} visited{mapCode !== code ? ` in ${COUNTRY_BY_CODE[mapCode]?.name}` : ''}
          </span>
        ) : null
      }
      // The country on its own, with its states and pins (a region opens its country's).
      // Smaller on phones and tablets, where it shares the continent's row (CountryTicket).
      action={
        mapCode && onOpenCountryMap ? (
          <button
            type='button'
            onClick={() => onOpenCountryMap(mapCode)}
            aria-label={mapCode === code ? `Open ${country.name} on its own map` : `Open the map of ${COUNTRY_BY_CODE[mapCode]?.name ?? mapCode}`}
            className={OPEN_COUNTRY_CLASS}
            data-open-country=''
          >
            <FaMapMarkedAlt aria-hidden='true' className='self-center' />
            {/* Antarctica and the North Pole aren't countries (22 Dec 2026) */}
            <span className='phone:sr-only'>{special ? 'Open map' : 'Open country'}</span>
          </button>
        ) : null
      }
      onClose={onClose}
      stub={
        upright ? null : (
          <CountryTicketStub
            code={code}
            countryName={country.name}
            status={status}
            firstVisitedOn={visit?.firstVisitedOn}
            controls={controlsInStub ? statusControls : null}
            tag={parent && onPhone ? regionStamp : null}
          />
        )
      }
      // A phone held upright: the poster in the header, and how the map stands with it under the
      // name (hidden from screen readers where an editor's controls say the same)
      poster={upright ? <CountryTicketPoster code={code} countryName={country.name} small /> : null}
      status={upright ? <CountryTicketStatus status={status} firstVisitedOn={visit?.firstVisitedOn} quiet={editsStatus} /> : null}
    >
      {special ? (
        <p className='grid justify-start'>
          <span className='grid -rotate-2 grid-cols-reg items-center gap-1.5 border-2 border-double border-colour9 px-2 py-0.5 font-travel text-xs uppercase tracking-wide text-colour9'>
            <ExpeditionStampIcon className='h-4 w-4' />
            Special place
          </span>
        </p>
      ) : null}
      {parent && (!onPhone || upright) ? regionStamp : null}
      {isMagneticPole(code) ? (
        <p className='text-sm'>
          The magnetic poles wander, tens of kilometres a year. This is where NOAA’s World Magnetic Model puts it for 2025.
        </p>
      ) : null}

      {/* On phones "Been there?" heads the content, before the notes (the stub is too narrow
          for it; 19 Nov 2026, the audit: it came after them) */}
      {editsStatus && !controlsInStub ? statusControls : null}

      {actionRow}

      <CountryNotes
        code={code}
        notes={visit?.notes}
        canEdit={canNote}
        open={notesOpen}
        formId={notesFormId}
        onSave={(notes) => onSetVisit(code, status, { notes })}
        // Saved, the box closes and the focus goes back to its pen (19 Dec 2026, the user's wish)
        onSaved={() => {
          setNotesOpenFor(null);
          requestAnimationFrame(() => notesPenRef.current?.focus());
        }}
      />

      {ukToPlace && status ? <UkNationsPrompt ukStatus={status} visitOf={visitOf} canEdit={canEdit} onChoose={chooseNations} /> : null}

      {/* A viewer's line (on a phone held upright the header's status line says it) */}
      {editsStatus || upright ? null : (
        <p className='text-sm font-medium'>
          {status ? VISIT_STATUS_LABELS[status] : 'Not been yet'}
          {visit?.firstVisitedOn ? `, first on ${formatDay(visit.firstVisitedOn)}` : ''}
        </p>
      )}
      {locked ? <VerifyFirstNote action='mark countries, write notes, plan trips, or add moments and photos' /> : null}

      {/* The moments' and album's headings are buttons 2rem tall, their words in the middle: the
          planned trips get as much room under their last line, so the words are evenly spaced */}
      <CountryPlannedTrips code={code} trips={plannedTrips} className={`${roomAbove('planned')} ${parent ? '' : 'pb-1'}`} />

      {parent ? (
        <section className={`grid gap-2 ${roomAbove('partOf')}`} aria-labelledby={`part-of-${code}`}>
          <h3 id={`part-of-${code}`} className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
            Part of {parentName}
          </h3>
          <p className='text-sm'>
            {country.name} has its own visit and note, but it’s never counted as a country: marking it visited or lived in marks{' '}
            {parentName} visited too. Its photos and moments are kept with {parentName}.
          </p>
          {onOpenPlace ? (
            <MapActionButton onClick={() => onOpenPlace(parent)}>Open {parentName}</MapActionButton>
          ) : null}
        </section>
      ) : (
        <>
      {showMoments ? (
      <section className={`grid ${roomAbove('moments')}`} aria-labelledby={`moments-${code}`} data-ticket-list='moments'>
        <MomentList
          inPanel
          header={
            <TicketFoldHeading
              id={`moments-${code}`}
              label='Moments'
              open={momentsOpen}
              onToggle={toggleMoments}
              controls={`moments-body-${code}`}
              data-moments-toggle=''
            />
          }
          collapsed={!momentsOpen}
          bodyId={`moments-body-${code}`}
          list={moments}
          canEdit={canEdit && Boolean(mapId)}
          canEditTicks={canEditTicks}
          travellers={travellers}
          trips={trips}
          onOpenPhoto={onOpenPhoto}
          onChanged={onMomentsChanged}
          plainPhotos
          emptyText={`No moments in ${country.name} yet.`}
          form={{
            mapId,
            countryCode: code,
            trips,
            travellers,
            photoSource: { ...photoSource, country: code },
            wholeMap: photoSource,
            visitStatus: status,
            onMarkVisit: (next) => save(next),
            onAddTraveller,
            uploader,
          }}
        />
      </section>
      ) : null}

      {/* "Album" (15 Dec 2026, the user's wish: it said Photos), folded away as the moments are */}
      <section className={`grid gap-2 ${roomAbove('album')}`} aria-labelledby={`photos-${code}`} data-ticket-list='album'>
        <TicketFoldHeading
          id={`photos-${code}`}
          label='Album'
          open={albumOpen}
          onToggle={toggleAlbum}
          controls={`album-body-${code}`}
          data-album-toggle=''
        />
        <div id={`album-body-${code}`} className='grid gap-3' hidden={!albumOpen} data-album-body=''>
        {/* Its photos by trip, when they're from more than one (15 Dec 2026), inside the album they
            choose for, folding away with it (19 Dec 2026, the user's wishes: they were under the
            row of buttons at the top, above the moments, on every screen) */}
        {tripAlbums.length ? (
          <PressedChoices
            label={`${country.name}: photos by trip`}
            name='country-trip'
            className='grid grid-cols-2 gap-2'
            value={chosenAlbum?.key ?? 'all'}
            onChange={(key) => setTripAlbum({ code, key })}
            options={[
              { key: 'all', label: countryCount ? `Every photo (${countryCount})` : 'Every photo' },
              ...tripAlbums.map((album) => ({ key: album.key, label: `${album.title} (${album.count})` })),
            ]}
          />
        ) : null}
        {chosenAlbum ? (
          <CountryTripPhotos
            key={chosenAlbum.key}
            filters={folderFilters(photoFilters, chosenAlbum, { country: code })}
            version={photosVersion}
            onOpenPhoto={onOpenPhoto}
            emptyText={`No photos from ${chosenAlbum.title} here yet.`}
          />
        ) : (
        <PhotoGrid
          narrow
          photos={photos.photos}
          loading={photos.loading}
          error={photos.error}
          hasMore={Boolean(photos.nextCursor)}
          onLoadMore={photos.loadMore}
          // The gallery's advert slots go with it: our advert between its photos in the viewer
          onOpen={(photo) => onOpenPhoto(photo, { filters: photoFilters, adverts: offerSlots })}
          onMove={canEdit ? (photoId, afterId) => photos.movePhoto(photoId, afterId, 'country') : undefined}
          offerSlots={offerSlots}
          slotKind='country'
          emptyText={`No photos from ${country.name} yet.`}
          plain
        />
        )}
        </div>
      </section>
        </>
      )}

      {/* The country's photos as a zip, and partner offers for it (every plan, only when
          asked for), before the landmarks, whose list can be long: side by side from lg, in
          equal columns that fill the row (18 Nov 2026, the user's wish), one to a row below,
          evenly spaced; the labels name no country. Their lettering a size smaller than the map's
          buttons, 15px (19 Dec 2026, the user's wish): each is a button in a span, the dialogs
          they open beside it, so the rule reaches the buttons alone (data-ticket-more-buttons).
          Their two-line labels a little closer, 18px lines (25 Dec 2026, the user's wish), a
          pixel more room above and below so a one-line button keeps its height. Gone when none of
          them is there (a viewer, with no partner offers for the place). */}
      <div className='grid gap-2 empty:hidden lg:auto-cols-fr lg:grid-flow-col [&>span>button]:[--btn-size:0.9375rem] [&>span>button]:[--btn-leading:1.125rem] [&>span>button]:[--btn-pad-y:0.4375rem]' data-ticket-more-buttons=''>
        {!parent && (canEdit || locked) && photoSource?.mapId && photos.photos.length ? (
          <PrintDownload inMapPanel fill scope={{ mapId: photoSource.mapId, country: code }} title={country.name} />
        ) : null}
        {/* Some of its photos as a slideshow with its own link (25 Nov 2026): editors, verified */}
        {!parent && canEdit && photoSource?.mapId && photos.photos.length ? (
          <ShareShow inMapPanel fill mapId={photoSource.mapId} source={photoFilters} defaultTitle={country.name} />
        ) : null}
        {/* A postcard from here, sent by its own link, never part of the map (26 Nov 2026, the
            user's wish): editors, verified, once the place is visited or lived in (27 Nov 2026,
            the user's wish); a region's photos are its country's */}
        {canEdit && countsAsVisited(status) ? <SendPostcard countryCode={code} placeName={country.name} photoFilters={parent || !photoSource?.mapId ? null : photoFilters} /> : null}
        <TravelDesk
          inMapPanel
          fill
          countryCodes={deskCountries}
          trip={plannedTrip && plannedTrip.stops.some((s) => s.countryCode === (parent ?? code)) ? plannedTrip : null}
          onOpen={() => setDeskOpened(true)}
        />
      </div>

      {/* Thin gold lines between the row of buttons, the capital and the landmarks (15 Dec 2026,
          the user's wish), each only between two parts that are there */}
      {hasCapital || hasLandmarks ? TICKET_RULE : null}
      {/* Its capital, to tick "been here" (job 19, 10 Dec 2026): above the landmarks */}
      <CountryCapitals code={code} />
      {hasCapital && hasLandmarks ? TICKET_RULE : null}
      {/* A region's: its country's landmarks inside it (useLandmarks) */}
      <CountryLandmarks countryCode={code} moments={parent ? [] : moments.moments} openLandmarkId={openLandmarkId} />
      {/* Life's One Shots seen here, and still to see (24 Nov 2026), with a thin line above
          them when they show (15 Dec 2026, the user's wish). Someone who can't change the map
          gets what's been seen alone (21 Dec 2026, the user's wish); an editor whose email isn't
          verified yet (`locked`) still gets what's left to see */}
      <OneShotsHere code={code} countryName={country.name} above={TICKET_RULE} seenOnly={!canEdit && !locked} />
    </CountryTicket>
  );
}

export default CountryPanel;
