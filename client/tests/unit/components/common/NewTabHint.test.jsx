// " (opens in a new tab)" for screen readers inside a new-tab link (components/common/NewTabHint.jsx;
// audit 3, 23 Dec 2026, D1): part of the link's name, never drawn.
import React from 'react';
import { afterEach, describe, expect, it } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import NewTabHint from '@/components/common/NewTabHint';
import { NEW_TAB_WORDS } from '@/utils/layout/newTab';

afterEach(cleanup);

describe('the new tab hint', () => {
  it('adds the words to the link’s name, for screen readers only', () => {
    render(
      <a href='https://example.org' target='_blank' rel='noopener noreferrer'>
        Jane Doe
        <NewTabHint />
      </a>,
    );
    const link = screen.getByText('Jane Doe', { exact: false }).closest('a');
    expect(link.textContent).toBe('Jane Doe (opens in a new tab)');
    const hint = link.querySelector('span');
    expect(hint.className).toBe('sr-only');
    expect(hint.textContent).toBe(NEW_TAB_WORDS);
  });

  it('starts with a space, so the words never run into the link’s own', () => {
    expect(NEW_TAB_WORDS).toBe(' (opens in a new tab)');
  });
});
