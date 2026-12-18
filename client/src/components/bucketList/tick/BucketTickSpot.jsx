import React, { Suspense, lazy, useId, useState } from 'react';
// Icons
import { FiCamera, FiCrosshair, FiMap, FiMapPin } from 'react-icons/fi';
// Api
import { getPhoto } from '@/api/travelApi';
// Components
import TickLabel from './TickLabel';
import BucketTickMap from './BucketTickMap';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import CheckboxInput from '@/components/ui/CheckboxInput';
// Utils
import { googleMapsUrl, spotAudience, spotText } from '@/utils/moments/momentSpots';

// The big map to tap the spot on, when it's first wanted
const MomentSpotPicker = lazy(() => import('@/components/moments/MomentSpotPicker'));

const LOCATION_OPTIONS = { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 };
// The three ways, small, each its icon and words, side by side once there's room
const WAY = 'grid [&>button]:w-full [&>button]:items-center';

/**
 * The tick's pin, optional (18 Dec 2026, the user's design and choices: three buttons, no
 * dropdown; the small map a picture, the big map to pick): "Pin it on the map", then "Photo
 * location" (the first chosen photo that knows where it was taken), "Current location" (the
 * device's, asked only on a press) and "Choose on map" (the big map over the dialog:
 * MomentSpotPicker), then the small map of the chosen country with the pin on it, and once there's
 * a pin, where it is with a link to check it on Google Maps, whether everyone the map is shared
 * with sees the exact spot (off to start with), and "Take the pin off". `value` is
 * `{ latitude, longitude, shared }` or null; `onChange` gets the same.
 */
function BucketTickSpot({ value, onChange, photos = [], countryCode }) {
  const uid = useId();
  const [busy, setBusy] = useState(null);
  const [note, setNote] = useState(null);
  const [picking, setPicking] = useState(false);
  const pin = (spot) => onChange({ latitude: spot.latitude, longitude: spot.longitude, shared: value?.shared ?? false });

  const fromPhoto = async () => {
    setBusy('photo');
    setNote(null);
    try {
      for (const chosen of photos) {
        const { photo } = await getPhoto(chosen.id);
        if (Number.isFinite(photo?.latitude) && Number.isFinite(photo?.longitude)) {
          pin(photo);
          return;
        }
      }
      setNote('None of the chosen photos says where it was taken. Choose on the map instead.');
    } catch (err) {
      setNote(err.friendlyMessage || 'The photos could not be read just now.');
    } finally {
      setBusy(null);
    }
  };

  const fromDevice = () => {
    setNote(null);
    if (!navigator.geolocation) {
      setNote('This browser can’t say where it is. Choose on the map instead.');
      return;
    }
    setBusy('device');
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        setBusy(null);
        pin(coords);
      },
      (err) => {
        setBusy(null);
        setNote(
          err.code === err.PERMISSION_DENIED
            ? 'Your device didn’t share where it is. You can allow it in the browser’s settings, or choose on the map instead.'
            : 'Where you are couldn’t be found just now. Try again, or choose on the map instead.',
        );
      },
      LOCATION_OPTIONS,
    );
  };

  return (
    // Its heading and buttons, then the small map taking whatever room is left (the form's right
    // column stretches to the left one's height on a wide screen), the pin's details under it
    <div role='group' aria-labelledby={`${uid}-name`} className='grid grid-rows-[auto_minmax(0,1fr)] gap-3' data-tick-spot=''>
      <div className='grid gap-3'>
        <TickLabel as='span' id={`${uid}-name`} icon={<FiMapPin />}>
          Pin it on the map
        </TickLabel>
        <div className='grid gap-2 sm:grid-cols-3' data-tick-spot-ways=''>
          <span className={WAY}>
            <Button small quiet onClick={fromPhoto} disabled={!photos.length || Boolean(busy)} busy={busy === 'photo'}>
              <FiCamera aria-hidden='true' className='self-center' />
              <span>Photo location</span>
            </Button>
          </span>
          <span className={WAY}>
            <Button small quiet onClick={fromDevice} disabled={Boolean(busy)} busy={busy === 'device'}>
              <FiCrosshair aria-hidden='true' className='self-center' />
              <span>Current location</span>
            </Button>
          </span>
          <span className={WAY}>
            <Button small quiet onClick={() => setPicking(true)} disabled={!countryCode || Boolean(busy)}>
              <FiMap aria-hidden='true' className='self-center' />
              <span>Choose on map</span>
            </Button>
          </span>
        </div>
        <InlineAlert>{note}</InlineAlert>
      </div>

      {/* A second row for the pin's details only once there's a pin: an empty one would keep its gap */}
      <div className={`grid gap-3 ${value ? 'grid-rows-[minmax(0,1fr)_auto]' : 'grid-rows-[minmax(0,1fr)]'}`}>
        <BucketTickMap countryCode={countryCode} spot={value} />

        {value ? (
          <div className='grid gap-2' data-tick-spot-pinned=''>
            <p className='text-sm'>
              Pinned at {spotText(value)} ·{' '}
              <a href={googleMapsUrl(value)} target='_blank' rel='noopener noreferrer' referrerPolicy='no-referrer' className='underline'>
                Check it on Google Maps<span className='sr-only'> (opens in a new tab)</span>
              </a>
            </p>
            <CheckboxInput
              id={`${uid}-shared`}
              checked={value.shared}
              onChange={(e) => onChange({ ...value, shared: e.target.checked })}
              label='Show the exact spot to everyone the map is shared with'
            />
            <p className='text-xs text-atlas-muted'>{spotAudience(value.shared)}.</p>
            <span className='grid justify-start'>
              <Button small quiet onClick={() => onChange(null)}>
                Take the pin off
              </Button>
            </span>
          </div>
        ) : null}
      </div>

      {picking ? (
        <Suspense fallback={null}>
          <MomentSpotPicker
            countryCode={countryCode}
            value={value}
            onPick={(spot) => {
              pin(spot);
              setPicking(false);
            }}
            onClose={() => setPicking(false)}
          />
        </Suspense>
      ) : null}
    </div>
  );
}

export default BucketTickSpot;
