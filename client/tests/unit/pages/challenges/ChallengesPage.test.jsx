import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, waitFor } from '@testing-library/react';
import ChallengesPage from '@/pages/challenges/ChallengesPage';
import { CHALLENGES_PAGE_URL } from '@/utils/constants/routes';
import { CHALLENGES_PAGE } from '@/utils/challenges/challengeWords';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

// The cards load and save through the challenges API: the page decides their order and the lock
vi.mock('@/components/challenges/ChallengeListCard', () => ({
  default: ({ onStart }) => (
    <section data-card='list'>
      <button type='button' onClick={onStart}>
        Start a challenge
      </button>
    </section>
  ),
}));
vi.mock('@/components/challenges/ChallengeCreateCard', () => ({
  default: ({ locked }) => (
    <section data-card='create' data-locked={String(locked)}>
      <h2>Start a challenge</h2>
      {locked ? null : <input aria-label='Title' />}
    </section>
  ),
}));

describe('ChallengesPage', () => {
  it('has one main, labelled by its h1', () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn() });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('challenges-page-heading');
    expect(headings()).toEqual(['Challenges']);
  });

  it('lists your challenges, then starting one', () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn() });
    const cards = [...document.querySelectorAll('main [data-card]')].map((el) => el.getAttribute('data-card'));
    expect(cards).toEqual(['list', 'create']);
    expect(document.querySelector('[data-card="create"]').getAttribute('data-locked')).toBe('false');
  });

  // 19 Dec 2026, the user's wish: "a header like about"
  it('opens with About’s top: its words, four prints (20 Dec 2026) and the postmarks, and says what a challenge counts', () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn() });
    const { main } = onlyMain();
    expect(main.getAttribute('aria-describedby')).toBe('challenges-page-intro');
    const hero = main.querySelector('[data-challenges-hero]');
    expect(hero.textContent).toContain(CHALLENGES_PAGE.tagline);
    expect(document.getElementById('challenges-page-intro').textContent).toBe(CHALLENGES_PAGE.intro);
    expect(hero.querySelectorAll('[data-challenges-print] img')).toHaveLength(4);
    expect(hero.querySelector('[data-challenges-postmark="race"]').textContent).toContain('RACE YOUR');
    // 20 Dec 2026, the user's wishes: on phones the site's name in the middle, tilted, and a green one
    // on the top left; on large screens that one on the second print's top left corner and a brown one
    // small under the third; neither in between
    const stamp = (name) => hero.querySelector(`[data-challenges-postmark="${name}"]`);
    const classes = (name) => stamp(name).getAttribute('class').split(' ');
    expect(classes('name')).toEqual(expect.arrayContaining(['left-[41%]', 'top-[36%]', '-rotate-12', 'sm:bottom-0', 'sm:left-0', 'sm:top-auto', 'sm:-rotate-6']));
    expect(stamp('go').textContent).toContain('READY, SET');
    expect(classes('go')).toEqual(expect.arrayContaining(['block', 'left-0', 'w-[24%]', '-rotate-[7deg]', 'sm:hidden', 'lg:block', 'lg:left-[27%]', 'lg:w-[13.5%]']));
    // With wavy lines on every screen, running off to its right
    expect(stamp('go').getAttribute('viewBox')).toBe('0 0 300 200');
    expect(stamp('world').textContent).toContain('AROUND THE');
    // Each tilted a little, none straight and level (the same day, the user's wish)
    expect(classes('race')).toContain('rotate-[8deg]');
    for (const name of ['name', 'race', 'go', 'world']) expect(classes(name).some((one) => /rotate-(?!0)/.test(one)), name).toBe(true);
    // The ship one on phones on the bottom left print's foot, on large screens under the third
    // (20 Dec 2026, the user's wish: blue and a fifth bigger, round the same middle)
    expect(classes('world')).toEqual(
      expect.arrayContaining(['postmark-blue', 'block', 'left-[19.4%]', 'top-[67.3%]', 'w-[19.2%]', 'sm:hidden', 'lg:block', 'lg:left-[57.4%]', 'lg:top-[60.2%]', 'lg:w-[7.2%]', 'lg:-rotate-[5deg]']),
    );
    expect(main.textContent).not.toContain('theme photos');
    // The rest three quarters of its width from lg
    expect(main.querySelector('[data-challenges-content]').className).toContain('lg:w-3/4');
  });

  // 19 Dec 2026, the user's wish: "vs mode needs a bg vs mode stamp like our company stamp on the
  // contact page. and a proper button to open it"
  // …then (the same day) "the badge inside the container", a dashed line down the card to its
  // left and one under "Vs mode" running across to it
  it('ends with Vs mode: its stamp inside it, the ticket’s dashed lines, and a proper button to open it', () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn() });
    const card = document.querySelector('main [data-vs-card]');
    // Then two photos (21 Dec 2026), then "How challenges work" (docs/JOBS.md job 23)
    const content = document.querySelector('main [data-challenges-content]');
    expect(content.lastElementChild.matches('[data-challenge-questions]')).toBe(true);
    expect(content.lastElementChild.previousElementSibling.matches('[data-challenges-band-prints]')).toBe(true);
    expect(content.lastElementChild.previousElementSibling.previousElementSibling).toBe(card);
    expect(card.getAttribute('aria-labelledby')).toBe('challenges-vs-heading');
    const stamp = card.querySelector('[data-vs-stamp]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.getAttribute('class')).not.toMatch(/absolute|-z-10|opacity/);
    // The line under the title is the words' part's, right after the title's, so it runs from the
    // card's edge to the stamp's part, whose left edge is the line down the card
    const across = card.querySelector('[data-vs-line="across"]');
    expect(across.previousElementSibling.querySelector('h2#challenges-vs-heading')).not.toBeNull();
    expect(across.className).toContain('border-dashed');
    const down = card.querySelector('[data-vs-line="down"]');
    expect(down.contains(stamp)).toBe(true);
    expect(down.className).toContain('sm:border-l-2');
    expect(across.parentElement.nextElementSibling).toBe(down);
    const open = card.querySelector('a[href="/travel-showdown"]');
    expect(open.textContent).toBe('Open Vs mode');
    expect(open.className).toContain('btn-atlas');
  });

  // 21 Dec 2026, the user's wish: "two images just like the about page hero, with the stamps. above
  // the questions on the challenges page"
  it('has two prints with About’s four postmarks above the questions, hidden from screen readers and fetched late', () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn() });
    const band = document.querySelector('main [data-challenges-band-prints]');
    expect(band.nextElementSibling.matches('[data-challenge-questions]')).toBe(true);
    expect(band.getAttribute('aria-hidden')).toBe('true');
    // About's two-print box, in the middle of the column
    expect(band.className).toContain('aspect-[4/3]');
    expect(band.className).toContain('sm:aspect-[5/2]');
    expect(band.className).toContain('justify-self-center');
    const prints = band.querySelectorAll('[data-challenges-band-print] img');
    expect(prints).toHaveLength(2);
    for (const img of prints) expect(img.getAttribute('loading')).toBe('lazy');
    // Runners in the Brussels marathon, then a snowboarder on a mountain top: the page's own (21 Dec 2026)
    const keys = [...band.querySelectorAll('[data-challenges-band-print]')].map((print) => print.getAttribute('data-challenges-band-print'));
    expect(keys).toEqual(['brussels-marathon', 'mountain-snowboarder']);
    expect(prints[1].getAttribute('src')).toContain('mountain-snowboarder');
    // The postmarks where About's are, each its own words, ink and drawing
    const about = { name: 'bottom-[17%]', game: 'top-[14%]', first: '-translate-x-2/3', finish: '-translate-x-1/3' };
    const words = { name: 'MY PLANET', game: 'GAME', first: 'FIRST', finish: 'FINISH' };
    const inks = { name: 'postmark-brown', game: 'postmark-red', first: 'postmark-green', finish: 'postmark-blue' };
    for (const name of Object.keys(about)) {
      const stamp = band.querySelector(`[data-challenges-band-postmark="${name}"]`);
      expect(stamp.getAttribute('class').split(' '), name).toEqual(expect.arrayContaining([about[name], inks[name]]));
      expect(stamp.textContent, name).toContain(words[name]);
    }
    expect(band.querySelector('[data-challenges-band-postmark="first"] [data-postmark-middle="medal"]')).not.toBeNull();
  });

  // 19 Dec 2026: the empty list's blank ticket has "Start a challenge"
  it('takes the empty list’s “Start a challenge” to the start form’s first field', () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn() });
    const scrolled = vi.fn();
    const card = document.querySelector('[data-card="create"]').parentElement;
    card.scrollIntoView = scrolled;
    document.querySelector('[data-card="list"] button').click();
    expect(scrolled).toHaveBeenCalledTimes(1);
    expect(document.activeElement).toBe(document.querySelector('[data-card="create"] input'));
  });

  it('takes it to the start form’s heading while the email address isn’t verified', () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn({ emailVerified: false }) });
    document.querySelector('[data-card="list"] button').click();
    const heading = document.querySelector('[data-card="create"] h2');
    expect(document.activeElement).toBe(heading);
    expect(heading.getAttribute('tabindex')).toBe('-1');
  });

  it('locks starting one until the email address is verified', () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn({ emailVerified: false }) });
    expect(document.querySelector('[data-card="create"]').getAttribute('data-locked')).toBe('true');
  });

  it('is never indexed', async () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn() });
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toMatch(/^noindex/));
    expect(document.title).toMatch(/Challenges/);
  });

  // 20 Dec 2026, the user's wish: "the challenges page will need a faq on how they works and how to use them"
  it('ends with how challenges work: the FAQ’s card, every question closed, each opening one at a time', async () => {
    renderPage(<ChallengesPage />, { path: CHALLENGES_PAGE_URL, auth: signedIn() });
    const card = document.querySelector('main [data-challenge-questions]');
    expect(card.classList.contains('atlas-card')).toBe(true);
    expect(card.hasAttribute('data-faq-card')).toBe(true);
    expect(card.querySelector('h2').textContent).toBe('How challenges work');
    const rows = card.querySelectorAll('[data-challenge-question]');
    expect(rows.length).toBeGreaterThanOrEqual(10);
    // Every answer is in the page, closed
    expect(card.textContent).toContain('Almost anything');
    const buttons = [...card.querySelectorAll('button[aria-expanded]')];
    expect(buttons.every((b) => b.getAttribute('aria-expanded') === 'false')).toBe(true);
    fireEvent.click(buttons[0]);
    fireEvent.click(buttons[1]);
    expect(buttons.filter((b) => b.getAttribute('aria-expanded') === 'true')).toEqual([buttons[1]]);
  });
});
