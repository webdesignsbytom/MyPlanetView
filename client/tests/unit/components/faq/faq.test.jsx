import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import FaqComponent from '@/components/faq/FaqComponent';
import FaqCta from '@/components/faq/FaqCta';
import FaqItem from '@/components/faq/FaqItem';
import FaqPageHeader from '@/components/faq/FaqPageHeader';
import FaqPictures from '@/components/faq/FaqPictures';
import { CONTACT_PAGE_URL, FAQ_PAGE_URL, MAP_PAGE_URL, PRICING_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { faqCta, faqGroups, faqsArray } from '@/utils/data/faqData';
import { renderPage, signedIn } from '../../pages/renderPage';

const questions = (container = document) => [...container.querySelectorAll('button[aria-controls]')];
const showItem = (props) =>
  render(
    <MemoryRouter>
      <FaqItem id='faq-who' question='Who sees my map?' answer='Only you.' isOpen={false} onToggle={() => {}} {...props} />
    </MemoryRouter>,
  );

describe('FaqItem', () => {
  it('is a button in a heading that controls its answer region, named by its id', () => {
    const onToggle = vi.fn();
    const { container } = showItem({ onToggle });
    expect(container.querySelector('article').id).toBe('faq-who');
    const button = container.querySelector('h3 > button');
    expect(button.id).toBe('faq-who-question');
    expect(button.getAttribute('aria-expanded')).toBe('false');
    expect(button.getAttribute('aria-controls')).toBe('faq-who-answer');
    expect(button.textContent).toContain('+');
    const region = container.querySelector('#faq-who-answer');
    expect(region.getAttribute('role')).toBe('region');
    expect(region.getAttribute('aria-labelledby')).toBe('faq-who-question');
    // A closed answer stays in the page, for crawlers and the structured data
    expect(region.querySelector('[data-faq-answer]').textContent).toBe('Only you.');
    expect(region.className).toContain('max-h-0');
    fireEvent.click(button);
    expect(onToggle).toHaveBeenCalledWith('faq-who');
  });

  it('shows the open state', () => {
    const { container } = showItem({ isOpen: true });
    expect(container.querySelector('button').getAttribute('aria-expanded')).toBe('true');
    expect(container.querySelector('button').textContent).toContain('−');
    expect(container.querySelector('#faq-who-answer').className).not.toContain('max-h-0');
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

describe('FaqComponent', () => {
  const show = (at = FAQ_PAGE_URL) => renderPage(<FaqComponent />, { path: FAQ_PAGE_URL, at });

  it('lists every question in its group, all closed', () => {
    const { container } = show();
    const buttons = questions(container);
    expect(buttons.length).toBe(faqsArray.length);
    expect(buttons[0].textContent).toContain(faqsArray[0].question);
    expect(buttons.every((button) => button.getAttribute('aria-expanded') === 'false')).toBe(true);
    for (const group of faqGroups) {
      const section = container.querySelector(`section[data-faq-group="${group.id}"]`);
      expect(section.id).toBe(group.id);
      expect(section.getAttribute('aria-labelledby')).toBe(`${group.id}-title`);
      expect(section.querySelector('h2').textContent).toBe(group.title);
      expect([...section.querySelectorAll('article')].map((card) => card.id)).toEqual(group.faqs.map((faq) => faq.id));
    }
  });

  it('has the topics as a row of links to the groups', () => {
    const { container } = show();
    const nav = container.querySelector('nav[data-faq-topics]');
    expect(nav.getAttribute('aria-label')).toBe('Topics');
    const links = [...nav.querySelectorAll('a')];
    expect(links.map((link) => link.textContent)).toEqual(faqGroups.map((group) => group.title));
    expect(links.map((link) => link.getAttribute('href'))).toEqual(faqGroups.map((group) => `${FAQ_PAGE_URL}#${group.id}`));
    // A topic opens nothing
    fireEvent.click(links[2]);
    expect(questions(container).every((button) => button.getAttribute('aria-expanded') === 'false')).toBe(true);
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

  it('opens the question a link names, and moves focus to it', async () => {
    const { container } = show(`${FAQ_PAGE_URL}#faq-landmarks`);
    const button = container.querySelector('#faq-landmarks-question');
    expect(button.getAttribute('aria-expanded')).toBe('true');
    await vi.waitFor(() => expect(document.activeElement).toBe(button));
    expect(questions(container).filter((b) => b.getAttribute('aria-expanded') === 'true')).toEqual([button]);
  });

  it('opens nothing for a link to a group or to nothing it knows', () => {
    for (const at of [`${FAQ_PAGE_URL}#faq-photos`, `${FAQ_PAGE_URL}#nothing`, `${FAQ_PAGE_URL}#%E0%A4%A`]) {
      const { container, unmount } = show(at);
      expect(questions(container).every((button) => button.getAttribute('aria-expanded') === 'false')).toBe(true);
      unmount();
    }
  });
});

describe('FaqPictures', () => {
  it('shows three landscape pictures of the map, each a link named by its title to the question it answers', () => {
    const { container } = renderPage(<FaqPictures />, { path: FAQ_PAGE_URL });
    const section = container.querySelector('section[data-faq-pictures]');
    expect(section.getAttribute('aria-labelledby')).toBe('faq-pictures-title');
    expect(section.querySelector('h2#faq-pictures-title').textContent).toBe('A look at the map');
    const pictures = [...section.querySelectorAll('[data-faq-picture]')];
    expect(pictures.map((item) => item.getAttribute('data-faq-picture'))).toEqual(['world-map', 'passport', 'country-map']);
    const ids = new Set(faqsArray.map((faq) => faq.id));
    for (const item of pictures) {
      const link = item.querySelector('a');
      expect(ids.has(link.getAttribute('href').split('#')[1])).toBe(true);
      const title = item.querySelector(`#${link.getAttribute('aria-labelledby')}`);
      expect(title.id).toMatch(/^faq-/);
      expect(title.textContent.length).toBeGreaterThan(5);
      const img = link.querySelector('img');
      expect(img.getAttribute('alt').length).toBeGreaterThan(20);
      expect(img.getAttribute('loading')).toBe('lazy');
      expect(img.getAttribute('width') / img.getAttribute('height')).toBe(2);
      expect(img.getAttribute('srcset')).toMatch(/480w, .+ 960w$/);
      expect(link.querySelector('source[type="image/avif"]').getAttribute('srcset')).toMatch(/480w, .+ 960w$/);
      // One line of words: the title, nothing else
      expect(link.textContent).toBe(title.textContent);
    }
  });
});

describe('FaqCta', () => {
  it('signed out: start a map, compare the plans, or ask us', () => {
    const { container } = renderPage(<FaqCta />, { path: FAQ_PAGE_URL });
    expect(container.querySelector('h2#faq-cta-heading').textContent).toBe(faqCta.title);
    const links = [...container.querySelectorAll('[data-call-to-action] a')].map((a) => [a.textContent, a.getAttribute('href')]);
    expect(links).toEqual([
      ['Start your map, free', SIGN_UP_PAGE_URL],
      ['Compare the plans', PRICING_PAGE_URL],
    ]);
    const contact = [...container.querySelectorAll('[data-faq-cta] > p a')];
    expect(contact.map((a) => [a.textContent, a.getAttribute('href')])).toEqual([['Send us a message', CONTACT_PAGE_URL]]);
    expect(container.querySelector('[data-faq-cta] > p').textContent).toBe('Still have a question? Send us a message.');
  });

  it('signed in: back to your map', () => {
    const { container } = renderPage(<FaqCta />, { path: FAQ_PAGE_URL, auth: signedIn() });
    expect(container.querySelector('h2#faq-cta-heading').textContent).toBe(faqCta.signedInTitle);
    const links = [...container.querySelectorAll('[data-call-to-action] a')].map((a) => [a.textContent, a.getAttribute('href')]);
    expect(links).toEqual([
      ['Open your map', MAP_PAGE_URL],
      ['Compare the plans', PRICING_PAGE_URL],
    ]);
  });
});

describe('FaqPageHeader', () => {
  it('is the page’s h1 with its subtitle', () => {
    const { container } = renderPage(<FaqPageHeader />);
    expect(container.querySelector('h1#faq-title').textContent).toContain('Frequently asked questions');
    expect(container.querySelector('#faq-subtitle').textContent).toContain('who can see it');
  });
});
