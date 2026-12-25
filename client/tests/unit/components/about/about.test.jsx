import React from 'react';
import { describe, expect, it } from 'vitest';
import AboutColumns from '@/components/about/AboutColumns';
import AboutCta from '@/components/about/AboutCta';
import AboutFeatures from '@/components/about/AboutFeatures';
import AboutGroups from '@/components/about/AboutGroups';
import AboutHero from '@/components/about/AboutHero';
import AboutPhotoBand from '@/components/about/AboutPhotoBand';
import AboutPlansBanner from '@/components/about/AboutPlansBanner';
import AboutPrivacy from '@/components/about/AboutPrivacy';
import AboutSteps from '@/components/about/AboutSteps';
import AboutStory from '@/components/about/AboutStory';
import AboutWhoRuns from '@/components/about/AboutWhoRuns';
import { aboutCta, aboutFeatures, aboutGroups, aboutHero, aboutPlans, aboutPrivacy, aboutSteps, aboutStory, aboutWhoRuns } from '@/utils/data/aboutData';
import { ABOUT_HERO_PHOTOS } from '@/utils/about/aboutPictures';
import { HAS_CHECKED_COUNTRY_PAGES } from '@/utils/countries/countryPages';
import { CompanyName, GUIDE_AUTHOR } from '@/utils/constants/constants';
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

  it('draws two prints, two postmarks and two country stamps, hidden from screen readers, with no credit line', () => {
    const { container } = renderPage(<AboutHero />);
    const prints = container.querySelector('[data-about-prints]');
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    expect([...prints.querySelectorAll('[data-about-print]')].map((p) => p.getAttribute('data-about-print'))).toEqual(ABOUT_HERO_PHOTOS.map((photo) => photo.key));
    for (const img of prints.querySelectorAll('img')) expect(img.getAttribute('alt')).toBe('');
    const stories = prints.querySelector('[data-about-postmark="stories"]');
    expect(stories.textContent).toContain('TRAVEL');
    expect(stories.textContent).toContain('STORIES');
    expect(stories.getAttribute('class')).toContain('postmark-red');
    const name = prints.querySelector('[data-about-postmark="name"]');
    expect(name.textContent).toContain('MY PLANET');
    expect(name.textContent).toContain('VIEW');
    expect(name.getAttribute('class')).toContain('postmark-brown');
    // Two country stamps (22 Dec 2026, the user's wish: "a combination of these country stamps and
    // the little stamps", in "Par avion"'s and "Memories made"'s places): France's for "par avion",
    // its middle on the left print's middle, and Turkey's, for the page's Cappadocia, across the feet
    expect([...prints.querySelectorAll('[data-about-postmark]')].map((mark) => mark.dataset.aboutPostmark)).toEqual(['name', 'stories']);
    expect([...prints.querySelectorAll('[data-about-stamp]')].map((mark) => mark.dataset.aboutStamp)).toEqual(['FR', 'TR']);
    const france = prints.querySelector('[data-about-stamp="FR"]');
    expect(france.textContent).toContain('PARIS');
    // On the left print's top edge, mostly on the paper above it, where it reads (23 Dec 2026)
    expect(france.getAttribute('class').split(/\s+/)).toEqual(expect.arrayContaining(['sm:left-[31%]', 'top-[-13%]', 'sm:top-[-11%]', '-translate-x-1/2', 'stamp-cream-in-dark']));
    const turkey = prints.querySelector('[data-about-stamp="TR"]');
    expect(turkey.getAttribute('class').split(/\s+/)).toEqual(expect.arrayContaining(['left-1/2', '-translate-x-1/2', 'stamp-cream-in-dark']));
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

  // 20 Dec 2026, the user's wish: the contact page's My Planet View stamp under the text on the left
  it('has the contact page’s stamp under its heading on the left from lg, after its words before', () => {
    const { container } = renderPage(<AboutStory />);
    const stamp = container.querySelector('[data-about-story] [data-passport-office-stamp]');
    expect(stamp.getAttribute('class')).toContain('text-ground-gold');
    expect(stamp.textContent).toContain('PASSPORT OFFICE');
    const slot = stamp.parentElement;
    expect(slot.className).toContain('lg:col-start-1 lg:row-start-2');
    // After the words in the page's order, so phones show it under them
    const words = container.querySelector('[data-about-story] p.max-w-prose').parentElement;
    expect(words.compareDocumentPosition(slot) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(words.className).toContain('lg:row-span-2');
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
      expect(cards[index].className).toContain('stub-ticket');
      expect(cards[index].querySelector('h3').textContent).toBe(item.title);
      expect(cards[index].textContent).toContain(item.text);
      expect(cards[index].querySelector('[aria-hidden="true"] svg'), item.id).toBeTruthy();
    });
  });

  // 19 Dec 2026, the user's wish: "a bit of a design like the tickets we do. so the left hand
  // side with just a icon is a bit cooler looking"
  it('makes each card a ticket: a stub with the icon stamped, its number and a barcode, punched at both ends', () => {
    const { container } = renderPage(<AboutFeatures />);
    const cards = container.querySelectorAll('[data-about-feature]');
    cards.forEach((card, index) => {
      expect(card.className).toContain('stub-ticket');
      const stub = card.querySelector('[data-tear-off]');
      expect(card.firstElementChild).toBe(stub);
      expect(stub.getAttribute('aria-hidden')).toBe('true');
      expect(stub.querySelector('.border-double svg')).toBeTruthy();
      expect(stub.textContent).toBe(`No. ${String(index + 1).padStart(2, '0')}`);
      expect(stub.querySelector('[data-barcode]')).toBeTruthy();
      expect(stub.querySelectorAll('.atlas-leather')).toHaveLength(2);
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
    // A third of the gap below lg, and a third less across from xl (24 Dec 2026, the user's wishes)
    expect(cards[0].closest('ul').className.split(' ')).toEqual(expect.arrayContaining(['gap-2', 'lg:gap-6', 'xl:gap-x-4']));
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

  // 20 Dec 2026, the user's wish: the site's ticket in place of the cream photo cards
  it('makes each a ticket: its photo inside, a perforation punched at both ends, its own trails at its foot', () => {
    const { container } = renderPage(<AboutGroups />);
    for (const card of container.querySelectorAll('[data-about-group]')) {
      expect(card.classList.contains('stub-ticket')).toBe(true);
      expect(card.querySelector('[data-about-group-photo] img')).toBeTruthy();
      const perforation = card.querySelector('[data-about-group-perforation]');
      expect(perforation.getAttribute('aria-hidden')).toBe('true');
      expect(perforation.className).toContain('border-dashed');
      expect(perforation.querySelectorAll('.atlas-leather')).toHaveLength(2);
      // The photo above the perforation, the words below it; the photo straight in the ticket, no
      // padding round it, so the ticket's rounded corners cut it (20 Dec 2026, the user's wish)
      expect(perforation.previousElementSibling.matches('[data-about-group-photo]')).toBe(true);
      expect(card.firstElementChild.matches('[data-about-group-photo]')).toBe(true);
      expect(card.className).toContain('overflow-hidden');
      expect(perforation.nextElementSibling.matches('[data-about-group-words]')).toBe(true);
      // At its foot gold trails to a drawing, different for each, no barcode (20 Dec 2026, the
      // user's wish): one winding to a compass, two and three meeting and going on together
      const trail = card.querySelector('[data-about-group-words] > [data-about-group-trail]');
      expect(trail.getAttribute('aria-hidden')).toBe('true');
      expect(trail.dataset.aboutGroupTrail).toBe(card.dataset.aboutGroup);
      expect(card.querySelector('[data-barcode]')).toBeNull();
    }
    const trails = [...container.querySelectorAll('[data-about-group-trail]')];
    expect(trails.map((trail) => trail.querySelectorAll('[data-trail]').length)).toEqual([1, 2, 3]);
    expect(trails.map((trail) => trail.querySelectorAll('[data-trail-together]').length)).toEqual([0, 1, 1]);
    // Each ends at a drawing of its own
    const ends = trails.map((trail) => trail.lastElementChild.innerHTML);
    expect(new Set(ends).size).toBe(3);
  });

  // 19 Dec 2026, the user's wishes: who each is for beside the icon, the words under them from the
  // card's left, and a gold swash under each title; since 20 Dec 2026 the icon a rubber stamp
  it('says who each map is for beside its stamp, and puts a gold swash under each title', () => {
    const { container } = renderPage(<AboutGroups />);
    aboutGroups.items.forEach((item) => {
      const words = container.querySelector(`[data-about-group="${item.id}"] [data-about-group-words]`);
      const head = words.firstElementChild;
      expect(head.matches('[data-about-group-head]')).toBe(true);
      const stamp = head.querySelector('[data-about-group-stamp]');
      expect(stamp.getAttribute('aria-hidden')).toBe('true');
      expect(stamp.className).toContain('border-double');
      expect(stamp.querySelector('svg')).toBeTruthy();
      expect(head.querySelector('[data-about-group-who]').textContent).toBe(item.who);
      expect(words.querySelector('h3 + [data-gold-swash]')).not.toBeNull();
      expect(words.className).not.toMatch(/\bpl-/);
    });
  });
});

describe('AboutPlansBanner', () => {
  it('sends you to the plans from a ticket with a photo that is only decoration', () => {
    const { container } = renderPage(<AboutPlansBanner />);
    const banner = container.querySelector('[data-about-plans]');
    expect(banner.getAttribute('aria-labelledby')).toBe('about-plans-title');
    // A ticket since 20 Dec 2026 (the user's wish), so cream in dark mode as the page's others
    expect(banner.classList.contains('stub-ticket')).toBe(true);
    expect(banner.hasAttribute('data-keep-navy')).toBe(false);
    expect(container.querySelector('h2#about-plans-title').textContent).toBe(aboutPlans.title);
    expect(banner.textContent).toContain(aboutPlans.kicker);
    expect(banner.textContent).toContain(aboutPlans.text);
    const link = linkNamed(container, aboutPlans.link);
    expect(link.getAttribute('href')).toBe('/pricing');
    expect(link.className).toContain('btn-atlas');
    expect(link.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    const photo = banner.querySelector('[data-about-plans-photo]');
    expect(photo.closest('[aria-hidden="true"]')).not.toBeNull();
    expect(photo.querySelector('img').getAttribute('alt')).toBe('');
    expect(photo.querySelector('img').getAttribute('loading')).toBe('lazy');
    expect(photo.querySelector('source').getAttribute('srcset')).toContain('airport-departures-960.avif');
  });

  // 20 Dec 2026, the user's wish: "make it match the style more", laid out as Vs mode's and the
  // Pricing page's ticket banners
  it('runs a dashed line under the title across to the photo’s perforation, punched at both ends', () => {
    const { container } = renderPage(<AboutPlansBanner />);
    const banner = container.querySelector('[data-about-plans]');
    const across = banner.querySelector('[data-about-plans-line="across"]');
    expect(across.getAttribute('aria-hidden')).toBe('true');
    expect(across.className).toContain('border-dashed');
    // The line comes after the title and before the words
    expect(across.previousElementSibling.querySelector('#about-plans-title')).not.toBeNull();
    expect(across.nextElementSibling.textContent).toContain(aboutPlans.text);
    const down = banner.querySelector('[data-about-plans-line="down"]');
    expect(down.className).toContain('lg:border-l-2');
    expect(down.querySelectorAll('.atlas-leather')).toHaveLength(2);
    expect(down.querySelector('[data-about-plans-photo]')).not.toBeNull();
    // No padding round the photo, so the ticket's rounded corners cut it (20 Dec 2026, the user's
    // wish: set inside the dashed line, its corners missed the line's)
    expect(down.className).not.toMatch(/\b(?:lg:)?p[xyt]?-1\.75\b/);
    expect(banner.className).toContain('overflow-hidden');
    expect(banner.querySelector('[data-barcode]').getAttribute('aria-hidden')).toBe('true');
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

  // 19 Dec 2026, the user's wish: "a bit of a style boost"
  it('is a journey: a kicker and the swash, each step a numbered stamp and a stub card, a flight path between them', () => {
    const { container } = renderPage(<AboutSteps />);
    const section = container.querySelector('#how-it-works');
    expect(section.querySelector('header').textContent).toContain('Four steps to your map');
    expect(section.querySelector('h2 + [data-gold-swash]')).not.toBeNull();
    const steps = [...section.querySelectorAll('ol > li')];
    steps.forEach((step, index) => {
      const stamp = step.querySelector('[data-about-step-stamp]');
      expect(stamp.getAttribute('aria-hidden')).toBe('true');
      expect(stamp.textContent).toBe(String(index + 1));
      expect(step.querySelector('[data-about-step-card]').textContent).toContain(`Step 0${index + 1}`);
    });
    // 19 Dec 2026, the user's wish ("a little more style to these container"): each card a
    // ticket, "Step 01" and its own mark (20 Dec 2026, the user's wish: no barcodes), a
    // perforation punched at both ends, then the step
    const cards = [...section.querySelectorAll('[data-about-step-card]')];
    expect(cards.map((card) => card.querySelector('[data-about-step-mark]').dataset.aboutStepMark)).toEqual(['start', 'colour', 'photos', 'share']);
    const marks = cards.map((card) => card.querySelector('[data-about-step-mark]').innerHTML);
    expect(new Set(marks).size).toBe(4);
    expect(cards[0].querySelector('[data-about-step-mark] text').textContent).toBe('FREE');
    for (const card of cards) {
      expect(card.querySelector('[data-barcode]')).toBeNull();
      expect(card.querySelector('[data-about-step-mark]').closest('[aria-hidden="true"]')).not.toBeNull();
      const perforation = card.querySelector('[data-about-step-perforation]');
      expect(perforation.getAttribute('aria-hidden')).toBe('true');
      expect(perforation.querySelectorAll('.about-step-notch')).toHaveLength(2);
      expect(perforation.nextElementSibling.querySelector('h3')).not.toBeNull();
    }
    // A path from each stop to the next (on a phone and on a wide screen), none after the last,
    // and never a cell of the step's grid
    expect(steps.map((step) => step.querySelectorAll('[data-about-step-path]').length)).toEqual([2, 2, 2, 0]);
    for (const path of section.querySelectorAll('[data-about-step-path]')) {
      expect(path.getAttribute('aria-hidden')).toBe('true');
      expect(path.className).toContain('absolute');
    }
  });
});

// 20 Dec 2026, the user's wish: "take the design of the 3 images from the country page. make the 3
// images the same size. put it below the how it works section"
describe('AboutPhotoBand', () => {
  it('lays three prints of one size, scattered as the guides’ index’s, with its postmarks, hidden from screen readers', () => {
    const { container } = renderPage(<AboutPhotoBand />);
    const band = container.querySelector('[data-about-band-prints]');
    expect(band.getAttribute('aria-hidden')).toBe('true');
    const prints = [...band.querySelectorAll('[data-about-band-print]')];
    // Drawn left, right, then the middle one on top
    expect(prints.map((print) => print.dataset.aboutBandPrint)).toEqual(['train-backpack', 'river-boat', 'beach-sunset']);
    // One width each, on a phone and from sm; each its own tilt
    const widths = (print, prefix) => print.className.split(' ').filter((name) => name.startsWith(`${prefix}w-[`));
    for (const prefix of ['', 'sm:']) {
      expect(new Set(prints.map((print) => widths(print, prefix).join()))).toEqual(new Set([widths(prints[0], prefix).join()]));
      expect(widths(prints[0], prefix)).toHaveLength(1);
    }
    const tilts = prints.map((print) => print.className.split(' ').find((name) => name.startsWith('sm:') && name.includes('rotate')));
    expect(new Set(tilts).size).toBe(3);
    // Fetched only as they near the screen
    for (const img of band.querySelectorAll('img')) expect(img.getAttribute('loading')).toBe('lazy');
    expect([...band.querySelectorAll('[data-about-band-postmark]')].map((mark) => mark.dataset.aboutBandPostmark)).toEqual(['aboard', 'wish', 'voyage']);
    // "All aboard" with its lines to the left (20 Dec 2026, the user's wish)
    const bandMark = (name) => band.querySelector(`[data-about-band-postmark="${name}"]`);
    expect(bandMark('aboard').getAttribute('viewBox')).toBe('-100 0 300 200');
    // Switzerland's stamp by the train and the Maldives' by the beach (22 Dec 2026), on a phone too
    // since 23 Dec 2026, and "Bon voyage" blue, so the five are five inks
    expect([...band.querySelectorAll('[data-about-band-stamp]')].map((mark) => mark.dataset.aboutBandStamp)).toEqual(['CH', 'MV']);
    expect(band.querySelector('[data-about-band-stamp="MV"]').getAttribute('class').split(/\s+/)).not.toContain('hidden');
    expect(bandMark('voyage').getAttribute('class')).toContain('postmark-blue');
  });
});

describe('AboutPrivacy', () => {
  it('lists every promise, then the FAQ’s privacy questions and the privacy policy', () => {
    const { container } = renderPage(<AboutPrivacy />);
    expect(container.querySelector('h2#about-privacy').textContent).toBe(aboutPrivacy.title);
    expect(container.textContent).toContain(aboutPrivacy.intro);
    for (const point of aboutPrivacy.points) expect(container.textContent).toContain(point);
    // A size smaller than the words round it, its ticks too (20 Dec 2026, the user's wish)
    const points = container.querySelector('[data-about-privacy-points]');
    expect(points.className.split(/\s+/)).toContain('text-base');
    expect(points.querySelector('svg').getAttribute('class')).toContain('text-lg');
    expect(linkNamed(container, 'Questions about privacy and sharing').getAttribute('href')).toBe('/faq#faq-privacy');
    expect(linkNamed(container, 'Read the privacy policy').getAttribute('href')).toBe('/user-agreements#privacy-policy');
  });

  // 20 Dec 2026, the user's wish: "a new private stamp like the last one, under the text on the left"
  it('has its own Private stamp, the story’s look with a padlock, under its heading on the left from lg', () => {
    const { container } = renderPage(<AboutPrivacy />);
    const stamp = container.querySelector('[data-about-privacy] [data-private-stamp]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.getAttribute('class')).toContain('text-ground-gold');
    expect(stamp.textContent).toContain('MY PLANET VIEW');
    expect(stamp.textContent).toContain('UNTIL YOU SHARE');
    expect(stamp.querySelector('mask text').textContent).toBe('PRIVATE');
    expect(stamp.parentElement.className).toContain('lg:col-start-1 lg:row-start-2');
  });
});

describe('AboutWhoRuns', () => {
  it('names who runs the site and links to the contact page', () => {
    const { container } = renderPage(<AboutWhoRuns />);
    expect(container.querySelector('h2#about-who').textContent).toBe(aboutWhoRuns.title);
    expect(container.textContent).toContain(`${CompanyName} is built and run by ${GUIDE_AUTHOR}.`);
    expect(linkNamed(container, 'Send us a message').getAttribute('href')).toBe('/contact');
  });

  // The SEO review of 26 Dec 2026, section 2.4: each guide's byline links here (#guide-writer)
  it('says who writes the country guides, after who runs it, linking the guides', () => {
    const { container } = renderPage(<AboutWhoRuns />);
    const writer = container.querySelector('#guide-writer');
    expect(writer.tagName).toBe('P');
    expect(writer.textContent).toBe(
      "Tom Harrison writes and checks the country guides for My Planet View: when to go, what to eat, the customs worth knowing, the places to see and the practical facts for each country. Every guide is written from scratch, not copied from other guide books or websites, and checked line by line before it's published. The day of its last check is at the top of each guide.",
    );
    expect(linkNamed(container, 'country guides').getAttribute('href')).toBe('/countries');
    // Clear of the page's top when a byline's link scrolls to it
    expect(writer.className).toContain('scroll-mt-6');
    const paragraphs = [...container.querySelectorAll('[data-about-who] p:not(header p)')];
    expect(paragraphs.indexOf(writer)).toBe(1);
    expect(paragraphs[0].textContent).toBe(aboutWhoRuns.paragraphs[0]);
  });
});

describe('AboutCta', () => {
  // Since 20 Dec 2026 (the user's wish) the ticket every banner back to the map is, a compass on an
  // old map on its right (its drawn mountains and plane before)
  it('asks a visitor to start a map, at sign-up, on the ticket with a photo of a map', () => {
    const { container } = renderPage(<AboutCta />);
    expect(container.querySelector('#about-cta-title').textContent).toBe(aboutCta.title);
    expect(container.textContent).toContain(aboutCta.text);
    const link = container.querySelector('a');
    expect(link.textContent).toBe('Start your map');
    expect(link.getAttribute('href')).toBe('/sign-up');
    const banner = container.querySelector('[data-call-to-action]');
    expect(banner.classList.contains('stub-ticket')).toBe(true);
    expect(banner.querySelector('[data-call-to-action-photo="world-map"]')).not.toBeNull();
    expect(banner.querySelector('[data-call-to-action-art]')).toBeNull();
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
