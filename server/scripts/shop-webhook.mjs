// Printful's webhook for the print shop (docs/API.md "The print shop"): registers ours, so
// Printful tells us when an order is posted, fails, is cancelled or put on hold. The address
// carries PRINTFUL_WEBHOOK_TOKEN (v1's webhooks have no signature). The user runs it once
// with the API's own address, and again if that changes:
//   npm run shop:webhook -- https://<api host>      register (replaces any earlier one)
//   npm run shop:webhook -- --status                what Printful has
//   npm run shop:webhook -- --remove                take it off
// Env
import 'dotenv/config';
import { printfulConfig } from '../src/services/shop/printfulConfig.js';

const TYPES = ['package_shipped', 'package_returned', 'order_failed', 'order_canceled', 'order_put_hold'];
const arg = process.argv[2];

async function printful(method, body) {
  const { apiKey, storeId } = printfulConfig();
  if (!apiKey || !storeId) throw new Error('Set PRINTFUL_API_KEY and PRINTFUL_STORE_ID first');
  const res = await fetch('https://api.printful.com/webhooks', {
    method,
    headers: { Authorization: `Bearer ${apiKey}`, 'X-PF-Store-Id': storeId, ...(body ? { 'Content-Type': 'application/json' } : {}) },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new Error(data?.error?.message || data?.result || `Printful answered ${res.status}`);
  return data?.result;
}

try {
  if (arg === '--status') {
    const result = await printful('GET');
    // The address holds the token: show where it goes, never the token itself
    const url = result?.url ? result.url.replace(/token=[^&]+/, 'token=…') : 'none';
    console.log(`Webhook: ${url}\nTypes: ${(result?.types ?? []).join(', ') || 'none'}`);
  } else if (arg === '--remove') {
    await printful('DELETE');
    console.log('Webhook taken off.');
  } else {
    if (!arg || !/^https:\/\//.test(arg)) throw new Error('Give the API’s address: npm run shop:webhook -- https://<api host>');
    const { webhookToken } = printfulConfig();
    if (!webhookToken) throw new Error('Set PRINTFUL_WEBHOOK_TOKEN first (any long random string)');
    const url = `${arg.replace(/\/+$/, '')}/api/shop/printful-webhook?token=${encodeURIComponent(webhookToken)}`;
    const result = await printful('POST', { url, types: TYPES });
    console.log(`Webhook registered for ${(result?.types ?? TYPES).join(', ')}.`);
  }
} catch (err) {
  console.error('The webhook step failed:', err.message);
  process.exitCode = 1;
}
