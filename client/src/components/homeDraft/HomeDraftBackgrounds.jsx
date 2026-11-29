import React, { useId } from 'react';
import usePrefersReducedMotion from '@/hooks/usePrefersReducedMotion';
import { BACKGROUND_CHOICES } from '@/utils/homeDraft/backgroundChoices';
// The picker's look, under the home page's (styles/home.css)
import '@/styles/homeDraft.css';

/**
 * Under the hero of the home page's dev copy (/dev/home), out of its way (27 Nov 2026, the user's
 * wish: "under the hero add some buttons so i can swap between all these images and not have the
 * buttons in the way on the hero"): a numbered thumbnail per background picture to try, the one in use pressed. Choosing
 * one shows it and scrolls back up to the hero; ← and → change it from anywhere on the page
 * (useHeroBackground). `value` is the id in use, `onChoose(id)` changes it.
 */
export default function HomeDraftBackgrounds({ value, onChoose }) {
  const headingId = useId();
  const reduced = usePrefersReducedMotion();
  const at = Math.max(
    0,
    BACKGROUND_CHOICES.findIndex((choice) => choice.id === value),
  );

  const choose = (id) => {
    onChoose(id);
    window.scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' });
  };

  return (
    <section aria-labelledby={headingId} className='backgrounds' data-background-picker=''>
      <h2 id={headingId}>Background picture</h2>
      <p className='backgrounds-note'>
        A draft tool: choose a picture to see it behind the hero. The <kbd>←</kbd> and <kbd>→</kbd> keys change it from anywhere on the page.
      </p>
      <p className='backgrounds-current' aria-live='polite' data-background-current=''>
        {at + 1} of {BACKGROUND_CHOICES.length}: {BACKGROUND_CHOICES[at].name}
      </p>
      <ul className='backgrounds-list'>
        {BACKGROUND_CHOICES.map((choice, i) => (
          <li key={choice.id}>
            <button type='button' aria-pressed={choice.id === value} onClick={() => choose(choice.id)} data-background-choice={choice.id}>
              <img src={choice.thumb} alt='' width='320' height='178' loading='lazy' decoding='async' />
              <span>
                {i + 1}. {choice.name}
              </span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
