import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import DesignColourField from '@/components/map/design/DesignColourField';
import DesignCountryRow from '@/components/map/design/DesignCountryRow';
import DesignCountryColours from '@/components/map/design/DesignCountryColours';
import DesignPictureField from '@/components/map/design/DesignPictureField';
import { SplitUkProvider } from '@/hooks/useSplitUk';
import { colourablePlaces } from '@/utils/map/mapDesign';

describe('DesignColourField', () => {
  it('puts its name on a line of its own over the colour when stacked', () => {
    const { container, rerender } = render(<DesignColourField id='v' label='Visited country colour' value={null} usual='#334455' onChange={vi.fn()} />);
    const box = () => container.firstElementChild;
    expect(box().className).toContain('grid-cols-[minmax(0,1fr)_auto_auto]');
    rerender(<DesignColourField id='v' label='Visited country colour' value={null} usual='#334455' onChange={vi.fn()} stacked />);
    // The reset right beside the colour, the name's width going to the last column
    expect(box().className).toContain('grid-cols-[auto_minmax(0,1fr)]');
    expect(box().className).toContain('justify-items-start');
    expect(screen.getByText('Visited country colour', { selector: 'label' }).parentElement.className).toContain('col-span-2');
  });

  // 19 Dec 2026: the Strings panel's "?" beside "String colour"
  it('puts something beside its name, before the saving spinner', () => {
    const { container } = render(
      <DesignColourField id='s' label='String colour' value={null} usual='#334455' onChange={vi.fn()} help={<button type='button'>?</button>} />,
    );
    const name = container.querySelector('label').parentElement;
    expect([...name.children].map((el) => el.tagName)).toEqual(['LABEL', 'BUTTON', expect.any(String)]);
    expect(name.children[1].textContent).toBe('?');
  });

  it('shows the usual colour until one is chosen, and goes back to it', () => {
    const onChange = vi.fn();
    const { rerender } = render(<DesignColourField id='names' label='Country names' value={null} usual='#334455' onChange={onChange} />);
    const input = screen.getByLabelText('Country names');
    expect(input.getAttribute('type')).toBe('color');
    expect(input.value).toBe('#334455');
    expect(screen.getByLabelText('Country names: reset to the default colour').disabled).toBe(true);
    fireEvent.input(input, { target: { value: '#aa0000' } });
    expect(onChange).toHaveBeenCalledWith('#aa0000');
    rerender(<DesignColourField id='names' label='Country names' value='#aa0000' usual='#334455' onChange={onChange} />);
    fireEvent.click(screen.getByLabelText('Country names: reset to the default colour'));
    expect(onChange).toHaveBeenLastCalledWith(null);
    // No opacity but the strings'
    expect(screen.queryByLabelText('Country names opacity')).toBeNull();
  });

  // 14 Dec 2026, the user's wishes: no gold frame round the colour (its size as it was), and
  // an icon, not "Usual"
  it('is the colour with no frame, its old size, and resets with an icon button', () => {
    const { container } = render(<DesignColourField id='names' label='Country names' value='#aa0000' usual='#334455' onChange={() => {}} />);
    const input = screen.getByLabelText('Country names');
    expect(input.className).toContain('h-9 w-12');
    expect(input.className).toContain('border-0');
    expect(input.className).not.toContain('rounded-full');
    expect(input.className).not.toContain('ring-');
    expect(input.className).not.toContain('border-poster-brown');
    const reset = container.querySelector('[data-reset-colour]');
    expect(reset.getAttribute('aria-label')).toBe('Country names: reset to the default colour');
    expect(reset.getAttribute('title')).toBe('Reset to the default colour');
    expect(reset.querySelector('svg')).not.toBeNull();
    expect(reset.textContent).toBe('');
    expect(container.textContent).not.toContain('Usual');
  });

  it('shows a small spinner by its name while saving, its room kept while not', () => {
    const { container, rerender } = render(<DesignColourField id='names' label='Country names' value='#aa0000' usual='#334455' onChange={() => {}} />);
    const spinner = container.querySelector('label').nextElementSibling;
    expect(spinner.getAttribute('aria-hidden')).toBe('true');
    expect(spinner.className).toContain('invisible');
    expect(container.querySelector('[data-saving]')).toBeNull();
    rerender(<DesignColourField id='names' label='Country names' value='#aa0000' usual='#334455' onChange={() => {}} saving />);
    expect(container.querySelector('[data-saving]')).not.toBeNull();
    expect(container.querySelector('[data-saving]').className).not.toContain('invisible');
    // Its name stays the label's alone
    expect(screen.getByLabelText('Country names').getAttribute('type')).toBe('color');
  });

  // See-through strings (25 Nov 2026, the user's wish): an opacity slider under the picker
  it('with `alpha`, sets the opacity on a slider and keeps it when the colour changes', () => {
    const onChange = vi.fn();
    const field = (value) => <DesignColourField id='string' label='String colour' value={value} usual='#c8102e' onChange={onChange} alpha />;
    const { rerender } = render(field(null));
    const slider = screen.getByLabelText('String colour opacity');
    expect(slider.getAttribute('type')).toBe('range');
    expect(slider.value).toBe('100');
    expect(slider.getAttribute('aria-valuetext')).toBe('100%');
    expect(screen.getByText('100%').tagName).toBe('OUTPUT');
    // From the usual colour: the usual red, half see-through
    fireEvent.change(slider, { target: { value: '50' } });
    expect(onChange).toHaveBeenLastCalledWith('#c8102e80');

    rerender(field('#1d4ed866'));
    expect(screen.getByLabelText('String colour').value).toBe('#1d4ed8');
    expect(slider.value).toBe('40');
    expect(screen.getByText('40%')).toBeTruthy();
    // A new colour keeps the opacity; fully opaque again drops its digits
    fireEvent.input(screen.getByLabelText('String colour'), { target: { value: '#00aa00' } });
    expect(onChange).toHaveBeenLastCalledWith('#00aa0066');
    fireEvent.change(slider, { target: { value: '100' } });
    expect(onChange).toHaveBeenLastCalledWith('#1d4ed8');
    expect(slider.getAttribute('min')).toBe('10');
  });
});

