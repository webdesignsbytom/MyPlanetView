import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import OneShotsHere from '@/components/oneShots/OneShotsHere';
import { OneShotsContext } from '@/hooks/useOneShots';

// Life's One Shots in a country's ticket (24 Nov 2026): what's been seen there, what's left
const show = (code, name, oneShots = [], open = vi.fn()) => {
  const view = render(
    <OneShotsContext.Provider value={{ oneShots, open }}>
      <OneShotsHere code={code} countryName={name} />
    </OneShotsContext.Provider>,
  );
  return { ...view, open };
};

describe('OneShotsHere', () => {
  it('lists what’s been seen there, and some of what’s still to see, each opening the panel', () => {
    const { container, open } = show('IS', 'Iceland', [{ itemKey: 'puffin', seenOn: '2013-06-01', datePrecision: 'MONTH', countryCode: 'IS' }]);
    expect(container.querySelector('[data-one-shots-here="IS"]')).toBeTruthy();
    const seen = screen.getByRole('list', { name: 'Seen or done in Iceland' });
    expect(seen.textContent).toContain('Atlantic puffin');
    expect(seen.textContent).toContain('Seen: June 2013, in Iceland');
    expect(container.textContent).toMatch(/Still to see here: .*Northern lights.* and \d+ more\./);
    fireEvent.click(screen.getByRole('button', { name: 'Northern lights' }));
    expect(open).toHaveBeenCalledWith('northern-lights');
    fireEvent.click(screen.getByRole('button', { name: 'Atlantic puffin' }));
    expect(open).toHaveBeenCalledWith('puffin');
  });

  // 15 Dec 2026, the user's wish: two to a row where they fit (measured in oneShots.spec.js)
  it('sets what’s been seen in columns of at least 14rem, never narrower than half the list', () => {
    show('IS', 'Iceland', [
      { itemKey: 'puffin', seenOn: '2013-06-13', datePrecision: 'DAY', countryCode: 'IS' },
      { itemKey: 'midnight-sun', seenOn: '2013-06-15', datePrecision: 'DAY', countryCode: 'IS' },
    ]);
    const seen = screen.getByRole('list', { name: 'Seen or done in Iceland' });
    expect(seen.hasAttribute('data-one-shots-seen')).toBe(true);
    const classes = seen.getAttribute('class').split(/\s+/);
    expect(classes).toContain('grid-cols-[repeat(auto-fill,minmax(max(14rem,calc(50%_-_0.5rem)),1fr))]');
    // Room above and below it (the same day, the user's wish)
    expect(classes).toContain('py-2');
    expect(seen.querySelectorAll('li')).toHaveLength(2);
  });

  // 15 Dec 2026, the user's wish: "a border above Life's One Shots", only when they show
  it('draws what it’s given to go above it just before it, and nothing for a place with none', () => {
    const line = <hr data-line='' />;
    const iceland = render(
      <OneShotsContext.Provider value={{ oneShots: [], open: null }}>
        <OneShotsHere code='IS' countryName='Iceland' above={line} />
      </OneShotsContext.Provider>,
    );
    expect(iceland.container.firstElementChild.hasAttribute('data-line')).toBe(true);
    expect(iceland.container.firstElementChild.nextElementSibling.getAttribute('data-one-shots-here')).toBe('IS');
    iceland.unmount();
    const luxembourg = render(
      <OneShotsContext.Provider value={{ oneShots: [], open: null }}>
        <OneShotsHere code='LU' countryName='Luxembourg' above={line} />
      </OneShotsContext.Provider>,
    );
    expect(luxembourg.container.innerHTML).toBe('');
  });

  // 21 Dec 2026, the user's wish: "still to see" is no visitor's, just what's been seen
  it('for someone who can’t change the map, lists only what’s been seen, and nothing without it', () => {
    const view = render(
      <OneShotsContext.Provider value={{ oneShots: [{ itemKey: 'puffin', seenOn: '2013-06-01', datePrecision: 'MONTH', countryCode: 'IS' }], open: vi.fn() }}>
        <OneShotsHere code='IS' countryName='Iceland' seenOnly />
      </OneShotsContext.Provider>,
    );
    expect(screen.getByRole('list', { name: 'Seen or done in Iceland' }).textContent).toContain('Atlantic puffin');
    expect(view.container.textContent).not.toContain('Still to see');
    view.unmount();
    const none = render(
      <OneShotsContext.Provider value={{ oneShots: [], open: vi.fn() }}>
        <OneShotsHere code='IS' countryName='Iceland' above={<hr />} seenOnly />
      </OneShotsContext.Provider>,
    );
    expect(none.container.innerHTML).toBe('');
  });

  it('shows nothing for a place with nothing to see, and plain names where the panel can’t open', () => {
    const { container } = show('LU', 'Luxembourg');
    expect(container.innerHTML).toBe('');
    render(
      <OneShotsContext.Provider value={{ oneShots: [], open: null }}>
        <OneShotsHere code='KE' countryName='Kenya' />
      </OneShotsContext.Provider>,
    );
    expect(screen.queryByRole('button', { name: 'Lion' })).toBeNull();
    expect(screen.getByText(/Still to see here:/).closest('p').textContent).toContain('Lion');
  });
});
