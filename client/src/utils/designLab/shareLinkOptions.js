// The "Share the link" dialog drawn a few ways in the design lab (21 Dec 2026, the user's wish: "not
// a fan of this share section as well .. can we also copy it to the dev page and do a few
// redesigns"): the dialog as it is now (ShareCardDialog's `link`, drawn by its own parts, so it's
// always the site's), then new ones, each by components/designLab/shareLink/ShareLinkSamples.jsx with
// a map's share link. The user chose the boarding pass with stamps the same day ("i like option 3",
// "let use that now"), so it's the site's (the first, drawn by its own parts) and its lab drawing went.
export const SHARE_LINK_DESIGNS = Object.freeze([
  {
    id: 'now',
    name: 'As it is now (now)',
    about:
      'The boarding pass with stamps (the user’s pick, 21 Dec 2026; option 3 here until then): the words and the link, each with its copy icon, then behind a punched perforation the apps as tilted gold rubber stamps with their names. Until then a row of gold circles with the apps’ marks alone.',
  },
  {
    id: 'chat',
    name: 'A chat preview',
    about:
      'What they’ll get, drawn as a sent message: the words, then the link’s card with the map’s picture. “Change the words” to write your own. One burgundy button copies it all; the apps are blue buttons with their names, three to a row.',
  },
  {
    id: 'list',
    name: 'Copy first',
    about:
      'The link and one big burgundy “Copy the link”, as most people copy it. Then the apps as a list, each with its name and what it does. The words fold away under “Change the message”.',
  },
]);
