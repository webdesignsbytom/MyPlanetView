// Constants
import { CompanyName } from '../constants/constants';
import { DEFAULT_CURRENCY, FREE_MAPS, PLANS, formatPrice, planPrice } from '../constants/plans';
import { ACCOUNT_PAGE_URL, CHALLENGES_PAGE_URL, GIFTS_PAGE_URL, IMPORT_PAGE_URL, PRICING_PAGE_URL } from '../constants/routes';
import { shortcutKey } from '../map/mapShortcuts';

// A plan's monthly price in US dollars: the FAQ is pre-rendered once, so it names the default
// currency's and says the others are on the Pricing page (docs/API.md "Prices in your currency")
const usd = (planId) => formatPrice(planPrice(planId, 'MONTH', DEFAULT_CURRENCY), DEFAULT_CURRENCY);

/**
 * The FAQ page's questions, in groups (3 Dec 2026, the user's wish; each group a section with its
 * own id, its title and a line under it, `intro`; since 17 Dec 2026, the user's design, one group
 * shown at a time, chosen from the topics beside it). Each
 * question has an `id` too, its element's (`/faq#faq-who-can-see-my-map` opens it). `links` go
 * under the answer, never in its text: the FAQ markup (faqSchemaItems) carries the answer alone.
 * Ids start with `faq-`: an ad blocker's page rules can hide an element by the start of its id.
 */
