import React, { useId } from 'react';
// Components
import StampScene from './StampScene';
// Utils
import { stampModelFor, stampTextureFor, stampTintFor, stampValueFor } from '@/utils/scrapbook/stampModel';
import { sceneCaption, sceneLook } from '@/utils/scrapbook/stampScenes';
import { stampOutline } from '@/utils/scrapbook/stampOutlines';
// Styles: its own, so a stamp looks the same wherever it's stuck
import '@/styles/postageStamp.css';

// A name longer than this is set a size smaller along the stamp's foot, so it fits whole
const LONG_NAME = 9;
// A block of four's stamps, each a quarter of the one picture
const BLOCK = [0, 1, 2, 3];
// The cancelling's wavy lines, across to the ring postmark
const CANCEL_WAVES = [12, 18, 24, 30, 36].map((y) => `M0 ${y} q5 -2.4 10 0 t10 0 t10 0 t10 0 t10 0 t10 0`).join(' ');

const svgId = (id, prefix) => `${prefix}${id.replace(/[^a-zA-Z0-9_-]/g, '')}`;

// A shaped stamp's white paper, its perforations cut out of it
function Paper({ outline }) {
  const maskId = svgId(useId(), 'sp');
  return (
    <svg className='scrap-postage-paper' viewBox={`0 0 100 ${outline.height}`} focusable='false'>
      <defs>
        <mask id={maskId} maskUnits='userSpaceOnUse' x='-5' y='-5' width='110' height={outline.height + 10}>
          <path d={outline.path} className='scrap-paper-keep' />
          {outline.holes.map(([x, y]) => (
            <circle key={`${x}:${y}`} cx={x} cy={y} r={outline.hole} className='scrap-paper-hole' />
          ))}
        </mask>
      </defs>
      <path d={outline.path} className='scrap-paper-sheet' mask={`url(#${maskId})`} />
    </svg>
  );
}

// A shaped stamp's engraved line round the inside of its print
function Frame({ outline }) {
  const { ellipse, points } = outline.frame;
  return (
    <svg className='scrap-postage-frame' viewBox={`0 0 100 ${outline.height}`} focusable='false'>
      {ellipse ? <ellipse cx={ellipse.cx} cy={ellipse.cy} rx={ellipse.rx} ry={ellipse.ry} /> : <polygon points={points.map((p) => p.join(' ')).join(' ')} />}
    </svg>
  );
}

// The cancelling: wavy lines across the stamp and a ring postmark half off its edge
function Cancel() {
  return (
    <svg className='scrap-postage-cancel' viewBox='0 0 100 50' focusable='false'>
      <path d={CANCEL_WAVES} strokeWidth='1.4' />
      <circle cx='80' cy='24' r='16' strokeWidth='1.6' />
      <circle cx='80' cy='24' r='11.6' strokeWidth='0.8' />
      <text x='80' y='23'>POSTE</text>
      <text x='80' y='30' className='scrap-cancel-small'>
        PAID
      </text>
    </svg>
  );
}

