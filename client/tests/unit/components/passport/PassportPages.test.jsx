import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import PassportLeaf from '@/components/passport/PassportLeaf';
import PassportBackPage from '@/components/passport/PassportBackPage';
import PassportPhotoPage from '@/components/passport/PassportPhotoPage';
import PassportCover from '@/components/passport/PassportCover';
import { CONTINENT_TOTAL, SPECIAL_PLACE_TOTAL } from '@/utils/map/specialPlaces';

// The figure a stats tile shows, by its label
const tile = (label) => screen.getByText(label).closest('div').querySelector('dd').textContent;

describe('PassportLeaf', () => {
  it('is a section named by its page’s heading, with the running head and its number', () => {
    const { container } = render(
      <PassportLeaf pageNumber={4} labelledBy='page-heading'>
        <h2 id='page-heading'>Italy</h2>
        <p>Stamps go here</p>
      </PassportLeaf>,
    );
    const section = container.querySelector('section');
    expect(section.getAttribute('aria-labelledby')).toBe('page-heading');
    expect(section.className).toContain('passport-pages');
    expect(screen.getByText('Stamps go here')).toBeTruthy();
    // The number at the foot, read as "Page 4"
    const foot = section.lastElementChild.previousElementSibling;
    expect(foot.textContent).toBe('Page 4');
    // The running head is the site's name, decoration only
    const head = section.firstElementChild;
    expect(head.getAttribute('aria-hidden')).toBe('true');
    expect(head.textContent).toContain('My Planet View');
    // The fold down the middle, drawn on wide screens
    expect(section.querySelector('.passport-fold').getAttribute('aria-hidden')).toBe('true');
  });
});

describe('PassportBackPage', () => {
  const totals = { countries: 12, continents: 4, specialPlaces: 1, regions: 0, landmarks: 9, unesco: 5 };

  it('shows the passport’s totals, the continents and special places out of how many there are', () => {
    const { container } = render(<PassportBackPage totals={totals} hasVisas pageNumber={9} headingId='totals' />);
    expect(screen.getByText('Totals').id).toBe('totals');
    expect(container.querySelector('section').getAttribute('aria-labelledby')).toBe('totals');
    expect(tile('Countries')).toBe('12');
    expect(tile('Continents')).toBe(`4 of ${CONTINENT_TOTAL}`);
    expect(tile('Special places')).toBe(`1 of ${SPECIAL_PLACE_TOTAL}`);
    expect(tile('Landmarks stamped')).toBe('9');
    expect(tile('UNESCO sites')).toBe('5');
    expect(container.querySelector('section').querySelector(':scope > p:last-of-type').textContent).toBe('Page 9');
  });

  it('shows regions only once there is one', () => {
    render(<PassportBackPage totals={totals} hasVisas pageNumber={9} headingId='totals' />);
    expect(screen.queryByText('Regions')).toBeNull();
    render(<PassportBackPage totals={{ ...totals, regions: 2 }} hasVisas pageNumber={9} headingId='totals-2' />);
    expect(tile('Regions')).toBe('2');
  });

  it('explains how stamps work, and says when there are no visa pages yet', () => {
    const { rerender } = render(<PassportBackPage totals={totals} hasVisas pageNumber={3} headingId='totals' />);
    const how = screen.getByText('How stamps work').closest('section');
    expect(how.getAttribute('aria-labelledby')).toBe('totals-how');
    expect(how.textContent).not.toContain('No visa pages yet.');
    expect(how.textContent).toContain('no photo, no stamp');
    rerender(<PassportBackPage totals={totals} hasVisas={false} pageNumber={3} headingId='totals' />);
    expect(screen.getByText('How stamps work').closest('section').textContent).toContain('No visa pages yet. A country gets its page');
  });
});

