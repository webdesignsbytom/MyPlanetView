import React, { useState } from 'react';
// Icons
import { FaChevronDown, FaMinus, FaPlus } from 'react-icons/fa';
// Styles: the FAQ page's cards and rows, and the slim ticket's
import '@/styles/faq.css';
import '@/styles/stubTicket.css';
// Data
import { faqGroups } from '@/utils/data/faqData';
import { MAP_MARKED_ICON } from '@/utils/data/svgIcons';
// Components
import FaqItem from '@/components/faq/FaqItem';
import PaperCard from '@/components/common/PaperCard';
import SvgIcon from '@/components/common/SvgIcon';
import AppLink from '@/components/common/AppLink';
import ShortcutsTable from '@/components/shortcuts/ShortcutsTable';

// The FAQ's first group, "Your map", as the page has it
const GROUP = faqGroups[0];
const NUMBER = (i) => String(i + 1).padStart(2, '0');

/** An answer's words, then the keyboard's table and the links under them, as FaqItem's. */
function AnswerBody({ faq, linkClass = '' }) {
  return (
    <span className='grid max-w-prose gap-3 leading-relaxed'>
      <span className='block'>{faq.answer}</span>
      {faq.shortcuts ? <ShortcutsTable caption='Keyboard shortcuts on the map' /> : null}
      {faq.links?.length ? (
        <span className={`grid gap-2 sm:grid-flow-col sm:justify-start sm:gap-6 ${linkClass}`}>
          {faq.links.map((link) => (
            <AppLink key={link.to} to={link.to} label={link.label} />
          ))}
        </span>
      ) : null}
    </span>
  );
}

// 1. As it is now (components/faq/FaqComponent.jsx's group, FaqItem's rows)
function NowPanel({ prefix, openId, toggle }) {
  return (
    <div className='grid gap-3'>
      {GROUP.faqs.map((faq) => (
        <FaqItem key={faq.id} id={`${prefix}-${faq.id}`} question={faq.question} answer={faq.answer} links={faq.links} shortcuts={faq.shortcuts} isOpen={openId === faq.id} onToggle={() => toggle(faq.id)} />
      ))}
    </div>
  );
}

// 2. Slim tickets: its number on a stub, the answer under a dashed line on the ticket
function TicketsPanel({ prefix, openId, toggle }) {
  return (
    <ul className='grid gap-3'>
      {GROUP.faqs.map((faq, i) => {
        const open = openId === faq.id;
        return (
          <li key={faq.id} className={`stub-ticket stub-ticket-slim stub-ticket-link relative grid overflow-hidden ${open ? 'stub-ticket-you' : ''}`}>
            <button
              type='button'
              onClick={() => toggle(faq.id)}
              aria-expanded={open}
              aria-controls={`${prefix}-${faq.id}`}
              data-ticket-open=''
              className='grid w-full cursor-pointer grid-cols-[4rem_minmax(0,1fr)_auto] items-center rounded-[11px] text-left text-atlas-cream focus-visible:outline-offset-[-3px]'
            >
              <span aria-hidden='true' className='grid h-full place-content-center justify-items-center border-r-2 border-dashed border-atlas-gold-muted py-3 text-atlas-gold'>
                <span className='text-2xs font-bold uppercase tracking-xl'>No.</span>
                <span className='text-xl font-bold leading-none tabular-nums'>{NUMBER(i)}</span>
              </span>
              <span className='px-4 py-3.5 text-base font-semibold sm:text-lg'>{faq.question}</span>
              <FaChevronDown aria-hidden='true' className={`mr-4 text-atlas-gold transition-transform ${open ? 'rotate-180' : ''}`} />
            </button>
            {open ? (
              <span id={`${prefix}-${faq.id}`} className='grid border-t border-dashed border-atlas-gold-muted px-5 py-4 pl-[5rem] text-atlas-cream'>
                <AnswerBody faq={faq} />
              </span>
            ) : null}
            <span aria-hidden='true' className='stub-ticket-notch absolute top-[-0.625rem] left-[calc(4rem-1px-0.625rem)] z-[2] size-5 rounded-full' />
            <span aria-hidden='true' className='stub-ticket-notch absolute bottom-[-0.625rem] left-[calc(4rem-1px-0.625rem)] z-[2] size-5 rounded-full' />
          </li>
        );
      })}
    </ul>
  );
}

