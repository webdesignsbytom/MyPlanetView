// Constants
import { CompanyName } from '../constants/constants.js';
import { DEFAULT_CURRENCY, formatPrice, planPrice } from '../constants/plans.js';

// The Pricing page's description names the default currency's prices, as the page is pre-rendered
// in it (docs/API.md "Prices in your currency")
const monthly = (planId) => formatPrice(planPrice(planId, 'MONTH', DEFAULT_CURRENCY), DEFAULT_CURRENCY);
import {
  HOME_PAGE_URL,
  ABOUT_PAGE_URL,
  CONTACT_PAGE_URL,
  PRICING_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  SIGN_UP_PAGE_URL,
  LOGIN_PAGE_URL,
  VERIFY_EMAIL_PAGE_URL,
  FORGOT_PASS_PAGE_URL,
  RESET_PASS_PAGE_URL,
  ACCOUNT_PAGE_URL,
  ADMIN_PAGE_URL,
  ADMIN_CONTACT_FORM_PAGE_URL,
  ADMIN_USERS_PAGE_URL,
  ADMIN_EVENTS_PAGE_URL,
  ADMIN_PROMO_CODES_PAGE_URL,
  ADMIN_OFFERS_PAGE_URL,
  ADMIN_OFFER_RESULTS_PAGE_URL,
  ADMIN_FEEDBACK_PAGE_URL,
  ADMIN_GIFTS_PAGE_URL,
  ADMIN_CREATORS_PAGE_URL,
  ADMIN_SHOP_PAGE_URL,
  LEGAL_AGREEMENTS_PAGE_URL,
  TERMS_AND_CONDITIONS_PAGE_URL,
  PRIVACY_POLICIES_PAGE_URL,
  MAINTENANCE_PAGE_URL,
  ERROR_404_PAGE_URL,
  FAQ_PAGE_URL,
  DEV_SELECT_LAB_PAGE_URL,
  DEV_DESIGN_LAB_PAGE_URL,
  DEV_HERO_LAB_PAGE_URL,
  DEV_CELEBRATION_LAB_PAGE_URL,
  DEV_SHARE_CARD_LAB_PAGE_URL,
  DEV_PICTURE_LAB_PAGE_URL,
  DEV_STAMP_LAB_PAGE_URL,
  DEV_SCRAPBOOK_LAB_PAGE_URL,
  DEV_POSTAGE_STAMP_LAB_PAGE_URL,
  DEV_HOUSE_CARD_LAB_PAGE_URL,
  DEV_MAP_ERROR_SESSION_PAGE_URL,
  DEV_MAP_ERROR_NOT_FOUND_PAGE_URL,
  DEV_MAP_ERROR_OFFLINE_PAGE_URL,
  DEV_BUTTON_COLOUR_LAB_PAGE_URL,
  MAP_PAGE_URL,
  TRIP_PAGE_URL,
  WELCOME_PAGE_URL,
  WELCOME_PLAN_PAGE_URL,
  SHARED_PAGE_URL,
  EMBED_PAGE_URL,
  GUESS_PAGE_URL,
  SHOW_PAGE_URL,
  POSTCARD_PAGE_URL,
  INVITE_PAGE_URL,
  SENT_TRIP_PAGE_URL,
  CHALLENGES_PAGE_URL,
  CHALLENGE_PAGE_URL,
  CHALLENGE_JOIN_PAGE_URL,
  VS_PAGE_URL,
  VS_GROUP_PAGE_URL,
  VS_JOIN_PAGE_URL,
  GIFTS_PAGE_URL,
  COMPARE_PAGE_URL,
  GIFT_PAGE_URL,
  SHOP_PAGE_URL,
  SHOP_PRODUCT_PAGE_URL,
  SHOP_ORDERS_PAGE_URL,
  SHOP_ORDER_PAGE_URL,
  IMPORT_PAGE_URL,
  SCAN_PAGE_URL,
  UNSUBSCRIBE_PAGE_URL,
  CREDITS_PAGE_URL,
  CREDITS_PLACE_PAGE_URL,
  CREDITS_SECTION_PAGE_URL,
  MAP_PASSPORT_PAGE_URL,
  PASSPORT_PAGE_URL,
  SHARED_PASSPORT_PAGE_URL,
  MAP_BUCKET_LIST_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  MAP_SCRAPBOOK_PAGE_URL,
  SCRAPBOOK_PAGE_URL,
  MAP_TRIPS_PAGE_URL,
  TRIPS_PAGE_URL,
} from '../constants/routes.js';