describe('PassportPhotoPage', () => {
  const travellers = [
    { id: 't1', name: 'Charlie Reid', birthCountryCode: 'GB', favouriteCountryCode: 'JP' },
    { id: 't2', name: 'Alex', birthCountryCode: null, favouriteCountryCode: null },
  ];

  it('lays out each traveller as a passport’s holder', () => {
    const { container } = render(<PassportPhotoPage travellers={travellers} pageNumber={2} headingId='travellers' />);
    // Named for screen readers, never shown (27 Nov 2026, the user's wish)
    const heading = screen.getByText('Travellers');
    expect(heading.id).toBe('travellers');
    expect(heading.tagName).toBe('H2');
    expect(heading.className).toBe('sr-only');
    const [charlie, alex] = container.querySelectorAll('li');
    expect(within(charlie).getByText('CR').getAttribute('aria-hidden')).toBe('true');
    expect(within(charlie).getByText('Charlie Reid', { selector: 'dd' })).toBeTruthy();
    // No drawn signature yet: the name, in handwriting
    expect(within(charlie).getByText('Charlie Reid', { selector: '[data-signature]' })).toBeTruthy();
    expect(within(charlie).getByText('United Kingdom')).toBeTruthy();
    expect(within(charlie).getByText('Japan')).toBeTruthy();
    expect(within(alex).getByText('A')).toBeTruthy();
    // No last name, nationality, birthplace, home (each their own, 11 Dec 2026) or favourite country
    expect(within(alex).getAllByText('Not given').length).toBe(5);
  });

  // 27 Nov 2026, the user's wish: "Passport needs first name last name"
  it('names each traveller as a passport does: surname, then given names', () => {
    const named = [{ ...travellers[0], name: 'Charlie', lastName: 'Reid' }, travellers[1]];
    const { container } = render(<PassportPhotoPage travellers={named} pageNumber={2} headingId='travellers' />);
    const [charlie, alex] = container.querySelectorAll('li');
    const labels = [...charlie.querySelectorAll('[data-beside-photo] dt')].map((dt) => dt.textContent);
    expect(labels.slice(0, 2)).toEqual(['Surname', 'Given names']);
    expect(charlie.querySelector('[data-passport-surname]').textContent).toBe('Reid');
    expect(charlie.querySelector('[data-passport-given-names]').textContent).toBe('Charlie');
    // The initials and the handwritten signature take the whole name
    expect(within(charlie).getByText('CR').getAttribute('aria-hidden')).toBe('true');
    expect(within(charlie).getByText('Charlie Reid', { selector: '[data-signature]' })).toBeTruthy();
    expect(alex.querySelector('[data-passport-surname]').textContent).toBe('Not given');
    expect(alex.querySelector('[data-passport-given-names]').textContent).toBe('Alex');
    // The machine-readable line, surname first
    expect(container.querySelector('p.font-mono').textContent).toBe('P<MPV<<REID<<CHARLIE<<ALEX'.padEnd(44, '<'));
  });

  // 27 Nov 2026, the user's wish: "Passport also needs nationality"
  it('gives each traveller’s nationality after their names, or "Not given"', () => {
    const withNationality = [{ ...travellers[0], nationalityCode: 'IE' }, travellers[1]];
    const { container } = render(<PassportPhotoPage travellers={withNationality} pageNumber={2} headingId='travellers' />);
    const [charlie, alex] = container.querySelectorAll('li');
    const labels = [...charlie.querySelectorAll('[data-beside-photo] dt')].map((dt) => dt.textContent);
    expect(labels.slice(0, 3)).toEqual(['Surname', 'Given names', 'Nationality']);
    expect(charlie.querySelector('[data-passport-nationality]').textContent).toBe('Ireland');
    expect(alex.querySelector('[data-passport-nationality]').textContent).toBe('Not given');
  });

  // 24 Nov 2026, the user's wish: the 3:4 box stopped a line short of the details; 27 Nov 2026,
  // the user's wish: the box was a thin 6rem strip with room to spare on the right
  it('stretches each photo box to the full height of the details beside it, up to 10rem wide', () => {
    const { container } = render(<PassportPhotoPage travellers={travellers} pageNumber={2} headingId='travellers' />);
    for (const card of container.querySelectorAll('li')) {
      // Stretched in its row (no items-start), never shorter than 3:4: a box with a ratio is
      // placed at the start of its cell unless it's told to stretch
      expect(card.className).not.toContain('items-start');
      const photo = card.querySelector('[data-passport-photo]');
      expect(photo.className).toContain('aspect-[3/4]');
      expect(photo.className).toContain('place-self-stretch');
      // Up to 10rem, the details kept 7rem, so a country's name stays on one line
      expect(photo.parentElement.className).toContain('grid-cols-[minmax(0,10rem)_minmax(7rem,1fr)]');
    }
  });

  it('prints the machine-readable line from the names, 44 characters long', () => {
    const { container } = render(<PassportPhotoPage travellers={travellers} pageNumber={2} headingId='travellers' />);
    const line = container.querySelector('p.font-mono');
    expect(line.getAttribute('aria-hidden')).toBe('true');
    expect(line.textContent).toBe('P<MPV<<CHARLIE<REID<<ALEX'.padEnd(44, '<'));
    expect(line.textContent.length).toBe(44);
    // On one line, cut off at the page's edge (11 Dec 2026, the user's report: its last "<<"
    // wrapped onto a line of their own)
    expect(line.className).toContain('whitespace-nowrap');
    expect(line.className).toContain('overflow-hidden');
  });

  // 25 Nov 2026, the user's wish: "improve passport page for user avatars and info"
  describe('photos, details and signatures', () => {
    const CHARLIE = {
      id: 'trav-test',
      name: 'Charlie Reid',
      birthCountryCode: 'GB',
      favouriteCountryCode: 'JP',
      homeCountryCode: 'GB',
      birthDate: '1990-01-14',
      issuedOn: '2026-08-27',
      travellingSince: '2014-05-01',
      photo: { source: 'MAP', photoId: 'p1', url: '/me.jpg', focusX: 0.25, focusY: 0.4, zoom: 2 },
      signature: 'M10 50L40 30L70 60',
    };
    const card = (container) => container.querySelector('[data-passport-traveller="trav-test"]');
    const detail = (root, label) => [...root.querySelectorAll('dt')].find((dt) => dt.textContent === label)?.nextElementSibling?.textContent;

    it('shows the photo cropped, every detail, and the signature drawn', () => {
      const { container } = render(<PassportPhotoPage travellers={[CHARLIE]} pageNumber={2} headingId='travellers' />);
      const img = card(container).querySelector('[data-passport-photo="MAP"] img');
      expect(img.getAttribute('src')).toBe('/me.jpg');
      expect(img.style.objectPosition).toBe('25% 40%');
      expect(img.style.transform).toBe('scale(2)');
      expect(detail(card(container), 'Date of birth')).toBe('14 Jan 1990');
      expect(detail(card(container), 'Born in')).toBe('United Kingdom');
      expect(detail(card(container), 'Home')).toBe('United Kingdom');
      expect(detail(card(container), 'Favourite country')).toBe('Japan');
      expect(detail(card(container), 'Travelling since')).toBe('2014');
      expect(detail(card(container), 'Date of issue')).toBe('27 Aug 2026');
      expect(detail(card(container), 'Passport no.')).toMatch(/^MP\d{7}$/);
      expect(screen.getByRole('img', { name: 'Charlie Reid’s signature' }).querySelector('path').getAttribute('d')).toBe('M10 50L40 30L70 60');
    });

    it('leaves out what it doesn’t know, writes the name for a signature, and shows an account’s picture as it is', () => {
      const plain = { id: 'trav-alex', name: 'Alex', birthCountryCode: null, favouriteCountryCode: null, photo: { source: 'ACCOUNT', url: '/alex.webp', focusX: 0.5, focusY: 0.5, zoom: 1 }, signature: null };
      const { container } = render(<PassportPhotoPage travellers={[plain]} pageNumber={2} headingId='travellers' />);
      const li = container.querySelector('li');
      expect([...li.querySelectorAll('dt')].map((dt) => dt.textContent)).toEqual(['Surname', 'Given names', 'Nationality', 'Born in', 'Home', 'Favourite country', 'Passport no.']);
      expect(detail(li, 'Home')).toBe('Not given');
      expect(li.querySelector('[data-passport-photo="ACCOUNT"] img').getAttribute('src')).toBe('/alex.webp');
      expect(li.querySelector('[data-signature="name"]').textContent).toBe('Alex');
      expect(li.querySelector('[data-signature="name"]').className).toContain('font-signature');
    });

    it('offers an editor the photo and the signature, locked until the address is verified', () => {
      const onEditPhoto = vi.fn();
      const onEditSignature = vi.fn();
      const { rerender } = render(
        <PassportPhotoPage travellers={[travellers[1]]} pageNumber={2} headingId='travellers' onEditPhoto={onEditPhoto} onEditSignature={onEditSignature} />,
      );
      // Alex has neither yet; each button names who it's for
      fireEvent.click(screen.getByText('Choose a photo').closest('button'));
      expect(onEditPhoto).toHaveBeenCalledWith(travellers[1]);
      fireEvent.click(screen.getByText('Sign').closest('button'));
      expect(onEditSignature).toHaveBeenCalledWith(travellers[1]);
      expect(screen.getByText('Choose a photo').closest('button').textContent).toBe('Choose a photo of Alex');
      expect(screen.getByText('Sign').closest('button').textContent).toBe('Sign as Alex');
      // A little camera button on the photo opens the same dialog (11 Dec 2026, the user's wish)
      fireEvent.click(screen.getByLabelText('Add Alex’s passport photo'));
      expect(onEditPhoto).toHaveBeenLastCalledWith(travellers[1]);
      rerender(
        <PassportPhotoPage travellers={[travellers[1]]} pageNumber={2} headingId='travellers' onEditPhoto={onEditPhoto} onEditSignature={onEditSignature} locked />,
      );
      expect(screen.getByText('Choose a photo').closest('button').disabled).toBe(true);
      expect(screen.getByLabelText('Add Alex’s passport photo').disabled).toBe(true);
      expect(screen.getByText('Verify your email address to add photos and signatures.')).toBeTruthy();
    });

    // 11 Dec 2026, the user's wish: "once i have uploaded a photo and signed the buttons should be
    // hidden forever, so the passport looks like a real passport. same with the photo icon"
    it('takes each button away once it’s done: the photo’s and its camera, then the signature’s', () => {
      const props = { pageNumber: 2, headingId: 'travellers', onEditPhoto: vi.fn(), onEditSignature: vi.fn(), locked: true };
      const signedOnly = { ...travellers[1], signature: 'M1 1L9 9' };
      const photoOnly = { ...travellers[1], id: 'trav-p', photo: CHARLIE.photo };
      const { container, rerender } = render(<PassportPhotoPage travellers={[signedOnly, photoOnly]} {...props} />);
      const [signedCard, photoCard] = container.querySelectorAll('li');
      expect(signedCard.querySelector('[data-passport-actions]').textContent).toBe('Choose a photo of Alex');
      expect(signedCard.querySelector('[data-portrait-camera]')).toBeTruthy();
      expect(photoCard.querySelector('[data-passport-actions]').textContent).toBe('Sign as Alex');
      expect(photoCard.querySelector('[data-portrait-camera]')).toBeNull();
      // Both done: nothing to press, nothing to say about verifying
      rerender(<PassportPhotoPage travellers={[CHARLIE]} {...props} />);
      expect(container.querySelector('[data-passport-actions]')).toBeNull();
      expect(container.querySelector('[data-portrait-camera]')).toBeNull();
      expect(screen.queryByText('Verify your email address to add photos and signatures.')).toBeNull();
      // An account's picture isn't a passport photo of their own: still to add
      rerender(<PassportPhotoPage travellers={[{ ...CHARLIE, photo: { source: 'ACCOUNT', url: '/a.webp' } }]} {...props} />);
      expect(container.querySelector('[data-passport-actions]').textContent).toBe('Choose a photo of Charlie Reid');
    });

    // 11 Dec 2026, the user's wish: the buttons at the foot of each box, level on a spread
    it('keeps the buttons in the box’s last row, which takes what’s spare, at its foot', () => {
      const { container } = render(
        <PassportPhotoPage travellers={[{ ...travellers[1], signature: 'M1 1L9 9' }, travellers[1]]} pageNumber={2} headingId='travellers' onEditPhoto={vi.fn()} onEditSignature={vi.fn()} />,
      );
      for (const card of container.querySelectorAll('li')) {
        expect(card.className).toContain('grid-rows-[auto_auto_auto_1fr]');
        expect(card.querySelector('[data-passport-actions]').className).toContain('self-end');
      }
    });

    it('gives a box with nothing to press no empty last row (a viewer, or both done)', () => {
      const { container } = render(<PassportPhotoPage travellers={[CHARLIE]} pageNumber={2} headingId='travellers' onEditPhoto={vi.fn()} onEditSignature={vi.fn()} />);
      const card = container.querySelector('li');
      expect(card.className).toContain('content-start');
      expect(card.className).not.toContain('grid-rows-');
    });

    it('offers nothing to change without the editors’ handlers (viewers, share links)', () => {
      render(<PassportPhotoPage travellers={[CHARLIE]} pageNumber={2} headingId='travellers' />);
      expect(screen.queryByText('Change the photo')).toBeNull();
      expect(screen.queryByText('Sign again')).toBeNull();
      expect(document.querySelector('[data-portrait-camera]')).toBeNull();
    });

    // 11 Dec 2026, the user's report: Home was the map's, else the owner's birthplace, the same for everyone
    it('gives each traveller their own home, never their birthplace', () => {
      const gigie = { id: 'trav-g', name: 'Gigie', birthCountryCode: 'PH', homeCountryCode: 'AU', photo: null, signature: null };
      const tom = { id: 'trav-t', name: 'Tom', birthCountryCode: 'AF', homeCountryCode: null, photo: null, signature: null };
      const { container } = render(<PassportPhotoPage travellers={[tom, gigie]} pageNumber={2} headingId='travellers' />);
      const [tomCard, gigieCard] = container.querySelectorAll('li');
      expect(detail(tomCard, 'Born in')).toBe('Afghanistan');
      expect(detail(tomCard, 'Home')).toBe('Not given');
      expect(detail(gigieCard, 'Home')).toBe('Australia');
    });

    // 11 Dec 2026, the user's wish: "i should also be allowed to upload one"
    it('shows a photo uploaded for it as a map photo is, cropped, with nothing to press', () => {
      const uploaded = { ...CHARLIE, photo: { source: 'UPLOAD', photoId: null, url: 'blob:me', focusX: 0.6, focusY: 0.5, zoom: 1.5 } };
      render(<PassportPhotoPage travellers={[uploaded]} pageNumber={2} headingId='travellers' onEditPhoto={vi.fn()} />);
      const img = document.querySelector('[data-passport-photo="UPLOAD"] img');
      expect(img.getAttribute('src')).toBe('blob:me');
      expect(img.style.transform).toBe('scale(1.5)');
      expect(screen.queryByText('Choose a photo')).toBeNull();
      expect(document.querySelector('[data-portrait-camera]')).toBeNull();
    });
  });

  it('says when the map has no travellers yet', () => {
    const { container } = render(<PassportPhotoPage travellers={[]} pageNumber={2} headingId='travellers' />);
    expect(screen.getByText('No travellers on this map yet.')).toBeTruthy();
    expect(container.querySelector('p.font-mono')).toBeNull();
  });
});

