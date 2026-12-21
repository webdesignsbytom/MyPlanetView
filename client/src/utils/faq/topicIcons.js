// Data
import { CAMERA_ICON, CREDIT_CARD_ICON, MAP_MARKED_ICON, SHIELD_ICON, USER_CIRCLE_ICON } from '@/utils/data/svgIcons';

// Each FAQ group's icon, by its id (utils/data/faqData.js): its topic's pill (FaqTopics) and its
// card's header (FaqCard, 22 Dec 2026). svgIcons.js', as the FAQ page is eager
export const TOPIC_ICONS = Object.freeze({
  'faq-your-map': MAP_MARKED_ICON,
  'faq-privacy': SHIELD_ICON,
  'faq-photos': CAMERA_ICON,
  'faq-plans': CREDIT_CARD_ICON,
  'faq-account': USER_CIRCLE_ICON,
});
