// Mocks for the integration tests: only the private bucket's network calls, email
// sending and Mux's video API. Presigned URLs and Mux's playback tokens are still signed
// for real (that's local maths).
import crypto from 'node:crypto';
import { vi } from 'vitest';

// Mux's settings: placeholders, and a signing key made for this run (tokens are signed
// locally with it, as in production)
if (!process.env.MUX_SIGNING_KEY_PRIVATE) {
  const { privateKey } = crypto.generateKeyPairSync('rsa', { modulusLength: 2048 });
  process.env.MUX_TOKEN_ID = 'it-token-id';
  process.env.MUX_TOKEN_SECRET = 'it-token-secret';
  process.env.MUX_SIGNING_KEY_ID = 'it-signing-key';
  process.env.MUX_SIGNING_KEY_PRIVATE = Buffer.from(privateKey.export({ type: 'pkcs8', format: 'pem' })).toString('base64');
  process.env.MUX_WEBHOOK_SECRET = 'it-mux-webhook-secret';
}

// What the "browser" has put in the private bucket: key -> { bytes, contentType }
// and every email "sent". Shared through globalThis so the tests can read them.
// `__fakeR2Calls` lists each bucket request by command name (to count round trips);
// setting `__fakeR2FailDeletes` makes every delete request fail, as if R2 were down.
vi.hoisted(() => {
  globalThis.__fakeR2 ??= new Map();
  globalThis.__sentEmails ??= [];
  globalThis.__fakeR2Calls ??= [];
  globalThis.__fakeR2FailDeletes ??= false;

  const unreachable = () => Object.assign(new Error('connect ETIMEDOUT (fake bucket)'), { name: 'TimeoutError' });

  // One fake bucket client for both buckets (keys never overlap: different prefixes).
  // media.test.js uses it for the public bucket too.
  globalThis.__fakeBucketSend ??= async (command) => {
    const name = command?.constructor?.name;
    const input = command?.input ?? {};
    globalThis.__fakeR2Calls.push(name);
    if (name === 'HeadObjectCommand') {
      const stored = globalThis.__fakeR2.get(input.Key);
      if (!stored) {
        const err = new Error('NotFound');
        err.name = 'NotFound';
        err.$metadata = { httpStatusCode: 404 };
        throw err;
      }
      return { ContentLength: stored.bytes, ContentType: stored.contentType };
    }
    // The server's own uploads (only the seed's demo photos; people's photos go from the browser)
    if (name === 'PutObjectCommand') {
      globalThis.__fakeR2.set(input.Key, { bytes: input.ContentLength ?? input.Body?.length, contentType: input.ContentType });
      return {};
    }
    // A travel copy (docs/API.md "Travel copies"): R2 copies the file itself. CopySource is
    // "bucket/key", the key URL-encoded
    if (name === 'CopyObjectCommand') {
      const sourceKey = decodeURIComponent(String(input.CopySource).split('/').slice(1).join('/'));
      const stored = globalThis.__fakeR2.get(sourceKey);
      if (!stored) {
        const err = new Error('NoSuchKey');
        err.name = 'NoSuchKey';
        err.$metadata = { httpStatusCode: 404 };
        throw err;
      }
      globalThis.__fakeR2.set(input.Key, { ...stored });
      return {};
    }
    if (name === 'DeleteObjectCommand') {
      if (globalThis.__fakeR2FailDeletes) throw unreachable();
      globalThis.__fakeR2.delete(input.Key);
      return {};
    }
    if (name === 'DeleteObjectsCommand') {
      if (globalThis.__fakeR2FailDeletes) throw unreachable();
      const objects = input.Delete?.Objects ?? [];
      // S3 and R2 take at most 1,000 keys per request
      if (objects.length < 1 || objects.length > 1000) throw new Error(`DeleteObjects with ${objects.length} keys`);
      for (const { Key } of objects) globalThis.__fakeR2.delete(Key);
      // Quiet mode lists errors only
      return input.Delete?.Quiet ? { Errors: [] } : { Deleted: objects.map(({ Key }) => ({ Key })), Errors: [] };
    }
    throw new Error(`Unexpected bucket command in a test: ${name}`);
  };
});

vi.mock('../../src/services/s3/s3private.js', async (importOriginal) => {
  const actual = await importOriginal();
  const client = { send: (command) => globalThis.__fakeBucketSend(command) };
  return { ...actual, default: client, s3Private: client };
});

