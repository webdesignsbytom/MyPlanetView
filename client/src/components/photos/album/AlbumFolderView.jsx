import React, { useEffect, useMemo, useRef, useState } from 'react';
// Icons
import { FaCloudUploadAlt, FaGlobeEurope, FaPen, FaSuitcaseRolling } from 'react-icons/fa';
// Components
import MapActionButton from '@/components/map/MapActionButton';
import AlbumLoading from '@/components/photos/AlbumLoading';
import AlbumEmpty from '@/components/photos/AlbumEmpty';
import PressedChoices from '@/components/photos/PressedChoices';
import AlbumSidebar from './AlbumSidebar';
import AlbumGallery from './AlbumGallery';
import AlbumGalleryBar from './AlbumGalleryBar';
import AlbumFolderCards from './AlbumFolderCards';
// Utils
import { MAP_PHOTOS } from '@/utils/map/mapPhotoLists';
import { NO_TRIP, countryFolders, countryTripFolders, folderFilters, folderYears, tripCountryWords, tripFolders } from '@/utils/photos/photoFolders';
import { CARD_SORTS, CARD_SORTS_FOR, keepAlbumSort, keptAlbumSort, photoPlace, sortFolders } from '@/utils/photos/albumLayout';
import { pluralCount } from '@/utils/functions/plural';

const ALL = 'all';
const NO_TRIPS = [];

const COUNTRIES_EMPTY = (
  <AlbumEmpty name='countries' icon={<FaGlobeEurope />} title='No countries yet' text='Each country with photos gets an album of its own here.' />
);
const FOLDER_EMPTY = (
  <AlbumEmpty name='folder' title='No photos here now' text='They may have moved to another album. Go back to see them all.' />
);
const TRIP_STEPS = [
  { icon: <FaCloudUploadAlt />, text: 'When you add photos, the ones taken during a trip are ticked to go on it.' },
  { icon: <FaPen />, text: 'Or open a photo on a country’s ticket, press its pencil and choose its trip.' },
];
// By trip with no trip albums: how photos go on a trip for an editor (`editor`), and `children` (a button)
function TripsEmpty({ editor, children = null }) {
  return (
    <AlbumEmpty
      name='trips'
      icon={<FaSuitcaseRolling />}
      title='No trip albums yet'
      text={editor ? 'Each trip with photos gets an album of its own here, newest trip first.' : 'When this map’s photos are put on trips, each trip gets an album here.'}
      steps={editor ? TRIP_STEPS : []}
    >
      {children}
    </AlbumEmpty>
  );
}

// A trip's year beside it down the side: its start's, else its photos'
const tripYear = (folder) => (folder.trip?.startDate ? String(folder.trip.startDate).slice(0, 4) : folderYears(folder));

/**
 * One country's or trip's album open (docs/API.md "Photo folders"): a country's photos with a
 * choice of its trips' smaller albums when it has more than one way in ("Vietnam 2012", "Vietnam
 * 2020", "Not on a trip"; 15 Dec 2026, the user's wish), or a trip's photos with the countries it
 * went to. A country's and a trip's are in their own order to start with (as their galleries
 * are), the photos on no trip by the day taken.
 */
function FolderGallery({ folder, groups, trips, source, version, back, headingRef, gallery }) {
  const choices = useMemo(() => (folder.kind === 'country' ? countryTripFolders(groups, folder.code, trips) : []), [folder, groups, trips]);
  const [chosen, setChosen] = useState(ALL);
  const chosenFolder = choices.find((tripFolder) => tripFolder.key === chosen) ?? null;
  const base = { ...source, ...MAP_PHOTOS };
  const filters = chosenFolder ? folderFilters(base, chosenFolder, { country: folder.code ?? undefined }) : folderFilters(base, folder);
  const looseTrip = folder.kind === 'trip' && folder.tripId === NO_TRIP;
  const places = folder.kind === 'trip' ? tripCountryWords(groups, folder.tripId) : '';
  return (
    <div className='grid min-h-0 grid-rows-[minmax(0,1fr)]' data-album-folder={folder.key}>
      <AlbumGallery
        key={JSON.stringify(filters)}
        {...gallery}
        filters={filters}
        sortKind={looseTrip ? 'taken' : 'gallery'}
        caption={folder.kind === 'country' ? (photo) => photoPlace(photo, { country: false }) : photoPlace}
        version={version}
        empty={FOLDER_EMPTY}
        back={back}
        title={folder.title}
        sub={[places, folder.line].filter(Boolean).join(' · ')}
        headingRef={headingRef}
        beforeGrid={
          choices.length ? (
            <PressedChoices
              label={`${folder.title}’s trips`}
              name='country-trip'
              className='grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-4'
              value={chosen}
              onChange={setChosen}
              options={[
                { key: ALL, label: `Every photo (${folder.count})` },
                ...choices.map((tripFolder) => ({ key: tripFolder.key, label: `${tripFolder.title} (${tripFolder.count})` })),
              ]}
            />
          ) : null
        }
      />
    </div>
  );
}

/**
 * The photo album "By country" or "By trip" (17 Dec 2026, the user's redesign; `kind` 'country' or
 * 'trip'): the countries (A to Z, then the photos with no country) or the trips (newest first,
 * then the photos on no trip) down the side, each with its first photo, and beside them their
 * albums as cards, sorted as chosen, until one is pressed: then its photos (by trip, the newest
 * trip's to start with, as drawn; "All trips" shows the cards). On a phone the cards
 * are all there is until one is pressed, which then takes their place under a way back. `groups`
 * is the photo folders; `trips` the map's own (naming the trip albums); `editor` says how photos go
 * on a trip when none are; `gallery` is what every gallery gets (playing, the slideshow, tagging).
 */
