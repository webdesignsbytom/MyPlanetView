import React, { useEffect, useId, useRef, useState } from 'react';
// Icons
import { FaFilm, FaPlay } from 'react-icons/fa';
import { FiEdit2, FiLink, FiMail, FiRefreshCw, FiTrash2 } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import CloseStamp from '@/components/common/CloseStamp';
import CopyFieldButton from '@/components/common/CopyFieldButton';
import PaperStripHeader from '@/components/common/PaperStripHeader';
import MapIconButton from '@/components/map/MapIconButton';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import TextInput from '@/components/ui/TextInput';
// Utils
import { MAP_SHARE_ROLE_OPTIONS, ROLE_LABELS, SHARE_ROLE_OPTIONS } from '@/utils/sharing/shareRoles';
import { formatDay } from '@/utils/functions/dates';
import { photoCountWords } from '@/utils/shows/showRules';
import { initials } from './shareSample';
// Styles
import '@/styles/stubTicket.css';
import '@/styles/shareLab.css';

const NOTHING = () => {};
const COPIED_MS = 2500;

/**
 * A share dialog drawn on the lab's page, not over it: the dialog's own card (Modal's atlas card,
 * `roomy`, 42rem; `width` another, as a class) with its title strip, kept navy in dark mode as it is
 * on the map. `hero` (a
 * function given the title's id) draws a top of its own instead of the strip, the close stamp in
 * its corner, as Modal's `hero`. The close stamp does nothing here.
 */
export function LabDialogFrame({ title, hero = null, width = 'max-w-2xl', children, ...data }) {
  const titleId = useId();
  return (
    <div
      role='group'
      aria-labelledby={titleId}
      data-keep-navy=''
      className={`atlas-card atlas-fields relative grid w-full ${width} overflow-hidden text-colour4`}
      {...data}
    >
      {hero ? (
        <div className='absolute right-3 top-3 z-10 grid'>
          <CloseStamp label='Close' onClick={NOTHING} />
        </div>
      ) : (
        <PaperStripHeader titleId={titleId} title={title} onClose={NOTHING} closeLabel='Close' plainTitle />
      )}
      <div className={`grid min-w-0 grid-cols-[minmax(0,1fr)] content-start gap-4 px-5 pb-6 ${hero ? 'pt-0' : 'pt-5'}`}>
        {hero ? <div className='-mx-5 grid'>{hero(titleId)}</div> : null}
        {children}
      </div>
    </div>
  );
}

/** Small spaced capitals in gold, a ticket's printed label. */
export const TICKET_LABEL = 'text-2xs font-bold uppercase tracking-xl text-atlas-gold';

/**
 * The link in a field, a link icon at its left and a copy icon inside it at its right (a tick for a
 * moment once copied), as every share link's field. `name` names the copy for screen readers.
 */
export function LinkField({ link, name, id }) {
  const [copied, setCopied] = useState(false);
  const timer = useRef(null);
  useEffect(() => () => clearTimeout(timer.current), []);
  const copy = async () => {
    clearTimeout(timer.current);
    try {
      await navigator.clipboard.writeText(link);
      setCopied(true);
      timer.current = setTimeout(() => setCopied(false), COPIED_MS);
    } catch {
      setCopied(false);
    }
  };
  return (
    <span className='relative grid'>
      <FiLink aria-hidden='true' className='pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-atlas-gold' />
      <TextInput id={id} readOnly value={link} aria-label={id ? undefined : 'Share link'} onFocus={(e) => e.target.select()} className='truncate pl-10! pr-12!' />
      <CopyFieldButton copied={copied} onCopy={copy} label={`Copy the link to ${name}`} title='Copy link' />
    </span>
  );
}

/**
 * "Make a new link", asked first: the old link stops working for anyone not added by email.
 * `onReset` makes it; `align` where the words sit on their row.
 */
export function ResetLink({ onReset, align = 'justify-self-end' }) {
  const [asking, setAsking] = useState(false);
  if (!asking) {
    return (
      <button type='button' onClick={() => setAsking(true)} className={`${align} text-sm underline underline-offset-2`}>
        Make a new link
      </button>
    );
  }
  return (
    <div className='grid gap-2 rounded-lg border px-3 py-2 text-sm tone-warn' role='group' aria-label='Make a new link?'>
      <p>Make a new link? Anyone using the old one loses access, unless they were added by email.</p>
      <div className='grid grid-row gap-2'>
        <Button
          danger
          small
          onClick={() => {
            onReset();
            setAsking(false);
          }}
        >
          Make a new link
        </Button>
        <Button quiet small onClick={() => setAsking(false)}>
          Keep this one
        </Button>
      </div>
    </div>
  );
}

/**
 * Inviting someone: their address, a role, "Invite". An account gets access straight away; anyone
 * else an emailed invite (here, the invite joins the list). Ids of its own, so several samples on
 * one page never share them.
 */
export function InviteForm({ onAdd }) {
  const uid = useId();
  const [email, setEmail] = useState('');
  const [role, setRole] = useState('VIEWER');
  const submit = async (e) => {
    e.preventDefault();
    if (!email.trim()) return;
    await onAdd({ email: email.trim().toLowerCase(), role });
    setEmail('');
  };
  return (
    <form onSubmit={submit} noValidate className='grid gap-2 sm:grid-cols-[minmax(0,1fr)_8.5rem_auto]'>
      <label htmlFor={`${uid}-email`} className='sr-only'>
        Email address
      </label>
      <span className='relative grid'>
        <FiMail aria-hidden='true' className='pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-atlas-gold' />
        <TextInput
          id={`${uid}-email`}
          type='email'
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder='Their email address'
          autoComplete='off'
          inputMode='email'
          className='pl-10!'
        />
      </span>
      <PlainOptionSelect id={`${uid}-role`} value={role} onChange={(e) => setRole(e.target.value)} options={MAP_SHARE_ROLE_OPTIONS} ariaLabel='Their role' />
      <Button type='submit' disabled={!email.trim()}>
        Invite
      </Button>
    </form>
  );
}

