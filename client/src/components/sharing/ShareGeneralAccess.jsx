import React from 'react';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { LINK_ACCESS_OPTIONS } from '@/utils/sharing/shareRoles';

// "General access", as in Google Docs: only the people added, or anyone with the link (who can
// only ever view). Since 21 Dec 2026 (the user's pick from the design lab: "easy use option 2") on
// the share dialog's boarding pass, named "Who can open it" over the site's dropdown, with what
// it means under it at the usual size.
function ShareGeneralAccess({ value, busy, onChange }) {
  const current = LINK_ACCESS_OPTIONS.find((o) => o.value === value) || LINK_ACCESS_OPTIONS[0];
  return (
    <div className='grid gap-1.5' data-general-access={current.value}>
      <label htmlFor='general-access' className='text-sm font-semibold'>
        Who can open it
      </label>
      <PlainOptionSelect
        id='general-access'
        value={value}
        disabled={busy}
        options={LINK_ACCESS_OPTIONS.map(({ value: v, label }) => ({ value: v, label }))}
        onChange={(e) => onChange(e.target.value)}
      />
      <p className='text-sm text-atlas-muted'>{current.hint}.</p>
    </div>
  );
}

export default ShareGeneralAccess;
