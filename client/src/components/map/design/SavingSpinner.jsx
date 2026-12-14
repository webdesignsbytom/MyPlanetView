import React from 'react';

/**
 * A small spinner beside a map design line's name while its change is being saved (14 Dec 2026,
 * the user's wish: a "Saved." line under the section kept making the panel's text jump). Its
 * room is always kept (`saving` false hides it), so nothing moves when it comes and goes. Screen
 * readers hear "Saving…" from the section's own live region, so it's hidden from them.
 */
function SavingSpinner({ saving = false }) {
  return (
    <span
      aria-hidden='true'
      data-saving={saving ? '' : undefined}
      className={`inline-block size-3.5 shrink-0 rounded-full border-2 border-current border-t-transparent opacity-70 motion-safe:animate-spin ${
        saving ? '' : 'invisible'
      }`}
    />
  );
}

export default SavingSpinner;
