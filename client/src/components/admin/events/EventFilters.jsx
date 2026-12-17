import React from 'react';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { ADMIN_ROW } from '@/utils/layout/adminStyles';

// The search and Status across the whole width on a phone, Level and Domain side by side between
// them; four in a row from lg (17 Dec 2026, the user's report: one by one in a dashed box, they
// took a phone's whole screen)
function EventFilters({ filters, search, options, onFilterChange, onSearchChange }) {
  return (
    <form
      role='search'
      aria-label='Filter audit log'
      className={`${ADMIN_ROW} grid-cols-2 lg:grid-cols-4`}
      onSubmit={(e) => e.preventDefault()}
    >
      <FormField id='event-search' label='Search message or action' align='start' className='col-span-2 grid gap-y-1 lg:col-span-1'>
        <TextInput
          type='search'
          name='search'
          value={search}
          onChange={(e) => onSearchChange(e.target.value)}
          autoComplete='off'
          maxLength={100}
        />
      </FormField>

      <FormField id='event-level-filter' label='Level' align='start' className='grid min-w-0 gap-y-1'>
        <PlainOptionSelect
          name='level'
          value={filters.level}
          onChange={(e) => onFilterChange('level', e.target.value)}
          options={options.level}
        />
      </FormField>

      <FormField id='event-domain-filter' label='Domain' align='start' className='grid min-w-0 gap-y-1'>
        <PlainOptionSelect
          name='domain'
          value={filters.domain}
          onChange={(e) => onFilterChange('domain', e.target.value)}
          options={options.domain}
        />
      </FormField>

      <FormField id='event-status-filter' label='Status' align='start' className='col-span-2 grid min-w-0 gap-y-1 lg:col-span-1'>
        <PlainOptionSelect
          name='status'
          value={filters.status}
          onChange={(e) => onFilterChange('status', e.target.value)}
          options={options.status}
        />
      </FormField>
    </form>
  );
}

export default EventFilters;
