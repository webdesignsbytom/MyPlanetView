// Mux video settings (docs/API.md "Videos"), read when used so tests can set them.
// Without the four needed for uploads and playback, videos answer 503 "Videos aren't set up
// yet." The webhook secret is needed only for the "ready" notices (without it the server
// asks Mux when someone opens a video still processing).
export const streamConfig = () => ({
  // An access token of the Mux environment (Settings, Access Tokens): its id and secret
  tokenId: process.env.MUX_TOKEN_ID || '',
  tokenSecret: process.env.MUX_TOKEN_SECRET || '',
  signingKeyId: process.env.MUX_SIGNING_KEY_ID || '',
  // Base64 of the PEM, as Mux's "create a signing key" answers it
  signingKeyPem: process.env.MUX_SIGNING_KEY_PRIVATE || '',
  webhookSecret: process.env.MUX_WEBHOOK_SECRET || '',
});

export const streamEnabled = () => {
  const c = streamConfig();
  return Boolean(c.tokenId && c.tokenSecret && c.signingKeyId && c.signingKeyPem);
};

export const STREAM_NOT_SET_UP = 'Videos aren’t set up yet.';
