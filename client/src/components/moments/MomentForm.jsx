import React, { useId, useRef, useState } from 'react';
// Api
import { createMoment, updateMoment } from '@/api/travelApi';
// Hooks
import useSplitUk from '@/hooks/useSplitUk';
import useLandmarks from '@/hooks/useLandmarks';
// Components
import MomentDateFields from './MomentDateFields';
import MomentPhotoPicker from './MomentPhotoPicker';
import MomentSpotField from './MomentSpotField';
import PhotoUploader from '@/components/photos/PhotoUploader';
import TripTravellerChips from '@/components/trips/TripTravellerChips';
import PeopleMetField from './PeopleMetField';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import GroupedOptionSelect from '@/components/ui/GroupedOptionSelect';
import CheckboxInput from '@/components/ui/CheckboxInput';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
// Utils
import {
  BUCKET_MOMENT_KIND,
  MOMENT_KIND_OPTIONS,
  MOMENT_PHOTOS_MAX,
  MOMENT_PLACE_MAX,
  MOMENT_TEXT_MAX,
  MOMENT_TITLE_MAX,
  TRIP_MOMENT_KIND_GROUPS,
  statusForKind,
} from '@/utils/moments/momentKinds';
import { momentDateBody, momentDateFields } from '@/utils/moments/momentDates';
import { countryName, countryOptionGroupsFor } from '@/utils/map/countries';
import { VISIT_STATUS_LABELS } from '@/utils/map/visitStatus';
import { isPole } from '@/utils/map/specialPlaces';
import { othersOnMap } from '@/utils/map/mapPeople';
import { addPerson } from '@/utils/moments/peopleMet';
import { serverText } from '@/utils/regex/regex';

/**
 * A moment, new or (`moment`) being changed: its kind, title and story, when, where (a
 * landmark in its country, or a place name, and optionally a pin on its exact spot), the
 * trip, who it's about (the map's other travellers, and the people met there by name), its
 * photos and whether viewers see it. Saved here;
 * `onSaved(moment)` gets the server's answer.
 *
 * - `countryCode`: the moment's country, fixed (a country's panel); without it the form
 *   asks, starting at `defaultCountryCode` (a trip's page).
 * - `tripId`: the trip, fixed (a trip's page); else `trips` (the map's own) to choose from.
 * - `photoSource` lists the photos to choose from; `wholeMap` (a map editor's) adds the
 *   whole map's.
 * - A new moment in a country with no status (`visitStatus` null) offers to mark it with
 *   `onMarkVisit(status)`: Lived for a birth or a move, else Visited.
 * - A new birth offers to add the baby as a traveller born there (`onAddTraveller`).
 * - `bucketItem` (10 Dec 2026, docs/API.md "Bucket list"): a new moment ticks that item off:
 *   its title is the item's, its place starts at the item's, and `create(body)` saves it (the
 *   bucket list's tick, answering `{ moment }`). `visitStatusOf(code)` gives the status of
 *   whichever country is chosen, for the offer to mark it (`onMarkVisit(status, code)`).
 * - `uploader` (the map page's upload settings, for editors who may add photos) uploads new
 *   photos here, each chosen as it's saved; `submitLabel` names the save button.
 */
