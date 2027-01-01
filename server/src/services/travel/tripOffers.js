// Sending a trip to someone who was there (docs/API.md "Sending a trip"): the email with its link.
import { sendUserEmail } from '../email/emailHandler.js';
import { copySummary } from '../../utils/travelCopies.js';
import { cleanDisplayName } from '../../utils/displayName.js';
import { BusinessName, BusinessSiteUrl, BusinessUrl, LogoUrl, TripOfferUrl } from '../../utils/constants/siteConstants.js';

// The subject is fixed: the sender's name (anyone's to choose) stays in the escaped body, as in
// the share email, so it can't be dressed up as someone else's message
export const tripOfferSubject = `${BusinessName}: a trip was sent to you`;

/** To the address it was sent to. -> whether it went */
export function emailTripOffer({ to, sender, trip, name, token, expiresAt, photos, moments }) {
  return sendUserEmail(to, tripOfferSubject, 'tripOfferEmail', {
    title: tripOfferSubject,
    preheader: 'A copy of a trip you went on, for your own map.',
    senderName: cleanDisplayName(sender.name) || 'Someone',
    tripTitle: trip.title,
    name: name || null,
    email: to,
    summary: copySummary({ trips: 1, photos, moments }),
    actionUrl: `${TripOfferUrl}/${token}`,
    expiryTime: expiresAt.toLocaleString('en-GB', { dateStyle: 'medium', timeZone: 'Europe/London' }),
    businessName: BusinessName,
    businessUrl: BusinessUrl,
    businessSiteUrl: BusinessSiteUrl,
    logoUrl: LogoUrl,
    year: new Date().getFullYear(),
  });
}