vi.mock('../../src/services/email/emailHandler.js', () => {
  // `options` carries an email's headers (List-Unsubscribe on "On this day"). Memory emails
  // stand in for Resend's quota too: with `globalThis.__memoryQuotaLeft` a number, that many
  // more go, then each answers daily_quota_exceeded through its `report`, as Resend would. And for
  // Resend being down: every email to an address in the Set `globalThis.__failEmailsTo` fails
  // (application_error through its `report`), whatever its kind.
  const record = (kind) => async (to, subject, template, context, options) => {
    if (globalThis.__failEmailsTo?.has(to)) {
      if (options?.report) options.report.error = 'application_error';
      return false;
    }
    if (kind === 'memory' && typeof globalThis.__memoryQuotaLeft === 'number') {
      if (globalThis.__memoryQuotaLeft <= 0) {
        if (options?.report) options.report.error = 'daily_quota_exceeded';
        return false;
      }
      globalThis.__memoryQuotaLeft -= 1;
    }
    globalThis.__sentEmails.push({ kind, to, subject, template, context, headers: options?.headers ?? null });
    return true;
  };
  return {
    sendUserEmail: record('user'),
    sendUserVerificationEmail: record('verify'),
    sendUserPasswordResetEmail: record('reset'),
    sendUserChangeEmailConfirmation: record('change-email'),
    sendContactEmail: record('contact'),
    sendMemoryEmail: record('memory'),
    sendBillingEmail: record('billing'),
    sendAlertEmail: record('alert'),
  };
});

// Mux: an in-memory environment. `__fakeMux` holds its direct uploads and its videos
// (assets) by id, as Mux describes them; a test "finishes the upload" with
// `__fakeMuxUploaded(uploadId)` (-> the new video's id) and "finishes converting" with
// `__fakeMuxReady(assetId)`. `__fakeMux.refusing`, a status, makes Mux refuse every upload and
// every read of one, as the real client throws (StreamApiError, its `muxStatus`), until cleared;
// `__fakeMux.refusingReason` is the reason it gives (its `muxReason`).
vi.hoisted(() => {
  globalThis.__fakeMux ??= { uploads: new Map(), assets: new Map() };
  const newId = () => Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2);
  globalThis.__fakeMuxMakeAsset = (settings = {}) => {
    const id = newId();
    const asset = {
      id,
      status: 'preparing',
      passthrough: settings.passthrough,
      playback_ids: [{ id: `pb${newId()}`, policy: 'signed' }],
      tracks: [],
      created_at: String(Math.floor(Date.now() / 1000)),
      settings,
    };
    globalThis.__fakeMux.assets.set(id, asset);
    return asset;
  };
  globalThis.__fakeMuxUploaded = (uploadId) => {
    const upload = globalThis.__fakeMux.uploads.get(uploadId);
    const asset = globalThis.__fakeMuxMakeAsset(upload.new_asset_settings);
    Object.assign(upload, { status: 'asset_created', asset_id: asset.id });
    return asset.id;
  };
  globalThis.__fakeMuxReady = (assetId, { duration = 42 } = {}) => {
    const asset = globalThis.__fakeMux.assets.get(assetId);
    Object.assign(asset, { status: 'ready', duration, tracks: [{ type: 'video', max_width: 1920, max_height: 1080 }] });
  };
});

vi.mock('../../src/services/stream/streamApi.js', () => {
  const mux = () => globalThis.__fakeMux;
  const copy = (value) => (value ? structuredClone(value) : null);
  const refuseIfSet = (call) => {
    const status = mux().refusing;
    if (!status) return;
    const err = new Error(`Mux ${call} failed (${status})`);
    err.name = 'StreamApiError';
    err.muxStatus = status;
    // Mux's own reason, as the real client keeps it (`__fakeMux.refusingReason`; finding 49)
    err.muxReason = mux().refusingReason ?? null;
    throw err;
  };
  return {
    createDirectUpload: async ({ passthrough, corsOrigin, timeoutS }) => {
      refuseIfSet('POST /video/v1/uploads');
      const id = `up${Math.random().toString(36).slice(2)}`;
      mux().uploads.set(id, {
        id,
        status: 'waiting',
        cors_origin: corsOrigin,
        timeout: timeoutS,
        new_asset_settings: { playback_policies: ['signed'], video_quality: 'basic', max_resolution_tier: '1080p', passthrough },
      });
      return { uploadId: id, uploadUrl: `https://storage.googleapis.com/fake-mux-uploads/${id}` };
    },
    getUpload: async (id) => {
      refuseIfSet(`GET /video/v1/uploads/${id}`);
      return copy(mux().uploads.get(id));
    },
    getAsset: async (id) => {
      refuseIfSet(`GET /video/v1/assets/${id}`);
      return copy(mux().assets.get(id));
    },
    deleteAsset: async (id) => mux().assets.delete(id) || true,
    listAssets: async ({ cursor } = {}) => {
      const all = [...mux().assets.values()].sort((a, b) => Number(b.created_at) - Number(a.created_at));
      const from = cursor ? Number(cursor) : 0;
      const next = from + 100 < all.length ? String(from + 100) : null;
      return { assets: all.slice(from, from + 100).map(copy), nextCursor: next };
    },
    uploadFile: async ({ passthrough }) => copy(globalThis.__fakeMuxMakeAsset({ passthrough, playback_policies: ['signed'] })),
  };
});

