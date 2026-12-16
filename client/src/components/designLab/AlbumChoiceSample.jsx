import React from 'react';
// Icons
import { FaImages } from 'react-icons/fa';
// Components
import PressedChoices from '@/components/photos/PressedChoices';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { SAMPLE_ALBUMS } from '@/utils/buttonLab/buttonOptions';

const labelOf = (album) => `${album.title} (${album.count})`;

/**
 * The country ticket's photos-by-trip buttons in one of the button lab's designs (`design`, an
 * id of ALBUM_DESIGNS), the chosen album `value`, `onChange(key)`. Dev server only.
 */
function AlbumChoiceSample({ design, value, onChange }) {
  const group = { role: 'group', 'aria-label': 'Vietnam: photos by trip' };

  if (design === 'keys') {
    return (
      <PressedChoices
        label='Vietnam: photos by trip'
        name='lab-album'
        className='grid grid-cols-2 gap-2'
        value={value}
        onChange={onChange}
        options={SAMPLE_ALBUMS.map((album) => ({ key: album.key, label: labelOf(album) }))}
      />
    );
  }

  if (design === 'tabs') {
    return (
      <div {...group} className='grid grid-flow-col auto-cols-max gap-5 overflow-x-auto border-b border-atlas-gold-muted/40'>
        {SAMPLE_ALBUMS.map((album) => {
          const on = album.key === value;
          return (
            <button
              key={album.key}
              type='button'
              aria-pressed={on}
              onClick={() => onChange(album.key)}
              className={`whitespace-nowrap border-b-2 pb-2 text-sm transition ${
                on ? 'border-atlas-gold font-semibold text-atlas-gold' : 'border-transparent text-atlas-muted hover:text-atlas-cream'
              }`}
            >
              {album.title} <span className='opacity-70'>{album.count}</span>
            </button>
          );
        })}
      </div>
    );
  }

  if (design === 'segmented') {
    return (
      <div {...group} className='grid grid-cols-2 gap-1 rounded-lg border border-atlas-gold-muted/60 bg-atlas-deep p-1'>
        {SAMPLE_ALBUMS.map((album) => {
          const on = album.key === value;
          return (
            <button
              key={album.key}
              type='button'
              aria-pressed={on}
              onClick={() => onChange(album.key)}
              className={`truncate rounded-md px-3 py-1.5 text-sm transition ${
                on ? 'bg-atlas-gold font-semibold text-atlas-night' : 'text-atlas-cream hover:bg-atlas-field'
              }`}
            >
              {labelOf(album)}
            </button>
          );
        })}
      </div>
    );
  }

  if (design === 'chips') {
    return (
      <div {...group} className='grid grid-row-wrap gap-2'>
        {SAMPLE_ALBUMS.map((album) => {
          const on = album.key === value;
          return (
            <button
              key={album.key}
              type='button'
              aria-pressed={on}
              onClick={() => onChange(album.key)}
              className={`grid max-w-full grid-cols-[minmax(0,1fr)_auto] items-center gap-2 rounded-full border px-3 py-1 text-xs font-semibold transition ${
                on ? 'border-atlas-gold bg-atlas-gold text-atlas-night' : 'border-atlas-gold-muted/60 text-atlas-cream hover:border-atlas-gold'
              }`}
            >
              <span className='truncate'>{album.title}</span>
              <span className={`rounded-full px-1.5 ${on ? 'bg-atlas-night/15' : 'bg-atlas-field'}`}>{album.count}</span>
            </button>
          );
        })}
      </div>
    );
  }

  if (design === 'folders') {
    const chosen = SAMPLE_ALBUMS.find((album) => album.key === value);
    return (
      <div className='grid'>
        <div {...group} className='grid grid-flow-col auto-cols-max gap-1 overflow-x-auto'>
          {SAMPLE_ALBUMS.map((album) => {
            const on = album.key === value;
            return (
              <button
                key={album.key}
                type='button'
                aria-pressed={on}
                onClick={() => onChange(album.key)}
                className={`whitespace-nowrap rounded-t-lg border border-b-0 px-3 py-1.5 text-sm transition ${
                  on ? 'border-atlas-gold-muted/60 bg-atlas-field text-atlas-cream' : 'border-transparent bg-atlas-deep text-atlas-muted hover:text-atlas-cream'
                }`}
              >
                {album.title}
              </button>
            );
          })}
        </div>
        <div className='grid grid-cols-6 gap-1 rounded-b-lg rounded-tr-lg border border-atlas-gold-muted/60 bg-atlas-field p-2'>
          {Array.from({ length: 6 }, (_, i) => (
            <span key={i} aria-hidden='true' className='aspect-square rounded-sm bg-atlas-deep' />
          ))}
          <p className='col-span-6 text-xs text-atlas-muted'>{chosen?.count} photos</p>
        </div>
      </div>
    );
  }

  if (design === 'covers') {
    return (
      <div {...group} className='grid grid-cols-2 gap-2 sm:grid-cols-4'>
        {SAMPLE_ALBUMS.map((album) => {
          const on = album.key === value;
          return (
            <button
              key={album.key}
              type='button'
              aria-pressed={on}
              onClick={() => onChange(album.key)}
              className={`grid content-start gap-1 rounded-lg border p-1.5 text-start transition ${
                on ? 'border-atlas-gold bg-atlas-field' : 'border-atlas-gold-muted/40 hover:border-atlas-gold-muted'
              }`}
            >
              <span aria-hidden='true' className='grid aspect-[4/3] place-items-center rounded-md bg-atlas-deep text-xl text-atlas-gold-muted'>
                <FaImages />
              </span>
              <span className='truncate text-xs font-semibold'>{album.title}</span>
              <span className='text-xs text-atlas-muted'>{album.count} photos</span>
            </button>
          );
        })}
      </div>
    );
  }

  if (design === 'select') {
    return (
      <label className='grid gap-1.5 text-sm font-medium'>
        Show photos from
        <PlainOptionSelect
          value={value}
          onChange={(e) => onChange(e.target.value)}
          options={SAMPLE_ALBUMS.map((album) => ({ value: album.key, label: labelOf(album) }))}
        />
      </label>
    );
  }

  // 'list'
  return (
    <ul {...group} className='grid rounded-lg border border-atlas-gold-muted/50'>
      {SAMPLE_ALBUMS.map((album) => {
        const on = album.key === value;
        return (
          <li key={album.key} className='border-b border-atlas-gold-muted/30 last:border-b-0'>
            <button
              type='button'
              aria-pressed={on}
              onClick={() => onChange(album.key)}
              className='grid w-full grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 px-3 py-2 text-start text-sm hover:bg-atlas-field/60'
            >
              <span aria-hidden='true' className={`size-3.5 rounded-full border-2 ${on ? 'border-atlas-gold bg-atlas-gold' : 'border-atlas-gold-muted'}`} />
              <span className={`truncate ${on ? 'font-semibold text-atlas-gold' : ''}`}>{album.title}</span>
              <span className='text-xs text-atlas-muted'>{album.count}</span>
            </button>
          </li>
        );
      })}
    </ul>
  );
}

export default AlbumChoiceSample;
