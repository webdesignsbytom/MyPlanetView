import React, { useEffect, useId, useMemo, useRef, useState } from 'react';
import { FaImages, FaPhotoVideo } from 'react-icons/fa';
// Components
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import PhotoUploadItem from './PhotoUploadItem';
import PhotoUploadPreview from './PhotoUploadPreview';
import UploadTripReview from './UploadTripReview';
import DuplicatePhotosAsk from './DuplicatePhotosAsk';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import LockedMapNote from '@/components/plans/LockedMapNote';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
// Hooks
import useUpgradeDialog from '@/hooks/useUpgradeDialog';
import useDuplicateAsk from '@/hooks/useDuplicateAsk';
// Utils
import { countryName, countryOptionsFor } from '@/utils/map/countries';
import useSplitUk from '@/hooks/useSplitUk';
import { runWithConcurrencyLimit } from '@/utils/functions/runWithConcurrencyLimit';
import { VIDEO_MAX_SECONDS } from '@/utils/constants/plans';
import { VIDEO_MAX_BYTES, uploadPhoto } from '@/utils/photos/uploadPhoto';
import { takenDay } from '@/utils/photos/takenDay';
import { VIDEOS_ARE_FIRST_CLASS, uploadVideo } from '@/utils/photos/uploadVideo';
import { isVideoFile } from '@/utils/photos/videoFile';
import { photoTripChoices } from '@/utils/photos/photoTripChoices';
import { todayDay } from '@/utils/trips/photoTrips';
import { trackPhotosUploaded } from '@/utils/analytics/siteActions';
import { isPending } from '@/utils/photos/uploadStages';
import { uploadFailureMessage } from '@/utils/photos/uploadFailure';
import { setAsideDuplicates } from '@/utils/photos/duplicatePhotos';
import { pluralWord } from '@/utils/functions/plural';
import { MB } from '@/utils/functions/sizes';

const AT_ONCE = 2;
// How long the check for photos already on the map runs before its loader shows (finding 33)
const CHECKING_SHOWN_AFTER_MS = 300;
const number = (n) => Number(n).toLocaleString('en-GB');
const PHOTO_ACCEPT = 'image/jpeg,image/png,image/webp';
// MP4 and MOV, by type and by name (some systems give a .mov no type)
const VIDEO_ACCEPT = 'video/mp4,video/quicktime,.mp4,.m4v,.mov';

// What became of an upload, in a sentence (with the trip it went on, when it went on one)
function placedNote(photo, details) {
  const where = placeNote(photo, details);
  return details.tripTitle ? `${where} Added to ${details.tripTitle}.` : where;
}

function placeNote(photo, { video, hadLocation, chosen }) {
  if (video) {
    const where = photo.countryCode
      ? `Videos keep no location, so it went in ${countryName(photo.countryCode)}.`
      : 'Videos keep no location, so it’s under Unplaced photos until you choose a country.';
    // Mux converts it first (docs/API.md "Videos")
    return photo.videoState === 'PROCESSING' ? `${where} It plays once it’s been prepared, usually within a few minutes.` : where;
  }
  // A location in no country (at sea) falls back on the chosen country, like no location
  if (!photo.countryCode) {
    return hadLocation
      ? 'Its location isn’t in any country, so it’s under Unplaced photos until you choose one.'
      : 'No location in the file, so it’s under Unplaced photos until you choose a country.';
  }
  if (hadLocation && photo.countryCode !== chosen) return `Placed in ${countryName(photo.countryCode)} from its location.`;
  if (hadLocation) return `Placed in ${countryName(photo.countryCode)}.`;
  return `No location in the file, so it went in ${countryName(photo.countryCode)}.`;
}

