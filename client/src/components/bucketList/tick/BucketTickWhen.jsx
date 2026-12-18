import React from 'react';
// Icons
import { FiCalendar } from 'react-icons/fi';
// Components
import TickLabel from './TickLabel';
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { DATE_PRECISION_OPTIONS, MONTH_OPTIONS } from '@/utils/moments/momentDates';

/**
 * When it was done, in the tick form (18 Dec 2026, the user's design): "When" with its calendar,
 * a choice of a day, a month, only the year or no date, and under it, in the same column, the
 * day, the month and year, or the year. `value` is momentDateFields' shape; `onChange` gets the
 * same.
 */
function BucketTickWhen({ idPrefix, value, onChange }) {
  const set = (key) => (e) => onChange({ ...value, [key]: e.target.value });
  const yearField = (
    <FormField id={`${idPrefix}-year`} label='Year' align='start'>
      <TextInput value={value.year} onChange={set('year')} inputMode='numeric' maxLength={4} pattern='[0-9]{4}' placeholder='2019' />
    </FormField>
  );

  return (
    <div className='grid content-start gap-3' data-tick-when=''>
      <div className='grid gap-2'>
        <TickLabel icon={<FiCalendar />} htmlFor={`${idPrefix}-when`}>
          When
        </TickLabel>
        <PlainOptionSelect id={`${idPrefix}-when`} value={value.precision} onChange={set('precision')} options={DATE_PRECISION_OPTIONS} />
      </div>
      {value.precision === 'DAY' ? (
        <FormField id={`${idPrefix}-day`} label='Day' align='start'>
          <TextInput type='date' value={value.day} onChange={set('day')} min='1800-01-01' max='2200-12-31' />
        </FormField>
      ) : null}
      {value.precision === 'MONTH' ? (
        <div className='grid grid-cols-[minmax(0,1fr)_6rem] gap-3'>
          <FormField id={`${idPrefix}-month`} label='Month' align='start'>
            <PlainOptionSelect value={value.month} onChange={set('month')} options={MONTH_OPTIONS} placeholder='Choose a month' />
          </FormField>
          {yearField}
        </div>
      ) : null}
      {value.precision === 'YEAR' ? yearField : null}
    </div>
  );
}

export default BucketTickWhen;
