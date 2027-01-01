import React, { useEffect, useId, useState } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
// Api
import { acceptTripOffer, declineTripOffer, getTripOffer } from '@/api/tripOffersApi';
import { continueTravelCopy } from '@/api/travelCopiesApi';
// Constants
import { LOGIN_PAGE_URL, SENT_TRIP_PAGE_URL, SIGN_UP_PAGE_URL, mapPath } from '@/utils/constants/routes';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Icons
import { FiSend } from 'react-icons/fi';
// Utils
import { forgetMapLists, myMaps } from '@/utils/map/mapListCache';
import { forgetMap } from '@/utils/data/panelCache';
import { copyContents, copyStatusText } from '@/utils/travelCopies/travelCopyWords';
import { forgetCopiedOnto } from '@/utils/travelCopies/travelCopyCache';
import { offerKeyBody } from '@/utils/trips/tripOffers';
import { tripDatesOf } from '@/utils/trips/tripDates';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import TravelTicket from '@/components/auth/TravelTicket';
import InlineAlert from '@/components/common/InlineAlert';
import Button from '@/components/common/Button';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';

// The maps a trip can be saved to: the ones you own or co-own
const canSaveTo = (map) => map.role === 'OWNER' || map.role === 'CO_OWNER';

/**
 * A trip someone sent you (docs/API.md "Sending a trip"; 25 Dec 2026, the user's wish: "They just
 * have to login and press accept and get a copy saved on their account"), from its email's link
 * (`:key` its token) or "Sent to you" in Your maps (its id). Signed out: what it is, who sent it,
 * then sign in (back here) or sign up with its address, which that link verifies. Signed in with
 * that address: choose one of your maps, save it, and watch it copy (the travel copy's runs) until
 * it's there; or "No thanks", which the sender only ever sees as "not accepted".
 */
