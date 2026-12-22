import React, { useId, useState } from 'react';
// Icons
import { FiChevronDown, FiCode, FiImage, FiUserPlus, FiUsers } from 'react-icons/fi';
import { IoShareSocial } from 'react-icons/io5';
// Components
import ShareLinkButton from '@/components/common/ShareLinkButton';
import ShareMapPicture from '@/components/sharing/ShareMapPicture';
import ShareEmbedBox from '@/components/sharing/ShareEmbedBox';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import { InviteForm, LabDialogFrame, LinkField, PeopleList, ResetLink, ShowList, TICKET_LABEL } from './labParts';
// Utils
import { LINK_ACCESS_OPTIONS } from '@/utils/sharing/shareRoles';
import { mapShare } from '@/utils/sharing/shareLinks';
import { nextOpenRow } from '@/utils/sharing/shareRows';
import { SAMPLE_NAME, SAMPLE_PICTURE, SAMPLE_PLACE_COUNT, SAMPLE_SHOWS_LIMIT, accessOf, useSampleSharing } from './shareSample';

const NOTCH = 'stub-ticket-notch absolute z-10 size-5 rounded-full';

// One of the boarding pass's facts in a dashed box: its label in small gold capitals over its value
function Fact({ label, children }) {
  return (
    <div className='grid content-start gap-0.5 rounded-lg border border-dashed border-atlas-gold-muted/70 px-2.5 py-1.5'>
      <dt className='text-[0.6rem] font-bold uppercase tracking-wider text-atlas-gold'>{label}</dt>
      <dd className='truncate text-sm leading-tight text-atlas-cream sm:text-base'>{children}</dd>
    </div>
  );
}

/**
 * A part that folds open, as a slim ticket: its icon on a gold rubber stamp on the stub, behind a
 * dashed perforation punched at both ends, its name and a line saying what's in it, and the arrow.
 * Open, what it holds goes under a dashed line across the ticket.
 */
function TicketRow({ id, icon, title, summary, open, onToggle, children }) {
  const uid = useId();
  return (
    <section aria-labelledby={`${uid}-title`} className='stub-ticket stub-ticket-slim relative grid overflow-hidden' data-lab-row={id} data-open={open ? 'true' : 'false'}>
      <h3 className='grid'>
        <button
          type='button'
          aria-expanded={open}
          aria-controls={`${uid}-body`}
          onClick={() => onToggle(id)}
          className='grid min-h-16 w-full select-none grid-cols-[4.25rem_minmax(0,1fr)_auto] items-stretch text-left'
        >
          <span aria-hidden='true' className='stub-ticket-stub relative grid place-items-center border-r-2 border-dashed py-3'>
            <span className='grid size-10 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-lg text-atlas-gold'>{icon}</span>
            <span className={`${NOTCH} -right-2.5 -top-2.5`} />
            {open ? null : <span className={`${NOTCH} -bottom-2.5 -right-2.5`} />}
          </span>
          <span className='grid content-center gap-0.5 py-3 pl-4 pr-2'>
            <span id={`${uid}-title`} className='text-lg font-semibold leading-tight text-atlas-cream'>
              {title}
            </span>
            <span className='text-sm text-atlas-muted'>{summary}</span>
          </span>
          <FiChevronDown aria-hidden='true' className={`mr-4 self-center text-xl text-atlas-gold transition-transform motion-reduce:transition-none ${open ? 'rotate-180' : ''}`} />
        </button>
      </h3>
      <div id={`${uid}-body`} hidden={!open} className='grid gap-4 border-t border-dashed border-atlas-gold-muted p-4'>
        {children}
      </div>
    </section>
  );
}

/**
 * 2. A boarding pass. The name is said once, in the title strip. The top is a ticket: "Boarding
 * pass · Sharing" and a barcode, who can open it (the site's dropdown) with what that means at the
 * usual size, then three facts in dashed boxes (your role, the people with access, the places on
 * the map); the map's picture on the stub, behind a perforation punched at both ends (across the
 * top on a phone). Then the link with its copy icon and "Share" in words, the burgundy button, and
 * "Make a new link" under it. The four parts are slim tickets of their own, each with its icon
 * stamped on its stub and a line saying what's in it, folding open one at a time.
 */
