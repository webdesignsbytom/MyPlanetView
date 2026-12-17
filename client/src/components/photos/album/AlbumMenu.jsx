import React, { useEffect, useId, useRef, useState } from 'react';

/**
 * A button that opens a short list of choices under it (the photo album's "Slideshows" and its
 * sort; 17 Dec 2026, the user's redesign): a disclosure, `aria-expanded`, the list's buttons in
 * the page's tab order. Escape (its own: the panel stays open), a press anywhere else or a choice
 * closes it, focus back on its button. `button` is what the button shows, `label` its name (with
 * `title`, for an icon alone), `buttonClass` its look; `items` `[{ key, label, icon, onSelect,
 * current }]` (`current`: the one in use, marked `aria-pressed`). `align` 'end' opens it under the
 * button's right edge. `name` marks it for the tests (`data-album-menu`).
 */
function AlbumMenu({ name, label, button, buttonClass, items, title = undefined, align = 'end' }) {
  const listId = useId();
  const [open, setOpen] = useState(false);
  const boxRef = useRef(null);
  const buttonRef = useRef(null);

  useEffect(() => {
    if (!open) return undefined;
    const away = (event) => {
      if (!boxRef.current?.contains(event.target)) setOpen(false);
    };
    document.addEventListener('pointerdown', away);
    return () => document.removeEventListener('pointerdown', away);
  }, [open]);

  const close = () => {
    setOpen(false);
    buttonRef.current?.focus();
  };

  return (
    <div
      ref={boxRef}
      className='relative grid'
      data-album-menu={name}
      onKeyDown={(event) => {
        if (event.key === 'Escape' && open) {
          // Only the list closes, not the panel it's in (useMapPanel leaves a handled key alone)
          event.preventDefault();
          close();
        }
      }}
    >
      <button
        ref={buttonRef}
        type='button'
        aria-label={label}
        title={title}
        aria-expanded={open}
        aria-controls={listId}
        onClick={() => setOpen((was) => !was)}
        className={buttonClass}
      >
        {button}
      </button>
      {open ? (
        <ul
          id={listId}
          aria-label={label}
          className={`absolute top-[calc(100%+0.5rem)] z-30 grid w-max min-w-52 max-w-[80vw] overflow-hidden rounded-lg border border-atlas-gold-muted bg-atlas-deep shadow-lift ${align === 'end' ? 'right-0' : 'left-0'}`}
        >
          {items.map((item) => (
            <li key={item.key} className='grid'>
              <button
                type='button'
                aria-pressed={item.current === undefined ? undefined : Boolean(item.current)}
                onClick={() => {
                  close();
                  item.onSelect();
                }}
                data-album-menu-item={item.key}
                className={`grid cursor-pointer grid-cols-[1.25rem_minmax(0,1fr)] items-center gap-3 px-4 py-2.5 text-left text-sm text-atlas-cream transition hover:bg-atlas-gold/10 focus-visible:outline-offset-[-3px] motion-reduce:transition-none ${item.current ? 'font-semibold text-atlas-gold-bright' : ''}`}
              >
                <span aria-hidden='true' className='grid place-items-center text-atlas-gold'>
                  {item.icon ?? null}
                </span>
                <span>{item.label}</span>
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}

export default AlbumMenu;
