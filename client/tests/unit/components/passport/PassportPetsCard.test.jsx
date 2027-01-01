// "Pets" under the passport (components/passport/PassportPetsCard.jsx; 1 Jan 2027, the user's
// wish: "Add a pet to the passport"; the user's decisions: passport only, up to 5 a map on every
// plan): each pet's name, animal, breed, date of birth, birthplace and home, saved for the map's editors
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import PassportPetsCard from '@/components/passport/PassportPetsCard';
import { createPet, deletePet, updatePet } from '@/api/travelApi';

vi.mock('@/api/travelApi', () => ({ createPet: vi.fn(), deletePet: vi.fn(), updatePet: vi.fn() }));

const REX = { id: 'pet-rex', name: 'Rex', animal: 'DOG', breed: 'Border collie', birthDate: '2019-05-04', birthCountryCode: 'IE', homeCountryCode: 'GB', photo: null };
const TIBBS = { id: 'pet-tibbs', name: 'Tibbs', animal: 'CAT', breed: null, birthDate: null, birthCountryCode: null, homeCountryCode: null, photo: null };

const byId = (id) => document.getElementById(id);
const toggle = () => document.querySelector('[data-passport-pets] > div > button');
const form = () => document.querySelector('[data-pet-form]');
const inForm = (text) => within(form()).getByText(text).closest('button');
const type = (id, value) => fireEvent.change(byId(id), { target: { value } });

// The passport page keeps the list, handing the card each new one back as it's saved
function Page({ pets: first = [], onChanged, ...props }) {
  const [pets, setPets] = React.useState(first);
  const changed = (next) => {
    onChanged(next);
    setPets(next);
  };
  return <PassportPetsCard mapId='map-1' pets={pets} onChanged={changed} {...props} />;
}

const open = (props = {}) => {
  const handlers = { onChanged: vi.fn(), onEditPhoto: vi.fn() };
  render(<Page {...handlers} {...props} />);
  fireEvent.click(toggle());
  return handlers;
};

beforeEach(() => {
  vi.clearAllMocks();
  createPet.mockImplementation(async (_mapId, body) => ({ pet: { ...body, id: `pet-${body.name.toLowerCase()}`, photo: null } }));
  updatePet.mockImplementation(async (_mapId, petId, body) => ({ pet: { ...[REX, TIBBS].find((p) => p.id === petId), ...body } }));
  deletePet.mockResolvedValue({ message: 'Pet removed.' });
});

