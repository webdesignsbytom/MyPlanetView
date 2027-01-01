// A pets' page of the passport (components/passport/PassportPetPage.jsx; 1 Jan 2027, the user's
// wish: "Add a pet to the passport"; the user's picks: its photo and name, the animal and breed,
// the date of birth, home and birthplace, and a paw print where people sign)
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import PassportPetPage from '@/components/passport/PassportPetPage';
import { passportNumber } from '@/utils/passport/travellerDetails';

const REX = {
  id: 'pet-rex',
  name: 'Rex',
  animal: 'DOG',
  breed: 'Border collie',
  birthDate: '2019-05-04',
  birthCountryCode: 'IE',
  homeCountryCode: 'GB',
  issuedOn: '2027-01-01',
  photo: null,
};
const TIBBS = { id: 'pet-tibbs', name: 'Tibbs', animal: 'GUINEA_PIG', breed: null, birthCountryCode: null, homeCountryCode: null, issuedOn: '2027-01-01', photo: null };
const WITH_PHOTO = { ...REX, photo: { source: 'UPLOAD', photoId: null, url: 'blob:rex', focusX: 0.5, focusY: 0.5, zoom: 1 } };

const box = (id) => document.querySelector(`[data-passport-pet="${id}"]`);
const valueOf = (id, label) => {
  const term = [...box(id).querySelectorAll('dt')].find((dt) => dt.textContent === label);
  return term?.nextElementSibling?.textContent ?? null;
};

describe('PassportPetPage', () => {
  it('lays each pet out as a passport’s holder: name, animal, breed, date of birth, birthplace, home', () => {
    render(<PassportPetPage pets={[REX, TIBBS]} pageNumber={3} headingId='pets' />);
    expect(screen.getByText('Pets', { selector: 'h2' }).id).toBe('pets');
    expect(valueOf('pet-rex', 'Name')).toBe('Rex');
    expect(valueOf('pet-rex', 'Animal')).toBe('Dog');
    expect(valueOf('pet-rex', 'Breed')).toBe('Border collie');
    expect(valueOf('pet-rex', 'Date of birth')).toBe('4 May 2019');
    expect(valueOf('pet-rex', 'Born in')).toBe('Ireland');
    expect(valueOf('pet-rex', 'Home')).toBe('United Kingdom');
    expect(valueOf('pet-rex', 'Date of issue')).toBe('1 Jan 2027');
    expect(valueOf('pet-rex', 'Passport no.')).toBe(passportNumber('pet-rex'));
    // What it has none of, "Not given"; no date of birth (a viewer's reply has none), no line
    expect(valueOf('pet-tibbs', 'Animal')).toBe('Guinea pig');
    expect(valueOf('pet-tibbs', 'Breed')).toBe('Not given');
    expect(valueOf('pet-tibbs', 'Born in')).toBe('Not given');
    expect(valueOf('pet-tibbs', 'Date of birth')).toBeNull();
    // Its initials, with no photo
    expect(box('pet-tibbs').querySelector('[data-passport-photo=""]').textContent).toBe('T');
  });

  it('has a paw print where people sign, and the machine-readable line from the pets’ names', () => {
    render(<PassportPetPage pets={[REX, TIBBS]} pageNumber={3} headingId='pets' />);
    for (const id of ['pet-rex', 'pet-tibbs']) {
      expect(box(id).textContent).toContain('Paw print');
      expect(box(id).querySelector('svg[data-paw-print]')).toBeTruthy();
      expect(box(id).textContent).not.toContain('Signature');
    }
    expect(screen.getByText(/^P<MPV<<REX<<TIBBS</).textContent).toHaveLength(44);
  });

  it('offers an editor its photo until it has one, and says why it can’t yet while unverified', () => {
    const onEditPhoto = vi.fn();
    const { rerender } = render(<PassportPetPage pets={[REX, WITH_PHOTO]} pageNumber={3} headingId='pets' onEditPhoto={onEditPhoto} />);
    fireEvent.click(screen.getByLabelText('Add Rex’s passport photo'));
    expect(onEditPhoto).toHaveBeenCalledWith(REX);
    fireEvent.click(screen.getByText('Choose a photo').closest('button'));
    expect(onEditPhoto).toHaveBeenCalledTimes(2);
    // One with a photo of its own has no buttons: it's changed under the book
    expect(box('pet-rex').parentElement.querySelectorAll('[data-portrait-camera]')).toHaveLength(1);
    rerender(<PassportPetPage pets={[REX]} pageNumber={3} headingId='pets' onEditPhoto={onEditPhoto} locked />);
    expect(screen.getByLabelText('Add Rex’s passport photo').disabled).toBe(true);
    expect(screen.getByText('Verify your email address to add photos.')).toBeTruthy();
  });

  it('offers nothing to a viewer', () => {
    render(<PassportPetPage pets={[REX]} pageNumber={3} headingId='pets' />);
    expect(document.querySelector('[data-portrait-camera]')).toBeNull();
    expect(screen.queryByText('Choose a photo')).toBeNull();
  });
});
