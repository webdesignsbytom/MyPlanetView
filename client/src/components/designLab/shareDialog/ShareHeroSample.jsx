import React, { useId, useState } from 'react';
// Icons
import { FiCode, FiGlobe, FiImage, FiLock, FiUserPlus, FiUsers } from 'react-icons/fi';
import { IoShareSocial } from 'react-icons/io5';
// Components
import CompassRule from '@/components/common/CompassRule';
import ShareLinkButton from '@/components/common/ShareLinkButton';
import TicketPartHeading from '@/components/common/TicketPartHeading';
import ShareMapPicture from '@/components/sharing/ShareMapPicture';
import ShareEmbedBox from '@/components/sharing/ShareEmbedBox';
import { InviteForm, LabDialogFrame, LinkField, PeopleList, ResetLink, ShowList, TICKET_LABEL } from './labParts';
// Utils
import { mapShare } from '@/utils/sharing/shareLinks';
import { nextOpenRow } from '@/utils/sharing/shareRows';
import { SAMPLE_NAME, SAMPLE_PICTURE, SAMPLE_PLACE_COUNT, SAMPLE_SHOWS_LIMIT, accessOf, useSampleSharing } from './shareSample';

// The site's buttons at their usual size: the blue secondary one, the chosen one burgundy
const BUTTON_SIZE = '[--btn-leading:1.5rem] [--btn-pad-x:1rem] [--btn-pad-y:0.5rem] [--btn-size:1.125rem]';
const choice = (on) => `${on ? 'btn-poster' : 'btn-paper'} ${BUTTON_SIZE}`;

// Who can open it, said plainly, each with its icon
const ACCESS_CHOICES = [
  { value: 'RESTRICTED', label: 'Only people I add', icon: FiLock },
  { value: 'ANYONE_WITH_LINK', label: 'Anyone with the link', icon: FiGlobe },
];

/**
 * 3. The map across the top. The picture of the map runs the dialog's width on the sea's navy,
 * a gold line along its foot, then "Share" over the map's name, a compass rule and a line of what's
 * on it. Who can open it is two big buttons, the chosen one burgundy, with what it means under them
 * at the usual size; then the link with its copy icon and "Share" in words. The four parts are
 * buttons two to a row, with how many where it helps; the one pressed turns burgundy and opens
 * under them in a dashed box headed by its stamp. Pressed again, it closes.
 */
function ShareHeroSample() {
  const uid = useId();
  const s = useSampleSharing();
  const [part, setPart] = useState(null);
  const share = mapShare({ link: s.link, kind: 'map', name: SAMPLE_NAME });

  const parts = [
    { id: 'invite', icon: FiUserPlus, label: 'Invite people' },
    { id: 'people', icon: FiUsers, label: 'People', count: s.peopleCount },
    { id: 'website', icon: FiCode, label: 'On your website' },
    { id: 'slideshows', icon: FiImage, label: 'Slideshows', count: s.shows.length },
  ];
  const shown = parts.find((p) => p.id === part);

  const hero = (titleId) => (
    <div className='grid'>
      <div className='grid bg-atlas-deep px-8 pb-3 pt-12 sm:px-14'>
        <ShareMapPicture codes={SAMPLE_PICTURE.codes} pins={SAMPLE_PICTURE.pins} />
      </div>
      <span aria-hidden='true' className='atlas-rule h-px' />
      <div className='grid justify-items-center gap-2 px-5 pt-4 text-center'>
        <h2 id={titleId} className='grid justify-items-center gap-1'>
          <span className={TICKET_LABEL}>Share</span>
          <span className='font-atlas text-3xl leading-tight text-atlas-cream'>{SAMPLE_NAME}</span>
        </h2>
        <CompassRule className='max-w-xs' />
        <p className='text-sm text-atlas-muted'>
          {SAMPLE_PLACE_COUNT} places · {s.peopleCount} people with access · {s.shows.length} slideshows
        </p>
      </div>
    </div>
  );

  return (
    <LabDialogFrame title={`Share ${SAMPLE_NAME}`} hero={hero} data-lab-share-dialog='hero'>
      <div className='grid gap-2'>
        <p id={`${uid}-access`} className='text-sm font-semibold'>
          Who can open it
        </p>
        <div role='group' aria-labelledby={`${uid}-access`} className='grid gap-2 sm:grid-cols-2'>
          {ACCESS_CHOICES.map(({ value, label, icon }) => {
            const Icon = icon;
            const on = s.linkAccess === value;
            return (
              <button key={value} type='button' aria-pressed={on} onClick={() => s.setLinkAccess(value)} className={`grid-row justify-center gap-2 ${choice(on)}`}>
                <Icon aria-hidden='true' className='self-center' />
                <span>{label}</span>
              </button>
            );
          })}
        </div>
        <p className='text-sm text-atlas-muted'>{accessOf(s.linkAccess).hint}.</p>
      </div>

      <div className='grid gap-2'>
        <label htmlFor={`${uid}-link`} className='text-sm font-semibold'>
          The link
        </label>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] gap-2'>
          <LinkField id={`${uid}-link`} link={s.link} name={SAMPLE_NAME} />
          <ShareLinkButton
            quiet={false}
            icon={<IoShareSocial aria-hidden='true' className='self-center' />}
            link={s.link}
            message={share.message}
            subject={share.subject}
            contentType={share.contentType}
            name={SAMPLE_NAME}
          />
        </div>
        <ResetLink onReset={s.resetLink} />
      </div>

      <span aria-hidden='true' className='atlas-rule h-px' />

      <div className='grid gap-3'>
        <div className='grid grid-cols-2 gap-2'>
          {parts.map(({ id, icon, label, count }) => {
            const Icon = icon;
            const on = part === id;
            return (
              <button
                key={id}
                type='button'
                aria-expanded={on}
                aria-controls={`${uid}-part`}
                onClick={() => setPart((was) => nextOpenRow(was, id))}
                className={`grid-row justify-center gap-2 ${choice(on)}`}
                data-lab-part={id}
              >
                <Icon aria-hidden='true' className='self-center' />
                <span>{label}</span>
                {count != null ? <span className='opacity-80'>· {count}</span> : null}
              </button>
            );
          })}
        </div>
        <div id={`${uid}-part`} hidden={!shown} className='grid gap-4 rounded-xl border border-dashed border-atlas-gold-muted p-4'>
          {shown ? (
            <>
              <TicketPartHeading as='h3' icon={<shown.icon />}>
                {shown.label}
              </TicketPartHeading>
              {shown.id === 'invite' ? <InviteForm onAdd={s.invite} /> : null}
              {shown.id === 'people' ? <PeopleList s={s} /> : null}
              {shown.id === 'website' ? <ShareEmbedBox shareCode={s.shareCode} name={SAMPLE_NAME} linkOn={s.linkOn} /> : null}
              {shown.id === 'slideshows' ? <ShowList s={s} limit={SAMPLE_SHOWS_LIMIT} /> : null}
            </>
          ) : null}
        </div>
      </div>
    </LabDialogFrame>
  );
}

export default ShareHeroSample;
