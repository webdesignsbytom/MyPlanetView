import React, { useEffect, useRef, useState } from 'react';
// Components
import Button from '@/components/common/Button';
// Utils
import { creatorLinks } from '@/utils/plans/promoCodes';

const COPIED_MS = 2500;

/**
 * A creator's links (job 4, 9 Dec 2026): the sign-up page with their code, one per platform
 * they post on (TikTok, Instagram, YouTube, anywhere else), each tagged so analytics says which
 * platform brought a visitor, never the code. Each with its own Copy, to send to the creator.
 */
function CreatorLinks({ code }) {
  const [copied, setCopied] = useState(null);
  const timerRef = useRef(null);
  useEffect(() => () => clearTimeout(timerRef.current), []);

  const copy = async (link) => {
    try {
      await navigator.clipboard.writeText(link.url);
      setCopied(link.id);
      clearTimeout(timerRef.current);
      timerRef.current = setTimeout(() => setCopied(null), COPIED_MS);
    } catch {
      setCopied(null);
    }
  };

  return (
    <div className='grid gap-2' data-creator-links=''>
      <p className='text-sm font-semibold text-colour9'>Links for the creator</p>
      <ul className='grid gap-2' aria-label={`Links for ${code}`}>
        {creatorLinks(code).map((link) => (
          <li key={link.id} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 text-sm' data-creator-link={link.id}>
            <div className='grid min-w-0 gap-0.5'>
              <span className='font-medium'>{link.name}</span>
              <span className='break-all text-xs'>{link.url}</span>
            </div>
            <Button small quiet ariaLabel={`Copy ${code}’s link for ${link.place}`} onClick={() => copy(link)}>
              {copied === link.id ? 'Copied' : 'Copy'}
            </Button>
          </li>
        ))}
      </ul>
      <p className='sr-only' role='status'>
        {copied ? 'Link copied.' : ''}
      </p>
    </div>
  );
}

export default CreatorLinks;