/**
 * A postage stamp stuck on the page: a printed picture in an engraved frame, its value in a
 * corner and the place's name along its foot, on white paper with perforated edges (25 Dec 2026,
 * the user: the old ones were "ugly", a redesign). Decorative: the page names the place in words.
 * Its picture: `doodle` (the scene picked for the country, stampScenes.js sceneForPlace) as a
 * little scene (art/StampScene.jsx), on the place's deep shade when `code` is given too (a
 * landmark page's and the cover's; 25 Dec 2026, the user: "replace any stamps on the site with
 * these") or else on its book's field (a country page's; styles/scrapbook.css, by `data-paper`),
 * with a stamp's words along its foot, never the place's (utils/scrapbook/stampScenes.js; the
 * user: "these are not supposed to be country stamps they are just supposed to be cool looking
 * stamps"); else the place's own (`code` alone, now only in the lab): its most famous
 * landmark model on a deep shade picked for it (utils/scrapbook/stampModel.js; the travel posters
 * went, the user: "replace all the stamps with posters like that"), the mountains scene for a
 * place with no model, and the place's name along its foot. Each printed with a texture of its
 * own (stampTextureFor; the user: "cant just have these horizontal lines on everything"). A
 * scene's stamp takes the scene's look (stampScenes.js sceneLook; the user: "do all of them"):
 * upright, tall, wide, square, a triangle (point up or down), a diamond, round, an oval, a hexagon
 * or an octagon (their paper cut out in utils/scrapbook/stampOutlines.js; the user: "do more of
 * the different shape ones"), or a block of four with one picture across it and the words on the
 * sheet's margin; its value;
 * an overprint; cancelled; printed in gold. A place's own stamp is upright, with a value picked
 * for the place. `loading` the model's picture's (lazy, unless it's at the page's top). Every
 * stamp is in the postage stamps lab (pages/dev/PostageStampLabPage.jsx).
 */
function PostageStamp({ code, place, doodle = null, className = '', style, loading = 'lazy' }) {
  const own = !doodle && code;
  const model = own ? stampModelFor(code) : null;
  // A place's deep shade, on its own stamp or on a scene picked for it (`code` with `doodle`: a
  // landmark page's and the cover's); a country page's scene takes its book's field
  const tint = code ? stampTintFor(code) : null;
  const look = doodle ? sceneLook(doodle) : { ...sceneLook(null), value: own ? stampValueFor(code) : '25' };
  const words = doodle ? sceneCaption(doodle) : place;
  // Its print's texture (lines, dots, rays…), by its scene or its place, so the stamps vary
  const texture = stampTextureFor(doodle || code || 'mountains');
  const outline = stampOutline(look.shape);
  const art = (part = null) =>
    model ? (
      <img src={model.url} alt='' loading={loading} decoding='async' draggable='false' className='scrap-postage-model' />
    ) : (
      <StampScene name={doodle || 'mountains'} part={part} />
    );
  const value = <span className='scrap-postage-value'>{look.value}</span>;
  const name = (
    <span className='scrap-postage-name' data-long={words && words.length > LONG_NAME ? '' : undefined}>
      {words}
    </span>
  );
  return (
    <span
      aria-hidden='true'
      className={`scrap-postage ${className}`}
      style={tint ? { '--stamp-field': `var(--${tint})`, ...style } : style}
      data-postage-stamp={model ? model.name : ''}
      data-postage-kind={model ? 'model' : 'drawn'}
      data-tinted={tint ? '' : undefined}
      data-texture={texture}
      data-shape={look.shape}
      data-cut={outline ? '' : undefined}
      data-gold={look.gold ? '' : undefined}
      data-cancelled={look.cancelled ? '' : undefined}
    >
      <span className='scrap-postage-body'>
        {look.shape === 'block' ? (
          <span className='scrap-postage-sheet'>
            {BLOCK.map((part) => (
              <span key={part} className='scrap-postage-face'>
                <span className='scrap-postage-print'>
                  <span className='scrap-postage-art' data-scene=''>
                    {art(part)}
                  </span>
                  {value}
                </span>
              </span>
            ))}
            {name}
          </span>
        ) : (
          <span className='scrap-postage-face' style={outline ? { aspectRatio: `100 / ${outline.height}` } : undefined}>
            {outline ? <Paper outline={outline} /> : null}
            <span className='scrap-postage-print' style={outline ? { clipPath: outline.print } : undefined}>
              <span className='scrap-postage-art' data-scene={model ? undefined : ''}>
                {art()}
              </span>
              {value}
              {name}
              {look.overprint ? <span className='scrap-postage-overprint'>{look.overprint}</span> : null}
            </span>
            {outline ? <Frame outline={outline} /> : null}
          </span>
        )}
      </span>
      {look.cancelled ? <Cancel /> : null}
    </span>
  );
}

export default PostageStamp;
