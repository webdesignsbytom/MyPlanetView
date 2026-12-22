import React, { useEffect, useState } from 'react';
// Hooks
import useSplitUk from '@/hooks/useSplitUk';
import useLandmarks from '@/hooks/useLandmarks';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import GroupedOptionSelect from '@/components/ui/GroupedOptionSelect';
import Button from '@/components/common/Button';
import MapIconButton from '@/components/map/MapIconButton';
import { FaTrashAlt } from 'react-icons/fa';
import InlineAlert from '@/components/common/InlineAlert';
import TripDateInput from './TripDateInput';
// Utils
import { countryOptionGroupsFor } from '@/utils/map/countries';

// A stop on a trip: a country (or a special place: Antarctica or a pole, listed after the
// countries), optionally one of its landmarks or a place name, dates and notes. `planner` (the
// trip planner's stops, 19 Dec 2026) gives it the moment form's look (the user: "this plan form
// doesnt match my other form styles. like the moments form"): labels at their start, one field to
// a row in the narrow card but the days side by side, the days the planner's calendar boxes saying
// "Arrive" and "Leave" while empty (TripDateInput), and the moment form's small buttons, Cancel
// the red and the save the navy; it starts with the focus on its country.
function TripStopForm({ initial = {}, onSubmit, onCancel, submitLabel = 'Add stop', idPrefix = 'stop', planner = false, onRemove = null, removeLabel = 'Remove stop' }) {
  const [form, setForm] = useState({
    countryCode: initial.countryCode || '',
    landmarkId: initial.landmarkId || '',
    placeName: initial.placeName || '',
    arriveOn: initial.arriveOn || '',
    leaveOn: initial.leaveOn || '',
    notes: initial.notes || '',
  });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  // The trip's map's places: the UK's nations instead of it on a map that splits it
  const splitUk = useSplitUk();
  const { landmarks } = useLandmarks(form.countryCode, { enabled: Boolean(form.countryCode) });

  const set = (key) => (e) =>
    setForm((prev) => ({ ...prev, [key]: e.target.value, ...(key === 'countryCode' ? { landmarkId: '' } : {}) }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    if (!form.countryCode) return setError('Choose a country for this stop.');
    if (form.arriveOn && form.leaveOn && form.leaveOn < form.arriveOn) return setError('You leave before you arrive.');
    setSaving(true);
    try {
      await onSubmit({
        countryCode: form.countryCode,
        landmarkId: form.landmarkId || null,
        placeName: form.placeName.trim() || null,
        arriveOn: form.arriveOn || null,
        leaveOn: form.leaveOn || null,
        notes: form.notes.trim() || null,
      });
      if (!initial.countryCode) setForm({ countryCode: '', landmarkId: '', placeName: '', arriveOn: '', leaveOn: '', notes: '' });
    } catch (err) {
      setError(err.friendlyMessage || 'The stop could not be saved.');
    } finally {
      setSaving(false);
    }
  };

  // The planner's form is opened by a press, so the person goes straight to its first field
  useEffect(() => {
    if (planner) document.getElementById(`${idPrefix}-country`)?.focus();
  }, [planner, idPrefix]);

  const align = planner ? 'start' : 'center';
  const DateInput = planner ? TripDateInput : TextInput;
  return (
    <form onSubmit={handleSubmit} className='grid gap-3' noValidate>
      <div className={`grid gap-3 ${planner ? '' : 'sm:grid-cols-2'}`}>
        <FormField id={`${idPrefix}-country`} align={align} label='Country' required>
          <GroupedOptionSelect
            value={form.countryCode}
            onChange={set('countryCode')}
            groups={countryOptionGroupsFor(splitUk)}
            placeholder='Choose a country'
            required
          />
        </FormField>
        <FormField id={`${idPrefix}-landmark`} align={align} label='Landmark'>
          <PlainOptionSelect
            value={form.landmarkId}
            onChange={set('landmarkId')}
            disabled={!landmarks.length}
            options={[{ value: '', label: landmarks.length ? 'None' : 'None known' }, ...landmarks.map((l) => ({ value: l.id, label: l.name }))]}
          />
        </FormField>
      </div>
      <FormField id={`${idPrefix}-place`} align={align} label='Town or place'>
        <TextInput value={form.placeName} onChange={set('placeName')} maxLength={120} />
      </FormField>
      <div className={`grid gap-3 ${planner ? 'grid-cols-1 min-[30rem]:grid-cols-2' : 'sm:grid-cols-2'}`} data-stop-form-days=''>
        <FormField id={`${idPrefix}-arrive`} align={align} label='Arrive'>
          <DateInput type='date' value={form.arriveOn} onChange={set('arriveOn')} placeholder={planner ? 'Arrive' : undefined} />
        </FormField>
        <FormField id={`${idPrefix}-leave`} align={align} label='Leave'>
          <DateInput type='date' value={form.leaveOn} onChange={set('leaveOn')} min={form.arriveOn || undefined} placeholder={planner ? 'Leave' : undefined} />
        </FormField>
      </div>
      <FormField id={`${idPrefix}-notes`} align={align} label='Notes'>
        <TextInput value={form.notes} onChange={set('notes')} maxLength={1000} />
      </FormField>
      <InlineAlert>{error}</InlineAlert>
      {planner ? (
        // Cancel and the save share the row; `onRemove` (a stop being edited) puts a bin, an icon alone, at its right
        <div className={`grid items-center gap-2 ${onRemove ? 'grid-cols-[minmax(0,1fr)_minmax(0,1fr)_auto]' : 'grid-cols-2'}`} data-stop-form-buttons=''>
          {onCancel ? (
            <Button small danger onClick={onCancel}>
              Cancel
            </Button>
          ) : null}
          <Button small quiet type='submit' busy={saving}>
            {submitLabel}
          </Button>
          {onRemove ? (
            <MapIconButton danger small label={removeLabel} onClick={onRemove}>
              <FaTrashAlt aria-hidden='true' />
            </MapIconButton>
          ) : null}
        </div>
      ) : (
        <div className='grid grid-row justify-end gap-2' data-stop-form-buttons=''>
          {onCancel ? (
            <Button quiet onClick={onCancel}>
              Cancel
            </Button>
          ) : null}
          <Button type='submit' busy={saving}>
            {submitLabel}
          </Button>
        </div>
      )}
    </form>
  );
}

export default TripStopForm;
