import React from 'react';
import { useNavigate } from 'react-router-dom';
// Constants
import { tripPath } from '@/utils/constants/routes';
// API
import { createStop } from '@/api/travelApi';
// Utils
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { firstStopFor } from '@/utils/trips/plannedTrips';
// Components
import MapPanel from '@/components/map/MapPanel';
import TripForm from './TripForm';

// Planning a trip, in a panel of its own (15 Dec 2026, the user's wish: "the plan a trip section
// should open in a new container so we can fit stuff in better and add more details about
// planning a trip"; it was a form at the top of the trips list). Opened by the trips panel's
// "Plan a new trip", and by a place's ticket's "Plan a trip" (`planCountry`: the form titled
// "Trip to <place>", the place the new trip's first stop). Cancel and the close stamp go back
// to what opened it (MapExperience's `back`); once made, the trip's own page opens.
function PlanTripPanel({ travellers = [], planCountry = null, onCreate, onClose }) {
  const navigate = useNavigate();
  const place = planCountry ? COUNTRY_BY_CODE[planCountry] : null;

  return (
    <MapPanel title='Plan a trip' onClose={onClose} roomy>
      <div className='grid content-start gap-4' data-plan-trip=''>
        <p className='text-sm'>
          {place
            ? `A trip to ${place.name}: it starts with ${place.name} as its first stop, and you can add more on the trip’s page.`
            : 'Give it a name, and its days if you know them. Its stops, photos and moments go on the trip’s own page once it’s made.'}
        </p>
        <TripForm
          initial={place ? { title: `Trip to ${place.name}` } : undefined}
          travellers={travellers}
          onCancel={onClose}
          onSubmit={async (body) => {
            const trip = await onCreate(body);
            // The place as its first stop; if that fails, the trip is still there to add it on its page
            if (place) await createStop(trip.id, firstStopFor(place.code, place.name)).catch(() => {});
            navigate(tripPath(trip.id));
          }}
        />
      </div>
    </MapPanel>
  );
}

export default PlanTripPanel;
