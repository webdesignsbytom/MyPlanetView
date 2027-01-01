import { render } from '@testing-library/react';
import { renderToString } from 'react-dom/server';
import { describe, expect, it, vi } from 'vitest';

vi.mock('@/utils/functions/usDates', () => ({ usesUsDates: () => true }));

import useUsDates from '@/hooks/useUsDates';

function Shown() {
  return <p>{useUsDates() ? 'us' : 'uk'}</p>;
}

describe('useUsDates', () => {
  it('is false in the build, so a pre-rendered page’s first render matches it', () => {
    expect(renderToString(<Shown />)).toContain('uk');
  });

  it('is the browser’s answer once on screen', () => {
    const { container } = render(<Shown />);
    expect(container.textContent).toBe('us');
  });
});