export const faqGroups = [
  {
    id: 'faq-your-map',
    title: 'Your map',
    intro: 'What your map keeps, who it’s for, and how to get round it.',
    faqs: [
      {
        id: 'faq-what-can-i-keep',
        question: 'What can I keep on my map?',
        answer:
          'Every country you have been to, lived in or want to see. Open one and it has a map of its own, to colour in the states or provinces you have been to, with little 3D models of its famous landmarks. Add your photos (and videos on First Class), your trips with their stops and flights, and the moments that matter, such as a move, a wedding or a first trip. Every landmark you have been to gets a stamp in your passport, and badges come as your map grows.',
      },
      {
        id: 'faq-polarsteps',
        question: 'How is this different from Polarsteps?',
        answer: `Polarsteps records a trip while you are on it, and it does that well. ${CompanyName} is the map of your whole life: every country you have been to, lived in or want to see, a passport stamp for each landmark, and the moments that matter, for you, a couple or a whole family. The map is the album: open a country and its photos are there. Already on Polarsteps? Bring your trips, photos and stories over from your Polarsteps download; Polarsteps keeps everything it has.`,
        links: [{ to: IMPORT_PAGE_URL, label: 'Import from Polarsteps' }],
      },
      {
        id: 'faq-couples-and-families',
        question: 'Can a couple or a family share one map?',
        answer:
          'Yes. When you set up, choose solo, couple or family and add everyone as travellers. Children do not need accounts. Each adult signs in with their own login and joins the map as a co-owner, so you can both add photos from your own phones.',
      },
      {
        id: 'faq-app',
        question: 'Is there an app?',
        answer:
          `There’s no app to download: ${CompanyName} is a website, and it works in any browser. Add it to your phone, tablet or computer and it opens from its own icon on your home screen, full screen. On an iPhone or iPad, open it in Safari, tap Share, then Add to Home Screen. On Android or a computer, choose Install or Add to Home screen in your browser’s menu. Your map needs an internet connection; once it’s on your home screen, the rest of the site opens offline too.`,
      },
      {
        // The map's keyboard shortcuts (13 Dec 2026, the user's wish: a table of them on a page);
        // `shortcuts` puts their table under the answer (ShortcutsTable), outside its words
        id: 'faq-keyboard-shortcuts',
        question: 'Are there keyboard shortcuts?',
        answer: `Yes, on the map, when you have a keyboard. Press a key on its own, without Ctrl, while you’re not typing in a box: ${shortcutKey('photos')} opens your photo album, ${shortcutKey('goTo')} takes you to a country by its name or code, and ${shortcutKey('help')} shows this list on the map. If you would rather not have them, turn them off in the map’s Settings, under Help.`,
        shortcuts: true,
      },
    ],
  },
  {
    id: 'faq-privacy',
    title: 'Privacy and sharing',
    intro: 'Who sees your map, and how to share all of it or just one trip.',
    faqs: [
      {
        id: 'faq-who-can-see-my-map',
        question: 'Who can see my map?',
        answer: `Only you, until you share it. Your map, your trips and your photos are private by default, and nothing on ${CompanyName} is public unless you choose to share it. There are no followers, no public profiles and no feed, so nobody can search for you or come across your map.`,
      },
      {
        id: 'faq-how-sharing-works',
        question: 'How does sharing work?',
        answer:
          'Like a shared document. You can add people by email as viewers, who can look, or editors, who can add photos and trips. You can also turn on a link that anyone can view. Turn the link off, or reset it, and every old copy of it stops working.',
      },
      {
        id: 'faq-no-account-needed',
        question: 'Do people need an account to see something I have shared?',
        answer:
          'Not if you send them the link. Anyone with an open link sees your map, photos and trips in their web browser, on a phone or a computer: no app to download, no account and no signing in. People you add by email sign in with their own account, and so do editors, so we know who added what.',
      },
      {
        id: 'faq-one-trip',
        question: 'Can I share one trip without sharing my whole map?',
        answer:
          'Yes. Every trip can be shared on its own, with its own people and its own link, so friends from one holiday only see that holiday.',
      },
      {
        // 20 Dec 2026 (docs/history/HISTORY.md job 23): the challenges page isn't indexed, so its questions
        // have this one here, for search
        id: 'faq-friends-challenges',
        question: 'How do friends challenges work?',
        answer:
          'Start one, choose what counts, and send your friends its link. It can count almost anything: countries, landmarks, capital cities, Life’s One Shots, your bucket list, flights, distance or days away, all from each person’s own map, or your own results and a list of things to do, each with a photo. It runs between two dates or all time, and the leaderboard keeps up by itself. Your friends see your name, your score and the photos you add as proof, never your map.',
        links: [{ to: CHALLENGES_PAGE_URL, label: 'See how challenges work' }],
      },
    ],
  },
  {
    id: 'faq-photos',
    title: 'Photos',
    intro: 'How your photos are kept and sorted, and what happens to where they were taken.',
    faqs: [
      {
        id: 'faq-photo-folders',
        question: 'How are my photos organised?',
        answer:
          'Each photo is kept once, and you can find it three ways. It is in your photo album, which you can sort by when it was added, when it was taken, country or trip. It is in the country it was taken in. And if it was taken on a trip, it is in that trip too. A country you have been to more than once has a smaller album for each trip there. Landmarks a photo stamps and Life’s One Shots you tick on a trip show on that trip as well. When you upload photos taken during a trip you have added, they are ticked to go on it, and you can change a photo’s trip at any time. You can also tag photos with words such as “sunset” or “street food”, and search your album by a tag, a place, a trip, a year or the words in a caption.',
      },
      {
        id: 'faq-photo-location',
        question: 'What happens to the location data in my photos?',
        answer:
          'Your phone saves the place each photo was taken inside the file. We use it to put the photo in the right country and to suggest landmarks. The small and screen-sized copies other people see have that location removed, and only you and your editors see where a photo was taken. On Business and First Class, the original you can download still has it.',
      },
      {
        id: 'faq-original-photos',
        question: 'Do you keep my original photos?',
        answer:
          'On Business and First Class, yes: we keep the full-size file exactly as you uploaded it, in private storage, alongside a thumbnail and a screen-sized copy. On Economy we keep a 2,400-pixel print copy instead, which prints well up to about A4, and your original never leaves your device. Upgrading later keeps originals of the photos you add from then on.',
      },
      {
        id: 'faq-landmarks',
        question: 'How are photos matched to landmarks?',
        answer:
          'From the location saved in the photo. If it was taken close to a landmark we know, we suggest it, and it is only added once you confirm it. You can also pick a landmark yourself.',
      },
      {
        id: 'faq-photo-storage',
        question: 'Where are my photos stored?',
        answer:
          'In private cloud storage with Cloudflare R2. Photos are shown through short-lived links, so when you stop sharing with someone they lose access to the files too.',
      },
    ],
  },
  {
    id: 'faq-plans',
    title: 'Plans and prices',
    intro: 'What each plan costs and gives, giving one as a present, and the travel offers.',
    faqs: [
      {
        id: 'faq-cost',
        question: `What does ${CompanyName} cost?`,
        answer: `Economy is free: ${FREE_MAPS} maps, ${PLANS.FREE.limits.photosPerCountry} photos of each country and sharing with as many people as you like. Business is ${usd('REGULAR')} a month and First Class ${usd('PREMIUM')} in US dollars, with full-size originals and more photos of each country; the Pricing page shows them in pounds, euros, Canadian and Australian dollars too. Extra maps are extra on any plan. The Pricing page has every detail.`,
        links: [{ to: PRICING_PAGE_URL, label: 'Compare the plans' }],
      },
      {
        id: 'faq-stop-paying',
        question: 'What happens if I stop paying?',
        answer: `Nothing is deleted. Your account goes back to Economy, and everything on your maps stays there, to look at and share. A country with more photos than Economy allows keeps them all but takes no more, originals already kept stay, and videos stay but no new ones can be added. Your ${FREE_MAPS} free maps carry on, and an extra map you stop paying for keeps everything but takes no new photos until it is paid for again.`,
      },
      {
        id: 'faq-gifts',
        question: 'Can I give it as a gift?',
        answer: `Yes. Give someone a year of ${PLANS.REGULAR.name} or ${PLANS.PREMIUM.name}, paid once. We email you its code to give, with a page to print or send on, and their year starts the day they redeem it on their own account. It doesn’t renew, and nothing is charged to them.`,
        links: [{ to: GIFTS_PAGE_URL, label: 'Give a year of travel' }],
      },
      {
        id: 'faq-travel-cards',
        question: 'Why are there travel offers, and do they track me?',
        answer:
          'The cards marked “Ad” and the Travel Desk are partner offers from travel sites. If you book through one, we may earn a commission, at no cost to you, and it helps keep Economy free. They do not track you: there are no tracking scripts or advertising cookies, and nothing about you or your photos is sent to choose them. We count clicks per offer per day, and nothing about who clicked. Business and First Class members never see the cards on a map, and the Travel Desk only opens when you ask.',
      },
    ],
  },
  {
    id: 'faq-account',
    title: 'Your account',
    intro: 'Taking your photos and data with you, or leaving for good.',
    faqs: [
      {
        id: 'faq-download',
        question: 'Can I download all my photos and data?',
        answer:
          'Yes, whenever you like. “Print or download” on a country, a trip or a whole map (in its Settings) saves the photos as zip files, each in the best copy we keep: your originals on Business and First Class, the print copy on Economy. “Your data” on your account page saves everything about your account and maps in one file. Videos can be watched but not downloaded.',
        links: [{ to: ACCOUNT_PAGE_URL, label: 'Go to your account' }],
      },
      {
        id: 'faq-delete-account',
        question: 'How do I delete my account?',
        answer:
          'From your account page. First you choose what happens to each map you own: give it to someone on it, with every photo on it, or delete it. You also choose whether the photos you added to other people’s maps stay there. Then your account is deleted for good.',
        links: [{ to: ACCOUNT_PAGE_URL, label: 'Go to your account' }],
      },
    ],
  },
];

// Every question, in the page's order
export const faqsArray = faqGroups.flatMap((group) => group.faqs);

// FAQPage markup, built from the questions the page shows (the answers' words alone)
export const faqSchemaItems = faqsArray.map(({ question, answer }) => ({ q: question, a: answer }));

// The closing call to action: sign up (or open your map) and compare the plans
export const faqCta = {
  title: 'Start your map',
  text: `Colour in every country you’ve been to, add your photos and plan the next trip. Economy is free, with ${FREE_MAPS} maps and ${PLANS.FREE.limits.photosPerCountry} photos of each country; ${PLANS.REGULAR.name} and ${PLANS.PREMIUM.name} keep your originals and take more.`,
  signedInTitle: 'Back to your map',
  signedInText: `Your map is a click away. When it needs more room, ${PLANS.REGULAR.name} and ${PLANS.PREMIUM.name} keep your originals and take more photos of each country.`,
};

// The card beside the questions for a question that isn't there (17 Dec 2026, the user's design)
export const faqContact = {
  title: 'Still have a question?',
  text: 'Send us a message and we’ll get back to you.',
  link: 'Contact us',
};
