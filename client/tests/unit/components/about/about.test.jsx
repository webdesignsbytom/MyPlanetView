import React from 'react';
import { describe, expect, it } from 'vitest';
import AboutColumns from '@/components/about/AboutColumns';
import AboutCta from '@/components/about/AboutCta';
import AboutFeatures from '@/components/about/AboutFeatures';
import AboutGroups from '@/components/about/AboutGroups';
import AboutHero from '@/components/about/AboutHero';
import AboutPrivacy from '@/components/about/AboutPrivacy';
import AboutSteps from '@/components/about/AboutSteps';
import AboutStory from '@/components/about/AboutStory';
import AboutWhoRuns from '@/components/about/AboutWhoRuns';
import { aboutCta, aboutFeatures, aboutGroups, aboutHero, aboutPrivacy, aboutSteps, aboutStory, aboutWhoRuns } from '@/utils/data/aboutData';
import { ABOUT_HERO_SLUGS } from '@/utils/about/aboutPictures';
import { HAS_CHECKED_COUNTRY_PAGES } from '@/utils/countries/countryPages';
import { CompanyName, OperatorName } from '@/utils/constants/constants';
import { renderPage, signedIn } from '../../pages/renderPage';

const texts = (container, selector) => [...container.querySelectorAll(selector)].map((el) => el.textContent.trim());
const linkNamed = (container, name) => [...container.querySelectorAll('a')].find((a) => a.textContent === name);

describe('AboutHero', () => {
  it('is the page’s h1, with its kicker, tagline and the words that describe the page', () => {
    const { container } = renderPage(<AboutHero />);
    const h1 = container.querySelector('h1');
    expect(h1.id).toBe('about-title');
    expect(h1.textContent).toBe(aboutHero.title);
    expect(container.textContent).toContain(CompanyName);
    expect(container.textContent).toContain(aboutHero.tagline);
    expect(container.querySelector('#about-subtitle').textContent).toBe(aboutHero.intro);
    // Words on the paper set their own navy
    expect(container.querySelector('[data-about-hero]').className).toContain('about-paper');
  });

  it('draws two prints and two postmarks, hidden from screen readers, with no credit line', () => {
    const { container } = renderPage(<AboutHero />);
    const prints = container.querySelector('[data-about-prints]');
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    expect([...prints.querySelectorAll('[data-about-print]')].map((p) => p.getAttribute('data-about-print'))).toEqual([...ABOUT_HERO_SLUGS]);
    for (const img of prints.querySelectorAll('img')) expect(img.getAttribute('alt')).toBe('');
    const stories = prints.querySelector('[data-about-postmark="stories"]');
    expect(stories.textContent).toContain('TRAVEL');
    expect(stories.textContent).toContain('STORIES');
    expect(stories.getAttribute('class')).toContain('postmark-red');
    const name = prints.querySelector('[data-about-postmark="name"]');
    expect(name.textContent).toContain('MY PLANET');
    expect(name.textContent).toContain('VIEW');
    expect(name.getAttribute('class')).toContain('postmark-brown');
    expect(container.textContent).not.toMatch(/Photo:/);
  });
});

describe('AboutColumns', () => {
  it('is a section named by its h2, its kicker over it and its words beside it', () => {
    const { container } = renderPage(
      <AboutColumns id='why' kicker='Our story' title='Why we made it' data-part=''>
        <p>One.</p>
      </AboutColumns>,
    );
    const section = container.querySelector('section');
    expect(section.getAttribute('aria-labelledby')).toBe('why');
    expect(section.hasAttribute('data-part')).toBe(true);
    expect(section.className).toContain('about-paper');
    expect(container.querySelector('h2#why').textContent).toBe('Why we made it');
    expect(container.textContent).toContain('Our story');
    expect(texts(container, 'p').at(-1)).toBe('One.');
  });
});

describe('AboutStory', () => {
  it('tells why the site exists, paragraph by paragraph', () => {
    const { container } = renderPage(<AboutStory />);
    expect(container.querySelector('h2#about-story').textContent).toBe(aboutStory.title);
    for (const paragraph of aboutStory.paragraphs) expect(container.textContent).toContain(paragraph);
  });
});

