import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
// Api
import { createMap, getMap, getMyMaps, updateMap } from '@/api/travelApi';
import { getTrial, syncBilling } from '@/api/plansApi';
// Constants
import { ACCOUNT_PAGE_URL, MAP_PAGE_URL, WELCOME_PAGE_URL, scanPath } from '@/utils/constants/routes';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Icons
import { IoMap } from 'react-icons/io5';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import TravelTicket from '@/components/auth/TravelTicket';
import MapSetupForm from '@/components/onboarding/MapSetupForm';
import InlineAlert from '@/components/common/InlineAlert';
import CheckboxInput from '@/components/ui/CheckboxInput';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import AppLink from '@/components/common/AppLink';
// Utils
import { saveMapSetup } from '@/utils/map/saveMapSetup';
import { splitFullName } from '@/utils/map/travellerNames';
import { trackCheckoutPaid, trackMapSetUp, trackTrialReturned } from '@/utils/analytics/siteActions';
import { TRIAL_REFUSED_TEXT } from '@/utils/plans/trials';

// Back from Checkout: Stripe's news of the subscription may land a moment after the person does,
// so whether its free days were refused (one free trial per card) is asked again then
const REREAD_AFTER_MS = [3000, 8000];

// A note on the ticket (back from Checkout, the link to verify): drawn as the account page's
// founding members' note (PlanChoices NOTICE), a gold edge on the raised card colour in the card's
// own words, in light and dark mode. 27 Dec 2026, the user: the green "thank you" box "looks terrible"
const NOTE = 'rounded-lg border border-atlas-gold/70 bg-atlas-raised/60 px-4 py-3 text-sm leading-relaxed';

