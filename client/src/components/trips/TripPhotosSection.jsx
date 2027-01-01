import React, { Suspense, lazy, useEffect, useMemo, useState } from 'react';
// Icons
import { FaCamera, FaPlay } from 'react-icons/fa';
// Hooks
import usePhotoPage from '@/hooks/usePhotoPage';
import useGalleryOffers from '@/hooks/useGalleryOffers';
import usePlannedTripPlace from '@/hooks/usePlannedTripPlace';
import { UpgradeMapContext, upgradeMapOf } from '@/hooks/useUpgradeDialog';
// Components
import { Slideshow } from '@/components/map/lazyMapPanels';
import PhotoGrid from '@/components/photos/PhotoGrid';
import PhotoViewer from '@/components/photos/PhotoViewer';
import ListLoading from '@/components/common/ListLoading';
import PrintDownload from '@/components/photos/PrintDownload';
import ShareShow from '@/components/shows/ShareShow';
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import PaperCard from '@/components/common/PaperCard';
import LockedMapNote from '@/components/plans/LockedMapNote';
// Utils
import { isUpcomingPlannedTrip, todayString } from '@/utils/offers/offerContext';

// The uploader is the editors' only: loaded when it's opened, so a share link never downloads
// it (19 Nov 2026, the audit)
const PhotoUploader = lazy(() => import('@/components/photos/PhotoUploader'));

