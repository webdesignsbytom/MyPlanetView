import { createContext, useContext } from 'react';

// The map's capital cities ticked "been here" (docs/API.md "Capital cities"), for the ticket's
// "Capital" line and the checklist: `ticked` (a Set of keys) and `onToggle(capitalKey, been,
// { method })` for an editor with a verified email (null otherwise). The map page provides it.
const NONE = Object.freeze({ ticked: new Set(), onToggle: null });

export const CapitalMarksContext = createContext(NONE);

export default function useCapitalMarks() {
  return useContext(CapitalMarksContext);
}
