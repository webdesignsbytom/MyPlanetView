// Each kind of moment's picture (utils/moments/momentKinds.js): MomentStamp's, and the year in
// travel's moments (components/recap/RecapSlide.jsx, 22 Dec 2026), one map for both.
import {
  FaBaby,
  FaBinoculars,
  FaBriefcase,
  FaClipboardCheck,
  FaGem,
  FaGlassCheers,
  FaGraduationCap,
  FaHeart,
  FaHiking,
  FaHome,
  FaMapSigns,
  FaPaw,
  FaPlaneDeparture,
  FaRing,
  FaStar,
  FaSwimmer,
  FaTheaterMasks,
  FaUmbrellaBeach,
  FaUtensils,
} from 'react-icons/fa';

const KIND_ICONS = {
  BORN: FaBaby,
  MOVED_HERE: FaHome,
  WEDDING: FaRing,
  ENGAGEMENT: FaGem,
  GRADUATED: FaGraduationCap,
  NEW_JOB: FaBriefcase,
  MET_SOMEONE: FaHeart,
  CELEBRATION: FaGlassCheers,
  SAW_OR_DID: FaBinoculars,
  FIRST_TRIP: FaPlaneDeparture,
  ANNIVERSARY: FaStar,
  // A day on a trip (23 Nov 2026)
  SAFARI: FaPaw,
  HIKE: FaHiking,
  DIVE: FaSwimmer,
  TOUR: FaMapSigns,
  MEAL: FaUtensils,
  SHOW: FaTheaterMasks,
  BEACH: FaUmbrellaBeach,
  // A bucket list item ticked off (10 Dec 2026)
  BUCKET_LIST: FaClipboardCheck,
};

/** A kind's icon, the general one (binoculars) for an unknown kind. */
export const momentKindIcon = (kind) => KIND_ICONS[kind] || FaBinoculars;