// 3. A numbered list, no boxes
function NumberedPanel({ prefix, openId, toggle }) {
  return (
    <ol className='grid divide-y divide-dashed divide-atlas-gold-muted/70 border-y border-dashed border-atlas-gold-muted/70'>
      {GROUP.faqs.map((faq, i) => {
        const open = openId === faq.id;
        return (
          <li key={faq.id} className='grid'>
            <button
              type='button'
              onClick={() => toggle(faq.id)}
              aria-expanded={open}
              aria-controls={`${prefix}-${faq.id}`}
              className='grid w-full cursor-pointer grid-cols-[3.5rem_minmax(0,1fr)_auto] items-center gap-3 py-4 text-left transition hover:text-atlas-gold-bright'
            >
              <span aria-hidden='true' className='font-atlas text-3xl font-bold text-atlas-gold tabular-nums'>
                {NUMBER(i)}
              </span>
              <span className='text-lg font-semibold text-atlas-cream'>{faq.question}</span>
              <span aria-hidden='true' className='grid size-8 place-items-center rounded-full border border-atlas-gold text-xs text-atlas-gold'>
                {open ? <FaMinus /> : <FaPlus />}
              </span>
            </button>
            {open ? (
              <span id={`${prefix}-${faq.id}`} className='grid pb-5 pl-[4.25rem] text-atlas-cream/90'>
                <AnswerBody faq={faq} />
              </span>
            ) : null}
          </li>
        );
      })}
    </ol>
  );
}

// 4. The questions down the left, the open one's answer on a cream note beside them
function SplitPanel({ prefix, openId, toggle, narrow }) {
  const open = GROUP.faqs.find((faq) => faq.id === openId) ?? GROUP.faqs[0];
  const pill = (faq) => (
    <button
      type='button'
      onClick={() => toggle(faq.id, { keep: true })}
      aria-current={faq.id === open.id ? 'true' : undefined}
      aria-controls={`${prefix}-answer`}
      className='faq-topic grid w-full cursor-pointer grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-4 py-2.5 text-left font-semibold'
    >
      <span>{faq.question}</span>
      <span aria-hidden='true'>›</span>
    </button>
  );
  const note = (
    <div id={`${prefix}-answer`} className='faq-note grid content-start gap-3 p-5' aria-live='polite'>
      <h4 className='text-lg font-bold'>{open.question}</h4>
      <AnswerBody faq={open} />
    </div>
  );
  if (narrow) {
    return (
      <ul className='grid gap-2'>
        {GROUP.faqs.map((faq) => (
          <li key={faq.id} className='grid gap-2'>
            {pill(faq)}
            {faq.id === open.id ? note : null}
          </li>
        ))}
      </ul>
    );
  }
  return (
    <div className='grid grid-cols-[minmax(0,17rem)_minmax(0,1fr)] gap-5'>
      <ul className='grid content-start gap-2'>
        {GROUP.faqs.map((faq) => (
          <li key={faq.id} className='grid'>
            {pill(faq)}
          </li>
        ))}
      </ul>
      {note}
    </div>
  );
}

// 5. Navy rows with a rail: no cream, the open one with a burgundy rail and its answer on the navy
function RailPanel({ prefix, openId, toggle }) {
  return (
    <ul className='grid gap-2.5'>
      {GROUP.faqs.map((faq) => {
        const open = openId === faq.id;
        return (
          <li
            key={faq.id}
            className={`grid overflow-hidden rounded-xl border bg-atlas-raised/60 ${open ? 'border-atlas-gold border-l-[6px] border-l-(--atlas-red-top)' : 'border-atlas-gold-muted/70'}`}
          >
            <button
              type='button'
              onClick={() => toggle(faq.id)}
              aria-expanded={open}
              aria-controls={`${prefix}-${faq.id}`}
              className='grid w-full cursor-pointer grid-cols-[minmax(0,1fr)_auto] items-center gap-4 px-5 py-3.5 text-left text-lg font-semibold text-atlas-cream transition hover:bg-atlas-gold/10'
            >
              <span>{faq.question}</span>
              <FaChevronDown aria-hidden='true' className={`text-atlas-gold transition-transform ${open ? 'rotate-180' : ''}`} />
            </button>
            {open ? (
              <span id={`${prefix}-${faq.id}`} className='grid gap-4 px-5 pb-5 text-atlas-cream/90'>
                <span className='atlas-rule block h-px' />
                <AnswerBody faq={faq} />
              </span>
            ) : null}
          </li>
        );
      })}
    </ul>
  );
}

// 6. Index cards: cream, a burgundy line along the top, the answer on ruled lines
function IndexPanel({ prefix, openId, toggle }) {
  return (
    <ul className='grid gap-4'>
      {GROUP.faqs.map((faq, i) => {
        const open = openId === faq.id;
        return (
          <li key={faq.id} className={`faq-question grid overflow-hidden ${i % 2 ? 'rotate-[0.4deg]' : '-rotate-[0.4deg]'}`}>
            {/* The card's burgundy line along its top (faq.css draws the row's own edge) */}
            <span aria-hidden='true' className='block h-1 bg-(--atlas-red-top)' />
            <button
              type='button'
              onClick={() => toggle(faq.id)}
              aria-expanded={open}
              aria-controls={`${prefix}-${faq.id}`}
              className='grid w-full cursor-pointer grid-cols-[auto_minmax(0,1fr)_auto] items-baseline gap-3 px-5 py-3.5 text-left'
            >
              <span aria-hidden='true' className='text-sm font-bold text-(--atlas-red-top) tabular-nums'>
                {NUMBER(i)}
              </span>
              <span className='text-lg font-semibold'>{faq.question}</span>
              <FaChevronDown aria-hidden='true' className={`self-center transition-transform ${open ? 'rotate-180' : ''}`} />
            </button>
            {open ? (
              <span
                id={`${prefix}-${faq.id}`}
                className='grid bg-[repeating-linear-gradient(transparent,transparent_1.6rem,color-mix(in_srgb,var(--atlas-info)_35%,transparent)_1.6rem,color-mix(in_srgb,var(--atlas-info)_35%,transparent)_calc(1.6rem_+_1px))] px-5 pt-1 pb-5 pl-[3.4rem] leading-[1.6rem]'
              >
                <AnswerBody faq={faq} />
              </span>
            ) : null}
          </li>
        );
      })}
    </ul>
  );
}

