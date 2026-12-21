// The design lab's loading section (dev server only, /dev/design-lab; 16 Dec 2026, the user's
// wish: "a new section to the bottom of that page for all our types of loading bars ... all just
// running on a endless loop ... and a list of where each type is used"). Each is the site's own
// component, drawn by components/designLab/LoaderSample.jsx, numbered like the buttons.
// `usedOn`: where it shows on the site. Keep it in step when one is added or moved.
// `wide`: drawn across the whole page.

export const LOADER_TYPES = [
  {
    id: 'map',
    wide: true,
    name: 'The map’s loading screen',
    about:
      'Passport stamps pressed all over the navy, the loading bar with its plane, bullet train and bus, and “Loading”. Here it plays one whole load (the bar creeping on by the clock, then filled by the map’s jobs), then starts again. Under reduced motion the plane, train and bus stay away. Components: MapStatusScreen, StampLoading, LoadingBar.',
    usedOn: [
      'Opening your map (/map and /maps/…), from the first frame: the sign-in check, the map page’s code, the map, then everything its panels need',
      'A shared map or trip link (/shared/…)',
      'A country’s own map (“Open country”), in the map’s place with the toolbar still usable',
    ],
  },
  {
    id: 'album',
    name: 'A dashed ring round a stamp',
    about:
      'A dashed red ring turning round a rubber stamp with the icon of what’s loading, over faint passport stamps, in a dashed box the shape of what’s coming: a panel’s whole page, a closed passport, a smaller card (a plan, a list, a dialog’s part), a postcard, or a slim row with the words beside the stamp (more of a list, search results). On a page with nothing else yet, in the site’s gold-edged card. The site’s loader everywhere but buttons (21 Dec 2026, the user’s wish). Stands still under reduced motion. Components: PanelEmptyState (busy; shape page, passport, fill, card, postcard or row), PageLoading (in the card).',
    usedOn: [
      'The photo album on the map (“Opening the album…”, a camera), and every wait inside it, filling the room under its buttons: a view’s or a folder’s photos and the photos a search chose (“Loading the photos…”), the folders (“Loading the folders…”), the tags (“Loading the tags…”)',
      'Life’s One Shots on the map, while its ticks or its photos’ credits load (“Opening Life’s One Shots…”, binoculars)',
      'The bucket list on the map (“Opening the bucket list…”, a clipboard)',
      'The passport page, passport-shaped (“Opening the passport…”, a passport)',
      'A page loading, in the gold-edged card: the trip page (a suitcase), the bucket list page (a clipboard), Wonders (a landmark), the credits (a camera), gifts (a gift), the print shop’s product, orders and an order (a shop, a parcel), comparing two maps (scales)',
      'A card, inside a card or dialog: the account page’s plan and leaving choices, the upgrade dialog, paying for a map and an admin’s membership dialog (a ticket); joining a challenge (a chequered flag) or a Vs (a medal), a gift’s page (a gift), an invite (an envelope), /welcome (a map); your maps and compare’s map list (a map); badges and goals (a suitcase), a badge’s story (an award), a pin (a pin); the Travel Desk (a plane), Print or download (photos), saved slideshows (a film), travel copies (a suitcase); every admin list (each its own icon)',
      'A postcard’s shape: the account page’s postcards (a stamp)',
      'The photo viewer opened from a stamp, filling the photo’s room (a camera)',
      'A slim row: more of the timeline (a clock), photos in the moment, slideshow, travel copy and passport photo pickers (a camera), the upload’s trip review (a calendar), the album’s search results as you type (a magnifier), travel copies’ map list and what fits (a map, a suitcase)',
      'The stamp alone, no box, where the thing itself is the box: over the poster preview while a new one draws (a printer), the verify email page (an envelope)',
    ],
  },
  {
    id: 'spinner',
    name: 'The standard spinner',
    about: 'A ring with a turning arc. Spins under reduced motion too. Only ever inside a button while it works (21 Dec 2026, the user’s wish); anywhere else is the dashed ring round a stamp. Component: LoadingSpinner (xs in buttons).',
    usedOn: [
      'Inside a button while it works: log in, sign up, forgot and reset password, change email and password; the account page’s save name, avatar, resend the verification email, sign out other devices, download my data and delete my account',
    ],
  },
  {
    id: 'panelFallback',
    name: 'A map panel still downloading',
    about:
      'The photo album’s loading page in a rounded panel card, standing in for a map panel whose code hasn’t arrived yet (only on a slow connection: the panels are fetched behind the loading screen). The ring turns round the panel’s own icon, or the camera when it has none. Component: MapPanelFallback (icons and words in utils/map/panelLoading.js).',
    usedOn: [
      'Any map panel opened before its code has arrived: statistics, the country list, a country’s ticket, Settings, the timeline, badges and goals, Life’s One Shots, the bucket list, capital cities, strings, the trips and planning one, where to go next, feedback, your maps, a pin, the photo album',
      'The camera for the rest: the unplaced photos and adding photos',
      'The photo album and Life’s One Shots: at their own size, wide and the whole height, so nothing changes size as they take over',
    ],
  },
  {
    id: 'saving',
    name: 'A small saving spinner',
    about: 'A tiny ring beside a line’s name while its change saves; its room is always kept, so nothing moves. Component: SavingSpinner.',
    usedOn: ['Settings, “Custom design”: “Show this map in its own design”, names, grid, the hover colour, country colours'],
  },
  {
    id: 'upload',
    name: 'A file’s upload bar',
    about:
      'A thin bar under each file in the upload list, with its percentage (and megabytes for a big video), filled in the video maker’s bar’s gold. Component: PhotoUploadItem.',
    usedOn: [
      'Add photos on the map (the upload panel)',
      'Photos uploaded in a moment’s form, a pin’s visit, a Life’s One Shot and a trip page',
    ],
  },
  {
    id: 'zip',
    name: 'The browser’s own progress bar',
    about:
      'The browser’s own bar, drawn by the browser in its own way (the site asks for its gold), with how far it’s got and Stop. Shown here as Print or download’s. Components: PrintDownloadPart; the import and the photo scan draw the same bar.',
    usedOn: [
      'Print or download: each zip as it’s made (a country, a trip, the whole map)',
      'Importing from Polarsteps (photos brought)',
      'Scanning a folder of photos (reading them, then uploading them)',
    ],
  },
  {
    id: 'video',
    name: 'The video maker’s bar',
    about: 'A rounded bar with a thin edge, filling in the site’s deeper gold as the video is drawn and encoded. Component: VideoProgressBar.',
    usedOn: ['The statistics panel’s “Make a video”, while it makes one'],
  },
  {
    id: 'picture',
    name: 'A picture still loading',
    about:
      'The picture blurred, faded and pulsing until it has loaded; a country poster also has the dashed ring turning round a map stamp over it (no passport stamps behind). Components: AppImage (PICTURE_LOADING_CLASS, loadingIcon), PictureLoading.',
    usedOn: [
      'With the map stamp, country posters: a country’s ticket, the hover card, the poster viewer, a celebration, a slideshow’s title cards, the year in travel, the month pages',
      'The blur alone: a country guide’s poster, the account page’s avatar, the Christmas invite’s picture and the “not found” page’s cat',
    ],
  },
];
