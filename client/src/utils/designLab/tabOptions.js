/**
 * The design lab's "Tabs" (17 Dec 2026, the user's wish: "we will be working on the selector
 * tabs ... check of any others and label them on the lab page"): every row of tabs the site has,
 * then the rows of buttons that work like tabs (one chosen at a time, each showing a different
 * part), in the order the lab numbers them. `tabs` is true for a real tab row (screen readers hear
 * tabs, the arrow keys move between them); the others are buttons pressed one at a time. `usedOn`
 * says where each is, `components` which components draw it (a test checks every row of tabs on
 * the site is here), `ground` what it sits on there ('card', a panel or dialog's navy; 'paper', the
 * bucket list page's cream), `wide` when it takes the whole width. Their classes are
 * utils/layout/tabStyles.js. Keep this in step when a row of tabs is added or moved.
 */
export const TAB_TYPES = Object.freeze([
  {
    id: 'panel',
    name: 'Panel tabs',
    tabs: true,
    about: 'The menu tab stood up, sharing the width on a gold rule: the chosen one burgundy, joined to what it shows. Capitals in the book serif. Component: PanelTabs.',
    // Settings' "How it looks" and "This map" were these until 18 Dec 2026 (the user's redesign): a
    // list down its side; the Strings panel's Visited and Planned until 19 Dec 2026 (the user's
    // redesign): a dropdown with each kind's count
    usedOn: ['Nowhere on the site just now: the Strings panel’s Visited and Planned were these until 19 Dec 2026, a dropdown since'],
    components: ['PanelTabs'],
    ground: 'card',
  },
  {
    // 18 Dec 2026, the user's redesign of Settings
    id: 'settingsSide',
    name: 'Settings’ list',
    tabs: false,
    about: 'A list down the side, each part its gold icon and name; the one showing burgundy with a gold edge, a dashed line between how the map looks and the map itself. On a phone the list is all there is until one is pressed. Component: SettingsNav.',
    usedOn: ['Settings: Map style, Visited places, Custom design, Map overlays, Map details, Preferences, then This map, Plan, Import and download'],
    components: ['SettingsNav', 'SettingsPanel'],
    ground: 'card',
  },
  {
    // Its three lists were the panel tabs until 17 Dec 2026, the user's redesign: a dropdown
    // ("Wildlife 28/80") and each list's chapters
    id: 'lists',
    name: 'Life’s One Shots’ chapters',
    tabs: false,
    about: 'A list’s chapters down the side, each a slim ticket: its icon on a stub behind a punched perforation, its name and how many are ticked; the chapter showing a burgundy ticket beside it. On a phone the chapters are all there is until one is pressed. Component: OneShotChapters.',
    usedOn: ['Life’s One Shots: each list’s chapters (Wildlife’s On safari, Asia, The Americas…)'],
    components: ['OneShotChapters', 'OneShotsPanel'],
    ground: 'card',
  },
  {
    id: 'album',
    name: 'Pressed keys',
    tabs: false,
    about: 'Raised keys with a ledge under them, the chosen one pressed in and gold. Component: PressedChoices.',
    // The photo album's five views were these keys until 17 Dec 2026 (the user's redesign): a dropdown
    usedOn: ['A country’s ticket: its trip albums (Every photo, then a trip each)', 'The photo album, By country: a country’s trips'],
    components: ['PressedChoices', 'CountryPanel', 'AlbumFolderView'],
    ground: 'card',
    wide: true,
  },
  {
    // 17 Dec 2026, the user's redesign of the photo album
    id: 'albumSide',
    name: 'The photo album’s list',
    tabs: false,
    about: 'A list down the side, each row a slim ticket: its photo filling the stub (else its icon as a gold stamp), a dashed perforation punched at both ends, its name, a count and an arrow; the one showing burgundy. A year opens to its months, smaller tickets set in. On a phone the list is all there is until one is pressed. Component: AlbumSidebar.',
    usedOn: ['The photo album: By date taken (the years and months), By country, By trip, Search by tag (the tags)'],
    components: ['AlbumSidebar', 'AlbumDateView', 'AlbumFolderView', 'AlbumTagView', 'MapPhotosPanel'],
    ground: 'card',
  },
  {
    id: 'postcard',
    name: 'The postcard’s photo tabs',
    tabs: false,
    about: 'Dashed boxes two to a row, each with how many photos it has; the chosen one aged paper with a solid edge, a lock on the ones a free plan can’t use.',
    usedOn: ['Send a postcard: The photo on the front (City, Wilderness, Landmarks, Your photo)'],
    components: ['PostcardPictureFields'],
    ground: 'card',
  },
  {
    id: 'owner',
    name: 'Dashed choices',
    tabs: false,
    about: 'Dashed boxes, the chosen one solid on paper. Component: BadgeOwnerSwitch.',
    usedOn: ['Badges and goals on a family’s map: Whose badges (Everyone, then each traveller)', 'A new badge’s Share a picture, when several came at once: Which one to share'],
    components: ['BadgeOwnerSwitch', 'AwardShareDialog'],
    ground: 'card',
  },
  {
    id: 'bucket',
    name: 'The bucket list’s filters',
    tabs: false,
    about: 'The site’s raised navy buttons on the cream, each with its count; the chosen one gold.',
    usedOn: ['The bucket list page: All, To do, Completed', 'Its navy copy (development only): the same as cream pills'],
    components: ['BucketListSection'],
    ground: 'paper',
  },
  {
    id: 'period',
    name: 'Navy buttons, the chosen one burgundy',
    tabs: false,
    about: 'The site’s blue secondary buttons side by side, the chosen one the burgundy call to action.',
    usedOn: [
      'Admin overview, Where sign-ups come from: Last 30 days, All time',
      'Life’s One Shots on a wide screen, in its header: Wildlife, Nature’s wonders, Journeys and feats (a dropdown where they don’t fit)',
    ],
    components: ['AdminSignupSourcesSection', 'OneShotsPanel'],
    ground: 'card',
  },
  {
    id: 'admin',
    name: 'The admin’s filters',
    tabs: false,
    about: 'Small blue buttons under “Show”, each with its count, the chosen one burgundy, as many to a row as fit; on a phone the site’s dropdown instead.',
    usedOn: ['Admin, Feedback: Show (All, New, In progress, Done, Won’t do)', 'Admin, Print shop: Show (All paid, then each status)'],
    components: ['AdminStatusFilter', 'AdminFeedbackMainContainer', 'AdminShopPage'],
    ground: 'card',
    wide: true,
  },
]);

