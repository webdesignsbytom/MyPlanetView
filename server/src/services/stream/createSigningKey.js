// Makes a Mux signing key for private playback links (docs/API.md "Videos"). Run once by
// the user, from server/, after setting MUX_TOKEN_ID and MUX_TOKEN_SECRET:
//   node src/services/stream/createSigningKey.js
// It prints the two values to put in the env (MUX_SIGNING_KEY_ID and
// MUX_SIGNING_KEY_PRIVATE). The private key is secret: keep it out of git.
import 'dotenv/config';
import { createSigningKey } from './streamApi.js';

try {
  const key = await createSigningKey();
  console.log('Add these to the server env (Vercel and your local env file):\n');
  console.log(`MUX_SIGNING_KEY_ID=${key.id}`);
  console.log(`MUX_SIGNING_KEY_PRIVATE=${key.pem}`);
} catch (err) {
  console.error('Making the signing key failed:', err.message);
  process.exitCode = 1;
}
