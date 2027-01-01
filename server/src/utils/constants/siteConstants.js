// General
export const BusinessName = 'My Planet View';
// Must match the client FULL_BUSINESS_URL host. The chosen domain (19 Dec 2026), not registered yet.
export const BusinessUrl = 'myplanetview.me';
// The live site's full address: the link under the name in every email's footer
export const BusinessSiteUrl = `https://${BusinessUrl}`;

// Email logo (always the live site: mail clients can't load localhost)
export const LogoUrl = `${BusinessSiteUrl}/brand/logo.png`;

// Frontend links used in emails
export const FrontendUrl = process.env.NODE_ENV === 'production' ? BusinessSiteUrl : 'http://localhost:5173';

export const UserEmailVerificationUrl = `${FrontendUrl}/verify-email-address`;
export const UserResetPasswordUrl = `${FrontendUrl}/reset-password`;
export const LoginPageUrl = `${FrontendUrl}/login`;

// Travel pages (client routes the API links to; see docs/API.md)
export const SharedPageUrl = `${FrontendUrl}/shared`; // + /<share code>
export const InviteAcceptUrl = `${FrontendUrl}/invite`; // + /<token>
export const TripOfferUrl = `${FrontendUrl}/sent-trip`; // + /<token>: a trip sent to someone who was there
export const MapPageUrl = `${FrontendUrl}/maps`; // + /<mapId>
// Your maps on the map page, opened at once: the bin's email (docs/API.md "Deleting a map")
export const MapBinUrl = `${FrontendUrl}/map?open=maps`;
export const TripPageUrl = `${FrontendUrl}/trips`; // + /<tripId>
