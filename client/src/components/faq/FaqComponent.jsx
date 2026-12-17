import React, { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
// Data
import { faqGroups, faqsArray } from '@/utils/data/faqData';
// Hooks
import useHydrated from '@/hooks/useHydrated';
// Components
import LinedKicker from '@/components/common/LinedKicker';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import FaqItem from './FaqItem';
import FaqTopics from './FaqTopics';
import FaqContactCard from './FaqContactCard';

const QUESTION_IDS = new Set(faqsArray.map((faq) => faq.id));
// Each group's id, and each question's, to the group it's in
const GROUP_OF = new Map(faqGroups.flatMap((group) => [[group.id, group.id], ...group.faqs.map((faq) => [faq.id, group.id])]));
const FIRST_GROUP = faqGroups[0].id;

// The id a #hash names
function idIn(hash) {
  const id = hash.slice(1);
  try {
    return decodeURIComponent(id);
  } catch {
    return id;
  }
}

const questionCount = (n) => (n === 1 ? '1 question' : `${n} questions`);

/**
 * The FAQ's questions (17 Dec 2026, the user's design), three quarters of the hero's width from lg
 * as the bucket list's cards (UNDER_HERO_WIDTH): the topics on the left from lg (FaqTopics)
 * with "Still have a question?" under them (FaqContactCard), and one group's questions beside them
 * on a navy card: its count between gold lines, its title, a line about it and its questions, one
 * answer open at a time. Before lg: the topics, the questions, then the contact card.
 * The group shown is the one the address names (`/faq#faq-photos`, or a question in it,
 * `/faq#faq-gifts`), else the first. Every group is in the page, the others `hidden`, so crawlers
 * and the FAQ markup see every question (the first render, as the pre-rendered page, shows the
 * first: the address is read once hydrated). A link to a question opens it: FocusMainOnRouteChange
 * scrolls to it and focuses the page, then focus moves to the question's button; a topic chosen on
 * the page moves focus to its group's heading.
 */
function FaqComponent() {
  const [openId, setOpenId] = useState(null);
  const { hash, key } = useLocation();
  const hydrated = useHydrated();
  const shown = (hydrated && GROUP_OF.get(idIn(hash))) || FIRST_GROUP;

  useEffect(() => {
    const id = idIn(hash);
    if (!GROUP_OF.has(id)) return undefined;
    const question = QUESTION_IDS.has(id);
    if (question) setOpenId(id);
    // A group named as the page opens stays as it is; one chosen on the page takes focus
    // ('default' is the first page's key)
    else if (key === 'default') return undefined;
    // Two frames: after the route change's own scroll and focus (FocusMainOnRouteChange)
    const target = question ? `${id}-question` : `${id}-title`;
    let frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => document.getElementById(target)?.focus({ preventScroll: true }));
    });
    return () => cancelAnimationFrame(frame);
  }, [hash, key]);

  const toggleFaq = (id) => {
    setOpenId((current) => (current === id ? null : id));
  };

  return (
    <div className={`grid gap-8 pt-4 ${UNDER_HERO_WIDTH} lg:grid-cols-[19rem_minmax(0,1fr)] lg:grid-rows-[auto_1fr] lg:gap-x-10 lg:pt-10 2xl:grid-cols-[22rem_minmax(0,1fr)]`}>
      <FaqTopics groups={faqGroups} current={shown} className='lg:col-start-1 lg:row-start-1' />

      <div className='grid min-w-0 content-start lg:col-start-2 lg:row-span-2 lg:row-start-1'>
        {faqGroups.map((group) => (
          <section
            key={group.id}
            id={group.id}
            hidden={group.id !== shown}
            aria-labelledby={`${group.id}-title`}
            className='faq-card grid scroll-mt-6 content-start gap-6 px-4 py-8 sm:px-10 sm:py-10'
            data-faq-group={group.id}
          >
            <header className='grid justify-items-start gap-3 px-1 sm:px-0'>
              <LinedKicker size='small' className='text-atlas-gold'>{questionCount(group.faqs.length)}</LinedKicker>
              <h2 id={`${group.id}-title`} tabIndex={-1} className='text-3xl font-bold leading-tight focus:outline-none sm:text-4xl'>
                {group.title}
              </h2>
              <p className='faq-muted max-w-prose leading-relaxed'>{group.intro}</p>
            </header>
            <div className='grid gap-3'>
              {group.faqs.map((faq) => (
                <FaqItem
                  key={faq.id}
                  id={faq.id}
                  question={faq.question}
                  answer={faq.answer}
                  links={faq.links}
                  shortcuts={faq.shortcuts}
                  isOpen={openId === faq.id}
                  onToggle={toggleFaq}
                />
              ))}
            </div>
          </section>
        ))}
      </div>

      <FaqContactCard className='lg:col-start-1 lg:row-start-2 lg:self-start lg:-rotate-[1.5deg]' />
    </div>
  );
}

export default FaqComponent;