describe('AboutFeatures', () => {
  it('gives each part of the site its own card, an h3, its words and an icon', () => {
    const { container } = renderPage(<AboutFeatures />);
    expect(container.querySelector('#about-features-title').textContent).toBe(aboutFeatures.title);
    expect(container.textContent).toContain(aboutFeatures.intro);
    const cards = container.querySelectorAll('[data-about-feature]');
    expect([...cards].map((card) => card.getAttribute('data-about-feature'))).toEqual(aboutFeatures.items.map((item) => item.id));
    aboutFeatures.items.forEach((item, index) => {
      expect(cards[index].className).toContain('about-card');
      expect(cards[index].querySelector('h3').textContent).toBe(item.title);
      expect(cards[index].textContent).toContain(item.text);
      expect(cards[index].querySelector('[aria-hidden="true"] svg'), item.id).toBeTruthy();
    });
  });

  it('ends "Find where to go next" with the daily landmark, and the guides once one is published', () => {
    const { container } = renderPage(<AboutFeatures />);
    const links = container.querySelector('[data-about-feature="next"] [data-about-feature-links]');
    expect(linkNamed(links, 'Play the daily landmark').getAttribute('href')).toBe('/daily-landmark-game');
    const guides = linkNamed(links, 'Read the country guides');
    if (HAS_CHECKED_COUNTRY_PAGES) expect(guides.getAttribute('href')).toBe('/countries');
    else expect(guides).toBeUndefined();
  });
});

describe('AboutGroups', () => {
  it('shows the solo, couple and family maps, each with its photo and icon', () => {
    const { container } = renderPage(<AboutGroups />);
    expect(container.querySelector('#about-groups-title').textContent).toBe(aboutGroups.title);
    const cards = container.querySelectorAll('[data-about-group]');
    expect([...cards].map((card) => card.getAttribute('data-about-group'))).toEqual(['solo', 'couple', 'family']);
    aboutGroups.items.forEach((item, index) => {
      const card = cards[index];
      expect(card.querySelector('h3').textContent).toBe(item.title);
      expect(card.textContent).toContain(item.text);
      const img = card.querySelector('img');
      expect(img.getAttribute('alt')).toBe('');
      expect(img.getAttribute('loading')).toBe('lazy');
      expect(img.getAttribute('src')).toContain(`traveller-${item.id}-960`);
      expect(card.querySelector('source').getAttribute('srcset')).toContain(`traveller-${item.id}-480`);
      expect(card.querySelector('[aria-hidden="true"] svg')).toBeTruthy();
    });
  });
});

describe('AboutSteps', () => {
  it('is how it works, under its anchor, its steps a numbered list', () => {
    const { container } = renderPage(<AboutSteps />);
    const section = container.querySelector('#how-it-works');
    expect(section.getAttribute('aria-labelledby')).toBe('about-steps-title');
    expect(container.querySelector('h2#about-steps-title').textContent).toBe(aboutSteps.title);
    const steps = section.querySelectorAll('ol > li');
    expect(texts(section, 'ol > li h3')).toEqual(aboutSteps.items.map((step) => step.title));
    aboutSteps.items.forEach((step, index) => expect(steps[index].textContent).toContain(step.text));
  });
});

describe('AboutPrivacy', () => {
  it('lists every promise, then the FAQ’s privacy questions and the privacy policy', () => {
    const { container } = renderPage(<AboutPrivacy />);
    expect(container.querySelector('h2#about-privacy').textContent).toBe(aboutPrivacy.title);
    expect(container.textContent).toContain(aboutPrivacy.intro);
    for (const point of aboutPrivacy.points) expect(container.textContent).toContain(point);
    expect(linkNamed(container, 'Questions about privacy and sharing').getAttribute('href')).toBe('/faq#faq-privacy');
    expect(linkNamed(container, 'Read the privacy policy').getAttribute('href')).toBe('/user-agreements#privacy-policy');
  });
});

describe('AboutWhoRuns', () => {
  it('names who runs the site and links to the contact page', () => {
    const { container } = renderPage(<AboutWhoRuns />);
    expect(container.querySelector('h2#about-who').textContent).toBe(aboutWhoRuns.title);
    expect(container.textContent).toContain(OperatorName);
    expect(linkNamed(container, 'Send us a message').getAttribute('href')).toBe('/contact');
  });
});

describe('AboutCta', () => {
  it('asks a visitor to start a map, at sign-up, between its drawn mountains and plane', () => {
    const { container } = renderPage(<AboutCta />);
    expect(container.querySelector('#about-cta-title').textContent).toBe(aboutCta.title);
    expect(container.textContent).toContain(aboutCta.text);
    const link = container.querySelector('a');
    expect(link.textContent).toBe('Start your map');
    expect(link.getAttribute('href')).toBe('/sign-up');
    expect(container.querySelector('[data-call-to-action-art] svg')).toBeTruthy();
    expect(container.querySelector('[data-call-to-action]').className).toContain('text-center');
  });

  it('sends someone signed in back to their map', () => {
    const { container } = renderPage(<AboutCta />, { auth: signedIn() });
    expect(container.querySelector('#about-cta-title').textContent).toBe(aboutCta.signedInTitle);
    expect(container.textContent).toContain(aboutCta.signedInText);
    const link = container.querySelector('a');
    expect(link.textContent).toBe('Open your map');
    expect(link.getAttribute('href')).toBe('/map');
  });
});
