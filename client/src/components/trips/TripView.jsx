import React, { Suspense, lazy, useEffect, useMemo, useState } from 'react';
// Components
import TripHeader from './TripHeader';
import TravelDesk from '@/components/offers/TravelDesk';
import TripMiniMap from './TripMiniMap';
import TripStopList from './TripStopList';
import TripPhotosSection from './TripPhotosSection';
import TripMoments from './TripMoments';
import TripSeen from './TripSeen';
import TripMyMaps from './TripMyMaps';
import TripBackToMap from './TripBackToMap';
import MakeYourOwnTag from '@/components/signUpInvite/MakeYourOwnTag';
import SignUpInviteCard from '@/components/signUpInvite/SignUpInviteCard';
// Lazy: only the trip's owner opens it, and share links never (19 Nov 2026, the audit)
import { ShareDialog } from '@/components/map/lazyMapPanels';
import ShareLoading from '@/components/sharing/ShareLoading';
import InlineAlert from '@/components/common/InlineAlert';
import ConfirmModal from '@/components/modals/ConfirmModal';
// Hooks
import { SplitUkProvider } from '@/hooks/useSplitUk';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useSignUpInvite from '@/hooks/useSignUpInvite';
import useCookieChoiceMade from '@/hooks/useCookieChoiceMade';
import useTripHeroPhoto from '@/hooks/useTripHeroPhoto';
import { preloadMapTripList } from '@/hooks/useMapTripList';
// Constants
import { mapTripsPath } from '@/utils/constants/routes';
// Utils
import { canEditRole } from '@/utils/sharing/shareRoles';
import { forgetMap } from '@/utils/data/panelCache';
import { isUpcomingPlannedTrip, placeCountries, todayString, tripPlace } from '@/utils/offers/offerContext';

// Sending a copy, loaded when it opens: share links never download it
const SendTripCopyDialog = lazy(() => import('./SendTripCopyDialog'));

/**
 * One trip: header, the caller's own maps showing it (a group trip: "Add to my map"),
 * route map, stops, moments and photos, each a piece of travel paperwork laid
 * out like the public pages' cards (16px apart, 8px from lg up). Editors change it here;
 * a share-link visitor (`shareCode`) only views. `onDelete` returns a promise that
 * removes the trip. An editor whose email address isn't verified yet (`locked`) sees it
 * as a viewer would, with the reason where the edit controls would be.
 * `styleId` and `showAntarctica` are the viewer's map settings, for the route map.
 * Someone signed out on a share link gets "Make your own travel map, free" and, after a minute
 * or a slideshow's end, the card with the owner's free month (`invite`, the share reply's:
 * docs/API.md "Where sign-ups come from").
 */
