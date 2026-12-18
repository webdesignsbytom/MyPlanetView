import React, { useId, useState } from 'react';
// Icons
import { FiBookOpen, FiBriefcase, FiCheck, FiGlobe, FiMapPin, FiUsers } from 'react-icons/fi';
import { LuLandmark } from 'react-icons/lu';
// Hooks
import useSplitUk from '@/hooks/useSplitUk';
import useLandmarks from '@/hooks/useLandmarks';
// Components
import TickLabel from './tick/TickLabel';
import BucketTickWhen from './tick/BucketTickWhen';
import BucketTickPeople from './tick/BucketTickPeople';
import BucketTickPhotos from './tick/BucketTickPhotos';
import BucketTickSpot from './tick/BucketTickSpot';
import PhotoUploader from '@/components/photos/PhotoUploader';
import TripTravellerChips from '@/components/trips/TripTravellerChips';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import GroupedOptionSelect from '@/components/ui/GroupedOptionSelect';
import CheckboxInput from '@/components/ui/CheckboxInput';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import { MOMENT_PHOTOS_MAX, MOMENT_PLACE_MAX, MOMENT_TEXT_MAX } from '@/utils/moments/momentKinds';
import { momentDateBody, momentDateFields } from '@/utils/moments/momentDates';
import { countryName, countryOptionGroupsFor } from '@/utils/map/countries';
import { othersOnMap } from '@/utils/map/mapPeople';
import { addPerson } from '@/utils/moments/peopleMet';

// The form's one line, above the foot (none between a column's sections, nor between two fields
// side by side: 19 Dec 2026, the user's wishes; 0.75rem between them, as most of the site's forms)
const RULE = 'h-px bg-atlas-gold-muted/40';
// Two fields side by side from sm; one to a row on a phone
const PAIR = 'grid gap-3 sm:grid-cols-2 sm:gap-x-3';
// The legend of "Who it's about", drawn as the form's other headings (TickLabel)
const WHO_LEGEND = 'w-full pb-2 text-base text-atlas-cream sm:text-lg';

/**
 * Ticking a bucket list item off (18 Dec 2026, the user's design; it was the moment form's bucket
 * mode until then, and the user: "dont touch moments at all"). Saved as the item's tick (behind the
 * scenes a moment of the kind BUCKET_LIST, docs/API.md "Bucket list"), with its title the item's.
 * Two columns from lg, one on a phone:
 *   - the story, when (BucketTickWhen) and the trip (`trips`, the map's own), who it's about (the
 *     map's other travellers only: never its own people, 15 Dec 2026, the user's wish, so on a
 *     solo or couple's map the people met there take the row) and the people met there
 *     (BucketTickPeople), and the photos (BucketTickPhotos: the map's, `photoSource`, or new ones
 *     uploaded with `uploader`, the map page's upload settings);
 *   - the country (starting at the item's), a landmark in it or a town, and a pin on the exact
 *     spot (BucketTickSpot: a photo's location, the device's, or the big map; a small map of the
 *     country under them);
 *   - along the foot "Hide from viewers", and while the chosen country has no status on the map
 *     (`visitStatusOf(code)`), "Mark <country> as visited", ticked to start with; Cancel and
 *     "Tick it off".
 * `create(body)` saves it (answering `{ moment, … }`); the country is marked after, waited for
 * (`onMarkVisit('VISITED', code)`), then `onSaved(answer)`.
 */
