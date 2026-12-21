import React from 'react';
// Icons
import { FiMail } from 'react-icons/fi';
// Utils
import { initialsOf } from '@/utils/sharing/initials';

/**
 * A person in the share dialog's list (21 Dec 2026, the user's pick: the design lab's boarding
 * pass): their initials in gold in a gold ring, or for an invite not yet accepted (`invite`) an
 * envelope in a dashed ring. Decorative: the row says who it is.
 */
function PersonDisc({ person = null, invite = false }) {
  return (
    <span
      aria-hidden='true'
      data-person-disc={invite ? 'invite' : ''}
      className={`grid size-10 place-items-center rounded-full border-2 text-sm font-bold text-atlas-gold ${
        invite ? 'border-dashed border-atlas-gold-muted' : 'border-atlas-gold bg-atlas-deep'
      }`}
    >
      {invite ? <FiMail /> : initialsOf(person || {})}
    </span>
  );
}

export default PersonDisc;
