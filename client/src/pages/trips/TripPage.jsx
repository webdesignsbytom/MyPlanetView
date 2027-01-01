import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
// Api
import { deleteTrip, getTrip } from '@/api/travelApi';
// Constants
import { MAP_PAGE_URL, TRIP_PAGE_URL, mapPath } from '@/utils/constants/routes';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useMapSettings from '@/hooks/useMapSettings';
import { preloadPhotoPage } from '@/hooks/usePhotoPage';
import { onPlanChanged } from '@/utils/plans/planEvents';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import PaperCard from '@/components/common/PaperCard';
import TripView from '@/components/trips/TripView';
import VerifyEmailBanner from '@/components/map/VerifyEmailBanner';
import InlineAlert from '@/components/common/InlineAlert';
import TripLoading from '@/components/trips/TripLoading';
// Utils
import { forgetMapLists } from '@/utils/map/mapListCache';
import { forgetMap } from '@/utils/data/panelCache';

// One trip: anyone with a role on it (its map's people, or people added to the trip alone).
// In the public pages' poster frame (the side nav, paper cards, the footer): nothing in
// that layout depends on being signed out.
function TripPage() {
  const { tripId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const { settings } = useMapSettings({ remote: true });
  const [trip, setTrip] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    setTrip(null);
    setError(null);
    // Its photos (TripPhotosSection's first page) alongside the trip, not after it
    preloadPhotoPage({ tripId, display: true });
    getTrip(tripId)
      .then(({ trip: loaded }) => {
        if (!cancelled) setTrip(loaded);
      })
      .catch((err) => {
        if (!cancelled) setError(err.friendlyMessage || 'This trip could not be opened.');
      });
    return () => {
      cancelled = true;
    };
  }, [tripId]);

  // The account's plan changed in this tab (a free trial started at a limit): the trip's
  // upload limits are read again, quietly (7 Dec 2026)
  useEffect(
    () =>
      onPlanChanged(() => {
        getTrip(tripId)
          .then(({ trip: loaded }) => setTrip((prev) => (prev && loaded && prev.id === loaded.id ? { ...prev, uploadRules: loaded.uploadRules } : prev)))
          .catch(() => {});
      }),
    [tripId],
  );

  return (
    <>
      <AppPageHead route={TRIP_PAGE_URL} title={trip?.title} />
      <PublicPageLayout mainProps={{ 'aria-busy': !trip && !error ? 'true' : undefined }}>
        {/* Signed in with an unverified email: nothing on the trip can change until it is */}
        <VerifyEmailBanner className='justify-self-start' />
        {error ? (
          <PaperCard title='Trip not found' titleId='trip-error-heading' headingLevel={1}>
            <InlineAlert>{error}</InlineAlert>
          </PaperCard>
        ) : null}
        {!trip && !error ? (
          <>
            {/* The page's heading while it loads; the trip's title takes its place (23 Nov 2026) */}
            <h1 className='sr-only'>Opening the trip</h1>
            {/* The site's own loading page, never a plain spinner (20 Dec 2026, the user's report) */}
            <TripLoading />
          </>
        ) : null}
        {trip ? (
          <TripView
            trip={trip}
            onTripChange={(updated) => setTrip((prev) => ({ ...prev, ...updated }))}
            styleId={settings.style}
            showAntarctica={settings.showAntarctica}
            currentUser={user}
            onDelete={async () => {
              await deleteTrip(trip.id);
              forgetMapLists();
              // Its map's trips and folders are out of date: what the map page kept of it goes
              // (1 Jan 2027, the browser test run's finding 31)
              forgetMap(trip.mapId, [trip.id]);
              // Back to its map, or to your own when you were added to the trip alone
              navigate(trip.canOpenMap ? mapPath(trip.mapId) : MAP_PAGE_URL, { replace: true });
            }}
            onLeft={() => {
              forgetMapLists();
              navigate(MAP_PAGE_URL, { replace: true });
            }}
          />
        ) : null}
      </PublicPageLayout>
    </>
  );
}

export default TripPage;
