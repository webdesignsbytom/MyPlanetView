import React from 'react';
// Icons
import { FiTrash2 } from 'react-icons/fi';
// Components
import MapIconButton from '@/components/map/MapIconButton';
import PersonDisc from './PersonDisc';
import { ACCESS_ROW_CLASS, ROW_BIN, ROW_NAME } from './ShareMemberRow';
// Utils
import { ROLE_LABELS } from '@/utils/sharing/shareRoles';
import { formatDay } from '@/utils/functions/dates';

// An invite emailed to someone without an account yet, until they accept it: an envelope in a
// dashed ring, the address and what they were invited as, taking the name and role columns; the
// bin lines up with the members' bins. `locked`: no bin, for an editor looking at a co-owner's
// invite, which only the owner and co-owners cancel (2 Jan 2027).
function ShareInviteRow({ invite, busy, locked = false, onCancel }) {
  return (
    <li className={ACCESS_ROW_CLASS} data-access-invite={invite.id}>
      <PersonDisc invite />
      <span className='grid min-w-0 sm:col-span-2'>
        <span className={ROW_NAME}>{invite.email}</span>
        <span className='text-xs text-atlas-muted'>
          Invited as {ROLE_LABELS[invite.role]?.toLowerCase()}
          {invite.travellerName ? ` (${invite.travellerName})` : ''}, until {formatDay(invite.expiresAt)}
        </span>
      </span>
      {locked ? (
        <span aria-hidden='true' className={ROW_BIN} />
      ) : (
        <span className={ROW_BIN}>
          <MapIconButton danger small disabled={busy} label={`Cancel the invite to ${invite.email}`} onClick={onCancel}>
            <FiTrash2 aria-hidden='true' />
          </MapIconButton>
        </span>
      )}
    </li>
  );
}

export default ShareInviteRow;
