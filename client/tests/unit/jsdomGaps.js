// What jsdom 31 (with Vitest 4) lacks that a browser has; setup.js imports this first, before
// anything loads React DOM. Found in the jsdom 31 upgrade (audit 3, 23 Dec 2026).
import { createRequire } from 'node:module';
import { Blob as NodeBlob } from 'node:buffer';
import { URL as NodeURL } from 'node:url';

if (typeof window !== 'undefined') {
  // 1. AnimationEvent, which every browser has. React DOM looks for it as it loads: without it, and
  // with jsdom 31's style knowing `WebkitAnimation`, React listens for `webkitAnimationEnd` in place
  // of `animationend`, so a test's fireEvent.animationEnd went unheard.
  if (!('AnimationEvent' in window)) {
    window.AnimationEvent = class AnimationEvent extends window.Event {
      constructor(type, init = {}) {
        super(type, init);
        this.animationName = init.animationName ?? '';
        this.elapsedTime = init.elapsedTime ?? 0;
        this.pseudoElement = init.pseudoElement ?? '';
      }
    };
  }

  // 2. URL.createObjectURL for jsdom's own Blob and File. Vitest 4 hands them to Node by reading a
  // private field jsdom 31 no longer has, so it threw ("reading '_buffer'") and a photo picked in a
  // test got no preview. Only while that is so: a Vitest that reads them itself leaves this off.
  const vitestReadsJsdomBlobs = () => {
    try {
      URL.revokeObjectURL(URL.createObjectURL(new window.Blob()));
      return true;
    } catch {
      return false;
    }
  };
  // 3. An element's scrollTo, which every browser has and jsdom never has: the trip form scrolls its
  // card to the add-a-stop form with it (PlanTripStops), and threw in the tests. Moves the element's
  // own scroll position, as a browser does; a test can still put a spy on one element.
  if (typeof window.Element.prototype.scrollTo !== 'function') {
    window.Element.prototype.scrollTo = function scrollTo(x, y) {
      const to = typeof x === 'object' && x !== null ? x : { left: x, top: y };
      if (Number.isFinite(to.top)) this.scrollTop = to.top;
      if (Number.isFinite(to.left)) this.scrollLeft = to.left;
    };
  }

  if (!vitestReadsJsdomBlobs()) {
    const { implForWrapper } = createRequire(import.meta.url)('jsdom/lib/generated/idl/webidl2js-api.js');
    const vitestCreate = URL.createObjectURL;
    URL.createObjectURL = function createObjectURL(blob) {
      if (!(blob instanceof window.Blob)) return vitestCreate.call(this, blob);
      return NodeURL.createObjectURL(new NodeBlob([implForWrapper(blob)._bytes], { type: blob.type }));
    };
  }
}
