import React, { useLayoutEffect, useRef, useState } from 'react';
// Utils
import {
  ABOUT_PAGE_URL,
  ACCOUNT_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  CHALLENGES_PAGE_URL,
  CONTACT_PAGE_URL,
  FAQ_PAGE_URL,
  HOME_PAGE_URL,
  MAP_PAGE_URL,
  PASSPORT_PAGE_URL,
} from '@/utils/constants/routes';
import { COUNTRIES_SECTION } from '@/utils/countries/countryRoutes';
import { PLANE_ICON } from '@/utils/data/svgIcons';
import { compassStar } from '@/utils/designLab/barNameOptions';
import { star } from '@/utils/layout/roundStamp';
// Components
import SvgIcon from '@/components/common/SvgIcon';
import SiteStamp from '@/components/site/SiteStamp';
// Styles
import '@/styles/barNameLab.css';

// A signed-in member's links, as the bar has them, Challenges the page you're on
const LINKS = [
  [HOME_PAGE_URL, 'Home'],
  [MAP_PAGE_URL, 'My Map'],
  [ABOUT_PAGE_URL, 'About'],
  [BUCKET_LIST_PAGE_URL, 'Bucket List'],
  [CHALLENGES_PAGE_URL, 'Challenges'],
  [COUNTRIES_SECTION.href, COUNTRIES_SECTION.name],
  [FAQ_PAGE_URL, 'FAQ'],
  [PASSPORT_PAGE_URL, 'Passport'],
  [CONTACT_PAGE_URL, 'Contact'],
  [ACCOUNT_PAGE_URL, 'Account'],
];

// The stamp with one frame, level, its band taller for the name (sized by its height, 36px)
function FittedStamp() {
  return (
    <svg viewBox='0 0 290 52' aria-hidden='true' focusable='false' className='bar-name-fitted'>
      <defs>
        <mask id='bar-name-fitted-band'>
          <rect width='290' height='52' fill='white' />
          <text x='145' y='32.3' fontSize='18' textAnchor='middle' textLength='196' lengthAdjust='spacing' fill='black' className='font-atlas font-bold'>
            MY PLANET VIEW
          </text>
        </mask>
      </defs>
      <rect x='1.75' y='1.75' width='286.5' height='48.5' rx='6' fill='none' stroke='currentColor' strokeWidth='2.5' />
      <path d={star(19, 26, 6.5)} fill='currentColor' />
      <path d={star(271, 26, 6.5)} fill='currentColor' />
      <rect x='32' y='9' width='226' height='34' rx='2' fill='currentColor' mask='url(#bar-name-fitted-band)' />
    </svg>
  );
}

// A small round seal: two rings and a compass star
function Seal() {
  return (
    <svg viewBox='0 0 40 40' aria-hidden='true' focusable='false' className='bar-name-seal'>
      <circle cx='20' cy='20' r='18.5' fill='none' stroke='currentColor' strokeWidth='2' />
      <circle cx='20' cy='20' r='15' fill='none' stroke='currentColor' strokeWidth='0.9' />
      <path d={compassStar(20, 20, 11.5)} fill='currentColor' />
    </svg>
  );
}

// Each look's name, as the bar's name link would hold it
function Name({ id }) {
  if (id === 'now') return <SiteStamp />;
  if (id === 'fitted') return <FittedStamp />;
  if (id === 'label')
    return (
      <span className='bar-name-label'>
        <svg viewBox='0 0 16 16' aria-hidden='true' focusable='false'>
          <path d={star(8, 8, 7)} fill='currentColor' />
        </svg>
        <span className='bar-name-label-band'>My Planet View</span>
        <svg viewBox='0 0 16 16' aria-hidden='true' focusable='false'>
          <path d={star(8, 8, 7)} fill='currentColor' />
        </svg>
      </span>
    );
  if (id === 'seal')
    return (
      <span className='bar-name-with-seal'>
        <Seal />
        <span className='bar-name-lines'>
          <span className='bar-name-title'>My Planet View</span>
          <span className='bar-name-kicker'>Travel map</span>
        </span>
      </span>
    );
  return (
    <span className='bar-name-caps'>
      <svg viewBox='0 0 24 24' aria-hidden='true' focusable='false'>
        <path d={compassStar(12, 12, 11)} fill='currentColor' />
      </svg>
      <span className='bar-name-title'>My Planet View</span>
    </span>
  );
}

/**
 * A copy of the site bar (components/site/SiteHeader.jsx) as a member sees it on a wide screen,
 * its name drawn one of the ways in utils/designLab/barNameOptions.js. The bar's own stylesheet
 * draws the ticket; the names are styles/barNameLab.css. The perforation stands after the name
 * whatever its width (measured here into --name-width). Below 1200px the bar hides its links
 * behind the menu, so they show only from 1200px wide. The links go to their pages.
 */
export default function BarNameSample({ look }) {
  const nameRef = useRef(null);
  const [width, setWidth] = useState(null);
  useLayoutEffect(() => {
    const name = nameRef.current;
    const measure = () => setWidth(name.getBoundingClientRect().width);
    measure();
    const watch = new ResizeObserver(measure);
    watch.observe(name);
    return () => watch.disconnect();
  }, []);
  return (
    <div data-site-bar='' data-bar-name={look.id} style={width ? { '--name-width': `${width}px` } : undefined}>
      <span ref={nameRef} className='wordmark'>
        <Name id={look.id} />
      </span>
      <span aria-hidden='true' className='bar-route'>
        <SvgIcon icon={PLANE_ICON} />
      </span>
      <nav aria-label={`Bar name sample: ${look.name}`}>
        <ul>
          {LINKS.map(([to, label]) => (
            <li key={to}>
              <a href={to} className={to === CHALLENGES_PAGE_URL ? 'current' : undefined}>
                {label}
              </a>
            </li>
          ))}
          <li>
            <a href={HOME_PAGE_URL}>Logout</a>
          </li>
        </ul>
      </nav>
    </div>
  );
}
