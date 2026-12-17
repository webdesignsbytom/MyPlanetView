/**
 * The site's rows of tabs (components/common/PanelTabs.jsx): Settings', the Strings panel's and
 * Life's One Shots' (17 Dec 2026, the user's pick from the design lab: "use option 6 with burgandy
 * selected tabs"). Each tab is the map's "Hide the menus" tab (components/map/chrome/MenusTab.jsx)
 * stood upright (the user's wish: "the same tab design we have on the close windows button of the
 * menu"). MenusTab is 20 deep and 64 long, cut from two paths: its edge, and its paper 1.5px
 * inside. Here the same two outlines are turned to stand on their foot, scaled evenly to a tab
 * `height` (so the sloping sides keep its angle), with a flat top as long as the tab needs, as CSS
 * shape()s for clip-path (percentages and calc() work in shape(), so one outline fits any width;
 * Chrome 135, Safari 18.4). The paper keeps MenusTab's own 1.5px inset at every height.
 */

const px = (n) => `${Math.round(n * 100) / 100}px`;
const fromRight = (n) => `calc(100% - ${px(n)})`;

/**
 * `{ edge, paper, pad, scale }` for a tab `height` px tall: the two clip-path shapes, and the
 * room to leave at each side so words clear the sloping sides. The base of each is the bottom of
 * whatever it clips (100%), so a layer a little taller than `height` reaches further down.
 */
export function menuTabShapes(height) {
  const s = height / 20;
  // MenusTab's TAB_EDGE, upright: M0 20 C4 20 6 17 7 15 L14 4 C15.5 1.5 18 0 21 0 L43 0 … 64 20 Z
  const edge = [
    'shape(from 0 100%',
    `curve to ${px(7 * s)} ${px(15 * s)} with ${px(4 * s)} 100% / ${px(6 * s)} ${px(17 * s)}`,
    `line to ${px(14 * s)} ${px(4 * s)}`,
    `curve to ${px(21 * s)} 0 with ${px(15.5 * s)} ${px(1.5 * s)} / ${px(18 * s)} 0`,
    `line to ${fromRight(21 * s)} 0`,
    `curve to ${fromRight(14 * s)} ${px(4 * s)} with ${fromRight(18 * s)} 0 / ${fromRight(15.5 * s)} ${px(1.5 * s)}`,
    `line to ${fromRight(7 * s)} ${px(15 * s)}`,
    `curve to 100% 100% with ${fromRight(6 * s)} ${px(17 * s)} / ${fromRight(4 * s)} 100%`,
    'close)',
  ].join(', ');
  // MenusTab's TAB_PAPER, upright: each point its edge point moved in as MenusTab moves it
  const paper = [
    'shape(from 1.5px 100%',
    `curve to ${px(7 * s + 1.3)} ${px(15 * s + 0.6)} with ${px(4 * s + 1)} 100% / ${px(6 * s + 1.2)} ${px(17 * s)}`,
    `line to ${px(14 * s + 1.2)} ${px(4 * s + 0.8)}`,
    `curve to ${px(21 * s + 0.6)} 1.5px with ${px(15.5 * s + 1.1)} ${px(1.5 * s + 1.1)} / ${px(18 * s + 0.8)} 1.5px`,
    `line to ${fromRight(21 * s + 0.6)} 1.5px`,
    `curve to ${fromRight(14 * s + 1.2)} ${px(4 * s + 0.8)} with ${fromRight(18 * s + 0.8)} 1.5px / ${fromRight(15.5 * s + 1.1)} ${px(1.5 * s + 1.1)}`,
    `line to ${fromRight(7 * s + 1.3)} ${px(15 * s + 0.6)}`,
    `curve to ${fromRight(1.5)} 100% with ${fromRight(6 * s + 1.2)} ${px(17 * s)} / ${fromRight(4 * s + 1)} 100%`,
    'close)',
  ].join(', ');
  // Words clear the slope all the way up: room to where it rounds into the flat top
  return { edge, paper, pad: Math.round(17 * s), scale: s };
}

// Each tab's two layers, as MenusTab's: its edge, and its paper 1.5px inside it. `menu` is the
// menu tab's own (its edge the rule's colour, its paper the menu bar's); the rest the design lab's
// other choices for the chosen tab
export const TAB_LAYERS = Object.freeze({
  menu: Object.freeze({ edge: 'bg-poster-brown', paper: 'paper-aged-side' }),
  lit: Object.freeze({ edge: 'bg-atlas-gold-bright', paper: 'bg-atlas-raised' }),
  gold: Object.freeze({ edge: 'bg-atlas-gold-bright', paper: 'bg-atlas-gold' }),
  burgundy: Object.freeze({ edge: 'bg-atlas-gold', paper: 'bg-(--atlas-red-top)' }),
});

/**
 * How a row of tabs looks: the chosen tab's layers (`on`) and words (`onInk`), the others' words
 * (`offInk`; their layers always the menu tab's), whether the chosen one joins what it shows (its
 * layers over the rule, `join`), whether the tabs share the whole width (`wide`). The site's:
 * the lab's sixth, the tabs sharing the width, with the fourth's burgundy for the chosen one.
 */
export const PANEL_TAB_LOOK = Object.freeze({
  on: TAB_LAYERS.burgundy,
  onInk: 'text-atlas-cream',
  offInk: 'text-atlas-muted',
  join: true,
  wide: true,
});

// A tab's height: one line of words, or a name and its count, each clear of the slopes' top corners
export const tabHeight = (counted) => (counted ? 48 : 34);

// The rule the tabs stand on, the menu tab's edge's thickness
export const TAB_RULE_PX = 1.5;

/** The arrow keys, Home and End along a row of tabs: the tab to go to, or undefined. */
export function nextTabIndex(key, index, count) {
  return { ArrowRight: (index + 1) % count, ArrowLeft: (index - 1 + count) % count, Home: 0, End: count - 1 }[key];
}
