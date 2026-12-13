import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import useMapShortcuts from '@/hooks/useMapShortcuts';

// The map's keyboard shortcuts as the map page hears them (13 Dec 2026, the user's idea)

function Page({ enabled = true, canMove = true, onShortcut, onMapKey = () => {} }) {
  useMapShortcuts({ enabled, canMove, onShortcut });
  return (
    <main id='main-content' tabIndex={-1}>
      <svg role='application' tabIndex={0} aria-label='World map' onKeyDown={(e) => onMapKey(e.key)} />
      <input aria-label='Search' />
      <button type='button'>A stamp</button>
    </main>
  );
}

const open = (props = {}) => {
  const onShortcut = vi.fn();
  const onMapKey = vi.fn();
  const result = render(<Page onShortcut={onShortcut} onMapKey={onMapKey} {...props} />);
  const $ = (selector) => result.container.querySelector(selector);
  return { ...result, onShortcut, onMapKey, $ };
};

describe('useMapShortcuts', () => {
  it('runs a key’s shortcut, from the page or a control that isn’t a box', () => {
    const { onShortcut, $ } = open();
    fireEvent.keyDown(document.body, { key: 'g' });
    expect(onShortcut).toHaveBeenLastCalledWith('photos');
    fireEvent.keyDown($('button'), { key: 'H' });
    expect(onShortcut).toHaveBeenLastCalledWith('menus');
    fireEvent.keyDown(document.body, { key: '?', shiftKey: true });
    expect(onShortcut).toHaveBeenLastCalledWith('help');
    expect(onShortcut).toHaveBeenCalledTimes(3);
  });

  it('keeps the key from the page, so / opens no find bar', () => {
    open();
    const event = new KeyboardEvent('keydown', { key: '/', bubbles: true, cancelable: true });
    document.body.dispatchEvent(event);
    expect(event.defaultPrevented).toBe(true);
  });

  it('never runs one typed in a box, with Ctrl, Alt or Cmd, held down, or taken already', () => {
    const { onShortcut, $ } = open();
    fireEvent.keyDown($('input'), { key: 'g' });
    fireEvent.keyDown(document.body, { key: 'h', ctrlKey: true });
    fireEvent.keyDown(document.body, { key: 'g', metaKey: true });
    fireEvent.keyDown(document.body, { key: 'g', altKey: true });
    fireEvent.keyDown(document.body, { key: 'g', repeat: true });
    const taken = new KeyboardEvent('keydown', { key: 'g', bubbles: true, cancelable: true });
    taken.preventDefault();
    document.body.dispatchEvent(taken);
    expect(onShortcut).not.toHaveBeenCalled();
  });

  it('never runs one while a modal dialog is open', () => {
    const { onShortcut } = open();
    const dialog = document.createElement('div');
    dialog.setAttribute('role', 'dialog');
    dialog.setAttribute('aria-modal', 'true');
    document.body.appendChild(dialog);
    fireEvent.keyDown(document.body, { key: 'g' });
    expect(onShortcut).not.toHaveBeenCalled();
    dialog.remove();
    fireEvent.keyDown(document.body, { key: 'g' });
    expect(onShortcut).toHaveBeenCalledWith('photos');
  });

  it('does nothing while turned off', () => {
    const { onShortcut, onMapKey } = open({ enabled: false });
    fireEvent.keyDown(document.body, { key: 'g' });
    fireEvent.keyDown(document.body, { key: 'ArrowLeft' });
    expect(onShortcut).not.toHaveBeenCalled();
    expect(onMapKey).not.toHaveBeenCalled();
  });

  it('moves the map with the arrows from the page, focusing it, as if it had the focus', () => {
    const { onShortcut, onMapKey, $ } = open();
    fireEvent.keyDown(document.body, { key: 'ArrowLeft' });
    expect(onMapKey).toHaveBeenLastCalledWith('ArrowLeft');
    expect(document.activeElement).toBe($('svg'));
    fireEvent.keyDown($('#main-content'), { key: '+' });
    expect(onMapKey).toHaveBeenLastCalledWith('+');
    expect(onShortcut).not.toHaveBeenCalled();
  });

  it('leaves the arrows alone on a control, in a box, or while a panel is open', () => {
    const { onMapKey, $, rerender, onShortcut } = open();
    fireEvent.keyDown($('button'), { key: 'ArrowDown' });
    fireEvent.keyDown($('input'), { key: 'ArrowDown' });
    expect(onMapKey).not.toHaveBeenCalled();
    rerender(<Page onShortcut={onShortcut} onMapKey={onMapKey} canMove={false} />);
    fireEvent.keyDown(document.body, { key: 'ArrowDown' });
    expect(onMapKey).not.toHaveBeenCalled();
  });

  it('stops listening once the page goes', () => {
    const { onShortcut, unmount } = open();
    unmount();
    fireEvent.keyDown(document.body, { key: 'g' });
    expect(onShortcut).not.toHaveBeenCalled();
  });
});