/**
 * New tab designs to choose from (17 Dec 2026, the user's wishes: "tabs just next to each other
 * but not overlapping, the same tab design we have on the close windows button of the menu on
 * the map page", then "i just want some tabs at the top all equal height ... we just want tabs
 * at the top", no box round what they show; folder tabs, tried the same day, went). Every one is
 * MenusTab's shape stood upright (utils/layout/panelTabs.js, components/common/PanelTabs.jsx), in its edge and paper, all
 * one height, a little apart, on a rule in its edge colour; they differ in how the chosen one
 * shows. Drawn with TAB_SAMPLE_SETS (components/designLab/SideTabsSample.jsx).
 */
export const SIDE_TAB_DESIGNS = Object.freeze([
  {
    id: 'joined',
    name: 'The menu tab, the chosen one joined',
    about: 'Every tab the menu tab exactly. The chosen one joins what it shows, the rule gone under it, as the menu tab joins the menu bar; its words gold.',
  },
  {
    id: 'lit',
    name: 'The chosen one lit',
    about: 'Every tab on the rule. The chosen one a lighter navy with a bright gold edge and gold words; the others as the menu tab, their words dimmer.',
  },
  {
    id: 'gold',
    name: 'Gold for the chosen one',
    about: 'The chosen one filled gold with navy words, as the site’s gold buttons; the others the menu tab.',
  },
  {
    id: 'burgundy',
    name: 'Burgundy for the chosen one',
    about: 'The chosen one in the site’s burgundy with cream words; the others the menu tab.',
  },
  {
    id: 'icons',
    name: 'With icons',
    about: 'As the first, with an icon before each name, as the menu tab has its arrow.',
  },
  {
    id: 'wide',
    name: 'Filling the width',
    about: 'As the first, the tabs sharing the whole width equally, as the panels’ tabs did before.',
  },
  {
    id: 'site',
    name: 'Filling the width, burgundy for the chosen one (now)',
    about: 'The sixth with the fourth’s burgundy for the chosen one, joined to what it shows: the site’s PanelTabs (the Strings panel’s, Settings’ and Life’s One Shots’ until their redesigns).',
  },
]);