// A person's disc: their initials in a gold ring (an invite's an envelope), hidden from screen readers
function Disc({ children, dashed = false }) {
  return (
    <span
      aria-hidden='true'
      className={`grid size-10 place-items-center rounded-full border-2 text-sm font-bold text-atlas-gold ${dashed ? 'border-dashed border-atlas-gold-muted' : 'border-atlas-gold bg-atlas-deep'}`}
    >
      {children}
    </span>
  );
}

const PERSON_ROW = 'grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-x-3 gap-y-2 py-3 sm:grid-cols-[auto_minmax(0,1fr)_8.5rem_auto]';

/**
 * Who can open the map: you, the owner, then each person with their disc, name and address, their
 * role (a dropdown) and a bin, then the invites waiting. On a phone the role goes under the name.
 */
export function PeopleList({ s }) {
  const uid = useId();
  return (
    <ul className='grid divide-y divide-dashed divide-atlas-gold-muted/50' data-lab-people=''>
      <li className={PERSON_ROW}>
        <Disc>ML</Disc>
        <span className='grid min-w-0'>
          <span className='truncate font-semibold'>You</span>
          <span className='truncate text-xs text-atlas-muted'>maya@example.com</span>
        </span>
        <span className='px-3 text-sm text-atlas-muted sm:col-span-2'>Owner</span>
      </li>
      {s.members.map((member) => {
        const who = member.name || member.email;
        return (
          <li key={member.userId} className={PERSON_ROW}>
            <Disc>{initials(member)}</Disc>
            <span className='grid min-w-0'>
              <span className='truncate font-semibold'>{who}</span>
              <span className='truncate text-xs text-atlas-muted'>{member.email}</span>
            </span>
            <span className='col-span-2 col-start-2 row-start-2 grid sm:col-span-1 sm:col-start-3 sm:row-start-1'>
              <PlainOptionSelect
                id={`${uid}-${member.userId}`}
                value={member.role}
                options={member.role === 'CO_OWNER' ? MAP_SHARE_ROLE_OPTIONS : SHARE_ROLE_OPTIONS}
                ariaLabel={`Role for ${who}`}
                onChange={(e) => s.setRole(member.userId, e.target.value)}
              />
            </span>
            <span className='col-start-3 row-start-1 grid sm:col-start-4'>
              <MapIconButton danger small label={`Remove ${who}`} onClick={() => s.remove(member.userId)}>
                <FiTrash2 aria-hidden='true' />
              </MapIconButton>
            </span>
          </li>
        );
      })}
      {s.invites.map((invite) => (
        <li key={invite.id} className={PERSON_ROW}>
          <Disc dashed>
            <FiMail />
          </Disc>
          <span className='grid min-w-0 sm:col-span-2'>
            <span className='truncate font-semibold'>{invite.email}</span>
            <span className='text-xs text-atlas-muted'>
              Invited as {ROLE_LABELS[invite.role]?.toLowerCase()}, until {formatDay(invite.expiresAt)}
            </span>
          </span>
          <span className='col-start-3 row-start-1 grid sm:col-start-4'>
            <MapIconButton danger small label={`Cancel the invite to ${invite.email}`} onClick={() => s.cancelInvite(invite.id)}>
              <FiTrash2 aria-hidden='true' />
            </MapIconButton>
          </span>
        </li>
      ))}
    </ul>
  );
}

/**
 * The map's saved slideshows, each a row: a film stamp, its title and size, Play, then its link
 * with the copy icon in its field, and small round buttons to rename it, give it a new link or
 * delete it (only the bin does anything here: it takes the row off).
 */
export function ShowList({ s, limit }) {
  return (
    <div className='grid gap-3'>
      <p className='text-sm text-atlas-muted'>
        {s.shows.length} of {limit} saved on this map. Make one from the photo album, a country’s photos or a trip’s.
      </p>
      <ul className='grid gap-3'>
        {s.shows.map((show) => (
          <li key={show.id} className='grid gap-3 rounded-xl border border-atlas-gold-muted/60 bg-atlas-deep/50 p-3'>
            <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3'>
              <span aria-hidden='true' className='grid size-10 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-atlas-gold'>
                <FaFilm />
              </span>
              <span className='grid min-w-0'>
                <span className='truncate font-semibold'>{show.title}</span>
                <span className='text-xs text-atlas-muted'>
                  {photoCountWords(show.photoCount)} · made {formatDay(show.createdAt)}
                </span>
              </span>
              <Button small ariaLabel={`Play ${show.title}`}>
                <FaPlay aria-hidden='true' className='self-center text-xs' />
                <span>Play</span>
              </Button>
            </div>
            <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
              <LinkField link={`${window.location.origin}/show/${show.code}`} name={show.title} />
              <span className='grid grid-flow-col gap-1.5'>
                <MapIconButton quiet small label={`Rename ${show.title}`}>
                  <FiEdit2 aria-hidden='true' />
                </MapIconButton>
                <MapIconButton quiet small label={`Make a new link for ${show.title}`}>
                  <FiRefreshCw aria-hidden='true' />
                </MapIconButton>
                <MapIconButton danger small label={`Delete ${show.title}`} onClick={() => s.removeShow(show.id)}>
                  <FiTrash2 aria-hidden='true' />
                </MapIconButton>
              </span>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