function SentTripPage() {
  const { key } = useParams();
  const location = useLocation();
  const { isAuthenticated, loading, user } = useAuth();
  const selectId = useId();
  // What was sent, or false when the link no longer works
  const [offer, setOffer] = useState(null);
  const [maps, setMaps] = useState(null);
  const [mapId, setMapId] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  // The copy once saving starts, and "No thanks" once said
  const [copy, setCopy] = useState(null);
  const [declined, setDeclined] = useState(false);

  useEffect(() => {
    if (loading) return undefined;
    let live = true;
    getTripOffer(key)
      .then(({ offer: found }) => live && setOffer(found || false))
      .catch(() => live && setOffer(false));
    return () => {
      live = false;
    };
  }, [loading, isAuthenticated, key]);

  // Your maps to save it to, once it's yours to save
  const forYou = Boolean(isAuthenticated && offer?.forYou);
  useEffect(() => {
    if (!forYou || !user?.id) return undefined;
    let live = true;
    myMaps
      .load(user.id)
      .then((list) => {
        if (!live) return;
        const mine = (list || []).filter(canSaveTo);
        setMaps(mine);
        setMapId((chosen) => chosen || (mine.find((m) => m.isDefault) || mine[0])?.id || '');
      })
      .catch((err) => live && setError(err.friendlyMessage || 'Your maps could not be loaded.'));
    return () => {
      live = false;
    };
  }, [forYou, user?.id]);

  // Copying: one more run at a time until it's done
  useEffect(() => {
    if (copy?.status !== 'APPROVED') return undefined;
    let live = true;
    continueTravelCopy(copy.id)
      .then(({ request }) => {
        // Each run adds the trip's photos and moments to your map: what the map page kept of it
        // goes, so they show there (1 Jan 2027, the browser test run's finding 31, as /scan)
        forgetCopiedOnto(request);
        if (live && request) setCopy(request);
      })
      .catch((err) => live && setError(err.friendlyMessage || 'Copying stopped. It carries on by itself: check your map later.'));
    return () => {
      live = false;
    };
  }, [copy]);

  const save = async () => {
    setBusy(true);
    setError(null);
    try {
      const { copy: started } = await acceptTripOffer({ ...offerKeyBody(key), mapId });
      forgetMapLists();
      forgetMap(mapId);
      setCopy(started);
    } catch (err) {
      setError(err.friendlyMessage || 'The trip could not be saved.');
    } finally {
      setBusy(false);
    }
  };

  const decline = async () => {
    setBusy(true);
    setError(null);
    try {
      await declineTripOffer(offerKeyBody(key));
      setDeclined(true);
    } catch (err) {
      setError(err.friendlyMessage || 'That could not be saved.');
    } finally {
      setBusy(false);
    }
  };

  const back = { from: location.pathname };
  const signUpState = offer && !offerKeyBody(key).id ? { ...back, tripOffer: { token: key, email: offer.email, name: offer.name || '' } } : back;
  const dates = offer ? tripDatesOf(offer.trip) : null;
  const contents = offer ? copyContents({ trips: 1, photos: offer.photos, moments: offer.moments }) : null;
  const done = copy?.status === 'DONE';

  return (
    <>
      <AppPageHead route={SENT_TRIP_PAGE_URL} />
      <AppPageShell width='max-w-2xl' mainProps={{ 'aria-labelledby': 'sent-trip-heading' }}>
        <TravelTicket kicker='Sent to you' title='A trip for your map' headingId='sent-trip-heading' stub={['Sent with love', 'Keep it', 'Seat: Window']} widthClassName=''>
          <div className='grid gap-4' data-sent-trip=''>
            {loading || offer === null ? <PanelEmptyState busy shape='card' icon={<FiSend />} title='Opening the trip…' /> : null}

            {offer === false && !copy && !declined ? (
              <InlineAlert tone='info'>
                This link has expired or has already been used. If you’ve saved the trip already, it’s on your map. Otherwise, ask
                the person who sent it to send it again.
              </InlineAlert>
            ) : null}

            {offer ? (
              <div className='grid gap-1' data-sent-trip-what=''>
                <p className='font-medium leading-relaxed'>
                  {offer.from} sent you a copy of “{offer.trip.title}”{offer.name ? `, for ${offer.name}` : ''}.
                </p>
                <p className='text-sm'>
                  {[dates, contents].filter(Boolean).join(' · ')}
                </p>
              </div>
            ) : null}

            <InlineAlert>{error}</InlineAlert>

            {offer && !loading && !isAuthenticated ? (
              <>
                <p className='leading-relaxed'>
                  New here? Create a free account with {offer.email}: it opens straight away, ready to save the trip. Already have
                  an account? Sign in.
                </p>
                <div className='grid grid-cols-[repeat(auto-fit,minmax(14rem,1fr))] gap-3'>
                  <Link to={LOGIN_PAGE_URL} state={back} className='btn-poster'>
                    Sign in
                  </Link>
                  <Link to={SIGN_UP_PAGE_URL} state={signUpState} className='btn-paper'>
                    Create an account
                  </Link>
                </div>
              </>
            ) : null}

            {offer && isAuthenticated && !offer.forYou ? (
              <InlineAlert tone='info'>
                This trip was sent to {offer.email}. Sign in with that address, and verify it, to save it to your map.
              </InlineAlert>
            ) : null}

            {forYou && !copy && !declined ? (
              maps === null ? (
                <PanelEmptyState busy shape='row' icon={<FiSend />} title='Loading your maps…' />
              ) : maps.length ? (
                <div className='grid gap-3'>
                  <FormField id={selectId} label='Save it to' align='start'>
                    <PlainOptionSelect
                      value={mapId}
                      onChange={(e) => setMapId(e.target.value)}
                      options={maps.map((m) => ({ value: m.id, label: m.name }))}
                    />
                  </FormField>
                  <div className='grid gap-2 sm:grid-row sm:justify-end' data-sent-trip-actions=''>
                    <Button quiet busy={busy} onClick={decline}>
                      No thanks
                    </Button>
                    <Button busy={busy} disabled={!mapId} onClick={save}>
                      Save to my map
                    </Button>
                  </div>
                </div>
              ) : (
                <InlineAlert tone='info'>You need a map of your own (or one you co-own) to save it to.</InlineAlert>
              )
            ) : null}

            {copy && !done ? <PanelEmptyState busy shape='row' icon={<FiSend />} title={copyStatusText(copy)} /> : null}
            {done ? (
              <div className='grid gap-3' data-sent-trip-done=''>
                <InlineAlert tone='good'>
                  Saved to “{copy.toMap.name}”: {copyStatusText(copy)}. It’s yours to keep.
                </InlineAlert>
                <Link to={mapPath(copy.toMap.id)} className='btn-poster justify-self-start'>
                  Open my map
                </Link>
              </div>
            ) : null}
            {declined ? <InlineAlert tone='info'>No problem: nothing was saved.</InlineAlert> : null}
          </div>
        </TravelTicket>
      </AppPageShell>
    </>
  );
}

export default SentTripPage;
