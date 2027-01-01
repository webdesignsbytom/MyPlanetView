// The share cards' three looks (utils/shareCard/ticketCards.js, /dev/share-cards), each a ticket on
// its ground with the world faint across both: the cream ticket on navy, the navy ticket on the
// cream, and the navy ticket saying "Admit one" on burgundy. Each look's classes: its ground, the
// world's lines on the ground and on the ticket, the ticket, the punched notches (the ground's
// colour), and its words' colours.
const NAVY_WORDS = Object.freeze({
  ticket: 'stub-ticket',
  faceWorld: 'bg-atlas-gold opacity-20',
  barcode: '',
  corner: 'text-atlas-gold',
  kicker: 'text-atlas-gold',
  title: 'text-atlas-cream',
  tick: 'text-atlas-gold',
  line: 'border-atlas-gold-muted',
  figure: 'text-atlas-cream',
  label: 'text-atlas-muted',
  from: 'text-atlas-gold',
  price: 'text-atlas-title',
  note: 'text-atlas-muted',
  ink: 'text-atlas-gold',
});
export const TICKET_THEMES = Object.freeze({
  cream: Object.freeze({
    ground: 'bg-atlas-night',
    groundWorld: 'bg-atlas-gold opacity-25',
    notch: 'bg-atlas-night',
    ticket: 'stub-ticket stub-ticket-cream atlas-tokens-cream',
    faceWorld: 'bg-atlas-deep opacity-15',
    // The barcode in the navy, as the cream share card's
    barcode: '[--atlas-gold-muted:var(--atlas-deep)]',
    corner: 'text-atlas-deep',
    kicker: 'text-(--cream-gold)',
    title: 'text-atlas-deep',
    tick: 'text-(--cream-gold)',
    line: 'border-(--cream-edge)',
    figure: 'text-atlas-deep',
    label: 'text-(--cream-muted)',
    from: 'text-(--cream-gold)',
    price: 'text-atlas-deep',
    note: 'text-(--cream-muted)',
    ink: 'text-atlas-deep',
  }),
  navy: Object.freeze({ ...NAVY_WORDS, ground: 'bg-atlas-paper', groundWorld: 'bg-atlas-deep opacity-15', notch: 'bg-atlas-paper' }),
  admit: Object.freeze({ ...NAVY_WORDS, ground: 'bg-(--atlas-red-top)', groundWorld: 'bg-atlas-gold opacity-20', notch: 'bg-(--atlas-red-top)', admit: true }),
});

// A punched notch where the perforation meets the ticket's edge, showing the ground
export const NOTCH = 'absolute -top-2.5 z-[2] size-5 rounded-full border border-atlas-gold-muted';

