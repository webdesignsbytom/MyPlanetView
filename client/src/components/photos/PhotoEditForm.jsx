import React, { useState } from 'react';
// Api
import { addPhotoLandmark, confirmPhotoLandmark, removePhotoLandmark, updatePhoto } from '@/api/travelApi';
// Hooks
import useSplitUk from '@/hooks/useSplitUk';
import useLandmarkMarks from '@/hooks/useLandmarkMarks';
// Components
import FormField from '@/components/ui/FormField';
import TextAreaInput from '@/components/ui/TextAreaInput';
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import CheckboxInput from '@/components/ui/CheckboxInput';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import PhotoLandmarkFields from './PhotoLandmarkFields';
import PhotoTagFields from './PhotoTagFields';
// Utils
import { countryOptionsFor } from '@/utils/map/countries';
import { toDateInput } from '@/utils/functions/dates';
import { NO_LANDMARK_CHANGES, addTypedTags, chooseLandmark, landmarkSteps } from '@/utils/photos/photoEditDraft';
import { trackLandmarkMarked } from '@/utils/analytics/siteActions';

const LANDMARK_CALLS = { remove: removePhotoLandmark, confirm: confirmPhotoLandmark, add: addPhotoLandmark };

/**
 * An editor's changes to one photo: caption, country, trip, date, whether viewers see it, then its
 * landmarks (none for a video: `landmarks={false}`) and its tags. Nothing saves until Save, at the
 * bottom with Cancel, which sends it all (19 Dec 2026, the user's wish: "having to press the + icon
 * to save a landmark makes no sense. move the save and cancel buttons to the bottom and have the
 * save button do all the saving"): the details and the tags (with any still being typed) in one
 * request, then each landmark change in turn (utils/photos/photoEditDraft.js `landmarkSteps`).
 * A landmark it stamps is told to the map page (useLandmarkMarks' onPhotoStamped, its celebration)
 * once the photo is saved. If a landmark change fails, what went through is kept (`onChanged`) and
 * the form stays, so Save again does only what's left. Cancel drops it all.
 * `trips` is the map's trip list; leave it out where moving between trips isn't possible.
 * `children`: more about the photo, under the tags and over the buttons.
 */
function PhotoEditForm({ photo, trips, landmarks = true, onChanged, onSaved, onCancel, children = null }) {
  const [form, setForm] = useState({
    caption: photo.caption || '',
    countryCode: photo.countryCode || '',
    tripId: photo.tripId || '',
    takenOn: toDateInput(photo.takenAt),
    hidden: Boolean(photo.hidden),
  });
  const [landmarkDraft, setLandmarkDraft] = useState(NO_LANDMARK_CHANGES);
  // The tags as changed here, else null: the photo's own, which its own reply may bring after the
  // form opens, so tags never touched are never sent (a list not yet loaded would wipe them)
  const [tagsDraft, setTagsDraft] = useState(null);
  const tags = tagsDraft ?? photo.tags ?? [];
  const [typing, setTyping] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const { onPhotoStamped } = useLandmarkMarks();
  // The map's places: the UK's nations instead of it on a map that splits it
  const splitUk = useSplitUk();

  const set = (key) => (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
    setForm((prev) => ({ ...prev, [key]: value }));
    // The landmarks to choose from are the country's: one chosen in another country goes
    if (key === 'countryCode') setLandmarkDraft((draft) => chooseLandmark(draft, ''));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    // The tags with any still being typed, only when they were changed here
    const tagsChanged = tagsDraft !== null || typing.trim() !== '';
    let current;
    try {
      const body = {
        caption: form.caption.trim() || null,
        countryCode: form.countryCode || null,
        takenAt: form.takenOn ? `${form.takenOn}T12:00:00.000Z` : null,
        hidden: form.hidden,
        ...(tagsChanged ? { tags: addTypedTags(tags, typing) } : {}),
        ...(trips ? { tripId: form.tripId || null } : {}),
      };
      ({ photo: current } = await updatePhoto(photo.id, body));
      // Saved: the tags are the photo's own again
      setTagsDraft(null);
      setTyping('');
    } catch (err) {
      setError(err.friendlyMessage || 'The photo could not be saved.');
      setSaving(false);
      return;
    }

    const stamped = [];
    if (landmarks) {
      for (const step of landmarkSteps(current.landmarks || [], landmarkDraft)) {
        try {
          ({ photo: current } = await LANDMARK_CALLS[step.type](photo.id, step.id));
        } catch (err) {
          // Its details and tags are saved: keep what went through, and say what didn't
          onChanged?.(current);
          setError(err.friendlyMessage || 'The photo was saved, but its landmark could not be. Try Save again.');
          setSaving(false);
          return;
        }
        if (step.type !== 'remove' && current.landmarks?.some((l) => l.id === step.id && l.confirmed)) stamped.push(step.id);
      }
    }
    setSaving(false);
    onSaved(current);
    for (const id of stamped) {
      trackLandmarkMarked('photo');
      onPhotoStamped?.(id, current);
    }
  };

  return (
    <form onSubmit={handleSubmit} className='grid gap-3' noValidate>
      <FormField id='photo-caption' label='Caption'>
        <TextAreaInput value={form.caption} onChange={set('caption')} rows={2} maxLength={500} />
      </FormField>
      <div className='grid gap-3 sm:grid-cols-2'>
        <FormField id='photo-country' label='Country'>
          <PlainOptionSelect
            value={form.countryCode}
            onChange={set('countryCode')}
            options={[{ value: '', label: 'Not set' }, ...countryOptionsFor(splitUk)]}
          />
        </FormField>
        <FormField id='photo-date' label='Taken on'>
          <TextInput type='date' value={form.takenOn} onChange={set('takenOn')} />
        </FormField>
      </div>
      {trips ? (
        <FormField id='photo-trip' label='Trip'>
          <PlainOptionSelect
            value={form.tripId}
            onChange={set('tripId')}
            options={[{ value: '', label: 'No trip' }, ...trips.map((t) => ({ value: t.id, label: t.title }))]}
          />
        </FormField>
      ) : null}
      {/* Centred in the form, as the moment form's (19 Dec 2026, the user's wish) */}
      <CheckboxInput
        id='photo-hidden'
        checked={form.hidden}
        onChange={set('hidden')}
        label='Hide from viewers (only you and the editors see it)'
        wrapperClassName='justify-self-center'
      />
      <span aria-hidden='true' className='atlas-rule h-px' />

      {/* Landmark stamps come from photos: a video has none */}
      {landmarks ? (
        <PhotoLandmarkFields
          photoId={photo.id}
          landmarks={photo.landmarks || []}
          draft={landmarkDraft}
          onDraft={setLandmarkDraft}
          countryCode={form.countryCode}
        />
      ) : null}
      <PhotoTagFields photoId={photo.id} tags={tags} onTags={setTagsDraft} typing={typing} onTyping={setTyping} />
      {children}

      <InlineAlert>{error}</InlineAlert>
      <div className='grid grid-row justify-end gap-2' data-photo-edit-buttons=''>
        <Button quiet onClick={onCancel}>
          Cancel
        </Button>
        <Button type='submit' busy={saving}>
          Save
        </Button>
      </div>
    </form>
  );
}

export default PhotoEditForm;