describe('DesignCountryRow', () => {
  it('colours one place and puts it back', () => {
    const onChange = vi.fn();
    const { container } = render(
      <ul>
        <DesignCountryRow code='FR' name='France' colour='#123456' usual='#ffffff' onChange={onChange} />
      </ul>,
    );
    expect(container.querySelector('li').getAttribute('data-design-place')).toBe('FR');
    const input = screen.getByLabelText('Colour of France');
    expect(input.value).toBe('#123456');
    fireEvent.input(input, { target: { value: '#654321' } });
    expect(onChange).toHaveBeenCalledWith('FR', '#654321');
    fireEvent.click(screen.getByLabelText('France: reset to the default colour'));
    expect(onChange).toHaveBeenLastCalledWith('FR', null);
  });

  it('starts from the usual colour, with nothing to put back', () => {
    render(
      <ul>
        <DesignCountryRow code='FR' name='France' colour={null} usual='#ffffff' onChange={() => {}} />
      </ul>,
    );
    expect(screen.getByLabelText('Colour of France').value).toBe('#ffffff');
    expect(screen.getByLabelText('France: reset to the default colour').disabled).toBe(true);
  });
});

describe('DesignCountryColours', { timeout: 20000 }, () => {
  const open = (props = {}, splitUk = false) => {
    const onChange = vi.fn();
    const onResetAll = vi.fn();
    const result = render(
      <SplitUkProvider value={splitUk}>
        <DesignCountryColours countries={{}} usual={{ '--map-visit-1': '#111111', '--map-ice': '#eeeeee' }} onChange={onChange} onResetAll={onResetAll} {...props} />
      </SplitUkProvider>,
    );
    return { ...result, onChange, onResetAll };
  };
  // The list is a dialog over Settings, put in <body> (18 Dec 2026, the user's choice)
  const rows = () => document.body.querySelectorAll('[data-design-place]');
  const place = (code) => document.body.querySelector(`[data-design-place="${code}"]`);

  it('keeps the countries behind a button, in a dialog, saying how many are coloured', () => {
    const { container } = open();
    expect(screen.getByText('The map style’s own colours')).toBeTruthy();
    const button = screen.getByText('Choose colours');
    expect(button.getAttribute('aria-expanded')).toBe('false');
    expect(rows().length).toBe(0);
    fireEvent.click(button);
    expect(button.getAttribute('aria-expanded')).toBe('true');
    const dialog = screen.getByRole('dialog', { name: 'Country colours' });
    // In <body>, not inside the panel
    expect(container.contains(dialog)).toBe(false);
    expect(dialog.querySelector('[data-country-colours-dialog]')).not.toBeNull();
    expect(rows().length).toBe(colourablePlaces(false).length);
    // Antarctica, never a pole
    expect(place('AQ')).not.toBeNull();
    expect(place('XN')).toBeNull();
    // Closed with its close stamp
    fireEvent.click(screen.getByLabelText('Close', { selector: 'button' }));
    expect(rows().length).toBe(0);
    expect(button.getAttribute('aria-expanded')).toBe('false');
  });

  it('lists the UK’s nations on a map that splits it', () => {
    open({}, true);
    fireEvent.click(screen.getByText('Choose colours'));
    expect(place('XC')).not.toBeNull();
    expect(place('GB')).toBeNull();
  });

  it('finds a place by name, accents and case aside', () => {
    open();
    fireEvent.click(screen.getByText('Choose colours'));
    fireEvent.change(screen.getByLabelText('Find a country'), { target: { value: 'SAO TOME' } });
    expect([...rows()].map((r) => r.getAttribute('data-design-place'))).toEqual(['ST']);
    fireEvent.change(screen.getByLabelText('Find a country'), { target: { value: 'zzz' } });
    expect(screen.getByText('No country is called that.')).toBeTruthy();
  });

  it('counts the places coloured, and puts them all back', () => {
    const { onResetAll, onChange } = open({ countries: { FR: '#ff0000', JP: '#00ff00' } });
    expect(screen.getByText(`2 of ${colourablePlaces(false).length} coloured your way`)).toBeTruthy();
    fireEvent.click(screen.getByText('Choose colours'));
    expect(place('FR').querySelector('input').value).toBe('#ff0000');
    fireEvent.input(place('PE').querySelector('input'), { target: { value: '#0000ff' } });
    expect(onChange).toHaveBeenCalledWith('PE', '#0000ff');
    fireEvent.click(screen.getByText('Reset every country').closest('button'));
    expect(onResetAll).toHaveBeenCalled();
  });
});

