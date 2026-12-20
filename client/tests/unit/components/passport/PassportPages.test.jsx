import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import PassportLeaf from '@/components/passport/PassportLeaf';
import PassportBackPage from '@/components/passport/PassportBackPage';
import PassportPhotoPage from '@/components/passport/PassportPhotoPage';
import PassportCover from '@/components/passport/PassportCover';
import { CONTINENT_TOTAL, SPECIAL_PLACE_TOTAL } from '@/utils/map/specialPlaces';
import { UN_MEMBER_TOTAL } from '@/utils/map/unMembers';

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
    // At full size: nothing drawn smaller or laid out for it
    const content = section.querySelector('[data-leaf-content]');
    expect(content.hasAttribute('data-page-zoom')).toBe(false);
    expect(content.getAttribute('style')).toBeNull();
    // Its content scrolls with no scrollbar on a touch screen (20 Dec 2026, the user's wish)
    const scroll = section.querySelector('[data-leaf-scroll]');
    expect(scroll.contains(content)).toBe(true);
    const classes = scroll.className.split(/\s+/);
    for (const part of ['overflow-y-auto', 'pointer-coarse:[scrollbar-width:none]', 'pointer-coarse:[&::-webkit-scrollbar]:hidden']) expect(classes).toContain(part);
  });

  // 19 Dec 2026, the user's wish: a phone's first page fits the screen, drawn smaller if need be
  it('draws its content smaller with a zoom, the running head and number at full size', () => {
    const { container } = render(
      <PassportLeaf pageNumber={2} labelledBy='page-heading' zoom={0.85}>
        <h2 id='page-heading'>Travellers</h2>
      </PassportLeaf>,
    );
    const section = container.querySelector('section');
    const content = section.querySelector('[data-leaf-content]');
    expect(content.getAttribute('data-page-zoom')).toBe('0.85');
    expect(content.style.zoom).toBe('0.85');
    expect(content.textContent).toBe('Travellers');
    expect(section.firstElementChild.closest('[data-page-zoom]')).toBeNull();
    expect(section.lastElementChild.previousElementSibling.closest('[data-page-zoom]')).toBeNull();
  });

  it('a hidden copy laid out for a zoom: as wide as the zoom gives it room for, at full size', () => {
    const { container } = render(
      <PassportLeaf pageNumber={2} labelledBy='page-heading' measureZoom={0.8}>
        <h2 id='page-heading'>Travellers</h2>
      </PassportLeaf>,
    );
    const content = container.querySelector('[data-leaf-content]');
    // 100% / 0.8, as the browser writes it
    expect(content.style.width).toBe('calc(125%)');
    expect(content.getAttribute('style')).not.toContain('zoom');
    expect(content.hasAttribute('data-page-zoom')).toBe(false);
  });
});

