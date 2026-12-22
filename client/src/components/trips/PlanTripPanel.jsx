import React, { useState } from 'react';
import { createPortal } from 'react-dom';
import { useNavigate } from 'react-router-dom';
// Constants
import { tripPath } from '@/utils/constants/routes';
// API
import { createStop } from '@/api/travelApi';
// Hooks
import usePlanTripPicture from '@/hooks/usePlanTripPicture';
// Utils
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { tripFacts } from '@/utils/trips/planTripFacts';
import { firstStopFor } from '@/utils/trips/plannedTrips';
import { plannedStop, stopBody, stopPlace } from '@/utils/trips/plannedStops';
// Components
import Modal from '@/components/common/Modal';
import PlanTripCover from './PlanTripCover';
import PlanTripStops from './PlanTripStops';
import TripForm from './TripForm';

// Planning a trip (15 Dec 2026, the user's wish: "the plan a trip section should open in a new
// container so we can fit stuff in better and add more details about planning a trip"; it was a
// form at the top of the trips list). Opened by the trips panel's "Plan a new trip", and by a
// place's ticket's "Plan a trip" (`planCountry`: the form titled "Trip to <place>", the place its
// first stop). Since 19 Dec 2026 (the user's design, "it should work a lot like the one shot
// container") it's a dialog over the map as Life's One Shots' is (portalled), a narrow card as
// tall as what's in it on every screen, as drawn: its first stop's picture across its top, else
// the world map in its countries' colours (the user: "a picture of the world … but lots of
// countries"), with "Plan a trip" and its first stop under it (PlanTripHero), then the form in the
// planner's look (TripForm `planner`) with its stops (PlanTripStops: the same day, the user's wish,
// as many as wanted, in many countries or several in one). Cancel, the close stamp, Escape and the
// dimmed map go back to what opened it (MapExperience's `back`); "Create trip" makes the trip,
// then its stops in their order (one that fails is left for the trip's page), then opens its page.
// Since 23 Dec 2026 (the user's design "Route, cover and steps", tried in the design lab) the top
// is a live cover (PlanTripCover: the picture sharp to its edge, "Plan a trip", the trip's name
// and its dates, days and stops as they're typed) and under it three steps (PlanTripSteps): Where
// (the route, PlanTripStops), When (days, status), Name it (title, notes, who's going), Back and
// Next between them and "Create trip" on the last.
// Still named a panel: the map page's `planTrip` panel.
function PlanTripPanel({ travellers = [], planCountry = null, onCreate, onClose }) {
  const navigate = useNavigate();
  const place = planCountry ? COUNTRY_BY_CODE[planCountry] : null;
  const [stops, setStops] = useState(() => (place ? [plannedStop(firstStopFor(place.code, place.name), place.code)] : []));
  // The first stop names the ribbon and picks the picture: a region's own (Bali), else its country
  const firstCode = stopPlace(stops[0]);
  const picture = usePlanTripPicture(firstCode);
  const [step, setStep] = useState(0);
  // The trip as it's typed, for the cover
  const [values, setValues] = useState({ title: place ? `Trip to ${place.name}` : '', startDate: '', endDate: '' });

  return createPortal(
    <Modal
      title='Plan a trip'
      onClose={onClose}
      planner
      hero={(titleId) => (
        <PlanTripCover titleId={titleId} picture={picture} title={values.title} facts={tripFacts(values.startDate, values.endDate, stops.length)} />
      )}
    >
      <div className='grid gap-4' data-plan-trip=''>
        <TripForm
          planner
          submitLabel='Create trip'
          initial={place ? { title: `Trip to ${place.name}` } : undefined}
          travellers={travellers}
          step={step}
          onStep={setStep}
          onValues={setValues}
          suggested={{ startDate: stops[0]?.arriveOn, endDate: stops.at(-1)?.leaveOn }}
          onCancel={onClose}
          beforeButtons={<PlanTripStops stops={stops} onChange={setStops} />}
          onSubmit={async (body) => {
            const trip = await onCreate(body);
            // Its stops in their order; one that fails is still there to add on the trip's page
            for (const stop of stops) await createStop(trip.id, stopBody(stop)).catch(() => {});
            navigate(tripPath(trip.id));
          }}
        />
      </div>
    </Modal>,
    document.body,
  );
}

export default PlanTripPanel;
