import React, { useId, useState } from 'react';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import TripTravellerChips from './TripTravellerChips';
import TripDateInput from './TripDateInput';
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
// `planner` (the trip planner, 19 Dec 2026, the user's design): each label at its field's start,
// the title and status one under the other, the days each with a calendar and "Start date" or
// "End date" while empty (TripDateInput), "Notes (optional)", and the buttons as Life's One Shots'
// form's: full size, side by side, Cancel the navy and the save the burgundy. `beforeButtons` (the
// planner's stops, which have forms of their own) goes between the fields and the buttons, outside
// the trip's <form>: the save button names it (`form`), as forms can't sit inside one another.
function TripForm({
  initial = {},
  travellers = [],
  onSubmit,
  onCancel,
  submitLabel = 'Create',
  showTravellers = true,
  planner = false,
  beforeButtons = null,
}) {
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

  const align = planner ? 'start' : 'center';
  const formId = `${uid}-form`;
  const fields = (
    <>
      {/* The title and status side by side where there's room; the planner's one under the other */}
      <div className={`grid gap-3 ${planner ? '' : 'sm:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]'}`} data-trip-form-top=''>
        <FormField id={`${uid}-title`} label='Title' required align={align} className='grid grid-cols-1 gap-y-2'>
          <TextInput value={form.title} onChange={set('title')} maxLength={120} required />
        </FormField>
        <FormField id={`${uid}-status`} label='Status' align={align} className='grid grid-cols-1 gap-y-2'>
          <PlainOptionSelect value={form.status} onChange={set('status')} options={TRIP_STATUSES} />
        </FormField>
      </div>
      {/* Two columns at most, the map panel is narrow (the planner's two on every screen, as drawn);
          grid-cols-1 lets a date field shrink to its column */}
      <div className={`grid gap-3 ${planner ? 'grid-cols-2' : 'sm:grid-cols-2'}`} data-trip-form-days=''>
        <FormField id={`${uid}-start`} label='From' align={align} className='grid grid-cols-1 gap-y-2'>
          {planner ? (
            <TripDateInput value={form.startDate} onChange={set('startDate')} placeholder='Start date' />
          ) : (
            <TextInput type='date' value={form.startDate} onChange={set('startDate')} />
          )}
        </FormField>
        <FormField id={`${uid}-end`} label='To' align={align} className='grid grid-cols-1 gap-y-2'>
          {planner ? (
            <TripDateInput value={form.endDate} onChange={set('endDate')} min={form.startDate || undefined} placeholder='End date' />
          ) : (
            <TextInput type='date' value={form.endDate} onChange={set('endDate')} min={form.startDate || undefined} />
          )}
        </FormField>
      </div>
      <FormField id={`${uid}-description`} label='Notes' align={align}>
        <TextAreaInput
          value={form.description}
          onChange={set('description')}
          rows={3}
          maxLength={2000}
          placeholder={planner ? 'Notes (optional)' : undefined}
        />
      </FormField>
      {showTravellers ? (
        <TripTravellerChips
          travellers={othersOnMap(travellers)}
          selectedIds={form.travellerIds}
          onChange={(travellerIds) => setForm((prev) => ({ ...prev, travellerIds }))}
        />
      ) : null}
    </>
  );

  if (planner) {
    return (
      <div className='grid gap-3'>
        <form id={formId} onSubmit={handleSubmit} className='grid gap-3' noValidate>
          {fields}
        </form>
        {beforeButtons}
        <InlineAlert>{error}</InlineAlert>
        <div className={`grid gap-3 ${onCancel ? 'grid-cols-2' : ''}`} data-trip-form-buttons=''>
          {onCancel ? (
            // Its lettering the burgundy's size, as drawn: the atlas look draws a quiet button's
            // at 0.9 of --btn-size (1.25rem × 0.9 is the burgundy's 1.125rem)
            <Button quiet disabled={saving} onClick={onCancel} className='[--btn-size:1.25rem]!'>
              Cancel
            </Button>
          ) : null}
          <Button type='submit' form={formId} busy={saving}>
            {submitLabel}
          </Button>
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className='grid gap-3' noValidate>
      {fields}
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
