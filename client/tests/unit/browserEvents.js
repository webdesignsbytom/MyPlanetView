// jsdom has no AnimationEvent, which every browser has. React DOM looks for it as it loads: without
// it, and with jsdom 31's style knowing `WebkitAnimation`, React listens for `webkitAnimationEnd`
// in place of `animationend`, so a test's fireEvent.animationEnd went unheard (the jsdom 31
// upgrade, audit 3, 23 Dec 2026). setup.js imports this first, before anything loads React DOM.
if (typeof window !== 'undefined' && !('AnimationEvent' in window)) {
  window.AnimationEvent = class AnimationEvent extends window.Event {
    constructor(type, init = {}) {
      super(type, init);
      this.animationName = init.animationName ?? '';
      this.elapsedTime = init.elapsedTime ?? 0;
      this.pseudoElement = init.pseudoElement ?? '';
    }
  };
}
