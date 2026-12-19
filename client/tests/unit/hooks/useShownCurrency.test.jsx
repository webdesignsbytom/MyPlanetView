import { describe, expect, it } from 'vitest';
import { act, render } from '@testing-library/react';
import { renderToString } from 'react-dom/server';
import useShownCurrency from '@/hooks/useShownCurrency';
import { pickCurrency } from '@/utils/plans/currency';

function Shown({ billing = null }) {
  return <p data-currency>{useShownCurrency(billing)}</p>;
}

const shown = (container) => container.querySelector('[data-currency]').textContent;

describe('useShownCurrency', () => {
  it('is US dollars in the pre-render, whatever the browser picked', () => {
    expect(renderToString(<Shown />)).toContain('USD');
  });

  it('follows this browser’s pick, and every change of it', () => {
    const { container } = render(<Shown />);
    expect(shown(container)).toBe('GBP');
    act(() => pickCurrency('AUD'));
    expect(shown(container)).toBe('AUD');
  });

  it('takes the account’s currency once its billing is known', () => {
    const { container, rerender } = render(<Shown billing={{ currency: 'CAD' }} />);
    expect(shown(container)).toBe('CAD');
    act(() => pickCurrency('EUR'));
    expect(shown(container)).toBe('CAD');
    rerender(<Shown billing={{}} />);
    expect(shown(container)).toBe('EUR');
  });
});
