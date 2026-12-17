// The timeline's moments (components/map/TimelinePanel.jsx): every one, up to 600, in pages of
// the most the server gives (MOMENT_PAGE_MAX, 60), loaded behind the map's loading screen
// (MapExperience) and kept for the visit, so its trips and moments come in together and nothing
// moves once it's open (17 Dec 2026, the user's wish: it opened with the trips alone, then the
// moments slotted in between them).
export const TIMELINE_MOMENTS = Object.freeze({ limit: 60, pages: 10 });
