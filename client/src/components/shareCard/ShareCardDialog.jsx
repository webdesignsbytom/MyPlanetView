import React, { Suspense, lazy } from 'react';
import { createPortal } from 'react-dom';
// Components
import Modal from '@/components/common/Modal';
import ShareLinkChoices from './ShareLinkChoices';
import ShareDialogHeading from './ShareDialogHeading';

// The picture's drawing (the map's outlines) loads only for a picture, never for a link alone
const ShareCardPreview = lazy(() => import('./ShareCardPreview'));

const PICTURE_INTRO = 'Your countries and counts for Instagram, WhatsApp or anywhere. Never your photos.';
const LINK_INTRO = 'Choose how to send it. You can change the message first.';

/**
 * The site's one share dialog (29 Nov 2026, the user's wish: "a share modal where you pick how you
 * want to share"; docs/FEATURE-PLAN.md "Sharing links"). Portalled, so it sits over the whole page.
 * - `card`: a picture to share (utils/shareCard/; 21 Nov 2026), from the statistics panel and Vs
 *   mode: the share sheet with the picture, Save and "Copy words" (ShareCardPreview). Drawn as the
 *   user designed it (19 Dec 2026): a narrow card, its title centred over the compass rule
 *   (ShareDialogHeading), the card's own line under it (`dialogIntro`, utils/shareCard/cardOptions.js).
 * - `link` `{ url, message, subject, contentType }`: a link to send (ShareLinkButton, from every
 *   ShareLinkBox): the message, chat apps, a text, email, social sites and copying (ShareLinkChoices).
 */
function ShareCardDialog({ card = null, link = null, title = null, intro = null, onClose }) {
  const heading = title ?? card?.dialogTitle ?? (card ? 'Share a picture of your map' : 'Share the link');
  const words = intro ?? (card ? card.dialogIntro || PICTURE_INTRO : LINK_INTRO);
  if (card) {
    return createPortal(
      <Modal title={heading} narrow onClose={onClose} hero={(titleId) => <ShareDialogHeading titleId={titleId} title={heading} intro={words} />}>
        <Suspense
          fallback={
            <p className='text-center text-sm' aria-live='polite'>
              Making your picture…
            </p>
          }
        >
          <ShareCardPreview card={card} />
        </Suspense>
      </Modal>,
      document.body,
    );
  }
  // A link's dialog headed as a picture's: its title and line on the lighter strip (21 Dec 2026)
  return createPortal(
    <Modal title={heading} onClose={onClose} hero={(titleId) => <ShareDialogHeading titleId={titleId} title={heading} intro={words} />}>
      {link ? <ShareLinkChoices url={link.url} message={link.message} subject={link.subject} contentType={link.contentType} /> : null}
    </Modal>,
    document.body,
  );
}

export default ShareCardDialog;
