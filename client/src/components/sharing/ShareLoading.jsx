import React from 'react';
// Icons
import { IoShareSocial } from 'react-icons/io5';
// Components
import Button from '@/components/common/Button';
import Modal from '@/components/common/Modal';
import ShareLinkBox from '@/components/common/ShareLinkBox';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import ShareFoldRow from './ShareFoldRow';
import ShareGeneralAccess from './ShareGeneralAccess';
import SharePass from './SharePass';
import ThroughMapNote from './ThroughMapNote';
// Constants
import { FULL_BUSINESS_URL } from '@/utils/constants/constants';
// Utils
import { FOR_THE_VISIT, recall } from '@/utils/data/panelCache';
import { sharingKey } from '@/utils/sharing/sharingCache';
import { ROLE_LABELS, ROLE_WITH_ARTICLE, WHO_MANAGES_WORDS, managesSharing } from '@/utils/sharing/shareRoles';
import { SHARE_ROW_ICONS, SHARE_ROW_TITLES, rowSummary, shareRowsFor } from '@/utils/sharing/shareRows';

const nothing = () => {};

/**
 * The dialog's contents laid out unseen, so the loading box is exactly as tall as the dialog will
 * open (a phone's width too): the boarding pass with its facts (SharePass), the link (or a
 * member's note and leaving), then the rows the person will have (shareRowsFor), folded, each with
 * its line. The link setting is the one kept from an earlier opening this visit, else Restricted, as
 * a new map starts. The facts and the rows' lines are one line whatever they will say, so the
 * stand-ins' numbers lay them out as tall. `said`: a trip's `canManageSharing`, as the dialog's
 * `manages` (its editors manage it too since 2 Jan 2027, someone on the trip alone doesn't).
 */
function UnseenLayout({ id, role, said, resource, picture, canLeave, throughMap }) {
  const kind = resource === 'maps' ? 'map' : 'trip';
  const manages = managesSharing(resource, role, said);
  const linkAccess = (id && recall(sharingKey(resource, id), FOR_THE_VISIT)?.linkAccess) || 'RESTRICTED';
  const rows = shareRowsFor(resource, role, said);
  const facts = [
    { key: 'role', label: 'Role', value: ROLE_LABELS[role] || 'Viewer' },
    ...(manages ? [{ key: 'people', label: 'People', value: 0 }] : []),
    ...(picture ? [{ key: 'places', label: 'Places', value: 0 }] : []),
  ];
  return (
    <div aria-hidden='true' inert className='invisible grid content-start gap-4 [grid-area:1/1]' data-share-unseen=''>
      <div className='grid gap-4'>
        <SharePass picture={picture ? {} : null} placeholder facts={facts}>
          {manages ? (
            <ShareGeneralAccess value={linkAccess} busy onChange={nothing} />
          ) : (
            <p className='text-sm'>
              You’re {ROLE_WITH_ARTICLE[role] || 'a viewer'} on this {kind}. {WHO_MANAGES_WORDS[kind]}
            </p>
          )}
        </SharePass>
        {manages ? (
          <ShareLinkBox feature title='Share link' link={`${FULL_BUSINESS_URL}/shared/XXXX-XXXX-XXXX`} reset={{ label: 'Make a new link', question: '', onConfirm: nothing }} />
        ) : !canLeave ? (
          // Seen only through its map: the dialog's line on leaving the map, or nothing (finding 39)
          throughMap ? (
            <ThroughMapNote kind={kind} mapName={throughMap} />
          ) : null
        ) : (
          <div className='grid justify-start'>
            <Button quiet>Remove me from this {kind}</Button>
          </div>
        )}
      </div>
      {rows.length ? (
        <div className='grid gap-3 py-1'>
          {rows.map((row) => {
            const Icon = SHARE_ROW_ICONS[row];
            return (
              <ShareFoldRow
                key={row}
                id={row}
                icon={<Icon />}
                title={SHARE_ROW_TITLES[row]}
                summary={rowSummary(row, { resource, role, linkOn: linkAccess === 'ANYONE_WITH_LINK' })}
                open={false}
                onToggle={nothing}
              />
            );
          })}
        </div>
      ) : null}
    </div>
  );
}

/**
 * The share dialog while it loads (17 Dec 2026, the user's wishes: "a custom loading spinner that
 * runs and doesnt show the actual container until everything has loaded. like the passport does
 * on its page", then "the loading container … should be the same shape and size as the open
 * modal"): the dialog itself, its title strip and close stamp, as wide and as tall as it will open
 * (its contents laid out unseen underneath), its body the album's loading page (a dashed ring
 * turning round the share stamp) over them. It stands in while the dialog's code downloads (the
 * map page's MapOverlayBoundary `loading`, the trip page's Suspense) and while its sharing settings
 * and the map's slideshows load (ShareDialog), so the dialog only ever opens whole. Escape, its
 * close stamp or a press on the dimmed page closes it.
 */
function ShareLoading({ id = null, name = '', role = 'VIEWER', manages = null, resource = 'maps', picture = false, canLeave = true, throughMap = null, onClose }) {
  return (
    <Modal title={`Share ${name}`} onClose={() => onClose?.()} roomy plainTitle fixedBody='grid-rows-[minmax(0,max-content)]'>
      <div className='grid min-h-0 grid-rows-[minmax(0,1fr)] overflow-hidden' data-share-loading=''>
        <UnseenLayout id={id} role={role} said={manages} resource={resource} picture={picture} canLeave={canLeave} throughMap={throughMap} />
        <div className='grid min-h-0 [grid-area:1/1]'>
          <PanelEmptyState busy shape='fill' icon={<IoShareSocial />} title='Opening sharing…' />
        </div>
      </div>
    </Modal>
  );
}

export default ShareLoading;