function AlbumFolderView({ kind, groups, loading = false, error = null, trips = NO_TRIPS, source, version = 0, onPhone = false, editor = false, gallery }) {
  const folders = useMemo(() => (kind === 'country' ? countryFolders(groups) : tripFolders(groups, trips)), [kind, groups, trips]);
  const [chosenKey, setChosenKey] = useState(null);
  // By trip on a wide screen opens on the newest trip, as the user drew it, until "All trips"
  const [cardsAsked, setCardsAsked] = useState(false);
  const startKey = !onPhone && kind === 'trip' && !cardsAsked && folders[0] && folders[0].key !== NO_TRIP ? folders[0].key : null;
  const shownKey = chosenKey ?? startKey;
  const chosen = folders.find((folder) => folder.key === shownKey) ?? null;
  const cardKind = `${kind}Cards`;
  const [cardSort, setCardSort] = useState(() => keptAlbumSort(cardKind, CARD_SORTS_FOR[kind]));
  const cards = useMemo(() => sortFolders(folders, cardSort), [folders, cardSort]);
  const headingRef = useRef(null);
  const listRef = useRef(null);
  // Where focus goes once what's shown has changed: the album's name, or back to its card
  const focusNext = useRef(null);
  useEffect(() => {
    const next = focusNext.current;
    focusNext.current = null;
    if (next === 'heading') headingRef.current?.focus();
    else if (next) [...(listRef.current?.querySelectorAll('[data-photo-folder]') ?? [])].find((card) => card.dataset.photoFolder === next)?.focus();
  }, [shownKey]);

  const open = (folder) => {
    if (onPhone) focusNext.current = 'heading';
    setChosenKey(folder.key);
  };
  const back = {
    label: kind === 'country' ? 'All countries' : 'All trips',
    onBack: () => {
      focusNext.current = shownKey;
      setChosenKey(null);
      setCardsAsked(true);
    },
  };

  if (loading && !folders.length) return <AlbumLoading title='Loading the folders…' />;
  if (error && !folders.length) {
    return (
      <p role='alert' className='text-sm text-status-critical'>
        {error}
      </p>
    );
  }
  if (!folders.length) return kind === 'trip' ? <TripsEmpty editor={editor} /> : COUNTRIES_EMPTY;

  const label = kind === 'country' ? 'Countries' : 'Trips';
  const folderGallery = chosen ? (
    <FolderGallery key={chosen.key} folder={chosen} groups={groups} trips={trips} source={source} version={version} back={back} headingRef={headingRef} gallery={gallery} />
  ) : null;

  // Photos, but none on a trip (one "Not on a trip" album in a corner): the page says how, and
  // opens the photos on no trip
  if (kind === 'trip' && folders.length === 1 && folders[0].key === NO_TRIP) {
    return (
      folderGallery ?? (
        <TripsEmpty editor={editor}>
          <MapActionButton quiet onClick={() => open(folders[0])}>{`See the photos on no trip (${folders[0].count.toLocaleString('en-GB')})`}</MapActionButton>
        </TripsEmpty>
      )
    );
  }

  const cardsView = (
    <div ref={listRef} className='grid min-h-0 grid-rows-[auto_minmax(0,1fr)] gap-3' data-album-cards-view={kind}>
      <AlbumGalleryBar
        note={pluralCount(folders.length, 'album')}
        sorts={CARD_SORTS_FOR[kind].map((id) => CARD_SORTS[id])}
        sort={cardSort}
        onSort={(id) => {
          setCardSort(id);
          keepAlbumSort(cardKind, id);
        }}
      />
      {/* Room round the cards for their focus ring and shadow, reaching out past the bar's edges
          (-mx-1), so the cards line up with the bar and the controls above (19 Dec 2026, the
          user's report: on a phone they sat a little inside them); where there's a scrollbar,
          more room before it on the right, as the gallery's (22 Dec 2026, the user's wish) */}
      <div className='-mx-1 grid min-h-0 content-start overflow-y-auto overscroll-contain p-1 pb-4 pointer-fine:pr-3' data-album-cards-scroll=''>
        <AlbumFolderCards label={label} folders={cards} onOpen={open} adverts={gallery?.adverts} kind={kind} />
      </div>
    </div>
  );

  if (onPhone) return folderGallery ?? cardsView;

  const rows = folders.map((folder) => ({
    key: folder.key,
    label: kind === 'country' ? `${folder.title} (${folder.count.toLocaleString('en-GB')})` : folder.title,
    sub: kind === 'trip' ? tripYear(folder) : null,
    picture: folder.cover?.thumbUrl ?? null,
    icon: kind === 'country' ? <FaGlobeEurope /> : <FaSuitcaseRolling />,
    chevron: 'right',
    current: folder.key === shownKey,
    onSelect: () => open(folder),
    data: { 'data-album-row': folder.key },
  }));
  return (
    <div className='grid min-h-0 grid-cols-[minmax(15rem,20rem)_minmax(0,1fr)] gap-5' data-album-columns=''>
      <div className='grid min-h-0 content-start overflow-y-auto border-r border-atlas-gold-muted/50 pb-4 pr-4' data-album-list=''>
        <AlbumSidebar name={kind} label={label} rows={rows} />
      </div>
      {folderGallery ?? cardsView}
    </div>
  );
}

export default AlbumFolderView;