function TripView({ trip, onTripChange, shareCode = null, invite = null, styleId, showAntarctica = true, currentUser = null, onDelete, onLeft }) {
  const roleCanEdit = !shareCode && canEditRole(trip.role);
  const mustVerify = useMustVerifyEmail();
  const locked = roleCanEdit && mustVerify;
  const canEdit = roleCanEdit && !locked;
  const [sharing, setSharing] = useState(false);
  const [sendingCopy, setSendingCopy] = useState(false);
  // Counted up when a moment's form uploads photos, so the Photos card reads its list again
  const [photosVersion, setPhotosVersion] = useState(0);
  const [confirmingDelete, setConfirmingDelete] = useState(false);
  const [deleteError, setDeleteError] = useState(null);
  // Leaving the trip in its share box only for someone on the trip itself (the reply's `canLeave`);
  // someone who sees it only through its map is pointed to leaving the map instead (1 Jan 2027, the
  // browser test run's finding 39)
  const leaving = { canLeave: Boolean(trip.canLeave), throughMap: trip.canOpenMap ? trip.mapName || null : null };
  // Every change made here changes the trip's map too (its trips, countries, photos and moments):
  // what the map page kept of it goes, and the trip's own lists, so they show there as they now
  // are (1 Jan 2027, the browser test run's finding 31: photos added away from the map page
  // didn't show on it, utils/data/panelCache.js forgetMap). `changed` after each save here;
  // `tripChanged(updated)` for a save that answers with the trip
  const changed = () => forgetMap(trip.mapId, [trip.id]);
  const tripChanged = (updated) => {
    changed();
    onTripChange(updated);
  };
  // "All trips": the map's trips page (21 Dec 2026), its list fetched as this page opens so it
  // opens whole
  const tripsOnMap = !shareCode && trip.canOpenMap && trip.mapId;
  useEffect(() => {
    if (tripsOnMap) preloadMapTripList(tripsOnMap);
  }, [tripsOnMap]);
  const inviteVisitor = Boolean(shareCode) && !currentUser;
  const { due: inviteDue, slideshowEnded, close: closeInvite } = useSignUpInvite({ enabled: inviteVisitor });
  const [photoOverlay, setPhotoOverlay] = useState(false);
  const cookiesAnswered = useCookieChoiceMade();
  // One of the trip's photos for its top, at random each visit (21 Dec 2026, the user's wish)
  const heroPhoto = useTripHeroPhoto({ tripId: trip.id, shareCode });

  // The Travel Desk (docs/FEATURE-PLAN.md, "Travel Desk"), for everyone who can see the
  // trip: offers for its countries, the links carrying each stop's place, and the trip's
  // dates while it's planned and still to come (a client-only page: today is read here)
  const deskTrip = useMemo(() => {
    const place = tripPlace(trip);
    return isUpcomingPlannedTrip(trip, todayString()) ? place : { ...place, from: null, to: null };
  }, [trip]);
  const deskCountries = useMemo(() => placeCountries(deskTrip), [deskTrip]);

  const handleDelete = async () => {
    setDeleteError(null);
    try {
      await onDelete();
    } catch (err) {
      setDeleteError(err.friendlyMessage || 'The trip could not be deleted.');
    }
  };

  return (
    // The trip's map's choice to show the UK as its four nations: the mini map, the stop
    // and photo pickers, the landmark lists (the trip page and trip share links alike)
    <SplitUkProvider value={Boolean(trip.splitUk)}>
    <div className='grid min-w-0 gap-4 lg:gap-2'>
      {inviteVisitor ? <MakeYourOwnTag kind='trip' code={invite?.code} className='justify-self-end' /> : null}
      <TripHeader
        trip={trip}
        canEdit={canEdit}
        locked={locked}
        linkToMap={!shareCode}
        onChanged={tripChanged}
        onShare={currentUser && !shareCode ? () => setSharing(true) : null}
        onSendCopy={currentUser && !shareCode && trip.canSendCopy && !mustVerify ? () => setSendingCopy(true) : null}
        onDelete={onDelete ? () => setConfirmingDelete(true) : null}
        tripsHref={tripsOnMap ? mapTripsPath(tripsOnMap) : null}
        travelDesk={<TravelDesk fill countryCodes={deskCountries} trip={deskTrip} />}
        picture={heroPhoto}
        // The trip on your own maps, a half of the header's people ticket (20 Dec 2026, the user's
        // wish: "merge these two")
        myMaps={
          currentUser && !shareCode && (trip.canAddToMyMap || trip.onMyMaps?.length) ? (
            <TripMyMaps trip={trip} userId={currentUser.id} locked={mustVerify} onTripChange={tripChanged} />
          ) : null
        }
      />

      {/* The header's bin asks first, in the middle of the screen over the dimmed page (15 Dec
          2026, the user's wish: it was a box under the header) */}
      {confirmingDelete ? (
        <ConfirmModal
          portal
          danger
          header='Delete this trip?'
          message={`Delete ${trip.title} and its stops? Its photos stay on the map.`}
          confirmLabel='Yes, delete the trip'
          onConfirm={handleDelete}
          onClose={() => setConfirmingDelete(false)}
        />
      ) : null}
      {deleteError ? <InlineAlert>{deleteError}</InlineAlert> : null}
      {sendingCopy ? (
        <Suspense fallback={null}>
          <SendTripCopyDialog trip={trip} onClose={() => setSendingCopy(false)} />
        </Suspense>
      ) : null}

      <TripMiniMap trip={trip} styleId={styleId} showAntarctica={showAntarctica} />
      <TripStopList trip={trip} canEdit={canEdit} onChanged={tripChanged} />
      <TripMoments
        trip={trip}
        canEdit={canEdit}
        shareCode={shareCode}
        onTripChange={tripChanged}
        onChanged={changed}
        onPhotosUploaded={() => {
          changed();
          setPhotosVersion((version) => version + 1);
        }}
      />
      <TripSeen trip={trip} shareCode={shareCode} />
      <TripPhotosSection
        trip={trip}
        canEdit={canEdit}
        locked={locked}
        photosVersion={photosVersion}
        shareCode={shareCode}
        onChanged={changed}
        onOverlayChange={inviteVisitor ? setPhotoOverlay : undefined}
        onSlideshowEnd={inviteVisitor ? slideshowEnded : undefined}
      />
      {/* Back to the map, at the page's foot (20 Dec 2026, the user's wish); never through a share link */}
      {!shareCode ? <TripBackToMap trip={trip} /> : null}

      {/* "Like Charlie's trip? Make your own", at the foot of the window; never over the photo
          viewer or a slideshow, nor before the cookie pop-up is answered */}
      {inviteDue && !photoOverlay && cookiesAnswered ? (
        <div className='pointer-events-none fixed inset-x-3 bottom-3 z-20 grid justify-items-center'>
          <SignUpInviteCard kind='trip' from={invite?.from} code={invite?.code} onClose={closeInvite} />
        </div>
      ) : null}

      {sharing ? (
        <Suspense
          fallback={
            <ShareLoading id={trip.id} name={trip.title} role={trip.role} manages={Boolean(trip.canManageSharing)} resource='trips' picture {...leaving} onClose={() => setSharing(false)} />
          }
        >
          <ShareDialog
            resource='trips'
            id={trip.id}
            name={trip.title}
            role={trip.role}
            // Its map's owner, co-owners and editors manage who has it (2 Jan 2027), never someone
            // on the trip alone, though their role on it can be editor too: the reply says
            manages={Boolean(trip.canManageSharing)}
            // Its picture: the countries the trip stops in, in gold (17 Dec 2026, the user's design)
            picture={{ codes: placeCountries(trip) }}
            currentUserId={currentUser?.id}
            {...leaving}
            onLeft={onLeft}
            onClose={() => setSharing(false)}
          />
        </Suspense>
      ) : null}
    </div>
    </SplitUkProvider>
  );
}

export default TripView;
