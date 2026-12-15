import React, { useState } from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import PeopleMetField from '@/components/moments/PeopleMetField';

// The field as the moment form holds it: the names and the name being typed
function Holder({ initial = [], onNames = () => {} }) {
  const [names, setNames] = useState(initial);
  const [draft, setDraft] = useState('');
  return (
    <form onSubmit={(e) => e.preventDefault()}>
      <PeopleMetField
        names={names}
        draft={draft}
        onChange={(next) => {
          setNames(next);
          onNames(next);
        }}
        onDraftChange={setDraft}
      />
    </form>
  );
}

const box = () => screen.getByLabelText('Name of someone you met');
const shown = (container) => [...container.querySelectorAll('[data-person-met]')].map((li) => li.getAttribute('data-person-met'));

// 15 Dec 2026, the user's wish: "the 'with' buttons should only be for adding extra people who
// you might of met on holiday"
describe('PeopleMetField', () => {
  it('adds a typed name with the plus, and empties the box', () => {
    const onNames = vi.fn();
    const { container } = render(<Holder onNames={onNames} />);
    expect(screen.getByRole('group', { name: 'People met there' })).toBeTruthy();
    expect(screen.getByLabelText('Add this person').disabled).toBe(true);
    fireEvent.change(box(), { target: { value: '  Joseph,  our driver ' } });
    fireEvent.click(screen.getByLabelText('Add this person'));
    expect(onNames).toHaveBeenLastCalledWith(['Joseph, our driver']);
    expect(shown(container)).toEqual(['Joseph, our driver']);
    expect(box().value).toBe('');
  });

  it('adds one with Enter, never sending the form, and only once whatever its capitals', () => {
    const submit = vi.fn();
    const { container } = render(<Holder />);
    container.querySelector('form').addEventListener('submit', submit);
    fireEvent.change(box(), { target: { value: 'Ketut' } });
    fireEvent.keyDown(box(), { key: 'Enter' });
    fireEvent.change(box(), { target: { value: 'KETUT' } });
    fireEvent.keyDown(box(), { key: 'Enter' });
    expect(shown(container)).toEqual(['Ketut']);
    expect(box().value).toBe('');
    expect(submit).not.toHaveBeenCalled();
  });

  it('takes a name off with its own cross', () => {
    const { container } = render(<Holder initial={['Lena', 'Ketut']} />);
    expect(screen.getByRole('list', { name: 'People met there' })).toBeTruthy();
    fireEvent.click(screen.getByLabelText('Take Lena off'));
    expect(shown(container)).toEqual(['Ketut']);
  });

  it('stops at 20, saying so', () => {
    render(<Holder initial={Array.from({ length: 20 }, (_, i) => `Person ${i}`)} />);
    expect(box().disabled).toBe(true);
    expect(screen.getByLabelText('Add this person').disabled).toBe(true);
    expect(screen.getByText('That’s 20, the most one moment can have.')).toBeTruthy();
  });
});
