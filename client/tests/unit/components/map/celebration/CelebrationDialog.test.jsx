import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import CelebrationDialog from '@/components/map/celebration/CelebrationDialog';
import { medalUrl } from '@/utils/achievements/medalArt';
import { LandmarkMarksContext } from '@/hooks/useLandmarkMarks';
import { SplitUkProvider } from '@/hooks/useSplitUk';
import { burstStars } from '@/utils/map/celebrations';
import { withProviders } from '../helpers';

// The landmarks the session has (useLandmarks: every one, or a place's)
const LANDMARKS = [
  { id: 'lm-eiffel', name: 'Eiffel Tower', slug: 'eiffel-tower', countryCode: 'FR', isUnesco: false, wikidataId: 'Q243' },
  { id: 'lm-louvre', name: 'Louvre', slug: 'louvre', countryCode: 'FR', isUnesco: false, wikidataId: 'Q19675' },
  { id: 'lm-chartres', name: 'Chartres Cathedral', slug: 'chartres-cathedral', countryCode: 'FR', isUnesco: true, wikidataId: 'Q1' },
  { id: 'lm-big-ben', name: 'Big Ben', slug: 'big-ben', countryCode: 'GB', nation: 'XE', isUnesco: true, wikidataId: 'Q41225' },
];
vi.mock('@/hooks/useLandmarks', () => ({
  default: vi.fn((code, { enabled = true } = {}) => ({
    landmarks: !enabled ? [] : code ? LANDMARKS.filter((l) => l.countryCode === code || l.nation === code) : LANDMARKS,
    loading: false,
    error: null,
  })),
}));
// Life's One Shots' photo credits (generated): none, so an item shows its binoculars
vi.mock('@/hooks/useOneShotPhotos', () => ({ default: () => null }));
// The landmark photos' credits (generated): Chartres has one
vi.mock('@/hooks/useLandmarkPhotos', () => ({
  default: () => ({
    LICENCES: [['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0']],
    LANDMARK_PHOTOS: { 'chartres-cathedral': [480, 360, 'A. Photographer', 0, 'Chartres 1.jpg'] },
  }),
}));

const open = (celebration, { ticked = [], stamped = [], splitUk = false } = {}) => {
  const onClose = vi.fn();
  const marks = { stamped: new Set(stamped), ticked: new Set(ticked), onToggle: null, onPhotoStamped: null };
  const result = render(
    withProviders(
      <SplitUkProvider value={splitUk}>
        <LandmarkMarksContext.Provider value={marks}>
          <CelebrationDialog celebration={celebration} passportHref='/maps/map-1/passport' onClose={onClose} />
        </LandmarkMarksContext.Provider>
      </SplitUkProvider>,
    ),
  );
  const dialog = screen.getByRole('dialog');
  return { ...result, dialog, onClose };
};

const tick = (landmarkId, extra = {}) => ({ kind: 'landmark', landmarkId, stampedOn: '2026-11-24', photoUrl: null, newPlace: null, ...extra });

