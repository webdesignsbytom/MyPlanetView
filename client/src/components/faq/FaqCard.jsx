import React from 'react';
// Data
import { QUESTION_CIRCLE_ICON } from '@/utils/data/svgIcons';
// Components
import SvgIcon from '@/components/common/SvgIcon';
// Styles: the FAQ's questions (FaqItem)
import '@/styles/faq.css';
import { plural } from '@/utils/functions/plural';

/**
 * A card of questions and answers, the site's FAQs all over (22 Dec 2026, the user's wish, of the
 * design lab's FAQ panels: "the general container ... doesnt really match the page. match the page
 * styles", then "i like 7 can we use that for any faqs on the site"): the site's card
 * (`atlas-card`, navy in light mode, cream in dark), headed as the account page's cards are
 * (AccountCard): on the lighter strip its icon in a double gold ring (`icon`, an svgIcons.js
 * object, as some FAQs are on eager pages), how many questions in gold (`count`), the title in
 * gold capitals (`title`, its h2 `headingId`; `headingProps` for the FAQ page's focusable one) and
 * its line under it (`intro`), a gold rule below. Then the questions (`children`, FaqItems: the Q
 * and A stamps) and `footer` under them, centred on a phone (23 Dec 2026, the user's wish). The FAQ page, the home page, Pricing, the guides' index,
 * the print shop and the challenges page.
 */
function FaqCard({ title, headingId, intro = null, count, icon = QUESTION_CIRCLE_ICON, headingProps = {}, footer = null, className = '', children, ...rest }) {
  return (
    <section {...rest} aria-labelledby={headingId} className={`atlas-card grid min-w-0 content-start overflow-hidden text-atlas-cream ${className}`} data-faq-card=''>
      <header className='grid' data-faq-card-header=''>
        <div className='paper-aged grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-4 px-5 py-4 sm:px-8' data-faq-card-strip=''>
          <span aria-hidden='true' className='grid size-11 place-items-center rounded-full border-[3px] border-double border-atlas-gold text-atlas-gold' data-faq-card-icon=''>
            <SvgIcon icon={icon} className='size-5' />
          </span>
          <div className='grid min-w-0 gap-1'>
            <p className='text-2xs uppercase tracking-xl text-atlas-gold' data-faq-card-count=''>
              {plural(count, 'question')}
            </p>
            <h2
              id={headingId}
              {...headingProps}
              className='break-words text-2xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] focus:outline-none sm:text-[1.75rem]'
            >
              {title}
            </h2>
            {intro ? <p className='pt-0.5 text-sm font-medium'>{intro}</p> : null}
          </div>
        </div>
        <span aria-hidden='true' className='atlas-rule h-px' />
      </header>
      <div className='grid min-w-0 content-start gap-5 px-4 py-6 sm:px-8'>
        <div className='grid gap-3'>{children}</div>
        {footer ? (
          <div className='text-center sm:text-left' data-faq-card-footer=''>
            {footer}
          </div>
        ) : null}
      </div>
    </section>
  );
}

export default FaqCard;
