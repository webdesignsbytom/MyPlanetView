import React from 'react';
import { useAtlasLook } from '@/components/site/siteLook';

/**
 * A note in a box under a page's title (a payment's thanks, "No payment was taken.", a closed
 * shop). In the atlas look it's the atlas card, which brings its own ink; a bare
 * `ticket-edge bg-paper-cream` there is navy words on a navy card (1 Jan 2027, the user's report
 * on the gifts page's thanks). `icon` (a react-icon) goes in gold on the left, as the gift's
 * thumbs up (the user's wish, 1 Jan 2027). Other props (`role`, `data-*`) go on the paragraph.
 */
function PageNote({ icon = null, className = '', children, ...rest }) {
  const atlas = useAtlasLook();
  const box = `${atlas ? 'atlas-card' : 'ticket-edge bg-paper-cream'} px-6 py-4`;
  const layout = icon ? 'grid grid-cols-[auto_1fr] items-center gap-4' : '';
  return (
    <p className={`${box} ${layout} ${className}`.replace(/\s+/g, ' ').trim()} {...rest}>
      {icon ? (
        <>
          <span aria-hidden='true' className='grid text-2xl text-atlas-gold' data-page-note-icon=''>
            {icon}
          </span>
          <span>{children}</span>
        </>
      ) : (
        children
      )}
    </p>
  );
}

export default PageNote;
