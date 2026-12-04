import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CallToAction from '@/components/common/CallToAction';

const show = (props = {}) =>
  render(
    <MemoryRouter>
      <CallToAction headingId='cta-heading' title='Start your map' text='Creating a map is free.' link={{ to: '/sign-up', label: 'Start your map' }} {...props} />
    </MemoryRouter>,
  );

describe('CallToAction', () => {
  it('is a section named by its heading, with its line and its link', () => {
    const { container } = show();
    const section = container.querySelector('section[data-call-to-action]');
    expect(section.getAttribute('aria-labelledby')).toBe('cta-heading');
    expect(container.querySelector('h2#cta-heading').textContent).toBe('Start your map');
    expect(container.querySelector('p').textContent).toBe('Creating a map is free.');
    const link = container.querySelector('a');
    expect(link.getAttribute('href')).toBe('/sign-up');
    expect(link.textContent).toBe('Start your map');
  });

  it('is one box: the card’s own, with no ruled box inside it', () => {
    const { container } = show();
    expect(container.querySelector('section').className).toContain('ticket-edge');
    expect(container.querySelector('[class*="border-double"]')).toBeNull();
  });

  it('takes a quieter second button beside the first', () => {
    const { container } = show({ secondLink: { to: '/pricing', label: 'Compare the plans' } });
    const links = [...container.querySelectorAll('a')];
    expect(links.map((a) => [a.textContent, a.getAttribute('href')])).toEqual([
      ['Start your map', '/sign-up'],
      ['Compare the plans', '/pricing'],
    ]);
    expect(links[0].className).toContain('btn-poster');
    expect(links[1].className).toContain('btn-paper');
    // The two share one cell of the section's grid
    expect(links[0].parentElement).toBe(links[1].parentElement);
  });

  it('has no box of its own where it sits on a card already', () => {
    const { container } = show({ framed: false });
    expect(container.querySelector('section').className).not.toContain('ticket-edge');
    expect(container.querySelector('[class*="border-double"]')).toBeNull();
  });
});
