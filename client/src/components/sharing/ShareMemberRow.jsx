import React from 'react';
// Icons
import { FiTrash2 } from 'react-icons/fi';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import MapIconButton from '@/components/map/MapIconButton';
import PersonDisc from './PersonDisc';
// Utils
import { MAP_SHARE_ROLE_OPTIONS, ROLE_LABELS, SHARE_ROLE_OPTIONS } from '@/utils/sharing/shareRoles';

// The columns every "People with access" row shares (you, members, invites; 21 Dec 2026, the
// user's pick: the design lab's boarding pass): a disc, the name and address, a fixed-width role
// column, a bin, so the dropdowns and bins line up down the list whatever the names say. On a
// phone the role goes under the name, the bin staying on the name's row.
export const ACCESS_ROW_CLASS =
  'grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-x-3 gap-y-2 py-3 sm:grid-cols-[auto_minmax(0,1fr)_8.5rem_auto]';
// Where each part of a row goes
export const ROW_ROLE = 'col-span-2 col-start-2 row-start-2 grid sm:col-span-1 sm:col-start-3 sm:row-start-1';
export const ROW_BIN = 'col-start-3 row-start-1 grid sm:col-start-4';
// The name, and the small lines under it
export const ROW_NAME = 'truncate font-semibold';
export const ROW_LINE = 'truncate text-xs text-atlas-muted';

// Someone with access: change their role, or remove them (a round red bin). `onMakeOwner` (a
// map's owner) adds "Make owner" under their name, which asks first (MakeOwnerDialog). A co-owner
// shows the traveller they are; only the owner changes or removes one (`locked`; 19 Nov 2026).
// Becoming a co-owner needs a traveller, so it's the add form's (re-adding them), never this
// dropdown's. `isYou`: your own row (a co-owner's or an editor's), where the bin means leaving.
// `roleAsWords`: locked, its role said in words where the dropdown goes, as the owner's row says
// "Owner": a co-owner's row to an editor, who can't change co-owners at all (2 Jan 2027, the user:
// "give editors sharing too", within their own role).
function ShareMemberRow({ member, busy, locked = false, roleAsWords = false, isYou = false, onChangeRole, onRemove, onMakeOwner }) {
  const who = member.name || member.email;
  const coOwner = member.role === 'CO_OWNER';
  return (
    <li className={ACCESS_ROW_CLASS} data-access-person={member.userId}>
      <PersonDisc person={member} />
      <span className='grid min-w-0 justify-items-start'>
        <span className={`w-full ${ROW_NAME}`}>{isYou ? 'You' : who}</span>
        {member.name && !isYou ? <span className={`w-full ${ROW_LINE}`}>{member.email}</span> : null}
        {coOwner && member.travellerName ? <span className={`w-full ${ROW_LINE}`}>Traveller: {member.travellerName}</span> : null}
        {onMakeOwner ? (
          <button
            type='button'
            onClick={onMakeOwner}
            disabled={busy}
            aria-label={`Make ${who} the owner`}
            className='text-xs font-semibold text-atlas-gold underline underline-offset-2 disabled:opacity-50'
          >
            Make owner
          </button>
        ) : null}
      </span>
      <span className={ROW_ROLE}>
        {roleAsWords ? (
          <span className='px-3 text-sm text-atlas-muted' data-member-role-words=''>
            {ROLE_LABELS[member.role] || 'Viewer'}
          </span>
        ) : (
          <PlainOptionSelect
            id={`member-role-${member.userId}`}
            value={member.role}
            options={coOwner ? MAP_SHARE_ROLE_OPTIONS : SHARE_ROLE_OPTIONS}
            disabled={busy || locked || isYou}
            ariaLabel={`Role for ${who}`}
            onChange={(e) => onChangeRole(e.target.value)}
          />
        )}
      </span>
      {locked || roleAsWords ? (
        <span aria-hidden='true' className={ROW_BIN} />
      ) : (
        <span className={ROW_BIN}>
          <MapIconButton danger small disabled={busy} label={isYou ? 'Leave this map' : `Remove ${who}`} onClick={onRemove}>
            <FiTrash2 aria-hidden='true' />
          </MapIconButton>
        </span>
      )}
    </li>
  );
}

export default ShareMemberRow;
