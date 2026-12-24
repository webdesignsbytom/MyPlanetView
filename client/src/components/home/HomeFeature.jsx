import React from 'react';
import { Link } from 'react-router-dom';
// Components
import HomeHeading from './HomeHeading';
import HomePoints from './HomePoints';
import HomeShots from './HomeShots';
import { InlinePlaneArrow } from '../common/PlaneArrow';

/**
 * A link drawn straight on the page under a feature's words: the ground's title colour, underlined,
 * with the plane arrow after it. Only ever to a public page (the SEO playbook's L rules: never into a
 * sign-in page). The arrow sits in the line after a no-break space, so the one underline runs on under
 * it with no break (23 Dec 2026, the user's wish) and it never wraps onto a line of its own.
 * `className` places it (centred on a phone where its words are left-aligned).
 */
export function HomeTextLink({ to, className = '', children, ...rest }) {
  return (
    <Link
      to={to}
      className={`font-semibold text-ground-title underline decoration-ground-gold decoration-2 underline-offset-4 hover:text-ground-gold ${className}`}
      data-home-text-link=''
      {...rest}
    >
      {children}
      <InlinePlaneArrow />
    </Link>
  );
}

/**
 * One of the home page's features (21 Dec 2026, the user's plan: docs/business/SELLING-POINTS.md
 * "The home page"): its words on the page (the heading, a paragraph or two and its points with their
 * icons, then `children`, its links) beside two pictures of the site on prints. Side by side from lg,
 * the pictures on the right, or on the left when `flip`, with seven twelfths of the row, so what
 * they show can be read; the words first on a phone. `feature` is one
 * of utils/data/homeData.js's. The words come in from the page's edge as a card's do below lg
 * (ground-inset); its points are in a ticket (HomePoints).
 */
function HomeFeature({ feature, flip = false, children = null }) {
  const headingId = `home-${feature.id}-heading`;
  return (
    <section
      aria-labelledby={headingId}
      data-home-feature={feature.id}
      className={`grid items-center gap-12 lg:gap-14 ${flip ? 'lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)]' : 'lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]'}`}
    >
      <div className={`ground-inset grid content-start justify-items-start gap-5 ${flip ? 'lg:col-start-2 lg:row-start-1' : ''}`}>
        <HomeHeading id={headingId} kicker={feature.kicker} title={feature.title} />
        {feature.paragraphs.map((paragraph) => (
          <p key={paragraph} className='text-lg leading-relaxed'>
            {paragraph}
          </p>
        ))}
        <HomePoints points={feature.points} />
        {children}
      </div>
      <div className={`grid ${flip ? 'lg:col-start-1 lg:row-start-1' : ''}`}>
        <HomeShots name={feature.id} shots={feature.shots} postmark={feature.postmark} stamp={feature.stamp} extras={feature.extras} flip={flip} />
      </div>
    </section>
  );
}

export default HomeFeature;
