// Mocks for the integration tests: only the private bucket's network calls, email
// sending and Cloudflare Stream's API. Presigned URLs and Stream's playback tokens are
// still signed for real (that's local maths).
import crypto from 'node:crypto';
import { vi } from 'vitest';

// Stream's settings: placeholders, and a signing key made for this run (tokens are signed
// locally with it, as in production)
if (!process.env.CLOUDFLARE_STREAM_SIGNING_KEY_PEM) {
  const { privateKey } = crypto.generateKeyPairSync('rsa', { modulusLength: 2048 });
  process.env.CLOUDFLARE_ACCOUNT_ID = 'it-account';
  process.env.CLOUDFLARE_STREAM_API_TOKEN = 'it-token';
  process.env.CLOUDFLARE_STREAM_CUSTOMER_CODE = 'itcustomer';
  process.env.CLOUDFLARE_STREAM_SIGNING_KEY_ID = 'it-signing-key';
  process.env.CLOUDFLARE_STREAM_SIGNING_KEY_PEM = Buffer.from(privateKey.export({ type: 'pkcs8', format: 'pem' })).toString('base64');
  process.env.CLOUDFLARE_STREAM_WEBHOOK_SECRET = 'it-stream-webhook-secret';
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
  // more go, then each answers daily_quota_exceeded through its `report`, as Resend would.
  const record = (kind) => async (to, subject, template, context, options) => {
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

// Cloudflare Stream: an in-memory account. `__fakeStream` is uid -> the video as Stream
// describes it; a test "finishes the upload" with `__fakeStreamUploaded(uid)` and "finishes
// converting" with `__fakeStreamReady(uid)`.
vi.hoisted(() => {
  globalThis.__fakeStream ??= new Map();
  globalThis.__fakeStreamUploaded = (uid, { duration = -1 } = {}) => {
    const video = globalThis.__fakeStream.get(uid);
    Object.assign(video, { size: video.uploadLength, duration, status: { state: 'queued' } });
  };
  globalThis.__fakeStreamReady = (uid, { duration = 42 } = {}) => {
    const video = globalThis.__fakeStream.get(uid);
    Object.assign(video, { duration, readyToStream: true, status: { state: 'ready' }, input: { width: 1920, height: 1080 } });
  };
});

vi.mock('../../src/services/stream/streamApi.js', () => {
  const store = () => globalThis.__fakeStream;
  const make = (fields) => {
    const uid = crypto.randomBytes(16).toString('hex');
    const video = { uid, readyToStream: false, status: { state: 'pendingupload' }, size: 0, duration: -1, meta: {}, created: new Date().toISOString(), input: {}, ...fields };
    store().set(uid, video);
    return video;
  };
  return {
    createDirectUpload: async ({ bytes, maxDurationSeconds, name }) => {
      const video = make({ uploadLength: bytes, maxDurationSeconds, meta: { name } });
      return { uid: video.uid, uploadUrl: `https://upload.fake-stream.test/${video.uid}` };
    },
    getVideo: async (uid) => (store().has(uid) ? structuredClone(store().get(uid)) : null),
    updateVideo: async (uid, { meta }) => {
      const video = store().get(uid);
      if (!video) return null;
      video.meta = { ...video.meta, ...meta };
      return structuredClone(video);
    },
    deleteVideo: async (uid) => store().delete(uid) || true,
    listVideos: async ({ before }) =>
      [...store().values()].filter((v) => new Date(v.created) < before).sort((a, b) => b.created.localeCompare(a.created)),
    uploadFile: async ({ buffer, name }) => structuredClone(make({ size: buffer.length, uploadLength: buffer.length, meta: { name }, status: { state: 'queued' } })),
  };
});

// Printful (the print shop, docs/API.md "The print shop"): an in-memory store. `__fakePrintful`
// holds its orders by our id (`external_id`), every call made (`calls`), and switches a test
// flips: `refuseAddress` (a quote's 400 with Printful's words), `keepDraft` (an order left a
// draft, as when the wallet can't pay), `failCreate` (the order call fails), `inProduction`
// (cancelling refused). `__fakePrintfulReset()` empties it.
vi.hoisted(() => {
  globalThis.__fakePrintfulReset = () => {
    // Printful's order ids never repeat, as the real ones don't (ours are unique)
    const next = globalThis.__fakePrintful?.next ?? 5000 + Math.floor(Math.random() * 1e6) * 100;
    globalThis.__fakePrintful = { orders: new Map(), calls: [], next, refuseAddress: null, keepDraft: false, failCreate: null, inProduction: false };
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
      const order = pf().orders.get(externalId);
      return order ? { id: order.id, status: order.status } : null;
    },
    createOrder: async (body, { confirm = true } = {}) => {
      call('createOrder', body);
      if (pf().failCreate) throw new PrintfulError(pf().failCreate, 400);
      if (pf().orders.has(body.external_id)) throw new PrintfulError('External ID already exists', 400);
      const order = { id: String(pf().next++), status: !confirm || pf().keepDraft ? 'draft' : 'pending', confirmed: confirm, body };
      pf().orders.set(body.external_id, order);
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

// The day's exchange rates for the print shop's prices in other currencies (JOBS.md job 5):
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
