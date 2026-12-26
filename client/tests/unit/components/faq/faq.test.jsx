import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import FaqComponent from '@/components/faq/FaqComponent';
import FaqCard from '@/components/faq/FaqCard';
import FaqContactCard from '@/components/faq/FaqContactCard';
import FaqCta from '@/components/faq/FaqCta';
import FaqItem from '@/components/faq/FaqItem';
import FaqPageHeader from '@/components/faq/FaqPageHeader';
import FaqTopics from '@/components/faq/FaqTopics';
import { CONTACT_PAGE_URL, FAQ_PAGE_URL, MAP_PAGE_URL, PRICING_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { faqContact, faqCta, faqGroups, faqsArray } from '@/utils/data/faqData';
import { FAQ_HERO_KEYS } from '@/utils/faq/faqPictures';
import { renderPage, signedIn } from '../../pages/renderPage';

const questions = (container = document) => [...container.querySelectorAll('button[aria-controls]')];
const shownGroups = (container) => [...container.querySelectorAll('section[data-faq-group]')].filter((s) => !s.hidden).map((s) => s.id);
const showItem = (props) =>
  render(
    <MemoryRouter>
      <FaqItem id='faq-who' question='Who sees my map?' answer='Only you.' isOpen={false} onToggle={() => {}} {...props} />
    </MemoryRouter>,
  );

// 22 Dec 2026, the user's pick from the design lab's FAQ panels: "i like 7 can we use that for any
// faqs on the site", in the site's card ("match the page styles")
describe('FaqCard', () => {
  it('is the site’s card, headed on the lighter strip: its icon, how many questions, the title and its line', () => {
    const { container } = render(
      <FaqCard headingId='x-heading' title='Questions about the guides' intro='Asked often.' count={3} data-x-questions='' footer={<p data-footer=''>More</p>}>
        <p data-row=''>A row</p>
      </FaqCard>,
    );
    const card = container.querySelector('section[data-faq-card]');
    expect(card.className.split(' ')).toEqual(expect.arrayContaining(['atlas-card', 'overflow-hidden']));
    expect(card.getAttribute('aria-labelledby')).toBe('x-heading');
    expect(card.hasAttribute('data-x-questions')).toBe(true);
    const strip = card.querySelector('[data-faq-card-strip]');
    expect(strip.className).toContain('paper-aged');
    expect(strip.querySelector('[data-faq-card-icon]').getAttribute('aria-hidden')).toBe('true');
    expect(strip.querySelector('[data-faq-card-count]').textContent).toBe('3 questions');
    expect(strip.querySelector('h2#x-heading').textContent).toBe('Questions about the guides');
    expect(strip.querySelector('h2').className).toContain('uppercase');
    expect(strip.textContent).toContain('Asked often.');
    expect(card.querySelector('[data-faq-card-header] .atlas-rule')).not.toBeNull();
    expect(card.querySelector('[data-row]')).not.toBeNull();
    expect(card.querySelector('[data-footer]')).not.toBeNull();
  });

  it('says one question as one', () => {
    const { container } = render(
      <FaqCard headingId='y' title='One' count={1}>
        <p />
      </FaqCard>,
    );
    expect(container.querySelector('[data-faq-card-count]').textContent).toBe('1 question');
  });

  // 23 Dec 2026, the user's wish: the "More questions?" line under the questions centred on a phone
  it('centres its footer on a phone and sets it left from sm, with no wrapper when it has none', () => {
    const { container, rerender } = render(
      <FaqCard headingId='z' title='Z' count={1} footer={<p data-footer=''>More</p>}>
        <p />
      </FaqCard>,
    );
    const footer = container.querySelector('[data-faq-card-footer]');
    expect(footer.querySelector('[data-footer]')).not.toBeNull();
    expect(footer.className.split(' ')).toEqual(expect.arrayContaining(['text-center', 'sm:text-left']));
    rerender(
      <FaqCard headingId='z' title='Z' count={1}>
        <p />
      </FaqCard>,
    );
    expect(container.querySelector('[data-faq-card-footer]')).toBeNull();
  });
});

describe('FaqItem’s stamps', () => {
  it('has a tilted Q before the question and an A by the answer, both hidden, the button saying the question alone', () => {
    const { container, rerender } = render(<FaqItem id='faq-x' question='Who sees my map?' answer='Only you.' isOpen={false} onToggle={vi.fn()} />);
    const button = container.querySelector('#faq-x-question');
    expect(button.textContent).toBe('Who sees my map?');
    const q = button.querySelector('[data-faq-stamp="q"]');
    expect(q.getAttribute('aria-hidden')).toBe('true');
    expect(q.className.split(' ')).toEqual(expect.arrayContaining(['faq-stamp', 'faq-stamp-q', '-rotate-6']));
    const a = container.querySelector('#faq-x-answer [data-faq-stamp="a"]');
    expect(a.getAttribute('aria-hidden')).toBe('true');
    expect(a.className).toContain('faq-stamp-a');
    // Down the list each Q leans the other way
    rerender(<FaqItem id='faq-x' index={1} question='Who sees my map?' answer='Only you.' isOpen={false} onToggle={vi.fn()} />);
    expect(container.querySelector('[data-faq-stamp="q"]').className).toContain('rotate-6');
    expect(container.querySelector('[data-faq-stamp="q"]').className).not.toContain('-rotate-6');
  });
});

describe('FaqItem', () => {
  it('is a button in a heading that controls its answer region, named by its id', () => {
    const onToggle = vi.fn();
    const { container } = showItem({ onToggle });
    const card = container.querySelector('article');
    expect(card.id).toBe('faq-who');
    expect(card.className).toContain('faq-question');
    expect(card.getAttribute('data-open')).toBe('false');
    const button = container.querySelector('h3 > button');
    expect(button.id).toBe('faq-who-question');
    expect(button.getAttribute('aria-expanded')).toBe('false');
    expect(button.getAttribute('aria-controls')).toBe('faq-who-answer');
    expect(button.textContent).toBe('Who sees my map?');
    // The arrow in its ring, pointing down while closed, hidden from screen readers
    const chevron = button.querySelector('.faq-chevron');
    expect(chevron.getAttribute('aria-hidden')).toBe('true');
    expect(chevron.className).not.toContain('rotate-180');
    expect(chevron.querySelector('svg')).toBeTruthy();
    const region = container.querySelector('#faq-who-answer');
    expect(region.getAttribute('role')).toBe('region');
    expect(region.getAttribute('aria-labelledby')).toBe('faq-who-question');
    // A closed answer stays in the page, for crawlers and the structured data
    expect(region.querySelector('[data-faq-answer]').textContent).toBe('Only you.');
    expect(region.className).toContain('max-h-0');
    // ...but out of reach while shut: no Tab onto its links unseen (audit 4, X1, 26 Dec 2026)
    expect(region.hasAttribute('inert')).toBe(true);
    fireEvent.click(button);
    expect(onToggle).toHaveBeenCalledWith('faq-who');
  });

  it('shows the open state, its arrow turned up', () => {
    const { container } = showItem({ isOpen: true });
    expect(container.querySelector('button').getAttribute('aria-expanded')).toBe('true');
    expect(container.querySelector('article').getAttribute('data-open')).toBe('true');
    expect(container.querySelector('.faq-chevron').className).toContain('rotate-180');
    expect(container.querySelector('#faq-who-answer').className).not.toContain('max-h-0');
    expect(container.querySelector('#faq-who-answer').hasAttribute('inert')).toBe(false);
  });

  it('puts its links under the answer, outside the answer’s words', () => {
    const { container } = showItem({ links: [{ to: PRICING_PAGE_URL, label: 'Compare the plans' }] });
    const answer = container.querySelector('[data-faq-answer]');
    expect(answer.textContent).toBe('Only you.');
    expect(answer.querySelector('a')).toBeNull();
    const link = container.querySelector('[data-faq-links] a');
    expect(link.getAttribute('href')).toBe(PRICING_PAGE_URL);
    expect(link.textContent).toBe('Compare the plans');
  });

  it('has no list of links when it has none', () => {
    const { container } = showItem();
    expect(container.querySelector('[data-faq-links]')).toBeNull();
    expect(container.querySelector('[data-shortcuts-table]')).toBeNull();
  });

  // 13 Dec 2026, the user's wish: the map's keyboard shortcuts as a table on a page
  it('puts the keyboard shortcuts’ table under the answer, outside its words, with room for it open', () => {
    const { container } = showItem({ shortcuts: true, isOpen: true });
    expect(container.querySelector('[data-faq-answer]').textContent).toBe('Only you.');
    const table = container.querySelector('#faq-who-answer table[data-shortcuts-table]');
    expect(table.querySelector('caption').textContent).toBe('Keyboard shortcuts on the map');
    expect(table.querySelector('[data-shortcut="photos"] kbd').textContent).toBe('G');
    expect(container.querySelector('#faq-who-answer').className).toContain('max-h-[90rem]');
  });
});

// 17 Dec 2026, the user's design: "Browse topics" beside one group's questions
describe('FaqTopics', () => {
  it('is a navigation named by its heading, a link to each group with its icon, the one showing marked', () => {
    const { container } = render(
      <MemoryRouter>
        <FaqTopics groups={faqGroups} current='faq-photos' />
      </MemoryRouter>,
    );
    const nav = container.querySelector('nav[data-faq-topics]');
    expect(nav.getAttribute('aria-labelledby')).toBe('faq-topics-title');
    expect(nav.querySelector('h2#faq-topics-title').textContent).toBe('Browse topics');
    expect(nav.className).toContain('faq-card');
    const links = [...nav.querySelectorAll('a')];
    expect(links.map((link) => link.textContent)).toEqual(faqGroups.map((group) => group.title));
    expect(links.map((link) => link.getAttribute('href'))).toEqual(faqGroups.map((group) => `/#${group.id}`));
    expect(links.filter((link) => link.getAttribute('aria-current') === 'true').map((link) => link.textContent)).toEqual(['Photos']);
    for (const link of links) {
      expect(link.className).toContain('faq-topic');
      // An icon in its ring and an arrow, both decorative
      expect(link.querySelector('.faq-topic-icon svg')).toBeTruthy();
      expect([...link.querySelectorAll('svg')].every((svg) => svg.getAttribute('aria-hidden') === 'true')).toBe(true);
    }
  });
});

describe('FaqComponent', () => {
  const show = (at = FAQ_PAGE_URL) => renderPage(<FaqComponent />, { path: FAQ_PAGE_URL, at });

  it('has every group and question in the page, the first group showing and the others hidden', () => {
    const { container } = show();
    const buttons = questions(container);
    expect(buttons.length).toBe(faqsArray.length);
    expect(buttons[0].textContent).toBe(faqsArray[0].question);
    expect(buttons.every((button) => button.getAttribute('aria-expanded') === 'false')).toBe(true);
    for (const group of faqGroups) {
      const section = container.querySelector(`section[data-faq-group="${group.id}"]`);
      expect(section.id).toBe(group.id);
      expect(section.getAttribute('aria-labelledby')).toBe(`${group.id}-title`);
      // The site's card (22 Dec 2026, the user's wish), its title on the lighter strip
      expect(section.className).toContain('atlas-card');
      expect(section.hasAttribute('data-faq-card')).toBe(true);
      const heading = section.querySelector('h2');
      expect(heading.textContent).toBe(group.title);
      expect(heading.getAttribute('tabindex')).toBe('-1');
      expect(section.textContent).toContain(group.intro);
      expect(section.querySelector('[data-faq-card-count]').textContent).toBe(`${group.faqs.length} question${group.faqs.length === 1 ? '' : 's'}`);
      expect([...section.querySelectorAll('article')].map((card) => card.id)).toEqual(group.faqs.map((faq) => faq.id));
    }
    expect(shownGroups(container)).toEqual([faqGroups[0].id]);
    expect(container.querySelector('nav[data-faq-topics] a[aria-current="true"]').textContent).toBe(faqGroups[0].title);
  });

  it('has the topics, then the questions, then “Still have a question?”', () => {
    const { container } = show();
    const order = [...container.querySelectorAll('[data-faq-topics], [data-faq-group], [data-faq-contact]')].map((el) =>
      el.hasAttribute('data-faq-topics') ? 'topics' : el.hasAttribute('data-faq-contact') ? 'contact' : 'group',
    );
    expect(order[0]).toBe('topics');
    expect(order.at(-1)).toBe('contact');
    expect(order.filter((name) => name === 'group')).toHaveLength(faqGroups.length);
  });

  it('shows the group a topic names, and opens nothing', async () => {
    const { container } = show();
    const photos = [...container.querySelectorAll('nav[data-faq-topics] a')].find((link) => link.textContent === 'Photos');
    expect(photos.getAttribute('href')).toBe(`${FAQ_PAGE_URL}#faq-photos`);
    fireEvent.click(photos);
    await vi.waitFor(() => expect(shownGroups(container)).toEqual(['faq-photos']));
    expect(photos.getAttribute('aria-current')).toBe('true');
    expect(questions(container).every((button) => button.getAttribute('aria-expanded') === 'false')).toBe(true);
    // Chosen on the page, focus goes to its heading
    await vi.waitFor(() => expect(document.activeElement).toBe(container.querySelector('#faq-photos-title')));
  });

  it('opens one answer at a time, and closes it again', () => {
    const { container } = show();
    const buttons = questions(container);
    fireEvent.click(buttons[0]);
    expect(buttons[0].getAttribute('aria-expanded')).toBe('true');
    fireEvent.click(buttons[1]);
    expect(buttons[0].getAttribute('aria-expanded')).toBe('false');
    expect(buttons[1].getAttribute('aria-expanded')).toBe('true');
    fireEvent.click(buttons[1]);
    expect(buttons[1].getAttribute('aria-expanded')).toBe('false');
  });

  it('shows the group of the question a link names, opens it, and moves focus to it', async () => {
    const { container } = show(`${FAQ_PAGE_URL}#faq-landmarks`);
    expect(shownGroups(container)).toEqual(['faq-photos']);
    const button = container.querySelector('#faq-landmarks-question');
    expect(button.getAttribute('aria-expanded')).toBe('true');
    await vi.waitFor(() => expect(document.activeElement).toBe(button));
    expect(questions(container).filter((b) => b.getAttribute('aria-expanded') === 'true')).toEqual([button]);
  });

  it('opened at a group, shows it without moving focus; at nothing it knows, the first group', () => {
    const { container, unmount } = show(`${FAQ_PAGE_URL}#faq-plans`);
    expect(shownGroups(container)).toEqual(['faq-plans']);
    expect(questions(container).every((button) => button.getAttribute('aria-expanded') === 'false')).toBe(true);
    unmount();
    for (const at of [`${FAQ_PAGE_URL}#nothing`, `${FAQ_PAGE_URL}#%E0%A4%A`]) {
      const shown = show(at);
      expect(shownGroups(shown.container)).toEqual([faqGroups[0].id]);
      expect(questions(shown.container).every((button) => button.getAttribute('aria-expanded') === 'false')).toBe(true);
      shown.unmount();
    }
  });
});

describe('FaqContactCard', () => {
  it('asks “Still have a question?” and links to the contact page', () => {
    const { container } = renderPage(<FaqContactCard />, { path: FAQ_PAGE_URL });
    const card = container.querySelector('section[data-faq-contact]');
    expect(card.getAttribute('aria-labelledby')).toBe('faq-contact-title');
    expect(card.querySelector('h2#faq-contact-title').textContent).toBe(faqContact.title);
    expect(card.textContent).toContain(faqContact.text);
    const links = [...card.querySelectorAll('a')];
    expect(links.map((a) => [a.textContent, a.getAttribute('href')])).toEqual([[faqContact.link, CONTACT_PAGE_URL]]);
    expect(links[0].className).toContain('btn-poster');
    // Its compass rose is decoration
    expect(card.querySelector('svg[viewBox="-50 -50 100 100"]').getAttribute('aria-hidden')).toBe('true');
  });
});

describe('FaqCta', () => {
  // Since 20 Dec 2026 (the user's wish) the ticket every banner back to the map is, a compass on an
  // old map on its right (a sunset and a drawn compass rose before)
  it('signed out: start a map or compare the plans, on the ticket with a photo of a map', () => {
    const { container } = renderPage(<FaqCta />, { path: FAQ_PAGE_URL });
    expect(container.querySelector('h2#faq-cta-heading').textContent).toBe(faqCta.title);
    const links = [...container.querySelectorAll('[data-call-to-action] a')].map((a) => [a.textContent, a.getAttribute('href')]);
    expect(links).toEqual([
      ['Start your free map', SIGN_UP_PAGE_URL],
      ['Compare plans', PRICING_PAGE_URL],
    ]);
    expect(container.querySelector('[data-call-to-action]').classList.contains('stub-ticket')).toBe(true);
    const photo = container.querySelector('[data-call-to-action-photo]');
    expect(photo.closest('[aria-hidden="true"]')).not.toBeNull();
    expect(photo.querySelector('img').getAttribute('src')).toContain('world-map-1600');
    expect(container.querySelector('[data-call-to-action] svg[viewBox="-50 -50 100 100"]')).toBeNull();
    // “Still have a question?” is beside the questions now
    expect(container.textContent).not.toContain('Still have a question?');
  });

  it('signed in: back to your map', () => {
    const { container } = renderPage(<FaqCta />, { path: FAQ_PAGE_URL, auth: signedIn() });
    expect(container.querySelector('h2#faq-cta-heading').textContent).toBe(faqCta.signedInTitle);
    const links = [...container.querySelectorAll('[data-call-to-action] a')].map((a) => [a.textContent, a.getAttribute('href')]);
    expect(links).toEqual([
      ['Open map', MAP_PAGE_URL],
      ['Compare plans', PRICING_PAGE_URL],
    ]);
  });
});

// 17 Dec 2026, the user's design: the bucket list's top, with three prints of the site
describe('FaqPageHeader', () => {
  it('is the page’s h1 with its kicker and its lines', () => {
    const { container } = renderPage(<FaqPageHeader />);
    const hero = container.querySelector('header[data-faq-hero]');
    const h1s = hero.querySelectorAll('h1');
    expect(h1s).toHaveLength(1);
    expect(h1s[0].id).toBe('faq-title');
    expect(h1s[0].textContent).toBe('My Planet View FAQ');
    expect(hero.textContent).toContain('Frequently asked questions');
    expect(container.querySelector('#faq-subtitle').textContent).toBe('Answers about your private travel map: privacy, photos, plans and your account.');
    // The ground's own lettering: navy on light mode's cream, cream on dark mode's navy
    expect(hero.className).toContain('text-ground-ink');
    // A third of the way down beside the prints from lg (19 Dec 2026, the user's wish)
    const words = hero.querySelector('[data-words-at="third"]');
    expect(words.className).toContain('lg:grid-rows-[1fr_auto_2fr]');
    expect(words.firstElementChild.className).toContain('lg:row-start-2');
    expect(words.firstElementChild.contains(h1s[0])).toBe(true);
  });

  it('shows four prints of the site under its postmark, hidden from screen readers, with no credit or link', () => {
    const { container } = renderPage(<FaqPageHeader />);
    const prints = container.querySelector('[data-faq-prints]');
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    // Drawn back to front: the front one, the world map, last
    expect([...prints.querySelectorAll('[data-faq-print]')].map((p) => p.getAttribute('data-faq-print'))).toEqual([...FAQ_HERO_KEYS].reverse());
    for (const img of prints.querySelectorAll('img')) expect(img.getAttribute('alt')).toBe('');
    expect(prints.querySelector('[data-faq-print="passport"] img').getAttribute('src')).toContain('passport-960');
    // The site's pictures are 2:1
    expect(prints.querySelectorAll('.aspect-\\[2\\/1\\]')).toHaveLength(4);
    // Two rows of two
    expect(prints.className).toContain('aspect-[16/9]');
    // Four postmarks, drawn (19 Dec 2026, the user's wish: "add some more stamps on the faq
    // hero"): the red "Travel guide" on the front print, the site's name, "Air mail" and a red
    // "Questions answered"
    const postmarks = [...prints.querySelectorAll('svg[data-faq-postmark]')];
    // and (20 Dec 2026, the user's wish) a green "Passport control" with wavy lines in the
    // passport print's bottom-left corner
    // Since 22 Dec 2026 (the user's wish: "a combination of these country stamps and the little
    // stamps") the United States' country stamp on its map's print, "Air mail" in the site's name's
    // place on the world map's corner
    // Since 23 Dec 2026 (the user's wish: "make the center stamp one of the city stamps") France's,
    // Paris, in "Questions answered"'s place in the middle, in the deep ink
    expect(postmarks.map((mark) => mark.getAttribute('data-faq-postmark'))).toEqual(['air', 'guide', 'passport']);
    const france = prints.querySelector('svg[data-faq-stamp="FR"]');
    expect(france.textContent).toContain('PARIS');
    expect(france.getAttribute('class').split(/\s+/)).toEqual(expect.arrayContaining(['left-[32%]', 'top-[20%]', 'stamp-cream-in-dark']));
    const usa = prints.querySelector('svg[data-faq-stamp="US"]');
    expect(usa.textContent).toContain('UNITED STATES');
    expect(usa.getAttribute('class').split(/\s+/)).toEqual(expect.arrayContaining(['right-0', 'top-[1%]', 'stamp-cream-in-dark']));
    const mark = (which) => prints.querySelector(`svg[data-faq-postmark="${which}"]`);
    expect(mark('guide').textContent).toContain('TRAVEL');
    expect(mark('guide').textContent).toContain('GUIDE');
    // Each its own ink, one red (25 Dec 2026, the user's wish: "too many red badges on the faq
    // page, switch up the colours to unique ones")
    expect(mark('guide').getAttribute('class')).toContain('postmark-brown');
    expect(usa.querySelector('.stroke-poster-orange')).not.toBeNull();
    expect(usa.querySelector('.stroke-poster-red-deep')).toBeNull();
    expect(france.querySelector('.stroke-poster-red-deep')).not.toBeNull();
    expect(prints.querySelectorAll('svg[data-faq-postmark].postmark-red')).toHaveLength(0);
    expect(mark('air').textContent).toContain('MAIL');
    expect(mark('air').getAttribute('class')).toContain('left-[1%] top-[4%]');
    expect(mark('passport').textContent).toContain('PASSPORT');
    expect(mark('passport').textContent).toContain('CONTROL');
    expect(mark('passport').getAttribute('class')).toContain('postmark-green');
    expect(mark('passport').getAttribute('viewBox')).toBe('0 0 300 200');
    // Only "Air mail" a plane, and blue (the same day, the user's wish: "all the stamps on the faq
    // page are planes. change them up to other stamps and make 1 blue")
    expect(mark('air').getAttribute('class')).toContain('postmark-blue');
    expect(mark('guide').querySelector('[data-postmark-middle="globe"]')).not.toBeNull();
    // The ship: upright (not the plane's tilt), 58 wide
    expect(mark('passport').querySelector('g[transform] svg')).toBeNull();
    expect(mark('passport').querySelector('svg').getAttribute('width')).toBe('58');
    expect(mark('air').querySelector('g[transform] svg')).not.toBeNull();
    // Each word path's id its own, as there are several on the page
    const ids = [...prints.querySelectorAll('svg[data-faq-postmark] path[id]')].map((path) => path.id);
    expect(new Set(ids).size).toBe(ids.length);
    expect(container.textContent).not.toMatch(/Photos?:/);
    expect(container.querySelectorAll('a')).toHaveLength(0);
  });
});
