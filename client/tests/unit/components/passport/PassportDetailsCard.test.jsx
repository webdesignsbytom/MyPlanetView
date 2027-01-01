// "Travellers’ details" under the passport (components/passport/PassportDetailsCard.jsx; 27 Nov
// 2026, the user's wish: "below the passport we should have a edit data container for the
// peoples info"): each traveller's names, nationality, places and date of birth, saved together
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import PassportDetailsCard from '@/components/passport/PassportDetailsCard';
import { saveTravellerDetails } from '@/utils/map/saveMapSetup';

vi.mock('@/utils/map/saveMapSetup', () => ({ saveTravellerDetails: vi.fn() }));

const TRAVELLERS = [
  { id: 't1', name: 'Charlie', lastName: null, nationalityCode: null, birthCountryCode: 'GB', favouriteCountryCode: null, birthDate: '1990-01-14' },
  { id: 't2', name: 'Alex', lastName: 'Byrne', nationalityCode: 'IE', birthCountryCode: 'IE', favouriteCountryCode: 'JP', birthDate: null },
];
const byId = (id) => document.getElementById(id);
const saveButton = () => screen.getByText('Save details').closest('button');

beforeEach(() => {
  vi.clearAllMocks();
  saveTravellerDetails.mockImplementation(async (_mapId, _before, form) => form.filter((t) => t.id === 't1').map((t) => ({ ...t })));
});

const toggle = () => screen.getByText(/^(Edit details|Close)$/).closest('button');
const fields = () => document.querySelector('[data-passport-details]');

// Rendered, then opened with "Edit details" (`folded` leaves it shut)
const open = (props = {}, { folded = false } = {}) => {
  const onSaved = vi.fn();
  render(<PassportDetailsCard mapId='map-1' travellers={TRAVELLERS} onSaved={onSaved} {...props} />);
  if (!folded) fireEvent.click(toggle());
  return { onSaved };
};

