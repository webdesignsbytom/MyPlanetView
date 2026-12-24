// Whether an element has come near the screen (src/hooks/useNearScreen.js; 15 Dec 2026, the
// scrapbook page: a wonder's photos are fetched only then).
import React from 'react';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import useNearScreen from '@/hooks/useNearScreen';
import { install, observed, reach, uninstall } from '../components/scrapbook/observer';

function Probe({ margin }) {
  const [ref, near] = useNearScreen(margin ? { margin } : undefined);
  return <div ref={ref} data-probe={near ? 'near' : 'far'} />;
}
const probe = () => document.querySelector('[data-probe]');

describe('useNearScreen', () => {
  beforeEach(install);
  afterEach(uninstall);

  it('is false until the element nears the screen, then true for good, watching it no more', () => {
    render(<Probe />);
    expect(probe().getAttribute('data-probe')).toBe('far');
    expect(observed()).toEqual([probe()]);
    reach(probe());
    expect(probe().getAttribute('data-probe')).toBe('near');
    expect(observed()).toEqual([]);
  });

  it('looks 600 px ahead unless told otherwise', () => {
    render(<Probe />);
    reach(probe());
    render(<Probe margin='100px' />);
    expect(observed()).toHaveLength(1);
  });

  it('is near at once where the browser can’t tell', () => {
    uninstall();
    render(<Probe />);
    expect(probe().getAttribute('data-probe')).toBe('near');
  });
});
