import React, { useId, useState } from 'react';
import { createPortal } from 'react-dom';
import { IoAdd } from 'react-icons/io5';
// Api
import { createTrip } from '@/api/travelApi';
// Components
import Button from '@/components/common/Button';
import Modal from '@/components/common/Modal';
import CheckboxInput from '@/components/ui/CheckboxInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import TripForm from '@/components/trips/TripForm';

const PICK = 'Choose a trip';

/**
 * "Add these photos to a trip" in the photo scan's upload step (22 Dec 2026, the user's wish): a
 * tick that opens a dropdown of the map's trips, and a plus that makes a new one in a dialog over
 * the page, so the person keeps their place in the upload. `value` is `{ on, tripId }`; the new
 * trip is handed up (`onCreated(trip)`) and chosen. A linked group trip never takes photos.
 */
function ScanAddToTrip({ mapId, trips, value, onChange, onCreated }) {
  const uid = useId();
  const [making, setMaking] = useState(false);
  const own = trips.filter((trip) => !trip.linked);
  const options = [{ value: '', label: PICK }, ...own.map((trip) => ({ value: trip.id, label: trip.title }))];

  const create = async (body) => {
    const { trip } = await createTrip(mapId, body);
    onCreated(trip);
    onChange({ on: true, tripId: trip.id });
    setMaking(false);
  };

  return (
    <div className='grid gap-3' data-scan-add-to-trip=''>
      <CheckboxInput
        id={`${uid}-on`}
        checked={value.on}
        onChange={() => onChange({ ...value, on: !value.on })}
        label={<span className='font-medium'>Add these photos to a trip</span>}
      />
      {value.on ? (
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2' data-scan-trip-picker=''>
          <PlainOptionSelect
            id={`${uid}-trip`}
            value={value.tripId}
            onChange={(e) => onChange({ ...value, tripId: e.target.value })}
            options={options}
            ariaLabel='Trip to add the photos to'
          />
          <Button
            small
            quiet
            onClick={() => setMaking(true)}
            ariaLabel='Make a new trip'
            className='aspect-square !rounded-full [--btn-pad-x:0.5rem]! [--btn-pad-y:0.5rem]!'
          >
            <IoAdd aria-hidden='true' />
          </Button>
        </div>
      ) : null}
      {making
        ? createPortal(
            <Modal title='New trip' onClose={() => setMaking(false)} closeOutside={false}>
              <TripForm showTravellers={false} onSubmit={create} onCancel={() => setMaking(false)} />
            </Modal>,
            document.body,
          )
        : null}
    </div>
  );
}

export default ScanAddToTrip;
