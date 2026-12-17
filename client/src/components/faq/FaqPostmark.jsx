import React from 'react';
// Components
import Postmark from '@/components/common/Postmark';

/**
 * The FAQ hero's postmark (17 Dec 2026, the user's design: a red "Travel guide" postmark; on the
 * front print's corner, the user's wish): components/common/Postmark.jsx with TRAVEL over its top,
 * GUIDE under it, a plane in the middle and wavy lines running off to its right, in the red ink
 * that lets the print show through (styles/prints.css .postmark-red). Drawn, as the user has no
 * picture of one yet (the bucket list's is theirs).
 */
function FaqPostmark() {
  return (
    // On the front print's bottom right corner, its lines running off onto the page, all inside
    // the prints' box (the user's wish: over the top print it ran out of the hero)
    <Postmark
      id='faq-postmark'
      top='TRAVEL'
      bottom='GUIDE'
      waves
      className='postmark-red absolute bottom-[4%] right-[8%] block h-auto w-[22%]'
      data-faq-postmark=''
    />
  );
}

export default FaqPostmark;
