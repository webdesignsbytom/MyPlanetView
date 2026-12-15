import React, { useId, useState } from 'react';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import TripTravellerChips from './TripTravellerChips';
// Utils
import { TRIP_STATUSES } from '@/utils/trips/tripStatus';
import { othersOnMap } from '@/utils/map/mapPeople';

// A trip's details: new (empty `initial`) or editing. `onSubmit(body)` saves. Its field
// ids are its own: the trip page's h1 is #trip-title, and the form sits under it. From and To
// are each optional (9 Dec 2026, the user's wish: a planned trip may know only when it leaves,
// or only when it's back); the "Welcome home" email waits on To, so a trip without one gets none.
// Clearing one on an edit takes it off the trip. No words under the days (15 Dec 2026, the user's
// wish: they made the two boxes uneven). "Who's going" offers only the map's other people: its own
// (`ownsMap`, as a moment's "with") are obviously going, so they're on a new trip unseen (15 Dec
// 2026, the user's wish); the trip's page can still change who went. Its buttons are the moment
// form's: small, Cancel red, the save navy, a new one's "Create".
function TripForm({ initial = {}, travellers = [], onSubmit, onCancel, submitLabel = 'Create', showTravellers = true }) {
  const uid = useId();
  const [form, setForm] = useState({
    title: initial.title || '',
    description: initial.description || '',
    status: initial.status || 'PLANNED',
    startDate: initial.startDate || '',
    endDate: initial.endDate || '',
    travellerIds: initial.travellerIds || travellers.map((t) => t.id),
  });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const set = (key) => (e) => setForm((prev) => ({ ...prev, [key]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    if (!form.title.trim()) return setError('Give the trip a title.');
    if (form.startDate && form.endDate && form.endDate < form.startDate) return setError('The trip ends before it starts.');
    setSaving(true);
    try {
      await onSubmit({
        title: form.title.trim(),
        description: form.description.trim() || null,
        status: form.status,
        startDate: form.startDate || null,
        endDate: form.endDate || null,
        ...(showTravellers ? { travellerIds: form.travellerIds } : {}),
      });
    } catch (err) {
      setError(err.friendlyMessage || 'The trip could not be saved.');
      setSaving(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className='grid gap-3' noValidate>
      {/* The title and status side by side where there's room (the planning panel is roomy) */}
      <div className='grid gap-3 sm:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]' data-trip-form-top=''>
        <FormField id={`${uid}-title`} label='Title' required className='grid grid-cols-1 gap-y-2'>
          <TextInput value={form.title} onChange={set('title')} maxLength={120} required />
        </FormField>
        <FormField id={`${uid}-status`} label='Status' className='grid grid-cols-1 gap-y-2'>
          <PlainOptionSelect value={form.status} onChange={set('status')} options={TRIP_STATUSES} />
        </FormField>
      </div>
      {/* Two columns at most, the map panel is narrow; grid-cols-1 lets a date field shrink to its column */}
      <div className='grid gap-3 sm:grid-cols-2'>
        <FormField id={`${uid}-start`} label='From' className='grid grid-cols-1 gap-y-2'>
          <TextInput type='date' value={form.startDate} onChange={set('startDate')} />
        </FormField>
        <FormField id={`${uid}-end`} label='To' className='grid grid-cols-1 gap-y-2'>
          <TextInput type='date' value={form.endDate} onChange={set('endDate')} min={form.startDate || undefined} />
        </FormField>
      </div>
      <FormField id={`${uid}-description`} label='Notes'>
        <TextAreaInput value={form.description} onChange={set('description')} rows={3} maxLength={2000} />
      </FormField>
      {showTravellers ? (
        <TripTravellerChips
          travellers={othersOnMap(travellers)}
          selectedIds={form.travellerIds}
          onChange={(travellerIds) => setForm((prev) => ({ ...prev, travellerIds }))}
        />
      ) : null}
      <InlineAlert>{error}</InlineAlert>
      <div className='grid grid-row justify-end gap-2' data-trip-form-buttons=''>
        {onCancel ? (
          <Button small danger onClick={onCancel}>
            Cancel
          </Button>
        ) : null}
        <Button small quiet type='submit' busy={saving}>
          {submitLabel}
        </Button>
      </div>
    </form>
  );
}

export default TripForm;
