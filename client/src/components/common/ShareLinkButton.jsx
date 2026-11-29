import React, { Suspense, lazy, useState } from 'react';
// Components
import Button from '@/components/common/Button';

const loadDialog = () => import('@/components/shareCard/ShareCardDialog');
const ShareCardDialog = lazy(loadDialog);

/**
 * "Share": opens the share dialog for a link (ShareCardDialog `link`: chat apps, a text, email,
 * social sites; docs/FEATURE-PLAN.md "Sharing links"), its code fetched on the first press. In
 * every ShareLinkBox, and on its own where there's no link to show (a guess game's score).
 * `name` names what the link is to, for the button and the dialog ("Share Paris and Rome");
 * `children` the button's words when they aren't "Share"; `title` the dialog's heading.
 */
function ShareLinkButton({ link, message = '', subject = '', contentType = 'link', name = null, title = null, quiet = true, children = null }) {
  const [open, setOpen] = useState(false);
  const label = name ? `Share ${name}` : 'Share the link';
  return (
    <>
      <Button quiet={quiet} onClick={() => setOpen(true)} ariaLabel={children ? undefined : label}>
        {children ?? 'Share'}
      </Button>
      {open ? (
        <Suspense fallback={null}>
          <ShareCardDialog link={{ url: link, message, subject, contentType }} title={title ?? label} onClose={() => setOpen(false)} />
        </Suspense>
      ) : null}
    </>
  );
}

export default ShareLinkButton;
