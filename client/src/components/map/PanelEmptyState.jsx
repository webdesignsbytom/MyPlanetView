import React, { useId } from 'react';
// The stamps (the account page's backdrop and the loading screen draw them too)
import { ARC_PATH, PASSPORT_STAMPS, TILE_H, TILE_W, drawStamp } from '@/components/common/passportStampArt';
import IconStamp from '@/components/common/IconStamp';

/**
 * A map panel with nothing in it yet (the timeline, the trips, where to go next; 17 Nov 2026,
 * the user's wish: a bare line of text in an empty panel looked bad): a page of the passport
 * waiting for its first stamp. A big round rubber stamp with the panel's icon, a title, what
 * goes here, `steps` (`[{ icon, text }]`: how to add the first), and `children` (the buttons)
 * over the passport stamps, faint in deep red. It fills its panel (MapPanel `fill`), at least
 * 22rem tall.
 * `busy`: the same page while the panel's first list loads (the photo album; 27 Nov 2026, the
 * user's wish: a small spinner at the top looked bad), a status, a dashed ring turning round
 * the stamp (still with reduced motion), and the title its words, not a heading.
 * `shape`: `page` fills its panel; `passport` is a closed passport's shape, upright with round
 * corners, as wide as its card (components/passport/PassportLoading.jsx, the passport page while
 * the book loads; 16 Dec 2026, the user's wish: "a passport shaped loading container" in place
 * of a card with a spinner).
 * `wide`: `children` get a box wider than the steps' (the photo album's tags, a row of chips on
 * the page; 17 Dec 2026, the user's wish: a few tags left the album empty under them).
 * `titleId`: the title's id, which names the page (`aria-labelledby`).
 *
 * The smaller shapes are for loading anywhere else on the site (21 Dec 2026, the user's wish: the
 * old spinner only in buttons, everywhere else "a custom loading spinner based on what its loading
 * ... with a container around it. in the shape of whatever is loading"): `card`, a lower box with a
 * smaller stamp, for a part of a card or a dialog (a plan, a list); `postcard`, a postcard's shape
 * (3:2); `row`, a slim strip with the stamp beside its words, under a list while more of it loads
 * and in a search's results.
 */
const SHAPES = {
  page: 'min-h-[22rem] rounded-lg',
  passport: 'aspect-[88/125] w-full rounded-xl',
  // As big as the box it's in (the share dialog's loading stamp fills the room its contents will take)
  fill: 'min-h-0 rounded-lg',
  card: 'min-h-[12rem] rounded-lg',
  postcard: 'aspect-[3/2] w-full max-w-md justify-self-center rounded-sm',
  row: 'rounded-lg',
};

// Each shape's layout, stamp and title: the big ones a 7rem stamp, the smaller a 5rem, a row's 3rem
// beside its words
const LOOKS = {
  big: { box: 'content-center justify-items-center gap-4 px-5 py-8 text-center', stamp: 'w-28', title: 'text-2xl' },
  small: { box: 'content-center justify-items-center gap-3 px-5 py-5 text-center', stamp: 'w-20', title: 'text-xl' },
  row: { box: 'grid-cols-[auto_minmax(0,1fr)] items-center justify-items-start gap-3 px-4 py-3 text-left', stamp: 'w-12', title: 'text-base' },
};
const lookOf = (shape) => (shape === 'row' ? LOOKS.row : shape === 'card' || shape === 'postcard' ? LOOKS.small : LOOKS.big);

function PanelEmptyState({ icon, title, text = null, steps = [], busy = false, shape = 'page', wide = false, titleId = undefined, children }) {
  const arc = `${useId()}-arc`;
  const Title = busy ? 'p' : 'h3';
  const look = lookOf(shape);
  return (
    <section
      role={busy ? 'status' : undefined}
      aria-labelledby={titleId}
      data-panel-busy={busy ? '' : undefined}
      data-shape={shape}
      className={`paper-aged relative grid overflow-hidden border-2 border-dashed border-poster-brown/50 ${look.box} ${SHAPES[shape] ?? SHAPES.page}`}
    >
      <svg aria-hidden='true' viewBox={`0 0 ${TILE_W} ${TILE_H}`} preserveAspectRatio='xMidYMid slice' className='pointer-events-none absolute inset-0 h-full w-full'>
        <defs>
          <path id={arc} d={ARC_PATH} />
        </defs>
        {PASSPORT_STAMPS.map((stamp, i) => (
          <React.Fragment key={i}>{drawStamp(stamp, arc, 'opacity-[0.07]', 'deep')}</React.Fragment>
        ))}
      </svg>

      <span className={`relative grid ${look.stamp}`}>
        <IconStamp icon={icon} busy={busy} />
      </span>
      <Title id={titleId} className={`relative -rotate-1 font-travel ${look.title} uppercase leading-tight tracking-wide text-poster-red-deep`}>
        {title}
      </Title>
      {text ? <p className='relative max-w-xs text-sm leading-relaxed'>{text}</p> : null}
      {steps.length ? (
        <ol className='relative grid w-full max-w-xs gap-2 text-left'>
          {steps.map((step) => (
            <li key={step.text} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 rounded-md bg-poster-paper/70 px-3 py-2 text-sm'>
              <span aria-hidden='true' className='grid h-8 w-8 place-items-center rounded-full border-2 border-poster-brown/60 bg-paper-cream text-poster-red'>
                {step.icon}
              </span>
              <span>{step.text}</span>
            </li>
          ))}
        </ol>
      ) : null}
      {children ? <div className={`relative grid w-full gap-2 ${wide ? 'max-w-3xl' : 'max-w-xs'}`}>{children}</div> : null}
    </section>
  );
}

export default PanelEmptyState;
