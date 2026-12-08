import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import ShareLinkButton from '@/components/common/ShareLinkButton';

const LINK = 'https://myplanetview.com/show/SPN2-SHW8-TRP5';

describe('ShareLinkButton', () => {
  it('is a parchment button named for what it shares', () => {
    render(<ShareLinkButton link={LINK} name='Our favourite photos' />);
    const button = screen.getByLabelText('Share Our favourite photos');
    expect(button.textContent).toBe('Share');
    expect(button.className).toContain('btn-paper');
    expect(button.className).toContain('[--btn-pad-y:0.375rem]');
  });

  // 9 Dec 2026: the link box's small one, its icon before the word
  it('can be small, with an icon before its words', () => {
    render(<ShareLinkButton link={LINK} small icon={<svg aria-hidden='true' data-icon />} />);
    const button = screen.getByLabelText('Share the link');
    expect(button.className).toContain('[--btn-pad-y:0.25rem]');
    expect(button.firstElementChild.hasAttribute('data-icon')).toBe(true);
    expect(button.querySelector('span').textContent).toBe('Share');
  });

  it('takes its own words, and then needs no other name', () => {
    render(<ShareLinkButton link={LINK}>Challenge your friends</ShareLinkButton>);
    const button = screen.getByText('Challenge your friends');
    expect(button.getAttribute('aria-label')).toBeNull();
  });
});
