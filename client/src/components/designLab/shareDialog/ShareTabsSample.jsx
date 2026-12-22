import React, { useId, useState } from 'react';
// Icons
import { FiCode, FiImage, FiSend, FiUsers } from 'react-icons/fi';
// Components
import InlineAlert from '@/components/common/InlineAlert';
import PanelTabs from '@/components/common/PanelTabs';
import ShareMapPicture from '@/components/sharing/ShareMapPicture';
import ShareEmbedBox from '@/components/sharing/ShareEmbedBox';
import ShareLinkChoices from '@/components/shareCard/ShareLinkChoices';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import { InviteForm, LabDialogFrame, PeopleList, ResetLink, ShowList, TICKET_LABEL } from './labParts';
// Utils
import { LINK_ACCESS_OPTIONS } from '@/utils/sharing/shareRoles';
import { mapShare } from '@/utils/sharing/shareLinks';
import { SAMPLE_NAME, SAMPLE_PICTURE, SAMPLE_PLACE_COUNT, SAMPLE_SHOWS_LIMIT, accessOf, useSampleSharing } from './shareSample';

/**
 * 4. Send it from here. One step fewer: the top is the map's picture in a gold-edged box beside who
 * can open it (the site's dropdown) and what that means, with what's on the map under it. Then the
 * site's tabs, the chosen one burgundy: "Send" opens on the message, the link (each with its copy
 * icon) and the gold circles of the apps and email straight away, the way the second dialog does
 * now, so there's no "Share" to press first, and says so when only the people added could open the
 * link; "People" invites and lists them; "Website" the code for a blog; "Slideshows" their links.
 */
function ShareTabsSample() {
  const uid = useId();
  const s = useSampleSharing();
  const [tab, setTab] = useState('send');
  const share = mapShare({ link: s.link, kind: 'map', name: SAMPLE_NAME });
  const tabs = [
    { id: 'send', label: 'Send', icon: FiSend },
    { id: 'people', label: 'People', icon: FiUsers, count: s.peopleCount },
    { id: 'website', label: 'Website', icon: FiCode },
    { id: 'slideshows', label: 'Slideshows', icon: FiImage, count: s.shows.length },
  ];
  const tabId = (id) => `${uid}-tab-${id}`;
  const panelId = (id) => `${uid}-panel-${id}`;

  return (
    <LabDialogFrame title={`Share ${SAMPLE_NAME}`} data-lab-share-dialog='tabs'>
      <div className='grid gap-4 sm:grid-cols-[13rem_minmax(0,1fr)] sm:items-center'>
        <div className='grid rounded-lg border border-atlas-gold-muted bg-atlas-deep/60 p-2'>
          <ShareMapPicture codes={SAMPLE_PICTURE.codes} pins={SAMPLE_PICTURE.pins} />
        </div>
        <div className='grid content-center gap-1.5'>
          <label htmlFor={`${uid}-access`} className={TICKET_LABEL}>
            Who can open it
          </label>
          <PlainOptionSelect
            id={`${uid}-access`}
            value={s.linkAccess}
            options={LINK_ACCESS_OPTIONS.map(({ value, label }) => ({ value, label }))}
            onChange={(e) => s.setLinkAccess(e.target.value)}
          />
          <p className='text-sm text-atlas-muted'>{accessOf(s.linkAccess).hint}.</p>
          <p className='text-sm text-atlas-muted'>
            {SAMPLE_PLACE_COUNT} places · {s.peopleCount} people with access
          </p>
        </div>
      </div>

      <PanelTabs label='Ways to share' tabs={tabs} value={tab} onChange={setTab} tabId={tabId} panelId={panelId} />

      <div id={panelId('send')} role='tabpanel' aria-labelledby={tabId('send')} hidden={tab !== 'send'} className='grid gap-4'>
        {s.linkOn ? null : (
          <InlineAlert tone='info'>Only the people you add can open this link. To send it to anyone, choose “Anyone with the link” above.</InlineAlert>
        )}
        <ShareLinkChoices url={s.link} message={share.message} subject={share.subject} contentType={share.contentType} />
        <ResetLink onReset={s.resetLink} align='justify-self-start' />
      </div>
      <div id={panelId('people')} role='tabpanel' aria-labelledby={tabId('people')} hidden={tab !== 'people'} className='grid gap-4'>
        <InviteForm onAdd={s.invite} />
        <PeopleList s={s} />
      </div>
      <div id={panelId('website')} role='tabpanel' aria-labelledby={tabId('website')} hidden={tab !== 'website'} className='grid gap-4'>
        <ShareEmbedBox shareCode={s.shareCode} name={SAMPLE_NAME} linkOn={s.linkOn} />
      </div>
      <div id={panelId('slideshows')} role='tabpanel' aria-labelledby={tabId('slideshows')} hidden={tab !== 'slideshows'} className='grid gap-4'>
        <ShowList s={s} limit={SAMPLE_SHOWS_LIMIT} />
      </div>
    </LabDialogFrame>
  );
}

export default ShareTabsSample;
