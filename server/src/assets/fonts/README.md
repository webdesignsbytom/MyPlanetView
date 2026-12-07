# Fonts for the link previews' pictures

The server draws each share link's preview picture (`src/utils/previewPicture.js`, made a PNG by resvg in `src/services/previews/previewImage.js`). resvg reads TrueType files only, so these are the site's own fonts as TTFs. `vercel.json` includes this folder in the function.

- `Poppins-Regular.ttf`, `Poppins-SemiBold.ttf`: made on 29 Nov 2026 from the client's own subset files (`client/src/assets/fonts/Poppins/*.woff2`, Latin only) with `wawoff2`. Poppins is under the SIL Open Font Licence 1.1. A title in another script draws without its letters; use the full Poppins files here if that's ever needed.
- `SFComicScript-Bold.ttf`: a copy of the client's travel font (`client/src/assets/fonts/TravelFont/`). Its licence is still to check before launch (docs/launch/LAUNCH-CHECKLIST.md): swap both copies together.