describe('PassportPetsCard', () => {
  it('is the site’s boarding pass, folded behind "Add a pet" with none, which opens it with one to fill in', () => {
    render(<PassportPetsCard mapId='map-1' pets={[]} onChanged={vi.fn()} />);
    expect(document.querySelector('article[data-boarding-pass] h2').textContent).toBe('Pets');
    expect(toggle().textContent).toBe('Add a pet');
    expect(form().hidden).toBe(true);
    fireEvent.click(toggle());
    expect(form().hidden).toBe(false);
    expect(toggle().textContent).toBe('Close');
    expect(within(form()).getByText('New pet')).toBeTruthy();
    expect(byId('pet-0-name').value).toBe('');
    expect(byId('pet-0-animal').value).toBe('DOG');
  });

  it('opens on "Edit pets" with each saved pet filled in', () => {
    render(<PassportPetsCard mapId='map-1' pets={[REX, TIBBS]} onChanged={vi.fn()} />);
    expect(toggle().textContent).toBe('Edit pets');
    fireEvent.click(toggle());
    expect([...form().querySelectorAll('legend')].map((l) => l.textContent)).toEqual(['Rex', 'Tibbs']);
    expect(byId('pet-0-breed').value).toBe('Border collie');
    expect(byId('pet-0-born-on').value).toBe('2019-05-04');
    expect(byId('pet-0-birth').value).toBe('IE');
    expect(byId('pet-0-home').value).toBe('GB');
    expect(byId('pet-1-animal').value).toBe('CAT');
    expect(byId('pet-1-breed').value).toBe('');
  });

  it('adds a new pet with what was filled in, anything left empty as none, and hands the list back', async () => {
    const { onChanged } = open();
    type('pet-0-name', '  Rex ');
    type('pet-0-breed', 'Border collie');
    type('pet-0-birth', 'IE');
    fireEvent.click(inForm('Save pets'));
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(createPet).toHaveBeenCalledWith('map-1', { name: 'Rex', animal: 'DOG', breed: 'Border collie', birthDate: null, birthCountryCode: 'IE', homeCountryCode: null });
    expect(onChanged.mock.calls[0][0].map((p) => p.id)).toEqual(['pet-rex']);
    expect(await screen.findByText('Saved')).toBeTruthy();
    // Saved, it's named and its photo can be added
    expect(within(form()).getByText('Rex', { selector: 'legend' })).toBeTruthy();
  });

  it('sends only what changed on a saved pet, and nothing for one left as it was', async () => {
    const { onChanged } = open({ pets: [REX, TIBBS] });
    type('pet-0-breed', 'Collie');
    type('pet-0-born-on', '');
    fireEvent.click(inForm('Save pets'));
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    expect(updatePet).toHaveBeenCalledTimes(1);
    expect(updatePet).toHaveBeenCalledWith('map-1', 'pet-rex', { breed: 'Collie', birthDate: null });
    expect(createPet).not.toHaveBeenCalled();
    expect(onChanged.mock.calls[0][0].find((p) => p.id === 'pet-rex').breed).toBe('Collie');
  });

  it('keeps a pet saved before a failure saved, so trying again doesn’t add it twice', async () => {
    createPet
      .mockImplementationOnce(async (_mapId, body) => ({ pet: { ...body, id: 'pet-rex', photo: null } }))
      .mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'Choose what animal it is.' }));
    const { onChanged } = open();
    type('pet-0-name', 'Rex');
    fireEvent.click(inForm('Add a pet'));
    type('pet-1-name', 'Tibbs');
    fireEvent.click(inForm('Save pets'));
    expect(await screen.findByText('Choose what animal it is.')).toBeTruthy();
    expect(onChanged.mock.calls[0][0].map((p) => p.id)).toEqual(['pet-rex']);
    expect(screen.queryByText('Saved')).toBeNull();
    expect(byId('pet-1-name').value).toBe('Tibbs');
    // Again: only the one that wasn't saved is sent
    fireEvent.click(inForm('Save pets'));
    expect(await screen.findByText('Saved')).toBeTruthy();
    expect(createPet.mock.calls.map(([, body]) => body.name)).toEqual(['Rex', 'Tibbs', 'Tibbs']);
    expect(updatePet).not.toHaveBeenCalled();
    expect(onChanged.mock.calls.at(-1)[0].map((p) => p.id)).toEqual(['pet-rex', 'pet-tibbs']);
  });

  it('takes an unsaved pet out of the form at once, and a saved one off the passport once confirmed', async () => {
    const { onChanged } = open({ pets: [REX] });
    fireEvent.click(inForm('Add a pet'));
    fireEvent.click(screen.getByLabelText('Remove this pet from the passport'));
    expect(form().querySelectorAll('fieldset')).toHaveLength(1);
    expect(deletePet).not.toHaveBeenCalled();
    fireEvent.click(screen.getByLabelText('Remove Rex from the passport'));
    const dialog = document.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain('Remove Rex from the passport?');
    fireEvent.click(within(dialog).getByText('Remove').closest('button'));
    await waitFor(() => expect(onChanged).toHaveBeenCalledWith([]));
    expect(deletePet).toHaveBeenCalledWith('map-1', 'pet-rex');
    expect(form().querySelectorAll('fieldset')).toHaveLength(0);
  });

  it('has room for up to 5 pets (the user’s decision)', () => {
    const five = ['a', 'b', 'c', 'd', 'e'].map((id) => ({ ...TIBBS, id: `pet-${id}`, name: id.toUpperCase() }));
    open({ pets: five });
    expect(within(form()).queryByText('Add a pet')).toBeNull();
    expect(within(form()).getByText('A passport has room for up to 5 pets.')).toBeTruthy();
  });

  it('opens the passport’s photo dialog for a saved pet; a new one is saved first', () => {
    const { onEditPhoto } = open({ pets: [REX] });
    fireEvent.click(screen.getByLabelText('Add Rex’s passport photo'));
    expect(onEditPhoto).toHaveBeenCalledWith(REX);
    fireEvent.click(inForm('Add a pet'));
    expect(within(form()).getByText('Save it first, then add its passport photo.')).toBeTruthy();
    expect(form().querySelectorAll('[data-pet-photo]')).toHaveLength(1);
  });

  it('waits for a verified address, and says why', () => {
    open({ pets: [REX], locked: true });
    expect(within(form()).getByText(/Verify your email address to add or change pets/)).toBeTruthy();
    expect(inForm('Save pets').disabled).toBe(true);
    expect(screen.getByLabelText('Remove Rex from the passport').disabled).toBe(true);
    expect(screen.getByLabelText('Add Rex’s passport photo').disabled).toBe(true);
  });
});