/**
 * More tab designs (17 Dec 2026, the user's wish: "im not happy with any of the tabs really.
 * design some more options and add them to the design page. dont delete old designs just add new
 * ones"), numbered on from SIDE_TAB_DESIGNS so every design on the lab has its own number. All
 * tabs along the top, one height in a row, nothing round what they show; drawn with
 * TAB_SAMPLE_SETS (components/designLab/MoreTabsSample.jsx, its shapes styles/tabLab.css).
 */
export const MORE_TAB_DESIGNS = Object.freeze([
  {
    id: 'underline',
    name: 'A gold line under the chosen one',
    about: 'Just the words, sharing the width on a thin line; a bright gold bar under the chosen one, its words gold, the others quieter.',
  },
  {
    id: 'segmented',
    name: 'One pill, the chosen part gold',
    about: 'The tabs in one rounded track pressed into the panel; the chosen part a raised gold pill with navy words.',
  },
  {
    id: 'tickets',
    name: 'Tickets',
    about: 'Each tab a ticket with a notch bitten out of each end and a torn line by its stub; the chosen one burgundy.',
  },
  {
    id: 'tags',
    name: 'Luggage tags',
    about: 'Each tab a luggage tag pointing left, with its punched hole; the chosen one a cream tag with navy words.',
  },
  {
    id: 'stamps',
    name: 'Rubber stamps',
    about: 'Each tab a stamp with a double edge; the chosen one bright gold and pressed at a slight tilt, the others faint.',
  },
  {
    id: 'ribbon',
    name: 'The map’s ribbon for the chosen one',
    about: 'The words on a gold line; the chosen one on the map banner’s burgundy ribbon, its ends cut in a V, stitched in gold.',
  },
  {
    id: 'rounded',
    name: 'Rounded tabs with curved feet',
    about: 'Round-topped tabs whose sides curve out into the line, side by side; the chosen one lighter, joined to what it shows.',
  },
  {
    id: 'tiles',
    name: 'Tiles with an icon',
    about: 'Each tab a tile with its icon in a ring over its name, sharing the width; the chosen one raised with a gold edge.',
  },
  {
    id: 'flight',
    name: 'A flight path',
    about: 'The names along a dotted flight path, a stop under each; a plane on the path under the chosen one, its name gold.',
  },
  {
    id: 'brass',
    name: 'Brass plates',
    about: 'Each tab a plate with a rivet in each corner; the chosen one polished brass with its words engraved in navy.',
  },
  {
    id: 'topEdge',
    name: 'Cards with a gold top',
    about: 'Plain round-cornered tabs on a line, each topped with a strip; the chosen one’s strip bright gold, joined to what it shows.',
  },
  {
    id: 'postage',
    name: 'Postage stamps',
    about: 'Each tab a stamp with perforated edges and a fine frame; the chosen one a cream stamp with navy words.',
  },
]);

// What the new designs are drawn with: Settings' two tabs and Life's One Shots' three, with counts,
// as they were when the designs were drawn (both are lists down the side now)
export const TAB_SAMPLE_SETS = Object.freeze({
  settings: Object.freeze({
    name: 'Settings',
    tabs: Object.freeze([
      { label: 'How it looks', icon: 'palette' },
      { label: 'This map', icon: 'map' },
    ]),
  }),
  oneShots: Object.freeze({
    name: 'Life’s One Shots',
    tabs: Object.freeze([
      { label: 'Wildlife', count: '28 of 80', icon: 'paw' },
      { label: 'Nature’s wonders', count: '16 of 32', icon: 'mountain' },
      { label: 'Journeys and feats', count: '17 of 43', icon: 'route' },
    ]),
  }),
});

