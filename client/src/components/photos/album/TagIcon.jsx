import React from 'react';
// Icons
import {
  FaCity,
  FaGlassCheers,
  FaLandmark,
  FaLeaf,
  FaMoon,
  FaMountain,
  FaPaw,
  FaRoad,
  FaSnowflake,
  FaSun,
  FaTag,
  FaUmbrellaBeach,
  FaUsers,
  FaUtensils,
  FaWater,
} from 'react-icons/fa';
// Utils
import { tagIconKey } from '@/utils/photos/tagIcons';

const ICONS = {
  architecture: FaLandmark,
  beach: FaUmbrellaBeach,
  city: FaCity,
  food: FaUtensils,
  mountain: FaMountain,
  snow: FaSnowflake,
  sunset: FaSun,
  wildlife: FaPaw,
  water: FaWater,
  nature: FaLeaf,
  people: FaUsers,
  night: FaMoon,
  road: FaRoad,
  party: FaGlassCheers,
  tag: FaTag,
};

/**
 * A tag's icon down the photo album's side (17 Dec 2026, the user's redesign): picked by its words
 * (utils/photos/tagIcons.js), a plain tag for anything else. Decorative: the tag's name is beside it.
 */
function TagIcon({ tag, className = '' }) {
  const key = tagIconKey(tag);
  const Icon = ICONS[key] ?? FaTag;
  return <Icon aria-hidden='true' data-tag-icon={key} className={className} />;
}

export default TagIcon;
