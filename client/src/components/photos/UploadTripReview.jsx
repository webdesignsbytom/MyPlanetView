import React, { useId } from 'react';
// Components
import Button from '@/components/common/Button';
import CheckboxInput from '@/components/ui/CheckboxInput';
import PanelEmptyState from '@/components/map/PanelEmptyState';
// Icons
import { FaCalendarAlt } from 'react-icons/fa';
// Utils
import { tripDatesOf } from '@/utils/trips/tripDates';
import { pluralCount } from '@/utils/functions/plural';

const number = (n) => Number(n).toLocaleString('en-GB');
const photosWord = (n) => pluralCount(n, 'photo');

// The uploader's step between choosing photos and sending them, when some were taken during
// one of the map's trips (15 Dec 2026, the user's wish: "a checkbox thats auto filled to say add
// photos to trip xyz"): a line per trip, ticked, "Add 12 photos to France in May" with the trip's
// days, then "Upload". `review` is the uploader's: `{ reading }` while the dates are read, else
// `{ files, groups: [{ trip, files, checked }] }`. `onToggle(index)`, `onUpload`, `onCancel`.
function UploadTripReview({ review, onToggle, onUpload, onCancel }) {
  const id = useId();
  if (review.reading) {
    return (
      <div className='grid' data-upload-trips='reading'>
        <PanelEmptyState busy shape='row' icon={<FaCalendarAlt />} title='Reading when your photos were taken…' />
      </div>
    );
  }
  const onTrips = review.groups.reduce((sum, group) => sum + group.files.length, 0);
  const others = review.files.length - onTrips;
  return (
    <fieldset className='grid gap-3 rounded-lg border px-3 pt-1 pb-3' data-upload-trips='ready'>
      <legend className='px-1 font-semibold'>Taken during your trips</legend>
      {review.groups.map((group, index) => (
        <CheckboxInput
          key={group.trip.id}
          id={`${id}-trip-${index}`}
          checked={group.checked}
          onChange={() => onToggle(index)}
          label={
            <span className='grid' data-upload-trip={group.trip.id}>
              <span className='font-semibold'>
                Add {photosWord(group.files.length)} to {group.trip.title}
              </span>
              {tripDatesOf(group.trip) ? <span className='text-xs opacity-80'>{tripDatesOf(group.trip)}</span> : null}
            </span>
          }
        />
      ))}
      {others ? <p className='text-sm'>{others === 1 ? 'The other photo goes in on no trip.' : `The other ${number(others)} go in on no trip.`}</p> : null}
      <p className='text-xs opacity-80'>You can change a photo’s trip later, when you edit it.</p>
      <div className='grid grid-flow-col justify-start gap-2'>
        <Button onClick={onUpload}>Upload {photosWord(review.files.length)}</Button>
        <Button quiet onClick={onCancel}>
          Cancel
        </Button>
      </div>
    </fieldset>
  );
}

export default UploadTripReview;