describe('PassportCover', () => {
  const cover = (map) => render(<PassportCover map={map} headingId='cover' />).container.querySelector('section');

  it('is Economy’s burgundy cover by default, with the map’s name and the class', () => {
    const section = cover({ name: 'Charlie & Alex’s travels', plan: null });
    expect(section.getAttribute('data-cover')).toBe('FREE');
    expect(section.getAttribute('aria-labelledby')).toBe('cover');
    expect(within(section).getByText('Passport').id).toBe('cover');
    expect(within(section).getByText('Charlie & Alex’s travels')).toBeTruthy();
    expect(within(section).getByText('Economy')).toBeTruthy();
    expect(within(section).getByText('My Planet View')).toBeTruthy();
    // No frame on Economy
    expect(section.querySelector('.foil-raise.border-2')).toBeNull();
    expect(section.querySelector('[class*="border-[var(--cover-shade)]"]')).toBeNull();
  });

  it('presses a blind frame into Business Class', () => {
    const section = cover({ name: 'Map', plan: { id: 'REGULAR' } });
    expect(section.getAttribute('data-cover')).toBe('REGULAR');
    expect(within(section).getByText('Business Class')).toBeTruthy();
    expect(section.querySelector('[class*="border-[var(--cover-shade)]"]')).not.toBeNull();
  });

  it('stamps a foil frame on First Class', () => {
    const section = cover({ name: 'Map', plan: { id: 'PREMIUM' } });
    expect(within(section).getByText('First Class')).toBeTruthy();
    expect(section.querySelector('span.foil-raise.border-2')).not.toBeNull();
  });

  // One passport per map, everyone in it (29 Nov 2026): always the map's name
  it('carries the map’s name', () => {
    const section = cover({ name: 'The Morgans', plan: null });
    expect(within(section).getByText('The Morgans')).toBeTruthy();
  });

  it('carries the crest and the e-passport mark as decoration', () => {
    const section = cover({ name: 'Map', plan: null });
    const svgs = section.querySelectorAll('svg');
    expect(svgs.length).toBe(2);
    svgs.forEach((svg) => expect(svg.getAttribute('aria-hidden')).toBe('true'));
  });
});
