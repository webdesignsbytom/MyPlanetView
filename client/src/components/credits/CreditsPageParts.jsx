import React from 'react';
import { Link } from 'react-router-dom';
import { FaCamera } from 'react-icons/fa';
// Components
import Button from '@/components/common/Button';
import InlineAlert from '@/components/common/InlineAlert';
import PageLoading from '@/components/common/PageLoading';
import PlaneArrow from '@/components/common/PlaneArrow';
// Utils
import { NAVY_PILL, NAVY_PILL_ICON } from '@/utils/layout/navyPill';

const BACK_LINK = `${NAVY_PILL} px-4! py-2! text-sm!`;
const BACK_ICON = `${NAVY_PILL_ICON} h-4!`;

/** The way back up the credits (a section's page to the credits, a country's to its section), as the trips page's back to the map. */
export function CreditsBackLink({ to, children }) {
  return (
    <Link to={to} className={`${BACK_LINK} justify-self-start`} data-credits-back=''>
      <PlaneArrow way='left' className={BACK_ICON} />
      {children}
    </Link>
  );
}

/** The credits on their way (the stamp loader), or the words that they couldn't be loaded, with "Try again". */
export function CreditsLoadState({ failed, retry }) {
  if (!failed) return <PageLoading icon={<FaCamera />} title='Loading the credits…' />;
  return (
    <div className='grid justify-items-center gap-3' data-credits-failed=''>
      <InlineAlert>The credits couldn’t be loaded. Check your connection and try again.</InlineAlert>
      <Button quiet onClick={retry}>
        Try again
      </Button>
    </div>
  );
}

/** The grid of cards that open the credits' pages (CreditLinkCard), as many to a row as fit at 17rem or more, one on a phone. */
export function CreditCardGrid({ labelledBy, children }) {
  return (
    <ul className='grid grid-cols-[repeat(auto-fill,minmax(min(100%,17rem),1fr))] gap-5' aria-labelledby={labelledBy} data-credit-cards=''>
      {children}
    </ul>
  );
}
