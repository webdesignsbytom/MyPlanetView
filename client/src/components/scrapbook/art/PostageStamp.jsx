import React from 'react';
// Components
import StampScene from './StampScene';
// Utils
import { stampModelFor, stampTextureFor, stampTintFor } from '@/utils/scrapbook/stampModel';
import { sceneCaption } from '@/utils/scrapbook/stampScenes';

// A name longer than this is set a size smaller along the stamp's foot, so it fits whole
const LONG_NAME = 9;

/**
 * A postage stamp stuck on the page: a printed picture in an engraved frame, its value in a
 * corner and the place's name along its foot, on white paper with perforated edges (25 Dec 2026,
 * the user: the old ones were "ugly", a redesign). Decorative: the page names the place in words.
 * Its picture: `doodle` (a country page's, the book's drawing) as a little scene
 * (art/StampScene.jsx) on its book's field (styles/scrapbook.css, by the page's `data-paper`),
 * with a stamp's words along its foot, never the place's (utils/scrapbook/stampScenes.js; the
 * user: "these are not supposed to be country stamps they are just supposed to be cool looking
 * stamps"); else the place's own (`code`, a landmark page's and the cover's): its most famous
 * landmark model on a deep shade picked for it (utils/scrapbook/stampModel.js; the travel posters
 * went, the user: "replace all the stamps with posters like that"), the mountains scene for a
 * place with no model, and the place's name along its foot. Each printed with a texture of its
 * own (stampTextureFor; the user: "cant just have these horizontal lines on everything").
 * `loading` the model's picture's (lazy, unless it's at the page's top). Every stamp is in the
 * postage stamps lab (pages/dev/PostageStampLabPage.jsx).
 */
function PostageStamp({ code, place, doodle = null, className = '', style, loading = 'lazy' }) {
  const own = !doodle && code;
  const model = own ? stampModelFor(code) : null;
  const tint = own ? stampTintFor(code) : null;
  const words = doodle ? sceneCaption(doodle) : place;
  // Its print's texture (lines, dots, rays…), by its scene or its place, so the stamps vary
  const texture = stampTextureFor(doodle || code || 'mountains');
  return (
    <span
      aria-hidden='true'
      className={`scrap-postage ${className}`}
      style={tint ? { '--stamp-field': `var(--${tint})`, ...style } : style}
      data-postage-stamp={model ? model.name : ''}
      data-postage-kind={model ? 'model' : 'drawn'}
      data-tinted={tint ? '' : undefined}
      data-texture={texture}
    >
      <span className='scrap-postage-face'>
        <span className='scrap-postage-print'>
          <span className='scrap-postage-art' data-scene={model ? undefined : ''}>
            {model ? (
              <img src={model.url} alt='' loading={loading} decoding='async' draggable='false' className='scrap-postage-model' />
            ) : (
              <StampScene name={doodle || 'mountains'} />
            )}
          </span>
          <span className='scrap-postage-value'>25</span>
          <span className='scrap-postage-name' data-long={words && words.length > LONG_NAME ? '' : undefined}>
            {words}
          </span>
        </span>
      </span>
    </span>
  );
}

export default PostageStamp;