describe('PassportDetailsCard', () => {
  // 27 Nov 2026, the user's wish: the form was a big block under the book
  it('starts folded behind "Edit details", which opens and closes it, keeping what was typed', () => {
    open({}, { folded: true });
    expect(screen.getByRole('heading', { level: 2 }).textContent).toBe('Travellers’ details');
    expect(toggle().textContent).toBe('Edit details');
    expect(toggle().getAttribute('aria-expanded')).toBe('false');
    expect(toggle().getAttribute('aria-controls')).toBe(fields().id);
    expect(fields().hidden).toBe(true);
    fireEvent.click(toggle());
    expect(fields().hidden).toBe(false);
    expect(toggle().textContent).toBe('Close');
    expect(toggle().getAttribute('aria-expanded')).toBe('true');
    expect(toggle().getAttribute('aria-label')).toBe('Close the travellers’ details');
    fireEvent.change(byId('traveller-0-lastname'), { target: { value: 'Reid' } });
    fireEvent.click(toggle());
    expect(fields().hidden).toBe(true);
    expect(toggle().getAttribute('aria-label')).toBeNull();
    fireEvent.click(toggle());
    expect(byId('traveller-0-lastname').value).toBe('Reid');
  });

  // 19 Dec 2026, the user's wish: "make these parts on the passport page match our cool style more"
  it('is the site’s boarding pass, its route and stub the passport office’s, the button in its middle while shut', () => {
    open({}, { folded: true });
    const pass = document.querySelector('article[data-boarding-pass]');
    expect(pass.contains(screen.getByRole('heading', { level: 2 }))).toBe(true);
    expect(pass.textContent).toContain('Passport office');
    expect(pass.textContent).toContain('Your details');
    expect(pass.textContent).toContain('Their page');
    expect(pass.querySelector('[data-gold-swash]')).toBeTruthy();
    expect(pass.contains(fields())).toBe(true);
    expect(toggle().parentElement.className).toContain('justify-items-center');
    fireEvent.click(toggle());
    expect(toggle().parentElement.className).toContain('justify-items-end');
  });

  it('lists every traveller under their own name, with every detail the passport shows, filled in', () => {
    open();
    expect(screen.getByRole('heading', { level: 2 }).textContent).toBe('Travellers’ details');
    expect([...document.querySelectorAll('legend')].map((l) => l.textContent)).toEqual(['Charlie', 'Alex']);
    expect(byId('traveller-0-name').value).toBe('Charlie');
    expect(byId('traveller-1-lastname').value).toBe('Byrne');
    expect(byId('traveller-1-nationality').value).toBe('IE');
    expect(byId('traveller-0-birth').value).toBe('GB');
    expect(byId('traveller-1-favourite').value).toBe('JP');
    expect(byId('traveller-0-born-on').value).toBe('1990-01-14');
    // Travellers are added and taken off in Settings, never here
    expect(screen.queryByText(/^Remove/)).toBeNull();
    expect(screen.getByText(/Add or take off travellers in the map’s settings/)).toBeTruthy();
  });

  it('saves the changes, says so, and hands back what was saved', async () => {
    const { onSaved } = open();
    fireEvent.change(byId('traveller-0-lastname'), { target: { value: 'Reid' } });
    fireEvent.change(byId('traveller-0-nationality'), { target: { value: 'GB' } });
    fireEvent.click(saveButton());
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    const [mapId, before, form] = saveTravellerDetails.mock.calls[0];
    expect(mapId).toBe('map-1');
    expect(before).toBe(TRAVELLERS);
    expect(form[0]).toMatchObject({ id: 't1', name: 'Charlie', lastName: 'Reid', nationalityCode: 'GB' });
    expect(onSaved).toHaveBeenCalledWith([expect.objectContaining({ id: 't1', lastName: 'Reid' })], { birthplaceChanged: false });
    expect(await screen.findByText('Saved')).toBeTruthy();
    // Changing anything again takes the stamp away
    fireEvent.change(byId('traveller-1-lastname'), { target: { value: 'Byrnes' } });
    expect(screen.queryByText('Saved')).toBeNull();
  });

  it('says when a birthplace changed, as it can bring a page', async () => {
    const { onSaved } = open();
    fireEvent.change(byId('traveller-0-birth'), { target: { value: 'IE' } });
    fireEvent.click(saveButton());
    await waitFor(() => expect(onSaved).toHaveBeenCalledWith(expect.any(Array), { birthplaceChanged: true }));
  });

  it('says why it couldn’t save, and keeps what was typed', async () => {
    saveTravellerDetails.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Give every traveller a first name.' }));
    const { onSaved } = open();
    fireEvent.change(byId('traveller-0-name'), { target: { value: '' } });
    fireEvent.click(saveButton());
    expect(await screen.findByText('Give every traveller a first name.')).toBeTruthy();
    expect(onSaved).not.toHaveBeenCalled();
    expect(byId('traveller-0-name').value).toBe('');
  });

  // 1 Jan 2027, the bug hunt: Settings save travellers' details before the email link is clicked,
  // and so does the server (setting up a map never needs it); only photos and signatures wait
  it('saves before the address is verified, as Settings do', async () => {
    const { onSaved } = open({ locked: true });
    expect(saveButton().disabled).toBe(false);
    // Nothing here waits for the link, so no note
    expect(screen.queryByText(/Verify your email address/)).toBeNull();
    fireEvent.change(byId('traveller-0-lastname'), { target: { value: 'Reid' } });
    fireEvent.click(saveButton());
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    expect(saveTravellerDetails.mock.calls[0][2][0]).toMatchObject({ id: 't1', lastName: 'Reid' });
  });

  // 11 Dec 2026, the user's report: Home was the map's, else the owner's birthplace, the same for everyone
  it('asks each traveller’s own home, beside their nationality, and saves it with the rest', async () => {
    const withHomes = [{ ...TRAVELLERS[0], homeCountryCode: 'AF' }, TRAVELLERS[1]];
    const { onSaved } = open({ travellers: withHomes });
    expect(byId('traveller-0-home').value).toBe('AF');
    expect(byId('traveller-1-home').value).toBe('');
    // Side by side in a row of their own
    let row = byId('traveller-0-home').parentElement;
    while (!row.contains(byId('traveller-0-nationality'))) row = row.parentElement;
    expect(row.tagName).toBe('DIV');
    expect(row.className).toContain('sm:grid-cols-2');
    fireEvent.change(byId('traveller-0-home'), { target: { value: 'GB' } });
    fireEvent.click(saveButton());
    await waitFor(() => expect(onSaved).toHaveBeenCalled());
    const [, , form] = saveTravellerDetails.mock.calls[0];
    expect(form.map((t) => t.homeCountryCode)).toEqual(['GB', '']);
  });

  // 11 Dec 2026, the user's wish: "an image container and change image option in the travellers details section"
  describe('each traveller’s passport photo', () => {
    const withPhotos = [
      { ...TRAVELLERS[0], photo: { source: 'UPLOAD', photoId: null, url: 'blob:charlie', focusX: 0.5, focusY: 0.5, zoom: 1 } },
      { ...TRAVELLERS[1], photo: null },
    ];

    it('shows it as the passport does, with a button opening the photo dialog', () => {
      const onEditPhoto = vi.fn();
      open({ travellers: withPhotos, onEditPhoto });
      const charlie = document.querySelector('[data-details-photo="t1"]');
      expect(charlie.closest('fieldset').querySelector('legend').textContent).toBe('Charlie');
      expect(charlie.querySelector('[data-passport-photo="UPLOAD"] img').getAttribute('src')).toBe('blob:charlie');
      fireEvent.click(screen.getByLabelText('Change Charlie’s passport photo'));
      expect(onEditPhoto).toHaveBeenCalledWith(withPhotos[0]);
      // None yet: their initials, and "Add a photo"
      const alex = document.querySelector('[data-details-photo="t2"]');
      expect(alex.querySelector('[data-passport-photo=""]').textContent).toBe('A');
      expect(screen.getByLabelText('Add Alex’s passport photo').textContent).toBe('Add a photo');
    });

    it('waits for a verified address, with a note saying why, while the details save', () => {
      open({ travellers: withPhotos, onEditPhoto: vi.fn(), locked: true });
      expect(screen.getByLabelText('Change Charlie’s passport photo').disabled).toBe(true);
      expect(screen.getByLabelText('Add Alex’s passport photo').disabled).toBe(true);
      expect(screen.getByText(/Verify your email address to add or change passport photos and signatures/)).toBeTruthy();
      expect(saveButton().disabled).toBe(false);
    });

    it('is left out without the photo dialog', () => {
      open({ travellers: withPhotos });
      expect(document.querySelector('[data-details-photo]')).toBeNull();
      expect(document.querySelector('[data-details-signature]')).toBeNull();
    });
  });

  // 11 Dec 2026, the user's wish: "people can update photo and signature in the travellers details
  // sections from then on" (the passport offers each only until it's there)
  describe('each traveller’s signature', () => {
    const signed = [{ ...TRAVELLERS[0], signature: 'M10 50L40 30' }, { ...TRAVELLERS[1], signature: null }];

    it('shows it as the passport does, on its paper, with a button opening the signature dialog', () => {
      const onEditSignature = vi.fn();
      open({ travellers: signed, onEditSignature });
      const charlie = document.querySelector('[data-details-signature="t1"]');
      expect(charlie.querySelector('[data-signature="drawn"] path').getAttribute('d')).toBe('M10 50L40 30');
      expect(charlie.querySelector('.poster-look')).toBeTruthy();
      fireEvent.click(screen.getByLabelText('Sign again as Charlie'));
      expect(onEditSignature).toHaveBeenCalledWith(signed[0]);
      // None drawn: the name in handwriting, and "Sign"
      const alex = document.querySelector('[data-details-signature="t2"]');
      expect(alex.querySelector('[data-signature="name"]').textContent).toBe('Alex');
      expect(screen.getByLabelText('Sign as Alex').textContent).toBe('Sign');
      // Photos only with their own dialog
      expect(document.querySelector('[data-details-photo]')).toBeNull();
    });

    it('waits for a verified address, with a note saying why, while the details save', () => {
      open({ travellers: signed, onEditSignature: vi.fn(), locked: true });
      expect(screen.getByLabelText('Sign again as Charlie').disabled).toBe(true);
      expect(screen.getByLabelText('Sign as Alex').disabled).toBe(true);
      expect(screen.getByText(/Verify your email address to add or change passport photos and signatures/)).toBeTruthy();
      expect(saveButton().disabled).toBe(false);
    });
  });
});