describe('DesignPictureField', () => {
  const field = (props = {}) => {
    const onChoose = vi.fn();
    const onRemove = vi.fn();
    const result = render(<DesignPictureField picture={null} busy={false} progress={0} locked={false} onChoose={onChoose} onRemove={onRemove} {...props} />);
    return { ...result, onChoose, onRemove, input: result.container.querySelector('[data-design-picture-input]') };
  };

  // "Ocean Background" (21 Dec 2026, the user's wish), a dashed box with a picture icon (18 Dec 2026, the user's design)
  it('offers to choose a picture for the sea', () => {
    const { input, container } = field();
    expect(screen.getByText('Ocean Background')).toBeTruthy();
    expect(screen.queryByText('The sea')).toBeNull();
    expect(screen.getByText('No picture selected')).toBeTruthy();
    expect(container.querySelector('[data-design-picture-buttons]')).not.toBeNull();
    expect(input.getAttribute('accept')).toBe('image/*');
    expect(input.getAttribute('aria-label')).toBe('Choose a picture for the sea');
    const click = vi.spyOn(input, 'click');
    fireEvent.click(screen.getByText('Choose a picture'));
    expect(click).toHaveBeenCalled();
    expect(screen.queryByText('Remove the picture')).toBeNull();
  });

  it('hands over the file chosen', () => {
    const { input, onChoose } = field();
    const file = new File(['x'], 'sea.png', { type: 'image/png' });
    fireEvent.change(input, { target: { files: [file] } });
    expect(onChoose).toHaveBeenCalledWith(file);
  });

  it('shows the picture there now, to change or remove', () => {
    const { container, onRemove } = field({ picture: { url: 'https://x/sea.webp' } });
    expect(container.querySelector('img').getAttribute('src')).toBe('https://x/sea.webp');
    expect(screen.getByText('Change the picture')).toBeTruthy();
    fireEvent.click(screen.getByText('Remove the picture'));
    expect(onRemove).toHaveBeenCalled();
  });

  it('says how the upload is going', () => {
    field({ busy: true, progress: 0 });
    expect(screen.getByText('Getting the picture ready…')).toBeTruthy();
    field({ busy: true, progress: 0.42 });
    expect(screen.getByText('Uploading the picture: 42%')).toBeTruthy();
  });

  it('locks uploading, not removing, until the address is verified', () => {
    field({ locked: true, picture: { url: 'u' } });
    expect(screen.getByText(/to add a picture/)).toBeTruthy();
    expect(screen.getByText('Change the picture').disabled).toBe(true);
    expect(screen.getByText('Remove the picture').disabled).toBe(false);
  });
});
