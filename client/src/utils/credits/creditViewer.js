// A credits page photo full screen (components/credits/CreditPhotoViewer.jsx; 20 Dec 2026, the
// user's wish: "click a image to open it full screen").

// A photo kept small (most are 480 to 640 pixels wide) is drawn at most this many times its own
// size, so it isn't stretched into a blur on a big screen
export const MAX_SCALE = 2;

/** The photo's largest size on screen, from its own size when known (else as big as the screen allows). */
export function viewerLimit(picture) {
  if (!picture?.width || !picture?.height) return undefined;
  return { maxWidth: `${picture.width * MAX_SCALE}px`, maxHeight: `${picture.height * MAX_SCALE}px` };
}
