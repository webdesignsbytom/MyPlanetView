import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import MapDesignSection from '@/components/map/design/MapDesignSection';
import useMapDesignEditor from '@/hooks/useMapDesignEditor';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';

vi.mock('@/hooks/useMapDesignEditor', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));

const DESIGN = { shown: true, countries: { FR: '#ff0000' }, names: '#101010', grid: null, hover: '#00ff00', picture: null };
const MAP = { id: 'map-1', name: 'Our trips', designs: { starry: DESIGN } };

const editor = (overrides = {}) => ({
  design: DESIGN,
  status: { state: 'idle', error: '' },
  saving: new Set(),
  picture: { busy: false, progress: 0 },
  change: vi.fn(),
  setCountryColour: vi.fn(),
  choosePicture: vi.fn(),
  removePicture: vi.fn(),
  ...overrides,
});

const open = (props = {}) => render(<MapDesignSection map={MAP} styleId='starry' onDesignChange={() => {}} {...props} />);

describe('MapDesignSection', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useMustVerifyEmail.mockReturnValue(false);
  });

  it('edits the design of the map’s style, and says so', () => {
    const preview = { get: () => null, subscribe: () => () => {} };
    const onDesignChange = vi.fn();
    useMapDesignEditor.mockReturnValue(editor());
    const { container } = open({ preview, onDesignChange });
    expect(useMapDesignEditor).toHaveBeenCalledWith({ mapId: 'map-1', style: 'starry', design: DESIGN, onDesignChange, preview });
    expect(container.querySelector('[data-map-design-editor]')).not.toBeNull();
    // The user's words (18 Dec 2026)
    expect(screen.getByText('Customise the Starry night style. Each style keeps its own design.')).toBeTruthy();
    expect(screen.getByText('This map’s design').tagName).toBe('H3');
  });

  // The switch is there with no design yet, off: switching it on makes one (18 Dec 2026, the user's design)
  it('gives another style its own design, or none, its switch off', () => {
    const e = editor({ design: null });
    useMapDesignEditor.mockReturnValue(e);
    open({ styleId: 'mono' });
    expect(useMapDesignEditor.mock.calls[0][0]).toMatchObject({ style: 'mono', design: null });
    expect(screen.getByText('Customise the Black and white style. Each style keeps its own design.')).toBeTruthy();
    const box = screen.getByLabelText('Show this map in its own design');
    expect(box.checked).toBe(false);
    fireEvent.click(box);
    expect(e.change).toHaveBeenCalledWith({ shown: true });
  });

  it('switches the design on and off', () => {
    const e = editor({ design: { ...DESIGN, shown: false } });
    useMapDesignEditor.mockReturnValue(e);
    open();
    const box = screen.getByLabelText('Show this map in its own design');
    expect(box.checked).toBe(false);
    fireEvent.click(box);
    expect(e.change).toHaveBeenCalledWith({ shown: true });
  });

  it('changes the names’, grid’s and hovered country’s colours', () => {
    const e = editor();
    useMapDesignEditor.mockReturnValue(e);
    open();
    expect(screen.getByLabelText('Country names').value).toBe('#101010');
    expect(screen.getByLabelText('Country highlight when hovered').value).toBe('#00ff00');
    fireEvent.input(screen.getByLabelText('Grid lines'), { target: { value: '#222222' } });
    fireEvent.input(screen.getByLabelText('Country highlight when hovered'), { target: { value: '#333333' } });
    fireEvent.click(screen.getByLabelText('Country names: reset to the default colour'));
    expect(e.change.mock.calls).toEqual([[{ grid: '#222222' }], [{ hover: '#333333' }], [{ names: null }]]);
  });

  // How the places been to show is the map's, in every style (25 Nov 2026, the user's wish):
  // VisitedLookSection, above this one
  it('leaves how the places been to show to the map’s own section', () => {
    useMapDesignEditor.mockReturnValue(editor());
    const { container } = open();
    expect(container.querySelector('[data-visited-look]')).toBeNull();
    expect(screen.queryByLabelText('Visited country colour')).toBeNull();
  });

  // 25 Nov 2026, the user's wish: the strings' colours "all in one place", the Strings panel
  it('leaves the strings’ colours to the Strings panel, and says so', () => {
    useMapDesignEditor.mockReturnValue(editor({ design: { ...DESIGN, string: '#c0ffee' } }));
    const { container } = open();
    expect(screen.queryByLabelText('String colour')).toBeNull();
    expect(container.querySelector('[data-string-colours] span').textContent).toBe('String colours');
    expect(container.querySelector('[data-string-colours-moved]').textContent).toBe('In the Strings panel, opened from the country list');
    // Nothing to press for someone who can't open it
    expect(container.querySelector('[data-string-colours] button')).toBeNull();
  });

  // 18 Dec 2026, the user's wishes: the way straight to the Strings panel, "a proper button"
  it('opens the Strings panel with its own button, for someone who can', () => {
    useMapDesignEditor.mockReturnValue(editor());
    const onOpenStrings = vi.fn();
    const { container } = open({ onOpenStrings });
    const strings = container.querySelector('[data-string-colours]');
    // Beside the country colours, as the sea is beside the colours above
    expect(strings.closest('[data-settings-column]').getAttribute('data-settings-column')).toBe('right');
    expect(container.querySelector('[data-country-colours]').closest('[data-settings-column]').getAttribute('data-settings-column')).toBe('left');
    expect(strings.querySelector('[data-string-colours-moved]').textContent).toBe('Visited and planned, in the Strings panel');
    const button = strings.querySelector('button');
    expect(button.textContent).toBe('Open Strings');
    // The site's quiet button, as "Choose colours"
    expect(button.className).toContain('btn-paper');
    expect(button.className).toBe(screen.getByText('Choose colours').className);
    fireEvent.click(button);
    expect(onOpenStrings).toHaveBeenCalled();
  });

  it('colours a country, and puts every one back', () => {
    const e = editor();
    useMapDesignEditor.mockReturnValue(e);
    open();
    expect(screen.getByText(/^1 of \d+ coloured your way$/)).toBeTruthy();
    fireEvent.click(screen.getByText('Choose colours'));
    // The list is a dialog in <body>
    fireEvent.input(document.body.querySelector('[data-design-place="JP"] input'), { target: { value: '#444444' } });
    expect(e.setCountryColour).toHaveBeenCalledWith('JP', '#444444');
    fireEvent.click(screen.getByText('Reset every country').closest('button'));
    expect(e.change).toHaveBeenCalledWith({ countries: {} });
  });

  it('randomises the countries’ colours with a button under "Choose colours", the same size and look', () => {
    const e = editor();
    useMapDesignEditor.mockReturnValue(e);
    open();
    const button = screen.getByText('Randomise colours').closest('button');
    expect(button.className).toBe(screen.getByText('Choose colours').className);
    fireEvent.click(button);
    expect(e.change).toHaveBeenCalledTimes(1);
    const { countries } = e.change.mock.calls[0][0];
    // Every country gets one; Antarctica keeps the style's ice
    expect(Object.keys(countries)).toEqual(expect.arrayContaining(['FR', 'RU', 'US', 'GB']));
    expect(countries.AQ).toBeUndefined();
  });

  it('hands the picture to the editor, and locks uploads for an unverified address', () => {
    const e = editor();
    useMapDesignEditor.mockReturnValue(e);
    useMustVerifyEmail.mockReturnValue(true);
    const { container } = open();
    expect(screen.getByText('Choose a picture').disabled).toBe(true);
    const file = new File(['x'], 'sea.png', { type: 'image/png' });
    fireEvent.change(container.querySelector('[data-design-picture-input]'), { target: { files: [file] } });
    expect(e.choosePicture).toHaveBeenCalledWith(file);
  });

  // 14 Dec 2026, the user's wish: no "Saved." line making the text jump, a spinner by the line
  it('shows a spinner by each line saving, and tells only screen readers it saved', () => {
    useMapDesignEditor.mockReturnValue(editor({ status: { state: 'saving', error: '' }, saving: new Set(['names', 'countries']) }));
    const { unmount, container } = open();
    expect(screen.getByText('Saving…').className).toContain('sr-only');
    const section = container.querySelector('[data-map-design-editor]');
    expect(section.getAttribute('data-design-status')).toBe('saving');
    const spinning = [...container.querySelectorAll('[data-saving]')];
    expect(spinning).toHaveLength(2);
    expect(spinning[0].parentElement.textContent).toBe('Country names');
    expect(spinning[1].parentElement.textContent).toBe('Country colours');
    // The others keep their room, hidden, so nothing moves
    expect(container.querySelectorAll('[aria-hidden="true"].invisible').length).toBeGreaterThan(0);
    unmount();
    useMapDesignEditor.mockReturnValue(editor({ status: { state: 'saved', error: '' } }));
    const second = open();
    expect(screen.getByText('Saved.').className).toContain('sr-only');
    expect(second.container.querySelector('[data-saving]')).toBeNull();
    second.unmount();
    useMapDesignEditor.mockReturnValue(editor({ status: { state: 'idle', error: 'The design could not be saved.' } }));
    open();
    expect(screen.getByRole('alert').textContent).toBe('The design could not be saved.');
  });
});
