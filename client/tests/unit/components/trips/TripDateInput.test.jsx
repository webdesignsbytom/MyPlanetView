import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import TripDateInput from '@/components/trips/TripDateInput';

const show = (props = {}) => render(<TripDateInput id='from' value='' onChange={() => {}} placeholder='Start date' {...props} />);

// 19 Dec 2026, the user's design of the trip planner: a calendar at the start of each day, and
// "Start date" or "End date" while it's empty
describe('TripDateInput', () => {
  it('is the browser’s date field with a calendar and its word while it’s empty', () => {
    const { container } = show();
    const input = container.querySelector('input');
    expect(input.type).toBe('date');
    expect(input.id).toBe('from');
    expect(input.hasAttribute('data-empty')).toBe(true);
    const word = container.querySelector('[data-trip-date-placeholder]');
    expect(word.textContent).toBe('Start date');
    // The label names the field; the word and the calendar are only drawn
    expect(word.getAttribute('aria-hidden')).toBe('true');
    expect(container.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    // After the field, so it goes as the field takes the focus
    expect(input.compareDocumentPosition(word) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(word.className).toContain('peer-focus:hidden');
  });

  it('shows the day once there is one, and passes on its changes, its earliest day and the form’s aria', () => {
    const onChange = vi.fn();
    const { container } = show({ value: '2027-09-01', onChange, min: '2027-08-01', ariaInvalid: true, ariaDescribedBy: 'from-error' });
    const input = container.querySelector('input');
    expect(input.value).toBe('2027-09-01');
    expect(input.hasAttribute('data-empty')).toBe(false);
    expect(container.querySelector('[data-trip-date-placeholder]')).toBeNull();
    expect(input.getAttribute('min')).toBe('2027-08-01');
    expect(input.getAttribute('aria-invalid')).toBe('true');
    expect(input.getAttribute('aria-describedby')).toBe('from-error');
    fireEvent.change(input, { target: { value: '2027-09-02' } });
    expect(onChange).toHaveBeenCalled();
  });

  it('opens the browser’s calendar on a press, and still takes typing where it can’t', () => {
    const { container } = show();
    const input = container.querySelector('input');
    input.showPicker = vi.fn();
    fireEvent.click(input);
    expect(input.showPicker).toHaveBeenCalledTimes(1);
    input.showPicker = vi.fn(() => {
      throw new DOMException('not allowed', 'NotAllowedError');
    });
    expect(() => fireEvent.click(input)).not.toThrow();
  });
});
