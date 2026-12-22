import React, { Suspense, lazy, useState } from 'react';
// Components
import Button from '@/components/common/Button';
import MapIconButton from '@/components/map/MapIconButton';

const loadDialog = () => import('@/components/shareCard/ShareCardDialog');
const ShareCardDialog = lazy(loadDialog);

/**
 * "Share": opens the share dialog for a link (ShareCardDialog `link`: chat apps, a text, email,
 * social sites; docs/FEATURE-PLAN.md "Sharing links"), its code fetched on the first press. In
 * every ShareLinkBox, and on its own where there's no link to show (a guess game's score).
 * `name` names what the link is to, for the button and the dialog ("Share Paris and Rome");
 * `children` the button's words when they aren't "Share"; `title` the dialog's heading. `small`
 * and `icon` (before the words, the name kept) are ShareLinkBox's compact button. `iconOnly`: the
 * icon alone, named for screen readers (the share dialog's link row; 17 Dec 2026, the user's design).
 * `round`: the icon alone on a small round button (MapIconButton's raised navy), beside a saved
 * slideshow's other round buttons (MapShowsSection; 21 Dec 2026).
 */
function ShareLinkButton({
  link,
  message = '',
  subject = '',
  contentType = 'link',
  name = null,
  title = null,
  quiet = true,
  small = false,
  icon = null,
  iconOnly = false,
  round = false,
  children = null,
}) {
  const [open, setOpen] = useState(false);
  const label = name ? `Share ${name}` : 'Share the link';
  return (
    <>
      {round ? (
        <MapIconButton quiet small label={label} onClick={() => setOpen(true)}>
          {icon}
        </MapIconButton>
      ) : (
        <Button quiet={quiet} small={small} onClick={() => setOpen(true)} ariaLabel={children && !iconOnly ? undefined : label}>
          {icon}
          {iconOnly && icon ? null : icon ? <span>{children ?? 'Share'}</span> : (children ?? 'Share')}
        </Button>
      )}
      {open ? (
        <Suspense fallback={null}>
          <ShareCardDialog link={{ url: link, message, subject, contentType }} title={title ?? label} onClose={() => setOpen(false)} />
        </Suspense>
      ) : null}
    </>
  );
}

export default ShareLinkButton;
