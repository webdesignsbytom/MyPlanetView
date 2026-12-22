import React, { useEffect, useId, useRef, useState } from 'react';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import TextAreaInput from '@/components/ui/TextAreaInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import TripTravellerChips from './TripTravellerChips';
import TripDateInput from './TripDateInput';
import PlanTripSteps from './PlanTripSteps';
// Utils
import { TRIP_STATUSES } from '@/utils/trips/tripStatus';
import { othersOnMap } from '@/utils/map/mapPeople';
import { PLAN_STEPS } from '@/utils/trips/planTripFacts';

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
// `step` (0 to 2, with `onStep`; 23 Dec 2026, the user's design "Route, cover and steps"): the
// planner in three steps under its cover, Where (`beforeButtons`, the route), When (days and
// status), Name it (title, notes, who's going), Back and Next between them, "Create trip" on the
// last. The fields all stay in this one state, so a step left and come back to is as it was;
// `onValues` hands the cover the trip as it's typed. `suggested` (the planner's stops' first day and
// last day, 23 Dec 2026, the user's wish) fills From and To until the person sets one themselves.
const STEP_HEADING = 'text-left font-travel text-lg tracking-wide text-colour9 uppercase';

function TripForm({
  initial = {},
  travellers = [],
  onSubmit,
  onCancel,
  submitLabel = 'Create',
  showTravellers = true,
  planner = false,
  beforeButtons = null,
  step = null,
  onStep = null,
  onValues = null,
  suggested = null,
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
  // A day the person has set or cleared themselves is theirs: the suggested ones never replace it
  const ownDays = useRef({ startDate: false, endDate: false });
  const set = (key) => (e) => {
    if (key in ownDays.current) ownDays.current[key] = true;
    setForm((prev) => ({ ...prev, [key]: e.target.value }));
  };
  const suggestedStart = suggested?.startDate || '';
  const suggestedEnd = suggested?.endDate || '';
  useEffect(() => {
    setForm((prev) => ({
      ...prev,
      startDate: ownDays.current.startDate ? prev.startDate : suggestedStart || prev.startDate,
      endDate: ownDays.current.endDate ? prev.endDate : suggestedEnd || prev.endDate,
    }));
  }, [suggestedStart, suggestedEnd]);
  const stepped = planner && step !== null;
  const lastStep = PLAN_STEPS.length - 1;
  useEffect(() => {
    onValues?.({ title: form.title, startDate: form.startDate, endDate: form.endDate });
  }, [form.title, form.startDate, form.endDate, onValues]);
  const goTo = (next) => {
    setError(null);
    onStep(next);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    // Enter in a field before the last step goes on to the next one
    if (stepped && step < lastStep) return onStep(step + 1);
    if (form.startDate && form.endDate && form.endDate < form.startDate) {
      if (stepped) onStep(1);
      return setError('The trip ends before it starts.');
    }
    if (!form.title.trim()) return setError('Give the trip a title.');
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
  const titleField = (
    <FormField id={`${uid}-title`} label='Title' required align={align} className='grid grid-cols-1 gap-y-2'>
      <TextInput value={form.title} onChange={set('title')} maxLength={120} required />
    </FormField>
  );
  const statusField = (
    <FormField id={`${uid}-status`} label='Status' align={align} className='grid grid-cols-1 gap-y-2'>
      <PlainOptionSelect value={form.status} onChange={set('status')} options={TRIP_STATUSES} />
    </FormField>
  );
  // Two columns at most, the map panel is narrow (the planner's two from 30rem across, one under
  // the other on a phone: 23 Dec 2026, the user's wish); grid-cols-1 lets a date field shrink to its column
  const daysFields = (
    <div className={`grid gap-3 ${planner ? 'grid-cols-1 min-[30rem]:grid-cols-2' : 'sm:grid-cols-2'}`} data-trip-form-days=''>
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
  );
  const notesField = (
    <FormField id={`${uid}-description`} label='Notes' align={align}>
      <TextAreaInput value={form.description} onChange={set('description')} rows={3} maxLength={2000} placeholder={planner ? 'Notes (optional)' : undefined} />
    </FormField>
  );
  const travellerChips = showTravellers ? (
    <TripTravellerChips
      travellers={othersOnMap(travellers)}
      selectedIds={form.travellerIds}
      onChange={(travellerIds) => setForm((prev) => ({ ...prev, travellerIds }))}
    />
  ) : null;
  const fields = stepped ? (
    step === 1 ? (
      <section className='grid gap-3' aria-labelledby={`${uid}-when`}>
        <h4 id={`${uid}-when`} className={STEP_HEADING}>
          When?
        </h4>
        {daysFields}
        {statusField}
      </section>
    ) : step === 2 ? (
      <section className='grid gap-3' aria-labelledby={`${uid}-name`}>
        <h4 id={`${uid}-name`} className={STEP_HEADING}>
          Name your trip
        </h4>
        {titleField}
        {notesField}
        {travellerChips}
      </section>
    ) : null
  ) : (
    <>
      {/* The title and status side by side where there's room; the planner's one under the other */}
      <div className={`grid gap-3 ${planner ? '' : 'sm:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]'}`} data-trip-form-top=''>
        {titleField}
        {statusField}
      </div>
      {daysFields}
      {notesField}
      {travellerChips}
    </>
  );

  if (planner) {
    return (
      // Stepped, it fills the card: the steps, the body taking what's left, then the buttons at the foot
      <div className={`grid gap-3 ${stepped ? 'grid-rows-[auto_1fr_auto_auto]' : ''}`}>
        {stepped ? <PlanTripSteps step={step} /> : null}
        <div className='grid content-start gap-3' data-trip-form-body=''>
          {stepped && step === 0 ? beforeButtons : null}
          <form id={formId} onSubmit={handleSubmit} className='grid gap-3' noValidate>
            {fields}
          </form>
          {stepped ? null : beforeButtons}
        </div>
        <InlineAlert>{error}</InlineAlert>
        <div className={`grid gap-3 ${onCancel || stepped ? 'grid-cols-2' : ''}`} data-trip-form-buttons=''>
          {stepped && step > 0 ? (
            <Button quiet disabled={saving} onClick={() => goTo(step - 1)}>
              Back
            </Button>
          ) : onCancel ? (
            <Button quiet disabled={saving} onClick={onCancel}>
              Cancel
            </Button>
          ) : null}
          {stepped && step < lastStep ? (
            <Button key='next' onClick={() => goTo(step + 1)}>
              Next
            </Button>
          ) : (
            // A button of its own: the same one turning into a submit button as Next is pressed submitted the form
            <Button key='create' type='submit' form={formId} busy={saving}>
              {submitLabel}
            </Button>
          )}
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
