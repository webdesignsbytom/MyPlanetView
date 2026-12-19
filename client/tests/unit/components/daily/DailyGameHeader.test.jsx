// The daily landmark card's top: "Guess the country" beside "Today's landmark", never a number.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import DailyGameHeader from '@/components/daily/DailyGameHeader';

describe('the card’s top', () => {
  it('names the game, then “Today’s landmark” as the card’s heading, with no number', () => {
    render(<DailyGameHeader titleId='t' />);
    const header = document.querySelector('[data-daily-header]');
    expect(header.textContent).toBe('Guess the countryToday’s landmark');
    expect(header.textContent).not.toMatch(/#|\d/);
    const heading = screen.getByRole('heading', { level: 2 });
    expect(heading.id).toBe('t');
    expect(heading.textContent).toBe('Today’s landmark');
  });
});