// Printful (the print shop, docs/API.md "The print shop"): an in-memory store. `__fakePrintful`
// holds its orders by our id (`external_id`), every call made (`calls`), and switches a test
// flips: `refuseAddress` (a quote's 400 with Printful's words), `keepDraft` (an order left a
// draft, as when the wallet can't pay), `failCreate` (the order call fails), `inProduction`
// (cancelling refused), `failFind` (Printful can't be asked about an order), `onCreate` (run
// while an order is being made, before it's answered). `__fakePrintfulReset()` empties it.
vi.hoisted(() => {
  globalThis.__fakePrintfulReset = () => {
    // Printful's order ids never repeat, as the real ones don't (ours are unique)
    const next = globalThis.__fakePrintful?.next ?? 5000 + Math.floor(Math.random() * 1e6) * 100;
    globalThis.__fakePrintful = { orders: new Map(), calls: [], next, refuseAddress: null, keepDraft: false, failCreate: null, inProduction: false, failFind: null, onCreate: null };
  };
  if (!globalThis.__fakePrintful) globalThis.__fakePrintfulReset();
});

vi.mock('../../src/services/shop/printfulApi.js', () => {
  const pf = () => globalThis.__fakePrintful;
  class PrintfulError extends Error {
    constructor(message, status) {
      super(message);
      this.name = 'PrintfulError';
      this.status = status;
    }
  }
  const call = (name, args) => pf().calls.push({ name, args: structuredClone(args) });
  return {
    PrintfulError,
    getVariantCosts: async (productId) => {
      call('getVariantCosts', { productId });
      return new Map(productId === 268 ? [[8948, 900], [8947, 650]] : []);
    },
    getPrintFiles: async (productId) => {
      call('getPrintFiles', { productId });
      return new Map(productId === 268 ? [[8948, { width: 3543, height: 4724, dpi: 300 }]] : []);
    },
    // £9.00 an item, £4.50 postage, 20% VAT on both
    estimateOrderCosts: async (body) => {
      call('estimateOrderCosts', body);
      if (pf().refuseAddress) throw new PrintfulError(pf().refuseAddress, 400);
      const quantity = body.items[0].quantity;
      const subtotal = 9 * quantity;
      const vat = (subtotal + 4.5) * 0.2;
      return { currency: 'GBP', subtotal: subtotal.toFixed(2), discount: '0.00', shipping: '4.50', digitization: '0.00', additional_fee: '0.00', fulfillment_fee: '0.00', retail_delivery_fee: '0.00', tax: '0.00', vat: vat.toFixed(2), total: (subtotal + 4.5 + vat).toFixed(2) };
    },
    findOrder: async (externalId) => {
      call('findOrder', { externalId });
      if (pf().failFind) throw new PrintfulError(pf().failFind, 503);
      const order = pf().orders.get(externalId);
      return order ? { id: order.id, status: order.status } : null;
    },
    createOrder: async (body, { confirm = true } = {}) => {
      call('createOrder', body);
      if (pf().failCreate) throw new PrintfulError(pf().failCreate, 400);
      if (pf().orders.has(body.external_id)) throw new PrintfulError('External ID already exists', 400);
      const order = { id: String(pf().next++), status: !confirm || pf().keepDraft ? 'draft' : 'pending', confirmed: confirm, body };
      pf().orders.set(body.external_id, order);
      if (pf().onCreate) await pf().onCreate(body);
      if (confirm && order.status === 'draft') throw new PrintfulError(`Printful kept order ${order.id} as a draft`, 402);
      return { id: order.id, status: order.status };
    },
    confirmOrder: async (printfulOrderId) => {
      call('confirmOrder', { printfulOrderId });
      const order = [...pf().orders.values()].find((o) => o.id === printfulOrderId);
      if (pf().keepDraft) throw new PrintfulError(`Printful kept order ${printfulOrderId} as a draft`, 402);
      order.status = 'pending';
      return { id: order.id, status: order.status };
    },
    cancelOrder: async (printfulOrderId) => {
      call('cancelOrder', { printfulOrderId });
      if (pf().inProduction) throw new PrintfulError('This order can not be cancelled', 400);
      const order = [...pf().orders.values()].find((o) => o.id === printfulOrderId);
      if (order) order.status = 'canceled';
      return { id: printfulOrderId, status: 'canceled' };
    },
  };
});

// The day's exchange rates for the print shop's prices in other currencies (HISTORY.md job 5):
// fixed, never the European Central Bank's over the network (services/shop/exchangeRates.js has
// its own test with a fake fetch)
vi.mock('../../src/services/shop/exchangeRates.js', async () => {
  const { FALLBACK_RATES } = await import('../../src/utils/shopCurrency.js');
  const { currencyOf } = await import('../../src/utils/constants/plans.js');
  return {
    ECB_RATES_URL: 'https://ecb.test/eurofxref-daily.xml',
    shopRates: async () => ({ rates: FALLBACK_RATES, date: '2026-12-18', live: true }),
    shopRate: async (currency) => FALLBACK_RATES[currencyOf(currency) ?? 'GBP'],
    forgetShopRates: () => {},
  };
});
