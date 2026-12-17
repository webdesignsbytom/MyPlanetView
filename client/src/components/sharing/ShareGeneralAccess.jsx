import React from 'react';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { LINK_ACCESS_OPTIONS } from '@/utils/sharing/shareRoles';

// "General access", as in Google Docs: only the people added, or anyone with the link (who can
// only ever view). Since 17 Dec 2026 (the user's design) the dropdown sits beside the share
// dialog's picture of the map, under its name, with what it means in small print under it (no
// stamp beside it any more).
function ShareGeneralAccess({ value, busy, onChange }) {
  const current = LINK_ACCESS_OPTIONS.find((o) => o.value === value) || LINK_ACCESS_OPTIONS[0];
  return (
    <div className='grid gap-1.5' data-general-access={current.value}>
      <PlainOptionSelect
        id='general-access'
        value={value}
        disabled={busy}
        options={LINK_ACCESS_OPTIONS.map(({ value: v, label }) => ({ value: v, label }))}
        ariaLabel='General access'
        onChange={(e) => onChange(e.target.value)}
      />
      <p className='text-xs text-atlas-muted'>{current.hint}</p>
    </div>
  );
}

export default ShareGeneralAccess;
