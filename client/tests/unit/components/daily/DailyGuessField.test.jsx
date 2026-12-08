// The daily landmark's guess box: a combobox of the countries it could be, then "Guess".
import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import DailyGuessField from '@/components/daily/DailyGuessField';

const box = () => screen.getByLabelText('Which country is it in?');
const options = () => [...document.querySelectorAll('[data-daily-option]')].filter((li) => !li.closest('[hidden]')).map((li) => li.getAttribute('data-daily-option'));

describe('the guess box', () => {
  it('lists the countries it could be as you type, and says the guesses left', () => {
    render(<DailyGuessField guessed={[]} left={6} onGuess={vi.fn()} />);
    expect(box().getAttribute('role')).toBe('combobox');
    expect(box().getAttribute('aria-expanded')).toBe('false');
    fireEvent.change(box(), { target: { value: 'fra' } });
    expect(options()[0]).toBe('FR');
    expect(box().getAttribute('aria-expanded')).toBe('true');
    expect(screen.getByText('6 guesses left')).toBeTruthy();
  });

  it('chooses one with the arrow keys and Enter, then guesses it', () => {
    const onGuess = vi.fn();
    render(<DailyGuessField guessed={[]} left={6} onGuess={onGuess} />);
    fireEvent.change(box(), { target: { value: 'fra' } });
    fireEvent.keyDown(box(), { key: 'ArrowDown' });
    expect(box().getAttribute('aria-activedescendant')).toMatch(/option-FR$/);
    fireEvent.keyDown(box(), { key: 'Enter' });
    expect(box().value).toBe('France');
    expect(onGuess).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Guess'));
    expect(onGuess).toHaveBeenCalledWith('FR');
    expect(box().value).toBe('');
  });

  it('chooses one with a press, and takes another name typed in full', () => {
    const onGuess = vi.fn();
    render(<DailyGuessField guessed={[]} left={6} onGuess={onGuess} />);
    fireEvent.change(box(), { target: { value: 'ital' } });
    fireEvent.mouseDown(document.querySelector('[data-daily-option="IT"]'));
    expect(box().value).toBe('Italy');
    fireEvent.change(box(), { target: { value: 'Holland' } });
    fireEvent.submit(document.querySelector('[data-daily-guess-form]'));
    expect(onGuess).toHaveBeenCalledWith('NL');
  });

  it('closes the list with Escape', () => {
    render(<DailyGuessField guessed={[]} left={6} onGuess={vi.fn()} />);
    fireEvent.change(box(), { target: { value: 'fra' } });
    fireEvent.keyDown(box(), { key: 'Escape' });
    expect(box().getAttribute('aria-expanded')).toBe('false');
  });

  it('says what’s wrong with a guess it can’t take', () => {
    const onGuess = vi.fn();
    render(<DailyGuessField guessed={['FR']} left={5} onGuess={onGuess} />);
    fireEvent.submit(document.querySelector('[data-daily-guess-form]'));
    expect(screen.getByRole('alert').textContent).toBe('Type a country first.');
    fireEvent.change(box(), { target: { value: 'Atlantis' } });
    fireEvent.submit(document.querySelector('[data-daily-guess-form]'));
    expect(screen.getByRole('alert').textContent).toBe('Choose a country from the list.');
    expect(box().getAttribute('aria-invalid')).toBe('true');
    fireEvent.change(box(), { target: { value: 'France' } });
    expect(options()).not.toContain('FR');
    fireEvent.submit(document.querySelector('[data-daily-guess-form]'));
    expect(screen.getByRole('alert').textContent).toBe('You’ve guessed France already.');
    expect(onGuess).not.toHaveBeenCalled();
  });
});
