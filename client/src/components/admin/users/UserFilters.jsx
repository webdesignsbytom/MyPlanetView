import React from 'react';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { ADMIN_ROW } from '@/utils/layout/adminStyles';

// The search across the top and the two dropdowns side by side under it on a phone, all three
// in a row from md (17 Dec 2026, the user's report: stacked one by one in a dashed box, they
// took a phone's whole screen)
function UserFilters({ search, role, status, roleOptions, statusOptions, onSearchChange, onRoleChange, onStatusChange }) {
  return (
    <form role='search' aria-label='Filter users' className={`${ADMIN_ROW} grid-cols-2 md:grid-cols-3`} onSubmit={(e) => e.preventDefault()}>
      <FormField id='user-search' label='Search name or email' align='start' className='col-span-2 grid gap-y-1 md:col-span-1'>
        <TextInput
          type='search'
          name='search'
          value={search}
          onChange={(e) => onSearchChange(e.target.value)}
          autoComplete='off'
          maxLength={100}
        />
      </FormField>

      <FormField id='user-role-filter' label='Role' align='start' className='grid min-w-0 gap-y-1'>
        <PlainOptionSelect
          name='role'
          value={role}
          onChange={(e) => onRoleChange(e.target.value)}
          options={roleOptions}
        />
      </FormField>

      <FormField id='user-status-filter' label='Status' align='start' className='grid min-w-0 gap-y-1'>
        <PlainOptionSelect
          name='status'
          value={status}
          onChange={(e) => onStatusChange(e.target.value)}
          options={statusOptions}
        />
      </FormField>
    </form>
  );
}

export default UserFilters;
