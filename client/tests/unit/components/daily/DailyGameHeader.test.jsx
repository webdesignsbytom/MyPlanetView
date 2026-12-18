// The daily landmark card's top: "Guess the country" beside the landmark's number.
import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import DailyGameHeader from '@/components/daily/DailyGameHeader';

describe('the card’s top', () => {
  it('names the game, then the landmark’s number as the card’s heading', () => {
    render(<DailyGameHeader number={10} titleId='t' />);
    const header = document.querySelector('[data-daily-header]');
    expect(header.textContent).toBe('Guess the countryLandmark #10');
    const heading = screen.getByRole('heading', { level: 2 });
    expect(heading.id).toBe('t');
    expect(heading.textContent).toBe('Landmark #10');
  });

  it('says “Today’s landmark” before the date is known', () => {
    render(<DailyGameHeader number={null} titleId='t' />);
    expect(screen.getByRole('heading', { level: 2 }).textContent).toBe('Today’s landmark');
  });
});
