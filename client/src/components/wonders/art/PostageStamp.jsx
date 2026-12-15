import React from 'react';
// Components
import Doodle from './Doodle';
// Utils
import { posterUrl, postersFor } from '@/utils/map/posterData';

/**
 * A postage stamp stuck on the page, its edges perforated: the place's travel poster as its
 * picture (the mountains drawn on it for a place with none), the place's name along its foot.
 * Decorative: the page names the place in words. `loading` the picture's (lazy, unless it's at the
 * page's top).
 */
function PostageStamp({ code, place, className = '', style, loading = 'lazy' }) {
  const poster = postersFor(code)[0] || null;
  return (
    <span aria-hidden='true' className={`scrap-postage ${className}`} style={style} data-postage-stamp={poster ? poster.name : ''}>
      <span className='scrap-postage-face'>
        {poster ? (
          <picture className='contents'>
            <source type='image/avif' srcSet={posterUrl(poster.name, 'avif')} />
            <img src={posterUrl(poster.name, 'webp')} alt='' loading={loading} decoding='async' draggable='false' className='scrap-postage-picture' />
          </picture>
        ) : (
          <span className='scrap-postage-blank'>
            <Doodle name='mountains' className='w-4/5' pen={1.4} />
          </span>
        )}
        <span className='scrap-postage-name'>{place}</span>
      </span>
    </span>
  );
}

export default PostageStamp;