function BucketTickForm({ item, create, trips = null, travellers = [], photoSource, uploader = null, visitStatusOf = null, onMarkVisit, onSaved, onCancel }) {
  const uid = useId();
  const [form, setForm] = useState(() => ({
    text: '',
    date: momentDateFields(null),
    countryCode: item.countryCode || '',
    landmarkId: item.landmark?.id || '',
    placeName: '',
    spot: null,
    tripId: '',
    travellerIds: [],
    peopleMet: [],
    personDraft: '',
    photos: [],
    hidden: false,
    markVisit: true,
  }));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const splitUk = useSplitUk();
  const country = form.countryCode;
  const { landmarks } = useLandmarks(country, { enabled: Boolean(country) });
  const others = othersOnMap(travellers);

  const set = (key) => (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
    setForm((prev) => ({ ...prev, [key]: value, ...(key === 'countryCode' ? { landmarkId: '' } : {}) }));
  };
  const setValue = (key) => (value) => setForm((prev) => ({ ...prev, [key]: value }));

  const status = visitStatusOf ? visitStatusOf(country) : null;
  const offerVisit = !status && Boolean(onMarkVisit) && Boolean(country);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    if (!country) return setError('Choose the country it happened in.');
    const date = momentDateBody(form.date);
    if (date.error) return setError(date.error);

    setSaving(true);
    try {
      const body = {
        text: form.text.trim() || null,
        ...date,
        countryCode: country,
        landmarkId: form.landmarkId || null,
        placeName: form.placeName.trim() || null,
        spot: form.spot ? { latitude: form.spot.latitude, longitude: form.spot.longitude, shared: Boolean(form.spot.shared) } : null,
        hidden: form.hidden,
        travellerIds: form.travellerIds,
        // A name typed but not added yet is saved with the rest
        peopleMet: addPerson(form.peopleMet, form.personDraft),
        photoIds: form.photos.map((p) => p.id),
        ...(trips ? { tripId: form.tripId || null } : {}),
      };
      const answer = await create(body);
      // The country is marked as offered, waited for, so the map's refresh that follows sees it
      if (offerVisit && form.markVisit) {
        try {
          await onMarkVisit('VISITED', country);
        } catch {
          // The tick is saved; the map says the mark didn't take
        }
      }
      onSaved(answer);
    } catch (err) {
      setError(err.friendlyMessage || 'It could not be ticked off just now.');
      setSaving(false);
    }
  };

  const people = (
    <BucketTickPeople
      names={form.peopleMet}
      draft={form.personDraft}
      onChange={setValue('peopleMet')}
      onDraftChange={setValue('personDraft')}
    />
  );
  const upload = uploader ? (
    <PhotoUploader
      {...uploader}
      // The drop box alone: the photos go where "Country" says (the form asks already)
      countryCode={country}
      dropOnly
      // In its own dialog (as Life's One Shots' tick): only as many as still fit, each a small preview
      maxFiles={Math.max(0, MOMENT_PHOTOS_MAX - form.photos.length)}
      previews
      // Each new photo or video joins the tick as it's saved, up to its most
      onUploaded={(photo) => {
        if (photo) {
          setForm((prev) =>
            prev.photos.length >= MOMENT_PHOTOS_MAX || prev.photos.some((p) => p.id === photo.id)
              ? prev
              : { ...prev, photos: [...prev.photos, { id: photo.id, thumbUrl: photo.thumbUrl }] },
          );
        }
        uploader.onUploaded?.(photo);
      }}
    />
  ) : null;

  return (
    <form onSubmit={handleSubmit} className='grid gap-5' noValidate data-bucket-tick-form={item.id}>
      <div className='grid gap-3 lg:grid-cols-[minmax(0,1fr)_1px_minmax(0,1fr)] lg:gap-x-7'>
        {/* The tick itself: what happened, when, who, the photos */}
        <div className='grid content-start gap-3' data-tick-column='story'>
          <div className='grid gap-2'>
            <TickLabel icon={<FiBookOpen />} htmlFor={`${uid}-text`}>
              The story
            </TickLabel>
            <TextAreaInput id={`${uid}-text`} value={form.text} onChange={set('text')} rows={4} maxLength={MOMENT_TEXT_MAX} />
          </div>
          <div className={trips ? PAIR : 'grid'}>
            <BucketTickWhen idPrefix={`${uid}-date`} value={form.date} onChange={setValue('date')} />
            {trips ? (
              <>
                <div className='grid content-start gap-2'>
                  <TickLabel icon={<FiBriefcase />} htmlFor={`${uid}-trip`}>
                    Trip
                  </TickLabel>
                  <PlainOptionSelect
                    id={`${uid}-trip`}
                    value={form.tripId}
                    onChange={set('tripId')}
                    options={[{ value: '', label: 'Not on a trip' }, ...trips.map((t) => ({ value: t.id, label: t.title }))]}
                  />
                </div>
              </>
            ) : null}
          </div>
          {others.length ? (
            <div className={PAIR}>
              <TripTravellerChips
                legend={
                  <span className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2.5'>
                    <span aria-hidden='true' className='grid text-xl text-atlas-gold'>
                      <FiUsers />
                    </span>
                    <span>Who it’s about</span>
                  </span>
                }
                legendClassName={WHO_LEGEND}
                travellers={others}
                selectedIds={form.travellerIds}
                onChange={setValue('travellerIds')}
              />
              {people}
            </div>
          ) : (
            people
          )}
          <BucketTickPhotos source={photoSource} chosen={form.photos} onChange={setValue('photos')} upload={upload} trips={trips} />
        </div>

        <span aria-hidden='true' className='hidden w-px self-stretch bg-atlas-gold-muted/40 lg:block' />

        {/* Where it was */}
        <div className='grid content-start gap-3 lg:grid-rows-[auto_auto_minmax(0,1fr)] lg:content-stretch' data-tick-column='place'>
          <div className='grid gap-2'>
            <TickLabel icon={<FiGlobe />} htmlFor={`${uid}-country`} required>
              Country
            </TickLabel>
            <GroupedOptionSelect
              id={`${uid}-country`}
              value={form.countryCode}
              onChange={set('countryCode')}
              groups={countryOptionGroupsFor(splitUk)}
              placeholder='Choose a country'
              required
            />
          </div>
          <div className={PAIR}>
            <div className='grid content-start gap-2'>
              <TickLabel icon={<LuLandmark />} htmlFor={`${uid}-landmark`}>
                Landmark
              </TickLabel>
              <PlainOptionSelect
                id={`${uid}-landmark`}
                value={form.landmarkId}
                onChange={set('landmarkId')}
                disabled={!landmarks.length}
                options={[{ value: '', label: landmarks.length ? 'None' : 'None known' }, ...landmarks.map((l) => ({ value: l.id, label: l.name }))]}
              />
            </div>
            <div className='grid content-start gap-2'>
              <TickLabel icon={<FiMapPin />} htmlFor={`${uid}-place`}>
                Town or place
              </TickLabel>
              <TextInput id={`${uid}-place`} value={form.placeName} onChange={set('placeName')} maxLength={MOMENT_PLACE_MAX} />
            </div>
          </div>
          <BucketTickSpot value={form.spot} onChange={setValue('spot')} photos={form.photos} countryCode={country} />
        </div>
      </div>

      <span aria-hidden='true' className={RULE} />
      <InlineAlert>{error}</InlineAlert>
      {/* The two choices on the left, the buttons on the right; stacked on a phone */}
      <div className='grid items-center gap-4 sm:grid-cols-[minmax(0,1fr)_auto]' data-tick-foot=''>
        <div className='grid gap-3 sm:grid-flow-col sm:justify-start sm:gap-8'>
          <CheckboxInput id={`${uid}-hidden`} checked={form.hidden} onChange={set('hidden')} label='Hide from viewers' />
          {offerVisit ? <CheckboxInput id={`${uid}-mark`} checked={form.markVisit} onChange={set('markVisit')} label={`Mark ${countryName(country)} as visited`} /> : null}
        </div>
        <div className='grid grid-cols-2 gap-3 sm:grid-cols-[auto_auto]' data-tick-buttons=''>
          <Button quiet onClick={onCancel}>
            Cancel
          </Button>
          <Button type='submit' busy={saving}>
            <FiCheck aria-hidden='true' className='self-center' />
            <span>Tick it off</span>
          </Button>
        </div>
      </div>
    </form>
  );
}

export default BucketTickForm;
