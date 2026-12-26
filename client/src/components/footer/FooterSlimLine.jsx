import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
import { CONTACT_PAGE_URL, PRIVACY_POLICIES_PAGE_URL, TERMS_AND_CONDITIONS_PAGE_URL } from '@/utils/constants/routes';
// Components
import AppLink from '@/components/common/AppLink';
import useFooterYear from './useFooterYear';

const LINKS = [
  { to: PRIVACY_POLICIES_PAGE_URL, label: 'Privacy' },
  { to: TERMS_AND_CONDITIONS_PAGE_URL, label: 'Terms' },
  { to: CONTACT_PAGE_URL, label: 'Contact' },
];

// The link's own padding makes it a bigger target to tap than its small capitals
const LINK_CLASS = 'inline-block py-1 underline-offset-4 hover:underline';

// The sign-in pages' footer (login, sign-up, forgotten and reset password; 26 Dec 2026, the
// user's pick over the full footer, which would pull people away from the form and double a
// phone's page): the privacy notice in reach where the details are asked for, and a way to
// write in for someone who can't get in. Drawn as the boarding pass's kicker is ("MY PLANET
// VIEW · BOARDING PASS"): small spaced capitals between short gold lines (from sm, as the
// kicker's), gold dots between them, no underline until hovered, the © under it smaller and
// fainter (26 Dec 2026, the user's pick, after the first try in plain underlined words under a
// gold rule was "really ugly"). The words are the ground's heading colour, as every small
// capital on the ground is: gold-cream on the navy, navy on the cream paper, where the gold
// reads at 2.6:1 and small words need 4.5:1 (WCAG AA)
function FooterSlimLine() {
  const year = useFooterYear();
  return (
    <footer
      role='contentinfo'
      aria-label={`${CompanyName} site footer`}
      data-slim-footer=''
      className='grid justify-items-center gap-1 px-4 pb-8 text-center sm:px-8'
    >
      <nav
        aria-label='Privacy, terms and contact'
        className='grid items-center gap-3 text-xs uppercase tracking-wider text-ground-title sm:grid-cols-[1.5rem_auto_1.5rem] sm:tracking-xl'
      >
        <span aria-hidden='true' className='hidden h-px bg-ground-gold sm:block' />
        <ul className='grid grid-flow-col items-center gap-x-3'>
          {LINKS.map(({ to, label }, index) => (
            <li key={to} className='grid grid-flow-col items-center gap-x-3'>
              {index > 0 ? <span aria-hidden='true' className='text-ground-gold'>·</span> : null}
              <AppLink to={to} label={label} className={LINK_CLASS} />
            </li>
          ))}
        </ul>
        <span aria-hidden='true' className='hidden h-px bg-ground-gold sm:block' />
      </nav>
      <p className='text-2xs uppercase tracking-wider text-ground-muted'>
        © {year} {CompanyName}
      </p>
    </footer>
  );
}

export default FooterSlimLine;