// After sign-up: who your map is for (solo, couple or family) and who travels. It sets up
// the map the server made for you; if there isn't one, it makes it. "Then scan a folder of my
// photos" (job 17) goes on to the photo scan for that map instead of the map itself.
// Back from the plan page's Checkout (`?billing=trial|success`; 25 Dec 2026) it says so, and counts
// it once, as the account page does. Free days refused, as the card had a free trial on another
// account (26 Dec 2026), it says that instead.
function WelcomePage() {
  const navigate = useNavigate();
  const { search } = useLocation();
  const billingReturn = new URLSearchParams(search).get('billing');
  const { user } = useAuth();

  useEffect(() => {
    if (billingReturn === 'success') trackCheckoutPaid('plan');
    if (billingReturn === 'trial') trackTrialReturned();
  }, [billingReturn]);

  const [trialRefused, setTrialRefused] = useState(false);
  useEffect(() => {
    if (billingReturn !== 'trial' && billingReturn !== 'success') return undefined;
    let stopped = false;
    const check = () =>
      getTrial()
        // Each read wins: a plan paid for straight after a refusal clears it once Stripe's news lands
        .then((answer) => {
          if (!stopped && answer) setTrialRefused(Boolean(answer.trialRefused));
        })
        .catch(() => {});
    // What was paid for, recorded first: the server asks Stripe for it rather than waiting for
    // Stripe's notice (27 Dec 2026), so the map and the account page show the plan at once
    syncBilling()
      .catch(() => {})
      .then(check);
    const timers = REREAD_AFTER_MS.map((ms) => setTimeout(check, ms));
    return () => {
      stopped = true;
      timers.forEach(clearTimeout);
    };
  }, [billingReturn]);
  const [map, setMap] = useState(undefined); // undefined: loading; null: no map yet
  const accountNames = splitFullName(user?.name);
  const [error, setError] = useState(null);
  const [thenScan, setThenScan] = useState(false);

  useEffect(() => {
    let cancelled = false;
    getMyMaps()
      .then(async ({ maps }) => {
        const own = (maps || []).find((m) => m.isDefault && m.role === 'OWNER') || (maps || []).find((m) => m.role === 'OWNER');
        const detail = own ? (await getMap(own.id)).map : null;
        if (!cancelled) setMap(detail);
      })
      .catch((err) => {
        if (!cancelled) setError(err.friendlyMessage || 'Your map could not be loaded.');
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const handleSubmit = async (form) => {
    let mapId = map?.id ?? null;
    if (map) {
      await saveMapSetup(map.id, map, form);
    } else {
      const created = await createMap({
        name: form.name.trim(),
        groupType: form.groupType,
        travellers: form.travellers
          .filter((t) => t.name.trim())
          .map((t) => ({
            name: t.name.trim(),
            lastName: (t.lastName || '').trim() || null,
            birthCountryCode: t.birthCountryCode || null,
            favouriteCountryCode: t.favouriteCountryCode || null,
          })),
      });
      // A new map starts with the UK as its four nations (the server's default since 18 Nov
      // 2026): only turning that off needs saying (19 Nov 2026, the audit)
      if (!form.splitUk && created?.map?.id) await updateMap(created.map.id, { splitUk: false });
      mapId = created?.map?.id ?? null;
    }
    // Who the map is for, nothing about them (utils/analytics/siteActions.js)
    trackMapSetUp(form.groupType);
    navigate(thenScan && mapId ? scanPath(mapId) : MAP_PAGE_URL, { replace: true });
  };

  return (
    <>
      <AppPageHead route={WELCOME_PAGE_URL} />
      {/* A bit wider than the sign-in pages (25 Dec 2026, the user's wish) */}
      <AppPageShell width='max-w-4xl' mainProps={{ 'aria-labelledby': 'welcome-heading', 'aria-describedby': 'welcome-intro' }}>
        {/* Check-in after the sign-up page's boarding pass: the same ticket, with the map's
            set-up (the settings panel's form, so its paper fields too) on the cream */}
        <TravelTicket
          kicker='Check-in'
          title={`Welcome${user?.name ? `, ${user.name}` : ''}`}
          headingId='welcome-heading'
          subtitle='Tell us who this map is for. A couple or a family share one map: add everyone who travels, children included. Anyone can have their own login later, and you can change all of this in the map’s settings.'
          subtitleId='welcome-intro'
          stub={['Check-in', 'Gate: Your map', 'Seat: Window']}
          stamp={['Bon', 'voyage']}
          widthClassName=''
        >
          <div className='grid gap-5'>
            {trialRefused ? (
              <p role='status' className={NOTE} data-welcome-note='trial-refused'>
                {TRIAL_REFUSED_TEXT}{' '}
                <AppLink to={`${ACCOUNT_PAGE_URL}#account-plan-heading`} label='See the plans' className='font-semibold underline' />
              </p>
            ) : billingReturn === 'trial' ? (
              <p role='status' className={NOTE} data-welcome-note='trial'>
                Your free trial has started: nothing is charged until it ends, and we email you a week before.
              </p>
            ) : billingReturn === 'success' ? (
              <p role='status' className={NOTE} data-welcome-note='paid'>
                Thank you: your payment went through. Your plan shows on your account page as soon as Stripe confirms it.
              </p>
            ) : null}
            {user?.emailVerified === false ? (
              <p className={NOTE} data-welcome-note='verify'>
                We’ve emailed a link to {user.email}. Setting up your map works now; once you’ve verified your address,
                you can add countries, trips and photos.
              </p>
            ) : null}
            <InlineAlert>{error}</InlineAlert>
            {map === undefined && !error ? (
              <PanelEmptyState busy shape='card' icon={<IoMap />} title='Opening your map…' />
            ) : null}
            {map !== undefined ? (
              <MapSetupForm
                initial={
                  map || {
                    name: '',
                    groupType: 'SOLO',
                    splitUk: true,
                    // The account's name as a first and a last name, as the server names the
                    // default map's traveller (2 Jan 2027, the browser test run's finding 5)
                    travellers: [{ name: accountNames.firstName, lastName: accountNames.lastName, birthCountryCode: '', favouriteCountryCode: '' }],
                  }
                }
                submitLabel='Start my map'
                onSubmit={handleSubmit}
                beforeSubmit={
                  <div className='grid gap-1' data-welcome-scan>
                    <CheckboxInput
                      id='welcome-then-scan'
                      checked={thenScan}
                      onChange={(e) => setThenScan(e.target.checked)}
                      label='Then scan a folder of my photos to find the countries I’ve been to'
                    />
                    <p className='text-sm opacity-80'>Your photos are read on this computer; nothing is uploaded unless you choose.</p>
                  </div>
                }
              />
            ) : null}
          </div>
        </TravelTicket>
      </AppPageShell>
    </>
  );
}

export default WelcomePage;
