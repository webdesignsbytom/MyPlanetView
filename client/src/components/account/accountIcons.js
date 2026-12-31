// Each account section's icon (utils/account/accountSections.js), on its card and in the index
import { FaBell, FaEnvelope, FaFileDownload, FaFolderOpen, FaGift, FaLaptop, FaLock, FaMobileAlt, FaStamp, FaTicketAlt, FaTrashAlt, FaUser, FaUserPlus } from 'react-icons/fa';

export const ACCOUNT_ICONS = Object.freeze({
  profile: FaUser,
  email: FaEnvelope,
  password: FaLock,
  'two-step': FaMobileAlt,
  sessions: FaLaptop,
  plan: FaTicketAlt,
  gifts: FaGift,
  invite: FaUserPlus,
  postcards: FaStamp,
  import: FaFolderOpen,
  emails: FaBell,
  data: FaFileDownload,
  delete: FaTrashAlt,
});