describe('CelebrationDialog', () => {
  beforeEach(() => vi.clearAllMocks());

  describe('a landmark', () => {
    it('is named by the landmark, says it’s stamped and how the country stands', () => {
      const { dialog } = open(tick('lm-eiffel', { newPlace: 'FR' }), { ticked: ['lm-louvre'] });
      expect(dialog.getAttribute('aria-modal')).toBe('true');
      expect(dialog.getAttribute('data-celebration')).toBe('landmark');
      expect(screen.getByRole('heading', { level: 2, name: 'Eiffel Tower' })).toBeTruthy();
      expect(dialog.textContent).toContain('Been here!');
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('Stamped in your passport. France is on your map now, with its own page.');
      // Itself and the Louvre, ticked before
      expect(dialog.querySelector('[data-celebration-progress]').textContent).toBe('Been to 2 of 3 landmarks in France.');
    });

    it('shows its model, and the passport’s own stamp for a tick: “Been here” in its frame, dated today', () => {
      const { dialog } = open(tick('lm-eiffel'));
      expect(dialog.querySelector('[data-celebration-model]').getAttribute('data-celebration-model')).toBe('eiffel-tower');
      const stamp = dialog.querySelector('[data-celebration-stamp]');
      expect(stamp.querySelector('[data-stamp-been-here]')).not.toBeNull();
      expect(stamp.textContent).toContain('EIFFEL TOWER');
      expect(stamp.textContent).toContain('24 NOV 2026');
      // Decorative: the words say it all
      expect(stamp.getAttribute('aria-hidden')).toBe('true');
      expect(dialog.querySelector('[data-celebration-stars]').getAttribute('aria-hidden')).toBe('true');
    });

    it('shows the model whose card the tick was on (a country’s own map), not the landmark’s own', () => {
      const { dialog } = open(tick('lm-eiffel', { modelId: 'arc-de-triomphe' }));
      expect(dialog.querySelector('[data-celebration-model]').getAttribute('data-celebration-model')).toBe('arc-de-triomphe');
      // Still the landmark's celebration: its name and stamp
      expect(screen.getByRole('heading', { level: 2, name: 'Eiffel Tower' })).toBeTruthy();
    });

    it('shows the landmark’s own model when the card’s model isn’t known', () => {
      const { dialog } = open(tick('lm-eiffel', { modelId: 'no-such-model' }));
      expect(dialog.querySelector('[data-celebration-model]').getAttribute('data-celebration-model')).toBe('eiffel-tower');
    });

    it('shows the map’s own photo where there’s no model, in the stamp too', () => {
      const { dialog } = open(tick('lm-louvre', { photoUrl: 'https://photos.example/p1.webp', stampedOn: '2019-05-02' }));
      expect(dialog.querySelector('[data-celebration-model]')).toBeNull();
      expect(dialog.querySelector('figure img').getAttribute('src')).toBe('https://photos.example/p1.webp');
      const stamp = dialog.querySelector('[data-celebration-stamp]');
      expect(stamp.querySelector('image').getAttribute('href')).toBe('https://photos.example/p1.webp');
      expect(stamp.querySelector('[data-stamp-been-here]')).toBeNull();
      expect(stamp.textContent).toContain('2 MAY 2019');
    });

    it('else the landmark’s photo from Wikimedia Commons, with the credit its licence asks for', () => {
      const { dialog } = open(tick('lm-chartres'));
      const links = [...dialog.querySelectorAll('figcaption a')];
      expect(links.map((a) => a.textContent)).toEqual(['A. Photographer', 'CC BY-SA 4.0']);
      expect(links[0].getAttribute('href')).toBe('https://commons.wikimedia.org/wiki/File:Chartres_1.jpg');
    });

    it('counts a UK landmark in its nation on a map that splits the UK', () => {
      const { dialog } = open(tick('lm-big-ben'), { splitUk: true });
      expect(dialog.querySelector('[data-celebration-progress]').textContent).toBe('Been to 1 of 1 landmarks in England.');
    });
  });

  describe('a country', () => {
    const visit = (extra = {}) => ({ kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: null, ...extra });

    // 24 Nov 2026, the user's wishes: "You visited France!", and the words name it
    it('says you visited it, with its page, entry stamp and landmarks to collect', () => {
      const { dialog } = open(visit());
      expect(dialog.getAttribute('data-celebration')).toBe('country');
      expect(screen.getByRole('heading', { level: 2, name: 'You visited France!' })).toBeTruthy();
      expect(dialog.textContent).not.toContain('Visited!');
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe(
        'France now has its own page in your passport, with its entry stamp. Add the day you first went on its ticket, and the stamp is dated.',
      );
      const stamp = dialog.querySelector('[data-celebration-stamp]');
      expect(stamp.textContent).toContain('ADMITTED');
      expect(stamp.textContent).toContain('DATE NOT KNOWN');
      expect(dialog.querySelector('[data-celebration-progress]').textContent).toBe(
        '3 landmarks to collect there: tick the ones you’ve seen on its ticket.',
      );
    });

    it('draws its outline, in its own colour, above its models, the tallest first', () => {
      const { dialog } = open(visit());
      const outline = dialog.querySelector('[data-celebration-outline="FR"]');
      expect(outline.tagName.toLowerCase()).toBe('svg');
      // As the map draws it: its pastel (France's is the first), and its code for a map design's colour
      expect(outline.querySelector('g[data-code="FR"]').getAttribute('class')).toContain('fill-map-visit-1');
      expect(outline.querySelectorAll('path').length).toBeGreaterThan(0);
      expect(dialog.querySelector('[data-celebration-poster]')).toBeNull();
      // The outline comes first, the models under it
      const models = [...dialog.querySelectorAll('[data-celebration-model]')];
      expect(models.map((img) => img.getAttribute('data-celebration-model'))).toHaveLength(3);
      expect(models[0].getAttribute('data-celebration-model')).toBe('eiffel-tower');
      expect(outline.compareDocumentPosition(models[0]) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    });

    it('says you lived in it, with a residence stamp dated with the first visit', () => {
      const { dialog } = open(visit({ status: 'LIVED', firstVisitedOn: '2016-08-01' }), { ticked: ['lm-louvre'] });
      expect(screen.getByRole('heading', { level: 2, name: 'You lived in France!' })).toBeTruthy();
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('France now has its own page in your passport, with its residence stamp.');
      const stamp = dialog.querySelector('[data-celebration-stamp]');
      expect(stamp.textContent).toContain('RESIDENT');
      expect(stamp.textContent).toContain('1 AUG 2016');
      expect(dialog.querySelector('[data-celebration-progress]').textContent).toBe('Been to 1 of its 3 landmarks: tick the others you’ve seen on its ticket.');
    });

    it('gives a place with no outline or models its placeholder card', () => {
      const { dialog } = open(visit({ code: 'XN' }));
      expect(screen.getByRole('heading', { level: 2, name: 'You visited the North Pole!' })).toBeTruthy();
      expect(dialog.querySelector('[data-celebration-outline]')).toBeNull();
      expect(dialog.querySelector('[data-celebration-poster]')).not.toBeNull();
      expect(dialog.querySelector('[data-celebration-model]')).toBeNull();
      expect(dialog.querySelector('[data-celebration-progress]')).toBeNull();
    });
  });

  // Life's One Shots (24 Nov 2026): no passport stamp yet (the user: nothing in the passport)
  describe('a One Shot', () => {
    const shot = (extra = {}) => ({ kind: 'oneShot', itemKey: 'northern-lights', seenOn: '2023-02-14', datePrecision: 'DAY', countryCode: 'NO', photoUrl: null, ...extra });

    it('is named by the item, says it’s ticked and how far along its list is', () => {
      const { dialog } = open(shot());
      expect(dialog.getAttribute('data-celebration')).toBe('oneShot');
      expect(screen.getByRole('heading', { level: 2, name: 'Northern lights' })).toBeTruthy();
      expect(dialog.textContent).toContain('Seen it!');
      // When and where (20 Dec 2026, the user's wish: its card "doesnt look great")
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('Seen 14 Feb 2023, in Norway.');
      expect(dialog.querySelector('[data-celebration-progress]').textContent).toBe('1 of 32 wonders ticked.');
      // Nothing of the passport's
      expect(dialog.querySelector('[data-celebration-stamp]')).toBeNull();
      expect(dialog.textContent).not.toMatch(/passport/i);
    });

    // 20 Dec 2026, the user's wish: a ticket, what it's from printed over its name, a gold rubber
    // stamp of its own, and how far along its list is as a bar under a dashed tear line
    it('is a ticket: its list printed with the close stamp, its own gold stamp, and a gold bar for its list', () => {
      const { dialog } = open(shot());
      const list = dialog.querySelector('[data-celebration-list]');
      expect(list.textContent).toBe('Life’s One Shots · Nature’s wonders');
      // The close stamp on the list's row
      expect(list.parentElement.querySelector('button').getAttribute('aria-label')).toBe('Close');
      expect(dialog.querySelectorAll('button[aria-label="Close"]')).toHaveLength(1);
      const stamp = dialog.querySelector('[data-celebration-one-shot-stamp]');
      expect(stamp.getAttribute('aria-hidden')).toBe('true');
      const svg = stamp.querySelector('[data-one-shot-stamp="WONDERS"]');
      expect([...svg.querySelectorAll('textPath')].map((t) => t.textContent)).toEqual(['LIFE’S ONE SHOTS', 'NATURE’S WONDERS']);
      expect(svg.querySelector('mask text').textContent).toBe('SEEN IT');
      const tally = dialog.querySelector('[data-celebration-tally]');
      expect(tally.className).toContain('border-dashed');
      const bar = tally.querySelector('[data-celebration-bar]');
      expect(bar.getAttribute('aria-hidden')).toBe('true');
      expect(bar.firstElementChild.style.width).toBe('3%');
    });

    it('says “Ticked in Life’s One Shots.” with no date or place, and a journey’s stamp says “Done it”', () => {
      const { dialog } = open(shot({ itemKey: 'trans-siberian', seenOn: null, datePrecision: null, countryCode: null }));
      expect(document.getElementById(dialog.getAttribute('aria-describedby')).textContent).toBe('Ticked in Life’s One Shots.');
      expect(dialog.querySelector('[data-one-shot-stamp="JOURNEYS"] mask text').textContent).toBe('DONE IT');
    });

    it('says “Done it!” for a journey, and shows the map’s own photo when the tick has one', () => {
      const { dialog } = open(shot({ itemKey: 'trans-siberian', photoUrl: 'https://photos.example/p1.webp' }));
      expect(dialog.textContent).toContain('Done it!');
      expect(dialog.querySelector('img').getAttribute('src')).toBe('https://photos.example/p1.webp');
    });

    // 19 Dec 2026, the user's report: the photo "should have a white border and not be hidden by
    // the blue container, there is space for both"
    it('shows its photo as a print in a white frame, in a box tall enough for it on a phone', () => {
      const { dialog } = open(shot({ photoUrl: 'https://photos.example/p1.webp' }));
      const print = dialog.querySelector('[data-celebration-print]');
      expect(print.className).toContain('bg-photo-white');
      expect(print.className).not.toContain('bg-poster-cream');
      const box = dialog.querySelector('[data-celebration-picture]');
      expect(box.className).toMatch(/(^| )h-56( |$)/);
      expect(box.className).not.toMatch(/(^| )h-44( |$)/);
    });
  });

  // A bucket list item ticked off (10 Dec 2026, the user's wish): its photo, how far the list
  // is and the next reward, and a picture to share ("a special share option for I completed an item")
  describe('a bucket list item', () => {
    const done = (extra = {}) => ({ kind: 'bucket', itemId: 'b1', title: 'Ride a gondola in Venice', countryCode: 'IT', photoUrl: null, progress: { items: 8, done: 3 }, ...extra });
    const openWithShare = (celebration, onShare = vi.fn()) => {
      const onClose = vi.fn();
      render(
        withProviders(
          <SplitUkProvider value={false}>
            <LandmarkMarksContext.Provider value={{ stamped: new Set(), ticked: new Set(), onToggle: null, onPhotoStamped: null }}>
              <CelebrationDialog celebration={celebration} passportHref='/maps/map-1/passport' onShare={onShare} onClose={onClose} />
            </LandmarkMarksContext.Provider>
          </SplitUkProvider>,
        ),
      );
      return { dialog: screen.getByRole('dialog'), onShare, onClose };
    };

    it('is named by the thing, says it’s ticked off, how far the list is and what’s next', () => {
      const { dialog } = open(done());
      expect(dialog.getAttribute('data-celebration')).toBe('bucket');
      expect(screen.getByRole('heading', { level: 2, name: 'Ride a gondola in Venice' })).toBeTruthy();
      expect(dialog.textContent).toContain('Ticked off!');
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('Ticked off your bucket list.');
      expect(dialog.querySelector('[data-celebration-progress]').textContent).toBe('3 of 8 done.');
      // Nothing of the passport's
      expect(dialog.querySelector('[data-celebration-stamp]')).toBeNull();
      expect(screen.queryByRole('link', { name: 'Open passport' })).toBeNull();
    });

    // 21 Dec 2026, the user's report and wish: it showed the country's three tallest models, which
    // had nothing to do with the thing ticked off. Only what's its own now, in any combination:
    // the outline of where it was done (always, the user's choice), its landmark's model, its photo
    describe('its picture: only what’s its own', () => {
      const PHOTO = 'https://photos.example/gondola.webp';
      const pictureOf = (dialog) => dialog.querySelector('[data-bucket-picture]');
      const modelsIn = (dialog) => [...dialog.querySelectorAll('[data-celebration-model]')].map((img) => img.getAttribute('data-celebration-model'));

      it('is the outline of where it was done alone, never the country’s own models', () => {
        const { dialog } = open(done({ countryCode: 'FR' }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline');
        expect(dialog.querySelector('[data-celebration-outline="FR"]')).not.toBeNull();
        // France has models of its own (a country's celebration shows three): none here
        expect(modelsIn(dialog)).toEqual([]);
        expect(dialog.querySelector('[data-celebration-print]')).toBeNull();
      });

      it('puts its landmark’s model in front of the outline, that model alone', () => {
        const { dialog } = open(done({ title: 'Kiss at the top of the Eiffel Tower', countryCode: 'FR', landmarkId: 'lm-eiffel' }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline model');
        expect(modelsIn(dialog)).toEqual(['eiffel-tower']);
        const outline = dialog.querySelector('[data-celebration-outline="FR"]');
        // In front: after the outline
        expect(outline.compareDocumentPosition(dialog.querySelector('[data-celebration-model]')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      });

      it('shows the outline alone when its landmark has no model yet', () => {
        const { dialog } = open(done({ countryCode: 'FR', landmarkId: 'lm-chartres' }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline');
        expect(modelsIn(dialog)).toEqual([]);
      });

      it('puts its photo as a print beside the outline', () => {
        const { dialog } = open(done({ photoUrl: PHOTO }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline photo');
        expect(dialog.querySelector('[data-celebration-outline="IT"]')).not.toBeNull();
        const print = dialog.querySelector('[data-celebration-print]');
        expect(print.className).toContain('bg-photo-white');
        expect(print.querySelector('img').getAttribute('src')).toBe(PHOTO);
        expect(modelsIn(dialog)).toEqual([]);
      });

      it('shows all three together: the outline, the photo beside it and the model in front', () => {
        const { dialog } = open(done({ countryCode: 'FR', landmarkId: 'lm-eiffel', photoUrl: PHOTO }));
        expect(pictureOf(dialog).getAttribute('data-bucket-picture')).toBe('outline model photo');
        const outline = dialog.querySelector('[data-celebration-outline="FR"]');
        const print = dialog.querySelector('[data-celebration-print]');
        const model = dialog.querySelector('[data-celebration-model]');
        expect(modelsIn(dialog)).toEqual(['eiffel-tower']);
        expect(outline.compareDocumentPosition(print) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
        expect(print.compareDocumentPosition(model) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      });

      it('with no place, shows the model and photo it has, else the big print, else the list’s mark', () => {
        const both = open(done({ countryCode: null, landmarkId: 'lm-eiffel', photoUrl: PHOTO }));
        expect(pictureOf(both.dialog).getAttribute('data-bucket-picture')).toBe('model photo');
        expect(both.dialog.querySelector('[data-celebration-outline]')).toBeNull();
        both.unmount();
        const photo = open(done({ countryCode: null, photoUrl: PHOTO }));
        expect(pictureOf(photo.dialog).getAttribute('data-bucket-picture')).toBe('photo');
        expect(photo.dialog.querySelector('[data-celebration-picture] img').getAttribute('src')).toBe(PHOTO);
        photo.unmount();
        const nowhere = open(done({ countryCode: null }));
        expect(pictureOf(nowhere.dialog).getAttribute('data-bucket-picture')).toBe('');
        expect(nowhere.dialog.querySelector('[data-celebration-picture] svg')).toBeTruthy();
        expect(nowhere.dialog.querySelector('[data-celebration-picture] img')).toBeNull();
      });
    });

    it('shares a picture of it beside “Carry on”, only when it can', () => {
      const { onShare, onClose } = openWithShare(done());
      fireEvent.click(screen.getByRole('button', { name: 'Share a picture' }));
      expect(onShare).toHaveBeenCalledTimes(1);
      fireEvent.click(screen.getByRole('button', { name: 'Carry on' }));
      expect(onClose).toHaveBeenCalledTimes(1);
    });

    it('has no share without one to make it (a share link’s viewer)', () => {
      open(done());
      expect(screen.queryByRole('button', { name: 'Share a picture' })).toBeNull();
      expect(screen.getByRole('button', { name: 'Carry on' })).toBeTruthy();
    });
  });

  // 15 Dec 2026, the user's wish: "after completing all the items from a country to visit ... we
  // should have another animation after the first animation saying you completed a country. well
  // done. share"
  describe('a place completed', () => {
    const complete = (extra = {}) => ({ kind: 'complete', code: 'FR', total: 3, ...extra });
    const openWithShare = (celebration, onShare = vi.fn()) => {
      const onClose = vi.fn();
      render(
        withProviders(
          <SplitUkProvider value={false}>
            <LandmarkMarksContext.Provider value={{ stamped: new Set(), ticked: new Set(), onToggle: null, onPhotoStamped: null }}>
              <CelebrationDialog celebration={celebration} passportHref='/maps/map-1/passport' onShare={onShare} onClose={onClose} />
            </LandmarkMarksContext.Provider>
          </SplitUkProvider>,
        ),
      );
      return { dialog: screen.getByRole('dialog'), onShare, onClose };
    };

    it('says well done, that you completed it, and how many landmarks are stamped', () => {
      const { dialog } = open(complete());
      expect(dialog.getAttribute('data-celebration')).toBe('complete');
      expect(screen.getByRole('heading', { level: 2, name: 'You completed France!' })).toBeTruthy();
      expect(dialog.textContent).toContain('Well done!');
      const text = document.getElementById(dialog.getAttribute('aria-describedby'));
      expect(text.textContent).toBe('All 3 of its landmarks are stamped in your passport: gold for France.');
      // Its words say how many: no "Been to 3 of 3" under them
      expect(dialog.querySelector('[data-celebration-progress]')).toBeNull();
    });

    it('draws its outline above its models, bursting its own way, and its gold medal comes down in the stamp’s place', () => {
      const { dialog } = open(complete());
      expect(dialog.querySelector('[data-celebration-outline="FR"]')).not.toBeNull();
      expect(dialog.querySelectorAll('[data-celebration-model]').length).toBeGreaterThan(0);
      const medal = dialog.querySelector('[data-celebration-medal]');
      expect(medal.getAttribute('data-celebration-medal')).toBe('gold');
      expect(medal.getAttribute('aria-hidden')).toBe('true');
      expect(medal.getAttribute('class')).toContain('motion-safe:animate-stamp-slam');
      // The site's gold medal on its ribbon (19 Dec 2026)
      expect(medal.querySelector('img[data-medal-art="gold"]').getAttribute('src')).toBe(medalUrl('gold', { ribbon: true }));
      // Beside the words, under the close stamp, with no passport stamp
      expect(screen.getByRole('button', { name: 'Close' }).parentElement.contains(medal)).toBe(true);
      expect(dialog.querySelector('[data-celebration-stamp]')).toBeNull();
      // Its stars aren't its visit's
      const starsOf = (seed) => burstStars(seed).map((star) => `${star.x}rem`);
      const drawn = [...dialog.querySelectorAll('[data-celebration-stars] > span')].map((star) => star.style.getPropertyValue('--star-x'));
      expect(drawn).toEqual(starsOf('complete-FR'));
      expect(drawn).not.toEqual(starsOf('FR'));
    });

    it('shares a picture beside “Carry on”, with no passport button', () => {
      const { onShare, onClose } = openWithShare(complete({ code: 'XE', total: 1 }));
      expect(screen.getByRole('heading', { level: 2, name: 'You completed England!' })).toBeTruthy();
      expect(screen.queryByRole('link', { name: 'Open passport' })).toBeNull();
      fireEvent.click(screen.getByRole('button', { name: 'Share a picture' }));
      expect(onShare).toHaveBeenCalledTimes(1);
      fireEvent.click(screen.getByRole('button', { name: 'Carry on' }));
      expect(onClose).toHaveBeenCalledTimes(1);
    });

    it('has no share without one to make it', () => {
      open(complete());
      expect(screen.queryByRole('button', { name: 'Share a picture' })).toBeNull();
      expect(screen.getByRole('button', { name: 'Carry on' })).toBeTruthy();
    });
  });

  describe('its controls', () => {
    it('opens on its close stamp, and goes to the passport or carries on', () => {
      const { dialog, onClose } = open(tick('lm-eiffel'));
      expect(document.activeElement).toBe(screen.getByRole('button', { name: 'Close' }));
      expect(screen.getByRole('link', { name: 'Open passport' }).getAttribute('href')).toBe('/maps/map-1/passport');
      fireEvent.click(screen.getByRole('button', { name: 'Carry on' }));
      expect(onClose).toHaveBeenCalledTimes(1);
      fireEvent.keyDown(document, { key: 'Escape' });
      expect(onClose).toHaveBeenCalledTimes(2);
      // A press on the dimmed page round it
      fireEvent.mouseDown(dialog.parentElement);
      expect(onClose).toHaveBeenCalledTimes(3);
      fireEvent.mouseDown(dialog);
      expect(onClose).toHaveBeenCalledTimes(3);
    });

    // 24 Nov 2026, the user's report: the stamp, waiting at 2.4× its size to come down, gave the
    // ticket a sideways scrollbar as it opened
    // 25 Nov 2026, the user's wish: "there should be no scrollbars on any of this"
    it('never scrolls its words, so the stamp coming down gives it no scrollbar either way', () => {
      const { dialog } = open(tick('lm-eiffel'));
      const body = dialog.querySelector('[data-celebration-body]');
      expect(body.getAttribute('class')).not.toMatch(/overflow-(?:[xy]-)?(?:auto|scroll)/);
      expect(body.contains(dialog.querySelector('[data-celebration-stamp]'))).toBe(true);
      // The ticket round it cuts off what passes its edge, with no bar
      expect(body.parentElement.getAttribute('class')).toContain('overflow-hidden');
    });

    // 25 Nov 2026, the user's wish: a country's close stamp stood on a row of its own above its words
    it('puts the close stamp beside the words, the passport stamp under it, with no row of its own', () => {
      for (const celebration of [{ kind: 'country', code: 'AU', status: 'VISITED', firstVisitedOn: '2026-11-25' }, tick('lm-eiffel')]) {
        const { dialog, unmount } = open(celebration);
        const close = screen.getByRole('button', { name: 'Close' });
        const heading = dialog.querySelector('h2');
        // The words' column and the close stamp's are the two columns of one row
        const row = heading.closest('[data-celebration-body] > div');
        expect(row.contains(close)).toBe(true);
        expect(close.parentElement.contains(dialog.querySelector('[data-celebration-stamp]'))).toBe(true);
        expect(close.compareDocumentPosition(dialog.querySelector('[data-celebration-stamp]')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
        unmount();
      }
    });

    // 24 Nov 2026, the user's report: tilted, the stamp's top corner rose past the words' edge
    it('gives the stamp room above it for its tilt', () => {
      const { dialog } = open(tick('lm-eiffel'));
      expect(dialog.querySelector('[data-celebration-stamp]').getAttribute('class').split(/\s+/)).toContain('pt-3');
    });

    // 4 Dec 2026, the user's wishes: on a wide screen the picture stands beside the ticket, its
    // stars never behind it, both 20% bigger where the screen has room (the layout itself is
    // measured in celebration.spec.js)
    it('sets the picture beside the ticket on a wide screen, its column holding every star', () => {
      const { dialog } = open({ kind: 'country', code: 'CN', status: 'VISITED', firstVisitedOn: '2026-12-04' });
      const classes = dialog.getAttribute('class').split(/\s+/);
      expect(classes).toContain('lg:nophone:grid-cols-[30rem_24rem]');
      expect(classes).toContain('min-[70rem]:nophone:[zoom:1.2]');
      // The picture first, then the ticket
      const [picture, ticket] = dialog.children;
      expect(picture.hasAttribute('data-celebration-picture')).toBe(true);
      expect(ticket.hasAttribute('data-celebration-ticket')).toBe(true);
      // Every place's burst inside the 30rem column: no star's edge past 15rem from its middle
      const reach = Math.max(
        ...['CN', 'FR', 'XN', 'lm-eiffel', 'lm-big-ben', 'big-five', 'equator'].flatMap((seed) =>
          burstStars(seed).map((star) => Math.hypot(star.x, star.y) + star.size / 2),
        ),
      );
      expect(reach).toBeLessThanOrEqual(15);
    });

    // 24 Nov 2026, the user's wish: no box to turn them off (Settings, Help, has the switch)
    it('has no box to turn it off, a country’s or a landmark’s', () => {
      const { dialog, unmount } = open(tick('lm-eiffel'));
      expect(dialog.querySelector('input[type="checkbox"]')).toBeNull();
      expect(dialog.textContent).not.toContain('Don’t show these again');
      unmount();
      const country = open({ kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: '2026-11-24' });
      expect(country.dialog.querySelector('input[type="checkbox"]')).toBeNull();
      expect(screen.getByRole('link', { name: 'Open passport' })).toBeTruthy();
    });
  });

  // The photo scan (22 Dec 2026, the user’s wish): a country it adds plays its celebration, with
  // no way to the passport (leaving would lose the scan) and “Skip the other N” while more wait
  describe('off the map page', () => {
    const country = { kind: 'country', code: 'FR', status: 'VISITED', firstVisitedOn: '2015-03-12' };
    const show = (props) => {
      const onClose = vi.fn();
      const onSkipRest = vi.fn();
      render(withProviders(<CelebrationDialog celebration={country} onClose={onClose} onSkipRest={onSkipRest} {...props} />));
      return { onClose, onSkipRest };
    };

    it('has no passport button without a way there', () => {
      show({ passportHref: null });
      expect(screen.queryByRole('link', { name: 'Open passport' })).toBeNull();
      expect(screen.getByRole('button', { name: 'Carry on' })).toBeTruthy();
    });

    it('offers to skip the ones waiting behind it', () => {
      const { onSkipRest, onClose } = show({ passportHref: null, waiting: 4 });
      expect(document.querySelector('[data-celebration-skip]').getAttribute('data-celebration-skip')).toBe('4');
      fireEvent.click(screen.getByRole('button', { name: 'Skip the other 4' }));
      expect(onSkipRest).toHaveBeenCalledTimes(1);
      expect(onClose).not.toHaveBeenCalled();
    });

    it('offers no skip with nothing waiting', () => {
      show({ passportHref: null, waiting: 0 });
      expect(document.querySelector('[data-celebration-skip]')).toBeNull();
    });
  });
});