describe('PassportBackPage', () => {
  const totals = {
    countries: 12,
    continents: 4,
    specialPlaces: 1,
    regions: 0,
    landmarks: 9,
    unesco: 5,
    unCountries: 11,
    capitals: 6,
    flights: 1234,
    daysAway: 1520,
    distanceKm: 27349,
  };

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

  // 16 Dec 2026, the user's wish: more travel stats on the last page
  it('shows more travel stats: UN countries, capitals, flights, days away and the distance', () => {
    const { container } = render(<PassportBackPage totals={totals} hasVisas pageNumber={9} headingId='totals' />);
    expect(tile('UN countries')).toBe(`11 of ${UN_MEMBER_TOTAL}`);
    expect(tile('Capital cities')).toBe('6');
    expect(tile('Flights')).toBe('1,234');
    expect(tile('Days away')).toBe('1,520');
    // In kilometres unless the viewer's unit is miles, rounded as the statistics round it
    expect(tile('Km travelled')).toBe('27,300');
    // In the order they're drawn, after the totals that were there before
    expect([...container.querySelectorAll('[data-passport-totals] dt')].map((dt) => dt.textContent)).toEqual([
      'Countries',
      'Continents',
      'Special places',
      'Landmarks stamped',
      'UNESCO sites',
      'UN countries',
      'Capital cities',
      'Flights',
      'Days away',
      'Km travelled',
    ]);
  });

  it('gives the distance in miles when that’s the viewer’s unit', () => {
    render(<PassportBackPage totals={totals} hasVisas pageNumber={9} headingId='totals' distanceUnit='miles' />);
    expect(tile('Miles travelled')).toBe('17,000');
  });

  it('shows 0 for stats the passport has none of', () => {
    render(<PassportBackPage totals={{ countries: 0, continents: 0, specialPlaces: 0, regions: 0, landmarks: 0, unesco: 0 }} hasVisas={false} pageNumber={3} headingId='totals' />);
    expect(tile('UN countries')).toBe(`0 of ${UN_MEMBER_TOTAL}`);
    expect(tile('Capital cities')).toBe('0');
    expect(tile('Flights')).toBe('0');
    expect(tile('Days away')).toBe('0');
    expect(tile('Km travelled')).toBe('0');
  });

  it('presses the passport office’s own stamp under how stamps work, as decoration', () => {
    const { container } = render(<PassportBackPage totals={totals} hasVisas pageNumber={9} headingId='totals' />);
    const stamp = container.querySelector('[data-passport-office-stamp]');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.textContent).toContain('MY PLANET VIEW');
    expect(stamp.textContent).toContain('PASSPORT OFFICE');
    expect(stamp.textContent).toContain('OFFICIAL');
    // In the passport's blue (the contact page's is gold)
    expect(stamp.getAttribute('class')).toContain('text-colour7');
    // After the words about stamps, in the same column
    const how = screen.getByText('How stamps work').closest('section');
    expect(how.parentElement.contains(stamp)).toBe(true);
    expect(how.compareDocumentPosition(stamp) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    // Each stamp's words follow their own ring: no id shared by two stamps on the page
    const ids = [...container.querySelectorAll('[data-passport-office-stamp] [id]')].map((el) => el.id);
    expect(new Set(ids).size).toBe(ids.length);
    for (const textPath of stamp.querySelectorAll('textPath')) expect(ids).toContain(textPath.getAttribute('href').slice(1));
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

  // 17 Dec 2026, the user's pick for the passport's empty right-hand page
  describe('the bearer’s request', () => {
    const MAYA = { id: 't-maya', name: 'Maya', lastName: 'Lindqvist', birthCountryCode: 'SE', favouriteCountryCode: 'VN' };

    it('fills the right-hand page beside a lone traveller, on a wide screen only, naming them in full', () => {
      const { container } = render(<PassportPhotoPage travellers={[MAYA]} everyone={[MAYA]} bookNumber='157907046' pageNumber={2} headingId='travellers' />);
      const request = container.querySelector('[data-bearer-request]');
      const words = request.querySelector('[data-bearer-words]');
      expect(words.textContent).toBe(
        'My Planet View requests all those whom it may concern to let Maya Lindqvist wander freely, take far too many photos and come home with stories.',
      );
      // Hidden on a phone, where each traveller has a page alone
      const slot = request.parentElement;
      expect(slot.hasAttribute('data-bearer-slot')).toBe(true);
      expect(slot.className).toContain('hidden');
      expect(slot.className).toContain('md:block');
      // The spread's two columns: the traveller on the left, the request on the right
      const spread = slot.parentElement;
      expect(spread.className).toContain('md:grid-cols-2');
      expect(spread.firstElementChild.tagName).toBe('UL');
      expect(spread.firstElementChild.className).not.toContain('md:grid-cols-2');
      // Laid over a slot that adds no height, so it fills the traveller's box's height and never
      // makes the spread taller (the user: "it need to fit the page size so there is no scroll
      // bar"); the crest shrinks where that's short, and nothing spills past it
      expect(slot.className).toContain('relative');
      expect(request.className).toContain('absolute');
      expect(request.className).toContain('inset-0');
      expect(request.className).toContain('overflow-hidden');
      expect(request.querySelector('[data-bearer-top]').className).toContain('grid-rows-[minmax(2.5rem,6rem)_auto_auto]');
      // The crest printed in the labels' brown, with no foil or lighting
      const crest = request.querySelector('svg[data-crest]');
      expect(crest.getAttribute('data-crest')).toBe('printed');
      expect(crest.getAttribute('aria-hidden')).toBe('true');
      expect(crest.querySelector('filter, linearGradient')).toBeNull();
      expect(crest.getAttribute('class')).toContain('text-colour9');
    });

    // 17 Dec 2026, the user: "jazz it up a bit ... i just mean more effort", then "make it look
    // really good and in theme" (a blue, a purple and a green had crept in)
    it('is set line by line in the page’s own lettering and colours, never a new ink', () => {
      const { container } = render(<PassportPhotoPage travellers={[MAYA]} everyone={[MAYA]} bookNumber='157907046' pageNumber={2} headingId='travellers' />);
      const request = container.querySelector('[data-bearer-request]');
      const words = request.querySelector('[data-bearer-words]');
      const lines = [...words.children].map((line) => line.textContent);
      expect(lines).toEqual([
        'My Planet View',
        'requests all those',
        'whom it may concern',
        'to let Maya Lindqvist',
        'wander freely,',
        'take far too many photos',
        'and come home with stories.',
      ]);
      for (const line of words.children) expect(line.className).toContain('block');
      // "My Planet View" in the labels' lettering, the rest in the page's ink, in italics
      expect(words.children[0].className).toContain('font-travel');
      expect(words.children[0].className).toContain('uppercase');
      expect(words.children[0].className).toContain('text-colour9');
      expect(words.className).toContain('italic');
      expect(words.className).toContain('text-colour4');
      // The names in the weight the left-hand page gives names
      const names = words.querySelector('[data-bearer-names]');
      expect(names.textContent).toBe('Maya Lindqvist');
      expect(names.className).toContain('font-semibold');
      // Only the passport page's own colours and faces: no blue, purple or green ink, no
      // handwriting face, no first-letter flourish
      for (const outOfTheme of ['colour7', 'stamp-purple', 'status-good', 'font-signature', 'first-letter:']) {
        expect(request.innerHTML).not.toContain(outOfTheme);
      }
      // A flourish and the engraved band of waves, decoration, in the labels' brown
      const flourish = request.querySelector('[data-flourish]');
      expect(flourish.getAttribute('aria-hidden')).toBe('true');
      expect(flourish.getAttribute('class')).toContain('text-colour9');
      const waves = request.querySelector('[data-security-waves]');
      expect(waves.getAttribute('aria-hidden')).toBe('true');
      expect(waves.getAttribute('class')).toContain('text-colour9');
      expect(waves.querySelectorAll('path').length).toBeGreaterThan(12);
    });

    it('prints the book’s own number level with the machine-readable line, on the right-hand page', () => {
      const { container } = render(<PassportPhotoPage travellers={[MAYA]} everyone={[MAYA]} bookNumber='157907046' pageNumber={2} headingId='travellers' />);
      const serial = container.querySelector('[data-book-serial]');
      expect(serial.textContent).toBe('157907046');
      expect(serial.getAttribute('aria-hidden')).toBe('true');
      // Not part of the request, which stretches to the box's foot
      expect(serial.closest('[data-bearer-request]')).toBeNull();
      // In the same row as the machine line, in the same print, on wide screens only
      const line = container.querySelector('p.font-mono');
      expect(serial.parentElement).toBe(line.parentElement);
      expect(serial.parentElement.className).toContain('md:grid-cols-2');
      for (const name of ['font-mono', 'text-xs', 'tracking-widest', 'text-colour9', 'hidden', 'md:block']) expect(serial.className).toContain(name);
    });

    it('leaves the number out when the book has none', () => {
      const { container } = render(<PassportPhotoPage travellers={[MAYA]} everyone={[MAYA]} pageNumber={2} headingId='travellers' />);
      expect(container.querySelector('[data-bearer-request]')).toBeTruthy();
      expect(container.querySelector('[data-book-serial]')).toBeNull();
    });

    it('names everyone on the map, as the book is theirs together, on a family’s last spread', () => {
      const family = [
        { id: 'a', name: 'Alex' },
        { id: 'c', name: 'Charlie', lastName: 'Morgan' },
        { id: 'n', name: 'Nora' },
      ];
      const { container } = render(<PassportPhotoPage travellers={[family[2]]} everyone={family} pageNumber={3} headingId='travellers' />);
      expect(container.querySelector('[data-bearer-request]').textContent).toContain('to let Alex, Charlie and Nora wander freely');
    });

    it('isn’t there on a full spread, or without the map’s travellers', () => {
      const both = render(<PassportPhotoPage travellers={travellers} everyone={travellers} pageNumber={2} headingId='travellers' />);
      expect(both.container.querySelector('[data-bearer-request]')).toBeNull();
      // Two travellers keep the list's own two columns
      expect(both.container.querySelector('ul').className).toContain('md:grid-cols-2');
      both.unmount();
      const alone = render(<PassportPhotoPage travellers={[MAYA]} pageNumber={2} headingId='travellers' />);
      expect(alone.container.querySelector('[data-bearer-request]')).toBeNull();
      expect(alone.container.querySelector('ul').className).toContain('md:grid-cols-2');
    });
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
