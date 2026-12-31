import React, { useState } from 'react';
// Components
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { ADMIN_ROW, ADMIN_RULE, ADMIN_SMALL, ADMIN_TAG, ADMIN_TAG_TONES, ADMIN_TAGS } from '@/utils/layout/adminStyles';
import { formatDay } from '@/utils/functions/dates';
import { deletionDueOn } from '@/utils/user/deactivation';

// lockedReason: why this row can't be changed (null = editable). `onPlans` opens their
// complimentary memberships (UserPlanDialog). `onResetTwoStep` takes two-step sign-in off an
// account whose app and backup codes are lost (31 Dec 2026; the server's PATCH
// /api/users/admin/reset-two-step/:userId).
// 17 Dec 2026, the user's report: the card was "ugly and bad design" on a phone (a dashed slip,
// three stacked buttons, a fancy close stamp for deleting). Now: who they are with their role at
// the top, where they stand as small tags, the role and its Save on one line, then plain buttons,
// Delete among them.
function UserAdminItem({ user, roleOptions, lockedReason, busy, onSaveRole, onDeactivate, onReactivate, onDelete, onPlans, onResetTwoStep }) {
  const currentRole = String(user.role || '').toUpperCase();
  const [draftRole, setDraftRole] = useState(currentRole);

  const name = user.name || user.email;
  const joined = formatDay(user.createdAt) || '—';
  const isActive = user.isActive !== false;
  // A deactivated account is deleted DEACTIVATED_DAYS after it unless they sign in (1 Jan 2027);
  // one deactivated before that has no date and is kept until an admin reactivates it
  const deletedOn = isActive ? '' : formatDay(deletionDueOn(user.deactivatedAt));
  const isLocked = Boolean(lockedReason);
  const roleChanged = draftRole !== currentRole;
  const noteId = `user-note-${user.id}`;
  const roleId = `user-role-${user.id}`;
  const off = isLocked || busy;
  const twoStepOn = user.twoFactorEnabled === true;
  const staff = currentRole === 'ADMIN' || currentRole === 'DEVELOPER';

  return (
    <article className={ADMIN_ROW} aria-labelledby={`user-heading-${user.id}`} aria-busy={busy ? 'true' : 'false'} data-admin-user={user.id}>
      {/* Who they are */}
      <header className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-x-3 gap-y-0.5'>
        <h3 id={`user-heading-${user.id}`} className='min-w-0 break-words text-lg font-semibold leading-snug text-atlas-title'>
          {user.name || '—'}
        </h3>
        <span className={`${ADMIN_TAG} ${ADMIN_TAG_TONES.info}`} data-user-role=''>
          {currentRole}
        </span>
        <p className='col-span-2 break-all text-sm'>{user.email}</p>
        <p className='col-span-2 text-xs text-atlas-muted'>Joined: {joined}</p>
        {deletedOn ? (
          <p className='col-span-2 text-xs text-atlas-muted' data-user-deleted-on=''>
            Deleted on {deletedOn} unless they sign in
          </p>
        ) : null}
      </header>

      {/* Where they stand */}
      <p className={ADMIN_TAGS}>
        <span className={`${ADMIN_TAG} ${ADMIN_TAG_TONES[isActive ? 'good' : 'bad']}`}>{isActive ? 'Active' : 'Deactivated'}</span>
        <span className={`${ADMIN_TAG} ${ADMIN_TAG_TONES[user.emailVerified ? 'good' : 'warn']}`}>
          {user.emailVerified ? 'Email verified' : 'Email not verified'}
        </span>
        {/* Two-step sign-in: shown when on, and when off on a staff account, which needs it */}
        {twoStepOn || staff ? (
          <span className={`${ADMIN_TAG} ${ADMIN_TAG_TONES[twoStepOn ? 'good' : 'warn']}`} data-user-two-step={twoStepOn ? 'on' : 'off'}>
            {twoStepOn ? 'Two-step on' : 'Two-step off'}
          </span>
        ) : null}
      </p>

      {/* What can be done */}
      <div className={`grid gap-3 ${ADMIN_RULE}`}>
        <div className='grid gap-1'>
          <label htmlFor={roleId} className='text-sm font-medium'>
            Role
          </label>
          {/* The select and its Save side by side, the button as tall as the select */}
          <div className='grid grid-cols-[minmax(0,1fr)_auto] gap-2'>
            <PlainOptionSelect
              id={roleId}
              name='role'
              value={draftRole}
              onChange={(e) => setDraftRole(e.target.value)}
              options={roleOptions}
              disabled={off}
              ariaDescribedBy={isLocked ? noteId : undefined}
            />
            <button
              type='button'
              onClick={() => onSaveRole(user, draftRole)}
              disabled={off || !roleChanged}
              className={`btn-poster ${ADMIN_SMALL}`}
              aria-label={`Save role for ${name}`}
            >
              Save role
            </button>
          </div>
        </div>

        {/* Membership on a row of its own on a phone, then the two that take something away
            side by side; three across from sm */}
        <div className='grid grid-cols-2 gap-2 sm:grid-cols-3' data-user-actions=''>
          {onPlans ? (
            <button
              type='button'
              onClick={() => onPlans(user)}
              disabled={off}
              className={`btn-paper col-span-2 sm:col-span-1 ${ADMIN_SMALL}`}
              aria-label={`Membership for ${name}`}
            >
              Membership
            </button>
          ) : null}

          {isActive ? (
            <button type='button' onClick={() => onDeactivate(user)} disabled={off} className={`btn-danger ${ADMIN_SMALL}`} aria-label={`Deactivate ${name}`}>
              Deactivate
            </button>
          ) : (
            <button type='button' onClick={() => onReactivate(user)} disabled={off} className={`btn-paper ${ADMIN_SMALL}`} aria-label={`Reactivate ${name}`}>
              Reactivate
            </button>
          )}

          <button type='button' onClick={() => onDelete(user)} disabled={off} className={`btn-danger ${ADMIN_SMALL}`} aria-label={`Delete user ${name}`}>
            Delete
          </button>

          {/* A row of its own: for someone who lost their app and their backup codes */}
          {twoStepOn && onResetTwoStep ? (
            <button
              type='button'
              onClick={() => onResetTwoStep(user)}
              disabled={off}
              className={`btn-paper col-span-2 sm:col-span-3 ${ADMIN_SMALL}`}
              aria-label={`Reset two-step sign-in for ${name}`}
            >
              Reset two-step
            </button>
          ) : null}
        </div>

        {isLocked && (
          <p id={noteId} className='text-xs text-atlas-muted'>
            {lockedReason}
          </p>
        )}
      </div>
    </article>
  );
}

export default UserAdminItem;
