// A person's disc in the share dialog's list of people with access (21 Dec 2026, the user's pick:
// the design lab's boarding pass): two letters, their initials, else the start of their address.

/** "Priya Shah" → "PS", "Maya" → "MA", no name → the address's first two letters, nothing → "?". */
export function initialsOf({ name = '', email = '' } = {}) {
  const words = String(name || '').trim().split(/\s+/).filter(Boolean);
  if (words.length >= 2) return `${[...words[0]][0]}${[...words[words.length - 1]][0]}`.toUpperCase();
  if (words.length === 1) return [...words[0]].slice(0, 2).join('').toUpperCase();
  const address = String(email || '').trim();
  return address ? [...address].slice(0, 2).join('').toUpperCase() : '?';
}
