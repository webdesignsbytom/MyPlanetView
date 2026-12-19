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
import SharePreview from './SharePreview';
// Constants
import { FULL_BUSINESS_URL } from '@/utils/constants/constants';
// Utils
import { FOR_THE_VISIT, recall } from '@/utils/data/panelCache';
import { sharingKey } from '@/utils/sharing/sharingCache';
import { ROLE_LABELS, ROLE_WITH_ARTICLE, canManageRole } from '@/utils/sharing/shareRoles';
import { SHARE_ROW_ICONS, SHARE_ROW_TITLES, accessSummary, shareRowsFor } from '@/utils/sharing/shareRows';

const nothing = () => {};

/**
 * The dialog's contents laid out unseen, with the real name, so the loading box is exactly as tall
 * as the dialog will open (the name on one line or two, a phone's width): the picture card, the
 * link (or a member's note), then the rows the person will have (shareRowsFor), folded. The link
 * setting is the one kept from an earlier opening this visit, else Restricted, as a new map starts.
 */
function UnseenLayout({ id, name, role, resource, picture }) {
  const isMap = resource === 'maps';
  const kind = isMap ? 'map' : 'trip';
  const manages = canManageRole(role);
  const linkAccess = (id && recall(sharingKey(resource, id), FOR_THE_VISIT)?.linkAccess) || 'RESTRICTED';
  const rows = shareRowsFor(resource, role);
  return (
    <div aria-hidden='true' inert className='invisible grid content-start gap-4 [grid-area:1/1]' data-share-unseen=''>
      <div className='grid gap-4'>
        <SharePreview name={name} picture={picture ? {} : null} placeholder>
          {manages ? (
            <ShareGeneralAccess value={linkAccess} busy onChange={nothing} />
          ) : (
            <p className='text-sm'>Your role: {ROLE_LABELS[role] || 'Viewer'}</p>
          )}
        </SharePreview>
        {manages ? (
          <ShareLinkBox feature link={`${FULL_BUSINESS_URL}/shared/XXXX-XXXX-XXXX`} reset={{ label: 'Reset link', question: '', onConfirm: nothing }} />
        ) : (
          <div className='grid gap-3 text-sm'>
            <p>
              You’re {ROLE_WITH_ARTICLE[role] || 'a viewer'} on this {kind}. Only its owner{isMap ? ' and co-owners' : ''} can change who
              has access.
            </p>
            <Button quiet>Remove me from this {kind}</Button>
          </div>
        )}
      </div>
      {rows.length ? (
        <div className='grid border-t border-atlas-gold-muted/60'>
          {rows.map((row) => {
            const Icon = SHARE_ROW_ICONS[row];
            return (
              <ShareFoldRow
                key={row}
                id={row}
                icon={<Icon />}
                title={SHARE_ROW_TITLES[row]}
                summary={row === 'access' ? accessSummary(role, linkAccess) : null}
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
function ShareLoading({ id = null, name = '', role = 'VIEWER', resource = 'maps', picture = false, onClose }) {
  return (
    <Modal title={`Share ${name}`} onClose={() => onClose?.()} roomy plainTitle fixedBody='grid-rows-[minmax(0,max-content)]'>
      <div className='grid min-h-0 grid-rows-[minmax(0,1fr)] overflow-hidden' data-share-loading=''>
        <UnseenLayout id={id} name={name} role={role} resource={resource} picture={picture} />
        <div className='grid min-h-0 [grid-area:1/1]'>
          <PanelEmptyState busy shape='fill' icon={<IoShareSocial />} title='Opening sharing…' />
        </div>
      </div>
    </Modal>
  );
}

export default ShareLoading;