export const helmetData = {
  // Main public pages
  [HOME_PAGE_URL]: {
    pageName: 'Home',
    title: `${CompanyName} | Your Travel Photo Album on a World Map`,
    desc: 'Your travel photos sorted by country and trip on your own world map, shared privately with the people you choose. Your map is free, with nothing to install.',
    indexing: 'index,follow',
  },

  [ABOUT_PAGE_URL]: {
    pageName: 'About',
    desc: `What ${CompanyName} is and who runs it: a private travel map for solo travellers, couples and families, with your photos and 1,366 landmarks to stamp.`,
    indexing: 'index,follow',
  },

  [FAQ_PAGE_URL]: {
    // What its answers cover, not "FAQ" alone (26 Dec 2026, the SEO review's section 5, at the
    // user's word); its h1 stays "My Planet View FAQ"
    pageName: 'FAQ: privacy, sharing, photos and plans',
    desc: `Answers about ${CompanyName}: who can see your map, how sharing links work, what happens to photo location data, and how couples and families share.`,
    indexing: 'index,follow',
  },

  [PRICING_PAGE_URL]: {
    pageName: 'Pricing',
    title: `Pricing: Economy, Business and First Class | ${CompanyName}`,
    desc: `${CompanyName} pricing: Economy is free, Business is ${monthly('REGULAR')} a month and First Class ${monthly('PREMIUM')}. Every plan has private sharing and your travel map.`,
    indexing: 'index,follow',
  },

  [DAILY_LANDMARK_PAGE_URL]: {
    pageName: 'Daily Landmark',
    title: `The Daily Landmark: Guess the Country | ${CompanyName}`,
    desc: 'A new landmark every day, drawn as a little 3D model. Guess its country in six tries with distance and direction clues, then share your squares.',
    indexing: 'index,follow',
  },

  [CONTACT_PAGE_URL]: {
    pageName: 'Contact',
    desc: `Contact the ${CompanyName} team with a question, a bug report or an idea for the map. Send us a message and we reply by email.`,
    indexing: 'index,follow',
  },

  // Auth
  [SIGN_UP_PAGE_URL]: {
    pageName: 'Sign Up',
    desc: `Create a free ${CompanyName} account and start your private travel map: choose solo, couple or family, colour in countries and add your photos.`,
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,follow',
  },

  [LOGIN_PAGE_URL]: {
    pageName: 'Login',
    desc: `Sign in to ${CompanyName} to open your travel map, add photos and trips, and manage who you share them with.`,
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,follow',
  },

  [VERIFY_EMAIL_PAGE_URL]: {
    pageName: 'Verify Email',
    desc: `Verify your email address to activate your ${CompanyName} account.`,
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  [FORGOT_PASS_PAGE_URL]: {
    pageName: 'Forgot Password',
    desc: `Request a password reset link for your ${CompanyName} account.`,
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  [RESET_PASS_PAGE_URL]: {
    pageName: 'Reset Password',
    desc: `Choose a new password for your ${CompanyName} account.`,
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  // Account
  [ACCOUNT_PAGE_URL]: {
    pageName: 'Account',
    desc: `Manage your ${CompanyName} account: profile, email, password and sessions.`,
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  // The travel app: private, never indexed (and share/invite addresses carry secrets)
  [MAP_PAGE_URL]: {
    pageName: 'Your Map',
    desc: `Your private ${CompanyName} travel map.`,
    indexing: 'noindex,nofollow',
  },

  [TRIP_PAGE_URL]: {
    pageName: 'Trip',
    desc: `A trip on ${CompanyName}: its stops, route and photos.`,
    indexing: 'noindex,nofollow',
  },

  [WELCOME_PAGE_URL]: {
    pageName: 'Welcome',
    desc: `Set up your ${CompanyName} map: who it's for and who travels.`,
    indexing: 'noindex,nofollow',
  },

  [WELCOME_PLAN_PAGE_URL]: {
    pageName: 'Choose Your Plan',
    desc: `Choose your ${CompanyName} plan: Economy free, or try Business or First Class.`,
    indexing: 'noindex,nofollow',
  },

  [SHARED_PAGE_URL]: {
    pageName: 'Shared With You',
    desc: `A travel map or trip shared with you on ${CompanyName}.`,
    indexing: 'noindex,nofollow',
  },

  [EMBED_PAGE_URL]: {
    pageName: 'Travel map',
    desc: `A travel map made with ${CompanyName}.`,
    indexing: 'noindex,nofollow',
  },

  [GUESS_PAGE_URL]: {
    pageName: 'Guess where I was',
    desc: `A friend's travel photos: guess where each was taken, then make your own travel map on ${CompanyName}.`,
    indexing: 'noindex,nofollow',
  },

  [SHOW_PAGE_URL]: {
    pageName: 'A slideshow',
    desc: `A slideshow of travel photos shared with you, made with ${CompanyName}.`,
    indexing: 'noindex,nofollow',
  },

  [POSTCARD_PAGE_URL]: {
    pageName: 'A postcard for you',
    desc: `A postcard sent to you from someone's travels, made with ${CompanyName}: turn it over, and download it to keep.`,
    indexing: 'noindex,nofollow',
  },

  [INVITE_PAGE_URL]: {
    pageName: 'Invitation',
    desc: `Accept an invitation to a ${CompanyName} travel map or trip.`,
    indexing: 'noindex,nofollow',
  },
  [SENT_TRIP_PAGE_URL]: {
    pageName: 'A trip for your map',
    desc: `Save a copy of a trip someone sent you to your own ${CompanyName} travel map.`,
    indexing: 'noindex,nofollow',
  },

  // Friends challenges
  [CHALLENGES_PAGE_URL]: {
    pageName: 'Challenges',
    desc: `Race your friends on ${CompanyName}: new countries and landmarks between two dates.`,
    indexing: 'noindex,nofollow',
  },
  [CHALLENGE_PAGE_URL]: {
    pageName: 'Challenge',
    desc: `A friends challenge on ${CompanyName}: the leaderboard, names and counts only.`,
    indexing: 'noindex,nofollow',
  },
  [CHALLENGE_JOIN_PAGE_URL]: {
    pageName: 'Join a challenge',
    desc: `A friend has challenged you on ${CompanyName}. Join with your travel map.`,
    indexing: 'noindex,nofollow',
  },

  // Vs mode (26 Nov 2026)
  [VS_PAGE_URL]: {
    pageName: 'Vs mode',
    desc: `Compare your travels with friends on ${CompanyName}: countries, landmarks, badges and more, with medals.`,
    indexing: 'noindex,nofollow',
  },
  [VS_GROUP_PAGE_URL]: {
    pageName: 'Vs mode',
    desc: `Friends compared on ${CompanyName}: numbers and medals only, never a map.`,
    indexing: 'noindex,nofollow',
  },
  [VS_JOIN_PAGE_URL]: {
    pageName: 'Join a comparison',
    desc: `A friend wants to compare travels with you on ${CompanyName}. Join with your travel map.`,
    indexing: 'noindex,nofollow',
  },

  // Comparing two maps (signed in)
  [COMPARE_PAGE_URL]: {
    pageName: 'Compare two maps',
    desc: `Compare two ${CompanyName} maps: the countries both have been to, only one, and where you both want to go.`,
    indexing: 'noindex,nofollow',
  },

  // Gifts (docs/API.md "Gifts")
  [GIFTS_PAGE_URL]: {
    pageName: 'Give a year of travel',
    desc: `Give someone a year of ${CompanyName} Business or First Class: their whole life's travel on one map.`,
    indexing: 'noindex,nofollow',
  },
  [GIFT_PAGE_URL]: {
    pageName: 'A gift for you',
    desc: `Someone has given you a year of ${CompanyName}. Redeem it for your travel map.`,
    indexing: 'noindex,nofollow',
  },

  // The print shop (docs/API.md "The print shop"): browser-only for now
  [SHOP_PAGE_URL]: {
    pageName: 'Print Shop',
    desc: 'Your own travel photos printed as posters, framed posters, canvases, mugs and postcards, and posted anywhere in the world.',
    indexing: 'noindex,nofollow',
  },
  [SHOP_PRODUCT_PAGE_URL]: {
    pageName: 'Print Shop',
    desc: 'Try your own travel photo on a poster, a frame, a canvas, a mug or a postcard, and have it posted.',
    indexing: 'noindex,nofollow',
  },
  [SHOP_ORDERS_PAGE_URL]: {
    pageName: 'Your Orders',
    indexing: 'noindex,nofollow',
  },
  [SHOP_ORDER_PAGE_URL]: {
    pageName: 'Your Order',
    indexing: 'noindex,nofollow',
  },

  // Who took the site's photos, and their licences (browser-only, not indexed)
  [CREDITS_PAGE_URL]: {
    pageName: 'Credits',
    desc: `Who took the photos on ${CompanyName}, the licences they share them under, and where the words about each landmark come from.`,
    indexing: 'noindex,follow',
  },
  // A section of the credits, and one country's photos in it: each page names its own title
  [CREDITS_SECTION_PAGE_URL]: {
    pageName: 'Credits',
    desc: `Who took the photos on ${CompanyName}, and the licences they share them under.`,
    indexing: 'noindex,follow',
  },
  [CREDITS_PLACE_PAGE_URL]: {
    pageName: 'Credits',
    desc: `Who took the photos on ${CompanyName}, and the licences they share them under.`,
    indexing: 'noindex,follow',
  },
  [UNSUBSCRIBE_PAGE_URL]: {
    pageName: 'Stop emails',
    desc: `Stop ${CompanyName}'s "On this day" emails.`,
    indexing: 'noindex,nofollow',
  },
  [IMPORT_PAGE_URL]: {
    pageName: 'Bring your travels from Polarsteps',
    desc: `Bring your Polarsteps trips, photos and stories to your ${CompanyName} map, read on your own device.`,
    indexing: 'noindex,nofollow',
  },
  [SCAN_PAGE_URL]: {
    pageName: 'Scan your photos',
    desc: `Map your travels on ${CompanyName} from a folder of your photos: where and when each was taken, read on your own device.`,
    indexing: 'noindex,nofollow',
  },

  // A map's passport: its own address, and through the map's share link
  [MAP_PASSPORT_PAGE_URL]: {
    pageName: 'Passport',
    desc: `A ${CompanyName} map's passport: a page per country, a stamp per landmark photographed.`,
    indexing: 'noindex,nofollow',
  },

  // Your own map's passport (the site bar's "Passport")
  [PASSPORT_PAGE_URL]: {
    pageName: 'Passport',
    desc: `Your ${CompanyName} passport: a page per country, a stamp per landmark photographed.`,
    indexing: 'noindex,nofollow',
  },

  // A map's bucket list (10 Dec 2026): its own address, and your own map's
  [MAP_BUCKET_LIST_PAGE_URL]: {
    pageName: 'Bucket List',
    desc: `A ${CompanyName} map's bucket list: the things to do in a lifetime, ticked off on the map as they're done.`,
    indexing: 'noindex,nofollow',
  },

  [BUCKET_LIST_PAGE_URL]: {
    pageName: 'Bucket List',
    desc: `Your ${CompanyName} bucket list: the things to do in a lifetime, ticked off on your map as you do them.`,
    indexing: 'noindex,nofollow',
  },

  // The scrapbook of the landmarks seen on a map (15 Dec 2026): its own address, and your own map's
  [MAP_SCRAPBOOK_PAGE_URL]: {
    pageName: 'Scrapbook',
    desc: `A ${CompanyName} map's scrapbook: every landmark seen, a page each with its model and photos.`,
    indexing: 'noindex,nofollow',
  },

  [SCRAPBOOK_PAGE_URL]: {
    pageName: 'Scrapbook',
    desc: `Your ${CompanyName} scrapbook: every landmark you've seen, a page each with its model and your photos.`,
    indexing: 'noindex,nofollow',
  },

  // Every trip on a map (21 Dec 2026)
  [MAP_TRIPS_PAGE_URL]: {
    pageName: 'Trips',
    desc: `Every trip on a ${CompanyName} map: the ones coming up and the ones you've been on, each opening its own page.`,
    indexing: 'noindex,nofollow',
  },

  [TRIPS_PAGE_URL]: {
    pageName: 'Trips',
    desc: `Every trip on your ${CompanyName} map: the ones coming up and the ones you've been on, each opening its own page.`,
    indexing: 'noindex,nofollow',
  },

  [SHARED_PASSPORT_PAGE_URL]: {
    pageName: 'Shared Passport',
    desc: `A travel map's passport shared with you on ${CompanyName}: its countries and landmark stamps.`,
    indexing: 'noindex,nofollow',
  },

  // Admin
  [ADMIN_PAGE_URL]: {
    pageName: 'Admin',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  [ADMIN_CONTACT_FORM_PAGE_URL]: {
    pageName: 'Contact Form Admin',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  [ADMIN_USERS_PAGE_URL]: {
    pageName: 'User Admin',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  [ADMIN_EVENTS_PAGE_URL]: {
    pageName: 'Audit Log',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  [ADMIN_PROMO_CODES_PAGE_URL]: {
    pageName: 'Promo Codes',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  [ADMIN_OFFERS_PAGE_URL]: {
    pageName: 'Travel Offers',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },
  [ADMIN_OFFER_RESULTS_PAGE_URL]: {
    pageName: 'Ad Analytics',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },
  [ADMIN_FEEDBACK_PAGE_URL]: {
    pageName: 'Feedback',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },
  [ADMIN_GIFTS_PAGE_URL]: {
    pageName: 'Gifts and Referrals',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },
  [ADMIN_CREATORS_PAGE_URL]: {
    pageName: 'Creator Payouts',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },
  [ADMIN_SHOP_PAGE_URL]: {
    pageName: 'Print Shop Orders',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
  },

  // Legal
  [LEGAL_AGREEMENTS_PAGE_URL]: {
    pageName: 'Terms and Privacy',
    desc: `The ${CompanyName} terms and privacy policy: what you agree to, what we store, where your photos are kept, how sharing works and how to delete it.`,
    indexing: 'index,follow',
  },

  [TERMS_AND_CONDITIONS_PAGE_URL]: {
    pageName: 'Terms and Conditions',
    desc: `The terms for using ${CompanyName}: accounts, your photos and content, sharing, acceptable use, the free service and closing your account.`,
    indexing: 'index,follow',
  },

  [PRIVACY_POLICIES_PAGE_URL]: {
    pageName: 'Privacy Policy',
    desc: `How ${CompanyName} handles your data: what we store, the location in your photos, where files are kept, cookies, how long we keep it and your rights.`,
    indexing: 'index,follow',
  },

  // System
  [MAINTENANCE_PAGE_URL]: {
    pageName: 'Maintenance',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
    desc: `${CompanyName} is currently undergoing maintenance.`,
  },

  [ERROR_404_PAGE_URL]: {
    pageName: 'Page Not Found',
    additionalMeta: [],
    structuredData: [],
    indexing: 'noindex,nofollow',
    desc: `The page you are looking for could not be found.`,
  },

  // Dev server only
  [DEV_SELECT_LAB_PAGE_URL]: {
    pageName: 'Dropdown Lab',
    indexing: 'noindex,nofollow',
    desc: 'Trials for fully styled dropdowns (customizable select).',
  },
  [DEV_HERO_LAB_PAGE_URL]: {
    pageName: 'Hero Lab (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'The home page’s top drawn several very different ways, to pick a design from.',
  },
  [DEV_CELEBRATION_LAB_PAGE_URL]: {
    pageName: 'Celebration Lab (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'The celebration a country marked visited plays, drawn several new ways, to pick a design from.',
  },
  [DEV_DESIGN_LAB_PAGE_URL]: {
    pageName: 'Design Lab (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'Buttons, loading looks and cards drawn several ways, to pick a design from.',
  },
  [DEV_SCRAPBOOK_LAB_PAGE_URL]: {
    pageName: 'Scrapbook Lab (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'The scrapbook’s cover and pages, its pages laid out several ways, to design with.',
  },
  [DEV_HOUSE_CARD_LAB_PAGE_URL]: {
    pageName: 'Our Own Adverts (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'Our own adverts as each shows, and the scenes their pictures are photographed from.',
  },
  [DEV_POSTAGE_STAMP_LAB_PAGE_URL]: {
    pageName: 'Postage Stamps (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'Every postage stamp the scrapbook sticks on: each book’s, and one for every country.',
  },
  [DEV_STAMP_LAB_PAGE_URL]: {
    pageName: 'Stamps (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'Every stamp the site draws, grouped by kind, with where each is used.',
  },
  [DEV_SHARE_CARD_LAB_PAGE_URL]: {
    pageName: 'Share Card Lab (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'New looks for the medal, share and social images, to pick from.',
  },
  [DEV_PICTURE_LAB_PAGE_URL]: {
    pageName: 'Picture Lab (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'Every other picture the site draws, as it draws them today: the poster, postcards, stories and videos.',
  },
  [DEV_BUTTON_COLOUR_LAB_PAGE_URL]: {
    pageName: 'Button Colours (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'The main button tried in other colours on copies of a few of the site’s containers.',
  },
  [DEV_MAP_ERROR_SESSION_PAGE_URL]: {
    pageName: 'Map Can’t Be Opened: Session Ended (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'The map page’s “This map can’t be opened” screen when the session has ended, to try new looks on.',
  },
  [DEV_MAP_ERROR_NOT_FOUND_PAGE_URL]: {
    pageName: 'Map Can’t Be Opened: Not Found (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'The map page’s “This map can’t be opened” screen for a map not shared with you, deleted or an old link, to try new looks on.',
  },
  [DEV_MAP_ERROR_OFFLINE_PAGE_URL]: {
    pageName: 'Map Can’t Be Opened: No Response (Dev)',
    indexing: 'noindex,nofollow',
    desc: 'The map page’s “This map can’t be opened” screen when the server doesn’t answer, to try new looks on.',
  },
};