function SharePassSample() {
  const uid = useId();
  const s = useSampleSharing();
  const [openRow, setOpenRow] = useState(null);
  const rowProps = (row) => ({ id: row, open: openRow === row, onToggle: (id) => setOpenRow((was) => nextOpenRow(was, id)) });
  const share = mapShare({ link: s.link, kind: 'map', name: SAMPLE_NAME });

  return (
    <LabDialogFrame title={`Share ${SAMPLE_NAME}`} data-lab-share-dialog='pass'>
      <div className='stub-ticket relative grid overflow-hidden sm:grid-cols-[minmax(0,1fr)_12.5rem]'>
        <div className='grid content-start gap-4 p-5'>
          <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
            <p className={TICKET_LABEL}>Boarding pass · Sharing</p>
            <span aria-hidden='true' className='atlas-barcode h-5 w-16' />
          </div>
          <div className='grid gap-1.5'>
            <label htmlFor={`${uid}-access`} className='text-sm font-semibold'>
              Who can open it
            </label>
            <PlainOptionSelect
              id={`${uid}-access`}
              value={s.linkAccess}
              options={LINK_ACCESS_OPTIONS.map(({ value, label }) => ({ value, label }))}
              onChange={(e) => s.setLinkAccess(e.target.value)}
            />
            <p className='text-sm text-atlas-muted'>{accessOf(s.linkAccess).hint}.</p>
          </div>
          <dl className='grid grid-cols-3 gap-2'>
            <Fact label='Role'>Owner</Fact>
            <Fact label='People'>{s.peopleCount}</Fact>
            <Fact label='Places'>{SAMPLE_PLACE_COUNT}</Fact>
          </dl>
        </div>
        {/* The stub: across the top on a phone (the perforation along its top), on the right from sm */}
        <div className='stub-ticket-stub relative row-start-1 grid content-center justify-items-center gap-2 border-b-2 border-dashed p-4 sm:col-start-2 sm:border-b-0 sm:border-l-2'>
          <span aria-hidden='true' className={`${NOTCH} -bottom-2.5 -left-2.5 sm:bottom-auto sm:-top-2.5`} />
          <span aria-hidden='true' className={`${NOTCH} -bottom-2.5 -right-2.5 sm:right-auto sm:-left-2.5`} />
          <div className='grid w-full max-w-64'>
            <ShareMapPicture codes={SAMPLE_PICTURE.codes} pins={SAMPLE_PICTURE.pins} />
          </div>
          <p className={TICKET_LABEL}>Destination: the world</p>
        </div>
      </div>

      <div className='grid gap-2'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-3'>
          <label htmlFor={`${uid}-link`} className='text-sm font-semibold'>
            Share link
          </label>
          <ResetLink onReset={s.resetLink} />
        </div>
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
      </div>

      <div className='grid gap-3'>
        <TicketRow {...rowProps('invite')} icon={<FiUserPlus />} title='Invite people' summary='By email, as a viewer, editor or co-owner'>
          <InviteForm onAdd={s.invite} />
        </TicketRow>
        <TicketRow {...rowProps('people')} icon={<FiUsers />} title='People with access' summary={`${s.peopleCount} people · you’re the owner`}>
          <PeopleList s={s} />
        </TicketRow>
        <TicketRow
          {...rowProps('website')}
          icon={<FiCode />}
          title='Put it on your website'
          summary={s.linkOn ? 'Your map, kept up to date on a blog or website' : 'Needs “Anyone with the link”'}
        >
          <ShareEmbedBox shareCode={s.shareCode} name={SAMPLE_NAME} linkOn={s.linkOn} />
        </TicketRow>
        <TicketRow {...rowProps('slideshows')} icon={<FiImage />} title='Slideshows' summary={`${s.shows.length} saved, each with its own link`}>
          <ShowList s={s} limit={SAMPLE_SHOWS_LIMIT} />
        </TicketRow>
      </div>
    </LabDialogFrame>
  );
}

export default SharePassSample;
