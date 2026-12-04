import React from 'react';
// Context
import { useAuth } from '@/auth/AuthContext';
// Constants
import { CONTACT_PAGE_URL, MAP_PAGE_URL, PRICING_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
// Data
import { faqCta } from '@/utils/data/faqData';
// Components
import AppLink from '@/components/common/AppLink';
import CallToAction from '@/components/common/CallToAction';

/**
 * The FAQ's foot (3 Dec 2026, the user's wish: signing up and the plans at the bottom): the
 * pages' closing call to action, to sign up (or open your map once signed in) and to compare
 * the plans, then a line to the contact page for a question that isn't here. The first render
 * is signed out, as the pre-rendered page is.
 */
function FaqCta() {
  const { user } = useAuth();

  return (
    // Set well apart from the questions (the user's wish): the page's column has 1.5rem between its parts
    <div className='grid gap-6 pt-10 sm:pt-16' data-faq-cta=''>
      <CallToAction
        headingId='faq-cta-heading'
        title={user ? faqCta.signedInTitle : faqCta.title}
        text={user ? faqCta.signedInText : faqCta.text}
        link={user ? { to: MAP_PAGE_URL, label: 'Open your map' } : { to: SIGN_UP_PAGE_URL, label: 'Start your map, free' }}
        secondLink={{ to: PRICING_PAGE_URL, label: 'Compare the plans' }}
      />
      <p className='text-center text-lg'>
        Still have a question? <AppLink to={CONTACT_PAGE_URL} label='Send us a message' />.
      </p>
    </div>
  );
}

export default FaqCta;
