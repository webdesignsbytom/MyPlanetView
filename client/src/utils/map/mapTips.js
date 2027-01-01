// The tips the map page opens with (components/map/MapTipsDialog.jsx; 17 Nov 2026, the
// user's wish: phones can go full screen, and few would find it). They show once a visit
// while the viewer's setting `showTips` is on; the dialog's box turns it off, Settings back
// on, and Settings' "Show the tips" (the toolbar's "Tips" until 24 Nov 2026) opens them any time (23 Nov 2026, the
// user's wish: one tip at a time, with Previous and Next). No imports: the e2e fixtures read
// the key.

// sessionStorage: the tips have shown in this visit (on any map)
export const TIPS_SHOWN_KEY = 'mpv:mapTipsShown';

/**
 * The tips for this screen, in order: [{ id, title, text }].
 * `phone`: PHONE_QUERY matches; `touch`: no pointer that hovers; `fullscreen`: the browser
 * can put the page full screen (the phone menu's "Full screen"; an iPhone's Safari can't);
 * `standalone`: the installed app, with no browser bars to hide; `posters`: the hover
 * postcard is switched on; `appName`: the name under the home-screen icon. `install`: how
 * this phone adds the site to its home screen (18 Nov 2026, the user's wish: say it can): 'prompt'
 * (the browser has offered: the tip has an Install button, `action: 'install'`), 'ios'
 * (Share, Add to Home Screen) or 'menu' (the browser's own menu). `share`: this viewer can
 * share the map (its owner or a co-owner, never through a share link): the last tip says a
 * link needs no app and no account to open (23 Nov 2026, the user's wish). `design`: this viewer
 * can change the map's design (its owner, a co-owner or, since 2 Jan 2027, an editor): a tip says
 * the places been to can show as a colour of their choosing, a badge, or both (25 Nov 2026, the
 * user's wish). `settings`: false for a visitor, who has no Settings (2 Jan 2027, the browser test
 * run's finding 40), so no tip sends them there.
 */
export function mapTips({ phone, touch, fullscreen, standalone, posters, appName, install = 'menu', share = false, design = false, settings = true }) {
  const tips = [];
  if (phone && !standalone) {
    const how = {
      prompt: 'Add it, and it opens from its own icon on your home screen, full screen, with no browser bars.',
      ios: 'Tap Share, then Add to Home Screen, and it opens from its own icon, full screen, with no browser bars.',
      menu: 'Open your browser’s menu and choose Install app or Add to Home screen, and it opens from its own icon, full screen, with no browser bars.',
    }[install];
    tips.push({
      id: 'install',
      // A website, never called an app (7 Dec 2026, the user's wish)
      title: 'Add it to your home screen',
      text: `${appName} is a website, so there’s nothing to download from an app store. ${how}`,
      ...(install === 'prompt' ? { action: 'install' } : {}),
    });
    // An iPhone's Safari can't go full screen: installing is the way (the tip above)
    if (fullscreen) {
      tips.push({
        id: 'fullscreen',
        title: 'Full screen',
        text: 'Open the Menu and choose Full screen: the browser’s bars go, and the map has the whole screen.',
      });
    }
  }
  const press = touch ? 'Tap' : 'Click';
  const poster = touch ? 'Press and hold one to see its poster.' : 'Rest the pointer on one to see its poster.';
  tips.push({
    id: 'countries',
    title: 'Countries',
    text: `${press} a country to open its ticket: its photos, moments and landmarks.${posters ? ` ${poster}` : ''}`,
  });
  if (design) {
    tips.push({
      id: 'visitedLook',
      title: 'Where you’ve been',
      text: 'Each place you’ve been wears a star badge. In Settings, under Places you’ve been, you can fill them all with one colour of your choosing, or gold, silver or bronze, instead, or have both, in every map style: everyone who opens the map sees it that way.',
    });
  }
  tips.push({
    id: 'countryMap',
    title: 'A country’s own map',
    text: 'In a country’s ticket, Open country shows it on its own: its states or provinces to colour in, your own pins, and a little model of a famous landmark.',
  });
  tips.push({
    id: 'moving',
    title: 'Moving around',
    text: touch ? 'Drag the map to move it, and pinch or double-tap to zoom in.' : 'Drag the map to move it, and scroll or double-click to zoom in.',
  });
  // A visitor's: the map's statistics, not "your", and no Settings (2 Jan 2027, findings 38 and 40)
  const stats = settings ? 'your statistics' : 'the statistics';
  const more = settings ? (phone ? ' Settings, in there too, brings these tips back any time.' : ' Settings, near the bottom, brings these tips back any time.') : '';
  tips.push({
    id: 'tools',
    title: 'The map’s tools',
    text: phone
      ? `Every tool is in the Menu at the top right: ${stats}, trips, the photo album and more.${more}`
      : `The stamps at the top right are the map’s tools: ${stats}, trips, the photo album and more.${more}`,
  });
  if (share) {
    tips.push({
      id: 'share',
      title: 'Share your map',
      text: 'Share this map gives you a link to send. Anyone can open it in their browser and see your map, photos and trips: no app to install and no account needed.',
    });
  }
  return tips;
}