// Choose or drop photos (and, on a First Class map, videos); each is read, resized,
// uploaded and saved, two at a time.
// Photos without a location, or with one at sea, go in `country` (if chosen); with
// neither, they're listed under Unplaced photos. Videos keep no location, so they always
// go in `country` (docs/API.md, "Videos"). `onUploaded` gets each new photo, and
// `onBatchDone(newPlaces)` runs once a batch has finished (whatever came of each), when at least
// one photo of it was saved: `newPlaces` the places its photos made visited, each once, in the
// order they came, as `{ code, firstVisitedOn }` (the server's `newPlace`, dated by its earliest
// photo of the batch, as the server dates it; the map page celebrates them, 22 Dec 2026).
// The map owner's plan (docs/API.md, "Map limits"):
// - `uploadRules` ({ keepsOriginals, photosPerCountry, videos, locked }): a locked map takes
//   no photos; Economy keeps a print copy instead of the original; `videos` (First Class
//   only, else null) says how many videos each country takes, and how long and big;
// - `photoCounts` and `videoCounts` (the map's photos and videos per country, on the map
//   page): the chosen country's counts against the caps, and at the photo cap the drop
//   zone stops. The upgrade dialog (useUpgradeDialog; 7 Dec 2026) says what lifts a limit:
//   pressed at the cap, a refused upload that names its limit, a video on a map that isn't
//   First Class, or the print copies' note (`isOwner`: the owner's own plan; anyone else is
//   told it's the owner's).
// `trips` (the map's own, from its trip list; 15 Dec 2026, the user's wish): photos taken
// during one of them come with "Add to <trip>" already ticked. The chosen photos' dates are
// read first (utils/photos/photoTripChoices.js); when any fall in a trip, a line per trip is
// shown, ticked, with "Upload", so the person can untick one before anything is sent; when
// none do, the photos upload at once, as before. Not with `tripId` (the trip's own page), where
// every photo goes on that trip.
// In a form that already asks where (Life's One Shots' tick; 18 Dec 2026, the user's wish: "we
// dont need to add a location to the photo because we already have a location input in the form
// called 'where'"): `countryCode` is that answer, used in place of the uploader's own country
// field, which goes; `dropOnly` leaves just the drop box and what's uploading (and the note when
// the country is full); `photosOnly` takes no videos, whatever the plan. In its own dialog over
// that form (PhotoUploadDialog; the user's wish: "a new container over the top, where you can
// upload 1 or 5 images at once … and they have a very small preview below"): `maxFiles` is how
// many more fit (those on their way counted against it; a pick of more takes the first that fit
// and says so, none left turns the drop box off), and `previews` shows each one as a small
// preview, in the order chosen, in place of the list of names.
// Photos already on the map (2 Jan 2027, the browser test run's finding 33; the user: "segregate
// them on upload and say are you sure you want to add these duplicates?"): the chosen photos are
// hashed and checked first (utils/photos/duplicatePhotos.js), the stamp loader showing when that
// takes a moment;
// any on the map are set aside and asked about once in the site's confirm box, "Add them anyway" or
// "Skip them", and the rest go as before. Each photo's hash goes with its upload and is kept.
// `onShowUnplaced` (the map page's upload panel; 2 Jan 2027, the browser test run's finding 16):
// "Unplaced photos" in a photo's note opens the album's section of them.
function PhotoUploader({
  mapId,
  tripId,
  trips = null,
  defaultCountryCode = '',
  onUploaded,
  onBatchDone,
  uploadRules = null,
  photoCounts = null,
  videoCounts = null,
  isOwner = false,
  countryCode = undefined,
  dropOnly = false,
  photosOnly = false,
  maxFiles = null,
  previews = false,
  onShowUnplaced = null,
}) {
  const inputId = useId();
  const inputRef = useRef(null);
  const [ownCountry, setCountry] = useState(defaultCountryCode || '');
  const fixedCountry = countryCode !== undefined;
  const country = fixedCountry ? countryCode || '' : ownCountry;
  const [items, setItems] = useState([]);
  const [dragging, setDragging] = useState(false);
  // The photos chosen, waiting while their dates are read (`reading`), or for the trips'
  // boxes to be ticked: `{ files, groups: [{ trip, files, checked }] }`
  const [review, setReview] = useState(null);
  // The chosen photos being checked against the map (the drop zone waits meanwhile), each one's
  // hash kept for its upload, and the one question about those already on it
  const [checking, setChecking] = useState(false);
  const hashes = useRef(new WeakMap());
  const duplicates = useDuplicateAsk();
  const datedTrips = useMemo(() => (tripId ? [] : (trips || []).filter((trip) => !trip.linked && trip.startDate)), [trips, tripId]);
  // The map's places: the UK's nations instead of it on a map that splits it
  const splitUk = useSplitUk();
  const upgrade = useUpgradeDialog();
  const busy = items.some(isPending);
  // `maxFiles`: how many more may go up, less those on their way; a pick or drop of more takes
  // the first that fit, and says so
  const room = maxFiles === null ? null : Math.max(0, maxFiles - items.filter(isPending).length);
  const noRoom = room === 0;
  const [roomNote, setRoomNote] = useState(null);
  // The previews' pictures, the files' own, let go when the uploader goes
  const previewUrls = useRef([]);
  useEffect(
    () => () => {
      for (const url of previewUrls.current) URL.revokeObjectURL(url);
    },
    [],
  );
  const sendingVideo = items.some((i) => i.video && !['done', 'failed', 'waiting'].includes(i.stage));

  const cap = uploadRules?.photosPerCountry ?? null;
  const count = country && photoCounts && cap !== null ? photoCounts[country] || 0 : null;
  const full = count !== null && count >= cap;
  const keepsPrintCopy = uploadRules?.keepsOriginals === false;
  const videoRules = photosOnly ? null : uploadRules?.videos || null;
  const videoCap = videoRules?.perCountry ?? null;
  const videoCount = country && videoCounts && videoCap !== null ? videoCounts[country] || 0 : null;
  const videoMinutes = Math.round((videoRules?.maxSeconds || VIDEO_MAX_SECONDS) / 60);
  const videoMegabytes = Math.round((videoRules?.maxBytes || VIDEO_MAX_BYTES) / MB);

  // A video is big: leaving the page mid-upload would throw it away, so the browser asks first
  useEffect(() => {
    if (!sendingVideo) return undefined;
    const ask = (event) => {
      event.preventDefault();
      event.returnValue = '';
    };
    window.addEventListener('beforeunload', ask);
    return () => window.removeEventListener('beforeunload', ask);
  }, [sendingVideo]);

  // A file's own picture for its preview (none where the browser can't make one)
  const previewOf = (file) => {
    if (typeof URL.createObjectURL !== 'function') return null;
    const url = URL.createObjectURL(file);
    previewUrls.current.push(url);
    return url;
  };

  const update = (id, patch) => setItems((prev) => prev.map((item) => (item.id === id ? { ...item, ...patch } : item)));

  // The chosen country is full: the dialog, with its numbers (never past the cap, as the
  // server's refusals: a plan gone down leaves more)
  const openCountryFull = () => upgrade.open('photosPerCountry', { used: Math.min(count, cap), max: cap, place: country || null, isOwner });

  // The files to send once those on the map already are dealt with: all of them for "Add them
  // anyway" (or none found), else the others
  const withoutRepeats = async (files) => {
    // The stamp loader only once the check takes a moment (a big pick): a few photos take a blink,
    // and a loader flashing up for each would only distract
    const slow = setTimeout(() => setChecking(true), CHECKING_SHOWN_AFTER_MS);
    let found;
    try {
      found = await setAsideDuplicates({ mapId, tripId, files });
    } catch {
      found = null;
    } finally {
      clearTimeout(slow);
      setChecking(false);
    }
    if (!found) return files;
    for (const [file, hash] of found.hashOf) hashes.current.set(file, hash);
    if (!found.duplicates.length) return files;
    const addAnyway = await duplicates.ask(found.duplicates.length, files.length);
    if (addAnyway) return files;
    const repeats = new Set(found.duplicates);
    return files.filter((file) => !repeats.has(file));
  };

  const start = async (fileList) => {
    let files = Array.from(fileList || []);
    // No videos here: any dropped with the photos are left out
    if (photosOnly) files = files.filter((file) => !isVideoFile(file));
    if (!files.length) return;
    if (room !== null) {
      if (files.length > room) {
        setRoomNote(
          room === 0
            ? 'There’s no room for more.'
            : `Only ${room} more ${pluralWord(room, 'fits', 'fit')}, so the first ${room === 1 ? 'one was' : `${room} were`} taken.`,
        );
        files = files.slice(0, room);
      } else setRoomNote(null);
      if (!files.length) return;
    }
    if (full) {
      openCountryFull();
      return;
    }
    // A video on a map that isn't First Class: the dialog says what takes them, and the
    // photos picked with it go on (with no dialog on the page, the video's row says why)
    if (!videoRules && upgrade.available && files.some(isVideoFile)) {
      upgrade.open('videos', { isOwner });
      files = files.filter((file) => !isVideoFile(file));
      if (!files.length) return;
    }
    // Photos already on this map: set aside, and asked about once (the rest go either way)
    files = await withoutRepeats(files);
    if (!files.length) return;
    // Photos taken during one of the map's trips: their trips' boxes, ticked, before anything
    // is sent (none: they go at once)
    if (datedTrips.length) {
      setReview({ reading: true });
      let groups = [];
      try {
        ({ groups } = await photoTripChoices(files, datedTrips, { today: todayDay() }));
      } catch {
        groups = [];
      }
      if (groups.length) {
        setReview({ files, groups: groups.map((group) => ({ trip: group.trip, files: group.items, checked: true })) });
        return;
      }
      setReview(null);
    }
    await send(files, new Map());
  };

  // Upload the review's photos, each ticked trip's on it
  const sendReviewed = () => {
    const { files, groups } = review;
    const tripOf = new Map();
    for (const group of groups) {
      if (group.checked) for (const file of group.files) tripOf.set(file, group.trip);
    }
    setReview(null);
    send(files, tripOf);
  };

  // `tripOf` maps a file to the trip it goes on (a trip's own page: every file on `tripId`)
  const send = async (files, tripOf) => {
    const added = files.map((file, i) => ({
      id: `${Date.now()}-${i}-${file.name}`,
      name: file.name,
      file,
      video: isVideoFile(file),
      tripId: tripOf.get(file)?.id ?? tripId ?? null,
      tripTitle: tripOf.get(file)?.title ?? null,
      stage: 'waiting',
      progress: 0,
      sent: 0,
      total: 0,
      error: null,
      note: null,
      preview: previews && !isVideoFile(file) ? previewOf(file) : null,
    }));
    // Small previews go in the order chosen; the list, newest first
    setItems((prev) => (previews ? [...prev, ...added] : [...added, ...prev]));

    let saved = 0;
    const newPlaces = [];
    // Each place's earliest day taken in this batch, as the camera wrote it (the server's first visit)
    const earliest = {};
    // The first refusal at a plan's limit (a country filled up mid-batch, the storage): the
    // dialog opens once the batch is done
    let limitError = null;
    await runWithConcurrencyLimit(AT_ONCE, added, async (item) => {
      // Progress at most once per percent: a 500 MB video reports thousands of times
      let shown = -1;
      const onProgress = (progress, bytes) => {
        const percent = Math.floor(progress * 100);
        if (percent === shown) return;
        shown = percent;
        update(item.id, { progress, sent: bytes?.sent || 0, total: bytes?.total || 0 });
      };
      const onStage = (stage) => update(item.id, { stage });
      try {
        const { photo, hadLocation, newPlace } = item.video
          ? await uploadVideo({
              mapId,
              tripId: item.tripId,
              file: item.file,
              countryCode: country,
              uploadRules,
              videoCount,
              onStage,
              onProgress,
            })
          : await uploadPhoto({
              mapId,
              tripId: item.tripId,
              file: item.file,
              countryCode: country,
              uploadRules,
              contentHash: hashes.current.get(item.file),
              onStage,
              onProgress,
            });
        update(item.id, {
          stage: 'done',
          note: placedNote(photo, { video: item.video, hadLocation, chosen: country, tripTitle: item.tripTitle }),
          file: null,
        });
        saved += 1;
        if (newPlace && !newPlaces.includes(newPlace)) newPlaces.push(newPlace);
        const day = takenDay(photo?.takenAt);
        if (photo?.countryCode && day && (!earliest[photo.countryCode] || day < earliest[photo.countryCode])) earliest[photo.countryCode] = day;
        onUploaded?.(photo);
      } catch (err) {
        if (err?.planLimit && !limitError) limitError = err;
        // The server's or the site's own words, never a service's or the browser's (finding 50)
        update(item.id, { stage: 'failed', error: uploadFailureMessage(err, { video: item.video }), file: null });
      }
    });
    if (saved) {
      trackPhotosUploaded(saved);
      onBatchDone?.(newPlaces.map((code) => ({ code, firstVisitedOn: earliest[code] ?? null })));
    }
    if (limitError) upgrade.fromError(limitError, { isOwner });
  };

  if (uploadRules?.locked) return <LockedMapNote isOwner={isOwner} />;

  return (
    <div className='grid gap-4'>
      {fixedCountry ? null : (
        <FormField
          id={`${inputId}-country`}
          label='Country for photos with no location'
          hint={
            videoRules
              ? 'Phones usually save the place; this is for the ones that don’t, whose place is out at sea, and for every video (videos keep no location).'
              : 'Phones usually save the place; this is for the ones that don’t, or whose place is out at sea.'
          }
        >
          <PlainOptionSelect
            value={country}
            onChange={(e) => setCountry(e.target.value)}
            options={[{ value: '', label: 'Leave unset' }, ...countryOptionsFor(splitUk)]}
          />
        </FormField>
      )}

      {/* The chosen country against the map's cap (the map page knows the counts) */}
      {full ? (
        <div role='status' className='grid gap-1 rounded-lg border px-3 py-2 text-sm tone-danger'>
          <p className='font-semibold'>
            {number(count)} of {number(cap)} photos of {countryName(country)} on this map.
          </p>
          {/* A country chosen elsewhere (the ticket's, a form's) can't be changed here */}
          <p>
            {fixedCountry
              ? 'That’s the most this map’s plan keeps of one country.'
              : 'That’s the most this map’s plan keeps of one country. Choose another country, or leave it unset, to add photos that carry their own location.'}
          </p>
          {upgrade.available ? (
            <div className='grid justify-items-start pt-1'>
              <Button small onClick={openCountryFull}>
                {isOwner ? 'Make room for more' : 'How to add more'}
              </Button>
            </div>
          ) : null}
        </div>
      ) : dropOnly ? null : count !== null ? (
        <p className='text-sm' role='status'>
          {number(count)} of {number(cap)} photos of {countryName(country)} on this map.
        </p>
      ) : cap !== null && !photoCounts ? (
        <p className='text-sm'>This map keeps up to {number(cap)} photos of each country.</p>
      ) : null}
      {/* First Class: the chosen country's videos against their own cap */}
      {dropOnly ? null : videoCount !== null ? (
        <p className={`text-sm ${videoCount >= videoCap ? 'font-semibold text-status-critical' : ''}`} role='status'>
          {number(Math.min(videoCount, videoCap))} of {number(videoCap)} videos of {countryName(country)} on this map.
        </p>
      ) : videoCap !== null && !videoCounts ? (
        <p className='text-sm'>This map keeps up to {number(videoCap)} videos of each country.</p>
      ) : null}

      {/* Photos taken during the map's trips: a ticked line per trip before they're sent (the
          drop zone waits meanwhile) */}
      {review ? (
        <UploadTripReview
          review={review}
          onToggle={(index) =>
            setReview((prev) => ({ ...prev, groups: prev.groups.map((group, i) => (i === index ? { ...group, checked: !group.checked } : group)) }))
          }
          onUpload={sendReviewed}
          onCancel={() => setReview(null)}
        />
      ) : null}
      {checking ? (
        <div className='grid' data-upload-checking=''>
          <PanelEmptyState busy shape='row' icon={<FaImages />} title='Checking for photos already on this map…' />
        </div>
      ) : null}
      <DuplicatePhotosAsk asking={duplicates.asking} />
      <label
        hidden={Boolean(review) || checking || Boolean(duplicates.asking)}
        htmlFor={inputId}
        aria-disabled={full || noRoom ? 'true' : undefined}
        // Full: pressing it says what gives more room instead of opening the file picker
        onClick={(e) => {
          if (noRoom) e.preventDefault();
          if (!full) return;
          e.preventDefault();
          openCountryFull();
        }}
        onDragOver={(e) => {
          e.preventDefault();
          if (!full && !noRoom) setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          start(e.dataTransfer.files);
        }}
        // On the lighter paper of a country ticket's header (19 Dec 2026, the user's wish)
        data-upload-drop=''
        className={`paper-aged grid place-items-center gap-1 border-2 border-dashed px-4 py-8 text-center text-sm transition ${
          full || noRoom
            ? 'cursor-not-allowed border-poster-brown/40 opacity-60'
            : dragging
              ? 'cursor-pointer border-poster-red'
              : 'cursor-pointer border-poster-brown/60 hover:border-poster-brown'
        }`}
      >
        {/* A picture of what goes in it: photos, or photos and a film on First Class */}
        <span data-upload-icon={videoRules ? 'photos-videos' : 'photos'} aria-hidden='true' className='pb-1 text-4xl text-colour6'>
          {videoRules ? <FaPhotoVideo /> : <FaImages />}
        </span>
        <span className='font-travel text-xl uppercase tracking-wide text-colour6'>
          {videoRules ? 'Choose photos or videos' : 'Choose photos'}
        </span>
        <span className='opacity-80'>
          or drop them here. JPEG, PNG or WebP, up to 50 MB each.
          {videoRules ? ` Videos: MP4 or MOV, up to ${videoMinutes} minutes and ${videoMegabytes} MB each.` : ''}
        </span>
      </label>
      <input
        ref={inputRef}
        id={inputId}
        type='file'
        accept={videoRules ? `${PHOTO_ACCEPT},${VIDEO_ACCEPT}` : PHOTO_ACCEPT}
        // One at a time when only one more fits
        multiple={room === null || room > 1}
        disabled={full || noRoom || Boolean(review) || checking || Boolean(duplicates.asking)}
        className='sr-only'
        onChange={(e) => {
          start(e.target.files);
          e.target.value = '';
        }}
      />

      {keepsPrintCopy && !dropOnly ? (
        <p className='text-sm'>
          Economy keeps a print-quality copy (good up to A4). Business keeps your full-size originals.
          {upgrade.available ? (
            <>
              {' '}
              <button
                type='button'
                onClick={() => upgrade.open('originals', { isOwner })}
                className='font-semibold underline underline-offset-2'
              >
                Keep your originals
              </button>
            </>
          ) : null}
        </p>
      ) : null}
      {/* Videos on a map that isn't First Class: the upgrade dialog says what takes them, and
          tells anyone but the owner the plan is the owner's (7 Dec 2026) */}
      {videoRules || dropOnly ? null : (
        <div className='grid justify-items-start gap-2 text-sm'>
          <p>{VIDEOS_ARE_FIRST_CLASS}</p>
          {upgrade.available ? (
            <Button small onClick={() => upgrade.open('videos', { isOwner })}>
              Add videos with First Class
            </Button>
          ) : null}
        </div>
      )}
      {dropOnly ? null : (
        <p className='text-xs opacity-80'>
          {keepsPrintCopy
            ? 'Every copy has the location taken out. Only you and your editors see where each photo was taken.'
            : 'The copies people see have the location taken out. The original keeps it, and only you and your editors can download it.'}
          {videoRules ? ' A video’s location is taken out before it uploads, as everyone who can see it can play it.' : ''}
        </p>
      )}

      {roomNote ? (
        <p className='text-sm' role='status' data-upload-room-note=''>
          {roomNote}
        </p>
      ) : null}
      {items.length && previews ? (
        <>
          <ul
            className='grid grid-cols-[repeat(auto-fill,4rem)] justify-center gap-2'
            aria-label='Your uploads'
            aria-live='polite'
            aria-busy={busy ? 'true' : 'false'}
            data-upload-previews=''
          >
            {items.map((item) => (
              <PhotoUploadPreview key={item.id} item={item} />
            ))}
          </ul>
          {/* Each in the site's error box (2 Jan 2027, the browser test run's finding 50: "a custom
              error container and message"; a line of red words until then) */}
          {items.some((item) => item.error) ? (
            <div className='grid gap-2' data-upload-errors=''>
              {items
                .filter((item) => item.error)
                .map((item) => (
                  <InlineAlert key={item.id}>{`${item.name}: ${item.error}`}</InlineAlert>
                ))}
            </div>
          ) : null}
        </>
      ) : items.length ? (
        <ul className='grid gap-3' aria-live='polite' aria-busy={busy ? 'true' : 'false'}>
          {items.map((item) => (
            <PhotoUploadItem key={item.id} item={item} onShowUnplaced={onShowUnplaced} />
          ))}
        </ul>
      ) : null}
    </div>
  );
}

export default PhotoUploader;