function MomentForm({
  moment = null,
  mapId,
  countryCode = null,
  defaultCountryCode = '',
  tripId,
  trips = null,
  travellers = [],
  photoSource,
  wholeMap = null,
  visitStatus,
  onMarkVisit,
  onAddTraveller,
  onSaved,
  onCancel,
  bucketItem = null,
  create = null,
  visitStatusOf = null,
  uploader = null,
  submitLabel = '',
}) {
  const uid = useId();
  const [form, setForm] = useState(() => ({
    kind: moment?.kind || (bucketItem ? BUCKET_MOMENT_KIND : 'SAW_OR_DID'),
    title: moment?.title || bucketItem?.title || '',
    text: moment?.text || '',
    date: momentDateFields(moment),
    countryCode: countryCode || moment?.countryCode || bucketItem?.countryCode || defaultCountryCode || '',
    landmarkId: moment?.landmark?.id || (!moment && bucketItem?.landmark?.id) || '',
    placeName: moment?.placeName || '',
    spot: moment?.spot || null,
    tripId: moment ? moment.tripId || '' : tripId || '',
    travellerIds: moment?.travellerIds || [],
    peopleMet: moment?.peopleMet || [],
    personDraft: '',
    photos: moment?.photos || [],
    hidden: Boolean(moment?.hidden),
    markVisit: true,
    addBaby: false,
    babyName: '',
  }));
  const [saving, setSaving] = useState(false);
  // The traveller this form added for a birth, if it has (kept across a retry)
  const babyIdRef = useRef(null);
  const [error, setError] = useState(null);
  // The map's places: the UK's nations instead of it on a map that splits it
  const splitUk = useSplitUk();
  const country = countryCode || form.countryCode;
  const { landmarks } = useLandmarks(country, { enabled: Boolean(country) });

  const set = (key) => (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
    setForm((prev) => ({ ...prev, [key]: value, ...(key === 'countryCode' ? { landmarkId: '' } : {}) }));
  };

  const isNew = !moment;
  // A bucket list item's tick (10 Dec 2026): its kind and title are its item's, so neither shows
  const isBucket = form.kind === BUCKET_MOMENT_KIND;
  // The chosen country's status: fixed (a country's panel), or looked up as it changes
  const status = visitStatusOf ? visitStatusOf(country) : visitStatus;
  const offerVisit = isNew && !status && Boolean(onMarkVisit) && Boolean(country);
  const offerBaby = isNew && form.kind === 'BORN' && Boolean(onAddTraveller) && Boolean(country) && !isPole(country);
  const placeName = country ? countryName(country) : 'this country';

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    if (!serverText(form.title)) return setError('Give the moment a title.');
    if (!country) return setError('Choose the country it happened in.');
    const date = momentDateBody(form.date);
    if (date.error) return setError(date.error);
    const babyName = serverText(form.babyName);
    if (offerBaby && form.addBaby && !babyName) return setError('Give the baby’s name, to add them to the map.');

    setSaving(true);
    try {
      const travellerIds = [...form.travellerIds];
      // The baby is added once: a retry after the moment was refused (a spot outside the
      // country, say) links the one already added instead of adding them again, and still
      // links them on a couple's map, which has no room left to offer it (19 Nov 2026, the audit)
      if (offerBaby && form.addBaby && !babyIdRef.current) {
        // A birth dated to the day is the baby's date of birth (23 Nov 2026)
        const traveller = await onAddTraveller({
          name: babyName,
          birthCountryCode: country,
          ...(date.datePrecision === 'DAY' ? { birthDate: date.happenedOn } : {}),
        });
        babyIdRef.current = traveller?.id ?? null;
      }
      if (form.addBaby && babyIdRef.current && !travellerIds.includes(babyIdRef.current)) travellerIds.push(babyIdRef.current);
      const body = {
        ...(isBucket ? {} : { kind: form.kind, title: form.title }),
        text: form.text.trim() || null,
        ...date,
        countryCode: country,
        landmarkId: form.landmarkId || null,
        placeName: form.placeName.trim() || null,
        spot: form.spot ? { latitude: form.spot.latitude, longitude: form.spot.longitude, shared: Boolean(form.spot.shared) } : null,
        hidden: form.hidden,
        travellerIds,
        // A name typed but not added yet is saved with the rest
        peopleMet: addPerson(form.peopleMet, form.personDraft),
        photoIds: form.photos.map((p) => p.id),
        // A trip that's fixed is only sent when the moment is new (moving one needs the map)
        ...(trips ? { tripId: form.tripId || null } : isNew && tripId ? { tripId } : {}),
      };
      const answer = isNew ? await (create ? create(body) : createMoment(mapId, body)) : await updateMoment(moment.id, body);
      const saved = answer.moment;
      // A new moment in a country with no status: mark it, as offered (the panel shows a
      // failure). Waited for, so the map's refresh that follows the save sees the mark: asked
      // for at the same time, it could come back without it (19 Nov 2026, the audit)
      if (offerVisit && form.markVisit) {
        try {
          await onMarkVisit(statusForKind(form.kind), country);
        } catch {
          // The moment is saved; the panel says the mark didn't take
        }
      }
      onSaved(saved, answer);
    } catch (err) {
      setError(err.friendlyMessage || 'The moment could not be saved.');
      setSaving(false);
    }
  };

  // Two fields side by side on wide screens (lg: a country's ticket and the trip page both
  // have the room there), one to a row below that, as on a phone. Labels on the fields' left
  // edges. Not a container query: making the form a size container hung Chrome on the trip
  // page (layout never finished; 16 Nov 2026). `data-ticket-form`: in a country's ticket on
  // a phone, the stub steps aside to give it the width (CountryTicket).
  return (
    <form onSubmit={handleSubmit} className='grid gap-4' noValidate data-ticket-form=''>
      {isBucket ? (
        <p className='text-sm'>
          <span className='font-semibold'>Bucket list:</span> {form.title}
        </p>
      ) : (
        <div className='grid gap-4 lg:grid-cols-2'>
          <FormField id={`${uid}-kind`} label='What kind' align='start'>
            {/* On a trip's page, a day's kinds first (a safari, a hike; 23 Nov 2026) */}
            {tripId ? (
              <GroupedOptionSelect value={form.kind} onChange={set('kind')} groups={TRIP_MOMENT_KIND_GROUPS} />
            ) : (
              <PlainOptionSelect value={form.kind} onChange={set('kind')} options={MOMENT_KIND_OPTIONS} />
            )}
          </FormField>
          <FormField id={`${uid}-title`} label='Title' required align='start'>
            <TextInput value={form.title} onChange={set('title')} maxLength={MOMENT_TITLE_MAX} required />
          </FormField>
        </div>
      )}
      <FormField id={`${uid}-text`} label='The story' align='start'>
        <TextAreaInput value={form.text} onChange={set('text')} rows={3} maxLength={MOMENT_TEXT_MAX} />
      </FormField>

      <MomentDateFields idPrefix={`${uid}-date`} value={form.date} onChange={(date) => setForm((prev) => ({ ...prev, date }))} />

      {countryCode ? null : (
        <FormField id={`${uid}-country`} label='Country' required align='start'>
          <GroupedOptionSelect
            value={form.countryCode}
            onChange={set('countryCode')}
            groups={countryOptionGroupsFor(splitUk)}
            placeholder='Choose a country'
            required
          />
        </FormField>
      )}
      <div className='grid gap-4 lg:grid-cols-2'>
        <FormField id={`${uid}-landmark`} label='Landmark' align='start'>
          <PlainOptionSelect
            value={form.landmarkId}
            onChange={set('landmarkId')}
            disabled={!landmarks.length}
            options={[
              { value: '', label: landmarks.length ? 'None' : 'None known' },
              ...landmarks.map((l) => ({ value: l.id, label: l.name })),
            ]}
          />
        </FormField>
        <FormField id={`${uid}-place`} label='Town or place' align='start'>
          <TextInput value={form.placeName} onChange={set('placeName')} maxLength={MOMENT_PLACE_MAX} />
        </FormField>
      </div>

      <MomentSpotField
        idPrefix={`${uid}-spot`}
        value={form.spot}
        onChange={(spot) => setForm((prev) => ({ ...prev, spot }))}
        photos={form.photos}
        countryCode={country}
      />

      {trips ? (
        <FormField id={`${uid}-trip`} label='Trip' align='start'>
          <PlainOptionSelect
            value={form.tripId}
            onChange={set('tripId')}
            options={[{ value: '', label: 'Not on a trip' }, ...trips.map((t) => ({ value: t.id, label: t.title }))]}
          />
        </FormField>
      ) : null}

      {/* The people it's with beyond the map's own (a family's children, someone not on its
          account): never the map's own people, whose every moment it is (15 Dec 2026, the user's
          wish); none to offer on a solo map. One already on it stays on it, unseen. */}
      <TripTravellerChips
        legend='Who it’s about'
        travellers={othersOnMap(travellers)}
        selectedIds={form.travellerIds}
        onChange={(travellerIds) => setForm((prev) => ({ ...prev, travellerIds }))}
      />
      <PeopleMetField
        names={form.peopleMet}
        draft={form.personDraft}
        onChange={(peopleMet) => setForm((prev) => ({ ...prev, peopleMet }))}
        onDraftChange={(personDraft) => setForm((prev) => ({ ...prev, personDraft }))}
      />

      {offerBaby ? (
        <div className='grid gap-2'>
          <CheckboxInput
            id={`${uid}-add-baby`}
            checked={form.addBaby}
            onChange={set('addBaby')}
            label={`Add the baby to this map as a traveller, born in ${placeName}`}
          />
          {form.addBaby ? (
            <FormField id={`${uid}-baby-name`} label='Their name' required align='start'>
              <TextInput value={form.babyName} onChange={set('babyName')} maxLength={60} required />
            </FormField>
          ) : null}
        </div>
      ) : null}

      <MomentPhotoPicker
        idPrefix={`${uid}-photos`}
        source={photoSource}
        wholeMap={wholeMap}
        chosen={form.photos}
        onChange={(photos) => setForm((prev) => ({ ...prev, photos }))}
        upload={
          uploader ? (
            <PhotoUploader
              {...uploader}
              defaultCountryCode={country}
              // Each new photo or video joins the moment as it's saved, up to a moment's most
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
          ) : null
        }
      />

      {/* Centred in the form (15 Dec 2026, the user's wish), the offer to mark the place too */}
      <CheckboxInput
        id={`${uid}-hidden`}
        checked={form.hidden}
        onChange={set('hidden')}
        label='Hide from viewers (only you and the editors see it)'
        wrapperClassName='justify-self-center'
      />
      {offerVisit ? (
        <CheckboxInput
          id={`${uid}-mark`}
          wrapperClassName='justify-self-center'
          checked={form.markVisit}
          onChange={set('markVisit')}
          label={`Mark ${placeName} as ${VISIT_STATUS_LABELS[statusForKind(form.kind)].toLowerCase()} on the map`}
        />
      ) : null}

      <InlineAlert>{error}</InlineAlert>
      {/* Small, side by side at the foot on every screen: Cancel red, the save the navy
          secondary (15 Dec 2026, the user's wish: they were "way too big"; a new moment's
          button says "Create") */}
      <div className='grid grid-row justify-end gap-2' data-moment-form-buttons=''>
        <Button small danger onClick={onCancel}>
          Cancel
        </Button>
        <Button small quiet type='submit' busy={saving}>
          {submitLabel || (isNew ? 'Create' : 'Save moment')}
        </Button>
      </div>
    </form>
  );
}

export default MomentForm;