// 7. The cream rows as now, with a gold "Q" stamp, and a burgundy "A" by the answer
function StampsPanel({ prefix, openId, toggle }) {
  const stamp = (letter, ink, tilt) => (
    <span aria-hidden='true' className={`grid size-10 place-items-center rounded-full border-4 border-double font-atlas text-lg font-bold ${ink} ${tilt}`}>
      {letter}
    </span>
  );
  return (
    <ul className='grid gap-3'>
      {GROUP.faqs.map((faq, i) => {
        const open = openId === faq.id;
        return (
          <li key={faq.id} className='faq-question grid overflow-hidden'>
            <button
              type='button'
              onClick={() => toggle(faq.id)}
              aria-expanded={open}
              aria-controls={`${prefix}-${faq.id}`}
              className='grid w-full cursor-pointer grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-4 px-4 py-3 text-left text-lg font-semibold'
            >
              {stamp('Q', 'border-(--atlas-gold-muted) text-(--atlas-gold-muted)', i % 2 ? 'rotate-6' : '-rotate-6')}
              <span>{faq.question}</span>
              <span aria-hidden='true' className={`faq-chevron grid size-8 place-items-center rounded-full transition-transform ${open ? 'rotate-180' : ''}`}>
                <FaChevronDown className='text-xs' />
              </span>
            </button>
            {open ? (
              <span id={`${prefix}-${faq.id}`} className='faq-answer grid grid-cols-[auto_minmax(0,1fr)] gap-4 border-t border-dashed border-atlas-gold-muted px-4 py-4'>
                {stamp('A', 'border-(--atlas-red-top) text-(--atlas-red-top)', '-rotate-6')}
                <AnswerBody faq={faq} />
              </span>
            ) : null}
          </li>
        );
      })}
    </ul>
  );
}

const DESIGNS = { now: NowPanel, tickets: TicketsPanel, numbered: NumberedPanel, split: SplitPanel, rail: RailPanel, index: IndexPanel, stamps: StampsPanel };

/**
 * Dev only (the design lab): the FAQ page's first group of questions drawn one way (`design`, an id
 * of utils/designLab/faqPanelOptions.js FAQ_PANEL_DESIGNS), the first question open to start with;
 * one open at a time, as on the page. `narrow` draws it as on a phone. Its card is the site's
 * (22 Dec 2026, the user's wish: "the general container the questions and headers are in doesnt
 * really match the page. match the page styles"): a PaperCard headed as the account page's cards
 * (AccountCard), on the lighter strip: the topic's icon in a double gold ring, "5 questions" in
 * gold, the title in gold capitals and the group's line under it, a gold rule below.
 */
function FaqPanelSample({ design, narrow = false }) {
  const [openId, setOpenId] = useState(GROUP.faqs[0].id);
  // A press closes the one open; the side-by-side design always keeps one open
  const toggle = (id, { keep = false } = {}) => setOpenId((was) => (was === id && !keep ? null : id));
  const Design = DESIGNS[design];
  const prefix = `lab-faq-${design}`;
  return (
    <PaperCard
      titleId={`${prefix}-title`}
      aria-labelledby={`${prefix}-title`}
      className={`w-full ${narrow ? 'max-w-[21rem]' : 'max-w-[52rem]'}`}
      bodyClassName='gap-5'
      data-lab-faq-panel={design}
      header={
        <header className='grid'>
          <div className='paper-aged grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-4 px-6 py-4 sm:px-8'>
            <span aria-hidden='true' className='grid size-11 place-items-center rounded-full border-[3px] border-double border-atlas-gold text-lg text-atlas-gold'>
              <SvgIcon icon={MAP_MARKED_ICON} className='size-5' />
            </span>
            <div className='grid min-w-0 gap-1'>
              <p className='text-2xs uppercase tracking-xl text-atlas-gold'>{GROUP.faqs.length} questions</p>
              <h3
                id={`${prefix}-title`}
                className='break-words text-2xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] sm:text-[1.75rem]'
              >
                {GROUP.title}
              </h3>
              <p className='pt-0.5 text-sm font-medium'>{GROUP.intro}</p>
            </div>
          </div>
          <span aria-hidden='true' className='atlas-rule h-px' />
        </header>
      }
    >
      <Design prefix={prefix} openId={openId} toggle={toggle} narrow={narrow} />
    </PaperCard>
  );
}

export default FaqPanelSample;