// The trip's photos on a paper card (each on its white photo border, from PhotoThumb),
// with adding (editors), the viewer, and the trip's slideshow (everyone, oldest taken
// first; lazy-loaded). Link visitors pass `shareCode`.
// `locked`: an editor whose email address isn't verified yet (the viewer says why).
// "Print or download" (docs/API.md, "Downloads"): the trip's editors, verified or not,
// get its photos' best copies as a zip; never through a share link.
// Travel offers (docs/API.md, "Travel offers"): a card every `trip.ads.every` photos (none
// for a paying viewer, or on a First Class map) and one at the end of the slideshow,
// chosen for this trip's destination and dates while it's planned and still to come.
// On a share link, `onOverlayChange(open)` says when the photo viewer or the slideshow opens and
// closes, and `onSlideshowEnd` when a show reaches its end card (the "Make your own map" card
// waits for them: docs/API.md "Where sign-ups come from").
// `onChanged()` after each change to the photos here (added, edited, deleted, moved): the trip page
// forgets what the map page kept of the map (1 Jan 2027, the browser test run's finding 31).
function TripPhotosSection({ trip, canEdit, locked = false, shareCode, photosVersion = 0, onChanged, onOverlayChange, onSlideshowEnd }) {
  // With their screen-sized copies, so the viewer opens a photo at once (and the trip page
  // starts this same list alongside the trip: TripPage)
  const source = useMemo(() => (shareCode ? { shareCode, display: true } : { tripId: trip.id, display: true }), [shareCode, trip.id]);
  const photos = usePhotoPage(source);
  // Photos uploaded from a moment's form (TripMoments): the list read again, quietly
  const { reload } = photos;
  useEffect(() => {
    if (photosVersion) reload();
  }, [photosVersion, reload]);
  const adEvery = trip.ads?.every ?? null;
  // A client-only page, so today can be read here
  const upcoming = useMemo(() => isUpcomingPlannedTrip(trip, todayString()), [trip]);
  const plannedTrip = usePlannedTripPlace(upcoming ? trip : null);
  // Our own cards only for the map's owner, never through a share link
  // Our own cards fill the gallery's box, half the row with photos beside it (docs/adverts/PLACEMENTS.md; 29 Dec 2026)
  const offerSlots = useGalleryOffers({ every: adEvery, slotKey: `trip:${trip.id}`, plannedTrip, isOwner: !shareCode && trip.role === 'OWNER', mapId: trip.mapId, fill: true });
  const [uploading, setUploading] = useState(false);
  const [openId, setOpenId] = useState(null);
  const [playing, setPlaying] = useState(false);
  const overlayOpen = Boolean(openId) || playing;
  useEffect(() => {
    onOverlayChange?.(overlayOpen);
  }, [overlayOpen, onOverlayChange]);
  const play = photos.photos.length ? (
    <Button quiet onClick={() => setPlaying(true)} ariaLabel={`Slideshow of ${trip.title}`}>
      <FaPlay aria-hidden='true' className='self-center text-sm' />
      <span>Slideshow</span>
    </Button>
  ) : null;
  // The map owner's plan, for those who can upload (docs/API.md, "Trips"): a map that
  // isn't paid for takes no photos, so adding is locked with the reason
  const uploadRules = trip.uploadRules || null;
  const isOwner = trip.role === 'OWNER';
  const canAdd = canEdit && !uploadRules?.locked;
  const canDownload = (canEdit || locked) && !shareCode && photos.photos.length > 0;
  // Some of its photos as a slideshow with its own link (25 Nov 2026; docs/API.md "Photo
  // slideshows"): the map's editors (`canDelete`: an editor role on the map, or owning it)
  const canShareShow = canEdit && Boolean(trip.canDelete) && !shareCode && photos.photos.length > 0;
  // The map the upgrade dialog is about at a limit (its plan and tier come with uploadRules)
  const upgradeMap = useMemo(() => upgradeMapOf(null, { isOwner, uploadRules }), [isOwner, uploadRules]);

  return (
    <UpgradeMapContext.Provider value={upgradeMap}>
    <PaperCard strip title='Photos' titleId='trip-photos-heading' action={play}>
      {canEdit && uploadRules?.locked ? <LockedMapNote isOwner={isOwner} /> : null}
      {/* Its buttons on one row where all three fit, from md (22 Dec 2026, the user's wish: "Add
          photos" had a row to itself); from sm the two after it side by side under it */}
      {canAdd || canDownload || canShareShow ? (
        <div className='grid justify-items-start gap-2 md:grid-flow-col md:justify-start' data-trip-photo-buttons=''>
          {canAdd ? <Button onClick={() => setUploading(true)}>Add photos</Button> : null}
          {canDownload || canShareShow ? (
            <div className='grid justify-start gap-2 sm:grid-flow-col'>
              {canDownload ? <PrintDownload scope={{ tripId: trip.id }} title={trip.title} /> : null}
              {canShareShow ? <ShareShow mapId={trip.mapId} source={source} defaultTitle={trip.title} /> : null}
            </div>
          ) : null}
        </div>
      ) : null}
      <PhotoGrid
        photos={photos.photos}
        loading={photos.loading}
        error={photos.error}
        hasMore={Boolean(photos.nextCursor)}
        onLoadMore={photos.loadMore}
        onOpen={(photo) => setOpenId(photo.id)}
        onMove={
          canEdit && !shareCode
            ? (photoId, afterId) => {
                onChanged?.();
                return photos.movePhoto(photoId, afterId, 'trip');
              }
            : undefined
        }
        offerSlots={offerSlots}
        slotKind='trip'
        emptyText='No photos from this trip yet.'
        // Edge to edge, no frame (20 Dec 2026, the user's wish), as a country's ticket's
        plain
      />

      {uploading ? (
        <Modal title={`Add photos to ${trip.title}`} onClose={() => setUploading(false)}>
          <Suspense
            // The site's list loader while the uploader's code arrives, never a plain spinner
            // (20 Dec 2026, the user's report)
            fallback={<ListLoading icon={<FaCamera />} words='Opening the uploader…' />}
          >
            <PhotoUploader
              mapId={trip.mapId}
              tripId={trip.id}
              defaultCountryCode={trip.stops?.[0]?.countryCode || ''}
              uploadRules={uploadRules}
              isOwner={isOwner}
              onUploaded={(photo) => {
                photos.addPhotos([photo]);
                onChanged?.();
              }}
            />
          </Suspense>
        </Modal>
      ) : null}

      {openId ? (
        <PhotoViewer
          photoId={openId}
          photo={photos.photos.find((p) => p.id === openId) || null}
          // The gallery's advert slots go with it: our advert between its photos, at the same spots
          list={{ filters: source, adverts: offerSlots }}
          shareCode={shareCode}
          canEdit={(canEdit || locked) && !shareCode}
          locked={locked}
          onChanged={(photo) => {
            photos.replacePhoto(photo);
            onChanged?.();
          }}
          onDeleted={(photoId) => {
            photos.removePhoto(photoId);
            onChanged?.();
          }}
          onClose={() => setOpenId(null)}
        />
      ) : null}

      {playing ? (
        <Suspense fallback={null}>
          <Slideshow
            source={source}
            title={`Slideshow: ${trip.title}`}
            adEvery={adEvery}
            nextTrip={upcoming ? trip : null}
            mapKey={`trip:${trip.id}`}
            // The end card's Share (19 Dec 2026, the user's wish): "Make a slideshow" with the
            // trip's photos ticked, for those who can make one here (as "Make a slideshow" above)
            makeShow={canEdit && trip.canDelete && !shareCode ? { mapId: trip.mapId, source, defaultTitle: trip.title } : null}
            onEnd={onSlideshowEnd}
            onClose={() => setPlaying(false)}
          />
        </Suspense>
      ) : null}
    </PaperCard>
    </UpgradeMapContext.Provider>
  );
}

export default TripPhotosSection;
